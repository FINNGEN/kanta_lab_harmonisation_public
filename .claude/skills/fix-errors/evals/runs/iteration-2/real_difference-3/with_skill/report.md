## vb-hbo2[%]: venous oxyhemoglobin compared with an arterial/capillary reference — Values mismatch (KS WARNING) — 1 pair, 36 606 records

**Input:** vb-hbo2[%], Values mismatch (`ks_test_warning.tsv`: WARNING, KS 0.8, log10_D5 -0.135) · **Source:** user · **Suggestion given:** none

### Summary
| | Solution | Recommendation | Fixed | Side effects | Decisions for you |
|---|---|---|---|---|---|
| S1 | Accept the difference: venous HbO2 is lower than the arterial/capillary pairs of its Group by physiology (Ignore warning ValuesMismatch) | Recommended · high | yes | none | 1 |

### Evidence
| pair | n | concept | specimen | CONVERSION | raw deciles | reference_range | KS | log10_D5 | range_match |
|---|---|---|---|---|---|---|---|---|---|
| vb-hbo2[%] | 36606 | 3019230 Fractional oxyhemoglobin in Venous blood | vb / Blood venous (OK) | 1 | [41, 54, 61, 66, 70, 74, 79, 86, 94] | [64,80] all bins | **0.8** | -0.135 | 1 |
| reference: LOINC Group 40653482 (3 pairs, FRAGILE) | | ab-hbo2[%] (arterial, n 323 634), cb-o2hb[%] (capillary, n 8 903), ab-o2hb[%] (arterial, n 1 876) | **arterial + capillary only** | | [90.7, 93, 94, 95, 95.5, 96, 97, 97, 98] | ab-hbo2 [94,98] | | | |

- The mapping is right. The prefix `vb` (venous blood) matches the concept's system (Blood venous, check OK). The pair is on the same concept as 7 other approved venous pairs. The unit `%` with conversion 1 is right: log10_D5 is -0.135, which is not a 10^n factor, and the target unit is %.
- The values are venous. The median is 70 % and the deciles run from 41 to 94 %. The other venous pairs look the same: vb-o2hb[%] [54.6 … 79.4], b-hbo2sat[%] [58.5 … 94.8]. The labs' own reference range is 64–80 % in every bin, which is a venous range, and range_match = 1.
- The difference comes from the reference. Group 40653482 mixes arterial, capillary and venous oxyhemoglobin. The venous siblings each have fewer than 1000 values, so they are not in any reference. That leaves vb-hbo2[%] tested only against arterial and capillary pairs, which run at 91–98 %. The gap is the arterial–venous oxygen difference, not a mapping or unit error. `references/errors.md` lists this pitfall: "A Group that mixes specimens (e.g. Oxygen saturation …: arterial, capillary, venous) has specimen-driven warnings that are not mapping errors".
- Earlier decisions: the pair has no commits in `6_TrackChanges` (showHistory: none).
- **Decided by:** the repo data. Several things agree: the venous prefix matches the venous concept, the deciles match the venous siblings, the labs' 64–80 % reference range is venous and range_match is 1, and the reference contains only arterial and capillary pairs.
- Sources: no Finnish source found; the decision rests on the repo data. I ran two searches restricted to Finnish sources. The only hit was a Fimlab Pohjanmaa blood-gas bulletin (it names vB-HbO2Sat), and opening it returned HTTP 404, so I do not cite it. risteys.finngen.fi came up in the results and was not used.

### S1 — Ignore warning ValuesMismatch for vb-hbo2[%] (recommended) — .worktrees/S1
**Changes:** Ignore warning flags: `DATA/5_EvaluateHarmonisedData/ks_test_warning.tsv`, row `vb-hbo2	%	WARNING	0.8	-0.135	40653482`, `ignore` FALSE -> TRUE. No table of `2_Harmonisation` changes. Step 5 was rerun (exit 0).
**Why:** The mapping, unit and conversion are right. The disagreement is a real specimen difference: venous blood compared with an arterial/capillary reference. This is the case an Ignore warning is meant for.
**Expected -> Result:** vb-hbo2[%] APPROVED / WARNING -> APPROVED / WARNING, warning ignored. Matches. A KS WARNING keeps its status when ignored; compareWithHead counts it as no problem. Fixed: yes (16 pairs checked in the concept and Group).
**Side effects:** none. The pair was already in the references of the others (it is a WARNING, not a DISAGREE), so no other KS or log10_D5 moved. Reference changes only: none.
**Dashboard counts:** unchanged. No mapping_status or harmonisation_values_status count changed. Newly approved: 0 pairs. The warning is now shown as ignored.
**Decisions for you:**
- Ignore warning ValuesMismatch on vb-hbo2[%]: you accept that venous oxyhemoglobin (median 70 %) differs from the arterial/capillary reference of Group 40653482. This is final only through accept-fix.

### Ruled out
- **Fix unit / Fix conversion:** log10_D5 is -0.135, not a whole number or a molar-mass factor. The raw values are already in % and match the venous siblings.
- **Remap:** the prefix `vb` is venous and the values and the labs' 64–80 % range are venous. The arterial (3014007) or capillary (3022806) concept would be wrong.
- **Overwrite target unit:** every pair of the Group is in %, so the unit is not the problem.
- **Ignore mapping:** a correct mapping exists and is approved.
- **Changing the reference** (e.g. building it per specimen): this is a code change to step 5 (mode 1), not a fix in this mode. See below.

### Left out / reported
- ab-hbo2[%] (323 634 records, arterial) has the mirror-image WARNING (KS 0.8, log10_D5 +0.135). It has the same cause: vb-hbo2[%] is in its 3-pair reference. S1 does not change that, because the pair stays in the references either way. This is its own case: it needs its own Ignore warning, with evidence that the arterial pair is right.
- The same specimen mixing shows in Group 40654168 (Oxygen saturation): vb-hbo2sat[%] is DISAGREE (KS 0.9) and vb-o2sat[%] is WARNING (KS 0.8). These are left for their own cases. Note that ignoring a DISAGREE puts the pair back into the references and moves other pairs.
- Possible code improvement (mode 1, for the user): a LOINC Group that mixes arterial, capillary and venous blood gives specimen-driven warnings by design. A reference restricted to the same `has_system` would remove them.

**Dashboard (HEAD):** not built (step 7 skipped: output instructions)
**Side by side:** not built (step 7 skipped: output instructions)
**Next:** accept-fix S1 | reject
