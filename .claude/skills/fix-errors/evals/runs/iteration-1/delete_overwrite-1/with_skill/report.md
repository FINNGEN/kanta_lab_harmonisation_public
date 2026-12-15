## Capillary oxygen saturation has no target unit — ERROR:MissingConversion — 1 pair, 30,431 records

**Input:** cb-hbo2sat[%] ERROR:MissingConversion · **Source:** user (dashboard) · **Suggestion given:** none

Preconditions: `DATA/` clean at HEAD 98f8822, no leftover worktrees. The scenarios ran the committed code. Only steps 4 and 5 were rerun in the worktrees. Step 7, the dashboards and compare.html were skipped, as instructed.

### Summary
| | Solution | Recommendation | Fixed | Side effects | Decisions for you |
|---|---|---|---|---|---|
| S1 | Give concept 3021901 target unit `%`, and accept the KS warnings this brings out in the mixed-specimen Group (Overwrite target unit + Ignore warning ValuesMismatch x2) | Recommended · high (mapping) / medium (the ignores) | mapping yes; values WARNING accepted | ab-o2sat[%] AGREE -> WARNING (accepted) | 3 |
| S2 | Give concept 3021901 target unit `%` only (Overwrite target unit) | Alternative · high | mapping yes; values no (2 open KS WARNINGs) | ab-o2sat[%] AGREE -> WARNING (left open) | 1 |

### Evidence
| pair | n | mapping_status | concept | specimen | target unit | HARMONISED_UNIT | deciles |
|---|---|---|---|---|---|---|---|
| cb-hbo2sat[%] | 30,431 | ERROR:MissingConversion | 3021901 Oxygen saturation in Capillary blood (2709-4), Group 40654168 | cb / Blood capillary (OK) | **(none)** | **(none)** | 81.5 … 92 … 96.6 |
| cb-hbo2sat[] | 1,426 | APPROVED | 3021901 | OK | **(none)** | | 81 … 91.9 … 95.7 |
| ab-hbo2sat[%] | 126,419 | APPROVED / AGREE | 3016502 arterial, Group 40654168 | OK | % (lab2clean) | % | 92 … 97.7 … 99.6 |
| vb-hbo2sat[%] | 80,099 | APPROVED / DISAGREE | 3024928 venous, Group 40654168 | OK | % (overwrite) | % | 27 … 60.5 … 89.6 |

- The mapping in `mapping.tsv` (`cb-hbo2sat`, `%`, 3021901, `APPROVED` = `TRUE`) is right: capillary prefix, capillary oxygen-saturation concept, `%` is a Mass fraction unit, and the values (median 92 %, reference ranges 95–99 %) are saturation percentages.
- The warning comes from the concept, not the pair: "concept_id 3021901 has no target unit (not in lab2clean, no row in harmonisedUnitOverwrite.tsv)". lab2clean gives no unit for 2709-4.
- `harmonisedUnitOverwrite.tsv` already gives `%` to every other unitless oxygen-saturation concept of Group 40654168 (3013502, 3018465, 3024928, 40762498, 40762499, 40762509), with the note "lab2clean gives no unit; the Oxygen saturation Group (40654168) is in %". Only 3021901 has no row. This looks like a deleted or forgotten row.
- The `Mass fraction` property already has the rule `% -> % x 1`, so no conversion is needed once the target unit exists.
- Once compared, the capillary values sit below the arterial ones (median 92 vs 97.7; KS 0.6, log10_D5 -0.024, so no unit or factor problem). This is a real specimen and population difference: capillary samples are often taken from neonates, children and acutely ill patients. Group 40654168 mixes arterial, capillary and venous oxygen saturation, and its reference is FRAGILE (3 pairs per test).
- Sources: Finnish source, used only for the sampling context: https://hyvaep.fi/uploads/2024/11/3-naytteenotto-verikaasuanalyyseja-varten-3.1-.pdf (sampling for blood gas analyses). No Finnish lab catalogue page for cB-HbO2Sat was found by web search (HUSLAB, Fimlab and Nordlab were searched). The case rests on the repo data and on the existing overwrite rows of the same Group.

### S1 — Overwrite target unit of 3021901 to %, and accept the specimen KS warnings (recommended) — .worktrees/S1
**Changes:**
- harmonisedUnitOverwrite.tsv: `3021901	%	lab2clean gives no unit; the Oxygen saturation Group (40654168) is in %`
- Ignore warning ValuesMismatch, `ks_test_warning.tsv`: `cb-hbo2sat	%	WARNING	0.6	-0.024	40654168` ignore FALSE -> TRUE
- Ignore warning ValuesMismatch, `ks_test_warning.tsv`: `ab-o2sat	%	WARNING	0.6	0.024	40654168` ignore FALSE -> TRUE

**Why:** The overwrite row is the same one its six sibling concepts already have. It gives the pair HARMONISED_UNIT `%` and CONVERSION 1 through the existing Mass fraction rule. The two KS warnings show that capillary and arterial saturation really differ, inside a Group that mixes specimens and has a FRAGILE 3-pair reference. ab-o2sat[%] agreed at HEAD (KS 0.1) and only moved because cb-hbo2sat[%] joined its reference. Neither warning points to a wrong unit or mapping (|log10_D5| = 0.024).

