---
name: repo-blueprint
description: >
  How to lay out a repo so people and agents can work in it without asking each other: a clear
  folder structure, an AGENTS.md that is a short map, layers of context docs loaded per task to
  save tokens (index, glossary, ARCHITECTURE, specs, ADRs, runbooks), checks that stop docs from
  rotting, one scaffold so every module of a kind has the same shape, and the human seams sized to a
  solo developer or a team (README, handoff note, CODEOWNERS, PR template). Load it when starting a
  new repo, when a second person joins a solo repo, when an agent working in an existing
  repo gets lost or asks the same questions again, or when AGENTS.md/CLAUDE.md has grown too long
  for anyone to read.
license: MIT
---

# repo-blueprint — a repo a new session can pick up and work in

The steps here are defaults; an explicit instruction from the user overrides them
(see principal-engineer § Overrides).
See principal-engineer § Solo or team.

An agent has no memory across sessions. Each round it knows only what the repo tells it. Knowledge
in a chat, in someone's head or in documents outside the repo does not exist for it, and it guesses
instead (`AI-06`, `TEAM-02`).

The usual fix is to keep making the instruction file longer, which backfires. Every line in a file
loaded every time competes with the real task for attention, and once it is long enough the
important rules sink into the middle of the pile (`docs/llm-reality.md` item X3).

The structure here solves both at once: **all knowledge lives in the repo, but only the part a task
needs is loaded into context.**

---

## Two default rules

1. **Not in the repo means it does not exist.** A decision agreed in a chat or meeting is written to
   a file the same day (`TEAM-05`).
2. **A doc nothing keeps true rots; delete it.** A wrong doc leads an agent further astray than no
   doc (`TEAM-08`). Every file that describes the current state has a check or an owner, per step 5.

---

## Process — seven steps

### 1. Split docs into two kinds before laying out folders

| Kind | Answers | Rule | Examples |
|---|---|---|---|
| **Register** | What is it like now? | Always true; edited in the same commit as the code that changes it | `AGENTS.md` / `ARCHITECTURE.md` / glossary / context / runbook |
| **Record** | What was decided then, and why? | Dated; never edited later to match the present; a change of mind is a new record that names the one it supersedes (ADRs: as `domain-modeling` says) | ADR / Impact Map / kickoff output / archaeology output |

An agent must know which kind it is reading. A register can be trusted as current; a record only
as true on the day it was written. Folders keep the two kinds apart.

### 2. Lay out the top level

```
AGENTS.md              ← register / map for agents / loaded every session, so short (step 3)
README.md              ← register / for people: what this is, how to run it with one command
ARCHITECTURE.md        ← register / one page: domains, layers, who may call whom
CONSOLIDATIONS.yaml    ← register / open C cycles (nohell)
CHANGELOG.md           ← record / what changed in each release
GLOSSARY.md            ← register / domain terms, no implementation details (domain-modeling)
HANDOFF.md             ← register / where unfinished work stands; deleted when it lands (step 6)
docs/
├── index.md           ← register / table of contents, one line per file (step 4)
├── context/           ← register / long-lived knowledge, one file per topic
│                         system overview / business rules / data model / connected systems
├── product/           ← register / problem, users, journeys, metrics, backlog (product-context)
│   └── sprints/       ← record / one file per iteration
├── specs/             ← register until built / one file per feature, with acceptance criteria
├── runbooks/          ← register / deploy, roll back, handle incidents (delivery)
├── references/        ← register / condensed docs of external libraries an agent can read
├── generated/         ← produced from the real thing by a script, never hand-edited: schema / endpoint list
├── adr/               ← record / hard-to-reverse decisions; when and how per domain-modeling
├── impact/            ← record / Impact Map per task (principal-engineer)
├── kickoff/           ← record / output of phases 0-2 (kickoff)
└── archaeology/       ← record / findings about existing code (archaeology)
src/                   ← or the framework's layout / split inside by what the business does (architecture)
tests/                 ← or next to the code, per the stack's convention; pick one
scripts/               ← the commands people, agents and CI all call
.github/               ← CI / CODEOWNERS / PR template (or the equivalent for your platform)
```

- **Create a folder when its first file arrives.** Do not create the whole empty tree up front.
  Empty folders and headings-only files are leftovers too (`AI-20`).
- These folder names match where the other skills in this pack write files. If the repo already has
  its own conventions, use them and record the mapping in `AGENTS.md`.
- One topic lives in one place; everything else points to it. Do not copy content between files
  (`SSOT-01`).
