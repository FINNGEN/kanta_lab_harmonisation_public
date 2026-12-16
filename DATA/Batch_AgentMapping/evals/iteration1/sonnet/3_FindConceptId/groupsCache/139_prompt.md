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
Here is group 139.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3014724 | Creatinine [Moles/time] in 24 hour Urine | LOINC | TRUE | mmol/(24.h) | 1.000 | 73,970 |
| 40762887 | Creatinine [Moles/volume] in Blood | LOINC | TRUE | umol/L | 1.000 | 192,550 |
| 3009508 | Creatinine [Moles/volume] in Urine | LOINC | TRUE | mmol/L | 1.000 | 880,220 |
| 3020564 | Creatinine [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 1.000 | 6,797,280 |
| 3037459 | Creatinine [Moles/volume] in Body fluid | LOINC | TRUE | umol/L | 1.000 | 1,900 |
| 3037441 | Creatinine [Moles/volume] in Peritoneal dialysis fluid | LOINC | TRUE | umol/L | 1.000 | 0 |
| 3038385 | Creatinine [Moles/volume] in Peritoneal fluid | LOINC | TRUE | umol/L | 1.000 | 0 |
| 3036525 | Urea [Moles/time] in 24 hour Urine | LOINC | TRUE | mmol/(24.h) | 1.000 | 5,460 |
| 3014594 | Urea [Moles/volume] in Body fluid | LOINC | TRUE | mmol/L | 1.000 | 0 |
| 3012898 | Urea [Moles/volume] in Urine | LOINC | TRUE | mmol/L | 1.000 | 5,310 |
| 3020779 | Urea [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 1.000 | 0 |
| 3040661 | Urea [Moles/volume] in Peritoneal dialysis fluid | LOINC | TRUE | mmol/L | 1.000 | 0 |
| 40764999 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine-based formula (CKD-EPI)/1.73 sq M | LOINC | TRUE | mL/min | 0.983 | 12,293,620 |
| 36660257 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine and Cystatin C-based formula (CKD-EPI)/1.73 sq M | LOINC | TRUE | mL/min | 0.970 | 5,620,990 |
| 46235781 | Urea [Moles/volume] in Serum, Plasma or Blood | LOINC | TRUE | mmol/L | 0.968 | 0 |
| 46235076 | Creatinine [Moles/volume] in Serum, Plasma or Blood | LOINC | TRUE | umol/L | 0.967 | 40,030 |
| 3024045 | Urea nitrogen [Moles/volume] in Peritoneal dialysis fluid | LOINC | TRUE | mmol/L | 0.962 | 0 |
| 3013539 | Creatinine [Moles/volume] in 24 hour Urine | LOINC | TRUE | umol/L | 0.961 | 6,710 |
| 3041045 | Creatinine [Moles/volume] in 24 hour Peritoneal dialysis fluid | LOINC | TRUE | umol/L | 0.958 | 0 |
| 3024641 | Urea nitrogen [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.953 | 1,499,880 |
| 40761979 | Urea [Mass/volume] in Peritoneal dialysis fluid | LOINC | TRUE | mg/L | 0.948 | 0 |
| 1619025 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine-based formula (CKD-EPI 2021)/1.73 sq M | LOINC | TRUE | mL/min | 0.948 | 19,297,660 |
| 3011408 | Urea nitrogen [Moles/time] in 24 hour Urine | LOINC | TRUE | mmol/(24.h) | 0.947 | 3,180 |
| 3015672 | Urea [Moles/volume] in 24 hour Urine | LOINC | TRUE | mmol/L | 0.947 | 0 |
| 36303797 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine-based formula (CKD-EPI)/1.73 sq M among non black population | LOINC | TRUE | mL/min | 0.941 | 25,689,800 |
| 46236952 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine-based formula (MDRD)/1.73 sq M | LOINC | TRUE | mL/min | 0.938 | 185,449,030 |
| 3038856 | Urea [Moles/volume] in Peritoneal fluid | LOINC | TRUE | mmol/L | 0.938 | 0 |
| 3048925 | Creatinine [Mass/volume] in Peritoneal dialysis fluid | LOINC | TRUE | mg/L | 0.937 | 18,680 |
| 3011493 | Urea nitrogen [Moles/volume] in Urine | LOINC | TRUE | mmol/L | 0.935 | 0 |
| 1619026 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine and Cystatin C-based formula (CKD-EPI 2021)/1.73 sq M | LOINC | TRUE | mL/min | 0.934 | 512,980 |
| 3034204 | Urea [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.933 | 2,687,660 |
| 3042112 | Creatinine [Moles/time] in 12 hour Urine | LOINC | TRUE | mmol/(24.h) | 0.932 | 0 |
| 21492443 | Creatinine [Moles/volume] in Peritoneal dialysis fluid --overnight dwell | LOINC | TRUE | umol/L | 0.932 | 0 |
| 3016647 | Creatinine [Mass/volume] in Peritoneal fluid | LOINC | TRUE | ug/L | 0.931 | 38,440 |
| 44786739 | Urea [Moles/time] in 12 hour Urine | LOINC | TRUE | mmol/(24.h) | 0.930 | 0 |
| 40760504 | Urea [Mass/volume] in Body fluid | LOINC | TRUE | mg/L | 0.927 | 76,530 |
| 3040071 | Creatinine [Moles/time] in 24 hour Body fluid | LOINC | TRUE | umol/(24.h) | 0.926 | 0 |
| 21491015 | Creatinine [Moles/volume] in Peritoneal dialysis fluid --2 hour dwell specimen | LOINC | TRUE | umol/L | 0.923 | 0 |
| 3032932 | Creatinine [Mass or Moles] in 24 hour Urine | LOINC | TRUE |  | 0.922 | 0 |
| 21491016 | Creatinine [Moles/volume] in Peritoneal dialysis fluid --4 hour dwell specimen | LOINC | TRUE | umol/L | 0.922 | 0 |
| 3038227 | Urea [Moles/time] in 24 hour Body fluid | LOINC | TRUE | mmol/(24.h) | 0.922 | 0 |
| 3050448 | Urea [Mass/time] in 24 hour Urine | LOINC | TRUE | g/(24.h) | 0.922 | 60,520 |
| 3040510 | Creatinine [Moles/time] in 1 hour Urine | LOINC | TRUE | mmol/(24.h) | 0.921 | 0 |
| 40760500 | Urea [Mass/volume] in 24 hour Peritoneal dialysis fluid | LOINC | TRUE | mg/L | 0.920 | 0 |
| 3965919 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine, Cystatin C and Urea-based formula (CKiD)/1.73 sq M | LOINC | TRUE | mL/min | 0.920 | 0 |
| 36306178 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine-based formula (CKD-EPI)/1.73 sq M among black population | LOINC | TRUE | mL/min | 0.919 | 26,464,620 |
| 3043203 | Urea [Moles/volume] in Dialysis fluid | LOINC | TRUE | mmol/L | 0.919 | 0 |
| 1988208 | Creatinine [Moles/time] in 6 hour Urine | LOINC | TRUE | mmol/(24.h) | 0.918 | 0 |
| 3013067 | Urea nitrogen [Mass/volume] in Peritoneal dialysis fluid | LOINC | TRUE | mg/L | 0.916 | 4,040 |
| 3045443 | Creatinine [Moles/time] in 2 hour Urine | LOINC | TRUE | mmol/(24.h) | 0.915 | 0 |
| 648165 | Urea [Measurement] in Peritoneal dialysis fluid | LOINC | FALSE |  | 0.915 | 0 |
| 3030104 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine-based formula (Schwartz)/1.73 sq M | LOINC | TRUE | mL/min | 0.914 | 300,519,620 |
| 40762261 | Urea [Moles/time] in 24 hour Stool | LOINC | TRUE | mmol/(24.h) | 0.913 | 0 |
| 3029859 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Cystatin C-based formula/1.73 sq M | LOINC | TRUE | mL/min | 0.913 | 1,502,770 |
| 3040504 | Urea [Moles/time] in 1 hour Urine | LOINC | TRUE | mmol/(24.h) | 0.913 | 0 |
| 3046582 | Urea nitrogen [Moles/volume] in 24 hour Urine | LOINC | TRUE | mmol/L | 0.911 | 0 |
| 3964702 | Creatinine [Moles/volume] in Venous blood | LOINC | TRUE | umol/L | 0.910 | 0 |
| 3004239 | Creatinine [Mass/time] in 24 hour Urine | LOINC | TRUE | g/(24.h) | 0.908 | 1,359,250 |
| 3016723 | Creatinine [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.908 | 409,586,930 |
| 1260102 | Creatinine [Moles/volume] in Serum or Plasma by LC/MS/MS | LOINC | TRUE | umol/L | 0.906 | 0 |
| 3005124 | Urea [Moles/volume] in Specimen | LOINC | TRUE | mmol/L | 0.904 | 0 |
| 3016662 | Creatinine [Mass/volume] in Body fluid | LOINC | TRUE | mg/L | 0.903 | 17,918,990 |
| 647047 | Creatinine [Measurement] in Peritoneal dialysis fluid | LOINC | FALSE |  | 0.903 | 0 |
| 43534077 | Urea [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.903 | 1,086,630 |
| 21492445 | Urea nitrogen [Moles/volume] in Peritoneal dialysis fluid --overnight dwell | LOINC | TRUE | mmol/L | 0.902 | 0 |
| 40760862 | Urea [Mass/volume] in Peritoneal dialysis fluid --overnight | LOINC | TRUE | mg/L | 0.899 | 0 |
| 1002191 | Creatinine [Moles/time] in 5 hour Urine | LOINC | TRUE | mmol/(24.h) | 0.898 | 0 |
| 40760837 | Creatinine [Mass/volume] in 24 hour Peritoneal dialysis fluid | LOINC | TRUE | mg/L | 0.897 | 0 |
| 3007196 | Creatinine [Moles/volume] in Dialysis fluid | LOINC | TRUE | umol/L | 0.894 | 0 |
| 3041735 | Creatinine [Moles/volume] in Serum or Plasma --baseline | LOINC | TRUE | umol/L | 0.894 | 0 |
| 3039815 | Urea [Moles/volume] in Serum or Plasma --pre dialysis | LOINC | TRUE | mmol/L | 0.893 | 0 |
| 3026726 | Creatinine [Moles/volume] in Specimen | LOINC | TRUE | umol/L | 0.893 | 17,660 |
| 3034734 | Urea [Mass/volume] in Urine | LOINC | TRUE | mg/L | 0.891 | 548,000 |
| 3048276 | Creatinine [Mass/volume] in Peritoneal fluid --pre dialysis | LOINC | TRUE | ug/L | 0.887 | 0 |
| 3040006 | Creatinine [Moles/volume] in 12 hour Urine | LOINC | TRUE | umol/L | 0.885 | 0 |
| 3017250 | Creatinine [Mass/volume] in Urine | LOINC | TRUE | mg/L | 0.884 | 35,760,710 |
| 3051825 | Creatinine [Mass/volume] in Blood | LOINC | TRUE | mg/L | 0.884 | 5,017,720 |
| 3006442 | Creatine [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.884 | 3,020 |
| 3013682 | Urea nitrogen [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.881 | 237,270,300 |
| 645941 | Urea [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.880 | 0 |
| 3038830 | Creatinine [Moles/volume] in Urine --baseline | LOINC | TRUE | mmol/L | 0.878 | 0 |
| 3017457 | Urea nitrogen [Mass/time] in 24 hour Urine | LOINC | TRUE | g/(24.h) | 0.878 | 1,051,020 |
| 3019930 | Urea nitrogen [Mass/volume] in Body fluid | LOINC | TRUE | mg/L | 0.875 | 32,980 |
| 3040495 | Creatinine [Moles/volume] in Serum or Plasma --pre dialysis | LOINC | TRUE | mmol/L | 0.873 | 0 |
| 43534101 | Urea [Moles/volume] in Arterial blood | LOINC | TRUE | mmol/L | 0.871 | 0 |
| 645576 | Urea [Measurement] in Body fluid | LOINC | FALSE |  | 0.868 | 0 |
| 43534100 | Urea [Moles/volume] in Venous blood | LOINC | TRUE | mmol/L | 0.863 | 0 |
| 40757506 | Creatinine [Moles/volume] in Pleural fluid | LOINC | TRUE | umol/L | 0.856 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3926 | as-krea | umol/l | umol/l | 167 | 112 | 86% | name+unit+values | 0.6 | [53, 62, 76, 86, 116, 256, 431, 493, 621] |  | N[12] | As-Kreatiniini | Ascitic fluid |  | Creatinine [Moles/volume] in Peritoneal fluid |
| 3927 | as-krea |  |  | 28 | 15 | 14% | name | 100 |  |  |  | As-Kreatiniini | Ascitic fluid |  | Creatinine [Moles/volume] in Peritoneal fluid |
| 3928 | b-krea |  |  | 529 | 369 | 100% | name+values | 0.38 | [57, 64, 71, 77, 83, 91, 99, 115, 160] | AF[50,90] AM[60,100] | A[195] |  | Blood |  | Creatinine [Moles/volume] in Blood |
| 3929 | du-krea | mmol/24h | mmol/24h | 13 | 10 | 1% | name+unit | 0 |  |  |  | dU-Kreatiniini | 24-hour urine |  | Creatinine [Moles/time] in 24 hour Urine |
| 3930 | du-krea |  |  | 493 | 350 | 22% | name+values | 44.02 | [5.7, 7.2, 8, 8.7, 9.1, 9.8, 10.7, 11.9, 14.5] | AF[9.97,17.96] AM[9.94,18.11] | A[174] | dU-Kreatiniini | 24-hour urine |  | Creatinine [Moles/time] in 24 hour Urine |
| 3931 | du-urea |  |  | 876 | 312 | 41% | name | 96.46 |  | AF[34.24,55.16] | N[21];A[9] | dU-Urea | 24-hour urine |  | Urea [Moles/time] in 24 hour Urine |
| 3932 | fp-krea | umol/l | umol/l | 784895 | 115485 | 100% | name+unit+values | 0 | [56, 62, 68, 73, 78, 84, 92, 105, 139] | AF[49.65,90] AM[59.57,100] MF[29.33,88.42] MM[24,90.92] | N[60868];A[230259];L[927];H[11137] | fP-Kreatiniini | Fasting plasma |  | Creatinine [Moles/volume] in Serum or Plasma |
| 3933 | fp-krea |  |  | 2724 | 1508 | 0% | name | 100 |  | AF[50,90] AM[58.12,100] | N[419];A[91] | fP-Kreatiniini | Fasting plasma |  | Creatinine [Moles/volume] in Serum or Plasma |
| 3934 | fp-urea | mmol/l | mmol/l | 140204 | 17885 | 98% | name+unit+values | 0.12 | [5, 6.9, 8.9, 11.3, 13.8, 16.3, 19, 22.3, 27.3] | AF[3,7.61] AM[3.46,8.1] MF[2.6,6.4] MM[3.2,8.1] | N[4005];A[95961];L[90];H[10596] | fP-Urea | Fasting plasma |  | Urea [Moles/volume] in Serum or Plasma |
| 3935 | fp-urea |  |  | 3149 | 1149 | 2% | name | 100 |  | AF[2.96,7.49] AM[3.46,8.1] | N[6];A[1348] | fP-Urea | Fasting plasma |  | Urea [Moles/volume] in Serum or Plasma |
| 3936 | fs-krea | mmol/l | mmol/l | 6 | 6 | 0% | name+unit | 0 |  |  |  | fS-Kreatiniini | Fasting serum |  | Creatinine [Moles/volume] in Serum or Plasma |
| 3937 | fs-krea | umol/l | umol/l | 310896 | 130801 | 99% | name+unit+values | 0 | [58, 62, 66, 70, 73, 77, 81, 87, 95] | AF[49.99,90] AM[59.99,100] MF[49.33,87.45] MM[58.24,94.27] | N[100268];A[1553];L[8383];H[22197] | fS-Kreatiniini | Fasting serum |  | Creatinine [Moles/volume] in Serum or Plasma |
| 3938 | fs-krea |  |  | 1807 | 1469 | 1% | name+values | 71.78 | [63, 66, 70, 73, 76, 80, 84, 90, 98] | AF[50,90] AM[60,100] | N[259];A[23];L[428] | fS-Kreatiniini | Fasting serum |  | Creatinine [Moles/volume] in Serum or Plasma |
| 3939 | fs-urea | mmol/l | mmol/l | 819 | 615 | 99% | name+unit+values | 0 | [3.8, 4.4, 4.8, 5.3, 5.7, 6.2, 6.9, 8.3, 12.7] | AF[2.87,7.22] AM[3.39,8.1] | N[246];A[30];L[18];H[163] | fS-Urea | Fasting serum |  | Urea [Moles/volume] in Serum or Plasma |
| 3940 | fs-urea |  |  | 9 | 7 | 1% | name | 100 |  |  |  | fS-Urea | Fasting serum |  | Urea [Moles/volume] in Serum or Plasma |
| 3941 | p-krea | ml/min/173m2 | ml/min/173m2 | 185 | 124 | 0% | name+unit+values | 0 | [61.1, 63.5, 65.5, 68.6, 72, 74.1, 76.4, 79.7, 83.7] |  | N[14];A[171] | P -Kreatiniini | Plasma |  | Glomerular filtration rate/1.73 sq M.predicted [Volume Rate/Area] in Serum or Plasma by Creatinine-based formula (CKD-EPI) |
| 3942 | p-krea | umol/l | umol/l | 8353154 | 426647 | 98% | name+unit+values | 0.02 | [54, 60, 66, 71, 76, 83, 91, 104, 135] | AF[49.86,90] AM[60,100.01] MF[18.93,76.14] MM[19.59,76.2] | N[1667513];A[1724765];AA[35];L[281417];H[746279];HH[13970] | P -Kreatiniini | Plasma |  | Creatinine [Moles/volume] in Serum or Plasma |
| 3943 | p-krea | mmol/l | umol/l | 7 | 7 | 0% | name+unit | 0 |  |  | N[7] | P -Kreatiniini | Plasma |  | Creatinine [Moles/volume] in Serum or Plasma |
| 3944 | p-krea |  |  | 132904 | 61330 | 2% | name | 100 |  | AF[49.98,90] AM[60,100] MF[33.51,79.01] MM[34.61,88.59] | N[2226];A[14674];AA[8];L[415];H[57] | P -Kreatiniini | Plasma |  | Creatinine [Moles/volume] in Serum or Plasma |
| 3945 | p-krea. | umol/l | umol/l | 1719 | 861 | 100% | name+unit+values | 0 | [55, 62, 68, 72, 78, 85, 94, 107, 142] |  | A[525] |  | Plasma |  | Creatinine [Moles/volume] in Serum or Plasma |
| 3946 | p-kreap | umol/l | umol/l | 344 | 109 | 100% | name+unit+values | 0 | [49, 58, 64, 72, 78, 84, 98, 112, 151] | AF[50,90] AM[60,100] | N[193];L[46];H[105] |  | Plasma |  | Creatinine [Moles/volume] in Serum or Plasma |
| 3947 | p-urea | mmol/l | mmol/l | 184105 | 25109 | 100% | name+unit+values | 0 | [4.2, 5.6, 7, 8.7, 10.9, 13.4, 16.4, 20, 25.3] | AF[2.99,7.56] AM[3.45,8.1] MF[2.38,5.39] MM[2.66,6.14] | N[23248];A[71032];L[2311];H[53503];HH[22] | P -Urea | Plasma |  | Urea [Moles/volume] in Serum or Plasma |
| 3948 | p-urea |  |  | 821 | 611 | 0% | name | 100 |  | AF[2.84,7.12] AM[3.4,8.1] MF[2.68,5.68] MM[3,6.4] | N[240];A[84];L[199] | P -Urea | Plasma |  | Urea [Moles/volume] in Serum or Plasma |
| 3949 | pd-krea | umol/l | umol/l | 1008 | 168 | 97% | name+unit+values | 0.4 | [184, 257, 317, 370, 416, 474, 550, 651, 796] |  | N[96] | Pd-Kreatiniini | Peritoneal dialysis fluid |  | Creatinine [Moles/volume] in Peritoneal dialysis fluid |
| 3950 | pd-krea |  |  | 27 | 17 | 3% | name | 100 |  |  |  | Pd-Kreatiniini | Peritoneal dialysis fluid |  | Creatinine [Moles/volume] in Peritoneal dialysis fluid |
| 3951 | pd-urea | mmol/l | mmol/l | 969 | 166 | 93% | name+unit+values | 0.52 | [8.6, 12.3, 14.1, 15.8, 17.3, 19, 20.8, 22.5, 25.4] |  | N[96] | Pd-Urea | Peritoneal dialysis fluid |  | Urea [Moles/volume] in Peritoneal dialysis fluid |
| 3952 | pd-urea |  |  | 73 | 38 | 7% | name | 56.16 |  |  |  | Pd-Urea | Peritoneal dialysis fluid |  | Urea [Moles/volume] in Peritoneal dialysis fluid |
| 3953 | s-krea | umol/l | umol/l | 17889 | 11078 | 95% | name+unit+values | 0 | [58, 64, 68, 72, 76, 81, 86, 93, 107] | AF[47.08,90] AM[60,100] MF[18.79,86.06] | N[12939];A[75];L[337];H[2797] | S -Kreatiniini | Serum |  | Creatinine [Moles/volume] in Serum or Plasma |
| 3954 | s-krea |  |  | 973 | 830 | 5% | name | 95.27 |  | AF[40,90] AM[60,100] | L[10];H[43] | S -Kreatiniini | Serum |  | Creatinine [Moles/volume] in Serum or Plasma |
| 3955 | s-urea | mmol/l | mmol/l | 9 | 7 | 100% | name+unit | 0 |  |  |  |  | Serum |  | Urea [Moles/volume] in Serum or Plasma |
| 3956 | se-krea | umol/l | umol/l | 827 | 352 | 97% | name+unit+values | 0.36 | [49, 68, 90, 140, 255, 331, 414, 523, 775] |  | N[7] | Se-Kreatiniini | Secretion |  | Creatinine [Moles/volume] in Body fluid |
| 3957 | se-krea |  |  | 28 | 22 | 3% | name | 100 |  |  |  | Se-Kreatiniini | Secretion |  | Creatinine [Moles/volume] in Body fluid |
| 3958 | se-urea | mmol/l | mmol/l | 511 | 113 | 93% | name+unit+values | 0 | [3.2, 7.5, 9.9, 11.7, 13.2, 14.9, 16.7, 19.3, 22.3] |  | N[17] | Se-Urea | Secretion |  | Urea [Moles/volume] in Body fluid |
| 3959 | se-urea |  |  | 37 | 30 | 7% | name | 24.32 |  |  |  | Se-Urea | Secretion |  | Urea [Moles/volume] in Body fluid |
| 3960 | u-krea | mmol/l | mmol/l | 548673 | 155475 | 98% | name+unit+values | 0.02 | [3.1, 4.1, 5, 5.9, 6.9, 8, 9.4, 11.4, 14.7] | AF[1.71,53.28] AM[2.32,74.71] | N[94459];A[3250];L[3168];H[2208] | U -Kreatiniini | Urine |  | Creatinine [Moles/volume] in Urine |
| 3961 | u-krea | umol/l | umol/l | 4279 | 2778 | 1% | name+unit+values | 0 | [3114, 4108, 4962, 5881, 6826, 7935, 9290, 11120, 14040] |  | N[325] | U -Kreatiniini | Urine |  | Creatinine [Moles/volume] in Urine |
| 3962 | u-krea |  |  | 5815 | 4800 | 1% | name | 100 |  | AF[1.7,19.4] AM[2.28,23.49] | N[287];A[18];L[14] | U -Kreatiniini | Urine |  | Creatinine [Moles/volume] in Urine |
| 3963 | u-kreat | mmol/l | mmol/l | 2905 | 1917 | 99% | name+unit+values | 0 | [3.6, 4.5, 5.4, 6.2, 7.1, 8.1, 9.4, 11.3, 14] |  | N[2905] |  | Urine |  | Creatinine [Moles/volume] in Urine |
| 3964 | u-kreat |  |  | 43 | 39 | 1% | name | 100 |  |  |  |  | Urine |  | Creatinine [Moles/volume] in Urine |
| 3965 | u-urea | mmol/l | mmol/l | 768 | 476 | 91% | name+unit+values | 0.65 | [64, 79, 98, 117, 141, 175, 219, 280, 356] |  | N[35] | U -Urea | Urine |  | Urea [Moles/volume] in Urine |
| 3966 | u-urea |  |  | 76 | 69 | 9% | name | 86.84 |  |  |  | U -Urea | Urine |  | Urea [Moles/volume] in Urine |

