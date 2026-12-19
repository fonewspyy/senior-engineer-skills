---
name: ui-composition
description: >
  How to build screens from composable pieces: survey the pieces that already exist before building,
  split a page into layers (tokens, primitives, composites, page sections), define each piece's
  contract, implement every state, then open the real thing in every state before handing it over.
  Load it when creating or changing a screen, an on-screen form, a component or a layout, on web or
  in an app.
license: MIT
---

# ui-composition — build screens from pieces that fit together

See principal-engineer § Overrides.

Agents write screens one page at a time, one file per page. The button is rewritten on every page,
and colours and spacing are typed in directly everywhere. The tenth page looks like it came from
another system, and changing the primary button colour means editing two hundred files (`FE-09`,
`AI-16`).

The `FE` category in the catalog says what not to do. This skill gives the order of construction.
Whether it looks good is the job of a design skill used alongside; this skill covers structure and
completeness only.

---

## Default rule: do not hand over a screen you have not opened

Screen code that compiles says nothing about what the user sees. By default every page you create
or change is opened in a real browser or device and checked in every state from step 5 (`AI-05`).
If your tools cannot open it, report the evidence level as `BUILT` per `proof`, not `USED`.

---

## Process — eight steps

### 1. Survey what exists before building

Find three things in the repo before writing the first line:

- **Existing pieces**: the shared component folder, UI libraries already installed.
- **Tokens**: theme file, CSS variables, values for colour, spacing, font size, elevation.
- **The most similar page**: read its code and open the real page, to learn how this system lays
  out page headers, tables and buttons.

Make a list: which pieces can be used as they are, which need extending, which genuinely do not
exist.

**If an existing piece almost does the job, extend it.** Do not copy it into a new, slightly
different piece. A new piece duplicating an old one is `SSOT-01` in miniature, and the two drift
apart from the first edit.

### 2. Draw the page tree before writing

Plain text is enough: what the page is made of and which layer each box sits in.

```
tokens          colour / spacing / font size / shadow / elevation    ← one value, one place (FE-09, FE-11)
primitives      Button / Input / Select / Badge / Modal              ← know no business, fetch no data
composites      FormField / SearchBar / DataTable / PageHeader       ← built from primitives, still fetch nothing
page sections   requisition list / goods receipt form                ← know the business, connect to the data layer
page            route + layout + page sections                       ← thinnest; only composes
```

One direction, as in `architecture`: a lower layer does not import a higher one. A primitive that
knows the word "requisition" is in the wrong layer.

An example of the tree you should have before writing code:

```
Requisition list page
├─ PageHeader (exists)            page title + "New requisition" button
├─ Requisition filters (new / page section)
│   ├─ SearchBar (exists)
│   └─ DateRangeField (new / composite)   ← genuinely missing, checked in step 1
└─ Requisition table (new / page section)
    └─ DataTable (exists / extend: add empty state)
```

### 3. Decide when to split out a piece

Split a piece out when:

- It **really has a second user**, not an expected one (`CODE-15`).
- One file does more than one thing: fetching, shaping and rendering data together.
- You cannot describe the piece in one sentence without "and".
- Part of the page has its own state (open/closed, loading) that other parts need not know about.

Do not split yet when it is used once, is short, and splitting would mean passing down more than
half the state the page holds.

### 4. Write each piece's contract

| Topic | Rule | ID |
|---|---|---|
| Props | Fully typed; API data gets its type from the same schema as the API | `FE-10` |
| Data direction | Data goes down through props, events up through callbacks; a child never edits its parent's state directly | |
| State owner | Each piece of data has one owner; others receive it and keep no copy in their own state | `FE-03` |
| Derived values | Computed from state at render, not stored separately and synced with an effect | `FE-04` |
| Data fetching | In one data layer; primitives and composites do not fetch | `FE-02` |
| Flexibility | Accept children or slots before adding a third boolean prop | `CODE-03` |
| Business rules | Whether a button is enabled asks the same definition the write side uses; never re-implement the condition in the screen | `FE-01` `ARCH-21` |
| Visual values | Colour, spacing and size come from tokens only; no colour codes or pixel numbers in a piece | `FE-09` |

