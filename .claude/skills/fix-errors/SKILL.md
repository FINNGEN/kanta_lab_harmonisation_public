---
name: fix-errors
description: Use when the user asks to map Kanta tests or fix the errors the pipeline reports (e.g. "fix the MissingConversion errors", "why does s-tsh disagree", "map p-xyz", "work on the dashboard errors", "next fix"). With DATA committed, gathers the evidence of a case, applies each option to the 2_Harmonisation tables in its own git worktree, reruns, evaluates the real effects against HEAD (including side effects), opens the dashboards side by side, and presents the case in a fixed layout; the chosen option is then copied to the main tree.
---

# Fix errors

This skill is the **procedure** to fix an error of the mapping (mode 2 of `AGENTS.md`). What each error
means, where it comes from and its possible solutions are defined only in `README.md`, "Errors along the
pipeline": look the error up there by its label (e.g. `ERROR:MissingConversion`, **Values mismatch**) and do
not copy the catalogue here.

Every option is **applied and evaluated before it is presented**, each in its own git worktree
(`.worktrees/A`, `.worktrees/B`, ..., created from `HEAD`, gitignored): the user judges real effects, not
expected ones, and compares the dashboards side by side. The main working tree stays at `HEAD` until the
user picks an option; only then are its table changes copied there. Nothing is committed until the user
asks.

Each case is recorded in the body of the commit that fixes it, and the commit is listed against every pair
it changed in `DATA/6_TrackChanges/TestCodeUnitChanges.tsv` (the Change Log of the dashboard). Read the
commits of a pair (`git show <hash>`) before working on it again. This skill holds only general rules: when
a case teaches one that changes how to work, add it as one line in the step it belongs to, with no case
narrative.

Scripts in `scripts/`, run from the root of the repo:

- `showPairs.py <pattern|concept_id> [...] [--min-n N]` — the evidence (step 2): the pairs whose
  `TEST_NAME` contains a pattern or whose concept or Group is an id, their rows of `mapping.tsv` and
  `unitFix.tsv`, their concepts and Groups, and the target units of the concepts of their properties. Put
  `--` before a pattern that starts with `-` (e.g. `-- -nt`).
- `compareWithHead.py [--case <pattern|concept_id> ...]` — the effects (step 5): the pairs that changed
  against `HEAD`, split into the pairs of the case and the **other pairs changed (side effects)**, the
  records newly approved and the change of the status counts.
