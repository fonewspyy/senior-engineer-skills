# Contributing

This repo is documentation that agents read as instructions, not articles. Every line is judged by
one question: **can an agent read it and act on it at once, without interpreting?**

The content is written in **English**, one copy only. The single exception is `README.th.md`, a Thai
translation of `README.md` for Thai readers. A PR that adds a translated copy of a skill or the
catalog will not be accepted: two copies become two sources of truth that drift apart (`SSOT-01`).
The rules for writing content are in `docs/design/v2-principles.md`.

## Before opening a PR

```sh
sh scripts/check-no-local-paths.sh      # no machine paths, user names or credentials (the repo is public)
sh scripts/validate-catalog.sh          # the catalog's shape
python scripts/validate-skills.py       # every SKILL.md still installs through every channel
python scripts/build-site.py            # the website builds (also needs: pip install markdown-it-py)
python scripts/build-summary.py --check # declared numbers match the real data
sh scripts/test-nohell-check.sh         # tests for the rule runner
sh scripts/test-build-summary.sh        # tests for the number writer
bash scripts/test-version-pins.sh       # tests for the version-pin checker
bash scripts/check-version-pins.sh      # install commands pin the version in CHANGELOG
python scripts/nohell-check.py --base HEAD   # eat our own dog food: run the rules on added lines
```

All of them must print `OK` (or end with `failed 0`). CI runs the same set. On Windows, run them
from Git Bash with `PYTHONUTF8=1`; the default console encoding crashes Python on non-ASCII output.

## Two tests every new entry passes first

### D1 — is this a new entry, or an instance of an existing one?

**Same fix = same entry.** If following the "Rule instead" of an existing entry would prevent this
bug, it is an *instance* of that entry. Extend the existing entry; **do not open a new one**.

The PR must include this table. No table = the PR is closed.

| Nearest ID | What its Rule instead says | Does the bug still happen if you follow it? | Why |
|---|---|---|---|
| `XXX-nn` | | yes / no | |
| `XXX-nn` | | | |
| `XXX-nn` | | | |

Show at least **three IDs**. If all three answer "no", no new entry is needed.

### D2 — the P level follows from the Symptom, not from how serious it feels

Ask in order and stop at the first yes.

```
1. Does it make already-recorded data wrong, lost or duplicated without the system noticing?  → P1
   Or leak data outside?                                                                     → P1
   Or move money wrongly?                                                                    → P1
2. Does it fail loudly — outage, error, hang, too slow to use —
   and can it be recovered without touching past data?                                      → P2
3. Everything else (hard to read, hard to change, hard to maintain)                         → P3
```

**"Very serious" is not a reason for P1.** A day-long outage is still P2 if, once recovered, the data
is as correct as before. What makes a P1 is *data that went wrong without anyone knowing*, because
that is what cannot be undone.

If one symptom fits several levels, take the smallest number (P1 beats P2 beats P3).

### Level review rule

**If a P1 is waived in more than 50% of the times it fires within 30 days, review its level.**
A rule people routinely skip has the wrong level, or is the wrong rule — not the wrong people.

## Adding an entry to HELL-CATALOG

One entry = one row, no cell left empty. The exact strings of the catalog (headings, table header,
`Applies to` values) are fixed in `docs/design/v2-principles.md` §5.

| Cell | Standard |
|---|---|
| `ID` | `<category>-<next number in that category>`; continue after the last one, never insert in the middle |
| `P` | `P1` data wrong / down / leaked · `P2` unmaintainable in the long run · `P3` makes life worse |
| `Hell` | the name of the hell: short, memorable, not a sentence |
| `Symptom` | what you **see when you meet the real thing**, not a theoretical definition |
| `Rule instead` | what to do instead, **enforceable**, not "be careful" |
| `Applies to` | the allowed values live in the `ok=` variable of `scripts/validate-catalog.sh` (check 11). They are not copied here, because a second copy would drift from the source (`SSOT-01`). A new value is added to the validator first. |

**Choose `everywhere` only if it holds for Go, Python, .NET, PHP and every kind of database.** If the
Symptom or Rule instead mentions the syntax, functions or tools of one stack, label it with that
stack. A mislabelled entry wastes the time of people on other stacks, which is why the column exists.

