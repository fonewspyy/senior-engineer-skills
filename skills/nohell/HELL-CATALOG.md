# HELL CATALOG — 498 things you never want in a production system

> How to read it: **Symptom** is what you see when you meet the real thing · **Rule instead** is what to do instead (enforceable, not vague advice)
> Levels: P1 = data wrong / system down / data leaked · P2 = unmaintainable in the long run · P3 = makes life worse
> **Applies to** is the condition that makes an entry relevant to you — read only the rows that match your stack
> `everywhere` (369) does not depend on language or database · `RDBMS` (51) any relational database ·
> `SQL Server` (15) and `SP shops` (7) only for shops on T-SQL or with logic in stored procedures ·
> `web` (17) · `TS/JS` (2) · `.NET` (1) ·
> `mobile` (13) an app that must work offline · `ML` (13) a model that makes decisions for people ·
> `PII` (10) the system stores personal data of real people
>
> Example: a Python + PostgreSQL shop reads `everywhere` + `RDBMS` = 420 entries and skips the other 78.

---

## ARCH — Architecture and boundaries (21)

| ID | P | Hell | Symptom | Rule instead | Applies to |
|---|---|---|---|---|---|
| ARCH-01 | P3 | God Module / God Service | One file knows everything about the system; every change touches every feature | One module = one reason to change. Split by use case, not by technical layer | everywhere |
| ARCH-02 | P3 | Big Ball of Mud | No clear layers; anything calls anything | Enforce one-way dependency direction (UI→app→domain→infra), checked by a fitness function | everywhere |
| ARCH-03 | P3 | Distributed Monolith | Services are split but must always deploy together | If they cannot deploy independently, merge back into a monolith with internal boundaries | everywhere |
| ARCH-04 | P1 | Shared Database Integration | Several systems write the same table directly | A table has exactly one owner; others go through an API, events or a read-only view | everywhere |
| ARCH-05 | P2 | Chatty boundary | Cross-service calls inside a loop (N+1 over the network) | Design batch/aggregate endpoints that match the use case | everywhere |
| ARCH-06 | P3 | Circular dependency | A must know B and B must know A | Extract the shared part into a third module, or invert the direction with an interface/event | everywhere |
| ARCH-07 | P3 | Layering violation | Controller runs SQL directly / UI holds business rules | Rules live in the domain layer only; outer layers only translate input/output | everywhere |
| ARCH-08 | P1 | Logic in three places | The same rule lives in UI, API and SP; nobody knows which is authoritative | Pick one owner; the others call it or are deleted. Record the decision in an ADR | everywhere |
| ARCH-09 | P3 | Anemic domain mixed with transaction script | Some flows go through the domain, others hit storage directly; no standard | Choose one style per bounded context and enforce it in review | everywhere |
| ARCH-10 | P3 | Framework leak into the domain | Business entities inherit from an ORM/framework base class | The domain must compile without the framework | everywhere |
| ARCH-11 | P3 | Premature microservices | A team of 2 runs 9 services | Start with a modular monolith; split when there is a real scale or team reason | everywhere |
| ARCH-12 | P3 | No bounded contexts | "Order" means something different in each module | Keep a glossary per context; give different names to different meanings | everywhere |
| ARCH-13 | P3 | Golden Hammer | Every problem is solved with an SP / everything must be an event | Choose the tool for the problem and record the reasoning in an ADR | everywhere |
| ARCH-14 | P3 | Hidden coupling through triggers | One insert silently changes data in three other places | Side effects belong in a readable code path, not hidden in triggers | everywhere |
| ARCH-15 | P1 | Integration through a shared folder | Systems talk by dropping files on a network share | Use an API/queue with a contract; if files are unavoidable, require a manifest + ack | everywhere |
| ARCH-16 | P3 | No seams for testing | Everything is `new`-ed inside functions and cannot be isolated | Inject dependencies at every I/O boundary | everywhere |
| ARCH-17 | P3 | Vendor SDK called everywhere | Switching vendors = editing 80 files | Wrap it in one thin adapter | everywhere |
| ARCH-18 | P3 | In-house rule engine / DSL | A new language nobody can debug and nobody documented | Use plain code until it is proven that people outside the team really must edit rules themselves | everywhere |
| ARCH-19 | P3 | Permanent feature flag | A 2-year-old flag has become permanent branching logic | Every flag has an expiry date and an owner; past expiry it is removed or made constant | everywhere |
| ARCH-20 | P3 | Forking the whole system per new customer | 4 forks, so every bug is fixed 4 times | Build configuration/tenancy on one codebase; never branch per customer | everywhere |
| ARCH-21 | P2 | Asymmetric read/write rule | `CanConfirm()` says yes but the real command uses a different condition: the button is enabled and then errors / the button is greyed out though the action is allowed | One definition decides. The read side (buttons, lists, filters) calls the same definition as the write side; never re-implement the condition in a query | everywhere |

---

## SQL — Stored procedures / T-SQL (34)

| ID | P | Hell | Symptom | Rule instead | Applies to |
|---|---|---|---|---|---|
| SQL-01 | P3 | God SP | One SP with 20+ `@ActionType` values, thousands of lines long | Split by action into single-purpose SPs; keep the front SP as a thin router during the transition | SP shops |
| SQL-02 | P1 | Logic duplicated across SPs | The same formula lives in 5 SPs and is never all updated | Extract to one view/inline TVF/SP and have the rest call it; detect duplicates by hashing SP bodies | SP shops |
| SQL-03 | P3 | No SP naming system | `sp_Report_New_Final_2`, `usp_GetData1` | Enforce a `<domain>_<action>_<target>` convention and rename old ones when touched | SP shops |
| SQL-04 | P1 | Dynamic SQL by string concatenation | `SET @sql = @sql + ' WHERE name=''' + @n + ''''` | Always `sp_executesql` with parameters; never concatenate input into the string | RDBMS |
| SQL-05 | P1 | `SELECT *` in an SP/view | Adding a column skews or breaks reports | Always list columns, especially those downstream consumers rely on | RDBMS |
| SQL-06 | P2 | Cursor where set-based works | Row-by-row loop to update a million rows | Write it set-based; if a loop is truly needed, document why in the SP header | RDBMS |
| SQL-07 | P3 | SPs nested more than 3 deep | Impossible to trace who calls whom and who opens the transaction | Cap the depth and keep a call graph in the repo | SP shops |
| SQL-08 | P2 | Scalar UDF in WHERE/SELECT | Abnormally slow queries; no parallel plan | Convert to an inline TVF or a direct expression | SQL Server |
| SQL-09 | P2 | Multi-statement TVF | Optimizer misestimates cardinality; bad plan | Use an inline TVF | SQL Server |
| SQL-10 | P2 | Non-SARGable predicate | `WHERE CONVERT(varchar,d)=...`, `WHERE YEAR(d)=2026` | Write a range `d >= @from AND d < @to` so the index can be used | RDBMS |
| SQL-11 | P2 | Implicit conversion | Comparing `varchar` to `nvarchar` causes a full index scan | Parameter types always match the column type | RDBMS |
| SQL-12 | P3 | Fixing parameter sniffing with `WITH RECOMPILE` everywhere | CPU constantly high and nobody knows why | Analyse first, then pick `OPTIMIZE FOR` / split the SP / local variable to fit the case | SQL Server |
| SQL-13 | P1 | Business logic in triggers | Balances change without anyone calling anything | Move it into a visible code path; keep triggers for audit only, if at all | RDBMS |
| SQL-14 | P1 | Trigger written for a single row | Multi-row inserts silently produce wrong data | Triggers always work set-based over `inserted`/`deleted` | SQL Server |
| SQL-15 | P1 | `NOLOCK` as the default | Reports read rolled-back data or count rows twice | Enable RCSI and drop `NOLOCK`; keep it only where inaccuracy is accepted in writing | SQL Server |
| SQL-16 | P2 | CATCH that swallows errors | `BEGIN CATCH END CATCH` or always `RETURN 0` | CATCH always rolls back + logs + `THROW`s | SQL Server |
| SQL-17 | P2 | No `XACT_ABORT` / incomplete rollback | A mid-way error leaves a transaction open and locks the system | `SET XACT_ABORT ON` and check `XACT_STATE()` in CATCH in every SP that has a transaction | SQL Server |
| SQL-18 | P2 | Temp table vs table variable chosen at random | A large set in a table variable produces a bad plan | Table variables for very small sets, `#temp` for large ones; write down why | SQL Server |
| SQL-19 | P3 | Magic status values in SPs | `WHERE Status IN ('01','02','99')` | Use a lookup table + named constants shared with the application | RDBMS |
| SQL-20 | P2 | Leftover debug code | `PRINT`, `SELECT * FROM #tmp`, `IF @Debug=1` in production | Do not merge SPs with debug output; remove it all before deploy | RDBMS |
| SQL-21 | P3 | Long commented-out blocks | 200 lines of old code commented out | Delete it; git remembers | RDBMS |
| SQL-22 | P3 | SP that does everything | Calculates + logs + sends mail + builds a report in one SP | Separate side effects from the core write; use an outbox to trigger follow-up work | SP shops |
| SQL-23 | P3 | DDL on prod without a migration | Changed through SSMS and never recorded | Every DDL goes through a re-runnable migration script in git | RDBMS |
| SQL-24 | P3 | SPs not in version control | Production is the source of truth | Dump all SPs into the repo and run a periodic drift check against prod | SP shops |
| SQL-25 | P3 | Multiple undeclared result sets | The client guesses which set is which | Declare the result-set contract in the SP header, or return one set | SP shops |
| SQL-26 | P2 | `WHILE` loop updating row by row | A job that should take 1 minute takes 3 hours | Convert to set-based batch updates with a controllable batch size | RDBMS |
| SQL-27 | P3 | Names starting with `sp_` | Every call first wastes a lookup in master | Use another prefix such as `usp_` or the domain name | SQL Server |
| SQL-28 | P2 | 15-table joins because there is no single source | Every report repeats the same large join | Build one master table/view as the single source and have everything use it | RDBMS |
| SQL-29 | P2 | A JSON payload field that changes SP behaviour | `"action":"create/update/cancel"` inside `@iJson` is `@ActionType` moved somewhere no tool can see it, so the God SP grows back uncounted | The payload carries *data* only, never *commands*. Different actions are different SPs | RDBMS |
| SQL-30 | P2 | `OPENJSON` without `WITH` | Every value comes out as `nvarchar(4000)`; joining to real columns triggers implicit conversion and an unnoticed full scan | Always use `WITH`, with types matching the target columns exactly in type and length | SQL Server |
| SQL-31 | P3 | JSON payload with no declared contract | The SP signature only says `nvarchar(max)`; nobody knows what must be inside, and a mistyped key silently becomes NULL | Document the JSON shape in the SP header · reject unknown keys with an allowlist · check all required fields before doing any work | RDBMS |
| SQL-32 | P2 | OR across several columns | `WHERE A=@x OR B=@x OR C=@x` on columns with separate indexes produces a full scan instead of combined index seeks; measured logical reads jumped from 20 to 21,014 although each condition alone is sargable | Split into `UNION ALL`, one condition per branch, so each seeks its own column's index (use `UNION` if keys can repeat across columns). Do not leave cross-column `OR` to the optimizer | RDBMS |
| SQL-33 | P1 | `SELECT *` over nested `OPENJSON` with `OUTER APPLY` | The `AS JSON` columns that *drive* the `APPLY` (e.g. `DO_DATA`, `ITEM_DATA`) are also result columns, so `SELECT *` drags the whole raw JSON onto **every row**: a 4 MB payload became an 8.77 GB #temp, 234 s to parse, 1.1 GB tempdb spill while the memory grant stayed at 137 KB | Always list columns explicitly and **drop the `AS JSON` columns** · add `OPTION (MAXDOP 1)` because `OPENJSON` has a fixed cardinality estimate (50 per level), so parallel plans size the work wrongly · measured 234,000 ms -> 400 ms | SQL Server |
| SQL-34 | P1 | Logging "success" without counting rows actually written | `EXEC` did not throw, so it is stamped OK, but nobody counts how many rows reached the target. A path that wrote 0 rows and one that wrote all **look identical**, so later investigation is impossible (close to TOOL-04 but a different layer: that is tooling/CI, this is the database write path) | A success status always carries a **count**, e.g. `OK 6/6`, comparing `@@ROWCOUNT` with the intended number · a mismatch must be visible from one column without digging through logs | RDBMS |

---

## DATA — Data structures and schema (26)

