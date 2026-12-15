## TSH and prolactin in miu/l: no conversion rule — ERROR:MissingConversion — 6 pairs, 135,104 records

**Input:** p-tsh[miu/l], p-tsh[mlu/l->miu/l], p-tyreotropiini[miu/l], s-prl[miu/l], s-tsh[miu/l], s-tyreotropiini[miu/l] — ERROR:MissingConversion · **Source:** user · **Suggestion given:** none

### Summary
| | Solution | Recommendation | Fixed | Side effects | Decisions for you |
|---|---|---|---|---|---|
| S1 | Add rule `Arbitrary Concentration` miu/l -> 10*-3.[iU]/L, x 1 (Add conversion, property context) | Recommended · high | yes | none unwanted (2 mapped pairs with no Kanta records lose the warning; p-tsh[mu/l] log10_D5 0.051 -> 0.046) | 1 |

### Evidence
| pair | n | concept | target unit | HEAD status | HARMONISED_UNIT / CONVERSION | deciles (D1, D5, D9) | reference range |
|---|---|---|---|---|---|---|---|
| s-tsh[miu/l] | 95,437 | 3009201 Thyrotropin [Units/volume] S/P | 10*-3.[iU]/L | **ERROR:MissingConversion** | **(none)** | 0.57, 1.62, 3.6 | AF[0.42,3.94] |
| p-tsh[miu/l] | 32,583 | 3009201 | 10*-3.[iU]/L | **ERROR:MissingConversion** | **(none)** | 0.71, 2.07, 4.56 | AF[0.3,4.2] |
| p-tsh[mlu/l->miu/l] | 4,706 | 3009201 | 10*-3.[iU]/L | **ERROR:MissingConversion** | **(none)** | 0.58, 2.08, 4.91 | AF[0.33,4.4] |
| s-prl[miu/l] | 1,647 | 3021387 Prolactin [Units/volume] S/P | 10*-3.[iU]/L | **ERROR:MissingConversion** | **(none)** | 99, 182, 454 | AF[96,770] |
| s-tyreotropiini[miu/l] | 403 | 3009201 | 10*-3.[iU]/L | **ERROR:MissingConversion** | **(none)** | 0.62, 1.59, 3.51 | AF[0.4,4] |
| p-tyreotropiini[miu/l] | 328 | 3009201 | 10*-3.[iU]/L | **ERROR:MissingConversion** | **(none)** | 0.62, 1.72, 3.58 | AF[0.3,4.2] |
| p-tsh[mu/l] (sibling) | 1,802,992 | 3009201 | 10*-3.[iU]/L | APPROVED / AGREE | 10*-3.[iU]/L / 1 | 0.52, 1.8, 4.23 | AF[0.4,4.47] |
| s-prl[mu/l] (sibling) | 33,340 | 3021387 | 10*-3.[iU]/L | APPROVED | 10*-3.[iU]/L / 1 | 116, 266, 841 | AF[92.89,503.24] |

- One cause for the whole group: the mappings are right (all `APPROVED` = `TRUE` in `mapping.tsv`, specimen OK) but `unitHarmonisation.tsv` has no rule from `miu/l` to `10*-3.[iU]/L` for `Arbitrary Concentration`. The only `miu/l` rule goes to `10*-6.[iU]/L` (x 1000, used by us-tsh). The equivalent `mu/l -> 10*-3.[iU]/L x 1` rule exists and is used by every approved mu/l sibling.
- `miu/l` (mIU/L) is the same quantity as `mu/l` (mU/L) for these WHO-calibrated hormones, and `10*-3.[iU]/L` is mIU/L, so the factor is 1. The deciles and reference ranges of every miu/l pair match their mu/l siblings on the same concept (TSH D5 about 1.6-2.1 against 1.8; prolactin about 100-450 against 116-841). No log10 shift.
- `showWarnings.py`: the only other open warnings of these TEST_NAMEs are on other units (p-tsh[pmol/l], s-prl[nmol/l] PropertyUnitMismatch/MissingConversion). They are outside this case.
- `showHistory.py`: no earlier commits for these pairs.
- Sources: Fimlab, Thyroid function tests (P-TSH reported in mU/l, adult range 0.27-4.2 mU/l): https://fimlab.fi/en/thyroid-function-tests/ . I found no Finnish catalogue page for S-Prl. The prolactin results I found were Estonian and US labs, so I did not use them. For prolactin I relied on the repo data (same concept as s-prl[mu/l], same value scale).

### S1 — Add the miu/l -> 10*-3.[iU]/L rule for Arbitrary Concentration (recommended) — .worktrees/S1
**Changes:**
- unitHarmonisation.tsv, one row added: `Arbitrary Concentration	miu/l	10*-3.[iU]/L	1	` (property context, the same as the existing `mu/l` rule).

