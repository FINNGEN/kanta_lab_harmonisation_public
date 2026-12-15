# Error catalogue (for the agent)

The errors of `README.md`, "Errors and suggested fixes", written for this skill: where each one is flagged, its
fix scenarios as table edits, and what to watch for. The README explains them to people; this file says
what to do. When the code changes an error, update both.

Every fix scenario tests the pair **as accepted**: `APPROVED` = `TRUE` in `mapping.tsv`, and `ignore` = `TRUE`
for an Ignore warning. The rows are written in the format of `references/tableFormats.md`.

## Names of the scenarios

| Scenario | Edit | Means | Pair ends |
|---|---|---|---|
| **Remap** | `mapping.tsv`: another `concept_id`, `APPROVED` = `TRUE` | the concept was wrong | `APPROVED` |
| **Map** | `mapping.tsv`: a new row, `APPROVED` = `TRUE` | the pair had no concept | `APPROVED` |
| **Approve** | `mapping.tsv`: `APPROVED` `FALSE` -> `TRUE` | the suggested concept is right | `APPROVED` |
| **Fix unit** | `unitFix.tsv`: the right `UNIT` of the `TEST_NAME[MEASUREMENT_UNIT]` | the reported unit is wrong | the `UNIT` changes |
| **Add conversion** | `unitHarmonisation.tsv`: a rule `context` + `UNIT` -> `HARMONISED_UNIT` | the unit is right, no rule converts it | converted |
| **Fix conversion** | `unitHarmonisation.tsv`: change the `CONVERSION` of a rule | the factor is wrong | converted right |
| **Overwrite target unit** | `harmonisedUnitOverwrite.tsv`: one row per concept (and its conversions) | the target unit of the concept is missing or wrong | converted to the new unit |
| **Ignore warning `<label>`** | `ignore` = `TRUE` in the `_warning.tsv` of the finding | the finding was reviewed and the mapping is right | `APPROVED`, compared |
| **Ignore mapping** | `mapping.tsv`: `ignore_mapping_reason` (reuse an existing reason when it fits), `APPROVED` = `FALSE` | no correct mapping exists | `IGNORE`, not compared |

- **Ignore mapping** only when no other scenario is reliable (low confidence, or none fixes the error). Never
  leave a pair at `APPROVED` = `FALSE` as an outcome.
- **Report** (no edit): the problem is in the input data or in the code. Say what and where, and stop the case.

## The problem of a pair

`compareWithHead.py` uses this to decide **Fixed**:

- the `mapping_status` when it is `ERROR:<reason>`, `MISSING` or `NOT-APPROVED`;
- else, for an `APPROVED` pair, the values status when it is `WARNING`, `DISAGREE` or `Error`;
- `IGNORE`, "Not compared" and "No value" are no problem.

A pair shows only its **first** mapping error, in this order: `MissingConceptId`, `PropertyUnitMismatch`,
`SharedProperty`, `MissingConversion`, `LoincGroupUnitsMissmatch`, `SpecimenMismatch`. Fixing one can show the
next: check every warning of the pair (`showWarnings.py`), not only the one in its status. The values are
compared only once the mapping is `APPROVED`.

## Reading a unit

The property follows from the unit: `g/l`, `mg/l` Mass Concentration; `mmol/l`, `umol/l` Substance
Concentration (Moles/volume); `u/l`, `u/ml` Catalytic or Arbitrary Concentration; `e9/l`, `/l` Number
Concentration; `%` Mass/Number/Volume Fraction (or a ratio); `s` Time; `inr` and no unit Relative time (INR),
pH, specific gravity. `log10_D5` near a whole number (-3, -1, 2, 3) is a factor of 10^n: a unit or conversion
problem, not a different test. Near ±0.3 is a factor 2; a molar mass factor (e.g. 88.4 for creatinine,
`log10` 1.95) points to mass against moles.

## Mapping

### MISSING
- Flagged in: `mapping_status` = `MISSING` (`harmonisationTable.tsv`).
- Scenarios: **Map**; **Fix unit** + **Map** when the unit is wrong; **Ignore mapping** (not a lab test, a
  panel, a procedure, ...).
- If `unitFix.tsv` already fixes it (validation WARNING "TEST_NAME + UNIT is used downstream"), map the fixed
  `UNIT`.
- Pitfalls: look at how the same stem is mapped (`p-krea`, `s-krea`, `u-krea`) and keep the pair in the same
  Group as its siblings when it is the same test.

### NOT-APPROVED
- Flagged in: `mapping_status` = `NOT-APPROVED`.
- Scenarios: **Approve**; **Remap**; **Ignore mapping**.
- Pitfalls: approving makes the pair compared; it may show a values problem, which is part of the case.

### ERROR:MissingConceptId
- Flagged in: `mapping_status`; the `concept_id` of `mapping.tsv` is not in `targetTable.tsv`.
- Scenarios: **Remap** (the replacement: `hecate.py concept <id>`, "Concept replaced by" / "Maps to");
  **Ignore mapping**.

