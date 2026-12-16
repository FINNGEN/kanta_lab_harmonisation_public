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
Here is group 83.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3008152 | Bicarbonate [Moles/volume] in Arterial blood | LOINC | TRUE | mmol/L | 1.000 | 24,831,800 |
| 3006576 | Bicarbonate [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 1.000 | 9,677,810 |
| 3015235 | Bicarbonate [Moles/volume] in Capillary blood | LOINC | TRUE | mmol/L | 1.000 | 953,280 |
| 3027273 | Bicarbonate [Moles/volume] in Venous blood | LOINC | TRUE | mmol/L | 1.000 | 1,240,060 |
| 3007628 | Bicarbonate [Moles/volume] standard in Venous blood | LOINC | TRUE | mmol/L | 0.978 | 1,034,110 |
| 3004490 | Bicarbonate [Moles/volume] standard in Capillary blood | LOINC | TRUE | mmol/L | 0.975 | 0 |
| 3014218 | Bicarbonate [Moles/volume] standard in Arterial blood | LOINC | TRUE | mmol/L | 0.972 | 3,062,860 |
| 42868453 | Bicarbonate [Moles/volume] standard in Plasma | LOINC | TRUE | mmol/L | 0.937 | 0 |
| 3016293 | Bicarbonate [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.930 | 32,866,510 |
| 1617100 | Bicarbonate [Moles/volume] standard in Central venous blood | LOINC | TRUE | mmol/L | 0.911 | 0 |
| 1616794 | Bicarbonate [Moles/volume] in Central venous blood | LOINC | TRUE | mmol/L | 0.902 | 0 |
| 3006538 | Bicarbonate [Moles/volume] standard in Mixed venous blood | LOINC | TRUE | mmol/L | 0.901 | 0 |
| 3018650 | Bicarbonate [Moles/volume] in Venous cord blood | LOINC | TRUE | mmol/L | 0.895 | 105,290 |
| 3025817 | Bicarbonate [Moles/volume] in Mixed venous blood | LOINC | TRUE | mmol/L | 0.892 | 275,350 |
| 3017809 | Bicarbonate [Moles/volume] in Arterial cord blood | LOINC | TRUE | mmol/L | 0.892 | 584,490 |
| 3040637 | Bicarbonate [Moles/volume] standard in Venous cord blood | LOINC | TRUE | mmol/L | 0.891 | 0 |
| 3041008 | Bicarbonate [Moles/volume] standard in Arterial cord blood | LOINC | TRUE | mmol/L | 0.885 | 0 |
| 3024655 | Bicarbonate [Moles/volume] in Body fluid | LOINC | TRUE | mmol/L | 0.878 | 110,840 |
| 3027389 | Bicarbonate [Moles/volume] in Red Blood Cells | LOINC | TRUE | mmol/L | 0.872 | 0 |
| 36305033 | Bicarbonate goal [Moles/volume] Blood | LOINC | TRUE |  | 0.859 | 0 |
| 3037749 | Bicarbonate [Moles/volume] in Cord blood | LOINC | TRUE | mmol/L | 0.849 | 41,200 |
| 3035173 | Hydrogen ion [Moles/volume] in Arterial blood | LOINC | TRUE | mmol/L | 0.833 | 0 |
| 3031248 | Chloride [Moles/volume] in Arterial blood | LOINC | TRUE | mmol/L | 0.829 | 534,400 |
| 3049133 | Carbon dioxide, total [Moles/volume] in Venous blood by calculation | LOINC | TRUE | mmol/L | 0.829 | 105,020 |
| 3038734 | Carbon dioxide, total [Moles/volume] in Capillary blood by calculation | LOINC | TRUE | mmol/L | 0.826 | 219,590 |
| 3037663 | Carbon dioxide, total [Moles/volume] in Arterial blood by calculation | LOINC | TRUE | mmol/L | 0.825 | 1,719,230 |
| 3014637 | Bicarbonate [Moles/volume] in Specimen | LOINC | TRUE | mmol/L | 0.824 | 2,843,630 |
| 3011510 | Bicarbonate [Moles/volume] in Water | LOINC | TRUE | mmol/L | 0.819 | 0 |
| 3031147 | Carbon dioxide, total [Moles/volume] in Blood by calculation | LOINC | TRUE | mmol/L | 0.812 | 680,300 |
| 3023940 | Bicarbonate [Moles/volume] in Amniotic fluid | LOINC | TRUE | mmol/L | 0.808 | 0 |
| 3034988 | Calcium [Moles/volume] in Capillary blood | LOINC | TRUE | mmol/L | 0.778 | 1,230 |
| 1092214 | Calcium [Moles/volume] in Arterial blood | LOINC | TRUE | mmol/L | 0.776 | 0 |
| 37170326 | Bicarbonate molar concentration in arterial blood | SNOMED | TRUE |  | 0.763 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2305 | ab-ahco3 | mmol/l | mmol/l | 102790 | 19657 | 91% | name+unit+values | 0 | [20, 22, 23.2, 24.2, 25, 26, 27.2, 29, 31.9] | AF[21.11,27.84] AM[21.11,27.84] MF[21.29,27.42] MM[21.02,27.98] | A[26374] |  | Arterial blood |  | Bicarbonate [Moles/volume] in Arterial blood |
| 2306 | ab-ahco3 |  |  | 9743 | 2320 | 9% | name | 99.83 |  | AF[21.98,26.08] AM[21.99,26.06] | A[5438] |  | Arterial blood |  | Bicarbonate [Moles/volume] in Arterial blood |
| 2307 | ab-ahco3vt | mmol/l | mmol/l | 90 | 70 | 36% | name+unit+values | 0 | [18.9, 20.9, 21.8, 22.6, 23.5, 24.5, 25.6, 26.7, 28.3] |  | A[28] |  | Arterial blood |  | Bicarbonate [Moles/volume] in Arterial blood by calculation |
| 2308 | ab-ahco3vt |  |  | 160 | 109 | 64% | name+values | 1.25 | [18.8, 20.9, 21.9, 23.1, 23.8, 24.6, 25.4, 26.8, 29.2] |  | A[49] |  | Arterial blood |  | Bicarbonate [Moles/volume] in Arterial blood by calculation |
| 2309 | ab-chco3 | mmol/l | mmol/l | 10 | 10 | 100% | name+unit | 0 |  |  |  |  | Arterial blood |  | Bicarbonate [Moles/volume] in Arterial blood by calculation |
| 2310 | ab-hco3 | mmol/l | mmol/l | 5989 | 2456 | 97% | name+unit+values | 0 | [20.6, 22.3, 23.5, 24.5, 25.2, 26, 27.1, 28.9, 31.8] | AF[22,26.5] AM[22,26.37] MF[22,26.47] MM[22,26] | A[3195] |  | Arterial blood |  | Bicarbonate [Moles/volume] in Arterial blood |
| 2311 | ab-hco3 |  |  | 207 | 153 | 3% | name+values | 33.33 | [19.1, 23.5, 24.6, 25.8, 26.5, 27, 27.8, 29.9, 31.9] | AF[22,26.12] AM[22,26.08] | A[98] |  | Arterial blood |  | Bicarbonate [Moles/volume] in Arterial blood |
| 2312 | ab-hco3-st | mmol/l | mmol/l | 287123 | 25032 | 100% | name+unit+values | 0 | [20.6, 22, 23, 24, 25, 25, 26, 27, 29] | AF[22,26] AM[22,26] MF[22,26] MM[22,26] | N[132881];A[9404];L[49790];H[86779] |  | Arterial blood | Stability | Bicarbonate [Moles/volume] in Arterial blood by calculation |
| 2313 | ab-hco3-st |  |  | 295 | 255 | 0% | name | 100 |  |  | N[100] |  | Arterial blood | Stability | Bicarbonate [Moles/volume] in Arterial blood by calculation |
| 2314 | ab-shco3 | mmol/l | mmol/l | 51290 | 11084 | 99% | name+unit+values | 0 | [21.5, 23, 24, 24.8, 25.4, 26.1, 26.9, 27.9, 29.6] | AF[22,26] AM[22,26] MF[22,26] MM[22,26] | A[20974];L[1513];H[4798] |  | Arterial blood |  | Bicarbonate standard [Moles/volume] in Arterial blood |
| 2315 | ab-shco3 |  |  | 260 | 197 | 1% | name+values | 69.23 | [19.4, 22.2, 23.5, 24.6, 25.3, 26, 27, 28.8, 31.6] | AF[22,26] AM[22,26] | A[9];L[13];H[31] |  | Arterial blood |  | Bicarbonate standard [Moles/volume] in Arterial blood |
| 2316 | b-hco3 | mmol/l | mmol/l | 3017 | 650 | 96% | name+unit+values | 0 | [18.9, 20.7, 22, 23, 23.9, 25, 26.1, 27.5, 30.2] | AF[22,27] AM[22,27] MF[22,27] MM[22,27] | A[1583] |  | Blood |  | Bicarbonate [Moles/volume] in Blood |
| 2317 | b-hco3 |  |  | 124 | 83 | 4% | name | 100 |  | AM[22,27] |  |  | Blood |  | Bicarbonate [Moles/volume] in Blood |
| 2318 | cb-ahco3 | mmol/l | mmol/l | 17652 | 6079 | 94% | name+unit+values | 0 | [19.1, 21.1, 22.7, 24, 25, 26.2, 27.5, 29.2, 32.2] | AF[21.93,27.07] AM[21.92,27.08] MF[21.96,27.04] MM[21.58,27.42] | A[7706];L[981];H[1249] |  | Capillary blood |  | Bicarbonate [Moles/volume] in Capillary blood |
| 2319 | cb-ahco3 |  |  | 1082 | 776 | 6% | name+values | 79.39 | [19.3, 22, 23.8, 25.1, 26, 27, 28.2, 29.8, 32.8] | AF[21.99,27.01] AM[22,27] MF[22,27] MM[21.9,27.1] | N[57];A[168];L[29];H[56] |  | Capillary blood |  | Bicarbonate [Moles/volume] in Capillary blood |
| 2320 | cb-hco3 | mmol/l | mmol/l | 6213 | 2023 | 99% | name+unit+values | 0 | [18.4, 20.3, 21.9, 23, 24, 25, 26.5, 28, 32] | AF[22,26] AM[22,26] MF[22,26] MM[22,26] | A[3953] |  | Capillary blood |  | Bicarbonate [Moles/volume] in Capillary blood |
| 2321 | cb-hco3 |  |  | 84 | 71 | 1% | name | 100 |  | AF[22,26] AM[22,26] |  |  | Capillary blood |  | Bicarbonate [Moles/volume] in Capillary blood |
| 2322 | cb-hco3-mi | mmol/l | mmol/l | 18 | 12 | 100% | name+unit | 0 |  |  |  |  | Capillary blood | Micro | Bicarbonate [Moles/volume] in Capillary blood |
| 2323 | cb-hco3-st | mmol/l | mmol/l | 72302 | 16520 | 99% | name+unit+values | 0 | [21, 22.4, 23.3, 24, 25, 25.7, 26.5, 27.7, 29.7] | AF[22,26] AM[22,26] MF[22,26] MM[22,26] | N[3424];A[33734];L[687];H[1685] |  | Capillary blood | Stability | Bicarbonate [Moles/volume] in Capillary blood by calculation |
| 2324 | cb-hco3-st |  |  | 402 | 352 | 1% | name | 100 |  | AF[22,26] | N[22];A[7] |  | Capillary blood | Stability | Bicarbonate [Moles/volume] in Capillary blood by calculation |
| 2325 | cb-shco3 | mmol/l | mmol/l | 2960 | 823 | 99% | name+unit+values | 0 | [20, 22, 23, 24, 25, 26, 27, 28.2, 31] | AF[22,26] AM[22,26] MF[22,26] MM[22,26] | A[1713];L[12];H[62] |  | Capillary blood |  | Bicarbonate standard [Moles/volume] in Capillary blood |
| 2326 | cb-shco3 |  |  | 44 | 33 | 1% | name | 70.45 |  | AF[22,26] AM[22,26] | A[13] |  | Capillary blood |  | Bicarbonate standard [Moles/volume] in Capillary blood |
| 2327 | mb-ahco3 | mmol/l | mmol/l | 2772 | 161 | 96% | name+unit+values | 0 | [20.5, 22.1, 23, 23.7, 24.5, 25.1, 25.8, 26.5, 27.7] | AF[22,27] AM[22,27] | A[388] |  |  |  | Bicarbonate [Moles/volume] in Blood |
| 2328 | mb-hco3-st | mmol/l | mmol/l | 973 | 265 | 100% | name+unit+values | 0 | [19, 21, 22, 23, 23, 24, 25, 25, 27] |  | N[473] |  |  | Stability | Bicarbonate [Moles/volume] in Blood by calculation |
| 2329 | p-hco3 | mmol/l | mmol/l | 303605 | 33439 | 100% | name+unit+values | 0.22 | [20, 22, 23, 24, 25, 26, 27, 28, 30] | AF[22,27] AM[22,27] MF[22,27] MM[22,27] | N[154018];A[16929] |  | Plasma |  | Bicarbonate [Moles/volume] in Plasma |
| 2330 | p-hco3 |  |  | 1402 | 949 | 0% | name+values | 57.7 | [20.2, 21.9, 23.4, 25, 25.8, 27, 28.4, 30.7, 34.2] | AF[22,27] AM[22,27] | N[38];A[355] |  | Plasma |  | Bicarbonate [Moles/volume] in Plasma |
| 2331 | pb-shco3 | mmol/l | mmol/l | 45 | 17 | 100% | name+unit | 0 |  |  |  |  |  |  | Bicarbonate standard [Moles/volume] in Blood |
| 2332 | ua-hco3-st | mmol/l | mmol/l | 360 | 353 | 100% | name+unit+values | 0 | [16, 17, 18, 19, 20, 20, 21, 22, 23] |  | N[62] |  | Umbilical artery blood | Stability | Bicarbonate [Moles/volume] in Umbilical artery blood |
| 2333 | ua-shco3 | mmol/l | mmol/l | 73 | 68 | 100% | name+unit+values | 0 | [17.3, 18.4, 19.4, 20, 20.5, 21.2, 22.2, 22.6, 23] |  |  |  | Umbilical artery blood |  | Bicarbonate standard [Moles/volume] in Umbilical artery blood |
| 2334 | uv-hco3-st | mmol/l | mmol/l | 71 | 71 | 100% | name+unit+values | 0 | [15, 17, 18, 19, 20, 21, 21, 22, 22] |  | N[21] |  | Umbilical venous blood | Stability | Bicarbonate [Moles/volume] in Umbilical vein blood |
| 2335 | uv-shco3 | mmol/l | mmol/l | 83 | 75 | 100% | name+unit+values | 0 | [17.8, 19.5, 20.4, 20.9, 21.6, 22.2, 22.7, 23.1, 23.7] |  |  |  | Umbilical venous blood |  | Bicarbonate standard [Moles/volume] in Umbilical vein blood |
| 2336 | vb-ahco3 | mmol/l | mmol/l | 37306 | 10128 | 95% | name+unit+values | 0 | [20.9, 22.8, 24, 25, 25.8, 26.5, 27.3, 28.5, 30.1] | AF[22.69,28.66] AM[22.67,28.66] MF[22.38,28.81] MM[22.52,28.74] | N[12];A[13738] |  | Venous blood |  | Bicarbonate [Moles/volume] in Venous blood |
| 2337 | vb-ahco3 |  |  | 1866 | 1118 | 5% | name | 97.48 |  | AF[22,29] AM[22.06,28.97] MM[22.15,28.92] |  |  | Venous blood |  | Bicarbonate [Moles/volume] in Venous blood |
| 2338 | vb-ahco3vt | mmol/l | mmol/l | 354 | 236 | 46% | name+unit+values | 0 | [21.2, 22.5, 23.5, 24.3, 25, 25.7, 26.6, 27.8, 29.4] |  | N[36];A[94] |  | Venous blood |  | Bicarbonate [Moles/volume] in Venous blood by calculation |
| 2339 | vb-ahco3vt |  |  | 409 | 302 | 54% | name+values | 0.73 | [21.5, 23.1, 23.8, 24.7, 25.3, 26, 26.7, 27.8, 29.1] |  | A[77] |  | Venous blood |  | Bicarbonate [Moles/volume] in Venous blood by calculation |
| 2340 | vb-hco3 | mmol/l | mmol/l | 1209 | 334 | 89% | name+unit+values | 0 | [20.5, 22, 23, 24, 24.9, 25.6, 26.8, 28, 30] | AF[24,28] AM[23.35,28] | N[56];A[223];L[16];H[7] |  | Venous blood |  | Bicarbonate [Moles/volume] in Venous blood |
| 2341 | vb-hco3 |  |  | 144 | 120 | 11% | name+values | 25.69 | [20.7, 22.6, 23.4, 24.6, 25.4, 25.9, 27, 27.8, 29.2] |  | A[49] |  | Venous blood |  | Bicarbonate [Moles/volume] in Venous blood |
| 2342 | vb-hco3-st | mmol/l | mmol/l | 113481 | 23569 | 100% | name+unit+values | 0 | [20, 21, 22, 23, 24, 25, 25, 26, 28] | AF[24,28] AM[24,28] MF[22.05,26.05] MM[22.08,26.08] | N[31054];A[20874];L[32479];LL[32];H[7405];HH[82] |  | Venous blood | Stability | Bicarbonate [Moles/volume] in Venous blood by calculation |
| 2343 | vb-hco3-st |  |  | 363 | 327 | 0% | name | 100 |  | AF[24,28] AM[24,28] | N[135];A[16] |  | Venous blood | Stability | Bicarbonate [Moles/volume] in Venous blood by calculation |
| 2344 | vb-shco3 | mmol/l | mmol/l | 21009 | 6901 | 99% | name+unit+values | 0 | [20.3, 22.1, 23.2, 24.1, 24.8, 25.5, 26.3, 27.4, 29.1] | AF[24,28] AM[24,28] MF[24,28] MM[24,28] | A[7243];L[2626];H[1158];HH[140] |  | Venous blood |  | Bicarbonate standard [Moles/volume] in Venous blood |
| 2345 | vb-shco3 |  |  | 193 | 142 | 1% | name+values | 38.86 | [19, 21.3, 22.7, 23.8, 24.8, 25.4, 26.8, 29.8, 31.5] | AF[24,28] AM[24,28] | A[58];L[22] |  | Venous blood |  | Bicarbonate standard [Moles/volume] in Venous blood |
| 2346 | zb-ahco3 | mmol/l | mmol/l | 4383 | 605 | 80% | name+unit+values | 0 | [22, 23.2, 24, 25, 26, 27, 28, 29, 31] | AF[22,29] AM[22,29] | A[1177] |  | Central blood |  | Bicarbonate [Moles/volume] in Blood |
| 2347 | zb-ahco3 |  |  | 1065 | 142 | 20% | name | 100 |  |  |  |  | Central blood |  | Bicarbonate [Moles/volume] in Blood |

