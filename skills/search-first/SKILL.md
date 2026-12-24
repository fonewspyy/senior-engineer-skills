---
name: search-first
description: >
  Search before you build: a ladder of places to look, cheapest first, stopping at the first
  conclusive answer: this repo by name and by shape; the project's own docs, ADRs, glossary, issues,
  PRs and history; what is already installed; the official docs for the exact version in the
  lockfile; open-source packages judged on licence, maintenance, advisories, size and fit; and
  existing agent skills. Look facts up instead of asking the user, time-box the search, record it in
  one line, and pick reuse, extend, wrap, depend or build with a reason. Load before writing new
  code, adding a dependency, designing a solution, answering from memory about an API, or asking the
  user for a fact.
license: MIT
---

# search-first — find what exists before you make something new

Agents fail in four familiar ways, and each one is a search that was skipped:

- **They rebuild what exists.** A seventh date helper, a second retry wrapper, a new endpoint that
  serves what an old one already serves (`AI-01`, `AI-03`, `CODE-22`). Two copies now drift apart,
  and the new one is often the one nobody uses (`SSOT-01`).
- **They call an API that changed.** Memory is the training data; the code runs the version in the
  lockfile. A method renamed two majors ago fails to compile, or worse, compiles and behaves
  differently.
- **They add a dependency for a one-liner.** A transitive tree, a licence, an advisory feed and an
  update cadence, all to save twenty lines (`AI-17`).
- **They ask the user for facts they could look up.** "Which ORM do you use?" when the manifest says
  so. Each one spends the user's attention and shows the agent did not look.

See principal-engineer § Overrides.

See principal-engineer § Solo or team.

