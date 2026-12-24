---
name: test-integrity
description: >
  Write tests you can trust, and know what to do when one goes red: expected values from outside the
  code, cases from named techniques, red before green, and when to fix code versus the test; by
  default never edit a test just to go green. Load when writing or editing tests, on red or flaky
  tests/CI, or when setting a flaky-test or shared-fixture policy, solo or team.
license: MIT
---

# test-integrity — the test is the judge; do not move the goalposts

One agent writing both the code and the test uses the same understanding twice. If that
understanding is wrong, the test confirms the mistake with confidence (`docs/llm-reality.md` item
G6). And when a test goes red, the shortest path to green is editing the test, which quietly makes
the whole suite meaningless (item F2).

This file has two parts: **what to do when a test goes red** and **how to write a new test you can
trust**.

See principal-engineer § Overrides. The default below holds unless the user explicitly tells you to
change a test anyway; then do it, say once which guard you are removing if it covers a P1-class
risk, and list the test in the report.

See principal-engineer § Solo or team.

---

## Default rule: a test turns green only because the behaviour it measures is now right

All of the following move the goalposts. By default, do not use them to make a test pass.

| Move | What it looks like |
|---|---|
| Remove the test | delete · `skip` · `xit` · `@Ignore` · `@Disabled` · `pytest.mark.skip` · comment out · leave a `.only` so other tests do not run |
| Loosen the assertion | `toEqual` → `toBeDefined` · whole-object compare → some fields · equals → contains · widen the tolerance · delete an assert line |
| Set the expected value from the code | paste what the code returns as the expected value |
| Update every snapshot | `-u` · `--update-snapshots` without reading each snapshot diff |
| Mock the thing under test | the test passes because the real code is never called (`TEST-02`) |
| Code that knows the test | production code catches the test case's value or checks for test mode (`AI-21`) |
| Buy time | raise a timeout · add retries · lengthen a `sleep` (`TEST-06`) |
| Move the threshold | lower the coverage threshold · drop files from the CI run (`AI-14`) |
| Run selectively | run only the passing tests, then report "tests pass" |
| Swallow inside the test | `try/catch` around an assertion · assert only "does not throw" (`TEST-09`) |

---

## When a test goes red

```
Red test
 │
 ├─ 1  Read the whole failure message: expected what, got what, at which line
 │     Do not edit any file until you can explain why it got that value (AI-12)
 │
 ├─ 2  Red because of this work, or red already?
 │     Run the same test on the untouched base
 │       ├─ already red → report separately; do not fix or skip it in this work
 │       └─ newly red   → go to 3
 │
 ├─ 3  Where does the test's expected value come from?
 │       ├─ spec · business rule · real data example · a person confirmed it
 │       │     → the test is right  ⇒ fix the code
 │       ├─ the test records old behaviour, and this work was asked to change that behaviour
 │       │     → the test may be changed, per "Conditions for changing a test" below
 │       └─ unknown origin
 │             → archaeology (the test's git log · ticket · author); still unknown = ask
 │
 └─ 4  Passes sometimes, fails sometimes
       → a bug in the test or the code; find the cause: time · run order · shared state · network
         do not retry until it passes (TEST-03); cannot fix it now → "Solo or team" below
```

### Conditions for changing a test

You may change the expected value or assertion of an existing test when **all** of these hold:

1. You can point to which requirement changed and where it came from (a person, a document, a
   ticket). "The new code returns this" is not a source.
2. The new expected value is computed from the new requirement, not copied from the code's output.
3. The test after the change is as strict or stricter; the number of things asserted does not drop.
4. The close-out report lists every test file touched, with a reason per file, in a separate commit
   where possible (`TEST-16`, `AI-13`).
5. If the test guards money, stock, permissions, document status or historical data → **stop and ask
   a person first**, per the Ask Gate in `principal-engineer`, even if you are sure conditions 1–4
   hold.

If any condition is missing, by default leave the test alone: fix the code, or report that you are
stuck. An explicit user instruction to change the test overrides this (see the note at the top).

### When you believe the test really is wrong

It happens; old tests can be wrong. Do not change it silently. Propose:

```
❓ Test `cancel_after_confirm_returns_stock` expects 10 units returned, but the current rule should return 8
   I believe: the test is wrong; it was written before the damaged-goods deduction rule
   Evidence: HISTORY — the test was written in a1b2c3, two months before the commit adding the damaged-goods rule
   If I'm wrong: stock is over-deducted on every cancellation
   Reply "yes, the test is wrong" and I will set the expected value to 8 and cite the rule in the test name
```

---

## Designing a new test — five steps

### 1. Write what must be true as sentences first

Before writing test code, write this list in plain language. The source is a requirement, not the
code you just wrote (`AI-08`).

```
When <starting state> and <event>, then <observable result>      ← source: <rule/ticket/person>
When a requisition is confirmed and confirm is pressed again, then it is rejected and stock is not deducted a second time   ← BR-014
```

One sentence = at least one test. The test name is that sentence, not `test1` or `should work`. Tie
the rule ID into the name or a comment, so that when the rule changes you can find which tests must
change with it (`TEST-16`).

### 2. Find the oracle — where the expected value comes from

| Source of the expected value | Usable? |
|---|---|
| Computed by hand from the rule, with the working in a comment | Yes — best for money and stock formulas |
| An example from a real document or from a user | Yes |
| Production data a person has confirmed is right | Yes |
| Properties that always hold: total = sum of lines · convert and convert back gives the original · result never negative | Yes, and they catch bugs example cases miss |
| Output of the existing system (characterization) | Yes, but label it "current behaviour", not "correct behaviour" (`TEST-08`) |
| Output of the code you just wrote | **No** — that only confirms the code does what it does |

