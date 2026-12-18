# Design choices of Batch_AgentMapping

The choices behind the block, each with the experiment that decided it. The runs are in `evals/runs/` (see
`evals/README.md`); every rate is a share of the pairs (`TEST_NAME[MEASUREMENT_UNIT]`).

## Summary

| Choice | Decision | Evidence |
|---|---|---|
| [How to measure](#1-how-to-measure) | Re-map the `MAPPED` pairs and grade against their current `concept_id`; report `same_group` apart from `exact` | The reference is imperfect: where two models agree against it, it is often the reference that is wrong |
| [The model](#2-the-model) | Gemini 4 Hydrogen on Vertex `global` | Best exact rate (75%) at a third of the cost of Neon, the only model as good |
| [The prompt rules](#3-the-prompt-rules) | Method only when stated; fasting and timing are part of the concept; always choose a concept; qualitative rule with 80% missing values; positive / negative results mean qualitative, results above / below a limit quantitative; `TEST_NAME[]` follows `TEST_NAME[unit]` unless it reads as qualitative; `alternative_mapping` | Exact 63% → 75%, no concept 13% → 2% (iterations 1 to 5, with the model change) |
| [The grouping](#4-the-grouping) | String distance on what the code measures (`group_key`), no LLM | F1 0.22 → 0.25 at no cost; an LLM pass (F1 0.80) costs too much for a batching step |
| [The group size](#5-the-group-size) | At most 60 `TEST_NAME`s and 150 pairs per group | Quality is the same from 1 to 100 names per group; cost per pair falls 4 times from 1 to 100; calls of more than about 160 rows never come back |

## 1. How to measure

**Experiment.** The eval set `mapped-1` is every `MAPPED` pair of the step 5 table (5,647 pairs), with its current
`concept_id` as the expected answer. A run is graded per pair: `exact`, `same_group` (the target puts both
concepts in one group: they differ only in method, scale, ...), another detail, specimen, property or component,
out of the target, or no concept. `expected_in_candidates` tells a retrieval miss (step 2 or Hecate lost the
concept) from a choice miss (step 3).

**What was found.** On the 1,423 pairs that Sonnet and Gemini 2.5 Pro both mapped (iteration 1):

| | % of pairs |
|---|---|
| both models and the reference agree | 54.4% |
| one model agrees with the reference | 20.9% (mostly a model error) |
| both models agree, the reference differs | 11.2% (mostly a doubtful reference, or both acceptable) |
| all differ, or one gave none | 8.9% |
| neither model gave a concept | 4.7% |

**Conclusion.** The `MAPPED` reference is good enough to compare versions, but not a truth: the misses where
models agree against it are fix-errors candidates (`review.md`). Method-only differences reflect the reference's
own inconsistent policy, so `same_group` is reported apart, not counted as a miss or a hit.

## 2. The model

**Experiment.** The same code and the same 50 groups (1,423 pairs, `--n-groups 50`), one run per model
(`iteration-3`; Sonnet and 2.5 Pro in `iteration-1`, on an older prompt). The models newer than 2.5 are served
only on the Vertex `global` endpoint.

| Model | Exact | Exact or same_group | No concept | Cost (USD) | Time |
|---|---|---|---|---|---|
| Gemini 2.5 Flash | 68.5% | 72.6% | 3.4% | 2.7 | 9 min |
| Gemini 3 Flash (preview) | 72.1% | 76.8% | 1.6% | 3.0 | 8 min |
| **Gemini 4 Hydrogen** | **75.1%** | **80.0%** | 2.2% | 10.4 (iteration 4) | 11 min |
| Gemini 4 Neon | 75.0% | 80.5% | 1.1% | 25.7 | 35 min |
| *Sonnet (claude CLI), iteration 1* | *66.3%* | *70.0%* | *12.5%* | *24.2 for all 5,647 pairs* | *42 min* |
| *Gemini 2.5 Pro, iteration 1* | *63.3%* | *66.9%* | *12.9%* | *10.9* | *15 min* |

**Conclusion.** Gemini 4 Hydrogen: as good as Neon at about 40% of its cost and a third of its time; 3 points of
exact above Gemini 3 Flash for about 3 times the cost. The `global` endpoint has no EU data residency; the prompts
carry only codes, units and value summaries (no person-level data).

## 3. The prompt rules

**Experiment.** Iterations 2 to 5 change the prompts and step 3, each graded on the same 50 groups. The rules came
from the error patterns of iteration 1 (pairs with no unit: 24% missed; name-only pairs: 22% missed, mostly with
no concept).

| Iteration | Change | Exact | No concept |
|---|---|---|---|
| 1 (2.5 Pro) | first version | 63.3% | 12.9% |
| 2 (2.5 Flash) | method only when stated or clear from the values; fasting and challenge times are part of the concept; a name-only row still gets a concept; `analyte_meaning` from the national list; `TEST_NAME[]` takes the concept of `TEST_NAME[unit]` | 69.1% | 3.8% |
| 3 (2.5 Flash) | `[Presence]` for qualitative-looking codes with no unit and no values | 68.5% | 3.4% |
| 4 (Hydrogen) | a qualitative-looking code (`-O`, immunoblot `bl`) is `[Presence]` only when more than 80% of its values are missing; flags alone never decide; `alternative_mapping` (up to 3 alternatives or doubts) | 75.3% | 2.0% |
| 5 (Hydrogen) | `TEST_NAME[]` keeps the LLM's own concept, instead of that of `TEST_NAME[unit]`, only when the code reads as qualitative | 75.5% | 2.0% |
| 7 (Hydrogen, `groupsize-1`, size 60) | `pos_neg_p`: the share of records written as positive / negative (80% or more: qualitative) or above / below a limit (50% or more: quantitative), in both prompts and in the rule for `TEST_NAME[]` | 74.3% (74.2% in iteration 6, same set) | 1.3% |

**Rejected:** a table of ratio and fraction forms (overfitting to the evals); a filter on LOINC classes (the misses
it would fix were the model's, not the rules'); an abbreviation list built from `mapping.tsv` (it would leak the answer into the evals).

**The pos/neg evidence (iteration 7).** Of the mapped pairs with no unit, 76% of those with over 80% of their records
written `POS` / `NEG` are `[Presence]`, and of all the mapped pairs with over 50% written `ABOVE` / `BELOW` (`<5`,
`>90`), 443 are quantitative and 9 `[Presence]`. On `groupsize-1` the overall rate does not move (within the noise
of two identical runs); on the 17 pairs with no unit and over 80% `POS` / `NEG`, exact 7 → 8 and every answer is now
a `[Presence]` concept. Of the 9 still missed, 6 differ from the reference only in method or specimen, and in 3
(`fp-rf-o`, `scl-70-ab`, `s-enaab2`, 90-100% `POS` / `NEG`) the reference is `[Units/volume]`: reference doubts for
fix-errors. Kept: it points the right way, costs nothing, and surfaces those doubts.

**Conclusion.** The rules removed most of the pairs with no concept and fixed the qualitative / quantitative
choice; the change of model gave the rest. The remaining misses are mostly method-only differences and reference
doubts.

## 4. The grouping

**Experiment.** How well a grouping puts together the codes that map to the same analyte (the LOINC component of
the mapped concept): precision and recall of the code pairs in a group (`.scratchpad/testNameGroupingStudy.md`;
then on all 3,694 `TEST_NAME`s of `mapped-1`).

| Method | Precision | Recall | F1 | Cost |
|---|---|---|---|---|
| Levenshtein on the `TEST_NAME`, Ward, at most 30 (before) | 0.20 | 0.24 | 0.22 | 0 |
| **Levenshtein, normalised, on `group_key`** (the national analyte name, else the code without its specimen prefix and `-o`) | 0.23 | 0.27 | 0.25 | 0 |
| The LOINC component of an LLM guess, through Hecate (546 names only) | 0.77 | 0.83 | 0.80 | about USD 12 for the 5,158 names over 500 records |

**Conclusion.** For the batch a group is only context: the LLM reads every row, and step 2 already guesses the
analyte. A cheap string grouping is enough, with the better key. For fix-errors (later), the component of the
mapped concept is exact and free, with the string group as the fallback for unmapped pairs.

## 5. The group size

**Experiment** (`iteration-6`). The set `groupsize-1`: 600 pairs of `mapped-1` (whole analytes drawn at random, 382
`TEST_NAME`s), Gemini 4 Hydrogen, one run per `group_size`; size 30 twice, to measure the noise between two
identical runs. A key is never split, so size 1 is one analyte per call (285 calls, up to 8 names).

| `group_size` | Calls per step | Exact | Exact or same_group | No concept | Cost (USD) | Tokens per pair, input / output | Time |
|---|---|---|---|---|---|---|---|
| 1 | 285 | 74.0% | 77.5% | 1.8% | 15.92 | 6,182 / 2,302 | 15.6 min |
| 5 | 113 | 72.7% | 76.3% | 0.5% | 9.46 | 2,718 / 1,558 | 9.8 min |
| 10 | 62 | 73.8% | 77.8% | 0.8% | 7.42 | 1,693 / 1,311 | 7.5 min |
| 20 | 34 | 74.2% | 77.7% | 1.2% | 5.80 | 1,127 / 1,063 | 6.3 min |
| 30 | 22 | 74.0% | 77.8% | 1.3% | 4.85 | 884 / 901 | 11.1 min |
| 30, repeat | 22 | 74.2% | 78.0% | 1.0% | 4.89 | 886 / 910 | 11.4 min |
| **60** | 13 | 74.2% | 78.0% | 1.5% | **4.06** | 703 / 763 | **7.8 min** |
| 100 | 8 | 75.0% | 78.7% | 1.5% | 3.58 | 602 / 675 | 6.3 min |
| 200 | 5 | - | - | - | - | - | step 3 stopped twice (38 and 20 min) |

- **Quality does not depend on the size.** The two runs of size 30 differ in the concept of 20 of the 600 pairs;
  any other size differs from size 30 in 26 to 40 pairs, and the pairs only one of the two gets exact are balanced
  (e.g. size 5: 17 against 9; size 100: 7 against 13), all within the noise.
- **No loss down a long table.** By position in the group, the last third is the best at every size (about 81%
  against 70%), small tables included, so it comes from what sorts last (rows are in `TEST_NAME` order), not from
  the length of the table.
- **Cost falls with the size.** Every call repeats the system prompt (about 5,000 tokens) and some fixed thinking:
  from USD 15.92 at size 1 to 3.58 at size 100 for the same 600 pairs.
- **Time is shortest from 20 to 100.** With 10 workers in parallel, a run lasts about as long as its slowest call.
  The size 30 runs were slower in step 3 (one slow group each).
- **Too large fails, in step 3.** Size 200 was run twice, the second time from scratch with a 20-minute cap.
  Both times step 2 answered all its groups (in under 3 minutes the second time), and step 3 answered the groups
  of 60 rows and less in 2 minutes, but not the groups of 186 rows (it gave up after its retries) and 318 rows
  (no answer in 17 minutes). The same result twice, so not a connection error: step 3 writes much more per row (the
  reason, the alternatives, the thinking over the candidates). The largest group that came back in step 3 had
  156 rows (size 100). A failed attempt is billed but not in the logs. Size 500 was not run.

**Conclusion.** `group_size: 60` and `max_rows: 150` in `settings.yaml`: the quality of any size, a quarter of the
cost of one analyte per call, and below the calls that fail. The size counts `TEST_NAME`s, but step 3 fails on
rows (a name with many units makes a group longer), so `1_GroupCodes` also splits a branch with more than
`max_rows` pairs. On all of `mapped-1` (3,694 names, 5,647 pairs) this gives 110 groups, the largest 60 names
and 105 rows, so the row limit is a guard rather than a common cut.
