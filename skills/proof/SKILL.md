---
name: proof
description: >
  Verify work before you say "done": run the real thing and keep the evidence, prove tests can fail,
  review your own diff, walk the shortcut list, sweep replaced code and stray files, and do a final
  polish pass. Load before reporting work done, before a commit, before a PR.
license: MIT
---

# proof — "done" is a claim until there is evidence

Agents describe their *intent* more fluently than the *actual state of the machine*. They write
that tests pass without running them, or run one test and conclude the whole suite passes
(`docs/llm-reality.md` item F1). The person receiving the work then has to re-check everything,
which costs more time than the agent saved.

This file moves that burden back to whoever did the work: **check it yourself first, then send the
evidence with the work.**

`principal-engineer` defines the shape of the close-out report. This file is the procedure that
produces its "Proof" line. Reviewing someone else's change and the PR itself belong to
`peer-review`.

See principal-engineer § Overrides.

---

## Default rule: "done", "passes", "fixed" come with evidence from this round

Evidence = **the command run + its exit code + what you saw**, run *after the last edit*. A result
from before the latest edit does not count. A result remembered from an earlier round does not count.

If you cannot run it (no database, no permission, no browser), say so plainly with the reason, and
report the evidence level you actually reached. Do not write "should work" instead.

### Evidence levels for the work

```
USED     exercised through the same path a real user takes, result correct   ← open the screen, hit the endpoint, open the PDF
RAN      ran the changed path for real and saw the output
TESTED   automated tests pass, and the tests were shown to be able to fail
BUILT    build / lint / typecheck pass
READ     read the code and believe it is right                               ← do not call it "done" at this level
```

Always report the level reached. Work that changes what a user sees should reach `USED`; work that
changes logic should reach at least `TESTED`.

These levels pair with the evidence levels for *system behaviour* in `archaeology`
(`PROD > DB > TEST > …`). That set answers "what does the existing system do"; this set answers "how
far has my own work been checked".

---

## The procedure — six steps, in order

### 1. Re-read the request word by word

Open the original request again, split it into items, and fill in this table.

