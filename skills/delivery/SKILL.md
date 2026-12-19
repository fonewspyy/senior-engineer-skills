---
name: delivery
description: >
  How to take work from merge to real users with a way back at every step: environments, a
  pipeline running the same commands as dev, pre-release checks, staged rollout, smoke tests and
  watching, rollback criteria agreed in advance, post-release cleanup, what an agent does alone
  versus with approval, and who approves and watches when you work solo or in a team. Load when
  setting up CI/CD, deploying or releasing, writing a runbook, or letting an agent run from code to
  deployment.
license: MIT
---

# delivery — from merge to users, with a way back at every step

Work that is merged but not yet used has delivered no value, and work that has shipped and cannot
be rolled back is the biggest risk in the whole cycle. This file covers the last stretch: from code
landing on the main branch to confirming that users can actually use it, and clearing what is left
over.

An agent can do almost all of this stretch: write the pipeline, prepare the runbook, run the
checks, deploy to staging, read the logs after release. What it does not do on its own is set by
one rule.

See principal-engineer § Overrides.
See principal-engineer § Solo or team.

---

## The core rule

> **An irreversible action on the real system needs a human's approval each time.**
> The agent prepares everything so it is ready to press, then stops (`AI-02`, `AI-18`).

- "The real system" means production and anywhere else that holds real users' data.
- Enforce approval through system permissions: by default the agent does not hold production
  credentials. A prohibition written in an instructions file does not stop anything.
- The approver must see what will happen: diff · migration · rollback plan · staging result.
  Clicking through without reading is not a review (`docs/llm-reality.md` item G4).
- If the user explicitly tells the agent to perform the action itself, the agent states the risk
  once and proceeds.

### Who approves and who watches, solo or team

| | Solo | Team |
|---|---|---|
| Approver | You. Asking for the feature is not approval to deploy it. Approve from the step 3 checklist ticked in writing, not from memory of what you built | Named per environment in the runbook; for a migration or a money, stock or permission change, someone other than the author |
| The pause | Between staging green and production: step away, then re-read the checklist and the rollback commands before pressing. Longer (a fresh session) when a migration cannot be reversed | The approver's reading is the pause |
| When | Only when you can watch for the whole period the runbook names; not just before you stop for the day (`SHIP-12`) | Inside the team's release window; announce start, finish and any rollback where the team will see it |
| Rollback | You are on call, possibly tired: the runbook's commands must run without thinking | A named rollback owner for the watch period, and an escalation order (`TEAM-12`) |
| What changed | CHANGELOG | CHANGELOG plus release notes for the people affected (support, operations, users): what changed, what to watch for |

---

## Process — eight steps

### 1. Define the environments first

| | Used for | Data | Who deploys |
|---|---|---|---|
| dev | writing and trying | fake data | agent and people |
| staging | rehearsing the real deploy, including rollback | data shaped like real data, no real personal data | automated pipeline |
| production | real users | real | pipeline, after human approval |

- Have a rehearsal environment close to production; do not use production as the test bed
  (`SHIP-11`).
- Only config values may differ between environments. Code has no branches on the environment
  name (`CFG-02`).
- Validate config at startup: stop if a required value is missing, and make defaults the safe
  value (`CFG-07`, `CFG-08`).
- The list of keys to set lives in the repo; secret values live in a secret store (`CFG-12`,
  `SEC-02`).
- Build once, then promote the same artifact through each environment. What was checked and what
  ships must be the same thing (`SHIP-14`).

### 2. The pipeline runs the same commands as a dev machine

The pipeline calls the same `scripts/` that `AGENTS.md` names (`repo-blueprint` step 4). If CI has
its own commands, local results and CI results diverge, and the agent reports "passing" from a
machine nobody trusts.

```
every push
  format · lint · typecheck          fastest first; stop on failure
  unit test
  build → one artifact, tagged with the commit
  integration test against a real database of the same kind as production
  nohell-check on the diff only
  scan dependencies for vulnerabilities · scan for secrets committed by mistake
on merge to the main branch
  deploy to staging with the same artifact
  migration on staging
  smoke test
  ── human approval ──
  deploy to production with the same artifact
  smoke test · check post-release signals
```

- There is one way to deploy and it is repeatable. Do not copy files to a machine by hand. Every
  machine must be able to say which commit it is running (`SHIP-01`, `SHIP-02`).
- Pin the versions of build tools and dependencies (`SHIP-03`, `SHIP-15`).
- Secrets in the pipeline are masked in logs and scoped to what each step needs (`SHIP-16`).
- A red pipeline must say what to fix. Messages from checks you write yourself should include the
  fix; the next agent run will read them.
- Do not turn a pipeline green by disabling a check, skipping tests, or marking a step
  allowed-to-fail. All of these move the goalposts (`test-integrity`).

### 3. Check readiness before release

```
□ proof's evidence block is complete, and the evidence level matches the risk of the work
□ Impact Map has every box filled, including ROLLBACK and OBSERVE           principal-engineer
□ migration: re-runnable · read by a person · backup first · reversible or has a compensation plan   SHIP-05 SHIP-06 AI-18
□ schema and code ship in separate steps: add first, move next, remove last  SHIP-07 · data-migration
□ rollback plan is written as runnable commands and was actually rehearsed on staging   SHIP-04
□ the result of the rollback was compared against the original and matches; the rollback merely running is not enough   SHIP-17
□ risky work sits behind a flag that can be turned off without a new release; the flag has an owner and an expiry date   ARCH-19
□ you know what to watch after release: logs of the changed path · numbers that must not change   OBS-01
□ this work's runbook is in docs/runbooks/ and the person deploying has read it
□ release happens while someone is watching                                  SHIP-12
```

For any item you cannot tick, report it as it is and let a person decide whether to ship. Do not
tick it on a "should be fine".

