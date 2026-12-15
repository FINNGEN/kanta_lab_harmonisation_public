## pt-gfreepi[form]: eGFR (CKD-EPI) with the unit "form" — MISSING — 1 pair, 17,022 records

**Input:** pt-gfreepi[form] MISSING · **Source:** user · **Suggestion given:** none

### Summary
| | Solution | Recommendation | Fixed | Side effects | Decisions for you |
|---|---|---|---|---|---|
| S1 | Fix the unit `form` to `ml/min/173m2`, so the pair takes the approved mapping of pt-gfreepi[ml/min/173m2] -> 40764999 (Fix unit + existing Map) | Recommended · high | yes | 1 pair moved, and it is wanted (the reference of pt-gfreepi[ml/min/173m2], `log10_D5` -0.011 -> 0) | 1 |

### Evidence
| pair | status | n | concept | reference_range | deciles |
|---|---|---|---|---|---|
| pt-gfreepi[**form**] | MISSING | 17,022 | — | AF[63.69,]; AM[62.97,] | 41.4, 52.9, 61.2, 68, 74.2, 80.3, 85.6, 90.5, 97.1 |
| pt-gfreepi[ml/min/173m2] | APPROVED / AGREE | 2,790,519 | 40764999 eGFR [Volume Rate/Area] in S/P/B (Group 36662614) | AF[69.29,]; AM[67.26,] | 39, 53, 63, 71, 79, 85, 90, 96, 105 |
| pt-gfreepi[] | APPROVED / No value | 131,365 | 40764999 | AF[74.02,]; AM[70.37,] | — |
| pt-gfreepi[ml/min] | MISSING | 5,569 | — | AF[65.92,]; AM[67.97,] | 34, 45, 54, 61, 68, 74, 81, 86, 93 |

- `form` is not a unit. In `unitFix.tsv` it is the value Kanta gives when the result was entered in a form field (e.g. p-tt-inr[form->inr], u-ph[form->ph]). The real unit has to come from the values.
- The deciles of pt-gfreepi[form] line up with those of the approved pt-gfreepi[ml/min/173m2], decile by decile (41 vs 39, 68 vs 71, 97 vs 105). The reference ranges are one-sided with a lower limit near 60-70, which is the usual eGFR limit (>60 ml/min/1.73 m2). There is no factor of 10 and no molar-mass shift. This is the same eGFR test in the same unit.
- pt-gfreepi[ml/min/173m2] is already in `mapping.tsv`, mapped to 40764999 with `APPROVED` = TRUE. The rule in `tableFormats.md` is that a unit fix should point to a TEST_NAME + UNIT that is already mapped, and this one is. pt-gfreepi[form] has no row in `mapping.tsv` or `unitFix.tsv`.
- History: none of these pairs has a commit that touches pt-gfreepi[form]. The only commit for the gfreepi pairs is ecfc5df, which mapped the ml/min/173m2 pairs.
- Outside evidence: I searched for the Finnish code "Pt -GFReEPI" (glomerulussuodosnopeus, estimoitu, CKD-EPI-kaava) in Finnish lab catalogues: the HUS Diagnostiikka search and web searches covering HUSLAB, Fimlab and Nordlab. I found no Finnish catalogue page for the code; the HUS search page does not return results to an automated fetch. The repo itself names the test in its synonyms: "pt-glomerulussuodosnopeus,pt-gfreepiestimoitu,ckd-epi-kaava[ml/min/173m2]" is eGFR by CKD-EPI in ml/min/1.73 m2. Non-Finnish pages were not used as evidence.
- Sources: https://diagnostiikka.hus.fi/hakusivu?search=GFReEPI&tabs=ebs (no result returned); no Finnish lab catalogue page found for Pt -GFReEPI.

### S1 — Fix unit form -> ml/min/173m2 (recommended) — .worktrees/S1
**Changes:**
- `unitFix.tsv`, one new row: `pt-gfreepi	form	ml/min/173m2	deciles (41-97) and ranges (lower limit ~63-64) match pt-gfreepi[ml/min/173m2] (39-105; ~67-69): eGFR CKD-EPI reported in a form field	`
- `mapping.tsv`: no change. pt-gfreepi[ml/min/173m2] -> 40764999 with `APPROVED` = TRUE already exists.

**Why:** the values and the reference ranges match the approved ml/min/173m2 pair of the same TEST_NAME. `form` is a known Kanta placeholder, not a real unit. The concept and its unit conversion (ml/min/173m2 -> mL/min, factor 1) are already in use for this test.

**Expected -> Result:** pt-gfreepi[form]: MISSING / Not mapped -> APPROVED / AGREE (KS 0.1, `log10_D5` -0.027, range_match 1). Matches what was expected. Fixed: yes. 68 pairs were checked in concept 40764999 and Group 36662614, and none has a new problem.

**Side effects:** pt-gfreepi[ml/min/173m2] stays APPROVED / AGREE; only its `log10_D5` moves from -0.011 to 0. This is wanted: the pair fixed here now has the unit ml/min/173m2 and joins the Group reference. No other pair changed.

Steps 4 and 5 exited with 0, and the validation has no new ERROR or WARNING.

**Dashboard counts:** APPROVED 5,646 -> 5,647; MISSING 22,394 -> 22,393; AGREE 806 -> 807; Not mapped 596 -> 595. 1 pair and 17,022 records newly approved.

**Decisions for you:**
- Approval of pt-gfreepi[form] as 40764999 (eGFR [Volume Rate/Area] in Serum, Plasma or Blood), through the unit fix form -> ml/min/173m2. The pair reuses the existing row of `mapping.tsv`, which has `APPROVED` = TRUE.

### Ruled out
- **Map with the unit `form`** (a `mapping.tsv` row pt-gfreepi[form] -> 40764999): no rule in `unitHarmonisation.tsv` converts `form`. The pair would end ERROR:PropertyUnitMismatch, and adding a conversion rule for a placeholder unit would be wrong.
- **Fix unit to empty** (map it like pt-gfreepi[]): a no-unit pair of this concept gets no harmonised value ("No value"). The values clearly carry the ml/min/173m2 scale, so this would lose 17,022 values for no reason.
- **Ignore mapping**: not listed, because S1 has high confidence.

### Left out / reported
- pt-gfreepi[ml/min] (5,569 records, MISSING): it has the same eGFR scale and ranges, so it is probably the same test with "/1.73 m2" dropped from the unit. It is a separate case for `fix-errors`, either a Fix unit to ml/min/173m2 or a conversion, after checking the source.
- p-gfreepi[ml/min/173m2] has an open ValuesMismatch WARNING (KS 0.5, `log10_D5` -0.17). S1 does not change it. It is a separate case.
- p-kreatiniinitykslab(sis.gfreepi)[umol/l] and pt-gfreepinosatutkimus[] (MISSING) match the pattern but are different tests (creatinine, a sub-study). They are out of this case.
- Run notes: no Finnish catalogue page was found to confirm the code, so the decision rests on the repo data. As instructed, step 7, the dashboards and compare.html were skipped, and only steps 4 and 5 were rerun in the worktree.

**Dashboard (HEAD):** file:///private/tmp/claude-1322679522/-Users-javier-Documents-Repos-FINNGEN-kanta-lab-harmonisation-public/dea32e92-441e-4df8-9825-3745d650bec8/scratchpad/evalcases/repos/delete_unitfix-1/DATA/7_BuildDashboard/dashboard.html?tab=mappingtable&testcodeunit=%2F%5Ept-gfreepi%5C%5B%2F
**Side by side:** skipped (step 7 not run, per the instructions)
**Next:** accept-fix S1 | reject
