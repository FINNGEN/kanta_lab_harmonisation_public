# Kanta lab harmonisation

# Overview

This repo builds the files needed to map Finnish lab tests, each a `TEST_NAME [MEASUREMENT_UNIT]` pair of the
Kanta lab data, to OMOP concepts, and to convert their numerical values when the unit of the test and the unit of
the concept differ.

- **Correct mappings and conversions.** The repo checks that every mapping and conversion it provides is correct,
  against a list of rules and against real summary data of the FinnGen Kanta register (the distributions and
  reference ranges of the values).
- **A dashboard** to evaluate the status of the mappings, as a summary and pair by pair.
- **Skills for agents** to fix errors and add mappings so they pass the checks of the pipeline.

## Problem

Each `TEST_NAME [MEASUREMENT_UNIT]` pair of the Kanta lab data has to be mapped to an existing
`concept_id [harmonised_unit]` of the OMOP vocabulary, such that:

- the `TEST_NAME` has the same meaning as the `concept_name` (the same LOINC axes: component, property,
  system, ...);
- the `UNIT` is compatible with the `harmonised_unit`, so the values can be converted;
- the Kanta values, once converted, are in the same distribution as the other values of the
  `concept_id [harmonised_unit]` (and of its LOINC Group), and so are their reference ranges.

```mermaid
flowchart LR
    S["TEST_NAME<br>[MEASUREMENT_UNIT]<br>(value)"] -- harmonisation table --> D["concept_id<br>[harmonised_unit]<br>f_conversion(value)<br>LOINCgroup"]
```

## Harmonisation table

The harmonisation table (`DATA/4_BuildHarmonisationTable/harmonisationTable.tsv`) contains everything needed to
go from a `TEST_NAME [MEASUREMENT_UNIT] (value)` of Kanta to its `concept_id [harmonised_unit]` and harmonised
value: one row per pair, with its `concept_id`, its `HARMONISED_UNIT` and the `CONVERSION` of its values.

It is built from two files:

- `mapping.tsv` says which `concept_id` each `TEST_NAME [UNIT]` goes to;
- `unitHarmonisation.tsv` says how to convert the `UNIT` to the `harmonised_unit` of the concept, and so the
  value to the harmonised value, when they differ (a factor, or a formula in `X`). A rule is written once per
  LOINC property (`has_property`) and holds for all its concepts, or for one `concept_id` only.

```mermaid
flowchart LR
    S["TEST_NAME<br>[UNIT]<br>(value)"] -- mapping.tsv --> C["concept_id<br>[UNIT]<br>(value)"]
    C -- unitHarmonisation.tsv --> D["concept_id<br>[harmonised_unit]<br>f_conversion(value)"]
```

This is not enough, because either end can be wrong. The `MEASUREMENT_UNIT` of Kanta may be wrong or missing,
so the `TEST_NAME [MEASUREMENT_UNIT]` is not the right pair to map: `unitFix.tsv` fixes it to the right
`TEST_NAME [UNIT]`. And the `harmonised_unit` of a concept, taken from OMOP and lab2clean, may be wrong or
missing: `harmonisedUnitOverwrite.tsv` fixes it.

```mermaid
flowchart LR
    S["TEST_NAME<br>[MEASUREMENT_UNIT]<br>(value)"] -- unitFix.tsv --> F["TEST_NAME<br>[UNIT]<br>(value)"]
    F -- mapping.tsv --> C["concept_id<br>[UNIT]<br>(value)"]
    C -- unitHarmonisation.tsv --> D["concept_id<br>[harmonised_unit]<br>f_conversion(value)<br>LOINCgroup"]
    D --harmonisedUnitOverwrite.tsv--- E[OMOP<br>lab2clean<br>rules]
```

