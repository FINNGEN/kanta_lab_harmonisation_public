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
Here is group 169.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3966392 | Dexamethasone [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 1.000 | 0 |
| 36660257 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine and Cystatin C-based formula (CKD-EPI)/1.73 sq M | LOINC | TRUE | mL/min | 0.986 | 5,620,990 |
| 46236952 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine-based formula (MDRD)/1.73 sq M | LOINC | TRUE | mL/min | 0.985 | 185,449,030 |
| 3029859 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Cystatin C-based formula/1.73 sq M | LOINC | TRUE | mL/min | 0.984 | 1,502,770 |
| 40764999 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine-based formula (CKD-EPI)/1.73 sq M | LOINC | TRUE | mL/min | 0.983 | 12,293,620 |
| 40771922 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by based on 1.73 sq M | LOINC | TRUE | mL/min | 0.975 | 407,178,970 |
| 1619026 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine and Cystatin C-based formula (CKD-EPI 2021)/1.73 sq M | LOINC | TRUE | mL/min | 0.951 | 512,980 |
| 1619025 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine-based formula (CKD-EPI 2021)/1.73 sq M | LOINC | TRUE | mL/min | 0.948 | 19,297,660 |
| 36303797 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine-based formula (CKD-EPI)/1.73 sq M among non black population | LOINC | TRUE | mL/min | 0.941 | 25,689,800 |
| 3002440 | Dexamethasone [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.939 | 23,770 |
| 42869913 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine-based formula (MDRD)/1.73 sq M among male population | LOINC | TRUE | mL/min | 0.938 | 16,400 |
| 3965919 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine, Cystatin C and Urea-based formula (CKiD)/1.73 sq M | LOINC | TRUE | mL/min | 0.936 | 0 |
| 3049187 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine-based formula (MDRD)/1.73 sq M among non black population | LOINC | TRUE | mL/min | 0.934 | 119,983,520 |
| 3030104 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine-based formula (Schwartz)/1.73 sq M | LOINC | TRUE | mL/min | 0.927 | 300,519,620 |
| 3029829 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine-based formula (MDRD)/1.73 sq M among female population | LOINC | TRUE | mL/min | 0.926 | 65,860 |
| 36306178 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine-based formula (CKD-EPI)/1.73 sq M among black population | LOINC | TRUE | mL/min | 0.919 | 26,464,620 |
| 3053283 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine-based formula (MDRD)/1.73 sq M among black population | LOINC | TRUE | mL/min | 0.917 | 147,119,300 |
| 3966556 | Betamethasone [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.874 | 0 |
| 4091300 | Dexamethasone suppression test | SNOMED | TRUE |  | 0.866 | 1,510 |
| 3966314 | Methylprednisolone [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.851 | 0 |
| 40762954 | Dextromethorphan [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.850 | 0 |
| 3966142 | Dexamethasone [Moles/volume] in Urine | LOINC | TRUE | nmol/L | 0.841 | 0 |
| 3964753 | prednisoLONE [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.824 | 0 |
| 3037939 | Betamethasone [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.823 | 0 |
| 40758699 | predniSONE [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.823 | 0 |
| 4090967 | Low dose dexamethasone suppression test | SNOMED | TRUE |  | 0.818 | 0 |
| 4091301 | High dose dexamethasone suppression test | SNOMED | TRUE |  | 0.816 | 0 |
| 3016723 | Creatinine [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.813 | 409,586,930 |
| 37169547 | Dexamethasone mass concentration in plasma | SNOMED | TRUE |  | 0.808 | 0 |
| 2212149 | Dexamethasone suppression panel, 48 hour This panel must include the following: Free cortisol, urine (82530 x 2) Cortisol (82533 x 2) Volume measurement for timed collection (81050 x 2) | CPT4 | TRUE |  | 0.806 | 6,940 |
| 3027108 | Creatinine renal clearance/1.73 sq M in 24 hour Urine and Serum or Plasma | LOINC | TRUE | mL/min | 0.801 | 114,030 |
| 3034605 | Creatinine renal clearance/1.73 sq M in 2 hour Urine and Serum or Plasma | LOINC | TRUE | mL/min | 0.784 | 0 |
| 3007659 | Creatinine renal clearance/1.73 sq M in 12 hour Urine and Serum or Plasma | LOINC | TRUE | mL/min | 0.776 | 0 |
| 3022053 | Creatinine renal clearance/1.73 sq M in 4 hour Urine and Serum or Plasma | LOINC | TRUE | mL/min | 0.776 | 0 |
| 3025137 | Creatinine renal clearance/1.73 sq M in 6 hour Urine and Serum or Plasma | LOINC | TRUE | mL/min | 0.772 | 0 |
| 3026583 | Creatinine renal clearance/1.73 sq M in 8 hour Urine and Serum or Plasma | LOINC | TRUE | mL/min | 0.771 | 0 |
| 3005770 | Creatinine renal clearance in 24 hour Urine and Serum or Plasma | LOINC | TRUE | mL/min | 0.771 | 6,709,600 |
| 3020564 | Creatinine [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.768 | 6,797,280 |
| 646994 | Creatinine [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.767 | 0 |
| 4013017 | Evocative or suppression testing panel | SNOMED | TRUE |  | 0.702 | 0 |
| 44790248 | Adrenal suppression test | SNOMED | TRUE |  | 0.692 | 0 |
| 4007168 | Dexamethasone measurement | SNOMED | TRUE |  | 0.690 | 2,320 |
| 44805651 | Cortisol measurement after overnight dexamethasone | SNOMED | TRUE |  | 0.689 | 0 |
| 37019871 | Corticotropin post CRH stimulation panel - Plasma | LOINC | TRUE |  | 0.670 | 0 |
| 4091428 | Hydrocortisone suppression test | SNOMED | TRUE |  | 0.664 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 4809 | p-gfr-kre |  |  | 132 | 62 | 85% | name+values | 1.52 | [46, 55, 67, 74, 82, 89, 94, 101, 109] |  | A[15] |  | Plasma |  | Glomerular filtration rate/1.73 sq M.predicted [Volume Rate/Area] in Serum or Plasma by Creatinine-based formula (MDRD) |
| 4810 | p-gfreepi | ml/min/173m2 | ml/min/173m2 | 7585 | 1211 | 25% | name+unit+values | 0.03 | [22.7, 36.9, 43.6, 49, 53.4, 56.8, 60.6, 66.5, 74] | AF[69.84,] AM[67.01,] | A[7387] |  | Plasma |  | Glomerular filtration rate/1.73 sq M.predicted [Volume Rate/Area] in Serum or Plasma by Creatinine-based formula (CKD-EPI) |
| 4811 | p-gfreepi |  |  | 22586 | 3417 | 75% | name | 100 |  | AF[72.1,] AM[69.58,] | N[13] |  | Plasma |  | Glomerular filtration rate/1.73 sq M.predicted [Volume Rate/Area] in Serum or Plasma by Creatinine-based formula (CKD-EPI) |
| 4812 | pt-dxm-r1 | nmol/l | nmol/l | 86 | 86 | 1% | name+unit+values | 0 | [14, 17, 19, 21, 25, 28, 34, 39, 67] | AF[0,100] AM[0,100] | N[53] | Pt-Deksametasoni-koe, lyhyt | Patient |  | Dexamethasone [Moles/volume] in Serum or Plasma |
| 4813 | pt-dxm-r1 |  |  | 6485 | 5002 | 99% | name | 99.8 |  |  | N[158] | Pt-Deksametasoni-koe, lyhyt | Patient |  | Dexamethasone suppression test panel |
| 4814 | pt-gfr-arv |  |  | 35 | 34 | 3% | name | 100 |  |  |  |  | Patient |  | Glomerular filtration rate/1.73 sq M.predicted [Volume Rate/Area] in Serum or Plasma |
| 4815 | pt-gfre | ml/min/173m2 | ml/min/173m2 | 2844821 | 277992 | 100% | name+unit+values | 0.07 | [39, 55, 65, 74, 81, 87, 92, 98, 107] | AF[69.39,] AM[67.49,] | N[1120847];A[277794];L[544932];H[526] | Pt-Glomerulussuodosnopeus, estimoitu | Patient |  | Glomerular filtration rate/1.73 sq M.predicted [Volume Rate/Area] in Serum or Plasma by Creatinine-based formula (MDRD) |
| 4816 | pt-gfre |  |  | 8032 | 6138 | 0% | name | 100 |  | AF[70.58,] AM[68.31,] | N[470];A[189];L[27] | Pt-Glomerulussuodosnopeus, estimoitu | Patient |  | Glomerular filtration rate/1.73 sq M.predicted [Volume Rate/Area] in Serum or Plasma by Creatinine-based formula (MDRD) |
| 4817 | pt-gfre-3 | ml/min/173m2 | ml/min/173m2 | 1588 | 433 | 71% | name+unit+values | 0 | [11, 13, 18, 23, 29, 37, 49, 62, 77] |  | A[181] |  | Patient |  | Glomerular filtration rate/1.73 sq M.predicted [Volume Rate/Area] in Serum or Plasma |
| 4818 | pt-gfre-3 |  |  | 661 | 436 | 29% | name+values | 37.52 | [33, 46, 55, 60, 66, 72, 79, 87, 96] | AF[66.9,] AM[64.39,] | N[156];A[50];L[156] |  | Patient |  | Glomerular filtration rate/1.73 sq M.predicted [Volume Rate/Area] in Serum or Plasma |
| 4819 | pt-gfre-cg | ml/min/173m2 | ml/min/173m2 | 9485 | 4159 | 77% | name+unit+values | 0 | [68, 75, 81, 85, 90, 94, 98, 102, 108] | AF[77.66,] AM[76.79,] | N[7567] | Pt-Glomerulussuodosnopeus, estimoitu, Cockcroftin-Gaultin kaava | Patient |  | Glomerular filtration rate/1.73 sq M.predicted [Volume Rate/Area] in Serum or Plasma by Creatinine-based formula (Cockcroft-Gault) |
| 4820 | pt-gfre-cg |  |  | 2276 | 983 | 18% | name+values | 57.51 | [40.7, 49.9, 57, 62, 67, 74, 81.7, 90.3, 106.3] | AF[88.91,] AM[88.46,] | N[853];A[85];H[6] | Pt-Glomerulussuodosnopeus, estimoitu, Cockcroftin-Gaultin kaava | Patient |  | Glomerular filtration rate/1.73 sq M.predicted [Volume Rate/Area] in Serum or Plasma by Creatinine-based formula (Cockcroft-Gault) |
| 4821 | pt-gfre-md | ml/min/173m2 | ml/min/173m2 | 30705 | 13403 | 40% | name+unit+values | 0 | [35, 46, 52, 57, 63, 73, 81, 90, 101] | AF[61.07,100] AM[60.29,100] | N[2993];A[10731];L[3209];H[528] | Pt-Glomerulussuodosnopeus, estimoitu, MDRD-tutkimuksen kaava (mittayksikkö: ml/min/1.73 m2) | Patient |  | Glomerular filtration rate/1.73 sq M.predicted [Volume Rate/Area] in Serum or Plasma by Creatinine-based formula (MDRD) |
| 4822 | pt-gfre-md |  |  | 46404 | 19585 | 60% | name | 100 |  | AF[60,] AM[60,] | N[405];A[11];L[4589] | Pt-Glomerulussuodosnopeus, estimoitu, MDRD-tutkimuksen kaava (mittayksikkö: ml/min/1.73 m2) | Patient |  | Glomerular filtration rate/1.73 sq M.predicted [Volume Rate/Area] in Serum or Plasma by Creatinine-based formula (MDRD) |
| 4823 | pt-gfreep | ml/min/173m2 | ml/min/173m2 | 12678 | 2687 | 94% | name+unit+values | 0 | [43, 54, 62, 68, 74, 80, 85, 90, 96] | AF[63.59,] AM[63.69,] | N[1506];A[4292] |  | Patient |  | Glomerular filtration rate/1.73 sq M.predicted [Volume Rate/Area] in Serum or Plasma by Creatinine-based formula (CKD-EPI) |
| 4824 | pt-gfreep |  |  | 798 | 589 | 6% | name+values | 3.38 | [48, 58, 66, 72, 78, 82, 87, 92, 100] | AF[68.03,] AM[64.44,] | N[18];H[214] |  | Patient |  | Glomerular filtration rate/1.73 sq M.predicted [Volume Rate/Area] in Serum or Plasma by Creatinine-based formula (CKD-EPI) |
| 4825 | pt-gfreepi | ml/min/173m2 | ml/min/173m2 | 2790519 | 286078 | 95% | name+unit+values | 0 | [39, 53, 63, 71, 79, 85, 90, 96, 105] | AF[69.29,] AM[67.26,] | N[191547];A[617282];L[160281];H[44330] |  | Patient |  | Glomerular filtration rate/1.73 sq M.predicted [Volume Rate/Area] in Serum or Plasma by Creatinine-based formula (CKD-EPI) |
| 4826 | pt-gfreepi | form | ml/min/173m2 | 17022 | 3023 | 1% | name+unit+values | 0 | [41.4, 52.9, 61.2, 68, 74.2, 80.3, 85.6, 90.5, 97.1] | AF[63.69,] AM[62.97,] | N[782];A[409] |  | Patient |  | Glomerular filtration rate/1.73 sq M.predicted [Volume Rate/Area] in Serum or Plasma by Creatinine-based formula (CKD-EPI) |
| 4827 | pt-gfreepi |  |  | 131365 | 40533 | 4% | name | 100 |  | AF[74.02,] AM[70.37,] | N[20019];A[138];L[25884] |  | Patient |  | Glomerular filtration rate/1.73 sq M.predicted [Volume Rate/Area] in Serum or Plasma by Creatinine-based formula (CKD-EPI) |
| 4828 | pt-gfreepio1 | ml/min/173m2 | ml/min/173m2 | 680 | 237 | 47% | name+unit+values | 0 | [63, 68, 75, 79, 82, 85, 87, 92, 99] |  | N[27];L[22] |  | Patient |  | Glomerular filtration rate/1.73 sq M.predicted [Volume Rate/Area] in Serum or Plasma by Creatinine-based formula (CKD-EPI) |
| 4829 | pt-gfreepio1 |  |  | 768 | 218 | 53% | name+values | 43.49 | [21, 27, 36, 42, 48, 52, 54, 58, 64] |  | A[437] |  | Patient |  | Glomerular filtration rate/1.73 sq M.predicted [Volume Rate/Area] in Serum or Plasma by Creatinine-based formula (CKD-EPI) |
| 4830 | pt-gfrekce | ml/min/173m2 | ml/min/173m2 | 9922 | 3634 | 98% | name+unit+values | 0 | [19, 25, 31, 37, 43, 50, 58, 68, 84] | AF[75.61,] AM[73.75,] | N[1228];A[570];L[7972] |  | Patient |  | Glomerular filtration rate/1.73 sq M.predicted [Volume Rate/Area] in Serum or Plasma by Creatinine and Cystatin C-based formula (CKD-EPI) |
| 4831 | pt-gfrekce |  |  | 220 | 192 | 2% | name+values | 5.45 | [22, 27, 31, 38, 43, 51, 58, 71, 87] | AF[66.81,] AM[65.9,] | N[11];A[59];L[113] |  | Patient |  | Glomerular filtration rate/1.73 sq M.predicted [Volume Rate/Area] in Serum or Plasma by Creatinine and Cystatin C-based formula (CKD-EPI) |
| 4832 | pt-gfrekys | ml/min/173m2 | ml/min/173m2 | 6944 | 2636 | 85% | name+unit+values | 0 | [12, 16, 21, 26, 32, 39, 48, 60, 79] | AF[63.86,] AM[63.47,] | N[20];A[1453];L[3488] |  | Patient |  | Glomerular filtration rate/1.73 sq M.predicted [Volume Rate/Area] in Serum or Plasma by Cystatin C-based formula |
| 4833 | pt-gfrekys |  |  | 1250 | 798 | 15% | name+values | 26.32 | [22, 30, 38, 46, 52, 60, 68, 77, 94] | AF[65.62,] AM[64.83,] | N[247];A[77];L[549] |  | Patient |  | Glomerular filtration rate/1.73 sq M.predicted [Volume Rate/Area] in Serum or Plasma by Cystatin C-based formula |
| 4834 | pt-klr-tje |  |  | 3301 | 3035 | 97% | name | 100 |  |  | N[83] |  | Patient |  | Creatinine clearance [Volume Rate/Area] in Serum or Plasma |

