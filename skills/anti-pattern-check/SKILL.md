---
name: anti-pattern-check
description: >
  Check code for anti-patterns as you write, review or refactor it: spaghetti code, duplicated
  logic, God stored procedures, silent data corruption.
  A catalog of 498 entries across 31 categories, each with its symptom and what to do instead, plus
  enforceable rules. Load it when writing, reviewing or refactoring code or stored procedures in a
  production system. Formerly named nohell.
license: MIT
compatibility: >
  The automatic rule layer is scripts/nohell-check.py in the repo, not under skills/, so it is not
  installed with the skill. It needs Python 3, pyyaml and ripgrep, run from a clone of the repo. The
  catalog and the rules in this file work without any of that.
---

# anti-pattern-check — do not build hell for whoever comes next

Code can pass its tests today and still be the thing the next person dreads: the same rule in five
places, a retry that charges twice, an error that comes back as an empty list. Before writing, ask one
question: *will this turn into hell later?* The ladder below answers it for most changes. For the rest,
open the matching category of the 498-entry anti-pattern catalog.

Pairs with ponytail if you have it: ponytail cuts the amount of code, anti-pattern-check cuts the cost of living
with it for the next five years.

See principal-engineer § Overrides.

## Decision ladder (run after the ponytail ladder, before writing)

```
1. Does this logic already exist elsewhere?        → yes: call it / merge into one place  (DUP)
2. If it breaks, how will anyone know?             → no way: add log/metric/alert first  (OBS)
3. Run it twice — is the result the same?          → no: make it idempotent  (TXN/JOB)
4. Will someone reading it in 6 months guess right? → no: rename / write an ADR  (CODE/LEGACY)
5. Can data go wrong silently?                     → yes: add a constraint/validation at the edge  (DATA/API)
6. Who owns this piece?                            → nobody: do not build it yet  (TEAM)
7. When is it deleted, and by whom?                → no answer: add a deprecation plan  (LEGACY)
```

Pass all seven, then write. Fail one, fix that one first; do not write on and sort it out later.

## The C cycle — the heart of SSOT

Consolidating code is not **building**, it is **deleting**. The deliverable of a consolidation is
A and B gone, not C added.

Build C without deleting A and B, and two copies became three. The third is usually the one nobody
really uses. This is how systems keep growing while everyone means to make them smaller.

```
C0  known: A and B do the same job                      ← not started
C1  proven A ≡ B (not just similar-looking)             ← the gate that stops a new God SP
C2  C exists + A, B still run as before                 ← most dangerous: three copies, start the clock
C3  A, B are shells that call C (no logic left)
C4  every caller moved to C (caller count of A, B = 0)
C5  A and B deleted                                     ← only here is it done
C6  door closed: a rule stops anyone writing a new A
```

**Rules that can be enforced**

- By default, do not merge a PR that takes C into state C2 without a line in `CONSOLIDATIONS.yaml`
  naming A, B, the owner and the deletion date.
- A C cycle past its deletion date is a P1. Choose one: finish the deletion, or **cancel and delete
  C**. Do not leave it open.
- Consolidation work ends with a **net negative** line or SP count. If it is positive, explain why.
- Gate C1 needs evidence, not a feeling: compare results on real data (shadow run), a decision
  table, or a characterization test.
- If A ≢ B, **split them cleanly**; do not merge them behind a flag. `@ActionType` is what merging
  things that should not be merged looks like.
- SSOT of logic does not count while the data still lives in two places. A table-merge plan comes
  with it.

**Figures to watch, not feelings:** number of open C cycles · age of the oldest · callers left for
each A and B.

## Twelve core rules (on by default; a deliberate exception gets an ADR)

1. **Single source of truth = build C, then *delete* A and B.** One rule lives in one place, and the
   work is not done until the old copies are gone. See the SSOT category.
2. **Do not build new over old.** Before creating an SP, service or helper, search for an existing
   one and say why it cannot be used.
3. **Validate at the boundary.** Every external input (HTTP, file, queue, SP parameter) is validated
   at the edge before it enters the system.
4. **Do not swallow errors.** A catch ends in exactly one of: handle, translate, rethrow. No
   `catch {}`, no silent `return null`.
5. **Make it safe to repeat.** Every write path is idempotent or carries a deduplication key.
6. **Do not fail silently.** A failure leaves a log, a correlation id and a signal a person sees.
   Silently wrong data is worse than an outage.
7. **No magic.** Do not hard-code numbers, statuses, paths or IDs that carry business meaning; give
   them a name and a home.