Declared numbers are **never edited by hand**. Run `python scripts/build-summary.py` and it rewrites
all of them (title line · category headings · summary table · figures in the prose of every register
document). The phrases it reads are listed in `docs/design/v2-principles.md` §6. CI runs `--check`,
which goes red if any of them is off.

**IDs are permanent.** Never renumber and never reuse them, because other skills cite them
(`principal-engineer` cites `SSOT-01`, `TIME-15`, `SQL-16`, and more). To retire an entry, keep the
row and write `(retired — see XXX-nn)` in `Hell`. Do not delete the row.

If the new entry is **machine-checkable** (grep, AST or a query can decide right from wrong), add it to
`skills/anti-pattern-check/hell-rules.yaml` too, with a real check command that runs. Otherwise it is a rule that
will never be enforced.

### Rules for regexes in `hell-rules.yaml`

Testing on a real enterprise repo showed that a low-precision rule does more damage than no rule,
because people stop reading the whole result set. A PR that adds or changes a regex attaches:

| Required | Why |
|---|---|
| At least 2 examples **that must match** | proves it works |
| At least 2 examples **that must not match** | a positive test alone can fool itself — it already happened with a rule that caught the word `any` in every English comment |
| `engine: pcre2` if it uses lookaround | plain `rg` and `grep -E` fail to parse it; if the runner swallows the error the gate goes silent = passes everything (validator check 9 enforces it) |
| `multiline: true` if the pattern matches across lines | same reason: a `\n` that must match makes plain `rg` fail to parse; it must run with `-U`. `[^\n]` alone needs no declaration, because it excludes a newline rather than matching it (validator check 13 enforces it) |
| `exclude:` if the glob is wide | a `**/*` that does not exclude `node_modules` once gave 8,069 hits where the real code had 0 |
| Bound to a **syntactic position**, not a bare word | `_final` in the name `#T_FINAL` is a pipeline stage name, not a version name — match only where an object is declared |

A rule may over-match on purpose, but it states so in `note:` and has an `allow_comment:` so people
can silence single hits.

### What will be declined

- An entry that duplicates one in another category — say which part the existing entry does not cover.
- A "Rule instead" that is vague advice (`use with care`); write something you can check was done or not.
- Personal style preferences that do not break a system or make it unmaintainable.

## Creating a new skill

One test: **it is a process, not a list of things not to do.**

`business-rules`, `archaeology`, `kickoff`, `conventions`, `data-migration`, `repo-blueprint`,
`architecture`, `ui-composition`, `document-craft`, `test-integrity`, `proof`, `delivery`,
`product-context`, `takeover`, `system-design`, `data-modeling`, `kubernetes` and `security` pass,
because they say *how to work*. "frontend" does not, because it would be a pure list of
prohibitions, which `HELL-CATALOG` already covers — adding it would create `SSOT-01` on the spot.

A skill that works in the same area as a catalog category (for example `ui-composition` with `FE`,
or `delivery` with `SHIP`) cites the prohibitions by ID and never copies their text.
`validate-catalog.sh` checks that every cited ID exists.

## Gaps we welcome

| What | Why it is a real gap |
|---|---|
| `INFRA` category | containers, reverse proxies, TLS, backup/DR — different from `TOOL`, which covers tool defaults |
| `NET` category | connection pools, keep-alive, proxy timeouts, backpressure — scattered across `ERR`/`PERF` today |
| More rules in `hell-rules.yaml` | `hell-rules.yaml` holds 68 machine-checkable rules today, and 16 of 31 categories have no machine-checkable rule yet |
| Scanners for other databases | `detect-sqlserver.sql` exists; there is nothing for PostgreSQL or MySQL yet |
| Extending `scripts/nohell-check.py` | The runner exists and supports `engine: pcre2` · `multiline: true` · `exclude:` · `allow_comment:` · `.nohellignore` · a diff-only mode that is a built-in `ratchet`. **Not done yet:** `kind: cmd`, 13 rules (calls outside tools; arbitrary execution must be thought through first) and `kind: sql`, 12 rules (needs a database connection). All 27 unchecked rules already appear in the report as not checked. |

## License

Sending a PR means you agree to publish it under MIT, like the rest of the repo.
