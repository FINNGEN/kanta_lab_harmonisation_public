# 5_EvaluateHarmonisedData

Harmonises the Kanta aggregated table, then tests whether the harmonised values of each
`TEST_NAME` + `MEASUREMENT_UNIT` pair agree with the other pairs of the same LOINC Group, comparing
their deciles (KS) and their reference ranges (range test). Two scripts, run one after the other: first the harmonisation, then the evaluation.

## Inputs

From `DATA/`:

- `1_Input/1_BuildKantaAgregatedTable/kantaAgregatedTable.tsv` — one row per `TEST_NAME` +
  `MEASUREMENT_UNIT` pair and decile (see `1_Input/1_BuildKantaAgregatedTable`). Its `MEASUREMENT_UNIT` is
  read as the `MEASUREMENT_UNIT` of the harmonisation table.
- `4_BuildHarmonisationTable/harmonisationTable.tsv` — see `4_BuildHarmonisationTable`.
- `settings.yaml` — the no-value thresholds (section `1_Input`), the KS thresholds `ks_agree_threshold` and
  `ks_disagree_threshold`, the shift of the median `log10_d5_warning_threshold`, and the thresholds of the
  range test `range_match_margin`, `range_match_pass`, `range_min_records` and `range_min_coverage`
  (section `5_EvaluateHarmonisedData`).

## Outputs

In `DATA/5_EvaluateHarmonisedData/`:

- `harmonisedKantaAgregatedTable.tsv` — an intermediary table, ignored by git (everything in it is in
  `evaluatedHarmonisedKantaAgregatedTable.tsv`; run the step to get it). `kantaAgregatedTable.tsv` (same rows, same columns, with
  `MEASUREMENT_UNIT` called `MEASUREMENT_UNIT`) followed by the columns of the harmonisation table.
  `mapping_status` is the first column. The others: `UNIT` (the unit after the fix, right after
  `MEASUREMENT_UNIT`), `unit_fix_reasoning`, `ignore_undecided_reason`, `concept_id`, the concept columns
  (`concept_code`, `concept_name`, `vocabulary_id`, `is_panel`, `has_component`, `has_property`), the LOINC
  Groups, `HARMONISED_UNIT`, `CONVERSION` and `mapping_warning_messages`. The new column
  `decile_value_harmonised` sits right after `decile_value`, followed by `reference_range_harmonised_AF`,
  `_AM`, `_MF`, `_MM`. A pair that is not in the harmonisation table
  keeps its rows with `mapping_status` `MISSING` and the other harmonisation columns empty.
- The rows are sorted by `n` from largest to smallest (then `TEST_NAME`, `MEASUREMENT_UNIT` and
  `decile`, so the rows of a pair stay together).

