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
Here is group 145.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3027944 | Amphetamines [Presence] in Urine | LOINC | TRUE |  | 1.000 | 9,018,420 |
| 3006363 | Amphetamines [Presence] in Urine by Confirmatory method | LOINC | TRUE |  | 1.000 | 633,900 |
| 3012728 | Benzodiazepines [Presence] in Serum or Plasma | LOINC | TRUE |  | 1.000 | 192,410 |
| 3000764 | Benzodiazepines [Presence] in Urine | LOINC | TRUE |  | 1.000 | 3,467,410 |
| 3035732 | Benzodiazepines [Presence] in Urine by Confirmatory method | LOINC | TRUE |  | 1.000 | 645,360 |
| 3007463 | Buprenorphine [Presence] in Urine | LOINC | TRUE |  | 1.000 | 3,135,670 |
| 3014603 | Buprenorphine [Presence] in Urine by Confirmatory method | LOINC | TRUE |  | 1.000 | 745,350 |
| 3016879 | Cocaine [Presence] in Urine | LOINC | TRUE |  | 1.000 | 14,571,980 |
| 3011397 | Hemoglobin [Presence] in Urine by Test strip | LOINC | TRUE |  | 1.000 | 39,235,080 |
| 3021601 | Nitrite [Presence] in Urine by Test strip | LOINC | TRUE |  | 1.000 | 124,044,480 |
| 3013931 | Oligosaccharides [Presence] in Urine | LOINC | TRUE |  | 1.000 | 0 |
| 3027008 | Opiates [Presence] in Urine | LOINC | TRUE |  | 1.000 | 1,972,810 |
| 3017509 | Phencyclidine [Presence] in Urine | LOINC | TRUE |  | 1.000 | 2,564,680 |
| 3011802 | Propoxyphene [Presence] in Urine | LOINC | TRUE |  | 1.000 | 919,620 |
| 4147583 | Specific gravity of urine | SNOMED | TRUE |  | 1.000 | 0 |
| 3003017 | Amphetamine [Presence] in Urine by Confirmatory method | LOINC | TRUE |  | 0.974 | 159,220 |
| 3022551 | Methylenedioxymethamphetamine [Presence] in Urine | LOINC | TRUE |  | 0.966 | 157,010 |
| 1091049 | Amphetamine [Presence] in Urine | LOINC | TRUE |  | 0.963 | 0 |
| 3030758 | Nitrite [Presence] in Urine by Automated test strip | LOINC | TRUE |  | 0.952 | 3,676,940 |
| 40760861 | Hemoglobin [Presence] in Urine by Automated test strip | LOINC | TRUE |  | 0.949 | 754,820 |
| 21491928 | Buprenorphine [Presence] in Blood by Confirmatory method | LOINC | TRUE |  | 0.942 | 0 |
| 3052141 | Buprenorphine+Norbuprenorphine [Presence] in Urine | LOINC | TRUE |  | 0.937 | 132,200 |
| 3010320 | Phencyclidine [Presence] in Specimen | LOINC | TRUE |  | 0.935 | 49,330 |
| 3013314 | Amphetamines [Presence] in Serum or Plasma by Confirmatory method | LOINC | TRUE |  | 0.933 | 0 |
| 1988963 | Designer benzodiazepines [Presence] in Urine by Confirmatory method | LOINC | TRUE |  | 0.931 | 0 |
| 3007771 | Amphetamines [Presence] in Specimen | LOINC | TRUE |  | 0.930 | 51,190 |
| 3004398 | Amphetamines [Identifier] in Urine by Confirmatory method | LOINC | TRUE |  | 0.925 | 0 |
| 3034222 | Amphetamines [Presence] in Urine by SAMHSA confirm method | LOINC | TRUE |  | 0.924 | 0 |
| 3045043 | Propoxyphene [Presence] in Specimen | LOINC | TRUE |  | 0.924 | 17,100 |
| 3045942 | Benzodiazepines [Presence] in Specimen | LOINC | TRUE |  | 0.918 | 55,450 |
| 3009956 | Propoxyphene [Presence] in Urine by Screen method | LOINC | TRUE |  | 0.917 | 1,136,600 |
| 3017042 | Phencyclidine [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.917 | 33,740 |
| 3044286 | Opiates [Presence] in Specimen | LOINC | TRUE |  | 0.916 | 59,780 |
| 3033848 | Amphetamines [Presence] in Meconium by Confirmatory method | LOINC | TRUE |  | 0.914 | 0 |
| 3037491 | Amphetamines [Mass/volume] in Urine by Confirmatory method | LOINC | TRUE | ug/L | 0.912 | 8,260 |
| 3051596 | Benzodiazepines [Presence] in Serum or Plasma by Screen method | LOINC | TRUE |  | 0.912 | 80,740 |
| 3023022 | Amphetaminil [Presence] in Urine | LOINC | TRUE |  | 0.911 | 0 |
| 3012579 | Amphetamines [Presence] in Unknown substance by Confirmatory method | LOINC | TRUE |  | 0.911 | 0 |
| 1001926 | Buprenorphine [Presence] in Urine by Screen method | LOINC | TRUE |  | 0.911 | 30,570 |
| 3021477 | Benzodiazepines [Mass/volume] in Urine by Confirmatory method | LOINC | TRUE | ug/L | 0.911 | 109,910 |
| 3042812 | Nitrite [Presence] in Urine | LOINC | TRUE |  | 0.910 | 8,603,460 |
| 40768810 | Amphetamine [Presence] in Serum or Plasma by Confirmatory method | LOINC | TRUE |  | 0.909 | 0 |
| 3014028 | Methamphetamine [Presence] in Urine by Confirmatory method | LOINC | TRUE |  | 0.908 | 155,360 |
| 3004709 | Norpropoxyphene [Presence] in Urine | LOINC | TRUE |  | 0.908 | 4,770 |
| 647106 | Designer benzodiazepines [Presence] in Urine | LOINC | FALSE |  | 0.908 | 0 |
| 46235087 | Buprenorphine [Presence] in Saliva (oral fluid) by Confirmatory method | LOINC | TRUE |  | 0.907 | 10,370 |
| 3032729 | Buprenorphine [Mass/volume] in Urine by Confirmatory method | LOINC | TRUE | ug/L | 0.907 | 247,260 |
| 3009531 | Nitrite [Mass/volume] in Urine by Test strip | LOINC | TRUE | g/L | 0.904 | 6,760,160 |
| 3013184 | Phencyclidine [Presence] in Urine by Screen method | LOINC | TRUE |  | 0.904 | 3,066,730 |
| 3004498 | Phencyclidine [Presence] in Urine by Confirmatory method | LOINC | TRUE |  | 0.902 | 438,720 |
| 3013120 | Amphetamines [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.901 | 44,050 |
| 3019377 | Propoxyphene [Presence] in Urine by Confirmatory method | LOINC | TRUE |  | 0.901 | 340,750 |
| 3049958 | Benzodiazepines [Presence] in Meconium by Confirmatory method | LOINC | TRUE |  | 0.901 | 0 |
| 3007682 | Benzodiazepines [Presence] in Urine by Screen method | LOINC | TRUE |  | 0.901 | 22,087,550 |
| 646961 | Phencyclidine [Measurement] in Urine | LOINC | FALSE |  | 0.900 | 0 |
| 42870589 | Drugs of abuse panel - Urine by Screen method | LOINC | TRUE |  | 0.900 | 71,900 |
| 40761463 | Norbuprenorphine [Presence] in Urine by Confirmatory method | LOINC | TRUE |  | 0.899 | 121,850 |
| 3003344 | Hemoglobin [Presence] in Urine | LOINC | TRUE |  | 0.899 | 11,072,790 |
| 1247077 | Benzodiazepine in urine by confirmatory technique | SNOMED | TRUE |  | 0.898 | 0 |
| 3035106 | Propoxyphene [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.898 | 126,650 |
| 3016281 | Phencyclidine [Presence] in Urine by SAMHSA screen method | LOINC | TRUE |  | 0.896 | 0 |
| 3044552 | Amphetamine+Methamphetamine [Presence] in Urine | LOINC | TRUE |  | 0.895 | 634,720 |
| 3013419 | Phencyclidine [Presence] in Stool | LOINC | TRUE |  | 0.894 | 0 |
| 3034789 | Benzodiazepines positive [Identifier] in Urine by Confirmatory method | LOINC | TRUE |  | 0.894 | 0 |
| 3041060 | Methylenedioxymethamphetamine [Presence] in Specimen | LOINC | TRUE |  | 0.894 | 25,560 |
| 3023596 | Amphetamines [Presence] in Urine by Screen method | LOINC | TRUE |  | 0.894 | 8,191,070 |
| 3049185 | Hemoglobin [Mass/volume] in Urine by Test strip | LOINC | TRUE | mg/L | 0.894 | 83,500 |
| 40763812 | Methylenedioxyethylamphetamine [Presence] in Urine | LOINC | TRUE |  | 0.894 | 338,020 |
| 43055087 | Benzodiazepines [Presence] in Saliva (oral fluid) by Confirmatory method | LOINC | TRUE |  | 0.893 | 15,500 |
| 3031951 | Benzodiazepines [Presence] in Blood | LOINC | TRUE |  | 0.892 | 35,930 |
| 3040639 | Cocaine [Presence] in Specimen | LOINC | TRUE |  | 0.892 | 35,110 |
| 3015208 | Opiates [Presence] in Urine by Screen method | LOINC | TRUE |  | 0.892 | 25,430,930 |
| 649319 | Benzodiazepines [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.890 | 0 |
| 40761460 | Buprenorphine+Norbuprenorphine [Presence] in Urine by Screen method | LOINC | TRUE |  | 0.890 | 19,000 |
| 3035048 | Amphetamines [Presence] in Urine by SAMHSA screen method | LOINC | TRUE |  | 0.889 | 0 |
| 3018060 | Cocaine [Presence] in Urine by Screen method | LOINC | TRUE |  | 0.889 | 5,203,540 |
| 3009252 | Propoxyphene [Presence] in Stool | LOINC | TRUE |  | 0.888 | 2,110 |
| 646573 | Propoxyphene [Measurement] in Urine | LOINC | FALSE |  | 0.888 | 0 |
| 3006459 | Amphetamines [Presence] in Stool | LOINC | TRUE |  | 0.887 | 3,250 |
| 647935 | Buprenorphine [Measurement] in Urine | LOINC | FALSE |  | 0.887 | 0 |
| 3015764 | Phencyclidine [Presence] in Urine by SAMHSA confirm method | LOINC | TRUE |  | 0.886 | 0 |
| 3029115 | Methylenedioxyamphetamine [Presence] in Urine | LOINC | TRUE |  | 0.886 | 49,500 |
| 3019121 | Opiates [Presence] in Urine by SAMHSA screen method | LOINC | TRUE |  | 0.885 | 0 |
| 46235084 | Buprenorphine+Norbuprenorphine [Presence] in Saliva (oral fluid) by Confirmatory method | LOINC | TRUE |  | 0.885 | 0 |
| 3020993 | Methylenedioxymethamphetamine [Presence] in Urine by Confirmatory method | LOINC | TRUE |  | 0.884 | 113,380 |
| 3035722 | Cocaine [Presence] in Urine by Confirmatory method | LOINC | TRUE |  | 0.884 | 617,240 |
| 3014746 | Phencyclidine [Presence] in Unknown substance | LOINC | TRUE |  | 0.884 | 161,240 |
| 3023562 | Opiates [Presence] in Urine by Confirmatory method | LOINC | TRUE |  | 0.883 | 1,023,680 |
| 1175388 | Benzodiazepines panel - Urine by Confirmatory method | LOINC | TRUE |  | 0.883 | 0 |
| 3012479 | Opiates [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.881 | 62,320 |
| 3002148 | Methylenedioxymethamphetamine [Presence] in Urine by Screen method | LOINC | TRUE |  | 0.879 | 113,560 |
| 3026895 | Opiates [Presence] in Stool | LOINC | TRUE |  | 0.879 | 0 |
| 3036541 | Propoxyphene + Norpropoxyphene [Presence] in Urine by Screen method | LOINC | TRUE |  | 0.878 | 4,390 |
| 3038807 | Methylenedioxymethamphetamine [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.876 | 7,380 |
| 3043949 | Sialooligosaccharides [Presence] in Urine | LOINC | TRUE |  | 0.875 | 0 |
| 647235 | Benzodiazepines [Measurement] in Urine | LOINC | FALSE |  | 0.875 | 0 |
| 3037377 | Propoxyphene + Norpropoxyphene [Presence] in Urine by Confirmatory method | LOINC | TRUE |  | 0.874 | 0 |
| 3026900 | Benzodiazepines [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.874 | 2,360 |
| 1092378 | Norbuprenorphine [Presence] in Urine | LOINC | TRUE |  | 0.869 | 0 |
| 647067 | Opiates [Measurement] in Urine | LOINC | FALSE |  | 0.869 | 0 |
| 42529510 | Buprenorphine [Presence] in Specimen by Screen method | LOINC | TRUE |  | 0.869 | 39,530 |
| 21491462 | Benzodiazepines [Presence] in Serum or Plasma by Screen method >200 ng/mL | LOINC | TRUE |  | 0.868 | 0 |
| 37208989 | Nitrite presence in urine | SNOMED | TRUE |  | 0.866 | 0 |
| 648307 | Cocaine [Measurement] in Urine | LOINC | FALSE |  | 0.865 | 0 |
| 1469855 | Buprenorphine [Presence] in Hair | LOINC | TRUE |  | 0.863 | 0 |
| 1001641 | Benzodiazepines panel [Presence] - Urine by Screen method | LOINC | TRUE |  | 0.863 | 0 |
| 3001858 | Opiates [Presence] in Meconium | LOINC | TRUE |  | 0.859 | 5,960 |
| 645265 | Methylenedioxymethamphetamine [Measurement] in Urine | LOINC | FALSE |  | 0.858 | 0 |
| 3015271 | Benzodiazepines [Presence] in Stool | LOINC | TRUE |  | 0.857 | 0 |
| 3043124 | Oligosaccharides pattern [Interpretation] in Urine | LOINC | TRUE |  | 0.854 | 0 |
| 3042009 | Drugs identified in Urine by Confirmatory method | LOINC | TRUE |  | 0.854 | 340,180 |
| 3013632 | Cocaine [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.854 | 25,400 |
| 3001272 | Opiates [Presence] in Urine by SAMHSA confirm method | LOINC | TRUE |  | 0.852 | 0 |
| 3022890 | Cocaine [Presence] in Blood | LOINC | TRUE |  | 0.852 | 21,010 |
| 1175818 | Buprenorphine-3-glucuronide [Presence] in Urine by Screen method | LOINC | TRUE |  | 0.851 | 3,480 |
| 3022814 | ALPRAZolam [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.848 | 7,320 |
| 37473959 | Oligosaccharide in urine qualitative result | SNOMED | FALSE |  | 0.847 | 0 |
| 3036793 | Temazepam [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.847 | 1,870 |
| 3030267 | Hemoglobin [Mass/volume] in Urine by Automated test strip | LOINC | TRUE | mg/L | 0.843 | 604,640 |
| 3013895 | Saccharides [Presence] in Urine | LOINC | TRUE |  | 0.842 | 0 |
| 3006462 | Nitrate [Presence] in Urine | LOINC | TRUE |  | 0.842 | 102,610 |
| 4197608 | Measurement of 3,4-methylenedioxymethamphetamine in urine | SNOMED | TRUE |  | 0.840 | 0 |
| 40768439 | Drugs of abuse 5 panel - Urine by Screen method | LOINC | TRUE |  | 0.840 | 13,290 |
| 3029490 | Free Hemoglobin [Presence] in Urine | LOINC | TRUE |  | 0.839 | 45,060 |
| 40763813 | Methylenedioxyethylamphetamine [Presence] in Specimen | LOINC | TRUE |  | 0.838 | 5,550 |
| 4192939 | Drugs of abuse urine screening test | SNOMED | TRUE |  | 0.838 | 295,160 |
| 1616954 | Amphetamines panel - Urine by Confirmatory method | LOINC | TRUE |  | 0.838 | 0 |
| 36660149 | OxyCODONE and metabolites panel - Urine by Confirmatory method | LOINC | TRUE |  | 0.837 | 0 |
| 36305828 | Drugs of abuse screen W Reflex confirm panel - Urine | LOINC | TRUE |  | 0.833 | 0 |
| 3018019 | Cocaine [Mass/volume] in Urine | LOINC | TRUE | ug/L | 0.830 | 798,810 |
| 43533384 | Drugs of abuse panel - Blood by Screen method | LOINC | TRUE |  | 0.830 | 0 |
| 3039801 | Cocaine [Presence] in Meconium | LOINC | TRUE |  | 0.827 | 7,480 |
| 3021257 | Drugs of abuse 5 panel - Urine | LOINC | TRUE |  | 0.827 | 83,690 |
| 37208988 | Haemoglobin presence in urine | SNOMED | TRUE |  | 0.825 | 0 |
| 1001557 | Synthetic opioids panel - Urine by Confirmatory method | LOINC | TRUE |  | 0.825 | 0 |
| 3034076 | Specific gravity of 24 hour Urine | LOINC | TRUE |  | 0.823 | 8,130 |
| 1175703 | Drugs of abuse panel - Body fluid | LOINC | TRUE |  | 0.823 | 0 |
| 3049497 | Oligosaccharides pattern [Interpretation] in Urine Narrative | LOINC | TRUE |  | 0.820 | 0 |
| 3044221 | Cocaine [Presence] in Hair | LOINC | TRUE |  | 0.820 | 0 |
| 35609595 | Urine specific gravity | SNOMED | TRUE |  | 0.820 | 0 |
| 4198266 | Nitrite detected in urine | SNOMED | TRUE |  | 0.819 | 0 |
| 3019150 | Specific gravity of Urine by Refractometry | LOINC | TRUE | 1 | 0.819 | 3,768,370 |
| 3014051 | Protein [Presence] in Urine by Test strip | LOINC | TRUE |  | 0.813 | 73,560,830 |
| 3050761 | Monosaccharides.sulfated [Presence] in Urine | LOINC | TRUE |  | 0.809 | 0 |
| 37170431 | Oligosaccharide molar concentration in urine | SNOMED | TRUE |  | 0.809 | 0 |
| 3029937 | Albumin [Presence] in Urine by Test strip | LOINC | TRUE |  | 0.806 | 535,060 |
| 4232336 | Drug of abuse screen | SNOMED | TRUE |  | 0.803 | 0 |
| 4175470 | Specific gravity | SNOMED | TRUE |  | 0.801 | 108,390 |
| 3009261 | Glucose [Presence] in Urine by Test strip | LOINC | TRUE |  | 0.799 | 19,218,720 |
| 4238668 | Drug of abuse, qualitative screen | SNOMED | TRUE |  | 0.790 | 0 |
| 4065777 | Urine nitrite | SNOMED | TRUE |  | 0.789 | 15,320 |
| 3043812 | Specific gravity of 24 hour Urine by Refractometry | LOINC | TRUE |  | 0.786 | 0 |
| 3037242 | Nitrite [Mass/volume] in Urine | LOINC | TRUE | g/L | 0.786 | 2,313,390 |
| 40761558 | Sulfites [Presence] in Urine by Test strip | LOINC | TRUE |  | 0.784 | 0 |
| 44816628 | Oligosaccharides pattern [Interpretation] in 24 hour Urine Narrative | LOINC | TRUE |  | 0.783 | 0 |
| 3039379 | Sucrose [Presence] in Urine | LOINC | TRUE |  | 0.780 | 0 |
| 3000330 | Specific gravity of Urine by Test strip | LOINC | TRUE | 1 | 0.777 | 125,271,600 |
| 3046619 | Specific gravity of Specimen | LOINC | TRUE |  | 0.771 | 396,160 |
| 3011288 | Drugs identified in Urine by Screen method Nominal | LOINC | TRUE |  | 0.768 | 817,190 |
| 3037850 | Specific gravity of Body fluid | LOINC | TRUE |  | 0.763 | 217,740 |
| 3039919 | Specific gravity of Urine by Automated test strip | LOINC | TRUE | 1 | 0.757 | 3,737,220 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 4128 | s-bendi-o |  |  | 44 | 43 | 100% | name | 100 |  |  |  | S -Bentsodiatsepiinit (kval) | Serum | Qualitative test (also semi-quantitative) | Benzodiazepines [Presence] in Serum or Plasma |
| 4129 | u-amfet-o |  |  | 52734 | 25828 | 100% | name | 100 |  |  | N[7901];A[616] | U -Amfetamiini (kval) | Urine | Qualitative test (also semi-quantitative) | Amphetamines [Presence] in Urine |
| 4130 | u-amfetct |  |  | 598 | 269 | 100% | name | 100 |  |  | N[59];A[30] | U -Amfetamiini ja sen johdannaiset, varmistus | Urine |  | Amphetamines [Presence] in Urine by Confirmatory method |
| 4131 | u-bendi-o |  |  | 55702 | 26034 | 100% | name | 100 |  |  | N[7986];A[2747] | U -Bentsodiatsepiinit (kval) | Urine | Qualitative test (also semi-quantitative) | Benzodiazepines [Presence] in Urine |
| 4132 | u-bendict |  |  | 2141 | 740 | 99% | name | 100 |  |  | N[78];A[129] | U -Bentsodiatsepiinit, varmistus | Urine |  | Benzodiazepines [Presence] in Urine by Confirmatory method |
| 4133 | u-bupre-o |  |  | 46676 | 20725 | 100% | name | 100 |  |  | N[6922];A[2949] | U -Buprenorfiini (kval) | Urine | Qualitative test (also semi-quantitative) | Buprenorphine [Presence] in Urine |
| 4134 | u-buprect |  |  | 1905 | 250 | 100% | name | 100 |  |  | N[100];A[82] | U -Buprenorfiini, varmistus | Urine |  | Buprenorphine [Presence] in Urine by Confirmatory method |
| 4135 | u-dxpro-o |  |  | 128 | 107 | 100% | name | 100 |  |  |  | U -Dekstropropoksifeeni, seulonta (kval) | Urine | Qualitative test (also semi-quantitative) | Propoxyphene [Presence] in Urine |
| 4136 | u-fensy-o |  |  | 1152 | 638 | 100% | name | 100 |  |  | N[26] | U -Fensyklidiini, seulonta (kval) | Urine | Qualitative test (also semi-quantitative) | Phencyclidine [Presence] in Urine |
| 4137 | u-huum-o |  |  | 38099 | 15889 | 100% | name | 100 |  |  | N[3504];A[391] | U -Huumeseulonta (kval) | Urine | Qualitative test (also semi-quantitative) | Drugs of abuse screen [Presence] in Urine |
| 4138 | u-huumlct |  |  | 17848 | 4927 | 100% | name | 100 |  |  | N[8151] | U -Huume- ja lääkeainetutkimus, laaja, varmistus | Urine |  | Drugs of abuse panel - Urine by Confirmatory method |
| 4139 | u-koka-o |  |  | 52986 | 24404 | 100% | name | 100 |  |  | N[7867];A[21] | U -Kokaiini (kval) | Urine | Qualitative test (also semi-quantitative) | Cocaine [Presence] in Urine |
| 4140 | u-mdma-o |  |  | 8103 | 3696 | 100% | name | 100 |  |  | N[4347];A[44] | U -Metyleenidioksimetamfetamiini (kval) | Urine | Qualitative test (also semi-quantitative) | 3,4-Methylenedioxymethamphetamine [Presence] in Urine |
| 4141 | u-nitr-o | estimate | estimate | 187610 | 53396 | 21% | name+unit+values | 0.99 | [0, 0, 0, 0, 0, 0, 0, 0, 0] |  | N[14855];A[588] | U -Nitriitti (kval) | Urine | Qualitative test (also semi-quantitative) | Nitrite [Presence] in Urine by Test strip |
| 4142 | u-nitr-o |  |  | 711532 | 200465 | 79% | name | 100 |  | AF[0,0] AM[0,0] MM[0,0] | N[162606];A[40642] | U -Nitriitti (kval) | Urine | Qualitative test (also semi-quantitative) | Nitrite [Presence] in Urine by Test strip |
| 4143 | u-nitr-o. |  |  | 25293 | 11288 | 100% | name | 99.96 |  |  | N[6513] |  | Urine |  | Nitrite [Presence] in Urine by Test strip |
| 4144 | u-oligs-o |  |  | 22 | 21 | 100% | name | 100 |  |  |  | U -Oligosakkaridit (kval) | Urine | Qualitative test (also semi-quantitative) | Oligosaccharides [Presence] in Urine |
| 4145 | u-ominp-h |  |  | 13503 | 5153 | 100% | name+values | 3.5 | [1.005, 1.007, 1.01, 1.012, 1.015, 1.017, 1.02, 1.022, 1.026] |  | N[3961] |  | Urine |  | Specific gravity of Urine |
| 4146 | u-opiaa-o |  |  | 55113 | 26154 | 100% | name | 100 |  |  | N[7550];A[319] | U -Opiaatit, seulonta (kval); U -Opiaatit (kval) | Urine | Qualitative test (also semi-quantitative) | Opiates [Presence] in Urine |
| 4147 | u-veri-o | form | estimate | 4609 | 1397 | 11% | name+unit+values | 0 | [0, 0, 0, 0, 0, 1, 1, 2, 3] |  | N[3856];A[495] | U -Veri (kval) | Urine | Qualitative test (also semi-quantitative) | Hemoglobin [Presence] in Urine by Test strip |
| 4148 | u-veri-o |  |  | 36612 | 10993 | 89% | name | 100 |  |  | N[8429];A[7586] | U -Veri (kval) | Urine | Qualitative test (also semi-quantitative) | Hemoglobin [Presence] in Urine by Test strip |

