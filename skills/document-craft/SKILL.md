---
name: document-craft
description: >
  Make documents people read, fill in, print or sign look cared for: PDF forms, invoices,
  certificates, reports, exports. Start from users and real documents, lay out pages, handle
  non-Latin scripts, design fields and tables, add document control, render and inspect every page
  with edge cases. Load when making or changing a form, document template, print report or formal
  document.
license: MIT
---

# document-craft — documents the recipient can sign straight away

See principal-engineer § Overrides.

People judge a document with their eyes before they read it. Numbers that are right to the last digit
but misaligned, or an address cut off mid-word, make the reader doubt every number on the page. And
the documents a system produces are often the only part of your work people outside the organisation
ever see.

Agents build documents by writing code that produces a PDF, then stop once the code runs, without
ever opening the file. That is how misplaced diacritics, text overflowing its box, tables split
mid-row and a grand total stranded alone on a new page reach users.

The `FILE` category in the catalog covers where numbers come from and how exports work. This file
covers what the eye sees.

---

## Core rule: do not ship a document you have not rendered and looked at, page by page

"File generated" and "document correct" are different things. Every template you create or change goes
through step 9: render with several data sets, convert to images, and look at each page (`AI-05`).
If your tools cannot show you the result, say so and send sample files for a person to check. Do not
write that it was checked.

## Second core rule: do not guess wording or items that law or an authority prescribes

Tax invoices, certificates, contracts and government forms have items and wording set from outside.
Without a reference copy or someone to confirm, ask per the Ask Gate in `principal-engineer`
(`AI-06`).

---

## The ten steps

### 1. Know the users and how they use it

| Question | How it changes the design |
|---|---|
| Who fills it in, by hand or by typing? | Field size, ruled lines, field types |
| Who reads it, looking for what? | What they look for sits in the same place on every copy and is seen first |
| Printed? Black and white or colour? What paper? | Margins, line weight; never use colour as the only signal |
| Signatures or stamps? How many? | Space and order of signature blocks |
| How long is it kept, and who is it passed to? | File format (see the table at the end) |
| Does an outside authority mandate a layout? | If so, follow it at every point |

### 2. Find the real documents in use

Ask for an existing example first, whether paper, a spreadsheet or output from an old system. It is
the most precise spec you will get. Keep the field order, wording and position of key items as they
are, unless told to change them. Someone who has filled in the same form for five years finds fields
by muscle memory; moving a field without reason makes them fill it in wrong.

With no existing document, ask for an example of the same kind of document from that organisation, to
learn the letterhead, fonts and wording already in use.

### 3. Lay out the page

The defaults below apply when the organisation has no standard of its own. **If it has one, the
organisation's standard wins.**

- A4 portrait, 210 × 297 mm (ISO 216), or the local standard size (e.g. US Letter). Landscape only for
  tables that are genuinely wide.
- Margins of at least 15 mm on every side; 20-25 mm on the side that gets punched for a binder.
- Put everything on one grid. Left edges of all blocks line up; use no more than three spacing values
  between blocks.
- Fixed top-to-bottom order: header (logo, document title, number, date) → parties → line items →
  totals → notes and terms → signatures → footer.
- What people look for most (document number, total, due date) sits where the eye lands first and is
  one level more prominent than everything else.

### 4. Type, numbers and dates

**Fonts**
- One font family for the whole document, no more than three sizes. Use weight to build hierarchy.
- The font must cover every script the document uses and be **embedded in the file**. Opened on a
  machine without that font, it must look the same.
- Comfortable printed body size: 10-11 pt for most fonts. Some fonts for non-Latin scripts have a small
  x-height and need more; for example, the Thai font TH Sarabun is set at 14-16 pt (Thai government
  letters use 16).

**Non-Latin scripts (e.g. Thai, Arabic, CJK)** — many PDF libraries get these wrong, so check by eye
every time.
- Combining marks (vowels above and below, tone marks, diacritics) sit in the right place, neither
  floating nor overlapping. Test with words that stack several marks. Joined scripts such as Arabic
  render connected letterforms and right-to-left runs in the right order.
- Line breaks fall at word boundaries, never mid-word, even in scripts written without spaces between
  words (Thai, CJK), which need a dictionary-based or script-aware line breaker. Follow the script's
  rules for characters that may not start a line (e.g. Thai repetition and abbreviation marks, CJK
  closing punctuation).
- Line height leaves room for stacked marks without touching the line above.

