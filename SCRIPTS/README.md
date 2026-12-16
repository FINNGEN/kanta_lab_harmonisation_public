# SCRIPTS

The steps of the pipeline, one folder per step (or block of steps), in the order they run. Each folder has its own
`README.md` with its inputs, outputs, checks and how to run it. Every step runs as
`./SCRIPTS/<step>/run.sh <PATH_TO_DATA> --env <ENV_NAME>` and writes to `DATA/<step>/`.

## 1_Input

The source values to map: one row per `TEST_NAME [MEASUREMENT_UNIT]` pair of Kanta, with the number of
records, where the unit and the value came from, the reference ranges, the test outcomes and the deciles of
the values.

## 2_Harmonisation

Hand-edited tables, the only place where the mapping is decided (besides the `ignore` flags of the five warning
tables of `4_BuildHarmonisationTable` and of `ks_test_warning.tsv` and `range_test_warning.tsv` of
`5_EvaluateHarmonisedData`):

- `unitFix.tsv` — the `MEASUREMENT_UNIT` may be wrong or missing; this table gives the corrected `UNIT`
  of a `TEST_NAME [MEASUREMENT_UNIT]` pair.
- `mapping.tsv` — maps each `TEST_NAME [UNIT]` to a `concept_id` (`0` when not mapped yet), with an
  `ignore_undecided` flag (`UNDECIDED` or `IGNORE`) and its `ignore_undecided_reason` for a pair left undecided
  or ignored by hand.
- `unitHarmonisation.tsv` — how a `UNIT` converts to the `harmonised_unit` (`CONVERSION`, a factor or a
  formula in `X`). A rule holds for a LOINC property (`context` = `has_property`) or for one concept
  (`context` = `concept_id`, which wins).
- `harmonisedUnitOverwrite.tsv` — the target unit of a concept, where the one of `3_Target` is missing, wrong
  or not wanted; it wins over it.
- `specimenSystems.tsv` — the `has_system` values of the concepts a prefix of a `TEST_NAME` (`b`, `p`, `u`, ...) can
  map to; it feeds the specimen check of step 4.

## 3_Target

`concept_id [harmonised_unit]`: every standard OMOP `Measurement` concept with its LOINC axes, its LOINC
Groups and the unit its values are harmonised to. It is built only from the source data, and never edited:

- the OMOP vocabulary (concepts, LOINC axes, LOINC Groups);
- lab2clean (the reference unit of each LOINC code and the LOINC Group it assigns; both sides of a mass-molar
  pair, e.g. IgA in `mg/L` and in `umol/L`, are targets, and the mapping decides);
- our rules: a panel and a `Presence or Threshold` (qualitative) concept have no unit.

## 4_BuildHarmonisationTable

Validates the `2_Harmonisation` tables against the target and joins them into one table, one row per
`TEST_NAME [MEASUREMENT_UNIT]`, with a `mapping_status` (`MAPPED`, `ERROR:<reason>`, `NOT-MAPPED`, `UNDECIDED`, `IGNORE`)
and the warnings of each pair.

## 5_EvaluateHarmonisedData

Applies the conversion to the Kanta deciles and reference ranges, and compares each pair with the other
pairs of its LOINC Group (or concept) in the same unit: the deciles (Kolmogorov-Smirnov, ratio of medians)
and the reference ranges (range test), combined in `harmonisation_values_status`.

## 6_TrackChanges

`TestCodeUnitChanges.tsv`: for every `TEST_NAME[MEASUREMENT_UNIT]` pair, the commits that changed its
harmonisation (`#<issue>:<commit>` when made for a GitHub issue). The details of each change are in the body
of its commit. It has nothing to run: the table is updated when committing (`.claude/skills/commit`).

## 7_BuildDashboard

Shows the result as an HTML page to review the pairs, with the Change Log of each pair linked to GitHub.

## Batch_AgentMapping

Maps many pairs at once, as a first suggestion (the **map** action in bulk): groups similar codes, has an LLM guess
the LOINC name of each pair, searches it in Hecate and has the LLM choose a concept, with the reason and a
confidence. Not part of the run order of the pipeline: its result is a table of proposals under
`DATA/Batch_AgentMapping/`. See [`Batch_AgentMapping/README.md`](Batch_AgentMapping/README.md).
