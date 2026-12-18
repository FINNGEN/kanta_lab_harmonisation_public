# 1_GroupCodes

Takes the pairs to map, gathers what is known about each one, and groups them by the string distance of what their
`TEST_NAME` measures (the analyte read from the code and the national code list), so the next steps send a group of
codes of the same or similar analytes to the LLM at once (a neighbour helps to read a truncated or run-together name,
and to tell apart the same analyte in another specimen).

## Inputs

- `DATA/Batch_AgentMapping/settings.yaml` — `codes: file` (the codes file, in the same folder), `codes:
  n_codes` (take only the first n pairs; empty for all), `1_GroupCodes: group_size`, `max_rows` (empty for no limit)
  and `n_groups` (empty for all).
- `DATA/Batch_AgentMapping/codesToMap.tsv` — the pairs to map, `TEST_NAME` and `MEASUREMENT_UNIT`, in
  priority order.
- `DATA/1_Input/1_BuildKantaAgregatedTable/kantaAgregatedTable.tsv` — the Kanta summary of each pair.
- `DATA/2_Harmonisation/unitFix.tsv` — the corrected `UNIT` of a pair whose `MEASUREMENT_UNIT` is wrong.
- `SCRIPTS/Batch_AgentMapping/0_SourceLabelingData/` (data the step reads, not an output) — `lab_codes_kodistopalvely.tsv`, `code_prefixes.tsv`,
  `code_suffixes.tsv`.

## Outputs

- `DATA/Batch_AgentMapping/1_GroupCodes/codesGrouped.tsv` — one row per pair:

| Column | Description |
|---|---|
| `row_id` | the key of the pair in the next steps (the LLM answers by it) |
| `group_id` | the group of the pair; one LLM call per group |
| `TEST_NAME`, `MEASUREMENT_UNIT` | the pair, as in the Kanta summary |
| `UNIT` | the unit to map: the `UNIT` of `unitFix.tsv` when it fixes the pair, else `MEASUREMENT_UNIT` |
| `n`, `n_subjects` | records and subjects |
| `unit_share` | the share of the records of the `TEST_NAME` in this `MEASUREMENT_UNIT`, over all the Kanta summary |
| `evidence_level` | `name+unit+values`, `name+unit`, `name+values` or `name`: what the pair has besides its name |
| `value_missing_p` | percentage of records with no value |
| `value_deciles` | the 9 deciles of the values, e.g. `[6, 8, 9, 14, 30, 90, 166, 432, 2240]` |
| `reference_ranges` | the mean reference range per demographic bin, e.g. `AF[3.5,5.1] AM[3.5,5.1]` |
| `test_outcome` | the counts of the abnormality flags, e.g. `N[94];A[37]` |
| `pos_neg_p` | the share of the records whose result text reads as positive, negative, above or below a limit (`test_pos_neg` of the Kanta summary over `n`), e.g. `POS 4%, NEG 92%`; `<1%` under 1% |
| `LongName` | the long name of the national lab code list, joined on the abbreviation in lower case with no spaces (the distinct names of an abbreviation joined with `; `) |
| `analyte_meaning` | only when `LongName` is empty: the analyte part of the code (without its specimen prefix, e.g. `ab-k` -> `k`) looked up in the analyte parts of the national abbreviations, with the analyte part of their LongName (`Kalium`); from the national list only, never from the mappings |
| `prefix_meaning` | the meaning of the 1 or 2 letters before the first `-` (the longer wins) |
| `suffix_meaning` | the meaning of the longest suffix of `code_suffixes.tsv` that ends the `TEST_NAME` |
| `group_key` | what the `TEST_NAME` measures, the key it is grouped by (see Action), e.g. `natrium` for `p-na` and `u-na` |
| `group_path` | the path of the group in the dendrogram (see Action) |

- `DATA/Batch_AgentMapping/1_GroupCodes/log.txt` — the run log.

## Action

1. Takes the first `n_codes` pairs of the codes file. A pair that is not in the Kanta summary is dropped (logged).
2. Adds the evidence above. Nothing about the current mappings is added.
3. Gives each `TEST_NAME` a `group_key`, what it measures read from its spelling:
   - the national analyte name when the national list knows the code: the analyte part of the LongName of its
     abbreviation, else of the analyte part of the code (`ab-k` -> `kalium`); lower case, only letters and digits;
   - otherwise the analyte part of the code: without a specimen prefix of `code_prefixes.tsv` and without `-o`
     (`fp-krea` -> `krea`).
   No LLM and nothing from the mappings.
4. Groups the distinct keys: when all the `TEST_NAME`s are at most `group_size` and all the pairs at most
   `max_rows`, they are one group; otherwise the
   pairwise Levenshtein distances of the keys (`utils::adist`), divided by the length of the longer key (one letter
   apart weighs more in a short key), are clustered (`hclust`, Ward linkage: average linkage gives one giant
   cluster) and the dendrogram is walked from the root, keeping a branch as a group as soon as it holds at most
   `group_size` `TEST_NAME`s and at most `max_rows` pairs (the rows of the LLM table), and splitting it otherwise.
   Both limits come from the group size experiment (`../designChoices.md`): step 3 gets no answer for a table of
   much more than 150 rows. A key is never split, so a key over either limit would be a group of its own (logged
   as a warning). `group_path` is the path of child choices from the root (`1.2.1`:
   first child, then second, then first); `group_id` numbers the groups in `group_path` order. The pairs of a
   `TEST_NAME` are always in the same group.
5. With `n_groups`, keeps only that many groups, evenly spaced over the `group_id`s (a test on part of the pairs).
   The kept groups keep their `group_id` and `row_id`, so their prompts, and their cached answers, are those of
   the full run.

## How to run

```
./SCRIPTS/Batch_AgentMapping/1_GroupCodes/run.sh DATA --env build
```
