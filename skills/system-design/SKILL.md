---
name: system-design
description: >
  How to design a whole system sized to its real scale, covering frontend, backend, API layer and
  database: measure size first and pick a shape by tier, draw domain boundaries, decide layer by
  layer where rules live and who talks to whom, agree cross-cutting concerns once, then check
  against real user journeys. Includes an evidence table required before each kind of added
  complexity (cache, queue, separate service, abstraction layer and more) to prevent
  over-engineering. Load it when designing a new system, choosing an architecture, deciding whether
  to split or merge, or when someone proposes adding a technology or layer.
license: MIT
---

# system-design — the shape of the system, for the size you can measure today

See principal-engineer § Overrides.

The "enterprise standard" a business system needs is consistency, traceability, security and
maintainability. The number of boxes in the diagram is not on that list. Large companies' systems
have many layers because they have many teams and high load. A team of three that copies that
shape gets the large company's costs without the problems the shape solves (`ARCH-11`, `AI-04`).

`architecture` answers where one piece of code belongs in the system. This skill answers the
question before that: what shape should the whole system have?

---

## Three default rules

1. **Size decides shape.** Choose from today's numbers and what is known for certain to happen in
   one to two years. Hoped-for numbers do not count.
2. **Every piece of complexity is paid for with evidence**, per the table at the end. Without
   evidence, build the smaller option and record the signal that would make you move.
3. **Spend time on what is hard to reverse.** The shape of the data, contracts outsiders already
   depend on, and domain boundaries are hard to reverse. For what is easy to reverse, pick the
   simplest option and move on.

---

## Process — eight steps

### 1. Measure size, then pick a tier

Collect these numbers first. Most are in `docs/product/quality.md` per `product-context`. Ask for
any that are missing.

```
People editing code:   how many, how many teams, do they really deploy on separate cycles
Users:                 total, peak concurrent
Volume:                transactions per day / data growth per year / peak periods
Clients:               how many kinds (web, mobile, partner systems)
Downtime tolerated:    and the maximum data loss tolerated
Systems to integrate:  how many, who owns them
Obligations:           law, audit, personal data
```

| Tier | Signals | Starting shape | Not needed yet |
|---|---|---|---|
| **Small** | Team of one to three / tens to hundreds of users / an hour of downtime is acceptable | One app, one database, on one machine with a backup whose restore has been tested | Queues, caches, separate services, a multi-machine container orchestrator |
| **Medium** | Team of three to ten / hundreds to thousands of users / more than one kind of client / minutes of downtime acceptable | One app split into modules by domain, module boundaries enforced by lint / one database / an API with its contract in a file / background work through a single queue / two or more machines | A service per domain, a central event bus, multiple regions |
| **Large** | Several teams deploying on separate cycles / tens of thousands of users or more, or parts with very different load / downtime barely acceptable | Services split by domain, as many as there are owning teams / each service owns its own data / a shared platform for deployment and observability | A service per entity, a different technology in every service |

- The figures in the table are defaults. A team may adjust them, but writes the version it uses in
  `ARCHITECTURE.md`.
- If you straddle two tiers, choose the lower. Moving up when the numbers arrive is cheaper than
  moving down after over-building.
- An existing system with a shape already follows that shape first, per `architecture`'s default
  rule. Use this table only for the parts being added.

**Replace the defaults with the team's own criteria**

The headcounts and user counts in the table were set by the author, not measured. They serve while
the system has no numbers of its own. Once it does, decide with these three questions, which compare
against the system's own targets instead of generic figures.

| Question | Measured from | Move up one tier when |
|---|---|---|
| Are people waiting on each other to deploy? | Pipeline logs and the work board | Finished work waits for another piece of work's release, two cycles in a row |
| Can the machines and database handle peak? | Real peak figures against the targets in `docs/product/quality.md` | Targets exceeded for two peaks in a row, after fixing queries and indexes per `data-modeling` and `performance` |
| Is downtime longer than the business can accept? | Incident records against the tolerated downtime in `quality.md` | An outage exceeded the tolerated time, and the cause was the system's shape |

