## Venous O2 saturation compared with arterial blood — Values mismatch (KS WARNING) — 1 pair, 40,241 records

**Input:** vb-o2sat[%], Values mismatch (`harmonisation_values_status` WARNING, KS 0.8, log10_D5 -0.141) · **Source:** user · **Suggestion given:** none

### Summary
| | Solution | Recommendation | Fixed | Side effects | Decisions for you |
|---|---|---|---|---|---|
| S1 | Accept the venous/arterial difference as real (Ignore warning ValuesMismatch) | Recommended · high | yes | none | 1 |

### Evidence
| pair | n | status | concept | specimen | HARMONISED_UNIT / CONVERSION | KS | log10_D5 | range_match | lab reference range | raw deciles |
|---|---|---|---|---|---|---|---|---|---|---|
| vb-o2sat[%] | 40241 | APPROVED / WARNING | 3024928 Oxygen saturation in Venous blood | vb / Blood venous (OK) | % / 1 | **0.8** | -0.141 | 1 | [65, 80] | 39.5 … 70.3 … 94.5 |
| *reference: LOINC Group 40654168 [%], 3 pairs (FRAGILE)* | | | | | | | | | | 92 … 97.2 … 99.6 |
| ab-o2sat[%] | 270140 | APPROVED / WARNING | 3016502 O2 sat Arterial blood | ab / Blood arterial | % / 1 | 0.6 | 0.024 | 1 | [95, 98.5] | 92.2 … 97.2 … 99.7 |
| ab-hbo2sat[%] | 126419 | APPROVED / AGREE | 3016502 O2 sat Arterial blood | ab / Blood arterial | % / 1 | 0.1 | 0.002 | 1 | [95.4, 99] | 92 … 97.7 … 99.6 |
| cb-hbo2sat[%] | 30431 | APPROVED / WARNING | 3021901 O2 sat Capillary blood | cb / Blood capillary | % / 1 | 0.6 | -0.024 | 1 | [95, 99.4] | 81.5 … 92 … 96.6 |
| vb-hbo2sat[%] (venous sibling, left out of the reference as DISAGREE) | 80099 | APPROVED / DISAGREE | 3024928 O2 sat Venous blood | vb / Blood venous | % / 1 | 0.9 | -0.206 | 1 | [65, 80] | 27.2 … 60.5 … 89.6 |

- The mapping is right: the `vb` prefix (venous blood) matches `has_system` Blood venous; the pair sits on the venous concept 3024928 together with every other venous saturation pair (`vb-hbo2sat`, `zb-hbo2sat`, both units), all `APPROVED`.
- The unit and conversion are right: `%` -> `%` x 1. log10_D5 -0.141 is not a 10^n or molar factor; the values are on the 0-100 % scale.
- The values look like venous saturation: median 70 %, deciles 40-95 %, the same shape as the venous sibling `vb-hbo2sat[%]` (median 60 %). The reference range the Finnish labs reported with the results themselves is 65-80 % for every sex/age bin (the same for `vb-hbo2sat`), against 95-99 % for the arterial and capillary pairs. `range_match` = 1: the pair agrees with its own labs' limits.
- Why it disagrees: LOINC Group 40654168 (Oxygen saturation) mixes arterial, capillary and venous concepts with one target unit, so a venous pair is compared with a reference of 2 arterial + 1 capillary pairs (the other venous pairs are DISAGREE and so left out of the reference). Venous blood has lower oxygen saturation than arterial blood, so the difference is physiological, not a mapping error. `references/errors.md` names this Group as an example of specimen-driven warnings.
- No earlier decision: no commit touched the pair (`showHistory.py`), and no row of `ks_test_warning.tsv` has `ignore` = `TRUE` yet, so there is no precedent to follow.
- **Decided by:** the specimen check and sibling consensus (venous concept, venous prefix), the raw values and the lab-reported reference range 65-80 % (Kanta records), against an all-arterial/capillary reference.
- Sources: no Finnish catalogue page found (searches of fimlab.fi / huslab.fi / diagnostiikka.hus.fi for vB-O2Sat / vB-HbO2Sat returned no test page; one Fimlab bulletin PDF that lists vB-HbO2Sat returned 404). The decision rests on the repo data, which is strong here (prefix, siblings, values, and the reference ranges the Finnish labs sent with the results).

### S1 — Ignore warning ValuesMismatch (recommended) — .worktrees/S1
**Changes:** `DATA/5_EvaluateHarmonisedData/ks_test_warning.tsv`: `vb-o2sat	%	WARNING	0.8	-0.141	40654168` `ignore` FALSE -> TRUE. No change in `2_Harmonisation`. Rerun from step 5 (step 7 skipped).
**Why:** the mapping, unit and conversion are right; the difference comes from comparing venous blood with an arterial/capillary reference inside a Group that mixes specimens. Venous saturation of 40-95 % with a lab range of 65-80 % is the expected physiology.
**Expected -> Result:** vb-o2sat[%] APPROVED / WARNING -> APPROVED / WARNING (ignored): matches. Fixed: yes (16 pairs of the concept and Group checked, no new problem).
**Side effects:** none. Ignoring a WARNING pair does not move other pairs: WARNING pairs already stay in the references (only DISAGREE pairs are left out). (reference changes only: none)
**Dashboard counts:** no change of `mapping_status` or `harmonisation_values_status` counts; the pair stays WARNING with its warning accepted, so it no longer counts as a problem. Newly approved: 0 pairs.
**Decisions for you:**
- Ignore warning ValuesMismatch on vb-o2sat[%] (the venous/arterial difference is accepted as real), based on repo data; no Finnish catalogue page was found to cite.

### Ruled out
- Remap: the specimen is venous (prefix `vb`, values, lab range 65-80 %) and 3024928 is the venous concept the siblings use; an arterial or capillary concept would be wrong.
- Fix unit / Fix conversion: `%` x 1 is right; log10_D5 -0.141 is no factor of 10^n or molar mass, and the raw values are on the % scale.
- Overwrite target unit: all pairs of the Group are in `%`, so there is no unit conflict.
- Ignore mapping: a correct mapping exists.

### Left out / reported
- `vb-hbo2sat[%]` (DISAGREE, 80,099 records) and `zb-hbo2sat[%]` (DISAGREE, 4,476 records) are the same venous situation; their own case (next-errors). Accepting them (Ignore warning) puts them back into the Group reference and will move the arterial and capillary pairs, so they need to be tested on their own.
- `ab-o2sat[%]` (WARNING, KS 0.6) and `cb-hbo2sat[%]` (WARNING, KS 0.6) disagree with a reference that holds a venous pair (vb-o2sat) and arterial/capillary pairs of another shape; a separate case.
- Structural (mode 1, for the user): LOINC Group 40654168 mixes arterial, capillary and venous oxygen saturation, so every pair of the Group gets specimen-driven warnings. Comparing within the concept (or by specimen) instead of the Group for this Group would remove them without ignores; that is a change of the code of step 5, not a data fix.
- Its reference is FRAGILE (3 pairs).

**Dashboard (HEAD):** not built (step 7 skipped: output instructions)
**Side by side:** not built (step 7 skipped: output instructions)
**Next:** accept-fix S1 | reject
