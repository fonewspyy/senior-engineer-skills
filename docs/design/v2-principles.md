# v2 principles — the brief every v2 change follows

This file is the shared brief for the v2.0.0 rework. Read it before you touch any file in this repo.

## Goal

Turn the set into a **global** skill pack and a **good rule harness**: one that makes an agent think
like a senior engineer by default, while the person in charge can always tell it to skip a step.

## 1. English is the single source

- Every `SKILL.md`, every supporting file under `skills/`, the catalog, the rules file, the scripts'
  messages and comments, `CONTRIBUTING.md` and the top-level `docs/*.md` are written in **English**.
- Do not keep a Thai copy next to the English one. Two copies drift apart (`SSOT-01`). The only Thai
  file kept on purpose is `README.th.md`, a translation of the README for Thai readers.
- Translate **meaning**, not words. Keep every rule, threshold, number, catalog ID, command, path and
  code block. Cut repetition where it adds nothing, but never drop a rule or a measured fact.
- Write plain, direct English for engineers. Short sentences. No marketing words, no emoji headers.
- Thai-specific examples (Thai tax law, Thai document names, PDPA) become neutral, global examples,
  or stay as one labelled example among others ("e.g. Thailand's PDPA, the EU's GDPR"). The ID
  prefix `PDPA` stays; its title names both laws.
- Historical records (`docs/impact/`, `docs/research/`, `docs/proposals/`, `eval/`, CHANGELOG
  entries below the newest) stay as they are. They are records, not instructions.

## 2. The harness advises; the person decides

The user of this pack is usually an experienced developer. The skills set **defaults**, not walls.

- **Explicit instructions win.** If the user says "skip the impact map", "just do it", "no
  questions", "I know the risk", "ignore that rule", or otherwise clearly asks to bypass a step, the
  agent complies. It does not ask again and does not argue.
- **One line, once.** When the bypass touches a P1-class risk (data written wrong or lost, money
  moved wrongly, a security leak, an irreversible production action), the agent may state the risk in
  one sentence, then proceeds as told. It does not repeat the warning later in the task.
- **Scale ceremony to the task.** A typo fix or a one-line change needs no impact map, no ask gate
  and no report template. The full process is for work that changes behaviour, touches data, or is
  hard to reverse.
- **Never silent.** The agent never quietly skips a default on its own initiative. Skipping is the
  user's call; the agent says which default it skipped when the user did not ask.
- **Hard stops are few and named.** The only things the agent refuses on its own are what its
  platform already forbids. Everything else in this pack is overridable.
- The canonical text of this policy lives in `skills/principal-engineer/SKILL.md` under
  `## Overrides`. Other skills point to it in one line (`See principal-engineer § Overrides.`) and
  never restate it.
- Rewrite absolute wording ("NEVER", "forbidden", "must stop") that is really a default as a default
  ("by default", "unless the user says otherwise"). Keep absolute wording only where the platform
  itself forbids the action.

## 3. New ground the user asked for

- **Performance by design (Big-O from the start).** A new skill `skills/performance/SKILL.md`: before
  writing a hot path, state the expected size of n now and in two years, the complexity budget of
  each operation the user waits on, and the data structure that meets it (hash lookup for O(1) by
  key, index for O(log n) queries, pagination/streaming instead of loading all, batching instead of
  N+1). Measure before optimising anything else. It cites `PERF-…` catalog IDs and never copies their
  text.
- **One shape for the whole project.** Consistent structure: every module of the same kind has the
  same layout, names and layers, created from one scaffold, and a machine check that a new module
  matches. This belongs in `repo-blueprint` and `architecture` (extend them; no new skill).
- Other engineering ground (API design, observability, concurrency, caching, error handling,
  code review) is already covered by catalog categories and existing skills. Extend an existing
  skill rather than adding one; a new skill must carry a **process** the catalog cannot express.

## 4. Packaging rules that must keep passing

- Frontmatter stays within the six Agent Skills fields: `name`, `description`, `license`,
  `compatibility`, `metadata`, `allowed-tools`. `name` equals the directory name.
- `description` is English, one paragraph, says what the skill does and **when to load it**, and
  stays under the cap `scripts/validate-skills.py` enforces.