- Inside `src/`, every module of the same kind has the same layout, names and layers, and comes from
  one scaffold with a CI check that fails on divergence. The process, including how to migrate a
  repo that already has several shapes, is in `architecture` § One shape for the whole project.

### 3. Write `AGENTS.md` as a map

This file is loaded every session, so every line is paid for every time. Aim for about a hundred
lines, and stay under two hundred.

**Include**
```
□ What this system is, in three lines
□ Commands that actually run: install / build / full test suite / single test file / lint / run
□ A map of the top-level folders, one line per folder
□ A routing table: "for this kind of work, read this file first"
□ Rules that had to be repeated more than twice, and business rules not visible from the code
□ How to prove the work is done (point to proof)
□ Where unfinished work is recorded (HANDOFF.md, or the team's tracker), read before starting
□ What needs human approval (production deploy / migration / new dependency)
□ Folders not worth reading (build output / vendored code / generated files)
```

**Leave out**
- Anything you learn by reading the code.
- Architecture detail (in `ARCHITECTURE.md`) and detail of specialised work (in `docs/context/` or
  a skill).
- Style rules a formatter or linter can enforce (`CODE-17`).
- Repeated capitalised emphasis. A rule that truly must not be missed belongs in CI or a tool hook,
  which enforces it more reliably than text.

**The routing table** is the biggest token saver in the file.

```
| To do | Read first |
|---|---|
| Start a new feature / unsure who it is for | docs/product/brief.md |
| Touch money or stock | docs/context/business-rules.md |
| Add a table or column | docs/generated/db-schema.md / docs/runbooks/migration.md |
| Add a screen | docs/context/ui.md / docs/product/personas.md |
| Deploy | docs/runbooks/deploy.md |
| Find docs on anything else | docs/index.md |
```

- A subfolder with its own rules gets its own `AGENTS.md`. Tools that support this use the file
  nearest the file being edited, so local rules need not live in the root file.
- A tool that reads a differently named file (such as `CLAUDE.md`) gets a file that points to
  `AGENTS.md`. Do not keep two copies.

### 4. Layer loading to save tokens

All knowledge is in the repo, but it does not enter context at once. Three layers:

| Layer | What | Loaded when | Budget |
|---|---|---|---|
| Always | Root `AGENTS.md` | Every session | About a hundred lines |
| Per task | `ARCHITECTURE.md` / files in `context/` `specs/` `runbooks/` `generated/` | When the routing table or `docs/index.md` sends you there | One to three files per task |
| Search when in doubt | `adr/` `impact/` `kickoff/` `archaeology/` | Searched by keyword when you need to know "why is it like this" | Only the files the search finds |

What makes the layering work:

- **`docs/index.md`, one line per file**: file name / what question it answers / when to read it.
  An agent reads one page of contents and opens one file instead of opening the whole folder.
- **Every file opens with three lines**: what it answers / when to read it / what it does not cover.
  Three lines tell the reader whether to continue or close.
- **One file, one topic.** A file past about two hundred lines usually holds two topics; split it.
- **Tables and lists for facts**; keep prose for reasoning.
- **`generated/` instead of having the agent assemble it.** A fifty-line schema summary produced by
  a script is cheaper than reading forty migration files every session, and cannot be wrong because
  it comes from the real thing.
- **`references/` for heavily used libraries.** Keep condensed docs matching the pinned version, so
  the agent does not guess an API from memory of another version.
- **`scripts/` wraps long commands.** `scripts/test`, `scripts/dev`, `scripts/check`: one command
  each, so the agent does not spend rounds working out how to run things, and CI calls the same
  ones.
- **File and symbol names follow the glossary.** One search finds it; no trying three words
  (`conventions`).

Measurable: count the lines of the root `AGENTS.md` in CI and fail if it grows past the ceiling you
set (`LEG-15`).

### 5. Stop docs from rotting

Each kind of register needs something that keeps it from being wrong for long. A hand-written
register that nothing compares against reality drifts from reality without anyone noticing
(`REG-07`).

| Register | Guard |
|---|---|
| Commands in `AGENTS.md` and README | CI calls the same `scripts/` the docs name; a broken command turns CI red |
| `generated/` | CI regenerates and compares; any difference from the committed copy is red |
| Links and paths in docs | A link checker in CI; a moved or deleted file is reported at once |
| `docs/index.md` | A check that every file in a register folder has a line, and every line points to an existing file |
| `ARCHITECTURE.md` | Dependency-direction rules in lint per `architecture` step 6; code that contradicts the map turns lint red |
| Module shape | The one-shape check per `architecture` § One shape for the whole project |
| context / glossary / runbook | Edited in the same commit as the code, with an owner named in the file |

