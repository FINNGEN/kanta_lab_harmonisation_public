# Evals of Batch_AgentMapping

Pairs that are already `MAPPED` are mapped again by the batch mapping, and each answer is graded against the current
`concept_id`. `MAPPED` means the pipeline finds no error in the pair, not that it is right: a high-confidence
disagreement may be an error of `mapping.tsv` (`review.md`), worth a fix-errors case. The layout follows the evals of
the fix-errors skill (`.claude/skills/fix-errors/evals/`).

| File | What |
|---|---|
| `evals.json` | the eval sets: base commit, source table, selection, and an optional `sample` |
| `settingsTemplate.yaml` | the settings of a run; `runEval.sh` fills the set, provider, model, workers, `n_groups`, `group_size`, `max_rows` and location |
| `scripts/makeEvalSet.R` | builds `sets/<set-id>/codesToMap.tsv` from the source table at the base commit (`git show`) |
| `scripts/runEval.sh` | one run: writes `settings.yaml` (`--workers`, `--n-groups` for a run on part of the groups, `--group-size`, default 60; `--max-rows`, default 150), runs the 3 steps with `--block-dir`, writes `timing.json`, grades |
| `scripts/grade.R` | grades one run -> `grading.tsv`, `grading.json`, `review.md` |
| `scripts/aggregate.R` | the runs of one iteration -> `benchmark.json` (each run, and all the runs on the pairs they have in common: `common_pairs`), `suggestions.md` |
| `sets/<set-id>/codesToMap.tsv` | the pairs (`TEST_NAME`, `MEASUREMENT_UNIT`; the steps read only these) and the expected answer (`expected_concept_id`, `expected_concept_name`), with `UNIT`, `n` and `harmonisation_values_status` |
| `runs/iteration-N/<run>/` | `settings.yaml`, `timing.json`, `grading.tsv`, `grading.json`, `review.md`; the step folders are not committed |
| `runs/iteration-N/` | `benchmark.json`, `suggestions.md` |

A run with `--n-groups N` sends only N groups, evenly spaced over all of them; its groups, `group_id` and `row_id`
are those of a full run, so it is graded on the pairs it sent and compared with the other runs on the same pairs.

An iteration is one version of the prompts and code of the steps; its runs are the models (`sonnet`, `opus`,
`gemini-2.5-pro`, ...), all on the same set.

```
Rscript SCRIPTS/Batch_AgentMapping/evals/scripts/makeEvalSet.R SCRIPTS/Batch_AgentMapping/evals mapped-1
./SCRIPTS/Batch_AgentMapping/evals/scripts/runEval.sh DATA mapped-1 iteration-1 sonnet --provider claude_code --model sonnet --env build
./SCRIPTS/Batch_AgentMapping/evals/scripts/runEval.sh DATA mapped-1 iteration-1 gemini-2.5-pro --provider google_vertex --model gemini-2.5-pro --workers 10 --n-groups 50 --env build
Rscript SCRIPTS/Batch_AgentMapping/evals/scripts/aggregate.R SCRIPTS/Batch_AgentMapping/evals/runs/iteration-1
```

## Grading

`grading.tsv` has one row per pair, with its `match`:

| match | The concept given |
|---|---|
| `exact` | is the expected one |
| `same_group` | shares a `group_concept_id` of `targetTable.tsv` with it (differs only in method, scale, ...) |
| `other_detail` | has the same component, property and system, in another group |
| `other_specimen` | has the same component and property, another `has_system` |
| `other_property` | has the same component, another `has_property` |
| `other_component` | is of another analyte |
| `out_of_target` | is not in the target (a target gap) |
| `not_found` | none |

`expected_in_candidates` says whether the expected concept was among the Hecate candidates of the pair's group: a
miss without it is lost in retrieval (step 2 guess or Hecate), a miss with it in the step 3 choice.

