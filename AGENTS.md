# AGENTS.md

Instructions for agents working in this repository. The project and its pipeline are described in
`README.md`; this file only says how to work with it.

**This repo maps Finnish lab values.** The source is Kanta, the Finnish national health data repository: each lab
test is a Finnish lab code (`TEST_NAME`, e.g. `p-krea`, `b-hb`, written by Finnish labs in the national naming
convention) with its unit, and it is mapped to an OMOP concept (LOINC) with a harmonised unit. Read every code,
unit and range as a Finnish lab writes it, and take outside evidence about a lab test only from Finnish sources
(Finnish lab catalogues, the national lab test code list).

There are two ways to work with the repo. Find out from the request which one applies before changing
anything, and ask when it is not clear:

| Mode | What changes | Rules |
|---|---|---|
| **1. Development** | the code: `SCRIPTS/`, the READMEs, `development/` | `development/STRUCTURE.md`, `development/STYLE.md` |
| **2. Data** | the mapping: the hand-edited tables of `DATA/2_Harmonisation/` and the `ignore` flags of the warning tables | `README.md` (Action: fix-errors, Errors and suggested fixes, Rerunning after an edit) |

Both modes end by rerunning the affected steps, so the files under `DATA/` always match the code and the
tables that produced them.

## Rules for both modes

- Do not commit until the user says so (see [Commit](#commit)).
- Never edit by hand a file a step writes (anything under a `DATA/<step>/` folder), except the `ignore`
  column of a `_warning.tsv`. Change the code or the input table and rerun the step instead.
- `3_Target` is built only from OMOP and lab2clean and is never edited; a fix to the target goes into
  `DATA/2_Harmonisation/harmonisedUnitOverwrite.tsv`.
- Write a lab test and its unit as `TEST_NAME[unit]` (see `development/STYLE.md`).
- Every step runs as `./SCRIPTS/<step>/run.sh DATA --env <ENV_NAME>` (e.g. `--env build`). Which steps to
  rerun after an edit is in the table "Rerunning after an edit" of `README.md`.

## Mode 1: Development

Work on the steps of the pipeline: their scripts, `run.sh`, validations, reports and the dashboard.

- Read `development/STRUCTURE.md` (layout, step naming, the `run.sh` contract, run logging) and
  `development/STYLE.md` (languages, script sections, logging, missing values written as `""`) before
  creating or changing a step.
- The code is the source of truth. When the code of a step changes, its `README.md` must still describe
  what the code does, and so must the main `README.md` when the change touches the pipeline or the errors.
- An error the pipeline can meet must either stop it (a test of a `*.validation.md`) or be explained in
  `README.md` under "Errors and suggested fixes", with Label, Description, Source and Solution.
- Thresholds go in `DATA/settings.yaml`, not in the scripts.
- After a change, rerun the changed step and every step after it, check that each one exits with no error,
  and report what changed in its outputs.

## Mode 2: Data

Map Kanta codes and fix the errors the pipeline reports, by editing only these tables:

- `DATA/2_Harmonisation/unitFix.tsv` — the right `UNIT` of a `TEST_NAME[MEASUREMENT_UNIT]`;
- `DATA/2_Harmonisation/mapping.tsv` — the `concept_id` of a `TEST_NAME[UNIT]` (`0` when not mapped
  yet), and `ignore_undecided` (`UNDECIDED` or `IGNORE`) with its `ignore_undecided_reason`;
- `DATA/2_Harmonisation/unitHarmonisation.tsv` — the conversion from a `UNIT` to the target unit;
- `DATA/2_Harmonisation/harmonisedUnitOverwrite.tsv` — the target unit of a concept;
- `DATA/2_Harmonisation/specimenSystems.tsv` — the `has_system` values each `TEST_NAME` prefix can map to;
- the `ignore` column of the `_warning.tsv` tables of `DATA/4_BuildHarmonisationTable/` and of
  `DATA/5_EvaluateHarmonisedData/ks_test_warning.tsv` and `range_test_warning.tsv`, to accept a reviewed
  finding.

The `mapping_status` of a pair says what is left to do (`README.md`, "Harmonisation workflow"): `MISSING`, the
pair is not in `mapping.tsv` (add it); `NOT-MAPPED`, `concept_id` is `0` (map it); `ERROR:<reason>`, the pipeline
finds an error (fix it); `MAPPED`, done; `UNDECIDED`, its errors could not be fixed yet, with the explanation;
`IGNORE`, left out on purpose. `UNDECIDED` and `IGNORE` are the flag `ignore_undecided` of `mapping.tsv`; an agent
may propose `UNDECIDED`, but `IGNORE` is always set by a person.

How to work:

1. Start with everything under `DATA/` committed: every case is evaluated against `HEAD` and becomes one
   commit. If `DATA/` has uncommitted changes, ask the user to commit them and wait.
2. **Select** the errors to work on: from the dashboard, a `*.validation.md`, `mapping_status` /
   `harmonisation_values_status` of the step 4 and 5 tables, or the user (the `next-errors` skill).
3. **Suggest** fixes (the `fix-errors` skill): it evaluates the error type, gathers the evidence, tests each
   scenario in its own git worktree (`.worktrees/S1`, `S2`, ...) with the pair as accepted, evaluates the real
   effects against `HEAD`, side effects included, and presents ranked suggestions in a fixed case report.
   Every `concept_id` it gives a pair, `ignore_undecided` it sets and warning `ignore` = `TRUE` it sets is
   listed under "Decisions for you".
4. **Accept or reject** (the `accept-fix` skill, only when the user picks): copies the chosen scenario to the
   main tree, reruns, checks the result is the one reviewed, and removes the worktrees.
5. **Commit** when the user asks (the `commit` skill): the case report becomes the body of the commit, and the
   commit is logged against each changed pair in `DATA/6_TrackChanges/TestCodeUnitChanges.tsv` (the Change Log
   of the dashboard).

The skills `next-errors`, `fix-errors` and `accept-fix` (`.claude/skills/`) hold the full procedure.

A problem in the input data itself (`DATA/1_Input/0_KantaAgregatedData/`) or in the code is not solved in
this mode: report it to the user.

## Commit

**NEVER COMMIT UNLESS THE USER SAYS SO.** Leave every change in the working tree, so the user can review
the diff of what the agent did before it is committed. Finishing a task, or a step running without errors,
is not a request to commit.

When the user asks to commit, use the `commit` skill (`.claude/skills/commit/SKILL.md`): it groups the
changes by area (Infra, SCRIPTS, Docs, DATA), writes the messages, and logs the commits that change pairs in
`DATA/6_TrackChanges/TestCodeUnitChanges.tsv`. Never push, and never amend a commit,
unless the user asks.