**Numbers**
- Right-aligned, digits lined up down the column, thousands separators, money always with two
  decimal places (or the currency's minor unit).
- State units and currency once, in the column header.
- Show blank and zero differently ("-" vs "0.00"). Use one format for negatives throughout.
- Amounts in words (e.g. "One thousand two hundred dollars only") come from a tested function, never
  typed by hand.

**Dates**
- Documents for people use the readers' customary full form (e.g. "8 December 2026"). Use one calendar
  system per document; do not mix eras (e.g. Thailand's Buddhist Era with the Gregorian calendar).
- File names and machine-read data use ISO 8601 `2026-12-08`.
- The date on a document is the document's date, not the print date. If both are needed, label which
  is which (category `TIME`).

### 5. Fields to fill in

```
□ labels sit in the same position for every field (above or left), never mixed
□ handwritten fields are about 8 mm tall or more, and long enough for the longest possible value
□ the expected format is shown at the field: DD/MM/YYYY · unit · number of digits
□ required fields are marked, and the mark is explained
□ checkboxes: □ big enough to tick with a pen, options complete, "Other, specify ____" when the list is open
□ grouped by who fills them in: requester · approver · "For office use"
□ signature blocks: line + (printed name) + title + date, in the real approval order
□ fillable PDFs: meaningful field names, Tab order matches reading order, numeric fields accept digits only
```

### 6. Tables

- Repeat the table header on every page.
- Never split a row across pages.
- The totals row never sits alone on a new page; at least one data row goes with it.
- Signature blocks never land on a page with no other content.
- Text left-aligned, numbers right-aligned, centred only for short codes.
- Wrap long text inside the cell; **never truncate it**. A truncated name or address on a formal
  document is wrong data.
- Set column widths from the longest real data, not from sample data.
- Multi-page documents number line items continuously and, where the organisation's convention uses
  them, show "carried forward / brought forward" totals.

### 7. Document control data

A document that has left the system must say on its own what form it is, which revision, which copy,
and whether all pages are present. This matches the documented-information requirements of ISO 9001
clause 7.5 (identification, format, review and approval, version control).

```
□ every page footer: form code + revision + effective date   e.g.  FM-WH-012 Rev.03 · effective 2026-12-01
□ every page: page X of Y
□ the document number on every page, not only the first
□ mark original/copy where it has legal or accounting meaning
□ file metadata set: Title · Author (organisation name) · language
□ file name built from type + number + date; never use user-typed text as the file name          FILE-07
□ templates live in git; changing a template bumps its revision
```

### 8. Where every number comes from

- Numbers on the document come from the same source the screens and the system use to make decisions
  (`FILE-01`).
- Totals are computed once at the source and passed in for display; the template does not add them up
  (category `AGG`).
- Rounding rules belong to `business-rules` §5; do not round in the template.
- Templates reference data by name, not by column position (`FILE-04`).
- Documents issued for a past date use the names, addresses and rates in effect on the document's date
  (`TIME-15`).

### 9. Render and look, with edge-case data

Generate real files from each data set below, convert each page to an image, and look at every page.
Documents break at the edges of the data, so one "normal" set proves nothing.

| Data set | What to look at |
|---|---|
| Normal | Overall look, alignment, spacing |
| No line items at all | The empty table looks intentional, not broken |
| A single line item | The empty space below does not leave signature blocks floating |
| Exactly one full page, and one row over | Page breaks, totals, signature blocks |
| Two hundred line items | Repeated headers, page numbers, generation speed (`FILE-10`) |
| The longest names and addresses in the real database | Overflow, overlapping neighbours, truncation |
| Amounts in the tens of millions · zero · negative | Column width, number format, amount in words |
| Non-Latin text with stacked marks, mixed with Latin and unusual characters | Misplaced marks, boxes in place of characters, line breaking |
| All optional data missing (no logo, no notes, no tax ID) | Gaps, labels with no value after them |

Check on every image:

```
□ nothing cut off, overflowing or overlapping     □ no □ boxes or ? in place of characters
□ left edges and number columns line up           □ pages break at sensible points
□ page numbers and footers correct on every page  □ no extra blank pages
□ no placeholder text or test values left         □ every part readable when printed black and white
```

### 10. Proofread like a proofreader

- Read every fixed word on the template: spelling, punctuation, titles, organisation name, tax ID.
- The same term is used the same way throughout and matches `docs/glossary.md` (`conventions`).
- Add up the totals by hand for one copy and compare with what the document shows.
- Lay it beside the existing document from step 2. Every item the old one has, the new one has, or
  there is an explanation why not.
- Look at 100% actual size, because at reduced size everything looks tidy.

---

## Choosing a file format

| Need | Use | Notes |
|---|---|---|
| Formal document that must not change | PDF with embedded fonts | |
| Archived for years | PDF/A (ISO 19005) | All fonts embedded, nothing outside the file |
| Opens in screen readers | Tagged PDF per PDF/UA (ISO 14289) | Reading order and alt text must be right |
| Recipient needs to edit it | docx / xlsx | Say in the document that it is not the official copy |
| Data to open in a spreadsheet | xlsx, or UTF-8 CSV with BOM | `FILE-09` |
| Another system consumes it | A real interface, not a file | `FILE-02` |

Multi-page or multi-copy documents are generated as background jobs, not in a request the user is
waiting on (`FILE-10`), and have a count ceiling (`FILE-03`).

---

## Deliverables

1. **Rendered sample files** from the step 9 data sets: at least normal, multi-page and longest-data.
2. **What was checked**, per the step 9 checklist, and what could not be checked, with the reason.
3. **A comparison with the existing document**: what was kept, what changed, and why.
4. **Open questions** about wording or items that law or the organisation prescribes.
5. **The form code and revision** used in the template.

---

## Related

| Topic | See |
|---|---|
| Where numbers on the document come from and how they are rounded | `business-rules` · categories `FILE` `AGG` `TIME` |
| Forms filled in on screen | `ui-composition` step 6 |
| Personal data on documents and what to mask | `SEC-14` · category `PDPA` |
| Checking before handing over | `proof` |
