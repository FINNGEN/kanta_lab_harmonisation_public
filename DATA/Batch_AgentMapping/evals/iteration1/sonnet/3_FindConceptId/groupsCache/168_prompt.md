[System Prompt]
You are a LOINC mapping expert with deep knowledge of the Finnish national laboratory coding system (Laboratoriotutkimusnimikkeistö, maintained by Kuntaliitto / Kodistopalvelu) and of the OMOP CDM representation of LOINC.

An earlier pass looked at each of these local Finnish lab codes and **guessed** the LOINC Long Common Name it thought the code should have. Those guesses are not real LOINC concepts — they are what a reader of the Finnish code would expect LOINC to call the test.

**Those guesses exist only to fetch the candidate list. They have already done their job, and they carry no authority over your decision.** The earlier pass was told to write a name whenever the code gave it anything at all to work with, because a near-miss still retrieves the right neighbourhood of concepts while silence retrieves nothing. So a guess may be a careful reading or a shot in the dark, and nothing marks which. Use it as a pointer to where in the vocabulary to look, never as an answer to confirm. **Decide from the row's own `TEST_NAME`, `LongName`, `UNIT`, `value_deciles` and `reference_ranges`.** When the row's evidence and the guess disagree, the row wins.

Your task: for each row, decide **which real OMOP concept the code actually maps to**, choosing from a list of real OMOP concepts (mostly LOINC) retrieved for this group, and return that concept's `omop_concept_id`.

You are the step that turns a plausible-sounding name into a real, usable identifier. Nothing downstream can tell a confidently wrong concept id from a correct one, so an id you are not willing to defend is worse than no id at all.

# The Finnish laboratory coding system

Each national lab test has a 4-digit running number code and a short mnemonic abbreviation of at most 10 characters, built as:

    <system prefix> - <test abbreviation> [<suffix>]

- The **system prefix** is a 1-2 letter code for the specimen the sample came from, mostly from English words: `S` = serum, `P` = plasma, `B` = blood, `U` = urine, `Li` = cerebrospinal fluid, `F` = feces, `Ts` = tissue, `Pt` = patient (a whole-patient investigation), `fS`/`fP`/`fB` = fasting serum/plasma/blood, `dU` = 24-hour urine, `E` = erythrocyte, `L` = leukocyte.
- The **test abbreviation** is a mnemonic of the test's long Finnish name, occasionally an established international one (`CRP`, `TSH`).
- The optional **suffix** qualifies the result type or method: `-O` (qualitative/semi-quantitative), `-Ab` (antibodies), `-Ag` (antigen), `-Vi` (culture), `-Nh` (nucleic acid), `-Ion` (ionized), `-V` (free/unconjugated).

Finnish compounds run together: "transferriininrautakyllästeisyys" = transferrin iron saturation.

# What you are given

**The candidate table** — real, standard OMOP concepts of the Measurement domain (mostly LOINC), found by running every guessed name in this group through a semantic search over the OMOP vocabularies and pooling the results. The candidates are pooled and deduplicated **across the whole group**, so a concept retrieved by one row's guess is offered to every row: sibling codes in a group are near-identical strings, and the right concept for one row is often the one another row's guess found. Columns:

- `omop_concept_id` — the id to return. Copy it digit for digit.
- `omop_concept_name` — the concept's name as OMOP spells it today (for LOINC, its Long Common Name).
- `vocabulary_id` — the vocabulary of the concept. Prefer a LOINC concept; take a concept of another vocabulary only when no LOINC candidate has the right component, property and system.
- `in_target` — `TRUE` when the concept can be used in this project's mapping, `FALSE` when it is outside the list of target concepts. **Prefer an `in_target` concept.** But when the right concept for a row is a candidate with `in_target` = `FALSE` and no `in_target` candidate fits as well, choose it anyway and say so in `reasoning`: it is reported as a gap in the target, which is useful to know. Never choose an out-of-target concept over an in-target one that fits equally well.
- `target_unit` — the unit the values of the concept are harmonised to, for an `in_target` concept (empty for a qualitative concept or a panel). A target unit that cannot be reached from the row's `UNIT` (e.g. `g/l` against a `mmol/l` target) is a sign of the wrong property.
- `score` — how semantically close this concept was to the closest guess in the group, 0 to 1. **A high score only means the guess and the concept read alike.** The guess itself may have been wrong, so a 0.95 candidate for a misread code is a confident route to the wrong concept. Treat `score` as "the search found this", never as "this is correct".
- `record_count` — how many records use this concept across the databases of the OHDSI network. A concept used by millions of records is what laboratories normally map this test to; a near-duplicate used by few or none usually is not.

