# Evals of the fix-errors skill

Correct pairs of a base commit are broken on purpose (a mutation of a hand-edited table), the error is given to the
skill in an isolated repo, and its scenarios are graded by whether they give the step outputs of the base back. The
plan and the reasons are in `.scratchpad/fixErrorsEvalPlan.md`.

| File | What |
|---|---|
| `evals.json` | the cases: base commit, seed, mutation, expected error, prompt (written by `pickCases.py`) |
| `scripts/pickCases.py` | picks the pairs and mutations from the base, with a seed |
| `scripts/makeCase.py` | builds each case repo (no history, mutated, steps 4-5 rerun, one commit) and its meta |
| `scripts/grade.py` | grades one run: scenarios against the base, the rules of the skill -> `grading.json` |
| `runPrompt.md` | the prompts of a run and of the two retro rounds |
| `runs/iteration-N/<case-id>/with_skill/` | `report.md`, `S<n>.patch`, `grading.json`, `timing.json`, `retro.md` |

```
python3 .claude/skills/fix-errors/evals/scripts/pickCases.py --per-type 1 --seed 1
python3 .claude/skills/fix-errors/evals/scripts/makeCase.py --all --out <scratch>/evalcases
# one subagent per case with runPrompt.md, then the retro round 1
python3 .claude/skills/fix-errors/evals/scripts/grade.py <case-id> --cases <scratch>/evalcases \
    --run .claude/skills/fix-errors/evals/runs/iteration-N/<case-id>/with_skill \
    --transcript <subagent output> --tokens N --duration-ms N
# the retro round 2, with the grade
```

Mutation types: iteration 1 has one case per basic type (specimen_remap, property_remap, delete_mapping, unmap
(`concept_id` set to 0: NOT-MAPPED), delete_rule, scale_conversion, delete_unitfix, unignore_warning, unignore_mapping
(the IGNORE flag and reason removed), delete_overwrite). The iteration 1 and 2 runs were made with the old
`mapping.tsv` (`APPROVED`, `ignore_mapping_reason`; their case `unapprove-1`): the mutations of `evals.json` now write
the `ignore_undecided` columns, so the base must be a commit with them (`pickCases.py` refuses an older one). Iteration 2 adds
harder types, 3 cases each (`pickCases.py --add`): split_concept (two concepts that differ only in method),
fragile_reference (a wrong factor on the largest pair of a 2-3 pair reference; the prompt names only the pairs it
drags), multi_cause (two causes in one prompt) and real_difference (no mutation: a real specimen difference that
should keep its mapping; `control` and `allowed_ignores` in `evals.json`).

The case repos (~81 MB each) are rebuilt in seconds and never kept. `old_skill` runs use
`makeCase.py --skill-from <commit>`.
