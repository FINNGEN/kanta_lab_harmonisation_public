# 7_BuildDashboard

Builds a self-contained HTML dashboard of the evaluated harmonised summary data: an
overview of the mapping status and of how the values compare with their LOINC Group, and
an interactive table with one row per pair.

## Inputs

- `DATA/4_BuildHarmonisationTable/testname_unit_property_missmatch_warning.tsv`,
  `testname_property_shared_warning.tsv`, `test_unit_context_unit_missing_warning.tsv`,
  `test_unit_loinc_group_unit_mismatch_warning.tsv` and `testname_specimen_mismatch_warning.tsv` — to tell the
  warnings that are marked `ignore`.
- `DATA/2_Harmonisation/unitFix.tsv` — only to count the fixes (its rows).
- `DATA/settings.yaml` — the no-value thresholds (section `1_Input`) and the KS thresholds (section
  `5_EvaluateHarmonisedData`), for the Harmonised Values table; `github_url` (section `7_BuildDashboard`),
  the repository the Change Log column links to.
- `DATA/6_TrackChanges/TestCodeUnitChanges.tsv` — the commits that changed each pair, for the Change Log
  column. The step stops if a `TEST_NAME` + `MEASUREMENT_UNIT` is repeated in it.
- `DATA/5_EvaluateHarmonisedData/ks_test_warning.tsv` and `range_test_warning.tsv` — the KS and range
  warnings, for the `Warnings(total)` of the Harmonised Values table.
- `DATA/3_Target/4_BuildTargetTable/targetTable.tsv`, `DATA/3_Target/1_GetMeasurementOmopData/measurementOmopData.tsv`
  and `DATA/3_Target/2_GetHarmonisedUnitFromLab2Clean/loincSiConventionalConversion.tsv` — for the Target Data tab.

- `DATA/5_EvaluateHarmonisedData/evaluatedHarmonisedKantaAgregatedTable.tsv` — one row
  per `TEST_NAME` + `MEASUREMENT_UNIT` + `UNIT` pair (see `5_EvaluateHarmonisedData`).

## Outputs

In `DATA/7_BuildDashboard/`:

