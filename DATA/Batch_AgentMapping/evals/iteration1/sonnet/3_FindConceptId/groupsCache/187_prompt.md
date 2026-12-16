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
Here is group 187.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3006315 | Basophils [#/volume] in Blood | LOINC | TRUE | 10*9/L | 1.000 | 252,239,060 |
| 3026361 | Erythrocytes [#/volume] in Blood | LOINC | TRUE | 10*12/L | 1.000 | 362,010,460 |
| 3002582 | Erythrocytes [#/volume] in Urine | LOINC | TRUE | 10*6/L | 1.000 | 2,559,630 |
| 3027475 | Erythrocytes [#/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*9/L | 1.000 | 91,870 |
| 3035350 | Ketones [Presence] in Urine by Test strip | LOINC | TRUE |  | 1.000 | 23,396,520 |
| 3010813 | Leukocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 1.000 | 375,926,800 |
| 3019198 | Lymphocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 1.000 | 267,765,170 |
| 3018095 | Leukocytes [#/volume] in Urine | LOINC | TRUE | 10*6/L | 1.000 | 1,687,850 |
| 3016543 | Leukocytes [#/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*6/L | 1.000 | 149,180 |
| 3002030 | Lymphocytes/Leukocytes in Blood | LOINC | TRUE | % | 1.000 | 280,827,340 |
| 3001604 | Monocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 1.000 | 263,055,230 |
| 3019069 | Monocytes/Leukocytes in Blood | LOINC | TRUE | % | 1.000 | 276,690,310 |
| 3021601 | Nitrite [Presence] in Urine by Test strip | LOINC | TRUE |  | 1.000 | 124,044,480 |
| 3007461 | Platelets [#/volume] in Blood | LOINC | TRUE | 10*9/L | 1.000 | 67,064,170 |
| 1092301 | Erythrocytes [#/volume] in Urine sediment | LOINC | TRUE | 10*12/L | 0.960 | 0 |
| 3030758 | Nitrite [Presence] in Urine by Automated test strip | LOINC | TRUE |  | 0.952 | 3,676,940 |
| 40760844 | Ketones [Presence] in Urine by Automated test strip | LOINC | TRUE |  | 0.945 | 3,680,570 |
| 3016901 | Lambda lymphocytes [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.936 | 0 |
| 3011710 | Leukocytes other [#/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*9/L | 0.935 | 0 |
| 3002125 | Leukocytes [#/volume] in Cerebral spinal fluid by Automated count | LOINC | TRUE | 10*6/L | 0.934 | 17,720 |
| 3023694 | Leukocytes [#/volume] in Cerebral spinal fluid by Manual count | LOINC | TRUE | 10*6/L | 0.928 | 132,110 |
| 3012986 | Erythrocytes [#/volume] in Cerebral spinal fluid by Automated count | LOINC | TRUE | 10*9/L | 0.927 | 21,630 |
| 3006297 | Platelets [#/volume] in Plasma | LOINC | TRUE | 10*9/L | 0.925 | 55,200 |
| 3013429 | Basophils [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 0.921 | 140,363,950 |
| 3010409 | Erythrocytes [#/volume] in Cerebral spinal fluid by Manual count | LOINC | TRUE | 10*9/L | 0.920 | 14,509,840 |
| 3033575 | Monocytes [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 0.915 | 137,788,160 |
| 3052389 | Leukocytes [#/volume] corrected for nucleated erythrocytes in Cerebral spinal fluid | LOINC | TRUE | 10*9/L | 0.911 | 0 |
| 3029315 | Leukocytes [#/volume] in Urine by Automated count | LOINC | TRUE | 10*6/L | 0.911 | 2,363,030 |
| 3028893 | Ketones [Presence] in Urine | LOINC | TRUE |  | 0.910 | 11,820,360 |
| 3010910 | Erythrocytes [#/volume] in Body fluid | LOINC | TRUE | 10*9/L | 0.910 | 11,519,080 |
| 3042812 | Nitrite [Presence] in Urine | LOINC | TRUE |  | 0.910 | 8,603,460 |
| 3027651 | Basophils [#/volume] in Blood by Manual count | LOINC | TRUE | 10*9/L | 0.909 | 5,629,740 |
| 3005489 | Leukocytes [#/volume] in Urine by Manual count | LOINC | TRUE | 10*6/L | 0.908 | 1,484,820 |
| 3008511 | Leukocytes other [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.905 | 21,580 |
| 3033463 | Neutrophils [#/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*9/L | 0.905 | 59,040 |
| 3009531 | Nitrite [Mass/volume] in Urine by Test strip | LOINC | TRUE | g/L | 0.904 | 6,760,160 |
| 3039367 | Monocytes+Macrophages/Leukocytes in Blood | LOINC | TRUE | % | 0.904 | 0 |
| 3030548 | Basophils [#/volume] in Body fluid | LOINC | TRUE | 10*9/L | 0.903 | 1,330,220 |
| 3004327 | Lymphocytes [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 0.903 | 158,057,640 |
| 3004560 | Lymphocytes [#/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*9/L | 0.902 | 108,590 |
| 3015637 | Nucleated erythrocytes [#/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*6/L | 0.901 | 0 |
| 3034107 | Monocytes [#/volume] in Blood by Manual count | LOINC | TRUE | 10*9/L | 0.901 | 2,504,440 |
| 3002864 | Erythrocytes [#/volume] in Urine by Automated count | LOINC | TRUE | 10*6/L | 0.900 | 4,886,040 |
| 3001695 | Erythrocytes [#/volume] in Urine by Manual count | LOINC | TRUE | 10*6/L | 0.898 | 221,540 |
| 3032360 | Lymphocytes+Monocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.897 | 0 |
| 3003467 | Lymphocytes [#/volume] in Body fluid | LOINC | TRUE | 10*9/L | 0.892 | 2,008,570 |
| 3022174 | Leukocytes [#/volume] in Body fluid | LOINC | TRUE | 10*9/L | 0.890 | 11,507,800 |
| 3003215 | Lymphocytes [#/volume] in Blood by Manual count | LOINC | TRUE | 10*9/L | 0.890 | 1,990,990 |
| 3037442 | Leukocytes other [#/volume] in Cerebral spinal fluid by Manual count | LOINC | TRUE | 10*9/L | 0.890 | 1,020 |
| 3045424 | Erythrocytes [Presence] in Urine | LOINC | TRUE |  | 0.889 | 10,082,680 |
| 3014749 | Leukocytes [#/volume] in Urine by Test strip | LOINC | TRUE | 10*6/L | 0.889 | 4,275,810 |
| 3030862 | Granulocytes [#/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*9/L | 0.889 | 0 |
| 3038104 | Monocytes/Leukocytes in Body fluid | LOINC | TRUE | % | 0.888 | 2,797,130 |
| 1092217 | Leukocytes [#/area] in Urine sediment | LOINC | TRUE | /[HPF] | 0.888 | 0 |
| 3031141 | Monocytes [#/volume] in Body fluid | LOINC | TRUE | 10*9/L | 0.887 | 1,329,820 |
| 3000905 | Leukocytes [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 0.887 | 213,920,280 |
| 3024929 | Platelets [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 0.886 | 220,887,590 |
| 3052191 | Erythrocytes [#/volume] in Cord blood | LOINC | TRUE | 10*15/L | 0.886 | 0 |
| 3003282 | Leukocytes [#/volume] in Blood by Manual count | LOINC | TRUE | 10*9/L | 0.885 | 5,093,210 |
| 3045414 | Leukocytes [Presence] in Urine | LOINC | TRUE |  | 0.885 | 1,498,510 |
| 3000060 | B lymphocytes [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.885 | 412,020 |
| 1091665 | Lymphocytes [#/volume] in Specimen | LOINC | TRUE | 10*9/L | 0.885 | 0 |
| 3000348 | Leukocyte esterase [Presence] in Urine by Test strip | LOINC | TRUE |  | 0.884 | 121,712,060 |
| 3031781 | Immature monocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.884 | 0 |
| 3023539 | Ketones [Mass/volume] in Urine by Test strip | LOINC | TRUE | mg/L | 0.884 | 123,481,110 |
| 3009105 | Erythrocytes [#/volume] in Urine by Test strip | LOINC | TRUE | 10*6/L | 0.883 | 21,201,480 |
| 3031759 | Lymphoblasts/Leukocytes in Blood | LOINC | TRUE | % | 0.883 | 0 |
| 3008116 | Ketones [Moles/volume] in Urine by Test strip | LOINC | TRUE | mmol/L | 0.882 | 1,444,360 |
| 3002032 | Base excess in Venous blood by calculation | LOINC | TRUE | mmol/L | 0.882 | 1,178,870 |
| 3044435 | Leukocytes [#/volume] in Cerebral spinal fluid --3rd tube | LOINC | TRUE | 10*6/L | 0.882 | 0 |
| 44787042 | Monocytes [#/volume] in Cord blood | LOINC | TRUE | 10*9/L | 0.881 | 0 |
| 3032946 | Lymphoblasts [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.881 | 0 |
| 3003129 | Base excess in Capillary blood by calculation | LOINC | TRUE | mmol/L | 0.880 | 420,320 |
| 3031729 | Lymphocytes Immunoblastic [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.880 | 0 |
| 44787049 | Basophils [#/volume] in Cord blood | LOINC | TRUE | 10*9/L | 0.880 | 0 |
| 40761899 | Leukocytes [#/volume] in Urine by Automated test strip | LOINC | TRUE | 10*6/L | 0.880 | 94,940 |
| 3020416 | Erythrocytes [#/volume] in Blood by Automated count | LOINC | TRUE | 10*12/L | 0.879 | 220,404,730 |
| 3013084 | Monocytes Abnormal/Leukocytes in Blood | LOINC | TRUE | % | 0.879 | 0 |
| 40760857 | Erythrocytes [#/volume] in Urine by Automated test strip | LOINC | TRUE | 10*6/L | 0.876 | 211,150 |
| 3027017 | Erythrocytes [#/volume] in Blood by Manual count | LOINC | TRUE | 10*12/L | 0.875 | 83,150 |
| 1092245 | Leukocytes [Presence] in Urine sediment | LOINC | TRUE |  | 0.875 | 0 |
| 3010834 | Platelets [#/volume] in Blood by Manual count | LOINC | TRUE | 10*9/L | 0.874 | 296,530 |
| 1092234 | Monocytes [#/volume] in Blood by Flow cytometry (FC) | LOINC | TRUE | 10*9/L | 0.874 | 0 |
| 3001657 | Leukocytes [#/volume] corrected for nucleated erythrocytes in Blood | LOINC | TRUE | 10*9/L | 0.873 | 1,860,570 |
| 1091059 | Erythrocytes [Presence] in Urine sediment | LOINC | TRUE |  | 0.870 | 0 |
| 3027215 | Base excess standard in Venous blood by calculation | LOINC | TRUE | mmol/L | 0.869 | 24,690 |
| 40766103 | Ketones [Presence] in Urine by Test strip --1 hour post dose glucose | LOINC | TRUE |  | 0.868 | 0 |
| 37208989 | Nitrite presence in urine | SNOMED | TRUE |  | 0.866 | 0 |
| 3003396 | Base excess in Arterial blood by calculation | LOINC | TRUE | mmol/L | 0.866 | 25,185,360 |
| 43055554 | Base excess.100% oxygenated [Moles/volume] standard in Capillary blood by calculation | LOINC | TRUE | mmol/L | 0.866 | 0 |
| 43055555 | Base excess.100% oxygenated [Moles/volume] standard in Arterial blood by calculation | LOINC | TRUE | mmol/L | 0.865 | 0 |
| 3026260 | Monocytes Abnormal [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.865 | 7,850 |
| 43055557 | Base excess.100% oxygenated [Moles/volume] standard in Venous blood by calculation | LOINC | TRUE | mmol/L | 0.864 | 0 |
| 3001490 | Nucleated erythrocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.864 | 33,315,770 |
| 3031586 | Platelets [#/volume] in Blood by Estimate | LOINC | TRUE | 10*9/L | 0.863 | 9,187,420 |
| 3032393 | Leukocytes [#/volume] in Blood by Estimate | LOINC | TRUE | 10*9/L | 0.862 | 5,921,990 |
| 3032890 | Immature basophils [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.860 | 0 |
| 3040340 | Leukocytes [Presence] in Urine by Visual | LOINC | TRUE |  | 0.859 | 3,590 |
| 3026613 | Base excess standard in Capillary blood by calculation | LOINC | TRUE | mmol/L | 0.859 | 34,070 |
| 3047130 | Erythrocytes [#/volume] in Cerebral spinal fluid by Manual count --3rd tube | LOINC | TRUE | 10*6/L | 0.859 | 0 |
| 3031805 | Promonocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.858 | 66,730 |
| 1092445 | Erythrocytes [#/area] in Urine sediment | LOINC | TRUE | /[HPF] | 0.857 | 0 |
| 3010144 | Erythrocytes [#/volume] in Synovial fluid | LOINC | TRUE | 10*9/L | 0.857 | 24,580 |
| 3047146 | Leukocytes [#/volume] in Blood from Blood product unit | LOINC | TRUE | 10*9/L | 0.857 | 2,900 |
| 3034226 | Lambda lymphocytes/Lymphocytes in Blood | LOINC | TRUE | % | 0.857 | 11,540 |
| 3041096 | Erythrocytes [Presence] in Urine by Automated | LOINC | TRUE |  | 0.857 | 3,715,640 |
| 1091922 | Leukocytes [#/volume] in Urethra by Wet preparation | LOINC | TRUE | 10*6/L | 0.857 | 0 |
| 3043031 | Erythrocytes [#/volume] in Cerebral spinal fluid by Manual count --4th tube | LOINC | TRUE | 10*6/L | 0.855 | 0 |
| 3015233 | Abnormal lymphocytes/Leukocytes in Blood | LOINC | TRUE | % | 0.855 | 5,924,150 |
| 46235775 | Erythrocytes [#/volume] in Cerebral spinal fluid by Manual count --1st tube | LOINC | TRUE | 10*6/L | 0.853 | 0 |
| 40766104 | Ketones [Presence] in Urine by Test strip --3 hours post dose glucose | LOINC | TRUE |  | 0.853 | 0 |
| 3004559 | Base deficit in Venous blood | LOINC | TRUE | mmol/L | 0.853 | 232,970 |
| 3007357 | Lymphoma cells/Leukocytes in Blood | LOINC | TRUE | % | 0.852 | 0 |
| 3042804 | Leukocyte esterase+Nitrite [Presence] in Urine by Test strip | LOINC | TRUE |  | 0.852 | 167,470 |
| 3021421 | Base excess standard in Arterial blood by calculation | LOINC | TRUE | mmol/L | 0.851 | 142,410 |
| 40765174 | Nucleated erythrocytes [#/volume] in Cerebral spinal fluid by Automated count | LOINC | TRUE | 10*6/L | 0.850 | 0 |
| 3035768 | Promonocytes/Leukocytes in Blood | LOINC | TRUE | % | 0.850 | 191,190 |
| 3022547 | Leukocytes [Presence] in Urine sediment by Light microscopy | LOINC | TRUE |  | 0.849 | 407,940 |
| 40766105 | Ketones [Presence] in Urine by Test strip --4 hours post dose glucose | LOINC | TRUE |  | 0.849 | 6,950 |
| 3046467 | Erythrocytes [#/volume] in Cerebral spinal fluid by Manual count --2nd tube | LOINC | TRUE | 10*6/L | 0.849 | 0 |
| 3005176 | Neutrophils [#/volume] in Urine | LOINC | TRUE | 10*6/L | 0.849 | 0 |
| 3028079 | Lymphocytes/Leukocytes in Body fluid | LOINC | TRUE | % | 0.849 | 1,809,660 |
| 3040517 | Leukocytes [Presence] in Urine by Automated | LOINC | TRUE |  | 0.849 | 379,610 |
| 1616406 | Base excess standard in Central venous blood by calculation | LOINC | TRUE | mmol/L | 0.848 | 0 |
| 3013115 | Eosinophils [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.848 | 255,264,390 |
| 3043088 | Ketones [Presence] in 24 hour Urine | LOINC | TRUE |  | 0.847 | 16,700 |
| 3011397 | Hemoglobin [Presence] in Urine by Test strip | LOINC | TRUE |  | 0.847 | 39,235,080 |
| 3040005 | Erythroid cells [#/volume] in Blood or Marrow | LOINC | TRUE | 10*9/L | 0.847 | 0 |
| 3041717 | Basophils [#/volume] in Body fluid by Manual count | LOINC | TRUE | 10*9/L | 0.846 | 211,920 |
| 3030902 | Basophils [#/volume] in Pleural fluid | LOINC | TRUE | 10*9/L | 0.846 | 0 |
| 40768825 | Basophils [#/volume] in Blood from Fetus by Manual count | LOINC | TRUE | 10*9/L | 0.845 | 0 |
| 1092449 | Base excess in Venous cord blood | LOINC | TRUE | mmol/L | 0.844 | 0 |
| 3009261 | Glucose [Presence] in Urine by Test strip | LOINC | TRUE |  | 0.843 | 19,218,720 |
| 40771454 | Erythrocytes [#/volume] by Light microscopy in Urine sediment collected for unspecified duration | LOINC | TRUE | 10*6/L | 0.842 | 0 |
| 40763086 | Leukocyte esterase [Presence] in Urine by Automated test strip | LOINC | TRUE |  | 0.842 | 754,820 |
| 3006462 | Nitrate [Presence] in Urine | LOINC | TRUE |  | 0.842 | 102,610 |
| 3017057 | Lymphocytes+Monocytes/Leukocytes in Blood | LOINC | TRUE | % | 0.840 | 3,530 |
| 3016682 | Platelets [#/volume] in Plasma by Automated count | LOINC | TRUE | 10*9/L | 0.840 | 368,958,620 |
| 1616298 | Platelets [#/volume] in Blood by Automated count.optical | LOINC | TRUE | 10*9/L | 0.840 | 0 |
| 3011948 | Monocytes/Leukocytes in Blood by Automated count | LOINC | TRUE | % | 0.839 | 162,710,420 |
| 3022407 | Monocytes/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.838 | 9,813,340 |
| 3031793 | Immature monocytes/Leukocytes in Blood | LOINC | TRUE | % | 0.838 | 0 |
| 3046030 | Erythrocytes [Presence] in Urine sediment by Light microscopy | LOINC | TRUE |  | 0.835 | 827,210 |
| 3027359 | Monocytes/Leukocytes in Urine | LOINC | TRUE | % | 0.831 | 0 |
| 3019199 | Base deficit in Capillary blood | LOINC | TRUE | mmol/L | 0.830 | 216,190 |
| 646144 | Platelets [Measurement] in Blood | LOINC | FALSE |  | 0.826 | 0 |
| 3039827 | Platelets [#/volume] in Body fluid by Automated count | LOINC | TRUE | 10*9/L | 0.826 | 11,552,610 |
| 1616922 | Base excess in Central venous blood by calculation | LOINC | TRUE | mmol/L | 0.825 | 0 |
| 3023548 | Base deficit in Arterial blood | LOINC | TRUE | mmol/L | 0.825 | 3,191,980 |
| 3964927 | Monocytes/Leukocytes in Blood by Flow cytometry (FC) | LOINC | TRUE | % | 0.823 | 0 |
| 3051319 | Platelets [#/volume] in Cord blood | LOINC | TRUE | 10*9/L | 0.823 | 0 |
| 3037511 | Lymphocytes/Leukocytes in Blood by Automated count | LOINC | TRUE | % | 0.821 | 184,384,600 |
| 3031745 | Lymphocytes Plasmacytoid/Leukocytes in Blood | LOINC | TRUE | % | 0.820 | 20,370 |
| 4198266 | Nitrite detected in urine | SNOMED | TRUE |  | 0.819 | 0 |
| 3013498 | Variant lymphocytes/Leukocytes in Blood | LOINC | TRUE | % | 0.818 | 7,261,480 |
| 3023001 | Base excess in Mixed venous blood by calculation | LOINC | TRUE | mmol/L | 0.814 | 275,340 |
| 3007435 | Base excess in Venous cord blood by calculation | LOINC | TRUE | mmol/L | 0.811 | 114,250 |
| 3030537 | Base excess in Capillary blood from Fetus by calculation | LOINC | TRUE | mmol/L | 0.806 | 0 |
| 3012501 | Base excess in Blood by calculation | LOINC | TRUE | mmol/L | 0.806 | 2,510,070 |
| 40760861 | Hemoglobin [Presence] in Urine by Automated test strip | LOINC | TRUE |  | 0.797 | 754,820 |
| 4030916 | Base excess | SNOMED | TRUE |  | 0.796 | 0 |
| 3004959 | Base excess in Arterial cord blood by calculation | LOINC | TRUE | mmol/L | 0.794 | 378,200 |
| 4065777 | Urine nitrite | SNOMED | TRUE |  | 0.789 | 15,320 |
| 3037242 | Nitrite [Mass/volume] in Urine | LOINC | TRUE | g/L | 0.786 | 2,313,390 |
| 1077392 | Presence of erythrocytes in urine | SNOMED | TRUE |  | 0.785 | 0 |
| 40761558 | Sulfites [Presence] in Urine by Test strip | LOINC | TRUE |  | 0.784 | 0 |
| 3043714 | Erythrocytes [Presence] in Stool | LOINC | TRUE |  | 0.770 | 15,200 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5300 | ab-emäsylimäärä | mmol/l | mmol/l | 19174 | 6270 | 100% | name+unit+values | 0 | [-5.9, -3.3, -1.9, -0.8, 0.3, 1.3, 2.4, 4, 6.6] | AF[-2.44,2.44] AM[-2.45,2.45] | N[3429];A[7360];L[1462];H[1701] |  | Arterial blood |  | Base excess [Moles/volume] in Arterial blood |
| 5301 | asetoniaineet(kval) | estimate | estimate | 1990 | 1215 | 88% | name+unit+values | 0 | [0, 0, 0, 0, 0, 0, 0, 0, 0] |  | N[594] |  |  |  | Ketones [Presence] in Urine by Test strip |
| 5302 | basofiilienabs.määrä | e9/l | e9/l | 178 | 80 | 100% | name+unit+values | 0 | [0.02, 0.02, 0.03, 0.03, 0.04, 0.04, 0.05, 0.05, 0.06] |  | N[178] |  |  |  | Basophils [#/volume] in Blood |
| 5303 | cb-emäsylimäärä | mmol/l | mmol/l | 15666 | 6549 | 95% | name+unit+values | 0 | [-5, -2.4, -1, 0, 0.8, 1.6, 2.7, 4.2, 6.8] | AF[-2.5,2.5] AM[-2.5,2.5] MF[-2.5,2.5] | N[7482];A[7760];H[152] |  | Capillary blood |  | Base excess [Moles/volume] in Capillary blood |
| 5304 | cb-emäsylimäärä |  |  | 749 | 436 | 5% | name+values | 12.82 | [-7.3, -5.4, -3.8, -3, -2.3, -1.7, -1.2, -0.7, -0.2] | AF[-2.5,2.5] AM[-2.5,2.5] | N[91];A[325] |  | Capillary blood |  | Base excess [Moles/volume] in Capillary blood |
| 5305 | emäsylimäärä,valtimoveri | mmol/l | mmol/l | 1740 | 766 | 74% | name+unit+values | 0 | [-1.9, 0, 0.9, 1.7, 2.4, 3.4, 4.4, 6, 8.2] | AF[0.71,3] AM[1.14,3] | N[232];A[854];L[38];H[308] |  |  |  | Base excess [Moles/volume] in Arterial blood |
| 5306 | erytrosyytit(b-eryt) | e12/l | e12/l | 61 | 53 | 100% | name+unit | 0 |  | AF[3.9,5.2] AM[4.25,5.7] |  |  |  |  | Erythrocytes [#/volume] in Blood |
| 5307 | erytrosyytit(kval) | estimate | estimate | 2448 | 1638 | 84% | name+unit+values | 0 | [0, 0, 0, 0, 0, 0, 0, 0, 0] |  | N[1364] |  |  |  | Erythrocytes [Presence] in Urine by Test strip |
| 5308 | erytrosyytit(kval) |  |  | 482 | 331 | 16% | name+values | 11.62 | [1, 1, 1, 1, 2, 2, 3, 3, 3] |  | N[149] |  |  |  | Erythrocytes [Presence] in Urine by Test strip |
| 5309 | erytrosyytit,virtsa | e6/l | e6/l | 9501 | 3275 | 97% | name+unit+values | 0 | [1.4, 2.2, 3.1, 4.3, 5.9, 8.3, 12.4, 23.2, 74.4] | AF[0,18] AM[0,18] MF[0,18] | N[27];A[2202] |  |  |  | Erythrocytes [#/volume] in Urine |
| 5310 | erytrosyytit,virtsa |  |  | 322 | 255 | 3% | name | 100 |  | AF[0,18] AM[0,18] |  |  |  |  | Erythrocytes [#/volume] in Urine |
| 5311 | leukosyytit(b-leuk) | e9/l | e9/l | 63 | 55 | 100% | name+unit | 0 |  | AF[3.4,8.2] AM[3.4,8.2] | N[40];A[23] |  |  |  | Leukocytes [#/volume] in Blood |
| 5312 | leukosyytit(kval) | estimate | estimate | 2276 | 1605 | 71% | name+unit+values | 0 | [0, 0, 0, 0, 0, 0, 0, 0, 0] |  | N[1325] |  |  |  | Leukocytes [Presence] in Urine by Test strip |
| 5313 | leukosyytit(kval) |  |  | 910 | 534 | 29% | name+values | 28.02 | [1, 1, 2, 2, 2, 3, 3, 3, 3] |  | N[263] |  |  |  | Leukocytes [Presence] in Urine by Test strip |
| 5314 | leukosyytit(leuk) | e9/l | e9/l | 31 | 29 | 100% | name+unit | 0 |  | AF[3.4,8.2] AM[3.4,8.2] | N[20];A[11] |  |  |  | Leukocytes [#/volume] in Blood |
| 5315 | leukosyytit,virtsa | e6/l | e6/l | 8314 | 2994 | 98% | name+unit+values | 0 | [0.6, 1.2, 1.9, 3.1, 5.5, 11.5, 28.4, 96.8, 589.4] | AF[0,10] AM[0,10] MF[0,10] MM[0,10] | N[13];A[3432] |  |  |  | Leukocytes [#/volume] in Urine |
| 5316 | leukosyytit,virtsa |  |  | 155 | 131 | 2% | name | 100 |  | AF[0,10] |  |  |  |  | Leukocytes [#/volume] in Urine |
| 5317 | li-erytrosyytit,likvor | e6/l | e6/l | 132 | 118 | 91% | name+unit+values | 0 | [0, 0, 1, 1, 3, 8, 14, 60, 302] |  | A[38];H[40] |  | Cerebrospinal fluid |  | Erythrocytes [#/volume] in Cerebral spinal fluid |
| 5318 | li-erytrosyytit,likvor |  |  | 13 | 12 | 9% | name | 100 |  |  |  |  | Cerebrospinal fluid |  | Erythrocytes [#/volume] in Cerebral spinal fluid |
| 5319 | li-leukosyytit,likvor | e6/l | e6/l | 57 | 47 | 40% | name+unit | 0 |  |  | A[19];H[15] |  | Cerebrospinal fluid |  | Leukocytes [#/volume] in Cerebral spinal fluid |
| 5320 | li-leukosyytit,likvor |  |  | 84 | 78 | 60% | name | 100 |  |  |  |  | Cerebrospinal fluid |  | Leukocytes [#/volume] in Cerebral spinal fluid |
| 5321 | lymfosyytit(b-ly) | e9/l | e9/l | 61 | 53 | 100% | name+unit | 0 |  | AF[1.3,3.6] AM[1.3,3.6] | N[54];A[7] |  |  |  | Lymphocytes [#/volume] in Blood |
| 5322 | lymfosyytit-osuus | % | % | 3051 | 2581 | 99% | name+unit+values | 0 | [21, 25, 28, 30, 32, 35, 37, 40, 45] | AF[20,45.01] AM[19.99,45.03] | N[2531];A[203];L[180] |  |  |  | Lymphocytes/Leukocytes in Blood |
| 5323 | lymfosyytit-osuus |  |  | 20 | 18 | 1% | name | 100 |  |  |  |  |  |  | Lymphocytes/Leukocytes in Blood |
| 5324 | lymfosyyttienabsol.määrä | e9/l | e9/l | 178 | 80 | 100% | name+unit+values | 0 | [0.86, 1.1, 1.33, 1.48, 1.73, 1.93, 2.11, 2.38, 2.93] |  | N[178] |  |  |  | Lymphocytes [#/volume] in Blood |
| 5325 | monosyytit(b-monos) | e9/l | e9/l | 61 | 53 | 100% | name+unit | 0 |  | AF[0.2,0.8] AM[0.2,0.8] | N[52];A[9] |  |  |  | Monocytes [#/volume] in Blood |
| 5326 | monosyytit-osuus | % | % | 2965 | 2517 | 99% | name+unit+values | 0 | [6, 7, 7, 8, 8, 9, 9.7, 10, 12] | AF[1.5,11.49] AM[1.43,11.42] | N[2676];H[167] |  |  |  | Monocytes/Leukocytes in Blood |
| 5327 | monosyytit-osuus |  |  | 16 | 14 | 1% | name | 100 |  |  |  |  |  |  | Monocytes/Leukocytes in Blood |
| 5328 | monosyytit/tvk | e9/l | e9/l | 221 | 139 | 92% | name+unit+values | 0 | [0.2, 0.3, 0.3, 0.3, 0.4, 0.4, 0.4, 0.5, 0.6] | AF[0.2,0.8] AM[0.2,0.8] |  |  |  |  | Monocytes [#/volume] in Blood |
| 5329 | monosyytit/tvk |  |  | 20 | 18 | 8% | name | 0 |  |  |  |  |  |  | Monocytes [#/volume] in Blood |
| 5330 | monosyyttienabs.määrä | e9/l | e9/l | 178 | 80 | 100% | name+unit+values | 0 | [0.42, 0.48, 0.53, 0.59, 0.64, 0.69, 0.78, 0.89, 1.02] |  | N[178] |  |  |  | Monocytes [#/volume] in Blood |
| 5331 | nitriitti(kval) | estimate | estimate | 2489 | 1697 | 78% | name+unit+values | 0 | [0, 0, 0, 0, 0, 0, 0, 0, 0] |  | N[1325] |  |  |  | Nitrite [Presence] in Urine by Test strip |
| 5332 | nitriitti(kval) |  |  | 692 | 444 | 22% | name | 96.1 |  |  | N[262] |  |  |  | Nitrite [Presence] in Urine by Test strip |
| 5333 | trombosyytit/pvk | e9/l | e9/l | 7289 | 3096 | 100% | name+unit+values | 0 | [195, 218, 235, 249, 264, 279, 295, 317, 350] | AF[150,360] AM[150,360] | N[6570];A[719] |  |  |  | Platelets [#/volume] in Blood |
| 5334 | trombosyytit/pvk |  |  | 32 | 23 | 0% | name | 100 |  | AF[150,360] AM[150,360] |  |  |  |  | Platelets [#/volume] in Blood |
| 5335 | u-asetoniaineet(kval) | estimate | estimate | 27972 | 13250 | 28% | name+unit+values | 0 | [0, 0, 0, 0, 0, 0, 0, 0, 0] |  | N[132] |  | Urine |  | Ketones [Presence] in Urine by Test strip |
| 5336 | u-asetoniaineet(kval) |  |  | 70937 | 31449 | 72% | name+values | 98.94 | [1, 1, 1, 1, 1, 1, 2, 2, 2] |  | N[11519];A[1318] |  | Urine |  | Ketones [Presence] in Urine by Test strip |
| 5337 | u-erytrosyytit(kval) | estimate | estimate | 13311 | 7239 | 21% | name+unit+values | 0 | [0, 0, 0, 0, 0, 0, 0, 0, 0] |  | N[125] |  | Urine |  | Erythrocytes [Presence] in Urine by Test strip |
| 5338 | u-erytrosyytit(kval) |  |  | 48718 | 19336 | 79% | name+values | 89.86 | [1, 1, 1, 1, 1, 2, 2, 3, 3] |  | N[9275];A[947] |  | Urine |  | Erythrocytes [Presence] in Urine by Test strip |
| 5339 | u-leukosyytit(kval) | estimate | estimate | 19150 | 10761 | 21% | name+unit+values | 0 | [0, 0, 0, 0, 0, 0, 0, 0, 0] |  | N[272] |  | Urine |  | Leukocytes [Presence] in Urine by Test strip |
| 5340 | u-leukosyytit(kval) |  |  | 71168 | 30628 | 79% | name+values | 85.59 | [1, 1, 2, 2, 2, 3, 3, 3, 3] |  | N[10805];A[6906] |  | Urine |  | Leukocytes [Presence] in Urine by Test strip |
| 5341 | u-nitriitti(kval) | estimate | estimate | 24624 | 12556 | 27% | name+unit+values | 0 | [0, 0, 0, 0, 0, 0, 0, 0, 0] |  | N[229] |  | Urine |  | Nitrite [Presence] in Urine by Test strip |
| 5342 | u-nitriitti(kval) |  |  | 66827 | 28646 | 73% | name+values | 99.72 | [0, 0, 1, 1, 1, 1, 1, 1, 1] |  | N[11305];A[2783] |  | Urine |  | Nitrite [Presence] in Urine by Test strip |
| 5343 | vb-emäsylimäärä | mmol/l | mmol/l | 23825 | 8817 | 99% | name+unit+values | 0 | [-4.8, -2.3, -0.8, 0.3, 1.2, 2.1, 3, 4.1, 6] | AF[-2.5,2.5] AM[-2.5,2.5] MF[-2.5,2.5] MM[-2.5,2.5] | N[5911];A[8611];L[1169];H[2404] |  | Venous blood |  | Base excess [Moles/volume] in Venous blood |

