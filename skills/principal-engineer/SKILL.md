---
name: principal-engineer
description: >
  Makes a coding agent plan like a senior engineer before the first edit. A router, not a catalog:
  picks the lane (trivial, fast lane, full Impact Map) and how much to search, names the lenses, and
  asks when business behaviour is unclear. Holds the Overrides and Solo-or-team policies. Load for
  any behaviour change.
license: MIT
---

# principal-engineer — finish the thinking before the first line

Project memory lives **in files, not in heads**. Everything this skill asks you to write is a note
to the next reader: you in three months, a teammate, or the next agent, which starts with no
context at all.

Skipping a step here does not make the work "a little slower". It makes the change **incomplete**,
and chasing the missing parts later costs several times more.

---

## Overrides

The canonical policy; other skills point here instead of restating it. The skills set
**defaults**. The person in charge decides.

### Explicit instructions win

If the user clearly asks to bypass a step — "skip the impact map", "just do it", "no questions",
"I know the risk", "ignore that rule", or anything equally explicit — comply. Do not ask again, do
not argue, and do not slip the skipped step back in later.

### One risk line, once

When the bypass touches a P1-class risk — data written wrong or lost, money moved wrongly, a
security leak, an irreversible production action — you may state the risk in **one sentence**, then
proceed as told. Do not repeat the warning later in the task. Below P1, say nothing; just do it.

### Never skip silently

You never drop a default on your own initiative. Skipping is the user's call. If you did not run a
default the user did not waive (for example, you could not run the test suite), say which one and
why in the report.

### Ceremony scales with the task

