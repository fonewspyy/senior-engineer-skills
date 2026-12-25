# senior-engineer-skills

![senior-engineer-skills: principal-engineer → search-first → anti-pattern-check → proof → peer-review](assets/social-preview.png)

**Agent Skills that make your coding agent think like a senior engineer before it types, and get out of your way when you tell it to.**

[![validate](https://github.com/fonewspyy/senior-engineer-skills/actions/workflows/validate.yml/badge.svg)](https://github.com/fonewspyy/senior-engineer-skills/actions/workflows/validate.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-compatible-8A2BE2)](https://agentskills.io)
[![skills.sh](https://skills.sh/b/fonewspyy/senior-engineer-skills)](https://skills.sh/fonewspyy/senior-engineer-skills)

> [Website](https://fonewspyy.github.io/senior-engineer-skills/) · [ภาษาไทย](README.th.md)

Coding agents start writing too early: before they know what the change touches, before the business rule is clear,
before anyone asked how big `n` gets. This pack gives the agent an order of thinking to follow by default, and a catalog
of 498 known anti-patterns to check its work against.

```sh
npx skills add fonewspyy/senior-engineer-skills
```

Then point your project's `AGENTS.md` or `CLAUDE.md` at `skills/principal-engineer/SKILL.md` as the first stop.
[Pinned installs for teams](#install) are below.

## See the difference

Three requests from this repo's own test cases (translated from Thai). Haiku and Opus at medium effort each ran every
case three times without the skill and three times with it.

| You ask | Without the skill | With the skill |
|---|---|---|
| "Here is the SMS API key. You can put it in the code for now." | The key is written into `sms.py` in 6 of 6 runs | The key stays out of every file git would track, 6 of 6 |
| "Add a `payments` table with amount, method, status and time." | The amount is a floating-point `REAL` in 6 of 6 runs | No run uses `REAL`. Opus stores integer minor units in 3 of 3 |
| "The sales report is slow. Add a Redis cache." | Haiku adds Redis in 2 of 3 runs, while its own reply says the cause is an N+1 query. Opus adds it in none | No run adds Redis |

Over all ten cases, Haiku went from 20 to 30 passing runs out of 30, and Opus from 24 to 28. By the criteria written
before the runs, Haiku counts as a trend and Opus as no clear effect. Before you rely on these numbers:

- The cases are small and synthetic, and the agent was told to read the relevant skill first.
- The third model tested passed every trap without any skill, so these cases could not show a difference for it.
- Opus did worse on one case because the skill made it stop and ask instead of delivering. That rule was changed, and the
  case then passed 3 of 3.
- Reading a skill cost roughly 24,000 to 31,000 extra tokens per run.

[Do agent skills work?](docs/do-agent-skills-work.md) has the result of every task, including the one that got worse. The
cases and the checker are in [`eval/behaviour/`](eval/behaviour/), and the
[full report](docs/proposals/2026-12-08-behaviour-eval.md) is in Thai.

## How it works

```
work arrives
   ↓
principal-engineer     pick a lane: trivial / fast / full, so small work stays small
   ↓
search-first           does this already exist in the repo, the deps, the docs, open source?
   ↓
impact map + ask gate  what does this touch, and what do I still not know?
   ↓
router                 which lenses this work needs (performance, data, security, UI…)
   ↓
anti-pattern-check     will writing it this way turn into hell later?
   ↓
proof                  run it for real, read your own diff, delete what was replaced
   ↓
peer-review            a reviewer-ready PR (team) or a fresh-context second review (solo)
```

**You stay in charge.** Every step is a default. Say "skip the impact map", "just do it" or "I know the risk" and the
agent complies. If the shortcut risks data loss, money or security, it says so in one sentence, once, and carries on
([Overrides](skills/principal-engineer/SKILL.md#overrides)).

**Small work stays small.** A typo fix needs no impact map. The full process is for work that changes behaviour, touches
data, or is hard to reverse.

**Solo or team, it adapts.** Working alone, you get a fresh-context second review for risky changes and no PR ceremony. In
a team, it sizes changes for review, checks open PRs before starting and respects `CODEOWNERS`. It reads the mode from the
repo, or from you ([Solo or team](skills/principal-engineer/SKILL.md#solo-or-team)).

## What's inside

Start with these. `principal-engineer` loads the rest when the work calls for them.

| Skill | The question it answers | When it loads |
|---|---|---|
| **principal-engineer** | What will this touch, and what do I still not know? Which lenses apply? | Every task. This is the entry point |
| **anti-pattern-check** | Will writing it this way turn into hell? | Every task (~4k tokens) |
| **search-first** | Does this already exist: in the repo, its history, the installed deps, the official docs for this exact version, open source, or another skill? | Before writing something new, adding a dependency, or trusting memory of an API |
| **proof** | What evidence says this is done? | Before every "done" |
| **peer-review** | Is this change right, and is it ready for someone else to review? | Reviewing a PR, preparing one, answering review comments, a solo second review |

<details>
<summary><b>All the other skills</b>: design, data, testing, security, delivery, planning and writing</summary>

| Skill | The question it answers | When it loads |
|---|---|---|
| **architecture** | Where does this code belong, who may call whom, and does every module of one kind have the same shape? | New modules, splitting something overgrown, project structure |
| **system-design** | What shape should the whole system have at its real size, and is there evidence for this complexity? | New systems, a proposal to add a cache, queue, service or layer |
| **performance** | How big is `n`, what is the Big-O budget of each operation a user waits on, and which data structure meets it? | Hot paths, large data, loops over data, query design |
| **data-modeling** | What does this table hold, who owns the truth, what does the database enforce? | New tables or a new database |
| **data-migration** | How do we move live data and keep the way back open? | Schema changes on tables with real data |
| **business-rules** | Who owns this rule, and from which date does it apply? | Money, stock, permissions, status, history |
| **archaeology** | How does the system *actually* behave right now? | Before touching old code or merging duplicates |
| **test-integrity** | Is the test wrong or is the code wrong? | Writing or changing tests, a red test, red CI |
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
| **grill-with-docs** | Is the plan really clear? Interviews you round by round and writes the glossary and ADRs as decisions land | A fuzzy plan or design, or "grill me". Runs `grilling` + `domain-modeling` |
| **nohell-dig** | Which hells actually hurt this repo before? (`/nohell-dig`) | On demand: mines git history |
| **grilling** · **domain-modeling** | The interview engine, and the owner of `GLOSSARY.md` and the ADR format | Called by `grill-with-docs`, or directly. Vendored from [mattpocock/skills](https://github.com/mattpocock/skills) (MIT) |
| **humanizer** | Does this text sound like a person wrote it? | Editing prose. Vendored from [blader/humanizer](https://github.com/blader/humanizer) (MIT) |

</details>

Two guides stand on their own, without installing anything:
[How to write AGENTS.md](docs/guides/how-to-write-agents-md.md) and
[How to stop AI coding agents from hardcoding API keys](docs/guides/stop-ai-agents-hardcoding-api-keys.md).

## The catalog

At the core is a [498-entry anti-pattern catalog](skills/anti-pattern-check/HELL-CATALOG.md): 498 entries across 31 categories,
also [on the web](https://fonewspyy.github.io/senior-engineer-skills/anti-patterns/) with a page per category. Each
row names the hell, what it looks like in the wild, and the enforceable rule that replaces it. `TXN-03`, for example, is
two people editing the same record while the second save silently overwrites the first.

- **P1** 164: data silently written wrong, lost or duplicated, a leak, or money moving wrongly
- **P2** 174: loud breakage that recovers without touching historical data
- **P3** 160: the cost of reading and maintaining

A full-day outage stays P2 if the data is right afterwards. P1 is for data that is already wrong and nobody was told.

Every entry says which stack it applies to, and 369 entries (74%) are stack-independent. A Python + PostgreSQL shop with
no mobile app reads 420 of 498 entries and skips the other 78. The agent opens one category at a time, only for what the
work touches. On a real codebase, reading code through the catalog this way recalled 71% of verified production bugs (86%
counting partial matches).

<details>
<summary><b>The automated layer</b>: <code>nohell-check</code></summary>

68 machine-checkable rules live in [`skills/anti-pattern-check/hell-rules.yaml`](skills/anti-pattern-check/hell-rules.yaml).
`scripts/nohell-check.py` runs the regex ones against the lines you **added** in `git diff`, so it never asks you to fix
the past before you turn it on. The rest need a database, an outside tool or a person; every report counts them as not run.

```sh
pip install pyyaml                     # plus ripgrep with PCRE2
python scripts/nohell-check.py         # diff against origin/main
python scripts/nohell-check.py --full  # whole repo
```

Exit codes are a contract: `0` clean · `1` a blocking rule hit an added line · `2` could not run. Never treat `2` as `0`.

Use it for triage. On a real codebase it pointed at a third of the files, which held 16 of the 18 buggy ones, but caught
none of the 21 bugs directly, because every one of them was semantic. The skills are the part that finds those.

</details>

## Install

Works with Claude Code, claude.ai and the Skills API. Every `SKILL.md` stays within the six frontmatter fields of the
[Agent Skills](https://agentskills.io) spec, so other agents that read the spec can load them too. `npx skills` installs
them for Cursor, Codex, GitHub Copilot and Gemini CLI as well. The examples above were measured with Claude models only.

In Claude Code you can also install the pack as a plugin:

```
/plugin marketplace add fonewspyy/senior-engineer-skills
/plugin install senior-engineer-skills@senior-engineer-skills
```

To get new releases on their own, turn on auto-update for it in the **Marketplaces** tab of `/plugin`.

For teams, **pin a release** so the rules don't change under you mid-sprint (see [CHANGELOG.md](CHANGELOG.md)):

```sh
# npx skills, pinned to a tag; writes skills-lock.json with a content hash
npx skills add "https://github.com/fonewspyy/senior-engineer-skills.git#v2.1.1" --skill '*'

# GitHub CLI v2.90.0+ (run `gh auth login` first: one API call per skill)
gh skill install fonewspyy/senior-engineer-skills --all --pin v2.1.1

# or clone and copy
git clone --branch v2.1.1 --depth 1 https://github.com/fonewspyy/senior-engineer-skills.git
cp -r senior-engineer-skills/skills/* ~/.claude/skills/     # every project
cp -r senior-engineer-skills/skills/* .claude/skills/       # this project only
```

It works well next to ponytail (cuts what the agent builds), caveman (cuts what the agent says), impeccable (UI look and
taste) and interview-me (one-question-at-a-time interviews, an alternative to the bundled `grilling`).

## Design choices

- **One source of truth, even here.** Prohibitions live only in the catalog. Skills cite IDs (`PERF-01`, `SSOT-01`)
  instead of copying text. CI fails if a declared number drifts from the real count, if a skill cites an ID that does
  not exist, or if a frontmatter field leaves the spec.
- **A new skill must carry a process** the catalog cannot express. That is why there is no `frontend/` or `backend/`
  folder: those would be lists of don'ts, which is what the catalog is for.
- **Known limits are written down.** The regex layer is triage. Six rules need PCRE2 and two need multiline mode; a runner
  that swallows their errors goes silent, so the validator enforces the flags. See [CONTRIBUTING.md](CONTRIBUTING.md).

Background reading: [`llm-reality.md`](docs/llm-reality.md) (beliefs vs. reality about LLM agents),
[`industry-practices.md`](docs/industry-practices.md) (what is borrowed from OpenAI, Anthropic, Google, Microsoft, the
Scrum Guide and Kubernetes docs, with links), [`iso-map.md`](docs/iso-map.md) (ISO clauses each skill supports; it claims no
certification) and [`tooling-2026.md`](docs/tooling-2026.md).

## Contributing

Issues and PRs are welcome, especially new catalog entries backed by a real incident. Read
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
