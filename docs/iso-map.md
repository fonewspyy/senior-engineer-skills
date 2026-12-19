# Standards map — which ISO clause matches what in this pack

This document answers one question: if someone asks "how do you meet this clause of the standard",
which skill or catalog category do you point to? It is for people and auditors. Agents do not need to load
it while working.

## Limits to know before citing this document

1. **Following this pack does not get you certified.** ISO 9001 and ISO/IEC 27001 certify an
   *organization*, through an audit by a certification body. This pack helps engineering work produce the
   evidence an audit asks for. Policy, internal audit and management review are out of scope.
2. **The text in the tables is a paraphrase, not the standard's wording.** The standards are copyrighted
   and must be bought. Before citing anything in a formal document, check it against the real text.
3. **Every row states its verification status.** ✔ means the clause number and title were checked
   against the official page or a published table of contents on 2026-12-08. ○ means written from the
   author's general knowledge and not yet checked against the text.

---

## 1. Product quality — ISO/IEC 25010:2023

The 2023 edition has nine quality characteristics (the 2011 edition had eight). `proof` uses all nine as
a checklist before closing a task.

| Characteristic | Process skill | Catalog categories | Checked |
|---|---|---|---|
| Functional suitability | `business-rules` · `test-integrity` | `TEST` · `AGG` · `TYPE` · `TIME` · `DATA` | ✔ |
| Performance efficiency | | `PERF` · `SQL` · `CACHE` · `MEAS` | ✔ |
| Compatibility | `architecture` (contracts at the seams) | `API` · `INT` · `REG` | ✔ |
| Interaction capability (formerly Usability) | `ui-composition` · `document-craft` | `FE` · `FILE` · `MOBILE` | ✔ |
| Reliability | `data-migration` | `TXN` · `ERR` · `JOB` · `OBS` | ✔ |
| Security | | `SEC` · `CFG` · `PDPA` | ✔ |
| Maintainability | `architecture` · `conventions` · `archaeology` | `ARCH` · `CODE` · `SSOT` · `LEG` · `AI` | ✔ |
| Flexibility (formerly Portability) | | `CFG` · `SHIP` · `TOOL` | ✔ |
| Safety (added in 2023) | | `ERR` · `ML` | ✔ |

Safety has the thinnest coverage. This pack was written from business systems, where the main damage is
to data and money. Systems where a fault can harm people or physical property need domain-specific
standards on top.

The five Maintainability sub-characteristics (modularity, reusability, analysability, modifiability,
testability) are used as closing questions in `architecture`. ○

## 2. Machine-measurable source code quality — ISO/IEC 5055:2021

This standard counts weaknesses in source code against CWE entries in four areas — the same kind of
work as this pack's automated rule layer.

| Area 5055 measures | What this pack has | Checked |
|---|---|---|
| Maintainability | regex rules for the `CODE` and `SQL` categories in `hell-rules.yaml` · ratchet metrics per `LEG-15` | ✔ |
| Performance efficiency | rules for the `SQL` and `PERF` categories · `detect-sqlserver.sql` | ✔ |
| Reliability | rules for the `ERR` and `TXN` categories | ✔ |
| Security | rules for the `SEC` and `CFG` categories | ✔ |

This pack does **not** compute scores with the 5055 formulas, and its rules have not been mapped one by
one to the standard's CWE list. If a contract requires reporting against 5055, use a code-analysis tool
that declares support for the standard.

## 3. Process and evidence — ISO 9001:2015

| Clause | Summary | What this pack does | Checked |
|---|---|---|---|
| 7.5 Documented information | Documents are identifiable, have a format, are reviewed and version-controlled | Impact Maps in `docs/impact/` · ADRs in `docs/adr/` · step 7 of `document-craft` · core rule 9 (everything goes through the repo) | ✔ |
| 8.3.3 Design and development inputs | Requirements are complete and not contradictory before design | 13-field Impact Map · Ask Gate · `kickoff` phases 0-1 | ✔ |
| 8.3.4 Design and development controls | Reviews, verification and validation take place | `proof` (evidence levels) · `test-integrity` | ✔ |
| 8.3.5 Design and development outputs | Outputs meet the inputs and state acceptance criteria | `principal-engineer`'s closing report · `proof`'s output block | ✔ |
| 8.3.6 Design and development changes | Changes are identified, reviewed and recorded | "one task at a time, no work beyond scope" · Impact Map changes are written into the same file · `LEG-06` | ✔ |
| 8.5.2 Identification and traceability | Outputs can be traced back to their origin | traceability table in step 1 of `proof` · rule IDs in test names (`TEST-16`) · catalog IDs are never renumbered | ✔ |
| 8.7 Control of nonconforming outputs | Failing outputs are identified and not passed on unintentionally | "When a check fails" in `proof` · `principal-engineer`'s stop conditions · `nohell-debt` for what is knowingly shipped | ✔ |
| 9.1 Monitoring, measurement, analysis and evaluation | Measure results, and know how far the measures can be trusted | `OBS` and `MEAS` categories · this repo's `eval/` | ○ |
| 10.2 Nonconformity and corrective action | Fix the cause and prevent recurrence | one test per fixed bug (`TEST-14`) · `/nohell-dig` · the level-review rule in CONTRIBUTING · `AI-12` | ✔ |

