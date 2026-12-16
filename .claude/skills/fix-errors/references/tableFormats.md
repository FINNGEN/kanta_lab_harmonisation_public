# Writing the rows of the tables (step 4)

The hand-edited tables are in `DATA/2_Harmonisation/` (`SCRIPTS/2_Harmonisation/README.md` describes their
columns). Tab separated, empty for a missing value, never `NA`. The target table is
`DATA/3_Target/4_BuildTargetTable/targetTable.tsv` (never edited).

| Table | Columns | A correct new row |
|---|---|---|
| `unitFix.tsv` | `TEST_NAME`, `MEASUREMENT_UNIT`, `UNIT`, `unit_fix_reasoning`, `INJECTION_NOTES` | `UNIT` differs from `MEASUREMENT_UNIT`; the `TEST_NAME` + `MEASUREMENT_UNIT` is not in `mapping.tsv`; the `TEST_NAME` + `UNIT` is (otherwise the fix is unused); say why in `unit_fix_reasoning`. A placeholder such as `form` is always replaced by a valid unit |
| `mapping.tsv` | `TEST_NAME`, `UNIT`, `concept_id`, `ignore_undecided`, `ignore_undecided_reason` | `TEST_NAME` + `UNIT` unique; `concept_id` a number, `0` = not mapped yet (a scenario that maps sets it, with no flag); `ignore_undecided` empty, `UNDECIDED` (Leave undecided) or `IGNORE` (Ignore mapping), and `ignore_undecided_reason` set when, and only when, the flag is (reuse an existing reason when it fits: `cut -f4,5 DATA/2_Harmonisation/mapping.tsv \| sort \| uniq -c`) |
| `unitHarmonisation.tsv` | `context`, `UNIT`, `HARMONISED_UNIT`, `CONVERSION`, `VALIDATION_MESSAGES` | `context` is a `has_property` (all its concepts; the default) or a `concept_id` (only that one, wins; only when the property rule would change other pairs); `HARMONISED_UNIT` exactly as in `targetTable.tsv` (e.g. `g/L`); `CONVERSION` a number or a formula in `X` (e.g. `0.001`, `703*X+0`) |
| `harmonisedUnitOverwrite.tsv` | `concept_id`, `harmonised_unit`, `note` | one row per concept; `note` says why (reuse the note of the Group siblings when it is the same reason); add the conversions to the new unit |
| a `_warning.tsv` (Ignore warning) | its key columns, `message`, `ignore` | only the `ignore` column changes, `FALSE` -> `TRUE`, on the row of the pair; never add or delete rows (the step writes them, and keeps the flag of an existing key on a rerun) |

## Editing: scripts/setRow.py

Run it inside the worktree. It keeps the format of the file (column order, empty cells, the missing final newline
of `unitFix.tsv`), checks the column count, refuses a key that matches no row or several, and prints the diff:

```
cd .worktrees/S1
python3 ../../.claude/skills/fix-errors/scripts/setRow.py mapping --key TEST_NAME=p-inr UNIT=inr --set concept_id=3022217
python3 ../../.claude/skills/fix-errors/scripts/setRow.py mapping --key TEST_NAME=mono UNIT=e9/l --add concept_id=3001604
python3 ../../.claude/skills/fix-errors/scripts/setRow.py mapping --key TEST_NAME=b-xyz UNIT=g/l --set ignore_undecided=UNDECIDED "ignore_undecided_reason=..."
python3 ../../.claude/skills/fix-errors/scripts/setRow.py unitHarmonisation --key context=3023024 UNIT=kpa "HARMONISED_UNIT=mm[Hg]" --delete
python3 ../../.claude/skills/fix-errors/scripts/setRow.py SharedProperty --key TEST_NAME=leukosyytit "has_property=Number Concentration" --set ignore=TRUE
```

Notes:

- A row of `mapping.tsv` is checked before it is written: `concept_id` a number (a new row with none gets `0`),
  `ignore_undecided` empty, `IGNORE` or `UNDECIDED`, and its reason set with it.
- Adding a row to `unitFix.tsv` (no final newline) also shows its previous last line in the diff; that is expected.
- A row added to `unitHarmonisation.tsv` goes at the end, after the concept rules; the order does not matter.
- To see the tabs of a file on macOS use `cat -et` or `git diff` (`cat -A` is GNU only).

## Rerun (in the worktrees)

| Edited | Rerun |
|---|---|
| a table of `2_Harmonisation`, or an `ignore` of a step 4 `_warning.tsv` | `4_BuildHarmonisationTable`, then 5 and 7 |
| an `ignore` of `ks_test_warning.tsv` or `range_test_warning.tsv` | `5_EvaluateHarmonisedData`, then 7 |

`scripts/rerunWorktrees.py S1 S2 [--from 5] [--to 5]` runs them in every worktree in parallel (`--to 5` when the
output instructions skip step 7) and prints the exit code of each step and the new ERROR / WARNING lines of the
validation. Only step 4 writes a validation file (`harmonisationTable.validation.md`); step 5 writes none.

`expected.tsv` (written by `scripts/newScenario.py`): `pair`, `mapping_status`, `values_status`, tab separated; a
status matches when the result starts with it ("No value" matches "No value: fewer than 1000 values or 60
subjects"); empty = any; the pair in any unitFix form.
