---
name: product-context
description: >
  Collect the product context an agent needs before building: problem, personas, journeys, success
  metrics, scope, constraints and quality, each labelled with its source. Turn it into a backlog
  with acceptance criteria, run goal-driven sprints, review with real users, measure after release.
  Load when it is unclear who a product or feature is for, when writing user stories, planning
  sprints or ordering a backlog, or when built features go unused.
license: MIT
---

# product-context — building what was asked is not the same as building something people use

A one-paragraph request carries only a small part of what the requester knows. The rest is in their
head: who uses it, where, what hurts today, what counts as good enough. An agent without this fills
the gap with an average user who does not exist, and produces something that works correctly that
nobody wants to use. Every test is green, and no check in this pack catches it.

See principal-engineer § Overrides.
See principal-engineer § Solo or team.

This file says what to collect, how to ask, where to keep it so the next session can continue, and
how to slice the work into iterations.

`kickoff` phase 0 asks the first seven questions to get started and writes the result as a
**record**. This file takes over from there: it turns those answers into a **register** that stays
true for the life of the product, and uses it to drive work one iteration at a time.

---

## Two core rules

1. **Do not invent users.** Every line of product context carries a source label. A persona an agent
   writes from general knowledge is fiction, and it is more dangerous than none because it reads as
   credible (`AI-06`).
2. **The requester sets the order.** The agent may propose an order with reasons, but does not
   reorder, add work or change the iteration goal on its own (`TEAM-11`).

Source labels have three levels. They apply the Ask Gate's `ASSUMED` to product context.

```
OBSERVED   seen from real users: watching them work · their own words · usage data · documents they use   ← reliable
STATED     told by the requester or someone on the team who is not a user                                  ← usable; note who said it
ASSUMED    filled in by the agent                                                                           ← needs a way to check and a date to check by
```

If a whole piece of work rests on `ASSUMED`, build the cheapest part that tests the assumption first,
and hold the rest.

---

## The seven steps

### 1. Check what already exists

```
□ docs/product/ and docs/kickoff/ in the repo
□ the team's ticket system and open work
□ what users use for this job today: spreadsheets · paper forms · an old system
□ available usage data: logs · dashboard numbers · user-reported issues
```

Do not re-ask what is already written; confirm it is still true. Anything asked a second time means
the register has a gap (`TEAM-02`).

### 2. Collect ten topics

| # | Topic | You must be able to say | If unknown |
|---|---|---|---|
| 1 | Problem | What hurts today, how often, what it costs, and the current workaround | You solve a problem nobody has |
| 2 | Users | Who, in what role, where, on what device, how often, how skilled | You design for a desk worker when the user stands in a loading yard |
| 3 | User journey | Where the main task starts, which steps it goes through, when it ends, where it often gets stuck | Every screen exists but they do not connect into a task |
| 4 | Success metric | Which number must move, its value today, the target, where it is measured | You never know whether it worked |
| 5 | Scope and non-goals | How far this iteration goes, and what is deliberately left out | Scope grows every week |
| 6 | Stakeholders | Who decides, who pays, who is affected, who maintains it after release | It gets blocked at the end by someone never asked |
| 7 | Constraints | Deadline, budget, people, required stack, binding law and policy | You pick a good option that cannot be used |
| 8 | Required quality | How fast, how many concurrent users, how long it may be down, who may see which data, which languages | Quality is guessed at an average and falls short where it matters |
| 9 | Data and vocabulary | Real sample data, volumes, and the words users use for things | Screens use words users do not understand, and break on real data |
| 10 | Risks | What must be true for this to work, and which wrong assumption costs most | You learn the assumption was wrong after it is built |

- For topic 8, use the nine characteristics of ISO/IEC 25010 as a checklist, per the table in
  `proof`. Pick only those this work needs numbers for.
- Topic 9 feeds `GLOSSARY.md` (`domain-modeling`); `conventions` gives those terms their code names.
- Rules about money, stock, permissions and status are not in this table; follow `business-rules`.
- Ask only where the answer would change what gets built. A bug fix does not need all ten (see
  scaling below).

### 3. Ask in a way that gets real answers

- **Ask for artefacts before explanations.** The spreadsheet in use, a real filled-in form, five rows
  of real data, a screenshot of the old system. These are `OBSERVED` and answer several questions at
  once.
