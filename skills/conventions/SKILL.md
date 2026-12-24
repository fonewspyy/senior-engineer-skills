---
name: conventions
description: >
  Naming conventions and agreed code patterns: names for variables, tables and endpoints, the map
  from glossary terms to code identifiers, the standard stored procedure shape, and commit messages.
  Load whenever you create a new SP, table, file, function or endpoint, or give a business term its
  name in code. Holds only what a machine cannot enforce; the rest belongs in the linter.
license: MIT
---

# conventions — patterns that must stay consistent

See principal-engineer § Overrides.

## First rule: separate what is the machine's job

Conventions fall into two piles that must not mix.

| The machine's pile — **does not belong in this file** | The written pile — lives in this file |
|---|---|
| Spaces, tabs, line length | What a name must say (read or write, unit, role) |
| Brace placement, quote style | Which code name each business term gets |
| Import order, key sorting | The shape every SP must have |
| Case of SQL keywords | Units and currency in names |
| Trailing commas, semicolons | Scope in a name (`SalesOrder`, not `Order`) |

What a business term *means* is not in either pile: it lives in `GLOSSARY.md`, owned by
`domain-modeling`.

If a formatter or linter can enforce it, **configure it there instead of writing it as a rule for
people or agents to remember.** A rule that depends on memory is a rule that will be broken, and
putting it in this file only eats context for no gain (see CODE-17, TEAM-07, X3).

---

## 1. From business term to code name — the most important part of this file

Most systems speak at least two languages: the business's words and the code's words. Often the team
also talks in one natural language and writes code in another (for example, a team that speaks Thai
and writes code in English). **Every translation point is where duplicates are born**, because three
people (or three agent sessions) translate the same word three ways, and it becomes three tables.

Two files, two owners:

| File | Holds | Owner |
|---|---|---|
| `GLOSSARY.md` | What each term means, and the spoken synonyms to avoid (`_Avoid_`) | `domain-modeling` (format in its `GLOSSARY-FORMAT.md`) |
| `NAMING.md`, next to each `GLOSSARY.md` | How each term is spelled in code | this skill |

The naming map is its own file, keyed by the glossary's term names, because `GLOSSARY.md` must stay
free of implementation details and a meaning must be written in exactly one place. This file never
defines a term. Build the map with this pattern:

```
| Term (as in GLOSSARY.md) | Table | Type | API path · field | Event prefix | Rejected in code |
|---|---|---|---|---|---|
| Goods Receipt | GoodsReceipt | GoodsReceipt | /goods-receipts · goodsReceipt | inventory.goods-receipt | GR, InboundDoc, RcvDoc |
| Issue Request | IssueRequest | IssueRequest | /issue-requests · issueRequest | inventory.issue-request | PickReq, WithdrawDoc |
| Stock Deduction | StockDeduction | StockDeduction | (internal, no API) | inventory.stock-deduction | StockCut, QtyMinus |
```

- "Term" is spelled exactly as the glossary spells it. When the business speaks a different
  language from the code, the glossary is written in the business's language and this map is the
  one place the translation happens.
- Keep only the columns for surfaces the project really has (SP family, screen route, queue topic).
- "Rejected in code" lists identifiers and abbreviations seen or expected in code, so they can be
  searched for. Spoken synonyms go under the term's `_Avoid_` in the glossary, not here.

**Rules**
- One term = one spelling per surface across the whole system: table, SP, type, API field and
  event all come from the term's row. On-screen text uses the glossary term itself.
- Two glossary terms get two names, even when people shorten both to the same word: `SalesOrder`
  and `PurchaseOrder` are not both called `Order` (ARCH-12). Splitting one word into two terms
  happens in `GLOSSARY.md`, through `domain-modeling`; this file then names each.
- **Before naming anything new, open `GLOSSARY.md`, then `NAMING.md`.** Term and row exist → use
  the spelling. Term exists, row missing → add the row. Term missing → resolve it with
  `domain-modeling` first, then add the row. Either way, in the same commit as the code that uses
  it, not later.
- By default, do not use abbreviations that are not in `NAMING.md`, however obvious they seem.

---

## 2. SQL Server

### Naming