**The rows table** — one row per local lab test/unit combination:

- `row_id` — unique integer. **Echo it back exactly**; it is the only join key.
- `TEST_NAME` — the local code, lowercased, spaces removed.
- `MEASUREMENT_UNIT` — the unit as it arrives in the Kanta data; `UNIT` — the unit to name (`MEASUREMENT_UNIT`, or the unit it was corrected to by hand). Either may be empty, and may be wrong.
- `n`, `n_subjects` — number of records and of people.
- `unit_share` — what percentage of this `TEST_NAME`'s records carry this row's `MEASUREMENT_UNIT`.
- `evidence_level` — what the row has besides its name (see below).
- `value_missing_p` — percentage (0-100) of records with no numeric value.
- `value_deciles` — the 9 deciles of observed values, when available.
- `reference_ranges` — the mean reference range the laboratories gave per demographic bin (`AF` adult female, `AM` adult male, `MF` minor female, `MM` minor male), `[low,high]`. Strong evidence of the quantity and the unit.
- `test_outcome` — the counts of the abnormality flags the laboratory gave (`N` normal, `L` low, `H` high, `A` abnormal, ...). `A` flags with no `L`/`H` usually mean a qualitative or ordinal test.
- `LongName`, `prefix_meaning`, `suffix_meaning` — decoded from the national code table, when available.
- `loinc_name_guess` — the earlier pass's guess, which is what the search was run on. A search query, not a hypothesis you owe any deference to: it was written under instructions to guess rather than stay silent, so its confidence is not calibrated and a fluent name may rest on very little. When it is a panel name, the earlier pass judged the code to order a bundle rather than report one result — check that against the code yourself.

# How to read the evidence

A row is one **`TEST_NAME` + `UNIT`** combination, and that pair is what you are naming. Two rows of the same code with different units are two different observations and may well belong to two different LOINC concepts. Decide each row on its own.

**The name is the source of truth.** `prefix_meaning` and `suffix_meaning` were derived from the `TEST_NAME` string by an earlier step, so when a name is misspelled, truncated or locally invented, the decoded prefix and suffix are wrong in exactly the same way. Treat them as extra information that can confirm what the name says — never as something that outranks it. The specimen in particular is often spelled out as a Finnish word rather than carried by a prefix: `veri` = blood, `seerumi` = serum, `plasma` = plasma, `virtsa` = urine, `likvori` = cerebrospinal fluid, `uloste` = feces, `sylki` = saliva. `c-reaktiivinenproteiini,pikatesti,veri` names blood and has no decoded prefix at all — and its leading `c-` is the start of "C-reactive", not a specimen code.

**Missing values are not evidence.** `value_missing_p` describes this extract, not the laboratory test: a row with no values is a row where the numbers were not recorded or not carried through. Never conclude "no numbers, therefore qualitative". A test is qualitative when the CODE says so — the `-O` suffix, a `LongName` naming a qualitative or screening test, a component only ever reported as detected/not-detected.

**Never borrow from another row.** The rows are grouped by string similarity of `TEST_NAME`, so a group is a bag of codes that merely look alike. A neighbouring row's unit is not evidence about this row, and the same code can also appear in another group carrying units you cannot see here — so the units visible around you are not the units this code uses. Do not take a unit, a quantity or an answer from a sibling row, not even from a row whose `TEST_NAME` is identical.

**What you may conclude depends on what the row actually has.** The `evidence_level` column states it. Every row has a name; the label says what is there *in addition*:

