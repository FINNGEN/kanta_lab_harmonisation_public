# 1_BuildKantaAgregatedTable

Combines the Kanta summary tables (`0_KantaAgregatedData`) into one table,
`KantaAgregatedTable`: one row per `TEST_NAME` + `MEASUREMENT_UNIT` pair and decile, with the
share of records by unit source and value source.

## Inputs

From `DATA/1_Input/0_KantaAgregatedData/` (produced outside this repo by
`summarizePreprocessKantaData`, each keyed by `TEST_NAME` + `MEASUREMENT_UNIT`):

- `summaryTest.tsv` — `n_records` per pair.
- `summaryUnitSource.tsv` — `n_records` per pair and `unit_source` (`Source`;
  `Extracted`, read from the free text; `PrimaryInjection`).
- `summaryValuesSource.tsv` — `n_records` per pair and `value_source`
  (`Source` / `Extracted` / `QCOut`).
- `summaryValues.tsv` — `decile_MEASUREMENT_VALUE` per pair and `decile`
  (0.1 to 0.9).

- `summaryReference.tsv` — `REFERENCE_RANGE_LOW_MEDIAN` and `REFERENCE_RANGE_HIGH_MEDIAN` per pair and
  `DEMOGRAPHICS_BIN` (the median of the limits of each side), each side with its `n_records_<side>` and
  `n_subjects_<side>`; a side with no limit is empty.
- `summaryOutcomes.tsv` — `n_TEST_OUTCOME` per pair and `TEST_OUTCOME`.
- `summaryPosNeg.tsv` — `n_POS_NEG` per pair and `POS_NEG` (`POS`, `NEG`, `ABOVE`, `BELOW`: records whose
  result text reads as positive, negative, above or below a limit).
- `upstreamSettings.yaml` — the settings upstream built the summaries with (not read by the step).

`DATA/settings.yaml` (section `1_Input`) — `n_records_no_value_threshold` and `n_subjects_no_value_threshold`, the numbers of values and of subjects from which a pair must have its deciles.

## Outputs

In `DATA/1_Input/1_BuildKantaAgregatedTable/`:

- `kantaAgregatedTable.tsv` — one row per `TEST_NAME` + `MEASUREMENT_UNIT` pair and decile:
  - `TEST_NAME`, `MEASUREMENT_UNIT` (empty when no unit is recorded).
  - `n` — total records of the pair, repeated on every decile row.
  - `n_subjects` — subjects of the pair (`summaryTest.tsv`), repeated on every decile row.
  - `unit_source_extracted_injection_na_p` — `[source%,extracted%,injection%,na%]`.
  - `reference_range_AF`, `reference_range_AM`, `reference_range_MF`, `reference_range_MM` — the
    reference range of each demographic bin, one column per bin, as `[low,high]` (e.g. `[0,1.09]`). Bins
    are abbreviated: `Adult-Female` AF, `Adult-Male` AM, `Minor-Female` MF, `Minor-Male` MM. An unknown
    bound is left empty (`[,21]`); the column is empty when the pair has no reference range in the bin.
  - `reference_range_n_AF`, `reference_range_n_AM`, `reference_range_n_MF`, `reference_range_n_MM` — the
    number of records the range of the bin comes from (the larger of `n_records_low` and `n_records_high` of
    `summaryReference.tsv`).
  - `test_outcome` — the number of records of each test outcome, `<outcome>[n]`, joined with `;` in the
    order `N`, `A`, `AA`, `L`, `LL`, `H`, `HH`, `POS`, `NEG`, `IND`, `I` and then any other outcome
    alphabetically (e.g. `N[94];A[37]`); empty when the pair has no test outcome.
  - `test_pos_neg` — the same for `summaryPosNeg.tsv`: `<label>[n]` in the order `POS`, `NEG`, `ABOVE`,
    `BELOW` (e.g. `NEG[120];POS[8]`); empty when the pair has none.
  - `value_missing_p` — percent of the pair's records with no value.
  - `value_source_extracted_qcout_na_p` — `[source%,extracted%,qcout%,na%]`.
  - `decile` — 0.1 to 0.9; empty for pairs with no deciles.
  - `decile_value` — the value at that decile; empty for pairs with no deciles.
- `kantaAgregatedTable.validation.md` — the validation of the input tables: a summary per table
  (`SUCCESS`, `WARNING`, `ERROR`, and an `ALL` row) and one row per test with its result, the number of
  failing rows and examples.
