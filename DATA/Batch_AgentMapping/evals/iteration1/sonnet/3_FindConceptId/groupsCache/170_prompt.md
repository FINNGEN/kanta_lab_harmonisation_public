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
Here is group 170.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3044889 | 12 lead EKG panel | LOINC | TRUE |  | 1.000 | 349,550 |
| 3013512 | EKG study | LOINC | TRUE |  | 1.000 | 19,566,170 |
| 1002224 | Polysomnography panel | LOINC | TRUE |  | 1.000 | 0 |
| 21493451 | Spirometry panel | LOINC | TRUE |  | 1.000 | 0 |
| 3008607 | Semen analysis panel | LOINC | TRUE |  | 1.000 | 6,430 |
| 40757362 | Semen analysis fertility panel | LOINC | TRUE |  | 0.896 | 3,960 |
| 4087260 | Peak expiratory flow rate | SNOMED | TRUE |  | 0.882 | 1,465,220 |
| 3050380 | Cytology report of Cervical or vaginal smear or scraping Cyto stain | LOINC | TRUE |  | 0.877 | 1,477,760 |
| 3009544 | EKG Study overall | LOINC | TRUE |  | 0.861 | 0 |
| 4106543 | Complete semen analysis | SNOMED | TRUE |  | 0.844 | 652,380 |
| 4040728 | Semen analysis | SNOMED | TRUE |  | 0.841 | 7,670 |
| 3025315 | Body weight | LOINC | TRUE |  | 0.835 | 2,198,610,450 |
| 3010479 | Ambulatory cardiac rhythm monitor (Holter) study | LOINC | TRUE |  | 0.823 | 19,190 |
| 3051971 | Cytology report of Cervical or vaginal smear or scraping Cyto stain.thin prep | LOINC | TRUE |  | 0.815 | 7,511,830 |
| 4208965 | Expected peak expiratory flow rate | SNOMED | TRUE |  | 0.789 | 644,840 |
| 618886 | Peak expiratory flow rate after exercise | SNOMED | TRUE |  | 0.789 | 0 |
| 4090327 | Maximum expiratory flow rate | SNOMED | TRUE |  | 0.788 | 0 |
| 3030682 | Semen analysis post vasectomy panel | LOINC | TRUE |  | 0.777 | 1,660 |
| 3020855 | Comparison study [Interpretation] by EKG | LOINC | TRUE |  | 0.773 | 0 |
| 3011482 | Spermatozoa motility and count panel | LOINC | TRUE |  | 0.772 | 6,330 |
| 3005548 | EKG Comparison study (narrative) | LOINC | TRUE |  | 0.770 | 0 |
| 21493450 | Pulmonary function test panel | LOINC | TRUE |  | 0.770 | 0 |
| 3013762 | Body weight Measured | LOINC | TRUE |  | 0.768 | 8,206,560 |
| 4106714 | Peak expiratory flow measurement | SNOMED | TRUE |  | 0.767 | 3,370,090 |
| 4092631 | Maximum mid-expiratory flow rate | SNOMED | TRUE |  | 0.757 | 0 |
| 3003981 | EKG Study observation overall (narrative) | LOINC | TRUE |  | 0.755 | 425,600 |
| 3049875 | Spermatozoa morphology panel | LOINC | TRUE |  | 0.755 | 0 |
| 40758532 | Asthma tracking panel | LOINC | TRUE |  | 0.753 | 0 |
| 3964861 | Semen and urine analysis fertility panel - Specimen | LOINC | TRUE |  | 0.752 | 0 |
| 21494996 | Respiratory assessment panel | LOINC | TRUE |  | 0.751 | 0 |
| 44509509 | Measurement of peak expiratory flow rate | OPCS4 | TRUE |  | 0.750 | 0 |
| 46235184 | Cardiac stress test EKG study Type | LOINC | TRUE |  | 0.747 | 17,430 |
| 3049361 | Cytology report of Specimen Cyto stain | LOINC | TRUE |  | 0.745 | 154,730 |
| 4066034 | Peak expiratory pressure | SNOMED | TRUE |  | 0.744 | 0 |
| 37398132 | Gynaecology cytology screening test | SNOMED | TRUE |  | 0.744 | 0 |
| 4089939 | Maximum expiratory flow rate at 75 percent of vital capacity | SNOMED | TRUE |  | 0.739 | 0 |
| 3023166 | Body weight Stated | LOINC | TRUE |  | 0.737 | 424,400 |
| 44788420 | Peak expiratory flow rate measured using EN 13826 device | SNOMED | TRUE |  | 0.735 | 0 |
| 4211232 | Semen analysis, motility and count | SNOMED | TRUE |  | 0.734 | 113,630 |
| 3051661 | Cytology report of Sputum Cyto stain | LOINC | TRUE |  | 0.732 | 0 |
| 4205487 | Holter monitor test interpretation | SNOMED | TRUE |  | 0.732 | 0 |
| 3010908 | Cytology study comment Cervical or vaginal smear or scraping Cyto stain | LOINC | TRUE |  | 0.732 | 2,174,100 |
| 3043090 | Cervical AndOr vaginal cytology study | LOINC | TRUE |  | 0.730 | 140,080 |
| 3013792 | Study duration by EKG | LOINC | TRUE |  | 0.729 | 0 |
| 3000492 | Spirometry study | LOINC | TRUE |  | 0.727 | 0 |
| 40757584 | Semen analysis test method | LOINC | TRUE |  | 0.726 | 0 |
| 37398133 | Cervical cytology screening test | SNOMED | TRUE |  | 0.723 | 0 |
| 4166727 | Cervical cytology test | SNOMED | TRUE |  | 0.722 | 407,190 |
| 3015588 | Electromyogram study | LOINC | TRUE |  | 0.719 | 0 |
| 4178502 | Body weight measure | SNOMED | TRUE |  | 0.717 | 0 |
| 42536495 | Current body weight | SNOMED | TRUE |  | 0.712 | 0 |
| 3049717 | Cytology report of Urine Cyto stain | LOINC | TRUE |  | 0.708 | 4,470 |
| 21493223 | Uroflowmetry panel | LOINC | TRUE |  | 0.708 | 0 |
| 3013125 | Reviewing cytologist who read Cyto stain of Cervical or vaginal smear or scraping | LOINC | TRUE |  | 0.705 | 65,250 |
| 1988764 | Electromyography panel | LOINC | TRUE |  | 0.704 | 0 |
| 3033688 | Peak flow meter device panel | LOINC | TRUE |  | 0.703 | 0 |
| 3038553 | Body mass index (BMI) [Ratio] | LOINC | TRUE |  | 0.700 | 1,359,599,690 |
| 3043216 | Cardiovascular physiologic and EKG assessment panel | LOINC | TRUE |  | 0.695 | 0 |
| 43533987 | Body muscle mass/Body weight Measured | LOINC | TRUE |  | 0.688 | 0 |
| 40768442 | Cervix Pathology biopsy report | LOINC | TRUE |  | 0.684 | 2,180 |
| 3023075 | Type of EKG leads | LOINC | TRUE |  | 0.684 | 0 |
| 3011054 | Body weight Measured --without clothes | LOINC | TRUE |  | 0.683 | 0 |
| 4181041 | Body weight characteristic | SNOMED | TRUE |  | 0.682 | 0 |
| 4156045 | ECG finding | SNOMED | TRUE |  | 0.680 | 10,600,600 |
| 46234683 | Body weight - Reported --usual | LOINC | TRUE |  | 0.680 | 1,004,470 |
| 36031657 | Pulmonary vasodilator test panel | LOINC | TRUE |  | 0.668 | 0 |
| 3034937 | Oxygen saturation device panel | LOINC | TRUE |  | 0.665 | 0 |
| 42868488 | Positive airway pressure panel | LOINC | TRUE |  | 0.657 | 0 |
| 1259654 | Diagnostic multisection transesophageal and cardioversion panel Heart | LOINC | TRUE |  | 0.652 | 0 |
| 40758294 | Paroxysmal nocturnal panel - Blood | LOINC | TRUE |  | 0.650 | 2,160 |
| 1988133 | Cardiac loop monitor study Document | LOINC | TRUE |  | 0.646 | 0 |
| 1988411 | Permanent pacemaker panel | LOINC | TRUE |  | 0.642 | 0 |
| 21494982 | Neurological assessment panel | LOINC | TRUE |  | 0.642 | 0 |
| 21491758 | Electroretinography (ERG) panel | LOINC | TRUE |  | 0.641 | 0 |
| 3044933 | Cardiac 2D echo panel | LOINC | TRUE |  | 0.641 | 2,810 |
| 36031935 | Sedation panel NPASS | LOINC | TRUE |  | 0.638 | 0 |
| 3001473 | Type of EKG device | LOINC | TRUE |  | 0.635 | 0 |
| 1988318 | Temporary pacemaker panel | LOINC | TRUE |  | 0.628 | 0 |
| 3044671 | QRS duration {Electrocardiograph lead} | LOINC | TRUE |  | 0.625 | 0 |
| 40771965 | Cardiology monitoring | LOINC | TRUE |  | 0.622 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 4835 | pt-ekg-12 |  |  | 497331 | 161117 | 100% | name+values | 99.6 | [0, 0, 0, 0, 0, 0, 1, 1, 1] |  | N[25968] |  | Patient |  | 12 lead EKG panel |
| 4836 | pt-ekg-15 |  |  | 2021 | 1595 | 100% | name | 100 |  |  |  |  | Patient |  | EKG study |
| 4837 | pt-ekg-atk |  |  | 112629 | 37352 | 100% | name | 100 |  |  | N[25244] |  | Patient |  | 12 lead EKG panel |
| 4838 | pt-ekg-oma |  |  | 91525 | 29994 | 100% | name+values | 99.93 | [0, 0, 0, 0, 0, 0, 1, 1, 1] |  | N[1301] |  | Patient |  | 12 lead EKG panel |
| 4839 | pt-ekg-pa |  |  | 9285 | 7750 | 100% | name | 100 |  |  | N[169] |  | Patient | Long-term / prolonged | Holter monitor EKG study |
| 4840 | pt-ekghoi |  |  | 14150 | 4665 | 100% | name | 100 |  |  | N[89] |  | Patient |  | EKG study |
| 4841 | pt-fvspido |  |  | 18561 | 13545 | 100% | name+values | 98.36 | [1, 1, 1, 1, 1, 1, 1, 1, 1] |  | N[500] |  | Patient |  | Spirometry panel |
| 4842 | pt-fvspio |  |  | 1419 | 1236 | 100% | name | 100 |  |  |  |  | Patient |  | Spirometry panel |
| 4843 | pt-fvspird |  |  | 8140 | 6584 | 100% | name | 100 |  |  |  |  | Patient |  | Spirometry panel |
| 4844 | pt-fvspiro |  |  | 1694 | 1429 | 98% | name+values | 82.94 | [1, 1, 1, 1, 1, 1, 1, 1, 1] |  | N[25] |  | Patient |  | Spirometry panel |
| 4845 | pt-paino |  |  | 153 | 132 | 5% | name+values | 4.58 | [60, 65, 70, 74, 78, 82, 85, 90, 100] |  |  |  | Patient |  | Body weight [Mass] |
| 4846 | pt-papa |  |  | 6414 | 4827 | 100% | name | 100 |  |  |  |  | Patient |  | Cytology report of Cervical or vaginal smear |
| 4847 | pt-papa-1 |  |  | 118611 | 76497 | 100% | name | 100 |  |  | N[11419];A[95];AA[792] | Pt-Gynekologinen irtosolututkimus | Patient |  | Cytology report of Cervical or vaginal smear |
| 4848 | pt-papa-2 |  |  | 16134 | 10484 | 100% | name | 100 |  |  |  | Pt-Gynekologinen irtosolututkimus, seulonta | Patient |  | Cytology report of Cervical or vaginal smear screening |
| 4849 | pt-polamb |  |  | 28576 | 25770 | 100% | name | 100 |  |  | N[1468];A[9];IND[15] | Pt-Yöpolygrafia, ambulatorinen | Patient |  | Polysomnography panel |
| 4850 | pt-potot |  |  | 25 | 23 | 100% | name | 100 |  |  |  |  | Patient |  | Peak expiratory flow rate [Volume Rate] |
| 4851 | pt-sper-2 |  |  | 516 | 435 | 93% | name | 100 |  |  | N[28] | Pt-Siemennestetutkimus, laaja | Patient |  | Semen analysis panel |
| 4852 | pt-spird-x |  |  | 9267 | 7226 | 100% | name | 100 |  |  | N[695] |  | Patient |  | Spirometry panel |
| 4853 | pt-spirom |  |  | 821 | 673 | 100% | name | 100 |  |  | N[159] |  | Patient |  | Spirometry panel |

