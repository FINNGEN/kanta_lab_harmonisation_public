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
Here is group 29.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3013115 | Eosinophils [#/volume] in Blood | LOINC | TRUE | 10*9/L | 1.000 | 255,264,390 |
| 3006504 | Eosinophils/Leukocytes in Blood | LOINC | TRUE | % | 1.000 | 267,035,210 |
| 3023599 | MCV [Entitic mean volume] in Red Blood Cells by Automated count | LOINC | TRUE | fL | 1.000 | 221,833,740 |
| 40765161 | Human bocavirus DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 1.000 | 59,790 |
| 3001604 | Monocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 1.000 | 263,055,230 |
| 3019069 | Monocytes/Leukocytes in Blood | LOINC | TRUE | % | 1.000 | 276,690,310 |
| 3017181 | Myelocytes/Leukocytes in Blood | LOINC | TRUE | % | 1.000 | 7,261,480 |
| 3021440 | Promyelocytes/Leukocytes in Blood | LOINC | TRUE | % | 1.000 | 7,261,480 |
| 36305655 | Human bocavirus DNA [Presence] in Upper respiratory specimen by NAA with probe detection | LOINC | TRUE |  | 0.950 | 19,790 |
| 36204249 | Human bocavirus DNA [Presence] in Tissue by NAA with probe detection | LOINC | TRUE |  | 0.941 | 0 |
| 1469496 | Human bocavirus DNA [Presence] in Sputum by NAA with probe detection | LOINC | TRUE |  | 0.937 | 0 |
| 1259587 | Human bocavirus DNA [Presence] in Upper respiratory specimen by NAA with non-probe detection | LOINC | TRUE |  | 0.936 | 0 |
| 1092055 | Human bocavirus DNA [Presence] in Nasopharynx by NAA with probe detection | LOINC | TRUE |  | 0.936 | 0 |
| 36303776 | Human bocavirus DNA [Presence] in Lower respiratory specimen by NAA with probe detection | LOINC | TRUE |  | 0.934 | 0 |
| 3028615 | Eosinophils [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 0.917 | 153,493,630 |
| 3033575 | Monocytes [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 0.915 | 137,788,160 |
| 3009932 | Eosinophils [#/volume] in Blood by Manual count | LOINC | TRUE | 10*9/L | 0.914 | 1,283,810 |
| 4077505 | Myelocytes in blood | SNOMED | TRUE |  | 0.914 | 0 |
| 1091185 | Human bocavirus 1+2+3+4 DNA [Presence] in Bronchial specimen by NAA with probe detection | LOINC | TRUE |  | 0.911 | 0 |
| 37021321 | Human bocavirus 1+2+3 DNA [Presence] in Respiratory system specimen by NAA with probe detection | LOINC | TRUE |  | 0.910 | 0 |
| 3039367 | Monocytes+Macrophages/Leukocytes in Blood | LOINC | TRUE | % | 0.904 | 0 |
| 3024394 | Myelocytes/Leukocytes in Body fluid | LOINC | TRUE | % | 0.901 | 754,790 |
| 3034107 | Monocytes [#/volume] in Blood by Manual count | LOINC | TRUE | 10*9/L | 0.901 | 2,504,440 |
| 3032084 | Eosinophils [#/volume] in Body fluid | LOINC | TRUE | 10*9/L | 0.892 | 1,335,220 |
| 3024731 | MCV [Entitic mean volume] in Red Blood Cells | LOINC | TRUE | fL | 0.889 | 360,858,490 |
| 3038104 | Monocytes/Leukocytes in Body fluid | LOINC | TRUE | % | 0.888 | 2,797,130 |
| 3032917 | Immature eosinophils [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.887 | 0 |
| 3031141 | Monocytes [#/volume] in Body fluid | LOINC | TRUE | 10*9/L | 0.887 | 1,329,820 |
| 3021453 | Eosinophils/Leukocytes in Body fluid | LOINC | TRUE | % | 0.885 | 1,803,510 |
| 3023316 | Promyelocytes/Leukocytes in Body fluid | LOINC | TRUE | % | 0.884 | 7,400 |
| 3031781 | Immature monocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.884 | 0 |
| 42869451 | Hemoglobin [Entitic mass] in Reticulocytes by Automated count | LOINC | TRUE | pg | 0.884 | 182,920 |
| 44787042 | Monocytes [#/volume] in Cord blood | LOINC | TRUE | 10*9/L | 0.881 | 0 |
| 3013084 | Monocytes Abnormal/Leukocytes in Blood | LOINC | TRUE | % | 0.879 | 0 |
| 3002179 | Metamyelocytes/Leukocytes in Blood | LOINC | TRUE | % | 0.878 | 8,706,620 |
| 1092075 | Human bocavirus 1+2+3+4 DNA [Presence] in Bronchoalveolar lavage by NAA with probe detection | LOINC | TRUE |  | 0.875 | 0 |
| 1092234 | Monocytes [#/volume] in Blood by Flow cytometry (FC) | LOINC | TRUE | 10*9/L | 0.874 | 0 |
| 44787047 | Eosinophils [#/volume] in Cord blood | LOINC | TRUE | 10*9/L | 0.871 | 0 |
| 3002272 | Eosinophils/Leukocytes in Specimen | LOINC | TRUE | % | 0.870 | 1,650 |
| 40765003 | MCV [Entitic mean volume] in Red Blood Cells from Fetus by Automated count | LOINC | TRUE | fL | 0.870 | 4,570 |
| 3014695 | Myeloblasts/Leukocytes in Blood | LOINC | TRUE | % | 0.869 | 0 |
| 3026260 | Monocytes Abnormal [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.865 | 7,850 |
| 3021940 | Eosinophils/Leukocytes in Sputum | LOINC | TRUE | % | 0.861 | 36,630 |
| 3031805 | Promonocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.858 | 66,730 |
| 43533918 | Hemoglobin [Entitic substance] in Reticulocytes by Automated count | LOINC | TRUE | fmol | 0.854 | 81,850 |
| 3032360 | Lymphocytes+Monocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.853 | 0 |
| 3032929 | Immature eosinophils/Leukocytes in Blood | LOINC | TRUE | % | 0.853 | 0 |
| 3011587 | Promyelocytes/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.852 | 888,630 |
| 3015956 | Eosinophils/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.852 | 4,637,190 |
| 3022919 | MCV [Entitic mean volume] in Cord blood by Automated count | LOINC | TRUE | fL | 0.852 | 66,530 |
| 3010457 | Eosinophils/Leukocytes in Blood by Automated count | LOINC | TRUE | % | 0.851 | 169,163,810 |
| 3018229 | Myelocytes/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.850 | 1,870,090 |
| 3035768 | Promonocytes/Leukocytes in Blood | LOINC | TRUE | % | 0.850 | 191,190 |
| 3038720 | Eosinophils [#/volume] in Body fluid by Manual count | LOINC | TRUE | 10*9/L | 0.847 | 25,700 |
| 3006315 | Basophils [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.846 | 252,239,060 |
| 3010748 | Hematocrit/Hemoglobin [Ratio] of Blood by Automated count | LOINC | TRUE |  | 0.840 | 0 |
| 3011948 | Monocytes/Leukocytes in Blood by Automated count | LOINC | TRUE | % | 0.839 | 162,710,420 |
| 3022407 | Monocytes/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.838 | 9,813,340 |
| 3031793 | Immature monocytes/Leukocytes in Blood | LOINC | TRUE | % | 0.838 | 0 |
| 3032072 | Eosinophils [#/volume] in Pleural fluid | LOINC | TRUE | 10*9/L | 0.836 | 1,110 |
| 3005377 | Eosinophils/Leukocytes in Stool | LOINC | TRUE | % | 0.836 | 0 |
| 3043107 | Immature eosinophils [#/volume] in Blood by Manual count | LOINC | TRUE | 10*9/L | 0.836 | 0 |
| 44787068 | Myelocytes.neutrophilic/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.833 | 0 |
| 3027359 | Monocytes/Leukocytes in Urine | LOINC | TRUE | % | 0.831 | 0 |
| 3022709 | Promyelocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.826 | 1,606,090 |
| 3964927 | Monocytes/Leukocytes in Blood by Flow cytometry (FC) | LOINC | TRUE | % | 0.823 | 0 |
| 1091949 | Eosinophils/Leukocytes in Urine sediment | LOINC | TRUE | % | 0.823 | 0 |
| 36770405 | Myelocytes | Cancer Modifier | TRUE |  | 0.821 | 0 |
| 3000121 | Eosinophils/Leukocytes in Bronchial specimen | LOINC | TRUE | % | 0.820 | 9,610 |
| 3009744 | MCHC [Entitic Mass/volume] in Red Blood Cells by Automated count | LOINC | TRUE | g/L | 0.814 | 210,549,670 |
| 3023314 | Hematocrit [Volume Fraction] of Blood by Automated count | LOINC | TRUE | % | 0.810 | 215,020,860 |
| 36768344 | Promyelocytes | Cancer Modifier | TRUE |  | 0.807 | 0 |
| 3020416 | Erythrocytes [#/volume] in Blood by Automated count | LOINC | TRUE | 10*12/L | 0.805 | 220,404,730 |
| 3029080 | Hemoglobin [Entitic mass] in Reticulocytes | LOINC | TRUE | pg | 0.795 | 265,960 |
| 3043111 | Platelet [Entitic mean volume] in Blood by Automated count | LOINC | TRUE | fL | 0.786 | 20,916,600 |
| 3012030 | MCH [Entitic mass] by Automated count | LOINC | TRUE | pg | 0.783 | 223,843,360 |
| 42869588 | Hematocrit [Pure volume fraction] of Blood by Automated count | LOINC | TRUE |  | 0.783 | 1,850 |
| 3030267 | Hemoglobin [Mass/volume] in Urine by Automated test strip | LOINC | TRUE | mg/L | 0.775 | 604,640 |
| 3000963 | Hemoglobin [Mass/volume] in Blood | LOINC | TRUE | g/L | 0.769 | 404,041,080 |
| 646597 | MDA5 Ab [Presence] in Serum or Plasma | LOINC | FALSE |  | 0.768 | 0 |
| 3017005 | Myelin associated glycoprotein Ab [Presence] in Serum | LOINC | TRUE |  | 0.756 | 1,330 |
| 40765004 | MCH [Entitic mass] in Fetus by Automated count | LOINC | TRUE | pg | 0.748 | 0 |
| 40765007 | MCHC [Entitic Mass/volume] in Red Blood Cells from Fetus by Automated count | LOINC | TRUE | g/L | 0.746 | 0 |
| 40768028 | MER Ab [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.743 | 0 |
| 3025286 | Malignin Ab [Presence] in Serum | LOINC | TRUE |  | 0.737 | 0 |
| 648852 | MDA5 Ab [Measurement] in Serum | LOINC | FALSE |  | 0.736 | 0 |
| 3002717 | M1 Ab [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.730 | 0 |
| 3049325 | Muscle specific receptor tyrosine kinase Ab [Presence] in Serum | LOINC | TRUE |  | 0.728 | 71,380 |
| 42529582 | MDA5 Ab [Presence] in Serum by Line blot | LOINC | TRUE |  | 0.728 | 4,740 |
| 3037408 | Myelin associated glycoprotein Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.728 | 1,260 |
| 3050937 | sp100 Ab [Presence] in Serum | LOINC | TRUE |  | 0.725 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 644 | eo |  |  | 117 | 63 | 100% | name+values | 0 | [1.1, 1.4, 1.9, 2.3, 2.8, 3.4, 3.9, 5.3, 7.3] |  |  |  |  |  | Eosinophils [#/volume] in Blood |
| 645 | eos | % | % | 64284 | 17994 | 93% | name+unit+values | 0 | [0, 1, 2, 2, 3, 3, 4, 5, 7] | AF[0.83,5.25] AM[0.83,5.26] MF[0.79,5.02] MM[0.98,4.86] | N[8873];A[20038];L[54];H[958] |  |  |  | Eosinophils/Leukocytes in Blood |
| 646 | eos | e9/l | e9/l | 4351 | 591 | 6% | name+unit+values | 0 | [0, 0, 0.01, 0.07, 0.11, 0.16, 0.21, 0.28, 0.41] | AF[0.01,0.4] AM[0.01,0.4] | A[1558] |  |  |  | Eosinophils [#/volume] in Blood |
| 647 | eos |  |  | 217 | 179 | 0% | name | 100 |  | AF[0.04,5.96] AM[0.02,5.98] | N[6] |  |  |  | Eosinophils [#/volume] in Blood |
| 648 | hbov |  |  | 80 | 58 | 100% | name | 100 |  |  |  |  |  |  | Human bocavirus DNA [Presence] in Specimen by NAA with probe detection |
| 649 | mch | pg | pg | 32 | 28 | 31% | name+unit | 0 |  |  | N[32] |  |  |  | Hemoglobin [Entitic mass] in Red Blood Cells by Automated count |
| 650 | mch |  |  | 70 | 67 | 69% | name+values | 0 | [28.2, 29, 29.8, 30, 30.4, 31, 31.2, 32, 32] |  | N[22] |  |  |  | Hemoglobin [Entitic mass] in Red Blood Cells by Automated count |
| 651 | mchc | g/l | g/l | 101 | 86 | 41% | name+unit+values | 0 | [324, 330, 333, 336, 338, 340, 342, 345, 349] |  | N[32] |  |  |  | Hemoglobin [Mass/volume] in Red Blood Cells by Automated count |
| 652 | mchc |  |  | 143 | 95 | 59% | name+values | 1.4 | [317, 324, 328, 332, 334, 337, 339, 342, 347] |  | N[60];A[17] |  |  |  | Hemoglobin [Mass/volume] in Red Blood Cells by Automated count |
| 653 | mcv | fl | fl | 69 | 58 | 100% | name+unit | 0 |  |  |  |  |  |  | MCV [Entitic mean volume] in Red Blood Cells by Automated count |
| 654 | mda5 |  |  | 1433 | 1286 | 100% | name | 100 |  |  | N[26] |  |  |  | Melanoma differentiation-associated protein 5 Ab [Presence] in Serum |
| 655 | mon | e9/l | e9/l | 690 | 113 | 50% | name+unit+values | 0 | [0.2, 0.3, 0.3, 0.3, 0.4, 0.4, 0.4, 0.5, 0.5] |  |  |  |  |  | Monocytes [#/volume] in Blood |
| 656 | mono | % | % | 55481 | 16824 | 69% | name+unit+values | 0 | [5.9, 7, 8, 8, 9, 10, 11, 12, 14] | AF[1.29,11.09] AM[1.32,11.09] MF[1.09,10.98] MM[1.07,11.02] | N[610];A[13832];L[11];H[43] |  |  |  | Monocytes/Leukocytes in Blood |
| 657 | mono | e9/l | e9/l | 24494 | 9206 | 31% | name+unit+values | 0 | [0.38, 0.44, 0.5, 0.55, 0.6, 0.67, 0.73, 0.82, 1] | AF[0.21,0.87] AM[0.21,0.9] MF[0.2,0.79] MM[0.2,0.8] | A[5586] |  |  |  | Monocytes [#/volume] in Blood |
| 658 | mono |  |  | 189 | 122 | 0% | name | 100 |  |  |  |  |  |  | Monocytes [#/volume] in Blood |
| 659 | monos | % | % | 27793 | 14668 | 99% | name+unit+values | 0 | [6, 6.9, 7.4, 8, 8.5, 9, 9.8, 10.6, 12] | AF[2,10] AM[2,10] MF[2,10] MM[2,10.67] | N[6320];L[50];H[6558] |  |  |  | Monocytes/Leukocytes in Blood |
| 660 | monos |  |  | 335 | 198 | 1% | name+values | 33.43 | [10.2, 10.5, 11, 11, 11, 12, 12, 13, 15] | AF[2,10] AM[2,10] | A[113];L[18];H[124] |  |  |  | Monocytes/Leukocytes in Blood |
| 661 | myel | % | % | 5977 | 2105 | 100% | name+unit+values | 0 | [0, 0, 0, 0, 0, 0, 1, 1, 3] | AF[,0] AM[,0] MF[,0] | N[39];A[2101] |  |  |  | Myelocytes/Leukocytes in Blood |
| 662 | prom | % | % | 5960 | 2101 | 100% | name+unit+values | 0 | [0, 0, 0, 0, 0, 0, 0, 0, 0] | AF[,0] AM[,0] MF[,0] | N[51];A[293] |  |  |  | Promyelocytes/Leukocytes in Blood |