- The PR template (team) or your pre-commit check (solo) asks one question: which register does
  this change make untrue?
- Schedule a periodic doc sweep (every release or every month): an agent compares registers with the
  real code and opens a PR fixing only what differs.
- A register nobody can keep true should be deleted; let the agent read the code instead.

### 6. The human seams, sized to solo or team

A repo where agents work well must still be one where people can review work quickly. Add a team
seam when there is a second person to serve it, not before.

| Seam | Solo | Team |
|---|---|---|
| `AGENTS.md` | Commands, folder map, routing table; nothing about process | Adds who owns which area and what needs whose approval |
| Decisions | `docs/adr/` starts with the first hard-to-reverse decision, not as an empty folder; bar and format in `domain-modeling` | Same bar; an ADR in an owned area is accepted by that area's owner |
| Resuming work | `HANDOFF.md`: one file, rewritten (not appended) at the end of each session, deleted when the work lands | The handoff goes on the PR or issue that tracks the work, where the next person looks; no shared root file for several people to overwrite |
| Ownership | Not needed | `CODEOWNERS` or equivalent says who owns which part (`TEAM-16`) |
| Getting a change in | `scripts/check` green before push, CI on every push; no PR template or branch protection needed | PR template: what / Impact Map link / proof evidence block / registers edited. Main protected: PRs only, green CI, an owner's approval |
| Definition of done | `proof`'s evidence block | One written definition of done that reviewers and CI check, in `CONTRIBUTING.md` or `AGENTS.md` (`TEAM-04`) |
| Newcomers | README | README plus `CONTRIBUTING.md`: setup, branch and commit naming, how work is claimed, what a reviewer expects |

The handoff's content (state, verified versus assumed, open questions, how to run, risks) is in
`takeover` § Handoffs. When an iteration file exists (`product-context`), its latest log entry is the
handoff; do not keep a second copy.

Both modes:

```
□ README gets a newcomer to "it runs and I changed something" on day one          TEAM-09
□ Changes small enough to read in one sitting, one topic each; restructuring
  separate from new behaviour                                                      SHIP-09 LEG-06
□ What needs human approval is enforced by permissions, not by text in AGENTS.md   AI-02
□ Agent work is labelled in commits                                                AI-11
□ Several agents at once, solo included: separate worktrees and file scopes        AI-15
```

### 7. Apply this to an existing repo

Do not do it all in one round. Go in the order that pays back fastest, and stop at any step. An
inherited repo goes through `takeover` first; this step is item 8 there.

1. `AGENTS.md` with commands that actually run and a folder map.
2. `scripts/` wrapping build, test and lint, called by CI.
3. A one-page `ARCHITECTURE.md` from `architecture` step 1.
4. `GLOSSARY.md` (`domain-modeling`), starting with the terms that have been misread before.
5. `docs/index.md` and the first `context/` file, when the same question is asked a second time
   (`TEAM-02`).
6. The step 5 guards, one at a time, for the registers that exist.
7. One module shape per kind, when modules of one kind have drifted apart (`architecture` § One
   shape for the whole project).
8. Step 6's team column, when a second regular contributor arrives.

For scattered existing docs, decide file by file: still true → move into the structure and list in
the index / no longer true → delete / unknown → run `archaeology` before trusting it.

---

## Deliverables

1. **The folder structure**, only the parts with real files, each labelled register or record.
2. **An `AGENTS.md`** that passes the test: a new session reads it, builds, runs tests and finds the
   docs for the next task without asking.
3. **A `docs/index.md`** covering every register.
4. **The rot guards** added to CI, and the list of registers that still have none.
5. **The line count of `AGENTS.md`** as a baseline.
6. **The step 6 seams** for the mode in use, solo or team.

Test it for real: open a new session without this conversation, give it one small task, and see
what it has to ask. Every question is a hole in the map.

---

## Related

| Topic | Go to |
|---|---|
| How to split inside `src/`; one module shape and its scaffold | `architecture` |
| Starting a new project end to end | `kickoff` (this skill is phase 4) |
| The glossary and ADRs: when to write, format | `domain-modeling` |
| Names in code taken from glossary terms | `conventions` |
| Writing and receiving a handoff | `takeover` § Handoffs |
| User data, backlog and per-iteration files | `product-context` |
| Runbooks and pipeline | `delivery` |
| Sources for this approach (a ~100-line map / the repo as primary source / doc sweeps) | `docs/industry-practices.md` in the source repo |
