## cB-pCO2 in kPa converted 1000x too high — Values mismatch (KS DISAGREE, shift) + Reference ranges mismatch — 2 pairs, 127,912 records

**Input:** `cb-pco2[kpa]`, `cbpco2pika[kpa]`: Values mismatch (DISAGREE, KS 0.9, log10_D5 about 3) and RangesMismatch (range_match 0) · **Source:** user · **Suggestion given:** none

### Summary
| | Solution | Recommendation | Fixed | Side effects | Decisions for you |
|---|---|---|---|---|---|
| S1 | Delete the wrong concept rule `3023024 kpa -> mm[Hg] x 7500.64`, so the property rule `Partial pressure kpa -> mm[Hg] x 7.500637554` applies (Fix conversion) | Recommended · high | yes | 1 wanted (ab-pco2[kpa] reference gains cb-pco2) | 0 |
| S2 | Change the factor of the concept rule `3023024 kpa` from 7500.64 to 7.500637554 (Fix conversion) | Alternative · high | yes | 1 wanted (the same) | 0 |

### Evidence
| pair | n | mapping_status | values_status | concept | HARMONISED_UNIT | CONVERSION | KS | log10_D5 | range_match | deciles (kPa) |
|---|---|---|---|---|---|---|---|---|---|---|
| cb-pco2[kpa] | 124,716 | APPROVED | DISAGREE | 3023024 pCO2 Capillary blood | mm[Hg] | **7500.64** | **0.9** | **2.992** | **0** | 4.2 … 5.1 … 6.6 |
| cbpco2pika[kpa] | 3,196 | APPROVED | DISAGREE | 3023024 | mm[Hg] | **7500.64** | **0.9** | **3.016** | **0** | 4.4 … 5.4 … 7.4 |
| ab-pco2[kpa] | 429,283 | APPROVED | AGREE | 3027946 Arterial | mm[Hg] | 7.500637554 | 0.3 | -0.047 | 1 | 4.1 … 5.2 … 6.5 |
| b-pco2[kpa] | 35,552 | APPROVED | AGREE | 3013290 Blood | mm[Hg] | 7.500637554 | 0.1 | -0.008 | 1 | 4.2 … 5.1 … 6.6 |
| vb-pco2[kpa] | 208,104 | APPROVED | AGREE | 3021447 Venous | mm[Hg] | 7.500637554 | 0.3 | 0.047 | 1 | 4.7 … 5.8 … 7.1 |

- Why they disagree: `unitHarmonisation.tsv` has a concept rule `3023024	kpa	mm[Hg]	7500.64` (last row). A concept rule wins over the property rule `Partial pressure	kpa	mm[Hg]	7.500637554`, so every capillary pCO2 in kPa gets multiplied by 7500.64 instead of 7.50064 (1 kPa = 7.50064 mmHg). The factor is 1000 times too large: harmonised deciles are 31,500 … 49,500 "mm[Hg]" against a reference of 31.5 … 49.5, and log10_D5 = 2.99 / 3.02 is about 3, which is a factor of 10^3.
- The raw values are fine. In kPa the deciles of cb-pco2 (4.2–6.6) and cbpco2pika (4.4–7.4) match b-pco2 and ab-pco2, and the lab ranges (AF/AM 4.5–6.0 kPa) are the usual capillary/arterial pCO2 ranges. So the unit `kpa` is right, the mapping to 3023024 (Capillary blood, Group 40652759) is right, and only the factor is wrong. The range warning has the same cause: harmonised range 33,800–45,000 against 33.8–45 in the Group.
- Every other concept of the Group uses the property rule with 7.500637554. Nothing explains a capillary-specific factor, and no earlier commit touched these pairs (`showHistory.py` finds none).
- Reference: LOINC Group 40652759, 4 pairs (ab, vb, b, zb/mb), not fragile. cb-pco2 is left out of it while DISAGREE.
- Sources: I found no Finnish lab catalogue page for cB-pCO2 in the searches I ran (HUSLAB, generic "cB-pCO2 viitearvot"). The evidence is the repo data (deciles, lab ranges in kPa, the factor of every sibling rule) plus the physical constant 1 kPa = 7.50062 mmHg. That is enough here: this is an arithmetic error, not a question of what the test is. FinnGen Risteys lists concept 3023024 measured in kPa: https://risteys.finngen.fi/lab-tests/3023024 (not a lab catalogue).