- `dashboard.html` — ignored by git, run the step to get it. One file with no external libraries or fonts: the data is inside
  the page, so it opens offline in a browser. Four tabs, in this order (Mapping Summary is the one shown when the page opens):
  - **Input Data**: the tables of `kantaAgregatedTable.summary.md` (Name Unit Value combinations,
    Units, Values, Reference Ranges, Test Outcomes, Test Pos/Neg), computed from the same pairs of the evaluated table.
  - **Target Data**: the tables of `targetTable.summary.md` and `targetTable.validation.md` (Concepts, Groups, Validations and the Groups with
    more than one `harmonised_unit`), computed from `targetTable.tsv`.
  - **Mapping Summary**:
    - *Fixed Units* — one row: the number of test+unit fixes (rows of `unitFix.tsv`), the number of
      test+unit combinations (pairs) fixed, i.e. whose
      `MEASUREMENT_UNIT` was changed to a different `UNIT` (of the mapped pairs), the number of
      records and the percentage of records.
    - *Harmonised test+unit* — by `mapping_status` (MAPPED, ERROR, which counts every
      `ERROR:<reason>`, NOT-MAPPED, MISSING, UNDECIDED, IGNORE): the warnings not ignored and, in brackets, the total (from the five warning tables of
      `4_BuildHarmonisationTable`), the number of test+unit
      combinations (pairs), the number of records and the percentage of records, and a
      total row.
    - *Errors* — only when there are ERROR pairs: one row per reason (`ERROR:MissingConceptId`,
      `ERROR:PropertyUnitMismatch`, `ERROR:SharedProperty`, `ERROR:MissingConversion`,
      `ERROR:LoincGroupUnitsMissmatch`, those that occur), with the number of pairs and records, the percentage of
      all the records, and a total row.
    - *Harmonised Values* — the KS and range warnings not ignored and, in brackets, the total
      (`ks_test_warning.tsv` and `range_test_warning.tsv`; a pair can have both), and one row per `harmonisation_values_status` of
      `evaluatedHarmonisedKantaAgregatedTable.tsv` (set by `5_EvaluateHarmonisedData`): the number of codes (pairs) and records, and the percentage of records,
      in this order (each pair in the first that applies, the rows add up to the total; only
      `MAPPED` pairs are compared):
      AGREE with their LOINC Group (KS under 0.5, |`log10_D5`| under 0.3, and the range match passes or is not
      tested); WARNING (KS from 0.5 to 0.8, both included, or the range match fails, or |`log10_D5`| from 0.3); DISAGREE (KS over 0.8); error: values with missing units (no `UNIT` and no `CONVERSION`; "Error" in red);
      not compared: only one pair
      per group (fewer than 2 other `MAPPED` pairs in its LOINC Group or concept; grey row); no value: value ignored, is qualitative or panel (the concept's `harmonised_unit_source` is
      `isQualitative` or `panel`; grey row); no value (fewer than `n_records_no_value_threshold` values or `n_subjects_no_value_threshold` subjects; grey row);
      not mapped (`MISSING`, `NOT-MAPPED`, `ERROR`, `UNDECIDED` or `IGNORE`; grey row). A pair with no values is
      counted there first, whatever its status. In the KS column of the Mapping Table a `MAPPED` pair
      whose concept has no target unit shows `no unit` in grey.
    - *Status per volume* — a horizontal bar per stratum of records (`n` over 5,000, 1,000 to 5,000, 500
      to 1,000, 100 to 500; pairs with 100 records or fewer are not shown), with the number of pairs of
      each status on one shared scale: dark green `MAPPED` and AGREE, light green `MAPPED` with
      no values to compare (no reference, qualitative or panel, or too few values), yellow `MAPPED` and
      WARNING, red an `ERROR:<reason>` mapping, DISAGREE or values with missing units, grey `NOT-MAPPED`,
      `MISSING` or `UNDECIDED`, and dark grey `IGNORE`, at the end of the bar. A second plot below, under the same
      legend, shows each stratum's records (events) by status as a percentage of all records, on one shared scale.
  - **Mapping Table**: one row per pair, in this order. Columns in a grey background are grouped:
    - `Status`: `mapping_status` and, below it in the same cell, the harmonised values status of the pair
      (its row of the *Harmonised Values* table, with the same colour; a second filter under the header
      selects it).
    - Grey: `Group Concept ID` (the reference LOINC Group of the pair, or the first Group of its concept;
      empty when the concept is in no Group) with `(<n>/<index>)` below it: the number of OMOP concepts of
      the Group that have a `MAPPED` pair and the index of the concept of the pair among them (sorted by
      concept id), and `Group Name`.
    - `OMOP Concept` (id) with `(<n>/<index>)` below it: the number of `MAPPED` pairs mapped to that
      concept and the index of the pair among them (in the order of the table, largest `N records` first),
      `OMOP Name` (with ` (panel)` added when the concept is a panel), `Harm. Unit` (the target unit of the
      concept, `target_unit` of the harmonisation table: `harmonisedUnitOverwrite.tsv` or `targetTable.tsv`;
      empty for a qualitative concept or a panel) and the quantity (`has_property`).
    - Grey: `Unit change` (`MEASUREMENT_UNIT->UNIT`, only when the two differ and the pair is mapped),
      `TestCode[Unit]` (`TEST_NAME[UNIT]`, the unit after the fix; `TEST_NAME[MEASUREMENT_UNIT]` for a
      `MISSING` pair, which has no `UNIT`), `N records`, bars with the share of records by unit source, by
      test outcome (`test_outcome`), by pos/neg (`test_pos_neg`) and by value source (hover a bar for a small
      table with `pRecords` and `nRecords`: approximate for the sources, exact for the outcome and pos/neg; in
      the outcome and pos/neg bars each label has its own colour and grey is the records with none), the
      deciles of the measurement value and the reference range (`reference_range_<bin>`, one demographic
      bin per line, e.g. `AF[117,155]`).
    - The value unit harmonisation (the conversion factor, and below it the harmonised unit only when
      `HARMONISED_UNIT` is not the `UNIT`), the harmonised deciles with the deciles of the reference below
      them (followed by the number of pairs they come from, e.g. `(36)`), `KS` with `KS_mlp` in brackets
      (green under 0.5, yellow up to 0.8, red above) and `log10_D5` below it (yellow when the median is
      shifted, `log10_D5_warning`), in one column (the filter and
      the sort of the column are those of `KS`), then `Reference range harmonised`
      (`reference_range_harmonised_<bin>`) and `Reference range group` (`reference_range_group_<bin>`,
      followed by the number of pairs it comes from, `reference_range_group_n_<bin>`, e.g.
      `AF[117,155](8)`), one demographic bin per line, and `Range match` (`range_match`, green from
      `range_match_pass` of `settings.yaml` on, red under it, with `range_match_n_records` below it; the
      filter and the sort are those of `range_match`).
    - Grey: the warning messages and the Change Log (the commits that changed the pair, from
      `TestCodeUnitChanges.tsv`, each a link to the commit on GitHub, and `#<issue>` a link to the issue).

    The columns have fixed, narrow widths. Click a header to sort; every column has a filter: text matches
    anywhere (case insensitive), numeric columns take `>0.5`, `<=2`, `=0.3` or a range `0.2..0.5`, and the
    status is a list. The table starts sorted by `N records`, largest first, and shows 25 to 250 rows per page.
