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
Here is group 184.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3013429 | Basophils [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 1.000 | 140,363,950 |
| 3013869 | Basophils/Leukocytes in Blood by Automated count | LOINC | TRUE | % | 1.000 | 164,852,120 |
| 3013650 | Neutrophils [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 1.000 | 143,776,910 |
| 3028615 | Eosinophils [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 1.000 | 153,493,630 |
| 3008342 | Neutrophils/Leukocytes in Blood by Automated count | LOINC | TRUE | % | 1.000 | 142,440,150 |
| 3010457 | Eosinophils/Leukocytes in Blood by Automated count | LOINC | TRUE | % | 1.000 | 169,163,810 |
| 3020416 | Erythrocytes [#/volume] in Blood by Automated count | LOINC | TRUE | 10*12/L | 1.000 | 220,404,730 |
| 3023314 | Hematocrit [Volume Fraction] of Blood by Automated count | LOINC | TRUE | % | 1.000 | 215,020,860 |
| 3000963 | Hemoglobin [Mass/volume] in Blood | LOINC | TRUE | g/L | 1.000 | 404,041,080 |
| 42869452 | Immature granulocytes/Leukocytes in Blood by Automated count | LOINC | TRUE | % | 1.000 | 23,015,120 |
| 3000905 | Leukocytes [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 1.000 | 213,920,280 |
| 3004327 | Lymphocytes [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 1.000 | 158,057,640 |
| 3037511 | Lymphocytes/Leukocytes in Blood by Automated count | LOINC | TRUE | % | 1.000 | 184,384,600 |
| 3012030 | MCH [Entitic mass] by Automated count | LOINC | TRUE | pg | 1.000 | 223,843,360 |
| 3009744 | MCHC [Entitic Mass/volume] in Red Blood Cells by Automated count | LOINC | TRUE | g/L | 1.000 | 210,549,670 |
| 3023599 | MCV [Entitic mean volume] in Red Blood Cells by Automated count | LOINC | TRUE | fL | 1.000 | 221,833,740 |
| 3033575 | Monocytes [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 1.000 | 137,788,160 |
| 3011948 | Monocytes/Leukocytes in Blood by Automated count | LOINC | TRUE | % | 1.000 | 162,710,420 |
| 42869588 | Hematocrit [Pure volume fraction] of Blood by Automated count | LOINC | TRUE |  | 0.963 | 1,850 |
| 3015956 | Eosinophils/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.946 | 4,637,190 |
| 3009797 | Basophils/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.941 | 16,728,500 |
| 3009932 | Eosinophils [#/volume] in Blood by Manual count | LOINC | TRUE | 10*9/L | 0.940 | 1,283,810 |
| 3027651 | Basophils [#/volume] in Blood by Manual count | LOINC | TRUE | 10*9/L | 0.938 | 5,629,740 |
| 3002385 | Erythrocyte [DistWidth] in Red Blood Cells | LOINC | TRUE | % | 0.936 | 361,155,380 |
| 3022407 | Monocytes/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.934 | 9,813,340 |
| 3034107 | Monocytes [#/volume] in Blood by Manual count | LOINC | TRUE | 10*9/L | 0.933 | 2,504,440 |
| 3003159 | Erythrocytes [#/volume] in Body fluid by Automated count | LOINC | TRUE | 10*9/L | 0.929 | 80,110 |
| 3027368 | Neutrophils/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.925 | 1,878,280 |
| 3003215 | Lymphocytes [#/volume] in Blood by Manual count | LOINC | TRUE | 10*9/L | 0.925 | 1,990,990 |
| 3006696 | Leukocytes [#/volume] in Specimen by Automated count | LOINC | TRUE | 10*9/L | 0.924 | 11,291,410 |
| 3028022 | Lymphocytes [#/volume] in Specimen by Automated count | LOINC | TRUE | 10*9/L | 0.923 | 13,629,720 |
| 3006315 | Basophils [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.921 | 252,239,060 |
| 3017501 | Neutrophils [#/volume] in Blood by Manual count | LOINC | TRUE | 10*9/L | 0.919 | 3,885,950 |
| 3013115 | Eosinophils [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.917 | 255,264,390 |
| 3030232 | Leukocytes other [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 0.916 | 0 |
| 3001604 | Monocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.915 | 263,055,230 |
| 3033622 | Lymphocytes/Leukocytes in Specimen by Automated count | LOINC | TRUE | % | 0.914 | 353,140 |
| 43055372 | Eosinophils/Leukocytes [Pure number fraction] in Blood by Automated count | LOINC | TRUE |  | 0.913 | 1,670 |
| 3038058 | Lymphocytes/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.911 | 5,701,050 |
| 3011185 | Granulocytes/Leukocytes in Blood by Automated count | LOINC | TRUE | % | 0.910 | 19,828,660 |
| 3002864 | Erythrocytes [#/volume] in Urine by Automated count | LOINC | TRUE | 10*6/L | 0.907 | 4,886,040 |
| 3003282 | Leukocytes [#/volume] in Blood by Manual count | LOINC | TRUE | 10*9/L | 0.907 | 5,093,210 |
| 40760954 | Leukocytes [#/volume] in Body fluid by Automated count | LOINC | TRUE | 10*9/L | 0.906 | 57,400 |
| 3017732 | Neutrophils [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.906 | 278,180,760 |
| 43055373 | Basophils/Leukocytes [Pure number fraction] in Blood by Automated count | LOINC | TRUE |  | 0.906 | 2,740 |
| 42528762 | Erythrocytes [#/volume] in Bone marrow by Automated count | LOINC | TRUE | 10*12/L | 0.905 | 0 |
| 3027017 | Erythrocytes [#/volume] in Blood by Manual count | LOINC | TRUE | 10*12/L | 0.905 | 83,150 |
| 3019198 | Lymphocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.903 | 267,765,170 |
| 3034531 | Granulocytes [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 0.899 | 26,001,190 |
| 3044916 | Immature granulocytes [Presence] in Blood by Automated count | LOINC | TRUE |  | 0.897 | 8,166,690 |
| 3007238 | Nucleated erythrocytes [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 0.896 | 20,005,040 |
| 3046553 | Variant lymphocytes [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 0.895 | 4,030 |
| 43055370 | Monocytes/Leukocytes [Pure number fraction] in Blood by Automated count | LOINC | TRUE |  | 0.894 | 1,670 |
| 43055369 | Neutrophils/Leukocytes [Pure number fraction] in Blood by Automated count | LOINC | TRUE |  | 0.893 | 5,500 |
| 3029315 | Leukocytes [#/volume] in Urine by Automated count | LOINC | TRUE | 10*6/L | 0.892 | 2,363,030 |
| 3046900 | Leukocytes [#/volume] corrected for nucleated erythrocytes in Blood by Automated count | LOINC | TRUE | 10*9/L | 0.891 | 6,687,880 |
| 3041084 | Immature granulocytes [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 0.889 | 24,510,690 |
| 43055371 | Lymphocytes/Leukocytes [Pure number fraction] in Blood by Automated count | LOINC | TRUE |  | 0.889 | 1,670 |
| 3043688 | Hemoglobin [Mass/volume] in Body fluid | LOINC | TRUE | g/L | 0.888 | 10,571,510 |
| 3050479 | Immature granulocytes/Leukocytes in Blood | LOINC | TRUE | % | 0.887 | 33,833,080 |
| 3010813 | Leukocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.887 | 375,926,800 |
| 3027484 | Hemoglobin [Mass/volume] in Blood by calculation | LOINC | TRUE | g/L | 0.887 | 8,657,930 |
| 3014886 | Neutrophils [#/volume] in Urine by Automated count | LOINC | TRUE | 10*6/L | 0.887 | 0 |
| 40765001 | Erythrocytes [#/volume] in Blood from Fetus by Automated count | LOINC | TRUE | 10*15/L | 0.886 | 5,240 |
| 3021904 | Hematocrit [Volume Fraction] of Cord blood by Automated count | LOINC | TRUE | % | 0.885 | 1,970 |
| 42528761 | Leukocytes [#/volume] in Bone marrow by Automated count | LOINC | TRUE | 10*9/L | 0.884 | 0 |
| 40765008 | Erythrocyte [DistWidth] in Red Blood Cells from Fetus by Automated count | LOINC | TRUE | % | 0.884 | 0 |
| 43055367 | Eosinophils/Leukocytes [Pure number fraction] in Blood by Manual count | LOINC | TRUE |  | 0.883 | 2,520 |
| 3015182 | Erythrocyte distribution width [Entitic volume] by Automated count | LOINC | FALSE |  | 0.883 | 39,847,170 |
| 3010748 | Hematocrit/Hemoglobin [Ratio] of Blood by Automated count | LOINC | TRUE |  | 0.882 | 0 |
| 3024574 | Basophils/Leukocytes in Specimen by Manual count | LOINC | TRUE | % | 0.881 | 1,900 |
| 3002173 | Hemoglobin [Mass/volume] in Arterial blood | LOINC | TRUE | g/L | 0.880 | 10,283,980 |
| 3026361 | Erythrocytes [#/volume] in Blood | LOINC | TRUE | 10*12/L | 0.879 | 362,010,460 |
| 3031368 | Variant lymphocytes/Leukocytes in Blood by Automated count | LOINC | TRUE | % | 0.879 | 287,160 |
| 40765004 | MCH [Entitic mass] in Fetus by Automated count | LOINC | TRUE | pg | 0.879 | 0 |
| 3012608 | Segmented neutrophils/Leukocytes in Blood by Automated count | LOINC | TRUE | % | 0.876 | 7,427,620 |
| 40768826 | Monocytes [#/volume] in Blood from Fetus by Manual count | LOINC | TRUE | 10*9/L | 0.876 | 0 |
| 40765002 | Hematocrit [Volume Fraction] of Blood from Fetus by Automated count | LOINC | TRUE | 1 | 0.876 | 5,240 |
| 40760950 | Erythrocytes [#/volume] in Dialysis fluid by Automated count | LOINC | TRUE | 10*12/L | 0.876 | 0 |
| 40768825 | Basophils [#/volume] in Blood from Fetus by Manual count | LOINC | TRUE | 10*9/L | 0.874 | 0 |
| 3013149 | Basophils+Eosinophils+Monocytes/Leukocytes in Blood by Automated count | LOINC | TRUE | % | 0.872 | 55,060 |
| 3020775 | Erythrocytes [#/volume] in Pleural fluid by Automated count | LOINC | TRUE | 10*9/L | 0.872 | 17,540 |
| 43055368 | Basophils/Leukocytes [Pure number fraction] in Blood by Manual count | LOINC | TRUE |  | 0.869 | 0 |
| 3013942 | Lymphocytes/Leukocytes in Synovial fluid by Automated count | LOINC | TRUE | % | 0.869 | 11,050 |
| 3030332 | Immature monocytes [#/volume] in Blood by Manual count | LOINC | TRUE | 10*9/L | 0.868 | 0 |
| 3026710 | Lymphocytes [#/volume] in Blood by Flow cytometry (FC) | LOINC | TRUE | 10*6/L | 0.866 | 14,860 |
| 3022231 | Eosinophils/Leukocytes in Body fluid by Manual count | LOINC | TRUE | % | 0.866 | 80,500 |
| 3008839 | Basophils/Leukocytes in Body fluid by Manual count | LOINC | TRUE | % | 0.866 | 17,330 |
| 1092234 | Monocytes [#/volume] in Blood by Flow cytometry (FC) | LOINC | TRUE | 10*9/L | 0.865 | 0 |
| 3049383 | Erythrocyte [DistWidth] in Red Blood Cells from Cord blood | LOINC | TRUE | % | 0.865 | 1,963,280 |
| 3022919 | MCV [Entitic mean volume] in Cord blood by Automated count | LOINC | TRUE | fL | 0.865 | 66,530 |
| 1988081 | Hematocrit [Pure volume fraction] of Cord blood by Automated count | LOINC | TRUE | % | 0.863 | 0 |
| 3001465 | Band form neutrophils [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 0.863 | 325,080 |
| 43055365 | Monocytes/Leukocytes [Pure number fraction] in Blood by Manual count | LOINC | TRUE |  | 0.863 | 0 |
| 3004411 | Monocytes/Leukocytes in Body fluid by Manual count | LOINC | TRUE | % | 0.862 | 79,190 |
| 40758903 | Hemoglobin [Mass/volume] in Blood by Oximetry | LOINC | TRUE | g/L | 0.861 | 18,540 |
| 3028920 | Lymphocytes Immunoblastic [#/volume] in Blood by Manual count | LOINC | TRUE | 10*9/L | 0.861 | 0 |
| 3028895 | Lymphoblasts/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.860 | 1,750 |
| 3013950 | Basophils+Eosinophils+Monocytes [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 0.860 | 55,330 |
| 3043107 | Immature eosinophils [#/volume] in Blood by Manual count | LOINC | TRUE | 10*9/L | 0.860 | 0 |
| 3022493 | Free Hemoglobin [Mass/volume] in Plasma | LOINC | TRUE | mg/L | 0.859 | 126,150 |
| 3019402 | Monocytes Abnormal/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.859 | 0 |
| 3006184 | Hemoglobin [Mass/volume] in Capillary blood | LOINC | TRUE | g/L | 0.858 | 545,330 |
| 40768824 | Eosinophils [#/volume] in Blood from Fetus by Manual count | LOINC | TRUE | 10*9/L | 0.858 | 0 |
| 3038248 | Deoxyhemoglobin [Mass/volume] in Blood | LOINC | TRUE | g/L | 0.858 | 100,680 |
| 3041717 | Basophils [#/volume] in Body fluid by Manual count | LOINC | TRUE | 10*9/L | 0.858 | 211,920 |
| 40761510 | Other cells/Leukocytes in Blood by Automated count | LOINC | TRUE | % | 0.858 | 4,060 |
| 3003338 | MCHC [Entitic Mass/volume] in Red Blood Cells | LOINC | TRUE | g/L | 0.858 | 412,003,450 |
| 43055364 | Neutrophils/Leukocytes [Pure number fraction] in Blood by Manual count | LOINC | TRUE |  | 0.857 | 0 |
| 40765007 | MCHC [Entitic Mass/volume] in Red Blood Cells from Fetus by Automated count | LOINC | TRUE | g/L | 0.855 | 0 |
| 3038720 | Eosinophils [#/volume] in Body fluid by Manual count | LOINC | TRUE | 10*9/L | 0.855 | 25,700 |
| 3004119 | Hemoglobin [Mass/volume] in Venous blood | LOINC | TRUE | g/L | 0.852 | 622,250 |
| 3006504 | Eosinophils/Leukocytes in Blood | LOINC | TRUE | % | 0.851 | 267,035,210 |
| 3014528 | Neutrophils [#/volume] in Pleural fluid by Automated count | LOINC | TRUE | 10*9/L | 0.851 | 0 |
| 3020688 | Eosinophils/Leukocytes in Sputum by Manual count | LOINC | TRUE | % | 0.849 | 2,130 |
| 3029798 | Monocytes [#/volume] in Body fluid by Manual count | LOINC | TRUE | 10*9/L | 0.847 | 25,760 |
| 40762351 | Hemoglobin [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.846 | 4,612,970 |
| 3023468 | Monocytes Abnormal [#/volume] in Blood by Manual count | LOINC | TRUE | 10*9/L | 0.845 | 0 |
| 37474072 | Immature granulocyte count in blood | SNOMED | FALSE |  | 0.839 | 0 |
| 3019069 | Monocytes/Leukocytes in Blood | LOINC | TRUE | % | 0.839 | 276,690,310 |
| 3026844 | Monocytes+Macrophages/Leukocytes in Specimen by Manual count | LOINC | TRUE | % | 0.836 | 1,550 |
| 40765003 | MCV [Entitic mean volume] in Red Blood Cells from Fetus by Automated count | LOINC | TRUE | fL | 0.833 | 4,570 |
| 46235808 | Reticulocyte distribution width [Ratio] in Blood by calculation | LOINC | TRUE | % | 0.833 | 0 |
| 3046909 | Immature basophils/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.831 | 2,340 |
| 3024731 | MCV [Entitic mean volume] in Red Blood Cells | LOINC | TRUE | fL | 0.825 | 360,858,490 |
| 3040168 | Immature granulocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.822 | 22,683,030 |
| 3050746 | Hematocrit [Volume Fraction] of Blood by Estimated | LOINC | TRUE | % | 0.817 | 487,640 |
| 3035941 | MCH [Entitic mass] | LOINC | TRUE | pg | 0.817 | 347,881,280 |
| 3009542 | Hematocrit [Volume Fraction] of Blood by calculation | LOINC | TRUE | % | 0.811 | 394,980,000 |
| 3019909 | Hematocrit [Volume Fraction] of Blood by Centrifugation | LOINC | TRUE | % | 0.808 | 64,470 |
| 3002888 | Erythrocyte distribution width [Entitic volume] | LOINC | FALSE |  | 0.799 | 11,134,140 |
| 40762530 | MCHC [Entitic Moles/volume] in Red Blood Cells | LOINC | TRUE | mmol/L | 0.792 | 0 |
| 3039417 | Platelet distribution width [Ratio] in Blood | LOINC | TRUE | % | 0.786 | 18,125,380 |
| 37397924 | Red blood cell distribution width | SNOMED | TRUE |  | 0.780 | 5,390,340 |
| 3002736 | Platelet distribution width [Entitic volume] in Blood by Automated count | LOINC | TRUE | fL | 0.774 | 15,706,740 |
| 3051341 | MCH [Entitic mass] in Cord blood | LOINC | TRUE | pg | 0.767 | 11,720 |
| 3051314 | MCHC [Entitic Mass/volume] in Red Blood Cells from Cord blood | LOINC | TRUE | g/L | 0.762 | 1,350 |
| 3019897 | Erythrocyte [DistWidth] in Red Blood Cells by Automated count | LOINC | TRUE | % | 0.762 | 187,023,820 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5197 | b-pvk+tkd,baso | % | % | 4387 | 573 | 50% | name+unit+values | 0 | [0.1, 0.2, 0.3, 0.3, 0.4, 0.5, 0.6, 0.7, 0.9] | AF[0,1] AM[0,1] MF[0,1] | N[4097];H[290] |  | Blood |  | Basophils/Leukocytes in Blood by Automated count |
| 5198 | b-pvk+tkd,baso | e9/l | e9/l | 4346 | 573 | 50% | name+unit+values | 0 | [0.01, 0.02, 0.02, 0.02, 0.03, 0.03, 0.04, 0.05, 0.06] | AF[0,0.09] AM[0,0.09] MF[0,0.09] | N[4219];H[127] |  | Blood |  | Basophils [#/volume] in Blood by Automated count |
| 5199 | b-pvk+tkd,eo | % | % | 4389 | 573 | 50% | name+unit+values | 0 | [0.3, 1, 1.4, 1.9, 2.4, 2.9, 3.5, 4.3, 5.7] | AF[1,6] AM[1,6] MF[0.85,5.55] | N[3127];L[873];H[389] |  | Blood |  | Eosinophils/Leukocytes in Blood by Automated count |
| 5200 | b-pvk+tkd,eo | e9/l | e9/l | 4356 | 573 | 50% | name+unit+values | 0 | [0.02, 0.07, 0.1, 0.13, 0.16, 0.2, 0.24, 0.3, 0.39] | AF[0.01,0.4] AM[0.01,0.4] MF[0.01,0.4] | N[3682];L[292];H[382] |  | Blood |  | Eosinophils [#/volume] in Blood by Automated count |
| 5201 | b-pvk+tkd,eryt | e12/l | e12/l | 4432 | 574 | 99% | name+unit+values | 0 | [3.7, 4, 4.2, 4.3, 4.5, 4.6, 4.7, 4.88, 5.1] | AF[3.9,5.2] AM[4.21,5.7] MF[3.9,5.33] | N[3388];L[917];H[127] |  | Blood |  | Erythrocytes [#/volume] in Blood by Automated count |
| 5202 | b-pvk+tkd,eryt |  |  | 28 | 26 | 1% | name | 100 |  | AF[3.9,5.2] AM[4.2,5.7] |  |  | Blood |  | Erythrocytes [#/volume] in Blood by Automated count |
| 5203 | b-pvk+tkd,hb | g/l | g/l | 4432 | 574 | 99% | name+unit+values | 0 | [110, 120, 126, 130, 134, 138, 141, 145, 152] | AF[117,155] AM[134,167] MF[115.49,151.4] | N[3118];L[1177];H[137] |  | Blood |  | Hemoglobin [Mass/volume] in Blood |
| 5204 | b-pvk+tkd,hb |  |  | 28 | 26 | 1% | name | 100 |  | AF[117,155] AM[134,167] |  |  | Blood |  | Hemoglobin [Mass/volume] in Blood |
| 5205 | b-pvk+tkd,hkr | osuus | ratio | 4431 | 574 | 99% | name+unit+values | 0 | [0.34, 0.365, 0.38, 0.39, 0.401, 0.41, 0.42, 0.43, 0.445] | AF[0.35,0.46] AM[0.39,0.5] MF[0.35,0.45] | N[3396];L[919];H[116] |  | Blood |  | Hematocrit [Volume Fraction] of Blood by Automated count |
| 5206 | b-pvk+tkd,hkr |  |  | 28 | 26 | 1% | name | 100 |  | AF[0.35,0.46] AM[0.39,0.5] |  |  | Blood |  | Hematocrit [Volume Fraction] of Blood by Automated count |
| 5207 | b-pvk+tkd,ig | % | % | 4380 | 572 | 50% | name+unit+values | 0 | [0, 0.1, 0.2, 0.2, 0.2, 0.2, 0.3, 0.4, 0.7] |  |  |  | Blood |  | Immature granulocytes/Leukocytes in Blood by Automated count |
| 5208 | b-pvk+tkd,ig |  |  | 27 | 23 | 0% | name | 100 |  |  |  |  | Blood |  | Immature granulocytes/Leukocytes in Blood by Automated count |
| 5209 | b-pvk+tkd,leuk | e9/l | e9/l | 4441 | 574 | 99% | name+unit+values | 0 | [4.6, 5.2, 5.8, 6.4, 7, 7.6, 8.3, 9.2, 10.7] | AF[3.4,8.2] AM[3.4,8.2] MF[3.61,9.02] | N[3025];L[58];H[1358] |  | Blood |  | Leukocytes [#/volume] in Blood by Automated count |
| 5210 | b-pvk+tkd,leuk |  |  | 23 | 22 | 1% | name | 100 |  | AM[3.4,8.2] |  |  | Blood |  | Leukocytes [#/volume] in Blood by Automated count |
| 5211 | b-pvk+tkd,lymph | % | % | 4402 | 573 | 50% | name+unit+values | 0 | [14.6, 18.8, 22.2, 24.9, 27.9, 30.8, 33.8, 37.6, 42.6] | AF[18,52] AM[18,52] MF[19.26,51.38] | N[3535];L[788];H[79] |  | Blood |  | Lymphocytes/Leukocytes in Blood by Automated count |
| 5212 | b-pvk+tkd,lymph | e9/l | e9/l | 4367 | 573 | 50% | name+unit+values | 0 | [1.07, 1.3, 1.5, 1.67, 1.87, 2.05, 2.27, 2.58, 3.02] | AF[1.2,3.5] AM[1.2,3.5] MF[1.2,3.5] | N[3502];L[662];H[203] |  | Blood |  | Lymphocytes [#/volume] in Blood by Automated count |
| 5213 | b-pvk+tkd,mch | pg | pg | 4427 | 573 | 99% | name+unit+values | 0 | [27, 29, 29, 30, 30, 31, 31, 32, 32] | AF[27,33] AM[27,33] MF[26.96,32.62] | N[4004];L[265];H[158] |  | Blood |  | MCH [Entitic mass] by Automated count |
| 5214 | b-pvk+tkd,mch |  |  | 26 | 25 | 1% | name | 100 |  | AF[27,33] AM[27,33] |  |  | Blood |  | MCH [Entitic mass] by Automated count |
| 5215 | b-pvk+tkd,mchc | g/l | g/l | 4422 | 573 | 99% | name+unit+values | 0 | [317, 323, 327, 330, 333, 336, 340, 344, 349] | AF[320,355] AM[320,355] MF[313.19,353.3] | N[3651];L[608];H[163] |  | Blood |  | MCHC [Mass/volume] by Automated count |
| 5216 | b-pvk+tkd,mchc |  |  | 27 | 26 | 1% | name | 100 |  | AF[320,355] AM[320,355] |  |  | Blood |  | MCHC [Mass/volume] by Automated count |
| 5217 | b-pvk+tkd,mcv | fl | fl | 4433 | 574 | 99% | name+unit+values | 0 | [84, 86, 88, 89, 90, 92, 93, 94, 96] | AF[82,98] AM[82,98] MF[79.94,97.09] | N[4013];L[231];H[189] |  | Blood |  | MCV [Entitic volume] by Automated count |
| 5218 | b-pvk+tkd,mcv |  |  | 25 | 24 | 1% | name | 100 |  | AF[82,98] AM[82,98] |  |  | Blood |  | MCV [Entitic volume] by Automated count |
| 5219 | b-pvk+tkd,mono | % | % | 4397 | 572 | 50% | name+unit+values | 0 | [6.4, 7.5, 8.2, 8.8, 9.4, 10, 10.7, 11.6, 13.1] | AF[4,12] AM[4,12] MF[3.4,10.96] | N[3640];L[41];H[716] |  | Blood |  | Monocytes/Leukocytes in Blood by Automated count |
| 5220 | b-pvk+tkd,mono | e9/l | e9/l | 4365 | 573 | 50% | name+unit+values | 0 | [0.41, 0.48, 0.54, 0.59, 0.65, 0.7, 0.78, 0.87, 1.03] | AF[0.2,0.8] AM[0.2,0.8] MF[0.2,0.8] | N[3168];L[10];H[1187] |  | Blood |  | Monocytes [#/volume] in Blood by Automated count |
| 5221 | b-pvk+tkd,neut | % | % | 4407 | 573 | 50% | name+unit+values | 0 | [43.3, 48, 51.8, 55.3, 58.5, 61.7, 65.4, 69.3, 74.3] | AF[35,72] AM[35,72] MF[35.66,72] | N[3684];L[112];H[611] |  | Blood |  | Neutrophils/Leukocytes in Blood by Automated count |
| 5222 | b-pvk+tkd,neut | e9/l | e9/l | 4373 | 573 | 50% | name+unit+values | 0 | [2.18, 2.66, 3.1, 3.54, 4, 4.52, 5.12, 5.92, 7.36] | AF[1.6,6.3] AM[1.6,6.3] MF[1.6,6.3] | N[3534];L[106];H[733] |  | Blood |  | Neutrophils [#/volume] in Blood by Automated count |
| 5223 | b-pvk+tkd,rdw | % | % | 4300 | 568 | 99% | name+unit+values | 0.02 | [12.5, 12.8, 13.2, 13.5, 13.8, 14.1, 14.6, 15.1, 16.5] | AF[0,15] AM[0,14] MF[0,15] | N[2998] |  | Blood |  | Erythrocyte distribution width [Ratio] by Automated count |
| 5224 | b-pvk+tkd,rdw |  |  | 30 | 27 | 1% | name | 76.67 |  | AF[0,15] | H[8] |  | Blood |  | Erythrocyte distribution width [Ratio] by Automated count |