| What was asked | File/place where done | Evidence it works | Status |
|---|---|---|---|
| (copy the requester's words; do not reinterpret) | `path:line` | test/command/screenshot | complete · partial · not done |

- Items **not done** or **done differently from the request** go in the report; never stay quiet.
  Doing three of five items and calling it done is the hardest shortcut to catch, because the part
  that was done really is right.
- Every line in the diff should trace back to an item in the table. A line that does not is
  out-of-scope work; take it out.

This table is traceability from requirement to evidence — the first thing a quality auditor asks to
see.

### 2. Run the real thing — the whole suite

In order: build → lint/typecheck → **the whole test suite** → the changed path through the way users
reach it.

- Not just the test file you just wrote: your work may break something else.
- Record three numbers **before and after**: passed · failed · skipped. A rise in "skipped" is a
  failure, not a detail (`TEST-15`).
- New warnings this work caused are fixed or reported.
- A test that was already red and is unrelated to this work: prove it by running it on the base,
  and report it separately. Do not skip it silently.

### 3. Prove the tests can fail

A green test does not tell you what it guards. Break the code you just changed in one place (flip a
condition, change a constant, delete a line) and run the tests.

- Red → the test really guards it. Restore the code and confirm with `git diff` that nothing is left
  behind.
- Still green → the test does not guard the changed code. Go back to `test-integrity`.

Do this for every behaviour the work adds or changes. It takes under a minute per point and is the
one check that reliably catches fake tests (`TEST-09`, `TEST-17`).

### 4. Review your own diff like a reviewer

Run `git status` and `git diff` (including new files) and read every hunk as if it were someone
else's work you have to sign for.

- Which item in the step-1 table does this hunk serve?
- Is anything from the [shortcut list](#shortcut-list) in it?
- Any unintended changes: whole-file reformatting, quote style changes, re-sorted imports, deleted
  comments written by others?
- Were test files touched? If so, every line needs an explanation per `test-integrity`.
- Are all touched files in the Impact Map?

### 5. Sweep — replaced code and things dropped on the way

Details in [Sweep the repo](#sweep-the-repo) below.

### 6. Final polish pass

Details in [Polish pass](#polish-pass) below.

---

## Shortcut list

Every shortcut here makes the work *look* finished sooner and moves the cost to whoever comes next.
Walk it row by row against the diff in step 4.

| Shortcut | What it looks like in the diff | Do instead | ID |
|---|---|---|---|
| Edit the test to get green | delete/skip a test, loosen an assertion, set the expected value to what the code returns, update all snapshots | Fix the code, or prove the requirement changed, per `test-integrity` | `AI-13` |
| Code that knows the test | an `if` catching the test case's value, a constant that happens to equal the expected value, a check for test mode | Try inputs the tests do not use | `AI-21` |
| Move the goalposts | raise a timeout, add retries, lower the coverage threshold, drop a file from CI | Find why it is slow or flaky | `AI-14` |
| Silence the tool | `as any` `@ts-ignore` `# type: ignore` `eslint-disable` `#pragma warning disable` `--no-verify` | Fix the type or the code properly | `CODE-20` |
| Swallow the error | a `try/catch` that does nothing, `catch` then `return null` | Handle, translate or rethrow, and explain the root cause | `AI-12` |
| Paper over missing data | `?? 0` `?.` `\|\| ''`, a default that just stops the error | Separate "really absent" from "should exist but is missing" | `CODE-23` |
| A fake that looks real | hard-coded values, mock data still wired in, a function whose body is `TODO` | Wire the real thing, or report it is not wired | `AI-05` |
| New next to the old | `_v2` `New` `_fixed` files beside an original that still exists | Edit the original, or replace and delete it | `AI-01` `SSOT-17` |
| Copy and tweak | a block almost identical to an existing one | Call the existing one, or split it cleanly with a reason | `CODE-05` |
| Happy path only | no empty, error, duplicate or concurrent cases | Cover them, or report which cases are not supported | `FE-05` `ERR` |
| Comment out broken code | a commented-out code block | Delete it or fix it | `CODE-07` |
| Quietly shrink scope | not in the diff; compare with the step-1 table | Report it under "Not done" | `TEAM-04` |

**A shortcut is fine if declared.** Sometimes it is the right call (urgent, temporary, waiting on
data). The condition is a `// nohell-debt: <reason> <expiry date>` at the spot and an entry in the
report's "Shortcuts used" line. The fault is using one silently, because the next person will
believe it is the real thing.

---

## Sweep the repo

### Old code this work replaces — delete it in the same work

When something new replaces something old, the old goes in the same set of commits. The deliverable
is the old thing being gone (`SSOT-01`). Deleting the main file is not the end; chase what came with
it.

```
□ the old file                        □ its tests
□ imports / exports pointing to it    □ routes · menus · DI registrations · index entries
□ config · env keys · feature flags   □ translations · images · styles used only by it
□ docs and comments that mention it   □ build/deploy scripts that reference the name
```

Search by **name** first, then again by **shape** (the same constants, status set, formula), because
a copy that was renamed will not turn up by name (`LEG-16`).

Cannot delete it this round (callers not yet migrated) → add a line to `CONSOLIDATIONS.yaml` naming
the old, the new, the owner and the deletion date, per cycle C in `anti-pattern-check`.

⚠️ **The scope of deletion is only what this work replaces.** Code that "looks unused" but that this
work did not replace is not yours to delete by default. It may run once a month at period close
(`LEG-03`). Note it in the ledger and report it.

Database data is not part of this step. Old tables or columns follow `data-migration`.

### Things dropped on the way — keep them out of the repo

Run `git status --short` and go through untracked files **one by one**. Each one is either a
deliverable or deleted (`AI-20`).

| What tends to be left behind | Examples |
|---|---|
| One-off scripts | `fix_data.py` `debug.js` `test2.sql` `check.sh` |
| Output from trying things | `output.txt` `result.json` screenshots, sample PDFs |
| Safety copies | `*.bak` `*.orig` `page.old.tsx` `copy of …` |
| Your own notes | `PLAN.md` `NOTES.md` `TODO.txt` nobody asked for |
| Debug traces in code | `console.log` `print` `PRINT` `debugger`, values hard-coded for a test (`FE-14`, `SQL-20`) |

- Do not `git add .` or `git add -A` by default; add each file you mean to ship.
- Create temporary things outside the repo from the start (the system temp folder) so there is
  nothing to remember to delete.
- New file and symbol names do not contain `new` `v2` `final` `fixed` `temp` `old` (`SSOT-17`).

### Net total

Report lines and files added/removed. Work that claims to "replace the old" but deletes no lines has
to explain where the old went (`SSOT-07`).

---

## Polish pass

Work that passed the first five steps is *correct*. This step makes it work the receiver does not
have to fix afterwards. The difference lives in small things no tool flags, so read with your own
eyes.

**Text people will read** (errors, labels, buttons, empty states, logs, commits)
- Says what happened and what the reader can do next. "An error occurred" alone does not pass.
- One language and one register per screen, the same word for the same thing, per
  `GLOSSARY.md` (`domain-modeling`).
- Spelling and spacing right; no placeholder text left (`Lorem ipsum` `test` `asdf`).

**Edge values** — try them all before shipping
```
empty · one · abnormally many · abnormally long · zero · negative · duplicate · double click
combining characters (e.g. stacked Thai vowels) · leading/trailing spaces · end of month
non-Gregorian calendar years (e.g. the Thai Buddhist Era) · crossing time zones
```

**Consistency with neighbours.** Open one file that does something similar in the same folder and
compare names, parameter order, how errors are returned, and file structure. If the new code differs
from its neighbours, have a reason.

**Things judged by eye.** Screens go through the "look at it for real" step of `ui-composition`;
documents and PDFs go through the "render and open" step of `document-craft`.

**Re-read every line you wrote** once, slowly, as if signing it. A line you cannot explain the
presence of gets deleted or fixed.

---

## Final lens — nine quality characteristics of ISO/IEC 25010:2023

Use these as reminder questions. Answer only the ones this work touches; skip the rest.

| Characteristic | Question | If you cannot answer, go to |
|---|---|---|
| Functional suitability | Complete and correct as asked, including cases the business rejects | `business-rules` · `test-integrity` |
| Performance efficiency | Tried with a realistic data volume yet? | `performance` · `PERF` · `MEAS-03` |
| Compatibility | Existing callers and neighbouring systems still work | `API` · `INT` |
| Interaction capability | Users finish the task without asking; keyboard-only works | `ui-composition` · `FE` |
| Reliability | Re-run, concurrent run or a crash midway leaves data correct | `TXN` · `ERR` · `JOB` |
| Security | External input validated, permissions checked on the server, no secrets in the diff | `SEC` · `CFG` |
| Maintainability | Others can find, read and change it without asking you | `architecture` · `CODE` · `SSOT` |
| Flexibility | Values that differ per environment are in config, not in code | `CFG` · `SHIP` |
| Safety | When it goes wrong, does it stop loudly or carry on silently? | `ERR` · `OBS` |

The full map of which standard matches which part of this pack is `docs/iso-map.md` in the source
repo.

---

## Size the check to the work

| Work | Steps |
|---|---|
| Typo fix, docs fix | 2 (build/lint only, if any) · 4 |
| Bug fix, new feature | all six |
| Replacing old code, refactoring | all six; step 5 is the heaviest |

---

## When a check fails

Report the real state: what passed, what failed, what you tried, and where you are stuck. Work sent
with "this check does not pass yet, because…" is worth more than work sent with "done" that breaks
in the receiver's hands. Do not make a check pass with a shortcut from the list above.

---

## Output

This block goes into the "Proof" and "Not done" lines of the close-out report in
`principal-engineer`.

```
Evidence level: USED | RAN | TESTED | BUILT | READ
Commands run:   <command> → exit <n> · passed/failed/skipped <before> → <after>
Tests can fail: <where you broke the code> → <test that went red>   or   not tried, because <reason>
Request covered: <n of m items> · not done or done differently: <list>
Old code removed: <files/symbols deleted>   or   nothing replaced   or   pending in CONSOLIDATIONS.yaml
Stray files:    git status clean apart from deliverables
Shortcuts used: none   or   <list + location of each nohell-debt>
Not checked:    <what could not be checked + why>
```

---

## Related

| Topic | Go to |
|---|---|
| A red test and you do not know whether to fix the code or the test | `test-integrity` |
| Old code cannot be deleted this round | cycle C in `anti-pattern-check` |
| Not sure whether anyone still uses the old code | `archaeology` (caller inventory) |
| The full close-out report template | `principal-engineer` |
| Screens · documents | `ui-composition` · `document-craft` |
