# Batch_AgentMapping

Maps many `TEST_NAME[UNIT]` pairs at once, as a first suggestion: for each pair of a given list, a `concept_id`,
the `reason` it was chosen and a `confidence` (`high`, `medium`, `low`). It is the **map** action of the
[Harmonisation workflow](../../README.md#harmonisation-workflow), done in bulk; finding an alternative mapping for
one pair with an error is done by the `fix-errors` skill instead.

It does not choose the pairs to map (that is the list in `DATA/Batch_AgentMapping/codesToMap.tsv`), and it
never edits `DATA/2_Harmonisation/mapping.tsv`: its result is a table of proposals.

Instead of asking an LLM for the concept directly, the space is narrowed in three steps:

| Step | What it does | Writes |
|---|---|---|
| [`1_GroupCodes`](1_GroupCodes/README.md) | gathers the evidence of each pair (Kanta summary, national lab code list) and groups the pairs by the string distance of what their `TEST_NAME` measures (the analyte part of the code, or its national analyte name) | `codesGrouped.tsv` |
| [`2_GuessLoincName`](2_GuessLoincName/README.md) | one LLM call per group: guesses the LOINC Long Common Name of each pair, as a search query | `codesWithLoincNames.tsv` |
| [`3_FindConceptId`](3_FindConceptId/README.md) | searches each guess in Hecate, then one LLM call per group chooses among the real concepts found | `codesWithConceptIds.tsv` |

## Data

Everything is under `DATA/Batch_AgentMapping/`:

- `settings.yaml` — the settings of the three steps: the codes file and how many of its pairs to take, the
  LLM (`provider`: `claude_code` for the `claude` CLI, `google_vertex` for Gemini on Vertex AI, ...; `model`;
  `location`, the Vertex location, e.g. `global` for the models served only there; `workers`), the group size (`group_size` names and `max_rows` pairs per group) and how many groups to send (`n_groups`, for a test on part of the pairs), and the
  Hecate search.
- `codesToMap.tsv` — the pairs to map (`TEST_NAME`, `MEASUREMENT_UNIT`), in priority order.
- `1_GroupCodes/`, `2_GuessLoincName/`, `3_FindConceptId/` — the results of each step, with its `log.txt`.

Eval runs are under `SCRIPTS/Batch_AgentMapping/evals/` (see its [README](evals/README.md)); the choices they decided (model, prompt rules, grouping, group size) are in [designChoices.md](designChoices.md).

The current mappings are never shown to the LLM: each pair is decided from its own evidence.

## Data of the scripts

`0_SourceLabelingData/` holds data from outside the repo that step 1 reads (it is part of the method, not
of the mapping, so it is under `SCRIPTS/`): the national lab code list (`lab_codes_kodistopalvely.tsv`,
Kodistopalvelu), the meanings of the prefixes and suffixes of the codes (`code_prefixes.tsv`, `code_suffixes.tsv`).
Copied from the previous version of the project (commit `1912eb6`, `DATA_v4/SourceLabelingData`).

## Shared code

`scripts/` holds the code the steps share:

- `llm.R` — reads `settings.yaml`, builds the chat client of the chosen provider, and runs one LLM call per
  group in parallel. The answer of each group is cached in `groupsCache/<group_id>.json` of the step, with the
  exact prompt in `<group_id>_prompt.md` and a hash of the prompt, the schema, the provider and the model in
  `<group_id>.hash`: a group is sent again only when that hash changes, so a rerun is free and an edited
  prompt or another model is never answered from an old cache.
  For `google_vertex`, the price of the model is fetched from Google's Cloud Billing Catalog when a step starts (the
  online text SKUs, Global or Regional by the endpoint) and replaces ellmer's own price for it: ellmer's table lags
  behind Google (no price for the newest models, which then cost 0 in the log, and introductory prices kept after
  they end). The log has the price taken, and per step the cost and the input and output tokens (thinking included).
- `claudeClient.R` — the `claude` CLI wrapped as an ellmer client: one model turn with no tools
  (`--tools ""`), the step's own system prompt (`--system-prompt`), no local configuration (`--safe-mode`), and
  the answer constrained by `--json-schema`, translated from the same ellmer type the other providers use.
- `ellmerFix.R` — a patch of ellmer's Google credential discovery, for Vertex AI on a VM.
- `hecate.R` — the client of the Hecate search (standard `Measurement` concepts of any vocabulary).

## How to run

```
./SCRIPTS/Batch_AgentMapping/1_GroupCodes/run.sh DATA --env build
./SCRIPTS/Batch_AgentMapping/2_GuessLoincName/run.sh DATA --env build
./SCRIPTS/Batch_AgentMapping/3_FindConceptId/run.sh DATA --env build
```

`--block-dir <folder>` runs the steps on another folder with the same layout instead of
`DATA/Batch_AgentMapping` (its `settings.yaml`, codes file and step outputs), e.g. an eval run (`evals/scripts/runEval.sh` does this):

```
./SCRIPTS/Batch_AgentMapping/1_GroupCodes/run.sh DATA --env build --block-dir SCRIPTS/Batch_AgentMapping/evals/runs/iteration-1/sonnet
```

`--env` loads `ENVIRONMENTS/<ENV_NAME>.env`, which holds the Google credentials `google_vertex` needs;
`claude_code` needs none, only the `claude` CLI on `PATH`.