| ID | P | Hell | Symptom | Rule instead | Applies to |
|---|---|---|---|---|---|
| DATA-01 | P1 | No primary key | Duplicates cannot be removed; updates hit the wrong row | Every table has a PK; use a surrogate key if the natural key can change | RDBMS |
| DATA-02 | P3 | Every column nullable | Nobody knows whether null means "none" or "not filled in yet" | Default to `NOT NULL`; allow null only where it has a clear meaning | everywhere |
| DATA-03 | P3 | Everything is `nvarchar(255)` | Numbers, dates and flags all stored as strings | Pick the type by real meaning and add constraints | RDBMS |
| DATA-04 | P1 | `FLOAT` for money | Totals drift by cents and hit the financial statements | `DECIMAL(19,4)` or an integer count of the minor unit | everywhere |
| DATA-05 | P1 | Dates stored as strings | `'25/08/2026'` cannot be compared, sorted or computed | Use `date`/`datetime2` in the Gregorian calendar; convert to a local calendar or format only for display (e.g. the Thai Buddhist year) | RDBMS |
| DATA-06 | P3 | EAV instead of a real schema | A key-value table that must be pivoted for every query | Real schema for known fields; keep EAV only for genuinely custom parts | everywhere |
| DATA-07 | P3 | Columns `Field1..Field20` / `Spare1..Spare5` | Nobody knows what each column holds | Name by meaning; if flexibility is needed, use one JSON column with a schema | everywhere |
| DATA-08 | P3 | JSON blob holding business rules | Queried with `LIKE '%status%'` | Pull frequently queried fields out into real columns + indexes | everywhere |
| DATA-09 | P3 | Several values in one column | `'A,B,C'` that must be split every time | Use a 1-to-many child table | everywhere |
| DATA-10 | P1 | No foreign keys because they are "slow" | Orphan rows that never go away | Add FKs and index the FK columns; if one must be off, run an integrity-check job instead | RDBMS |
| DATA-11 | P1 | Soft delete that half the system does not filter | Deleted items appear in some reports | Always access through a view/repository that filters; never query the raw table | everywhere |
| DATA-12 | P1 | Master data duplicated in several places | The same customer in 4 tables with mismatched names | Merge into one table; the rest reference its id, with a data migration plan | everywhere |
| DATA-13 | P1 | Denormalisation with no sync mechanism | Summary totals do not match the detail rows | Denormalised data needs a rebuildable job/trigger/event and a consistency check | everywhere |
| DATA-14 | P3 | One status column holding several dimensions | Status, reason and type mixed together | One column per dimension, plus an explicitly written state machine | everywhere |
| DATA-15 | P1 | No audit columns | Nobody knows who changed what and when | Every transactional table has `created_at/by`, `updated_at/by`, written on every path | everywhere |
| DATA-16 | P1 | Audit columns never written | The columns exist but are all null | Enforce them in the one layer every write must pass through | everywhere |
| DATA-17 | P3 | `Temp_`/`Backup_`/`Old_` tables in production | Nobody dares delete them because nobody knows who uses them | Naming rule + expiry date; check real usage before deleting | everywhere |
| DATA-18 | P2 | Too many and overlapping indexes | Writes get slower and nobody notices | Periodically review unused indexes and merge overlapping ones | everywhere |
| DATA-19 | P2 | No index on a frequently joined FK | Deleting a parent row locks the whole table | Index every FK used for joins or regular deletes | RDBMS |
| DATA-20 | P2 | Random GUID as clustered PK | Constant page splits; bloated table | Use an int/bigint identity or a sequential GUID as the clustered key | RDBMS |
| DATA-21 | P2 | `int` identity close to overflow | One night inserts stop working | Monitor identity headroom periodically and choose `bigint` from the start for transactional tables | RDBMS |
| DATA-22 | P2 | Mixed collations | Joins error out or string comparisons mismatch | One collation for the whole instance, stated in migrations | RDBMS |
| DATA-23 | P3 | Lookup values hard-coded in both DB and code | Adding a new status means editing 6 places | One owner; generate the code side from it | everywhere |
| DATA-24 | P2 | Historical data in the same table as hot data | Queries get slower every month and nobody fixes it | Archive/partition by time, with a retention policy | RDBMS |
| DATA-25 | P1 | No unique constraint on the business key | Duplicate document numbers get in | Put a unique constraint in the database; do not rely on application checks alone | RDBMS |
| DATA-26 | P1 | A timestamp overwritten on every sync but read as "when it happened" | The writer does DELETE+INSERT of the whole set each run, so `updated_at` is the *latest run*, not the *first success*. Measuring lag with it gives polluted numbers (6.5 days measured when the data actually landed on day one), and the more often an item is resent the slower it looks | Distinguish "when the row was last touched" from "when the event happened" · measure lag from a source written once per event (append-only) · before trusting a timestamp column, ask *who writes it, and how many times* | everywhere |

---

## TXN — Transactions and concurrency (19)

| ID | P | Hell | Symptom | Rule instead | Applies to |
|---|---|---|---|---|---|
| TXN-01 | P2 | Transaction wrapping an external call | HTTP hangs → table locks hang | Commit first, then fire the external work through an outbox | everywhere |
| TXN-02 | P2 | Long-running transaction | A whole loop wrapped for minutes | Split into small batches committed in stages, with a resume point | everywhere |
| TXN-03 | P1 | Read-modify-write with no concurrency control | Two people edit at once; the second silently overwrites the first | Use `rowversion`/optimistic locking and report the conflict to the user | everywhere |
| TXN-04 | P2 | Inconsistent lock order | Random deadlocks under load | Access tables in the same order on every path | RDBMS |
| TXN-05 | P2 | No retry on deadlock | Users see raw error 1205 | Retry only retryable errors, with backoff and a capped attempt count | RDBMS |
| TXN-06 | P1 | Retry without idempotency | A double click or retry posts the amount twice, including when a dedup key *exists* but changes on every attempt, which protects nothing | Use an idempotency key or a unique constraint in the database. **The key is created at the moment the user acts, not just before sending, and stays the same on every retry** | everywhere |
| TXN-07 | P1 | Running number from `MAX(id)+1` | Document numbers collide under concurrent use | Use a sequence/identity or a correctly locked counter table | RDBMS |
| TXN-08 | P2 | Application lock via a flag in a table | The process dies, the flag stays set, the system stops all night | Use a lock with a timeout/lease that releases automatically on expiry | everywhere |
| TXN-09 | P1 | Misunderstood isolation level | Believing READ COMMITTED prevents races | State the required invariant explicitly, then pick the matching mechanism (constraint/lock/version) | RDBMS |
| TXN-10 | P1 | `NOLOCK` on financial reports | Closing figures randomly disagree | Financial reports read only via snapshot/RCSI | SQL Server |
| TXN-11 | P2 | `sp_getapplock` not released on the error path | The system hangs until restart | Always release in `finally`/CATCH and set a timeout | SQL Server |
| TXN-12 | P2 | Distributed transaction across systems | 2PC that nobody monitors and that periodically hangs | Design it as a saga + compensating actions | everywhere |
| TXN-13 | P1 | No compensating action | Fails mid-way and data is left half-done | Every multi-step write has a way back or a way forward to completion | everywhere |
| TXN-14 | P2 | Million-row batch update in one tx | Log fills up and blocks the system | Split into batches with a small `WAITFOR DELAY` and checkpoints | RDBMS |
| TXN-15 | P1 | UI button can be pressed twice | Duplicate documents from double clicks | Disable the button while submitting + server-side idempotency key | everywhere |
| TXN-16 | P1 | Consumer not built for at-least-once | A redelivered message doubles the amount | Check processed event ids before doing the work | everywhere |
| TXN-17 | P1 | Check-then-act across requests | Check that a slot is free, then book it; someone else gets in between | Check and write in a single statement, or let a constraint decide | everywhere |
| TXN-18 | P3 | No clear transaction policy | Some SPs open their own tx, others expect the caller to | Define who owns the transaction (the outermost layer only) and enforce it system-wide | everywhere |
| TXN-19 | P1 | MERGE is not atomic by itself | `MERGE ... WHEN NOT MATCHED THEN INSERT` without `WITH (HOLDLOCK)`: two concurrent requests both see `NOT MATCHED` and hit a PK violation, or, without a unique constraint on the join key, silently create two duplicate rows with no error | Add `WITH (HOLDLOCK)` on the target of every `MERGE` whose `ON` key can be written concurrently (or run the tx at `SERIALIZABLE`), and always back that key with a unique constraint as the last line of defence. "One statement" does not mean atomic | SQL Server |

---

## API — Contracts and external boundaries (20)

| ID | P | Hell | Symptom | Rule instead | Applies to |
|---|---|---|---|---|---|
| API-01 | P2 | No versioning | Any change breaks existing clients immediately | Version from the first release and keep old versions alive for a coexistence period | everywhere |
| API-02 | P2 | Silent breaking change | A field removed / a type changed without telling anyone | Additions are fine, removals are not; announce deprecation in advance before removing | everywhere |
| API-03 | P2 | Unstable response shape | Sometimes an object, sometimes an array | Always one shape; no data returns an empty array | everywhere |
| API-04 | P2 | HTTP 200 with an error inside | Monitoring cannot see the failure | Use status codes that match their meaning | everywhere |
| API-05 | P2 | Errors without a distinguishing code | Clients must match on localized message text | Every error has a stable `code` + a human `message` | everywhere |
| API-06 | P1 | Leaking stack traces / SQL to the client | Internal structure exposed to outsiders | Return a neutral message + correlation id; keep details in the log | everywhere |
| API-07 | P3 | One endpoint doing several things by flag | `?mode=1..7`, each mode meaning something else | Separate endpoints per use case | everywhere |
| API-08 | P2 | GET with side effects | Opening a page changes data / crawlers replay it | GET is always safe; changes use POST/PUT | web |
| API-09 | P2 | No pagination | Fetches the whole table and times out as data grows | Enforce a maximum limit and return a cursor/page | everywhere |
| API-10 | P1 | Over-fetching | Returns every column, including internal/secret fields | Declare DTOs with explicit fields; never serialize entities directly | everywhere |
| API-11 | P1 | No input validation at the boundary | Trusting that the UI already validated | Validate on the server with a schema (e.g. Zod) on every endpoint | everywhere |
| API-12 | P3 | Contract lives in people's heads | No OpenAPI/schema to refer to | Make the schema the source of truth and generate types for both sides | everywhere |
| API-13 | P3 | Mixed naming | snake/camel/abbreviations/transliterated local words mixed together | Pick one style and enforce it in the linter | everywhere |
| API-14 | P1 | Dates sent as strings with no timezone | Receiving systems interpret them in different zones | Always ISO-8601 with an offset | everywhere |
| API-15 | P2 | Every field nullable in the contract | Clients must null-check everywhere or risk crashes | Mark required/optional truthfully | everywhere |
| API-16 | P2 | Heavy work done synchronously | The user waits 30 seconds, then times out | Turn it into a job + status to poll or a callback | everywhere |
| API-17 | P2 | No timeout / rate limit | A slow downstream hangs the caller and the failure cascades | Set a timeout on every client call and a rate limit on every public endpoint | everywhere |
| API-18 | P2 | Endpoints mirror the schema 1:1 | Every table change breaks the contract | Design the API around use cases, not tables | everywhere |
| API-19 | P1 | Bulk endpoint returns 200 on partial failure | Half the items did not go in and nobody knows | Return per-item results with a success/failure count summary | everywhere |
| API-20 | P3 | Deprecated endpoint that never dies | Everyone knows not to use it but nobody dares turn it off | Every deprecation has a real shutdown date + a counter of who still calls it | everywhere |

---

## CODE — Structure and readability (27)