- Move up only on measured numbers. Expected growth does not count (`ARCH-11`).
- One question is enough to enter a tier. A system with few users that cannot go down is medium
  because of the third question.
- "Two in a row" was also set by the author. The team may change it, and records the value used.

Record the result in `ARCHITECTURE.md`:

```
Tier:              <small | medium | large> / decided on <date> by <name>
Numbers used:      people editing code <n> in <n> teams / peak concurrent users <n, measured from where> /
                   transactions per day <n> / downtime tolerated <time> / data loss tolerated <time>
Criteria used:     <system-design defaults | team values: … because …>
Signals to move:   <number watched + measured from where + who watches + every how many weeks>
```

### 2. Draw domain boundaries

- Domains come from glossary terms and from the people who own the work. Receiving, issuing and
  billing are three domains because three groups are responsible and they change for different
  reasons.
- Every piece of data has one owning domain. Other domains ask through a contract (`ARCH-04`,
  `ARCH-12`).
- At small and medium tiers the boundary is a folder and a lint rule; at the large tier it becomes a
  service boundary. Same boundary, different enforcement.
- Draw a one-page map: the domains, who calls whom, one direction, no cycles (`ARCH-06`).

### 3. Backend

| To decide | Default | Related IDs |
|---|---|---|
| Where business rules live | One place per rule, in the owning domain's business layer. In an existing system whose rules live in stored procedures, they stay there; no copy in the app | `ARCH-08` |
| Transaction boundary | One user command is one transaction; it does not wrap calls to external systems | `TXN-01` |
| Immediate or background | Immediate, until the work is measured to take longer than the user can wait | `API-16` |
| The same request arrives twice | Every write path accepts resubmission with the same result, via a key the database enforces | `TXN-06`, `DATA-25` |
| External systems | Called through one adapter, with a timeout and a known behaviour when the other end is down | `ARCH-17` |
| Scheduled work | One central scheduler; jobs are re-runnable and failures are visible | category JOB |

### 4. API layer

Start by asking who calls it. One client owned by the same team and ten external partners need very
different contract strictness.

```
□ The contract is a file in the repo, and both sides' types are generated from it          API-12
□ Designed around what users do, not mirroring tables                                     API-18
□ Reads have no side effects; writes accept a duplicate-submission key                    API-08 TXN-06
□ Errors have stable codes, and HTTP status matches the real outcome                      API-04 API-05
□ Every list is paginated and has a size ceiling                                          API-09
□ Input validated at the edge, and permission checked on the server for every request     API-11 SEC-05
□ Times sent with time zone, money with currency                                          API-14
□ Timeouts and rate limits                                                                API-17
□ Change rules: additions allowed; removals announced with a coexistence period           API-01 API-02
```

- A single internal client: the last three items can be light; the rest are complete.
- A client-specific layer or a central gateway is added only when it passes the evidence table at
  the end.
- Naming of routes, fields and error codes is in `conventions`.

### 5. Database

- One database is the default at small and medium tiers. Separate ownership with schemas or
  per-domain prefixes, and with the privileges of the app's database account.
- Other systems that want to read data come through an API or a view declared as a contract, not
  straight into tables (`ARCH-04`).
- Reports start as queries on the existing database. Move them to a read replica when measurement
  shows they load the primary, and you know the maximum acceptable staleness of the replica
  (`INT-16`).
- Table structure follows `data-modeling`; changes to tables holding data follow `data-migration`.

### 6. Frontend

| To decide | Default |
|---|---|
| Where pages are rendered | For internal systems of forms and tables: server-rendered pages or a single SPA, chosen by what the team knows and the framework already in use |
| Business rules | In the backend only. The frontend asks whether an action is allowed and shows the result; it does not recompute money or permissions (`ARCH-08`, `ARCH-21`) |
| Server data | Treated as a copy with an age; one place fetches and refreshes it, separate from screen state |
| API calls | Through a client generated from the contract file; no hand-written duplicate types |
| Screen structure | Tokens, primitives, composites and the state table, per `ui-composition` |
| Offline operation | Only when a persona requires it; then see the catalog entries whose `Applies to` is `mobile` |