### ERROR:SharedProperty
- Flagged in: `testname_property_shared_warning.tsv` (`ignore` = `FALSE`), keyed `TEST_NAME` + `has_property`.
- Scenarios: **Remap** (one of the units is on the wrong concept); **Fix unit**; **Ignore warning
  SharedProperty** (both concepts are right, e.g. a test name used for two specimens).
- Pitfalls: the warning is per `TEST_NAME`, so every unit of the test is in the case.

### ERROR:SpecimenMismatch
- Flagged in: `testname_specimen_mismatch_warning.tsv` (`ignore` = `FALSE`); the prefix against
  `DATA/2_Harmonisation/specimenSystems.tsv`.
- Scenarios: **Remap** to the same component + property in a system of the prefix (`findConcepts.py ...
  --system`); **Ignore warning SpecimenMismatch** (a LOINC convention, or no concept of the right system).
- Outside evidence settles the specimen of the lab code (e.g. `P -TT-INR` is citrate plasma).
- Pitfalls: the values may agree whatever the specimen; a remap moves the references of both the old and the new
  concept or Group, and the new concept may have no Group (the pair becomes "Not compared"). A wrong row of
  `specimenSystems.tsv` itself is a change of that table, not an Ignore warning: report it.

## Unit

### ERROR:PropertyUnitMismatch
- Flagged in: `testname_unit_property_missmatch_warning.tsv`; no rule of `unitHarmonisation.tsv` for the
  property (or concept) + `UNIT`.
- Scenarios: **Remap** to the concept of the property the unit says; **Fix unit**; **Add conversion** (the
  unit is right for the property); **Ignore warning PropertyUnitMismatch**.
- Pitfalls: a count (`e9/l`) against a fraction (`%`) is another concept, not a conversion.

### ERROR:MissingConversion
- Flagged in: `test_unit_context_unit_missing_warning.tsv`; no rule to the target unit, or the concept has no
  target unit.
- Scenarios: **Add conversion** (property context when it holds for all its concepts, concept context when
  only for one); **Overwrite target unit** (no target unit, or a wrong one: `showUnitRules.py` shows how rare
  it is among the property); **Fix unit**; **Ignore warning MissingConversion**.
- Pitfalls: a property rule applies to every concept of the property with that `UNIT`: expect side effects,
  narrow to a concept context when they are unwanted. Write `HARMONISED_UNIT` exactly as `targetTable.tsv`.

### Error: values with missing units
- Flagged in: values status "Error: values with missing units" (an `APPROVED` pair with no `UNIT`, not of a
  no-unit property).
- Scenarios: **Fix unit** (the unit the deciles and ranges show); **Ignore mapping** when no unit fits.

## LOINC Group

### ERROR:LoincGroupUnitsMissmatch
- Flagged in: `test_unit_loinc_group_unit_mismatch_warning.tsv`; the approved pairs of a Group have more than
  one target unit.
- Scenarios: **Overwrite target unit** (same quantity, one unit; a row per concept of the Group with another
  unit, and the conversions); **Remap** (a pair of another quantity); **Ignore warning
  LoincGroupUnitsMissmatch** (the Group mixes quantities on purpose).
- Pitfalls: every approved pair of the Group gets the warning; the case is the Group, not one pair.

## Value

### Values mismatch (KS WARNING / DISAGREE, median shift)
- Flagged in: `ks_test_warning.tsv` (`KS` over 0.5, or |`log10_D5`| from 0.3 with `log10_D5_warning`);
  thresholds in `DATA/settings.yaml`.
- Scenarios: **Fix unit** or **Fix conversion** (`log10_D5` near a whole number or a molar mass); **Remap**
  (another specimen or test); **Overwrite target unit** (no pair agrees with the others); **Ignore warning
  ValuesMismatch** (a real difference: population, assay, a rapid test).
- Pitfalls: check the reference first (`showReference.py`): with 2-3 pairs, one wrong pair can make a right pair
  disagree; fix that pair instead. A DISAGREE pair is left out of the references; ignoring it puts it back and
  moves the other pairs. A pair near or below 0 (base excess) has no meaningful `log10_D5`.
- Rerun from: 5 for the `ignore` flag; 4 for the tables of `2_Harmonisation`.

### Reference ranges mismatch
- Flagged in: `range_test_warning.tsv` (`range_match` under `range_match_pass`).
- Scenarios: **Fix unit** / **Fix conversion** (ranges off by a factor, usually with a values mismatch);
  **Remap** (another test: a therapeutic range, a rapid test); **Ignore warning RangesMismatch** (low limit
  near 0, one-sided ranges, other labs' limits).
- Pitfalls: the ranges are means of the lab limits upstream; a low limit pulled toward 0 is not a unit problem.
  Ignoring a range warning changes only the status of that pair (ranges are not in the references of others).
- Rerun from: 5 for the `ignore` flag.

## Not errors

`IGNORE`, "Not compared: only one pair per group", "No value: ..." are informative. They are a case only when the
caller asks (e.g. to reopen an ignored mapping).

## Input errors

An ERROR in a `*.validation.md` stops the pipeline. Fix the hand-edited table it names; for `1_Input` or
`3_Target`, report it (not this skill).