| Table | Role | Example |
|---|---|---|
| `unitFix.tsv` | fixes the input | a `MEASUREMENT_UNIT` that is wrong or missing in Kanta (`-neut[%]` holds fractions → `ratio`) |
| `mapping.tsv` | connects | `TEST_NAME [UNIT]` → `concept_id` |
| `unitHarmonisation.tsv` | connects | `UNIT` → `harmonised_unit`, by a factor or a formula in `X` |
| `harmonisedUnitOverwrite.tsv` | fixes the target | a target unit that is missing or wrong in lab2clean (CA 125 in `[arb'U]` → U/mL) |

The source (`1_Input`) and the target (`3_Target`, built only from OMOP and lab2clean) are never edited. **The
only way to change the harmonisation is to edit one of these 4 tables** of `DATA/2_Harmonisation/`; step
`4_BuildHarmonisationTable` validates them and joins them into the harmonisation table.

## Harmonizing the kanta summarised data

This repository does not work with the Kanta lab data itself, only with a summary of it
(`DATA/1_Input/0_KantaAgregatedData/`). Instead of the events, one per lab test done, the summary counts them:
for each `TEST_NAME [MEASUREMENT_UNIT]` pair found in the real data, how many records and subjects it has, and
statistics of its events: the distribution of the values (deciles), the reference ranges, the test outcomes
(abnormality flags) and the source of the value and of the unit. Counts of 5 subjects or fewer are removed.

The summary goes through the harmonisation table like the real data would: each pair gets its `concept_id` and
`harmonised_unit`, and its deciles and reference ranges are converted, so they can be compared with those of
the other pairs of the same concept and LOINC Group. The result is a status for each pair: `mapping_status`
(the mapping and the conversion) and `harmonisation_values_status` (the converted values).

```mermaid
flowchart LR
    S["<b>KANTA SUMMARY</b><br>test_name[unit]<br>n_records<br>value deciles<br>reference ranges<br>outcomes"]
    H["<b>HARMONISATION TABLE</b><br>unitFix.tsv<br>mapping.tsv<br>unitHarmonisation.tsv<br>harmonisedUnitOverwrite.tsv"]
    D["<b>STATUS TABLE</b><br>concept_id [harmonised_unit]<br>converted deciles and ranges<br><b>MAPPING_STATUS</b>"]
    B["<b>DASHBOARD</b>"]

    test(["<b>test</b><br><i>find status</i>"])
    select(["<b>select</b><br><i>a group of rows</i>"])
    harmonise(["<b>harmonise</b><br><i>edit the tables</i>"])
    build(["<b>build dashboard</b>"])

    S --> H --> test --> D --> build --> B
    D --> select --> harmonise --> H
```

The process starts from the Kanta summary as input. The harmonisation table is applied to it, and **test** runs
the pipeline, which gives each pair its `MAPPING_STATUS` in the status table. We look at the statuses and
**select** a few rows, as working on all of them at once would be too much. Those go through **harmonise**: it
tweaks or changes any of the files of the harmonisation table (`unitFix.tsv`, `mapping.tsv`,
`unitHarmonisation.tsv`, `harmonisedUnitOverwrite.tsv`), and **test** runs again, until the `MAPPING_STATUS` of
the selected rows is the right one.

## Harmonisation workflow

The **harmonise** step of the previous diagram, in detail: the `MAPPING_STATUS` a pair can have, and the actions
that move it from one status to another.

Each `TEST_NAME [UNIT]` pair has one status:

