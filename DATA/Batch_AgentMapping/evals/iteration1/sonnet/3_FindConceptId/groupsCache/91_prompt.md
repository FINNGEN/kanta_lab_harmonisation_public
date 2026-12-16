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
Here is group 91.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3031478 | Chlamydophila pneumoniae DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 1.000 | 170,410 |
| 3966351 | Clostridioides difficile DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 1.000 | 0 |
| 3016881 | Enterovirus RNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 1.000 | 28,480 |
| 40764127 | Haemophilus influenzae DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 1.000 | 10,140 |
| 3042194 | Human metapneumovirus RNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 1.000 | 330,480 |
| 3020565 | Legionella pneumophila DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 1.000 | 214,260 |
| 3014162 | Mycobacterium tuberculosis DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 1.000 | 32,500 |
| 3002482 | Mycoplasma pneumoniae DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 1.000 | 170,740 |
| 3011371 | Neisseria gonorrhoeae DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 1.000 | 565,760 |
| 3003510 | Neisseria gonorrhoeae DNA [Presence] in Urine by NAA with probe detection | LOINC | TRUE |  | 1.000 | 1,186,050 |
| 42868767 | Plesiomonas shigelloides DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 1.000 | 80,210 |
| 3009595 | Pneumocystis jirovecii DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 1.000 | 53,860 |
| 3005156 | Respiratory syncytial virus A RNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 1.000 | 59,790 |
| 3044254 | Respiratory syncytial virus RNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 1.000 | 666,060 |
| 3000108 | Respiratory syncytial virus B RNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 1.000 | 59,780 |
| 706170 | SARS-CoV-2 (COVID-19) RNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 1.000 | 4,132,310 |
| 3032699 | Streptococcus pneumoniae DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 1.000 | 3,640 |
| 3029511 | Human papilloma virus DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.990 | 170,440 |
| 40770421 | Human metapneumovirus A RNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.988 | 0 |
| 3024270 | Haemophilus influenzae A DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.988 | 1,110 |
| 1092209 | Streptococcus sp DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.988 | 0 |
| 1469649 | Campylobacter sp DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.987 | 0 |
| 1616933 | Salmonella sp DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.985 | 0 |
| 648164 | Haemophilus influenzae E DNA [Presence] in Specimen by NAA with probe detection | LOINC | FALSE |  | 0.982 | 0 |
| 3966625 | Legionella sp DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.981 | 0 |
| 649183 | Haemophilus influenzae F DNA [Presence] in Specimen by NAA with probe detection | LOINC | FALSE |  | 0.980 | 0 |
| 645732 | Haemophilus influenzae D DNA [Presence] in Specimen by NAA with probe detection | LOINC | FALSE |  | 0.980 | 0 |
| 37020818 | Yersinia enterocolitica DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.977 | 10,630 |
| 647029 | Human metapneumovirus RNA [Presence] in Specimen by NAA with non-probe detection | LOINC | FALSE |  | 0.974 | 0 |
| 646649 | Chlamydophila pneumoniae DNA [Presence] in Specimen by NAA with non-probe detection | LOINC | FALSE |  | 0.973 | 0 |
| 40770422 | Human metapneumovirus B RNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.972 | 0 |
| 3050361 | Neisseria gonorrhoeae DNA [Presence] in Genital specimen by NAA with probe detection | LOINC | TRUE |  | 0.972 | 50,650 |
| 1092373 | Respiratory syncytial virus B RNA [Presence] in Bronchial specimen by NAA with probe detection | LOINC | TRUE |  | 0.972 | 0 |
| 3048086 | Mycobacterium tuberculosis complex DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.972 | 38,380 |
| 647393 | Mycoplasma pneumoniae DNA [Presence] in Specimen by NAA with non-probe detection | LOINC | FALSE |  | 0.972 | 0 |
| 648689 | Respiratory syncytial virus RNA [Presence] in Specimen by NAA with non-probe detection | LOINC | FALSE |  | 0.970 | 0 |
| 3024794 | Haemophilus influenzae B DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.970 | 13,600 |
| 1002451 | Enterovirus RNA [Presence] in Specimen by NAA with non-probe detection | LOINC | TRUE |  | 0.969 | 0 |
| 21493466 | Plesiomonas shigelloides DNA [Presence] in Stool by NAA with non-probe detection | LOINC | TRUE |  | 0.969 | 69,620 |
| 3966289 | Campylobacter jejuni DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.967 | 0 |
| 1469765 | Mycoplasma pneumoniae DNA [Presence] in Bronchial specimen by NAA with probe detection | LOINC | TRUE |  | 0.967 | 0 |
| 3965358 | Campylobacter coli DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.966 | 0 |
| 37021152 | Respiratory syncytial virus RNA [Presence] in Respiratory system specimen by NAA with probe detection | LOINC | TRUE |  | 0.966 | 1,529,540 |
| 3966646 | Respiratory syncytial virus B RNA [Presence] in Respiratory system specimen by NAA with probe detection | LOINC | TRUE |  | 0.965 | 0 |
| 3965617 | Respiratory syncytial virus A RNA [Presence] in Respiratory system specimen by NAA with probe detection | LOINC | TRUE |  | 0.965 | 0 |
| 36304133 | Respiratory syncytial virus B RNA [Presence] in Lower respiratory specimen by NAA with probe detection | LOINC | TRUE |  | 0.963 | 0 |
| 1469830 | Clostridioides difficile toxin A DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.963 | 0 |
| 1469884 | Haemophilus influenzae DNA [Presence] in Bronchial specimen by NAA with probe detection | LOINC | TRUE |  | 0.962 | 0 |
| 37019752 | Respiratory syncytial virus B RNA [Presence] in Upper respiratory specimen by NAA with probe detection | LOINC | TRUE |  | 0.962 | 19,790 |
| 1091042 | Respiratory syncytial virus RNA [Presence] in Bronchial specimen by NAA with probe detection | LOINC | TRUE |  | 0.962 | 0 |
| 36203323 | Respiratory syncytial virus RNA [Presence] in Upper respiratory specimen by NAA with probe detection | LOINC | TRUE |  | 0.962 | 263,600 |
| 649402 | SARS-CoV-2 (COVID-19) RNA [Presence] in Specimen by NAA with non-probe detection | LOINC | FALSE |  | 0.962 | 0 |
| 1091048 | Respiratory syncytial virus A RNA [Presence] in Bronchial specimen by NAA with probe detection | LOINC | TRUE |  | 0.961 | 0 |
| 37020392 | Chlamydophila pneumoniae DNA [Presence] in Upper respiratory specimen by NAA with probe detection | LOINC | TRUE |  | 0.960 | 16,990 |
| 37019690 | Mycoplasma pneumoniae DNA [Presence] in Upper respiratory specimen by NAA with probe detection | LOINC | TRUE |  | 0.960 | 16,980 |
| 36304237 | Mycoplasma pneumoniae DNA [Presence] in Lower respiratory specimen by NAA with probe detection | LOINC | TRUE |  | 0.959 | 0 |
| 1469781 | Clostridioides difficile toxin B DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.959 | 0 |
| 37020808 | Human metapneumovirus RNA [Presence] in Respiratory system specimen by NAA with probe detection | LOINC | TRUE |  | 0.959 | 0 |
| 37019510 | Respiratory syncytial virus A RNA [Presence] in Upper respiratory specimen by NAA with probe detection | LOINC | TRUE |  | 0.959 | 0 |
| 3028048 | Mycobacterium tuberculosis DNA [Presence] in Bronchial specimen by NAA with probe detection | LOINC | TRUE |  | 0.959 | 1,200 |
| 3000866 | Neisseria gonorrhoeae DNA [Presence] in Urethra by NAA with probe detection | LOINC | TRUE |  | 0.959 | 42,370 |
| 37019579 | Human papilloma virus DNA [Presence] in Genital specimen by NAA with probe detection | LOINC | TRUE |  | 0.958 | 0 |
| 1469864 | Clostridioides difficile toxin A+B DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.958 | 0 |
| 37020101 | Chlamydophila pneumoniae DNA [Presence] in Respiratory system specimen by NAA with probe detection | LOINC | TRUE |  | 0.957 | 0 |
| 1176171 | Respiratory syncytial virus RNA [Presence] in Lower respiratory specimen by NAA with probe detection | LOINC | TRUE |  | 0.957 | 0 |
| 1469833 | Legionella pneumophila DNA [Presence] in Bronchial specimen by NAA with probe detection | LOINC | TRUE |  | 0.957 | 0 |
| 37020998 | Streptococcus pneumoniae DNA [Presence] in Respiratory system specimen by NAA with probe detection | LOINC | TRUE |  | 0.957 | 0 |
| 1470022 | Streptococcus pneumoniae DNA [Presence] in Bronchial specimen by NAA with probe detection | LOINC | TRUE |  | 0.956 | 0 |
| 42870368 | Campylobacter sp DNA.diarrheagenic [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.956 | 88,320 |
| 36303588 | Respiratory syncytial virus A RNA [Presence] in Lower respiratory specimen by NAA with probe detection | LOINC | TRUE |  | 0.956 | 0 |
| 648705 | Haemophilus influenzae C DNA [Presence] in Specimen by NAA with probe detection | LOINC | FALSE |  | 0.956 | 0 |
| 37019853 | Mycoplasma pneumoniae DNA [Presence] in Respiratory system specimen by NAA with probe detection | LOINC | TRUE |  | 0.955 | 89,710 |
| 36306047 | Chlamydophila pneumoniae DNA [Presence] in Lower respiratory specimen by NAA with probe detection | LOINC | TRUE |  | 0.955 | 0 |
| 1091752 | Human metapneumovirus RNA [Presence] in Bronchial specimen by NAA with probe detection | LOINC | TRUE |  | 0.955 | 0 |
| 40764128 | Clostridioides difficile DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.954 | 13,720 |
| 1091344 | Haemophilus parainfluenzae DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.954 | 0 |
| 37020057 | Human metapneumovirus RNA [Presence] in Upper respiratory specimen by NAA with probe detection | LOINC | TRUE |  | 0.953 | 19,790 |
| 3027813 | Mycobacterium tuberculosis DNA [Presence] in Sputum by NAA with probe detection | LOINC | TRUE |  | 0.953 | 6,650 |
| 3027467 | Mycoplasma sp DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.953 | 43,790 |
| 36659904 | Streptococcus pneumoniae DNA [Presence] in Lower respiratory specimen by NAA with probe detection | LOINC | TRUE |  | 0.951 | 0 |
| 36303484 | Enterovirus G RNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.951 | 0 |
| 37020902 | Legionella pneumophila DNA [Presence] in Respiratory system specimen by NAA with probe detection | LOINC | TRUE |  | 0.950 | 1,350 |
| 3966224 | Campylobacter upsaliensis DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.949 | 0 |
| 36303340 | Legionella pneumophila DNA [Presence] in Lower respiratory specimen by NAA with probe detection | LOINC | TRUE |  | 0.949 | 0 |
| 36660466 | Haemophilus influenzae DNA [Presence] in Lower respiratory specimen by NAA with probe detection | LOINC | TRUE |  | 0.948 | 0 |
| 40764157 | Human papilloma virus 56 DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.948 | 0 |
| 37021065 | Mycobacterium tuberculosis DNA [Presence] in Lower respiratory specimen by NAA with probe detection | LOINC | TRUE |  | 0.947 | 0 |
| 40764136 | Human papilloma virus 31 DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.947 | 0 |
| 40770181 | Legionella micdadei DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.947 | 0 |
| 647485 | Pneumocystis jirovecii DNA [Presence] in Respiratory system specimen by NAA with probe detection | LOINC | FALSE |  | 0.946 | 0 |
| 1091652 | Human metapneumovirus RNA [Presence] in Sputum by NAA with probe detection | LOINC | TRUE |  | 0.946 | 0 |
| 36304562 | Pneumocystis jirovecii DNA [Presence] in Lower respiratory specimen by NAA with probe detection | LOINC | TRUE |  | 0.945 | 0 |
| 1761538 | Legionella spp [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.944 | 0 |
| 1260031 | Streptococcus pyogenes DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.944 | 0 |
| 21493470 | Yersinia enterocolitica DNA [Presence] in Stool by NAA with non-probe detection | LOINC | TRUE |  | 0.944 | 69,620 |
| 40764133 | Human papilloma virus 16 DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.944 | 332,100 |
| 3035109 | Mycobacterium sp DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.944 | 7,670 |
| 37019511 | Chlamydophila pneumoniae DNA [Presence] in Lower respiratory specimen by NAA with non-probe detection | LOINC | TRUE |  | 0.943 | 180,020 |
| 1176113 | Human metapneumovirus RNA [Presence] in Lower respiratory specimen by NAA with probe detection | LOINC | TRUE |  | 0.943 | 0 |
| 37020896 | Mycoplasma pneumoniae DNA [Presence] in Lower respiratory specimen by NAA with non-probe detection | LOINC | TRUE |  | 0.942 | 180,010 |
| 36304484 | Chlamydophila pneumoniae DNA [Presence] in Aspirate by NAA with probe detection | LOINC | TRUE |  | 0.942 | 0 |
| 40764154 | Human papilloma virus 6 DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.941 | 0 |
| 40764156 | Human papilloma virus 42 DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.941 | 0 |
| 36032393 | Pneumocystis jirovecii DNA [Presence] in Tissue by NAA with probe detection | LOINC | TRUE |  | 0.941 | 0 |
| 40764135 | Human papilloma virus 26 DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.940 | 0 |
| 40765593 | Enterovirus 71 RNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.939 | 0 |
| 36303621 | Chlamydophila pneumoniae DNA [Presence] in Nasopharynx by NAA with probe detection | LOINC | TRUE |  | 0.939 | 314,180 |
| 40764139 | Human papilloma virus 39 DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.939 | 0 |
| 46236734 | Human metapneumovirus RNA [Presence] in Nasopharynx by NAA with probe detection | LOINC | TRUE |  | 0.938 | 44,490 |
| 1092255 | Campylobacter sp DNA [Identifier] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.938 | 0 |
| 46234983 | Respiratory syncytial virus B RNA [Presence] in Nasopharynx by NAA with probe detection | LOINC | TRUE |  | 0.938 | 24,090 |
| 40764144 | Human papilloma virus 53 DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.938 | 0 |
| 1616367 | Campylobacter coli+jejuni+upsaliensis DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.937 | 0 |
| 36305584 | Mycoplasma pneumoniae DNA [Presence] in Nasopharynx by NAA with probe detection | LOINC | TRUE |  | 0.937 | 314,170 |
| 1092440 | Enterovirus RNA [Presence] in Bronchial specimen by NAA with probe detection | LOINC | TRUE |  | 0.937 | 0 |
| 706163 | SARS-CoV-2 (COVID-19) RNA [Presence] in Respiratory system specimen by NAA with probe detection | LOINC | TRUE |  | 0.936 | 16,821,960 |
| 40763311 | Neisseria gonorrhoeae rRNA [Presence] in Urine by NAA with probe detection | LOINC | TRUE |  | 0.936 | 418,720 |
| 1176131 | Pneumocystis jirovecii DNA [Presence] in Lower respiratory specimen by NAA with non-probe detection | LOINC | TRUE |  | 0.936 | 0 |
| 37019632 | Legionella pneumophila DNA [Presence] in Lower respiratory specimen by NAA with non-probe detection | LOINC | TRUE |  | 0.934 | 7,490 |
| 1091086 | Streptococcus pneumoniae DNA [Presence] in Nasopharynx by NAA with probe detection | LOINC | TRUE |  | 0.934 | 0 |
| 3038874 | Streptococcus pneumoniae DNA [Presence] in Blood by NAA with probe detection | LOINC | TRUE |  | 0.934 | 17,690 |
| 3031852 | SARS coronavirus RNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.933 | 109,410 |
| 37021476 | Mycobacterium tuberculosis DNA [Presence] in Aspirate by NAA with probe detection | LOINC | TRUE |  | 0.932 | 0 |
| 648190 | Mycobacterium tuberculosis DNA [Presence] in Tissue by NAA with probe detection | LOINC | FALSE |  | 0.930 | 0 |
| 40760299 | Neisseria gonorrhoeae DNA [Presence] in Nasopharynx by NAA with probe detection | LOINC | TRUE |  | 0.930 | 0 |
| 3051552 | Clostridioides difficile toxin genes [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.929 | 5,518,630 |
| 3015081 | Mycobacterium tuberculosis DNA [Presence] in Blood by NAA with probe detection | LOINC | TRUE |  | 0.928 | 0 |
| 1259858 | Legionella pneumophila DNA [Presence] in Upper respiratory specimen by NAA with non-probe detection | LOINC | TRUE |  | 0.928 | 0 |
| 46235751 | Enterovirus D68 RNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.927 | 0 |
| 1092273 | Streptococcus salivarius DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.927 | 0 |
| 3026478 | Mycobacterium tuberculosis DNA [Presence] in Urine by NAA with probe detection | LOINC | TRUE |  | 0.927 | 0 |
| 37020086 | Enterovirus RNA [Presence] in Upper respiratory specimen by NAA with probe detection | LOINC | TRUE |  | 0.927 | 0 |
| 586526 | SARS-CoV-2 (COVID-19) RNA [Presence] in Nasopharynx by NAA with probe detection | LOINC | TRUE |  | 0.926 | 134,970 |
| 1091951 | Staphylococcus sp DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.926 | 0 |
| 1175359 | Enterovirus RNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.926 | 0 |
| 36305704 | Legionella pneumophila DNA [Presence] in Tissue by NAA with probe detection | LOINC | TRUE |  | 0.925 | 0 |
| 1092359 | Campylobacter sp DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.925 | 0 |
| 3033270 | Neisseria gonorrhoeae DNA [Presence] in Specimen from Donor by NAA with probe detection | LOINC | TRUE |  | 0.924 | 0 |
| 3036119 | Neisseria gonorrhoeae DNA [Presence] in Conjunctival specimen by NAA with probe detection | LOINC | TRUE |  | 0.924 | 0 |
| 21493467 | Salmonella enterica+bongori DNA [Presence] in Stool by NAA with non-probe detection | LOINC | TRUE |  | 0.924 | 75,190 |
| 1091130 | Pneumocystis murina DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.924 | 0 |
| 36032175 | Neisseria gonorrhoeae DNA [Presence] in Cervix by NAA with probe detection | LOINC | TRUE |  | 0.924 | 165,820 |
| 3042761 | Neisseria gonorrhoeae DNA [Presence] in Specimen by Probe with signal amplification | LOINC | TRUE |  | 0.923 | 44,690 |
| 36304170 | Clostridioides difficile BI-NAP1-027 strain DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.922 | 154,290 |
| 3045028 | Neisseria gonorrhoeae rRNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.921 | 3,986,310 |
| 1176234 | Enterovirus RNA [Presence] in Lower respiratory specimen by NAA with probe detection | LOINC | TRUE |  | 0.921 | 0 |
| 3966163 | Shigella sp DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.921 | 0 |
| 42868553 | Streptococcus anginosus DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.921 | 2,060 |
| 1469597 | Chlamydophila pneumoniae DNA [Presence] in Sputum by NAA with non-probe detection | LOINC | TRUE |  | 0.921 | 0 |
| 3031302 | Enterovirus RNA [Presence] in Serum by NAA with probe detection | LOINC | TRUE |  | 0.921 | 0 |
| 649062 | Plesiomonas shigelloides and aeromonas sp DNA [Identifier] in Stool by NAA with probe detection | LOINC | FALSE |  | 0.920 | 0 |
| 1091240 | Streptococcus dysgalactiae DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.920 | 0 |
| 1091300 | Yersinia enterocolitica DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.920 | 0 |
| 42868554 | Streptococcus constellatus DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.920 | 0 |
| 3032674 | Salmonella sp DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.919 | 87,540 |
| 21493362 | Campylobacter coli+jejuni+upsaliensis DNA [Presence] in Stool by NAA with non-probe detection | LOINC | TRUE |  | 0.918 | 69,640 |
| 645620 | Chlamydophila pneumoniae DNA [Presence] in Bronchoalveolar aspirate by NAA with non-probe detection | LOINC | FALSE |  | 0.918 | 0 |
| 706175 | SARS-CoV-2 (COVID-19) N gene [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.918 | 10,470 |
| 706173 | SARS-CoV-2 (COVID-19) RdRp gene [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.917 | 0 |
| 1092311 | SARS-CoV-2 (COVID-19) RNA [Presence] in Specimen | LOINC | TRUE |  | 0.916 | 0 |
| 36031238 | SARS-CoV-2 (COVID-19) RNA [Presence] in Respiratory system specimen by NAA with non-probe detection | LOINC | TRUE |  | 0.916 | 127,870 |
| 723472 | SARS-related coronavirus RNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.916 | 0 |
| 44816714 | Clostridioides difficile toxin B tcdB gene [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.915 | 303,690 |
| 40764165 | Staphylococcus aureus DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.913 | 28,060 |
| 42868504 | Streptococcus sp DNA [Presence] in Blood by NAA with probe detection | LOINC | TRUE |  | 0.912 | 17,280 |
| 3025023 | Rhinovirus RNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.912 | 139,720 |
| 37020488 | Streptococcus pneumoniae DNA [Presence] by NAA with probe detection in Positive blood culture | LOINC | TRUE |  | 0.912 | 2,590 |
| 37020003 | Rhinovirus RNA [Presence] in Respiratory system specimen by NAA with probe detection | LOINC | TRUE |  | 0.910 | 0 |
| 1092348 | Streptococcus pneumoniae DNA [Presence] in Bronchoalveolar lavage by NAA with probe detection | LOINC | TRUE |  | 0.910 | 0 |
| 21493566 | Clostridioides difficile toxin A+B tcdA+tcdB genes [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.906 | 0 |
| 40764129 | Campylobacter jejuni DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.905 | 1,550 |
| 40764131 | Salmonella enterica DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.904 | 48,390 |
| 21492661 | Salmonella sp rpoD gene [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.904 | 3,320 |
| 21492663 | Yersinia enterocolitica recN gene [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.904 | 54,340 |
| 37019747 | Rhinovirus RNA [Presence] in Upper respiratory specimen by NAA with probe detection | LOINC | TRUE |  | 0.903 | 0 |
| 40764143 | Human papilloma virus 52 DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.903 | 0 |
| 1469653 | Neisseria gonorrhoeae DNA [Presence] in Anal by NAA with probe detection | LOINC | TRUE |  | 0.903 | 0 |
| 1988899 | Streptococcus pneumoniae DNA [Presence] in Cerebral spinal fluid by NAA with probe detection | LOINC | TRUE |  | 0.903 | 0 |
| 21493559 | Salmonella sp invA+fliC genes [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.903 | 0 |
| 1617136 | Vibrio parahaemolyticus DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.902 | 0 |
| 3046574 | Neisseria gonorrhoeae DNA [Presence] in Vaginal fluid by NAA with probe detection | LOINC | TRUE |  | 0.902 | 166,990 |
| 42868547 | Human papilloma virus 16 and 18 DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.901 | 5,960 |
| 1175203 | Rhinovirus RNA [Presence] in Lower respiratory specimen by NAA with probe detection | LOINC | TRUE |  | 0.899 | 0 |
| 1091777 | Neisseria gonorrhoeae DNA [Presence] in Semen by NAA with probe detection | LOINC | TRUE |  | 0.898 | 0 |
| 3966671 | Aeromonas sp DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.892 | 0 |
| 1469633 | Shigella species+EIEC DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.891 | 0 |
| 1091454 | Yersinia pseudotuberculosis complex DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.888 | 0 |
| 1469822 | Escherichia coli shiga-like toxin DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.885 | 0 |
| 21493883 | Salmonella sp spaO gene [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.883 | 53,660 |
| 3966738 | Aeromonas hydrophila DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.882 | 0 |
| 21493465 | Clostridioides difficile toxin A+B tcdA+tcdB genes [Presence] in Stool by NAA with non-probe detection | LOINC | TRUE |  | 0.880 | 41,580 |
| 1469493 | Salmonella sp DNA [Presence] in Body fluid by NAA with non-probe detection | LOINC | TRUE |  | 0.871 | 0 |
| 3050126 | Yersinia sp DNA [Identifier] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.865 | 87,540 |
| 3965696 | Yersinia enterocolitica DNA [Presence] in Wound by NAA with probe detection | LOINC | TRUE |  | 0.863 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2519 | -chpnnho |  |  | 13746 | 9589 | 100% | name | 100 |  |  | N[738] | -Chlamydia pneumoniae, nukleiinihappo (kval) |  |  | Chlamydophila pneumoniae DNA [Presence] in Specimen by NAA with probe detection |
| 2520 | -evirnho |  |  | 8177 | 4846 | 100% | name | 100 |  |  | N[824];A[29] | -Enterovirus, nukleiinihappo (kval) |  |  | Enterovirus RNA [Presence] in Specimen by NAA with probe detection |
| 2521 | -gcnho |  |  | 83346 | 37032 | 100% | name | 100 |  |  | N[23749];A[619] | -Neisseria gonorrhoeae, nukleiinihappo (kval) |  |  | Neisseria gonorrhoeae DNA [Presence] in Specimen by NAA with probe detection |
| 2522 | -hhpvnho |  |  | 16728 | 8817 | 100% | name | 100 |  |  | N[3688];A[4225] | -Papilloomavirus, nukleiinihappo, suuren riskin (kval) |  |  | Human papillomavirus high risk DNA [Presence] in Specimen by NAA with probe detection |
| 2523 | -hinnho |  |  | 3635 | 2441 | 100% | name | 100 |  |  | N[14] |  |  |  | Haemophilus influenzae DNA [Presence] in Specimen by NAA with probe detection |
| 2524 | -hmpvnho |  |  | 15805 | 10305 | 100% | name | 100 |  |  | N[970];A[95] | -Humaani metapneumovirus, nukleiinihappo (kval) |  |  | Human metapneumovirus RNA [Presence] in Specimen by NAA with probe detection |
| 2525 | -hpvnho |  |  | 25295 | 16952 | 100% | name | 100 |  |  | N[948];A[1367] | -Papilloomavirus, nukleiinihappo (kval) |  |  | Human papillomavirus DNA [Presence] in Specimen by NAA with probe detection |
| 2526 | -lepnnho |  |  | 10305 | 7270 | 100% | name | 100 |  |  | N[155] | -Legionella pneumophila, nukleiinihappo (kval) |  |  | Legionella pneumophila DNA [Presence] in Specimen by NAA with probe detection |
| 2527 | -mypnnho |  |  | 16479 | 11451 | 100% | name | 100 |  |  | N[855];A[142] | -Mycoplasma pneumoniae, nukleiinihappo (kval) |  |  | Mycoplasma pneumoniae DNA [Presence] in Specimen by NAA with probe detection |
| 2528 | -ncovnho |  |  | 12235 | 7551 | 100% | name | 100 |  |  | N[245];A[212] |  |  |  | SARS-CoV-2 (COVID-19) RNA [Presence] in Specimen by NAA with probe detection |
| 2529 | -pncanho |  |  | 1152 | 828 | 100% | name | 100 |  |  | A[39] |  |  |  | Pneumocystis jirovecii DNA [Presence] in Specimen by NAA with probe detection |
| 2530 | -rvirnho |  |  | 8825 | 5718 | 100% | name | 100 |  |  | N[149];A[22] |  |  |  | Respiratory virus RNA [Presence] in Specimen by NAA with probe detection |
| 2531 | -stinho |  |  | 348 | 279 | 100% | name | 100 |  |  |  |  |  |  | Streptococcus DNA [Presence] in Specimen by NAA with probe detection |
| 2532 | -stpnnho |  |  | 3971 | 2737 | 100% | name | 100 |  |  | N[25] |  |  |  | Streptococcus pneumoniae DNA [Presence] in Specimen by NAA with probe detection |
| 2533 | -tbnho |  |  | 14239 | 9290 | 100% | name | 100 |  |  | N[2571];A[58] | -Mycobacterium tuberculosis, nukleiinihappo (kval) |  |  | Mycobacterium tuberculosis DNA [Presence] in Specimen by NAA with probe detection |
| 2534 | campnho |  |  | 8483 | 5994 | 100% | name | 100 |  |  | N[233];A[104] |  |  |  | Campylobacter DNA [Presence] in Stool by NAA with probe detection |
| 2535 | cldinho |  |  | 111 | 87 | 100% | name | 100 |  |  |  |  |  |  | Clostridioides difficile DNA [Presence] in Stool by NAA with probe detection |
| 2536 | hhpvnho |  |  | 3412 | 1786 | 100% | name | 100 |  |  | A[967] |  |  |  | Human papillomavirus high risk DNA [Presence] in Specimen by NAA with probe detection |
| 2537 | hmpvnho |  |  | 3742 | 2020 | 100% | name | 100 |  |  | A[50] |  |  |  | Human metapneumovirus RNA [Presence] in Specimen by NAA with probe detection |
| 2538 | plesnho |  |  | 7819 | 5522 | 100% | name | 100 |  |  | N[248];A[6] |  |  |  | Plesiomonas shigelloides DNA [Presence] in Stool by NAA with probe detection |
| 2539 | resvirnho |  |  | 3262 | 1634 | 100% | name | 100 |  |  | A[590] |  |  |  | Respiratory syncytial virus RNA [Presence] in Specimen by NAA with probe detection |
| 2540 | rsvanho |  |  | 3215 | 1620 | 100% | name | 100 |  |  | A[22] |  |  |  | Respiratory syncytial virus A RNA [Presence] in Specimen by NAA with probe detection |
| 2541 | rsvbnho |  |  | 3214 | 1619 | 100% | name | 100 |  |  | A[49] |  |  |  | Respiratory syncytial virus B RNA [Presence] in Specimen by NAA with probe detection |
| 2542 | rsvnho |  |  | 30325 | 16002 | 100% | name | 100 |  |  | A[367] |  |  |  | Respiratory syncytial virus RNA [Presence] in Specimen by NAA with probe detection |
| 2543 | salmnho |  |  | 8334 | 5876 | 100% | name | 100 |  |  | N[245];A[27] |  |  |  | Salmonella DNA [Presence] in Stool by NAA with probe detection |
| 2544 | u-gcnho |  |  | 140608 | 62758 | 100% | name | 100 |  |  | N[21398];A[182] | U -Neisseria gonorrhoeae, nukleiinihappo (kval) | Urine |  | Neisseria gonorrhoeae DNA [Presence] in Urine by NAA with probe detection |
| 2545 | yersnho |  |  | 7803 | 5508 | 100% | name | 100 |  |  | N[248];A[38] |  |  |  | Yersinia DNA [Presence] in Stool by NAA with probe detection |

