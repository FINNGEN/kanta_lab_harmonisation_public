# 3_FindConceptId

Turns the guessed names into concept ids: searches each guess in Hecate, then one LLM call per group chooses,
for each pair, one of the real concepts found, with the reason and a confidence.

## Inputs

- `DATA/Batch_AgentMapping/settings.yaml` — the `llm` section, and `3_FindConceptId`:
  `hecate_candidate_limit` (concepts asked per guess), `hecate_score_threshold` (the minimum score of a
  candidate), `hecate_workers` (searches in parallel), `pos_neg_share` and `above_below_share` (the shares of
  records that make a pair read as qualitative, or as quantitative, in 5).
- `DATA/Batch_AgentMapping/2_GuessLoincName/codesWithLoincNames.tsv`.
- `DATA/3_Target/4_BuildTargetTable/targetTable.tsv` — whether a candidate is a concept of the target, its name
  and its target unit.
- `scripts/systemPrompt.md` — the system prompt of the choice.
- The Hecate API (`https://hecate.pantheon-hds.com`): the candidate concepts, and how many records use each one in
  the OHDSI network (`record_count`).

## Outputs

- `DATA/Batch_AgentMapping/3_FindConceptId/codesWithConceptIds.tsv` — `codesWithLoincNames.tsv` with:

| Column | Description |
|---|---|
| `concept_id` | the chosen concept; empty when no candidate is right |
| `concept_source` | `llm`, or `test_name_with_unit` when the pair has no unit and took the concept of its `TEST_NAME` with a unit (step 5 of Action) |
| `concept_name` | its name: of `targetTable.tsv` for a concept of the target, else of Hecate |
| `vocabulary_id` | its vocabulary |
| `in_target` | `TRUE` when the concept is in `targetTable.tsv` |
| `target_gap` | `TRUE` when the chosen concept is not in the target: the right concept for the pair is missing from `3_Target` |
| `target_unit` | the target unit of the concept (`harmonised_unit` of `targetTable.tsv`) |
| `confidence` | `high`, `medium` or `low`; empty when there is no concept |
| `alternative_mapping` | when the LLM is not sure: at most 3 alternatives or doubts separated by `; `, each `<concept_id> <concept_name>: <reason>` (a candidate of the group) or `doubt: <reason>`; for a pair that took the concept of its `TEST_NAME` with a unit, the LLM's own answer for it comes first |
| `reason` | why each part of the concept is right (component, property, system, method), one clause each separated by ` ; `; when there is no concept, what blocked it |
| `n_candidates` | how many candidates the group was shown |

- `DATA/Batch_AgentMapping/3_FindConceptId/hecateCandidates.tsv` — every Hecate search made (`value` the
  guess, `concept_id`, `concept_name`, `vocabulary_id`, `concept_code`, `score`, `record_count`), a cache: a guess already in
  it is not searched again. Not filtered by score.
- `DATA/Batch_AgentMapping/3_FindConceptId/reflections.md` — one `# Group <id>` section per group: what
  could not be mapped, and where the candidates missed the right concept.
- `DATA/Batch_AgentMapping/3_FindConceptId/groupsCache/` — per group, the answer, the exact prompt and the
  hash of the cache.
- `DATA/Batch_AgentMapping/3_FindConceptId/log.txt` — the run log, with the cost of the calls.

## Action

1. **Hecate.** Every distinct guess is searched for standard concepts of the `Measurement` domain, of any
   vocabulary (without the standard filter the top hit is often a deprecated concept). The hits are cached.
2. **Candidates.** The hits of all the guesses of a group with a score of at least `hecate_score_threshold`,
   pooled and deduplicated by `concept_id` (best score): the right concept for one pair is often what a similar
   code's guess found. Each candidate is shown with its vocabulary, `in_target`, target unit, score and
   `record_count` in the OHDSI network. A concept outside the target stays a candidate: when it is the right one, the pair is reported with
   `target_gap` = `TRUE`.
3. **Choice.** One LLM call per group with the candidates and the rows (with the guess). The prompt has the
   same evidence rules as `2_GuessLoincName`, and says that the guess only fetched the candidates and has no
   authority (the row is read again first); that precision must be earned by the name (a narrower specimen only
   when the code states it; a method only when the code states it or the values make it clear, otherwise the
   candidate with no method); that the `f` prefix takes a `--fasting` concept and a time point in the code
   (`-0`, `-60`, `-120`, `-Dj`) its challenge concept, when among the candidates; that a row with no unit and no
   values still gets a concept, `[Presence]` when it reads as qualitative (`-O`, an immunoblot `bl`, or 80% of
   its records written as positive / negative in `pos_neg_p`; half written `ABOVE` / `BELOW` means a quantitative
   test),
   otherwise the form Finnish laboratories report the analyte in, with a lower certainty; that
   the `record_count` only breaks ties; that a concept of the target is preferred, and one outside the target is
   chosen only when nothing in the target fits as well; and that the id is left empty only when no candidate has
   the right analyte, with the reason of what blocked it.
4. **Validation.** An id that was not among the candidates of its group is discarded (logged); the name,
   vocabulary, `in_target` and target unit come from the candidates, not from the model; an answer whose name
   is not that of its id is logged. `confidence` other than `high`, `medium` or `low`, or with no concept, is
   left empty. Unknown, repeated or missing `row_id`s are handled as in `2_GuessLoincName`.
5. **Pairs with no unit.** A pair with no `UNIT` takes the concept (and confidence) of the same `TEST_NAME` with a
   unit, the one with the most records when there are several (`concept_source` = `test_name_with_unit`): it is
   the same test, and the missing unit is a gap of the extract. The answer of the LLM for it is replaced, also when most of its
   values are missing (in the evals, 288 of 291 such pairs with more than 80% missing values are quantitative in the
   reference). Unless the pair reads as qualitative and the LLM chose a concept that needs no unit (no target
   unit: a qualitative concept or a panel), which the pair then keeps. A pair reads as qualitative when its code
   does (the `-O` suffix, an immunoblot `bl` ending, `kval` in the `LongName`) or when at least `pos_neg_share` of
   its records were written as positive or negative (`POS` + `NEG` in `pos_neg_p`), and never when at least
   `above_below_share` were written above or below a limit (`ABOVE` + `BELOW`: censored numbers). In the mapped
   pairs with no unit, 76% of those with over 80% `POS` + `NEG` are `[Presence]`, against 60% between 50% and 80%;
   of all the mapped pairs with over 50% `ABOVE` + `BELOW`, 443 are quantitative and 9 `[Presence]`.

## How to run

```
./SCRIPTS/Batch_AgentMapping/3_FindConceptId/run.sh DATA --env build
```
