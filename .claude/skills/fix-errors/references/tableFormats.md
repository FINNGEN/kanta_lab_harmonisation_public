# Writing the rows of the tables (step 4)

The hand-edited tables are in `DATA/2_Harmonisation/` (`SCRIPTS/2_Harmonisation/README.md` describes their
columns). Tab separated, empty for a missing value, never `NA`.

| Table | Columns | A correct new row |
|---|---|---|
| `unitFix.tsv` | `TEST_NAME`, `MEASUREMENT_UNIT`, `UNIT`, `unit_fix_reasoning`, `INJECTION_NOTES` | `UNIT` differs from `MEASUREMENT_UNIT`; the `TEST_NAME` + `MEASUREMENT_UNIT` is not in `mapping.tsv`; the `TEST_NAME` + `UNIT` is (otherwise the fix is unused); say why in `unit_fix_reasoning` |
| `mapping.tsv` | `TEST_NAME`, `UNIT`, `concept_id`, `ignore_mapping_reason`, `APPROVED` | `TEST_NAME` + `UNIT` unique; `APPROVED` = `TRUE` for every scenario that maps; an Ignore mapping has an `ignore_mapping_reason` (reuse an existing one when it fits: `cut -f4 DATA/2_Harmonisation/mapping.tsv \| sort \| uniq -c`) and `APPROVED` = `FALSE` |
| `unitHarmonisation.tsv` | `context`, `UNIT`, `HARMONISED_UNIT`, `CONVERSION`, `VALIDATION_MESSAGES` | `context` is a `has_property` (all its concepts) or a `concept_id` (only that one, wins); `HARMONISED_UNIT` exactly as in `targetTable.tsv` (e.g. `g/L`); `CONVERSION` a number or a formula in `X` (e.g. `0.001`, `703*X+0`) |
| `harmonisedUnitOverwrite.tsv` | `concept_id`, `harmonised_unit`, `note` | one row per concept; `note` says why; add the conversions to the new unit |
| a `_warning.tsv` (Ignore warning) | its key columns, `message`, `ignore` | only the `ignore` column changes, `FALSE` -> `TRUE`, on the row of the pair; never add or delete rows (the step writes them) |

## Editing safely

- Some tables have empty last columns, and `unitFix.tsv` has no final newline: add a newline before a new row
  when the file does not end with one (`tail -c1 <file> | xxd -p` is `0a` when it does).
- Change a column with `awk -F'\t' 'BEGIN{OFS="\t"} ... {print}' <file> > <scratch>` and copy the scratch file
  back; add rows with `printf '...\t...\n' >> <file>` (one call per row, not a shell loop that splits words).
- Check every row has as many columns as the header before the rerun:
  `awk -F'\t' 'FNR==1{n=NF} NF!=n{print FILENAME": "FNR}' DATA/2_Harmonisation/*.tsv`
- Read the `git diff` of each edited table.

## Rerun (in the worktree)

| Edited | Rerun |
|---|---|
| a table of `2_Harmonisation`, or an `ignore` of a step 4 `_warning.tsv` | `4_BuildHarmonisationTable`, then 5 and 7 |
| an `ignore` of `ks_test_warning.tsv` or `range_test_warning.tsv` | `5_EvaluateHarmonisedData`, then 7 |

Each as `./SCRIPTS/<step>/run.sh DATA --env build`; check each exits with 0 and that
`DATA/4_BuildHarmonisationTable/harmonisationTable.validation.md` has no ERROR and no new WARNING about the edited
rows.
