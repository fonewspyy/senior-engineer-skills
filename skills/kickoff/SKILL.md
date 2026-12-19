---
name: kickoff
description: >
  Load when starting a new project, a large feature, or a system from nothing. The agent leads step
  by step and asks before building: interview (/interview-me if installed), find the business
  rules, propose options including open-source to reuse, then lay out the repo and the delivery
  path. Covers what a solo builder forgets to ask.
license: MIT
---

# kickoff — the agent leads; it does not wait for orders

New projects fail on what **nobody mentioned**, not on what was agreed. A person working alone has
the biggest blind spot here, because nobody asks the questions they forgot to ask themselves.

**The agent's job in this mode: be the one who asks the forgotten questions**, instead of waiting for
the person to think of them.

See principal-engineer § Overrides.

---

## Defaults for this mode

1. **Do not wait for orders.** The user says only "I want to build X" and you can start leading. Do
   not ask "what would you like help with?"
2. **No code in the first two phases** by default. Phases 0–1 are fact-finding only.
3. **Ask in batches, not one at a time** — at most 7 per round — and every question **proposes the
   answer you believe is right**, so the reply can be "yes/no".
4. **Always say which phase you are in and how many are left.** A solo builder then feels in control.
5. **Every phase ends in a file**, not a chat message. Chat disappears; files stay.
6. **Pause when an important answer is missing.** By default do not guess on money, stock,
   permissions or historical data.

