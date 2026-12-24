---
name: nohell-dig
description: >
  Mine git history for bugs and pain that keep coming back, mapped to anti-pattern IDs with commit
  evidence. Use to audit a repo.
license: MIT
compatibility: >
  Must run inside a git repository with enough history (the reference window is 8 months).
  Requires the git command.
---

# nohell-dig — archaeology of a repo

You are a detective, not a repairer. By default this job **changes no code, not a single line**.

See principal-engineer § Overrides.

Goal: find what wasted time again and again over **the past 8 months**, judged by what *actually
happened* in the history, not by what looks ugly in today's code.

The one principle to remember: **current code tells you how things are; history tells you what hurt.**
The ugliest file is often not the one that bites you most. Trust the data, not your impression.

---

## Core rules

1. **Read only.** By default: no edits, no commits, no migrations, no touching a writable database.
2. **Every conclusion has evidence**: a commit hash, file:line, or a number from a command you really
   ran. Where there is no evidence, write "no evidence found". Do not fill gaps or guess.
3. **Data first, reading later.** Phases 1-2 use `git` and scripts only. Do not open source files
   until you know which ones are worth opening.
4. **Do not open whole files.** In phase 3, read mainly **the diffs of bug-fix commits**, because a
   diff shows *how it broke*, while the file only shows how it is now.
5. **Write results to a file at the end of every phase**, under `.nohell/`. If context gets
   compressed, come back and read your own files to continue. Do not start over.
6. **Do not propose a rewrite.** Every proposal is a change that fits in one PR.
7. **Separate humans from agents.** If the history contains AI-authored commits, keep two sets of
   statistics, because their failure patterns differ.
8. **Count is not the goal.** A report with 8 well-evidenced themes beats 40 that are half guesses.

---

## Phase 0 — ask one question, then start

Ask the user this one question and **do not wait for the answer**. Start phase 1 at once:

> "Before I dig, please list from memory 5 things you think cost you the most time in the last
> 8 months, in any order. I will compare them with what the data says at the end."

The gap between "what you remember" and "what the data says" is the most valuable output of this job.
Things that bite often but are too small to stick in memory are usually the most worth fixing.

---

## Phase 1 — collect raw data (git only)

```bash
mkdir -p .nohell/raw .nohell/out
SINCE="8 months ago"

git log --since="$SINCE" --numstat --date=short \
    --pretty=format:'::%H|%ad|%an|%s' > .nohell/raw/numstat.txt

git log --since="$SINCE" --oneline --grep='^Revert' > .nohell/raw/reverts.txt

git log --since="$SINCE" --date=format:'%u %H' \
    --pretty=format:'%h|%ad|%an|%s' > .nohell/raw/when.txt

git log --since="$SINCE" --pretty=format:'%s' | sort | uniq -c | sort -rn \
    > .nohell/raw/subjects.txt
```

Then write an analysis script `.nohell/mine.py` that reads `numstat.txt` and writes these tables to
`.nohell/out/` (write it however you like, as long as the output is complete):

| Table | What it is | What it tells you |
|---|---|---|
| `churn.csv` | file + commit count + lines added/removed | Where work concentrates |
| `fix-density.csv` | share of fix commits among all commits, per file | Where things break often — **the most important indicator** |
| `refix.csv` | files fixed again within 14 days of the previous fix | Fixes that miss the root cause (ERR/AI-12) |
| `cochange.csv` | file pairs changed together ≥ 5 times and in different folders | Hidden coupling / duplicated logic (ARCH-14, SQL-02, SSOT) |
| `ownership.csv` | last editor + number of people who touched it + last touched date | Bus factor / orphaned code (TEAM-01, LEG-10) |
| `sprawl.csv` | count of `.sql` files and total lines, per month | The bloat curve (LEG-15) |
| `firefight.csv` | fix commits outside working hours / Friday evening / weekends | What breaks when nobody is watching (SHIP-12) |

