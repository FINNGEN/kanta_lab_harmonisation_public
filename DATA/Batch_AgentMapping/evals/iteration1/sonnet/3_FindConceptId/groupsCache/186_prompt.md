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
Here is group 186.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3026361 | Erythrocytes [#/volume] in Blood | LOINC | TRUE | 10*12/L | 1.000 | 362,010,460 |
| 1092445 | Erythrocytes [#/area] in Urine sediment | LOINC | TRUE | /[HPF] | 1.000 | 0 |
| 3002582 | Erythrocytes [#/volume] in Urine | LOINC | TRUE | 10*6/L | 1.000 | 2,559,630 |
| 3027475 | Erythrocytes [#/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*9/L | 1.000 | 91,870 |
| 3010144 | Erythrocytes [#/volume] in Synovial fluid | LOINC | TRUE | 10*9/L | 1.000 | 24,580 |
| 3028308 | Erythrocytes [#/volume] in Pleural fluid | LOINC | TRUE | 10*9/L | 1.000 | 18,640 |
| 1092217 | Leukocytes [#/area] in Urine sediment | LOINC | TRUE | /[HPF] | 1.000 | 0 |
| 3018095 | Leukocytes [#/volume] in Urine | LOINC | TRUE | 10*6/L | 1.000 | 1,687,850 |
| 3010813 | Leukocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 1.000 | 375,926,800 |
| 3022174 | Leukocytes [#/volume] in Body fluid | LOINC | TRUE | 10*9/L | 1.000 | 11,507,800 |
| 3019198 | Lymphocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 1.000 | 267,765,170 |
| 3000475 | Leukocytes [#/volume] in Synovial fluid | LOINC | TRUE | 10*6/L | 1.000 | 33,280 |
| 3002030 | Lymphocytes/Leukocytes in Blood | LOINC | TRUE | % | 1.000 | 280,827,340 |
| 3002179 | Metamyelocytes/Leukocytes in Blood | LOINC | TRUE | % | 1.000 | 8,706,620 |
| 3001604 | Monocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 1.000 | 263,055,230 |
| 3019069 | Monocytes/Leukocytes in Blood | LOINC | TRUE | % | 1.000 | 276,690,310 |
| 3007461 | Platelets [#/volume] in Blood | LOINC | TRUE | 10*9/L | 1.000 | 67,064,170 |
| 1092301 | Erythrocytes [#/volume] in Urine sediment | LOINC | TRUE | 10*12/L | 0.960 | 0 |
| 3016901 | Lambda lymphocytes [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.936 | 0 |
| 3033195 | Leukocytes other [#/volume] in Synovial fluid | LOINC | TRUE | 10*9/L | 0.931 | 0 |
| 3005064 | Erythrocytes [#/volume] in Synovial fluid by Automated count | LOINC | TRUE | 10*9/L | 0.928 | 14,430 |
| 3000078 | Erythrocytes [#/volume] in Synovial fluid by Manual count | LOINC | TRUE | 10*9/L | 0.927 | 626,240 |
| 3014341 | Erythrocytes [#/volume] in Pleural fluid by Manual count | LOINC | TRUE | 10*9/L | 0.927 | 131,280 |
| 3012986 | Erythrocytes [#/volume] in Cerebral spinal fluid by Automated count | LOINC | TRUE | 10*9/L | 0.927 | 21,630 |
| 3006297 | Platelets [#/volume] in Plasma | LOINC | TRUE | 10*9/L | 0.925 | 55,200 |
| 3051014 | Leukocytes [#/area] in Urine sediment by Automated count | LOINC | TRUE | /[HPF] | 0.924 | 1,429,420 |
| 3033878 | Leukocytes [#/volume] in Synovial fluid by Manual count | LOINC | TRUE | 10*6/L | 0.924 | 137,020 |
| 3038189 | Leukocytes [#/volume] in Synovial fluid by Automated count | LOINC | TRUE | 10*6/L | 0.923 | 13,300 |
| 3020775 | Erythrocytes [#/volume] in Pleural fluid by Automated count | LOINC | TRUE | 10*9/L | 0.922 | 17,540 |
| 3010409 | Erythrocytes [#/volume] in Cerebral spinal fluid by Manual count | LOINC | TRUE | 10*9/L | 0.920 | 14,509,840 |
| 3026446 | Leukocytes [#/volume] in Body fluid by Manual count | LOINC | TRUE | 10*9/L | 0.919 | 267,510 |
| 3033169 | Leukocytes other [#/volume] in Body fluid | LOINC | TRUE | 10*9/L | 0.919 | 121,490 |
| 40760954 | Leukocytes [#/volume] in Body fluid by Automated count | LOINC | TRUE | 10*9/L | 0.917 | 57,400 |
| 3033575 | Monocytes [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 0.915 | 137,788,160 |
| 3048402 | Erythrocytes [#/area] in Urine sediment by Automated count | LOINC | TRUE | /[HPF] | 0.913 | 1,298,800 |
| 3034840 | Erythrocytes [#/volume] in Pericardial fluid | LOINC | TRUE | 10*6/L | 0.912 | 1,480 |
| 3029315 | Leukocytes [#/volume] in Urine by Automated count | LOINC | TRUE | 10*6/L | 0.911 | 2,363,030 |
| 3010910 | Erythrocytes [#/volume] in Body fluid | LOINC | TRUE | 10*9/L | 0.910 | 11,519,080 |
| 40770429 | Erythrocytes [#/volume] in Pleural fluid from Fetus | LOINC | TRUE | 10*6/L | 0.910 | 0 |
| 3005489 | Leukocytes [#/volume] in Urine by Manual count | LOINC | TRUE | 10*6/L | 0.908 | 1,484,820 |
| 3008511 | Leukocytes other [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.905 | 21,580 |
| 3039367 | Monocytes+Macrophages/Leukocytes in Blood | LOINC | TRUE | % | 0.904 | 0 |
| 3004327 | Lymphocytes [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 0.903 | 158,057,640 |
| 3015637 | Nucleated erythrocytes [#/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*6/L | 0.901 | 0 |
| 3034107 | Monocytes [#/volume] in Blood by Manual count | LOINC | TRUE | 10*9/L | 0.901 | 2,504,440 |
| 3002864 | Erythrocytes [#/volume] in Urine by Automated count | LOINC | TRUE | 10*6/L | 0.900 | 4,886,040 |
| 3024936 | Metamyelocytes/Leukocytes in Body fluid | LOINC | TRUE | % | 0.899 | 1,470 |
| 3001695 | Erythrocytes [#/volume] in Urine by Manual count | LOINC | TRUE | 10*6/L | 0.898 | 221,540 |
| 3032360 | Lymphocytes+Monocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.897 | 0 |
| 3008359 | Neutrophils [#/volume] in Synovial fluid | LOINC | TRUE | 10*9/L | 0.896 | 9,840 |
| 3035583 | Leukocytes [#/area] in Urine sediment by Microscopy high power field | LOINC | TRUE | /[HPF] | 0.895 | 76,162,200 |
| 3043507 | Leukocytes [#/area] in Urine sediment by Microscopy low power field | LOINC | TRUE | /[LPF] | 0.894 | 29,270 |
| 3003467 | Lymphocytes [#/volume] in Body fluid | LOINC | TRUE | 10*9/L | 0.892 | 2,008,570 |
| 3040005 | Erythroid cells [#/volume] in Blood or Marrow | LOINC | TRUE | 10*9/L | 0.891 | 0 |
| 3009613 | Erythrocytes [#/volume] in Peritoneal fluid | LOINC | TRUE | 10*9/L | 0.890 | 37,580 |
| 3003215 | Lymphocytes [#/volume] in Blood by Manual count | LOINC | TRUE | 10*9/L | 0.890 | 1,990,990 |
| 3014749 | Leukocytes [#/volume] in Urine by Test strip | LOINC | TRUE | 10*6/L | 0.889 | 4,275,810 |
| 3038104 | Monocytes/Leukocytes in Body fluid | LOINC | TRUE | % | 0.888 | 2,797,130 |
| 3031141 | Monocytes [#/volume] in Body fluid | LOINC | TRUE | 10*9/L | 0.887 | 1,329,820 |
| 3000905 | Leukocytes [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 0.887 | 213,920,280 |
| 3031142 | Granulocytes [#/volume] in Synovial fluid | LOINC | TRUE | 10*9/L | 0.886 | 6,450 |
| 3024929 | Platelets [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 0.886 | 220,887,590 |
| 3052191 | Erythrocytes [#/volume] in Cord blood | LOINC | TRUE | 10*15/L | 0.886 | 0 |
| 3003282 | Leukocytes [#/volume] in Blood by Manual count | LOINC | TRUE | 10*9/L | 0.885 | 5,093,210 |
| 3000060 | B lymphocytes [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.885 | 412,020 |
| 1091665 | Lymphocytes [#/volume] in Specimen | LOINC | TRUE | 10*9/L | 0.885 | 0 |
| 3031781 | Immature monocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.884 | 0 |
| 3035124 | Erythrocytes [#/area] in Urine sediment by Microscopy high power field | LOINC | TRUE | /[HPF] | 0.884 | 72,649,860 |
| 3009105 | Erythrocytes [#/volume] in Urine by Test strip | LOINC | TRUE | 10*6/L | 0.883 | 21,201,480 |
| 40771018 | Leukocytes other [#/volume] in Synovial fluid by Manual count | LOINC | TRUE | 10*9/L | 0.883 | 0 |
| 3031759 | Lymphoblasts/Leukocytes in Blood | LOINC | TRUE | % | 0.883 | 0 |
| 3032064 | Lymphocytes [#/volume] in Synovial fluid | LOINC | TRUE | 10*9/L | 0.881 | 4,660 |
| 44787042 | Monocytes [#/volume] in Cord blood | LOINC | TRUE | 10*9/L | 0.881 | 0 |
| 3032946 | Lymphoblasts [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.881 | 0 |
| 3031729 | Lymphocytes Immunoblastic [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.880 | 0 |
| 40761899 | Leukocytes [#/volume] in Urine by Automated test strip | LOINC | TRUE | 10*6/L | 0.880 | 94,940 |
| 3023199 | Leukocytes [#/volume] in Pleural fluid | LOINC | TRUE | 10*9/L | 0.880 | 73,380 |
| 3020416 | Erythrocytes [#/volume] in Blood by Automated count | LOINC | TRUE | 10*12/L | 0.879 | 220,404,730 |
| 3017181 | Myelocytes/Leukocytes in Blood | LOINC | TRUE | % | 0.879 | 7,261,480 |
| 3013084 | Monocytes Abnormal/Leukocytes in Blood | LOINC | TRUE | % | 0.879 | 0 |
| 1091831 | Leukocytes [#/area] in Urine by Computer assisted method | LOINC | TRUE | /[HPF] | 0.878 | 0 |
| 40760857 | Erythrocytes [#/volume] in Urine by Automated test strip | LOINC | TRUE | 10*6/L | 0.876 | 211,150 |
| 3027017 | Erythrocytes [#/volume] in Blood by Manual count | LOINC | TRUE | 10*12/L | 0.875 | 83,150 |
| 3053267 | Leukocytes [#/volume] corrected for nucleated erythrocytes in Body fluid | LOINC | TRUE | 10*9/L | 0.874 | 0 |
| 3010834 | Platelets [#/volume] in Blood by Manual count | LOINC | TRUE | 10*9/L | 0.874 | 296,530 |
| 1092234 | Monocytes [#/volume] in Blood by Flow cytometry (FC) | LOINC | TRUE | 10*9/L | 0.874 | 0 |
| 3001657 | Leukocytes [#/volume] corrected for nucleated erythrocytes in Blood | LOINC | TRUE | 10*9/L | 0.873 | 1,860,570 |
| 3046321 | Neutrophils [#/volume] in Body fluid | LOINC | TRUE | 10*9/L | 0.872 | 1,329,480 |
| 1091765 | Leukocyte clumps [#/area] in Urine sediment | LOINC | TRUE | /[HPF] | 0.868 | 0 |
| 3040554 | Leukocytes [#/area] in Urethra by Wet preparation | LOINC | TRUE | /[HPF] | 0.866 | 0 |
| 3026260 | Monocytes Abnormal [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.865 | 7,850 |
| 3001490 | Nucleated erythrocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.864 | 33,315,770 |
| 3031586 | Platelets [#/volume] in Blood by Estimate | LOINC | TRUE | 10*9/L | 0.863 | 9,187,420 |
| 3032393 | Leukocytes [#/volume] in Blood by Estimate | LOINC | TRUE | 10*9/L | 0.862 | 5,921,990 |
| 3029409 | Erythrocytes [#/area] in Synovial fluid by Light microscopy | LOINC | TRUE | /[HPF] | 0.861 | 0 |
| 3021440 | Promyelocytes/Leukocytes in Blood | LOINC | TRUE | % | 0.859 | 7,261,480 |
| 3047130 | Erythrocytes [#/volume] in Cerebral spinal fluid by Manual count --3rd tube | LOINC | TRUE | 10*6/L | 0.859 | 0 |
| 3031805 | Promonocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.858 | 66,730 |
| 3047146 | Leukocytes [#/volume] in Blood from Blood product unit | LOINC | TRUE | 10*9/L | 0.857 | 2,900 |
| 3034226 | Lambda lymphocytes/Lymphocytes in Blood | LOINC | TRUE | % | 0.857 | 11,540 |
| 1091922 | Leukocytes [#/volume] in Urethra by Wet preparation | LOINC | TRUE | 10*6/L | 0.857 | 0 |
| 3039014 | Metamyelocytes [Presence] in Blood | LOINC | TRUE |  | 0.856 | 2,796,900 |
| 647892 | Leukocytes [Measurement] in Urine sediment | LOINC | FALSE |  | 0.856 | 0 |
| 3043031 | Erythrocytes [#/volume] in Cerebral spinal fluid by Manual count --4th tube | LOINC | TRUE | 10*6/L | 0.855 | 0 |
| 3015233 | Abnormal lymphocytes/Leukocytes in Blood | LOINC | TRUE | % | 0.855 | 5,924,150 |
| 3021589 | Normoblasts [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.854 | 186,550 |
| 46235775 | Erythrocytes [#/volume] in Cerebral spinal fluid by Manual count --1st tube | LOINC | TRUE | 10*6/L | 0.853 | 0 |
| 3007357 | Lymphoma cells/Leukocytes in Blood | LOINC | TRUE | % | 0.852 | 0 |
| 40765174 | Nucleated erythrocytes [#/volume] in Cerebral spinal fluid by Automated count | LOINC | TRUE | 10*6/L | 0.850 | 0 |
| 3035768 | Promonocytes/Leukocytes in Blood | LOINC | TRUE | % | 0.850 | 191,190 |
| 3046467 | Erythrocytes [#/volume] in Cerebral spinal fluid by Manual count --2nd tube | LOINC | TRUE | 10*6/L | 0.849 | 0 |
| 3005176 | Neutrophils [#/volume] in Urine | LOINC | TRUE | 10*6/L | 0.849 | 0 |
| 3028079 | Lymphocytes/Leukocytes in Body fluid | LOINC | TRUE | % | 0.849 | 1,809,660 |
| 3000666 | Metamyelocytes/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.847 | 2,192,280 |
| 3025298 | Erythrocytes [#/volume] in Pericardial fluid by Manual count | LOINC | TRUE | 10*6/L | 0.847 | 3,210 |
| 40765175 | Nucleated erythrocytes [#/volume] in Synovial fluid by Automated count | LOINC | TRUE | 10*6/L | 0.845 | 0 |
| 1091058 | Erythrocyte [#/area] in Urine by Computer assisted method | LOINC | TRUE | /[HPF] | 0.843 | 0 |
| 36032273 | Leukocytes [#/area] in Prostatic fluid by Light microscopy | LOINC | TRUE | 1 | 0.843 | 0 |
| 40771454 | Erythrocytes [#/volume] by Light microscopy in Urine sediment collected for unspecified duration | LOINC | TRUE | 10*6/L | 0.842 | 0 |
| 3017057 | Lymphocytes+Monocytes/Leukocytes in Blood | LOINC | TRUE | % | 0.840 | 3,530 |
| 3016682 | Platelets [#/volume] in Plasma by Automated count | LOINC | TRUE | 10*9/L | 0.840 | 368,958,620 |
| 1616298 | Platelets [#/volume] in Blood by Automated count.optical | LOINC | TRUE | 10*9/L | 0.840 | 0 |
| 3020762 | Erythrocytes [#/volume] in Peritoneal fluid by Manual count | LOINC | TRUE | 10*9/L | 0.840 | 191,850 |
| 3011948 | Monocytes/Leukocytes in Blood by Automated count | LOINC | TRUE | % | 0.839 | 162,710,420 |
| 3022407 | Monocytes/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.838 | 9,813,340 |
| 3031793 | Immature monocytes/Leukocytes in Blood | LOINC | TRUE | % | 0.838 | 0 |
| 1989137 | Erythrocytes.non-dysmorphic [#/area] in Urine sediment by Computer assisted method | LOINC | TRUE | /[HPF] | 0.837 | 0 |
| 1091059 | Erythrocytes [Presence] in Urine sediment | LOINC | TRUE |  | 0.832 | 0 |
| 3037520 | Pronormoblasts [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.831 | 0 |
| 3027359 | Monocytes/Leukocytes in Urine | LOINC | TRUE | % | 0.831 | 0 |
| 36768123 | Metamyelocytes | Cancer Modifier | TRUE |  | 0.827 | 0 |
| 646144 | Platelets [Measurement] in Blood | LOINC | FALSE |  | 0.826 | 0 |
| 3039827 | Platelets [#/volume] in Body fluid by Automated count | LOINC | TRUE | 10*9/L | 0.826 | 11,552,610 |
| 4306418 | Metamyelocytes present | SNOMED | TRUE |  | 0.826 | 0 |
| 3964927 | Monocytes/Leukocytes in Blood by Flow cytometry (FC) | LOINC | TRUE | % | 0.823 | 0 |
| 44787071 | Metamyelocytes.neutrophilic/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.823 | 0 |
| 3051319 | Platelets [#/volume] in Cord blood | LOINC | TRUE | 10*9/L | 0.823 | 0 |
| 3032724 | Siderocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.823 | 0 |
| 3037511 | Lymphocytes/Leukocytes in Blood by Automated count | LOINC | TRUE | % | 0.821 | 184,384,600 |
| 3031745 | Lymphocytes Plasmacytoid/Leukocytes in Blood | LOINC | TRUE | % | 0.820 | 20,370 |
| 1091601 | Epithelial cells [#/area] in Urine sediment | LOINC | TRUE | /[LPF] | 0.819 | 0 |
| 3013498 | Variant lymphocytes/Leukocytes in Blood | LOINC | TRUE | % | 0.818 | 7,261,480 |
| 3001494 | Erythrocytes [#/volume] in Urine sediment by Microscopy high power field | LOINC | TRUE | 10*3/L | 0.817 | 12,195,060 |
| 3040249 | Reticulocytes.mature [#/volume] in Blood | LOINC | TRUE | 10*3/L | 0.808 | 0 |
| 3023520 | Reticulocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.808 | 2,797,090 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5253 | b-erytroblasti | e9/l | e9/l | 1459 | 814 | 100% | name+unit+values | 0 | [0, 0, 0, 0, 0, 0, 0, 0, 0] | AF[,0.02] AM[,0.02] |  |  | Blood |  | Erythroblasts [#/volume] in Blood |
| 5254 | b-erytroblastit | e9/l | e9/l | 230510 | 33938 | 99% | name+unit+values | 0 | [0, 0, 0, 0, 0, 0, 0, 0, 0] | AF[,0.02] AM[,0.02] MF[,0.02] MM[,0.02] | N[961];A[4580];H[1113] |  | Blood |  | Erythroblasts [#/volume] in Blood |
| 5255 | b-erytroblastit |  |  | 1776 | 1273 | 1% | name | 100 |  | AF[,0.02] AM[,0.02] | N[9] |  | Blood |  | Erythroblasts [#/volume] in Blood |
| 5256 | b-erytrosyytit | e12/l | e12/l | 513240 | 101457 | 99% | name+unit+values | 0 | [3.31, 3.7, 4, 4.2, 4.34, 4.5, 4.66, 4.82, 5.1] | AF[3.9,5.2] AM[4.28,5.7] MF[3.91,5.21] MM[4.26,5.63] | N[91155];A[138422];L[34031];H[3421] |  | Blood |  | Erythrocytes [#/volume] in Blood |
| 5257 | b-erytrosyytit |  |  | 2615 | 1958 | 1% | name | 100 |  | AF[3.9,5.2] AM[4.3,5.7] | N[104] |  | Blood |  | Erythrocytes [#/volume] in Blood |
| 5258 | b-leukosyytit | e9/l | e9/l | 557709 | 106803 | 99% | name+unit+values | 0 | [4.4, 5.2, 5.7, 6.3, 6.85, 7.5, 8.3, 9.3, 11.3] | AF[3.4,8.2] AM[3.4,8.2] MF[3.43,8.34] MM[3.44,8.37] | N[62247];A[165972];AA[68];L[2007];H[16885];HH[14] |  | Blood |  | Leukocytes [#/volume] in Blood |
| 5259 | b-leukosyytit |  |  | 3062 | 2209 | 1% | name | 100 |  | AF[3.4,8.2] AM[3.4,8.2] | N[109];A[46] |  | Blood |  | Leukocytes [#/volume] in Blood |
| 5260 | b-lymfosyytit | % | % | 585 | 244 | 1% | name+unit+values | 0 | [0.276, 0.306, 0.348, 0.384, 0.433, 11.1, 27, 32.9, 40] | AF[20,45] | N[499];L[22] |  | Blood |  | Lymphocytes/Leukocytes in Blood |
| 5261 | b-lymfosyytit | e9/l | e9/l | 78599 | 25596 | 99% | name+unit+values | 0 | [0.93, 1.19, 1.4, 1.59, 1.78, 1.98, 2.2, 2.5, 3] | AF[1.15,3.61] AM[1.16,3.59] MM[1.13,3.6] | N[8344];A[18267];L[384];H[32] |  | Blood |  | Lymphocytes [#/volume] in Blood |
| 5262 | b-lymfosyytit |  |  | 267 | 202 | 0% | name | 100 |  | AF[1.39,4.41] AM[1.18,3.6] | N[39] |  | Blood |  | Lymphocytes [#/volume] in Blood |
| 5263 | b-monosyytit | e9/l | e9/l | 70566 | 22372 | 97% | name+unit+values | 0 | [0.35, 0.41, 0.47, 0.51, 0.57, 0.62, 0.69, 0.77, 0.9] | AF[0.2,0.8] AM[0.2,0.8] MM[0.19,0.79] | N[4998];A[12493];H[147] |  | Blood |  | Monocytes [#/volume] in Blood |
| 5264 | b-monosyytit |  |  | 2274 | 789 | 3% | name | 100 |  | AF[0.2,0.81] AM[0.2,0.8] | N[33] |  | Blood |  | Monocytes [#/volume] in Blood |
| 5265 | b-trombosyytit | e9/l | e9/l | 521205 | 104359 | 99% | name+unit+values | 0 | [156, 186, 208, 227, 246, 265, 288, 318, 367] | AF[149.99,360] AM[150,360] MF[153.05,365.49] MM[153.12,365.62] | N[107027];A[79724];L[9727];LL[191];H[12317] |  | Blood |  | Platelets [#/volume] in Blood |
| 5266 | b-trombosyytit |  |  | 3995 | 2443 | 1% | name | 100 |  | AF[150,360] AM[150,360] | N[159];A[74] |  | Blood |  | Platelets [#/volume] in Blood |
| 5267 | erytroblastit | e9/l | e9/l | 256126 | 46318 | 98% | name+unit+values | 0 | [0, 0, 0, 0, 0, 0, 0, 0, 0] | AF[,0.02] AM[,0.02] MF[,0.02] MM[,0.02] | N[136684];A[3537];H[4751] |  |  |  | Erythroblasts [#/volume] in Blood |
| 5268 | erytroblastit |  |  | 5798 | 4004 | 2% | name | 100 |  | AF[,0.02] AM[,0.02] | N[461] |  |  |  | Erythroblasts [#/volume] in Blood |
| 5269 | erytrosyytit | e12/l | e12/l | 16915 | 4702 | 65% | name+unit+values | 0 | [3.5, 3.9, 4.1, 4.3, 4.4, 4.6, 4.7, 4.9, 5.1] | AF[3.9,5.2] | N[3286];A[4695] |  |  |  | Erythrocytes [#/volume] in Blood |
| 5270 | erytrosyytit | u/field | u/field | 44 | 23 | 0% | name+unit | 0 |  |  | N[44] |  |  |  | Erythrocytes [#/area] in Urine sediment |
| 5271 | fb-leukosyytit | e9/l | e9/l | 82339 | 24920 | 100% | name+unit+values | 0 | [4.5, 5.2, 5.7, 6.2, 6.7, 7.2, 7.9, 8.8, 10.3] | AF[3.4,8.2] AM[3.4,8.2] MF[4.14,11.3] | N[54782];A[4379];L[979];H[16744];HH[21] |  | Fasting blood; Foreign body / implant |  | Leukocytes [#/volume] in Blood |
| 5272 | fb-leukosyytit |  |  | 109 | 103 | 0% | name | 86.24 |  | AF[3.4,8.2] AM[3.4,8.2] | N[61];A[10] |  | Fasting blood; Foreign body / implant |  | Leukocytes [#/volume] in Blood |
| 5273 | fb-leukosyytit/ima | e9/l | e9/l | 104 | 92 | 100% | name+unit+values | 0 | [4.2, 4.6, 4.9, 5.4, 5.8, 6.2, 6.7, 7.7, 8.4] | AF[3.4,8.2] | N[84];A[20] |  | Fasting blood; Foreign body / implant |  | Leukocytes [#/volume] in Blood |
| 5274 | l-lymfosyytit | % | % | 119564 | 34844 | 100% | name+unit+values | 0 | [12, 17, 21, 24, 27, 30, 34, 38, 44] | AF[19.52,46.84] AM[19.56,46.98] MF[24.55,48.25] MM[22.01,48.4] | N[46414];A[36322];L[1794];H[725] |  | Leukocyte |  | Lymphocytes/Leukocytes in Blood |
| 5275 | l-lymfosyytit |  |  | 477 | 336 | 0% | name | 100 |  | AF[20.59,46.8] AM[20.77,47.48] | N[144] |  | Leukocyte |  | Lymphocytes/Leukocytes in Blood |
| 5276 | l-metamyelosyytit | % | % | 7211 | 2453 | 96% | name+unit+values | 0 | [0, 0, 0, 0, 0, 1, 1, 2, 3] | AF[0,0] AM[0,0] | N[2145];A[3437];H[48] |  | Leukocyte |  | Metamyelocytes/Leukocytes in Blood |
| 5277 | l-monosyytit | % | % | 103590 | 28378 | 100% | name+unit+values | 0 | [5, 7, 7.5, 8, 9, 10, 10.5, 12, 13.1] | AF[1.76,11.19] AM[1.76,11.18] MF[1.8,10.48] MM[1.85,11.09] | N[51550];A[23019];L[164];H[1222] |  | Leukocyte |  | Monocytes/Leukocytes in Blood |
| 5278 | l-monosyytit |  |  | 301 | 206 | 0% | name | 100 |  | AF[1.09,11.1] AM[1.16,11.13] | N[131] |  | Leukocyte |  | Monocytes/Leukocytes in Blood |
| 5279 | leukosyytit | e6/l | e6/l | 561 | 462 | 2% | name+unit+values | 0 | [0.4, 0.7, 1.1, 1.6, 2.4, 4, 7.9, 19.1, 108.4] | AF[0,10] AM[0,10] | N[304];A[72] |  |  |  | Leukocytes [#/volume] in Body fluid |
| 5280 | leukosyytit | e9/l | e9/l | 31100 | 9546 | 96% | name+unit+values | 0 | [4.6, 5.2, 5.7, 6.2, 6.7, 7.3, 8, 8.9, 10.4] | AF[3.4,8.2] AM[3.4,8.2] | N[11700];A[4777];L[224];H[3826] |  |  |  | Leukocytes [#/volume] in Blood |
| 5281 | leukosyytit | u/field | u/field | 33 | 16 | 0% | name+unit | 0 |  |  | N[33] |  |  |  | Leukocytes [#/area] in Urine sediment |
| 5282 | leukosyytit |  |  | 664 | 502 | 2% | name+values | 49.7 | [2, 4.3, 5.2, 5.9, 6.5, 7, 7.9, 9.2, 10.4] | AF[3.4,8.2] AM[3.4,8.2] | N[173];A[117] |  |  |  | Leukocytes [#/volume] in Blood |
| 5283 | li-erytrosyytit | e6/l | e6/l | 265 | 256 | 91% | name+unit+values | 0 | [0, 0, 1, 1, 3, 8, 25, 108, 666] |  | A[166] |  | Cerebrospinal fluid |  | Erythrocytes [#/volume] in Cerebral spinal fluid |
| 5284 | li-erytrosyytit |  |  | 25 | 23 | 9% | name | 100 |  |  | A[9] |  | Cerebrospinal fluid |  | Erythrocytes [#/volume] in Cerebral spinal fluid |
| 5285 | lymfosyytit | % | % | 32905 | 11554 | 99% | name+unit+values | 0 | [13, 18, 22, 25, 28, 31, 34, 38, 44] | AF[22.99,52.98] AM[23,52.99] MF[24.85,46.36] MM[25.52,46.96] | N[20773];A[1779];L[8516];H[870] |  |  |  | Lymphocytes/Leukocytes in Blood |
| 5286 | lymfosyytit | e9/l | e9/l | 120 | 105 | 0% | name+unit+values | 0 | [1.3, 1.44, 1.57, 1.69, 1.94, 2.1, 2.27, 2.5, 2.88] | AF[1.2,3.53] AM[1.18,3.62] | N[106];A[8] |  |  |  | Lymphocytes [#/volume] in Blood |
| 5287 | monosyytit | % | % | 32748 | 11453 | 99% | name+unit+values | 0 | [5, 7, 7, 8, 9, 9, 10, 11, 13] | AF[3,11] AM[3,11] MF[0.45,5.88] MM[0.4,5.66] | N[24939];A[981];L[598];H[5114] |  |  |  | Monocytes/Leukocytes in Blood |
| 5288 | monosyytit | e9/l | e9/l | 104 | 89 | 0% | name+unit+values | 0 | [0.29, 0.32, 0.36, 0.38, 0.45, 0.5, 0.53, 0.59, 0.74] | AF[0.2,0.8] AM[0.2,0.8] | N[90];A[8] |  |  |  | Monocytes [#/volume] in Blood |
| 5289 | pf-erytrosyytit | e6/l | e6/l | 86 | 70 | 100% | name+unit+values | 0 | [366, 900, 1240, 2800, 4700, 8200, 11300, 34100, 126900] |  |  |  | Pleural fluid |  | Erythrocytes [#/volume] in Pleural fluid |
| 5290 | sy-erytrosyytit | e6/l | e6/l | 35 | 33 | 56% | name+unit | 2.86 |  |  | N[15];A[11] |  | Synovial fluid |  | Erythrocytes [#/volume] in Synovial fluid |
| 5291 | sy-erytrosyytit |  |  | 28 | 28 | 44% | name | 100 |  |  | N[11] |  | Synovial fluid |  | Erythrocytes [#/volume] in Synovial fluid |
| 5292 | sy-leukosyytit | e6/l | e6/l | 275 | 233 | 94% | name+unit+values | 0.36 | [130, 228, 360, 623, 1872, 3384, 9000, 13000, 33100] |  |  |  | Synovial fluid |  | Leukocytes [#/volume] in Synovial fluid |
| 5293 | sy-leukosyytit |  |  | 17 | 15 | 6% | name | 100 |  |  |  |  | Synovial fluid |  | Leukocytes [#/volume] in Synovial fluid |
| 5294 | trombosyytit | e9/l | e9/l | 16886 | 4694 | 99% | name+unit+values | 0 | [167, 194, 215, 234, 252, 270, 292, 320, 364] | AF[150,360] | N[3687];A[2795] |  |  |  | Platelets [#/volume] in Blood |
| 5295 | trombosyytit |  |  | 91 | 62 | 1% | name | 100 |  | AM[150,360] | N[19] |  |  |  | Platelets [#/volume] in Blood |
| 5296 | u-erytrosyytit | e6/l | e6/l | 47284 | 21865 | 94% | name+unit+values | 0.01 | [1.6, 3, 4.3, 6.2, 8.6, 11.5, 16.2, 27.8, 77.7] | AF[0,16.62] AM[0,16.29] MF[0,15.71] MM[0,17.13] | N[6057];A[7759];H[4351] |  | Urine |  | Erythrocytes [#/volume] in Urine |
| 5297 | u-erytrosyytit | u/field | u/field | 13 | 12 | 0% | name+unit | 0 |  |  |  |  | Urine |  | Erythrocytes [#/area] in Urine sediment |
| 5298 | u-leukosyytit | e6/l | e6/l | 32822 | 15376 | 91% | name+unit+values | 0 | [0.5, 1, 1.7, 3, 5, 10.3, 26, 83, 379.8] | AF[0,10] AM[0,10] MF[0,10] MM[0,10] | N[4672];A[7925];H[3055] |  | Urine |  | Leukocytes [#/volume] in Urine |
| 5299 | u-leukosyytit | u/field | u/field | 15 | 14 | 0% | name+unit | 0 |  |  |  |  | Urine |  | Leukocytes [#/area] in Urine sediment |

