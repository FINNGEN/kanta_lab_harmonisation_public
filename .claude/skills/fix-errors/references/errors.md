# Error catalogue (for the agent)

The errors of `README.md`, "Errors and suggested fixes", written for this skill: where each one is flagged, the
**first check** that usually decides it, its fix scenarios as table edits, and what to watch for. The README
explains them to people; this file says what to do. When the code changes an error, update both.

Every fix scenario tests the pair **as accepted**: a `concept_id` (not `0`) with no `ignore_undecided` flag in
`mapping.tsv` is tested by the pipeline (there is no separate approval), and `ignore` = `TRUE` for an Ignore
warning. The rows are written in the format of `references/tableFormats.md` (`scripts/setRow.py`).

## Statuses of a pair

`mapping_status`, the first that applies (`README.md`, "Harmonisation workflow"):

- `IGNORE` / `UNDECIDED`: the `ignore_undecided` flag of `mapping.tsv`, set with an `ignore_undecided_reason`,
  whatever errors the pair has. `UNDECIDED`: errors that could not be fixed yet (**Leave undecided**); `IGNORE`: a
  person decided to leave the pair out (**Ignore mapping**).
- `NOT-MAPPED`: `concept_id` = `0`, no concept yet: **Map** (or **Fix unit** first).
- `ERROR:<reason>`: a `concept_id` in which the pipeline finds an error: the scenarios of the reason, below.
- `MAPPED`: a `concept_id` and no error. Its values are compared (and may be a case: "Value").
- `MISSING` (step 5 only): the Kanta pair is not in `mapping.tsv`: **Map** (or **Fix unit** first).

The warnings of step 4 only look at the pairs with a `concept_id` and no flag, and only `MAPPED` pairs are compared
and used as references.

## Names of the scenarios

| Scenario | Edit | Means | Pair ends |
|---|---|---|---|
| **Remap** | `mapping.tsv`: another `concept_id` | the concept was wrong | `MAPPED` |
| **Map** | `mapping.tsv`: a new row, or `concept_id` `0` -> a concept | the pair had no concept | `MAPPED` |
| **Fix unit** | `unitFix.tsv`: the right `UNIT` of the `TEST_NAME[MEASUREMENT_UNIT]` | the reported unit is wrong (or a placeholder such as `form`) | the `UNIT` changes; when `TEST_NAME[UNIT]` is already mapped, the pair takes that mapping with no edit of `mapping.tsv` |
| **Add conversion** | `unitHarmonisation.tsv`: a rule `context` + `UNIT` -> `HARMONISED_UNIT` | the unit is right, no rule converts it | converted |
| **Fix conversion** | `unitHarmonisation.tsv`: change the `CONVERSION` of a rule, or delete a concept rule that overrides a right property rule | the factor is wrong | converted right |
| **Overwrite target unit** | `harmonisedUnitOverwrite.tsv`: one row per concept (and its conversions) | the target unit of the concept is missing or wrong | converted to the new unit |
| **Ignore warning `<label>`** | `ignore` = `TRUE` in the `_warning.tsv` of the finding | the finding was reviewed and the mapping is right | `MAPPED`, compared |
| **Leave undecided** | `mapping.tsv`: `ignore_undecided` = `UNDECIDED` and an `ignore_undecided_reason` (what is wrong, what was tried); the `concept_id` stays | the errors cannot be fixed with the evidence at hand | `UNDECIDED`, not compared |
| **Ignore mapping** | `mapping.tsv`: `ignore_undecided` = `IGNORE` and an `ignore_undecided_reason` (reuse an existing reason when it fits) | no correct mapping exists, or not a lab test (a decision of a person) | `IGNORE`, not compared |

- **Rules go to the property first.** A conversion is added to the property (`context` = `has_property`), so it
  holds for all its concepts. Only when the property rule would have side effects (it changes other pairs of the
  Group) does it go to the concept. A concept rule that only repeats the property rule with another factor is
  deleted.
- **Ignore warning** only for the warning of the case, and only with evidence that the difference is real (a
  Finnish source, or a comparison the data supports), never from background knowledge alone.
- **Leave undecided** when no other scenario is reliable; **Ignore mapping** when the evidence points to it (a lost
  ignore, below; a code that is not a lab test). Never leave a pair the scenario edits at `concept_id` = `0` with no
  flag (`NOT-MAPPED`) as an outcome, and never set a flag without its reason.
- **Decisions for you**: every new `concept_id` (Map, Remap), every `ignore_undecided` set (Leave undecided, Ignore
  mapping) and every Ignore warning.
- **Report** (no edit): the problem is in the input data or in the code. Say what and where, and stop the case.

## Scope