- `evaluatedHarmonisedKantaAgregatedTable.tsv` — one row per `TEST_NAME` +
  `MEASUREMENT_UNIT` + `UNIT`, with the columns of `harmonisedKantaAgregatedTable.tsv`
  except `decile`, with `mapping_status` as the first column (`MISSING` for a pair that is not in the
  harmonisation table), and:
  - `decile_value`, `decile_value_harmonised` — the 9 deciles as text, e.g.
    `[ 1.08, 1.11, 1.13, 1.14, 1.16, 1.17, 1.19, 1.2, 1.23 ]` (3 significant digits;
    empty if the pair has no complete deciles).
  - `reference_decile_value_harmonised` — the deciles of the reference (see Action), in the
    same text format, right after `decile_value_harmonised`; empty if the pair is not tested.
  - `reference_range_harmonised_AF`, `_AM`, `_MF`, `_MM` — the reference range of each demographic bin
    (`reference_range_<bin>` of the input) with the `CONVERSION` applied to both bounds, `[low,high]` with
    3 significant digits (an unknown bound left empty); empty without a `CONVERSION` or a range in the bin.
  - `reference_range_group_AF`, `_AM`, `_MF`, `_MM` — the reference range of the reference of the pair
    for each bin (see Action), in the same format, and `reference_range_group_n_AF`, `_AM`, `_MF`, `_MM`
    the number of pairs of the reference with a range in that bin; empty if the pair is not tested.
  - `range_match` — the range test (see Action): the share of the pair's records with a reference range
    whose harmonised range of each bin is near the reference range of the same bin of its reference;
    `range_match_n_records` — the records of the bins compared. Empty `range_match` when the pair is not tested or has too few records
    with a range.
  - `harmonisation_values_status` — second column, right after `mapping_status`: the row of the Harmonised
    Values table of the dashboard the pair falls in, the first that applies: `DISAGREE` (KS over 0.8),
    `WARNING` (KS 0.5 to 0.8, or the median shifted, `log10_D5_warning`, or the range test fails), `AGREE`
    (KS under 0.5, no shift of the median, and the range test passes or is not done; a failed range test marked `ignore` = `TRUE` in `range_test_warning.tsv` counts as passing), `Error: values with missing units` (no `UNIT` and no `CONVERSION`: a pair of a property whose values have no unit, e.g. pH, is converted with no `UNIT`, see `4_BuildHarmonisationTable`), `Not compared: only one pair per group`, `No value: value ignored, is qualitative or
    panel` (`target_unit_source` is `isQualitative` or `panel`), `No value: fewer than 1000
    values or 60 subjects` (checked first, whatever the status) and `Not mapped (MISSING, NOT-MAPPED, ERROR, UNDECIDED or IGNORE)`
    (any pair that is not `MAPPED`). A `MAPPED` pair with a `UNIT` always has a `CONVERSION` (otherwise step 4 makes it `ERROR:MissingConversion`); and a pair with enough values and subjects always has its deciles (`1_BuildKantaAgregatedTable` stops otherwise); the step stops if either does not. The errors and the not-compared rows apply to `MAPPED` pairs only.
  - `KS` — the Kolmogorov-Smirnov statistic between the pair and its reference.
  - `KS_mlp` — `-log10` of the KS p-value (capped at 300).
  - `log10_D5` — `log10(decile 5 of the pair / decile 5 of the reference)`; positive
    when the pair is higher. Empty if either median is not above 0.
  - `log10_D5_warning` — `TRUE` when |`log10_D5`| is at least `log10_d5_warning_threshold` (0.3, a factor
    2): a KS `WARNING` even when the KS is under 0.5. Judged only when decile 1 of the pair and of the
    reference are above 0 (empty otherwise): near or below 0, e.g. base excess, the ratio of the medians
    means nothing.
  - `in_reference` — `TRUE` if the pair is `MAPPED`, has harmonised deciles and does not DISAGREE (or
    its DISAGREE is marked `ignore`), so it is part of the reference of the other pairs of its Groups (or
    concept) with the same `HARMONISED_UNIT`.
  - `reference_type` (`LOINC Group` or `concept_id`), `reference_group_concept_id` (empty
    for `concept_id`) and `n_reference_pairs` — where the reference came from and how many
    pairs it has.
- The rows are sorted by `n` from largest to smallest.
- `ks_test_warning.tsv` — one row per pair whose KS alone is a `WARNING` (0.5 to 0.8, or the median
  shifted: `log10_D5_warning`) or `DISAGREE` (over 0.8), whatever its range test: `TEST_NAME`, `MEASUREMENT_UNIT`, `harmonisation_values_status` (that KS
  level), `KS`, `log10_D5`, `reference` (the
  `group_concept_id` of the reference, or `concept_id`) and `ignore`, set to `TRUE` by hand when the difference
  was reviewed and accepted. The file is brought up to date, not rewritten: a new warning is added with
  `ignore` = `FALSE`, a warning that is gone is removed, and a warning already there (same pair and status)
  keeps its `ignore`.
- `range_test_warning.tsv` — one row per pair whose range test fails (`range_match` under
  `range_match_pass`): `TEST_NAME`, `MEASUREMENT_UNIT`, `range_match`, `range_match_n_records`,
  `reference_range_harmonised` and `reference_range_group` (the bins joined with `;`, e.g.
  `AF[117,155];AM[134,167]`), `reference` (the `group_concept_id` of the reference, or `concept_id`) and
  `ignore`, set to `TRUE` by hand when the difference was reviewed and accepted. Brought up to date like
  `ks_test_warning.tsv`: a pair already there keeps its `ignore`.
- `log.txt` — run log.

## Action

### 1. Harmonise: `scripts/harmoniseKantaAgregatedTable.R`

`scripts/harmoniseKantaAgregatedTable.R`:

1. Renames `MEASUREMENT_UNIT` to `MEASUREMENT_UNIT` and left-joins the harmonisation table on
   `TEST_NAME` + `MEASUREMENT_UNIT`, the key of both tables (unique in the harmonisation table, so every
   pair joins once). Logs how many pairs are not in the table.
2. Sets `decile_value_harmonised` to `decile_value` with the `CONVERSION` applied: a factor is multiplied, a
   formula in `X` (e.g. `0.703*X+0`) is evaluated with `X` the value. Only numbers, `X` and `+ - * / ( )`
   are evaluated. Without a `CONVERSION`, or without a `decile_value`, it is empty. The log counts the
   decile values harmonised and those left without a `CONVERSION`.
3. Sets `reference_range_harmonised_<bin>` to `reference_range_<bin>` with the same `CONVERSION` applied
   to the low and the high bound.