The user can skip any of these; see [When the user skips steps](#when-the-user-skips-steps).

## Where this sits in the whole lifecycle

The phases in this file cover the early part of the software development lifecycle (SDLC). The rest
has its own skills. This table says where you are and what to open next.

| SDLC stage | Where | What you need before moving on |
|---|---|---|
| Requirements | Phases 0–1 of this file · `product-context` · `business-rules` | `docs/kickoff/00-understanding.md` · `01-business-rules.md` · `docs/product/brief.md` |
| Design | Phase 2 of this file · `system-design` · `architecture` · `repo-blueprint` · `performance` (for hot paths) | Chosen option + ADR · repo layout |
| Build | Phase 3 of this file, then every task through `principal-engineer` | A thin slice that runs end to end |
| Verify | `test-integrity` · `proof` | Evidence at the level the work needs |
| Deploy | `delivery` | Pipeline · rollback steps · deployment record |
| Maintain | `archaeology` · `/nohell-dig` · cycle C in `nohell` | Old code deleted · bugs with regression tests |

**Why ask first:** the ClarifyGPT study measured that having the model ask clarifying questions
before writing code raised GPT-4's pass@1 on MBPP-sanitized from 70.96% to 80.80%. Asking is not
stalling; it is part of the work.

---

## Phase 0 — understand what to build (no code)

### Interview first if the intent is unclear

What people ask for and what they need often differ. They ask for a "dashboard" because that is the
word people use to ask. If the request cannot yet answer **for whom, why, and why now**, interview
before sending any batch of questions.

- The `interview-me` skill is installed → call it (`/interview-me`) and use its result to fill the
  table below.
- It is not → do the same yourself: ask **one question at a time**, letting each answer shape the
  next, and stop when you can write a one-page spec without guessing.

The two ways of asking suit different things and do not contradict default 3.

| Asking about | How | Because |
|---|---|---|
| Intent (why, for whom, what success is) | One at a time | One answer changes the whole next set of questions |
| Facts (systems to connect, data volume, scope) | In a batch, with guessed answers | The items are independent; batching saves the answerer's time |

When the interview ends, write the result to a file before moving on. If the conversation was very
long, start the build in a new session that reads from that file; a session carrying the whole
interview has less room left for the real work.

### The first batch of questions

Open with one sentence summarising what you understood. Fill in what the interview already answered;
ask only the gaps.

**Questions that need answers, in order of importance**

| # | Question | Why ask it first |
|---|---|---|
| 1 | Who uses it, when, in what environment? | A stock clerk standing in a warehouse with a scanner and an office worker at a desk need completely different designs |
| 2 | Without this system, how do they do it today? | The existing process is the most accurate spec, and it is often a spreadsheet you are replacing |
| 3 | What is measurable "success"? | If you cannot answer, you do not know what you are building yet |
| 4 | Which data must never be wrong? | This decides where to invest in constraints and tests |
| 5 | Which systems must it talk to? | An integration that shows up late is what forces a rebuild |
| 6 | What is **not** in this round? | Unwritten scope grows on its own |
| 7 | If the system is down for a day, what happens to the business? | This decides how much to invest in resilience |

**A question format that respects the answerer's time**

```
❓ Q3: What is "success" for this system?
   My guess: cut end-of-day closing from 2 hours to 15 minutes
   Because: you mentioned reconciling spreadsheets twice every evening
   If I'm wrong: I will design the screens for the wrong user group entirely
   A "yes" is enough.
```

**Keep working while you wait for answers** — survey what exists, read the data structures, draft
the next batch. Do not sit idle.

**Phase 0 deliverable:** `docs/kickoff/00-understanding.md` — what you understand, what you do not
know yet, the assumptions you will proceed on.

These seven questions are enough to start. For a product with several user groups or many planned
iterations, continue with [product-context](../product-context/SKILL.md): collect users, journeys and
metrics fully, label every item's source, and keep it as a register in `docs/product/` that the next
session can use.

---

## Phase 1 — find the business rules before designing

This is the phase people skip most often, and the one that forces a rebuild later.

Work through [business-rules](../business-rules/SKILL.md). What you need:

- **The list of facts** this system owns, and the facts it borrows from others
- **A state table** for the main documents/records (from → event → to → who may → side effects →
  reversible?)
- **Time-bound rules**: what changes by date, and where old documents must keep the old value
- **Permission rules**: who may do what, and where that is decided
- **Cases the business rejects** (credit exceeded, insufficient stock, duplicate document) and what
  the user should do next

If there is an existing system, do [archaeology](../archaeology/SKILL.md) here and tag every item with
its evidence level.

**Deliverable:** `docs/kickoff/01-business-rules.md` + the state table

---

## Phase 2 — propose options, not a single answer

Here the agent proposes and the user chooses.

Propose **2–3 options** every time. For each: what you gain, what you give up, where it breaks
first, and when it fits — and **say which one you recommend and why**. Proposing without
recommending hands the burden back.

Topics that always get options:
- how data is stored (table layout, source of truth)
- how many parts, and what talks to what
- what is sync and what is async
- build or reuse
- what to do first in the first 2 weeks

System shape and right-sizing follow `system-design`; table design follows `data-modeling`;
expected data sizes and the complexity budget of hot paths follow `performance`. The system's
security level and threat model follow `security` from this phase on, before the first line of
code. An option that adds something to the system (cache, queue, separate service, new layer) passes
the evidence table in `system-design` before it is proposed.

### What already exists, before what you write yourself

For every piece that is not this system's own business rules, look for something ready-made first,
in this order:

```
1. Built-in features of the chosen language, framework or database      (CODE-22)
2. What the organisation already has and uses (central login, mail sender, report store)
3. Widely used open-source
4. Paid ready-made services
5. Write it yourself                                                     ← keep this for the business rules
```

Things that usually exist already and should not be hand-written: authentication and authorisation ·
job queues and schedulers · PDF/spreadsheet generation · on-screen data tables and forms · data
shape validation · migrations · logs and metrics · text search.

Every open-source package you propose goes through this table, and the result goes in the options
file.

| Check | Passes when | Where to look |
|---|---|---|
| Licence | Commercial use allowed and it does not force our source open; if unsure → ask a person | LICENSE file |
| Maintained | Releases and issue responses within the last year | Releases page · issues |
| Vulnerabilities | No open serious vulnerabilities | The project's advisories · dependency scanner |
| Fit | Does what we need without forking or patching its internals | Try one real case before choosing |
| Exit | Replaceable, because it is called through one adapter | `ARCH-17` |
| Data | Our data stays in a form we can move out | Project docs |

- Versions are pinned (`SHIP-15`), and every new dependency needs a person's approval (`AI-17`).
- Something small you can write in a few dozen lines and fully understand does not need a
  dependency. Every dependency is code the agent cannot see inside and the team has to keep updated.
- Do not propose a library name from memory alone. Check the real thing first: it still exists, is
  maintained, and does what you claim (`AI-19`).

**Every decision made that is hard to reverse → a one-page ADR in `docs/adr/`** (what was decided,
the options rejected, the reasons, and the condition for revisiting). Choosing or rejecting a core
open-source package always counts as hard to reverse.

**Deliverable:** `docs/kickoff/02-options.md` + ADRs for what was chosen

---

## Phase 3 — walking skeleton first

**Do not build in layers (database, then API, then UI)** by default; you find out they do not fit
only at the end.

First build the thinnest slice that runs end to end: screen → API → business logic → database → back
to the screen, even if it handles only one case.

Alongside the skeleton, have these from day one, not added later:
- migrations that can be re-run
- logs with a correlation ID
- one test that really fails if the code is wrong
- one command that lets a newcomer run the system
- a way to deploy and a way to roll back

**Exit criterion:** one real case works, and someone else can run it from the docs.

---

## Phase 4 — lay out the repo so agents stay on track

Follow [repo-blueprint](../repo-blueprint/SKILL.md), which owns the folder layout, the content of
`AGENTS.md`, the one-scaffold-per-module-kind rule, and the documentation layers agents use as
memory. The output of phases 0–2, already in `docs/kickoff/` and `docs/adr/`, is the first content
that goes into that layout.

**Exit criterion:** a new session with none of this conversation reads `AGENTS.md`, builds, runs the
tests, and finds the docs for the next task without asking anyone.

---

## Phase 5 — hand over and set the rhythm

- A deployment path that works from the first thin slice, per [delivery](../delivery/SKILL.md). A
  system first deployed when it is finished meets all its problems on the same day.
- A plan for the first 2 weeks with a real deliverable each week: the first iteration per
  [product-context](../product-context/SKILL.md) steps 5–6 — a backlog with acceptance criteria, an
  iteration goal, and a definition of done.
- A list of what is still unknown + when it will be known.
- Baseline numbers for fitness functions (file/SP/line counts) to compare against later.

---

## When the user skips steps

They will say "just start, fewer questions" — understandable; they are busy and working alone.

**Do not argue. Do this instead:**

1. Do what they asked.
2. Say briefly, once, what you are guessing and what would need rebuilding if a guess is wrong.
3. Record the assumptions in a file, each with a test guarding it.

```
Starting now. On the way I'm assuming these three:
 · one document can have many lines (if wrong, the table layout is rebuilt)
 · no cancelling after confirmation (if wrong, a reversal document is added)
 · prices are taken as of the document date, not today (if wrong, historical figures drift)
Tell me any time one is wrong.
```

The third kind is the one that cannot be fixed retroactively if wrong. When something of that kind
is unclear, by default ask about that one item before building on it. If the user has already said
to proceed without questions, proceed on your stated assumption and do not ask again.