**Expected -> Result:** cb-hbo2sat[%] ERROR:MissingConversion -> APPROVED / WARNING (expected APPROVED / WARNING, matches). The ignore marks the warning as reviewed but does not change `harmonisation_values_status`. ab-o2sat[%] -> APPROVED / WARNING (expected, matches). cb-hbo2sat[] stays APPROVED / No value: fewer than 1000 values (matches). compareWithHead says "Fixed: no", because its rule does not read the `ignore` flags: both remaining WARNINGs are the ones accepted here. Step 4 validation: no new ERROR or WARNING. Steps 4 and 5 exited 0.

**Side effects:** ab-o2sat[%] (270,140 records), AGREE -> WARNING (KS 0.1 -> 0.6), accepted by its ignore. Both WARNING pairs stay in the references (only DISAGREE pairs are left out), so the ignores move no other pair. No other pair changed.

**Dashboard counts:** mapping_status APPROVED 5,646 -> 5,647, ERROR 236 -> 235; values AGREE 808 -> 807, WARNING 133 -> 135, Not mapped 596 -> 595. Newly approved: 1 pair, 30,431 records.

**Decisions for you:**
- Target unit `%` for concept 3021901 (overwrite). cb-hbo2sat[%] keeps `APPROVED` = `TRUE` and is now harmonised.
- Ignore warning ValuesMismatch for cb-hbo2sat[%]: capillary against arterial, a real difference.
- Ignore warning ValuesMismatch for ab-o2sat[%]: an artifact of the FRAGILE mixed-specimen reference. Leave it out if you prefer to keep this warning open until the Group's references are revisited (that is S2 for this pair).

### S2 — Overwrite target unit of 3021901 to % only — .worktrees/S2
**Changes:** harmonisedUnitOverwrite.tsv: `3021901	%	lab2clean gives no unit; the Oxygen saturation Group (40654168) is in %`

**Why:** It is the same fix of the error as S1, with nothing accepted on the values side.

**Expected -> Result:** cb-hbo2sat[%] expected APPROVED / AGREE, got APPROVED / WARNING (DIFFERS: KS 0.6 against the arterial-dominated reference, explained above). cb-hbo2sat[] matches. Steps 4 and 5 exited 0. Step 4 validation: no new ERROR or WARNING.

**Side effects:** ab-o2sat[%] AGREE -> WARNING (KS 0.1 -> 0.6), left as an open warning.

**Dashboard counts:** the same as S1 (APPROVED 5,646 -> 5,647, ERROR 236 -> 235; AGREE 808 -> 807, WARNING 133 -> 135, Not mapped 596 -> 595).

**Decisions for you:** target unit `%` for concept 3021901 (overwrite).

### Ruled out
- Add conversion: the `% -> %` Mass fraction rule already exists. The concept has no target unit to convert to, so a conversion row cannot fix it.
- Fix unit: `%` is the right unit (the values and ranges are saturation percentages).
- Ignore warning MissingConversion: the mapping and the unit are right, but the pair would stay without HARMONISED_UNIT or CONVERSION and its 30k records would not be harmonised. The overwrite fixes the cause.
- Remap: 3021901 is the right capillary concept (prefix check OK).
- Ignore mapping: not needed, because a high-confidence fix exists.

### Left out / reported
- cbhbo2satp[%] (1,695 records): NOT-APPROVED on 42869593 (Decimal mass fraction, no target unit), with PropertyUnitMismatch and MissingConversion. It is probably the same capillary test and could go to 3021901, but that is a separate case (next-errors).
- vb-hbo2sat[%] and zb-hbo2sat[%] DISAGREE, and vb-o2sat[%] WARNING: venous saturation compared against Group 40654168, which mixes specimens. These are already open warnings and were not changed by this case.
- cb-hbo2sat[] (no unit, 1,426 records) has too few values to be compared now. If it grows, it would show "Error: values with missing units" and would need a unitFix to `%`.
- The rule of compareWithHead.py "Fixed" ignores the `ignore` flags of `ks_test_warning.tsv`, so an accepted warning still counts as not fixed. This is a tooling gap to report (mode 1).
- The missing 3021901 row looks like an accidental deletion from `harmonisedUnitOverwrite.tsv`. No commit in the history explains it.

**Dashboard (HEAD):** file:///private/tmp/claude-1322679522/-Users-javier-Documents-Repos-FINNGEN-kanta-lab-harmonisation-public/dea32e92-441e-4df8-9825-3745d650bec8/scratchpad/evalcases/repos/delete_overwrite-1/DATA/7_BuildDashboard/dashboard.html?tab=mappingtable&testcodeunit=%2F%5Ecb-hbo2sat%5C%5B%2F
**Side by side:** skipped (step 7 not run, as instructed)
**Next:** accept-fix S1 | accept-fix S2 | reject
