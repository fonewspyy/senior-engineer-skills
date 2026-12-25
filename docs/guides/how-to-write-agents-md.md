# How to write AGENTS.md: a template and what to leave out

`AGENTS.md` is a file at the root of a repo that tells a coding agent how to work there. Codex, Cursor, GitHub Copilot's
coding agent, Gemini CLI and others read it, and so does Claude Code from version 2.1.277. The agent loads it in every
session, so a good one is short: the commands that run, a map of the folders, and which file to read for which task.

## A template to copy

Replace the examples with your own, and delete any line you have nothing to put on.

```markdown
# AGENTS.md

Order service for a chain of shops. Python API, PostgreSQL, one background worker.
Prices and stock are owned by the ERP. This service never changes them.

## Commands
- Install: `scripts/setup`
- Run: `scripts/dev`
- All tests: `scripts/test`
- One test file: `scripts/test tests/test_orders.py`
- Lint and types: `scripts/check`

## Folders
- `src/orders/`: order rules, no HTTP here
- `src/api/`: routes, thin
- `src/worker/`: background jobs
- `docs/`: start at `docs/index.md`
- `build/`, `vendor/`: do not read or edit

## Read this first
| To do | Read first |
|---|---|
| Touch money or stock | `docs/context/business-rules.md` |
| Add a table or column | `docs/generated/db-schema.md` |
| Deploy or roll back | `docs/runbooks/deploy.md` |

## Rules
- Money is stored in whole cents. Never use floating point.
- An order is never deleted. Cancel it.

## Done means
- `scripts/check` and `scripts/test` pass, and the reply shows their output.

## Ask a person first
- Production deploys, database migrations, new dependencies.
```

## What belongs in it

- What the system is, in about three lines.
- Commands that work when you paste them: install, run, all tests, one test file, lint.
- One line per top-level folder, including the ones not worth reading.
- A table that says which document to read before which kind of work.
- Rules you have had to repeat, and business rules nobody could guess from the code.
- How to prove that a task is finished, and what needs a person's approval.

The table saves the most context. Details about payments or deploys stay in their own files, and the agent opens one only
when the task calls for it.

## What to leave out

- Anything the agent can learn by reading the code.
- Style rules a formatter or linter already enforces.
- Long explanations of the architecture. Link to them.
- Capital letters and repeated warnings. If a rule must never be broken, put it in CI, a hook or a permission, where a
  machine enforces it.

## How long should AGENTS.md be?

Aim for about 100 lines and stay under 200. OpenAI's team describes an `AGENTS.md` of about 100 lines that works as a table
of contents, after [a single large file failed](https://openai.com/index/harness-engineering/). Claude Code's docs set a
[target of under 200 lines](https://code.claude.com/docs/en/memory) for `CLAUDE.md`, because longer files use more context
and are followed less well.

A line in CI keeps it there:

```sh
test "$(wc -l < AGENTS.md)" -le 200 || { echo "AGENTS.md is over 200 lines"; exit 1; }
```

## AGENTS.md or CLAUDE.md?

If several tools work in the repo, write `AGENTS.md`. By default, what Claude Code reads depends on which files you have
([docs](https://code.claude.com/docs/en/memory#agents-md)):

| The repo has | Claude Code reads |
|---|---|
| Only `AGENTS.md` | `AGENTS.md` |
| Both files | `CLAUDE.md` only |
| A `CLAUDE.md` with the line `@AGENTS.md` | Both |

A `CLAUDE.local.md` counts as a `CLAUDE.md` here. If you add one for your own notes, Claude Code stops reading the shared
`AGENTS.md` for you, unless you change the "Project instructions" setting.

Don't keep the same text in both files. One of them will go out of date.

## Subfolders

A folder with its own rules can have its own `AGENTS.md`. The file closest to the code being edited
[takes precedence](https://agents.md/), so the root file doesn't need rules that matter in one place only.

## Keep it true

An agent follows a wrong instruction as readily as a right one. Let CI run the same scripts the file names, so a command
that stops working turns the build red. When a change makes a line untrue, fix that line in the same commit.

## Test it

Open a new session with no other context and give the agent one small task. Everything it has to ask, and every wrong
command it tries, is something missing from the file.

## Where this comes from

This is the short version of step 3 of the [`repo-blueprint`](../../skills/repo-blueprint/SKILL.md) skill, which also
covers the `docs/` folder, checks that stop documents from going stale, and moving an existing repo over in small steps.
The advice draws on the sources linked above. This repo has not measured it the way it
[measured other skills](../do-agent-skills-work.md).
