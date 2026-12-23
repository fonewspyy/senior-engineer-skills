---
name: takeover
description: >
  Take over someone else's (or an earlier agent's) unfinished, buggy or tangled work. Make it run
  and recoverable first, inventory it, capture the previous owner's knowledge, add a safety net,
  decide per part to keep, fix, wrap, replace or delete, then merge duplicates into one source and
  restructure step by step while it keeps working. Also how to write a handoff for a teammate or the
  next agent session, and how to receive one. Load when inheriting a repo or system, when its owner
  leaves, when resuming stalled work, when ending a session with work unfinished, or when a rewrite
  feels needed.
license: MIT
---

# takeover — inherit someone else's system without making it worse in week one

Almost every inherited system looks bad on day one. Part of it really is bad; the rest only looks bad
because you do not know its reasons yet. Odd code that has survived three years is often guarding
against a bug nobody wrote down (`LEG-07`, `LEG-11`).

See principal-engineer § Overrides.
See principal-engineer § Solo or team.

The two most expensive mistakes go in opposite directions. One is rewriting everything because the
old code is hard to read (`LEG-01`). The other is building new things alongside without
understanding the old, which leaves a system with two ways to do everything (`SSOT-01`). This file is
the order of work that avoids both.

---

## Three core rules

1. **Make it runnable and recoverable before changing anything.** If you cannot rebuild the system
   from the repo, or there is no backup that has been test-restored, every change is a gamble.
2. **Early on, do not change structure and behaviour in the same step** (`LEG-06`), and do not delete
   anything that "looks unused" until you have evidence of real calls (`LEG-03`).
3. **Every judgement about existing code carries an evidence level** as defined in `archaeology`.
   What you read in the source is not yet what the system actually does (`AI-19`).

---

## The eight steps

### 1. Stop the bleeding

On day one, do not read code yet. Answer these five questions.

```
□ Which commit is the running system built from, and does it match the repo?    SHIP-01 SQL-24
□ Is there a backup? When was the latest? Has anyone actually tried a restore?   SHIP-06
□ Who holds which access: servers, databases, domains, external service accounts, secret stores
□ Have secrets the previous owner knew, or that sit in the repo, been rotated?   SEC-02
□ If the system goes down tonight, who notices and who can fix it?              TEAM-12
```

Every "no" or "don't know" is the first piece of work, ahead of every bug and every stalled feature.
Work in this step that touches real systems (rotating secrets, pulling from production) needs human
approval as described in `delivery`.

### 2. Make it run on your own machine

- Build from the repo alone and note every point where you get stuck: tools with no pinned version,
  config values not in the repo, manual steps, missing seed data.
- Turn each sticking point into a file in the repo straight away: a list of keys to set (`CFG-12`),
  pinned versions (`SHIP-03`), a one-command script.
- Run the existing tests and record the real result as a baseline: how many pass, fail and are
  skipped. Do not make tests green in this step (`test-integrity`).
- Things that run in production but are not in the repo (stored procedures, scheduled jobs, config
  on servers) go in as the first commit, unchanged.

The output of this step is a first `AGENTS.md` per `repo-blueprint` step 7, items 1-2, and nothing
more yet.

### 3. Inventory what exists

Do not judge good or bad yet. Just count everything (`LEG-12`).

| Count | You need to know |
|---|---|
| Entry points: screens, endpoints, scheduled jobs, file receivers, webhooks | Who calls it, how often, when last |
| Data: tables, files, queues, caches | Who writes, who reads, which one is the source of truth |
| Connected systems: ones we call and ones that call us | Where the contract lives, who owns the other side |
| Unfinished work: unmerged branches, half-written code, flags left on, half-run migrations | What it was meant to do, how far it got |
| Pain points: most-edited files, bugs that keep returning | `/nohell-dig` answers this from git history |

- Call frequency must come from logs or real counters. If there are none, add a counter now and wait
  one full business cycle before deciding anything is dead (`SSOT-08`, `LEG-13`).
- Jobs that run monthly or yearly will not show up in one week. Ask the previous owner and check the
  business calendar (month end, year-end close).
- Write the results to `docs/archaeology/` as a record, and a one-page summary as an "as it really
  is" `ARCHITECTURE.md`.

### 4. Capture the previous owner's knowledge before they go

The previous owner's time is the resource that runs out fastest. Use it for what the repo cannot
tell you.

```
□ What breaks often, and how is it fixed each time?
□ What must not be touched, and why?                                         LEG-11
□ Recurring manual work: daily, month end, year end
□ Which customers or users have special cases baked into the code?
□ Each piece of unfinished work: what was it for, why did it stop, what is left?
□ Decisions that look odd: what constraints existed at the time?
□ If you could start over, what would you do differently?
```