8. **The schema is a contract.** Do not make a breaking change to a column, field or response shape
   without a version and a backward-compatible window.
9. **Production changes go through the repo.** DDL, SPs and config all have their source of truth in
   git. A fix made in SSMS or over RDP is not finished.
10. **Touching legacy needs a net.** Before refactoring old code, have a characterization test or a
    production data oracle.
11. **Every piece has an owner.** Code with no named maintainer is code about to become hell.
12. **Debt gets registered.** Shortcuts are allowed, but always leave
    `// nohell-debt: <reason> <expiry date>`.

## How to use it

| Task | What to do |
| --- | --- |
| Writing new code | Use the 7-step ladder and the 12 core rules. No need to load the catalog. |
| Reviewing a diff | Load only the `HELL-CATALOG.md` categories the diff touches, **then filter by the `Applies to` column to the project's stack**. Report as `ID — file:line — rule broken — how to fix`. |
| Auditing a whole repo | Walk `hell-rules.yaml` rule by rule (68 machine-checkable rules), then go through the manual entries for P1 only. |
| Auditing a database | Run `detect-sqlserver.sql` and map the results back to IDs. |
| CI gate | `hell-rules.yaml` → choose which severities block (suggested: P1 = block, P2 = warn). |

## Reporting rules

- Always cite the ID (`SQL-02`); no free-floating complaints.
- One finding = one line: `ID | file:line | what you saw | change to`.
- Do not propose rewriting a whole file when three lines fix it (the ponytail rule still applies).
- A deliberate violation gets an ADR, not an argument in the PR.
- Report only what is in the requested diff or scope, except a P1 met along the way.

## Files

```
anti-pattern-check/
├── SKILL.md              ← this file (always loaded, ~2–3k tokens)
├── HELL-CATALOG.md       ← 498 entries across 31 categories (load by category during an audit)
├── hell-rules.yaml       ← the machine-checkable set + check commands
├── detect-sqlserver.sql  ← SQL Server scan script (God SP, duplicated logic, schema smells)
└── CONSOLIDATIONS.example.yaml ← C-cycle registry template (copy to the target repo's root)
```

## Read only what fits your stack

Every entry has an **Applies to** column naming the condition that makes it relevant to you. Before
an audit, answer these questions and filter the catalog up front. Do not read entries that cannot
apply to your stack.

```
Which database          none / any RDBMS / SQL Server
Where the logic lives   in the app / in stored procedures
Is the front end web    yes / no
Which language          TS-JS / .NET / other
Is there a mobile app   yes / no
Is there an ML model    yes / no
Is personal data stored yes / no
```

| Applies to | Count | Read when |
| --- | --- | --- |
| `everywhere` | 369 | Always, whatever the stack |
| `RDBMS` | 51 | You have a relational database |
| `SQL Server` | 15 | You use T-SQL |
| `SP shops` | 7 | Logic lives in stored procedures |
| `web` | 17 | The front end is web |
| `TS/JS` | 2 | You write TypeScript or JavaScript |
| `.NET` | 1 | You write C# or .NET |
| `mobile` | 13 | A mobile app must work offline |
| `ML` | 13 | A model makes decisions for people in a live system |
| `PII` | 10 | The system stores personal data of real people |

`everywhere` alone covers 369 entries (74%).
A Go + PostgreSQL shop with no SPs reads 420 of 498 entries and skips the other 78.
A .NET + SQL Server shop working through SPs reads nearly all of them.

## Category codes

`ARCH` architecture · `SQL` stored procedures/T-SQL · `DATA` schema · `TXN` transactions/concurrency ·
`API` API contracts · `CODE` code structure · `CACHE` state/cache · `ERR` error handling ·
`OBS` logging/observability · `SEC` security · `CFG` config/secrets · `SHIP` build/deploy/migration ·
`TEST` testing · `PERF` performance · `INT` integration/messaging · `JOB` batch/scheduler ·
`TIME` dates, money and locale · `FILE` files/reports · `SSOT` consolidating and deleting the old ·
`LEG` legacy/refactoring · `TEAM` people/process · `AI` agent-generated code · `FE` frontend ·
`TYPE` data types/implicit conversion · `AGG` aggregation · `MEAS` untrustworthy measurement ·
`REG` registers that must change together · `TOOL` tool defaults ·
`MOBILE` mobile apps that work offline · `ML` models that are wrong where nobody sees ·
`PDPA` personal data held without a right to it (e.g. Thailand's PDPA, the EU's GDPR)

Levels: **P1** 164 = data wrong, system down or data leaked · **P2** 174 = unmaintainable in the
long run · **P3** 160 = makes life worse