### 4. Write the runbook before release

A runbook is a register (per `repo-blueprint`) under `docs/runbooks/`, one file per topic.

```
# Deploy <name>
Before:        what to check · who must know · what to back up
Deploy steps:  commands step by step · the result to expect at each step
After:         smoke test · signals to watch · how long to watch
Rollback:      criteria that require rollback · rollback commands step by step · what to check after
Data:          the point after which a migration cannot be reversed, and the compensation plan past it
Contacts:      who decides · who owns the neighbouring systems
```

- Write commands that can be copied and run, with the expected output. Someone deploying at 2 a.m.
  must be able to follow it without thinking.
- For a system deployed by hand today: write a runbook for the method actually in use first, then
  move it step by step into a pipeline.

### 5. Roll out in stages

Choose by what the system supports, from lightest to heaviest.

| Method | Fits | Roll back by |
|---|---|---|
| flag off, then on for a small group of users first | new behaviour that can be switched separately | turn the flag off |
| one machine or a small share of traffic first | systems with several machines | pull that machine out |
| two sets, switched | systems that must switch as a whole | switch back |
| everything at once | a small single-machine system that can roll back within minutes | deploy the previous version |

- New and old code always run side by side for a while. Both must be able to read and write the
  same data. This is why schema changes add first and remove later.
- For work touching money, stock or permissions, compare the new path's results with the old
  path's on real data before making the new path the real one (`data-migration`, shadow-read
  step).

### 6. Check after release

Deployed is not done. `proof`'s highest evidence level is USED, and only this step produces it.

```
□ smoke tests of the critical paths run automatically right after release, and the result is attached to the release record   SHIP-13
□ the path this work changed was really called at least once and gave the right result
□ error rate · response time · queue backlog compared with before release
□ business numbers this work should not change are unchanged
□ no new kind of error in the logs
□ the deployed machine runs the intended commit, and what is on the machine matches the repo   SHIP-01 SQL-24
```

Keep watching for the period agreed in the runbook. Work with a processing cycle (end of day, end
of month) has not passed until that cycle has actually run.

### 7. Roll back on criteria agreed in advance

Write the rollback criteria before release, because after release people tend to want to fix
forward while the system is broken.

- Criteria are numbers or checkable events, e.g. smoke test fails · errors above the pre-release
  level · money or stock figures do not match.
- When a criterion is hit, roll back first, then find the cause on a system that works again.
- The agent may roll back on its own only what the runbook says can be undone without losing data
  (turn a flag off · switch back to the previous version). A rollback that touches data needs the
  same approval as a release.
- A hotfix on production goes into the repo before, or immediately after, the fix, with a test
  that guards against the original bug (`SHIP-10`).

### 8. Close the work

```
□ version number set and CHANGELOG written from what actually shipped
□ release record: date and time · commit · who approved · smoke test result · what deviated from the plan
□ flags for fully enabled work are removed together with the old path they wrapped   ARCH-19 SSOT-01
□ the "contract" step of expand-contract is scheduled and has an owner, not left as permanent temporary code
□ C-cycles in CONSOLIDATIONS.yaml that this work can close are closed
□ runbook updated with what was actually found during release
□ if something went wrong: write an incident record that looks at the system and the process, then add a guard a machine can enforce   TEAM-13
```

When an incident happens a second time, propose it as an entry in the repo's catalog following the
`nohell` rules.

---

## What the agent may do on its own

Defaults; the user can change them (see principal-engineer § Overrides).

| Does on its own | Needs human approval first | Does not do by default |
|---|---|---|
| write and edit pipelines, runbooks, deploy scripts | merge to the main branch | hold or request production credentials |
| run all checks, build, and deploy to dev | deploy to production | disable or skip checks to get a pass |
| deploy to staging via the pipeline and rehearse rollback | run migrations outside a dev machine | change production directly outside the pipeline |
| read logs and numbers after release, then report | enable a flag for real users | delete data or backups |
| turn a flag off or switch back when a runbook criterion grants it | a rollback that touches data | report a successful release without a smoke test result |
| prepare the version number and CHANGELOG | add a dependency or external service (`AI-17`) | move rollback criteria after release |

Adjust this table to the system's risk, but write the version in use into `AGENTS.md` and enforce
it with permissions.

---

## Scale to size

| System | Minimum |
|---|---|
| a script or internal tool used by one person | in the repo · tests run with one command · known way back to the previous version |
| an internal system with several users | steps 1-4 and 6 · deploy via a pipeline · one runbook file |
| a system touching money, stock or personal data | all eight steps · rehearse rollback for every release with a migration |

A system with no CI at all: the first step is automated build and tests on every push (`SHIP-02`).
Other steps can wait until that is green.

---

## Output

```
environment:   <where it went> · artifact <commit>
pre-release:   <N of M items> · failed items: <list + who accepts the risk>
rollback:      <command> · rehearsed on staging on <date> → <result>
approved by:   <who, when · solo: self, after the pause>   or   awaiting approval
after release: smoke <pass/fail> · signals watched: <list + before → after>
leftovers:     <flags to remove + date · schema contract step · runbooks to update>
```

Plus the related files: pipeline config · `docs/runbooks/<topic>.md` · release record.

---

## Related

| Topic | See |
|---|---|
| evidence that work is done before release | `proof` |
| moving data that is in use | `data-migration` |
| where runbooks live, and commands in `scripts/` | `repo-blueprint` |
| deploying to Kubernetes | `kubernetes` |
| pipeline secrets, pinning actions, pre-release security checks, and the order of response to a security incident | `security` |
| starting a new project end to end | `kickoff` (this file is phase 5) |
| individual deployment and config anti-patterns | SHIP and CFG categories in `HELL-CATALOG.md` |
