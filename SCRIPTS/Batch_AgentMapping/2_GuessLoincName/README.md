# 2_GuessLoincName

Guesses the LOINC Long Common Name of every pair, with one LLM call per group. The name is a **search query**,
not a verdict: `3_FindConceptId` sends it to Hecate and has the LLM choose among the real concepts found.

## Inputs

- `DATA/Batch_AgentMapping/settings.yaml` — the `llm` section (`provider`, `model`, `workers`,
  `timeout_seconds`).
- `DATA/Batch_AgentMapping/1_GroupCodes/codesGrouped.tsv`.
- `scripts/systemPrompt.md` — the system prompt: the LOINC-expert role, the Finnish lab code system, the
  columns of the table, how to read the evidence, and how LOINC builds a Long Common Name.

## Outputs

- `DATA/Batch_AgentMapping/2_GuessLoincName/codesWithLoincNames.tsv` — `codesGrouped.tsv` with
  `loinc_name_guess`: the name the model expects LOINC to give the test,
  `<Component> [<Property>] in <System> by <Method>` (e.g. `Creatinine [Moles/volume] in Serum or Plasma`, a
  panel as `CBC panel - Blood by Automated count`). Empty only when the code carries no usable hint.
- `DATA/Batch_AgentMapping/2_GuessLoincName/reflections.md` — one `# Group <id>` section per group: the
  ambiguities and data problems the model met.
- `DATA/Batch_AgentMapping/2_GuessLoincName/groupsCache/` — per group, the answer (`<id>.json`), the exact
  prompt (`<id>_prompt.md`) and the hash that decides whether the cache is still valid (`<id>.hash`).
- `DATA/Batch_AgentMapping/2_GuessLoincName/log.txt` — the run log, with the cost of the calls.

## Action

Each call is the system prompt plus the rows of the group as a markdown table (`row_id`, the pair, its
evidence). The model returns only the guessed name per `row_id` and a reflection, never the table back, so it
cannot alter the data; an unknown or repeated `row_id` is dropped and a missing one leaves the name empty
(logged).

The prompt asks for a name whenever the code gives anything to work with: a near miss still retrieves the right
concepts, an empty name retrieves nothing. Its evidence rules: the name is the source of truth (the prefix and
suffix meanings are derived from it); missing values say nothing about the scale; nothing is borrowed from
another row of the group; with values and a unit that disagree, the unit is distrusted first; some units are
ratios (`mmol/mol`, `mg/mmol`, `ml/min/173m2`); a repeated lowest decile is a detection limit; no method unless
the code states it or the values make it clear, no challenge or narrower specimen the code does not state; the `f`
prefix and a time point in the code (`-0`, `-60`, `-120`, `-Dj`) are written after a double dash (`--fasting`,
`--baseline`, `--2 hours post dose glucose`, ...); a bundle is named as a panel.

The calls run in parallel (`workers`); the cache makes a rerun free, and a changed prompt, schema, provider or
model sends the groups again (see `../README.md`).

## How to run

```
./SCRIPTS/Batch_AgentMapping/2_GuessLoincName/run.sh DATA --env build
```