If you cannot find a usable source, you do not yet know what the correct behaviour is. That is a
question for `business-rules`, not for the test.

### 3. Choose cases by technique, not by a feeling of "enough"

These techniques are named and defined in ISO/IEC/IEEE 29119-4. Use the one that matches the shape
of the rule.

| Shape of the rule | Technique | Cases you get |
|---|---|---|
| Inputs fall into groups the system treats the same | equivalence partitioning | one case per group, including groups that must be rejected |
| There is a boundary (credit limit, minimum quantity, cutoff date) | boundary value analysis | on the boundary, one step below, one step above |
| The result depends on several conditions at once | decision table | one case per condition set; mark impossible sets as impossible |
| A document has states and an order | state transition | every allowed transition and **every transition that must be rejected** |
| None of the above | error guessing from experience | use the list below |

Failure points that recur in real business systems — cover them for every relevant rule:

```
empty · null · zero · negative · duplicate · leading/trailing spaces · longest text the column accepts
submitted twice · two people pressing at once · crash midway then re-run
end of month · year rollover · calendar systems (e.g. Thai Buddhist Era vs. Gregorian) · midnight in another time zone · back-dated documents that must use the old rule
fractions of a cent that must be rounded · total after per-line rounding vs. rounding the total
```

Cases that must be **rejected** matter as much as cases that must succeed. A suite with only success
paths proves only that the system accepts everything.

### 4. See red before green

Write the test → run it → **it must go red, for the right reason** (the assertion fails, not a bad
import or a syntax error) → then write the code.

If the code already exists, do it in reverse: break the code in one place, watch the test go red,
restore it (`proof` step 3). A test that has never been seen red has no evidence it guards anything.

Bug fixes follow the same order: write a test that reproduces the bug, see it red, then fix. That
test stays as the regression guard (`TEST-14`).

### 5. Check the test before trusting it

```
□ asserts the real expected result, not just "does not throw" or "not empty"           TEST-09
□ mocks only outer edges (network, time, other people's systems); real code inside      TEST-02
□ creates its own data; runs alone; runs in any order                                   TEST-04 TEST-05
□ waits for a condition, not for time                                                   TEST-06
□ a test comparing two sides does not pass when both sides fail with the same error     TEST-17
□ queries · stored procedures · schema have at least one layer of tests on a real database   TEST-12
□ a failing test's message says which rule broke, without opening the test code
```

---

## Which layer a test belongs in

| What is tested | Layer | Why |
|---|---|---|
| Formulas, rules, decisions | unit, no I/O | fast; covers every edge case |
| Queries · stored procedures · migrations · column mapping | integration on a temporary real database | a mocked database cannot see a column that does not exist |
| Contracts with other systems | contract | know before deploy that the other side changed |
| Main user journeys | a few end-to-end tests | expensive and slow; confirm the pieces fit together |

Rules that affect money, stock or permissions always get tests, regardless of the coverage number
(`TEST-01`, `TEST-07`).

---

## Solo or team

| | Solo | Team |
|---|---|---|
| The suite you run | A fast local suite (the unit layer) that you actually run before every commit; slower layers run in CI. A suite too slow to run gets skipped, which is the same as having none | Same, and the full suite in CI gates every merge |
| Second reviewer | CI on a clean machine. For a test guarding money, stock or permissions, the fresh-context review checks where each expected value came from, not only the code (`TEST-13`) | The reviewer checks the source of expected values and every test file the report lists as touched |
| A flaky test you cannot fix now | Propose deleting it, naming the rule it guarded so a deterministic test can replace it (`TEST-03`). A quarantine with nobody else to pick it up is a skip that lasts forever (`TEST-15`) | Quarantine, below |
| Shared fixtures and builders | Yours; change them, then run the whole suite | Owned like code (`CODEOWNERS` on test-support files). Editing a shared fixture to turn your test green moves other people's goalposts: add a builder option, or change it with the owner (`TEST-10`) |

**Quarantine (team).** A flaky test nobody can fix today is quarantined, never retried:

- It keeps running and reporting (a tag and a separate CI job that does not block merges).
- It carries a named person as owner, a tracking issue and a deadline (`TEST-15`). At the deadline
  it is fixed, or deleted with the owner's agreement. The quarantine list does not grow from one
  release to the next.
- No automatic retries in CI: a retry hides the run in which a real race in the code showed itself.
- A test that went red in your own work is not flaky until tree step 2 shows it also fails,
  intermittently, on the untouched base. The agent proposes a quarantine and lists it in the output; it does not
  quarantine a test on its own to get green.

---

## Output

Goes in the close-out report, after the `proof` block.

```
New tests:            <n> · source of expected values: <source>
Must-reject cases:    <n>
Existing tests touched: none   or   <file> — <requirement changed + source>
Tests skipped/quarantined/deleted:  none   or   <test> — <reason · owner · expiry date · user instruction if any>
Already red:          none   or   <test> — proven on base, not touched
```

---

## Related

| Topic | Go to |
|---|---|
| You do not yet know the correct behaviour | `business-rules` · the Ask Gate in `principal-engineer` |
| You need to know what the existing code does before touching it | `archaeology` · `TEST-08` |
| Proving a test can fail, and reporting results | `proof` |
| Every test anti-pattern | category `TEST` and `AI-08` `AI-13` `AI-14` `AI-21` in `anti-pattern-check/HELL-CATALOG.md` |
