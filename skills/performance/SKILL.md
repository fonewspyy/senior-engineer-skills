---
name: performance
description: >
  Performance by design: before writing a path a user waits on, size n now and in two years, name
  the operations users wait on, set a complexity budget per operation, pick the data structures and
  access paths that meet it (hash and B-tree indexes, maps, sets, pagination and cursors, streaming,
  batching instead of N+1, precomputed aggregates with an owner), account for constant factors such
  as network round trips, measure before optimising, and record the budget so a reviewer can check
  it. Load it when designing or reviewing a list, search, report, export, import, batch job or any
  endpoint that reads many rows, when a screen or job is slow, before a peak period, or when someone
  proposes a cache or an optimisation.
license: MIT
---

# performance — decide the cost of an operation before you write it

Most slow systems were not slow on the day they shipped. The list page ran against forty test rows,
the report against one month, the import against a sample file. Two years later n is a hundred
thousand, and an operation that was quietly O(n) per row is now O(n²) on every page load. Fixing it
then means changing the access path, the data structure and often the schema, under load, with real
data in the way.

See principal-engineer § Overrides.

This skill makes the cost a design decision: you state how big n gets, how long the user may wait,
and which structure keeps the operation inside that budget. Then you measure. It is a process; the
individual anti-patterns are in the catalog under `PERF`.

`system-design` decides the shape of the system for its scale. `data-modeling` decides tables and
starting indexes. This skill decides the cost of each operation inside that shape.

---

## Default rules

1. **No hot path without a stated n.** Every operation a user waits on has an expected size now and
   in two years, written down.
2. **Measure before you optimise** (`PERF-13`). A budget tells you what to build; a measurement tells
   you what to fix. Do not tune from a guess.
3. **Fix the access path before adding a layer.** A cache over a bad query hides it (`PERF-14`).
4. **Every unbounded input gets a ceiling** — rows per page, rows per export, request size, time per
   request (`PERF-16`).

---

## Process — seven steps

### 1. Size n, now and in two years

For each entity the operation touches, write three numbers:

```
Entity        Rows now     Rows in 2 years    Growth driver
orders        40 000       600 000            ~800/day, never deleted
order_lines   160 000      2 400 000          ~4 per order
customers     3 000        9 000              signups, slow
```