- Do not rename existing skill directories. Commands such as `/nohell-dig` come from directory names.
- `skills/humanizer/` is vendored from blader/humanizer. Do not edit it beyond the one change recorded
  in its `UPSTREAM.md`.
- Do not commit. Do not push. Do not touch files you were not assigned.

## 5. Catalog contract (English)

The catalog translators and the tooling owner both follow this exactly.

- Title line: `# HELL CATALOG — 498 things you never want in a production system`
- Category heading: `## ARCH — Architecture and boundaries (21)` — prefix, em dash, English title,
  count in parentheses. Prefixes and counts do not change.
- Table header: `| ID | P | Hell | Symptom | Rule instead | Applies to |`
- Each entry stays one table row: `| ARCH-01 | P3 | … | … | … | everywhere |`. IDs and P levels never
  change.
- `Applies to` values (exact strings): `everywhere`, `RDBMS`, `SQL Server`, `SP shops`, `web`,
  `TS/JS`, `.NET`, `mobile`, `ML`, `PII`. (Mapping from Thai: `ทุกที่` → `everywhere`,
  `มี SP` → `SP shops`, `เว็บ` → `web`; the rest are unchanged.)
- Summary heading: `## Summary counts`, generated by `scripts/build-summary.py`.
- Do not put a `|` inside a cell; use `/` or rephrase.

## 6. Phrases the scripts read

`scripts/build-summary.py` rewrites every figure written in one of the phrases below, in every
`*.md` at the root and under `skills/` and `docs/` (except `CHANGELOG.md`, `BACKLOG.md`,
`NOHELL-NEXT-MISSION.md`, `docs/impact/`, `docs/archaeology/`, `docs/adr/`, `docs/research/`,
`docs/proposals/`). Write a figure in one of these shapes and it stays true forever; write it any
other way and nothing watches it. `NNN` is a number with digits; keep each phrase on **one line**
(a line break inside the phrase hides it).

| Phrase (exact shape) | The number(s) it carries |
|---|---|
| `NNN entries across NN categories` | total entries · number of categories |
| `NNN-entry anti-pattern catalog` (or `NNN-entry catalog`) | total entries |
| `reads NNN of NNN entries and skips the other NN` | entries a shop with an RDBMS and no SPs reads (`everywhere` + `RDBMS`) · total · the rest |
| `` `RDBMS` = NNN `` | `everywhere` + `RDBMS` (catalog legend) |
| `**P1** NNN` · `**P2** NNN` · `**P3** NNN` | entries per level |
| `NN machine-checkable rules` | rules in `hell-rules.yaml` |
| `NN of NN categories have no machine-checkable rule` | categories with no rule · number of categories |
| `NNN entries (NN%)` | entries marked `everywhere` · their share of the total |
| `` `<value>` (NNN) `` · `` `<value>` NNN · `` · a table row whose first cell is `` `<value>` `` and second cell is the number | entries per `Applies to` value; `<value>` is one of the exact strings in §5 |

Rules for authors:

- The phrases are language-neutral enough to use inside `README.th.md` as they are: keep the
  English tokens (`entries across`, `**P1**`, `` `everywhere` ``) and translate the sentence around
  them. A Thai rewording of a phrase is invisible to the script.
- The `` `<value>` (NNN) `` shapes are read as a *lookup*: any backticked word followed by
  `(number)`, `number ·` or a table cell number must be a real `Applies to` value, or `--check`
  fails with "key ... does not exist". Do not write other backticked words in those shapes.
- Do not write other counts in these shapes. "An 18-entry category" is safe; the same count
  followed by "entries across" would be rewritten to the grand total.
- Each fact has a floor (`least` in `FACTS`): the count of places that must carry it. The floors
  are set from the copies in `skills/anti-pattern-check/SKILL.md`, `skills/anti-pattern-check/HELL-CATALOG.md` and
  `CONTRIBUTING.md`. After the READMEs are written, run `--check`, then raise each floor to the
  measured count so a reworded README phrase goes loud.
- Never type the figures by hand: write any value, run `python scripts/build-summary.py`, read the diff.

