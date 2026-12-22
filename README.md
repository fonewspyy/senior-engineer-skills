# senior-engineer-skills

![senior-engineer-skills: principal-engineer → search-first → nohell → proof → peer-review](assets/social-preview.png)

**Agent Skills that make your coding agent think like a senior engineer before it types — and get out of your way when you tell it to.**

[![validate](https://github.com/fonewspyy/senior-engineer-skills/actions/workflows/validate.yml/badge.svg)](https://github.com/fonewspyy/senior-engineer-skills/actions/workflows/validate.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-compatible-8A2BE2)](https://agentskills.io)

> [ภาษาไทย](README.th.md)

Coding agents can write code. Their problem is that they **start writing too early**: before they know what the change
touches, before the business rule is clear, before anyone asked how big `n` gets. They pile up debt faster than any
human could. This pack is not another wall of rules. It is an **order of thinking** the agent follows by default:

```
work arrives
   ↓
principal-engineer   pick a lane: trivial / fast / full — small work stays small; solo or team?
   ↓
search-first         does this already exist — in the repo, the deps, the docs, open source?
   ↓
impact map + ask gate  what does this touch, and what do I still not know?  (grill-with-docs when the plan is fuzzy)
   ↓
router               which lenses this kind of work needs (performance, data, security, UI…)
   ↓
nohell               will writing it this way turn into hell later?
   ↓
proof                run it for real, read your own diff, delete what was replaced
   ↓
peer-review          a reviewer-ready PR (team) or a fresh-context second review (solo)
```

**You stay in charge.** Every step is a default. Say "skip the impact map", "just do it" or "I know the risk" and the agent
complies. If the shortcut risks data loss, money or security, it says so in one sentence, once, and carries on. Details in
[`principal-engineer` § Overrides](skills/principal-engineer/SKILL.md).

**Solo or team, it adapts.** The quality bar is the same; the coordination is not. Working alone, future-you is the
teammate: decisions get written down only when they are hard to reverse, risky changes get a fresh-context second
review, and there is no PR ceremony unless you want it. In a team it sizes changes for review, checks open PRs before
starting, respects `CODEOWNERS` and writes handoffs for someone with none of your context. It reads the mode from the
repo, or from you. Details in [`principal-engineer` § Solo or team](skills/principal-engineer/SKILL.md).

## Quick start

```sh
npx skills add fonewspyy/senior-engineer-skills
```

Then point your project's `AGENTS.md` / `CLAUDE.md` at `skills/principal-engineer/SKILL.md` as the first stop. That's it.

For teams, **pin a release** so the rules don't change under you mid-sprint (see [CHANGELOG.md](CHANGELOG.md)):

```sh
# npx skills — pinned to a tag, writes skills-lock.json with a content hash
npx skills add "https://github.com/fonewspyy/senior-engineer-skills.git#v2.1.1" --skill '*'

# GitHub CLI v2.90.0+ (run `gh auth login` first — one API call per skill)
gh skill install fonewspyy/senior-engineer-skills --all --pin v2.1.1

# or clone and copy
git clone --branch v2.1.1 --depth 1 https://github.com/fonewspyy/senior-engineer-skills.git
cp -r senior-engineer-skills/skills/* ~/.claude/skills/     # every project
cp -r senior-engineer-skills/skills/* .claude/skills/       # this project only
```

Works with Claude Code, claude.ai and the Skills API out of the box. Every `SKILL.md` stays within the six frontmatter fields
of the [Agent Skills](https://agentskills.io) spec, so other agents that read the spec can load them too.

## What's inside

| Skill | The question it answers | When it loads |
|---|---|---|
| **principal-engineer** | What will this touch, and what do I still not know? Which lenses apply? | Every task — the entry point |
| **nohell** | Will writing it this way turn into hell? | Every task (~4k tokens) |
| **search-first** | Does this already exist — in the repo, its history, the installed deps, the official docs for this exact version, open source, or another skill? | Before writing something new, adding a dependency, or trusting memory of an API |
| **peer-review** | Is this change right, and is it ready for someone else to review? | Reviewing a PR, preparing one, answering review comments, a solo second review |
| **grill-with-docs** | Is the plan really clear? Interviews you round by round and writes the glossary and ADRs as decisions land | A fuzzy plan or design, or "grill me" — runs `grilling` + `domain-modeling` |
| **performance** | How big is `n`, what is the Big-O budget of each operation a user waits on, and which data structure meets it? | Hot paths, large data, loops over data, query design |
| **architecture** | Where does this code belong, who may call whom — and does every module of one kind have the same shape? | New modules, splitting something overgrown, project structure |
| **system-design** | What shape should the whole system have at its real size, and is there evidence for this complexity? | New systems, a proposal to add a cache, queue, service or layer |
| **data-modeling** | What does this table hold, who owns the truth, what does the database enforce? | New tables or a new database |
| **data-migration** | How do we move live data and keep the way back open? | Schema changes on tables with real data |
| **business-rules** | Who owns this rule, and from which date does it apply? | Money, stock, permissions, status, history |
| **archaeology** | How does the system *actually* behave right now? | Before touching old code or merging duplicates |
| **test-integrity** | Is the test wrong or is the code wrong? | Writing or changing tests, a red test, red CI |
| **proof** | What evidence says this is done? | Before every "done" |
| **security** | What does this protect, from whom, and what must each stage decide? | Login, permissions, secrets, uploads, exposed endpoints, releases |
| **delivery** | How do we ship, roll back, and who approves? | CI/CD, deploys, releases |
| **kubernetes** | Do we need it, and what must every manifest set? | Manifests, Helm, moving onto Kubernetes |
| **ui-composition** | Which parts make up this screen, and what states does each have? | Screens and components |
| **document-craft** | Who uses this document, and where does each number come from? | Forms, PDFs, printed reports |
| **repo-blueprint** | How does a fresh session know what to read? | New repos, agents that get lost, instruction files grown too long |
| **conventions** | What should this new thing be called, and what shape? | Every new table, file, function, endpoint or stored procedure |
| **kickoff** | How do we start, and what haven't I asked yet? | New projects, large features from nothing |
| **product-context** | Who is this for, and how will we know it worked? | Unclear users, user stories, sprint planning |
| **takeover** | What state is inherited work in, and what do we keep, repair or replace? | Inheriting a repo or someone's unfinished work |
| **nohell-dig** | Which hells actually hurt this repo before? (`/nohell-dig`) | On demand: mines git history |
| **grilling** · **domain-modeling** | The interview engine, and the owner of `GLOSSARY.md` and the ADR format | Called by `grill-with-docs`, or directly — vendored from [mattpocock/skills](https://github.com/mattpocock/skills) (MIT) |
| **humanizer** | Does this text sound like a person wrote it? | Editing prose — vendored from [blader/humanizer](https://github.com/blader/humanizer) (MIT) |

## The catalog

At the core is a 498-entry anti-pattern catalog: 498 entries across 31 categories, each a single row of
`ID | priority | the hell | what you'll see in the wild | the enforceable rule that replaces it | applies to`.

`ARCH` `SQL` `DATA` `TXN` `API` `CODE` `CACHE` `ERR` `OBS` `SEC` `CFG` `SHIP` `TEST` `PERF` `INT` `JOB` `TIME` `FILE`
`SSOT` `LEG` `TEAM` `AI` `FE` `TYPE` `AGG` `MEAS` `REG` `TOOL` `MOBILE` `ML` `PDPA`

- **P1** 164 — data silently written wrong, lost or duplicated · a leak · money moving wrongly
- **P2** 174 — loud breakage that recovers without touching historical data
- **P3** 160 — the cost of reading and maintaining

P1 is not "very severe". A full-day outage stays P2 if the data is right afterwards. P1 is data that is already wrong
and nobody was told. Every entry says which stack it applies to — 369 entries (74%) are stack-independent — so a
Python + PostgreSQL shop with no mobile app reads 420 of 498 entries and skips the other 78.

The agent reads the catalog as a **lens**, one category at a time, only for the categories the work touches.
That is what works: measured on a real codebase, the catalog as a lens recalled 71% of verified production bugs
(86% counting partial matches).

## The automated layer — `nohell-check`

68 machine-checkable rules live in [`skills/nohell/hell-rules.yaml`](skills/nohell/hell-rules.yaml).
`scripts/nohell-check.py` runs the regex ones against the lines you **added** in `git diff`, so it never asks you to fix
the past before you turn it on. The rest need a database, an outside tool or a person; every report counts them as not run.

```sh
pip install pyyaml                     # plus ripgrep with PCRE2
python scripts/nohell-check.py         # diff against origin/main
python scripts/nohell-check.py --full  # whole repo
```

Exit codes are a contract: `0` clean · `1` a blocking rule hit an added line · `2` could not run. Never treat `2` as `0`.
Use it for triage, not as a hard gate: on a real codebase it pointed at a third of the files, which held 16 of the 18
buggy ones, but caught none of the 21 bugs directly, because every one of them was semantic. The skills are the part
that finds those.

## Design choices

- **Defaults, not walls.** Built for developers who know what they are doing. Overrides are one sentence away.
- **Ceremony scales with the task.** A typo fix needs no impact map. The full process is for work that changes
  behaviour, touches data, or is hard to reverse.
- **One source of truth, even here.** Prohibitions live only in the catalog. Skills cite IDs (`PERF-01`, `SSOT-01`)
  instead of copying text. CI fails if a declared number drifts from the real count, if a skill cites an ID that does
  not exist, or if a frontmatter field leaves the spec.
- **A new skill must carry a process** the catalog cannot express. That is why there is no `frontend/` or `backend/`
  folder — those are lists of don'ts, which is what the catalog is for.
- **Honest limits.** The regex layer is triage. Six rules need PCRE2 and two need multiline mode; a runner that swallows
  their errors goes silent, so the validator enforces the flags. See [CONTRIBUTING.md](CONTRIBUTING.md).

`docs/` holds the background: [`llm-reality.md`](docs/llm-reality.md) (beliefs vs. reality about LLM agents),
[`industry-practices.md`](docs/industry-practices.md) (what is borrowed from OpenAI, Anthropic, Google, Microsoft, the
Scrum Guide and Kubernetes docs, with links), [`iso-map.md`](docs/iso-map.md) (ISO clauses each skill supports — not a
certification claim) and [`tooling-2026.md`](docs/tooling-2026.md).

## Works well with

| Skill | Role |
|---|---|
| ponytail | reduces what the agent *builds* — nohell governs shape, ponytail governs volume |
| caveman | reduces what the agent *says* |
| impeccable | UI look and taste — `ui-composition` covers structure and states |
| interview-me | one-question-at-a-time interviews — an alternative to the bundled `grilling` in `kickoff` |

## Contributing

Issues and PRs are welcome — new catalog entries backed by a real incident especially. Read
[CONTRIBUTING.md](CONTRIBUTING.md) first: a proposed entry must show the three nearest existing IDs and why none of them
already prevents the bug. Before a PR:

```sh
sh scripts/validate-catalog.sh
python scripts/validate-skills.py
python scripts/build-summary.py --check
```

If this pack saved you from a bad merge, a ⭐ helps other engineers find it.

## License

[MIT](LICENSE). Vendored, unchanged except where their `UPSTREAM.md` says so: `skills/humanizer/` © Siqi Chen (MIT);
`skills/grill-with-docs/`, `skills/grilling/`, `skills/domain-modeling/` © Matt Pocock (MIT).