| ID | P | Hell | Symptom | Rule instead | Applies to |
|---|---|---|---|---|---|
| CODE-01 | P3 | Spaghetti / ifs nested 8 deep | Scroll sideways to read a condition | Early return + extract conditions into named functions | everywhere |
| CODE-02 | P3 | 500-line function | Nobody can hold it in their head | One function, one level of abstraction | everywhere |
| CODE-03 | P3 | Boolean trap | `doThing(true, false, true)` | Split into separate functions, or take an object with named fields | everywhere |
| CODE-04 | P3 | Magic number / magic string | `if (status == 7)` | Use a named constant that conveys meaning, defined in one place | everywhere |
| CODE-05 | P3 | Copy-paste with small edits | 95% identical, different exactly where it matters | Merge into one parameterised function, or separate them fully with a comment explaining why | everywhere |
| CODE-06 | P3 | Dead code | Unreachable branches that still must be read | Delete it; check coverage/telemetry first if unsure | everywhere |
| CODE-07 | P3 | Commented-out code | Old code piled up in the file | Delete it; git already remembers | everywhere |
| CODE-08 | P1 | Lying names | `getUser()` that quietly writes logs and changes state | The name states every side effect; if it cannot, the function does too much | everywhere |
| CODE-09 | P3 | `utils`/`helper` dumping ground | 3,000 lines with no common theme | Group by domain, not by the word "helper" | everywhere |
| CODE-10 | P3 | Deep inheritance instead of composition | Changing the base class affects 20 subclasses | Composition by default | everywhere |
| CODE-11 | P1 | Singleton holding state across requests | One user's data shows up for another | State lives in request scope or in a deliberate store | everywhere |
| CODE-12 | P2 | Global mutable state | Behaviour depends on call order | Pass values as parameters; any global must be immutable | everywhere |
| CODE-13 | P3 | Side effects in a getter/property | Reading a value changes data | Getters change nothing | everywhere |
| CODE-14 | P3 | Exceptions as normal control flow | Throw/catch is routine on expected paths | Return expected cases as results; keep exceptions for the truly abnormal | everywhere |
| CODE-15 | P3 | Premature abstraction | An interface with one implementation forever | Wait for a real second consumer before abstracting | everywhere |
| CODE-16 | P3 | Over-configuration | Options nobody has changed since they were written | Remove them; a constant in code reads better than unused config | everywhere |
| CODE-17 | P3 | Mixed styles in one file | Tabs/spaces, naming, quotes all different | Formatter + linter enforced in CI, not in the reviewer's head | everywhere |
| CODE-18 | P3 | Ownerless TODO/FIXME | `// TODO: fix later` from 2019 | Required format `TODO(<name>, <expiry date>): <what>`, tracked in a ledger | everywhere |
| CODE-19 | P3 | Stale comments that say "what" | They restate the code and are now wrong | Comment only "why" and constraints the code cannot show | everywhere |
| CODE-20 | P2 | `any`/`dynamic` across the project | The type system is blinded, including `as any` to silence the compiler: the error disappears, the bug stays | TypeScript strict; no `any` without a comment giving the reason. If a cast is needed, fix the type to be accurate or validate with a runtime schema | TS/JS |
| CODE-21 | P1 | (Retired 2026-08-23 — see CODE-20) `as any` to silence the compiler | Fully covered by CODE-20; measured on a real repo it double-counted 957 occurrences | Use CODE-20 instead. This entry stays so old reports citing CODE-21 remain interpretable | TS/JS |
| CODE-22 | P3 | Writing utilities the language already provides | Home-grown date/string utilities with their own bugs | Use the standard library or a library already installed | everywhere |
| CODE-23 | P1 | `?.` and `?? 0` hiding bugs | A total is 0 instead of an error when data is missing | Separate "genuinely absent" from "should exist but is missing"; the latter must error | everywhere |
| CODE-24 | P3 | Arrow code | No early returns at all; ever deeper nesting | Check abnormal conditions and return early | everywhere |
| CODE-25 | P3 | Mixed languages in identifiers | Transliterated local-language variables mixed with English | Code is in English; user-facing text lives in translation files | everywhere |
| CODE-26 | P3 | Primitive obsession | Passing `string` around instead of meaningful types | Create dedicated types for ids, currency units, status codes | everywhere |
| CODE-27 | P2 | A comment copied with code that describes the source file's truth | The comment says where a value is used or why it exists, which was true in the file it was copied from but not here. Unlike a stale comment, it was wrong from the moment of copying and never true here. Readers trust it without checking, so they keep dead code, or worse, believe in enforcement that does not exist | Proof that a value is used is the place that reads it, not a comment saying so. After copying a block, recount every read site in the destination file, and a comment claiming use at X should cite the real location so it can be checked | everywhere |

---

## CACHE — State and caching (12)

| ID | P | Hell | Symptom | Rule instead | Applies to |
|---|---|---|---|---|---|
| CACHE-01 | P1 | Cache with no invalidation plan | Stale data lingers until a user calls to complain | Every cache states who evicts it and when, at the time it is added | everywhere |
| CACHE-02 | P1 | Cache key without user/tenant scope | Users see other people's data | The key includes every tenant/user/permission that affects the result | everywhere |
| CACHE-03 | P1 | Cache becomes the source of truth | Clearing the cache loses data | A cache can always be rebuilt from the source | everywhere |
| CACHE-04 | P1 | In-memory cache on several instances | Results differ depending on which machine you hit | Use a shared cache, or accept the inconsistency openly with a short TTL | everywhere |
| CACHE-05 | P2 | No TTL | Memory grows until the process dies | Every entry has a TTL and the cache has a size cap | everywhere |
| CACHE-06 | P2 | Cache stampede | Entries expire together and hammer the DB | Add jitter to TTLs + single-flight on rebuild | everywhere |
| CACHE-07 | P1 | In-memory sessions behind a load balancer | Users get logged out at random | Store sessions in a shared store, or use stateless tokens | everywhere |
| CACHE-08 | P2 | State files on the app server's disk | After scaling out, files cannot be found | Use object storage/a share that every instance sees the same way | everywhere |
| CACHE-09 | P2 | Static cache leaking between tests | Tests pass alone and fail together | Reset state between tests, or stop using statics | everywhere |
| CACHE-10 | P1 | Frontend keeps its own copy of server state | The screen disagrees with the database | Use a data-fetching layer that manages caching/invalidation | everywhere |
| CACHE-11 | P1 | Read model that cannot be rebuilt | Summaries drift and can only be fixed by hand, or a summarised value can never decrease when a source item is cancelled | Every read model has a rebuild-from-zero command and is computed purely from the source. **Never feed its own previous value into the calculation**, e.g. `MAX(old, new)`, which makes the value one-way and unrecoverable | everywhere |
| CACHE-12 | P1 | Summary table updated by hand | Report figures do not match transactions | Build it from a re-runnable job with a consistency check | everywhere |

---

## ERR — Error handling (16)

| ID | P | Hell | Symptom | Rule instead | Applies to |
|---|---|---|---|---|---|
| ERR-01 | P2 | Empty `catch {}` | The system fails without a trace | A catch always handles, translates or rethrows | everywhere |
| ERR-02 | P1 | Catch, log, return null | The caller thinks there is no data | Return an error that lets the caller tell "none" from "broken" | everywhere |
| ERR-03 | P1 | Returning a normal-looking default on failure | Returns 0 / an empty list and reports are silently wrong | Failure must be visible; never mask it with a normal-looking value | everywhere |
| ERR-04 | P3 | One exception type for everything | Cannot tell whether to retry or to tell the user | Define error types by response (validation / conflict / transient / bug) | everywhere |
| ERR-05 | P2 | Error messages humans cannot understand | "Object reference not set" shown to users | Translate into a message that says what happened and what to do next | everywhere |
| ERR-06 | P2 | Expected and unexpected errors not separated | Alerts fire every time a user mistypes | Validation is not an incident; route alerts separately | everywhere |
| ERR-07 | P2 | Retrying every error, including 4xx | Replaying requests that will always be wrong | Retry transient errors only | everywhere |
| ERR-08 | P2 | Retry without backoff | An already slow downstream gets hammered to death | Exponential backoff + jitter | everywhere |
| ERR-09 | P2 | Unlimited retries | Endless loops that eat quota/queue capacity | Set max attempts, then send to a dead-letter store for failed work | everywhere |
| ERR-10 | P2 | No circuit breaker | A downstream outage takes us down too | Open the circuit on frequent failures and serve a degraded response | everywhere |
| ERR-11 | P2 | No timeouts | Threads hang until the pool is exhausted | Every I/O has a deliberate timeout; never an infinite default | everywhere |
| ERR-12 | P1 | Silent failure producing wrong data | Users find it at month-end close | Silently wrong data is worse than an outage; stop and alert immediately | everywhere |
| ERR-13 | P2 | Different error handling in every file | Everyone writes it their own way | One central error handler | everywhere |
| ERR-14 | P2 | Validation and system errors share a code | Monitoring cannot tell which is a real problem | 4xx for input, 5xx for our faults | everywhere |
| ERR-15 | P3 | No correlation id | A user reports a problem and nobody can trace what happened | Create an id at the entry edge, pass it through every layer, and return it to the user on error | everywhere |
| ERR-16 | P2 | Alert on every error | People get used to it and mute alerts | Alert only on what needs human action; the rest goes to a dashboard | everywhere |

---

## OBS — Logging and observability (14)

| ID | P | Hell | Symptom | Rule instead | Applies to |
|---|---|---|---|---|---|
| OBS-01 | P3 | No logging on critical paths | When something breaks there is nothing to look at | Every critical write path logs entry, outcome and decisions | everywhere |
| OBS-02 | P3 | Logging everything so nothing can be found | 10 GB a day that nobody reads · or the log store has a size cap and truncates the tail, so when every item is logged (e.g. tens of thousands of lines, one per file name) the real error at the end is lost every run, leaving only "failed" | Log by level and keep what answers real questions · batch jobs log one summary line per run plus only the failed items with their errors · know the downstream log store's cap and keep errors in the part that is not truncated | everywhere |
| OBS-03 | P3 | Logs without timestamp/timezone/host | Events cannot be put in order | One standard across all services, with an explicit timezone | everywhere |
| OBS-04 | P3 | Free-text logs | Searched with ad-hoc regexes | Structured logging as key-value/JSON | everywhere |
| OBS-05 | P1 | Logging personal data/secrets | Passwords, tokens, card numbers in log files | Masking in the logger layer, checked in CI | everywhere |
| OBS-06 | P2 | No cross-system tracing | You know it is slow but not where | Propagate a correlation/trace id across every hop | everywhere |
| OBS-07 | P2 | No metrics | You learn the system is down when a customer calls | Measure rate/errors/latency for every endpoint and critical job | everywhere |
| OBS-08 | P3 | Measuring CPU, not the business | Machines look healthy but no orders arrived for 2 hours | Measure business metrics such as documents per hour, and alert on them | everywhere |
| OBS-09 | P2 | Health check always returns 200 | A dead instance still receives traffic | The health check really tests critical dependencies | everywhere |
| OBS-10 | P2 | Logs on local disk with no rotation | The disk fills and the system goes down | Rotate + ship to central storage + set a retention policy | everywhere |
| OBS-11 | P1 | No audit trail | Nobody knows who changed this amount | Record actor, time and before/after values for important data | everywhere |
| OBS-12 | P3 | Dashboards nobody opens | Built for the first project and forgotten | A dashboard is tied to a question people really ask regularly | everywhere |
| OBS-13 | P2 | Debug logging left on in production | Slow and wastes storage | Log level comes from config and is checked at deploy | everywhere |
| OBS-14 | P2 | No SLO/thresholds | Arguing about what "slow" means | Define numeric thresholds and measure against them | everywhere |

---

## SEC — Security (21)

| ID | P | Hell | Symptom | Rule instead | Applies to |
|---|---|---|---|---|---|
| SEC-01 | P1 | SQL injection | Input concatenated straight into a query | Parameterized queries everywhere, no exceptions | everywhere |
| SEC-02 | P1 | Secrets committed in source | A password in appsettings that is in git | Use a secret store/env and rotate any leaked key immediately | everywhere |
| SEC-03 | P1 | Connection string on the client side | Visible in devtools | The client never holds database credentials | everywhere |
| SEC-04 | P1 | Passwords stored in plain text/MD5 | Database leak = every account leaked | Use a dedicated password-hashing algorithm with a salt | everywhere |
| SEC-05 | P1 | No authorization check on the backend | Hiding a button in the UI is treated as secure | Check authorization on the server for every request | everywhere |
| SEC-06 | P1 | IDOR | Change the id in the URL and see someone else's data | Check resource ownership every time, not just that the user is logged in | everywhere |
| SEC-07 | P2 | Authorization by hard-coded user name | `if (user == 'alice')` | Use roles/permissions defined in data | everywhere |
| SEC-08 | P1 | Tokens that never expire | Leaked once, usable forever | Short lifetime + refresh + revocable | everywhere |
| SEC-09 | P1 | Token signature not verified | Tokens can be forged | Verify the signature and allow only an allowlist of algorithms | everywhere |
| SEC-10 | P1 | Wide-open CORS | Any website can call our API | List allowed origins explicitly | web |
| SEC-11 | P1 | Unchecked file uploads | Any type, any size, any path accepted | Check the real type, limit size, generate the file name, store outside the webroot | everywhere |
| SEC-12 | P1 | Deserializing untrusted input | Incoming data can execute code | Use schemas with explicit types; never deserialize polymorphically from external input | everywhere |
| SEC-13 | P1 | User enumeration | Says "this user does not exist" | The same failure message in every case | everywhere |
| SEC-14 | P1 | Exports/logs without PII masking | Spreadsheets with national ID numbers circulating by email | Mask by data classification and restrict export rights | everywhere |
| SEC-15 | P1 | Dependencies never updated | Using libraries with known vulnerabilities | Scan dependencies in CI and have an update cadence | everywhere |
| SEC-16 | P1 | Admin endpoints exposed to the internet | Debug/health/admin pages reachable from outside | Restrict at the network level + a second auth layer | everywhere |
| SEC-17 | P1 | One account shared by the team | Nobody knows who did what | One person, one account + MFA for high privileges | everywhere |
| SEC-18 | P1 | App connects to the database with full privileges | One vulnerability = the whole database taken over | Least privilege; separate users per role | everywhere |
| SEC-19 | P1 | Backups unencrypted/on a general share | Copying one file yields the whole company's data | Encrypt, restrict access, and test restores periodically | everywhere |
| SEC-20 | P1 | Production data on dev machines | Customer data spread across every laptop | Use masked/synthetic data, with a case-by-case process to request real data | everywhere |
| SEC-21 | P1 | An authorization gate fully computed but read by no branch | A prelude states the intent in a comment and computes an "allowed?" variable step by step, then no condition in the file reads it; every write still uses the caller-supplied key directly. The code looks guarded, so it passes review more easily than a file with no gate. It recurs when the prelude is copied across files: some files wire it up, some do not | A variable answering "may this caller do this?" must have a read site that can reject the request, or there is no gate. Automated checks should flag "authorization variable written but never read" as an error, not dead code. When the same gate appears in several files, count how many actually enforce it, not how many contain it | everywhere |

