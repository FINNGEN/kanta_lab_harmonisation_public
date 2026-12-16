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
Here is group 127.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3003694 | ABO and Rh group [Type] in Blood | LOINC | TRUE |  | 1.000 | 22,778,540 |
| 3010475 | Direct antiglobulin test.complement specific reagent [Presence] on Red Blood Cells | LOINC | TRUE |  | 1.000 | 21,140 |
| 40758897 | Direct antiglobulin test.IgG specific reagent [Presence] on Red Blood Cells | LOINC | TRUE |  | 1.000 | 19,000 |
| 3012030 | MCH [Entitic mass] by Automated count | LOINC | TRUE | pg | 1.000 | 223,843,360 |
| 3023599 | MCV [Entitic mean volume] in Red Blood Cells by Automated count | LOINC | TRUE | fL | 1.000 | 221,833,740 |
| 3009744 | MCHC [Entitic Mass/volume] in Red Blood Cells by Automated count | LOINC | TRUE | g/L | 0.969 | 210,549,670 |
| 3022907 | Direct antiglobulin test.polyspecific reagent [Presence] on Red Blood Cells | LOINC | TRUE |  | 0.969 | 88,920 |
| 40757541 | Direct antiglobulin test.complement C3 specific reagent [Presence] on Red Blood Cells | LOINC | TRUE |  | 0.959 | 18,900 |
| 40762049 | Direct antiglobulin test.complement C3b+C4d specific reagent [Presence] on Red Blood Cells | LOINC | TRUE |  | 0.957 | 6,500 |
| 40757540 | Direct antiglobulin test.complement C3+C4 specific reagent [Presence] on Red Blood Cells | LOINC | TRUE |  | 0.950 | 0 |
| 40758895 | Direct antiglobulin test.complement C3d specific reagent [Presence] on Red Blood Cells | LOINC | TRUE |  | 0.950 | 2,280 |
| 40759592 | Direct antiglobulin test.complement C3c specific reagent [Presence] on Red Blood Cells | LOINC | TRUE |  | 0.948 | 0 |
| 40758898 | Direct antiglobulin test.IgM specific reagent [Presence] on Red Blood Cells | LOINC | TRUE |  | 0.944 | 0 |
| 40758896 | Direct antiglobulin test.IgA specific reagent [Presence] on Red Blood Cells | LOINC | TRUE |  | 0.938 | 2,180 |
| 3050596 | Direct antiglobulin test.complement specific reagent [Presence] on Red Blood Cells by 5 minute RT incubation | LOINC | TRUE |  | 0.938 | 0 |
| 3021888 | Direct antiglobulin test.IgG specific reagent [Interpretation] on Red Blood Cells | LOINC | TRUE |  | 0.935 | 87,420 |
| 3040985 | Direct antiglobulin test.IgG specific reagent [presence] on Cord red blood cells | LOINC | TRUE |  | 0.926 | 62,350 |
| 1175791 | Direct antiglobulin test.IgG specific reagent [Presence] on Red Blood Cells --after transfusion reaction | LOINC | TRUE |  | 0.926 | 0 |
| 3002529 | ABO group [Type] in Blood | LOINC | TRUE |  | 0.910 | 5,546,280 |
| 3052303 | Direct antiglobulin test.polyspecific reagent [Presence] on Red Blood Cells --after transfusion reaction | LOINC | TRUE |  | 0.902 | 33,610 |
| 3024731 | MCV [Entitic mean volume] in Red Blood Cells | LOINC | TRUE | fL | 0.889 | 360,858,490 |
| 3041269 | Direct antiglobulin test.polyspecific reagent [presence] on Cord red blood cells | LOINC | TRUE |  | 0.888 | 22,270 |
| 3029581 | Direct antiglobulin test.unspecified reagent [Presence] on Red Blood Cells | LOINC | TRUE |  | 0.886 | 928,130 |
| 3001499 | ABO and Rh group [Type] in Capillary blood | LOINC | TRUE |  | 0.885 | 0 |
| 3010231 | Indirect antiglobulin test.complement specific reagent [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.880 | 1,931,210 |
| 1260040 | Direct antiglobulin test.polyspecific reagent [Presence] on Red Blood Cells from Fetus | LOINC | TRUE |  | 0.879 | 0 |
| 40765004 | MCH [Entitic mass] in Fetus by Automated count | LOINC | TRUE | pg | 0.879 | 0 |
| 40765003 | MCV [Entitic mean volume] in Red Blood Cells from Fetus by Automated count | LOINC | TRUE | fL | 0.870 | 4,570 |
| 3045765 | ABO and Rh group [Type] in Cord blood | LOINC | TRUE |  | 0.868 | 1,708,890 |
| 40765007 | MCHC [Entitic Mass/volume] in Red Blood Cells from Fetus by Automated count | LOINC | TRUE | g/L | 0.867 | 0 |
| 3013221 | ABO and Rh group [Type] in Blood from Newborn | LOINC | TRUE |  | 0.865 | 5,180 |
| 3022919 | MCV [Entitic mean volume] in Cord blood by Automated count | LOINC | TRUE | fL | 0.862 | 66,530 |
| 3004607 | ABO and Rh group [Type] in Blood from Donor | LOINC | TRUE |  | 0.860 | 255,940 |
| 3000437 | ABO and Rh group [Type] in Blood from Blood product unit | LOINC | TRUE |  | 0.852 | 11,700 |
| 40757548 | ABO and Rh group [Type] in Blood from Fetus | LOINC | TRUE |  | 0.837 | 0 |
| 3003338 | MCHC [Entitic Mass/volume] in Red Blood Cells | LOINC | TRUE | g/L | 0.831 | 412,003,450 |
| 3035941 | MCH [Entitic mass] | LOINC | TRUE | pg | 0.817 | 347,881,280 |
| 1002240 | ABO and Rh group [Type] in Blood--during infancy | LOINC | TRUE |  | 0.812 | 0 |
| 46236098 | ABO and Rh group [Type] in Blood by Confirmatory method | LOINC | TRUE |  | 0.811 | 221,070 |
| 3043111 | Platelet [Entitic mean volume] in Blood by Automated count | LOINC | TRUE | fL | 0.806 | 20,916,600 |
| 3051314 | MCHC [Entitic Mass/volume] in Red Blood Cells from Cord blood | LOINC | TRUE | g/L | 0.781 | 1,350 |
| 40762530 | MCHC [Entitic Moles/volume] in Red Blood Cells | LOINC | TRUE | mmol/L | 0.778 | 0 |
| 3051341 | MCH [Entitic mass] in Cord blood | LOINC | TRUE | pg | 0.767 | 11,720 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3576 | b-mcv | fl | fl | 1253 | 819 | 100% | name+unit+values | 0 | [85, 86, 88, 89, 90, 91, 92, 93, 95] | AF[82,98] AM[82,98] | L[35];H[28] |  | Blood |  | MCV [Entitic mean volume] in Blood by Automated count |
| 3577 | e-abo-rh |  |  | 19039 | 17822 | 100% | name | 100 |  |  |  |  | Erythrocyte | Releasing hormone | ABO and Rh group [Type] in Blood |
| 3578 | e-abo/xko |  |  | 2216 | 1222 | 100% | name | 100 |  |  | N[234] |  | Erythrocyte |  | ABO and Rh group [Type] in Blood |
| 3579 | e-aborh |  |  | 186551 | 137978 | 100% | name | 100 |  |  | N[31392] | E -Veriryhmä, ABO ja Rh | Erythrocyte |  | ABO and Rh group [Type] in Blood |
| 3580 | e-aborhsp |  |  | 12802 | 6254 | 100% | name | 100 |  |  |  |  | Erythrocyte |  | ABO and Rh group [Type] in Blood |
| 3581 | e-coomb-o |  |  | 16741 | 10384 | 97% | name | 99.53 |  |  | N[1612];A[855] | E -Coombs, suora (mono- tai polyspesifinen antiseerumi) (kval) | Erythrocyte | Qualitative test (also semi-quantitative) | Direct antiglobulin test.poly specific reagent [Presence] on Red Blood Cells |
| 3582 | e-coombp |  |  | 1439 | 1205 | 100% | name+values | 92.84 | [1, 1, 1, 1, 1, 1, 1, 2, 3] |  | N[254];A[34] | E -Coombs, suora (polyspesifinen antiseerumi) | Erythrocyte |  | Direct antiglobulin test.poly specific reagent [Presence] on Red Blood Cells |
| 3583 | e-coomc3d |  |  | 3676 | 2365 | 100% | name | 100 |  |  | N[1394];A[75] |  | Erythrocyte |  | Direct antiglobulin test.complement specific reagent [Presence] on Red Blood Cells |
| 3584 | e-coomigg |  |  | 3678 | 2366 | 100% | name | 100 |  |  | N[1391];A[190] |  | Erythrocyte |  | Direct antiglobulin test.IgG specific reagent [Presence] on Red Blood Cells |
| 3585 | e-mch | pg | pg | 11775191 | 477026 | 99% | name+unit+values | 0.02 | [28, 29, 29, 30, 30, 31, 31, 32, 33] | AF[27,33] AM[27,33] MF[25.11,32.84] MM[24.89,32.63] | N[2896991];A[965546];L[240610];H[302934] | E -Hemoglobiini, keskimassa | Erythrocyte |  | MCH [Entitic mass] by Automated count |
| 3586 | e-mch | pg/cell | pg/cell | 21295 | 2115 | 0% | name+unit+values | 0 | [27.4, 28.6, 29.2, 29.8, 30.2, 30.7, 31, 31.7, 32.4] | AF[27,33] | N[18633];A[2662] | E -Hemoglobiini, keskimassa | Erythrocyte |  | MCH [Entitic mass] by Automated count |
| 3587 | e-mch |  |  | 97379 | 44253 | 1% | name | 100 |  | AF[27,33] AM[27,33] MF[26.47,32.83] MM[26.12,32.93] | N[2904];A[7637];L[223];H[25] | E -Hemoglobiini, keskimassa | Erythrocyte |  | MCH [Entitic mass] by Automated count |
| 3588 | e-mchc | g/l | g/l | 7596794 | 376152 | 99% | name+unit+values | 0 | [314, 320, 324, 328, 331, 333, 337, 340, 346] | AF[319.19,355.82] AM[319.17,355.83] MF[309.98,366.25] MM[309.66,367.37] | N[1948676];A[705820];L[636276];LL[5779];H[48937];HH[190] | E -Hemoglobiini, keskimassakonsentraatio | Erythrocyte |  | MCHC [Mass/volume] in Red Blood Cells by Automated count |
| 3589 | e-mchc |  |  | 69271 | 26156 | 1% | name | 100 |  | AF[319.81,355.1] AM[319.83,355.06] MF[319.25,356.02] MM[315.27,361.08] | N[2316];A[7164];L[311] | E -Hemoglobiini, keskimassakonsentraatio | Erythrocyte |  | MCHC [Mass/volume] in Red Blood Cells by Automated count |
| 3590 | e-mchcp | g/l | g/l | 1281 | 194 | 99% | name+unit+values | 0 | [315, 319, 322, 324, 327, 329, 333, 336, 340] | AF[320,355] AM[320,355] | N[1004];L[266];H[11] |  | Erythrocyte |  | MCHC [Mass/volume] in Red Blood Cells by Automated count |
| 3591 | e-mchcp |  |  | 7 | 6 | 1% | name | 100 |  |  |  |  | Erythrocyte |  | MCHC [Mass/volume] in Red Blood Cells by Automated count |
| 3592 | e-mchp | pg | pg | 1279 | 194 | 99% | name+unit+values | 0 | [27.5, 28.5, 28.9, 29.4, 29.8, 30.3, 30.7, 31.3, 32.1] | AF[27,33] AM[27,33] | N[1146];L[92];H[41] |  | Erythrocyte |  | MCH [Entitic mass] by Automated count |
| 3593 | e-mcv | fl | fl | 11731011 | 477102 | 99% | name+unit+values | 0.02 | [85, 87, 89, 90, 91, 93, 94, 96, 99] | AF[82,97.99] AM[82,98] MF[76.62,91.78] MM[75.25,90.3] | N[2834921];A[1102854];L[150400];H[507067] | E -Erytrosyytit, keskitilavuus | Erythrocyte |  | MCV [Entitic mean volume] in Red Blood Cells by Automated count |
| 3594 | e-mcv |  |  | 96667 | 43996 | 1% | name | 100 |  | AF[81.96,97.96] AM[81.97,97.97] MF[79.51,96.39] MM[77.36,94.88] | N[2783];A[7383];L[210];H[51] | E -Erytrosyytit, keskitilavuus | Erythrocyte |  | MCV [Entitic mean volume] in Red Blood Cells by Automated count |
| 3595 | e-mcvp | fl | fl | 1282 | 194 | 99% | name+unit+values | 0 | [85, 86.9, 88.4, 89.5, 90.6, 92, 93.2, 94.5, 97.2] | AF[82,98] AM[82,98] | N[1126];L[56];H[100] |  | Erythrocyte |  | MCV [Entitic mean volume] in Red Blood Cells by Automated count |
| 3596 | e-mcvp |  |  | 7 | 6 | 1% | name | 100 |  |  |  |  | Erythrocyte |  | MCV [Entitic mean volume] in Red Blood Cells by Automated count |
| 3597 | ue-mchc-pu | g/l | g/l | 24 | 6 | 100% | name+unit | 0 |  |  |  |  |  |  | MCHC [Mass/volume] in Red Blood Cells by Automated count |
| 3598 | ue-mcv-pu | fl | fl | 24 | 6 | 100% | name+unit | 0 |  |  |  |  |  |  | MCV [Entitic mean volume] in Red Blood Cells by Automated count |

