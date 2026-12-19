/* =============================================================================
   Standard template: a stored procedure that takes a JSON payload (@iJson)
   Use it when the caller already sends JSON, or the payload has child rows / nested structure.
   If the fields are fixed and there are no child rows, use stored-procedure.sql (separate parameters) instead.

   JSON removes the "contract" from the SP's signature.
   Every block in this file exists to bring that contract back. Do not cut one because it looks long.
   ============================================================================= */

CREATE OR ALTER PROCEDURE Inventory_CreateGoodsReceipt
    -- nohell-allow: SQL-31 — the payload contract is declared in the "contract" block below
    -- and actually enforced by rejecting unknown keys; it is not left as a loose nvarchar(max)
    @iJson     nvarchar(max),
    @ActionBy  nvarchar(50)
AS
/* -----------------------------------------------------------------------------
   Does         : creates a goods receipt with its line items
   Business rule: BR-014 use the tax rate in effect on the document date · confirmed by warehouse lead 2026-08-20

   Accepted @iJson shape  ← this is the contract; if it disagrees with the code below, that is a bug
   {
     "requestId":   "uuid",        // required  used to block duplicate submissions
     "docDate":     "2026-08-22",  // required  ISO format only
     "warehouseId": 3,             // required
     "remark":      "text",        // optional  at most 200 characters
     "items": [                    // required  at least 1 item
       { "productId": 101, "quantity": 12.5 }
     ]
   }
   ** key names are always case-sensitive, regardless of the database collation **
   "warehouseID" will not match "$.warehouseId" and silently becomes NULL

   Returns      : 1 result set — (DocNo nvarchar(20), DocId bigint, Duplicated bit)
   Rejects when :
                  50000 payload is not valid JSON
                  50001 payload contains an unknown key
                  50002 a required field is missing or null
                  50003 warehouse not found
                  50004 quantity must be greater than zero
                  50005 no tax rate in effect on the document date
   Side effects : writes GoodsReceipt, GoodsReceiptItem, Outbox
   Re-runnable  : yes — the same requestId returns the existing document instead of creating another
----------------------------------------------------------------------------- */
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    ---------------------------------------------------------------------------
    -- 1. Is the payload really JSON?
    ---------------------------------------------------------------------------
    IF @iJson IS NULL OR ISJSON(@iJson) <> 1
        THROW 50000, N'Payload is not valid JSON', 1;

    ---------------------------------------------------------------------------
    -- 2. Reject unknown keys  ← the most important block in this file
    --    without it, a caller who mistypes one key as "warehouseID"
    --    gets a NULL value and the system carries on as if nothing happened
    --    separate parameters get this safety from the engine for free; JSON does not
    ---------------------------------------------------------------------------
    DECLARE @UnknownKey nvarchar(200) =
    (
        -- nohell-allow: SQL-30 — no WITH here on purpose, because we are listing which keys exist
        --                 with WITH you would see only the declared keys, and stray keys would slip through silently
        SELECT TOP (1) [key]
        FROM   OPENJSON(@iJson)
        WHERE  [key] NOT IN ('requestId','docDate','warehouseId','remark','items')
    );
    IF @UnknownKey IS NOT NULL
        THROW 50001, N'Payload contains an unknown key', 1;   -- put the key name in the log, not in the returned error

    ---------------------------------------------------------------------------
    -- 3. Unpack the header
    --    WITH is required, and types must match the target columns exactly
    --    a bare OPENJSON makes every value nvarchar(4000)
    --    which causes implicit conversion on join → full index scan (SQL-11)
    ---------------------------------------------------------------------------
    DECLARE @RequestId   uniqueidentifier,
            @DocDate     date,
            @WarehouseId int,
            @Remark      nvarchar(200);

    SELECT @RequestId   = h.requestId,
           @DocDate     = h.docDate,
           @WarehouseId = h.warehouseId,
           @Remark      = h.remark
    FROM OPENJSON(@iJson)
         WITH (
             requestId   uniqueidentifier '$.requestId',
             docDate     date             '$.docDate',
             warehouseId int              '$.warehouseId',
             remark      nvarchar(200)    '$.remark'
         ) AS h;

    ---------------------------------------------------------------------------
    -- 4. Check required fields — all at once, not one at a time with a throw each
    ---------------------------------------------------------------------------
    IF @RequestId IS NULL OR @DocDate IS NULL OR @WarehouseId IS NULL
        THROW 50002, N'A required field is missing or malformed', 1;

    IF @ActionBy IS NULL OR LTRIM(RTRIM(@ActionBy)) = ''
        THROW 50002, N'ActionBy is required', 1;

    ---------------------------------------------------------------------------
    -- 5. Unpack child rows into #temp, rather than using OPENJSON directly in the INSERT
    --    reason: the optimizer uses a fixed row estimate for OPENJSON
    --    large sets get the wrong plan, while #temp has real statistics and can be indexed (SQL-18)
    ---------------------------------------------------------------------------
    CREATE TABLE #Item
    (
        RowNo     int identity(1,1),
        ProductId int            NOT NULL,
        Quantity  decimal(18,4)  NOT NULL
    );

    INSERT #Item (ProductId, Quantity)
    SELECT i.productId, i.quantity
    FROM   OPENJSON(@iJson, '$.items')
           WITH (
               productId int           '$.productId',
               quantity  decimal(18,4) '$.quantity'
           ) AS i;

    IF NOT EXISTS (SELECT 1 FROM #Item)
        THROW 50002, N'At least one item is required', 1;

    IF EXISTS (SELECT 1 FROM #Item WHERE Quantity IS NULL OR Quantity <= 0)
        THROW 50004, N'Quantity must be greater than zero', 1;

    IF EXISTS (SELECT 1 FROM #Item i
               WHERE NOT EXISTS (SELECT 1 FROM dbo.Product p
                                 WHERE p.ProductId = i.ProductId))
        THROW 50002, N'Unknown product id', 1;

    IF NOT EXISTS (SELECT 1 FROM dbo.Warehouse WHERE WarehouseId = @WarehouseId)
        THROW 50003, N'Warehouse not found', 1;

    ---------------------------------------------------------------------------
    -- 6. Block duplicate submissions — checked before the transaction to answer fast on a resend
    --    but the real guard is the unique constraint below, not this check (TXN-06)
    ---------------------------------------------------------------------------
    DECLARE @DocId bigint, @DocNo nvarchar(20);

    SELECT @DocId = DocId, @DocNo = DocNo
    FROM   dbo.GoodsReceipt
    WHERE  RequestId = @RequestId;

    IF @DocId IS NOT NULL
    BEGIN
        SELECT DocNo = @DocNo, DocId = @DocId, Duplicated = CAST(1 AS bit);
        RETURN;
    END

    ---------------------------------------------------------------------------
    -- 7. Tax rate in effect on the document date, not today (TIME-15)
    ---------------------------------------------------------------------------
    DECLARE @TaxRate decimal(9,4) =
    (
        SELECT TOP (1) Rate FROM dbo.TaxRate
        WHERE ValidFrom <= @DocDate AND (ValidTo IS NULL OR @DocDate < ValidTo)
        ORDER BY ValidFrom DESC
    );
    IF @TaxRate IS NULL
        THROW 50005, N'No tax rate in effect on the document date', 1;

    ---------------------------------------------------------------------------
    -- 8. The writes
    ---------------------------------------------------------------------------
    BEGIN TRY
        BEGIN TRANSACTION;

            EXEC dbo.Document_NextNumber
                 @DocType = 'GR', @DocDate = @DocDate, @DocNo = @DocNo OUTPUT;

            INSERT dbo.GoodsReceipt (RequestId, DocNo, DocDate, WarehouseId,
                                     TaxRate, Remark, Status, CreatedAt, CreatedBy)
            VALUES (@RequestId, @DocNo, @DocDate, @WarehouseId,
                    @TaxRate, @Remark, 'PENDING', SYSDATETIME(), @ActionBy);

            SET @DocId = SCOPE_IDENTITY();

            INSERT dbo.GoodsReceiptItem (DocId, LineNo, ProductId, Quantity)
            SELECT @DocId, RowNo, ProductId, Quantity
            FROM   #Item;

            INSERT dbo.Outbox (EventType, PayloadJson, CreatedAt)
            VALUES ('GoodsReceiptCreated',
                    (SELECT @DocId AS docId, @DocNo AS docNo FOR JSON PATH),
                    SYSDATETIME());

        COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF XACT_STATE() <> 0 ROLLBACK TRANSACTION;

        -- a unique-constraint collision means a concurrent resend; return the existing document, not an error
        IF ERROR_NUMBER() IN (2601, 2627)
        BEGIN
            SELECT @DocId = DocId, @DocNo = DocNo
            FROM   dbo.GoodsReceipt WHERE RequestId = @RequestId;

            IF @DocId IS NOT NULL
            BEGIN
                SELECT DocNo = @DocNo, DocId = @DocId, Duplicated = CAST(1 AS bit);
                RETURN;
            END
        END

        THROW;
    END CATCH;

    SELECT DocNo = @DocNo, DocId = @DocId, Duplicated = CAST(0 AS bit);
END
GO

/* -----------------------------------------------------------------------------
   Core rules for SPs that take JSON

   1. No field in the JSON that changes the SP's behaviour.
      "action":"create|update|cancel" is @ActionType moved into the payload,
      where no linter can see it; it is a God SP growing back (SQL-29)

   2. OPENJSON always has WITH, with types matching the target columns (SQL-30)

   3. The JSON shape is written at the top of the file and matches the code — the contract
      no longer lives in the SP's signature; it lives only in this comment (SQL-31)

   4. Reject unknown keys; do not ignore them

   5. New fields can be added without breaking existing callers — but add the name to the
      allowlist in block 2 too, or new callers will be rejected

   6. Never build a JSON path from a value the user sent

   7. Keep the raw @iJson in the log/audit on error, because it is the only evidence
      of what the caller really sent (mask sensitive data first)
----------------------------------------------------------------------------- */
