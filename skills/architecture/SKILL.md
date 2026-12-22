---
name: architecture
description: >
  How to decide where a new piece of code belongs and what it may talk to: read the map of the
  existing structure, split by reason to change, place code along the dependency direction, write
  the contract at each seam before the inside, keep every module of one kind in one shape built
  from one scaffold, and let a machine guard the boundaries instead of memory. Load it when adding
  a module, service, folder or layer, moving code across layers, laying out a project, bringing an
  inconsistent repo back to one module shape, or when unsure which file some code belongs in.
license: MIT
---

# architecture — decide where it goes before you write what it does

The steps here are defaults; an explicit instruction from the user overrides them
(see principal-engineer § Overrides).

An agent puts code where it is standing: the file it has open. Ten sessions later that file knows
everything about the system (`ARCH-01`), business rules have moved into the screen (`ARCH-07`), and
the same function exists in three places because each round could not find the earlier one
(`AI-03`).

Where code lives is a decision that costs more to change later than the code itself. This skill
decides placement first.

`kickoff` is for starting from nothing and choosing the overall shape. This skill is for every time
after that, when something has to be added to a structure that already exists.

---

## Default rule: follow the existing structure

One structure applied consistently across the repo beats a better structure mixed with the old one
(`ARCH-09`). If the existing structure should change, that is separate work with an ADR and a human
approval, not a side effect of a feature. Until then, follow the existing pattern and record the
proposal in the ledger.

---

## Process — seven steps

### 1. Read the map of what exists

Before creating the first file, answer these four questions from the real repo:

1. What do the top-level folders split by (feature, technical layer, or a mix)?
2. Pick the one existing feature most like this work. Trace it from the entry point (route,
   handler, screen) to the database. Which files does it pass through?
3. Which layer may call which, and which layer is never called across?
4. Is there an `AGENTS.md`, `docs/adr/` or lint rule that already declares the boundaries?

Write the result as five lines in the Impact Map. If you cannot answer the four questions, run
`archaeology` first.

### 2. Split by reason to change

Ask of the thing you are about to build: **who will ask to change this, and about what?**

- Two answers mean two pieces. Accounting asking to change a tax formula and the warehouse asking
  to change a picking order should not have to edit the same file.
- Split by what the business does (receive goods, issue goods, invoice) before splitting by file
  type (controllers, services, utils).
- If you cannot name the piece without "and" or "common", the split is wrong (`CODE-09`).

### 3. Place along the dependency direction

Each kind of code has its place, and may know only what sits deeper.

| Code | Layer | Must not know |
|---|---|---|
| Business rules, formulas, deciding whether something is allowed | Domain | HTTP / UI / ORM / table names / the machine's current time |
| The steps of one use case, the transaction boundary | Application | Request/response shape / SQL details |
| Database, external APIs, files, queues, clock | Infrastructure, behind an adapter | Business rules |
| Taking input, converting shape, rendering | Edge (controller, screen, CLI, job) | Business rules / SQL |

One direction: edge → application → domain, with infrastructure plugged in at the edge (`ARCH-02`,
`ARCH-10`).

Check: **if you deleted the UI and the database, could this rule still run in a test?** If not, it
is in the wrong layer.

Shops whose logic lives in stored procedures apply the same principle: the SP that holds a rule has
one owner; others call it and do not copy its conditions (`ARCH-08`, `SQL-01`).

### 4. Write the contract at the seam before the inside

At every point where one piece calls another, write these five things before you start:

```
Accepts            input types and conditions / validated at this seam      (core rule 3)
Returns            result type / what "not found" returns
Rejects how        business rejections, separate from system errors         (business-rules §6)
Safe to repeat?    effect of calling twice with the same input              (core rule 5)
Who owns the data  which piece may write this table, how others read it     (ARCH-04)
```

A contract written first lets each side be tested alone, and shows early whether the seam needs
too much back-and-forth (`ARCH-05`).

### 5. Check the traps before writing

