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
Here is group 194.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3019900 | Cholesterol [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 1.000 | 3,139,390 |
| 3023602 | Cholesterol in HDL [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 1.000 | 3,073,020 |
| 3038988 | Cholesterol in LDL [Moles/volume] in Serum or Plasma by calculation | LOINC | TRUE | mmol/L | 1.000 | 298,720 |
| 3020564 | Creatinine [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 1.000 | 6,797,280 |
| 3004410 | Hemoglobin A1c/Hemoglobin.total in Blood | LOINC | TRUE | % | 1.000 | 107,300,520 |
| 3029187 | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 1.000 | 2,860,760 |
| 3025839 | Triglyceride [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 1.000 | 3,225,460 |
| 3026493 | Urate [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 1.000 | 1,228,620 |
| 46236952 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine-based formula (MDRD)/1.73 sq M | LOINC | TRUE | mL/min | 0.985 | 185,449,030 |
| 40764999 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine-based formula (CKD-EPI)/1.73 sq M | LOINC | TRUE | mL/min | 0.983 | 12,293,620 |
| 36660257 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine and Cystatin C-based formula (CKD-EPI)/1.73 sq M | LOINC | TRUE | mL/min | 0.970 | 5,620,990 |
| 46235076 | Creatinine [Moles/volume] in Serum, Plasma or Blood | LOINC | TRUE | umol/L | 0.967 | 40,030 |
| 3029435 | Natriuretic peptide.B prohormone N-Terminal [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 0.961 | 1,930 |
| 648637 | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Serum, Plasma or Blood by Immunoassay | LOINC | FALSE |  | 0.957 | 0 |
| 42529224 | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | ng/L | 0.955 | 5,650 |
| 1619025 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine-based formula (CKD-EPI 2021)/1.73 sq M | LOINC | TRUE | mL/min | 0.948 | 19,297,660 |
| 3005446 | Hemoglobin A1/Hemoglobin.total in Blood | LOINC | TRUE | % | 0.948 | 124,890 |
| 42870364 | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Blood by Immunoassay | LOINC | TRUE | ng/L | 0.944 | 4,964,660 |
| 3028288 | Cholesterol in LDL [Mass/volume] in Serum or Plasma by calculation | LOINC | TRUE | mg/L | 0.942 | 86,999,640 |
| 1469712 | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Serum, Plasma or Blood by Rapid immunoassay | LOINC | TRUE | ng/L | 0.941 | 0 |
| 36303797 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine-based formula (CKD-EPI)/1.73 sq M among non black population | LOINC | TRUE | mL/min | 0.941 | 25,689,800 |
| 3020189 | Cholesterol in HDL 2 [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.939 | 9,530 |
| 42869913 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine-based formula (MDRD)/1.73 sq M among male population | LOINC | TRUE | mL/min | 0.938 | 16,400 |
| 649308 | Natriuretic peptide.B prohormone N-Terminal [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.935 | 0 |
| 1619026 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine and Cystatin C-based formula (CKD-EPI 2021)/1.73 sq M | LOINC | TRUE | mL/min | 0.934 | 512,980 |
| 3049187 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine-based formula (MDRD)/1.73 sq M among non black population | LOINC | TRUE | mL/min | 0.934 | 119,983,520 |
| 42529225 | Natriuretic peptide.B prohormone N-Terminal [Moles/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | pmol/L | 0.932 | 0 |
| 3005561 | Cholesterol in HDL 3 [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.930 | 0 |
| 40768809 | Cholesterol in VLDL [Moles/volume] in Serum or Plasma by calculation | LOINC | TRUE | mmol/L | 0.928 | 155,520 |
| 3030104 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine-based formula (Schwartz)/1.73 sq M | LOINC | TRUE | mL/min | 0.927 | 300,519,620 |
| 3029829 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine-based formula (MDRD)/1.73 sq M among female population | LOINC | TRUE | mL/min | 0.926 | 65,860 |
| 3022192 | Triglyceride [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.926 | 122,062,100 |
| 3048773 | Triglyceride [Moles/volume] in Serum or Plasma --fasting | LOINC | TRUE | mmol/L | 0.925 | 0 |
| 40758961 | Cholesterol esters [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.922 | 0 |
| 3037556 | Urate [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.921 | 38,093,470 |
| 3965919 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine, Cystatin C and Urea-based formula (CKiD)/1.73 sq M | LOINC | TRUE | mL/min | 0.920 | 0 |
| 36306178 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine-based formula (CKD-EPI)/1.73 sq M among black population | LOINC | TRUE | mL/min | 0.919 | 26,464,620 |
| 3053283 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine-based formula (MDRD)/1.73 sq M among black population | LOINC | TRUE | mL/min | 0.917 | 147,119,300 |
| 3027114 | Cholesterol [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.917 | 125,403,880 |
| 1469767 | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Body fluid by Immunoassay | LOINC | TRUE | ng/L | 0.916 | 0 |
| 3029859 | Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Cystatin C-based formula/1.73 sq M | LOINC | TRUE | mL/min | 0.914 | 1,502,770 |
| 3005673 | Hemoglobin A1c/Hemoglobin.total in Blood by HPLC | LOINC | TRUE | % | 0.912 | 3,919,530 |
| 3001308 | Cholesterol in LDL [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.908 | 3,110,520 |
| 3016723 | Creatinine [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.908 | 409,586,930 |
| 3007070 | Cholesterol in HDL [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.907 | 120,196,300 |
| 1260102 | Creatinine [Moles/volume] in Serum or Plasma by LC/MS/MS | LOINC | TRUE | umol/L | 0.906 | 0 |
| 40759253 | Cholesterol in HDL 2a [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.904 | 1,620 |
| 3020428 | Hemoglobin A/Hemoglobin.total in Blood | LOINC | TRUE | % | 0.904 | 765,260 |
| 44787075 | Cholestanol [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.902 | 0 |
| 3038920 | Triglyceride in VLDL [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.898 | 1,410 |
| 40757504 | Cholesterol.non-esterified [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.898 | 0 |
| 3007263 | Hemoglobin A1c/Hemoglobin.total in Blood by calculation | LOINC | TRUE | % | 0.896 | 242,730 |
| 3041735 | Creatinine [Moles/volume] in Serum or Plasma --baseline | LOINC | TRUE | umol/L | 0.894 | 0 |
| 3019038 | Triglyceride [Moles/volume] in Serum or Plasma --12 hours fasting | LOINC | TRUE | mmol/L | 0.894 | 0 |
| 40759254 | Cholesterol in HDL 2b [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.894 | 0 |
| 40762887 | Creatinine [Moles/volume] in Blood | LOINC | TRUE | umol/L | 0.894 | 192,550 |
| 3022487 | Cholesterol in VLDL [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.894 | 28,650 |
| 44817191 | Cholesterol sulfate [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.893 | 0 |
| 42868692 | Triglyceride [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.892 | 54,410 |
| 3015548 | Cholesterol [Moles/volume] in Specimen | LOINC | TRUE | mmol/L | 0.888 | 17,040 |
| 3012789 | Triglyceride [Moles/volume] in Specimen | LOINC | TRUE | mmol/L | 0.887 | 7,410 |
| 3028566 | Urate [Moles/volume] in Specimen | LOINC | TRUE | mmol/L | 0.886 | 0 |
| 3011960 | Natriuretic peptide B [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.885 | 6,007,880 |
| 3006442 | Creatine [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.884 | 3,020 |
| 3026726 | Creatinine [Moles/volume] in Specimen | LOINC | TRUE | umol/L | 0.884 | 17,660 |
| 3050630 | Triglyceride in HDL 3 [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.883 | 0 |
| 3009508 | Creatinine [Moles/volume] in Urine | LOINC | TRUE | mmol/L | 0.876 | 880,220 |
| 3027874 | Urate [Moles/volume] in Urine | LOINC | TRUE | umol/L | 0.874 | 27,490 |
| 3040495 | Creatinine [Moles/volume] in Serum or Plasma --pre dialysis | LOINC | TRUE | mmol/L | 0.873 | 0 |
| 3030792 | Cholesterol in HDL [Moles/volume] in Body fluid | LOINC | TRUE | mmol/L | 0.871 | 0 |
| 647936 | Urate [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.870 | 0 |
| 36031267 | Cholesterol in LDL [Moles/volume] in Serum or Plasma by Calculated by Martin-Hopkins | LOINC | TRUE | mmol/L | 0.869 | 0 |
| 3009596 | Cholesterol in VLDL [Mass/volume] in Serum or Plasma by calculation | LOINC | TRUE | mg/L | 0.866 | 46,419,010 |
| 42869630 | Hemoglobin A1c/Hemoglobin.total [Pure mass fraction] in Blood | LOINC | TRUE |  | 0.861 | 0 |
| 3026101 | Triglyceride [Moles/volume] in Body fluid | LOINC | TRUE | mmol/L | 0.859 | 11,160 |
| 42870529 | Cholesterol in LDL [Moles/volume] in Serum or Plasma by Direct assay | LOINC | TRUE | mmol/L | 0.858 | 316,650 |
| 3008520 | Urate [Moles/volume] in Body fluid | LOINC | TRUE | umol/L | 0.858 | 1,860 |
| 3040324 | Triglyceride in HDL 2 [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.858 | 0 |
| 3020784 | Hemoglobin A2/Hemoglobin.total in Blood | LOINC | TRUE | % | 0.857 | 751,980 |
| 3031973 | Hemoglobin A/Hemoglobin.total in Blood by HPLC | LOINC | TRUE | % | 0.851 | 37,940 |
| 3002957 | Hemoglobin A3/Hemoglobin.total in Blood | LOINC | TRUE | % | 0.848 | 0 |
| 3020779 | Urea [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.845 | 0 |
| 3007339 | Hemoglobin H/Hemoglobin.total in Blood | LOINC | TRUE | % | 0.844 | 0 |
| 1175889 | Cholesterol in LDL 1 [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.840 | 0 |
| 1175998 | Cholesterol in LDL 2 [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.837 | 0 |
| 3012713 | Urate [Moles/volume] in 24 hour Urine | LOINC | TRUE | umol/L | 0.833 | 0 |
| 3042301 | Urate [Moles/volume] in Synovial fluid | LOINC | TRUE | umol/L | 0.828 | 0 |
| 21491327 | Allopurinol [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.828 | 0 |
| 3034639 | Hemoglobin A1c [Mass/volume] in Blood | LOINC | TRUE | g/L | 0.826 | 212,050 |
| 40762351 | Hemoglobin [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.779 | 4,612,970 |
| 46235168 | Fasting glucose [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.746 | 0 |
| 3020491 | Glucose [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.745 | 3,902,940 |
| 3039720 | Glucose mean value [Moles/volume] in Blood Estimated from glycated hemoglobin | LOINC | TRUE | mmol/L | 0.734 | 1,185,430 |
| 21490721 | Hemoglobin [Moles/volume] in Arterial blood | LOINC | TRUE | mmol/L | 0.715 | 0 |
| 3014354 | Hemoglobin A2 [Moles/volume] in Blood by Chromatography column | LOINC | TRUE | mmol/L | 0.704 | 5,080 |
| 46236950 | Fasting glucose [Moles/volume] in Serum, Plasma or Blood | LOINC | TRUE | mmol/L | 0.684 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5516 | fp-triglyviitasaari | mmol/l | mmol/l | 99 | 97 | 90% | name+unit+values | 0 | [0.72, 0.85, 0.96, 1.03, 1.2, 1.36, 1.59, 1.93, 2.37] | AF[0.5,2.6] AM[0.5,2.6] | N[93] |  | Fasting plasma |  | Triglyceride [Moles/volume] in Serum or Plasma |
| 5517 | fp-triglyviitasaari |  |  | 11 | 11 | 10% | name | 100 |  |  |  |  | Fasting plasma |  | Triglyceride [Moles/volume] in Serum or Plasma |
| 5518 | p-kol-hdlviitasaar | mmol/l | mmol/l | 99 | 97 | 90% | name+unit+values | 0 | [1.06, 1.25, 1.41, 1.47, 1.54, 1.62, 1.68, 1.79, 1.99] | AF[1,2.7] AM[0.8,2.1] | N[91] |  | Plasma |  | Cholesterol in HDL [Moles/volume] in Serum or Plasma |
| 5519 | p-kol-hdlviitasaar |  |  | 11 | 11 | 10% | name | 100 |  |  |  |  | Plasma |  | Cholesterol in HDL [Moles/volume] in Serum or Plasma |
| 5520 | p-kolviitasaari | mmol/l | mmol/l | 99 | 97 | 90% | name+unit+values | 0 | [3.2, 3.6, 3.8, 4, 4.2, 4.6, 5, 5.4, 6] | AF[0,5] AM[0,5] | N[70];H[29] |  | Plasma |  | Cholesterol [Moles/volume] in Serum or Plasma |
| 5521 | p-kolviitasaari |  |  | 11 | 11 | 10% | name | 100 |  |  |  |  | Plasma |  | Cholesterol [Moles/volume] in Serum or Plasma |
| 5522 | p-krea+gfr,p-krea | umol/l | umol/l | 5036 | 713 | 99% | name+unit+values | 0 | [57, 63, 68, 72, 77, 83, 90, 100, 122] | AF[40,90] | N[3742];L[145];H[1149] |  | Plasma |  | Creatinine [Moles/volume] in Serum or Plasma |
| 5523 | p-krea+gfr,p-krea |  |  | 43 | 35 | 1% | name | 83.72 |  | AF[40,90] AM[60,100] | H[8] |  | Plasma |  | Creatinine [Moles/volume] in Serum or Plasma |
| 5524 | p-krea+gfr,pt-gfre | ml/min/173m2 | ml/min/173m2 | 4246 | 664 | 99% | name+unit+values | 0 | [44, 55, 63, 69, 76, 81, 87, 92, 101] | AF[71.88,70] AM[69.7,70] | N[2465];L[1699] |  | Plasma |  | Glomerular filtration rate/1.73 sq M.predicted [Volume Rate/Area] in Serum or Plasma by Creatinine-based formula (CKD-EPI) |
| 5525 | p-krea+gfr,pt-gfre |  |  | 28 | 25 | 1% | name | 100 |  | AF[67.8,] AM[67.78,] |  |  | Plasma |  | Glomerular filtration rate/1.73 sq M.predicted [Volume Rate/Area] in Serum or Plasma by Creatinine-based formula (CKD-EPI) |
| 5526 | p-krea+gfr,pt-gfre-md | ml/min/173m2 | ml/min/173m2 | 501 | 259 | 67% | name+unit+values | 0 | [40, 51, 58, 64, 70, 76, 82, 90, 103] | AF[60.55,] AM[60.21,] | N[270];L[169] |  | Plasma |  | Glomerular filtration rate/1.73 sq M.predicted [Volume Rate/Area] in Serum or Plasma by Creatinine-based formula (MDRD) |
| 5527 | p-krea+gfr,pt-gfre-md |  |  | 245 | 137 | 33% | name | 97.14 |  | AF[60,] | N[230];L[8] |  | Plasma |  | Glomerular filtration rate/1.73 sq M.predicted [Volume Rate/Area] in Serum or Plasma by Creatinine-based formula (MDRD) |
| 5528 | p-krea+gfrviitasaar,p-krea | umol/l | umol/l | 258 | 171 | 100% | name+unit+values | 0 | [61, 66, 69, 73, 79, 84, 91, 102, 127] | AF[40,90] AM[60,100] | N[192];H[66] |  | Plasma |  | Creatinine [Moles/volume] in Serum or Plasma |
| 5529 | p-krea+gfrviitasaar,pt-gfre | ml/min/173m2 | ml/min/173m2 | 274 | 180 | 100% | name+unit+values | 0 | [38, 53, 60, 67, 74, 78, 83, 87, 93] | AF[64.79,] AM[64.84,] | N[178];L[96] |  | Plasma |  | Glomerular filtration rate/1.73 sq M.predicted [Volume Rate/Area] in Serum or Plasma by Creatinine-based formula (CKD-EPI) |
| 5530 | p-probnpviitasaari | ng/l | ng/l | 10 | 9 | 100% | name+unit | 0 |  |  |  |  | Plasma |  | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Serum or Plasma |
| 5531 | p-sldlviitasaari | mmol/l | mmol/l | 100 | 98 | 90% | name+unit+values | 0 | [1.5, 1.7, 1.8, 2, 2.2, 2.7, 3, 3.3, 3.8] | AF[0,3] AM[0,3] | N[72];H[28] |  | Plasma |  | Cholesterol in LDL [Moles/volume] in Serum or Plasma by calculation |
| 5532 | p-uraattiviitasaar | umol/l | umol/l | 10 | 9 | 100% | name+unit | 0 |  |  |  |  | Plasma |  | Urate [Moles/volume] in Serum or Plasma |
| 5533 | pika-ghb-a,pika-ghb-a1c | % | % | 216 | 64 | 100% | name+unit+values | 0 | [5.7, 6, 6.3, 6.6, 6.9, 7.2, 7.7, 8.5, 9.8] | AF[4,6] AM[4,6] | N[46];H[170] |  |  |  | Hemoglobin A1c/Hemoglobin.total in Blood |
| 5534 | pika-ghb-a,pika-hba1c | mmol/mol | mmol/mol | 216 | 64 | 100% | name+unit+values | 0 | [39, 42, 46, 49, 52, 55, 61, 69, 84] | AF[20,42] AM[20,42] | H[171] |  |  |  | Hemoglobin A1c [Moles/mole] in Blood |
| 5535 | pika-ghb-a1c,pika-ghb-a1c | % | % | 309 | 79 | 100% | name+unit+values | 0 | [5.9, 6.2, 6.4, 6.7, 7, 7.3, 7.7, 8.3, 9.3] | AF[4,6] AM[4,6] | N[41];H[268] |  |  |  | Hemoglobin A1c/Hemoglobin.total in Blood |
| 5536 | pika-ghb-a1c,pika-hba1c | mmol/mol | mmol/mol | 305 | 79 | 100% | name+unit+values | 0 | [41, 44, 46, 49, 53, 56, 61, 67, 78] | AF[20,42] AM[20,42] | H[264] |  |  |  | Hemoglobin A1c [Moles/mole] in Blood |