- `MISSING`: the pair is not in the harmonisation table.
- `NOT-MAPPED`: the pair is in the harmonisation table, but its `concept_id` is `0`: it has not been mapped yet.
- `ERROR`: the pair has a `concept_id`, but the pipeline finds an error in it (the type of error is given, see
  [Errors and suggested fixes](#errors-and-suggested-fixes)).
- `MAPPED`: the pair has a `concept_id`, and it goes through the pipeline with no error.
- `UNDECIDED`: the pair had errors, and it is not known yet how to fix them; it is left undecided, with the
  reason.
- `IGNORE`: an undecided pair that was reviewed and could not be fixed, or is not relevant, so it was actively
  removed, by hand.

A pair is tested in the pipeline until it is `MAPPED`, or, when no fix can be found, until it is decided to
`IGNORE` it:

```mermaid
flowchart LR
    MISSING["<b>MISSING</b><br><i>test_name[unit] = NA</i>"]
    NOTMAPPED["<b>NOT-MAPPED</b><br><i>concept_id = 0</i>"]
    ERROR["<b>ERROR</b><br><i>(type of error)</i>"]
    MAPPED["<b>MAPPED</b>"]
    UNDECIDED["<b>UNDECIDED</b><br><i>(explanation)</i>"]
    IGNORE["<b>IGNORE</b><br><i>(reason)</i>"]

    add(["<b>add to</b><br><i>harmonization table</i>"])
    map(["<b>map</b><br><i>find a concept_id</i>"])
    test(["<b>test</b><br><i>find status</i>"])
    fix(["<b>fix-errors</b>"])
    ignore(["<b>ignore</b><br><i>set by hand</i>"])

    MISSING --> add --> NOTMAPPED
    NOTMAPPED --> map --> test
    test --> MAPPED
    test --> ERROR
    ERROR --> fix
    fix --> test
    fix --> UNDECIDED
    UNDECIDED --> ignore --> IGNORE
```

Statuses are boxes, in capital letters; actions are rounded.

The actions, and who does them (👤 a person, 🤖 an agent, ⚙️ a script):

- **add to harmonisation table** 👤 🤖: adds a row to `mapping.tsv` for the new `TEST_NAME [UNIT]`, with
  `concept_id` = `0` (no concept yet).
- **map** 👤 🤖: a person or an agent finds the `concept_id` that represents the `TEST_NAME [UNIT]` and sets
  it in `mapping.tsv`.
- **test** ⚙️: runs the pipeline, whose checks look for the list of possible errors described in
  [Errors and suggested fixes](#errors-and-suggested-fixes).
- **fix-errors** 👤 🤖: a person or an agent looks at the errors and tries to fix them, then runs **test** again. This
  is repeated until the errors are fixed and the `TEST_NAME [UNIT]` ends up `MAPPED`, or, when they cannot be
  fixed, the `TEST_NAME [UNIT]` is moved to `UNDECIDED`: `ignore_undecided` = `UNDECIDED` in `mapping.tsv`, with the
  explanation in `ignore_undecided_reason`.
- **ignore** 👤: set by hand. A person looks at the `UNDECIDED` pairs, and when they cannot fix one either, sets
  `ignore_undecided` = `IGNORE` in `mapping.tsv` by hand, with the reason in `ignore_undecided_reason`.

**map** and **fix-errors** are the most complex actions; they are explained in more detail in the next sections,
together with **test**.

## Action: map

The `concept_id` of a `TEST_NAME [UNIT]` is found either by a person or by an agent (or subagent). To map the
pairs that are not mapped yet we use **Batch_AgentMapping**
([`SCRIPTS/Batch_AgentMapping`](SCRIPTS/Batch_AgentMapping/README.md)). There are two ways:

- **Batch mapping**, for many pairs that are not mapped yet, with
  [Batch_AgentMapping](SCRIPTS/Batch_AgentMapping/README.md). It takes a list of pairs
  (`DATA/Batch_AgentMapping/codesToMap.tsv`) and gives each one a `concept_id`, the reason and a confidence,
  in three steps: it groups similar codes, has an LLM guess the LOINC name of each pair, searches that name in
  Hecate, and has the LLM choose among the concepts found. A concept that is right but not in the target is
  reported as a gap of the target. Its result is a table of proposals; it does not edit `mapping.tsv`.
- **Alternative mappings** for one pair with an error, found by **fix-errors** (to be done).



## Action: test

The steps of the pipeline, and what each one does, are described in [`SCRIPTS/README.md`](SCRIPTS/README.md).

The repository is split in `SCRIPTS/` (the code, one folder per step, each with a `README.md` that describes its
inputs, outputs, checks and how to run it) and
`DATA/` (the result of each step, in a folder of the same name). The thresholds used across steps are in `DATA/settings.yaml`, one section per block or step. Every step runs as
`./SCRIPTS/<step>/run.sh <PATH_TO_DATA> --env <ENV_NAME>`, where `<step>` includes its block for the steps
of `1_Input` and `3_Target` (e.g. `3_Target/4_BuildTargetTable`). `1_Input/0_KantaAgregatedData`,
and `2_Harmonisation` are data and hand-edited tables, with no `run.sh`.

## Action: fix-errors

Fixes can be made directly by people editing the tables, or by agents using the skills. Either way the workflow is
the same:

1. **Pick** an error to fix, or a pair to map.
2. **Gather** the information: the pair, its values and ranges, its warnings, the candidate concepts, what the lab
   test is.
3. **Decide** the mapping or conversion, and add it to the hand-edited tables of `DATA/2_Harmonisation/` (or set an
   `ignore` flag).
4. **Run** the pipeline with the change (see [Rerunning after an edit](#rerunning-after-an-edit)).
5. **Evaluate** whether it passes the checks: if it does, accept it; if not, edit the tables again.

An error is fixed when, after rerunning the pipeline, it is gone and no new error of another type has appeared, in
the pair or in the other pairs of its concept or LOINC Group. A problem in the input data or in the code is not
fixed in the mapping: it is reported (upstream, or as a change of the code).

- **Agents:** use the skills in `.claude/skills/`: `next-errors` (pick), `fix-errors` (gather, decide, run and
  evaluate each option in its own git worktree, and present ranked suggestions), `accept-fix` (accept the chosen
  one) and `commit`.
- **People:** follow the guide below: look the error up in [Errors and suggested fixes](#errors-and-suggested-fixes)
  for its Solutions, then rerun as in [Rerunning after an edit](#rerunning-after-an-edit).

### Errors and suggested fixes

For each type of error: its Label (how it is flagged), Description, Source and the possible Solutions.

#### Input errors (stop the pipeline)

Each block validates its input tables first and stops when a test is an ERROR, so nothing downstream runs on
broken input. The report says which test failed, with examples:

| Input | Report | Stops |
|---|---|---|
| `1_Input` (Kanta summaries, `DATA/settings.yaml`) | `DATA/1_Input/1_BuildKantaAgregatedTable/kantaAgregatedTable.validation.md` | `1_BuildKantaAgregatedTable` |
| `3_Target` (OMOP, lab2clean, LOINC Groups) | `DATA/3_Target/4_BuildTargetTable/targetTable.validation.md` | `4_BuildTargetTable` |
| `2_Harmonisation` (each hand-edited table on its own) | `DATA/4_BuildHarmonisationTable/harmonisationTable.validation.md` | `4_BuildHarmonisationTable` |

Solution: fix the table the failing test names (for `1_Input`, report it upstream to whoever builds the Kanta
summaries) and rerun. The WARNINGs of these reports do not stop the step (e.g. a row of `mapping.tsv` or
`unitFix.tsv` that no Kanta pair uses); review them when convenient.

#### Errors of the mappings

A `TEST_NAME [UNIT]` with a `concept_id` in which the pipeline finds an error gets `mapping_status`
`ERROR:<reason>` in `DATA/4_BuildHarmonisationTable/harmonisationTable.tsv`, and the dashboard lists the errors
by reason. The reason is the first that applies, in this order: `MissingConceptId`, `PropertyUnitMismatch`,
`SharedProperty`, `MissingConversion`, `LoincGroupUnitsMissmatch`, `SpecimenMismatch`. A warning marked
`ignore` in its warning table is not an error.

#### Mapping

The statuses of a `TEST_NAME [UNIT]` that is not `MAPPED` say what work is left (see
[Harmonisation workflow](#harmonisation-workflow)):

- `MISSING`: the pair is not in the harmonisation table yet.
- `NOT-MAPPED`: the pair is in the harmonisation table, but has no `concept_id` yet (`concept_id` = `0`).
- `ERROR`: the pair has a `concept_id`, and the pipeline finds an error in it (the errors below).
- `UNDECIDED`: the pair had errors that could not be fixed yet; it is left undecided, with an explanation.
- `IGNORE`: an undecided pair that a person reviewed and could not fix either, or found not relevant; it is left
  out on purpose, with the reason.

- **Mapping missing**
  - Label: `mapping_status` = `MISSING`.
  - Description: the pair is not in the harmonisation table, so it is not linked to any OMOP concept.
  - Source: the `TEST_NAME [MEASUREMENT_UNIT]` of `kantaAgregatedTable.tsv` is not in `mapping.tsv` (as
    `TEST_NAME [UNIT]`), nor fixed by `unitFix.tsv` to a `TEST_NAME [UNIT]` of `mapping.tsv`.
  - Solution: **add to harmonisation table**: add a row to `mapping.tsv` for it. If `unitFix.tsv` already fixes
    it (a WARNING "TEST_NAME + UNIT is used downstream" in `harmonisationTable.validation.md`), add the row for
    the fixed `UNIT`.
- **Not mapped**
  - Label: `mapping_status` = `NOT-MAPPED`.
  - Description: the pair is in the harmonisation table, but no concept has been found for it yet.
  - Source: `mapping.tsv` has the `TEST_NAME [UNIT]` with `concept_id` = `0`.
  - Solution: **map** it (see [Action: map](#action-map)): set its `concept_id` in `mapping.tsv`, then **test**
    it (rerun) and fix the errors it brings out, if any.
- **Mapping undecided**
  - Label: `mapping_status` = `UNDECIDED`.
  - Description: the pair had errors, and it is not known yet how to fix them.
  - Source: `mapping.tsv` has the `TEST_NAME [UNIT]` with `ignore_undecided` = `UNDECIDED` and the explanation in
    `ignore_undecided_reason`.
  - Solution: try to **fix-errors** again when there is new evidence; if a person cannot fix it either, **ignore**
    it.
- **Mapping ignored**
  - Label: `mapping_status` = `IGNORE`.
  - Description: the pair was undecided, and a person reviewed it and could not fix it, or found it not
    relevant, so it is left out on purpose.
  - Source: `mapping.tsv` has the `TEST_NAME [UNIT]` with `ignore_undecided` = `IGNORE` and the reason in
    `ignore_undecided_reason`, set by hand.
  - Solution: none needed.
- **Concept not in the target**
  - Label: `mapping_status` = `ERROR:MissingConceptId`.
  - Description: the test is mapped to a concept that is not a target: not a standard `Measurement` concept
    (e.g. an old concept after an update of the OMOP vocabulary), or not in the vocabulary at all.
  - Source: the `concept_id` of the `TEST_NAME [UNIT]` in `mapping.tsv` is not in `targetTable.tsv`
  - Solution: map it to the right standard concept in `mapping.tsv`, or set `ignore_undecided` to `UNDECIDED` (or `IGNORE`) with a reason.
- **Shared property**
  - Label: `mapping_status` = `ERROR:SharedProperty`.
  - Description: one test, reported in different units, is mapped to different concepts that measure the
    same kind of quantity, e.g. Albumin mass concentration in Urine and in Serum. Usually only one of them
    is right.
  - Source: in `mapping.tsv`, `TEST_NAME [UNIT_1]` maps to `concept_id_1` and `TEST_NAME [UNIT_2]` to
    `concept_id_2`, both with the same `has_property` in `targetTable.tsv`; a row in
    `DATA/4_BuildHarmonisationTable/testname_property_shared_warning.tsv` with `ignore` = `FALSE`.
  - Solution 1: one or more of the mappings is wrong; fix it in `mapping.tsv`.
  - Solution 2: one or more of the units is wrong; fix it in `unitFix.tsv`.
  - Solution 3: it is right; set `ignore` to `TRUE` in `testname_property_shared_warning.tsv`.
- **Specimen mismatch**
  - Label: `mapping_status` = `ERROR:SpecimenMismatch`.
  - Description: the specimen given by the name of the test is not the specimen of the concept, e.g.
    `b-k` (potassium in blood) mapped to "Potassium in Serum or Plasma". The values may agree, but the
    concept says another specimen.
  - Source: a row in `DATA/4_BuildHarmonisationTable/testname_specimen_mismatch_warning.tsv` with `ignore` =
    `FALSE`: the prefix of the `TEST_NAME` (the letters before the first `-`) is in `specimenSystems.tsv` of
    `DATA/2_Harmonisation/` (e.g. `b` blood, `p` plasma, `u` urine), and the `has_system` of the concept is not
    one of its systems. A pair whose prefix is not listed, or whose concept has no `has_system` (empty,
    `XXX`, `^Patient`), is not checked.
  - Solution 1: the concept is of another specimen; map it to the concept of the right specimen in
    `mapping.tsv`.
  - Solution 2: it is right (e.g. a convention of LOINC, as INR "in Blood" for a plasma test); set `ignore`
    to `TRUE` in `testname_specimen_mismatch_warning.tsv`.

#### Unit

- **Missing conversion**
  - Label: `mapping_status` = `ERROR:MissingConversion`.
  - Description: the test has a unit, but its values cannot be converted: we do not know how to convert it to
    the unit of the concept, or the (quantitative) concept has no target unit at all. A test with no unit is
    not converted, so it is no error.
  - Source: a row in `DATA/4_BuildHarmonisationTable/test_unit_context_unit_missing_warning.tsv` with `ignore` =
    `FALSE`: the pair has a `UNIT`, and either `unitHarmonisation.tsv` has no row for `has_property` (or
    `concept_id`) + `UNIT` + target unit, or the concept has no `target_unit` (not qualitative or a panel, not in
    lab2clean and no row in `harmonisedUnitOverwrite.tsv`).
  - Solution 1: add a row with the conversion to `unitHarmonisation.tsv` (for the property, or for the
    concept when it only holds for it).
  - Solution 2: the concept has no target unit; add a row to `harmonisedUnitOverwrite.tsv` (and the conversion).
  - Solution 3: the `UNIT` is wrong; fix it in `unitFix.tsv`.
  - Solution 4: it is known and accepted; set `ignore` to `TRUE` in `test_unit_context_unit_missing_warning.tsv`.
- **Property and unit mismatch**
  - Label: `mapping_status` = `ERROR:PropertyUnitMismatch`.
  - Description: the unit of the test does not fit what the concept measures, e.g. a percentage for a
    concept that counts cells per litre.
  - Source: `unitHarmonisation.tsv` has no row with `context` = the `has_property` (or the `concept_id`) of
    the concept and the `UNIT` of the pair; a row in
    `DATA/4_BuildHarmonisationTable/testname_unit_property_missmatch_warning.tsv` with `ignore` = `FALSE`.
  - Solution 1: the mapping is wrong; fix it in `mapping.tsv`.
  - Solution 2: the `UNIT` is wrong; fix it in `unitFix.tsv`.
  - Solution 3: the unit is right for the property but has no rule; add it to `unitHarmonisation.tsv`.
  - Solution 4: it is known and accepted; set `ignore` to `TRUE` in `testname_unit_property_missmatch_warning.tsv`.

#### LOINC Group

- **Mixed units in a Group**
  - Label: `mapping_status` = `ERROR:LoincGroupUnitsMissmatch`; also a WARNING in
    `DATA/3_Target/4_BuildTargetTable/targetTable.validation.md`.
  - Description: tests mapped to concepts of the same LOINC Group end up in different units, so their values
    cannot be compared with each other. Often the Group holds different quantities, e.g. a 24 h urine
    collection with a volume (`mL`), a duration (`h`) and concentrations. (The `UrineAndSed` Groups, which
    mix cells counted per field and per litre, and the panel Groups, which hold the members of a panel,
    e.g. "Supersaturation panel|-|Urine", are dropped in `3_GetLoincGroupsData`.)
  - Source: in `harmonisationTable.tsv`, the pairs with a `concept_id` and no `ignore_undecided` flag of one `group_concept_id`
    have more than one target unit (`target_unit`); every such
    pair in such a Group that has a target unit gets a row in
    `DATA/4_BuildHarmonisationTable/test_unit_loinc_group_unit_mismatch_warning.tsv`, an error while its `ignore` is
    `FALSE` (a qualitative pair, with no target unit, does not). In `targetTable.validation.md` the same check runs on all the concepts of a
    Group: ERROR when `group_source` = `lab2clean`, WARNING when `LOINC`.
  - Solution 1: they are the same quantity in different units; pick one unit in
    `harmonisedUnitOverwrite.tsv`.
  - Solution 2: one of the mappings is wrong (another quantity than the test); fix it in `mapping.tsv`.
  - Solution 3: the Group mixes quantities on purpose; set `ignore` to `TRUE` in
    `test_unit_loinc_group_unit_mismatch_warning.tsv`.

#### Value

- **Values mismatch**
  - Label: `KS` over 0.8 (DISAGREE) or 0.5 to 0.8 (WARNING) in the dashboard, or a shift of the median
    |`log10_D5`| of at least 0.3, a factor 2 (WARNING; judged only when the values of the pair and of the
    reference are above 0; highlighted under the KS); the thresholds are in `DATA/settings.yaml`; a row in
    `DATA/5_EvaluateHarmonisedData/ks_test_warning.tsv`, counted in the Warnings(total) of the dashboard.
  - Description: after the conversion, the values of a `MAPPED` test do not look like the values of the
    other `MAPPED` tests of the same concept or Group.
  - Source: in `evaluatedHarmonisedKantaAgregatedTable.tsv`, `KS` between `decile_value_harmonised` of the
    `MAPPED` pair and `reference_decile_value_harmonised` (the median deciles of the other `MAPPED` pairs of its
    LOINC Group, or concept, with the same `HARMONISED_UNIT`; the pairs that DISAGREE are left out of it,
    unless their DISAGREE is marked `ignore`).
  - Solution 1: the values are off by a factor (`log10_D5` near a whole number): the `UNIT` is wrong
    (`unitFix.tsv`) or the `CONVERSION` is wrong (`unitHarmonisation.tsv`).
  - Solution 2: the units convert but the test is another one (e.g. another specimen): fix the mapping in
    `mapping.tsv`.
  - Solution 3: no pair agrees with the others, or the labs report another unit: the `harmonised_unit` is
    wrong (`harmonisedUnitOverwrite.tsv`).
  - Solution 4: the difference is real and was reviewed (e.g. another population); set `ignore` to `TRUE` in
    `ks_test_warning.tsv`.
- **Reference ranges mismatch**
  - Label: `Range match` red in the dashboard (`range_match` under `range_match_pass` of
    `DATA/settings.yaml`); a row in `DATA/5_EvaluateHarmonisedData/range_test_warning.tsv` with `ignore` =
    `FALSE`.
  - Description: after the conversion, the reference ranges of a `MAPPED` test do not sit on the typical
    reference ranges of the other `MAPPED` tests of the same concept or Group. It makes the pair a
    `WARNING` in `harmonisation_values_status` (unless `ignore` is `TRUE`), counted in the Warnings(total) of
    the dashboard.
  - Source: in `evaluatedHarmonisedKantaAgregatedTable.tsv`, `range_match`, the share of the pair's
    records with a range whose `reference_range_harmonised_<bin>` is within `range_match_margin` of the
    reference range of the same bin (`reference_range_group_<bin>`), on the high limit, else on the low one
    (see `5_EvaluateHarmonisedData`). The ranges are medians of the lab limits of each side upstream
    (a side only when enough records have a limit on it).
  - Solution 1: the ranges are off by a factor (e.g. 100, 1000), usually with a values mismatch too: the
    `UNIT` is wrong (`unitFix.tsv`) or the `CONVERSION` is wrong (`unitHarmonisation.tsv`).
  - Solution 2: the test is another one (e.g. another specimen, a therapeutic range): fix the mapping in
    `mapping.tsv`.
  - Solution 3: the difference is in the ranges only (a low limit near 0, a one-sided range, other labs'
    limits) and was reviewed; set `ignore` to `TRUE` in `range_test_warning.tsv`.

The `harmonisation_values_status` column of `DATA/5_EvaluateHarmonisedData/evaluatedHarmonisedKantaAgregatedTable.tsv`,
and the Harmonised Values table of the dashboard, put each pair in the first row that applies: AGREE, WARNING,
DISAGREE, then the rows below. Only `MAPPED` pairs are compared. A compared pair is DISAGREE when its KS is
over 0.8 (**Values mismatch**), WARNING when its KS is 0.5 to 0.8 or its median is shifted (**Values
mismatch**) or its range test fails (**Reference ranges mismatch**, not ignored), and AGREE otherwise. (A pair with no values is counted under
**No value: fewer than 1000 values or 60 subjects** whatever its status.)

- **Error: values with missing units** ("Error" in red)
  - Label: the "Error: values with missing units" row of the dashboard.
  - Description: the test has values but was reported with no unit, so they cannot be converted.
  - Source: a `MAPPED` pair with no `UNIT` (and a concept that is not qualitative or a panel). A pair of a
    property whose values have no unit (pH, INR, specific gravity) is not an error: `4_BuildHarmonisationTable`
    converts it x1 to the target unit.
  - Solution: add a row to `unitFix.tsv` giving it the unit its values show.
#### Informative only

These rows of the dashboard are not errors. They count the pairs whose values are not compared, and
nothing needs to be done about them here (an unmapped test is handled by the **Mapping** entries above).

| Row of the dashboard (grey) | Pairs it holds |
|---|---|
| Not compared: only one pair per group | `MAPPED` pairs with fewer than 2 other `MAPPED` pairs with harmonised deciles and the same `HARMONISED_UNIT` in any LOINC Group of their concept, or in the concept itself when it is in no Group |
| No value: value ignored, is qualitative or panel | `MAPPED` pairs whose concept has `harmonised_unit_source` `isQualitative` or `panel` (no unit, so never compared; `no unit` in grey in the KS column) |
| No value: fewer than 1000 values or 60 subjects | pairs with fewer non-missing values (`n` × (1 − `value_missing_p` / 100)) than `n_records_no_value_threshold`, or fewer subjects than `n_subjects_no_value_threshold`, of `DATA/settings.yaml`, whatever their status. A pair above both always has its deciles: `1_BuildKantaAgregatedTable` stops otherwise (report it upstream) |
| Not mapped (MISSING, NOT-MAPPED, ERROR, UNDECIDED or IGNORE) | pairs whose `mapping_status` is not `MAPPED`: only `MAPPED` pairs are compared |

- Solution: none; this is only informative.

### Rerunning after an edit

Rerun the step that reads the edited file and every step after it (`6_TrackChanges` has nothing to run):

| Edited | Rerun from |
|---|---|
| `DATA/1_Input/0_KantaAgregatedData/` (new summaries) or the `1_Input` section of `DATA/settings.yaml` | `1_Input/1_BuildKantaAgregatedTable`, then `4_BuildHarmonisationTable`, 5 and 7 |
| a table of `2_Harmonisation`, or an `ignore` flag of a `_warning.tsv` of step 4 | `4_BuildHarmonisationTable`, then 5 and 7 |
| the `5_EvaluateHarmonisedData` section of `DATA/settings.yaml`, or an `ignore` flag of `ks_test_warning.tsv` or `range_test_warning.tsv` | `5_EvaluateHarmonisedData`, then 7 |
| a new OMOP vocabulary or lab2clean version | the steps of `3_Target` in order, then 4, 5 and 7 |
| `DATA/6_TrackChanges/TestCodeUnitChanges.tsv` or the `7_BuildDashboard` section of `DATA/settings.yaml` | `7_BuildDashboard` |