**Why:** mIU/L and mU/L are the same unit for these analytes, and the target `10*-3.[iU]/L` is mIU/L. The repo data confirms factor 1: the deciles and ranges are the same as those of the approved mu/l siblings. The property context is right because the factor holds for any IU-based concept whose target is mIU/L. It follows the existing `mu/l` rule.
**Expected -> Result:**
- s-tsh[miu/l]: ERROR:MissingConversion -> APPROVED / AGREE (KS 0.1, log10_D5 -0.046, range 1). Matches.
- p-tsh[miu/l]: -> APPROVED / AGREE (KS 0.1, log10_D5 0.061, range 1). Matches.
- p-tsh[mlu/l->miu/l]: -> APPROVED / AGREE (KS 0.1, log10_D5 0.063, range 1). Matches. compareWithHead reported "NOT FOUND" only because my expected.tsv wrote the key in a different form. The changed-pairs table shows the result.
- s-prl[miu/l]: -> APPROVED / Not compared (only one pair per group). Matches.
- s-tyreotropiini[miu/l], p-tyreotropiini[miu/l]: -> APPROVED / No value (fewer than 1000 values). Matches.
- compareWithHead: **Fixed: yes** (6 case pairs; 41 pairs checked in their concepts and Groups). Steps 4 and 5 exit 0. The step 4 validation is identical to HEAD (no new ERROR or WARNING).

**Side effects:**
- The MissingConversion warning also goes away for fs-gh[miu/l] (3046904 Somatotropin [Units/volume]) and s-tshhypo[miu/l] (3009201). Both are mapped rows with no records in the Kanta data, so no evaluated pair changes. For GH, mIU/L = mU/L too, so the rule is right there as well.
- p-tsh[mu/l]: log10_D5 0.051 -> 0.046, because the Group reference now includes the new TSH pairs. It still agrees. Wanted.

**Dashboard counts:** APPROVED 5,641 -> 5,647; ERROR 241 -> 235; AGREE 804 -> 807; Not compared 393 -> 394; Not mapped 599 -> 595. Newly approved: 6 pairs, 135,104 records.
**Decisions for you:**
1. Add the property-level conversion `Arbitrary Concentration` miu/l -> 10*-3.[iU]/L x 1. No `APPROVED` flag changes: the 6 pairs are already `APPROVED` = `TRUE` in `mapping.tsv` and become APPROVED in the table once the rule exists. No Ignore warning, no Ignore mapping.

### Ruled out
- Add conversion, concept context (3009201, 3021387 only): it would also work, but it is narrower than needed. The factor is generic, and the existing `mu/l` rule is property-wide, so a concept rule would only leave fs-gh[miu/l] with the same error.
- Overwrite target unit: the target `10*-3.[iU]/L` (mIU/L) is right for TSH and prolactin and is shared by the whole Group. Nothing is wrong with it.
- Fix unit (miu/l -> mu/l in `unitFix.tsv`): not allowed here. The pairs are already in `mapping.tsv` keyed on `miu/l`, so a fix of `TEST_NAME` + `MEASUREMENT_UNIT` would collide. It would also need one row per test where one rule fixes all of them.
- Ignore warning MissingConversion: the mapping can be converted correctly, so ignoring it would leave the values unharmonised.
- Ignore mapping: high-confidence fix available.

### Left out / reported
- p-tsh[pmol/l] and s-prl[nmol/l] have PropertyUnitMismatch / MissingConversion (a molar unit on a units-per-volume concept). This is a separate case.
- Many MISSING TSH and prolactin variants (e.g. s-tsh-abr[mu/l], 2,402 records, which is TSH-receptor antibody by name; s-prltot[mu/l]; tyreotropiiniseerumista[mu/l]) are candidates for a next-errors batch.
- The scenarios ran the committed code (DATA was clean at HEAD a8b8ffb). Step 7, the dashboards and compare.html were skipped by the run instructions. Worktree `.worktrees/S1` is left in place.

**Dashboard (HEAD):** file:///private/tmp/claude-1322679522/-Users-javier-Documents-Repos-FINNGEN-kanta-lab-harmonisation-public/dea32e92-441e-4df8-9825-3745d650bec8/scratchpad/evalcases/repos/delete_rule-1/DATA/7_BuildDashboard/dashboard.html?tab=mappingtable&testcodeunit=%2F%5E(p-tsh%7Cs-tsh%7Cp-tyreotropiini%7Cs-tyreotropiini%7Cs-prl)%5C%5B(miu%7Cmlu)%2F (not built in this run)
**Side by side:** skipped (run instructions)
**Next:** accept-fix S1 | reject