- `log.txt` — run log.

The number of subjects is not in the aggregated data, so it is not in the dashboard.

## URL parameters

The URL sets the starting view of the dashboard, e.g.
`dashboard.html?tab=mappingtable&status=mapped&testcodeunit=p-krea`:

- `tab` — `inputdata`, `targetdata`, `mappingsummary` or `mappingtable` (also `input`, `target`,
  `summary`, `table`). Without it the page opens on Mapping Summary.
- one parameter per column of the Mapping Table, to filter it. The name is the column label or key without
  spaces and symbols, in any case (`status`, `groupconceptid`, `groupname`, `omopconcept`, `omopname`, `quantity`, `unitchange`,
  `testcodeunit`, `nrecords`, `ks`, ...), and the value is what would be typed in the filter box of the column
  (text matches anywhere, `|` separates alternatives, e.g. `testcodeunit=-neut|-mono`, and a value written `/.../` is a case
  insensitive regular expression, e.g. `testcodeunit=/^(-neut|-mono)\[/` for exactly those tests; numeric columns take `>0.5`, `<=2`, `=0.3` or `0.2..0.5`; `status` is not case
  sensitive). Several parameters combine.

The URL is only read when the page opens; changing a tab or a filter in the page does not update it. The
query string works when the file is opened from disk or from a web server that keeps it.

## Action

`scripts/buildDashboard.R`:

1. Reads the evaluated table and `scripts/dashboardTemplate.html`.
2. Builds the two summary tables as HTML. The KS thresholds `ksAgree` (0.5) and
   `ksDisagree` (0.8) are read from `DATA/settings.yaml`, and the same values colour the
   `KS` of the table.
3. Builds the data of the table: the columns of values as JSON (compact; the missing
   values are `null`).
4. Writes `dashboard.html`: the template with the tables and the JSON filled in. The
   page is plain HTML, CSS and JavaScript, with no libraries.

## Env vars

None required.

## How to run

```
./SCRIPTS/7_BuildDashboard/run.sh <PATH_TO_DATA> --env <ENV_NAME>
```
