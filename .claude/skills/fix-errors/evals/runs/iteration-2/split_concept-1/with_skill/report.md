## pt-gfre-md, eGFR by the MDRD formula: add the mapping — MISSING — 1 pair, 30,705 records

**Input:** pt-gfre-md[ml/min/173m2] MISSING · **Source:** user · **Suggestion given:** none

### Summary
| | Solution | Recommendation | Fixed | Side effects | Decisions for you |
|---|---|---|---|---|---|
| S1 | Map to 46236952, eGFR by Creatinine-based formula (MDRD)/1.73 sq M, the concept of the same TEST_NAME with no unit (Map) | Recommended · high | yes | none | 1 |
| S2 | Map to 40764999, eGFR CKD-EPI, the concept of p-krea+gfr,pt-gfre-md (Map) | Not recommended (tested for completeness) | no | pt-gfre-md[] goes from APPROVED to ERROR:SharedProperty | 1 |

### Evidence
| pair | status | n | concept_id | method of the concept | raw deciles | reference range |
|---|---|---|---|---|---|---|
| pt-gfre-md[ml/min/173m2] | MISSING | 30,705 | (none) | | 35, 46, 52, 57, 63, 73, 81, 90, 101 | AF[61.07,100]; AM[60.29,100] |
| pt-gfre-md[] | APPROVED | 46,404 | 46236952 | Creatinine-based formula (MDRD)/1.73 sq M | (no values) | AF[60,]; AM[60,] |
| p-krea+gfr,pt-gfre-md[ml/min/173m2] | APPROVED | 501 | **40764999** | Creatinine-based formula (CKD-EPI)/1.73 sq M | 40, 51, 58, 64, 70, 76, 82, 90, 103 | AF[60.55,]; AM[60.21,] |
| pt-gfre[ml/min/173m2] | APPROVED / AGREE | 2,844,821 | 40764999 | CKD-EPI | 39, 55, 65, 74, 81, 87, 92, 98, 107 | AF[69.39,] |

- The unit is right: `ml/min/173m2` is the eGFR unit (Volume Rate/Area). No unitFix is needed. The row was never in `mapping.tsv` or `unitFix.tsv` before (`git log -S`), so mapping it does not reverse an earlier Ignore mapping.
- The same TEST_NAME is already mapped and approved with no unit to **46236952** (eGFR, MDRD). The `-md` suffix of `pt-gfre-md` names the MDRD formula. CKD-EPI is `pt-gfreepi` / `pt-gfreep`, Cockcroft-Gault is `pt-gfre-cg`, cystatin C is `pt-gfrekys`.
- The TEST_NAME is split across concepts in HEAD: `pt-gfre-md[]` is on MDRD 46236952, but the combined code `p-krea+gfr,pt-gfre-md` (both units) is on CKD-EPI 40764999. The split is outside this case (see Left out).
- Both candidate concepts are in LOINC Group 36662614 with target unit mL/min and conversion 1, so the values comparison is the same either way. The deciles are a little lower than the CKD-EPI siblings (median 63 vs 74-81). That fits MDRD, which reads lower than CKD-EPI at higher GFR.
- A TEST_NAME on two concepts of the same property raises SharedProperty. S2 confirmed it: mapping the unit to CKD-EPI flags both units of `pt-gfre-md`.
- **Decided by:** the concept of the same TEST_NAME (`pt-gfre-md[]` approved on 46236952), the MDRD meaning of the `-md` suffix, and the test result (S1 APPROVED / AGREE with no side effects; S2 breaks the existing pair with SharedProperty).
- Sources: no Finnish source found (two searches for Pt-GFRe-MD in Finnish lab catalogues; the only hit was risteys.finngen.fi, which is circular and not used). The decision rests on the repo data.

