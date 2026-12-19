---
name: data-modeling
description: >
  How to design a new data structure from business vocabulary to tables ready for use: find the
  entities and the owner of each fact, choose keys, lay out relationships, let the database enforce
  rules with constraints, pick types for money, time and status, keep history and time-effective
  data, place indexes from the questions the system really asks, and test against real data before
  use. Load it when creating a table or group of tables, adding an entity, designing a feature's
  schema, or reviewing a schema someone else proposed. For changing tables that already hold real
  data, use data-migration.
license: MIT
---

# data-modeling — the data structure outlives every line of code that reads it

See principal-engineer § Overrides.

Wrong code can be fixed in an afternoon. A wrongly designed table with real data in it is fixed by
a six-step data migration. Most systems change framework several times on the same schema, so time
spent on the schema early pays back more than time spent anywhere else.

Agents tend to design tables from the screen they were asked to build, and get tables that fit that
screen but not the business. This skill starts from the business and ends with a trial against real
data.

---

## Two default rules

1. **If the database can enforce a rule, let the database enforce it.** A check in the application
   alone is bypassed by data-fix scripts, import jobs and the second code path written later
   (`DATA-25`, `DATA-10`).
2. **One fact has one home.** Everything else refers to it by key. Every copy has something keeping
   it in sync, and someone knows it is a copy (`DATA-12`, `DATA-13`).

---

## Process — nine steps

### 1. Start from the business vocabulary and events

- Open `GLOSSARY.md` first; `domain-modeling` owns it. Entities are its terms. A noun the business
  uses that is not there yet is resolved through `domain-modeling` before it becomes a table, and
  its table name goes in `conventions`' naming map (`NAMING.md`).
- Walk through the real events in order: who does what, to what, when, and what changes. The
  documents and forms in actual use are the best source.
- Separate three kinds from the start, because their rules differ:

| Kind | What it is | Rule |
|---|---|---|
| Master data | Things that last: products, customers, warehouses | One of each; editable; an edit must not change old documents |
| Transactions | Things that happened: receipts, issues, payments | Content not edited once it happened; cancelled by a new transaction |
| Reference values | Selectable value lists: statuses, types, units | A table owns the values (`DATA-23`) |

- One word that two departments use with different meanings is two entities: two glossary terms
  (`domain-modeling`), so two table names (`conventions`).

### 2. Name the owner of each fact

Every piece of data answers: where is it created, who may edit it, and which system is the source?

- For data from another system (ERP, accounting, HR), our table is a copy: store the source key and
  the sync time, and do not let users edit it on our side.
- Do not store values derivable from other data. If you must for speed, state who recomputes it and
  when (`DATA-13`).
- Data several systems need to write has one owner; the rest go through a contract (`ARCH-04`).

### 3. Choose keys

| Key | Used for | Rule |
|---|---|---|
| Primary key | Referring to the row from other tables | Every table has one; no business meaning; never changes over the row's life (`DATA-01`) |
| Business key | What people call it: document number, product code | Always has a unique constraint (`DATA-25`) |

- Do not use a human-visible document number as the primary key; someone will ask to change the
  number format.
- Choose the primary key type by where rows come from: a database sequence when one database issues
  them; an ID generated outside the database when rows come from many machines or offline. With
  random IDs, check the effect on on-disk ordering in your database (`DATA-20`), and pick a size that
  will not overflow within the system's life (`DATA-21`).
- A key that prevents duplicate submission (the same request sent twice) is a separate key with its
  own unique constraint.

### 4. Lay out relationships and normalisation

- Start at third normal form: each fact in one place. Denormalise only where numbers show you must.
- Header and lines are two tables. A many-to-many relationship has a junction table with a business
  name.
- Every relationship has a real foreign key in the database (`DATA-10`), and you can say what happens
  to children when the parent is deleted.
- **Values that must stay fixed in time are copied onto the transaction on purpose**: price on the
  day of sale, tax rate on the document date, name and address on the invoice. This records the
  facts of that day and is not duplication (`TIME-15`).
- By default, do not solve "we don't know what fields there will be yet" with a name-value table,
  spare columns or a JSON blob holding business rules (`DATA-06`, `DATA-07`, `DATA-08`). Add a field
  when it exists.

### 5. Choose types and constraints

| Data | Choose | Because |
|---|---|---|
| Money | Fixed-point decimal, with a currency column when there is more than one currency | Floating-point sums drift (`DATA-04`) |
| Quantity | Fixed-point decimal, with a unit | Twelve pieces and twelve boxes are different values |
| When an event happened | A time type with time zone, or UTC across the whole system | Strings sort and compare wrongly (`DATA-05`) |
| Business date | A plain date type | A document date has no time zone; conversion shifts the day |
| Status | A readable code with a reference table, one column per dimension | Magic numbers and several dimensions in one column (`DATA-14`) |
| Text | Length based on real data, and a type that stores every script your users write | Everything the same length tells you nothing (`DATA-03`) |
| Yes/no | A non-null boolean, or the time it happened if you need to know when | A null boolean is a third state nobody defined |