`scripts/check-version-pins.sh` reads install commands in `README.md`, `README.th.md` and the
`CHANGELOG.md` head (above the first `## [x.y.z]`). A line counts when it contains
`--branch vX.Y.Z`, `--pin vX.Y.Z` or `senior-engineer-skills.git#vX.Y.Z`. Both READMEs must carry
the same number of such lines, all pinned to the newest `## [x.y.z]` heading in `CHANGELOG.md`.

`scripts/validate-catalog.sh` check 10 reads `always loaded, ~N–Mk` in `skills/anti-pattern-check/SKILL.md`
and compares it with the file size at 4 bytes per token.

## 7. v2.1.0 brief — solo and team, search first, grilling

Everything in §1–§6 still holds. v2.1.0 adds three things.

### 7.1 Solo or team

The same quality bar in both; what changes is coordination.

- **Detecting the mode.** The user's word wins ("my team", "I work alone"). Otherwise infer from the repo:
  `CODEOWNERS`, more than one human committer in the last 90 days, a PR template, branch protection,
  open PRs from others → team. One committer and none of those → solo. When signals conflict, assume
  team for anything shared (main branch, production, other people's code) and solo for the rest.
- **Solo.** Future-you is the teammate. Write decisions down only when they are hard to reverse (ADR)
  and leave a short handoff note for the next session. Self-review with `proof`; for risky changes add
  a fresh-context second review (a subagent that sees only the diff). CI is the second pair of eyes.
  Before an irreversible action, re-read it once with a pause. No PR ceremony unless the user wants it.
- **Team.** Size changes for review (one concern per PR). Write for the reviewer. Owners decide in their
  area (`CODEOWNERS`); shared conventions beat personal taste. Do not reformat or refactor someone
  else's code in passing. Before starting, check open PRs, issues and branches so you do not duplicate
  work, and claim the work where the team does. Handoffs are written for someone who has none of your
  context.
- The canonical text lives in `skills/principal-engineer/SKILL.md` under `## Solo or team`. Other
  skills write `See principal-engineer § Solo or team.` once and then state only what differs **for
  that skill** (a short table or two bullets), never the general policy again.
- Both modes stay overridable (§2).

### 7.2 Search first

Before writing something new, adding a dependency, or designing a solution, search — cheapest first —
and stop when the answer is found. The process lives in a new skill `skills/search-first/`. The order:
this repo by name and by shape → the project's own docs, ADRs, glossary, issues, PRs and history (was
it tried or decided?) → what is already installed (standard library, current dependencies) → the
official docs **for the exact version in use** (read the lockfile; never trust memory of an API) →
open source and package registries, judged on licence, maintenance, security advisories, size and fit
→ existing agent skills (`npx skills find`, skills.sh). Facts are the agent's job to look up, not the
user's. Searching is time-boxed and leaves a one-line record of what was searched. `archaeology`
stays the deep dig into one rule; `search-first` is the broad, shallow pass that comes before it.
`principal-engineer`'s lanes start with the matching amount of search (trivial: none; fast lane: a
grep; full: `search-first`).

### 7.3 Grilling and the domain model (vendored)

`grill-with-docs`, `grilling` and `domain-modeling` are vendored from
[mattpocock/skills](https://github.com/mattpocock/skills) (MIT). `grill-with-docs` only calls the other
two, so all three ship together. They are not edited, with two exceptions, each recorded in the
skill's `UPSTREAM.md`: `grill-with-docs` drops the `disable-model-invocation` field, which is outside
the Agent Skills spec, and `domain-modeling` asks the user before deleting an ADR. One owner per
fact: the domain glossary (`GLOSSARY.md`, no implementation details) and the ADR format and "when to
write one" belong to `domain-modeling`; our skills point there instead of keeping their own copy, and
keep only what is theirs (e.g. `conventions` maps glossary terms to code identifiers without
redefining the terms).

### 7.4 New: code review

A new process skill `skills/peer-review/`: reviewing someone else's change, preparing your own change
for review, and receiving review — in team mode; and the solo equivalent (a fresh-context second
review). `proof` keeps checking your own work; `peer-review` owns reviewing others' work and the PR
itself. Neither restates the other.