- Take numbers from production, from `docs/product/quality.md`, or from the business ("how many
  orders a day at peak?"). Mark guesses as guesses.
- Note which tables grow without end (transactions, logs, events) and which stay bounded (branches,
  statuses, users of an internal tool). Bounded n changes what is acceptable.
- Also size the fan-out: lines per document, items per cart, children per parent. An O(n) loop
  inside another O(m) loop is O(n·m), and m is usually the number nobody wrote down.

### 2. Name the operations a user waits on

List the operations where a person or a caller is blocked until the answer arrives, with the wait
they will accept:

| Operation | Who waits | Acceptable wait | Frequency |
|---|---|---|---|
| Open order list (page 1) | Counter staff | < 300 ms server time | Hundreds/hour |
| Look up product by barcode | Scanner user | < 100 ms | Thousands/hour |
| Month-end sales report | Accountant | < 5 s, or background | A few/month |
| Year export | Accountant | Background; notify when ready | Rare |

Separate interactive operations from background ones early. An operation nobody waits on can be
slow; it still needs a ceiling and must not take the database away from those who do (`PERF-06`,
`PERF-07`).

### 3. Set a complexity budget per operation

For each operation, state its budget in terms of the n from step 1:

- **O(1)** — fetch by key. Needs a hash map in memory or a unique/primary-key index in the database.
- **O(log n)** — find, range or sort on an indexed column. Needs a B-tree index whose leading
  columns match the filter and sort (`PERF-05`, `DATA-19`).
- **O(k)**, where k is the page size — any list a user sees. Needs pagination with a fixed maximum k
  (`PERF-03`).
- **O(n)** — only when n is bounded and the bound is written next to the budget ("statuses: at most
  20"), or the operation runs in the background with streaming.
- **Anything worse** (O(n log n) over an unbounded table per request, O(n²), one query per row) needs
  a written reason and a measurement, or a redesign.

A budget is a promise about growth, not a stopwatch reading. "O(log n), page size 50, two round
trips" tells a reviewer what the code must look like; "fast" does not.

### 4. Pick the structure and access path that meet the budget

| Need | Structure / access path | Watch for |
|---|---|---|
| Membership test, dedupe | Set / hash set | Building the set inside the loop that uses it |
| Lookup by key in memory | Map / dictionary keyed by ID | Linear `find` over an array inside a loop |
| Lookup by key in the database | Primary key or unique index | Functions or casts on the column that defeat the index |
| Filter + sort a large table | Composite index matching filter then sort columns | Indexes added "just in case" slow every write (`DATA-18`) |
| A list on screen | Keyset (cursor) pagination on an indexed, unique sort key; offset only for small n | Offset paging gets slower with every page; unbounded `SELECT *` (`PERF-02`, `PERF-03`) |
| Children of many parents | One batched query (`IN (…)`, join, or a data loader) | N+1: one query per parent (`PERF-01`, `PERF-04`) |
| Large export or import | Stream rows in chunks, as a background job with a row ceiling | Loading the whole result into memory (`PERF-07`) |
| Totals, balances, dashboards | Precomputed aggregate or read model with **one named owner** that updates it and a reconciliation check | Recomputing over the hot table on every view (`PERF-06`); an aggregate nobody owns drifts (`DATA-13`) |
| Building large strings or buffers | Builder / join / stream | Repeated concatenation in a loop (`PERF-08`) |
| Repeated identical reads | Cache with an owner and an invalidation rule, after steps 6–7 | Caching to cover a missing index (`PERF-14`) |

Data shape matters as much as algorithm: fetch only the columns and rows the operation needs, filter
in the database rather than in application memory (`PERF-02`), and send the client only the fields it
renders (`PERF-11`).

### 5. Know the constant factors

Big-O describes growth. At small n the constants dominate, and the biggest constant in most business
systems is the **round trip**:

| Cost (order of magnitude) | Typical |
|---|---|
| In-memory map lookup | ~100 ns |
| Indexed lookup inside the database | ~0.1–1 ms |
| One round trip app → database, same data centre | ~0.5–2 ms |
| One round trip to an external API | ~50–500 ms |
| Browser → server over a mobile network | ~100–300 ms |

So a hundred indexed queries in a loop (O(log n) each) cost more than one batched query, even
though each is "fast". Count round trips per operation and put the count in the budget. Also:

- Use a connection pool and release connections on every path, including errors (`PERF-10`).
- Do not block async code on a synchronous wait; it exhausts the thread pool under load (`PERF-09`).
- Compress large responses and size images and assets at build or upload time (`PERF-11`,
  `PERF-12`) — on a slow network, bytes are the round trip.

### 6. Measure before optimising

Before changing anything for speed, get a number from the real thing:

- **Profile** the slow operation (application profiler, browser performance panel, APM trace) and
  find where the time goes. Fix the largest share first (`PERF-13`).
- **Read the query plan** (`EXPLAIN` / `EXPLAIN ANALYZE`, or your database's equivalent) on data of
  realistic size. A plan on forty rows tells you nothing; the optimiser chooses differently at a
  million.
- **Count queries per request** in development or tests. A count that grows with the number of rows
  on the page is N+1.
- **Load test with realistic n and realistic concurrency** before a known peak — month-end, a sale,
  a filing deadline (`PERF-15`). Seed the test database to the two-year size from step 1.

Keep the before and after numbers. An optimisation without a before number cannot be shown to have
helped.

### 7. Record the budget where a reviewer will see it

Write the budget next to the code or in the spec, in a form a reviewer can check in one read:

```
Operation:   GET /orders (list, page 1)
n:           orders 40k now / 600k in 2 years; lines ~4 per order
Budget:      O(log n + k), k ≤ 50; 2 DB round trips; < 300 ms p95 server time
Access path: index (branch_id, created_at DESC, id); keyset cursor on (created_at, id);
             lines fetched in one batched query for the page
Ceilings:    k max 100; filters required beyond 90 days
Measured:    EXPLAIN uses the index, rows examined ≈ 50; p95 120 ms at 600k seeded rows
```

Where it can be automated, make it a test: a query-count assertion per endpoint, a plan check that
fails on a full scan of a large table, a payload-size budget in CI. A budget that only lives in prose
decays like any other unchecked doc.

---

## Expected complexity of common operations

| Operation | Expected | Needs |
|---|---|---|
| Fetch one row by ID | O(1) to O(log n) | Primary key |
| Fetch by business key (document number, barcode) | O(log n) | Unique index |
| List page, sorted | O(log n + k) | Index on sort key + keyset pagination |
| Search by prefix | O(log n + k) | B-tree index on the column |
| Search by substring / free text | O(n) without help | Full-text or trigram index, or a search engine when n is large |
| Count of all rows matching a filter | O(matching rows) | An index helps; for big n, an estimate or a maintained counter |
| Balance or total for one entity | O(movements) live; O(1) precomputed | Maintained aggregate with an owner, or a summary per period |
| Children for a page of parents | O(k) queries if N+1; one query if batched | Batch / join / data loader |
| Membership check in memory | O(n) in a list; O(1) in a set | Set or map |
| Join two in-memory lists | O(n·m) nested; O(n + m) with a map | Map keyed by the join key |
| Export all rows | O(n), background | Streaming + row ceiling |

---

## When NOT to optimise

- **n is small and bounded, and you wrote the bound down.** A loop over twelve months or twenty
  statuses does not need an index or a map.
- **Nobody waits on it**, and it already has a ceiling and runs off the hot path.
- **There is no measurement showing it is slow.** A budget is designed in; tuning is done on
  evidence. Micro-optimising code that the profiler does not point at is cost with no return.
- **The faster version is much harder to read or change**, and the measured gain is within the
  budget anyway. Prefer the clear version.
- **The structure is for a scale nobody has asked for** (YAGNI). Designing for the two-year n means
  choosing an access path that will still work then — not building sharding, caches or queues
  today. Those need the evidence in `system-design`'s evidence table.

The cheap, always-worth-it defaults are the ones in step 4 that cost nothing extra at write time:
paginate lists, batch child fetches, index the columns you filter and sort by, stream big exports.
Everything beyond that waits for a number.

---

## Deliverables

1. **The n table** for the entities the work touches (now / two years / growth driver).
2. **The operations users wait on**, with acceptable wait and frequency.
3. **A budget per operation** (complexity, round trips, ceilings) and the access path that meets it.
4. **Measurements**: query plans on realistic data, query counts, and a load test before a peak.
5. **The checks** that hold the budget (query-count tests, plan checks, payload budgets), or a note
   that the budget is prose only.

---

## Related

| Topic | Go to |
|---|---|
| The system's tier and when to add caches, queues, replicas | `system-design` (evidence table) |
| Tables, keys and the starting set of indexes | `data-modeling` |
| Changing indexes or schema on a live table | `data-migration` |
| Where the code for an access path lives | `architecture` |
| Lists, skeletons and long-data states on screen | `ui-composition` |
| Proving the measured result | `proof` |
| Individual anti-patterns | category `PERF` (and `CACHE`, `DATA`) in `nohell/HELL-CATALOG.md` |
