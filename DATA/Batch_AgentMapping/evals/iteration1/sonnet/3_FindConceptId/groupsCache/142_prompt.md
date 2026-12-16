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
Here is group 142.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3034485 | Albumin/Creatinine [Mass Ratio] in Urine | LOINC | TRUE | /10*3 | 1.000 | 18,042,310 |
| 3002481 | Calcium/Creatinine [Mass Ratio] in Urine | LOINC | TRUE | /10*3 | 1.000 | 37,760 |
| 3044348 | Phosphate/Creatinine [Molar ratio] in Urine | LOINC | TRUE | /10*3 | 1.000 | 0 |
| 3001582 | Protein/Creatinine [Mass Ratio] in Urine | LOINC | TRUE | /10*3 | 1.000 | 6,359,740 |
| 3045687 | Sodium/Creatinine [Molar ratio] in Urine | LOINC | TRUE | 1 | 1.000 | 65,310 |
| 3000819 | Albumin/Creatinine [Mass Ratio] in 24 hour Urine | LOINC | TRUE | /10*3 | 0.958 | 137,720 |
| 3020682 | Albumin/Creatinine [Ratio] in Urine | LOINC | TRUE | g/mol | 0.957 | 547,330 |
| 3009615 | Phosphate/Creatinine [Molar ratio] in 24 hour Urine | LOINC | TRUE | /10*3 | 0.952 | 0 |
| 3044783 | Sodium/Creatinine [Molar ratio] in 24 hour Urine | LOINC | TRUE | 1 | 0.949 | 2,480 |
| 3002812 | Albumin/Creatinine [Molar ratio] in Urine | LOINC | TRUE | /10*3 | 0.948 | 77,890 |
| 3035982 | Calcium/Creatinine [Mass Ratio] in 24 hour Urine | LOINC | TRUE | /10*3 | 0.947 | 72,820 |
| 3017754 | Calcium/Creatinine [Molar ratio] in Urine | LOINC | TRUE | 1 | 0.943 | 6,500 |
| 3045462 | Protein/Creatinine [Ratio] in Urine | LOINC | TRUE | kg/mol | 0.943 | 225,930 |
| 3014208 | Sodium/Creatinine [Mass Ratio] in Urine | LOINC | TRUE |  | 0.942 | 40,900 |
| 37173760 | Phosphate/creatinine molar concentration ratio in urine | SNOMED | TRUE |  | 0.941 | 0 |
| 3034533 | Phosphate/Creatinine [Mass Ratio] in Urine | LOINC | TRUE | /10*3 | 0.941 | 0 |
| 37173201 | Albumin/creatinine mass concentration ratio in urine | SNOMED | TRUE |  | 0.940 | 0 |
| 40760083 | Phosphate/Creatinine [Ratio] in Urine | LOINC | TRUE | mol/kg | 0.940 | 0 |
| 3037791 | Protein/Creatinine [Mass Ratio] in 24 hour Urine | LOINC | TRUE | /10*3 | 0.940 | 161,310 |
| 1450386 | Sodium/creatinine molar concentration ratio in urine | SNOMED | TRUE |  | 0.937 | 0 |
| 3047005 | Sodium/Creatinine [Ratio] in Urine | LOINC | TRUE | mol/kg | 0.935 | 45,960 |
| 3008392 | Creatinine/Protein [Mass Ratio] in Urine | LOINC | TRUE |  | 0.924 | 64,610 |
| 37173249 | Protein/creatinine mass concentration ratio in urine | SNOMED | TRUE |  | 0.924 | 0 |
| 3045571 | Creatinine/Calcium [Mass Ratio] in Urine | LOINC | TRUE |  | 0.924 | 0 |
| 649500 | Albumin/Creatinine [Measurement] in Urine | LOINC | FALSE |  | 0.923 | 0 |
| 43055190 | Macrophages [#/area] in Urine sediment by Microscopy high power field | LOINC | TRUE | /[HPF] | 0.921 | 0 |
| 46235897 | Albumin/Creatinine [Ratio] in 24 hour Urine | LOINC | TRUE | g/mol | 0.919 | 0 |
| 3023147 | Calcium/Creatinine [Mass Ratio] in 2 hour Urine | LOINC | TRUE | /10*3 | 0.919 | 0 |
| 40763732 | Protein/Creatinine [Mass Ratio] in 12 hour Urine | LOINC | TRUE | /10*3 | 0.915 | 26,180 |
| 3000955 | Protein/Creatinine [Mass Ratio] in Serum or Plasma | LOINC | TRUE | 1 | 0.912 | 110,860 |
| 649233 | Calcium/Creatinine [Measurement] in Urine | LOINC | FALSE |  | 0.906 | 0 |
| 3018135 | Sodium/Creatinine [Mass Ratio] in 24 hour Urine | LOINC | TRUE |  | 0.905 | 0 |
| 3030451 | Calcium/Creatinine [Molar ratio] in 24 hour Urine | LOINC | TRUE | 1 | 0.905 | 0 |
| 3001802 | Microalbumin/Creatinine [Mass Ratio] in Urine | LOINC | TRUE | /10*3 | 0.903 | 17,752,190 |
| 37170244 | Calcium/creatinine molar concentration ratio in urine | SNOMED | TRUE |  | 0.901 | 0 |
| 3033868 | Phosphate/Creatinine [Mass Ratio] in 24 hour Urine | LOINC | TRUE | /10*3 | 0.901 | 1,420 |
| 40760084 | Phosphate/Creatinine [Ratio] in 24 hour Urine | LOINC | TRUE | mol/kg | 0.898 | 0 |
| 40760099 | Sodium/Creatinine [Ratio] in 24 hour Urine | LOINC | TRUE | mol/kg | 0.897 | 0 |
| 646827 | Protein/Creatinine [Measurement] in Urine | LOINC | FALSE |  | 0.895 | 0 |
| 3038404 | Protein/Creatinine [Ratio] in 24 hour Urine | LOINC | TRUE | kg/mol | 0.892 | 15,480 |
| 3000837 | Albumin/Creatinine [Presence] in Urine by Test strip | LOINC | TRUE |  | 0.891 | 19,700 |
| 3039379 | Sucrose [Presence] in Urine | LOINC | TRUE |  | 0.889 | 0 |
| 648566 | Sodium/Creatinine [Measurement] in Urine | LOINC | FALSE |  | 0.878 | 0 |
| 1989084 | Calcium/Creatinine [Mass Ratio] in Urine from Fetus | LOINC | TRUE | 1 | 0.876 | 0 |
| 3022826 | Microalbumin/Creatinine [Ratio] in Urine | LOINC | TRUE | g/mol | 0.863 | 527,850 |
| 3020650 | Glucose [Presence] in Urine | LOINC | TRUE |  | 0.862 | 38,093,470 |
| 3004360 | Oxalate/Creatinine [Mass Ratio] in Urine | LOINC | TRUE | /10*6 | 0.854 | 1,020 |
| 1617497 | Urea/Creatinine [Mass Ratio] in Urine | LOINC | TRUE | 1 | 0.852 | 0 |
| 3042806 | Potassium/Creatinine [Molar ratio] in Urine | LOINC | TRUE | 1 | 0.851 | 29,980 |
| 36031377 | Macrophages [#/area] in Prostatic fluid by Light microscopy | LOINC | TRUE | 1 | 0.851 | 0 |
| 3013895 | Saccharides [Presence] in Urine | LOINC | TRUE |  | 0.847 | 0 |
| 46235721 | Sialate/Creatinine [Molar ratio] in Urine | LOINC | TRUE | /10*3 | 0.842 | 0 |
| 3041119 | Silver/Creatinine [Molar ratio] in Urine | LOINC | TRUE | /10*9 | 0.833 | 0 |
| 3045507 | Urate/Creatinine [Molar ratio] in Urine | LOINC | TRUE | /10*3 | 0.823 | 648,690 |
| 3014768 | Fructose [Presence] in Urine | LOINC | TRUE |  | 0.795 | 0 |
| 3009261 | Glucose [Presence] in Urine by Test strip | LOINC | TRUE |  | 0.790 | 19,218,720 |
| 1092217 | Leukocytes [#/area] in Urine sediment | LOINC | TRUE | /[HPF] | 0.789 | 0 |
| 3025791 | Fasting glucose [Presence] in Urine | LOINC | TRUE |  | 0.785 | 3,060 |
| 3007308 | Glucose [Presence] in 24 hour Urine | LOINC | TRUE |  | 0.785 | 0 |
| 3000745 | Histiocytes [#/area] in Urine sediment by Microscopy high power field | LOINC | TRUE | /[HPF] | 0.781 | 0 |
| 3035583 | Leukocytes [#/area] in Urine sediment by Microscopy high power field | LOINC | TRUE | /[HPF] | 0.778 | 76,162,200 |
| 3028016 | Galactose [Presence] in Urine | LOINC | TRUE |  | 0.772 | 0 |
| 40760957 | Maltose [Presence] in Urine | LOINC | TRUE |  | 0.768 | 0 |
| 3050761 | Monosaccharides.sulfated [Presence] in Urine | LOINC | TRUE |  | 0.765 | 0 |
| 1091765 | Leukocyte clumps [#/area] in Urine sediment | LOINC | TRUE | /[HPF] | 0.757 | 0 |
| 1092248 | Bacteria [#/area] in Urine sediment by Microscopy | LOINC | TRUE | /[HPF] | 0.756 | 0 |
| 1091601 | Epithelial cells [#/area] in Urine sediment | LOINC | TRUE | /[LPF] | 0.755 | 0 |
| 3043507 | Leukocytes [#/area] in Urine sediment by Microscopy low power field | LOINC | TRUE | /[LPF] | 0.754 | 29,270 |
| 3050658 | Leukocyte clumps [#/area] in Urine sediment by Microscopy high power field | LOINC | TRUE | /[HPF] | 0.753 | 2,169,020 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 4033 | nu-albkre | mg/mmol | mg/mmol | 438 | 433 | 15% | name+unit+values | 0 | [0.3, 0.5, 0.6, 0.9, 1.3, 2, 4.1, 8.4, 22.8] | AF[,3] AM[,3] | N[29];A[14];H[121] |  | Night (morning) urine |  | Albumin/Creatinine [Mass Ratio] in Urine |
| 4034 | nu-albkre |  |  | 2493 | 1336 | 85% | name+values | 64.54 | [0.4, 0.5, 0.7, 0.9, 1.2, 1.7, 2.8, 6.2, 19] | AF[,3] AM[,3] | N[1267];A[8];H[248] |  | Night (morning) urine |  | Albumin/Creatinine [Mass Ratio] in Urine |
| 4035 | nu-albkrea | mg/mmol | mg/mmol | 20992 | 10617 | 44% | name+unit+values | 0 | [0.3, 0.4, 0.6, 0.8, 1.2, 1.9, 3.3, 7.2, 23] | AF[,3.33] AM[,2.66] MF[,3.33] MM[,2.61] | N[3565];A[967];H[5751] |  | Night (morning) urine |  | Albumin/Creatinine [Mass Ratio] in Urine |
| 4036 | nu-albkrea |  |  | 26250 | 10809 | 56% | name | 100 |  | AF[,3.31] AM[,2.68] MM[,2.94] | N[4701];A[12];H[55] |  | Night (morning) urine |  | Albumin/Creatinine [Mass Ratio] in Urine |
| 4037 | u-alb/kre | g/mol | g/mol | 142 | 67 | 3% | name+unit+values | 0 | [1.8, 3.1, 3.9, 5.3, 8.2, 16.5, 32.9, 51.6, 138.7] |  | A[114] |  | Urine |  | Albumin/Creatinine [Mass Ratio] in Urine |
| 4038 | u-alb/kre | mg/mmol | mg/mmol | 2590 | 1380 | 50% | name+unit+values | 0 | [0.3, 0.4, 0.6, 0.8, 1.2, 2, 4, 8.9, 29.1] | AF[0,3.13] AM[0,2.93] | N[261];A[906];L[10] |  | Urine |  | Albumin/Creatinine [Mass Ratio] in Urine |
| 4039 | u-alb/kre |  |  | 2487 | 1352 | 48% | name | 96.82 |  | AF[0,3] AM[0,3] | N[131];A[29] |  | Urine |  | Albumin/Creatinine [Mass Ratio] in Urine |
| 4040 | u-alb/krea | g/mol | g/mol | 49 | 23 | 3% | name+unit | 0 |  |  | A[40] |  | Urine |  | Albumin/Creatinine [Mass Ratio] in Urine |
| 4041 | u-alb/krea | mg/mmol | mg/mmol | 879 | 488 | 51% | name+unit+values | 0 | [0.3, 0.4, 0.5, 0.7, 1.1, 1.9, 2.8, 5.6, 14.8] | AM[0,2.5] | N[16];A[265] |  | Urine |  | Albumin/Creatinine [Mass Ratio] in Urine |
| 4042 | u-alb/krea |  |  | 812 | 522 | 47% | name | 100 |  | AF[0,3.5] AM[0,2.5] | N[21] |  | Urine |  | Albumin/Creatinine [Mass Ratio] in Urine |
| 4043 | u-albkre | mg/mmol | mg/mmol | 328695 | 101566 | 59% | name+unit+values | 0.23 | [0.3, 0.5, 0.7, 1, 1.6, 2.7, 5.5, 13.5, 49.7] | AF[0,3.15] AM[0,2.75] MF[0,3.01] MM[0,2.81] | N[56186];A[90988];H[36846] | U -Albumiinin ja kreatiniinin suhde | Urine |  | Albumin/Creatinine [Mass Ratio] in Urine |
| 4044 | u-albkre |  |  | 224218 | 86223 | 41% | name | 100 |  | AF[0,3.05] AM[0,2.86] MF[0,3.14] MM[0,2.89] | N[40212];A[688];H[51] | U -Albumiinin ja kreatiniinin suhde | Urine |  | Albumin/Creatinine [Mass Ratio] in Urine |
| 4045 | u-albkrea | mg/mmol | mg/mmol | 10666 | 5842 | 41% | name+unit+values | 0 | [0.3, 0.4, 0.6, 0.7, 1, 1.3, 1.8, 3, 9.1] | AF[,3.5] AM[,2.5] MF[,3.5] MM[,2.5] | N[89];A[1759];H[349] |  | Urine |  | Albumin/Creatinine [Mass Ratio] in Urine |
| 4046 | u-albkrea |  |  | 15520 | 7699 | 59% | name+values | 73.85 | [0.4, 0.7, 1.1, 2, 3.5, 5, 7.9, 14.5, 37.6] | AF[,3.49] AM[,2.51] | N[290];A[1698];H[628] |  | Urine |  | Albumin/Creatinine [Mass Ratio] in Urine |
| 4047 | u-albkres | mg/mmol | mg/mmol | 10 | 9 | 48% | name+unit | 0 |  |  |  |  | Urine |  | Albumin/Creatinine [Mass Ratio] in Urine |
| 4048 | u-albkres |  |  | 11 | 10 | 52% | name | 100 |  |  |  |  | Urine |  | Albumin/Creatinine [Mass Ratio] in Urine |
| 4049 | u-cakre |  |  | 107 | 21 | 100% | name | 48.6 |  |  |  |  | Urine |  | Calcium/Creatinine [Mass Ratio] in Urine |
| 4050 | u-makrof | u/field | u/field | 130 | 113 | 58% | name+unit+values | 6.92 | [0, 1, 1, 1, 1, 1, 1, 1, 2] |  |  |  | Urine |  | Macrophages [#/area] in Urine sediment by Light microscopy |
| 4051 | u-makrof |  |  | 96 | 74 | 42% | name | 88.54 |  |  |  |  | Urine |  | Macrophages [#/area] in Urine sediment by Light microscopy |
| 4052 | u-nakre |  |  | 11 | 6 | 100% | name | 100 |  |  |  |  | Urine |  | Sodium/Creatinine [Molar ratio] in Urine |
| 4053 | u-pikre |  |  | 41 | 11 | 100% | name | 56.1 |  |  |  |  | Urine |  | Phosphate/Creatinine [Molar ratio] in Urine |
| 4054 | u-prokre | g/mol | g/mol | 1078 | 237 | 26% | name+unit+values | 0.37 | [5, 7, 9, 11, 14, 19, 26.7, 48.1, 143] | AF[0,20] AM[0,20] | N[98];A[181];H[142] | U -Proteiinin ja kreatiniinin suhde | Urine |  | Protein/Creatinine [Mass Ratio] in Urine |
| 4055 | u-prokre | mg/mmol | mg/mmol | 2295 | 652 | 56% | name+unit+values | 0 | [9, 12, 15, 18, 25, 36, 64, 185, 758] |  | N[686];A[433];H[923] | U -Proteiinin ja kreatiniinin suhde | Urine |  | Protein/Creatinine [Mass Ratio] in Urine |
| 4056 | u-prokre |  |  | 703 | 254 | 17% | name | 100 |  |  | N[117];A[56] | U -Proteiinin ja kreatiniinin suhde | Urine |  | Protein/Creatinine [Mass Ratio] in Urine |
| 4057 | u-sakkaa |  |  | 49 | 45 | 72% | name | 100 |  |  |  |  | Urine |  | Sugar [Presence] in Urine |

