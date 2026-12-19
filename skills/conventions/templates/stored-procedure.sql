/* =============================================================================
   Standard template for a stored procedure that WRITES data
   Copy the whole block, then change only the parts marked <...>
   Every line here has a reason. If you remove one, write the reason in its place.
   ============================================================================= */

CREATE OR ALTER PROCEDURE <Domain>_<Verb><Object>
    @<ParamName>   <type matching the column exactly, including length>,
    @ActionBy      nvarchar(50)          -- who did it; required on every SP that writes data
AS
/* -----------------------------------------------------------------------------
   Does         : <one sentence someone new to the system can understand>
   Business rule: <rule relied on + who confirmed + when>  e.g. BR-014 confirmed by warehouse lead 2026-08-20
   Returns      : 1 result set — (DocNo nvarchar(20), DocId bigint)
                  no other result sets; to add one, update this line too
   Rejects when :
                  50001 warehouse not found
                  50002 quantity must be greater than zero
                  50003 this document is already confirmed
   Side effects : writes GoodsReceipt, GoodsReceiptItem, StockBalance
                  sends events through the Outbox table (no external calls in here)
   Re-runnable  : yes — duplicates blocked by UQ_GoodsReceipt_DocNo
   Last changed : <date> <who/agent>
----------------------------------------------------------------------------- */
BEGIN
    SET NOCOUNT ON;      -- keep rowcount messages from disturbing the client and save round-trips
    SET XACT_ABORT ON;   -- an error midway must not leave a transaction open (SQL-17)

    ---------------------------------------------------------------------------
    -- 1. Finish validating input before opening a transaction
    --    fail fast and hold no locks while checking
    ---------------------------------------------------------------------------
    IF @ActionBy IS NULL OR LTRIM(RTRIM(@ActionBy)) = ''
        THROW 50000, N'ActionBy is required', 1;

    IF NOT EXISTS (SELECT 1 FROM dbo.Warehouse WHERE WarehouseId = @WarehouseId)
        THROW 50001, N'Warehouse not found', 1;

    IF @Quantity IS NULL OR @Quantity <= 0
        THROW 50002, N'Quantity must be greater than zero', 1;

    ---------------------------------------------------------------------------
    -- 2. Prepare read-only data before opening the transaction
    --    the shorter the transaction, the better (TXN-02)
    ---------------------------------------------------------------------------
    DECLARE @DocDate     date = CAST(SYSDATETIME() AS date);
    DECLARE @DocNo       nvarchar(20);
    DECLARE @DocId       bigint;

    -- values that change over time are selected by the document date, not today (TIME-15)
    DECLARE @TaxRate decimal(9,4) =
    (
        SELECT TOP (1) Rate
        FROM   dbo.TaxRate
        WHERE  ValidFrom <= @DocDate
          AND  (ValidTo IS NULL OR @DocDate < ValidTo)
        ORDER BY ValidFrom DESC
    );

    IF @TaxRate IS NULL
        THROW 50004, N'No tax rate in effect on the document date', 1;

    ---------------------------------------------------------------------------
    -- 3. The writes
    ---------------------------------------------------------------------------
    BEGIN TRY
        BEGIN TRANSACTION;

            -- document numbers come from a generator that is safe under concurrency
            -- never MAX(id)+1 (TXN-07)
            EXEC dbo.Document_NextNumber
                 @DocType = 'GR', @DocDate = @DocDate, @DocNo = @DocNo OUTPUT;

            INSERT dbo.GoodsReceipt (DocNo, DocDate, WarehouseId, TaxRate,
                                     Status, CreatedAt, CreatedBy)
            VALUES (@DocNo, @DocDate, @WarehouseId, @TaxRate,
                    'PENDING', SYSDATETIME(), @ActionBy);

            SET @DocId = SCOPE_IDENTITY();

            -- write as a set; do not loop row by row (SQL-26)
            INSERT dbo.GoodsReceiptItem (DocId, ProductId, Quantity)
            SELECT @DocId, s.ProductId, s.Quantity
            FROM   @Items AS s;

            -- side effects other systems must learn about go to the outbox in the same transaction
            -- no HTTP calls or emails in here (TXN-01, INT-08)
            INSERT dbo.Outbox (EventType, PayloadJson, CreatedAt)
            VALUES ('GoodsReceiptCreated',
                    (SELECT @DocId AS docId, @DocNo AS docNo FOR JSON PATH),
                    SYSDATETIME());

        COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        -- check the real state before rolling back — it may already be aborted
        IF XACT_STATE() <> 0
            ROLLBACK TRANSACTION;

        -- do not swallow the error, do not RETURN 0 (SQL-16)
        -- a bare THROW re-raises the original error with the line where it really happened
        THROW;
    END CATCH;

    ---------------------------------------------------------------------------
    -- 4. The single result set declared in the header
    --    always name the columns; no SELECT * (SQL-05)
    ---------------------------------------------------------------------------
    SELECT DocNo = @DocNo,
           DocId = @DocId;
END
GO

/* -----------------------------------------------------------------------------
   Check all of these before merging
   [ ] no leftover PRINT / SELECT * FROM #tmp / IF @Debug             (SQL-20)
   [ ] no NOLOCK                                                       (SQL-15)
   [ ] no parameter that changes the whole SP's meaning (@Mode/@ActionType) (SQL-01)
   [ ] every parameter type matches its column                         (SQL-11)
   [ ] WHERE conditions can use an index; no function wrapping a column (SQL-10)
   [ ] running twice with the same input produces no duplicates        (TXN-06)
   [ ] someone has read and approved it before it runs outside dev     (AI-18)
   [ ] does another SP already do the same thing? search before answering (SQL-02, SSOT-01)
----------------------------------------------------------------------------- */