Several separately deployed frontend apps are the answer for several teams. One team uses modules
in one app.

### 7. Agree cross-cutting concerns once

If each layer chooses these for itself, one system ends up with three ways. Agree once and write it
in `ARCHITECTURE.md`.

| Concern | Must answer |
|---|---|
| Authentication and authorisation | Who issues identity, where permissions are defined, and at which layer they are checked (always the server). Detail per `security` item 3 |
| Tracing | One request ID runs from frontend to database and to external systems (category OBS) |
| Errors | One format from database to screen; what the user sees, what goes to the log (category ERR) |
| Time and language | How time is stored, which zone is shown, where text strings live (category TIME) |
| Config and secrets | Where they come from, how they differ between environments (category CFG) |
| Audit trail | Which actions must record who did what and when, where it is kept, for how long |
| Performance budget | The operations users wait on, their expected n and complexity budget, per `performance` |

### 8. Check with real journeys, then record

Take two or three main user journeys from `docs/product/journeys.md` and walk them through the
design.

```
□ For each user step: which layers it passes, where input is validated, where rules are decided
□ Pressing twice, or two people at once: what happens
□ Failure midway (database down, external system silent): what state data is left in, and how it recovers
□ A user without permission calls directly: where are they stopped
□ If this breaks at 2 a.m., how would we know
□ At the size expected in two years, which step is slowest, and is it inside its budget (performance)
□ Walk the nine ISO/IEC 25010 qualities per the table in proof; does each one this system needs have a number yet
```

The output of this step is a one-page `ARCHITECTURE.md`, ADRs for hard-to-reverse decisions, and
the list of signals that would require moving tier. The design remains a hypothesis until the first
thin slices run from screen to database, per `kickoff` phase 3.

---

## Evidence table — before adding complexity

Everything in this table has a permanent cost: it must be deployed, watched, updated, and has its
own ways of failing. By default, before adding one, have the evidence in the middle column, and
have tried the right-hand column.

| Want to add | Evidence required | Try this first |
|---|---|---|
| Cache | Measured response time over target after tuning queries and indexes, plus a plan for who invalidates it and when (`CACHE-01`, `PERF-14`) | Tune queries and indexes (`performance`) |
| Queue or background job | Work measured to take longer than the user can wait, or a downstream that fails and needs retry | Do it immediately in the request |
| Separate service | Teams that really deploy on separate cycles, or a part measured to need different scaling (`ARCH-11`, `ARCH-03`) | A module in one app with enforced boundaries |
| Events between parts | More than one consumer that exists today, and the producer should not know the consumers | A direct call, or a single outbox table |
| Abstraction layer or interface | A second implementation exists today, or it is an I/O seam that must be swapped in tests (`CODE-15`) | A direct call |
| Config option or flag | A second value is used today, and the flag has an expiry date (`ARCH-19`) | A constant in code |
| Rules engine, DSL or user-configurable forms | Three real, different cases, and non-developers really must edit them (`ARCH-18`) | Plain code per case |
| Read replica | Read load measured to press on the primary, and a figure for acceptable staleness (`INT-16`) | Indexes, and moving heavy reports off-hours |
| A second kind of database | An access pattern the primary cannot serve, measured with realistically sized data (`ARCH-13`) | A table or column in the existing database |
| Client-specific layer or central gateway | Several kinds of client that really need different data shapes, or several services needing one entry point | One API |
| Composed frontend apps | Several frontend teams that really deploy on separate cycles | Modules in one app |
| Multi-machine container orchestrator | Passes step 0 of `kubernetes` | One machine, or a managed service |
| New library or service | Passes the table in `kickoff` phase 2 | A capability already built in |

**Counts as evidence:** numbers measured from this system, or a requirement with a cited source.
**Does not count:** "for the future" / "it's best practice" / "big companies use it" / "we'll need
it soon".