`grading.json` has the rate of each match (every rate is a share of the pairs), `exact` and `same_group` apart, the
misses by retrieval and choice, the exact and same_group rates by `confidence`, `evidence_level`,
`harmonisation_values_status`, `concept_source` and `position_in_group` (the first, middle or last third of the
group's table, or `small group` under 6 rows: whether the answers get worse down a long table), the `group_size`,
the cost and the tokens (input, output with thinking) of steps 2 and 3 (from their logs) and the time of each step.

## Sets

- `mapped-1`: every `MAPPED` pair of `DATA/5_EvaluateHarmonisedData/evaluatedHarmonisedKantaAgregatedTable.tsv` at
  `7be172d` (5647 pairs, 3694 `TEST_NAME`s). Taken from the step 5 table, so every pair is in the Kanta summary.
- `groupsize-1`: a sample of `mapped-1` for the group size experiment: whole analytes (the `TEST_NAME` without its
  specimen prefix and `-o`) drawn at random (seed 1) until 600 pairs (280 analytes, 382 `TEST_NAME`s), so a pair
  keeps the codes of its analyte as neighbours.

## Runs

- `iteration-1/sonnet`: all 198 groups of `mapped-1`. Step 3 ran twice: 139 groups failed on a `claude` CLI limit
  the first time and were sent again (cost and time of both passes in `grading.json` and `timing.json`).
- `iteration-1/gemini-2.5-pro`: 50 groups (1423 pairs), 10 workers.
- `iteration-2/gemini-2.5-flash`: all 198 groups, 10 workers. Changes from iteration 1: the method rule (a method
  only when stated or clear from the values), fasting and challenge times as concepts, a concept for name-only rows
  instead of none, `analyte_meaning` from the national code list, and pairs with no unit taking the concept of
  their `TEST_NAME` with a unit.
- `iteration-3/gemini-2.5-flash`: the same 50 groups as `iteration-1/gemini-2.5-pro`. Changes from iteration 2: a
  row with no unit and no values takes `[Presence]` when the code reads as qualitative (`-O`, an immunoblot `bl`, only
  `N`/`A` flags), and a pair with no unit keeps the LLM's concept when it needs no unit (qualitative, panel) instead of
  taking the concept of its `TEST_NAME` with a unit.
- `iteration-3/gemini-3-flash-preview`: the same code and 50 groups, Gemini 3 Flash on the `global` endpoint
  (`--location global`; no EU data residency).
- `iteration-3/gemini-4-hydrogen`: the same code and 50 groups, Gemini 4 Hydrogen on the `global` endpoint.
- `iteration-3/gemini-4-neon`: the same code and 50 groups, Gemini 4 Neon on the `global` endpoint (the cost in its
  logs is the Billing Catalog price).
- `iteration-4/gemini-4-hydrogen`: the same 50 groups. Changes from iteration 3: for a code that reads as
  qualitative (`-O`, an immunoblot `bl`), the share of values decides (at most 80% missing: the quantitative form;
  more: `[Presence]`), and the flags alone no longer make a test qualitative; step 3 adds `alternative_mapping`.
- `iteration-5/gemini-4-hydrogen`: iteration 4 with step 3 rerun from its cache (no LLM call). Change: a pair with no
  unit keeps the LLM's qualitative concept instead of the concept of its `TEST_NAME` with a unit only when the code
  reads as qualitative (`-O`, an immunoblot `bl` ending, `kval` in the `LongName`).
- `iteration-6/group-size-<N>`: the code of commit `3914ae2` (groups by `group_key`), Gemini 4 Hydrogen, all the
  groups of `groupsize-1` with `--group-size` 1, 5, 10, 20, 30, 60 and 100; `group-size-30-repeat` runs size 30
  again (its own empty cache) to measure the noise between two identical runs. Size 200 was stopped twice, after
  38 minutes (`group-size-200-stopped`) and, from scratch, after 20 minutes (`group-size-200`): in step 3 its groups
  of 186 and 318 rows never came back (not graded). 500 was not run. The conclusions are
  in `../designChoices.md`.
- `iteration-7/gemini-4-hydrogen`: all the groups of `groupsize-1` at the defaults (60 names, 150 rows), compared
  with `iteration-6/group-size-60`. Change: `pos_neg_p` (the share of the records written as positive, negative,
  above or below a limit) in both prompts and in the step 3 rule for pairs with no unit (`pos_neg_share` 0.8,
  `above_below_share` 0.5).
