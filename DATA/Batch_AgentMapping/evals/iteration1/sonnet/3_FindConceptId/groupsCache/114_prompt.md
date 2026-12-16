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
Here is group 114.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3020460 | C reactive protein [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 1.000 | 19,578,100 |
| 3000850 | Epithelial cells [#/volume] in Urine | LOINC | TRUE | 10*6/L | 1.000 | 667,050 |
| 1092445 | Erythrocytes [#/area] in Urine sediment | LOINC | TRUE | /[HPF] | 1.000 | 0 |
| 40764999 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine-based formula (CKD-EPI)/1.73 sq M | LOINC | TRUE | mL/min | 1.000 | 12,293,620 |
| 3032080 | INR in Blood by Coagulation assay | LOINC | TRUE | 1 | 1.000 | 116,475,150 |
| 3022948 | Iron [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 1.000 | 324,020 |
| 1092217 | Leukocytes [#/area] in Urine sediment | LOINC | TRUE | /[HPF] | 1.000 | 0 |
| 3012544 | pH of Venous blood | LOINC | TRUE | [pH] | 1.000 | 1,537,530 |
| 36660257 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine and Cystatin C-based formula (CKD-EPI)/1.73 sq M | LOINC | TRUE | mL/min | 0.983 | 5,620,990 |
| 1091617 | C reactive protein [Mass/volume] in Serum, Plasma or Blood | LOINC | TRUE | mg/L | 0.966 | 0 |
| 1619025 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine-based formula (CKD-EPI 2021)/1.73 sq M | LOINC | TRUE | mL/min | 0.962 | 19,297,660 |
| 46236952 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine-based formula (MDRD)/1.73 sq M | LOINC | TRUE | mL/min | 0.953 | 185,449,030 |
| 1092204 | Epithelial cells.squamous [#/area] in Urine sediment | LOINC | TRUE | /[HPF] | 0.951 | 0 |
| 1619026 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine and Cystatin C-based formula (CKD-EPI 2021)/1.73 sq M | LOINC | TRUE | mL/min | 0.948 | 512,980 |
| 36303797 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine-based formula (CKD-EPI)/1.73 sq M among non black population | LOINC | TRUE | mL/min | 0.946 | 25,689,800 |
| 3002400 | Iron [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.934 | 16,730,830 |
| 1091601 | Epithelial cells [#/area] in Urine sediment | LOINC | TRUE | /[LPF] | 0.933 | 0 |
| 40771922 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by based on 1.73 sq M | LOINC | TRUE | mL/min | 0.932 | 407,178,970 |
| 3965919 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine, Cystatin C and Urea-based formula (CKiD)/1.73 sq M | LOINC | TRUE | mL/min | 0.931 | 0 |
| 3030104 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine-based formula (Schwartz)/1.73 sq M | LOINC | TRUE | mL/min | 0.929 | 300,519,620 |
| 3051014 | Leukocytes [#/area] in Urine sediment by Automated count | LOINC | TRUE | /[HPF] | 0.924 | 1,429,420 |
| 36303442 | Epithelial cells [#/volume] in Urine by Automated | LOINC | TRUE | 10*6/L | 0.919 | 211,150 |
| 46234770 | C reactive protein [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.918 | 0 |
| 3004391 | Epithelial cells [#/volume] in Urine by Manual count | LOINC | TRUE | 10*6/L | 0.915 | 139,050 |
| 3048402 | Erythrocytes [#/area] in Urine sediment by Automated count | LOINC | TRUE | /[HPF] | 0.913 | 1,298,800 |
| 1092420 | Epithelial cells.non-squamous [#/area] in Urine sediment | LOINC | TRUE | /[HPF] | 0.912 | 0 |
| 3010156 | C reactive protein [Mass/volume] in Serum or Plasma by High sensitivity method | LOINC | TRUE | mg/L | 0.905 | 6,953,000 |
| 648940 | C reactive protein [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.900 | 0 |
| 1092301 | Erythrocytes [#/volume] in Urine sediment | LOINC | TRUE | 10*12/L | 0.900 | 0 |
| 3029162 | Epithelial cells.squamous [#/area] in Urine sediment by Automated count | LOINC | TRUE | /[HPF] | 0.897 | 6,848,910 |
| 3035583 | Leukocytes [#/area] in Urine sediment by Microscopy high power field | LOINC | TRUE | /[HPF] | 0.895 | 76,162,200 |
| 3043507 | Leukocytes [#/area] in Urine sediment by Microscopy low power field | LOINC | TRUE | /[LPF] | 0.894 | 29,270 |
| 3051387 | C reactive protein [Mass/volume] in Capillary blood | LOINC | TRUE | mg/L | 0.889 | 164,060 |
| 1616438 | pH of Central venous blood | LOINC | TRUE | [pH] | 0.888 | 0 |
| 1469985 | C reactive protein [Mass/volume] in Serum, Plasma or Blood by Rapid immunoassay | LOINC | TRUE | mg/L | 0.888 | 0 |
| 3018095 | Leukocytes [#/volume] in Urine | LOINC | TRUE | 10*6/L | 0.888 | 1,687,850 |
| 3009220 | Epithelial cells.squamous [#/volume] in Urine sediment | LOINC | TRUE | 10*3/L | 0.886 | 4,177,890 |
| 645187 | Iron [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.884 | 0 |
| 3035124 | Erythrocytes [#/area] in Urine sediment by Microscopy high power field | LOINC | TRUE | /[HPF] | 0.884 | 72,649,860 |
| 3012388 | pH of Mixed venous blood | LOINC | TRUE | [pH] | 0.883 | 409,190 |
| 3028766 | C reactive protein [Titer] in Serum or Plasma | LOINC | TRUE | 1 | 0.881 | 59,270 |
| 3035320 | C reactive protein [Mass/volume] in Body fluid | LOINC | TRUE | mg/L | 0.879 | 3,540,080 |
| 1091831 | Leukocytes [#/area] in Urine by Computer assisted method | LOINC | TRUE | /[HPF] | 0.878 | 0 |
| 3046731 | Epithelial cells.squamous [#/area] in Urine sediment by Microscopy low power field | LOINC | TRUE | /[LPF] | 0.877 | 154,750 |
| 3043745 | Rheumatoid factor [Presence] in Serum | LOINC | TRUE |  | 0.873 | 580,460 |
| 3050004 | Rheumatoid factor and Cyclic citrullinated peptide IgG Ab [Interpretation] in Serum | LOINC | TRUE |  | 0.871 | 0 |
| 3020297 | Epithelial cells.renal [#/volume] in Urine sediment | LOINC | TRUE | 10*3/L | 0.870 | 71,820 |
| 3000965 | C reactive protein [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.870 | 131,460 |
| 3001008 | Epithelial cells.squamous [#/area] in Urine sediment by Microscopy high power field | LOINC | TRUE | /[HPF] | 0.870 | 11,910,750 |
| 1091765 | Leukocyte clumps [#/area] in Urine sediment | LOINC | TRUE | /[HPF] | 0.868 | 0 |
| 3040554 | Leukocytes [#/area] in Urethra by Wet preparation | LOINC | TRUE | /[HPF] | 0.866 | 0 |
| 3029879 | Epithelial cells.squamous [#/volume] in Urine by Automated count | LOINC | TRUE | 10*6/L | 0.866 | 208,750 |
| 1092035 | Epithelial cells.squamous [#/area] in Urine by Computer assisted method | LOINC | TRUE | /[HPF] | 0.865 | 0 |
| 3007307 | Food Allergen Mix fx73 (Beef+Chicken+Pork) IgE Ab [Presence] in Serum by Multidisk | LOINC | TRUE |  | 0.864 | 0 |
| 3026797 | Rheumatoid factor [Titer] in Serum | LOINC | TRUE | 1 | 0.862 | 174,500 |
| 3046728 | Iron [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.861 | 2,930 |
| 3010424 | Ferritin [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 0.859 | 132,980 |
| 3047166 | Epithelial cells [#/area] in Urine sediment by Automated count | LOINC | TRUE | /[HPF] | 0.858 | 162,840 |
| 3002582 | Erythrocytes [#/volume] in Urine | LOINC | TRUE | 10*6/L | 0.857 | 2,559,630 |
| 3041412 | Epithelial cells.non-squamous [#/area] in Urine sediment by Automated count | LOINC | TRUE | /[HPF] | 0.856 | 186,910 |
| 647892 | Leukocytes [Measurement] in Urine sediment | LOINC | FALSE |  | 0.856 | 0 |
| 3030306 | Epithelial cells.non-squamous [#/volume] in Urine by Automated count | LOINC | TRUE | 10*6/L | 0.854 | 33,740 |
| 646959 | Rheumatoid factor [Measurement] in Serum | LOINC | FALSE |  | 0.853 | 0 |
| 3051593 | INR in Capillary blood by Coagulation assay | LOINC | TRUE |  | 0.853 | 220,360 |
| 3009176 | Food Allergen Mix 5 (Peanut+Cow milk+Egg white+Cod+Soybean+Wheat) IgE Ab [Presence] in Serum by Multidisk | LOINC | TRUE |  | 0.847 | 0 |
| 3021862 | Iron [Interpretation] in Serum or Plasma | LOINC | TRUE |  | 0.845 | 78,030 |
| 21492950 | Food Allergen Mix fx73 (Beef+Chicken+Pork) IgE Ab RAST class [Presence] in Serum by Multidisk | LOINC | TRUE |  | 0.844 | 0 |
| 1091058 | Erythrocyte [#/area] in Urine by Computer assisted method | LOINC | TRUE | /[HPF] | 0.843 | 0 |
| 36032273 | Leukocytes [#/area] in Prostatic fluid by Light microscopy | LOINC | TRUE | 1 | 0.843 | 0 |
| 3032491 | Iron [Mass/volume] in Serum or Plasma --1st specimen | LOINC | TRUE | ug/L | 0.842 | 0 |
| 3022670 | pH of Venous cord blood | LOINC | TRUE | [pH] | 0.841 | 114,270 |
| 3002903 | Transferrin [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.840 | 35,660 |
| 3013236 | Food Allergen Mix 5 (Peanut+Cow milk+Egg white+Cod+Soybean+Wheat) IgE Ab RAST class [Presence] in Serum by Multidisk | LOINC | TRUE |  | 0.839 | 2,140 |
| 3052662 | Ceruloplasmin [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.839 | 0 |
| 1246796 | Rheumatoid factor in serum | SNOMED | TRUE |  | 0.838 | 0 |
| 1989137 | Erythrocytes.non-dysmorphic [#/area] in Urine sediment by Computer assisted method | LOINC | TRUE | /[HPF] | 0.837 | 0 |
| 3031053 | Iron [Mass/volume] in Serum or Plasma --5th specimen | LOINC | TRUE | ug/L | 0.833 | 0 |
| 647537 | Epithelial cells [Measurement] in Urine sediment | LOINC | FALSE |  | 0.833 | 0 |
| 42528735 | Food Allergen Mix 75 (Cow milk+Egg white+Cod+Wheat) IgE Ab [Presence] in Serum by Multidisk | LOINC | TRUE |  | 0.833 | 0 |
| 1091059 | Erythrocytes [Presence] in Urine sediment | LOINC | TRUE |  | 0.832 | 0 |
| 3009297 | Food Allergen Mix F (Buckwheat+Soybean+Rice+Sesame seed+Wheat) IgE Ab [Presence] in Serum by Multidisk | LOINC | TRUE |  | 0.826 | 0 |
| 42528736 | Food Allergen Mix 75 (Cow milk+Egg white+Cod+Wheat) IgE Ab RAST class [Presence] in Serum by Multidisk | LOINC | TRUE |  | 0.823 | 0 |
| 3027686 | Food Allergen Mix A (Peanut+Cow milk+Egg white+Soybean+Wheat) IgE Ab [Presence] in Serum by Multidisk | LOINC | TRUE |  | 0.823 | 0 |
| 3002280 | Food Allergen Mix 10 (Beef+Chicken meat+Egg yolk+Pork+Turkey meat) IgE Ab [Presence] in Serum by Multidisk | LOINC | TRUE |  | 0.819 | 0 |
| 3005409 | Food Allergen Mix G (Beef+Chicken meat+Pork+Plaice) IgE Ab [Presence] in Serum by Multidisk | LOINC | TRUE |  | 0.819 | 0 |
| 3001494 | Erythrocytes [#/volume] in Urine sediment by Microscopy high power field | LOINC | TRUE | 10*3/L | 0.817 | 12,195,060 |
| 646400 | Rheumatoid factor IgM [Measurement] in Serum | LOINC | FALSE |  | 0.814 | 0 |
| 44806428 | pH of umbilical cord venous blood | SNOMED | TRUE |  | 0.811 | 0 |
| 3030625 | Rheumatoid factor IgG [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.808 | 37,100 |
| 3042605 | INR in Platelet poor plasma or blood by Coagulation assay | LOINC | TRUE | 1 | 0.808 | 1,518,890 |
| 3010421 | pH of Blood | LOINC | TRUE | [pH] | 0.806 | 3,403,090 |
| 3022632 | Rheumatoid factor IgM [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.803 | 53,760 |
| 3024253 | Rheumatoid factor [Titer] in Serum by Nephelometry | LOINC | TRUE | 1 | 0.802 | 32,800 |
| 3012886 | Rheumatoid factor [Presence] in Serum by Latex agglutination | LOINC | TRUE |  | 0.800 | 190,790 |
| 3019977 | pH of Arterial blood | LOINC | TRUE | [pH] | 0.791 | 28,990,570 |
| 3009343 | pH of Capillary blood | LOINC | TRUE | [pH] | 0.786 | 682,320 |
| 3022217 | INR in Platelet poor plasma by Coagulation assay | LOINC | TRUE | 1 | 0.771 | 72,776,170 |
| 3013466 | aPTT in Blood by Coagulation assay | LOINC | TRUE | s | 0.768 | 41,598,930 |
| 606776 | Finding of venous blood pH | SNOMED | TRUE |  | 0.756 | 0 |
| 3002417 | Prothrombin time (PT) in Blood by Coagulation assay | LOINC | TRUE | s | 0.754 | 7,019,740 |
| 3038999 | pH of Venous blood adjusted to patient's actual temperature | LOINC | TRUE | [pH] | 0.743 | 404,160 |
| 3016290 | aPTT in Control Blood by Coagulation assay | LOINC | TRUE | s | 0.720 | 48,490 |
| 40758476 | Ecarin clotting time (ECT) in Blood by Coagulation assay | LOINC | TRUE | s | 0.712 | 0 |
| 40763950 | INR in Platelet poor plasma from Fetus by Coagulation assay | LOINC | TRUE | 1 | 0.697 | 0 |
| 3053181 | Prothrombin time (PT) in Capillary blood by Coagulation assay | LOINC | TRUE | s | 0.695 | 192,170 |
| 3012651 | Region of interest Length by US | LOINC | TRUE |  | 0.674 | 0 |
| 3010804 | Urinary bladder Length by US | LOINC | TRUE |  | 0.666 | 0 |
| 3004619 | Region of interest Length/Length 2 by US | LOINC | TRUE |  | 0.659 | 0 |
| 3046838 | Edema site | LOINC | TRUE |  | 0.642 | 0 |
| 36769856 | Edema | Cancer Modifier | TRUE |  | 0.636 | 0 |
| 3011060 | Kidney - left Length by US | LOINC | TRUE |  | 0.634 | 0 |
| 3024426 | Kidney - right Length by US | LOINC | TRUE |  | 0.632 | 0 |
| 40762193 | Heart valve A-wave amplitude [Length] by US | LOINC | TRUE |  | 0.631 | 0 |
| 40762202 | Heart valve Leaflet separation [Length] by US | LOINC | TRUE |  | 0.623 | 0 |
| 3019504 | Urinary bladder Height by US | LOINC | TRUE |  | 0.623 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3125 | -niskaturvotus | mm | mm | 824 | 801 | 89% | name+unit+values | 0 | [0.9, 1.04, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7, 1.9] |  | N[9] |  |  |  | Edema [Length] by US |
| 3126 | ckd-epi-yhtälö | ml/min/173m2 | ml/min/173m2 | 12952 | 2200 | 100% | name+unit+values | 0 | [38, 50, 59, 66, 72, 79, 85, 91, 99] | AF[62.97,] AM[62.46,] | N[134];A[4541] |  |  |  | Glomerular filtration rate/1.73 sq M.predicted [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine-based formula (CKD-EPI) |
| 3127 | crp-pikatesti | mg/l | mg/l | 363 | 232 | 85% | name+unit+values | 0 | [5, 5, 5, 7, 8, 12, 17, 26, 42] | AF[0,10] | N[295];A[61];H[7] |  |  |  | C reactive protein [Mass/volume] in Serum or Plasma |
| 3128 | crp-pikatesti |  |  | 66 | 57 | 15% | name | 100 |  | AF[0,10] | N[66] |  |  |  | C reactive protein [Mass/volume] in Serum or Plasma |
| 3129 | crppikatutkimus | mg/l | mg/l | 6 | 6 | 100% | name+unit | 0 |  |  | N[6] |  |  |  | C reactive protein [Mass/volume] in Serum or Plasma |
| 3130 | crppikatutkimusoma | mg/l | mg/l | 159 | 123 | 78% | name+unit+values | 0 | [5, 5, 5, 6, 8, 10, 13, 20, 42] |  |  |  |  |  | C reactive protein [Mass/volume] in Serum or Plasma |
| 3131 | crppikatutkimusoma |  |  | 46 | 42 | 22% | name | 100 |  |  | N[46] |  |  |  | C reactive protein [Mass/volume] in Serum or Plasma |
| 3132 | epiteelit | e6/l | e6/l | 8173 | 4592 | 96% | name+unit+values | 0.06 | [0.3, 0.6, 1, 1.5, 2.2, 3.2, 5, 8.9, 18.9] | AF[0,10] AM[0,10] MF[0,10] MM[0,10] | N[6487];A[890];H[572] |  |  |  | Epithelial cells [#/volume] in Urine |
| 3133 | fp-rauta(osat.) | umol/l | umol/l | 398 | 300 | 100% | name+unit+values | 0 | [9, 12, 14, 15, 17, 18, 19, 22, 25] | AF[9,34] AM[9,34] | N[348];A[50] |  | Fasting plasma |  | Iron [Moles/volume] in Serum or Plasma |
| 3134 | fs-reuma,lausunto |  |  | 66 | 65 | 100% | name | 100 |  |  | A[36] |  | Fasting serum |  | Rheumatoid factor [Interpretation] in Serum |
| 3135 | inrvieritesti | inr | inr | 244 | 23 | 92% | name+unit | 1.23 |  |  |  |  |  |  | INR in Blood by Coagulation assay |
| 3136 | inrvieritesti |  |  | 20 | 6 | 8% | name | 100 |  |  |  |  |  |  | INR in Blood by Coagulation assay |
| 3137 | rauta(4529fp-fe) | umol/l | umol/l | 42 | 32 | 100% | name+unit | 0 |  | AF[9,34] AM[9,34] | N[27];A[15] |  |  |  | Iron [Moles/volume] in Serum or Plasma |
| 3138 | rauta(fe) | umol/l | umol/l | 27 | 16 | 100% | name+unit | 0 |  | AF[9,34] AM[9,34] |  |  |  |  | Iron [Moles/volume] in Serum or Plasma |
| 3139 | ruokafx5 |  |  | 31 | 31 | 100% | name | 100 |  |  |  |  |  |  | Food allergen mix fx5 IgE [Presence] in Serum |
| 3140 | u-epiteelit | e6/l | e6/l | 4206 | 2401 | 99% | name+unit+values | 0.02 | [0.2, 0.4, 0.8, 1.2, 1.7, 2.5, 3.7, 6, 12.9] | AF[0,10] AM[0,10] | N[771];A[462] |  | Urine |  | Epithelial cells [#/volume] in Urine |
| 3141 | u-epiteelit |  |  | 46 | 43 | 1% | name | 100 |  | AM[0,10] |  |  | Urine |  | Epithelial cells [#/volume] in Urine |
| 3142 | u-levyepiteelit | u/field | u/field | 77 | 65 | 83% | name+unit+values | 0 | [0, 0, 0, 0, 0, 0, 0, 1, 2] |  | N[77] |  | Urine |  | Squamous epithelial cells [#/area] in Urine sediment |
| 3143 | u-sakka,eryt | u/field | u/field | 1249 | 652 | 91% | name+unit+values | 0 | [0, 0, 0, 0, 1, 1, 2, 3, 7] | AF[0,2] AM[0,2] | N[59];H[27] |  | Urine |  | Erythrocytes [#/area] in Urine sediment |
| 3144 | u-sakka,eryt |  |  | 121 | 84 | 9% | name | 100 |  | AF[0,2] AM[0,2] |  |  | Urine |  | Erythrocytes [#/area] in Urine sediment |
| 3145 | u-sakka,leuk | u/field | u/field | 1089 | 623 | 81% | name+unit+values | 0 | [0, 0, 0, 0, 0, 1, 2, 5, 10] | AF[0,4] AM[0,4] | N[75];H[10] |  | Urine |  | Leukocytes [#/area] in Urine sediment |
| 3146 | u-sakka,leuk |  |  | 261 | 141 | 19% | name | 100 |  | AF[0,4] AM[0,4] |  |  | Urine |  | Leukocytes [#/area] in Urine sediment |
| 3147 | vb-happamuusaste |  |  | 8 | 8 | 0% | name | 100 |  |  |  |  | Venous blood |  | pH of Venous blood |