- Write every answer into the repo on the day you hear it (`TEAM-01`, `TEAM-02`). Business rules go
  to `docs/context/`; reasons for decisions go to `docs/adr/` (format in `domain-modeling`), marked
  as recorded after the fact.
- The previous owner's account ranks lower as evidence than the system's real behaviour. Confirm
  anything about money, stock or permissions against real data, per `business-rules`.
- With no previous owner to ask, what remains is git history, commit messages, old tickets and
  long-time users. Everything you get from them is `HISTORY` or `ASSUMED`.

### 5. Put a safety net around what you will touch

You do not need tests for the whole system yet. Cover only the parts the next piece of work will
touch (`LEG-02`).

- Write tests that record current behaviour as it is, including behaviour that looks wrong
  (`TEST-08`). Note what looks wrong as a question; do not fix it yet.
- For parts that compute money or stock, keep the output of one real data set to compare before and
  after changes.
- Where a part cannot be tested because it has no seam, add the smallest seam first without changing
  behaviour (`ARCH-16`).
- Set baselines for metrics that must not get worse: passing tests, warning count, the result of
  `nohell-check --full --baseline` (`LEG-15`).

### 6. Decide part by part

Each item in the inventory gets one verdict, with evidence.

| Verdict | When | How |
|---|---|---|
| **Keep** | Works correctly, is used, does not block upcoming work, even if ugly | Do not touch; note why |
| **Fix** | Behaves wrongly, or blocks the next piece of work | Failing test first, then the fix, per `test-integrity` |
| **Wrap** | Messy inside but with a clear job, not yet worth rebuilding | Make the contract at the edge explicit, route every caller through it, leave the inside alone |
| **Replace** | Fixing costs more than rebuilding **and** the old behaviour is fully known | Part by part; old and new run side by side with results compared; a shutdown date for the old (`LEG-01`, `LEG-04`, `SSOT-16`) |
| **Delete** | Evidence that nothing called it for one full business cycle | Announce, then delete it together with everything that only serves it (`LEG-13`, `SSOT-01`) |

- "Hard to read" and "I don't like the style" are not reasons to replace. Reasons that count are a
  measurable bug, a measurable cost of change, or something the next piece of work needs that the old
  code cannot provide.
- The previous owner's unfinished work goes through the same table. For a long-stalled branch whose
  intent nobody knows, keep the patch in the record and close the branch. By default, do not merge
  what you do not understand.
- A full rewrite goes to a decision-maker with numbers: how many entry points the old system has,
  how many have known behaviour, how users will move over (`LEG-05`).

Write the result as one table in `docs/archaeology/` and present it to whoever assigned the work
before acting. The order of work is theirs to set, per `product-context`.

### 7. Merge duplicates into one source

Inherited systems often hold the same rule in several places, each giving slightly different results.

1. Find copies by the shape of the rule; names alone miss some (`LEG-16`, `archaeology`).
2. Prove with real data whether the copies give the same results (`SSOT-02`). If they differ,
   someone has to say which is correct. Do not pick one yourself.
3. Open one C-cycle line in `CONSOLIDATIONS.yaml` per consolidation: what the old copies are, the
   owner, the deletion date.
4. Move callers group by group, compare results, then close the old path and delete it, following the
   C cycle in `nohell`.

- Keep only a few cycles open at once. A cycle opened and never closed is one more duplicate
  (`SSOT-10`).
- Master data duplicated across tables (`DATA-12`) is merged with `data-migration`; code alone is
  not enough (`SSOT-13`).
- Order by pain: money and stock rules that disagree come first.

### 8. Reshape the structure to your target, step by step

This step comes last on purpose. Restructuring before you understand the system moves the mess from
one place to another.

- Follow the order in `repo-blueprint` step 7 and `conventions`.
- **Boy-scout rule, not a big clean-up day:** a file that real work has to touch is moved into the
  new structure in a separate commit before it is changed. Files no work touches stay where they are.
- Every new piece is born in the new structure from day one, with a lint rule that stops new code
  from appearing in the old structure (`architecture` step 6).
- Metrics are must-not-get-worse, not must-be-zero: files in the old structure, calls across
  boundaries, open C cycles (`LEG-15`).
- Renames and file moves are their own commits, never mixed with behaviour changes, so a reviewer can
  see the content did not change.

---

## Three common situations