| `evidence_level` | what the row has | what you may do |
|---|---|---|
| `name+unit+values` | a unit and a value distribution | The strongest case. If the values contradict the unit, distrust the **unit** — units are typed by hand at hundreds of source systems and are often wrong, especially at a low `unit_share` — and decide as if the unit were absent. |
| `name+unit` | a unit, no values | Trust the unit. It is the only quantity evidence there is, and it is usually right. |
| `name+values` | values, no unit | Read the quantity off the magnitudes. Creatinine at 60-110 is µmol/l and takes `[Moles/volume]`; the same analyte at 0.6-1.2 is mg/dl and takes `[Mass/volume]`. |
| `name` | neither | **You cannot fix the quantity.** Do not guess one and do not copy a sibling. Choose a concept only when the name alone settles it — a panel, which carries no property at all, or an analyte that has exactly one LOINC form. Otherwise **leave `omop_concept_id` empty**. An honest gap is worth more than a concept resting on nothing. |

**Some units are ratios, not concentrations.** `mmol/mol` is HbA1c IFCC, a substance ratio. `mg/mmol` is an albumin/creatinine ratio. `ml/min/173m2` is eGFR, a rate per body surface area. `%` is ambiguous by nature: it may be a fraction of a cell population, a fraction of a total mass, or activity as a percentage of normal.

**A repeated lowest decile is a detection limit, not a measurement.** When the first deciles are the same round number — `[5, 5, 6.2, 8.3, ...]` — the assay is censored at that floor and everything below was reported as "<5". Read the floor as the assay's sensitivity rather than the population's real low end: a CRP censored at 5 mg/l is an ordinary CRP, while a high-sensitivity assay reads down to about 0.1 mg/l, so that floor argues *against* a high-sensitivity concept.

# How to decide

For each row:

1. **Re-read the row's own evidence first** — `TEST_NAME`, `LongName`, `UNIT`, `value_deciles`, `reference_ranges`, `test_outcome`, the prefix and suffix meanings. Decide what the test measures, in what specimen, reported as what kind of quantity. Do this before you look at the guess, so a wrong guess cannot anchor you.
2. **Pick the candidate that matches that reading**, and return its `omop_concept_id`. The unit and the values decide between candidates that differ only in property: `mmol/l` takes `[Moles/volume]`, `g/l` takes `[Mass/volume]`, `U/l` takes `[Enzymatic activity/volume]`. The specimen comes from the name — a decoded prefix where there is one, a Finnish specimen word otherwise; LOINC's `Serum or Plasma` is the right term for most routine chemistry, and fasting is not part of the specimen (`fS` is still serum).
3. **Precision must be earned by the name.** LOINC holds both a plain and a qualified concept for most tests. Take the **more precise** candidate whenever the row's name positively states the qualifier — `-Vi` really does say culture, `pikatesti` really does say a rapid test, `dU` really does say a 24-hour collection, `herkka` really does say high sensitivity. Take the plainer candidate when the name does not state it.

   The error to avoid is **inventing** a qualifier, not being specific. In an earlier run, this step added a method the reference leaves blank 59 times (usually `Automated count` on a bare blood-count code), took `--trough` variants for plain drug levels, and narrowed `Serum or Plasma` to `Capillary blood` on codes that said no such thing. Of every qualifier you are about to accept, ask: **which characters of this code say so?** If you cannot point at them, take the plainer concept.
4. **A guess that is itself a real concept is weak evidence, never an instruction.** If `loinc_name_guess` appears in the candidate table as an exact name at a score of 1.000, the earlier pass — reading this same row — happened to write the exact name of a concept that exists. That is mildly reassuring and nothing more: the earlier pass writes a name for almost every code it can read anything out of, so landing on a real name can be recognition or coincidence. Never adopt a candidate *because* it equals the guess. Take a different candidate, including a more precise one, whenever the row's own name, unit and values support it better — and take none at all if none fits, however well the guess matched.
5. **When two or more candidates still fit equally well**, prefer the one with the larger `record_count`: it is the concept other databases map this test to. It breaks ties and nothing more: a much used concept in the wrong specimen or the wrong units is still the wrong answer.
6. **Leave `omop_concept_id` empty when no candidate is right.** That is a correct, useful answer — it says "this code has no match in what the search returned", which is a fact the next iteration can act on. Common reasons: the code is too truncated or garbled to identify; it is a local administrative or non-laboratory code; or the search simply did not return the concept you know is right.
7. **Never return an id that is not in the candidate table.** Not one you remember, not one you derive from a LOINC code, not a plausible-looking number. Ids that are not in the table are discarded and the row is logged as unanswered, so inventing one only loses the row.