A pair is joined on the unit as it arrives, `MEASUREMENT_UNIT`, not on the fixed `UNIT`; a Kanta pair whose
unit was already fixed upstream is not in the table by that key.

### 2. Evaluate: `scripts/evaluateHarmonisedKantaAgregatedTable.R`

The evaluation reads `harmonisedKantaAgregatedTable.tsv`, written by the first script, and writes
`evaluatedHarmonisedKantaAgregatedTable.tsv`.

`scripts/evaluateHarmonisedKantaAgregatedTable.R`:

1. Collapses the table to one row per pair, with the deciles of `decile_value` and
   `decile_value_harmonised` as columns.
2. Builds the reference of each pair that has the 9 harmonised deciles and at least
   `n_records_no_value_threshold` values (`n` times the share of records with a value) and
   `n_subjects_no_value_threshold` subjects (`DATA/settings.yaml`). A pair with fewer values or subjects
   counts as having no values: it is neither tested nor part of a reference. The reference is the LOINC
   Group of the concept: all the pairs in it. A concept can be in several Groups, tried
   in the order of `group_concept_id` (the most specific first): the first Group with at
   least 2 **other** pairs whose `mapping_status` is `MAPPED` (not `ERROR:<reason>`, `NOT-MAPPED`,
   `UNDECIDED` or `IGNORE`) is the reference. If the concept is in no LOINC Group, the reference
   is the concept: all the pairs with the same `concept_id`, with the same condition.
   Only the pairs with the same `HARMONISED_UNIT` as the tested pair are in the reference.
   The pair itself is never in its reference, so a large pair cannot
   agree with itself. A pair that DISAGREEs (KS over 0.8) is left out of the references of the others,
   so a known wrong pair does not shift them; every pair is then tested again, until the pairs left out no
   longer change (at most 5 passes, logged). A pair left out is still tested against the others, and a
   DISAGREE marked `ignore` = `TRUE` in `ks_test_warning.tsv` stays in the references. Only the `MAPPED` pairs are tested, each against the other `MAPPED`
   pairs; a pair that is not `MAPPED` (`MISSING`, `NOT-MAPPED`, `ERROR:<reason>`, `UNDECIDED`, `IGNORE`) is not
   tested. For each decile the reference is the
   median of the harmonised deciles of those pairs, weighted by `sqrt(n values)`. The reference range
   of each demographic bin (`reference_range_group_<bin>`) is, for the low and for the high bound, the
   median of the harmonised bounds of the same pairs, with the same weights, over the pairs that have
   a range in the bin (`reference_range_group_n_<bin>` of them); an unknown bound is left out. It is
   shown, not tested.
   The range test compares each harmonised range of the pair with the reference range of the same bin
   (`reference_range_group_<bin>`). A bound at or below 0 is unknown, and a range of the pair is dropped
   when its low is not under its high. A bin is compared on its high limit when the pair and the
   reference both know it, otherwise on its low limit when both know it (the low limits are less
   reliable), and not compared when neither is known on both sides; it matches when the limits are
   within a factor `range_match_margin`. `range_match` is the share of the records of the compared bins
   (`reference_range_n_<bin>`) that are in a matching bin; it passes from `range_match_pass` on. It is
   computed only when the compared bins hold at least `range_min_records` records and at least
   `range_min_coverage` of the pair's records. A failed
   range test makes a pair `WARNING` in `harmonisation_values_status` (unless its row in
   `range_test_warning.tsv` has `ignore` = `TRUE`).
3. `KS`: each set of deciles is a step CDF (at a value, the highest decile level at or
   below it; 0 below the lowest decile). `KS` is the largest gap between the CDFs over
   the decile values of both, as in the earlier `labDataSummary.R`. As the levels stop
   at 0.9, `KS` is at most 0.9. The p-value is the asymptotic KS one, with the pair's
   n values and the sum of the reference pairs'. `log10_D5` is the shift of the median.
4. A pair with no `HARMONISED_UNIT` (a qualitative concept, a panel, or a concept with no target
   unit) is neither tested nor part of a reference.
5. A pair with no harmonised deciles (no `CONVERSION`), or whose Groups (or concept, when
   there is no Group) have fewer than 2 other `MAPPED` pairs, is not tested: `KS`, `KS_mlp` and `log10_D5` are empty.
   The log counts the pairs tested, by type of reference, and not tested.

A pair is only tested if its `TEST_NAME` + `MEASUREMENT_UNIT` is in the harmonisation
table (the first script of this step).

## Env vars

None required.

## How to run

```
./SCRIPTS/5_EvaluateHarmonisedData/run.sh <PATH_TO_DATA> --env <ENV_NAME>
```
