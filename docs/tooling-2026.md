# Tools that actually pay off for a solo maintainer of an enterprise system

> Only tools that change how the work is done, not everything on the market.
> Each one also says **who it is not for**, because a list with only upsides cannot be trusted.
> Prices and status change often. Always check the official page before deciding.

---

## Order of adoption

| When | What | Why this first |
|---|---|---|
| This week | Serena MCP + repomix + a tight AGENTS.md + the rule "verify by output" | All free, and they fix the two most painful problems: the agent does not understand the codebase, and the agent claims it is done |
| The next two weeks | promptfoo with 20-50 cases + Langfuse + check the cache hit rate | You start to have a measure of what regressed, instead of guessing |
| Next month | Pilot spec-kit on one feature + characterization tests on one stored procedure + a worktree workflow | These take effort to learn; start them after you have measurements |
| Always | Pin MCP/skill versions, run in an isolated box, turn off auto-updates | Security is not a phase |

---

## 1. Context engineering — free, and the best value

### Serena MCP — https://github.com/oraios/serena (MIT, free)
An MCP toolkit that uses language servers so the agent navigates code by symbol, not by file — `find_symbol`, `find_referencing_symbols` and `replace_symbol_body` return only the function you need, not the whole file.
- **Replaces**: stuffing whole files into context
- **Pays off**: large token savings on a big codebase, and it fixes the agent failing to find callers
- **Not for**: languages with weak language servers — T-SQL gets almost nothing; pair it with the SQL tools below

### repomix — https://github.com/yamadashy/repomix (free)
Packs a repo into one file to feed an LLM. Counts tokens per file, respects `.gitignore`, has a guard against accidentally sending secrets, and runs offline.
- **Replaces**: copying files into a chat one at a time
- **Not for**: really stuffing an entire large repo in (you hit context rot); use it to select parts

### Other options in the same group
- **code2prompt** — https://github.com/mufeedvh/code2prompt — a CLI with more flexible templates; can include a git diff
- **files-to-prompt** — https://github.com/simonw/files-to-prompt — the simplest
- **gitingest** — https://github.com/coderamp-labs/gitingest — replace `github.com` with `gitingest.com` in a link and get the content at once; good for a quick look at someone else's code
- **ast-grep** — https://github.com/ast-grep/ast-grep-mcp — search and edit code by syntax structure, not text; good for refactoring repeated patterns

---

## 2. SQL Server and legacy systems

### `sys.sql_expression_dependencies` (free, built into SQL Server)
The basis for building your own stored-procedure dependency graph. Use it with `sys.dm_sql_referencing_entities`.
- **Big caveat**: dynamic SQL is not captured — if a God procedure builds table names as strings, the graph is incomplete and you will believe the wrong thing
- Combine it with the "shape of the rule" search in `archaeology/SKILL.md` to close that gap

### Redgate SQL Dependency Tracker — https://www.red-gate.com/products/sql-dependency-tracker/
Commercial, free trial. Draws interactive relationship diagrams.
- **Pays off when**: you need to see how tangled the procedures really are, to discuss it with others
- **Not for**: a zero budget — doing it yourself with the queries above gets you about 80%

### Do it yourself (free)
Load procedure and view definitions into a graph, then find object names that reference each other. People have done this successfully on legacy warehouse systems.
- **Caveat**: short table names produce many false positives; filter by hand once

### MCPQL — https://glama.ai/mcp/servers/@hendrickcastro/MCPQL
An MCP server that lets the agent run dependency queries directly, if you want the agent to investigate on its own without you copying results to it.

---

## 3. Eval — cheap enough for one person

### promptfoo (MIT, free) — https://www.promptfoo.dev
Write tests as YAML, run them locally or in CI. Start with `npx promptfoo@latest init`.
- **Replaces**: changing a prompt and guessing whether it got better
- **Setup cost**: minutes. That is why it is recommended before the others
- **Not for**: viewing production traces — a different job

### DeepEval (free)
pytest style, many ready-made metrics. Good if you are on the Python side and want evals inside your existing test suite.

### Braintrust
A full platform for traces, evals and cost, but the usable plans are expensive for one person.
- **Not for**: a solo developer with no evals yet — start with promptfoo, then see where you get stuck

---

## 4. Observability

### Langfuse (MIT, free to self-host with Docker) — https://langfuse.com
Traces, cost tracking, prompt versioning, datasets.
- **Pays off**: you see what each session sent and what it cost — it really answers "why did the bill balloon this month"
- **Not for**: people who do not want to run another service locally (there is a cloud version; check the price)

### Helicone
Sits as a proxy with minimal code changes, focused on cost tracking per model and per user — the fastest option if cost is your only problem.

### OpenLLMetry
Sends traces in the OpenTelemetry standard into systems you already have. Good if you already run an observability stack.

---

## 5. Parallel work and orchestration

### git worktree (built into git, free)
The basis for running several agents at once.
- **The most important caveat**: worktrees prevent file collisions in a folder, but **do not prevent logical collisions**. Two agents in different worktrees can change the same rule with nothing warning you
- Add a check before dispatching work: will two tasks touch the same file?

### Claude Code plugins / marketplace — https://code.claude.com/docs/en/discover-plugins
Installs skills, commands, hooks and MCP servers as one bundle. The official directory is https://github.com/anthropics/claude-plugins-official
- **Not for**: installing from community marketplaces without reading the code — see S2 in the myth document

---

## 6. Standards and sources to follow

- **AGENTS.md** — https://agents.md — a common "README for agents" format that works across tools (Claude Code also reads `CLAUDE.md`)
- **GitHub Spec Kit** — https://github.com/github/spec-kit — a spec-driven workflow that works with many agents; see `skills/kickoff/SKILL.md`
- **Sources worth following** (not beginner content): Simon Willison · Anthropic Engineering blog · Cognition blog · Chroma Research · seangoedecke.com

---

## Signals that it is time to change the plan

| Signal | Means | Do |
|---|---|---|
| Evals drop when you switch to a new model | The new model is not better for *your work* | Do not upgrade (contradicts M5) |
| Cache hit rate below 50% | Something that changes often sits at the front of the prompt | Move it to the end (K2, K3) |
| Real time per task does not fall in a before/after measurement | The agent does not help with this kind of work | Use it less on legacy areas you know well (H1, F4) |
| Context often exceeds about 300k tokens | You are in context-rot territory | Compress, or split into subagents (K7, X2) |
| The number of open C cycles is growing | You build new things faster than you delete old ones | Stop building; close cycles first (SSOT-01) |
