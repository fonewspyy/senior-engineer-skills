---
name: data-migration
description: >
  Zero-downtime database migration with every step reversible: expand-contract, dual-write,
  resumable backfill, count/checksum and shadow-read checks, cutover, closing the old write path,
  abort criteria. Load when changing the schema of a table with real data, moving data between
  tables/databases, or merging two tables storing the same thing.
license: MIT
---

# data-migration — move data so every step can be reversed

Code rolls back with `git revert`. **Data does not.** Every step in this file is designed so that *the
old system keeps working* the whole way, not so that *the migration finishes fast*.

See principal-engineer § Overrides.

`archaeology` answers "how is it really today?". This file answers "how do I change it without
breaking it?".

---

## Core rule: no step where the old system stops working

If the plan has a window where "the old code no longer runs but the new code is not up yet", that is
hidden downtime and the most expensive place to roll back. `SHIP-07` (schema and code changed in
separate releases) happens here.

**Check:** you can stop at any step and the system still runs. If you cannot say that, the plan is not
ready.

---

## The six steps — each one a safe stopping point

### 1. Expand — add the new, do not remove the old

Add new columns/tables/indexes **nullable or with a default** only. Old code that does not know about
them must still write as before.

- `ALTER TABLE ... ADD` without a default on a large table locks the whole table. On SQL Server, add
  the column nullable first and backfill later; build indexes with `ONLINE = ON`.
- On MySQL, for large tables use `pt-online-schema-change` (trigger + shadow table, **supports
  `--resume`**) or `gh-ost` (reads the binlog instead of using triggers, lighter under high load, but
  **restarts from scratch if it dies** and **does not support foreign keys**). Choose by whether
  there are FKs and whether a restart is acceptable.
- Every script must be **re-runnable** (`SHIP-05`). Wrap it in `IF COL_LENGTH(...) IS NULL` or
  equivalent, because a migration that stalls halfway will certainly be run again.

### 2. Dual-write — write both, read the old

New code writes both the old and the new **but still reads the old**. This is the cheapest point to
roll back: turn the flag off and you are back where you started.

⚠️ **This is the most dangerous step, not cutover**, because real data lives in two places at once.
It matches `SSOT-01` at status C2: there must be a line in `CONSOLIDATIONS.yaml` with an owner and a
deletion date.

- Write both in one transaction. If they are separate transactions, you must be able to say what
  happens when the second one fails.
- Do not "write the new one best-effort and swallow errors". The new copy then silently loses rows,
  and step 3 reports a match that is not there.

### 3. Backfill — in chunks, resumable, with an impact ceiling

- **Chunk by key, not by `OFFSET`.** `OFFSET` on a large table rescans on every pass.
- Store "how far we got" in a table, not in a script variable. A six-hour job will be killed partway.
- Each chunk is **idempotent** (`TXN-06`): re-running a chunk gives the same result.
- Set a ceiling: stop automatically when lock waits or replication lag exceed a set value. A backfill
  that slows the main system will be stopped halfway by someone who does not know where it stopped.

### 4. Shadow read — compare before you trust, not after

Read both paths in the same request, **return the old value to the user**, and log how often and where
they differ.

Check at three levels, because each catches what the others miss:

| Level | Catches | Misses |
|---|---|---|
| Equal `COUNT(*)` | Missing/extra rows | Wrong values in a row |
| Per-column checksum | Altered values, changed data types | Rows that *should* exist but are missing on both sides |
| Comparing results of queries users really run | Differences from joins/filters, not data | Cases nobody hit during the comparison |

- Compare at **production volume and data range**, not on dev (`MEAS-03`). A thousand rows on dev
  against twenty million in production, concluded as "matching", has not been compared.
- A 0.1% difference is not a pass. You must explain every differing case; otherwise the cause is
  still unknown.

### 5. Cutover — switch reads part by part, not the whole system

- Switch with a flag that **can be turned back within a minute**, not with a deploy.
- Switch one user group or one screen at a time, and check the numbers before widening.
- Before switching, answer: **if the flag is turned back, is the data written in that window still
  there?** If step 2's dual-write is still running, yes. If it has been turned off, no.

### 6. Contract — close the old write path, then delete

In this order: stop dual-write → watch until nothing really reads the old copy → revoke write access to
the old copy → **then delete**.

- The deliverable of this work is **the old copy gone**, not the new one present (`SSOT-01`).
- If the old table cannot be deleted because something still reads it, step 5 is not finished; it
  does not mean step 6 is impossible.
- **Logic consolidated but data still in two places is not finished** (`SSOT-13`). This is the case
  people most often think is done, and it is where `DATA-12` (the same master data in several places)
  comes from.

---

## Abort criteria — written before you start, not when trouble hits

Agree in advance what makes you **roll back** rather than **push on**.

| If you see | Do |
|---|---|
| Shadow-read differences you cannot explain | Go back to step 4; do not cut over |
| Backfill slows the main system past the ceiling | Stop and shrink the chunks; do not turn off the monitoring |
| The deletion date in `CONSOLIDATIONS.yaml` has passed | Choose one: finish the deletion, or abandon and delete the new copy. **Do not leave it hanging** |
| Nobody can say how the old and new columns differ | Stop and do `archaeology` first |

The most expensive rollback is one after the old copy has been deleted. That is why step 6 comes last,
with `SHIP-06` (a migration with no way back) guarding it.

---

## Deliverables

1. **A six-step plan** showing each step can be a stopping point with the system still running.
2. **A line in `CONSOLIDATIONS.yaml`** from step 2 onwards: old copy, new copy, owner, deletion date.
3. **Shadow-read numbers**: count/checksum/real queries at production volume, with an explanation for
   every difference.
4. **Re-runnable scripts**, forward and rollback, in separate files.
5. **A caller inventory of the old copy**, counted down to zero before deletion (`SSOT-04`).

---

## Related

| Topic | See |
|---|---|
| Not yet sure how the existing system behaves | `archaeology` |
| Definitions of the fields/statuses being moved | `business-rules` |
| Designing a target table that does not exist yet | `data-modeling` |
| Which table is the real one and where copies are | `LEG-16` — search by shape, not name |
| Consolidating old and new | the C cycle in `anti-pattern-check` — step 2 of this file = C2 |