## 4. Testing — ISO/IEC/IEEE 29119

| Part | Summary | What this pack does | Checked |
|---|---|---|---|
| 29119-4 Test techniques | Specification-based case design: equivalence partitioning, boundary value analysis, decision table testing, state transition testing | step 3 of `test-integrity` picks a technique by the shape of the rule | ✔ |
| 29119-3 Test documentation | Documentation of test work | the "required output" block of `test-integrity` (far shorter than the standard requires) | ○ |
| 29119-2 Test processes | Organizational and project test processes | not covered | ○ |

The edition used for checking is 29119-4:2021, whose table of contents lists equivalence partitioning,
boundary value analysis and decision table testing. State transition testing was found by name in the
2015 edition's table of contents, and its coverage criteria in the 2021 edition.

## 5. Software life cycle — ISO/IEC/IEEE 12207:2017

| Process | Summary | What this pack does | Checked |
|---|---|---|---|
| Verification | Was it built as specified? | `proof`'s `BUILT` and `TESTED` levels | ○ |
| Validation | Does what was built match what users actually need? | `proof`'s `USED` level · Ask Gate · "passing tests do not mean the business is right" in `principal-engineer` | ○ |
| Configuration management | Version-control everything that makes up the system | core rule 9 · `SHIP` · pinning a tag at install | ○ |

## 6. Information security — ISO/IEC 27001:2022 Annex A

| Control | What this pack does | Checked |
|---|---|---|
| 8.25 Secure development life cycle | Impact Map fields CONTRACT, RACE, ROLLBACK · the router that leads into the `SEC` category | ✔ |
| 8.28 Secure coding | `SEC` category · core rule 3 (validate input at the edge) · `SEC` regex rules | ✔ |
| 8.31 Separation of development, test and production environments | `CFG` category · `AI-02` · `AI-18` | ✔ |
| 8.32 Change management | core rule 9 · `SHIP` category · `data-migration` | ✔ |
| 8.33 Test information | `SEC-20` (real data in dev) · `TEST-04` · `PDPA` category | ✔ |

Annex A's organizational, people and physical controls are entirely outside this pack's scope.

## 7. Screens and documents

| Standard | Where it is used | Checked |
|---|---|---|
| ISO 9241-110:2020 Interaction principles | the state table and forms in `ui-composition` follow the idea, but not principle by principle | ○ |
| WCAG 2.2 level AA (W3C) | step 7 of `ui-composition` | ○ |
| ISO 216 A4 paper size | step 3 of `document-craft` | ○ |
| ISO 8601 date format | steps 4 and 7 of `document-craft` · `TIME` category | ○ |
| ISO 32000 PDF · ISO 19005 PDF/A · ISO 14289 PDF/UA | the file-format table in `document-craft` | ○ |

## 8. What this pack does not cover

If the goal is real certification, these parts must be done separately:

- The organization's management system: quality policy, objectives, internal audit, management review
- Staff competence and training; control of external providers
- Organization-level risk management and business continuity
- Infrastructure and networks (the README already states that the `INFRA` and `NET` categories do not exist yet)
- Systems where a fault affects human safety

## Sources used for checking

- ISO/IEC 25010:2023 — <https://www.iso.org/standard/78176.html>
- ISO/IEC 5055:2021 — <https://www.iso.org/standard/80623.html>
- ISO/IEC/IEEE 29119-4:2021 sample table of contents — <https://cdn.standards.iteh.ai/samples/79430/6c93dfe4a05b46a8895e04dfd74ddd24/ISO-IEC-IEEE-29119-4-2021.pdf>
- ISO 9001:2015 clause structure, from TÜV SÜD's guide — <https://www.tuvsud.com/en-id/-/media/regions/id/pdf-files/whitepaper-report-e-books/iso-9001-quality-management-system-guidance-tuv-sud-indonesia.pdf>
- ISO/IEC 27001:2022 Annex A controls 8.25 and 8.31, from ISMS.online's guides — <https://www.isms.online/iso-27001/annex-a-2022/8-25-secure-development-life-cycle-2022/> · <https://www.isms.online/iso-27001/annex-a-2022/8-31-separation-of-development-test-production-environments-2022/>
- ISO 9241-110:2020 — <https://www.iso.org/standard/75258.html> (only the standard's scope and status could be checked; the list of principles was not viewed)

The 9001 and 27001 sources are guides from consultancies and certification bodies, not the standards
themselves.