### 5. Implement every state

A page that only has the "data present, all normal" state is not finished. Walk this table for
every part that fetches or sends data.

| State | What the user must see |
|---|---|
| Loading | A skeleton close to the real shape; the page does not jump when data arrives |
| Empty | Why it is empty (no data yet, or filters match nothing) and what to do next |
| Error | What happened in the user's language, and a retry; the rest of the page still works (`FE-05`, `FE-15`) |
| Partial | What arrived shows normally; what did not is clearly marked |
| No permission | That access is denied and whom to contact; not a blank page or a button that silently does nothing |
| Submitting | The button is disabled and says it is working; pressing again does not create a second record |
| Success | Confirms what happened and leads to the next step |
| Submit failed | Entered values are all still there; errors point at the wrong field; an optimistic update rolls back (`FE-06`) |
| Extreme data | A hundred-character name, a ten-digit number, ten thousand rows (`FE-08`), and text in scripts without spaces between words (Thai, Japanese, Chinese) that still has to wrap |

### 6. On-screen forms

```
□ Every field has a label that stays visible; a placeholder is not a label
□ Required fields are marked before submit, not discovered on rejection
□ Field types match the data (number, date, email) so keyboards and autofill work
□ Errors sit next to the field, say how to fix it, and focus moves to the first wrong field
□ After a failed submit, entered values remain
□ Tab order matches reading order; Enter submits
□ One primary button per form; destructive buttons sit away from it and ask for confirmation
□ Validate on the client for speed, and again on the server with the same schema          FE-07
□ Submitting twice creates one record                                                    core rule 5
```

### 7. Screen size and accessibility

- Check at least three widths: phone (about 375), tablet (about 768) and a working desktop. No
  unintended horizontal scrollbar.
- The work can be completed with the keyboard alone, with focus always visible. A warehouse user
  holding a scanner has no mouse (`FE-12`).
- Use semantic elements: buttons are `button`, links are `a`, tables are `table`.
- Text contrast meets WCAG 2.2 level AA (4.5:1 for normal text), and colour is never the only
  signal of a state.
- Targets are at least 24 × 24 CSS pixels, per the same standard.
- Scripts with stacked marks (Thai, Vietnamese, Devanagari and others): enough line height for
  marks above and below (start at 1.5), a font that covers the script, and no breaks in the middle
  of a word.

### 8. Open it for real

Run the system, open the page, and go through this list. Keep screenshots as evidence.

```
□ Every state in step 5 was triggered and looked at (not just the normal one)
□ The three widths from step 7
□ No new errors or warnings in the console
□ The page's main task completed with the keyboard alone
□ Side by side with a neighbouring page: spacing, heading size, button position, wording match
□ Extreme data: longest name, largest number, empty list, long list
```

Actually look at the screenshots: text overflowing its box, overlapping elements, misalignment,
anything cut off. A screenshot taken and never opened is worth the same as none.

---

## Deliverables

1. **The page tree**, labelled reuse, extend or new for each piece (a new piece says why the
   existing one would not do).
2. **States implemented** per the step 5 table, and states deliberately left out with the reason.
3. **Evidence of opening it**: screenshots or a list of what was checked per step 8, and the
   evidence level per `proof`.
4. **Tokens or shared pieces added**, so the next person knows they exist.

---

## Related

| Topic | Go to |
|---|---|
| A button or screen must decide by a business rule | `business-rules` §3 / `ARCH-21` |
| Which API shape this page should call | `architecture` step 4 / category `API` |
| Long lists, payload size, assets | `performance` |
| Printed documents, PDF forms | `document-craft` |
| Names of pieces and words on screen | `conventions` (glossary) |
| Checking before handing over | `proof` |
| All UI anti-patterns | category `FE` in `nohell/HELL-CATALOG.md` |