- A column is nullable when "not known yet" has a real business meaning. Otherwise it is not null
  (`DATA-02`).
- Rules that are always true become check constraints: quantity not negative, end date not before
  start date, total equals the sum.
- Rules a constraint cannot enforce (cross-table, status-dependent) get exactly one write path that
  enforces them, plus a check query run on a schedule.
- Rounding and currency detail is in `business-rules`.

### 6. Design history from day one

Ask these four questions of every table. History added later only starts on the day it is added.

| Question | If you need to know |
|---|---|
| Who created and last edited it, when? | Created-by, created-at, updated-by, updated-at columns that every write path actually writes (`DATA-15`, `DATA-16`) |
| What was the previous value? | A history table, or your database's versioning feature |
| Over what period does this value apply (price, rate, entitlement)? | Effective-from and effective-to, and a no-overlap rule per `business-rules` |
| After deletion, must it still show on old documents? | A retired status instead of deletion. With soft delete, every query must filter, and unique constraints count only active rows (`DATA-11`) |

- The time an event really happened and the time the row was written or synced are separate
  columns (`DATA-26`).
- Financial and stock transactions are recorded as append-only movements. Balances are computed from
  movements, or are a copy with a reconciliation check.
- Personal data: name the columns, the retention period and how to delete or anonymise, at design
  time (the catalog entries whose `Applies to` is `PII`; e.g. Thailand's PDPA, the EU's GDPR).

### 7. Place indexes from the questions the system really asks

- Write down the main question of each screen, report and scheduled job first: filtered by what,
  sorted by what, how many rows.
- Starting indexes: primary key / business key (unique) / foreign keys used in regular joins
  (`DATA-19`) / columns the main questions filter and sort by.
- Add other indexes when a query plan on realistically sized data is the evidence. Every index slows
  writes (`DATA-18`). The cost budget per operation is set in `performance`.
- Estimate size in three years: rows per day, and which tables grow without end. Those tables need a
  plan for archiving old data now, though it need not be built yet (`DATA-24`).

### 8. Naming

Follow `conventions`: your database's naming pattern, and its naming map from glossary terms to
table names. Three mistakes are common at design time:

- A column name states its unit and role: document date, delivery date and recorded date are three
  columns with three names. Never a column called just "date".
- Two foreign keys pointing to the same table are named by role: source warehouse and destination
  warehouse.
- The same column in every table uses exactly the same name and type.

### 9. Test with real data before calling it done

```
□ Enter three to five real documents by hand, including the oddest one; every field fits without bending
□ Write the query for every main question; each answers without parsing strings or guessing what null means
□ Walk the painful cases: cancel, back-dated edit, partial, duplicate submission, two people at once,
  master data edited after the document was issued
□ Reprint last month's documents; every number and word is the same                     TIME-15
□ Insert data that breaks the rules; the database rejects it by itself
□ The migration is re-runnable, and runs on an empty database up to the latest version  SHIP-05
```

A new schema is hard to reverse. Schema decisions with real alternatives (key type, how history is
kept, intentional duplication) usually pass `domain-modeling`'s ADR test; record them in its
`ADR-FORMAT.md`. Have someone read the migration before it runs outside a dev machine (`AI-18`).

---

## Scale to the task

| Task | How much |
|---|---|
| Adding a column to an existing table | Steps 5, 6 and 8, then `data-migration` if the table holds real data |
| One or two new tables in an existing domain | Steps 2-9 |
| A new domain or system | All nine steps, plus a one-page relationship diagram in `docs/context/` |

Do not design tables for features nobody has asked for. A table with no write path and no read path
is a leftover.

---

## Deliverables

```
Entities:          <list + kind: master | transaction | reference>
Owner of truth:    <which data comes from another system + its source key>
Keys:              <primary key type and why> / business keys with unique: <list>
Intentional copies: <which columns, because they must stay fixed in time>   or   none
History:           <which tables, kept how>
DB-enforced rules: <constraints> / rules the DB cannot enforce: <list + who enforces them>
Real-data trial:   <how many documents / cases walked / what changed after the trial>
```

And files: migration / relationship diagram / new terms in `GLOSSARY.md` (`domain-modeling`) and
their table names in `NAMING.md` (`conventions`) / ADR.

---

## Related

| Topic | Go to |
|---|---|
| Business terms (`GLOSSARY.md`); whether to write an ADR, and its format | `domain-modeling` |
| Naming patterns for tables, columns and indexes; the naming map from terms to tables | `conventions` |
| Changing the schema of a table with real data | `data-migration` |
| Money, rounding, effective dates, status and workflow | `business-rules` |
| Which database, how many, who can access it | `system-design` |
| Complexity budget and access paths per operation | `performance` |
| Individual anti-patterns | categories DATA, SQL and TIME in `HELL-CATALOG.md` |
