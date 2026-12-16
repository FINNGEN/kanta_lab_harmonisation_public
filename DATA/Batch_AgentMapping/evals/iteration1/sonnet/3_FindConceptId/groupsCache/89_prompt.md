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
Here is group 89.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 37020445 | Astrovirus RNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 1.000 | 10,360 |
| 647461 | Rotavirus RNA [Presence] in Stool by NAA with probe detection | LOINC | FALSE |  | 1.000 | 0 |
| 3008909 | Norovirus RNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 1.000 | 87,530 |
| 3037875 | Bordetella parapertussis DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 1.000 | 49,960 |
| 3012477 | Bordetella pertussis DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 1.000 | 171,820 |
| 3028372 | Borrelia burgdorferi DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 1.000 | 12,120 |
| 3006093 | Chlamydia trachomatis DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 1.000 | 1,446,550 |
| 3024950 | Chlamydia trachomatis DNA [Presence] in Urine by NAA with probe detection | LOINC | TRUE |  | 1.000 | 730,630 |
| 42868766 | Dientamoeba fragilis DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 1.000 | 1,340 |
| 37020300 | Entamoeba histolytica DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 1.000 | 0 |
| 37020937 | Giardia lamblia DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 1.000 | 0 |
| 40765161 | Human bocavirus DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 1.000 | 59,790 |
| 3041642 | Human coronavirus 229E RNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 1.000 | 714,800 |
| 3040359 | Human coronavirus NL63 RNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 1.000 | 720,260 |
| 3038546 | Human coronavirus OC43 RNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 1.000 | 714,730 |
| 3042596 | Human coronavirus RNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 1.000 | 1,730 |
| 3006695 | Toxoplasma gondii DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 1.000 | 1,890 |
| 36305771 | Cryptosporidium sp DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.992 | 3,220 |
| 37020058 | Rotavirus A RNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.987 | 0 |
| 646724 | Human coronavirus 229E RNA [Presence] in Specimen by NAA with non-probe detection | LOINC | FALSE |  | 0.983 | 0 |
| 645449 | Human coronavirus OC43 RNA [Presence] in Specimen by NAA with non-probe detection | LOINC | FALSE |  | 0.980 | 0 |
| 1175392 | Giardia sp DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.978 | 0 |
| 646769 | Human coronavirus NL63 RNA [Presence] in Specimen by NAA with non-probe detection | LOINC | FALSE |  | 0.977 | 0 |
| 1469897 | Bordetella parapertussis DNA [Presence] in Bronchial specimen by NAA with probe detection | LOINC | TRUE |  | 0.977 | 0 |
| 44816714 | Clostridioides difficile toxin B tcdB gene [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.974 | 303,690 |
| 1469600 | Bordetella pertussis DNA [Presence] in Bronchial specimen by NAA with probe detection | LOINC | TRUE |  | 0.974 | 0 |
| 3009161 | Rotavirus dsRNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.973 | 75,520 |
| 648686 | Borrelia sp DNA [Presence] in Specimen by NAA with probe detection | LOINC | FALSE |  | 0.972 | 0 |
| 21493475 | Entamoeba histolytica DNA [Presence] in Stool by NAA with non-probe detection | LOINC | TRUE |  | 0.971 | 69,620 |
| 1092096 | Chlamydia trachomatis L1 DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.971 | 0 |
| 3966123 | Rotavirus B RNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.971 | 0 |
| 21493476 | Giardia lamblia DNA [Presence] in Stool by NAA with non-probe detection | LOINC | TRUE |  | 0.971 | 69,620 |
| 1469781 | Clostridioides difficile toxin B DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.970 | 0 |
| 3051552 | Clostridioides difficile toxin genes [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.967 | 5,518,630 |
| 3024421 | Chlamydia trachomatis DNA [Presence] in Genital specimen by NAA with probe detection | LOINC | TRUE |  | 0.967 | 70,120 |
| 21493473 | Cryptosporidium sp DNA [Presence] in Stool by NAA with non-probe detection | LOINC | TRUE |  | 0.966 | 69,620 |
| 3965728 | Rotavirus C RNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.963 | 0 |
| 36304464 | Human coronavirus OC43 RNA [Presence] in Upper respiratory specimen by NAA with probe detection | LOINC | TRUE |  | 0.962 | 343,340 |
| 1091709 | Human coronavirus NL63 RNA [Presence] in Bronchial specimen by NAA with probe detection | LOINC | TRUE |  | 0.962 | 0 |
| 1092421 | Human coronavirus OC43 RNA [Presence] in Bronchial specimen by NAA with probe detection | LOINC | TRUE |  | 0.961 | 0 |
| 21493480 | Rotavirus A RNA [Presence] in Stool by NAA with non-probe detection | LOINC | TRUE |  | 0.959 | 159,770 |
| 1092116 | Bacteria DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.959 | 0 |
| 36304601 | Human coronavirus 229E RNA [Presence] in Upper respiratory specimen by NAA with probe detection | LOINC | TRUE |  | 0.958 | 21,030 |
| 1091948 | Chlamydia trachomatis L3 DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.958 | 0 |
| 37019602 | Bordetella parapertussis DNA [Presence] in Upper respiratory specimen by NAA with probe detection | LOINC | TRUE |  | 0.958 | 1,450 |
| 3020115 | Chlamydia trachomatis DNA [Presence] in Urethra by NAA with probe detection | LOINC | TRUE |  | 0.957 | 28,050 |
| 36304548 | Human coronavirus NL63 RNA [Presence] in Upper respiratory specimen by NAA with probe detection | LOINC | TRUE |  | 0.957 | 316,240 |
| 3965970 | Human coronavirus 229E RNA [Presence] in Respiratory system specimen by NAA with probe detection | LOINC | TRUE |  | 0.956 | 0 |
| 3051893 | Chlamydia trachomatis L2 DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.956 | 0 |
| 1259863 | Entamoeba hartmanni DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.954 | 0 |
| 37021179 | Bordetella parapertussis DNA [Presence] in Respiratory system specimen by NAA with probe detection | LOINC | TRUE |  | 0.954 | 0 |
| 3030560 | Chlamydia sp DNA [Presence] in Urine by NAA with probe detection | LOINC | TRUE |  | 0.953 | 367,850 |
| 42869862 | Sapovirus RNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.953 | 87,490 |
| 37020862 | Bordetella pertussis DNA [Presence] in Upper respiratory specimen by NAA with probe detection | LOINC | TRUE |  | 0.952 | 1,440 |
| 1091135 | Borreliella sp DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.952 | 0 |
| 40766162 | Bordetella sp DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.952 | 6,000 |
| 3966673 | Human coronavirus OC43 RNA [Presence] in Respiratory system specimen by NAA with probe detection | LOINC | TRUE |  | 0.952 | 0 |
| 1469830 | Clostridioides difficile toxin A DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.952 | 0 |
| 40763598 | Giardia lamblia DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.951 | 87,490 |
| 3034972 | Bordetella parapertussis DNA [Presence] in Nasopharynx by NAA with probe detection | LOINC | TRUE |  | 0.951 | 996,720 |
| 37020160 | Bordetella pertussis DNA [Presence] in Respiratory system specimen by NAA with probe detection | LOINC | TRUE |  | 0.951 | 0 |
| 36305655 | Human bocavirus DNA [Presence] in Upper respiratory specimen by NAA with probe detection | LOINC | TRUE |  | 0.950 | 19,790 |
| 42868428 | Astrovirus RNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.950 | 87,490 |
| 1469864 | Clostridioides difficile toxin A+B DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.949 | 0 |
| 3965131 | Sapovirus genogroup V RNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.949 | 0 |
| 21493566 | Clostridioides difficile toxin A+B tcdA+tcdB genes [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.949 | 0 |
| 37020278 | Cryptosporidium parvum+hominis DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.948 | 0 |
| 3965395 | Human coronavirus NL63 RNA [Presence] in Respiratory system specimen by NAA with probe detection | LOINC | TRUE |  | 0.948 | 0 |
| 36304988 | Human coronavirus RNA [Presence] in Upper respiratory specimen by NAA with probe detection | LOINC | TRUE |  | 0.947 | 0 |
| 1091933 | Human coronavirus OC43 RNA [Presence] in Nasopharynx by NAA with probe detection | LOINC | TRUE |  | 0.947 | 0 |
| 3034878 | Chlamydia sp DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.946 | 14,480 |
| 36305656 | Human coronavirus NL63 RNA [Presence] in Lower respiratory specimen by NAA with probe detection | LOINC | TRUE |  | 0.946 | 0 |
| 1091333 | Human coronavirus RNA [Presence] in Bronchial specimen by NAA with probe detection | LOINC | TRUE |  | 0.946 | 0 |
| 1091866 | Human coronavirus NL63 RNA [Presence] in Nasopharynx by NAA with probe detection | LOINC | TRUE |  | 0.946 | 0 |
| 1091764 | Bordetella parapertussis DNA [Presence] in Lower respiratory specimen by NAA with probe detection | LOINC | TRUE |  | 0.945 | 0 |
| 36304330 | Human coronavirus 229E RNA [Presence] in Lower respiratory specimen by NAA with probe detection | LOINC | TRUE |  | 0.944 | 2,720 |
| 3004275 | Chlamydia trachomatis DNA [Presence] in Conjunctival specimen by NAA with probe detection | LOINC | TRUE |  | 0.944 | 0 |
| 3966743 | Escherichia coli enteroinvasive DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.944 | 0 |
| 36659767 | Bordetella pertussis DNA [Presence] in Lower respiratory specimen by NAA with probe detection | LOINC | TRUE |  | 0.944 | 0 |
| 1259851 | Entamoeba coli DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.944 | 0 |
| 40765591 | Rotavirus RNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.944 | 88,320 |
| 3036500 | Entamoeba histolytica DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.943 | 57,840 |
| 37021002 | Bordetella parapertussis DNA [Presence] in Throat by NAA with probe detection | LOINC | TRUE |  | 0.943 | 0 |
| 3047117 | Bordetella pertussis DNA [Presence] in Nasopharynx by NAA with probe detection | LOINC | TRUE |  | 0.942 | 691,100 |
| 36204249 | Human bocavirus DNA [Presence] in Tissue by NAA with probe detection | LOINC | TRUE |  | 0.941 | 0 |
| 36304961 | Human coronavirus OC43 RNA [Presence] in Lower respiratory specimen by NAA with probe detection | LOINC | TRUE |  | 0.941 | 2,720 |
| 36660329 | Human coronavirus NL63 RNA [Presence] in Lower respiratory specimen by NAA with non-probe detection | LOINC | TRUE |  | 0.941 | 0 |
| 36660364 | Human coronavirus OC43 RNA [Presence] in Lower respiratory specimen by NAA with non-probe detection | LOINC | TRUE |  | 0.940 | 3,100 |
| 40758035 | Norovirus genogroup I RNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.939 | 10,430 |
| 40759867 | Norovirus RNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.939 | 4,160 |
| 36660491 | Human coronavirus 229E RNA [Presence] in Lower respiratory specimen by NAA with non-probe detection | LOINC | TRUE |  | 0.939 | 0 |
| 37020168 | Bordetella pertussis DNA [Presence] in Throat by NAA with probe detection | LOINC | TRUE |  | 0.938 | 0 |
| 3045281 | Chlamydia trachomatis+Neisseria gonorrhoeae DNA [Presence] in Urine by NAA with probe detection | LOINC | TRUE |  | 0.937 | 48,860 |
| 42869457 | Rotavirus RNA [Identifier] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.937 | 3,530 |
| 40758036 | Norovirus genogroup II RNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.937 | 10,430 |
| 1091444 | Human coronavirus 229E RNA [Presence] in Specimen | LOINC | TRUE |  | 0.937 | 0 |
| 1469496 | Human bocavirus DNA [Presence] in Sputum by NAA with probe detection | LOINC | TRUE |  | 0.937 | 0 |
| 1259587 | Human bocavirus DNA [Presence] in Upper respiratory specimen by NAA with non-probe detection | LOINC | TRUE |  | 0.936 | 0 |
| 1092055 | Human bocavirus DNA [Presence] in Nasopharynx by NAA with probe detection | LOINC | TRUE |  | 0.936 | 0 |
| 21493564 | Giardia lamblia 18S rRNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.936 | 28,780 |
| 3029123 | Cryptosporidium parvum DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.935 | 1,890 |
| 21493148 | Human coronavirus OC43 RNA [Presence] in Nasopharynx by NAA with non-probe detection | LOINC | TRUE |  | 0.934 | 110,260 |
| 36303776 | Human bocavirus DNA [Presence] in Lower respiratory specimen by NAA with probe detection | LOINC | TRUE |  | 0.934 | 0 |
| 40763599 | Cryptosporidium sp DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.934 | 87,490 |
| 36305615 | Human coronavirus NL63 RNA [Presence] in Aspirate by NAA with probe detection | LOINC | TRUE |  | 0.934 | 0 |
| 36303607 | Human coronavirus 229E RNA [Presence] in Aspirate by NAA with probe detection | LOINC | TRUE |  | 0.933 | 0 |
| 36305280 | Toxoplasma gondii DNA [Presence] in Tissue by NAA with probe detection | LOINC | TRUE |  | 0.932 | 0 |
| 3044820 | Borrelia burgdorferi DNA [Presence] in Blood by NAA with probe detection | LOINC | TRUE |  | 0.932 | 9,770 |
| 37019702 | Norovirus genogroup I+II RNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.932 | 0 |
| 40765160 | Human coronavirus HKU1 RNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.931 | 720,310 |
| 3020200 | Chlamydia trachomatis DNA [Presence] in Cervix by NAA with probe detection | LOINC | TRUE |  | 0.931 | 206,130 |
| 36303355 | Human coronavirus RNA [Presence] in Lower respiratory specimen by NAA with probe detection | LOINC | TRUE |  | 0.930 | 0 |
| 37020776 | Human coronavirus 229E+NL63 RNA [Presence] in Respiratory system specimen by NAA with probe detection | LOINC | TRUE |  | 0.930 | 0 |
| 3964934 | Sapovirus genogroups I+II+IV RNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.930 | 0 |
| 36204411 | Rotavirus A RNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.929 | 10,360 |
| 21493563 | Entamoeba histolytica 18S rRNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.929 | 28,780 |
| 36304729 | Human coronavirus OC43 RNA [Presence] in Aspirate by NAA with probe detection | LOINC | TRUE |  | 0.928 | 0 |
| 3049703 | Chlamydia trachomatis DNA [Identifier] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.928 | 2,700 |
| 21493147 | Human coronavirus 229E RNA [Presence] in Nasopharynx by NAA with non-probe detection | LOINC | TRUE |  | 0.928 | 388,100 |
| 21493331 | Human coronavirus NL63 RNA [Presence] in Nasopharynx by NAA with non-probe detection | LOINC | TRUE |  | 0.928 | 110,260 |
| 3009162 | Toxoplasma gondii DNA [Presence] in Blood by NAA with probe detection | LOINC | TRUE |  | 0.927 | 0 |
| 3031356 | Chlamydia trachomatis rRNA [Presence] in Urine by NAA with probe detection | LOINC | TRUE |  | 0.927 | 304,060 |
| 1469633 | Shigella species+EIEC DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.926 | 0 |
| 40763328 | Rotavirus RNA [Presence] in Isolate by NAA with probe detection | LOINC | TRUE |  | 0.925 | 1,370 |
| 3036736 | Chlamydia trachomatis+Neisseria gonorrhoeae DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.925 | 32,420 |
| 21493465 | Clostridioides difficile toxin A+B tcdA+tcdB genes [Presence] in Stool by NAA with non-probe detection | LOINC | TRUE |  | 0.924 | 41,580 |
| 3042208 | Human coronavirus RNA [Identifier] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.923 | 31,410 |
| 37020957 | Sapovirus genogroups I+II+IV+V RNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.923 | 0 |
| 3966351 | Clostridioides difficile DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.922 | 0 |
| 1176001 | Norovirus RNA [Presence] in Vomitus by NAA with probe detection | LOINC | TRUE |  | 0.922 | 0 |
| 37021050 | Human coronavirus RNA [Presence] in Lower respiratory specimen by NAA with non-probe detection | LOINC | TRUE |  | 0.922 | 7,490 |
| 40763320 | Human coronavirus RNA [Presence] in Serum or Plasma by NAA with probe detection | LOINC | TRUE |  | 0.922 | 0 |
| 3023352 | Astrovirus RNA [Presence] in Serum by NAA with probe detection | LOINC | TRUE |  | 0.920 | 0 |
| 37020039 | Entamoeba histolytica DNA [Presence] in Aspirate by NAA with probe detection | LOINC | TRUE |  | 0.920 | 0 |
| 40763482 | Norovirus RNA [Presence] in Isolate by NAA with probe detection | LOINC | TRUE |  | 0.919 | 0 |
| 21493479 | Norovirus genogroup I+II RNA [Presence] in Stool by NAA with non-probe detection | LOINC | TRUE |  | 0.919 | 69,620 |
| 46234881 | Bacterial 16S rRNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.918 | 10,260 |
| 3035492 | Borrelia burgdorferi DNA [Presence] in Tissue by NAA with probe detection | LOINC | TRUE |  | 0.916 | 0 |
| 3965569 | Toxoplasma gondii DNA [Presence] in Plasma by NAA with probe detection | LOINC | TRUE |  | 0.914 | 0 |
| 648905 | Toxoplasma gondii DNA [Presence] in Urine by NAA with probe detection | LOINC | FALSE |  | 0.911 | 0 |
| 1091185 | Human bocavirus 1+2+3+4 DNA [Presence] in Bronchial specimen by NAA with probe detection | LOINC | TRUE |  | 0.911 | 0 |
| 3033989 | Chlamydia sp DNA [Presence] in Urethra by NAA with probe detection | LOINC | TRUE |  | 0.911 | 0 |
| 21493481 | Sapovirus genogroups I+II+IV+V RNA [Presence] in Stool by NAA with non-probe detection | LOINC | TRUE |  | 0.910 | 69,620 |
| 37021321 | Human bocavirus 1+2+3 DNA [Presence] in Respiratory system specimen by NAA with probe detection | LOINC | TRUE |  | 0.910 | 0 |
| 36031318 | Borrelia sp DNA [Presence] in Blood by NAA with probe detection | LOINC | TRUE |  | 0.909 | 1,410 |
| 1616599 | Cyclospora cayetanensis DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.908 | 0 |
| 3000499 | Borrelia burgdorferi DNA [Presence] in Urine by NAA with probe detection | LOINC | TRUE |  | 0.908 | 0 |
| 3032744 | Toxoplasma gondii DNA [#/volume] in Specimen by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.906 | 7,990 |
| 3030429 | Borrelia sp DNA [Identifier] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.906 | 1,670 |
| 40760553 | Toxoplasma gondii DNA [Presence] in Body fluid by NAA with probe detection | LOINC | TRUE |  | 0.906 | 0 |
| 3043533 | Chlamydia trachomatis DNA [Presence] in Vaginal fluid by NAA with probe detection | LOINC | TRUE |  | 0.905 | 148,510 |
| 3037610 | Borrelia burgdorferi DNA [Presence] in Body fluid by NAA with probe detection | LOINC | TRUE |  | 0.905 | 3,090 |
| 3966163 | Shigella sp DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.905 | 0 |
| 3029113 | Borrelia burgdorferi DNA [Presence] in Tick by NAA with probe detection | LOINC | TRUE |  | 0.905 | 2,730 |
| 1616308 | Escherichia coli enteropathogenic DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.901 | 0 |
| 3034322 | Cryptosporidium hominis DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.900 | 0 |
| 36305591 | Cryptosporidium sp DNA [Presence] in Tissue by NAA with probe detection | LOINC | TRUE |  | 0.900 | 0 |
| 21493478 | Astrovirus subtypes 1-8 RNA [Presence] in Stool by NAA with non-probe detection | LOINC | TRUE |  | 0.900 | 69,620 |
| 1092029 | Giardia lamblia DNA [Presence] in Stool | LOINC | TRUE |  | 0.897 | 0 |
| 1469822 | Escherichia coli shiga-like toxin DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.894 | 0 |
| 3041890 | Norovirus RNA [Presence] in Specimen by Probe | LOINC | TRUE |  | 0.894 | 0 |
| 37019786 | Giardia sp DNA [Presence] in Duodenal fluid by NAA with probe detection | LOINC | TRUE |  | 0.893 | 0 |
| 21492666 | Norovirus genogroup I+II orf1-orf2 junction region [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.892 | 7,540 |
| 21493474 | Cyclospora cayetanensis DNA [Presence] in Stool by NAA with non-probe detection | LOINC | TRUE |  | 0.890 | 69,620 |
| 36304443 | Parechovirus RNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.890 | 0 |
| 36305234 | Toxoplasma gondii DNA [Presence] in Placenta by NAA with probe detection | LOINC | TRUE |  | 0.889 | 0 |
| 1091403 | Cryptosporidium sp DNA [Presence] in Stool | LOINC | TRUE |  | 0.889 | 0 |
| 1092180 | Entamoeba histolytica DNA [Presence] in Stool | LOINC | TRUE |  | 0.889 | 0 |
| 1616730 | Entamoeba moshkovskii DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.887 | 0 |
| 36304170 | Clostridioides difficile BI-NAP1-027 strain DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.886 | 154,290 |
| 42868763 | Blastocystis hominis DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.883 | 0 |
| 40764128 | Clostridioides difficile DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.880 | 13,720 |
| 1175348 | Hepatitis A virus RNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.879 | 0 |
| 1616645 | Escherichia coli enteroaggregative DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.878 | 0 |
| 1617228 | Escherichia coli enterotoxigenic DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.876 | 0 |
| 1092075 | Human bocavirus 1+2+3+4 DNA [Presence] in Bronchoalveolar lavage by NAA with probe detection | LOINC | TRUE |  | 0.875 | 0 |
| 42868716 | Shigella species+EIEC invasion plasmid antigen H ipaH gene [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.875 | 53,660 |
| 36304262 | Toxoplasma gondii DNA [Presence] in Bone marrow by NAA with probe detection | LOINC | TRUE |  | 0.873 | 0 |
| 3024209 | Toxoplasma gondii DNA [Presence] in Amniotic fluid by NAA with probe detection | LOINC | TRUE |  | 0.873 | 0 |
| 1175359 | Enterovirus RNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.871 | 0 |
| 40764159 | Escherichia coli DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.869 | 231,800 |
| 1091951 | Staphylococcus sp DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.868 | 0 |
| 3003396 | Base excess in Arterial blood by calculation | LOINC | TRUE | mmol/L | 0.866 | 25,185,360 |
| 42868767 | Plesiomonas shigelloides DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.865 | 80,210 |
| 43055555 | Base excess.100% oxygenated [Moles/volume] standard in Arterial blood by calculation | LOINC | TRUE | mmol/L | 0.865 | 0 |
| 3035833 | XXX microorganism DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.865 | 765,270 |
| 3048762 | Shigella sp DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.860 | 87,540 |
| 40764165 | Staphylococcus aureus DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.859 | 28,060 |
| 36305477 | Microsporidia DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.858 | 0 |
| 1092209 | Streptococcus sp DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.855 | 0 |
| 1469649 | Campylobacter sp DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.855 | 0 |
| 37020818 | Yersinia enterocolitica DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.852 | 10,630 |
| 3966671 | Aeromonas sp DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.852 | 0 |
| 3028815 | Burkholderia sp DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.851 | 0 |
| 3021421 | Base excess standard in Arterial blood by calculation | LOINC | TRUE | mmol/L | 0.851 | 142,410 |
| 40764162 | Pseudomonas aeruginosa DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.847 | 17,060 |
| 1091527 | Aerococcus urinae DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.847 | 0 |
| 1616933 | Salmonella sp DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.846 | 0 |
| 3965358 | Campylobacter coli DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.845 | 0 |
| 3023548 | Base deficit in Arterial blood | LOINC | TRUE | mmol/L | 0.825 | 3,191,980 |
| 43055557 | Base excess.100% oxygenated [Moles/volume] standard in Venous blood by calculation | LOINC | TRUE | mmol/L | 0.807 | 0 |
| 43055554 | Base excess.100% oxygenated [Moles/volume] standard in Capillary blood by calculation | LOINC | TRUE | mmol/L | 0.804 | 0 |
| 4030916 | Base excess | SNOMED | TRUE |  | 0.796 | 0 |
| 3004959 | Base excess in Arterial cord blood by calculation | LOINC | TRUE | mmol/L | 0.794 | 378,200 |
| 3027215 | Base excess standard in Venous blood by calculation | LOINC | TRUE | mmol/L | 0.792 | 24,690 |
| 3012501 | Base excess in Blood by calculation | LOINC | TRUE | mmol/L | 0.791 | 2,510,070 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2478 | -baktnho |  |  | 16157 | 9729 | 100% | name | 100 |  |  | N[3939];A[2355];AA[24] | -Bakteeri, nukleiinihappo (kval) |  |  | Bacteria [Presence] in Specimen by NAA with probe detection |
| 2479 | -bokanho |  |  | 13458 | 8002 | 100% | name | 100 |  |  | N[796];A[36] | -Bokavirus, nukleiinihappo (kval) |  |  | Human bocavirus DNA [Presence] in Specimen by NAA with probe detection |
| 2480 | -bopenho |  |  | 13165 | 9384 | 100% | name | 100 |  |  | N[194];A[36] | -Bordetella pertussis, nukleiinihappo (kval) |  |  | Bordetella pertussis DNA [Presence] in Specimen by NAA with probe detection |
| 2481 | -boppnho |  |  | 3772 | 2551 | 100% | name | 100 |  |  | N[69] |  |  |  | Bordetella parapertussis DNA [Presence] in Specimen by NAA with probe detection |
| 2482 | -borrnho |  |  | 1871 | 1732 | 100% | name | 100 |  |  | N[207];A[39];AA[7] | -Borrelia, nukleiinihappo (kval) |  |  | Borrelia burgdorferi DNA [Presence] in Specimen by NAA with probe detection |
| 2483 | -chtrnho |  |  | 102786 | 43337 | 100% | name | 100 |  |  | N[27361];A[1489] | -Chlamydia trachomatis, nukleiinihappo (kval) |  |  | Chlamydia trachomatis DNA [Presence] in Specimen by NAA with probe detection |
| 2484 | -koronho |  |  | 9912 | 6346 | 100% | name | 100 |  |  | N[942];A[58] | -Humaani koronavirus (muu kuin SARS-koronavirus-2), nukleiinihappo (kval) |  |  | Human coronavirus RNA [Presence] in Specimen by NAA with probe detection |
| 2485 | -toxonho |  |  | 1275 | 659 | 100% | name | 100 |  |  | N[136] | -Toxoplasma, nukleiinihappo (kval) |  |  | Toxoplasma gondii DNA [Presence] in Specimen by NAA with probe detection |
| 2486 | ab-vkteho |  |  | 57639 | 8569 | 100% | name | 100 |  |  |  |  | Arterial blood |  | Base excess [Moles/volume] in Arterial blood |
| 2487 | f-astronho |  |  | 2770 | 1977 | 100% | name | 100 |  |  | N[37];A[11] |  | Feces |  | Astrovirus RNA [Presence] in Stool by NAA with probe detection |
| 2488 | f-baktnho |  |  | 19535 | 15006 | 100% | name | 100 |  |  | N[1161];A[367] |  | Feces |  | Bacteria [Presence] in Stool by NAA with probe detection |
| 2489 | f-cldtnho |  |  | 58410 | 34926 | 100% | name | 100 |  |  | N[8027];A[3482] | F -Clostridium difficile, toksiinigeeni, nukleiinihappo (kval); F -Clostridioides difficile, nukleiinihappo (kval) | Feces |  | Clostridioides difficile toxin B gene [Presence] in Stool by NAA with probe detection |
| 2490 | f-crypnho |  |  | 4358 | 3530 | 100% | name | 100 |  |  | N[109];A[39] |  | Feces |  | Cryptosporidium DNA [Presence] in Stool by NAA with probe detection |
| 2491 | f-diennho |  |  | 1880 | 1526 | 100% | name | 100 |  |  | N[29];A[96] |  | Feces |  | Dientamoeba fragilis DNA [Presence] in Stool by NAA with probe detection |
| 2492 | f-ehisnho |  |  | 2519 | 2053 | 100% | name | 100 |  |  | N[61] |  | Feces |  | Entamoeba histolytica DNA [Presence] in Stool by NAA with probe detection |
| 2493 | f-giarnho |  |  | 4304 | 3484 | 100% | name | 100 |  |  | N[112];A[15] |  | Feces |  | Giardia lamblia DNA [Presence] in Stool by NAA with probe detection |
| 2494 | f-noronho |  |  | 18665 | 14272 | 100% | name | 100 |  |  | N[2265];A[1350] | F -Norovirus, nukleiinihappo (kval) | Feces |  | Norovirus RNA [Presence] in Stool by NAA with probe detection |
| 2495 | f-rotanho |  |  | 5610 | 4069 | 100% | name | 100 |  |  | N[68];A[48] | F -Rotavirus, nukleiinihappo (kval) | Feces |  | Rotavirus RNA [Presence] in Stool by NAA with probe detection |
| 2496 | f-saponho |  |  | 5558 | 4026 | 100% | name | 100 |  |  | N[67];A[43] | F -Sapovirus, nukleiinihappo (kval) | Feces |  | Sapovirus RNA [Presence] in Stool by NAA with probe detection |
| 2497 | kv229enho |  |  | 6137 | 3780 | 100% | name | 100 |  |  | A[33] |  |  |  | Human coronavirus 229E RNA [Presence] in Specimen by NAA with probe detection |
| 2498 | kvnl63nho |  |  | 6136 | 3780 | 100% | name | 100 |  |  | A[11] |  |  |  | Human coronavirus NL63 RNA [Presence] in Specimen by NAA with probe detection |
| 2499 | kvoc43nho |  |  | 6138 | 3780 | 100% | name | 100 |  |  | A[29] |  |  |  | Human coronavirus OC43 RNA [Presence] in Specimen by NAA with probe detection |
| 2500 | sh/eiecnho |  |  | 8409 | 5946 | 100% | name | 100 |  |  | N[247] |  |  |  | Shigella+Escherichia coli enteroinvasive DNA [Presence] in Stool by NAA with probe detection |
| 2501 | u-chtrnho |  |  | 159031 | 67952 | 100% | name | 100 |  |  | N[23580];A[2873];AA[15] | U -Chlamydia trachomatis, nukleiinihappo (kval) | Urine |  | Chlamydia trachomatis DNA [Presence] in Urine by NAA with probe detection |

