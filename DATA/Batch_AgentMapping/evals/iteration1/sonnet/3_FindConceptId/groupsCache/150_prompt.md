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
Here is group 150.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3000494 | Fungus identified in Specimen by Culture | LOINC | TRUE |  | 1.000 | 543,550 |
| 1469485 | Fungus identified in Pus by Culture | LOINC | TRUE |  | 1.000 | 0 |
| 3002951 | Fungus identified in Skin by Culture | LOINC | TRUE |  | 1.000 | 159,350 |
| 3019902 | Methicillin resistant Staphylococcus aureus [Presence] in Specimen by Organism specific culture | LOINC | TRUE |  | 1.000 | 5,977,360 |
| 3023601 | Vancomycin resistant enterococcus [Presence] in Specimen by Organism specific culture | LOINC | TRUE |  | 1.000 | 68,020 |
| 42529407 | Salmonella sp [Presence] in Stool by Culture | LOINC | TRUE |  | 1.000 | 11,640 |
| 42529406 | Shigella sp [Presence] in Stool by Culture | LOINC | TRUE |  | 1.000 | 0 |
| 3028433 | Virus identified in Specimen by Culture | LOINC | TRUE |  | 1.000 | 57,060 |
| 3007147 | Virus identified in Stool by Electron microscopy | LOINC | TRUE |  | 1.000 | 0 |
| 40764999 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine-based formula (CKD-EPI)/1.73 sq M | LOINC | TRUE | mL/min | 0.983 | 12,293,620 |
| 36660257 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine and Cystatin C-based formula (CKD-EPI)/1.73 sq M | LOINC | TRUE | mL/min | 0.970 | 5,620,990 |
| 3028371 | Actinomyces sp identified in Specimen by Organism specific culture | LOINC | TRUE |  | 0.956 | 13,720 |
| 1469856 | Bacteria identified in Mother's milk by Culture | LOINC | TRUE |  | 0.951 | 0 |
| 3006392 | Corynebacterium diphtheriae [Presence] in Specimen by Organism specific culture | LOINC | TRUE |  | 0.948 | 0 |
| 3005702 | Mycobacterium sp identified in Specimen by Organism specific culture | LOINC | TRUE |  | 0.948 | 492,150 |
| 1619025 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine-based formula (CKD-EPI 2021)/1.73 sq M | LOINC | TRUE | mL/min | 0.948 | 19,297,660 |
| 3028334 | Neisseria gonorrhoeae [Presence] in Specimen by Organism specific culture | LOINC | TRUE |  | 0.943 | 10,740 |
| 3042631 | Mycobacterium sp identified in Specimen | LOINC | TRUE |  | 0.943 | 2,450 |
| 36303797 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine-based formula (CKD-EPI)/1.73 sq M among non black population | LOINC | TRUE | mL/min | 0.941 | 25,689,800 |
| 3013566 | Clostridioides difficile [Presence] in Stool by Organism specific culture | LOINC | TRUE |  | 0.940 | 60,350 |
| 46236952 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine-based formula (MDRD)/1.73 sq M | LOINC | TRUE | mL/min | 0.938 | 185,449,030 |
| 3010385 | Legionella sp Ag [Presence] in Specimen | LOINC | TRUE |  | 0.937 | 6,800 |
| 3030526 | Mycobacterium sp [Presence] in Specimen by Organism specific culture | LOINC | TRUE |  | 0.937 | 162,980 |
| 40762244 | Vancomycin resistant enterococcus [Presence] in Urine by Organism specific culture | LOINC | TRUE |  | 0.935 | 0 |
| 1619026 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine and Cystatin C-based formula (CKD-EPI 2021)/1.73 sq M | LOINC | TRUE | mL/min | 0.934 | 512,980 |
| 3023155 | Clostridioides difficile [Presence] in Stool by Aerobe culture | LOINC | TRUE |  | 0.932 | 29,070 |
| 3013607 | Fungus # 2 identified in Specimen by Culture | LOINC | TRUE |  | 0.929 | 152,390 |
| 1091341 | Vancomycin resistant enterococcus [Presence] in Specimen | LOINC | TRUE |  | 0.928 | 0 |
| 1761558 | Vancomycin resistant enterococcus [Identifier] in Specimen by Organism specific culture | LOINC | TRUE |  | 0.928 | 0 |
| 3034171 | Yeast [Presence] in Specimen by Organism specific culture | LOINC | TRUE |  | 0.925 | 2,560,900 |
| 40762243 | Vancomycin resistant enterococcus [Presence] in Anal by Organism specific culture | LOINC | TRUE |  | 0.921 | 0 |
| 3015479 | Mycobacterium sp identified in Blood by Organism specific culture | LOINC | TRUE |  | 0.920 | 18,300 |
| 3965919 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine, Cystatin C and Urea-based formula (CKiD)/1.73 sq M | LOINC | TRUE | mL/min | 0.920 | 0 |
| 36306178 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine-based formula (CKD-EPI)/1.73 sq M among black population | LOINC | TRUE | mL/min | 0.919 | 26,464,620 |
| 1091581 | Methicillin resistant Staphylococcus aureus [Presence] in Skin by Organism specific culture | LOINC | TRUE |  | 0.919 | 0 |
| 3014948 | Fungus # 4 identified in Specimen by Culture | LOINC | TRUE |  | 0.918 | 151,960 |
| 3003733 | Legionella pneumophila Ag [Presence] in Specimen | LOINC | TRUE |  | 0.915 | 0 |
| 3027244 | Fungus identified in Specimen by Environmental culture | LOINC | TRUE |  | 0.914 | 7,540 |
| 3046138 | Fungus # 5 identified in Specimen by Culture | LOINC | TRUE |  | 0.914 | 0 |
| 3030104 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine-based formula (Schwartz)/1.73 sq M | LOINC | TRUE | mL/min | 0.914 | 300,519,620 |
| 3029859 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Cystatin C-based formula/1.73 sq M | LOINC | TRUE | mL/min | 0.913 | 1,502,770 |
| 3052845 | Fungus # 6 identified in Specimen by Culture | LOINC | TRUE |  | 0.912 | 0 |
| 3008871 | Neisseria gonorrhoeae [Presence] in Genital specimen by Organism specific culture | LOINC | TRUE |  | 0.911 | 14,240 |
| 3011033 | Fungus # 3 identified in Specimen by Culture | LOINC | TRUE |  | 0.911 | 151,950 |
| 3029977 | Fungus # 8 identified in Specimen by Culture | LOINC | TRUE |  | 0.910 | 0 |
| 3049736 | Fungus # 7 identified in Specimen by Culture | LOINC | TRUE |  | 0.908 | 0 |
| 3020635 | Virus # 2 identified in Specimen by Culture | LOINC | TRUE |  | 0.906 | 0 |
| 3033427 | Fungus identified in Specimen | LOINC | TRUE |  | 0.906 | 3,560 |
| 1091210 | Legionella pneumophila 1 Ag [Presence] in Specimen | LOINC | TRUE |  | 0.905 | 0 |
| 1091173 | Corynebacterium diphtheriae [Presence] in Throat by Culture | LOINC | TRUE |  | 0.905 | 0 |
| 3043183 | Mycobacterium sp # 2 identified in Specimen by Organism specific culture | LOINC | TRUE |  | 0.903 | 0 |
| 1761890 | Staphylococcus aureus [Presence] in Specimen by Organism specific culture | LOINC | TRUE |  | 0.903 | 0 |
| 3019439 | Fungus identified in Tissue by Culture | LOINC | TRUE |  | 0.902 | 8,120 |
| 3032057 | Clostridioides difficile [Presence] in Stool | LOINC | TRUE |  | 0.901 | 64,100 |
| 3039355 | Methicillin resistant Staphylococcus aureus [Presence] in Nose by Organism specific culture | LOINC | TRUE |  | 0.899 | 44,330 |
| 3050898 | Methicillin resistant Staphylococcus aureus [Presence] in Genital specimen by Organism specific culture | LOINC | TRUE |  | 0.897 | 0 |
| 3045634 | Herpes simplex virus identified in Specimen by Shell vial culture | LOINC | TRUE |  | 0.897 | 3,000 |
| 3045340 | Mycobacterium sp # 4 identified in Specimen by Organism specific culture | LOINC | TRUE |  | 0.897 | 0 |
| 1175890 | Mycobacterium preliminary growth [Presence] in Sputum by Organism specific culture | LOINC | TRUE |  | 0.897 | 0 |
| 3044978 | Mycobacterium sp # 5 identified in Specimen by Organism specific culture | LOINC | TRUE |  | 0.895 | 0 |
| 3000186 | Fungus identified in Aspirate by Culture | LOINC | TRUE |  | 0.894 | 17,260 |
| 42529410 | Plesiomonas shigelloides [Presence] in Stool by Culture | LOINC | TRUE |  | 0.894 | 0 |
| 3010991 | Clostridioides difficile [Presence] in Specimen by Organism specific culture | LOINC | TRUE |  | 0.892 | 0 |
| 3047316 | Mycobacterium sp # 3 identified in Specimen by Organism specific culture | LOINC | TRUE |  | 0.891 | 0 |
| 3051608 | Shigella sp [Presence] in Specimen by Organism specific culture | LOINC | TRUE |  | 0.891 | 0 |
| 42529404 | Yersinia enterocolitica [Presence] in Specimen by Culture | LOINC | TRUE |  | 0.890 | 0 |
| 3038154 | Virus identified in Tissue by Culture | LOINC | TRUE |  | 0.890 | 0 |
| 36304624 | Corynebacterium diphtheriae [Presence] in Upper respiratory specimen by Organism specific culture | LOINC | TRUE |  | 0.890 | 0 |
| 36305181 | Actinomyces sp identified in Tissue by Organism specific culture | LOINC | TRUE |  | 0.889 | 0 |
| 3036675 | Virus # 3 identified in Specimen by Culture | LOINC | TRUE |  | 0.888 | 0 |
| 3001098 | Virus identified in Isolate by Culture | LOINC | TRUE |  | 0.887 | 0 |
| 46235760 | Methicillin resistant Staphylococcus aureus [Presence] in Pharynx by Organism specific culture | LOINC | TRUE |  | 0.887 | 0 |
| 1176155 | Actinomyces sp identified in Aspirate by Organism specific culture | LOINC | TRUE |  | 0.884 | 0 |
| 3014765 | Yersinia sp identified in Stool by Organism specific culture | LOINC | TRUE |  | 0.884 | 11,640 |
| 3035133 | Fungus identified in Wound by Culture | LOINC | TRUE |  | 0.882 | 11,950 |
| 3046861 | Legionella sp Ag [Presence] in Urine | LOINC | TRUE |  | 0.881 | 125,130 |
| 3050794 | Legionella sp Ab [Presence] in Serum | LOINC | TRUE |  | 0.881 | 1,220 |
| 3024901 | Mycobacterium sp identified in Bronchial specimen by Organism specific culture | LOINC | TRUE |  | 0.881 | 51,520 |
| 1175764 | Mycobacterium sp identified in Specimen by Sequencing | LOINC | TRUE |  | 0.880 | 0 |
| 3009171 | Fungus identified in Blood by Culture | LOINC | TRUE |  | 0.880 | 8,250 |
| 3044537 | Virus identified in Genital specimen by Culture | LOINC | TRUE |  | 0.879 | 0 |
| 3038992 | Legionella sp Ag [Presence] in Specimen by Immunofluorescence | LOINC | TRUE |  | 0.876 | 0 |
| 3034456 | Yeast [Presence] in Genital specimen by Organism specific culture | LOINC | TRUE |  | 0.876 | 14,660 |
| 3043836 | Herpes virus identified in Specimen by Shell vial culture | LOINC | TRUE |  | 0.876 | 0 |
| 3005074 | Virus identified in Blood by Culture | LOINC | TRUE |  | 0.875 | 1,320 |
| 3027190 | Salmonella enteritidis [Presence] in Stool by Organism specific culture | LOINC | TRUE |  | 0.875 | 0 |
| 1469525 | Bacteria identified in Pus by Culture | LOINC | TRUE |  | 0.875 | 0 |
| 3005433 | Fungus identified in Nail by Culture | LOINC | TRUE |  | 0.874 | 5,760 |
| 648468 | Mycobacterium preliminary growth [Presence] in Specimen by Organism specific culture | LOINC | FALSE |  | 0.872 | 0 |
| 36305217 | Fungus identified in Pleural fluid by Culture | LOINC | TRUE |  | 0.872 | 12,100 |
| 3001355 | Fungus identified in Sputum by Culture | LOINC | TRUE |  | 0.872 | 82,020 |
| 43533856 | Legionella sp Ab [Presence] in Specimen by Immunofluorescence | LOINC | TRUE |  | 0.871 | 0 |
| 3037692 | Legionella sp identified in Specimen by Organism specific culture | LOINC | TRUE |  | 0.868 | 85,800 |
| 42529408 | Campylobacter sp [Presence] in Stool by Culture | LOINC | TRUE |  | 0.867 | 0 |
| 3019065 | Picornavirus [Identifier] in Stool by Electron microscopy | LOINC | TRUE |  | 0.866 | 0 |
| 36304786 | Virus identified in Lower respiratory specimen by Culture | LOINC | TRUE |  | 0.865 | 0 |
| 3020356 | Listeria sp identified in Specimen by Organism specific culture | LOINC | TRUE |  | 0.865 | 0 |
| 40767123 | Mycobacterium sp [Presence] in Blood by Organism specific culture | LOINC | TRUE |  | 0.864 | 0 |
| 3028793 | Virus identified in Specimen | LOINC | TRUE |  | 0.864 | 2,360 |
| 3015969 | Actinobacillus sp identified in Specimen by Organism specific culture | LOINC | TRUE |  | 0.863 | 0 |
| 1175365 | Mycobacterium sp identified in Lower respiratory specimen by Organism specific culture | LOINC | TRUE |  | 0.862 | 0 |
| 1761538 | Legionella spp [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.862 | 0 |
| 1260070 | Yersinia enterocolitica biotype [Presence] in Stool | LOINC | TRUE |  | 0.861 | 0 |
| 3000158 | Legionella pneumophila Ag [Presence] in Specimen by Latex agglutination | LOINC | TRUE |  | 0.861 | 0 |
| 3003479 | Legionella pneumophila Ag [Presence] in Urine | LOINC | TRUE |  | 0.861 | 44,050 |
| 3009000 | Neisseria gonorrhoeae [Presence] in Conjunctival specimen by Organism specific culture | LOINC | TRUE |  | 0.861 | 0 |
| 1091253 | Methicillin resistant Staphylococcus aureus [Presence] in Axilla by Organism specific culture | LOINC | TRUE |  | 0.859 | 0 |
| 3019359 | Fungus identified in Hair by Culture | LOINC | TRUE |  | 0.858 | 0 |
| 1176383 | Actinomyces sp identified in Lower respiratory specimen by Organism specific culture | LOINC | TRUE |  | 0.858 | 0 |
| 3027809 | Neisseria gonorrhoeae [Presence] in Urethra by Organism specific culture | LOINC | TRUE |  | 0.858 | 2,200 |
| 3016649 | Mycobacterium sp identified in Tissue by Organism specific culture | LOINC | TRUE |  | 0.857 | 12,170 |
| 3000372 | Fungus identified in Isolate by Culture | LOINC | TRUE |  | 0.856 | 10,330 |
| 3023276 | Neisseria gonorrhoeae [Presence] in Semen by Organism specific culture | LOINC | TRUE |  | 0.855 | 0 |
| 3032175 | Virus identified in Specimen by Shell vial culture | LOINC | TRUE |  | 0.855 | 960,700 |
| 3027544 | Mycobacterium sp identified in Sputum by Organism specific culture | LOINC | TRUE |  | 0.854 | 513,680 |
| 3013754 | Clostridioides difficile [Presence] in Stool by Agglutination | LOINC | TRUE |  | 0.850 | 27,050 |
| 37020456 | Neisseria gonorrhoeae [Presence] in Aspirate by Organism specific culture | LOINC | TRUE |  | 0.848 | 0 |
| 3026456 | Virus identified in Specimen by Electron microscopy | LOINC | TRUE |  | 0.848 | 0 |
| 3028450 | Bacillus anthracis [Presence] in Specimen by Organism specific culture | LOINC | TRUE |  | 0.848 | 0 |
| 43054991 | Microscopic observation [Presence] in Specimen by Acid fast stain | LOINC | TRUE |  | 0.847 | 39,460 |
| 36305818 | Shigella sp identified in Stool by Organism specific culture | LOINC | TRUE |  | 0.847 | 0 |
| 3046846 | Cytomegalovirus [Presence] in Specimen by Shell vial culture | LOINC | TRUE |  | 0.847 | 4,110 |
| 3035587 | Mycobacterium avium ss paratuberculosis [Presence] in Specimen by Organism specific culture | LOINC | TRUE |  | 0.845 | 0 |
| 3024885 | Neisseria gonorrhoeae Ag [Presence] in Specimen | LOINC | TRUE |  | 0.845 | 1,590 |
| 3004716 | Salmonella sp identified in Stool by Organism specific culture | LOINC | TRUE |  | 0.845 | 0 |
| 3008258 | Mycobacterium sp identified in Body fluid by Organism specific culture | LOINC | TRUE |  | 0.844 | 11,000 |
| 3035653 | Mycoplasma pneumoniae [Presence] in Specimen by Organism specific culture | LOINC | TRUE |  | 0.844 | 9,960 |
| 1175708 | Actinomyces sp identified in Implanted device by Organism specific culture | LOINC | TRUE |  | 0.843 | 0 |
| 44816657 | Yeast [Presence] in Specimen by Gram stain | LOINC | TRUE |  | 0.842 | 46,540 |
| 3006425 | Neisseria gonorrhoeae [Presence] in Vaginal fluid by Organism specific culture | LOINC | TRUE |  | 0.841 | 0 |
| 3001964 | Herpes simplex virus Ag [Presence] in Specimen | LOINC | TRUE |  | 0.841 | 2,150 |
| 3017149 | Herpes simplex virus 1 [Presence] in Specimen by Organism specific culture | LOINC | TRUE |  | 0.841 | 4,380 |
| 3005101 | Norovirus [Identifier] in Stool by Electron microscopy | LOINC | TRUE |  | 0.839 | 0 |
| 3015241 | Mycobacterium sp identified in Aspirate by Organism specific culture | LOINC | TRUE |  | 0.836 | 4,080 |
| 3020560 | Listeria sp [Presence] in Milk by Organism specific culture | LOINC | TRUE |  | 0.835 | 0 |
| 3011908 | Astrovirus [Identifier] in Stool by Electron microscopy | LOINC | TRUE |  | 0.834 | 0 |
| 3007161 | Mycobacterium sp identified in Bone marrow by Organism specific culture | LOINC | TRUE |  | 0.833 | 0 |
| 1617249 | Fungus and Mycobacterium sp identified in Blood by Organism specific culture | LOINC | TRUE |  | 0.832 | 0 |
| 1175779 | Mycobacterium preliminary growth [Presence] in Tissue by Organism specific culture | LOINC | TRUE |  | 0.830 | 0 |
| 3013807 | Legionella sp identified in Bronchial specimen by Organism specific culture | LOINC | TRUE |  | 0.830 | 0 |
| 40758444 | Yeast [Presence] in Specimen by KOH preparation | LOINC | TRUE |  | 0.830 | 0 |
| 3027279 | Herpes simplex virus Ag [Presence] in Specimen by Immunofluorescence | LOINC | TRUE |  | 0.829 | 2,390 |
| 3025899 | Herpes simplex virus Ag [Presence] in Specimen by Immunoassay | LOINC | TRUE |  | 0.829 | 0 |
| 3009504 | Listeria sp [Presence] in Cheese by Organism specific culture | LOINC | TRUE |  | 0.828 | 0 |
| 3001849 | Virus identified in Stool by Culture | LOINC | TRUE |  | 0.826 | 2,040 |
| 3047178 | Yeast [Presence] in Specimen by Wet preparation | LOINC | TRUE |  | 0.826 | 93,320 |
| 4045479 | Yersinia culture | SNOMED | TRUE |  | 0.826 | 0 |
| 3047139 | Herpes simplex virus 2 [Presence] in Specimen by Organism specific culture | LOINC | TRUE |  | 0.826 | 1,520 |
| 3005986 | Virus identified in Tissue by Electron microscopy | LOINC | TRUE |  | 0.826 | 0 |
| 4045646 | Clostridium difficile culture | SNOMED | TRUE |  | 0.825 | 13,360 |
| 3026966 | Neisseria gonorrhoeae [Presence] in Throat by Organism specific culture | LOINC | TRUE |  | 0.825 | 4,500 |
| 3047313 | Herpes simplex virus identified in Cerebral spinal fluid by Shell vial culture | LOINC | TRUE |  | 0.825 | 0 |
| 1260126 | Yersinia enterocolitica O:5 Ab [Presence] in Stool | LOINC | TRUE |  | 0.824 | 0 |
| 3022389 | Neisseria gonorrhoeae [Presence] in Cervix by Organism specific culture | LOINC | TRUE |  | 0.824 | 0 |
| 3007543 | Herpes simplex virus DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.822 | 6,550 |
| 3004178 | Mycobacterium sp identified in Urine by Organism specific culture | LOINC | TRUE |  | 0.821 | 4,180 |
| 3025307 | Clostridioides difficile toxin A+B [Presence] in Stool by Cytotoxin tissue culture assay | LOINC | TRUE |  | 0.821 | 17,460 |
| 3025468 | Yersinia sp identified in Specimen by Organism specific culture | LOINC | TRUE |  | 0.820 | 9,020 |
| 42529409 | Escherichia coli O157 [Presence] in Stool by Culture | LOINC | TRUE |  | 0.820 | 0 |
| 4304958 | Vancomycin resistant Enterococcus culture | SNOMED | TRUE |  | 0.818 | 0 |
| 4328024 | Vancomycin resistant Enterococcus isolated by culture | SNOMED | TRUE |  | 0.817 | 0 |
| 36303984 | Clostridium botulinum [Presence] in Stool by Organism specific culture | LOINC | TRUE |  | 0.817 | 0 |
| 3043367 | Bordetella pertussis [Presence] in Sputum by Organism specific culture | LOINC | TRUE |  | 0.816 | 0 |
| 1259618 | Yersinia enterocolitica O:3 Ab [Presence] in Stool | LOINC | TRUE |  | 0.816 | 0 |
| 3046198 | Clostridioides difficile toxin B [Presence] in Stool by Cytotoxin tissue culture assay | LOINC | TRUE |  | 0.815 | 34,040 |
| 37021489 | Mycobacterium preliminary growth [Presence] in Body fluid by Organism specific culture | LOINC | TRUE |  | 0.814 | 0 |
| 3006210 | Bacteria identified in Milk by Aerobe culture | LOINC | TRUE |  | 0.814 | 0 |
| 1761492 | Campylobacter sp [Presence] in Stool by Organism specific culture | LOINC | TRUE |  | 0.813 | 0 |
| 3032383 | Salmonella enteritidis [Presence] in Specimen by Organism specific culture | LOINC | TRUE |  | 0.810 | 0 |
| 3015162 | Norovirus [Presence] in Stool by Electron microscopy | LOINC | TRUE |  | 0.810 | 0 |
| 1259933 | Yersinia enterocolitica O:9 Ab [Presence] in Stool | LOINC | TRUE |  | 0.809 | 0 |
| 646264 | Mycobacterium preliminary growth [Presence] in Pleural fluid by Organism specific culture | LOINC | FALSE |  | 0.808 | 0 |
| 4231942 | Mycobacterium tuberculosis culture | SNOMED | TRUE |  | 0.808 | 78,690 |
| 3002619 | Bacteria identified in Specimen by Culture | LOINC | TRUE |  | 0.806 | 12,736,890 |
| 40770179 | Corynebacterium diphtheriae DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.806 | 0 |
| 4047329 | Shigella culture | SNOMED | TRUE |  | 0.805 | 0 |
| 645112 | Stenotrophomonas maltophilia.multidrug resistant [Presence] in Specimen by Organism specific culture | LOINC | FALSE |  | 0.805 | 0 |
| 3964968 | Salmonella sp Ag [Presence] in Stool by Rapid immunoassay | LOINC | TRUE |  | 0.803 | 0 |
| 1761466 | Staph aureus and MRSA screening panel - Specimen by Organism specific culture | LOINC | TRUE |  | 0.803 | 0 |
| 3036167 | Torovirus [Identifier] in Stool by Electron microscopy | LOINC | TRUE |  | 0.801 | 0 |
| 3014608 | Astrovirus [Presence] in Stool by Electron microscopy | LOINC | TRUE |  | 0.801 | 0 |
| 3012431 | Thermophilic Actinomycetes identified in Specimen by Organism specific culture | LOINC | TRUE |  | 0.800 | 0 |
| 4046712 | Corynebacterium diphtheriae culture | SNOMED | TRUE |  | 0.800 | 0 |
| 3038738 | Fungus [Presence] in Specimen by Organism specific culture | LOINC | TRUE |  | 0.799 | 27,900 |
| 3014940 | Shigella sp identified in Specimen by Organism specific culture | LOINC | TRUE |  | 0.798 | 0 |
| 1616369 | Campylobacter sp [Presence] in Specimen by Organism specific culture | LOINC | TRUE |  | 0.798 | 0 |
| 1259830 | Corynebacterium pseudotuberculosis [Presence] in Specimen by Organism specific culture | LOINC | TRUE |  | 0.797 | 0 |
| 3011175 | Bordetella pertussis [Presence] in Specimen by Organism specific culture | LOINC | TRUE |  | 0.796 | 0 |
| 1091287 | Listeria sp DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.796 | 0 |
| 3005169 | Diphtheria identified in Specimen by Organism specific culture | LOINC | TRUE |  | 0.795 | 0 |
| 443363 | Acid-fast bacilli in sputum | SNOMED | TRUE |  | 0.794 | 0 |
| 3024461 | Microorganism identified in Specimen by Culture | LOINC | TRUE |  | 0.794 | 3,642,490 |
| 3025093 | Yeast [Presence] in Genital specimen by Wet preparation | LOINC | TRUE |  | 0.794 | 24,710 |
| 3029742 | Clostridium botulinum [Presence] in Specimen by Organism specific culture | LOINC | TRUE |  | 0.793 | 0 |
| 1259871 | Corynebacterium ulcerans [Presence] in Specimen by Organism specific culture | LOINC | TRUE |  | 0.791 | 0 |
| 1175680 | Candida auris [Presence] in Specimen by Organism specific culture | LOINC | TRUE |  | 0.790 | 0 |
| 3034361 | Cryptosporidium sp [Presence] in Specimen by Acid fast stain | LOINC | TRUE |  | 0.790 | 0 |
| 3046492 | Brucella sp [Presence] in Specimen by Organism specific culture | LOINC | TRUE |  | 0.788 | 0 |
| 37020877 | Listeria sp identified in Isolate by Organism specific culture | LOINC | TRUE |  | 0.788 | 0 |
| 40758449 | Yeast [Presence] in Bronchial specimen by KOH preparation | LOINC | TRUE |  | 0.788 | 0 |
| 37021583 | Listeria sp DNA [Presence] by NAA with probe detection in Positive blood culture | LOINC | TRUE |  | 0.788 | 0 |
| 4015191 | Sputum culture for mycobacterium | SNOMED | TRUE |  | 0.785 | 0 |
| 3047455 | Cryptococcus neoformans [Presence] in Specimen by Organism specific culture | LOINC | TRUE |  | 0.785 | 0 |
| 36203648 | Erysipelothrix rhusiopathiae [Presence] in Specimen by Organism specific culture | LOINC | TRUE |  | 0.783 | 0 |
| 3015055 | Bacteria identified in Amniotic fluid by Culture | LOINC | TRUE |  | 0.782 | 0 |
| 3019415 | Bacteria identified in Food by Culture | LOINC | TRUE |  | 0.778 | 0 |
| 3023368 | Bacteria identified in Blood by Culture | LOINC | TRUE |  | 0.775 | 6,429,010 |
| 3027813 | Mycobacterium tuberculosis DNA [Presence] in Sputum by NAA with probe detection | LOINC | TRUE |  | 0.775 | 6,650 |
| 36303760 | Microscopic observation [Presence] in Pleural fluid by Acid fast stain | LOINC | TRUE |  | 0.774 | 0 |
| 3025941 | Bacteria identified in Stool by Culture | LOINC | TRUE |  | 0.773 | 307,380 |
| 36304271 | Microscopic observation [Presence] in Lower respiratory specimen by Acid fast stain.Kinyoun | LOINC | TRUE |  | 0.773 | 0 |
| 44792847 | Tuberculosis culture | SNOMED | TRUE |  | 0.770 | 0 |
| 36304858 | Microscopic observation [Presence] in Isolate by Acid fast stain | LOINC | TRUE |  | 0.769 | 0 |
| 3027744 | Microscopic observation [Identifier] in Specimen by Acid fast stain | LOINC | TRUE |  | 0.768 | 123,230 |
| 3038590 | Bacteria identified in Semen by Culture | LOINC | TRUE |  | 0.767 | 0 |
| 763144 | Acid-fast bacteria present | SNOMED | TRUE |  | 0.766 | 0 |
| 43533982 | Bacteria identified in Mouth by Culture | LOINC | TRUE |  | 0.765 | 58,690 |
| 36660725 | Microscopic observation [Presence] in Sputum by Acid fast stain --3rd specimen | LOINC | TRUE |  | 0.765 | 0 |
| 4307445 | Acid fast bacilli culture | SNOMED | TRUE |  | 0.764 | 101,000 |
| 3016727 | Bacteria identified in Body fluid by Culture | LOINC | TRUE |  | 0.760 | 598,290 |
| 3019711 | Mycobacterium sp DNA [Presence] in Sputum by NAA with probe detection | LOINC | TRUE |  | 0.755 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 4247 | -activi |  |  | 531 | 474 | 100% | name | 100 |  |  | A[61] | -Actinomyces, viljely |  |  | Actinomyces sp identified in Specimen by Culture |
| 4248 | -candvi |  |  | 10027 | 7455 | 100% | name | 100 |  |  | N[1074];A[1177] | -Hiiva, viljely |  |  | Yeast [Presence] in Specimen by Culture |
| 4249 | -codivi |  |  | 13 | 13 | 100% | name | 100 |  |  |  | -Corynebacterium diphtheriae, viljely |  |  | Corynebacterium diphtheriae [Presence] in Specimen by Culture |
| 4250 | -gcvi |  |  | 2237 | 1087 | 100% | name | 100 |  |  | N[293];A[151];AA[149] | -Neisseria gonorrhoeae, viljely |  |  | Neisseria gonorrhoeae [Presence] in Specimen by Culture |
| 4251 | -hsvpvi |  |  | 1154 | 1039 | 100% | name | 100 |  |  | N[19];A[155] | -Herpes simplex -virus, pikaviljely |  |  | Herpes simplex virus [Presence] in Specimen by Shell vial culture |
| 4252 | -legi-o |  |  | 363 | 335 | 100% | name | 100 |  |  |  | -Legionella (kval) |  | Qualitative test (also semi-quantitative) | Legionella sp [Presence] in Specimen |
| 4253 | -legivi |  |  | 2162 | 1504 | 100% | name | 100 |  |  | N[16] | -Legionella, viljely |  |  | Legionella sp [Presence] in Specimen by Culture |
| 4254 | -listvi |  |  | 423 | 370 | 100% | name | 100 |  |  | N[85];A[7] | -Listeria, viljely |  |  | Listeria sp [Presence] in Specimen by Culture |
| 4255 | -mrsavi |  |  | 153003 | 44058 | 100% | name | 100 |  |  | N[7808];A[188] | -Staphylococcus aureus, metisilliiniresistenssi viljely |  |  | Methicillin resistant Staphylococcus aureus [Presence] in Specimen by Organism specific culture |
| 4256 | -sienvi |  |  | 11565 | 7571 | 100% | name | 100 |  |  | N[1572];A[129] | -Sieni, viljely |  |  | Fungus identified in Specimen by Culture |
| 4257 | -tbevi |  |  | 4581 | 3302 | 100% | name | 100 |  |  | A[12] | -Mycobacterium, erikoisviljely |  |  | Mycobacterium sp identified in Specimen by Culture |
| 4258 | -tbvi |  |  | 27084 | 9562 | 100% | name | 100 |  |  | N[186];A[511] | -Mycobacterium tuberculosis, viljely |  |  | Mycobacterium tuberculosis [Presence] in Specimen by Organism specific culture |
| 4259 | -tbvr |  |  | 15205 | 5687 | 100% | name | 100 |  |  | N[43] | -Mycobacterium tuberculosis, värjäys |  |  | Acid-fast bacilli [Presence] in Specimen by Acid fast stain |
| 4260 | -tbvrvi |  |  | 10031 | 6360 | 100% | name | 100 |  |  | N[2634];A[44] |  |  |  | Mycobacterium tuberculosis [Presence] in Specimen by Culture |
| 4261 | -virvi |  |  | 1654 | 1412 | 100% | name | 100 |  |  | N[32];A[9] | -Virus, viljely |  |  | Virus identified in Specimen by Culture |
| 4262 | -vrevi |  |  | 11412 | 4120 | 100% | name | 100 |  |  | N[370];A[35] | -Enterokokki, vankomysiiniresistentti, viljely |  |  | Vancomycin resistant Enterococcus [Presence] in Specimen by Organism specific culture |
| 4263 | b-tbevi |  |  | 1142 | 725 | 100% | name | 100 |  |  | N[115] | B -Mycobacterium, erikoisviljely | Blood |  | Mycobacterium sp identified in Blood by Culture |
| 4264 | ex-tbvi |  |  | 8395 | 2069 | 100% | name | 100 |  |  | N[26] | Ex-Mycobacterium tuberculosis, viljely | Expectorate (sputum) |  | Mycobacterium tuberculosis [Presence] in Sputum by Organism specific culture |
| 4265 | ex-tbvrvi |  |  | 16995 | 4296 | 100% | name | 100 |  |  | N[5169];A[586] |  | Expectorate (sputum) |  | Mycobacterium tuberculosis [Presence] in Sputum by Culture |
| 4266 | f-cldivi |  |  | 1848 | 1539 | 100% | name | 100 |  |  | N[19];A[71] | F -Clostridium difficile, viljely | Feces |  | Clostridioides difficile [Presence] in Stool by Culture |
| 4267 | f-salmvi |  |  | 33830 | 24009 | 100% | name | 99.95 |  | AF[0,0] AM[0,0] | N[3852];A[357] | F -Salmonella, viljely | Feces |  | Salmonella sp [Presence] in Stool by Culture |
| 4268 | f-shigvi |  |  | 14878 | 12667 | 100% | name | 100 |  |  | N[465];A[17] | F -Shigella, viljely | Feces |  | Shigella sp [Presence] in Stool by Culture |
| 4269 | f-virem |  |  | 30 | 30 | 100% | name | 100 |  |  |  | F -Virus, osoitus elektronimikroskopialla | Feces |  | Virus identified in Stool by Electron microscopy |
| 4270 | f-yersvi |  |  | 14747 | 12636 | 100% | name | 100 |  |  | N[464];A[110] | F -Yersinia, viljely | Feces |  | Yersinia sp [Presence] in Stool by Culture |
| 4271 | gfr-e-epi | ml/min/173m2 | ml/min/173m2 | 15 | 13 | 100% | name+unit | 0 |  |  |  |  |  |  | Glomerular filtration rate/1.73 sq M.predicted [Volume Rate/Area] in Serum or Plasma by Creatinine-based formula (CKD-EPI) |
| 4272 | mm-hygvi |  |  | 732 | 110 | 100% | name | 100 |  |  | A[130] | Mm-Hygienianäyte, viljely (äidinmaito) | Maternal milk |  | Bacteria identified in Breast milk by Culture |
| 4273 | pu-sienvi |  |  | 21673 | 11801 | 100% | name | 100 |  |  | N[2715];A[2171] | Pu-Sieni, viljely | Pus |  | Fungus identified in Pus by Culture |
| 4274 | sienvi |  |  | 5591 | 4454 | 100% | name | 100 |  |  | A[391] |  |  |  | Fungus identified in Specimen by Culture |
| 4275 | sk-sienvi |  |  | 49674 | 37814 | 100% | name | 100 |  |  | N[6760];A[9729] | Sk-Sieni, viljely | Skin |  | Fungus identified in Skin by Culture |
| 4276 | vrevi |  |  | 5662 | 1930 | 100% | name | 100 |  |  |  |  |  |  | Vancomycin resistant Enterococcus [Presence] in Specimen by Organism specific culture |