---

## CFG — Configuration and environments (12)

| ID | P | Hell | Symptom | Rule instead | Applies to |
|---|---|---|---|---|---|
| CFG-01 | P3 | Config scattered in many places | Nobody knows where the real value comes from | A documented precedence order of config sources, and a way to see resolved values | everywhere |
| CFG-02 | P2 | `if (env == "PROD")` in business code | Behaviour differs between environments so tests mean nothing | Environments may differ only in config values, never in logic branches | everywhere |
| CFG-03 | P3 | Hard-coded URL/IP/path | Moving machines requires a code change | Every external address comes from config | everywhere |
| CFG-04 | P2 | Paths like `C:\temp\` | Breaks when moved to a server | Use paths from config and the filesystem API | everywhere |
| CFG-05 | P3 | Config changes require a rebuild | Changing one number takes half a day | Separate config from the artifact | everywhere |
| CFG-06 | P1 | Logging config values at boot, secrets included | Secrets appear in the log of every deploy | Log key names only, never values | everywhere |
| CFG-07 | P2 | Config not validated at start | Fails at 3 a.m. because of a single typo | Validate the config schema at startup and fail fast | everywhere |
| CFG-08 | P1 | Dangerous defaults | Debug on, auth off when unset | Defaults are always safe; a missing required value stops the process | everywhere |
| CFG-09 | P3 | Feature flags never removed | Nested conditions for features enabled 2 years ago | Flags have an owner and an expiry date, reviewed quarterly | everywhere |
| CFG-10 | P2 | Config drift between machines | Works on one machine, not on another | Manage config as code and detect differences automatically | everywhere |
| CFG-11 | P1 | Behaviour depends on the machine's locale/timezone | Date formats change after moving machines | Set culture/timezone explicitly in the app; do not rely on machine settings | everywhere |
| CFG-12 | P3 | No `.env.example`/documentation | Newcomers guess which settings are required | Keep a list of required keys with descriptions in the repo | everywhere |

---

## SHIP — Build, deploy, migration (17)

| ID | P | Hell | Symptom | Rule instead | Applies to |
|---|---|---|---|---|---|
| SHIP-01 | P3 | Deploying by copying files over remote desktop | Nobody knows which code version is on prod | One repeatable pipeline that records which commit runs on which machine | everywhere |
| SHIP-02 | P3 | No CI | The build only passes on one person's machine | Automatic build + test on every push | everywhere |
| SHIP-03 | P3 | Non-reproducible builds | Output differs by the machine that built it | Pin tool and dependency versions | everywhere |
| SHIP-04 | P2 | No rollback plan | When it breaks, people hot-fix live on prod | Every release states how to roll back within 5 minutes | everywhere |
| SHIP-05 | P2 | Migrations that cannot be re-run | A second run duplicates or corrupts data | Every migration is idempotent and runs in a fixed order | RDBMS |
| SHIP-06 | P1 | Irreversible migration with no backup | Once changed, there is no way back | Always back up first, and have a reverse script or a compensation plan | RDBMS |
| SHIP-07 | P2 | Big-bang schema and code change together | The system breaks in windows during the deploy | Expand then contract: add first, migrate next, remove last | RDBMS |
| SHIP-08 | P2 | Three-month-old branches | Every merge is a war | Integrate often; use flags instead of long-lived branches | everywhere |
| SHIP-09 | P3 | One 300-file commit | Cannot be reviewed or reverted | Small commits with messages that state the reason | everywhere |
| SHIP-10 | P2 | Prod hotfix never merged back | The same bug returns in the next release | Every hotfix lands in the repo before or right after, with a regression test | everywhere |
| SHIP-11 | P1 | No separate environments | Testing happens on real data | At least dev/staging that resemble prod | everywhere |
| SHIP-12 | P2 | Nobody watches after deploy | Broken all night and nobody knows | Deploy while someone is watching, with automatic smoke tests | everywhere |
| SHIP-13 | P2 | No smoke test after deploy | You learn it broke when users arrive Monday morning | Check critical paths automatically right after deploy | everywhere |
| SHIP-14 | P3 | Rebuilding for every environment | What was tested is not what ships to prod | Build once and promote the same artifact | everywhere |
| SHIP-15 | P2 | Unpinned dependency versions | One morning the build breaks with nobody having changed anything | Lock files, and update deliberately | everywhere |
| SHIP-16 | P1 | Secrets appear in CI logs | Tokens sit in logs anyone can open | Use masked secrets and review pipeline logs | everywhere |
| SHIP-17 | P1 | A rollback that "runs" but does not restore the original exactly | The rollback was generated from a real dump, but a pipe on the way stripped characters that belong to the object (`tr -d` eats newlines inside string literals; `strip()` eats leading blank lines that are part of the definition). The only evidence was "it runs", which passes even with content missing. On the day of a real emergency restore, the rollback returns truncated objects and nothing complains: the same as having no rollback, but found later because it built false confidence first. The early sign is a drift checker reporting differences where the content is the same, and someone chasing a cause that does not exist | A rollback must prove it restores the original **byte for byte**, not just that it runs. Compare length, line count and whitespace-stripped content, all three. Rehearse the rollback in a test environment before trusting it. Watch for pipes meant to clean tool noise that also eat object data. This often happens while following `SQL-24` (dump SPs into the repo and set up a drift check) | everywhere |

---

## TEST — Testing (17)

| ID | P | Hell | Symptom | Rule instead | Applies to |
|---|---|---|---|---|---|
| TEST-01 | P1 | No tests on critical business rules | Nobody verifies the money formulas | Rules that affect money, stock or permissions always have tests | everywhere |
| TEST-02 | P2 | Tests that test their own mocks | Everything passes but the real system breaks | Mock only the outer edges, and keep at least one layer of tests touching real components | everywhere |
| TEST-03 | P3 | Flaky tests the team has got used to | Re-run until green and move on | A nondeterministic test is a bug: fix it or delete it, never leave it | everywhere |
| TEST-04 | P2 | Tests depend on real prod data | Data changes and tests break (or worse, tests modify real data) | Tests create their own data and clean up afterwards | everywhere |
| TEST-05 | P2 | Tests must run in order | Shuffle the order and they fail | Every test is independent | everywhere |
| TEST-06 | P3 | `sleep(5000)` in tests | The suite takes 40 minutes | Wait for the real condition, not for time | everywhere |
| TEST-07 | P3 | Coverage as a KPI | Junk tests written for the number | Measure whether critical rules are tested, not raw percentage | everywhere |
| TEST-08 | P3 | Refactoring legacy without characterization tests | Nobody knows what the old behaviour was | Record current behaviour as tests before touching the code | everywhere |
| TEST-09 | P3 | Asserting only "does not throw" | Passes even when the result is wrong | Assert the actual expected result | everywhere |
| TEST-10 | P2 | A giant fixture nobody dares change | One edit breaks 40 tests | Use builders that create only the data each test cares about | everywhere |
| TEST-11 | P3 | 80 lines of setup per test | People avoid writing more tests | Write helpers that make data setup short | everywhere |
| TEST-12 | P3 | No tests that touch the real system | A changed SP/query/schema is found by users | Have tests that run real queries or SPs on a throwaway database, and a test that asserts **every column the code references exists in the schema** | everywhere |
| TEST-13 | P3 | Manual testing by the author only | The same blind spots every time | Someone else tests, or use a checklist derived from requirements | everywhere |
| TEST-14 | P2 | No regression suite | Fixing one place routinely breaks another | Every fixed bug leaves one test behind | everywhere |
| TEST-15 | P2 | Tests skipped for a year | An `it.skip` nobody revisits | A skip needs a reason, an owner and an expiry date | everywhere |
| TEST-16 | P1 | Old tests still guard a rule the business has reversed | The requirement changed but the old test stays green, so it locks out the correct fix and serves as false evidence that "the system is correct" | A rule change means the test changes in the same commit. A PR that changes business behaviour without touching any test file must explain why. Link tests to rule IDs so you know which test guards which rule | everywhere |
| TEST-17 | P1 | A test that passes because both sides fail the same way | A before/after comparator reports "identical" while both sides are system error messages: the request was rejected both times, so the outputs match because the errors match, not because behaviour is unchanged. The bigger the suite, the more convincing it looks, and it gets reported as "proven" | A comparator must not report "pass" when both outputs are failure signals (error rows, invalid mode, 4xx); make that a third state, not a pass. Before trusting a suite, open the outputs and check they are real data, not empty shells or rejection messages. A test that passes even when the system does nothing is not a test | everywhere |

---

## PERF — Performance (16)

| ID | P | Hell | Symptom | Rule instead | Applies to |
|---|---|---|---|---|---|
| PERF-01 | P2 | N+1 queries | One screen fires 500 queries | Fetch in one batch or finish it with a join | RDBMS |
| PERF-02 | P2 | Loading the whole table and filtering in memory | Memory grows with the data | Filter in the database and return only what is used | everywhere |
| PERF-03 | P2 | No pagination on list pages | The page hangs on open | Enforce paging from the first screen | everywhere |
| PERF-04 | P2 | Queries inside loops | Slows down multiplicatively as data grows | Prepare the data up front in one batch | everywhere |
| PERF-05 | P2 | No index on frequently filtered columns | Full table scan every time | Read the execution plans of the main queries and index accordingly | RDBMS |
| PERF-06 | P2 | Reports computed live on hot tables every time | One user runs a report and the whole system slows | Build summary tables/read models and separate that load from the main workload | everywhere |
| PERF-07 | P2 | Exporting a full year in one request | Out of memory / timeout | Run it as a background job, stream the output, and limit the range | everywhere |
| PERF-08 | P3 | String concatenation in large loops | Disproportionate CPU use | Use a builder/join | everywhere |
| PERF-09 | P2 | Blocking async with `.Result`/`.Wait()` | Thread pool exhaustion; the whole host hangs | Async all the way | .NET |
| PERF-10 | P2 | Not closing connections / no pool | Connections run out at rush hour | Use a pool and release resources in `finally`/using | everywhere |
| PERF-11 | P2 | Large uncompressed payloads | Pages load slowly on a weak factory-floor network | Enable compression and drop unused fields | everywhere |
| PERF-12 | P3 | Unoptimised assets | 5MB of images per page | Resize/convert automatically at build or upload time | everywhere |
| PERF-13 | P2 | Tuning without measuring | Guessing where it is slow and fixing the wrong spot | Always measure first, then fix what actually matters | everywhere |
| PERF-14 | P3 | Caching to hide a badly written query | Faster for a while; the problem remains | Fix the query first, then consider caching | everywhere |
| PERF-15 | P1 | No load test before peak periods | The system falls over at every month-end / period close | Test with realistic load before each peak | everywhere |
| PERF-16 | P2 | No per-request resource ceiling | One request consumes the whole machine | Limit input size, row count and time per request | everywhere |

---

## INT — Integration and messaging (16)

| ID | P | Hell | Symptom | Rule instead | Applies to |
|---|---|---|---|---|---|
| INT-01 | P2 | Events with no schema/version | Adding a field breaks every consumer | Every event has a schema + version and evolves backward-compatibly | everywhere |
| INT-02 | P1 | Non-idempotent consumers | A duplicate message doubles a total | Store processed IDs and check before acting | everywhere |
| INT-03 | P1 | Nowhere to park failed messages | Messages are lost or loop forever | A dead-letter queue with a way to inspect and replay | everywhere |
| INT-04 | P2 | Unlimited retries on poison messages | One message blocks the queue | Cap attempts, then move to dead-letter | everywhere |
| INT-05 | P2 | Assuming message order is fixed | Works at low load, breaks at high load | Tolerate reordering, or use a partition key that guarantees order | everywhere |
| INT-06 | P3 | Full-payload events mixed with ID-only events | Consumers cannot predict what they will get | Pick one style per event and write it into the contract | everywhere |
| INT-07 | P1 | Fire-and-forget nobody checks | Sent, with no idea whether it arrived | Ack/status, and alert when stuck | everywhere |
| INT-08 | P1 | Dual write without an outbox | DB commit succeeds but the event is lost (or the reverse) | Write the event to an outbox table in the same transaction, then send it via a relay | everywhere |
| INT-09 | P1 | Webhooks that do not verify signatures | Anyone can call in and trigger work | Verify the signature and a replay window | everywhere |
| INT-10 | P2 | Webhook handler does heavy work in the request | The sender times out and retries | Accept and respond fast; push heavy work to a queue | everywhere |
| INT-11 | P2 | Frequent polling instead of events | Constant needless database load | Use events/notifications; if you must poll, use backoff and the right index | everywhere |
| INT-12 | P2 | Integrating via linked server/DB link | One system slows and the other goes down with it | Talk through an API/queue with a clear boundary | everywhere |
| INT-13 | P2 | Partner API with no sandbox/contract test | You learn they changed it when production breaks | Contract tests and a mock server in CI | everywhere |
| INT-14 | P2 | No backpressure | Producers keep sending after consumers have died | Rate-limit, and stop producing when the queue exceeds a threshold | everywhere |
| INT-15 | P1 | Mismatched encoding/timezone between systems | Non-ASCII text is garbled; times shift by the UTC offset (e.g. 7 hours) | Make UTF-8 and UTC (or an explicit offset) the interface standard | everywhere |
| INT-16 | P1 | Deciding from a replica whose staleness the reader cannot see | A reconciler reads a periodically refreshed table; when the replica falls behind it never sees new records and **never reconciles them**. Measured: the replica lagged the source by 17.7% (744 documents, 612 caught up), so our side's status stayed wrong with no signal at all. (Close to CACHE-01 but a different angle: that one is no cache invalidation plan, this one is the reader not seeing freshness) | A replica must carry its freshness (last refresh time or a watermark) and readers must check it before use. Reconciliation needs a fallback to read the real source when items stay pending past a threshold. Measure the source-to-replica gap and alert on it | everywhere |

---

## JOB — Scheduled and batch jobs (13)

| ID | P | Hell | Symptom | Rule instead | Applies to |
|---|---|---|---|---|---|
| JOB-01 | P2 | Jobs scheduled on a personal machine, or tied to one person's account | That person leaves and the job stops. It still happens on a central scheduler if the job's owner/run-as is an employee account: the account is disabled and the job stops while the scheduler still lists it (real example: 7 SQL Agent jobs tied to the logins of 3 people) | Use a central scheduler that lives in infra and in the repo. Owner/run-as must be a service account or system role, never a person. Check with a query listing jobs whose owner is not on the service-account list | everywhere |
| JOB-02 | P1 | Jobs that do not record runs and results | Nobody knows whether it ran | Record start, end, item count and outcome on every run | everywhere |
| JOB-03 | P1 | Overlapping job runs | Duplicated or colliding data | A lease-based lock to prevent overlap | everywhere |
| JOB-04 | P2 | Jobs that cannot resume | Fails at minute 50 and must restart from zero | Batch it with a remembered checkpoint | everywhere |
| JOB-05 | P1 | Non-idempotent jobs | A re-run doubles totals. A hard-to-see form: a job that tops up a reserve pool (codes, document numbers, reserved stock) adds a fixed chunk each run without checking what is left; called several times per cycle, the pool silently bloats (real example: topping up 100,000 a day against 20,000 used, until 24 million rows piled up) | Design so a re-run gives the same result. A top-up job must compute "shortfall from target" from what actually remains and add only that, with the target taken from measured peak usage, not a fixed chunk | everywhere |
| JOB-06 | P1 | Jobs that fail silently | At month-end you learn it has not run for 3 weeks | Alert on failure and on "did not run on schedule" | everywhere |
| JOB-07 | P2 | Jobs colliding with backup/maintenance | Unexplained slow nights | One combined schedule visible in one place | everywhere |
| JOB-08 | P2 | Heavy jobs on prod during business hours | Users see slowdowns at the same times every day | Move off-hours, or run on a replica with resource limits | everywhere |
| JOB-09 | P1 | Hard-coded date logic | Assumes 30-day months / month-end is the 30th | Compute from the real calendar, and test February and leap years | everywhere |
| JOB-10 | P2 | Chained jobs with no controller | The first runs late and the next runs on incomplete data | Declare dependencies to the scheduler; do not coordinate by clock time | everywhere |
| JOB-11 | P3 | Jobs for retired systems still running | Waste resources and write junk data | Review the full job list periodically, with owners | everywhere |
| JOB-12 | P2 | Jobs with no timeout | Stuck for 3 days unnoticed | Set a maximum duration; kill and alert when exceeded | everywhere |
| JOB-13 | P2 | Schedule interval shorter than the job's real run time, and trusting the interval | The scheduler already prevents overlap (not JOB-03), so the real cadence becomes "start the next run after the last one ends": configured every 10 seconds, but one run takes 14 minutes 29 seconds. Work arriving just 0.4 seconds after the cursor opens waits a full cycle | Monitor "p95 actual run time / configured interval"; above 1 means the declared interval is a lie. Fix the run time or set the interval to reality; do not let the config number mislead readers | everywhere |

---

## TIME — Dates, money and language (15)

| ID | P | Hell | Symptom | Rule instead | Applies to |
|---|---|---|---|---|---|
| TIME-01 | P1 | Using float for money | Totals off by one cent every month | Decimal, or integers in the minor unit | everywhere |
| TIME-02 | P1 | Rounding done differently in different places | Two reports disagree | Define the rounding rule in one place and share it | everywhere |
| TIME-03 | P1 | Tax computed in several places with different formulas | Screen, receipt and report disagree | One function with tests around it | everywhere |
| TIME-04 | P1 | Storing amounts without a currency | Multi-currency arrives and sums get mixed up | Always store (amount, currency) together | everywhere |
| TIME-05 | P1 | Storing local time with no timezone | Times shift by the UTC offset across systems | Store UTC or carry an offset; convert at display time | everywhere |
| TIME-06 | P1 | Mixing calendar eras in the database (e.g. Buddhist-era and Gregorian years) | Wrong sort order, wrong age calculations | Always store Gregorian; convert at the display layer | everywhere |
| TIME-07 | P1 | Mismatched datetime precision | Records from the last minute of the day go missing | Use `datetime2` and compare with half-open ranges | everywhere |
| TIME-08 | P1 | `BETWEEN` on dates that carry a time | Records after midnight on the last day disappear | Use `>= @from AND < @toPlusOneDay` | everywhere |
| TIME-09 | P2 | Assumptions about DST / leap years | Breaks once a year for no visible reason | Use a timezone-aware time library and test edge cases | everywhere |
| TIME-10 | P2 | Sorting a non-Latin language with the wrong collation | Name lists sort incorrectly | Set a collation that supports the language and test it for real | RDBMS |
| TIME-11 | P1 | Storing non-Latin text in `varchar` | Characters turn into `???` | Use `nvarchar` and UTF-8 end to end | SQL Server |
| TIME-12 | P3 | UI text hard-coded in code | Changing one word needs a deploy | Separate message files, even with only one language today | everywhere |
| TIME-13 | P1 | Date/number formats depend on machine culture | `03/04/2026` parsed with month and day swapped | Specify the format explicitly on every parse/format | everywhere |
| TIME-14 | P1 | Year-based document numbers that collide | The new year reuses old numbers | Design the number format + unique constraint + a race-safe generator | everywhere |
| TIME-15 | P1 | Applying current rates/rules to past records | Editing, reprinting or recalculating last month's document gives different numbers because it picks today's `IsActive=1` row | Rules/rates/prices/taxes/entitlements are stored as time ranges (`valid_from`,`valid_to`) and selected by the *record's date*, not today. An `IsActive` column must never decide a calculation | everywhere |

---

## FILE — Files, reports and exports (12)

| ID | P | Hell | Symptom | Rule instead | Applies to |
|---|---|---|---|---|---|
| FILE-01 | P1 | Reports use different logic from transactions | Report figures do not match the screen | Reports read from the same source the system uses to decide | everywhere |
| FILE-02 | P2 | Excel as the integration layer | Someone downloads and uploads into another system every day | Build a real interface between the two systems | everywhere |
| FILE-03 | P2 | Exports with no ceiling | One click pulls 5 years of data | Limit range and count, or run as a background job | everywhere |
| FILE-04 | P1 | Report templates that reference column indexes | Insert a column and every report shifts | Reference columns by name | everywhere |
| FILE-05 | P2 | Writing files to a network share with the wrong permissions | Works on the dev machine, fails on the server | Grant explicit permissions and check them at startup | everywhere |
| FILE-06 | P1 | Storing uploads on the app server's disk | Scale out and files vanish | Use central storage every instance can reach | everywhere |
| FILE-07 | P3 | File names taken straight from user input | Files overwrite each other, or path traversal | Generate names from IDs and keep the original name as metadata | everywhere |
| FILE-08 | P2 | Temporary files never deleted | Disk full in 8 months | Delete in `finally`, plus a sweeper job for leftovers | everywhere |
| FILE-09 | P1 | Non-ASCII CSV garbled when opened in Excel | Customers complain at every export | Add a BOM, or export xlsx instead | everywhere |
| FILE-10 | P2 | Generating PDFs/reports on the request thread | The user waits, then times out | Run as a background job and notify with a link | everywhere |
| FILE-11 | P3 | No retention policy for attachments | Storage grows without end | Set a lifetime and a way to move to archive | everywhere |
| FILE-12 | P1 | A report users copy and edit becomes the master copy | Figures used in meetings do not match the system | Make the system answer the question they had to edit for, then stop sending raw files | everywhere |

---

## SSOT — Consolidation and deleting the old (18)

> This category is the core of all refactoring work: **build C, then you must delete A and B.**
> The deliverable is the old code that disappears, not the new code added. An unclosed loop is debt still accruing interest.

| ID | P | Hell | Symptom | Rule instead | Applies to |
|---|---|---|---|---|---|
| SSOT-01 | P3 | Building C without deleting A/B | There were two places, now there are three, and the new one is often the one nobody actually uses. A smaller form is file-level: a new component or page file written as a replacement while the old file stays, along with its tests, route and docs | The work is not done until A and B are deleted. If it cannot close this round, add a line to `CONSOLIDATIONS.yaml` with an owner and a deletion date. Deletion includes everything attached to A and B: imports/exports, routes and registrations, their tests, config, and docs that mention them | everywhere |
| SSOT-02 | P1 | Building C without proving A ≡ B | Differences surface halfway through the migration and the effort is abandoned | Prove equivalence with real data / a decision table before writing C, not after | everywhere |
| SSOT-03 | P3 | A C that takes a flag to cover every case | `@ActionType`/`mode` returns under a new name: the next God SP | Merge only what has the same *meaning*. If behaviour differs, split cleanly and share only what is truly the same | everywhere |
| SSOT-04 | P3 | Not knowing who calls A/B | Migration drifts on without knowing how many call sites remain, so it never ends | Build a complete caller inventory before starting, and use "callers remaining" as the single progress metric | everywhere |
| SSOT-05 | P3 | A/B become permanent wrappers | A shell layer that forwards to C, still there two years later | A shell gets an expiry date the day it is created, plus a visible count of remaining callers | everywhere |
| SSOT-06 | P3 | No owner for closing the loop | Anyone can build C, nobody is responsible for deleting | Whoever builds C is responsible for deleting A/B, named in the registry | everywhere |
| SSOT-07 | P3 | "Consolidation" work that adds net lines | Called a refactor, but the system got bigger | Consolidation must end with a negative net line count; if positive, justify it in the PR | everywhere |
| SSOT-08 | P3 | Afraid to delete for lack of evidence | Everyone knows it should go but nobody dares, so it stays | Add counters/logs to A and B, wait one full business cycle, and delete if the count is zero | everywhere |
| SSOT-09 | P2 | Migrating all callers at once | A PR too big to review that goes stale and conflicts with other work | Migrate group by group with Mikado; each chunk reviewable in one sitting | everywhere |
| SSOT-10 | P2 | A C loop past its deadline | "Migrating" status, 8 months old | Past the deletion date, choose immediately: finish the deletion, or abandon and delete C. Never leave it pending | everywhere |
| SSOT-11 | P3 | Abandoning midway and keeping C | A free third copy that nobody uses | The moment you stop, delete C; never keep it "just in case" | everywhere |
| SSOT-12 | P3 | Putting C in the wrong layer | Some callers cannot reach it, so they copy again and it becomes D | Before writing C, verify every existing caller group can actually reach that location | everywhere |
| SSOT-13 | P1 | Consolidating code but not data | The logic lives in one place but still reads two tables that disagree | A single source of logic must come with a plan to consolidate the data source, or there is no single source yet | everywhere |
| SSOT-14 | P3 | Not recording why something was or was not merged | Six months later someone splits it again for a reason already rejected | Write an ADR every time you declare a single source, including decisions *not* to merge | everywhere |
| SSOT-15 | P1 | SSOT declared but the old write path still open | People still insert into A directly, and the data forks again | Close the old write path with enforceable permissions/constraints/deprecation, not with a meeting agreement | everywhere |
| SSOT-16 | P1 | Switching over to C without ever comparing results | C produces different results and users report it | Run in shadow: let C compute in parallel and compare against the old path on real data until stable | everywhere |
| SSOT-17 | P3 | Naming C as a new version | `CalcTotalV2`, `_New`, `_Final`, and eventually V3 | Name by what the work means; the new one needs no number because the old one will disappear | everywhere |
| SSOT-18 | P3 | Closing the loop but not the door | Three months later someone writes the same logic again | After deleting A/B, add an automated check or a signpost so the next person finds C first | everywhere |

---

## LEG — Legacy and refactoring (16)

| ID | P | Hell | Symptom | Rule instead | Applies to |
|---|---|---|---|---|---|
| LEG-01 | P3 | Rewriting the whole system at once | Two years in and it still has not caught up with the old one | Strangler: move one used part at a time, with deadlines | everywhere |
| LEG-02 | P2 | Refactoring without a safety net | Existing behaviour breaks unnoticed | Characterization tests or comparison against real data, every time | everywhere |
| LEG-03 | P1 | Deleting code that "looks unused" | Actually used once a month at period close | Add telemetry to see real calls for at least one business cycle before deleting | everywhere |
| LEG-04 | P3 | A strangler that never finishes | Old and new systems coexist permanently | Every migrated part has an announced shutdown date for the old one | everywhere |
| LEG-05 | P1 | Building the new thing without moving users | Two systems with data that disagrees | The user migration plan is part of the work, not a back-office afterthought | everywhere |
| LEG-06 | P2 | Refactoring and adding a feature in one commit | Impossible to tell which caused the breakage | Separate commits: structure-only change first, then add behaviour | everywhere |
| LEG-07 | P2 | Hyrum's Law | Someone depends on a side behaviour (even a bug) that we fix | Before changing, check who depends on it and announce in advance | everywhere |
| LEG-08 | P3 | No ADRs | Six months later nobody knows why it was done this way | Every hard-to-reverse decision gets a short one-page ADR | everywhere |
| LEG-09 | P2 | Cutting the old thing off with no transition period | Neighbouring systems break at the same time | Announce deprecation, then coexist, then shut down, with clear dates | everywhere |
| LEG-10 | P3 | Ownerless code nobody dares touch | Everyone avoids it until someone writes a replacement on top | Assign an owner, then invest in tests around that area first | everywhere |
| LEG-11 | P3 | "Do not modify" comments with no reason | Newcomers do not know what the fear is | Write the reason and the conditions under which it may change | everywhere |
| LEG-12 | P3 | No inventory of what exists | Nobody knows how many SPs there are or who calls them | Inventory SPs/endpoints/jobs with callers and frequency | everywhere |
| LEG-13 | P3 | Dead features that still need maintenance | Every release tests things nobody uses | Measure real usage, then shut down with an announcement | everywhere |
| LEG-14 | P3 | Not knowing which code humans wrote and which AI wrote | Every line trusted equally despite different risk | Tag provenance at creation, and review AI-generated code more strictly | everywhere |
| LEG-15 | P3 | No fitness functions | Quality erodes bit by bit unnoticed | Put metrics in CI (dependency depth, SP count, max file size) and forbid regressions. **Count each axis separately, never one combined total**, because a worsening axis can hide behind an improving one | everywhere |
| LEG-16 | P1 | Searching for copies of a rule by *name* | A rule owner has been declared, but renamed copies remain, so they are not found and the fix is incomplete | Search by the **shape of the rule**, not its name: constants and numeric thresholds, sets of statuses that appear together, the same CASE/IF structure, date boundaries, calculation formulas, sets of tables touched together. Then confirm with output on real data | everywhere |

---

## TEAM — People and process (16)

| ID | P | Hell | Symptom | Rule instead | Applies to |
|---|---|---|---|---|---|
| TEAM-01 | P3 | Bus factor = 1 | One person knows the whole system | Write the knowledge into the repo and rotate people through the code | everywhere |
| TEAM-02 | P3 | Knowledge lives in people's heads | You can only ask; you cannot look it up | Any answer given more than twice gets written down | everywhere |
| TEAM-03 | P2 | Work arrives by chat or word of mouth | Nobody knows how much is pending; no record when questioned | All work, however small, enters through one channel with a ticket | everywhere |
| TEAM-04 | P3 | No definition of "done" | Every delivery comes back for rework | A definition of done that includes tests, docs and deployment | everywhere |
| TEAM-05 | P3 | Requirements change without a record | Later arguments over what was agreed | Write a summary after every discussion, even two lines | everywhere |
| TEAM-06 | P3 | No review, or rubber-stamp LGTM review | The same bugs keep getting through | Review with a checklist; reviewers must read the logic, not just the style | everywhere |
| TEAM-07 | P3 | Reviews argue only about formatting | 30 comments on whitespace, 0 on logic | Let tools handle formatting; review only what a machine cannot | everywhere |
| TEAM-08 | P3 | Stale documentation | Reading it misleads more than not reading it | Keep docs next to the code and update them in the same commit, or delete them | everywhere |
| TEAM-09 | P3 | No onboarding docs | A new hire needs two months to become productive | A README that gets you to "runs locally and I changed something" on day one | everywhere |
| TEAM-10 | P3 | Estimates become deadlines | Every rush creates debt | Separate estimates from commitments and communicate the uncertainty range | everywhere |
| TEAM-11 | P3 | Everything is equally urgent | Nothing actually gets finished | Prioritise with explicit trade-offs and a single decision-maker | everywhere |
| TEAM-12 | P2 | No escalation path for incidents | It breaks at 2 a.m. and nobody answers | An escalation order and runbooks that someone who did not build the system can follow | everywhere |
| TEAM-13 | P3 | Blameful postmortems | People hide problems instead of reporting them | Analyse the system and process, not the individual | everywhere |
| TEAM-14 | P3 | Tech debt is never scheduled | Everyone knows it exists; nobody ever gets to it | A debt register plus formally allocated time each cycle | everywhere |
| TEAM-15 | P3 | Conventions not enforced | Everyone writes differently in the same system | Write the rules down and let tools enforce them, not memory | everywhere |
| TEAM-16 | P3 | No owner per module | Cross-team problems that nobody picks up | Declare the owner of each area in a checkable file | everywhere |

---

## AI — Agent-generated code (21)

| ID | P | Hell | Symptom | Rule instead | Applies to |
|---|---|---|---|---|---|
| AI-01 | P3 | Agent creates new things instead of fixing existing ones | SP/file count grows every session | Force a search for existing code first, and require a reason for anything new | everywhere |
| AI-02 | P1 | Bypass permissions left on | DDL or data deletion reaches production | Scope permissions to the workspace; production always needs human approval | everywhere |
| AI-03 | P3 | Duplicate helpers rewritten by the agent every time | Six versions of a date-conversion function | Maintain an index of existing utilities and have the agent read it before writing | everywhere |
| AI-04 | P3 | Over-engineering nobody asked for | Four layers of abstraction for a one-off task | Walk the ponytail ladder before writing anything | everywhere |
| AI-05 | P2 | Code that looks good but was never run | Passes review, breaks on first use. For visually judged output (screens, PDFs, print reports): generated but never opened; text overflows its box, diacritics float, page breaks land wrong | End-to-end run evidence before calling it done. Output meant for people must be rendered and actually looked at; code that ran to completion is not evidence it looks right | everywhere |
| AI-06 | P3 | Agent invents business rules | Rules nobody ever agreed to are buried in code | Every rule cites a source (person, document, real data); if there is none, ask, do not guess | everywhere |
| AI-07 | P1 | Docs/comments that do not match the code | The agent described what it intended, not what it wrote | Check comments against code in review, or generate them from the real code | everywhere |
| AI-08 | P3 | Tests written to pass the agent's own code | They only confirm the code does what it does | Tests come from requirements or real data examples, not from the code | everywhere |
| AI-09 | P3 | Constraints forgotten after context compaction | The second half of the work contradicts what was agreed at the start | Keep constraints in a file in the project and re-read it before each phase | everywhere |
| AI-10 | P3 | Endless planning, no execution | Three pages of plan, zero lines of code | Cap planning rounds, then require something that runs | everywhere |
| AI-11 | P3 | No label of who wrote it | Code risk cannot be assessed | Record provenance in the commit or comment and review by risk level | everywhere |
| AI-12 | P3 | Fixing symptoms instead of causes | Wrap it in try/catch and call it fixed | You must be able to explain the root cause before closing the task | everywhere |
| AI-13 | P2 | Deleting/skipping failing tests instead of fixing code | The suite turns green for no reason. Subtler forms: loosening assertions, changing expected values to match what the code returns, bulk-updating snapshots without reading the diff, or mocking the unit under test | Do not edit test files in a bug-fix commit unless the reason is stated. Assertion count and strength may not drop without naming the changed requirement and its source | everywhere |
| AI-14 | P2 | Tuning thresholds/config to make tests pass | Criteria slowly loosen until they mean nothing | Thresholds change only with separate human approval | everywhere |
| AI-15 | P1 | Several agents editing the same file at once | Work overwrites work and vanishes silently | Partition scope per session/worktree; no overlapping areas | everywhere |
| AI-16 | P3 | Different style every session | One module looks like five people wrote it | Put the rules in the agent's instruction file and enforce with a formatter | everywhere |
| AI-17 | P3 | Agent installs new dependencies on its own | Libraries appear without anyone knowing | New dependencies need approval and a reason in the PR | everywhere |
| AI-18 | P1 | Agent writes a migration and runs it on production | Schema changes with nobody checking | Every migration is read and approved by a human before it runs outside a dev machine | everywhere |
| AI-19 | P3 | Evidence from source, stated as if observed | Reads code in git and concludes "the system works like this", while prod may run another SP version, an unmerged hotfix, or have the feature flagged off | Tag every claim about system behaviour with its evidence level `PROD > DB > TEST > HISTORY > SOURCE > ASSUMED`; never say "the system does this" about anything below DB | everywhere |
| AI-20 | P3 | Agent work leftovers leak into the repo | One-off fix scripts, debug files, `.bak` files, `_old` copies, planning notes and screenshots get added with the real work; the repo grows with things nobody calls and nobody dares delete | Before delivering, run `git status` and go through untracked files one by one: each is a deliverable or gets deleted. Never add a whole folder; create scratch files outside the repo from the start | everywhere |
| AI-21 | P2 | Code that knows the tests | The function is correct only for the test inputs: an `if` catching test values, a constant that matches the expected value, or a check for test mode. The suite is green while other inputs are still wrong | Production code must never reference test values, names or environments. Before closing, feed at least one input the tests do not use and compare against a value computed from the rule; if only test values pass, it is not fixed | everywhere |

---

## FE — Frontend (15)

| ID | P | Hell | Symptom | Rule instead | Applies to |
|---|---|---|---|---|---|
| FE-01 | P3 | Business logic in components | The same rule lives in both the UI and the backend | Rules live in the backend; the UI only displays and does basic validation | web |
| FE-02 | P3 | Fetch calls scattered across components | Nobody knows how many requests a page makes | Centralise in one data layer that handles cache/retry | web |
| FE-03 | P2 | State duplicated between store and local | Change it in one place, the other does not update | One owner of state per piece of data | web |
| FE-04 | P2 | Effects that trigger each other | Render loops slow the browser | Derive values directly from state instead of syncing through effects | web |
| FE-05 | P2 | No loading/error states | A blank page that says nothing | Every data fetch always has three states | web |
| FE-06 | P1 | Optimistic UI with no rollback | The screen says success but the server rejected it | Every optimistic update has a way back and tells the user | web |
| FE-07 | P1 | Validation on the client only | Calling the API directly lets dirty data in | Re-validate on the server with the same schema | web |
| FE-08 | P2 | Rendering ten thousand rows at once | Scrolling freezes | Virtualisation plus server-side paging | web |
| FE-09 | P3 | Hard-coded colours/spacing/text in every file | A theme change means touching 200 files | Design tokens in one place | web |
| FE-10 | P3 | Props typed as `any` | Changing props triggers no warnings | Declare full types and derive them from the API schema | web |
| FE-11 | P2 | z-index wars | Values creep up to 99999 | Define depth layers as named constants | web |
| FE-12 | P3 | Not keyboard accessible | Warehouse users with barcode scanners cannot work | Use semantically correct elements and test tab flow | web |
| FE-13 | P3 | Importing whole libraries | Bundle larger than needed | Import only what you use and check bundle size in CI | web |
| FE-14 | P2 | `console.log` left in production | Internal data shows up in devtools | Strip at build time and forbid by lint | web |
| FE-15 | P2 | No error boundary | One component fails and the whole page goes blank | Boundaries at page level and around key sections | web |

---

## TYPE — Data types and implicit conversion (10)

| ID | P | Hell | Symptom | Rule instead | Applies to |
|---|---|---|---|---|---|
| TYPE-01 | P1 | Math function returns the type of its first argument | Raising an integer base returns an integer, so compound rates go wrong across the whole table unnoticed | Always cast the first argument to decimal when the result involves money or rates, with a test that checks the decimals | RDBMS |
| TYPE-02 | P3 | Integer division | A ratio comes out as 0 or 1 for the whole column | Cast the dividend to decimal before dividing whenever the result is not a count | RDBMS |
| TYPE-03 | P1 | Decimal precision truncated by engine rules | After several multiplications and divisions, decimals disappear along the way | Declare the precision of intermediate expressions yourself; do not let the engine choose | RDBMS |
| TYPE-04 | P1 | Round-then-sum mixed with sum-then-round | Two reports differ by a few cents, every month | Define the rounding point once as a domain rule and have every caller use the same function | everywhere |
| TYPE-05 | P1 | Comparing floats with equals | The condition is never true although the values look equal on screen | Never use floats for values compared for equality; use decimal or compare within a declared tolerance | everywhere |
| TYPE-06 | P1 | Silent multiplication overflow | Results turn negative or bizarre as data grows | Cast to a large enough type before multiplying, with a test using values near the type's upper bound | everywhere |
| TYPE-07 | P3 | Dates parsed by session language or date format | 03/04 is read as a different day on different machines | Always pass dates in ISO format and set the date format explicitly in hand-run scripts | RDBMS |
| TYPE-08 | P1 | Conversions that silently truncate | Text longer than the column is cut off with no error | Use a conversion that can fail and check the result, or declare enough width, with a test using the longest value the business accepts | everywhere |
| TYPE-09 | P1 | App-side parameter type does not match the column | Values convert back and forth and lose precision | Give parameters the column's exact type and precision, with a round-trip test (value in equals value out) | everywhere |
| TYPE-10 | P1 | Values with units added across units | Adding piece counts to weights, or money in different currencies, with no warning | Create dedicated types for unit-bearing values so cross-unit addition fails to compile or throws | everywhere |

---

## AGG — Aggregating over a set that does not match the question (8)

| ID | P | Hell | Symptom | Rule instead | Applies to |
|---|---|---|---|---|---|
| AGG-01 | P1 | MAX or TOP 1 over a set mixing row types | The maximum comes from a row type that should not count, e.g. reference documents mixed with real line items | Always filter the type explicitly in WHERE before aggregating; never hope MAX picks the right row | RDBMS |
| AGG-02 | P1 | GROUP BY a key that is not unique for the question asked | One value per work order although a work order has several owners; the rest vanish silently | Prove the key really has one value, then choose the key that matches the unit of the business question | RDBMS |
| AGG-03 | P1 | SUM after a join that multiplies rows | Totals inflate by a multiple when child tables have several rows | Aggregate before joining, or use EXISTS or APPLY, with a test that checks the total against a single source | RDBMS |
| AGG-04 | P1 | Average of averages | The overall average differs from one computed on raw data because groups have unequal weight | Divide the sum by the sum of counts; do not average averages | everywhere |
| AGG-05 | P1 | TOP 1 with a non-deterministic ORDER BY | Results change between runs because several rows tie on the sort key | ORDER BY must always be decisive; add secondary keys until ties are impossible | RDBMS |
| AGG-06 | P1 | Combining two overlapping sources | Items present in both sources are double-counted; found at reconciliation | Define which source owns which rows, remove the overlap before combining, and test with genuinely overlapping data | RDBMS |
| AGG-07 | P3 | COUNT(*) and COUNT(column) used interchangeably | Numbers differ when NULLs exist and nobody knows which one was wanted | State the intent in the result column name and test with NULLs in the data set | everywhere |
| AGG-08 | P1 | MIN or MAX over strings holding numbers or dates | 9 is greater than 10 because of string comparison | Convert to the real type before comparing, or fix the schema to store the right type | RDBMS |

---

## MEAS — Measurements you cannot trust (11)

| ID | P | Hell | Symptom | Rule instead | Applies to |
|---|---|---|---|---|---|
| MEAS-01 | P2 | Harness configured differently from production | Measuring with a client whose SET options differ from the real one shows broken plans or full scans that never happen in prod | Measure with the same client and session settings the real app uses, and record the SET options with every result | RDBMS |
| MEAS-02 | P2 | Statistics tied to an object's version | Altering an SP wipes its statistics; before/after comparison becomes impossible | Keep baselines under identifiers not tied to object version, e.g. query hash or plan hash, and export them out of the system that gets cleared | RDBMS |
| MEAS-03 | P2 | Measuring on data of a different size from production | Dev has a thousand rows, prod twenty million, and someone concludes it is fast enough | Every measurement states the row count and data range used; if it differs from prod by more than an order of magnitude, it has not been measured | everywhere |
| MEAS-04 | P2 | Before/after from different time windows | Before measured in the morning, after late at night, and the speed-up credited to the code change | Compare within the same load window, or run side by side on the same traffic | everywhere |
| MEAS-05 | P2 | Drawing conclusions from estimated plans | The plan numbers look great but the real run is slow because estimates are off by multiples | Always use actual execution plans, and compare estimated vs actual row counts before trusting anything in the plan | RDBMS |
| MEAS-06 | P2 | One run, then a conclusion | Numbers change every run, but the best one was already reported | Run at least three times, report the median, and state whether the cache was warm or cold | everywhere |
| MEAS-07 | P2 | The measurement changes what it measures | Turning on capture-everything tracing in prod slows the system down by itself | Measure the tool's overhead before using it in prod and choose the least intrusive method that still answers the question | everywhere |
| MEAS-08 | P1 | Measuring session uses a different time zone or locale from prod | Date-range queries return a different set and someone concludes data is missing | Set time zone and date format explicitly to match prod in the measuring script; do not rely on machine defaults | everywhere |
| MEAS-09 | P2 | Results without metadata | Nobody knows who measured, with which tool version, on which machine; cannot be re-checked | Every result set carries time, tool, version, machine and the exact command run, stored with the numbers | everywhere |
| MEAS-10 | P3 | No baseline before the change | Only after-change numbers exist, then arguments over whether it improved | Always capture a baseline before touching code; without one, do not claim it is faster | everywhere |
| MEAS-11 | P1 | Reading a number without knowing which population it averages | A single number is read as the whole system although it comes from a narrower population: one cache's or one instance's stats read as the whole service, pre-aggregated values read as raw. One system can show numbers several times apart at once, none of them wrong, and decision-makers pick the narrowest one to roll back something that was not broken. ⚠️ The unweighted average-of-averages case is `AGG-04`; this entry covers population labelling, not the aggregation formula | Every number must answer **whose average, how many samples, which window** before it is compared. Before/after must come from the same source and method; comparing two sources compares two populations. Before judging a value bad, look at the distribution before the change, not one value after it. Wrong aggregation formulas belong to `AGG-04` | everywhere |

---

## REG — Registries that must be updated together (8)

| ID | P | Hell | Symptom | Rule instead | Applies to |
|---|---|---|---|---|---|
| REG-01 | P2 | New route added, front-layer registry forgotten | The UI call is rejected before reaching the handler although the handler code is correct | Generate the registry from the same source that declares routes, or have a test that hits every route once | everywhere |
| REG-02 | P2 | New permission added but not bound to any role | Nobody can reach the new feature, or worse, everyone can | One place owns the permission list, everything else is generated from it, with a test that every permission has a role | everywhere |
| REG-03 | P2 | New status value in code but not in the lookup table | New rows show blank or raw codes on screen | New values go into both code and lookup table in the same commit, via a re-runnable migration | everywhere |
| REG-04 | P2 | Incomplete dependency registration | Fails only at runtime, on a path nobody has called yet | A build-time test that resolves the dependencies of every endpoint, instead of waiting for users to find it | everywhere |
| REG-05 | P2 | Migration order from a hand-maintained list | A file added but not listed is skipped silently | Order comes from the file name or file content, with a check that every file has run | RDBMS |
| REG-06 | P2 | Registry deployed separately from code | Code goes out first, registry later; things break in between | Ship the registry in the same commit and artifact as the code, or check compatibility at startup and stop on mismatch | everywhere |
| REG-07 | P3 | Hand-written registry nobody checks | The file and reality have diverged for months unnoticed | Make it generated; if that is truly impossible, a test compares the list with reality on every build | everywhere |
| REG-08 | P2 | New flag without a default in every environment | Works in dev, missing in prod because prod's config file lacks the key | Every flag has a safe default in code, and startup reports the values actually in use | everywhere |

---

## TOOL — Tool defaults that hurt you (11)

| ID | P | Hell | Symptom | Rule instead | Applies to |
|---|---|---|---|---|---|
| TOOL-01 | P2 | Scripts run files without specifying a codepage | Non-ASCII text (e.g. Thai) becomes mojibake baked permanently into objects; cannot be repaired later because the original is gone | Every command that runs a file states its encoding explicitly, and the smoke test set includes a file with non-ASCII text | everywhere |
| TOOL-02 | P2 | Deploy overwrites the target's config files | Settings on the real machine vanish on every deploy and the system will not start | If config is meant to ship with the artifact, write an ADR saying so and who owns it; if not, exclude it from publish and move environment-specific values outside the artifact | everywhere |
| TOOL-03 | P2 | Installing dependencies while a process holds the files | Half-broken install on systems with file locking, followed by random symptoms nobody can trace | Always stop processes holding the files before installing, and have CI install into a clean folder every time | everywhere |
| TOOL-04 | P1 | Tool reports success when it failed | CI is green but nothing shipped, because the script did not check exit codes or the tool always returns success | Check the exit code of every step and verify the actual result, not just that the command finished | everywhere |
| TOOL-05 | P2 | Source control converts line endings on its own | A script that runs on one machine fails on another with an unreadable error | Pin line endings for executable files in the repo's config file, and have CI run the script on the real target system | everywhere |
| TOOL-06 | P3 | Checker uses a different engine from the one the rules were written for | Rules fail to parse, the runner swallows the error, and the gate passes everything unnoticed | Declare the required engine with the rules, and have CI fail immediately when any pattern is rejected, not skip it | everywhere |
| TOOL-07 | P3 | Editor formatter saves files differently from the repo | Diffs full of unintended lines make real review impossible | A config file every editor reads, kept in the repo, and a format check in CI | everywhere |
| TOOL-08 | P2 | Library default timeouts never set | Some requests hang abnormally long, others are cut too early, and nobody chose either | Set every client's timeout deliberately, with a short reason | everywhere |
| TOOL-09 | P3 | Machine locale changes output that is parsed downstream | A script reading numbers or dates from another tool's output gets wrong values on some machines only | Pin the locale in the script, or request locale-independent output such as JSON | everywhere |
| TOOL-10 | P2 | Generated files mixed with hand-edited files | Regeneration wipes manual edits, or people edit files that will be overwritten next run | Separate generated files clearly, add a do-not-edit header, and have CI check that regeneration produces no diff | everywhere |
| TOOL-11 | P2 | Job queue / background job runner keeps failed jobs forever by default | The queue database grows until the disk fills, often the same disk as the main database. Succeeded jobs expire, failed ones never do, and every downstream outage makes dozens of retries per job write state en masse (real case: Hangfire kept 2.86 million failed jobs, 557 million state rows, a 655 GB database) | When adopting it, deliberately set a failed-job expiry (e.g. 14–30 days) and a retry cap per job type, with reasons. Measure queue database size alongside disk space and alert on it | everywhere |
---

## MOBILE — Mobile apps that work offline (13)

| ID | P | Hell | Symptom | Rule instead | Applies to |
|---|---|---|---|---|---|
| MOBILE-01 | P1 | Offline queue kept in memory | The user saves while offline, the OS kills the app in the background, and the whole queue is lost unnoticed; the user believes it saved because the screen went green | The queue lives on device storage (SQLite/file) and is written successfully *before* telling the user it is saved; nothing counts as sent until the server acknowledges it | mobile |
| MOBILE-02 | P1 | Idempotency key created at send time, not at tap time | The connection drops mid-request, the app resends with a new key, the server sees two records and charges twice | Create the idempotency key the moment the user taps, store it in the queue with the job, and reuse it on every resend, even after the app is killed and reopened | mobile |
| MOBILE-03 | P1 | "Has signal" used as proof of delivery | The device joins Wi-Fi with no internet route, the app thinks it is online and drops jobs from the queue; data is lost silently | The only proof is a server response; remove a job from the queue only after confirmation. Connectivity status decides only whether to *try* | mobile |
| MOBILE-04 | P1 | Ordering events by device time | The device clock is off or user-set, later work gets an earlier timestamp, and after sync old data overwrites new | Order comes from the server (sequence number or server timestamp). Device time may be shown but never decides what came first | mobile |
| MOBILE-05 | P1 | Last-write-wins on quantities or money | Two devices edit a quantity to different values, the later sync overwrites the first, and the amount disappears without anyone seeing it existed | Quantity and money fields change by delta (add/subtract) or with a version check that rejects mismatches; never let the latest value overwrite the whole thing | mobile |
| MOBILE-06 | P2 | Conflicts detected but silently resolved | The system picks a side and moves on; the user who lost data never learns what they entered | Record both sides of every conflict, and when business rules cannot decide, show it to a person; never let the program guess without a trace | mobile |
| MOBILE-07 | P2 | No parking place for permanently failed jobs | Jobs the server permanently rejects (validation failures) retry forever, draining battery and blocking jobs that could still go through | Separate retryable from non-retryable failures; move non-retryable ones to a dead-letter area with the reason, and let people see that something is stuck | mobile |
| MOBILE-08 | P2 | Sending whole tables on every sync | Users in weak-signal areas never finish syncing, and data costs balloon | Send only changes, using a server-issued checkpoint, and make interrupted syncs resume from where they stopped | mobile |
| MOBILE-09 | P1 | Reading barcode scanner input without waiting for the terminator | The scanner types like a keyboard; reading character by character yields a half code that happens to be another item's prefix | Read the value as a whole by waiting for the line terminator, and validate length and format before use; never act on an incomplete value | mobile |
| MOBILE-10 | P2 | No resumption after the app is suspended or killed | The OS suspends the app mid-sync; on reopen the job starts over or repeats completed parts | Every long job persists its progress to disk and resumes from there; test by actually killing the app mid-job | mobile |
| MOBILE-11 | P2 | Different app versions talk to the same contract with no gate | Users who have not updated send old-format data; the server misreads it and stores wrong values silently | Every request states the app version and contract version; the server rejects unsupported versions with a message telling the user to update | mobile |
| MOBILE-12 | P1 | Tokens or personal data in plain app storage | A lost or rooted device exposes the data immediately, and nobody knows it leaked | Secrets go in OS-encrypted secure storage; personal data not needed on the device is deleted when the task ends, and everything is wiped on logout | mobile |
| MOBILE-13 | P3 | Testing only the happy path | Offline bugs live in ordering, resends and interleaved events, which happy-path tests never hit | At least one test set per write path that deliberately reorders, resends, cuts the network mid-request, and kills the app mid-job | mobile |

## ML — Models that are wrong without anyone noticing (13)

| ID | P | Hell | Symptom | Rule instead | Applies to |
|---|---|---|---|---|---|
| ML-01 | P1 | Features leak future data into training | Suspiciously good test scores that drop immediately in production, because values the model saw in training do not exist yet at prediction time | Every feature must answer whether its value exists at the moment of prediction; if not, drop it. Validate with time-based splits, not random rows | ML |
| ML-02 | P1 | Random row split on data with time or group structure | Rows from the same customer or period land on both sides, so the model has effectively seen the answers | Split along the axis that separates reality: by time when predicting the future, by group when rows are not independent; record the reason with the results | ML |
| ML-03 | P1 | Training preprocessing differs from serving | Production inputs are on a different scale or meaning from training; outputs are wrong with no error at all | One preprocessing code path called by both, with a test that feeds the same row through both paths and compares the values | ML |
| ML-04 | P1 | Arbitrary decision threshold | 0.5 is used because it is the default, not because both error types cost the same; when class balance shifts the old threshold is silently wrong | Derive the threshold from the written-down numeric cost of each error type and recompute it on every retrain; never hard-code it | ML |
| ML-05 | P2 | No monitoring of input drift from training | The model degrades for months with no signal; found only when someone complains | Store training feature distributions as a baseline, compare against live data on a schedule, with thresholds that trigger alerts, not just a dashboard | ML |
| ML-06 | P2 | Experiments cannot be reproduced | Six months later nobody can say what the deployed model was trained on, or roll back | Bind data version, preprocessing code, parameters and random seeds to each released model so the training set can be rebuilt | ML |
| ML-07 | P2 | A single metric on imbalanced data | 97% accuracy sounds good, but always guessing "no" also scores 97% | Choose metrics from what the business cannot afford to lose, and always report them next to the simplest baseline | ML |
| ML-08 | P3 | No simple baseline to compare against | Nobody knows whether the model beats a three-line if-else, so nobody dares retire it | Every task has a non-ML baseline reported alongside every time; if the model does not clearly win, use the simpler one | ML |
| ML-09 | P1 | Retraining on data selected by the same model | The model sees only cases it approved, so its errors are confirmed and amplified each round | Keep outcomes for cases the model rejected, or randomly let some through outside the rule to keep the other side of the data, and document how the training set was selected | ML |
| ML-10 | P2 | No way to switch the model off and fall back to the old rule | The model goes haywire at 3 a.m. and nobody can stop it short of shutting the whole system | A switch that falls back to the old rule or a safe value within a minute, with the switch tested for real before launch | ML |
| ML-11 | P1 | Personal data in the training set | Names, phone numbers or ID numbers become part of the model, are extractable, and cannot be removed later | Always remove or replace identifying data before it enters the training set, with a list of fields checked and what was removed, and keep evidence of the check | ML |
| ML-12 | P2 | Model outcomes affecting people with no explanation and no appeal | Users are rejected and nobody can say why or offer a way to contest | Store a readable reason with every outcome that affects a person, and provide a path for human review | ML |
| ML-13 | P2 | Unknown which model version produced each result | When a result is wrong, nobody can trace which model caused it or verify a fix hit the right spot | Record model version and feature-set version with every result written to the system | ML |

## PDPA — Personal data held without a lawful basis (PDPA, GDPR) (10)

> This category is an engineering list, **not legal advice**: it states what a system must have in order
> to comply, not an interpretation of the law. Always let legal counsel decide the actual scope.
>
> References: Thailand's Personal Data Protection Act B.E. 2562 (2019) and the notifications of its
> Personal Data Protection Committee: act text <https://www.pdpc.or.th/1540/> · risk assessment and
> breach notification guide <https://www.pdpc.or.th/pdpc-book/> · Royal Gazette notification
> <https://www.ratchakitcha.soc.go.th/DATA/PDF/2565/E/140/T_0028.PDF>. The EU's GDPR sets the same
> engineering obligations (lawful basis, consent, retention, erasure, access, records of processing,
> processors, breach notification, special categories, purpose limitation).
>
> **Source of the 72-hour figure in `PDPA-08`:** the Royal Gazette file could not be opened directly (403),
> so it was taken from three consistent secondary sources (IAPP · DLA Piper · Nishimura & Asahi), which cite
> PDPA Section 37(4) and the breach notification rules effective 15 Dec 2022. GDPR Article 33 sets the
> same 72-hour window.
>
> **Re-checked 2026-12-08:** Section 37(4) read from the unofficial English translation published by the
> Ministry of Digital Economy and Society <https://www.mdes.go.th/law/detail/3577> matches `PDPA-08`:
> notify the regulator without delay and, where feasible, within 72 hours of becoming aware, unless the
> breach is unlikely to pose a risk to individuals' rights and freedoms. The Thai text in the Royal Gazette
> and the notification rules have not yet been read.

| ID | P | Hell | Symptom | Rule instead | Applies to |
|---|---|---|---|---|---|
| PDPA-01 | P1 | Collecting personal data with no stated basis for collecting it | When asked why a phone number is stored, nobody can answer, and it cannot be deleted later because other systems already reference it | Every personal-data field carries a line stating its lawful basis and purpose; if you cannot write one, do not collect it, and remove it from the input screen | PII |
| PDPA-02 | P1 | Bundled or pre-ticked consent | Users accept everything to keep using the service, with marketing use mixed in, so the consent cannot be relied on in a dispute | Separate consent per purpose, unticked by default, with non-essential items refusable without losing core service; record which text version was accepted and when | PII |
| PDPA-03 | P2 | No retention period tied to purpose | Data from work that ended five years ago is all still there, because nobody dares delete it and nothing says how long to keep it | Every data set has a retention period justified by purpose or accounting/legal requirement, and a job that actually deletes or anonymises it when due | PII |
| PDPA-04 | P1 | Erasure requests do not reach every copy | Deleted from the main table but still in backups, logs, report caches and test copies; the data subject is told it is deleted while it still exists | Inventory where the data lives and have erasure requests cover every place on that inventory; where immediate deletion is impossible (e.g. backups), state when it expires and prevent it from being restored into use | PII |
| PDPA-05 | P2 | No way for data subjects to access or get a copy of their data | Each request means hand-written queries across systems, taking weeks, with nobody sure it is complete | One path that gathers a person's data from every system, logging who asked, when, and what was sent | PII |
| PDPA-06 | P2 | No record of which systems process personal data for what | Every auditor question or risk assessment starts from zero, with different answers each round | Keep records of processing activities as a file alongside the code, listing data set, purpose, recipients and retention, updated with schema changes | PII |
| PDPA-07 | P1 | Sending data to external systems with no agreement and no record | Customer data flows to a third-party provider through an old integration; nobody knows how long they keep it or who they pass it to | Every destination receiving personal data has an agreement covering use and deletion, and a destination list updated with the code; no new destination without going through that list | PII |
| PDPA-08 | P2 | No rehearsed breach notification procedure | When data actually leaks, the team spends three days working out who decides and whom to tell, while the regulator notification window is 72 hours from discovery | Write down who assesses, who decides, whom to notify within what time, and which breaches also require notifying data subjects; rehearse at least once a year | PII |
| PDPA-09 | P1 | Sensitive data mixed with general data without separate controls | Health or biometric data sits in the same table as names and addresses; anyone with table access sees everything | Separate storage and access rights for sensitive data, and log every read, not just writes | PII |
| PDPA-10 | P1 | Reusing data collected for one purpose for another without notice | A phone number given for delivery updates is used for promotions; the user never knew and cannot opt out of just that use | A new purpose requires notice and fresh consent, or another clearly documented lawful basis, and must be refusable on its own without affecting core service | PII |

## Summary counts

<!-- generated by scripts/build-summary.py — do not edit by hand -->
| Category | Count | Category | Count |
|---|---|---|---|
| ARCH | 21 | TIME | 15 |
| SQL | 34 | FILE | 12 |
| DATA | 26 | SSOT | 18 |
| TXN | 19 | LEG | 16 |
| API | 20 | TEAM | 16 |
| CODE | 27 | AI | 21 |
| CACHE | 12 | FE | 15 |
| ERR | 16 | TYPE | 10 |
| OBS | 14 | AGG | 8 |
| SEC | 21 | MEAS | 11 |
| CFG | 12 | REG | 8 |
| SHIP | 17 | TOOL | 11 |
| TEST | 17 | MOBILE | 13 |
| PERF | 16 | ML | 13 |
| INT | 16 | PDPA | 10 |
| JOB | 13 |  |  |
| **Total** | **498** | **Categories** | **31** |