| Object | Pattern | Example | Avoid |
|---|---|---|---|
| Table | Singular PascalCase, the term's row in `NAMING.md` | `GoodsReceipt`, `GoodsReceiptItem` | `tbl_gr`, `GRs`, `GoodsReceipts` |
| Column | PascalCase, full meaning | `ReceivedQuantity` | `Qty1`, `Field3`, `Flag` |
| Foreign key column | `<referenced table>Id` | `WarehouseId` | `WH`, `RefId`, `Code2` |
| Stored procedure | `<Domain>_<Verb><Object>` | `Inventory_CreateGoodsReceipt` | `sp_Save`, `usp_Data1`, `..._New_Final` |
| Read SP | Starts with `Get`/`List`/`Search` | `Inventory_ListPendingReceipt` | Names that do not say read or write |
| Index | `IX_<table>_<column>` | `IX_GoodsReceipt_DocDate` | Randomly generated names |
| Unique | `UQ_<table>_<column>` | `UQ_GoodsReceipt_DocNo` | |
| Foreign key constraint | `FK_<child table>_<parent table>` | `FK_GoodsReceiptItem_GoodsReceipt` | |

**An SP name says whether it reads or writes.** Someone who cannot tell from the name whether it
changes data will not dare call it, or worse, will call it too freely.

**Never prefix with `sp_`** (SQL-27).

### Parameters

- Names match the column they go into: `@WarehouseId`, not `@p1`, `@w`.
- **Types match the column exactly**, including length and the `n` prefix. Otherwise implicit
  conversion kills the index (SQL-11).
- Every SP that writes data has a parameter for who did it: `@ActionBy`.
- **No parameter that changes the meaning of the whole SP**, such as `@Mode` or `@ActionType`. If you
  feel you need one, it should be separate SPs (SQL-01, SSOT-03).

### Variables and temporary tables

| Use | When | Name |
|---|---|---|
| `@variable` | A single value | `@TotalAmount`, not `@t`, `@x` |
| `@table variable` | Very few rows, count known | `@SelectedItem` |
| `#temp table` | Large sets needing statistics and indexes | `#PendingItem` |

Picking wrongly between the last two silently ruins the query plan (SQL-18). If you choose against
this rule, write the reason right there.

### Status

- Store readable codes, not bare numbers: `'PENDING'`, `'CONFIRMED'`, not `1`, `2`, `99`.
- A lookup table owns the values, and the application generates its constants from there (DATA-23).
- One column holds one dimension. Do not mix status, reason and type (DATA-14).

### How to accept parameters: separate `@ParamName` vs `@iJson` vs TVP

The real question is not "which is better" but **where this SP's contract lives**.

Separate parameters make the SP's signature *the* contract: the engine checks types for free, a caller
passing a wrong name gets an immediate error, and `sys.parameters` tells you what it accepts without
opening the code. JSON makes that contract **disappear**, leaving it only in comments that nothing
forces to match the code.

| Use | When | Watch out |
|---|---|---|
| Separate `@ParamName` | Fixed fields, about ten or fewer, no child rows | Adding a field = changing the signature = existing callers must change |
| TVP (table-valued parameter) | Child rows, and the caller is a backend that can send a TVP | Requires a declared table type; harder to change |
| `@iJson` | The payload already arrives as JSON from an API or mobile app, or is nested, or has many optionals | The contract is lost and must be restored by hand; see the template |

**Simple test:** choosing JSON because *the caller already sends JSON* is a good reason. Choosing it
because *declaring parameters is tedious* or *in case fields get added later* is a bad reason and
becomes debt within three months.

**Three things not to forget with JSON**

1. **No field that changes the SP's behaviour.** `"action": "create|cancel"` is `@ActionType` moved
   into the payload, where no linter can see it. It is a God SP growing back (SQL-29, SSOT-03).
2. **`OPENJSON` always has `WITH`**, with types matching the target columns exactly. Otherwise every
   value is `nvarchar(4000)` and every join triggers implicit conversion → index scan (SQL-30, SQL-11).
3. **Reject unknown keys**, because keys are always case-sensitive. A caller types `warehouseID`
   instead of `warehouseId` and the value is silently NULL. Separate parameters protect against this
   for free; JSON does not.

See the working example in `templates/stored-procedure-json.sql`.

### Standard SP shape

By default, every SP that writes data follows `templates/stored-procedure.sql` (separate parameters) or
`templates/stored-procedure-json.sql` (JSON input). This is the house standard, not a loose suggestion.

Required: a contract block at the top of the file · `SET NOCOUNT ON` · `SET XACT_ABORT ON` · input
validation before the transaction starts · `TRY/CATCH` that rolls back then `THROW`s · result sets
declared explicitly (how many and what shape) · no `PRINT`, no `SELECT *`, no debug code.

---

## 3. Application code

### Files and folders

Organise by **domain**, not by technical type.