| Situation | Start at | Watch out for |
|---|---|---|
| **Unfinished work**: stalled branches and a deadline | Step 2, then step 4 to learn the intent of the unfinished work, then decide per step 6 | Continuing half-written code you do not understand is often slower than restarting that part on known ground. Compare both before choosing |
| **Buggy work**: users keep reporting issues | Steps 1-2, then fix one at a time with a failing test first. Recurring bugs lead to step 7 | Patching symptoms one spot at a time without checking how many copies of the rule exist never ends (`AI-12`, `ARCH-08`) |
| **Tangled structure**: works, but every change breaks something elsewhere | All eight steps, with weight on step 5 before touching anything | Tearing down structure before the net exists, or restructuring while adding features |

---

## Handoffs — writing one and receiving one

The cheapest takeover is one the previous owner prepared for. When a session ends with work
unfinished, write the handoff you would want to receive. Where it lives: `repo-blueprint` step 6.

```
# Handoff: <work> · <date> · branch <name> at <commit>
Goal:      what the work is for and what done means (link the backlog item or spec)
State:     done · in progress (exactly where: file, step, failing test) · not started
Verified:  what was run and seen: command → result
Assumed:   what is believed but not checked, and how to check it
Open:      each open question · who can answer it · what waits on it
Run:       commands to build, test and reach the current state
Risks:     half-done irreversible steps first · what must not be touched, and why · what may break
Next:      the first thing to do
```

- Verified lines carry the `proof` level reached; claims about system behaviour carry their
  `archaeology` evidence level. "It works" with no run behind it goes under Assumed.
- Half-done irreversible steps lead the Risks line: a migration applied on staging but not
  production, a flag on for some users, a data fix run on part of the rows.
- Everything the reader needs is committed or linked. A handoff that depends on your working copy,
  shell history or chat is not a handoff (`TEAM-02`).
- One screen, rewritten each time. History belongs in commits and records.
- Solo: the reader is the next session or agent, with none of your memory; `AGENTS.md` sends it to
  the handoff first (`repo-blueprint` step 3). Team: put it where the work is tracked, name the
  receiver, and stay reachable until they have run it.

**Receiving one.** A handoff is the writer's account (step 4): it ranks below what you see yourself.

1. Check out the named commit and run the Run commands. A failure there is the first finding (step 2).
2. Re-run each Verified line the next step depends on before building on it (`AI-19`).
3. Read what changed since the handoff's commit.
4. Take each open question to the person named while they can still be reached.

---

## Avoid in the first month (by default)

- Rewriting the whole system, or switching framework, language or database.
- Deleting anything you have no call counts for.
- Reformatting the whole repo in the same commit as other work. A standalone commit containing only
  formatter output, agreed with the team, is fine.
- Upgrading dependencies wholesale together with bug fixes.
- Building a "correct new layer" over the old one with no plan to move callers and no date to shut
  the old one down (`SSOT-05`).
- Blaming the previous owner in docs or commits. Record what the system is and the reasons as far as
  they are known (`TEAM-13`).

---

## Deliverables

```
Runs:            builds from the repo with <command> · past sticking points, now fixed: <list>
Prod vs repo:    match   or   differ at <list + pulled into the repo yet?>
Recovery:        latest backup <when> · test restore <when → result>   or   not tried yet
Baseline:        tests pass/fail/skip <numbers> · must-not-get-worse metrics: <list>
Inventory:       entry points <n> · callers known <n> · unknown <list>
Verdicts:        keep <n> · fix <n> · wrap <n> · replace <n> · delete <n> · undecided <list + missing evidence>
Open C cycles:   <list + deletion dates>
Still ASSUMED:   <list + how to check>
```

Files: `AGENTS.md` · the as-it-really-is `ARCHITECTURE.md` · records in `docs/archaeology/` ·
after-the-fact ADRs · `CONSOLIDATIONS.yaml`

---

## Related

| Topic | See |
|---|---|
| Investigating one behaviour in depth, and evidence levels | `archaeology` |
| Digging git history for recurring pain | `/nohell-dig` |
| C cycles and `CONSOLIDATIONS.yaml` | `nohell` |
| Adding repo structure and `AGENTS.md` to an existing system | `repo-blueprint` step 7 |
| Where a handoff lives, solo or team | `repo-blueprint` step 6 |
| Moving or merging data that is in use | `data-migration` |
| Secrets left in the repo and access the previous owner still holds | `security` item 5 and that skill's `INCIDENT.md` |
| The target structure to move towards | `architecture` · `system-design` |
| Per-item rules for working with legacy code | the LEG and SSOT categories in `HELL-CATALOG.md` |
