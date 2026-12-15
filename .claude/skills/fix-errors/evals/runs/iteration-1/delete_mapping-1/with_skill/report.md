## Map mono[e9/l] to Monocytes [#/volume] in Blood — MISSING — 1 pair, 24,494 records

**Input:** mono[e9/l] (`MISSING`) · **Source:** user ("map mono[e9/l]") · **Suggestion given:** none

### Summary
| | Solution | Recommendation | Fixed | Side effects | Decisions for you |
|---|---|---|---|---|---|
| S1 | mono[e9/l] -> 3001604 Monocytes [#/volume] in Blood, APPROVED (Map) | Recommended · high | yes | 1 pair: reference shift only (wanted) | 1 |

### Evidence
| pair | mapping_status | n | subjects | concept_id | reference_range (AF/AM) | deciles |
|---|---|---|---|---|---|---|
| mono[e9/l] | **MISSING** | 24,494 | 9,206 | **(none)** | [0.21,0.87] / [0.21,0.90] | 0.38 … 0.67 … 1.0 |
| mono[%] | APPROVED / AGREE | 55,481 | 16,824 | 3019069 Monocytes/Leukocytes in Blood | [1.29,11.09] / [1.32,11.09] | 5.9 … 9 … 14 |
| mono[] | APPROVED / No value | 189 | 122 | 3019069 | — | — |
| b-mono[e9/l] | APPROVED / AGREE | 69,738 | 13,435 | 3001604 Monocytes [#/volume] in Blood | [0.19,0.83] / [0.19,0.83] | 0.33 … 0.6 … 0.94 |
| b-monos[e9/l] | APPROVED / AGREE | 1,432,238 | 222,713 | 3001604 | [0.2,0.81] / [0.2,0.81] | 0.33 … 0.57 … 0.94 |

- The pair is in the Kanta input (`summaryTest.tsv` and the others: 24,494 records, 9,206 subjects) but `mapping.tsv` has no row for `mono` + `e9/l`, so it is `MISSING`. `unitFix.tsv` has no row for `mono` (the `-mono[%]` -> `ratio` fix is another TEST_NAME). There are no warnings and no earlier commits for the pair (`showWarnings.py`, `showHistory.py`).
- The unit `e9/l` is a Number Concentration. The deciles (0.38 to 1.0 e9/l) and the reference ranges (about 0.2 to 0.9 e9/l in every bin) match the absolute blood monocyte count of its siblings exactly (b-mono[e9/l], b-monos[e9/l], l-mono[e9/l], monosyytit[e9/l] and others).
- Every `*mono*[e9/l]` row in `mapping.tsv` goes to 3001604, Monocytes [#/volume] in Blood (Group 40654069, target 10*9/L from lab2clean, conversion x1). Every `[%]` row goes to 3019069. The `%` sibling mono[%] is already approved on 3019069, Blood, so the stem without a prefix is read as a blood differential.
- `mono` has no specimen prefix, so the specimen check does not apply ("not checked"), as for monosyytit,absol.arvot[e9/l] on the same concept.
- Sources: I found no Finnish lab catalogue page for an unprefixed "Mono" test. I searched HUSLAB/HUS Diagnostiikkakeskus (its search page is dynamic and returned no content), Fimlab, Nordlab, ISLAB and Terveyskirjasto. The Kuntaliitto naming guide (https://www.kuntaliitto.fi/sites/default/files/media/file/Laboratoriotutkimusnimikkeist%C3%B6-2021-ohjeistus.pdf) confirms only that the leukocyte differential belongs to the B -PVK blood-count family. It gives no range for this code. The search also returned Estonian, Swedish and US pages, which I did not use. FinnGen Risteys (https://risteys.finngen.fi/lab-tests/3001604) is derived from this same harmonisation, so I did not use it as evidence. The evidence is therefore the repo data and the naming convention. Because they agree with each other and with 25 sibling mappings, the confidence stays high.

### S1 — Map mono[e9/l] to 3001604 (recommended) — .worktrees/S1
**Changes:**
- `mapping.tsv`: added `mono	e9/l	3001604		TRUE`

**Why:** The unit, deciles and reference ranges are those of the blood absolute monocyte count. The same concept is used by every other `*mono*[e9/l]` pair (e.g. b-mono[e9/l], b-monos[e9/l]), and the `%` sibling mono[%] is on the Blood fraction concept 3019069. The target unit 10*9/L takes e9/l x1, so no new rule is needed.

**Expected -> Result:** mono[e9/l] MISSING / Not mapped -> expected APPROVED / AGREE; got APPROVED / AGREE (KS 0.1, log10_D5 0.022, range_match 1, harmonised 10*9/L x1). Matches.

**Side effects:** b-monos[e9/l] (APPROVED / AGREE, unchanged status): its log10_D5 moves from -0.008 to -0.022 because mono[e9/l] now joins the reference of Group 40654069 (it had 9 pairs in HEAD). This side effect is wanted and harmless. The step 4 and 5 warning tables and the step 4 validation are unchanged (no new ERROR or WARNING). Steps 4 and 5 exited with 0.

**Dashboard counts:** APPROVED 5,646 -> 5,647; MISSING 22,394 -> 22,393; AGREE 806 -> 807; Not mapped 596 -> 595. Newly approved: 1 pair, 24,494 records.

**Decisions for you:**
- `APPROVED` = `TRUE` for mono[e9/l] -> 3001604 Monocytes [#/volume] in Blood.

### Ruled out
- Map to 3019069 Monocytes/Leukocytes in Blood (the concept of mono[%]): that concept is a Number Fraction (%), but `e9/l` is a count per volume, and the values (0.2–1.0) are not fractions.
- Fix unit + Map: the unit `e9/l` agrees with the deciles and ranges, so there is nothing to fix.
- Ignore mapping: not listed, because S1 has high confidence.
- Another specimen (e.g. a body-fluid monocyte count): no prefix points to one, and the values and ranges are those of blood.

### Left out / reported
- mono[] (189 records, no unit) is mapped to 3019069 (fraction), while most unit-less monocyte siblings with a `b-` prefix or no prefix (b-monos[], -mono[], monosyytit,absol.arvot[]) are mapped to 3001604 (count). It has too few values to compare ("No value"), so I left it out of this case.
- The skill's pattern scripts match TEST_NAME by substring (a regex such as `^mono\[` returns nothing), so I located the pair directly in the step 4 and step 5 tables. This is a code note, not a fix.
- As instructed, I skipped step 7, the dashboards and compare.html.

**Dashboard (HEAD):** file:///private/tmp/claude-1322679522/-Users-javier-Documents-Repos-FINNGEN-kanta-lab-harmonisation-public/dea32e92-441e-4df8-9825-3745d650bec8/scratchpad/evalcases/repos/delete_mapping-1/DATA/7_BuildDashboard/dashboard.html?tab=mappingtable&testcodeunit=%2F%5Emono%5C%5B%2F
**Side by side:** (not built; step 7 skipped as instructed)
**Next:** accept-fix S1 | reject
