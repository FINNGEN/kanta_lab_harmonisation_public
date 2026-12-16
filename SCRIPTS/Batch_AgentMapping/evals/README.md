# Evals of Batch_AgentMapping

Pairs that are already `MAPPED` are mapped again by the batch mapping, and each answer is graded against the current
`concept_id`. `MAPPED` means the pipeline finds no error in the pair, not that it is right: a high-confidence
disagreement may be an error of `mapping.tsv` (`review.md`), worth a fix-errors case. The layout follows the evals of
the fix-errors skill (`.claude/skills/fix-errors/evals/`).

| File | What |
|---|---|
| `evals.json` | the eval sets: base commit, source table, selection |
| `settingsTemplate.yaml` | the settings of a run; `runEval.sh` fills the set, provider and model |
| `scripts/makeEvalSet.R` | builds `sets/<set-id>/codesToMap.tsv` from the source table at the base commit (`git show`) |
| `scripts/runEval.sh` | one run: writes `settings.yaml` (`--workers`, `--n-groups` for a run on part of the groups), runs the 3 steps with `--block-dir`, writes `timing.json`, grades |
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

`grading.json` has the rate of each match (over the pairs and weighted by `n`), the misses by retrieval and choice,
the exact rate by `confidence`, `evidence_level` and `harmonisation_values_status`, the cost of steps 2 and 3 (from
their logs) and the time of each step.

## Sets

- `mapped-1`: every `MAPPED` pair of `DATA/5_EvaluateHarmonisedData/evaluatedHarmonisedKantaAgregatedTable.tsv` at
  `7be172d` (5647 pairs, 3694 `TEST_NAME`s). Taken from the step 5 table, so every pair is in the Kanta summary.

## Runs

- `iteration-1/sonnet`: all 198 groups of `mapped-1`. Step 3 ran twice: 139 groups failed on a `claude` CLI limit
  the first time and were sent again (cost and time of both passes in `grading.json` and `timing.json`).
- `iteration-1/gemini-2.5-pro`: 50 groups (1423 pairs), 10 workers.