- `kantaAgregatedTable.summary.md` — a markdown report on `kantaAgregatedTable.tsv`, one
  row per `TEST_NAME` + `MEASUREMENT_UNIT` pair, with `n rows`, `% rows`,
  `n records` and `% rec` in every table and a total row. Five sections:
  - `# Name Unit Value combinations` — one row per combination of the three
    facts about a pair (has a name, has a recorded unit, has a value). Name is
    always `X`, because the step drops the pairs whose `TEST_NAME` is the text
    `NA`. A pair has a value when `value_missing_p` is under 100.
  - `# Units` — one row per unit source (`Source`, `Extracted`,
    `PrimaryInjection`, and an empty source for the rest).
  - `# Values` — one row per value source (`Source`, `Extracted`, `QCOut`, and an empty source for the rest).
  - `# Reference Ranges` — one row per combination of bins (`AF`, `AM`, `MF`,
    `MM`) with a range (a non-empty `reference_range_<bin>`); the row with no bin has no range.
  - `# Test Outcomes` — one row per combination of the outcomes present in `test_outcome`, one column
    per outcome; the row with no outcome has no test outcome.
  - `# Test Pos/Neg` — the same for `test_pos_neg`.

  In the source tables a pair counts as a row of a source when some of its
  records come from it, so `% rows` does not add up to 100%; `n records` is
  `n` times the share, summed over pairs, and is approximate (shares are
  rounded to 2 decimals).
- `kantaAgregatedTable.log.txt` — run log.

## Action

`scripts/validateKantaAgregatedData.R` runs first and validates the six input tables. A failing test is an
ERROR, or a WARNING when it does not break the table; the step stops (and does not build the table) when
any test is an ERROR.

| Table | Tests |
|---|---|
| all seven | The columns are the expected ones, in order; `TEST_NAME` has a value; the key (`TEST_NAME` + `MEASUREMENT_UNIT`, plus `unit_source`, `value_source`, `decile`, `DEMOGRAPHICS_BIN`, `TEST_OUTCOME` or `POS_NEG`) is unique; the counts (`n_records`, `n_subjects`, `n_TEST_OUTCOME`, `n_POS_NEG`, and in `summaryReference.tsv` those of each side, when given) are whole numbers above 0; `n_subjects` is above 5 (small counts are removed upstream); `n_records` (or `n_TEST_OUTCOME`, `n_POS_NEG`) is at least `n_subjects`; every pair is in `summaryTest.tsv` |
| `summaryUnitSource.tsv` | `unit_source` is `Source`, `Extracted` or `PrimaryInjection`; the `n_records` of a pair add up to no more than its `n_records` in `summaryTest.tsv` (rows with few subjects are removed, so they can add up to less) |
| `summaryValuesSource.tsv` | `value_source` is `Source`, `Extracted` or `QCOut`; the same sum test |
| `summaryValues.tsv` | `decile_MEASUREMENT_VALUE` is a number; `decile` is 0.1 to 0.9; every pair has the 9 deciles; the deciles of a pair do not decrease; every pair with at least `n_records_no_value_threshold` values (the records of `summaryValuesSource.tsv`) and `n_subjects_no_value_threshold` subjects (`summaryTest.tsv`) has its deciles |
| `summaryReference.tsv` | `REFERENCE_RANGE_LOW_MEDIAN` and `REFERENCE_RANGE_HIGH_MEDIAN` are numbers; `DEMOGRAPHICS_BIN` is `Adult-Female`, `Adult-Male`, `Minor-Female` or `Minor-Male`; the counts of a side are given exactly when its limit is; a row has a low or a high limit; WARNING if the low limit is above the high one |
| `summaryPosNeg.tsv` | `POS_NEG` is `POS`, `NEG`, `ABOVE` or `BELOW` |

`scripts/buildKantaAgregatedTable.R`:

1. Drops pairs whose `TEST_NAME` is the literal text `NA` (the upstream's
   stringified missing value; lowercase `na` is a real code and is kept) and
   logs how many.
2. Takes `n` from `summaryTest.tsv`, the denominator of every percentage.
3. Widens `summaryUnitSource.tsv` and `summaryValuesSource.tsv` to one column
   per label. The `na` share is `n` minus every labeled count, so a pair absent
   from a table reads 100% `na`.
4. Percentages are `100 * records / n`, rounded to 2 decimals without trailing
   zeros.
5. Widens `summaryReference.tsv` to one `reference_range_<bin>` column per demographic bin
   (bounds rounded like the percentages), and `summaryOutcomes.tsv` and `summaryPosNeg.tsv` to one
   `test_outcome` and one `test_pos_neg` string per pair.
6. Left-joins the long `summaryValues.tsv` deciles. Pairs with no deciles keep
   one row with empty `decile` and `decile_value`.

`scripts/summariseKantaAgregatedTable.R` reads `kantaAgregatedTable.tsv` back, takes
one row per pair (the file has one row per decile, with the pair's `n`
repeated), and writes `kantaAgregatedTable.summary.md`.

## Env vars

None required.

## How to run

```
./SCRIPTS/1_Input/1_BuildKantaAgregatedTable/run.sh <PATH_TO_DATA> --env <ENV_NAME>
```