- **Ask about the last time it really happened.** "The last time you closed the day's totals, what
  did you do and where did you get stuck?" gets facts. "Would you use this button?" gets opinions
  that often do not match what people do.
- **The requester and the user are usually different people.** Label the requester's answers
  `STATED`, then propose the cheapest way to get `OBSERVED`: fifteen minutes with one user, or
  watching one round of their work.
- Ask about intent one question at a time; batch factual questions together with your guessed
  answers, per `kickoff` phase 0 and the Ask Gate in `principal-engineer`.
- Do not ask people what you can find yourself in the repo or the data.

### 4. Write personas you can decide with

A persona exists to answer one design question: "what would this person do here?" Cut any line that
changes no decision. Age, hobbies and a smiling photo do not help you choose a button size.

```
# Night-shift receiving clerk (primary user)        Source: STATED — warehouse lead 2026-12-08
Does:              receives goods, scans pallet by pallet, about 200 scans per shift
Where, with what:  receiving yard · Android phone · wears gloves · signal drops intermittently
Needs:             each scan done in one go, no walking back to a computer
Pain today:        writes on paper and keys it in the next morning; totals are off every day
Design impact:     large buttons · no typing · keeps working when the signal drops · guards against double taps
Unknown:           does everyone read the interface language fluently → ask the warehouse lead before writing alert text
```

- One primary user per product, plus secondary users only where behaviour truly differs. Merge
  personas that differ only by name.
- People who do not use the screen but are affected (approvers, auditors, report recipients) go in
  the stakeholder list.
- The "Design impact" line is what `ui-composition` and `document-craft` use directly.

### 5. Turn it into a ready backlog

One item is one behaviour the user can see the result of, written so you can check whether it is
done.

```
## Receive goods while offline                           Rank 3 · User: receiving clerk · Metric: daily count discrepancy
As a receiving clerk, I want to keep scanning when the signal drops, so I do not write on paper and key it in later.

Acceptance criteria
- Signal drops, then pallet PL-0042 is scanned   →  the entry appears in the outbox, tagged "pending"
- Signal returns                                 →  queued entries are sent in scan order and the tag disappears
- The same pallet is scanned twice while offline →  the system accepts it once and flags the second as a duplicate

Out of scope: editing entries in the queue
Unknown: how many hours the queue may wait before the lead is alerted  (ASSUMED: one shift)
```

- Write acceptance criteria as examples with real values. Each becomes one test and is the source of
  the expected value, per `test-integrity`.
- Slice vertically: each item runs from screen to data and actually works. An item like "build all
  the tables first" gives users nothing to try.
- An item that cannot name a user or a metric is still a question for the requester, not work.
- All work goes through one backlog, including work requested in chat (`TEAM-03`) and the tech debt
  that needs a slot in each iteration (`TEAM-14`).

**Ready** when every box is ticked:

```
□ names the user and the metric this item moves
□ acceptance criteria are examples with real values, including at least one failure case
□ no money, stock, permission or status rule is left at ASSUMED
□ real sample data is available to try
□ dependencies on other systems or people are known
□ small enough to finish and prove within one iteration; otherwise slice it
□ someone who was not in the conversation could build it from the item alone: data and specs
  linked, no "as discussed" (team: a teammate; solo: a later session)
```

A ready item big enough to need detail is written as `docs/specs/<name>.md` per `repo-blueprint`.

### 6. Run in iterations

Iterations are short enough to get an answer from users before investing more. Start at one to two
weeks (the Scrum Guide caps a sprint at one month).

| Moment | What the agent does | Output |
|---|---|---|
| Iteration planning | Proposes an iteration goal as one sentence about a user outcome, and ready items that fit. The requester chooses | Iteration goal · accepted items · an Impact Map per item |
| During the iteration | Finishes one item to the definition of done before opening the next. Logs progress in the iteration file: done, next, blocked | A log the next session can read and continue from |
| Interruption or scope change | Stops and asks the requester which item to trade. Does not quietly take on more or cut quality to make the date | A new written agreement (`TEAM-05`) |
| Review | Has the requester, and real users where possible, try the working result. Records what they do and say as `OBSERVED` | An updated register · an adjusted backlog |
| Retrospective | Finds where this iteration's process got stuck. A problem seen a second time becomes a rule in `AGENTS.md`, a CI check or a hook | One or two changes for the next iteration |

