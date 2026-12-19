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
- `skills/humanizer/` is vendored from blader/humanizer. Do not edit it.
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
