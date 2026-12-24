---
name: business-rules
description: >
  Keep business logic correct: one owner and one definition per rule for reads and writes, effective
  dates, workflow states, money and rounding, and tests that guard the rule. Load whenever work
  touches money, stock, permissions, document status or historical data.
license: MIT
---

# business-rules — who owns the truth about this?

Wrong code is fixed and done. **A misunderstood business rule becomes wrong data that stays in the
database for good**, and it is usually found at the period close, not at deploy.

See principal-engineer § Overrides.

That is why this comes before code structure.

---

## 1. Every rule has exactly one owner

Before changing any rule, answer **where this rule is defined**, not "where all it appears".

```
fact:      "net selling price of a line item"
owner:     dbo.Sales_CalculatePrice          ← the only place allowed to decide
readers:   sales screen, quotation, sales report, API for the mobile app
writers:   the SP above only
evidence:  DB — call graph checked on 2026-08-22
```

If there is no owner yet, it is not time to change the rule. Do [archaeology](../archaeology/SKILL.md)
first, then open a C cycle in `CONSOLIDATIONS.yaml`.

---

## 2. Effective dates — rules have a lifetime, not just "now" (TIME-15)

**Symptom:** reprinting last month's invoice gives different numbers, because the code picks the row
with `IsActive = 1` as of today.

**Rule:** anything that is "a value that changes over time" is stored as a period and selected by the
**transaction's date**, not `GETDATE()`.

Almost always in scope: prices, costs, tax rates, discounts, credit terms, shipping fees, user
permissions, commission structures, calculation formulas, code mappings to external systems.

```sql
-- Wrong: always returns the current value, so old documents change when recalculated
SELECT rate FROM TaxRate WHERE IsActive = 1;

-- Right: the value in effect on the document's date
SELECT rate FROM TaxRate
WHERE valid_from <= @DocDate AND (valid_to IS NULL OR @DocDate < valid_to);
```

**Ask this of every lookup table:** if this value changes tomorrow, should yesterday's documents
change with it? If not, the table needs periods.

**The companion question:** do you need the *document date*, the *transaction date* or the
*accounting effective date*? They differ, and they are a common reason two reports disagree.

**Snapshot vs live reference:** if a value, once used, must stay fixed forever (for example a price
agreed with a customer), **store the value actually used in the document** instead of joining back to
master data every time. Store both the value and the id of the rule used, so its origin can be traced.

---

## 3. Read and write paths use the same rule (ARCH-21)

**Two symptoms, one cause:** a button is clickable and then errors / a button is greyed out when it
should work.

The cause is a read-side `CanConfirm()` and the real condition on the command side written in
different places, drifting apart over time.

```
One decider:       CanConfirmShipment(doc) → { allowed, reason }
   write side:     the command always calls it first and rejects with the same reason
   read side:      buttons/menus call the same function and show reason as a tooltip
   query side:     the "awaiting confirmation" list is derived from the same condition;
                   do not rewrite the WHERE clause in reports
```

**Check:** if changing the condition in one place changes the button, the list and the command
together, it is right. If you must edit three places, it fails, and it is an immediate SSOT candidate.

This applies to displayed quantities too: the on-hand number on screen and the number the system uses
to decide whether stock can be issued must come from the same definition.

---

## 4. Workflow is declared states, not scattered ifs

Write the state table before writing code:

| From | Event | To | Who may | Side effects | Reversible? |
|---|---|---|---|---|---|
| draft | confirm | confirmed | warehouse lead | reserve stock | yes, same day |
| confirmed | ship | shipped | warehouse staff | deduct stock | no, needs a reversing document |

Questions to ask someone who knows the process, which are rarely written down:
- Can it be cancelled after this state? What happens to stock and accounting already posted?
- Can steps be skipped? Who may skip them?
- What should the system do if a document sits in an intermediate state too long?
- Two people act on different steps at once: who wins?

**Do not make status a single numeric column that mixes several dimensions** (DATA-14), and do not
let status changes happen in several SPs without one central controller.

---

## 5. Money, rounding and recalculation

- Rounding is a **business definition**, not a technical detail. Know whether you round per line or
  per document and to how many places. Rounding at different points gives different results, and the
  difference shows up in summary reports.
- A calculation must be **repeatable**: the same data gives the same result. If recalculating gives a
  different number, something is reading a current value (back to section 2).
- Stored totals and totals computed from line items need a periodic reconciliation, not hope.
- Computed money records **which rule version was used**, so "why does this one use 7% and that one
  10%?" can be answered without guessing.

---

## 6. Business exceptions are not system errors

"Credit limit exceeded" is not a bug; it is an outcome the business expects.

- Separate *what the system rejects because of a rule* from *what the system breaks on*: different
  HTTP codes, different alert channels (ERR-06, ERR-14).
- Every rejection carries **a stable code and a reason the user can act on**, not "Save failed".
- Override paths (who may approve an exception to the rule) are part of the rule. Design them and
  record them in the audit trail, rather than leaving people to edit the database directly.

---

## 7. A rule changes, so its tests change (TEST-16)

Tests written for the old rule stay green after the business has reversed it. They then do two bad
things at once: they block the correct fix, and they act as false evidence that the system is still
right.

How to prevent it:

1. Tie tests to a rule id — `test('BR-014 tax uses the rate in effect on the document date')` — so you
   can find which tests guard a rule.
2. A PR that changes business behaviour but touches no test file needs a stated reason.
3. Keep rules as decision tables (input → expected) and generate tests from the table, so a rule
   change is edited in one place.
4. Tests that pin old behaviour for a refactor (characterization) are labelled separately from tests
   that assert "the business wants this". They have different lifetimes: the first can go once the
   move is done; the second stays.

---

## 8. Before closing work that touches business rules

- [ ] The rule you relied on is written down, with its evidence level and the name of who confirmed it
- [ ] The rule has one owner, and every caller uses it
- [ ] If the value changes over time, it has periods and is selected by the transaction's date
- [ ] The read side (buttons/lists/reports) uses the same condition as the write side
- [ ] Recalculating historical data gives the same numbers (with a test proving it)
- [ ] Rejection paths have a code and a message the user can act on
- [ ] Unanswered assumptions are recorded and have tests guarding them