**Definition of done** for one item (`TEAM-04`):

```
□ every acceptance criterion has a test that can really fail, and passes with real code   test-integrity
□ the proof evidence block is complete, at level RAN or above                             proof
□ replaced old code is deleted and changed registers are updated in the same commit
□ it is on an environment the requester can try                                           delivery
```

An item that does not meet this definition is not shown at review and goes back to the backlog. Do
not report "90% done".

- An agent's time estimate is an estimate. Give a range with the unknowns, and do not let it become a
  promise on the requester's behalf (`TEAM-10`).

The rhythm scales to who is in it:

| | Solo | Team |
|---|---|---|
| Backlog | `docs/product/backlog.md`, one file, top is next | The team's board; `backlog.md` only points to it (see "Where to keep it") |
| Who sets the order | You, as requester; the agent proposes with reasons | One named person (`TEAM-11`). A request from anyone else goes onto the board, not straight into the iteration |
| Cadence | A weekly review of about fifteen minutes: what shipped, what the metric did, re-rank the top five. The iteration file replaces the stand-up | The team's planning, review and retrospective, plus refinement: items made ready (step 5) with the people who will build them, before planning |
| Review | The requester is often the user: try it yourself on real work, not on demo data | The person who owns the order attends, so what users do reaches the order directly |

### 7. Measure after release, then update the register

- Compare the topic 4 metric with its baseline after release, over the agreed period, following the
  post-release checks in `delivery`.
- What users really do replaces `STATED` and `ASSUMED` in the register with `OBSERVED`.
- Remove assumptions proven wrong from the register; the reason stays in the iteration log.
- For a released feature nobody uses, propose deletion to the requester. Unused code costs as much to
  maintain as used code.

---

## Where to keep it

```
docs/product/
├── brief.md       ← register · one page: problem · primary user · metric · scope · non-goals · constraints · stakeholders
├── personas.md    ← register · step 4
├── journeys.md    ← register · main journeys step by step, and where they get stuck
├── quality.md     ← register · required quality as measurable numbers
├── backlog.md     ← register · ordered, top is next
└── sprints/       ← record · one file per iteration: goal · accepted items · progress · review · lessons
```

- If the team already has a ticket system, the backlog lives there only and `backlog.md` is just a
  pointer and how to access it. No second copy (`SSOT-01`). If the agent cannot reach that system,
  export the current iteration's items to `docs/generated/` with a script.
- `brief.md` is one page and is listed in the routing table of `AGENTS.md`. Other files load only for
  the work that uses them: `personas.md` for screen work, `quality.md` for design and deployment work.
- Every line in a register has a source label and a date. Treat an unlabelled line as `ASSUMED`.
- Real users' personal data (names, phone numbers, identifiable quotes) stays out of the repo; write
  roles instead.

---

## Scale to the task

| Work | How much to collect |
|---|---|
| Bug fix or copy change | Nothing new. Check only which user hits it and what the existing acceptance criteria say |
| Small feature in a product that has a register | One backlog item with acceptance criteria, and confirm the persona still holds |
| New feature that changes how users work | Topics 1-5 and 10 · the journey for the changed part |
| New product | All ten · personas · first-iteration backlog, via `kickoff` |
| Internal tool the requester uses personally | A half-page `brief.md`. The requester is the user, so their answers can be `OBSERVED` |

---

## Deliverables

```
Primary user:   <role> · source <OBSERVED | STATED | ASSUMED> — <who, when>
Problem:        <one sentence> · today's workaround: <what>
Metric:         <number> from <baseline> to <target> · measured in <where>
Non-goals:      <list>
Still ASSUMED:  <list + how to check + date to check by>
Backlog:        <n ready items> · next: <name>
Iteration goal: <one sentence>   or   no iteration planned yet
```

Plus the files in `docs/product/` that have real content.

---

## Related

| Topic | See |
|---|---|
| Starting a new project end to end | `kickoff` (this file expands phase 0 and takes over after phase 5) |
| Money, stock, permission and status rules | `business-rules` |
| Applying personas to screens and documents | `ui-composition` · `document-craft` |
| Acceptance criteria becoming tests | `test-integrity` |
| File locations and loading layers | `repo-blueprint` |
| Sources for the iteration rhythm (iteration goal · definition of done · review · retrospective) | `docs/industry-practices.md` in the source repo |
