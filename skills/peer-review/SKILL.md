---
name: peer-review
description: >
  Code review for pull requests, from both sides: review a change someone else wrote, or get your
  own through review. Read the intent first, check in order of what a miss costs (data and money
  first, nits last), one labelled issue per comment with the reason and a fix, verify every finding
  before posting; write a PR a reviewer can read in one sitting. Includes the solo equivalent, a
  fresh-context second review. Load when reviewing a PR or diff someone else wrote, acting as an
  agent reviewer, preparing your change for review, or responding to review comments.
license: MIT
---

# peer-review — a second judge who does not share your understanding

The author of a change checks it with the same understanding that wrote it. Review exists to bring
a second one. It fails in two familiar ways: the rubber stamp, where "LGTM" means nobody read the
logic (`TEAM-06`), and the formatting review, thirty comments on whitespace and none on what the
code does (`TEAM-07`).

`proof` is the author checking their own work before asking anyone. This file owns the rest:
reviewing someone else's change, the PR as a document, and the conversation around it. Review is
not where the author's testing happens; a reviewer who is the first to run the code is doing `proof`
for someone else.

An automated reviewer (Claude Code's built-in `/code-review`, a CI bot) produces findings; this skill is
the process around them: what to check first, which findings to post, and how the PR and the
conversation should go.

See principal-engineer § Overrides.

See principal-engineer § Solo or team. What differs for review:

| | Solo | Team |
|---|---|---|
| Second reviewer | a fresh-context subagent (section 5) and CI | the owner of the area (`CODEOWNERS`) and CI |
| Who says merge | you, after a cooling-off re-read for risky work | the owner, after their review |
| The record of the change | a commit message with the why and the `proof` block at minimum | the PR description in section 3 |

---

## 1. Reviewing someone else's change

### Read the intent before the diff

Open the ticket, issue or PR description first. Write one sentence: "this change should make X do
Y, for Z." If you cannot write it, your first comment is a `question` asking for it, not a line
review.

Then check the scope against that sentence:

- **The diff does more than the intent**: an unrelated refactor, a reformatted file, a dependency
  nobody asked for (`LEG-06`, `TOOL-07`, `AI-17`). Ask for it to move to its own PR.
- **The diff does less**: an item from the ticket is missing, a migration nothing uses, a new
  endpoint with no test (`TEAM-04`). Missing work shows no red or green lines; compare against the
  ticket, not the diff.

**Size gate.** Reviewers find markedly fewer defects past about 400 changed lines in one sitting
(SmartBear's study of review at Cisco). A diff well past that, or one with more than one concern,
gets a request to split before line-by-line review (`SHIP-09`, `SSOT-09`). Generated files,
lockfiles and mechanical renames in their own commit do not count toward the size.

### Run it if you can

Check out the branch, run the tests and exercise the changed path. Green CI is evidence about what
CI runs, not about the change (`AI-05`). For a behaviour the change claims to guard, break the code
in one place and watch a test go red; the method is `proof` step 3, run on their branch. If you only
read it, say so in the review: "read, not run".

### Review in order of what a miss costs

Spend the time at the top. A money change whose review holds only nits has not been reviewed.

| # | Look at | What a miss looks like | Go deeper |
|---|---|---|---|
| 1 | Data correctness and money | wrong rows written, rounding done in a second place, a total that disagrees with its lines, history rewritten, a status the workflow forbids | `business-rules` · `TIME-02` `ARCH-21` |
| 2 | Contracts: API, schema, events | a field removed or retyped, nullability changed, schema and code shipped in one step | `data-migration` · `API-02` `SHIP-07` |
| 3 | Security | a new endpoint with no server-side permission check, no ownership check on an id from the URL, unvalidated input, a secret in the diff | `security` · `SEC-05` `SEC-06` `API-11` `SEC-02` |
| 4 | Concurrency and transactions | check-then-act, a retry or double click that posts twice, a transaction held open across a network call | `TXN-17` `TXN-06` `TXN-01` |
| 5 | Tests | they pass without the change, assert only "no error", mock the thing under test, or were edited to go green | `test-integrity` · `TEST-09` `TEST-02` `AI-13` `AI-21` |
| 6 | Performance | a query per row, an unbounded list, work that grows with n on a path a user waits on | `performance` (check against its recorded budget) · `API-09` |
| 7 | Readability and naming | names that disagree with the glossary, comments that disagree with the code, a shape unlike its neighbours | `conventions` · `AI-07` |
| 8 | Nits | taste the linter does not cover | if it recurs, ask for a lint rule instead (`TEAM-15`) |

Read beyond the red and green lines:

- **The tests first.** They say what the author believes the change does. A gap between the tests
  and the description is your first finding.
- **Callers of anything whose signature or meaning changed**, including callers outside the diff.
- **What the diff deletes.** Is anything still using it?
- **What is not there**: the migration, the doc update, the test for the rejected case, the feature
  flag's removal date.

### Write comments that can be acted on

Label every comment with its severity, as the first word, so the author can sort them.

| Label | Means | Blocks merge? |
|---|---|---|
| `blocker` | wrong result, data loss, a security hole, a broken contract, a test that proves nothing | yes |
| `should` | a real problem that is safe to fix in a follow-up if the author commits to it | by team agreement |
| `question` | you may be missing context; the answer decides whether it is a finding | until answered |
| `nit` | style or preference; take it or leave it | no |

A team already using Conventional Comments or another scheme keeps it; what matters is a label
everyone reads the same way.

- **One issue per comment**, anchored to the line. Five problems in one comment get one reply.
- **Say why, concretely**: the input that triggers it and the wrong result it gives. "Fragile" is not
  a reason; "a refund larger than the payment makes `balance` negative and the next sale fails" is.
- **Suggest a fix**, or say you do not have one. A suggestion the author can apply in one click beats
  a paragraph.
- **About the code, not the person**: "this loop", not "you".
- **Taste is a `nit` at most**, unless a shared convention covers it; then cite the convention.

```
blocker: applyDiscount runs after VAT is computed (orders/total.ts:88), so VAT is charged on the
undiscounted price. Order 1,000 with a 10% discount at 7% VAT gives VAT 70 instead of 63.
Move the call above line 84 and add a test with a discount and VAT together.
```

### Approve, request changes, or comment

- **Approve**: no blockers left. `should` items may ride along if the team accepts follow-ups.
- **Request changes**: at least one blocker. Say what would turn it into an approval.
- **Comment**: open questions that could become blockers, or you reviewed only part of it.

In every case, state what you covered: "reviewed the service and its tests; did not review the
migration." A partial review sent as an approval is a rubber stamp with extra steps.

**Time to first response:** within one working day, the maximum Google's published review guide
allows. If you cannot review in time, say so and hand it on; "I will get to this tomorrow at 10" is a
first response. Unreviewed PRs age into long-lived branches (`SHIP-08`).

**Re-review** the delta since your last pass, check each blocker was fixed the way you meant, and
resolve your own threads when it was.

---

## 2. An agent as reviewer

An agent reviewer fails differently from a person. It invents issues (a function it assumes exists,
a null case the types already rule out) and states guesses in the same confident tone as facts. It
also produces volume, and thirty comments where three matter teach people to skip all thirty,
including the real one. By default:

- **Verify every finding against the code before posting.** Open the file, read the lines, follow the
  call to its definition and to its callers. If settling it needs a run, run it. A finding you could
  have checked and did not is at most a `question`.
- **Cite `path:line`** in the new version of the file for every finding, and quote the line when the
  platform does not anchor comments.
- **Prefer fewer, high-confidence findings.** Post only what you would bet on. A "might" becomes a
  `question` that names what would settle it: "if `items` can be empty, line 42 divides by zero; can
  it?"
- **No more noise than signal.** No restating what the code does, no summary of the author's own
  description, no lint-level style comments, no praise padding. Group nits into one comment or leave
  them out. More than about ten non-nit findings means the change needs splitting or a conversation,
  not more comments.
- **Stay in the change.** Flag a pre-existing problem only when it makes this change wrong; otherwise
  list it briefly at the end, or not at all.
- **Do not invent the rule.** When the diff encodes a business rule with no source, ask for the source
  (`AI-06`); do not assert what the rule should be.
- **Label what you inferred.** "This endpoint is unused", concluded from reading source, is a claim
  about runtime you have not observed (`AI-19`).
- **Say what was not checked**: files skipped, tests not run, no access to the ticket.
- **Inform; the owner decides.** Approve or block only if the team made the agent a required
  reviewer; otherwise the verdict is a recommendation.

```
Intent:       <one sentence>   source: <PR description · ticket · none>
Ran:          <command> → exit <n>   or   read only, because <reason>
Findings:     <n> blocker · <n> should · <n> question · <n> nit
  blocker  path:line — <what goes wrong, with the input that triggers it> — <suggested fix>
  question path:line — <what could not be settled> — <what would settle it>
Not checked:  <files, areas, kinds of issue> — <why>
Verdict:      approve | request changes | comment   (a recommendation unless I am a required reviewer)
```

---

## 3. Preparing your change for review (team)

The reviewer's attention is the scarce resource. Spend yours so theirs goes on the logic.

1. **Run `proof` first, all of it.** The reviewer should not be the first person to run your code.
   Its output block goes into the description.
2. **One concern per PR.** Structure changes before behaviour changes, in separate commits or PRs
   (`LEG-06`).
3. **Mechanical changes in their own commit**: generated code, lockfiles, snapshot updates, mass
   renames, formatting. Name the command that produced them, so the reviewer can skip or regenerate
   instead of reading (`TOOL-10`).
4. **Small.** If it will not fit in one sitting, split it into a stack. If it cannot be split, say why
   and give a reading order.
5. **Write the description** with the repo's PR template if there is one (`repo-blueprint` owns that
   file); otherwise:

```
## Why
<the problem in one or two sentences, and the ticket link>
## What changes
<behaviour changes as bullets; say explicitly what a user will see differently>
## How it was verified
<the proof block: evidence level, commands and exit codes, where the tests were shown to fail>
## Risk and rollback
<what could break and for whom; how to roll back: a safe revert, a migration, a flag>
## Look here
<the parts you want eyes on, and your open doubts>
## Screenshots
<UI only: before and after, every state touched>
```

6. **Point at the risky part.** Name the file and the doubt under "Look here", and leave your own
   comment on any line whose reason is not obvious from the code.
7. **Pick reviewers who own the area** (`CODEOWNERS`, `TEAM-16`): one or two, not the whole team.
8. **Label agent-written work** in the commit or the description (`AI-11`, `LEG-14`).
9. **Draft until ready.** Open as a draft for early direction; mark it ready when CI is green and
   `proof` is done.

---

## 4. Receiving review

- **Answer every comment**: fixed (link the commit), or why not. "Won't fix, because …" is an answer;
  silence is not.
- **No defensiveness.** The comment is about the code. If the reviewer misread it, the code or the
  description was unclear; fix that too.
- **Check the claim before changing code.** Reviewers, human or agent, can be wrong. A wrong comment
  gets a reply with the evidence, not a change.
- **Fix the pattern, not the instance.** When a comment finds one bug, search the rest of the change
  for the same shape before replying "fixed".
- **Two rounds on one thread without agreement: talk.** Move it to a call or a chat with both people,
  then write the outcome back in the thread (`TEAM-05`).
- **Resolve only your own threads.** Whoever opened a thread resolves it, unless the team's
  convention says the author does.
- **Push fixes as new commits** during review so the reviewer sees the delta; squash at merge if the
  team does. Force-push over commits under review only if the team works that way.
- **Re-request review** after changes, with one line on what changed.

---

## 5. Solo — the reviewer you do not have

Working alone removes the second reader, not the need for one.

- **A fresh-context second review for risky changes**: money, data, security, migrations, anything
  hard to reverse. Start a subagent that sees only the diff and the stated intent (the one sentence
  and the acceptance criteria), not your conversation, and give it the order in section 1 and the
  rules in section 2. It does not share the understanding you wrote the code with, which is the
  point. Verify each finding it returns before acting on it; section 2 applies to its output too.
- **A cooling-off re-read before merging risky work**: after a break (the next session, or at least
  after other work), read the whole diff again from the top, in section 1's order.
- **CI is the second reviewer for everything a machine can check**: lint, types, tests, the `anti-pattern-check`
  rules. Your review time goes to what a machine cannot see (`TEAM-07`, `TEAM-15`).
- **A solo PR, when the user wants one,** is a record and a CI trigger; the section 3 template is
  optional there, the `proof` block is not.

---

## Size the review to the change

| Change | Review |
|---|---|
| Typo, docs, comment | one pass for intent and scope |
| Bug fix, feature | all of section 1 |
| Money, data, security, schema, anything irreversible | all of section 1, run it, and a second reviewer: the owner (team) or a fresh-context subagent (solo) |

---

## Related

| Topic | Go to |
|---|---|
| Checking your own work before anyone reviews it | `proof` |
| Whether a test proves anything; a red test | `test-integrity` |
| The business rule behind the code under review | `business-rules` · `archaeology` |
| The complexity budget to review against | `performance` |
| Threats and the security checklist | `security` |
| The PR template file, `CODEOWNERS`, branch protection | `repo-blueprint` |
| Overrides; solo or team | `principal-engineer` |
| Review anti-patterns | `TEAM-06` `TEAM-07` `SHIP-09` `LEG-06` `AI-05` in `anti-pattern-check/HELL-CATALOG.md` |
