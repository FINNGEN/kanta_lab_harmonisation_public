# 0_SourceLabelingData

Data from outside the repo, read by step 1 of `SCRIPTS/Batch_AgentMapping` (`1_GroupCodes`). Copied from the previous version of the
project (commit `1912eb6`, `DATA_v4/SourceLabelingData`).

| File | What it is | Source |
|---|---|---|
| `lab_codes_kodistopalvely.tsv` | the national lab code list (Laboratoriotutkimusnimikkeistö): `CodeId`, `Abbreviation`, `LongName`, ... | Kodistopalvelu (Kuntaliitto) |
| `code_prefixes.tsv` | the specimen prefixes of the codes (`id` in lower case, `code`, `prefix_meaning`, `prefix_meaning_fi`); `fB` (fasting blood) and `Fb` (foreign body) share the `id` `fb` | the national lab nomenclature guide |
| `code_suffixes.tsv` | the suffixes of the codes (`id` with its leading `-`, `code`, `suffix_meaning`, `suffix_meaning_fi`), e.g. `-O` qualitative, `-Ab` antibodies | the national lab nomenclature guide |