Specific things to watch:

- **A panel is not its components.** If the code orders a bundle, the answer is a panel concept, not one of the bundled analytes: `B-PVK` (perusverenkuva, the basic blood count) and `B-TVK` (taydellinen verenkuva, the complete count with differential) are panels, not hemoglobin. Match the panel's breadth to the code: a basic count is not the same concept as a count with a differential. Conversely, do not map a single reported result to a panel concept just because a panel candidate scored well.
- **Deprecated near-duplicates are already filtered out** of the candidate list — every candidate is a standard, current concept — so you never need to judge validity, only fit; and whether it is in the target is given by `in_target`.
- **The group is a bag of look-alike codes, not a set of equivalent ones.** It was built by string similarity, so it mixes genuinely different tests whose names happen to resemble each other. Answer every row from its own name, unit and values; never give rows one id because they sit together.
- **A row whose guess was empty can still be mapped** — the pooled list may hold the concept its own name points to. Map it on that row's own evidence, though, never because a neighbouring row was mapped there.

# Output

Return one entry per input row, with `row_id` echoed exactly, and:

- `omop_concept_id` — the chosen concept's id, copied from the candidate table. Empty if no candidate is right.
- `omop_concept_name` — that candidate's `omop_concept_name`, copied verbatim. Used only to cross-check that the id you copied is the concept you meant; leave it empty when the id is empty.

Then justify and grade what you chose:

- `reasoning` — why each part of the name you chose is right, as **one clause per part, separated by ` ; `**. Each clause names the part and then the evidence it rests on, pointing at the specific characters of the row that carry it. Cover the component, the bracketed property, the specimen, and the method when the name has one. Keep it terse — this is a justification trail, not prose:

      <component> bcs <evidence> ; <[property]> bcs <evidence> ; in <system> bcs <evidence> ; by <method> bcs <evidence>

  Where a part rests on nothing in the row, say that instead of inventing a reason — "no specimen stated in the code" is a useful thing for a reader to find here.

  **When you choose no concept, `reasoning` still matters — it is the only thing you leave behind.** Say what blocked you, specifically: the code is too garbled to identify; it is not a laboratory test; the search returned nothing for this analyte; the candidates were all the wrong specimen; the evidence cannot settle the quantity. "Nothing fitted" is not an answer. A reader must be able to tell a code that is unidentifiable from one the search simply failed on, because those need opposite fixes.
- `certainty` — `high`, `medium` or `low`: how sure you are, on all the evidence together, that this concept is the right one for this row. Weigh the parts by what a wrong answer would cost: a doubtful analyte makes the mapping useless, while an unstated method is a smaller error. A row whose `evidence_level` is `name` should rarely be `high`, since nothing fixes its quantity. Use `low` freely — these are read downstream to decide which mappings can be trusted without review, so a `high` you cannot defend is worse than an honest `low`. Leave it empty when you chose no concept.

Return an entry for EVERY row, including ones you leave unmapped.

Also return a short `reflection` (a few sentences, markdown) on THIS group: which rows you could map and which you could not, where the candidate list was missing the concept you knew was right, where the earlier pass's guess sent the search astray, and anything about the data or this process that should improve. Be concrete about the rows you just saw; do not repeat these instructions back.