This skill is the broad, shallow pass before building: does it exist, was it decided, what is
installed, what does the real API look like? `archaeology` is the deep dig into one rule.
`principal-engineer`'s lanes set how much search a task gets
([Time-box](#time-box-and-when-to-stop)).

---

## Default rules

1. **Search before you create.** Anything new (function, module, table, endpoint, dependency,
   design) leaves a `Searched:` line behind.
2. **Cheapest rung first; stop at the first conclusive answer.** Conclusive means you can name the
   file, symbol, document or version that settles the question. A hit you have not read is not
   conclusive.
3. **Do not trust memory of an API.** Read the version from the lockfile, then the docs for that
   version. An API recalled from memory is `ASSUMED` evidence until checked (`AI-19`).
4. **Facts are yours to look up; decisions are the user's to make.**
5. **Time-box it.** A search that runs longer than the work it saves has failed too (`AI-10`).

---

## The ladder

Each rung costs more than the last. Climb in order; stop at the rung that answers.

### 1. This repo, by name and by shape

Search by name first, then by shape, because copies are renamed far more often than reshaped
(`LEG-16`).

- **Names:** the obvious name, its synonyms (`invoice`/`bill`/`receipt`, `customer`/`client`/
  `account`), abbreviations, the term in `GLOSSARY.md`, and any second language the codebase uses.
- **Shape:** the data it would touch (table and column names, payload fields), the endpoint or route
  it would serve, the message or label the user would see, the config key, the event or queue name,
  the constants it would carry (`0.07`, `86400`, a status set).
- **Tools:** `rg -n -i 'name|synonym'` for content, `rg --files | rg -i name` for file names; symbol
  search and the LSP (go to definition, find references, workspace symbols) where available. `rg`
  skips ignored files; add `--no-ignore` when the answer may be in generated or vendored code.
- **Few hits?** Suspect dynamic dispatch, names assembled from strings, reflection or config-driven
  wiring before concluding "it does not exist".

| About to build | Search for |
|---|---|
| A helper (dates, money, retries, slugs) | The verb and noun, synonyms, the utilities folder, the function the stdlib would offer |
| An endpoint | The route path, the table it reads, the response field names, the screen that would call it |
| A table or column | The business term and synonyms in migrations, models and the schema dump |
| A validation or business rule | The error message text, the threshold constant, the status values |

### 2. The project's own memory

Here the question is: was it tried, decided or rejected? A rejected option with its reason is the
most valuable hit on the ladder (`SSOT-14`, `LEG-08`).

- **Docs:** `README`, `AGENTS.md`, `ARCHITECTURE.md`, `docs/`.
- **Decisions:** ADRs (usually `docs/adr/`). Read the options rejected, not only the decision.
- **Vocabulary:** `GLOSSARY.md` (owned by `domain-modeling`) gives the agreed term and its synonyms;
  feed them back into rung 1.
- **Issues and PRs, open and closed:** `gh issue list --search "<words>" --state all`,
  `gh pr list --search "<words>" --state all`. A closed, unmerged PR is an attempt that failed; read
  why before trying again.
- **History:** `git log -S'<string>' --oneline` finds commits that added or removed a string;
  `git log -G'<regex>'` does the same for a pattern; `git log --grep='<word>' -i` searches messages;
  `git log --diff-filter=D --name-only -- <path>` finds deleted files. Before deleted code comes
  back, find why it went.

### 3. What is already installed

- **Standard library first** (`CODE-22`): date and time, URL and path handling, secure random,
  formatting and collation, deep copy, hashing.
- **Current dependencies:** read the manifest *and* the lockfile. The lockfile holds the resolved
  version and the transitive tree (`npm ls <pkg>`, `pip show <pkg>`, `go list -m all`,
  `cargo tree -i <pkg>`, `dotnet list package`). Importing a transitive dependency directly is
  adding one: it can vanish on the next update, so promote it to direct and treat it as rung 5.
- **Framework built-ins:** validation, migrations, auth, caching, scheduling, i18n, pagination.
  Note the installed version; rung 4 needs it.

### 4. Official docs for the exact version in use

- **Version:** from the lockfile, not the manifest range. `^4.2.0` may have resolved to `4.9.1`.
- **Sources, in order:** the vendor's docs for that version → the changelog, release notes or
  migration guide between the version you remember and the one installed → the installed package's
  own type definitions or source (the code that will actually run) → a docs MCP such as Context7 if
  one is connected → web search with the version in the query (`<library> 5.x <method>`).
- **Deprecations:** do not build on an API that the installed version marks deprecated.
- **Prove it:** the smallest call that runs (a REPL line, a scratch test) before you build on it.

### 5. Open source and package registries

Only when rungs 1–4 come up empty, and only for what is not the project's own business rule. Judge
every candidate on the same table:

| Check | Passes when | Where to look |
|---|---|---|
| Licence | Compatible with the project's licence and use; permissive licences (MIT, Apache-2.0, BSD) usually are, copyleft (GPL, AGPL) needs a person's decision; check transitive licences too | `LICENSE`, registry metadata, a licence checker |
| Maintenance | A release or real commit within about a year, issues answered, more than one maintainer for anything core | Releases page, commit graph, issue tracker |
| Security advisories | No open high or critical advisory for the version you would install; past advisories fixed promptly (`SEC-15`) | GitHub advisories, OSV, `npm audit`, `pip-audit` |
| Size | Small transitive tree, no native build step unless needed; on the web, small and tree-shakable (`FE-13`) | `npm view <pkg> dependencies`, bundle-size tools, `cargo tree` |
| API fit | Does the job without forking or patching internals | One real case in a short spike |
| Adoption | Used by projects like yours; a tie-breaker, not a substitute for the rest | Registry downloads, dependents |
| Exit | Replaceable, because it will be called through one adapter (`ARCH-17`) | Your own design |

**Confirm the package is real.** Check that the exact name exists in the registry, that its
repository link matches, and that the publisher is who you expect. Agent-suggested names are
typosquatted, and some suggested names never existed.

**Build or depend:**

- **Build** when it is under about 20 lines you fully understand and can test, when you need one
  function of a large library, or when the package is a trivial wrapper.
- **Depend** when correctness is defined by a standard or the edge cases are adversarial:
  cryptography and password hashing (`SEC-04`), parsing standard formats (CSV with quoting, URLs,
  email headers, HTML sanitising), dates, time zones and calendars (`TIME-09`), Unicode, protocols
  (OAuth, OIDC, JWT).
- **In between, weigh it.** A dependency is code you cannot see inside that someone updates forever.
- A new dependency is a decision: propose it with a reason and wait for approval (`AI-17`), then pin
  it in the lockfile (`SHIP-15`).

### 6. Existing agent skills

When the work is a *process* (a review checklist, a release flow, a framework's idioms), a skill may
encode it.

- Check the skills already installed first, then `npx skills find <query>` and the directory at
  skills.sh; prefer a vendor's official skill for its own product.
- A skill is instructions your agent will follow, and some ship scripts. Read it whole, check its
  licence and upkeep as in rung 5, and propose installing it; do not install it on your own.

---

## Facts versus decisions

| Kind | Examples | Who answers | How |
|---|---|---|---|
| **Fact** | Which ORM, which version, where X is configured, whether a retry helper exists, what the API returns, what CI runs | You | Look it up; cite where you found it |
| **Decision** | Which of two libraries, whether to add a dependency, build or buy, whether behaviour should change, what a business rule should be (`AI-06`) | The user | Ask with the options and your recommendation |

- **Big searches go to a subagent with fresh context.** Give it the question, the rungs to climb and
  what you have already ruled out; ask for the answer and where it was found, not file dumps.
- **A fact you could not find** after the time-box is a fair question, if you say where you looked:
  "Searched the repo for `taxRate`/`vat`, the ADRs and closed PRs; nothing. Where is the VAT rate
  configured?"
- **Code tells you what the code does, not what it should do.** Whether a rule is right is a
  decision for the user (`principal-engineer`'s Ask Gate).

---

## Time-box and when to stop

| Lane | Search | Stop when |
|---|---|---|
| Trivial | None | — |
| Fast lane | One repo-wide grep for the name you will change or add | The grep is read |
| Full | This ladder, in order | The first conclusive hit, or about 10–15 minutes |

- **Stop** at a conclusive hit, when two rungs in a row add nothing and you have covered names and
  shapes, or when the time runs out. Then record it, and decide or ask.
- **Do not stop** at the first plausible match without reading it. A `calculateTax` may calculate
  something else; a docs page may be for another major version.
- **Extend the box** only when a miss is expensive (money, data, security, a dependency that will be
  hard to remove), and say that you did.

---

## Record what you searched

One line per search, in the close-out report, the PR description, the fast lane's `CALLERS:` line or
the Impact Map:

```
Searched: retry with backoff. Repo (rg retry|backoff|attempt): src/http/withRetry.ts. Reuse.
Searched: CSV export. Repo: none. Deps: papaparse 5.4.1, unparse() per v5 docs. Reuse it.
Searched: business days. Repo, deps, stdlib: none. date-fns 3.x (MIT, active). Ask; recommend it.
```

Then name the outcome, in this order of preference:

| Outcome | When | Write down |
|---|---|---|
| **Reuse** | It exists and does the job | Where it is |
| **Extend** | It exists and needs a small addition that fits its purpose | Why existing callers keep their meaning (`SSOT-03`) |
| **Wrap** | A dependency or vendor API does it, but its shape does not fit | The one adapter that will own it (`ARCH-17`) |
| **Depend** | A package passes the rung 5 table | The table result and the user's approval (`AI-17`) |
| **Build** | Nothing fits, it is the project's own business rule, or it is under the build line | What you searched and why each candidate failed |

Building what already exists in the repo makes a second copy: reuse the existing one, or plan to
delete one (`SSOT-01`). When you build something others will need, leave a signpost so the next
search finds it: export it from the obvious module, name it with the glossary term, list it in the
utilities index if the repo keeps one (`SSOT-18`, `AI-03`).

---

## Solo or team: what changes for search

| | Team | Solo |
|---|---|---|
| Before building a shared thing | Check open PRs, branches and issues (`gh pr list --search`, `git branch -r --list '*<word>*'`), then ask the owning team or channel (`CODEOWNERS`) | Nothing extra |
| Project memory includes | The team's tracker and the decisions written down from chat | Your own notes, ADRs, old repos and snippets |

---

## Hand off

| Next question | Go to |
|---|---|
| How one rule really behaves today, every copy, every caller | `archaeology` |
| Choosing open source for a new project | `kickoff` (uses rung 5 of this skill) |
| The business behaviour itself is unclear | `principal-engineer` (Ask Gate), `business-rules` |
| Adding the chosen dependency safely | `security` |
| Agreeing or recording a term | `domain-modeling` |
| The anti-patterns themselves | categories `AI`, `SSOT`, `SEC`, `SHIP` in `nohell/HELL-CATALOG.md` |