```
✓ inventory/goods-receipt/{route,service,schema,test}
✗ controllers/ services/ types/ utils/     ← one feature change means opening four folders
```

### Naming rules that matter

| Rule | Why | Example |
|---|---|---|
| Put units and currency in the name | The source of nearly all money and weight bugs | `amountUSD`, `weightKg`, `durationMs`, not `amount`, `weight` |
| `Id` suffix = the id, not the object | Prevents passing the wrong kind when both are strings and the compiler cannot tell | `warehouseId` vs `warehouse` |
| Booleans start with `is`/`has`/`can` | Reads immediately as a yes/no question | `isConfirmed`, `canCancel` |
| Function names state every side effect | A lying name is a bug waiting to happen | `getUser` must not write logs or change state (CODE-08) |
| Names state scope, not just type | The same word in different contexts is where SSOT breaks | `SalesOrderRow`, not `Row` |
| Avoid `data`, `info`, `temp`, `handle`, `manager`, `helper` | None of them says anything | Name it for what it really is |
| Names come from `NAMING.md` | Prevents synonyms that become duplicates | See section 1 |

**Name length should scale with scope.** A variable that lives three lines can be short; one exported
across the system should be long and clear.

### Names that cross the system boundary

People outside the code see these names and depend on them. Changing them later costs many times more
than renaming a variable, so agree on them before creating the first one.

| Object | Pattern | Example | Avoid |
|---|---|---|---|
| Databases other than SQL Server | One case convention for the whole database, the one native to it; words still from `NAMING.md` | PostgreSQL: `goods_receipt`, `received_quantity` | Two conventions in one database |
| API paths | Plural nouns from `NAMING.md`, lowercase with hyphens; actions beyond plain read/write as a trailing verb | `/goods-receipts/{id}` · `/goods-receipts/{id}/confirm` | `/getData`, `/gr2`, raw table names (`API-18`) |
| API fields | One convention for the whole API, same word as `NAMING.md` | `receivedQuantity` on every endpoint | `qty` in one place, `quantity` in another (`API-13`) |
| Error codes | Upper case, naming what is wrong, stable for the API's lifetime | `STOCK_INSUFFICIENT` | Localized message text as the discriminator (`API-05`) |
| Events and queue topics | `<domain>.<entity>.<what happened>`, past tense | `inventory.goods-receipt.confirmed` | Imperative names (`confirm-receipt`) or the consumer's name |
| Config keys and environment variables | Upper case, system prefix, unit stated | `WMS_DB_TIMEOUT_SECONDS` | `TIMEOUT`, `URL2` |
| Migration files | Sequence number or timestamp, then what it does | `20261208_1030_add_goods_receipt_item` | `fix.sql`, `update2.sql` |
| Tests | Scenario and expected result, as a sentence | `confirm_twice_is_rejected_and_creates_no_new_document` | `test1`, `testConfirm` |
| Branches | `<type>/<topic>`, same types as commits | `feat/partial-receipt` | Personal names, bare dates |

- Names that have left the system (paths, fields, error codes, event names) cannot change without a
  coexistence period (`API-02`).
- Abbreviations only from `NAMING.md`, as everywhere in this file.

### Types

- Values with business meaning get their own type, not a bare `string` (CODE-26).
- The schema at the boundary is the source of truth for types. Declare it once and derive both sides;
  do not hand-copy interfaces.
- `any` needs a comment with the reason, otherwise the linter blocks it (CODE-20).

### Messages to users

- Always in translation files, even if there is only one language today (TIME-12).
- Paired with a stable code the client can branch on, never by matching message text (API-05).

---

## 4. Commits and PRs

Format: `<type>(<scope>): <what>` — `feat(receipt): support partial receipt`

**What matters more than the format**
- Commits that change structure and commits that change behaviour **are separate** (LEG-06). Mixed,
  you cannot find the cause when something breaks.
- A bug-fix commit that also touches test files explains why in the message (F2, AI-13).
- The message says **why**, not **what**. The diff already says what.
- A commit that closes a C cycle cites the id from `CONSOLIDATIONS.yaml`.

---

## 5. Configure the machine to do it; do not rely on memory

Set it up once and stop thinking about it:

- a formatter that runs on save and in a commit hook
- a linter that blocks `any`, `console.log`, empty catch, `as any`
- a T-SQL formatter with one agreed style for the whole repo
- a check that SP names match the pattern (one regex in CI)
- a check that migration files are named and ordered correctly
- `.editorconfig` so every tool sees the same settings

**If you still review these by eye, the setup is not finished.** Review time spent on them is time not
spent on logic.