Fix the error of the case. A fix can bring out other errors: a newly mapped pair is compared for the first time and
disagrees with its reference, or a pair joining a small reference moves the others. Those may need new evidence:
report them under "Left out / reported" (a new case through next-errors), and do not fix or accept them here. The
confidence of a scenario is about the error of the case.

## The problem of a pair

`compareWithHead.py` uses this to decide **Fixed**:

- the `mapping_status` when it is `ERROR:<reason>`, `MISSING`, `NOT-MAPPED` or `UNDECIDED` (Leave undecided does
  not fix the error: it parks it);
- else, for a `MAPPED` pair, the values status when it is `WARNING`, `DISAGREE` or `Error`, unless its row of
  `ks_test_warning.tsv` has `ignore` = `TRUE` (shown "(ignored)");
- `IGNORE`, "Not compared" and "No value" are no problem.

A pair shows only its **first** mapping error, in this order: `MissingConceptId`, `PropertyUnitMismatch`,
`SharedProperty`, `MissingConversion`, `LoincGroupUnitsMissmatch`, `SpecimenMismatch`. Fixing one can show the
next: check every warning of the pair (`showWarnings.py`), not only the one in its status. The values are
compared only once the pair is `MAPPED`.

**References.** A pair is compared with the other pairs of its LOINC Group with the same `HARMONISED_UNIT`; a
concept with no Group is compared with the other pairs of the same concept (`reference_type` `concept_id`). It is
"Not compared" only when that reference has no other pair. `ignore` = `TRUE` on a KS warning keeps
`harmonisation_values_status` as it is; WARNING pairs stay in the references, only DISAGREE pairs are left out
(unless ignored).

**Precedents.** Earlier decisions are evidence: the `TRUE` rows of a warning table, the `ignore_undecided_reason`s
of the same `TEST_NAME` or concept, the mapping of the siblings. Check that a precedent fits the case before following it: a
precedent can itself be wrong.

## Reading a unit

The property follows from the unit: `g/l`, `mg/l` Mass Concentration; `mmol/l`, `umol/l` Substance
Concentration (Moles/volume); `u/l`, `u/ml` Catalytic or Arbitrary Concentration; `e9/l`, `/l` Number
Concentration; `%` Mass/Number/Volume Fraction (or a ratio); `s` Time; `inr` and no unit Relative time (INR),
pH, specific gravity. `miu/l` and `mu/l` are the same unit for WHO-calibrated hormones (TSH, PRL, GH, LH, FSH).
`form` is not a unit: Kanta writes it when the result was entered in a form field. `log10_D5` near a whole number
(-3, -1, 2, 3) is a factor of 10^n: a unit or conversion problem, not a different test. Near ±0.3 is a factor 2; a
molar mass factor (e.g. 88.4 for creatinine, `log10` 1.95) points to mass against moles.

## Mapping

