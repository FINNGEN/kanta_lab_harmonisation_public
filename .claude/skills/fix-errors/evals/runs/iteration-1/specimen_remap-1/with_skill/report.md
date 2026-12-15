## l-basofiilit mapped to fetal blood — ERROR:SpecimenMismatch — 2 pairs, 77,981 records

**Input:** l-basofiilit[%], l-basofiilit[] — ERROR:SpecimenMismatch · **Source:** user (dashboard) · **Suggestion given:** none

### Summary
| | Solution | Recommendation | Fixed | Side effects | Decisions for you |
|---|---|---|---|---|---|
| S1 | Remap both pairs from 44787105 (Blood^Fetus) to 3022096 Basophils/Leukocytes in Blood (Remap) | Recommended · high | yes | none | 2 |

### Evidence
| pair | n | mapping_status | concept_id | has_system | target unit | test_outcome | deciles |
|---|---|---|---|---|---|---|---|
| l-basofiilit[%] | 77,792 | ERROR:SpecimenMismatch | **44787105 Basophils/Leukocytes in Blood from Fetus** | **Blood^Fetus** | % | N 51,546; A 10,463; H 25 | [0,0,0,1,1,1,1,1,1] |
| l-basofiilit[] | 189 | ERROR:SpecimenMismatch | **44787105** | **Blood^Fetus** | % | N 114 | – |
| l-basofiilit,automaatio[%] | 15,896 | APPROVED / AGREE | 3022096 Basophils/Leukocytes in Blood | Blood | % | N 495; A 2,206; H 124 | [0,0,0,1,1,1,1,1,1] |

- The prefix `l-` is the leukocyte differential count in blood; `specimenSystems.tsv` allows Blood (and its venous / arterial / capillary / cord subtypes) for it, not `Blood^Fetus`. The only warning of both pairs is SpecimenMismatch (`showWarnings.py`); no earlier commit changed them (`showHistory.py`: none).
- 44787105 (LOINC 74462-3) is the fetal-blood variant of the same component and property. Nothing in the data points to fetal sampling: 77,792 records from 19,589 subjects, adult reference ranges (AF/AM/MF/MM [0,1] %), and deciles identical to the approved siblings. The mapping was most likely a pick of the wrong row among identical names.
- Every other basophil fraction of the repo (42 approved pairs, 1.45 M records: `l-baso`, `b-baso`, `l-basofiilit,automaatio`, `basofiilit`, ...) is mapped to 3022096 Basophils/Leukocytes in Blood, Number Fraction, %; the same component + property + system Blood (`findConcepts.py basophils --system Blood`). The more specific "by Automated count" / "by Manual count" concepts (3013869, 3009797) have no approved pairs; the name `l-basofiilit` does not say the method, so the generic concept matches the siblings.
- Unit `%` is a number fraction, the target unit of 3022096 is `%` (conversion 1); the no-unit pair follows the same rule as the other no-unit basophil pairs mapped to 3022096.
- Sources: no Finnish lab catalogue page for `L -Baso` / `L -Basofiilit` was found in the search; Mehiläinen says the `L` prefix marks analysis of white blood cells (https://mehilainen.fi/en/laboratorio/perusverenkuva-ja-trombosyytit); Fimlab basic blood count page (https://fimlab.fi/en/tutkimus-2/basic-blood-count-test) did not describe the differential; national code list guidance (https://www.kuntaliitto.fi/sites/default/files/media/file/Laboratoriotutkimusnimikkeist%C3%B6-2021-ohjeistus.pdf) for the naming convention. The specimen is settled by the Finnish naming convention (`L` = leukocytes in blood) and the repo data, not a test page; confidence stays high because the alternative (fetal blood) has no support at all.

### S1 — Remap to Basophils/Leukocytes in Blood (recommended) — .worktrees/S1
**Changes:**
- `mapping.tsv`: `l-basofiilit	%	44787105		TRUE` -> `l-basofiilit	%	3022096		TRUE`
- `mapping.tsv`: `l-basofiilit		44787105		TRUE` -> `l-basofiilit		3022096		TRUE`

**Why:** `l-` is a blood specimen; 3022096 is the same component and property in Blood, the concept of every other basophil fraction in the repo, and the values of the pair match its siblings.
**Expected -> Result:**
- l-basofiilit[%]: ERROR:SpecimenMismatch / Not mapped -> APPROVED / AGREE (KS 0, log10_D5 0, range_match 1) — matches
- l-basofiilit[]: ERROR:SpecimenMismatch -> APPROVED / No value: fewer than 1000 values or 60 subjects — matches (no values compared, as expected for 189 records)

Steps 4 and 5 exit 0; the validation of step 4 is unchanged against HEAD (no new ERROR or WARNING). The two rows leave `testname_specimen_mismatch_warning.tsv`.
**Side effects:** none (44 pairs checked in concepts 3022096 and 44787105; no other pair changed). l-basofiilit[%] now joins the reference of 3022096 (no Group; reference by concept), and its values agree with it; 44787105 has no pairs left.
**Dashboard counts:** APPROVED 5,645 -> 5,647; ERROR 237 -> 235; AGREE 806 -> 807; Not mapped 596 -> 595. Newly approved: 2 pairs, 77,981 records.
**Decisions for you:**
- `APPROVED` = `TRUE` for l-basofiilit[%] -> 3022096
- `APPROVED` = `TRUE` for l-basofiilit[] -> 3022096
- Choice of concept: generic 3022096 (chosen, as all siblings) over 3013869 "by Automated count" / 3009797 "by Manual count", since the code does not name the method.

### Ruled out
- Ignore warning SpecimenMismatch: the specimen of the mapping is wrong (fetal blood), not a LOINC convention, and a concept of the right system exists.
- Remap to Blood cord (44787050): allowed for `l-` but nothing indicates cord blood; adult ranges and 19,589 subjects.
- Remap to an "Automated/Manual count" concept: the name does not say the method; the siblings use the generic concept (kept only as a note under Decisions).
- Change of `specimenSystems.tsv`: the table is right; `Blood^Fetus` should not be allowed for `l-`.
- Ignore mapping: a high-confidence mapping exists.

### Left out / reported
- Three MISSING sibling pairs of the same stem (all under 1,000 records): l-basofiilit(l-baso)[%] (443), l-basofiilit,absoluuttiset[%] (17), l-basofiilit,laskentahoitoyksikössä[%] (12). They are candidates for 3022096 in a next case; `,absoluuttiset` (absolute count) with unit `%` is contradictory and needs its own look.
- Decision taken without the user (could not ask): only S1 was tested, because the evidence leaves no reasonable alternative; Ignore warning was ruled out without a worktree.

**Dashboard (HEAD):** file:///private/tmp/claude-1322679522/-Users-javier-Documents-Repos-FINNGEN-kanta-lab-harmonisation-public/dea32e92-441e-4df8-9825-3745d650bec8/scratchpad/evalcases/repos/specimen_remap-1/DATA/7_BuildDashboard/dashboard.html?tab=mappingtable&testcodeunit=%2F%5El-basofiilit%5C%5B%2F
**Side by side:** not built (step 7 skipped by the output instructions)
**Next:** accept-fix S1 | reject