- `compareDashboards.py "<query>" <option> [...]` — the visual comparison (step 5): writes and opens
  `.worktrees/compare.html`, one frame per dashboard (the current one, then each option's), all with the
  same URL filters.
- `hecate.py` — concept search (step 3), see `references/hecate.md`.

`showPairs.py` and `compareWithHead.py` read the tables of the current directory: run them inside a worktree
(`cd .worktrees/A && python3 ../../.claude/skills/fix-errors/scripts/...`) to read that option's tables.

## Guardrails

- **Start only with `DATA/` committed.** `HEAD` is the baseline of every option and of the current
  dashboard, and one case is one commit. If `git status -- DATA` shows changes, stop and ask the user to
  commit them first. Uncommitted changes elsewhere (code, docs, skills) are fine, but say that the options
  run the committed code.
- Edit only the tables of `DATA/2_Harmonisation/` and the `ignore` column of the warning tables. Never edit
  the outputs of a step or `3_Target` by hand. A problem in the code or the input data is reported, not
  fixed here (mode 1 or the user).
- **`APPROVED` and `ignore` set to `TRUE` are the user's decisions.** Option A may set them when the
  evidence supports it, but every such row is listed under **Decisions for you** in the report, and none is
  final until the user accepts the case. Rows of a decision you cannot support go in as `APPROVED` = `FALSE`.
- One decision at a time: fix the mapping before the unit, and the unit before judging the values.
- Never commit (see `AGENTS.md`), and never commit in a worktree; the user accepts the case by picking an
  option and asking to commit.

## 1. Choose what to work on

When the user does not name a pair, pick the next case and say why in **Source of the fix** (step 6):

- By `mapping_status` in `DATA/4_BuildHarmonisationTable/harmonisationTable.tsv`, then
  `harmonisation_values_status` in `DATA/5_EvaluateHarmonisedData/evaluatedHarmonisedKantaAgregatedTable.tsv`.
- Errors upstream first: `MissingConceptId` and the mapping errors, then `PropertyUnitMismatch`,
  `MissingConversion`, then `LoincGroupUnitsMissmatch` and `SpecimenMismatch`, then the values (`Error: values with missing units`,
  `DISAGREE`, `WARNING`). A unit or mapping fix often changes the values status, and a wrong pair in a Group
  can make the others disagree.
- Largest first: sort by the records of the pair (`n`) or of the `TEST_NAME` across its units.
- Pairs with the same cause (same `TEST_NAME` in several units, same concept, same missing rule) are one case.

## 2. Gather the evidence

Run `showPairs.py` on the `TEST_NAME` stems and the concepts of the case. Look at:

| Evidence | Where |
|---|---|
| records, subjects, unit and value sources | `n`, `n_subjects`, `unit_source_…`, `value_source_…` |
| the deciles, and the reference deciles | `decile_value`, `decile_value_harmonised`, `reference_decile_value_harmonised` |
| the shift and the distance | `log10_D5` (a whole number, e.g. -2 or 3, is a factor of 100 or 1000: a unit problem), `KS` |
| the reference ranges and test outcomes | `reference_range_<bin>` (e.g. `AF[3.5,5]`; harmonised and of the group in `reference_range_harmonised_<bin>` and `reference_range_group_<bin>`), `test_outcome` (e.g. `N[94];A[37]`): a range of the wrong size points to the unit; only N/A/POS/NEG points to a qualitative test |
| the other units of the same `TEST_NAME` | all the rows of the `TEST_NAME` in the evaluated table, and in `unitFix.tsv` |
| the concept and its LOINC axes | `targetTable.tsv`: `concept_name`, `has_component`, `has_property`, `has_system`, `has_scale_type`, `harmonised_unit`, `harmonised_unit_source`, the Groups |
| the other pairs of the concept or Group | the evaluated table, same `concept_id` or `group_concept_id`: their units and deciles |
| the warning that holds the error | the `message` of its row in the `_warning.tsv` of step 4, or its row in `ks_test_warning.tsv` or `range_test_warning.tsv` |
| where the target unit comes from, when it is in question | `target_unit_source`, and the target units of the other concepts of the same property (end of `showPairs.py`): a unit few concepts of the property have points to a lab2clean error, not a missing rule |

The `TEST_NAME` prefix gives the specimen; check it against `has_system` of the concept. As the approved
mappings use them: `b-` and `l-` Blood, `p-`, `s-`, `fp-`, `fs-` Serum or Plasma, `u-`, `du-`, `cu-` Urine,
`pt-` Serum, Plasma or Blood (often calculated, e.g. eGFR), `li-` Cerebral spinal fluid, `ab-` Blood
arterial, `cb-` Blood capillary, `vb-` Blood venous, `zb-` Blood mixed venous, `e-` Red Blood Cells, `pf-`
Pleural fluid, `sy-` Synovial fluid, `f-` Stool. A `TEST_NAME` that starts with `-` has no specimen.

### Show the pairs in the dashboard

Give the user a link to the dashboard filtered on the pairs of the case. The URL parameters are described in
`SCRIPTS/7_BuildDashboard/README.md`, "URL parameters":

```
file://<repo>/DATA/7_BuildDashboard/dashboard.html?tab=mappingtable&<column>=<filter>&...
```

- `tab=mappingtable`, then one parameter per column filter, written as in the filter box: `testcodeunit`,
  `conceptid`, `conceptname`, `quantity`, `unitchange`, `nrecords`, `ks`, ... (text matches anywhere, `|`
  separates alternatives, and `/.../` is a regular expression: to show exactly the pairs of a case, anchor
  them, e.g. `testcodeunit=/^(-neut|-mono)\[/` (a plain `-neut` also matches `b-neut`); URL-encode it;
  numbers take `>0.5`, `<=2`, `0.2..0.5`).
- `status` takes one whole `mapping_status`, e.g. `ERROR:PropertyUnitMismatch`.
- URL-encode the values (`%20` for a space, `%2F` for `/`, `%3A` for `:`, `%5B` `%5D` for `[` `]`).
- When the user asks to open it: `osascript -e 'open location "<url>"'` (`open "<url>"` drops the filters
  of a `file://` URL on macOS).

## 3. Find a candidate concept

When a mapping is missing or wrong:

- Search `targetTable.tsv` (one row per concept and Group) by the component in English in `concept_name` and
  `has_component`, then narrow by `has_system` (from the prefix), `has_property` (from the unit: `g/l` mass
  concentration, `mmol/l` substance concentration, `%` fraction, `/l` number concentration) and
  `has_scale_type` (`Qn` with values, `Ord`/`Nom` qualitative).
- Look at how the same test is already mapped: other units of the `TEST_NAME`, and `TEST_NAME`s with the
  same stem in `mapping.tsv` (e.g. `p-krea`, `s-krea`, `u-krea`).
- Prefer a concept of a LOINC Group already used by approved pairs of the same test, and a LOINC concept
  over a SNOMED one.
- When `targetTable.tsv` gives no good candidate, or to check that no closer concept exists, search with
  Hecate: read `references/hecate.md` and use `scripts/hecate.py`.
- Before a target-unit overwrite, look for the rules of the same property in `unitHarmonisation.tsv`: the
  lab2clean unit may be a shortened label the repo already converts to (e.g. `mL/min` for
  `Volume Rate/Area`), and an overwrite needs a row per concept of the Group.

Decide the options: **A** (recommended) and, only when there really is another reasonable fix, **B**.

## 4. Apply each option in its worktree and rerun

For each option (even when there is only A):

```
git worktree add --detach .worktrees/A HEAD
```

Write the rows in the format of each table (tab separated, empty for missing, never `NA`):

| Table | Columns | A correct new row |
|---|---|---|
| `unitFix.tsv` | `TEST_NAME`, `MEASUREMENT_UNIT`, `UNIT`, `unit_fix_reasoning`, `INJECTION_NOTES` | `UNIT` differs from `MEASUREMENT_UNIT`; the `TEST_NAME` + `MEASUREMENT_UNIT` is not in `mapping.tsv`; the `TEST_NAME` + `UNIT` is (otherwise the fix is unused); say why in `unit_fix_reasoning` |
| `mapping.tsv` | `TEST_NAME`, `UNIT`, `concept_id`, `ignore_mapping_reason`, `APPROVED` | `TEST_NAME` + `UNIT` unique; `APPROVED` `TRUE`/`FALSE`; a pair left out on purpose has an `ignore_mapping_reason` (reuse an existing one when it fits) and `APPROVED` `FALSE` |
| `unitHarmonisation.tsv` | `context`, `UNIT`, `HARMONISED_UNIT`, `CONVERSION`, `VALIDATION_MESSAGES` | `context` is a `has_property` (all its concepts) or a `concept_id` (only that one, wins); `HARMONISED_UNIT` written exactly as in `targetTable.tsv` (e.g. `g/L`); `CONVERSION` a number or a formula in `X` (e.g. `0.001`, `703*X+0`) |
| `harmonisedUnitOverwrite.tsv` | `concept_id`, `harmonised_unit`, `note` | one row per concept; `note` says why; add the conversions to the new unit |

1. Edit the tables of the worktree (`.worktrees/A/DATA/2_Harmonisation/...`). They have empty last columns and some no final newline: change a column with
   `awk -F'\t' 'BEGIN{OFS="\t"} ...'` into a scratch file and copy it back, and add rows with
   `printf '...\t...\n'` (one call per row, not a shell loop that splits words). Read the `git diff` of each
   table.
2. Check every row has as many columns as the header, before the rerun:
   `awk -F'\t' 'FNR==1{n=NF} NF!=n{print FILENAME": "FNR}' .worktrees/A/DATA/2_Harmonisation/*.tsv`
3. In the worktree, rerun `./SCRIPTS/4_BuildHarmonisationTable/run.sh DATA --env build`, then steps 5 and 7
   (about 10 s in all), and check that each exits with 0.
4. Check `harmonisationTable.validation.md` has no ERROR and no new WARNING about the edited rows.

## 5. Evaluate the effects

In each worktree, run `compareWithHead.py --case <the patterns and concept ids of the case>` and check:

- **The pairs of the case**: their new `mapping_status`, `harmonisation_values_status`, `HARMONISED_UNIT`,
  `CONVERSION`, `KS`, `log10_D5`. Explain every status that is not the one the fix aims at (e.g. "Not
  compared" because the concept has no reference of 2 other pairs).
- **Side effects: every other pair that changed must be explained.** A new rule of `unitHarmonisation.tsv`
  applies to every concept of its `context` with that `UNIT`; an overwrite to every pair of the concept; a
  remap moves the reference of the pairs of both the old and the new concept or Group. A side effect that is
  wanted (another pair fixed by the same rule) is listed; one that is not means the change is too wide:
  narrow it (e.g. a `concept_id` context instead of a property) and rerun before presenting.
- The change of the dashboard counts.

Then open the dashboards side by side, filtered on the pairs of the case (a worktree runs the committed
code: when the code of step 7 has uncommitted changes, rebuild every dashboard with the main tree's step,
`./SCRIPTS/7_BuildDashboard/run.sh .worktrees/A/DATA --env build`):

```
python3 .claude/skills/fix-errors/scripts/compareDashboards.py "tab=mappingtable&testcodeunit=<...>" A B
```

## 6. Present the case

Always in this layout, so every case reads the same. It is also the draft of the body of the
`DATA (Harmonisation)` commit (see the `commit` skill).

```
## <Fix title: what is wrong (ERROR:<label>)>

**Source of the fix:** <user request | largest open error of <label> | KS WARNING/DISAGREE | GitHub issue #n>

### Evidence
<table of the pairs of the case, from evaluatedHarmonisedKantaAgregatedTable.tsv as it is in HEAD, only the
relevant columns (e.g. mapping_status, values status, TEST_NAME[MEASUREMENT_UNIT→UNIT], n, concept, property,
target_unit, reference_range, deciles); the cells that make no sense in **bold**>
- <one point per problem in the table: what is wrong and why>

### Solution A (recommended) — in .worktrees/A
**Changes**
1. For <pairs>:
   - unitFix.tsv: <rows>
   - mapping.tsv: <rows>
   - unitHarmonisation.tsv: <rows>
   - harmonisedUnitOverwrite.tsv: <rows>
   (only the tables that change, in this order)
2. For <other pairs>: ...

**Effects** (from compareWithHead.py)
<table of the pairs of the case, before → after>
- Side effects: <none | each other pair changed and why>
- Dashboard counts: <before → after>

**Decisions for you**
- <every APPROVED or ignore set to TRUE, every choice between concepts, anything not obvious>

### Solution B — in .worktrees/B <only if there really is another option>
**Changes** ...
**Effects** ...

### Left out
- <problems seen but left for later, and why>

Dashboards side by side: file://<repo>/.worktrees/compare.html (opened)

**Next:** pick A or B (then commit) · reject all · <the next case>
```

After the answer:

- **Pick an option**: copy its table changes to the main tree and rerun there:
  ```
  git -C .worktrees/A diff -- DATA/2_Harmonisation | git apply
  ```
  then steps 4, 5 and 7 in the main tree, and `compareWithHead.py --case ...` to check the effects are the
  ones of the worktree. Remove all the worktrees of the case (`git worktree remove --force .worktrees/<X>`
  for each, then `git worktree prune`). When the user asks to commit, use the `commit` skill; give the
  GitHub issue number, if any, so the commit is logged as `#<issue>:<hash>`.
- **Reject all**: remove the worktrees; the main tree never changed.
