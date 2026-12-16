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
Here is group 125.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3006315 | Basophils [#/volume] in Blood | LOINC | TRUE | 10*9/L | 1.000 | 252,239,060 |
| 3022096 | Basophils/Leukocytes in Blood | LOINC | TRUE | % | 1.000 | 262,177,290 |
| 3009797 | Basophils/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 1.000 | 16,728,500 |
| 3032352 | Blasts [#/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*9/L | 1.000 | 4,740 |
| 3025159 | Blasts/Leukocytes in Blood | LOINC | TRUE | % | 1.000 | 7,261,480 |
| 3023643 | Blasts/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 1.000 | 903,970 |
| 3013707 | Erythrocyte sedimentation rate [Velocity] in Red Blood Cells by Westergren method | LOINC | TRUE | mm/h | 1.000 | 9,827,300 |
| 3013688 | Erythrocyte sedimentation rate [Velocity] in Red Blood Cells by 2H Westergren method | LOINC | TRUE |  | 0.947 | 21,710 |
| 3013869 | Basophils/Leukocytes in Blood by Automated count | LOINC | TRUE | % | 0.941 | 164,852,120 |
| 3024574 | Basophils/Leukocytes in Specimen by Manual count | LOINC | TRUE | % | 0.938 | 1,900 |
| 3000570 | Elastase.pancreatic [Mass/mass] in Stool | LOINC | TRUE | /10*6 | 0.937 | 119,170 |
| 3008839 | Basophils/Leukocytes in Body fluid by Manual count | LOINC | TRUE | % | 0.931 | 17,330 |
| 3009992 | Blasts/cells in Bone marrow | LOINC | TRUE | % | 0.924 | 79,400 |
| 3007708 | Blasts/Leukocytes in Body fluid by Manual count | LOINC | TRUE | % | 0.923 | 25,430 |
| 3013429 | Basophils [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 0.921 | 140,363,950 |
| 43055362 | Blasts/Leukocytes [Pure number fraction] in Blood by Manual count | LOINC | TRUE |  | 0.913 | 0 |
| 43055368 | Basophils/Leukocytes [Pure number fraction] in Blood by Manual count | LOINC | TRUE |  | 0.910 | 0 |
| 3027651 | Basophils [#/volume] in Blood by Manual count | LOINC | TRUE | 10*9/L | 0.909 | 5,629,740 |
| 3030988 | Plasmodium sp Ag [Presence] in Blood | LOINC | TRUE |  | 0.905 | 0 |
| 3010332 | Basophils/Leukocytes in Sputum by Manual count | LOINC | TRUE | % | 0.904 | 0 |
| 3030548 | Basophils [#/volume] in Body fluid | LOINC | TRUE | 10*9/L | 0.903 | 1,330,220 |
| 3005940 | Basophils/Leukocytes in Bronchial specimen by Manual count | LOINC | TRUE | % | 0.896 | 2,500 |
| 3028895 | Lymphoblasts/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.895 | 1,750 |
| 3040005 | Erythroid cells [#/volume] in Blood or Marrow | LOINC | TRUE | 10*9/L | 0.891 | 0 |
| 3009923 | Basophils/cells in Bone marrow by Manual count | LOINC | TRUE | % | 0.891 | 8,390 |
| 40760945 | Basophils/Leukocytes in Synovial fluid by Manual count | LOINC | TRUE | % | 0.890 | 18,850 |
| 3021302 | Basophils/Leukocytes in Body fluid | LOINC | TRUE | % | 0.889 | 1,744,760 |
| 3022521 | Erythrocyte sedimentation rate [Velocity] in Red Blood Cells by Wintrobe method | LOINC | TRUE | mm/h | 0.886 | 131,710 |
| 3026596 | Blasts/Leukocytes in Body fluid | LOINC | TRUE | % | 0.884 | 1,060 |
| 3038458 | Plasmodium sp [Presence] in Blood by Light microscopy | LOINC | TRUE |  | 0.880 | 0 |
| 44787049 | Basophils [#/volume] in Cord blood | LOINC | TRUE | 10*9/L | 0.880 | 0 |
| 3026361 | Erythrocytes [#/volume] in Blood | LOINC | TRUE | 10*12/L | 0.875 | 362,010,460 |
| 3016834 | Myeloblasts/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.871 | 64,240 |
| 3022055 | Basophils/Leukocytes in Specimen | LOINC | TRUE | % | 0.864 | 9,500 |
| 3032890 | Immature basophils [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.860 | 0 |
| 3001490 | Nucleated erythrocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.858 | 33,315,770 |
| 43055337 | Blasts/Leukocytes [Pure number fraction] in Body fluid by Manual count | LOINC | TRUE |  | 0.857 | 0 |
| 3021589 | Normoblasts [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.854 | 186,550 |
| 36659999 | Blasts/Leukocytes in Stem cell product by Manual count | LOINC | TRUE | % | 0.852 | 0 |
| 3013115 | Eosinophils [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.848 | 255,264,390 |
| 3008833 | Blasts/Leukocytes in Cerebral spinal fluid by Manual count | LOINC | TRUE | % | 0.847 | 53,160 |
| 3041717 | Basophils [#/volume] in Body fluid by Manual count | LOINC | TRUE | 10*9/L | 0.846 | 211,920 |
| 3030902 | Basophils [#/volume] in Pleural fluid | LOINC | TRUE | 10*9/L | 0.846 | 0 |
| 40768825 | Basophils [#/volume] in Blood from Fetus by Manual count | LOINC | TRUE | 10*9/L | 0.845 | 0 |
| 3031492 | Blasts [#/volume] in Body fluid | LOINC | TRUE | 10*9/L | 0.845 | 7,890 |
| 3021056 | Basophils/Leukocytes in Sputum | LOINC | TRUE | % | 0.842 | 0 |
| 3031759 | Lymphoblasts/Leukocytes in Blood | LOINC | TRUE | % | 0.840 | 0 |
| 3037520 | Pronormoblasts [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.831 | 0 |
| 4272950 | Sedimentation rate, Westergren | SNOMED | TRUE |  | 0.830 | 0 |
| 3052191 | Erythrocytes [#/volume] in Cord blood | LOINC | TRUE | 10*15/L | 0.825 | 0 |
| 3039364 | Plasmodium sp lactate dehydrogenase [Presence] in Blood | LOINC | TRUE |  | 0.825 | 0 |
| 40759591 | Blasts [#] in Cerebral spinal fluid by Manual count | LOINC | TRUE | 1 | 0.824 | 0 |
| 3032724 | Siderocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.823 | 0 |
| 42528622 | Erythrocyte sedimentation rate [Velocity] in Red Blood Cells by Photometric method | LOINC | TRUE | mm/h | 0.822 | 74,820 |
| 3005105 | Blasts [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.819 | 2,797,070 |
| 44787103 | Blasts/Leukocytes in Blood from Fetus | LOINC | TRUE | % | 0.817 | 0 |
| 3014695 | Myeloblasts/Leukocytes in Blood | LOINC | TRUE | % | 0.816 | 0 |
| 44787105 | Basophils/Leukocytes in Blood from Fetus | LOINC | TRUE | % | 0.815 | 0 |
| 3010557 | Basophils+Eosinophils+Monocytes/Leukocytes in Blood | LOINC | TRUE | % | 0.815 | 150,000 |
| 3032088 | Blasts [#/volume] in Synovial fluid | LOINC | TRUE | 10*9/L | 0.811 | 0 |
| 3006867 | Basophils/Leukocytes in Nose | LOINC | TRUE | % | 0.811 | 5,310 |
| 3035933 | Granulocytes/Leukocytes in Blood | LOINC | TRUE | % | 0.810 | 1,185,480 |
| 3047319 | Plasmodium sp Ag [Presence] in Blood by Immunoassay | LOINC | TRUE |  | 0.809 | 0 |
| 3040249 | Reticulocytes.mature [#/volume] in Blood | LOINC | TRUE | 10*3/L | 0.808 | 0 |
| 3023520 | Reticulocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.808 | 2,797,090 |
| 3010910 | Erythrocytes [#/volume] in Body fluid | LOINC | TRUE | 10*9/L | 0.806 | 11,519,080 |
| 3034965 | Elastase.pancreatic [Presence] in Stool | LOINC | TRUE |  | 0.804 | 202,760 |
| 36769818 | Bone Marrow Blasts | Cancer Modifier | TRUE |  | 0.804 | 0 |
| 44787098 | Blasts/Leukocytes in Cord blood | LOINC | TRUE | % | 0.798 | 0 |
| 3031471 | Blasts [#/volume] in Peritoneal fluid | LOINC | TRUE | 10*9/L | 0.797 | 0 |
| 3025698 | Blasts/Leukocytes in Cerebral spinal fluid | LOINC | TRUE | % | 0.795 | 1,010 |
| 3029657 | CD1 blasts/Blasts in Bone marrow | LOINC | TRUE | % | 0.794 | 0 |
| 3030476 | CD34+CD117+ blasts/Blasts in Bone marrow | LOINC | TRUE | % | 0.794 | 0 |
| 3028907 | Blasts/Leukocytes in Synovial fluid | LOINC | TRUE | % | 0.794 | 0 |
| 3028880 | Blasts/Leukocytes in Pleural fluid | LOINC | TRUE | % | 0.793 | 0 |
| 4212065 | Erythrocyte sedimentation rate measurement | SNOMED | TRUE |  | 0.792 | 9,435,020 |
| 3001667 | Chymotrypsin [Mass/mass] in Stool | LOINC | TRUE | /10*9 | 0.791 | 0 |
| 3030279 | CD34 blasts/Blasts in Bone marrow | LOINC | TRUE | % | 0.791 | 0 |
| 3000374 | Elastase.pancreatic [Mass/volume] in Serum | LOINC | TRUE | ug/L | 0.791 | 7,030 |
| 3029297 | CD15 blasts/Blasts in Bone marrow | LOINC | TRUE | % | 0.790 | 0 |
| 3039153 | Plasmodium sp Ag [Identifier] in Blood | LOINC | TRUE |  | 0.789 | 1,200 |
| 3029974 | CD117 blasts/Blasts in Bone marrow | LOINC | TRUE | % | 0.789 | 0 |
| 37162425 | Elastase mass content in faeces | SNOMED | TRUE |  | 0.786 | 0 |
| 3031481 | Blasts [#/volume] in Pleural fluid | LOINC | TRUE | 10*9/L | 0.782 | 0 |
| 44787038 | Blasts [#/volume] in Cord blood | LOINC | TRUE | 10*9/L | 0.775 | 0 |
| 3050655 | Plasmodium sp DNA [Presence] in Blood by NAA with probe detection | LOINC | TRUE |  | 0.773 | 0 |
| 46235395 | Plasmodium falciparum Ag [Presence] in Blood by Rapid immunoassay | LOINC | TRUE |  | 0.770 | 0 |
| 3019631 | Plasmodium sp identified in Blood by Thick film | LOINC | TRUE |  | 0.768 | 3,400 |
| 3003101 | Alpha 1 antitrypsin [Mass/mass] in Stool | LOINC | TRUE | /10*3 | 0.764 | 1,950 |
| 40760087 | Plasmodium sp Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.763 | 0 |
| 3003815 | Chymotrypsin [Enzymatic activity/mass] in Stool | LOINC | TRUE | 10*3.U/kg | 0.763 | 0 |
| 3032298 | Plasmodium stage [Identifier] in Blood by Light microscopy | LOINC | TRUE |  | 0.763 | 0 |
| 3048689 | Calprotectin [Mass/mass] in Stool | LOINC | TRUE | /10*6 | 0.744 | 327,940 |
| 3003883 | Chymotrypsin [Moles/mass] in Stool | LOINC | TRUE | mol/kg | 0.733 | 0 |
| 3014717 | Alpha 1 antitrypsin [Mass/volume] in Stool | LOINC | TRUE | mg/L | 0.724 | 1,080 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3514 | -baso | % | ratio | 1172 | 341 | 100% | name+unit+values | 0 | [0.001, 0.002, 0.002, 0.003, 0.003, 0.004, 0.005, 0.006, 0.007] |  | A[35] |  |  |  | Basophils/Leukocytes in Blood |
| 3515 | b-bas | % | % | 15327 | 10586 | 59% | name+unit+values | 0 | [0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.9, 1, 1] | AF[0,1] AM[0,1] | H[1509] |  | Blood |  | Basophils/Leukocytes in Blood |
| 3516 | b-bas | e9/l | e9/l | 10542 | 1961 | 41% | name+unit+values | 0 | [0.01, 0.01, 0.02, 0.02, 0.03, 0.03, 0.04, 0.05, 0.06] | AF[0,0.2] AM[0,0.2] MF[0,0.2] | N[9907];A[19];H[46] |  | Blood |  | Basophils [#/volume] in Blood |
| 3517 | b-baso | % | % | 10525 | 3599 | 1% | name+unit+values | 0.01 | [0, 0, 0.1, 0.3, 0.5, 0.7, 1, 1, 1] | AF[0,1] AM[0,1] MF[0,1] | N[1017];A[401];H[149] | B -Basofiiliset leukosyytit | Blood |  | Basophils/Leukocytes in Blood |
| 3518 | b-baso | e9/l | e9/l | 1478166 | 226744 | 98% | name+unit+values | 0.02 | [0.01, 0.02, 0.02, 0.03, 0.04, 0.04, 0.05, 0.07, 0.09] | AF[0,0.1] AM[0,0.1] MF[0,0.1] MM[0,0.1] | N[441028];A[34115];L[904];H[19566] | B -Basofiiliset leukosyytit | Blood |  | Basophils [#/volume] in Blood |
| 3519 | b-baso |  |  | 21100 | 8096 | 1% | name | 100 |  | AF[0.01,0.09] AM[0.01,0.09] MF[0,0.1] MM[0,0.1] | N[1473];A[126] | B -Basofiiliset leukosyytit | Blood |  | Basophils [#/volume] in Blood |
| 3520 | b-basof | e9/l | e9/l | 25863 | 10127 | 100% | name+unit+values | 0 | [0.02, 0.03, 0.03, 0.04, 0.04, 0.05, 0.06, 0.07, 0.08] | AF[0,0.1] AM[0,0.1] MF[0,0.1] | A[1042] |  | Blood |  | Basophils [#/volume] in Blood |
| 3521 | b-basof |  |  | 57 | 42 | 0% | name | 100 |  |  |  |  | Blood |  | Basophils [#/volume] in Blood |
| 3522 | b-erblast | e9/l | e9/l | 677775 | 92811 | 88% | name+unit+values | 0 | [0, 0, 0, 0, 0, 0, 0, 0, 0] |  | N[224260] |  | Blood |  | Erythroblasts [#/volume] in Blood |
| 3523 | b-erblast |  |  | 96432 | 27628 | 12% | name | 100 |  |  | N[7517] |  | Blood |  | Erythroblasts [#/volume] in Blood |
| 3524 | b-lasko | mm/h | mm/h | 26117 | 14381 | 93% | name+unit+values | 0 | [2, 5, 5, 8, 10, 14, 20, 27, 41] | AF[0.1,30.34] AM[0.1,24.73] | N[6449];A[3037];H[1760] |  | Blood |  | Erythrocyte sedimentation rate by Westergren method |
| 3525 | b-lasko |  |  | 2076 | 1636 | 7% | name | 100 |  | AF[0.06,26.81] AM[0.12,21.12] | N[19];A[19] |  | Blood |  | Erythrocyte sedimentation rate by Westergren method |
| 3526 | b-plas-o |  |  | 1417 | 588 | 95% | name | 100 |  |  | N[132] | B -Plasmodium (kval) | Blood | Qualitative test (also semi-quantitative) | Plasmodium [Presence] in Blood |
| 3527 | baso | % | % | 50307 | 14272 | 57% | name+unit+values | 0 | [0, 0, 0, 0.4, 1, 1, 1, 1, 1] | AF[0,1.09] AM[0,1.09] MF[0,1.09] MM[0,1.03] | N[9538];A[4708];H[235] |  |  |  | Basophils/Leukocytes in Blood |
| 3528 | baso | e9/l | e9/l | 38239 | 9554 | 43% | name+unit+values | 0 | [0, 0.02, 0.03, 0.04, 0.05, 0.06, 0.1, 1, 1] | AF[0,0.35] AM[0,0.34] MF[0,0.32] MM[0,0.32] | N[28];A[3531];H[11] |  |  |  | Basophils [#/volume] in Blood |
| 3529 | baso |  |  | 255 | 183 | 0% | name | 100 |  | AF[0,1.4] AM[0,1.46] | N[6] |  |  |  | Basophils/Leukocytes in Blood |
| 3530 | basof | % | % | 18762 | 13271 | 100% | name+unit+values | 0 | [0.2, 0.2, 0.3, 0.4, 0.5, 0.5, 0.6, 0.8, 1] | AF[0,1] AM[0,1] MF[0,1] MM[0,1] | N[7];H[1524] |  |  |  | Basophils/Leukocytes in Blood |
| 3531 | basof |  |  | 75 | 53 | 0% | name | 61.33 |  | AF[0,1] AM[0,1] | A[15] |  |  |  | Basophils/Leukocytes in Blood |
| 3532 | blasti | % | % | 1162 | 349 | 96% | name+unit+values | 0 | [0, 0, 0, 0, 0, 0, 0, 0, 0] |  | A[66] |  |  |  | Blasts/Leukocytes in Blood |
| 3533 | bm-blastit | % | % | 51 | 31 | 100% | name+unit | 0 |  |  |  | Bm-Blastiosuus morfologisesti arvioituna luuytimestä | Bone marrow |  | Blasts/Leukocytes in Bone marrow |
| 3534 | f-elast1 | ug/g | ug/g | 13968 | 9810 | 67% | name+unit+values | 1.45 | [48, 96, 145, 197, 248, 304, 359, 415, 474] | AF[199.94,99999] AM[199.91,99999] MF[200,] MM[200,] | N[1625];A[3689];L[1389];H[282] | F -Elastaasi 1 | Feces |  | Pancreatic elastase [Mass/mass] in Stool |
| 3535 | f-elast1 |  |  | 6995 | 5851 | 33% | name | 100 |  | AF[199.93,99999] AM[200,99999] MF[200,] MM[200,] | N[1223];A[1389];L[395] | F -Elastaasi 1 | Feces |  | Pancreatic elastase [Mass/mass] in Stool |
| 3536 | l-bas | % | % | 9123 | 2482 | 99% | name+unit+values | 0 | [0.1, 0.2, 0.3, 0.4, 0.4, 0.5, 0.6, 0.7, 0.9] | AF[0,1] AM[0,1] MF[0,1.02] | N[5789];A[520] |  | Leukocyte |  | Basophils/Leukocytes in Blood |
| 3537 | l-bas |  |  | 106 | 67 | 1% | name | 100 |  | AF[0,1] AM[0,1] |  |  | Leukocyte |  | Basophils/Leukocytes in Blood |
| 3538 | l-baso | % | % | 1004409 | 149415 | 99% | name+unit+values | 0.03 | [0, 0, 0, 1, 1, 1, 1, 1, 1] | AF[0,1] AM[0,1] MF[0,1] MM[0,1] | N[310229];A[48921];H[51701] | L -Basofiiliset leukosyytit | Leukocyte |  | Basophils/Leukocytes in Blood |
| 3539 | l-baso | e9/l | e9/l | 4072 | 1355 | 0% | name+unit+values | 0 | [0.01, 0.01, 0.02, 0.02, 0.03, 0.03, 0.04, 0.05, 0.07] | AF[0,0.09] AM[0,0.09] MF[0,0.09] | N[190];A[110] | L -Basofiiliset leukosyytit | Leukocyte |  | Basophils [#/volume] in Blood |
| 3540 | l-baso |  |  | 10180 | 5015 | 1% | name | 100 |  | AF[0,1] AM[0,1] MF[0,1] MM[0,1] | N[1970];A[349] | L -Basofiiliset leukosyytit | Leukocyte |  | Basophils/Leukocytes in Blood |
| 3541 | l-baso-hy | % | % | 144 | 121 | 96% | name+unit+values | 0.69 | [0, 0, 0, 0, 0, 0, 0, 0, 0] |  |  |  | Leukocyte |  | Basophils/Leukocytes in Blood |
| 3542 | l-baso-kd | % | % | 111 | 56 | 100% | name+unit | 0 |  | AM[0,1] |  |  | Leukocyte |  | Basophils/Leukocytes in Blood |
| 3543 | l-baso-m | % | % | 6826 | 2076 | 90% | name+unit+values | 0 | [0, 0, 0, 0, 1, 1, 1, 1, 2] | AF[,1] AM[,1] MF[,1] MM[,1] | N[26];A[1342] |  | Leukocyte | Supine (lying down) | Basophils/Leukocytes in Blood by Manual count |
| 3544 | l-basof | % | % | 105413 | 22698 | 100% | name+unit+values | 0 | [0, 0, 1, 1, 1, 1, 1, 1, 1] | AF[0,1] AM[0,1] MF[0,1] MM[0,1] | A[5933] |  | Leukocyte |  | Basophils/Leukocytes in Blood |
| 3545 | l-basof |  |  | 306 | 217 | 0% | name | 100 |  | AF[0,1] AM[0,1] |  |  | Leukocyte |  | Basophils/Leukocytes in Blood |
| 3546 | l-blas-m | % | % | 297 | 92 | 100% | name+unit+values | 0 | [0, 0, 0, 0, 0, 0, 0, 1, 4] |  |  |  | Leukocyte | Supine (lying down) | Blasts/Leukocytes in Blood by Manual count |
| 3547 | l-blast-m | % | % | 1522 | 513 | 68% | name+unit+values | 0 | [0, 0, 0, 0, 0, 1, 1, 1.5, 6] | AF[,0] AM[,0] MF[,0] | N[15];A[586] |  | Leukocyte | Supine (lying down) | Blasts/Leukocytes in Blood by Manual count |
| 3548 | l-blastit | % | % | 28141 | 7760 | 15% | name+unit+values | 1.06 | [0, 0, 0, 0, 0, 0, 0, 0, 1] | AF[0,0] AM[0,0] MF[0,0] MM[0,0] | N[4263];A[3466];H[488] |  | Leukocyte |  | Blasts/Leukocytes in Blood |
| 3549 | l-blastit |  |  | 165520 | 35492 | 85% | name+values | 99.68 | [0, 0, 0, 0, 0, 0, 0, 0, 0] | AF[0,0] AM[0,0] MF[0,0] MM[0,0] | N[1770];A[13];H[12] |  | Leukocyte |  | Blasts/Leukocytes in Blood |
| 3550 | li-blastit |  |  | 1401 | 548 | 100% | name | 100 |  |  | N[367] | Li-Blastisolut | Cerebrospinal fluid |  | Blasts [#/volume] in Cerebral spinal fluid |
| 3551 | xxbaso | % | % | 199 | 161 | 100% | name+unit+values | 0 | [0, 1, 1, 1, 1, 1, 1, 1, 1] | AF[0,1] AM[0,1] | N[179];A[20] |  |  |  | Basophils/Leukocytes in Blood |