| If the answer is "yes" | It means | ID |
|---|---|---|
| The next feature will need another edit to the same central file | That file is becoming a God module | `ARCH-01` |
| Two pieces need to import each other | The boundary is wrong; a third piece is hiding | `ARCH-06` |
| You are about to create an interface with one implementation | Too early; wait for the second user | `CODE-15` |
| You are about to split out a service that always deploys with the original | Distributed-system cost with no benefit | `ARCH-03` `ARCH-11` |
| You are about to write another piece's table directly | Bypasses the data owner | `ARCH-04` |
| The easiest path is adding a flag to a big existing thing | Merging things that mean different things | `SSOT-03` |
| You are about to call a vendor SDK from several files | Switching vendor means editing every file | `ARCH-17` |
| A side effect will happen in a trigger or hook invisible from the calling code | The next person will not know it exists | `ARCH-14` |

### 6. Let a machine guard the boundaries

A dependency rule that lives only in an ADR will be broken by the next agent session that did not
read the ADR. Any boundary meant to last needs a check in CI (`LEG-15`, `TEAM-15`).

| Stack | Tools that check import direction |
|---|---|
| TS/JS | `dependency-cruiser` / ESLint `no-restricted-imports` |
| .NET | `NetArchTest` / separate projects controlled by project references |
| Java/Kotlin | `ArchUnit` |
| Python | `import-linter` |

Set at least three rules: inner layers do not import outer ones / no cycles / maximum file size.
Run them as a ratchet: never worse than today.

### 7. Record what is hard to reverse

Whether a placement decision earns an ADR is decided by `domain-modeling`'s three-part test, and
the ADR is written in its `ADR-FORMAT.md`, in `docs/adr/` (`LEG-08`). Two points are this skill's
own: decisions *not* to split or *not* to merge count too, so that six months later nobody redoes
one for a reason that was already rejected (`SSOT-14`); and an ADR only records why a boundary
exists, while step 6 is what keeps it.

---

## One shape for the whole project

Steps 1–7 decide where one piece goes. This section keeps every piece of the same kind looking the
same, so a person or agent who has read one module can work in any other without reading a map
first. `repo-blueprint` points here for this process.

### What "one shape" means

For each **kind** of module the project has (a backend feature module, a UI page, a worker job, a
CLI command, a stored-procedure family), fix four things:

| Axis | Fixed as | Example |
|---|---|---|
| Layout | The same files and folders, in the same places | `<name>.routes.ts`, `<name>.service.ts`, `<name>.repository.ts`, `__tests__/` |
| Names | One naming pattern for files, exports and public entry points | `createInvoice`, never `addInvoice` in one module and `invoiceCreate` in the next |
| Layers | The same layers in the same direction (step 3), no module skipping one | routes → service → repository; no route reaching SQL |
| Seams | The same contract form at the module's public edge (step 4) | one error shape, one pagination shape, one way to read the caller's identity |

A module kind with two shapes is two conventions, and every new module copies whichever the agent
happened to open (`ARCH-09`, `SSOT-01`). Differences that are real (a module with no database, a
read-only module) are declared as a named variant of the kind, not improvised.

### The process

1. **Name the kinds.** List the module kinds the project has. Usually two to five. If you cannot
   say which kind a folder is, that folder is the first divergence.
2. **Write the shape down once.** One short file per kind (for example `docs/context/module-shape.md`)
   with the layout tree, the naming pattern, the allowed layer calls and the named variants.
   `ARCHITECTURE.md` links to it; nothing else restates it. Why this shape won goes in an ADR when it
   passes step 7; the shape itself lives only in this file.
3. **Build one scaffold.** A generator (`npm run module:new <name>`, `plop`, `hygen`, `dotnet new`,
   `cookiecutter`, a small script in `scripts/`) that emits a new module in that shape, with a
   passing placeholder test. New modules come from the scaffold by default, not from copying a
   neighbour, because a copied neighbour carries its drift with it.