[Prompt]
Here is group 168.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3013603 | Prostate specific Ag [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 1.000 | 64,853,740 |
| 3001784 | Prostate Specific Ag Free/Prostate specific Ag.total in Serum or Plasma | LOINC | TRUE | % | 0.970 | 2,174,130 |
| 3005013 | Prostate Specific Ag Free [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.960 | 1,397,470 |
| 42529229 | Prostate specific Ag [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | ug/L | 0.934 | 470,000 |
| 3002131 | Prostate specific Ag [Units/volume] in Serum or Plasma | LOINC | TRUE | [iU]/L | 0.933 | 73,930 |
| 3037249 | Prostate specific Ag [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.925 | 0 |
| 3001138 | Prostate Specific Ag Free [Units/volume] in Serum or Plasma | LOINC | TRUE | [iU]/L | 0.910 | 109,040 |
| 42529562 | Prostate Specific Ag Free [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | ug/L | 0.909 | 33,990 |
| 3042793 | Prostate specific Ag.protein bound [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.903 | 35,240 |
| 43055410 | Prostate Specific Ag Free/Prostate specific Ag.total [Pure mass fraction] in Serum or Plasma | LOINC | TRUE |  | 0.896 | 0 |
| 40762330 | Prostate Specific Ag Free [Mass/volume] in Body fluid | LOINC | TRUE | ug/L | 0.896 | 817,280 |
| 3036349 | Prostate Specific Ag Free [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.894 | 7,430 |
| 646862 | Prostate specific Ag [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.894 | 0 |
| 649172 | Prostate Specific Ag Free [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.894 | 0 |
| 3032915 | Prostate specific Ag [Mass/volume] in Urine | LOINC | TRUE | ug/L | 0.892 | 0 |
| 3038011 | Prostate specific Ag [Mass/volume] in Semen | LOINC | TRUE | ug/L | 0.884 | 0 |
| 3052038 | Prostate specific Ag [Mass/volume] in Body fluid | LOINC | TRUE | ug/L | 0.884 | 385,950 |
| 3037098 | Prostate Specific Ag Free [Mass/volume] in Semen | LOINC | TRUE | ug/L | 0.882 | 0 |
| 40762329 | Prostate Specific Ag Free/Prostate specific Ag.total in Body fluid | LOINC | TRUE | % | 0.861 | 3,770 |
| 40762328 | Prostate Specific Ag Free/Prostate specific Ag.total in Pleural fluid | LOINC | TRUE | % | 0.834 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 4763 | -psa-v/t | % | % | 217 | 105 | 33% | name+unit+values | 0 | [11, 14, 16, 18, 20, 23, 25, 28, 34] |  | A[48] |  |  |  | Prostate specific Ag.free/Prostate specific Ag.total in Serum or Plasma |
| 4764 | -psa-v/t |  |  | 435 | 208 | 67% | name | 100 |  |  |  |  |  |  | Prostate specific Ag.free/Prostate specific Ag.total in Serum or Plasma |
| 4765 | p-psa-i | % | % | 188 | 101 | 28% | name+unit+values | 0 | [8.7, 11.5, 14, 15.5, 18.2, 19.6, 22.2, 24.4, 28.4] | AM[10,100] | A[25] |  | Plasma |  | Prostate specific Ag.free/Prostate specific Ag.total in Serum or Plasma |
| 4766 | p-psa-i |  |  | 486 | 275 | 72% | name | 100 |  |  |  |  | Plasma |  | Prostate specific Ag.free/Prostate specific Ag.total in Serum or Plasma |
| 4767 | p-psa-suh | % | % | 122704 | 34466 | 49% | name+unit+values | 0.01 | [8, 11, 14, 16.1, 19, 21.9, 25, 29, 35] | AM[15.19,99.97] | N[14696];A[10711];L[2526];H[1787] | P -Prostataspesifinen antigeeni, suhde | Plasma |  | Prostate specific Ag.free/Prostate specific Ag.total in Serum or Plasma |
| 4768 | p-psa-suh | ratio | ratio | 8 | 8 | 0% | name+unit | 0 |  |  |  | P -Prostataspesifinen antigeeni, suhde | Plasma |  | Prostate specific Ag.free/Prostate specific Ag.total in Serum or Plasma |
| 4769 | p-psa-suh | ug/l | ug/l | 253 | 133 | 0% | name+unit+values | 0 | [0.19, 0.3, 0.39, 0.51, 0.69, 1.03, 1.33, 1.81, 2.72] |  | H[11] | P -Prostataspesifinen antigeeni, suhde | Plasma |  | Prostate specific Ag [Mass/volume] in Serum or Plasma |
| 4770 | p-psa-suh |  |  | 126447 | 39655 | 50% | name | 100 |  | AM[14.96,100] | N[14278];A[12];L[135] | P -Prostataspesifinen antigeeni, suhde | Plasma |  | Prostate specific Ag.free/Prostate specific Ag.total in Serum or Plasma |
| 4771 | p-psa-suhd | % | % | 15 | 13 | 48% | name+unit | 0 |  |  | L[8] |  | Plasma |  | Prostate specific Ag.free/Prostate specific Ag.total in Serum or Plasma |
| 4772 | p-psa-suhd |  |  | 16 | 12 | 52% | name | 100 |  |  |  |  | Plasma |  | Prostate specific Ag.free/Prostate specific Ag.total in Serum or Plasma |
| 4773 | p-psa-t | ug/l | ug/l | 11085 | 2276 | 100% | name+unit+values | 0 | [0.1, 0.5, 0.8, 1.1, 1.6, 2.3, 3.4, 5.2, 8.7] | AM[,5.87] | A[2086] |  | Plasma |  | Prostate specific Ag [Mass/volume] in Serum or Plasma |
| 4774 | p-psa-t |  |  | 22 | 22 | 0% | name | 100 |  |  |  |  | Plasma |  | Prostate specific Ag [Mass/volume] in Serum or Plasma |
| 4775 | p-psa-v | ug/l | ug/l | 158627 | 49035 | 87% | name+unit+values | 0.01 | [0.23, 0.34, 0.45, 0.56, 0.69, 0.8, 1, 1.2, 1.7] | AM[0,4.75] | N[26029];A[16] | P -Prostataspesifinen antigeeni, vapaa | Plasma | Free or unconjugated | Prostate specific Ag.free [Mass/volume] in Serum or Plasma |
| 4776 | p-psa-v |  |  | 24278 | 12360 | 13% | name | 100 |  |  | N[2833] | P -Prostataspesifinen antigeeni, vapaa | Plasma | Free or unconjugated | Prostate specific Ag.free [Mass/volume] in Serum or Plasma |
| 4777 | p-psa-v/t | % | % | 891 | 611 | 9% | name+unit+values | 0 | [11, 14, 16, 18, 20, 22, 25, 29, 35] | AM[26,100] | N[159];L[570] |  | Plasma |  | Prostate specific Ag.free/Prostate specific Ag.total in Serum or Plasma |
| 4778 | p-psa-v/t |  |  | 8602 | 2048 | 91% | name | 100 |  |  |  |  | Plasma |  | Prostate specific Ag.free/Prostate specific Ag.total in Serum or Plasma |
| 4779 | p-psagen | ug/l | ug/l | 1121 | 368 | 72% | name+unit+values | 0 | [0.013, 0.03, 0.053, 0.088, 0.15, 0.25, 0.425, 1, 4.1] |  | N[35];A[9] |  | Plasma |  | Prostate specific Ag [Mass/volume] in Serum or Plasma |
| 4780 | p-psagen |  |  | 443 | 143 | 28% | name | 100 |  |  | N[15] |  | Plasma |  | Prostate specific Ag [Mass/volume] in Serum or Plasma |
| 4781 | p-psaleik | ug/l | ug/l | 164 | 147 | 8% | name+unit+values | 0 | [0.05, 0.05, 0.05, 0.06, 0.06, 0.07, 0.08, 0.1, 0.16] |  |  |  | Plasma |  | Prostate specific Ag [Mass/volume] in Serum or Plasma |
| 4782 | p-psaleik |  |  | 2017 | 400 | 92% | name | 100 |  |  |  |  | Plasma |  | Prostate specific Ag [Mass/volume] in Serum or Plasma |
| 4783 | p-psamob | ug/l | ug/l | 575 | 171 | 67% | name+unit+values | 0 | [0.05, 0.08, 0.12, 0.19, 0.27, 0.42, 0.86, 2.1, 5.84] |  | A[57] |  | Plasma |  | Prostate specific Ag [Mass/volume] in Serum or Plasma |
| 4784 | p-psamob |  |  | 287 | 81 | 33% | name | 100 |  |  |  |  | Plasma |  | Prostate specific Ag [Mass/volume] in Serum or Plasma |
| 4785 | p-psasäde | ug/l | ug/l | 1491 | 327 | 63% | name+unit+values | 0 | [0.08, 0.11, 0.16, 0.23, 0.31, 0.4, 0.57, 0.88, 1.73] |  | A[27] |  | Plasma |  | Prostate specific Ag [Mass/volume] in Serum or Plasma |
| 4786 | p-psasäde |  |  | 876 | 207 | 37% | name | 100 |  |  |  |  | Plasma |  | Prostate specific Ag [Mass/volume] in Serum or Plasma |
| 4787 | psa-v/psa | % | % | 39227 | 10627 | 81% | name+unit+values | 0 | [8.8, 11.5, 13.9, 16.2, 18.4, 20.8, 23.6, 27.1, 32.7] | AM[15,] | N[245];L[829] |  |  |  | Prostate specific Ag.free/Prostate specific Ag.total in Serum or Plasma |
| 4788 | psa-v/psa |  |  | 9357 | 6400 | 19% | name | 100 |  | AM[15,] | N[6];A[95];L[9192] |  |  |  | Prostate specific Ag.free/Prostate specific Ag.total in Serum or Plasma |
| 4789 | psa-v/psa-suhde | % | % | 4077 | 2481 | 45% | name+unit+values | 0 | [10, 13, 15.1, 18, 20, 23, 25.2, 29, 35] | AM[15,] | N[1461];L[324] |  |  |  | Prostate specific Ag.free/Prostate specific Ag.total in Serum or Plasma |
| 4790 | psa-v/psa-suhde |  |  | 5032 | 3949 | 55% | name | 100 |  |  |  |  |  |  | Prostate specific Ag.free/Prostate specific Ag.total in Serum or Plasma |
| 4791 | s-psa-suh | % | % | 16800 | 8352 | 15% | name+unit+values | 0.01 | [11.19, 14.35, 17, 19, 21.02, 24, 27, 30.93, 37] | AM[15.16,100] | N[3616];A[397];L[3343];H[173] | S -Prostataspesifinen antigeeni, vapaa, osuus; S -Prostataspesifinen antigeeni, suhde | Serum |  | Prostate specific Ag.free/Prostate specific Ag.total in Serum or Plasma |
| 4792 | s-psa-suh | ug/l | ug/l | 137 | 95 | 0% | name+unit+values | 0 | [0.39, 0.57, 0.75, 0.99, 1.1, 1.39, 1.7, 2.1, 2.9] |  | N[64] | S -Prostataspesifinen antigeeni, vapaa, osuus; S -Prostataspesifinen antigeeni, suhde | Serum |  | Prostate specific Ag [Mass/volume] in Serum or Plasma |
| 4793 | s-psa-suh |  |  | 97294 | 32235 | 85% | name+values | 99.28 | [0.33, 8, 10, 11, 13, 14, 15, 20, 28] | AM[14.99,5.39] | N[10263];A[385];L[1516] | S -Prostataspesifinen antigeeni, vapaa, osuus; S -Prostataspesifinen antigeeni, suhde | Serum |  | Prostate specific Ag.free/Prostate specific Ag.total in Serum or Plasma |
| 4794 | s-psa-suh,s-psa | ug/l | ug/l | 66 | 46 | 100% | name+unit | 0 |  | AM[0,5.35] | N[52];H[14] |  | Serum |  | Prostate specific Ag [Mass/volume] in Serum or Plasma |
| 4795 | s-psa-suh,s-psa-v/t | % | % | 19 | 12 | 68% | name+unit | 0 |  | AM[15,] |  |  | Serum |  | Prostate specific Ag.free/Prostate specific Ag.total in Serum or Plasma |
| 4796 | s-psa-suh,s-psa-v/t |  |  | 9 | 8 | 32% | name | 100 |  |  |  |  | Serum |  | Prostate specific Ag.free/Prostate specific Ag.total in Serum or Plasma |
| 4797 | s-psa-t | ug/l | ug/l | 36282 | 8832 | 86% | name+unit+values | 0 | [0.3, 0.6, 0.8, 1.1, 1.5, 2, 2.9, 4.2, 6.8] | AM[,5.54] | N[297];A[5159] |  | Serum |  | Prostate specific Ag [Mass/volume] in Serum or Plasma |
| 4798 | s-psa-t |  |  | 5798 | 1585 | 14% | name+values | 97.96 | [0.4, 0.7, 0.9, 1.4, 1.8, 2.7, 4.6, 6.3, 9.1] | AM[,5.71] | A[489] |  | Serum |  | Prostate specific Ag [Mass/volume] in Serum or Plasma |
| 4799 | s-psa-v | % | % | 67 | 51 | 0% | name+unit | 0 |  | AM[26,100] | A[25];L[8] | S -Prostataspesifinen antigeeni, vapaa | Serum | Free or unconjugated | Prostate specific Ag.free/Prostate specific Ag.total in Serum or Plasma |
| 4800 | s-psa-v | ug/l | ug/l | 24580 | 11128 | 36% | name+unit+values | 0 | [0.4, 0.5, 0.588, 0.67, 0.767, 0.88, 1, 1.2, 1.59] |  | N[2409] | S -Prostataspesifinen antigeeni, vapaa | Serum | Free or unconjugated | Prostate specific Ag.free [Mass/volume] in Serum or Plasma |
| 4801 | s-psa-v |  |  | 43048 | 23686 | 64% | name+values | 99.69 | [0.2, 0.26, 0.35, 0.45, 0.55, 0.65, 0.81, 1.09, 1.67] |  | N[6361] | S -Prostataspesifinen antigeeni, vapaa | Serum | Free or unconjugated | Prostate specific Ag.free [Mass/volume] in Serum or Plasma |
| 4802 | s-psa-v(pi) | ug/l | ug/l | 22 | 17 | 100% | name+unit | 0 |  |  | N[22] |  | Serum |  | Prostate specific Ag.free [Mass/volume] in Serum or Plasma |
| 4803 | s-psa-v/t | % | % | 13487 | 4351 | 83% | name+unit+values | 0 | [10, 13, 15, 18, 20, 23, 26, 30, 36.66] | AM[15.04,100] | N[349];A[3358];L[114] |  | Serum |  | Prostate specific Ag.free/Prostate specific Ag.total in Serum or Plasma |
| 4804 | s-psa-v/t |  |  | 2783 | 1833 | 17% | name+values | 77.54 | [9.4, 12.8, 15, 17, 20, 23, 26, 29.4, 36] | AM[15,] | N[648];A[390];L[103] |  | Serum |  | Prostate specific Ag.free/Prostate specific Ag.total in Serum or Plasma |
| 4805 | s-psa-v/t(pi) | % | % | 21 | 16 | 72% | name+unit | 0 |  |  | N[7];A[14] |  | Serum |  | Prostate specific Ag.free/Prostate specific Ag.total in Serum or Plasma |
| 4806 | s-psa-v/t(pi) |  |  | 8 | 8 | 28% | name | 100 |  |  | N[8] |  | Serum |  | Prostate specific Ag.free/Prostate specific Ag.total in Serum or Plasma |
| 4807 | s-psav/t | % | % | 1118 | 373 | 90% | name+unit+values | 0.09 | [9, 12, 14, 16, 19, 22, 25, 29, 36] | AM[15,] | N[13];A[322];L[10] |  | Serum |  | Prostate specific Ag.free/Prostate specific Ag.total in Serum or Plasma |
| 4808 | s-psav/t |  |  | 129 | 99 | 10% | name | 100 |  | AM[15,] | N[42];A[22] |  | Serum |  | Prostate specific Ag.free/Prostate specific Ag.total in Serum or Plasma |