Words that mark a fix commit (add the team's equivalents in its commit language):
`fix|bug|hotfix|patch|revert|urgent|temp|workaround|broken|wrong|missing|stuck`

**Extras that usually pay off**

```bash
# comments that say it hurt before (add local-language equivalents)
grep -rn -i -E "do not (touch|change|delete)|don't touch|workaround|hack|temp fix|temporary|TODO|FIXME" \
    --include="*.sql" --include="*.ts" --include="*.tsx" --include="*.cs" . \
    > .nohell/raw/scars.txt

# age of each scar (who added it, when)
git log -S "do not touch" -i --oneline --since="$SINCE"
```

At the end of the phase, write `.nohell/out/phase1.md` with the top-level numbers: commit count,
share of fix commits, revert count, files touched.

---

## Phase 2 — rank the hotspots, then stop and report

Score each file:

```
hotspot = (number of fix commits)
        × (1 + number of re-fixes within 14 days)
        × (recency weight: last 90 days = 2.0, 91-180 = 1.3, older = 1.0)
```

A file with high churn but few fixes is **not** a hotspot. It is a file doing its normal job; leave
it alone.

**Stop here** and report to the user: the top 20, the 10 strongest co-change pairs, and the 5 most
repeated lines from `subjects.txt`. Then ask "dig into all 20, or cut to how many?", because phase 3
costs many times more than phases 1-2.

---

## Phase 3 — dig deep only into approved hotspots

For each file:

```bash
git log --since="$SINCE" --follow -p --pretty=format:'::%H|%ad|%an|%s' -- <file> \
  | head -c 200000
```

Read **only the diffs of fix commits** and answer three questions per file:

1. **Are the bugs here the same kind repeating, or different issues?** The same kind repeating means a
   structural defect; fixing the structure ends it at once.
2. **Did each fix address the root cause or the symptom?** Ever more `try/catch`, ever more `ISNULL`,
   ever more special-case conditions mean symptom fixes (AI-12), and it will break again.
3. **Did fixing it require changes elsewhere too?** If so, that other place is an A/B copy of the same
   logic. Record it as an SSOT candidate straight away.

Map everything you find back to IDs from `HELL-CATALOG.md`. Do not invent a name for a problem that
already has an ID. If you find a hell the catalog lacks, propose it as a new entry with evidence.

**If most SPs are not in git** (sign: suspiciously few `.sql` files for the size of the system), stop
and tell the user that the database-side history is missing. That is SQL-24 and a P1 in itself. Then
propose running `detect-sqlserver.sql` to substitute a current-state picture.

---

## Phase 4 — synthesise themes, not a file list

Group the findings into **5-10 recurring-hell themes**. Each theme has all of:

```
Theme: <a name the team would all understand the same way>
  catalog IDs:     SQL-02, SSOT-01
  Occurrences:    14 in 8 months
  Most recent:    2026-08-11
  Evidence:       a1b2c3d, e4f5g6h, ... (at least 3 commits)
  Visible cost:   14 fix commits, 2 reverts, 5 out-of-hours fixes
  Root cause:     <one sentence>
  If not fixed:   <how many more times in the next 6 months, based on the past rate>
  Smallest fix that works: <fits in one PR>
```

Order by **occurrences × recency**, not by how ugly the code is.

---

## Phase 5 — deliver

Write these files (files only; no long answer in chat):

1. **`docs/nohell/archaeology.md`** — the main report, ordered, opening with a 10-row table: theme ·
   occurrences · most recent · catalog IDs · smallest fix.
2. **`CONSOLIDATIONS.yaml`** — add the candidates found from co-change and from phase 3 question 3,
   all at status `C0`. **Do not guess** that A ≡ B; leave `equivalence_evidence` empty for a person
   to decide.
3. **`docs/nohell/debt-ledger.md`** — the scars from `scars.txt`, with their age and the commit that
   added them.
4. **`docs/nohell/baseline.json`** — fitness-function baselines (SP count, total lines, NOLOCK count,
   longest file, open C cycles) to use as a must-not-get-worse line.

End the report with these three sections, one page at most:

- **The three fixes worth most**, with numeric reasons.
- **What you remember but the data does not support** — compared with the user's 5 answers from the
  start.
- **What the data shows that you did not mention** — usually the most valuable part.

---

## Done when

- Every theme cites at least 3 commits that, when opened, really show it.
- No sentence in the report starts with "probably" or "in general".
- The reader can decide immediately what to touch first next week.
- No project file is changed by this job except files in `docs/nohell/`, `.nohell/` and
  `CONSOLIDATIONS.yaml`.
