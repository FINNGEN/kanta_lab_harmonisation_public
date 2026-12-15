## e-punasolujenkokojakauma[%] RDW — NOT-APPROVED — 1 pair, 293,622 records

**Input:** e-punasolujenkokojakauma[%] (NOT-APPROVED) · **Source:** user · **Suggestion given:** none

### Summary
| | Solution | Recommendation | Fixed | Side effects | Decisions for you |
|---|---|---|---|---|---|
| S1 | Approve the existing mapping to 3002385 Erythrocyte [DistWidth] in Red Blood Cells (Approve) | Recommended · high | yes | none | 1 |

### Evidence
| pair | n | mapping_status | concept_id | specimen | unit -> target | deciles | reference_range | test_outcome |
|---|---|---|---|---|---|---|---|---|
| e-punasolujenkokojakauma[%] | 293,622 | **NOT-APPROVED** | 3002385 | e / Red Blood Cells (OK) | % -> % (x1) | 12, 13, 13, 13, 14, 14, 14, 15, 17 | AF[0,15]; AM[0,14]; MF[0,15]; MM[0,14.66] | N 46,898; A 68,426; H 4,161 |
| e-punasolujenkokojakauma[] | 2,195 | APPROVED | 3002385 | e / Red Blood Cells (OK) | (no unit) | 15 ... 20 | AF[0,15]; AM[0,14] | N 159; A 874 |
| e-rdw[%] | 6,598,517 | APPROVED · AGREE | 3002385 | e / Red Blood Cells (OK) | % -> % | 12.6, 13, 13, 13.6, 14, 14, 15, 16, 17 | AF[0,15]; AM[0,14]; ... | |
| punasolujenkokojakauma[%] | 302,256 | APPROVED · AGREE | 3002385 | - | % -> % | 12, 13, 13, 13, 14, 14, 15, 15, 17 | AF[0,15]; AM[0,14]; ... | |
| e-punasolujenkokojakaum[%] | 83,929 | APPROVED · AGREE | 3002385 | e | % -> % | 12.2 ... 15.7 | AF[,15]; AM[,14] | |

- `e-punasolujenkokojakauma` = "E -RDW", the size distribution width (kokojakauma) of the red cells (punasolut, specimen `E`), reported as RDW-CV in %. The pair is already mapped to the right concept; only `APPROVED` was `FALSE` in `mapping.tsv`.
- Every sibling RDW code (`e-rdw`, `punasolujenkokojakauma`, `e-erytrosyytit,kokojakauma`, `e-punasolujenkokojakaum`, `e-kokojakauma`, ...; 15 approved pairs, 7.4 M records) and the unitless pair of the same `TEST_NAME` (`e-punasolujenkokojakauma[]`) are approved on 3002385.
- The deciles (12-17 %) and the reference ranges (upper limit 14-15 %) match the siblings and RDW-CV (adult range about 11.5-15 %); `%` -> `%` with factor 1 is right.
- The specimen prefix `e` is consistent with Red Blood Cells (OK); no warning of steps 4 or 5 on the pair (`showWarnings.py`: none); no earlier commit changed the pair (`showHistory.py`: none).
- Concept 3002385 has no LOINC Group; the reference is the concept itself (7 approved pairs, 8 with this one).
- Sources: no page of a Finnish lab catalogue (HUSLAB, Fimlab, Nordlab) was found by search or fetch (the HUSLAB ohjekirja redirects to a search page, the Nordlab search URL gave 404). Finnish sources found: FinnGen Risteys, RDW codes in % (https://risteys.finngen.fi/lab-tests/3019897); Kantesti (Finnish), RDW-CV 11.5-14.5 % (https://www.kantesti.net/fi/rdw-blood-test-results-explained-high-low-anemia/). The evidence is mainly the repo data and the naming convention, but it is consistent and strong.

### S1 — Approve the mapping to 3002385 (recommended) — .worktrees/S1
**Changes:**
- `mapping.tsv`: `e-punasolujenkokojakauma	%	3002385		FALSE` -> `e-punasolujenkokojakauma	%	3002385		TRUE`

**Why:** the concept, unit and conversion already agree with the 15 approved RDW pairs, the deciles and the ranges are RDW-CV in %, and the specimen matches.
**Expected -> Result:** e-punasolujenkokojakauma[%]: expected APPROVED / AGREE, got APPROVED / AGREE (KS 0.1, log10_D5 0, range_match 1) — matches. Steps 4 and 5 exit 0; the step 4 validation is unchanged (no new ERROR or WARNING).
**Side effects:** none (16 pairs of concept 3002385 checked). The pair joins the reference of concept 3002385; the other pairs stay AGREE.
**Dashboard counts:** mapping_status APPROVED 5,646 -> 5,647, NOT-APPROVED 263 -> 262; values AGREE 806 -> 807, Not mapped 596 -> 595. Newly approved: 1 pair, 293,622 records.
**Decisions for you:** `APPROVED` = `TRUE` for e-punasolujenkokojakauma[%] -> 3002385.

### Ruled out
- Remap to 3019897 Erythrocyte [DistWidth] in Red Blood Cells by Automated count (788-0): it is the same measurement, but every sibling RDW code (15 pairs, 7.4 M records) is on 3002385 and only 9 small pairs (17 k records) use 3019897; moving this one pair would split the test across two concepts with no evidence of a different method.
- Ignore mapping: not needed, the approval has high confidence.

### Left out / reported
- Other pairs of the same stem are MISSING (no mapping, each under 1000 values): `9120e-punasolujenkokojakaumaosatutk.[%]` (82), `e-punasolujenkokojakauma,vieritutkimus[%]` (25), `9120e-punasolujenkokojakauma[%]` (6). These are probably RDW on 3002385 too; this can be a separate case.
- The siblings `3019897` / `3002385` split for RDW (9 pairs on 788-0) could be reviewed for consistency in a separate case.
- As instructed, step 7 (dashboard) and compare.html were skipped; the scenario ran the committed code. The user could not be asked: the reviewer's decision was to test only Approve (high confidence).

**Dashboard (HEAD):** file:///private/tmp/claude-1322679522/-Users-javier-Documents-Repos-FINNGEN-kanta-lab-harmonisation-public/dea32e92-441e-4df8-9825-3745d650bec8/scratchpad/evalcases/repos/unapprove-e_punasolujenkokojakauma/DATA/7_BuildDashboard/dashboard.html?tab=mappingtable&testcodeunit=%2F%5Ee-punasolujenkokojakauma%5C%5B%25%5C%5D%2F
**Side by side:** not built (step 7 skipped per instructions)
**Next:** accept-fix S1 | reject