### S1 — Delete the wrong concept rule (recommended) — .worktrees/S1
**Changes:** `unitHarmonisation.tsv`: delete the row `3023024	kpa	mm[Hg]	7500.64	`. The existing property rule `Partial pressure	kpa	mm[Hg]	7.500637554` then applies to 3023024. No change to unitFix, mapping, harmonisedUnitOverwrite or the warning flags.
**Why:** The concept rule has no reason to exist. It only repeats the property conversion with the wrong factor. Deleting it leaves one rule for kPa -> mm[Hg] for all partial pressure concepts, so the error cannot come back on its own.
**Expected -> Result:** cb-pco2[kpa] APPROVED/DISAGREE -> APPROVED/AGREE (KS 0.9 -> 0.1, log10_D5 2.992 -> -0.008, range_match 0 -> 1). cbpco2pika[kpa] APPROVED/DISAGREE -> APPROVED/AGREE (KS 0.9 -> 0.2, log10_D5 3.016 -> 0.016, range_match 0 -> 1). Both match the expected result. Fixed: yes (12 pairs checked in concept 3023024 and Group 40652759). Steps 4 and 5 exit 0, and the step 4 validation is unchanged.
**Side effects:** ab-pco2[kpa] stays AGREE, with KS 0.3 -> 0.2 and log10_D5 -0.047 -> -0.016. This is wanted: cb-pco2[kpa] now AGREEs and joins the Group reference of the other pairs. The KS and range warnings of the two pairs become stale (the step rewrites them).
**Dashboard counts:** values status AGREE 805 -> 807, DISAGREE 10 -> 8. mapping_status unchanged, no newly approved pairs (both were already APPROVED).
**Decisions for you:** none. No APPROVED, Ignore warning or Ignore mapping is set. The only choice is S1 (delete) or S2 (edit), and both give the same result.

### S2 — Correct the factor of the concept rule — .worktrees/S2
**Changes:** `unitHarmonisation.tsv`: `3023024	kpa	mm[Hg]	7500.64` -> `3023024	kpa	mm[Hg]	7.500637554`.
**Why:** The same correction, kept as a concept rule. Use it only if you want 3023024 to keep an explicit rule.
**Expected -> Result:** identical to S1 (both pairs APPROVED/AGREE, same KS, log10_D5 and range_match). Fixed: yes. Steps 4 and 5 exit 0.
**Side effects:** the same as S1 (ab-pco2[kpa] reference gains cb-pco2, still AGREE).
**Dashboard counts:** AGREE 805 -> 807, DISAGREE 10 -> 8.
**Decisions for you:** none. It leaves a redundant rule that duplicates the property rule.

### Ruled out
- Fix unit (unitFix.tsv): the reported `kpa` is right. The raw deciles and lab ranges are kPa values like those of the sibling pairs.
- Remap: 3023024 (pCO2 in capillary blood) is the right concept for `cB-` and `cBpCO2pika` (capillary, rapid/POC), and the specimen check is OK for cb-.
- Overwrite target unit: mm[Hg] is the target of the whole Group, and the other pairs AGREE.
- Ignore warning ValuesMismatch / RangesMismatch: the difference is a factor of exactly 1000, not a real one. Ignoring would leave capillary pCO2 1000 times too high in the harmonised data.
- Ignore mapping: a high-confidence fix exists.

### Left out / reported
- Other pCO2 pairs in the same family are still MISSING (e.g. `vbpco2pika[kpa]`, `abpco2pika[kpa]`, `cb-pco2-mi[kpa]`, `vb-pco2-vt[kpa]`, `uv-pco2[kpa]`) and `zb-pco2[kpa]` has a KS WARNING (0.5, log10_D5 0.069, a real mixed-venous difference). They are separate cases (next-errors).
- `cb-he-tase,cb-pco2[kpa]` has PropertyUnitMismatch/MissingConversion: it is mapped to a Substance Concentration concept (3015235) with a kPa unit. Separate case.
- I noticed it in passing, not reviewed: `unitHarmonisation.tsv` has a concept rule `44816559	mg/l	ug/L	703*X+0`. A mg/l -> ug/L conversion is normally x1000, so it may be worth a check.
- The scenarios ran the committed code (the main tree has no uncommitted DATA). Steps 4 and 5 were rerun in each worktree. Step 7 and the dashboards were skipped on instruction.

**Dashboard (HEAD):** file:///private/tmp/claude-1322679522/-Users-javier-Documents-Repos-FINNGEN-kanta-lab-harmonisation-public/dea32e92-441e-4df8-9825-3745d650bec8/scratchpad/evalcases/repos/scale_conversion-1/DATA/7_BuildDashboard/dashboard.html?tab=mappingtable&testcodeunit=%2F%5E(cb-pco2%7Ccbpco2pika)%5C%5Bkpa%5C%5D%2F
**Side by side:** not built (step 7 skipped on instruction)
**Next:** accept-fix S1 | accept-fix S2 | reject