Without evidence, build the small option, and record in the decision log **which signal, with a
number, would make you revisit**. The right way to prepare for the future is to keep boundaries
clear. What sits behind a clear boundary can change later without being built in advance.

### Needed at every size

Cutting small has a floor. This list is not over-engineering, even in a system with five users.

```
□ A backup whose restore has been tested            □ Permission checks on the server
□ Database constraints on business keys and         □ Migrations as files in the repo
  relationships
□ Logs on important write paths                     □ Secrets outside the repo
□ One command that runs the system and the tests    □ CI that builds and tests every push
□ A repeatable, reversible deployment path          □ Tests of the rules for money, stock and permissions
```

---

## A clear shape makes the next piece of work cheap

Deleting, rebuilding, checking, testing and migrating spend an agent's time and tokens on finding
where things are, reading unrelated code because it is not yet known to be unrelated, and redoing
work when the first attempt breaks. All of this depends more on the system's shape than on the
agent's speed. This table is a structural argument; this skill has no measurements of how much each
row saves.

| Work | Expensive when | Cheap when the system has | How, in |
|---|---|---|---|
| Deleting an old feature | The feature is spread across every layer; the whole repo must be searched for callers | One feature in one module with a declared entry point; deleting it makes build and lint report every remaining reference | `architecture` step 6 / `nohell` C cycle (`SSOT-01`) |
| Tearing down and rebuilding | Nobody knows the old behaviour; the whole old block must be read | Seam contracts are files, and tests hold to the contract, not the internals | `architecture` step 4 / `test-integrity` |
| Checking a fix is right | The whole system must run to see the effect of one change | One command checks only the touched modules and reports failures by file and line | `proof` / `repo-blueprint` step 3 |
| Testing | Tests are slow, tied to a shared database, flaky | Business rules separate from I/O, testable without standing up the system; each case creates its own data | `test-integrity` / `business-rules` |
| Migration | Results guessed from reading code because it cannot be tried | Migrations are ordered, re-runnable files, testable with one command on a copy shaped like production | `data-migration` |
| Finding where to change | Code names do not match the users' words, and one rule has several copies | Glossary terms are the code names, and each rule has one owner | `conventions` / `archaeology` |
| Starting in a new session | The repo must be explored again every time | An `AGENTS.md` that routes, a one-page `ARCHITECTURE.md`, and one module shape per kind | `repo-blueprint` steps 3 and 4 / `architecture` § One shape |

- Module boundaries decide how many files an agent must read before it can change something safely.
  A machine-enforced boundary lets you say "nothing outside this folder depends on what is inside"
  without reading the whole repo.
- Speed gained by skipping checks does not count. Work that must be done twice costs more than the
  check that was skipped. The minimum evidence level still follows `proof`.
- An existing system without these properties: add them one part at a time as you touch each part,
  per `takeover` item 8.

---

## Deliverables

```
Size:               <numbers collected> → tier <small | medium | large> because <signal>
Shape:              <how many apps, databases, client kinds> / domains: <list + data owner>
Business rules in:  <which layer>
Cross-cutting:      identity <…> / tracing <…> / errors <…> / time <…> / performance budget <…>
Complexity added:   <which piece + evidence>   or   none
Deliberately not:   <which piece + the signal that would make you revisit>
Journeys walked:    <how many / what changed after the walk>
```

And files: a one-page `ARCHITECTURE.md` / ADRs / the first API contract file.

---

## Related

| Topic | Go to |
|---|---|
| Placing one piece of code in the chosen structure, and the lint rules guarding boundaries | `architecture` |
| Complexity budgets, n, indexes, pagination, batching, measuring | `performance` |
| Table structure, keys and history | `data-modeling` |
| Screen and component structure | `ui-composition` |
| The size and quality numbers to hit | `product-context` |
| Options and off-the-shelf components when starting a project | `kickoff` phase 2 |
| Deployment path, and Kubernetes | `delivery` / `kubernetes` |
| System security tier, threat model and secrets | `security` |
| "Should this be written at all" at code level | ponytail (external) |