4. **Add a machine check.** A test or script in CI that walks every module of each kind and fails
   when one diverges: a required file missing, a file name off-pattern, a forbidden import between
   layers (reuse the step 6 tooling), a public entry point that does not follow the naming rule.
   Run the scaffold's output through the same check in CI, so the generator and the rule cannot
   drift apart.
5. **Record the exceptions.** A module that must differ is listed by name, with its reason, in the
   check's allowlist. The list may shrink, never grow without review.

### Migrating a repo that already has several shapes

Do this as its own work, never mixed into a feature (`LEG-06`), and keep the system working after
every step.

1. **Inventory.** For each kind, list every module and which shape it follows. Count the shapes.
2. **Pick the target.** Usually the shape most modules already have, or the one that best follows
   step 3. Record the choice in an ADR whose Considered Options name the rejected shapes (step 7).
3. **Write the check in report mode.** It prints every divergent module and fails nothing yet.
   Commit its output as the baseline list.
4. **Turn it into a ratchet.** CI fails on any *new* divergence and on any module that leaves the
   baseline and comes back. The baseline may shrink, never grow.
5. **Point new work at the scaffold.** From this commit on, every new module is generated.
6. **Convert one module per change.** Move files, rename, fix layer calls, with behaviour unchanged
   and the existing tests green before and after. Shrink the baseline in the same commit. Start
   with the modules that change most often; they pay back first.
7. **Close.** When the baseline is empty, the check becomes a hard guard at zero, and any variant
   left is a named, documented exception.

Stop at any step if the cost outweighs the benefit; a ratchet at step 4 already prevents the
problem from growing. A repo taken over from someone else goes through `takeover` first.

---

## Scale the design to the task

| Task | Steps |
|---|---|
| Adding a function to an existing file, following its neighbours | 1 / 3 |
| Adding a file or use case inside the existing structure | 1 / 2 / 3 / 4 |
| Adding a module, service or layer / moving code across layers | All seven, plus the one-shape check |

Over-designing is as much a mistake as not designing. One-off code does not need four layers
(`AI-04`). Cut with `ponytail` first.

---

## Check with the maintainability sub-characteristics

ISO/IEC 25010 splits maintainability into five sub-characteristics. Use them as the closing
questions of a design.

| Sub-characteristic | Question |
|---|---|
| Modularity | If this piece changes, how many other pieces must change with it? |
| Reusability | Can it be used from another entry point (job, API, screen) without dragging unrelated code along? |
| Analysability | Can someone who has never seen it find the place to change from folder and file names alone? |
| Modifiability | When one business rule changes, how many places change? (The right answer is one.) |
| Testability | Can the rule be tested without starting the database and the UI? (`ARCH-16`) |

---

## Deliverables

1. **A five-line map** of the existing structure (step 1) in the Impact Map.
2. **The location of each new piece**, with its layer and the neighbouring file used as the model
   (or the scaffold that generated it).
3. **The contract of each new seam**, five lines per seam (step 4).
4. **The CI checks** added, or already covering the new boundary and the module shape.
5. **An ADR** when a decision passes `domain-modeling`'s ADR test (step 7).

---

## Related

| Topic | Go to |
|---|---|
| No structure yet, starting from nothing | `kickoff` phases 2-3 |
| The shape of the whole system; whether to add a layer or service | `system-design` |
| The cost of operations a user waits on | `performance` |
| The structure of new tables | `data-modeling` |
| Folder layout, AGENTS.md and docs around the code | `repo-blueprint` |
| An inherited repo whose structure is a mess | `takeover` |
| Not knowing how the existing parts connect | `archaeology` |
| Splitting a screen into components | `ui-composition` |
| Names of pieces and files; a glossary term's name in code | `conventions` |
| What a business term means (`GLOSSARY.md`); whether to write an ADR, and its format | `domain-modeling` |
| Who owns this rule | `business-rules` |
| All structural anti-patterns | categories `ARCH` `CODE` `API` in `nohell/HELL-CATALOG.md` |