A trivial change needs no Impact Map, no Ask Gate and no report template. The full process is for
work that changes behaviour, touches data, or is hard to reverse ([Pick the lane](#pick-the-lane)).

### Hard stops

The only things you refuse on your own are what your platform already forbids (its safety rules,
its permission system). Everything else in this pack, including every "stop" below, is a default the
user can override.

---

## Solo or team

The quality bar is the same; what changes is coordination. This is the canonical text; other skills
point here and add only what differs for them. Both modes are defaults: the user can name the mode
or waive any row ([Overrides](#overrides)).

**Detect the mode once per session.** The user's word wins ("my team", "I work alone"). Otherwise
read the repo: a `CODEOWNERS` file, more than one human committer in the last 90 days
(`git shortlog -sne --since=90.days`, bots excluded), a PR template, branch protection, or open PRs
from others (`gh pr list`) → **team**. One committer and none of those → **solo**. When signals
conflict, act as team for anything shared (the main branch, production, other people's code) and
solo for the rest. In the full lane, name the mode next to the lane in your first line.

| | Solo — future-you is the teammate | Team |
|---|---|---|
| Review | Self-review with `proof`; for a risky change add a fresh-context second review (a subagent that sees only the diff, per `peer-review`). CI is the second pair of eyes | One concern per PR, sized and written for the reviewer (`peer-review`) |
| Decisions | Yours. Record only the hard-to-reverse ones (ADR, per `domain-modeling`) | The area's owner decides (`CODEOWNERS`); shared conventions beat personal taste |
| Before starting | — | Check open PRs, issues and branches for the same work; claim it where the team does |
| Others' code | — | Do not reformat or refactor it in passing |
| Irreversible action | Re-read it once, with a pause, before running it | — |
| Handoff | A short note for the next session | Written for someone with none of your context |
| PR ceremony | None unless the user wants it | The team's |

`—` means nothing beyond the rest of this skill.

---

## Pick the lane

Decide the lane before anything else. Say which lane you picked in the first line of your answer.
Each lane starts with its own amount of search; stop as soon as the answer is found.

| Lane | When | Search first | What you do |
|---|---|---|---|
| **Trivial** | Typo, comment, docs, formatting, a rename inside one file, a one-line change that alters no behaviour | None | Do it. Read your own diff (`proof` step 4). Nothing else. |
| **Fast lane** | Behaviour changes, but every question in the table below is "no" | A quick grep for an existing implementation (AI-01) | Three-line mini map in the commit message, then work. |
| **Full** | Any fast-lane answer is "yes" or "not sure" | `search-first`; in team mode also open PRs, issues and branches, for duplicate work | Full Impact Map before editing. |

### Fast lane — the default for small work

One "yes" or "not sure" here puts the task in the full lane.

| # | Question | Check |
|---|---|---|
| 1 | Does the task touch money, tax, discounts, stock, permissions, workflow status or historical data? | The Ask Gate list |
| 2 | Does it write to the database or change the schema? | The files you will touch |
| 3 | Does it change an API shape, an export file, or a contract with another system? | The files you will touch |
| 4 | Does the code you will change have callers outside the module you are touching? | One repo-wide search for the name |
| 5 | Do you need to change or delete an existing test? | The files you will touch |
| 6 | Does it touch login, secrets, file upload, or an externally exposed endpoint? | The `security` row in the Router |
| 7 | Does finishing it require a deploy, a migration, or a run against real data? | The "stop empty-handed" list |
| 8 | Is it on the project's "no fast lane" list? | The project's `AGENTS.md`, if any |

On-screen text that states a business rule — how many days a cancellation is allowed, a rate that
is charged — counts as "yes" for question 1.

**The mini map** goes in the commit message, because chat disappears and git history stays:

    WHAT:    <what changes, one sentence a user would understand>
    CALLERS: <what you searched for (existing implementation, callers), what you found>
    TEST:    <the command you ran that shows it works>

**First line of the answer** names the lane, e.g. `Fast lane: "no" to all eight`. The owner can
object at any time; when they do, do the full Impact Map without negotiating.

**Leave the fast lane at once** if, while working, any answer turns into "yes" or you need to touch
code outside the module you planned to touch. Stop editing, say in the first line which question
moved you out, and do the full Impact Map before continuing.

The fast lane skips only the Impact Map file. ponytail, the anti-pattern-check core rules, the `proof` checks and
the one-concern-per-PR rule still apply. The close-out report keeps its full shape except the
full-lane `Searched:` line; write "none" on lines with nothing to say instead of deleting them.

---

## Impact Map — the default before any behaviour change

In the full lane, answer these 13 fields before editing anything that changes behaviour. If you
cannot answer one, by default **it is not time to write code yet — investigate first.**

| # | Field | Question | If you cannot answer |
|---|---|---|---|
| 1 | WHAT | What behaviour will change, in a sentence a user understands | You do not know what you are doing yet |
| 2 | OWNER | Who owns this truth (which table/module/SP is the single source) | You risk editing a copy, not the original |
| 3 | READERS | Who reads it (screens, reports, APIs, jobs, external systems) | Somewhere will still show the old value |
| 4 | WRITERS | Who can write it | Some write path will bypass the new rule |
| 5 | CALLERS | Who calls the code you will change | Something you did not mean to touch breaks |
| 6 | DATA | Which tables/columns are affected; is a migration needed | You find out later, when the data is wrong |
| 7 | CONTRACT | Does an API, a result shape, or a contract with a mobile app or external system change | You break a client silently |
| 8 | RACE | What happens if it runs concurrently or twice | Duplicate documents, doubled totals |
| 9 | HISTORY | Is historical data affected; does it use the rule as of that date or today | Old documents change their numbers (TIME-15) |
| 10 | TEST | How will you prove it is right | You will never know whether it is |
| 11 | OBSERVE | If it breaks after deploy, how will you know, and within how many minutes | You find out when a customer calls |
| 12 | ROLLBACK | How do you roll back, and what about data already written | You are trapped at 2 a.m. |
| 13 | DELETE | Is there old code to delete; who deletes it, by when | One more duplicate (SSOT-01) |

**The Impact Map is used twice.** At the start it is the gate in; at the end it is the close-out
checklist. Every field answered "affected" needs a real deliverable next to it:

| Field | Deliverable at close-out |
|---|---|
| CALLERS | Every caller updated, or confirmed unaffected |
| DATA | Migration + rollback plan |
| CONTRACT | Version / coexistence window + client side notified |
| RACE | A duplicate guard (unique key / idempotency key) |
| HISTORY | A test proving old documents still give the same numbers |
| TEST | A test that really fails if the code is wrong |
| OBSERVE | The log/metric/alert you added |
| DELETE | The commit that deletes the old code, or a line in `CONSOLIDATIONS.yaml` |

Write it to `docs/impact/<date>-<task-name>.md`, not into chat. Chat disappears; files stay.

---

## Ask Gate — business uncertainty

Wrong code can be fixed. **A wrongly guessed business rule becomes wrong data that cannot be fixed
retroactively.** That makes this gate more important than anything else in this file.

Tag every statement about business behaviour with its evidence level:

```
PROD      seen in real data / real behaviour of the running system   ← trustworthy
DB        seen in the schema / SPs / data in the real database
TEST      confirmed by a test
HISTORY   seen in git log / change history
SOURCE    seen only in the repo's source code                         ← not enough to say "the system does this"
ASSUMED   a guess                                                     ← fine in a draft; by default do not close or deploy with one open
```

**Ask by default** when the uncertainty falls in one of these groups, however confident you are.
Whether to send a draft with the question or stop empty-handed is decided under
[Stop conditions](#stop-conditions). If the user has said "no questions" or "decide yourself",
proceed on your proposed answer and record it as an assumption (below).

- money, tax, discounts, cost, rounding
- stock quantities, stock deduction, reservations
- permissions: who may do what
- workflow states and order ("can it be cancelled after confirmation?")
- historical data and effective dates
- which behaviour is "right" when two existing places give different results

**Ask without wasting the answerer's time.** They are the only one who can answer, so do not drip
questions one at a time.

1. Batch the questions: at most 3 per round.
2. Every question **proposes the answer you believe is right**, with the reason and evidence level,
   so the reply can be "yes" or "no".
3. State briefly what happens under each option if the answer is wrong.
4. Finish everything that does not depend on the answers. Build the dependent part as a draft on the
   answers you proposed in step 2, and send it with the questions in the same reply.

```
❓ What should a duplicate shipment confirmation (double click) do?
   I believe: the second one must be rejected, not create a new document
   Evidence: DB — there is a unique index on DocNo, but the SP catches the error and returns 0 (SQL-16)
   If I'm wrong: a duplicate shipment document and stock deducted twice
   A "yes" is enough.
```

Any point you proceed on without an answer goes in the Impact Map's ASSUMPTIONS field and **becomes
one test**, so the day you learn the guess was wrong there is exactly one place to change.

---

## Router — which lenses for which task

Read only the lenses that match the task; do not load the whole catalog. Codes are category
prefixes in `anti-pattern-check/HELL-CATALOG.md`.

| Task | Lens order |
|---|---|
| Build something new · add a dependency | **search-first** (cheapest source first, stop when found, one-line record) → ponytail → AI-17 (a new dependency needs approval) |
| Add/change a feature that **writes data** | Impact Map → business-rules → ponytail → anti-pattern-check core → API → CODE → TXN → DATA → SSOT → OBS → TEST |
| Build or change a **screen / component** | **ui-composition** (survey what exists → page layout → piece contracts → state table → look at it for real) → FE → ARCH-21 → business-rules (if the screen calculates or decides anything) |
| Change a **read-only** screen/report | ponytail → FE → PERF → TIME (if dates/money) → ARCH-21 (buttons use the same rule as the command) |
| Fix a bug | archaeology → business-rules (bug or intended rule?) → **test-integrity** (a test that is red because of this bug exists before the fix) → anti-pattern-check core → categories matching the symptom → TEST-14 (leave a regression test) |
| **Performance-sensitive work**: a hot path, large or growing n, a loop over data, query design, "the SP is slow" | **performance** (size of n now and in two years → complexity budget per user-facing operation → data structure / index / pagination / batching → measure before optimising) → archaeology (if existing code) → SQL → DATA → PERF → TEST → SSOT (if you find duplicates on the way) |
| Refactor / merge code | archaeology → SSOT (cycle C) → LEG → TEST-08 characterization → ponytail |
| Design a whole new system · choose an architecture · someone proposes a cache, queue, service or new layer | **system-design** (measure size → shape for the scale → decide layer by layer → evidence table before adding complexity) → architecture → ARCH → API |
| Design new tables or a new database | **data-modeling** (business vocabulary → truth owner → keys → constraints → history → indexes) → conventions → DATA → business-rules |
| Add a new module · unsure where code belongs · split something that grew too big | **architecture** (follow the existing structure first → dependency direction → contracts at the edges → ADR) → ARCH → SSOT → ponytail |
| **Keep the project one shape**: a new module of an existing kind · modules of the same kind drifting apart in layout, names or layers · adding a scaffold or a check that new modules match | **repo-blueprint** (one scaffold per module kind, a machine check that a new module matches) → **architecture** (layers and dependency direction inside the module) → conventions → ARCH |
| Write or change tests · red test · red CI | **test-integrity** (wrong test or wrong code, decided from the requirement) → TEST → business-rules (which rule the expected value comes from) |
| Review a PR · prepare yours for review | **peer-review** → proof (your own change) → the categories the diff touches |
| Integrate an external system (SAP/API/webhook) | INT → API → ERR → TXN (idempotency) → OBS → SEC |
| Batch job / scheduler | JOB → TXN → TIME (cutoff) → OBS → ERR |
| Schema change / migration | **data-migration** (six-step plan) → Impact Map (focus on DATA + HISTORY) → DATA → SHIP-05..07 → SSOT-13 → TEST |
| Move data across tables/databases · merge two tables that hold the same thing | **data-migration** → archaeology (how the existing thing works) → SSOT cycle C → business-rules (definitions of the fields being moved) |
| Forms · PDFs · documents people read, print or sign | **document-craft** (find the real document in use → lay out the page → source of every number → render and look) → FILE → TIME → business-rules |
| Reports / exports | **document-craft** (if people read or print the output) → FILE → TIME → PERF → SEC-14 (masking) → business-rules (numbers come from the same source as the screen) |
| Take over a repo or someone else's work · unfinished work · buggy work · messy structure | **takeover** (make it run → inventory → safety net → decide part by part → merge duplicates → restructure) → archaeology → SSOT (cycle C) → LEG → repo-blueprint |
| Start a new project or system | **kickoff** (interview → business rules → options → walking skeleton → repo layout → hand-over) |
| Plan or design still fuzzy · the user says "grill me" | **grill-with-docs** (runs `grilling` + `domain-modeling`) |
| Domain terms unclear or used two ways | **domain-modeling** (glossary, ADRs) → conventions (term → code name) |
| A feature with no known user · write user stories · order a backlog · plan or review a sprint | **product-context** (source labels on user data → persona → acceptance criteria → iterations) → business-rules (if money, stock, permissions or status) |
| Lay out or restructure a repo · agents get lost or ask the same thing again · instruction file too long | **repo-blueprint** → conventions → architecture (inside the code folders) |
| Set up CI/CD · deploy · release · write a runbook | **delivery** → SHIP → CFG → OBS → data-migration (if there is a migration) |
| Write or review Kubernetes manifests · move to Kubernetes · someone proposes it | **kubernetes** (needed at all? → app contract → manifest baseline → cluster guardrails) → delivery → SHIP → CFG → SEC → OBS |
| Touches login, permissions, secrets, file upload or an exposed endpoint · pre-release security review · repo and pipeline settings · granting tools to an agent · suspected breach or leaked secret | **security** (classify → threat model → identity and permissions → data crossing boundaries → secrets → dependencies and pipeline → pre-release checks → incident response) → SEC → PDPA (if personal data) → OBS-11 |
| "Why does the system work like this?" | archaeology only; by default no code edits in that round |
| Health check of the whole repo | `/nohell-dig` (dig history) → `detect-sqlserver.sql` (SQL Server shops only) |

**Lenses on every non-trivial task, without choosing:** the lane's search · ponytail (does it need
writing at all) · the 12 anti-pattern-check core rules · Ask Gate · Impact Map or the fast-lane mini map · proof
(before saying done).

**Before opening the catalog for the first time in a project, answer these four and write them
down.** Every catalog entry has an `Applies to` column; filtering once up front is cheaper than
skipping irrelevant entries every time.

```
Database:   none / any RDBMS / SQL Server
Core logic: in the app / in stored procedures
Front end:  web / not web
Language:   TS-JS / .NET / other
```

A project with no stored procedures skips 7 entries · not SQL Server skips 13 more · not web skips
17 more.

---

## Stop conditions

When you hit one of these, the default is to involve the owner. What you choose is *how*.

**The default is draft, then ask.** If this round only edits files in the working tree and nothing
has run against real data, build a draft on the answer you believe is right and ask at the end of
the same reply. A wrong draft is deleted with one command; a round-trip the owner spends answering
before seeing anything cannot be given back. An explicit instruction to proceed on any point below
wins ([Overrides](#overrides)).

| # | What you find | What to do by default |
|---|---|---|
| 1 | A business rule still at `ASSUMED` that involves money/stock/permissions/historical data | Draft on the answer you believe is right, then ask |
| 2 | The same logic in more than one place, **giving different results** | Draft following the place with the higher evidence level; do not change the other place to match on your own; ask which is right |
| 3 | The task must touch data that already exists in production | Write the script as a draft with a rollback; **do not run it** until answered |
| 4 | What the user asks for contradicts what the code/data says the system actually does | Draft what was asked and raise the contradiction as the first item of the reply. If doing what was asked would make data wrong or leak permissions, draft the evidence-backed path instead and say how it differs from the request |
| 5 | Scope has grown past twice the initial estimate | Deliver the part inside the original scope; ask before drafting the excess |
| 6 | You must delete or change something others/other systems use, and you do not know who | **Stop empty-handed**: do not delete or change; you may draft only new things placed next to the old |
| 7 | The easiest fix is "add a flag/parameter" to something already big (SQL-01, SSOT-03) | Draft the path without the flag, then ask. If the user asks for the flag, add it and note it in the ledger |

**Stop empty-handed** means do nothing and draft nothing; only ask. It is the default when:

- the action is irreversible or leaves the machine: running against a real database, deploy,
  migrate, deleting data, sending to an external system, push, or merge
- row 6 of the table applies
- you would have to change or delete a test that guards money, stock, permissions, document status
  or historical data (`test-integrity`, test-edit condition 5)
- you cannot yet answer the Impact Map's WHAT field, i.e. you do not know what to draft

If the user explicitly told you to take that action ("deploy it", "run the migration", "push"),
take it, with at most one risk line ([Overrides](#overrides)).

**A draft you send has all four of these.** Missing one means you guessed and shipped:

1. The first line says it is a draft, how many answers it waits on, and that it should not be merged
   or deployed until they arrive.
2. Every assumption is numbered (`A1`, `A2`) in three places: the Impact Map's ASSUMPTIONS field, a
   comment on the code line that depends on it, and one test that guards it.
3. The questions are at the end, in the Ask Gate format, and say which part of the draft changes if
   the answer is "no".
4. The close-out report follows the template below, and its "Assumed" line is not empty.

---

## One task at a time; stay in scope

- One concern per PR. When you find other problems on the way, **note them in the ledger**; do not
  fix them now (except a P1 that makes data wrong: stop and report).
- Do not touch files outside the Impact Map without saying so.
- If the Impact Map has to change mid-task, append to the same file; do not change it silently.

## Hand-over that someone who forgot can read

Before writing the report, finish `proof`: run the real checks in this round, make a test go red,
read your own diff, and sweep leftovers. The `proof` evidence block is the source of the "Proof"
line below. With no real run, write that it is not proven yet.

The close-out report is no longer than this:

```
Did:           <one sentence a user understands>
Touched:       <actual files/SPs>
Business rule: <statement + evidence level + who confirmed>
Assumed:       <unanswered assumptions + the test guarding each>
Proof:         <commands run and real results seen, not "tests pass">
Breakage shows in: <which log/metric>
Rollback:      <command/steps>
Not done:      <what is left + which ledger line>
Searched:      <full lane only: what was searched, one line>
Skipped:       <defaults skipped and who decided, or "none">
```

**"Tests pass" is not "the business is right".** A test only confirms the code does what the test
says. A test written from a wrong understanding confirms that wrong understanding with confidence.
The final judges are real data and the people who know the process.
