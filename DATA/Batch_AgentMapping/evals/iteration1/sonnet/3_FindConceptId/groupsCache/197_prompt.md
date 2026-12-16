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
Here is group 197.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3034485 | Albumin/Creatinine [Mass Ratio] in Urine | LOINC | TRUE | /10*3 | 1.000 | 18,042,310 |
| 3026008 | Bacteria identified in Urine by Culture | LOINC | TRUE |  | 1.000 | 49,285,820 |
| 3010838 | Calcium [Moles/time] in 24 hour Urine | LOINC | TRUE | mmol/(24.h) | 1.000 | 18,770 |
| 3028653 | Carboxyhemoglobin/Hemoglobin.total in Arterial blood | LOINC | TRUE | % | 1.000 | 4,826,990 |
| 3010517 | Carboxyhemoglobin/Hemoglobin.total in Venous blood | LOINC | TRUE | % | 1.000 | 328,480 |
| 3000850 | Epithelial cells [#/volume] in Urine | LOINC | TRUE | 10*6/L | 1.000 | 667,050 |
| 40764999 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine-based formula (CKD-EPI)/1.73 sq M | LOINC | TRUE | mL/min | 1.000 | 12,293,620 |
| 1092199 | Hyaline casts [#/volume] in Urine | LOINC | TRUE | 10*6/L | 1.000 | 0 |
| 3033836 | Magnesium [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 1.000 | 312,000 |
| 3018418 | pH of Serum or Plasma | LOINC | TRUE | [pH] | 1.000 | 2,714,570 |
| 3005456 | Potassium [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 1.000 | 7,525,580 |
| 4147583 | Specific gravity of urine | SNOMED | TRUE |  | 1.000 | 0 |
| 3019050 | Tissue transglutaminase IgA Ab [Units/volume] in Serum | LOINC | TRUE | [arb'U]/L | 1.000 | 942,420 |
| 3037467 | Urinalysis macro (dipstick) panel - Urine | LOINC | TRUE |  | 1.000 | 282,360 |
| 36660257 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine and Cystatin C-based formula (CKD-EPI)/1.73 sq M | LOINC | TRUE | mL/min | 0.983 | 5,620,990 |
| 3046870 | Tissue transglutaminase IgG Ab [Units/volume] in Serum | LOINC | TRUE | [arb'U] | 0.976 | 388,190 |
| 3046538 | Tissue transglutaminase IgA Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | [arb'U]/L | 0.963 | 125,340 |
| 1619025 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine-based formula (CKD-EPI 2021)/1.73 sq M | LOINC | TRUE | mL/min | 0.962 | 19,297,660 |
| 3000819 | Albumin/Creatinine [Mass Ratio] in 24 hour Urine | LOINC | TRUE | /10*3 | 0.958 | 137,720 |
| 3009630 | Calcium [Moles/volume] in 24 hour Urine | LOINC | TRUE | mmol/L | 0.958 | 0 |
| 3020682 | Albumin/Creatinine [Ratio] in Urine | LOINC | TRUE | g/mol | 0.957 | 547,330 |
| 46236952 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine-based formula (MDRD)/1.73 sq M | LOINC | TRUE | mL/min | 0.953 | 185,449,030 |
| 1619026 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine and Cystatin C-based formula (CKD-EPI 2021)/1.73 sq M | LOINC | TRUE | mL/min | 0.948 | 512,980 |
| 3002812 | Albumin/Creatinine [Molar ratio] in Urine | LOINC | TRUE | /10*3 | 0.948 | 77,890 |
| 40759657 | Tissue transglutaminase IgG Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | [arb'U] | 0.947 | 31,580 |
| 36303797 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine-based formula (CKD-EPI)/1.73 sq M among non black population | LOINC | TRUE | mL/min | 0.946 | 25,689,800 |
| 3023081 | Carboxyhemoglobin/Hemoglobin.total in Blood | LOINC | TRUE | % | 0.946 | 1,158,940 |
| 3020564 | Creatinine [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.945 | 6,797,280 |
| 3036688 | Tissue transglutaminase IgM Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.945 | 20,170 |
| 3027300 | Silver Birch IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.941 | 214,120 |
| 37173201 | Albumin/creatinine mass concentration ratio in urine | SNOMED | TRUE |  | 0.940 | 0 |
| 3041568 | Calcium [Moles/time] in 12 hour Urine | LOINC | TRUE | mmol/(24.h) | 0.937 | 0 |
| 3019550 | Sodium [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.935 | 410,617,930 |
| 40771922 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by based on 1.73 sq M | LOINC | TRUE | mL/min | 0.932 | 407,178,970 |
| 647325 | Tissue transglutaminase IgG Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.931 | 0 |
| 3965919 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine, Cystatin C and Urea-based formula (CKiD)/1.73 sq M | LOINC | TRUE | mL/min | 0.931 | 0 |
| 3030104 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine-based formula (Schwartz)/1.73 sq M | LOINC | TRUE | mL/min | 0.929 | 300,519,620 |
| 36305056 | Carboxyhemoglobin/Hemoglobin.total in Arterial blood by Pulse oximetry | LOINC | TRUE |  | 0.927 | 0 |
| 40762887 | Creatinine [Moles/volume] in Blood | LOINC | TRUE | umol/L | 0.925 | 192,550 |
| 1616670 | Carboxyhemoglobin/Hemoglobin.total in Central venous blood | LOINC | TRUE | % | 0.923 | 0 |
| 3034683 | White Birch IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.923 | 33,280 |
| 649500 | Albumin/Creatinine [Measurement] in Urine | LOINC | FALSE |  | 0.923 | 0 |
| 46235076 | Creatinine [Moles/volume] in Serum, Plasma or Blood | LOINC | TRUE | umol/L | 0.921 | 40,030 |
| 3009220 | Epithelial cells.squamous [#/volume] in Urine sediment | LOINC | TRUE | 10*3/L | 0.921 | 4,177,890 |
| 46235897 | Albumin/Creatinine [Ratio] in 24 hour Urine | LOINC | TRUE | g/mol | 0.919 | 0 |
| 46235078 | Potassium [Moles/volume] in Serum, Plasma or Blood | LOINC | TRUE | mmol/L | 0.919 | 3,040,140 |
| 36303442 | Epithelial cells [#/volume] in Urine by Automated | LOINC | TRUE | 10*6/L | 0.919 | 211,150 |
| 1469831 | Hyaline casts [#/volume] in Urine sediment by Automated count | LOINC | TRUE | 10*6/L | 0.917 | 0 |
| 3009451 | Bacteria identified in 24 hour Urine by Culture | LOINC | TRUE |  | 0.916 | 46,470 |
| 3004391 | Epithelial cells [#/volume] in Urine by Manual count | LOINC | TRUE | 10*6/L | 0.915 | 139,050 |
| 3007687 | Calcium [Mass/time] in 24 hour Urine | LOINC | TRUE | mg/(24.h) | 0.915 | 420,040 |
| 3039921 | Calcium [Moles/time] in 1 hour Urine | LOINC | TRUE | mmol/(24.h) | 0.914 | 0 |
| 3000285 | Sodium [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.913 | 15,852,820 |
| 3034030 | Carboxyhemoglobin/Hemoglobin.total in Mixed venous blood | LOINC | TRUE | % | 0.912 | 11,410 |
| 3024317 | Carboxyhemoglobin/Hemoglobin.total in Capillary blood | LOINC | TRUE | % | 0.911 | 4,530 |
| 46235784 | Sodium [Moles/volume] in Serum, Plasma or Blood | LOINC | TRUE | mmol/L | 0.910 | 35,200 |
| 3043409 | Potassium [Moles/volume] in Arterial blood | LOINC | TRUE | mmol/L | 0.909 | 4,817,960 |
| 40766251 | Carboxyhemoglobin/Hemoglobin.total in Venous cord blood | LOINC | TRUE | % | 0.907 | 0 |
| 3041354 | Potassium [Moles/volume] in Venous blood | LOINC | TRUE | mmol/L | 0.906 | 4,832,210 |
| 3030981 | Hyaline casts [#/volume] in Urine by Automated count | LOINC | TRUE | 10*6/L | 0.905 | 813,770 |
| 647093 | Tissue transglutaminase IgA Ab [Measurement] in Serum | LOINC | FALSE |  | 0.904 | 0 |
| 3001802 | Microalbumin/Creatinine [Mass Ratio] in Urine | LOINC | TRUE | /10*3 | 0.903 | 17,752,190 |
| 40766250 | Carboxyhemoglobin/Hemoglobin.total in Arterial cord blood | LOINC | TRUE | % | 0.903 | 0 |
| 36306016 | Hyaline casts [#/area] in Urine sediment | LOINC | TRUE | /[LPF] | 0.903 | 78,630 |
| 3019479 | Bacteria # 2 identified in Urine by Culture | LOINC | TRUE |  | 0.896 | 9,020 |
| 3009508 | Creatinine [Moles/volume] in Urine | LOINC | TRUE | mmol/L | 0.895 | 880,220 |
| 3014320 | Bacteria identified in Urethra by Culture | LOINC | TRUE |  | 0.893 | 45,780 |
| 3027908 | Berry IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.892 | 0 |
| 648276 | Silver Birch IgE Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.892 | 0 |
| 42869639 | Carboxyhemoglobin/Hemoglobin.total [Pure mass fraction] in Venous blood | LOINC | TRUE |  | 0.892 | 0 |
| 3000837 | Albumin/Creatinine [Presence] in Urine by Test strip | LOINC | TRUE |  | 0.891 | 19,700 |
| 3006916 | Magnesium [Mass/volume] in Blood | LOINC | TRUE | mg/L | 0.888 | 1,512,470 |
| 3964702 | Creatinine [Moles/volume] in Venous blood | LOINC | TRUE | umol/L | 0.888 | 0 |
| 1091601 | Epithelial cells [#/area] in Urine sediment | LOINC | TRUE | /[LPF] | 0.888 | 0 |
| 40760140 | CBC W Auto Differential panel - Blood | LOINC | TRUE |  | 0.887 | 613,875,770 |
| 3017730 | Calcium [Mass/volume] in 24 hour Urine | LOINC | TRUE | mg/L | 0.886 | 117,290 |
| 3003392 | Bacteria # 4 identified in Urine by Culture | LOINC | TRUE |  | 0.885 | 8,980 |
| 3023103 | Potassium [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.885 | 421,865,550 |
| 3026726 | Creatinine [Moles/volume] in Specimen | LOINC | TRUE | umol/L | 0.884 | 17,660 |
| 42869644 | Carboxyhemoglobin/Hemoglobin.total [Pure mass fraction] in Arterial blood | LOINC | TRUE |  | 0.883 | 0 |
| 3012095 | Magnesium [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.882 | 4,765,280 |
| 646194 | Tissue transglutaminase IgG Ab [Measurement] in Serum | LOINC | FALSE |  | 0.882 | 0 |
| 3037459 | Creatinine [Moles/volume] in Body fluid | LOINC | TRUE | umol/L | 0.881 | 1,900 |
| 3036243 | Potassium [Moles/volume] in Body fluid | LOINC | TRUE | mmol/L | 0.881 | 9,793,470 |
| 3029879 | Epithelial cells.squamous [#/volume] in Urine by Automated count | LOINC | TRUE | 10*6/L | 0.881 | 208,750 |
| 3004741 | Calcium [Moles/time] in 2 hour Urine --12 hours fasting | LOINC | TRUE | mmol/(24.h) | 0.879 | 0 |
| 3046484 | Bacteria # 8 identified in Urine by Culture | LOINC | TRUE |  | 0.879 | 0 |
| 3045335 | Bacteria # 7 identified in Urine by Culture | LOINC | TRUE |  | 0.879 | 0 |
| 3003113 | Bacteria # 5 identified in Urine by Culture | LOINC | TRUE |  | 0.878 | 0 |
| 3040893 | Potassium [Moles/volume] in Capillary blood | LOINC | TRUE | mmol/L | 0.877 | 544,310 |
| 3005024 | Bacteria # 3 identified in Urine by Culture | LOINC | TRUE |  | 0.877 | 8,980 |
| 3002013 | Bacteria # 6 identified in Urine by Culture | LOINC | TRUE |  | 0.876 | 0 |
| 3041473 | Sodium [Moles/volume] in Venous blood | LOINC | TRUE | mmol/L | 0.871 | 118,510 |
| 3020297 | Epithelial cells.renal [#/volume] in Urine sediment | LOINC | TRUE | 10*3/L | 0.870 | 71,820 |
| 37164053 | Calcium molar concentration in 24 hr urine | SNOMED | TRUE |  | 0.868 | 0 |
| 3037820 | Gliadin IgA Ab [Units/volume] in Serum | LOINC | TRUE | [arb'U]/L | 0.867 | 78,960 |
| 3043706 | Sodium [Moles/volume] in Arterial blood | LOINC | TRUE | mmol/L | 0.867 | 2,453,870 |
| 3022810 | Sodium [Moles/volume] in Body fluid | LOINC | TRUE | mmol/L | 0.867 | 1,226,520 |
| 3018133 | Calcium [Moles/volume] in Urine | LOINC | TRUE | mmol/L | 0.867 | 17,260 |
| 3033171 | Tissue transglutaminase IgA Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.866 | 51,640 |
| 3003524 | Yew IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.865 | 0 |
| 36031523 | Indoor respiratory allergen IgE panel - Serum | LOINC | TRUE |  | 0.865 | 0 |
| 3015711 | Magnesium [Moles/volume] in Body fluid | LOINC | TRUE | mmol/L | 0.865 | 18,910 |
| 3005199 | Silver Birch recombinant (rBet v) 1 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.865 | 0 |
| 3022826 | Microalbumin/Creatinine [Ratio] in Urine | LOINC | TRUE | g/mol | 0.863 | 527,850 |
| 3038702 | Sodium [Moles/volume] in Capillary blood | LOINC | TRUE | mmol/L | 0.862 | 544,340 |
| 3000214 | Silver Birch recombinant (rBet v) 2 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.861 | 2,700 |
| 21490733 | Potassium [Mass/volume] in Blood | LOINC | TRUE | mg/L | 0.860 | 365,070 |
| 3017170 | Calcium [Mass/time] in 12 hour Urine | LOINC | TRUE | mg/(24.h) | 0.860 | 0 |
| 42870592 | CBC W Differential panel, method unspecified - Blood | LOINC | TRUE |  | 0.859 | 15,180,960 |
| 1092204 | Epithelial cells.squamous [#/area] in Urine sediment | LOINC | TRUE | /[HPF] | 0.859 | 0 |
| 3027065 | Silver Birch IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.858 | 0 |
| 3006888 | Blackberry IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.858 | 3,850 |
| 42528750 | Silver Birch recombinant (rBet v) 6 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*6.[iU]/L | 0.857 | 0 |
| 42869642 | Carboxyhemoglobin/Hemoglobin.total [Pure mass fraction] in Arterial cord blood | LOINC | TRUE |  | 0.857 | 0 |
| 1988296 | Hyaline-granular casts [#/volume] in Urine sediment by Computer assisted method | LOINC | TRUE | 10*6/L | 0.854 | 0 |
| 3030306 | Epithelial cells.non-squamous [#/volume] in Urine by Automated count | LOINC | TRUE | 10*6/L | 0.854 | 33,740 |
| 3008455 | Magnesium [Moles/volume] in Red Blood Cells | LOINC | TRUE | mmol/L | 0.850 | 24,230 |
| 42869640 | Carboxyhemoglobin/Hemoglobin.total [Pure mass fraction] in Mixed venous blood | LOINC | TRUE |  | 0.849 | 0 |
| 44787055 | CBC W Differential panel - Cord blood | LOINC | TRUE |  | 0.848 | 1,890 |
| 3043722 | Hyaline casts [#/area] in Urine sediment by Automated count | LOINC | TRUE | /[HPF] | 0.845 | 6,848,910 |
| 3013823 | Potassium [Moles/volume] in Red Blood Cells | LOINC | TRUE | mmol/L | 0.845 | 2,130 |
| 3047166 | Epithelial cells [#/area] in Urine sediment by Automated count | LOINC | TRUE | /[HPF] | 0.844 | 162,840 |
| 3016038 | Potassium [Moles/volume] in Urine | LOINC | TRUE | mmol/L | 0.844 | 589,080 |
| 1260102 | Creatinine [Moles/volume] in Serum or Plasma by LC/MS/MS | LOINC | TRUE | umol/L | 0.843 | 0 |
| 3050687 | CBC WO Differential panel - Cord blood | LOINC | TRUE |  | 0.843 | 2,670 |
| 3013539 | Creatinine [Moles/volume] in 24 hour Urine | LOINC | TRUE | umol/L | 0.840 | 6,710 |
| 3050153 | Food allergen panel - Serum | LOINC | TRUE |  | 0.838 | 31,430 |
| 3041735 | Creatinine [Moles/volume] in Serum or Plasma --baseline | LOINC | TRUE | umol/L | 0.837 | 0 |
| 1091481 | Hyaline casts [Presence] in Urine sediment | LOINC | TRUE |  | 0.834 | 0 |
| 3025665 | Magnesium [Moles/volume] in Specimen | LOINC | TRUE | mmol/L | 0.833 | 7,170 |
| 647537 | Epithelial cells [Measurement] in Urine sediment | LOINC | FALSE |  | 0.833 | 0 |
| 3026681 | Sodium [Moles/volume] in Specimen | LOINC | TRUE | mmol/L | 0.833 | 34,440 |
| 40766216 | Nut allergen panel - Serum | LOINC | TRUE |  | 0.827 | 0 |
| 3017400 | Magnesium [Moles/volume] in Urine | LOINC | TRUE | mmol/L | 0.825 | 5,780 |
| 3041250 | Core respiratory allergens panel - Serum | LOINC | TRUE |  | 0.825 | 0 |
| 3046561 | Hyaline casts [#/area] in Urine sediment by Microscopy high power field | LOINC | TRUE | /[HPF] | 0.825 | 1,335,990 |
| 3003181 | Sodium [Moles/volume] in Urine | LOINC | TRUE | mmol/L | 0.825 | 2,477,530 |
| 3034076 | Specific gravity of 24 hour Urine | LOINC | TRUE |  | 0.823 | 8,130 |
| 1091227 | Hyaline casts [#/area] in Urine by Computer assisted method | LOINC | TRUE | /[HPF] | 0.823 | 0 |
| 1092420 | Epithelial cells.non-squamous [#/area] in Urine sediment | LOINC | TRUE | /[HPF] | 0.823 | 0 |
| 647683 | Hyaline casts [Measurement] in Urine sediment | LOINC | FALSE |  | 0.822 | 0 |
| 3001838 | Sodium [Moles/volume] in Red Blood Cells | LOINC | TRUE | mmol/L | 0.822 | 32,160 |
| 3029162 | Epithelial cells.squamous [#/area] in Urine sediment by Automated count | LOINC | TRUE | /[HPF] | 0.821 | 6,848,910 |
| 35609595 | Urine specific gravity | SNOMED | TRUE |  | 0.820 | 0 |
| 3019150 | Specific gravity of Urine by Refractometry | LOINC | TRUE | 1 | 0.819 | 3,768,370 |
| 37172764 | Magnesium molar concentration in blood | SNOMED | TRUE |  | 0.815 | 0 |
| 3050426 | Respiratory allergen panel, US - Southern Florida - Serum | LOINC | TRUE |  | 0.805 | 0 |
| 3049219 | Respiratory allergen panel, US - Central Florida - Serum | LOINC | TRUE |  | 0.805 | 0 |
| 3021197 | Magnesium Ionized [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.805 | 249,540 |
| 43533595 | Magnesium Ionized [Moles/volume] in Blood by Ion-selective membrane electrode (ISE) | LOINC | TRUE | mmol/L | 0.802 | 91,290 |
| 40760892 | CBC W Ordered Manual Differential panel - Blood | LOINC | TRUE |  | 0.802 | 237,200 |
| 4175470 | Specific gravity | SNOMED | TRUE |  | 0.801 | 108,390 |
| 3029361 | Urinalysis dipstick panel - Urine by Automated test strip | LOINC | TRUE |  | 0.800 | 2,371,690 |
| 3049512 | Respiratory allergen panel, US - Subtropical Florida - Serum | LOINC | TRUE |  | 0.799 | 0 |
| 3049209 | Respiratory allergen panel, US - Southeast coast - Serum | LOINC | TRUE |  | 0.798 | 0 |
| 40760141 | CBC W Reflex Manual Differential panel - Blood | LOINC | TRUE |  | 0.794 | 0 |
| 3036941 | Urinalysis complete panel - Urine | LOINC | TRUE |  | 0.792 | 1,136,100 |
| 3048257 | Respiratory allergen panel, US - Inland northwest a - Serum | LOINC | TRUE |  | 0.792 | 0 |
| 3048238 | Respiratory allergen panel, US - California central valley - Serum | LOINC | TRUE |  | 0.790 | 0 |
| 3043812 | Specific gravity of 24 hour Urine by Refractometry | LOINC | TRUE |  | 0.786 | 0 |
| 40761511 | CBC panel - Blood by Automated count | LOINC | TRUE |  | 0.783 | 5,911,060 |
| 40760139 | Urinalysis dipstick W Reflex Microscopic panel - Urine | LOINC | TRUE |  | 0.780 | 267,200 |
| 1469591 | Tubular cells [#/volume] in Urine sediment | LOINC | TRUE | /uL | 0.778 | 0 |
| 3000330 | Specific gravity of Urine by Test strip | LOINC | TRUE | 1 | 0.777 | 125,271,600 |
| 3046619 | Specific gravity of Specimen | LOINC | TRUE |  | 0.771 | 396,160 |
| 3022113 | Urinalysis microscopic panel - Urine sediment | LOINC | TRUE |  | 0.766 | 3,119,440 |
| 3037850 | Specific gravity of Body fluid | LOINC | TRUE |  | 0.763 | 217,740 |
| 3039353 | Urinalysis microscopic panel - Urine Qualitative by Automated | LOINC | TRUE |  | 0.758 | 225,450 |
| 3039919 | Specific gravity of Urine by Automated test strip | LOINC | TRUE | 1 | 0.757 | 3,737,220 |
| 3030688 | Urinalysis panel - Urine by Automated | LOINC | TRUE |  | 0.755 | 989,750 |
| 3010421 | pH of Blood | LOINC | TRUE | [pH] | 0.754 | 3,403,090 |
| 42870588 | Differential panel, method unspecified - Blood | LOINC | TRUE |  | 0.750 | 684,850 |
| 36660656 | CBC W Differential panel - Stem cell product | LOINC | TRUE |  | 0.739 | 0 |
| 40760138 | Urinalysis dipstick W Reflex Culture panel - Urine | LOINC | TRUE |  | 0.734 | 13,740 |
| 40491344 | Measurement of pH of serum or plasma of fetal blood specimen | SNOMED | TRUE |  | 0.732 | 0 |
| 3038908 | pH of Blood product unit | LOINC | TRUE | [pH] | 0.730 | 0 |
| 3009343 | pH of Capillary blood | LOINC | TRUE | [pH] | 0.730 | 682,320 |
| 40485069 | Measurement of pH of plasma of arterial blood specimen at 37 degrees Celsius | SNOMED | TRUE |  | 0.728 | 0 |
| 3018672 | pH of Body fluid | LOINC | TRUE | [pH] | 0.720 | 3,876,790 |
| 3012544 | pH of Venous blood | LOINC | TRUE | [pH] | 0.720 | 1,537,530 |
| 3019225 | pH of Specimen | LOINC | TRUE | [pH] | 0.713 | 881,140 |
| 40760142 | Auto Differential panel - Blood | LOINC | TRUE |  | 0.712 | 0 |
| 3030171 | Hydrogen ion [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.712 | 0 |
| 3043821 | Protein and Glucose panel - Urine by Test strip | LOINC | TRUE |  | 0.684 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5572 | ab-hiilimonoksidi-hb | % | % | 4809 | 2139 | 98% | name+unit+values | 0 | [0.4, 0.6, 0.7, 0.8, 0.9, 1.1, 1.2, 1.4, 1.8] | AF[0,3] AM[0,3] | N[3083];A[75] |  | Arterial blood |  | Carboxyhemoglobin/Hemoglobin.total in Arterial blood |
| 5573 | ab-hiilimonoksidi-hb |  |  | 100 | 71 | 2% | name | 66 |  | AF[0,3] AM[0,3] | N[6];A[37] |  | Arterial blood |  | Carboxyhemoglobin/Hemoglobin.total in Arterial blood |
| 5574 | du-kalsium,vuorokausivirtsa | mmol/24h | mmol/24h | 9 | 7 | 100% | name+unit | 0 |  |  |  |  | 24-hour urine |  | Calcium [Moles/time] in 24 hour Urine |
| 5575 | epiteelisolut,virtsa | e6/l | e6/l | 9501 | 3274 | 98% | name+unit+values | 0 | [0.3, 0.6, 1, 1.5, 2.2, 3.3, 5.3, 9.1, 19.6] | AF[0,10] AM[0,10] MF[0,10] | N[29];A[1702] |  |  |  | Epithelial cells [#/volume] in Urine |
| 5576 | epiteelisolut,virtsasta | e6/l | e6/l | 5964 | 2177 | 98% | name+unit+values | 0 | [0.1, 0.4, 0.7, 1.2, 1.8, 2.7, 4.2, 7.1, 14.8] | AF[,10] AM[,10] | A[668] |  |  |  | Epithelial cells [#/volume] in Urine |
| 5577 | glom.suod.nopeusckd-epi | ml/min/173m2 | ml/min/173m2 | 39262 | 27048 | 100% | name+unit+values | 0 | [66, 74, 80, 85, 89, 93, 97, 102, 109] | AF[77.1,] AM[74.68,] | N[31054];L[8208] |  |  |  | Glomerular filtration rate/1.73 sq M.predicted [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine-based formula (CKD-EPI) |
| 5578 | kalium,kokoveren | mmol/l | mmol/l | 310 | 251 | 100% | name+unit+values | 0 | [39.2, 41.3, 42.4, 43.9, 45, 45.8, 46.8, 48.1, 49.8] |  | N[310] |  |  |  | Potassium [Moles/volume] in Blood |
| 5579 | lieriöt,virtsa | e6/l | e6/l | 9501 | 3275 | 98% | name+unit+values | 0 | [0, 0, 0, 0, 0.13, 0.14, 0.28, 0.54, 1.12] | AF[0,1] AM[0,1] MF[0,1] | N[31];A[1008] |  |  |  | Hyaline casts [#/volume] in Urine |
| 5580 | lieriöt,virtsa |  |  | 200 | 169 | 2% | name | 100 |  | AF[0,1] AM[0,1] |  |  |  |  | Hyaline casts [#/volume] in Urine |
| 5581 | lieriöt,virtsasta | e6/l | e6/l | 5963 | 2177 | 98% | name+unit+values | 0 | [0, 0, 0, 0, 0, 0.13, 0.27, 0.41, 0.96] | AF[,1] AM[,1] | A[416] |  |  |  | Hyaline casts [#/volume] in Urine |
| 5582 | magnesium,kokoveren | mmol/l | mmol/l | 317 | 257 | 100% | name+unit+values | 0 | [1.33, 1.39, 1.44, 1.48, 1.5, 1.53, 1.57, 1.62, 1.69] |  | N[317] |  |  |  | Magnesium [Moles/volume] in Blood |
| 5583 | p-neste-pika,p-krea |  |  | 238 | 118 | 100% | name+values | 0.42 | [58, 66, 72, 78, 86, 96, 110, 124, 180] | AM[60,100] | N[124];L[18];H[96] |  | Plasma |  | Creatinine [Moles/volume] in Plasma |
| 5584 | p-neste-pika,p-na |  |  | 243 | 120 | 100% | name+values | 0.41 | [130, 134, 137, 139, 140, 141, 142, 143, 144] | AM[137,144] | N[155];L[70];H[18] |  | Plasma | Native preparation | Sodium [Moles/volume] in Plasma |
| 5585 | ph,seerumista,osatutk |  |  | 1767 | 598 | 100% | name+values | 1.19 | [7.37, 7.39, 7.4, 7.41, 7.42, 7.43, 7.44, 7.45, 7.47] | AF[7.35,7.45] AM[7.35,7.45] | A[368] |  |  |  | pH of Serum or Plasma |
| 5586 | pt-kelia-m,s-ttgaba |  |  | 21 | 20 | 100% | name | 100 |  |  |  |  | Patient |  | Tissue transglutaminase IgA Ab [Units/volume] in Serum |
| 5587 | pölyerittely,ige:vat(s-) | u/ml | u/ml | 83 | 79 | 100% | name+unit+values | 0 | [0.03, 0.04, 0.04, 0.05, 0.06, 0.08, 0.17, 0.79, 4.3] | AF[,0.35] | N[63];A[20] |  |  |  | Allergen panel, pollen IgE - Serum |
| 5588 | s-allige,koivu/björk | u/ml | u/ml | 258 | 258 | 33% | name+unit+values | 0 | [0.25, 0.51, 1, 1.7, 3.4, 6.3, 12, 20, 43] | AF[0,0.35] AM[,0.35] | N[38];A[67];H[153] |  | Serum |  | Birch IgE Ab [Units/volume] in Serum |
| 5589 | s-keliab,s-ttgaba |  |  | 11 | 11 | 100% | name | 100 |  |  |  |  | Serum |  | Tissue transglutaminase IgA Ab [Units/volume] in Serum |
| 5590 | täydellinenverenkuva |  |  | 21183 | 4480 | 100% | name | 100 |  |  | N[1040] |  |  |  | CBC panel with differential - Blood |
| 5591 | u-alb/kre,u-alb/krea | mg/mmol | mg/mmol | 148 | 67 | 60% | name+unit+values | 0 | [0.6, 0.7, 1, 1.4, 1.9, 2.9, 5.3, 10.2, 23.4] |  |  |  | Urine |  | Albumin/Creatinine [Mass Ratio] in Urine |
| 5592 | u-alb/kre,u-alb/krea |  |  | 99 | 46 | 40% | name | 100 |  |  |  |  | Urine |  | Albumin/Creatinine [Mass Ratio] in Urine |
| 5593 | u-bakteeri,viljely |  |  | 61500 | 27838 | 100% | name | 100 |  |  | N[5172];A[55] |  | Urine |  | Bacteria identified in Urine by Culture |
| 5594 | u-epiteelisolut | e6/l | e6/l | 35320 | 13964 | 99% | name+unit+values | 0 | [0.3, 0.6, 1, 1.4, 2, 3, 4.7, 7.9, 16.1] | AF[0,10] AM[0,10] MF[0,10] MM[0,10] | N[17282];A[2542];H[2552] |  | Urine |  | Epithelial cells [#/volume] in Urine |
| 5595 | u-epiteelisolut |  |  | 358 | 312 | 1% | name+values | 58.66 | [0, 0, 0, 0, 0, 0.3, 0.9, 1.6, 3.3] | AF[0,10] AM[0,10] | N[117];A[27];H[17] |  | Urine |  | Epithelial cells [#/volume] in Urine |
| 5596 | u-kemiallinenseulonta |  |  | 54048 | 24478 | 100% | name | 100 |  |  | N[5072] |  | Urine |  | Urinalysis macro (dipstick) panel - Urine |
| 5597 | u-levyepiteelisolut | e6/l | e6/l | 13133 | 6844 | 96% | name+unit+values | 0 | [0, 0, 0, 0, 1, 1, 2, 4, 10] | AF[0,10] AM[0,10] MF[,10] MM[,10] | N[612];A[1292];H[34] |  | Urine |  | Squamous epithelial cells [#/volume] in Urine |
| 5598 | u-levyepiteelisolut |  |  | 502 | 383 | 4% | name | 97.01 |  | AF[,10] | N[168];A[41] |  | Urine |  | Squamous epithelial cells [#/volume] in Urine |
| 5599 | u-lieriöt,osatutkuf1000 | e6/l | e6/l | 145 | 108 | 100% | name+unit+values | 0 | [0, 0, 0, 0, 0, 0, 0.1, 0.13, 0.4] |  | N[49] |  | Urine |  | Hyaline casts [#/volume] in Urine |
| 5600 | u-pienepiteelisolut | e6/l | e6/l | 67 | 58 | 100% | name+unit | 0 |  |  | N[67] |  | Urine |  | Small round epithelial cells [#/volume] in Urine |
| 5601 | u-pienetepiteelisolut | e6/l | e6/l | 13016 | 6734 | 96% | name+unit+values | 0 | [0, 0, 0, 0, 0, 0, 1, 2, 4] | AF[0,9.92] AM[0,9.97] MF[,10] MM[,10] | N[489];A[381];H[8] |  | Urine |  | Small round epithelial cells [#/volume] in Urine |
| 5602 | u-pienetepiteelisolut |  |  | 509 | 395 | 4% | name | 98.04 |  |  | N[201] |  | Urine |  | Small round epithelial cells [#/volume] in Urine |
| 5603 | u-suhteellinentiheys | kg/l | kg/l | 82 | 55 | 0% | name+unit | 4.88 |  |  | N[31] |  | Urine |  | Specific gravity of Urine |
| 5604 | u-suhteellinentiheys |  |  | 1383 | 1204 | 5% | name | 100 |  | AF[1.01,1.03] AM[1.01,1.03] | N[75];A[942];L[21];H[130] |  | Urine |  | Specific gravity of Urine |
| 5605 | vb-hiilimonoksidi-hb | % | % | 16516 | 5878 | 99% | name+unit+values | 0 | [0.6, 0.8, 0.9, 1, 1.1, 1.3, 1.4, 1.6, 2] | AF[0,3] AM[0,3] MF[0,3] MM[0,3] | N[10410];A[436] |  | Venous blood |  | Carboxyhemoglobin/Hemoglobin.total in Venous blood |
| 5606 | vb-hiilimonoksidi-hb |  |  | 106 | 80 | 1% | name | 77.36 |  | AF[0,3] AM[0,3] | N[27];A[31] |  | Venous blood |  | Carboxyhemoglobin/Hemoglobin.total in Venous blood |

