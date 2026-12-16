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
Here is group 133.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3035583 | Leukocytes [#/area] in Urine sediment by Microscopy high power field | LOINC | TRUE | /[HPF] | 1.000 | 76,162,200 |
| 3010813 | Leukocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 1.000 | 375,926,800 |
| 3000905 | Leukocytes [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 1.000 | 213,920,280 |
| 3018095 | Leukocytes [#/volume] in Urine | LOINC | TRUE | 10*6/L | 1.000 | 1,687,850 |
| 3029315 | Leukocytes [#/volume] in Urine by Automated count | LOINC | TRUE | 10*6/L | 1.000 | 2,363,030 |
| 3016543 | Leukocytes [#/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*6/L | 1.000 | 149,180 |
| 46234831 | Other cells/Leukocytes in Synovial fluid by Manual count | LOINC | TRUE | % | 0.937 | 2,190 |
| 3011710 | Leukocytes other [#/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*9/L | 0.935 | 0 |
| 3002125 | Leukocytes [#/volume] in Cerebral spinal fluid by Automated count | LOINC | TRUE | 10*6/L | 0.934 | 17,720 |
| 3005489 | Leukocytes [#/volume] in Urine by Manual count | LOINC | TRUE | 10*6/L | 0.931 | 1,484,820 |
| 3023694 | Leukocytes [#/volume] in Cerebral spinal fluid by Manual count | LOINC | TRUE | 10*6/L | 0.928 | 132,110 |
| 40761899 | Leukocytes [#/volume] in Urine by Automated test strip | LOINC | TRUE | 10*6/L | 0.925 | 94,940 |
| 3006696 | Leukocytes [#/volume] in Specimen by Automated count | LOINC | TRUE | 10*9/L | 0.924 | 11,291,410 |
| 3043507 | Leukocytes [#/area] in Urine sediment by Microscopy low power field | LOINC | TRUE | /[LPF] | 0.923 | 29,270 |
| 3051014 | Leukocytes [#/area] in Urine sediment by Automated count | LOINC | TRUE | /[HPF] | 0.918 | 1,429,420 |
| 3030232 | Leukocytes other [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 0.916 | 0 |
| 3052389 | Leukocytes [#/volume] corrected for nucleated erythrocytes in Cerebral spinal fluid | LOINC | TRUE | 10*9/L | 0.911 | 0 |
| 3004327 | Lymphocytes [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 0.907 | 158,057,640 |
| 3003282 | Leukocytes [#/volume] in Blood by Manual count | LOINC | TRUE | 10*9/L | 0.907 | 5,093,210 |
| 40760954 | Leukocytes [#/volume] in Body fluid by Automated count | LOINC | TRUE | 10*9/L | 0.906 | 57,400 |
| 3008511 | Leukocytes other [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.905 | 21,580 |
| 3033463 | Neutrophils [#/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*9/L | 0.905 | 59,040 |
| 3050658 | Leukocyte clumps [#/area] in Urine sediment by Microscopy high power field | LOINC | TRUE | /[HPF] | 0.905 | 2,169,020 |
| 3004560 | Lymphocytes [#/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*9/L | 0.902 | 108,590 |
| 46234850 | Other cells/Leukocytes in Cerebral spinal fluid by Manual count | LOINC | TRUE | % | 0.901 | 0 |
| 43055189 | Lymphocytes [#/area] in Urine sediment by Microscopy high power field | LOINC | TRUE | /[HPF] | 0.899 | 0 |
| 1092217 | Leukocytes [#/area] in Urine sediment | LOINC | TRUE | /[HPF] | 0.895 | 0 |
| 3044629 | Leukocytes [Presence] in Body fluid | LOINC | TRUE |  | 0.895 | 1,250 |
| 3004472 | Leukocytes [#/area] in Sputum by Microscopy high power field | LOINC | TRUE | /[HPF] | 0.893 | 0 |
| 3029037 | Other cells/Leukocytes [Identifier] in Synovial fluid | LOINC | TRUE |  | 0.893 | 0 |
| 3046900 | Leukocytes [#/volume] corrected for nucleated erythrocytes in Blood by Automated count | LOINC | TRUE | 10*9/L | 0.891 | 6,687,880 |
| 3022174 | Leukocytes [#/volume] in Body fluid | LOINC | TRUE | 10*9/L | 0.890 | 11,507,800 |
| 3037442 | Leukocytes other [#/volume] in Cerebral spinal fluid by Manual count | LOINC | TRUE | 10*9/L | 0.890 | 1,020 |
| 3014749 | Leukocytes [#/volume] in Urine by Test strip | LOINC | TRUE | 10*6/L | 0.889 | 4,275,810 |
| 3030862 | Granulocytes [#/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*9/L | 0.889 | 0 |
| 3014886 | Neutrophils [#/volume] in Urine by Automated count | LOINC | TRUE | 10*6/L | 0.888 | 0 |
| 3045414 | Leukocytes [Presence] in Urine | LOINC | TRUE |  | 0.885 | 1,498,510 |
| 3000348 | Leukocyte esterase [Presence] in Urine by Test strip | LOINC | TRUE |  | 0.884 | 121,712,060 |
| 42528761 | Leukocytes [#/volume] in Bone marrow by Automated count | LOINC | TRUE | 10*9/L | 0.884 | 0 |
| 3048267 | Leukocytes [#/area] in Semen by Microscopy high power field | LOINC | TRUE | /[HPF] | 0.884 | 38,800 |
| 3044435 | Leukocytes [#/volume] in Cerebral spinal fluid --3rd tube | LOINC | TRUE | 10*6/L | 0.882 | 0 |
| 3039057 | Leukocytes [#/area] in Stool by Microscopy high power field | LOINC | TRUE | /[HPF] | 0.879 | 21,750 |
| 3019198 | Lymphocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.878 | 267,765,170 |
| 3031314 | Other cells/Leukocytes [Identifier] in Cerebral spinal fluid | LOINC | TRUE |  | 0.878 | 2,200 |
| 3029794 | Leukocyte clumps [#/volume] in Urine by Automated count | LOINC | TRUE | 10*6/L | 0.877 | 3,032,320 |
| 3032908 | Unidentified cells/Leukocytes in Synovial fluid | LOINC | TRUE | % | 0.875 | 13,430 |
| 1092245 | Leukocytes [Presence] in Urine sediment | LOINC | TRUE |  | 0.875 | 0 |
| 3001657 | Leukocytes [#/volume] corrected for nucleated erythrocytes in Blood | LOINC | TRUE | 10*9/L | 0.873 | 1,860,570 |
| 3003542 | Nonhematic cells/Leukocytes in Cerebral spinal fluid | LOINC | TRUE | % | 0.870 | 0 |
| 40766281 | Leukocytes [#/volume] by Microscopy high power field in Urine sediment collected for unspecified duration | LOINC | TRUE | 10*9/L | 0.870 | 0 |
| 3013794 | Leukocytes other/Leukocytes in Synovial fluid | LOINC | TRUE | % | 0.864 | 11,570 |
| 3032393 | Leukocytes [#/volume] in Blood by Estimate | LOINC | TRUE | 10*9/L | 0.862 | 5,921,990 |
| 3012215 | Mononuclear cells/Leukocytes in Synovial fluid | LOINC | TRUE | % | 0.860 | 8,420 |
| 3040340 | Leukocytes [Presence] in Urine by Visual | LOINC | TRUE |  | 0.859 | 3,590 |
| 46235833 | Other cells/Leukocytes in Body fluid | LOINC | TRUE | % | 0.858 | 4,090 |
| 3047146 | Leukocytes [#/volume] in Blood from Blood product unit | LOINC | TRUE | 10*9/L | 0.857 | 2,900 |
| 1091922 | Leukocytes [#/volume] in Urethra by Wet preparation | LOINC | TRUE | 10*6/L | 0.857 | 0 |
| 3042804 | Leukocyte esterase+Nitrite [Presence] in Urine by Test strip | LOINC | TRUE |  | 0.852 | 167,470 |
| 3029682 | CD64 cells/cells in Cerebral spinal fluid | LOINC | TRUE | % | 0.850 | 0 |
| 3022547 | Leukocytes [Presence] in Urine sediment by Light microscopy | LOINC | TRUE |  | 0.849 | 407,940 |
| 3005176 | Neutrophils [#/volume] in Urine | LOINC | TRUE | 10*6/L | 0.849 | 0 |
| 3040517 | Leukocytes [Presence] in Urine by Automated | LOINC | TRUE |  | 0.849 | 379,610 |
| 3006571 | Granulocytes/Leukocytes in Synovial fluid | LOINC | TRUE | % | 0.847 | 8,120 |
| 3003329 | Lymphocytes/Leukocytes in Synovial fluid | LOINC | TRUE | % | 0.845 | 50,660 |
| 3034891 | Synovial lining cells/cells in Synovial fluid | LOINC | TRUE | % | 0.844 | 28,280 |
| 40763086 | Leukocyte esterase [Presence] in Urine by Automated test strip | LOINC | TRUE |  | 0.842 | 754,820 |
| 3043544 | IgE [Presence] in Serum | LOINC | TRUE |  | 0.842 | 40,510 |
| 3039071 | Ependymal cells/cells in Cerebral spinal fluid | LOINC | TRUE | % | 0.841 | 0 |
| 3033306 | Mononuclear cells/Leukocytes in Cerebral spinal fluid | LOINC | TRUE | % | 0.841 | 85,270 |
| 3044864 | Leukocytes [Presence] in Semen | LOINC | TRUE |  | 0.841 | 2,760 |
| 3030283 | CD81 cells/cells in Cerebral spinal fluid | LOINC | TRUE | % | 0.835 | 0 |
| 3048433 | Leukocytes [#/volume] in Cord blood | LOINC | TRUE | 10*9/L | 0.835 | 0 |
| 3036822 | Unidentified cells/Leukocytes in Cerebral spinal fluid | LOINC | TRUE | % | 0.833 | 1,690 |
| 3029416 | CD65w cells/cells in Cerebral spinal fluid | LOINC | TRUE | % | 0.833 | 0 |
| 3043381 | Malignant cells/cells in Cerebral spinal fluid | LOINC | TRUE | % | 0.833 | 48,680 |
| 1988761 | Leukocytes [Presence] in Body fluid by Automated | LOINC | TRUE |  | 0.799 | 0 |
| 647741 | Leukocytes [Presence] in Tissue by Light microscopy | LOINC | FALSE |  | 0.797 | 0 |
| 44786990 | Leukocyte aggregates [Presence] in Blood by Light microscopy | LOINC | TRUE |  | 0.796 | 0 |
| 1092269 | Platelets [Presence] in Blood | LOINC | TRUE |  | 0.795 | 0 |
| 3004123 | Eosinophils [Presence] in Blood by Wright stain | LOINC | TRUE |  | 0.782 | 538,720 |
| 3039686 | IgE Ab [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.778 | 5,030 |
| 40763574 | Eosinophils [Presence] in Body fluid by Light microscopy | LOINC | TRUE |  | 0.772 | 0 |
| 3048921 | Eosinophils [Presence] in Specimen by Light microscopy | LOINC | TRUE |  | 0.768 | 22,800,600 |
| 3002844 | Eosinophils [Presence] in Specimen by Wright stain | LOINC | TRUE |  | 0.762 | 16,900 |
| 40758725 | Goose feather IgE Ab [Presence] in Serum | LOINC | TRUE |  | 0.756 | 0 |
| 3013115 | Eosinophils [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.752 | 255,264,390 |
| 3000841 | IgE [Presence] in Serum by Immunofixation | LOINC | TRUE |  | 0.740 | 0 |
| 3018657 | Pigeon serum IgE Ab [Presence] in Serum | LOINC | TRUE |  | 0.738 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3741 | b-leuk-o | e9/l | e9/l | 59 | 54 | 48% | name+unit | 0 |  |  |  |  | Blood | Qualitative test (also semi-quantitative) | Leukocytes [#/volume] in Blood by Automated count |
| 3742 | b-leuk-o |  |  | 64 | 50 | 52% | name | 1.56 |  |  | A[31] |  | Blood | Qualitative test (also semi-quantitative) | Leukocytes [Presence] in Blood |
| 3743 | b-leuk-pi | e9/l | e9/l | 46 | 41 | 100% | name+unit | 0 |  |  |  |  | Blood |  | Leukocytes [#/volume] in Blood |
| 3744 | b-leuk-pt | e9/l | e9/l | 678 | 563 | 71% | name+unit+values | 0 | [4.8, 5.4, 6.2, 6.9, 7.5, 8.2, 9.2, 10.4, 11.9] | AF[3.4,8.2] AM[3.4,8.2] | N[319];A[280] |  | Blood |  | Leukocytes [#/volume] in Blood by Automated count |
| 3745 | b-leuk-pt |  |  | 278 | 231 | 29% | name+values | 10.43 | [4.9, 5.7, 6.4, 7.2, 7.7, 8.3, 9.3, 10.3, 12.3] | AF[3.4,8.2] AM[3.4,8.2] | N[115];A[101] |  | Blood |  | Leukocytes [#/volume] in Blood by Automated count |
| 3746 | b-leuk-vt | e9/l | e9/l | 5662 | 3607 | 97% | name+unit+values | 0 | [4.9, 5.7, 6.4, 6.9, 7.6, 8.3, 9.1, 10.3, 12.1] | AF[3.38,8.2] AM[3.37,8.2] | N[1425];A[641];L[38];H[807] | B -Leukosyytit, vieritutkimus | Blood |  | Leukocytes [#/volume] in Blood by Automated count |
| 3747 | b-leuk-vt |  |  | 40 | 28 | 1% | name | 100 |  | AF[3.36,8.2] |  | B -Leukosyytit, vieritutkimus | Blood |  | Leukocytes [#/volume] in Blood by Automated count |
| 3748 | b-leukp | e9/l | e9/l | 7467 | 4618 | 99% | name+unit+values | 0 | [4.7, 5.5, 6, 6.6, 7.2, 7.8, 8.5, 9.5, 11.1] | AF[3.31,8.2] AM[3.32,8.2] MF[3.3,8.2] MM[3.3,8.2] | N[893];L[99];H[2476] |  | Blood |  | Leukocytes [#/volume] in Blood by Automated count |
| 3749 | b-leukp |  |  | 70 | 63 | 1% | name | 24.29 |  | AF[3.33,8.2] AM[3.33,8.2] | L[7];H[14] |  | Blood |  | Leukocytes [#/volume] in Blood by Automated count |
| 3750 | b-leukpä | e9/l | e9/l | 105 | 73 | 100% | name+unit+values | 0 | [4.2, 5.3, 6.3, 7.4, 8.3, 9.3, 10.9, 12.2, 14.6] | AF[3.4,8.2] AM[3.4,8.2] | H[53] |  | Blood |  | Leukocytes [#/volume] in Blood by Automated count |
| 3751 | cb-leuk-hy | e9/l | e9/l | 281 | 238 | 60% | name+unit+values | 0 | [5, 6.2, 7, 7.7, 8.6, 9.4, 10.4, 11.5, 14] |  | A[90] |  | Capillary blood |  | Leukocytes [#/volume] in Capillary blood |
| 3752 | cb-leuk-hy |  |  | 189 | 154 | 40% | name+values | 1.06 | [5, 6.4, 7.2, 7.7, 8.6, 9.8, 11.4, 12.8, 15.2] |  | A[40] |  | Capillary blood |  | Leukocytes [#/volume] in Capillary blood |
| 3753 | cb-leuk-o | e9/l | e9/l | 73 | 63 | 15% | name+unit+values | 0 | [4.6, 5.2, 5.8, 6.2, 6.8, 7.3, 7.7, 8.3, 9.6] |  | A[16] |  | Capillary blood | Qualitative test (also semi-quantitative) | Leukocytes [#/volume] in Capillary blood |
| 3754 | cb-leuk-o |  |  | 398 | 257 | 85% | name+values | 0 | [5, 5, 6, 6, 7, 8, 8, 10, 10] |  |  |  | Capillary blood | Qualitative test (also semi-quantitative) | Leukocytes [#/volume] in Capillary blood |
| 3755 | li-leuk-3 | e6/l | e6/l | 242 | 226 | 96% | name+unit+values | 0 | [0, 0, 0, 1, 1, 1, 2, 4, 7] |  | A[50] |  | Cerebrospinal fluid |  | Leukocytes [#/volume] in Cerebral spinal fluid |
| 3756 | li-leuk-3 |  |  | 9 | 8 | 4% | name | 33.33 |  |  |  |  | Cerebrospinal fluid |  | Leukocytes [#/volume] in Cerebral spinal fluid |
| 3757 | li-leukmuu |  |  | 81 | 80 | 42% | name | 100 |  |  |  |  | Cerebrospinal fluid |  | Other cells/100 cells in Cerebral spinal fluid |
| 3758 | s-leu-eo |  |  | 8411 | 1691 | 100% | name | 100 |  |  | N[2035] |  | Serum |  | Eosinophils [Presence] in Serum |
| 3759 | sy-leukmuu | % | % | 986 | 762 | 87% | name+unit+values | 0 | [2, 3, 5, 7, 9, 12, 19, 29, 47] |  |  |  | Synovial fluid |  | Other cells/100 leukocytes in Synovial fluid |
| 3760 | sy-leukmuu |  |  | 151 | 141 | 13% | name+values | 46.36 | [0, 2, 5, 7, 12, 14, 30, 38, 47] |  |  |  | Synovial fluid |  | Other cells/100 leukocytes in Synovial fluid |
| 3761 | u-leuk | e6/l | e6/l | 487309 | 146668 | 93% | name+unit+values | 0.06 | [0.8, 1, 2, 3, 5, 9.1, 20.6, 59, 277.3] | AF[0,9.98] AM[0,9.99] MF[0,10] MM[0,10] | N[110916];A[85236];H[81022] | U -Leukosyytit | Urine |  | Leukocytes [#/volume] in Urine |
| 3762 | u-leuk | u/field | u/field | 2587 | 1406 | 0% | name+unit+values | 0.08 | [0, 0, 0, 0, 1, 2, 3, 5, 10] | AF[0,5.64] AM[0,6.5] | N[837];A[107];H[6] | U -Leukosyytit | Urine |  | Leukocytes [#/area] in Urine sediment by Microscopy high power field |
| 3763 | u-leuk |  |  | 33631 | 19773 | 6% | name | 100 |  | AF[0,9.82] AM[0,9.9] MF[0,10] MM[0,10] | N[3137];A[6956];H[7433] | U -Leukosyytit | Urine |  | Leukocytes [#/volume] in Urine |
| 3764 | u-leuk-bv | e6/l | e6/l | 19306 | 5846 | 97% | name+unit+values | 0 | [0.9, 1.7, 2.7, 4.2, 7.2, 13.9, 34.2, 117.3, 598.2] | AF[,10] AM[,10] MF[,10] MM[,10] | N[1101];A[8519] |  | Urine |  | Leukocytes [#/volume] in Urine by Automated count |
| 3765 | u-leuk-bv |  |  | 640 | 441 | 3% | name | 100 |  | AF[,10] AM[,10] MF[,10] | N[55] |  | Urine |  | Leukocytes [#/volume] in Urine by Automated count |
| 3766 | u-leuk-o | estimate | estimate | 110421 | 40092 | 15% | name+unit+values | 4.48 | [0, 0, 0, 0, 0, 0, 0, 0, 0] |  | N[5718] | U -Leukosyytit (kval) | Urine | Qualitative test (also semi-quantitative) | Leukocytes [Presence] in Urine by Test strip |
| 3767 | u-leuk-o |  |  | 627136 | 176970 | 85% | name+values | 81.67 | [0, 0, 0, 1, 1, 2, 2, 3, 3] | AF[0,0.02] AM[0,0] MM[0,0] | N[63015];A[100523] | U -Leukosyytit (kval) | Urine | Qualitative test (also semi-quantitative) | Leukocytes [Presence] in Urine by Test strip |
| 3768 | u-leuk-o. |  |  | 25779 | 11481 | 100% | name | 99.96 |  |  | N[6982] |  | Urine |  | Leukocytes [Presence] in Urine by Test strip |
| 3769 | u-leuk. | e6/l | e6/l | 10 | 8 | 0% | name+unit | 0 |  |  |  |  | Urine |  | Leukocytes [#/volume] in Urine |
| 3770 | u-leuk. |  |  | 150054 | 51126 | 100% | name+values | 99.79 | [0.4, 0.9, 1.2, 1.7, 2.5, 4.5, 10, 30.9, 464.3] |  | N[100358] |  | Urine |  | Leukocytes [#/volume] in Urine |
| 3771 | u-leukbv | e6/l | e6/l | 3982 | 1601 | 98% | name+unit+values | 0 | [1, 1, 2, 4, 8, 17, 52, 173, 958] |  |  |  | Urine |  | Leukocytes [#/volume] in Urine by Automated count |
| 3772 | u-leukbv |  |  | 74 | 61 | 2% | name | 100 |  |  |  |  | Urine |  | Leukocytes [#/volume] in Urine by Automated count |
| 3773 | u-leukla | e6/l | e6/l | 2575 | 1462 | 96% | name+unit+values | 0.04 | [1, 2, 3, 4, 7, 13, 29, 110, 550] | AF[,10] AM[,10] | A[1113] |  | Urine |  | Leukocytes [#/volume] in Urine by Automated count |
| 3774 | u-leukla |  |  | 103 | 84 | 4% | name | 100 |  | AF[,10] AM[,10] | A[38] |  | Urine |  | Leukocytes [#/volume] in Urine by Automated count |