### MISSING
- Flagged in: `mapping_status` = `MISSING` (only in the step 5 table: step 4 builds its rows from `mapping.tsv`).
- First check: how the same stem is mapped, by unit (`showPairs.py`, "Same stem, mapping by unit" and "Mapped
  pairs per concept"). When the pairs of the analyte and unit sit on one concept and the deciles match, **Map** to
  it. When the `TEST_NAME` has a mapped unit whose deciles match, **Fix unit** to that unit (e.g.
  `pt-gfreepi[form]` -> `ml/min/173m2`): `mapping.tsv` needs no edit.
- Scenarios: **Map**; **Fix unit** (+ **Map** when the fixed unit is not mapped); **Ignore mapping** (not a lab test,
  a panel, a procedure, sample metadata such as bladder time); **Leave undecided** (a row with `concept_id` `0` and
  the reason, when no concept can be concluded).
- Before mapping, check that the row was not there before (`git log -S '<TEST_NAME>	<UNIT>' -- DATA/2_Harmonisation/mapping.tsv`
  and `unitFix.tsv`): a plain Map can silently reverse an earlier Ignore mapping.
- If `unitFix.tsv` already fixes it (validation WARNING "TEST_NAME + UNIT is used downstream"), map the fixed
  `UNIT`.
- Pitfalls: two concepts that differ only in the method can both have mapped pairs (e.g. RDW 3002385 and 3019897
  "by Automated count"): take the one most siblings of the same stem use, and say so. Keep the pair in the same
  Group as its siblings when it is the same test.

### NOT-MAPPED
- Flagged in: `mapping_status` = `NOT-MAPPED`: the row of `mapping.tsv` has `concept_id` = `0`.
- First check: as for MISSING (the same stem by unit, the mapped pairs per concept). A row that had a candidate
  concept before the change of the mapping model (`APPROVED` = `FALSE`) lost it: find it in the history
  (`git log -S '<TEST_NAME>	<UNIT>' -- DATA/2_Harmonisation/mapping.tsv`, then `git show <hash>:DATA/2_Harmonisation/mapping.tsv`)
  and test it as a candidate, never assume it.
- Lost ignore: a NOT-MAPPED row with no flag, whose `TEST_NAME` or concept has other rows flagged with a reason
  (`showPairs.py` notes it), is usually an ignore that was lost. **Ignore mapping** with that reason is then the
  recommended scenario, when the reason fits the pair.
- Scenarios: **Map**; **Fix unit**; **Ignore mapping**; **Leave undecided**.
- Pitfalls: mapping makes the pair compared, and it may show a values problem. If the mapping is right, report the
  values problem (another case) rather than fixing it here. Mapping to a concept that can never be compared (no
  target unit, no Group, e.g. a SNOMED observation) needs a reason to be worth it.

### ERROR:MissingConceptId
- Flagged in: `mapping_status`; the `concept_id` of `mapping.tsv` is not in `targetTable.tsv`.
- Scenarios: **Remap** (the replacement: `hecate.py concept <id>`, "Concept replaced by" / "Maps to");
  **Leave undecided**; **Ignore mapping**.
- Note: the validation of step 4 stops the pipeline on a `concept_id` that is not in the target, so this status does
  not reach the step outputs today (it is to be created upstream).

### ERROR:SharedProperty
- Flagged in: `testname_property_shared_warning.tsv` (`ignore` = `FALSE`), keyed `TEST_NAME` + `has_property`.
- First check: when every pair of the warning has long been mapped (`showHistory.py`), the mapping was reviewed:
  compare the deciles and ranges of each unit with its prefixed siblings (`showPairs.py <concept_id>`).
  A prefix-less name used for two specimens (`leukosyytit` e9/l blood, e6/l urine; `albumiini`, `kreatiniini`) is
  told apart by the unit: **Ignore warning SharedProperty**.
- Scenarios: **Remap** (one of the units is on the wrong concept); **Fix unit**; **Ignore warning SharedProperty**
  (both concepts are right).
- Pitfalls: the warning is per `TEST_NAME`, so every unit of the test is in the case. The other `TRUE` rows of the
  table are precedents; check they fit.

### ERROR:SpecimenMismatch
- Flagged in: `testname_specimen_mismatch_warning.tsv` (`ignore` = `FALSE`); the prefix against
  `DATA/2_Harmonisation/specimenSystems.tsv`.
- First check: the siblings of the stem per concept (`showPairs.py`). A concept of the same name with a qualifier
  in the system (`Blood^Fetus`, `Blood cord`) is usually a wrong pick among near-identical names: **Remap** to the
  plain concept the siblings use.
- Scenarios: **Remap** to the same component + property in a system of the prefix (`findConcepts.py ...
  --system`); **Ignore warning SpecimenMismatch** (a LOINC convention, or no concept of the right system).
- Outside evidence settles the specimen of the lab code (e.g. `P -TT-INR` is citrate plasma).
- Pitfalls: the values may agree whatever the specimen; a remap moves the references of both the old and the new
  concept or Group. A wrong row of `specimenSystems.tsv` itself is a change of that table, not an Ignore warning:
  report it.

## Unit

### ERROR:PropertyUnitMismatch
- Flagged in: `testname_unit_property_missmatch_warning.tsv`; no rule of `unitHarmonisation.tsv` for the
  property (or concept) + `UNIT`.
- First check: how the other pairs of the same analyte and unit are mapped (`showPairs.py`, mapped pairs per
  concept). When they use another concept that has a rule for this unit (e.g. HbA1c in mmol/mol on 3004410 with the
  concept rule `(X+23.50)/10.93`), **Remap** to it. The unit alone can point to the current concept and still be
  the wrong choice.
- Scenarios: **Remap**; **Fix unit**; **Add conversion** (the unit is right for the property); **Ignore warning
  PropertyUnitMismatch**.
- Pitfalls: a count (`e9/l`) against a fraction (`%`) is another concept, not a conversion. A concept with no
  Group leaves the pair compared only with its own concept.

### ERROR:MissingConversion
- Flagged in: `test_unit_context_unit_missing_warning.tsv`; no rule to the target unit, or the concept has no
  target unit.
- First check:
  - "has no target unit": look at the Group siblings (`showUnitRules.py <concept>`). When they all have the same
    `harmonisedUnitOverwrite.tsv` row and only this concept lacks it, copy the row with the same note. A concept with
    no unit from anywhere (SNOMED, not in lab2clean) also needs a concept rule `<concept_id> <UNIT> <unit> 1`.
  - no rule: many mapped pairs of several tests with the same missing unit means one missing property rule. Find
    the analogous rule (`showUnitRules.py <property> --unit <UNIT>`, e.g. `mu/l -> 10*-3.[iU]/L x 1` for a missing
    `miu/l`).
- Scenarios: **Add conversion** (property context first; concept context only when the property rule would change
  other pairs); **Overwrite target unit** (no target unit, or a wrong one: `showUnitRules.py` shows how rare it is
  among the property); **Fix unit**; **Ignore warning MissingConversion**.
- Pitfalls: a property rule applies to every concept of the property with that `UNIT`, including mapped rows with
  no Kanta records: `compareWithHead.py` lists their warning rows under "Warning rows added or removed". Write
  `HARMONISED_UNIT` exactly as `targetTable.tsv`. Once converted, the pair is compared: a values warning it brings
  out is reported, not fixed here.

### Error: values with missing units
- Flagged in: values status "Error: values with missing units" (a `MAPPED` pair with no `UNIT`, not of a
  no-unit property).
- Scenarios: **Fix unit** (the unit the deciles and ranges show); **Leave undecided** when no unit fits.

## LOINC Group

### ERROR:LoincGroupUnitsMissmatch
- Flagged in: `test_unit_loinc_group_unit_mismatch_warning.tsv`; the mapped pairs (a `concept_id`, no flag) of a
  Group have more than one target unit.
- Scenarios: **Overwrite target unit** (same quantity, one unit; a row per concept of the Group with another
  unit, and the conversions); **Remap** (a pair of another quantity); **Ignore warning
  LoincGroupUnitsMissmatch** (the Group mixes quantities on purpose).
- Pitfalls: every mapped pair of the Group gets the warning; the case is the Group, not one pair.

## Value

### Values mismatch (KS WARNING / DISAGREE, median shift)
- Flagged in: `ks_test_warning.tsv` (`KS` over 0.5, or |`log10_D5`| from 0.3 with `log10_D5_warning`);
  thresholds in `DATA/settings.yaml`.
- First check:
  - the reference (`showReference.py`): with 2-3 pairs, one wrong pair can make right pairs disagree. When the
    pair is right and another pair of its reference is off, fix that pair instead;
  - the raw deciles of the pair against the raw deciles of its siblings (`showPairs.py`). When they match and only
    the harmonised values are off, the conversion is wrong (**Fix conversion**); when the raw values are off by the
    same factor, the unit is wrong (**Fix unit**);
  - a concept rule that overrides the property rule with another factor (`showUnitRules.py`, CONFLICT, a ratio of
    10^n): delete it (the property rule applies), or correct it.
- Scenarios: **Fix unit** or **Fix conversion** (`log10_D5` near a whole number or a molar mass); **Remap**
  (another specimen or test); **Overwrite target unit** (no pair agrees with the others); **Ignore warning
  ValuesMismatch** (a real difference: specimen, population, assay, a rapid test, with evidence).
- Pitfalls: a DISAGREE pair is left out of the references; ignoring it puts it back and moves the other pairs. A
  Group that mixes specimens (e.g. Oxygen saturation 40654168: arterial, capillary, venous) has specimen-driven
  warnings that are not mapping errors. A pair near or below 0 (base excess) has no meaningful `log10_D5`.
- Rerun from: 5 for the `ignore` flag; 4 for the tables of `2_Harmonisation`.

### Reference ranges mismatch
- Flagged in: `range_test_warning.tsv` (`range_match` under `range_match_pass`).
- Scenarios: **Fix unit** / **Fix conversion** (ranges off by a factor, usually with a values mismatch: the same
  error, fix the conversion, never ignore the range warning then); **Remap** (another test: a therapeutic range, a
  rapid test); **Ignore warning RangesMismatch** (low limit near 0, one-sided ranges, other labs' limits).
- Pitfalls: the ranges are means of the lab limits upstream; a low limit pulled toward 0 is not a unit problem.
  Ignoring a range warning changes only the status of that pair (ranges are not in the references of others).
- Rerun from: 5 for the `ignore` flag.

## Not errors

`IGNORE`, "Not compared: only one pair per group", "No value: ..." are informative. They are a case only when the
caller asks (e.g. to reopen an ignored mapping). `UNDECIDED` is work left, but a case only with new evidence or when
the caller asks.

## Input errors

An ERROR in a `*.validation.md` stops the pipeline. Fix the hand-edited table it names; for `1_Input` or
`3_Target`, report it (not this skill). Only step 4 writes a validation file
(`DATA/4_BuildHarmonisationTable/harmonisationTable.validation.md`).