### S1 — Map to MDRD eGFR 46236952 (recommended) — .worktrees/S1
**Changes:** mapping.tsv: add `pt-gfre-md	ml/min/173m2	46236952		TRUE`
**Why:** this puts the unit on the same concept as the approved `pt-gfre-md[]`, so the TEST_NAME stays on one concept and one property. The `-md` suffix names MDRD, and the concept is in the same Group (36662614) as all the other eGFR pairs.
**Expected -> Result:** pt-gfre-md[ml/min/173m2] MISSING -> APPROVED / AGREE (KS 0.2, log10_D5 -0.098, range_match 1); matches.
**Side effects:** none (reference changes only: pt-gfreepi[ml/min/173m2] log10_D5 -0.011 -> 0, still AGREE, because the case pair joined the Group reference).
**Dashboard counts:** APPROVED 5,646 -> 5,647; MISSING 22,394 -> 22,393; AGREE 806 -> 807; Not mapped 596 -> 595; 30,705 records newly approved. No warning rows added or removed; no new validation lines.
**Decisions for you:** APPROVED = TRUE for pt-gfre-md[ml/min/173m2] -> 46236952 (MDRD). This is a choice between MDRD 46236952 (S1) and CKD-EPI 40764999 (S2); the user could not be asked during this run, so I chose MDRD.

### S2 — Map to CKD-EPI eGFR 40764999 — .worktrees/S2
**Changes:** mapping.tsv: add `pt-gfre-md	ml/min/173m2	40764999		TRUE`
**Why:** tested because `p-krea+gfr,pt-gfre-md[ml/min/173m2]` and most eGFR pairs are on CKD-EPI 40764999.
**Expected -> Result:** expected APPROVED / AGREE, got ERROR:SharedProperty / Not mapped; differs. `pt-gfre-md` would then sit on two concepts of Volume Rate/Area (46236952 for no unit, 40764999 for ml/min/173m2).
**Side effects:** pt-gfre-md[] (46,404 records) goes from APPROVED to ERROR:SharedProperty; the warning row `pt-gfre-md[Volume Rate/Area]` is added to SharedProperty.
**Dashboard counts:** APPROVED 5,646 -> 5,645; ERROR 235 -> 237; MISSING 22,394 -> 22,393; 0 records newly approved.
**Decisions for you:** APPROVED = TRUE for pt-gfre-md[ml/min/173m2] -> 40764999. It would also need pt-gfre-md[] remapped to CKD-EPI, which this case has no evidence for.

### Ruled out
- Fix unit: `ml/min/173m2` is the correct eGFR unit and the target property is Volume Rate/Area; there is nothing to fix.
- Ignore mapping: a valid concept exists and the test approves it at high confidence.
- Other GFR concepts (MDRD by population, CKD-EPI 2021, cystatin C, Schwartz, 69405-9 with no method): no approved pair of this stem uses them and nothing points to them. The MDRD variants split by population (black/non-black, female/male) do not fit a single eGFR result.

### Left out / reported
- **The concept split of `pt-gfre-md`:** the combined code `p-krea+gfr,pt-gfre-md` ([ml/min/173m2] 501 records and [] 245 records) is on CKD-EPI 40764999, while `pt-gfre-md` is on MDRD 46236952. If `-md` means MDRD in both, those two rows should probably move to 46236952. This is a separate case for next-errors; it is not changed here.
- **Possible wrong concepts on 46236952 (MDRD):** `pt-gfrekys` (cystatin C) and `pt-gfrekce` (creatinine + cystatin C, CKD-EPI) are approved on MDRD 46236952. Both show values WARNING (pt-gfrekys KS 0.6 with a median shift). Better candidates: 3029859 (Cystatin C-based formula) and 36660257 (Creatinine and Cystatin C-based formula, CKD-EPI). `pt-gfre-3` (KS 0.6 with a shift) is also on MDRD. This is a separate case and was not investigated further.
- Other MISSING eGFR pairs of the same family (e.g. pt-gfre-md[form] with 16 records, pt-gfreepi[ml/min] with 5,569, pt-gfre[form] with 4,147) are left for their own cases.

**Dashboard (HEAD):** not built (step 7 skipped: output instructions)
**Side by side:** not built (step 7 skipped: output instructions)
**Next:** accept-fix S1 | accept-fix S2 | reject
