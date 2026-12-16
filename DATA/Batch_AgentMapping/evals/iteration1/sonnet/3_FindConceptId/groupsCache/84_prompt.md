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
Here is group 84.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3004410 | Hemoglobin A1c/Hemoglobin.total in Blood | LOINC | TRUE | % | 1.000 | 107,300,520 |
| 3005446 | Hemoglobin A1/Hemoglobin.total in Blood | LOINC | TRUE | % | 0.948 | 124,890 |
| 3005673 | Hemoglobin A1c/Hemoglobin.total in Blood by HPLC | LOINC | TRUE | % | 0.912 | 3,919,530 |
| 3020428 | Hemoglobin A/Hemoglobin.total in Blood | LOINC | TRUE | % | 0.904 | 765,260 |
| 3007263 | Hemoglobin A1c/Hemoglobin.total in Blood by calculation | LOINC | TRUE | % | 0.896 | 242,730 |
| 42869630 | Hemoglobin A1c/Hemoglobin.total [Pure mass fraction] in Blood | LOINC | TRUE |  | 0.861 | 0 |
| 3020784 | Hemoglobin A2/Hemoglobin.total in Blood | LOINC | TRUE | % | 0.857 | 751,980 |
| 3031973 | Hemoglobin A/Hemoglobin.total in Blood by HPLC | LOINC | TRUE | % | 0.851 | 37,940 |
| 3002957 | Hemoglobin A3/Hemoglobin.total in Blood | LOINC | TRUE | % | 0.848 | 0 |
| 3007339 | Hemoglobin H/Hemoglobin.total in Blood | LOINC | TRUE | % | 0.844 | 0 |
| 36032094 | Hemoglobin A1c/Hemoglobin.total in DBS | LOINC | TRUE | % | 0.827 | 23,240 |
| 3003309 | Hemoglobin A1c/Hemoglobin.total in Blood by Electrophoresis | LOINC | TRUE | % | 0.796 | 22,940 |
| 3024317 | Carboxyhemoglobin/Hemoglobin.total in Capillary blood | LOINC | TRUE | % | 0.794 | 4,530 |
| 3007998 | Deoxyhemoglobin/Hemoglobin.total in Capillary blood | LOINC | TRUE | % | 0.794 | 0 |
| 3034639 | Hemoglobin A1c [Mass/volume] in Blood | LOINC | TRUE | g/L | 0.741 | 212,050 |
| 44793001 | Hb A1c (Haemoglobin A1c) measurement - IFCC (International Federation of Clinical Chemistry and Laboratory Medicine) standardised | SNOMED | TRUE |  | 0.724 | 0 |
| 40762352 | Hemoglobin A1c/Hemoglobin.total in Blood by IFCC protocol | LOINC | TRUE | % | 0.721 | 2,545,970 |
| 3017703 | Fasting glucose [Moles/volume] in Capillary blood by Glucometer | LOINC | TRUE | mmol/L | 0.708 | 0 |
| 40765129 | Hemoglobin A1c/Hemoglobin.total in Blood by JDS/JSCC protocol | LOINC | TRUE | % | 0.702 | 0 |
| 3001501 | Glucose [Moles/volume] in Capillary blood by Glucometer | LOINC | TRUE | mmol/L | 0.685 | 15,729,290 |
| 37395559 | HbA1c (haemoglobin A1c) level (monitoring ranges) - IFCC (International Federation of Clinical Chemistry and Laboratory Medicine) standardised | SNOMED | TRUE |  | 0.682 | 0 |
| 3040151 | Glucose [Moles/volume] in Capillary blood | LOINC | TRUE | mmol/L | 0.678 | 0 |
| 3014354 | Hemoglobin A2 [Moles/volume] in Blood by Chromatography column | LOINC | TRUE | mmol/L | 0.669 | 5,080 |
| 46235168 | Fasting glucose [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.668 | 0 |
| 3039720 | Glucose mean value [Moles/volume] in Blood Estimated from glycated hemoglobin | LOINC | TRUE | mmol/L | 0.667 | 1,185,430 |
| 37395558 | HbA1c (haemoglobin A1c) level (diagnostic reference range) - IFCC (International Federation of Clinical Chemistry and Laboratory Medicine) standardised | SNOMED | TRUE |  | 0.667 | 0 |
| 3029327 | Hydrogen ion [Moles/volume] in Capillary blood | LOINC | TRUE | nmol/L | 0.654 | 0 |
| 40486409 | Hemoglobin A1c target value using International Federation of Clinical Chemistry and Laboratory Medicine standardized method | SNOMED | TRUE |  | 0.653 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2348 | b-ehba1c | mmol/mol | mmol/mol | 7 | 6 | 100% | name+unit | 0 |  |  |  |  | Blood |  | Hemoglobin A1c [Moles/mole] in Blood by IFCC protocol |
| 2349 | b-ghb-a1c | % | % | 87835 | 51513 | 86% | name+unit+values | 0 | [5.2, 5.4, 5.6, 5.7, 5.9, 6.1, 6.5, 7.1, 8.1] | AF[4.15,6.07] AM[4.16,6.1] MF[4.23,6.32] MM[4.03,6] | N[4553];A[25252];H[7752] |  | Blood |  | Hemoglobin A1c/Hemoglobin.total in Blood |
| 2350 | b-ghb-a1c | mmol/mol | mmol/mol | 2333 | 1030 | 2% | name+unit+values | 0 | [37, 40, 42, 44, 46, 49, 52, 59, 68] | AF[20,42] AM[20,42] | A[1406] |  | Blood |  | Hemoglobin A1c [Moles/mole] in Blood by IFCC protocol |
| 2351 | b-ghb-a1c |  |  | 11369 | 4261 | 11% | name | 100 |  | AF[4.02,6.04] AM[4.04,6.1] MF[4,6] | N[9] |  | Blood |  | Hemoglobin A1c/Hemoglobin.total in Blood |
| 2352 | b-ghb-a1c,tk |  | % | 5305 | 2244 | 100% | name+unit+values | 0.17 | [5.4, 5.8, 6.2, 6.6, 7, 7.5, 7.9, 8.4, 9.3] |  |  |  | Blood |  | Hemoglobin A1c/Hemoglobin.total in Blood |
| 2353 | b-ghb-a1cv | mmol/mol | mmol/mol | 344 | 138 | 98% | name+unit+values | 0 | [41, 44, 47, 50, 53, 56, 59, 65, 73] |  | A[288] |  | Blood |  | Hemoglobin A1c [Moles/mole] in Blood by IFCC protocol |
| 2354 | b-ghb-a1cv |  |  | 6 | 6 | 2% | name | 100 |  |  |  |  | Blood |  | Hemoglobin A1c [Moles/mole] in Blood by IFCC protocol |
| 2355 | b-ghba1c | % | % | 3604 | 2424 | 99% | name+unit+values | 0 | [5.4, 5.6, 5.7, 5.9, 6.1, 6.4, 6.8, 7.4, 8.3] | AF[4,6] AM[4,6] | N[82];A[1926] |  | Blood |  | Hemoglobin A1c/Hemoglobin.total in Blood |
| 2356 | b-ghba1c |  |  | 36 | 33 | 1% | name | 77.78 |  | AF[4,6] AM[4,6] | A[8] |  | Blood |  | Hemoglobin A1c/Hemoglobin.total in Blood |
| 2357 | b-ghba1c- | % | % | 123 | 47 | 100% | name+unit | 0 |  | AF[4,6] AM[4,6] | N[38];H[85] |  | Blood |  | Hemoglobin A1c/Hemoglobin.total in Blood |
| 2358 | b-ghba1c-o |  |  | 62 | 25 | 100% | name | 50 |  | AF[4,6] AM[4,6] | H[27] |  | Blood | Qualitative test (also semi-quantitative) | Hemoglobin A1c/Hemoglobin.total in Blood |
| 2359 | b-ghba1c-oma | % | % | 360 | 85 | 97% | name+unit+values | 0 | [5.7, 5.9, 6, 6.2, 6.4, 6.7, 6.9, 7.4, 8.2] | AF[4,6] AM[4,6] | N[122];H[238] |  | Blood |  | Hemoglobin A1c/Hemoglobin.total in Blood |
| 2360 | b-ghba1c-oma |  |  | 13 | 12 | 3% | name | 100 |  | AF[4,6] AM[4,6] |  |  | Blood |  | Hemoglobin A1c/Hemoglobin.total in Blood |
| 2361 | b-ghba1c/ | % | % | 566 | 179 | 98% | name+unit+values | 0.35 | [5.6, 5.8, 6, 6.2, 6.4, 6.6, 6.8, 7.2, 7.7] | AF[4,6] AM[4,6] | N[192];H[374] |  | Blood |  | Hemoglobin A1c/Hemoglobin.total in Blood |
| 2362 | b-ghba1c/ |  |  | 11 | 10 | 2% | name | 9.09 |  |  |  |  | Blood |  | Hemoglobin A1c/Hemoglobin.total in Blood |
| 2363 | b-ghba1c/p | % | % | 506 | 221 | 70% | name+unit+values | 0 | [5.9, 6.3, 6.6, 6.9, 7.1, 7.4, 7.9, 8.3, 9.4] | AF[4,6] AM[4,6] | N[69];H[437] |  | Blood |  | Hemoglobin A1c/Hemoglobin.total in Blood |
| 2364 | b-ghba1c/p |  |  | 214 | 139 | 30% | name+values | 12.62 | [6, 6.3, 6.5, 6.7, 7, 7.3, 7.7, 8.3, 9] | AF[4,6] AM[4,6] |  |  | Blood |  | Hemoglobin A1c/Hemoglobin.total in Blood |
| 2365 | b-ghba1cp | % | % | 4865 | 1186 | 100% | name+unit+values | 0 | [6, 6.3, 6.6, 6.9, 7.2, 7.4, 7.8, 8.2, 8.9] | AF[4,6] AM[4,6] | N[92];A[401] |  | Blood |  | Hemoglobin A1c/Hemoglobin.total in Blood |
| 2366 | b-ghba1cp |  |  | 13 | 13 | 0% | name | 100 |  |  |  |  | Blood |  | Hemoglobin A1c/Hemoglobin.total in Blood |
| 2367 | b-hb-a1c | % | % | 62555 | 36564 | 87% | name+unit+values | 0 | [5.3, 5.4, 5.6, 5.8, 5.9, 6.2, 6.5, 7, 7.8] | AF[4.02,6.03] AM[4.02,6.04] MF[4.01,6] MM[4,6] | N[5967];A[15680];H[12196] | B -Hemoglobiini-A1C, glykoitunut | Blood |  | Hemoglobin A1c/Hemoglobin.total in Blood |
| 2368 | b-hb-a1c | mmol/mol | mmol/mol | 7687 | 3578 | 11% | name+unit+values | 0 | [34, 36, 38, 39, 41, 43, 47, 52, 62] | AF[20,42] AM[20,42] MF[20,42] | N[1675];A[3310];H[68] | B -Hemoglobiini-A1C, glykoitunut | Blood |  | Hemoglobin A1c [Moles/mole] in Blood by IFCC protocol |
| 2369 | b-hb-a1c |  |  | 1238 | 1143 | 2% | name | 100 |  | AF[5.44,9.2] AM[5.42,9.18] | N[73];A[13];L[25] | B -Hemoglobiini-A1C, glykoitunut | Blood |  | Hemoglobin A1c/Hemoglobin.total in Blood |
| 2370 | b-hba1c | % | % | 848 | 629 | 0% | name+unit+values | 0 | [5.3, 5.6, 5.8, 5.9, 6.1, 6.4, 6.8, 7.4, 8.5] | AF[10.06,19.64] AM[6.82,12.35] | N[21];A[320];H[57] | B -Hemoglobiini-A1c | Blood |  | Hemoglobin A1c/Hemoglobin.total in Blood |
| 2371 | b-hba1c | mmol/mol | mmol/mol | 2160569 | 405478 | 94% | name+unit+values | 0 | [33, 35, 37, 38, 40, 42, 45, 50, 60] | AF[20,41.97] AM[20,41.97] MF[20,41.96] MM[20,41.96] | N[413656];A[502076];L[154];H[317096] | B -Hemoglobiini-A1c | Blood |  | Hemoglobin A1c [Moles/mole] in Blood by IFCC protocol |
| 2372 | b-hba1c |  |  | 140698 | 68255 | 6% | name | 100 |  | AF[19.99,41.91] AM[20,41.92] MF[20,41.93] MM[20,41.82] | N[1291];A[1470];L[789];H[328] | B -Hemoglobiini-A1c | Blood |  | Hemoglobin A1c [Moles/mole] in Blood by IFCC protocol |
| 2373 | b-hba1c,t |  |  | 10329 | 2049 | 100% | name+values | 49.2 | [33, 40, 43, 47, 52, 57, 62, 68, 78] |  |  |  | Blood |  | Hemoglobin A1c [Moles/mole] in Blood by IFCC protocol |
| 2374 | b-hba1c,tk |  | mmol/mol | 7907 | 2703 | 100% | name+unit+values | 17.88 | [36, 39, 43, 48, 52, 57, 61, 67, 76] |  |  |  | Blood |  | Hemoglobin A1c [Moles/mole] in Blood by IFCC protocol |
| 2375 | b-hba1c-e | mmol/mol | mmol/mol | 85 | 61 | 100% | name+unit+values | 0 | [31.5, 33.6, 35.5, 37.1, 39.2, 40.1, 41.5, 43.1, 52.9] |  | H[23] |  | Blood |  | Hemoglobin A1c [Moles/mole] in Blood by IFCC protocol |
| 2376 | b-hba1c-p | % | % | 153 | 103 | 14% | name+unit+values | 3.27 | [6.4, 6.7, 7.1, 7.7, 7.9, 8.2, 8.6, 9, 9.9] | AF[4,6] AM[4,6] | A[62];H[68] |  | Blood | Upright (standing) | Hemoglobin A1c/Hemoglobin.total in Blood |
| 2377 | b-hba1c-p | mmol/mol | mmol/mol | 867 | 332 | 81% | name+unit+values | 0.35 | [44, 50, 54, 58, 62, 66, 70, 75, 84] | AF[20,40.35] AM[20,40.25] | N[8];A[640];H[156] |  | Blood | Upright (standing) | Hemoglobin A1c [Moles/mole] in Blood by IFCC protocol |
| 2378 | b-hba1c-p |  |  | 55 | 48 | 5% | name | 7.27 |  |  | A[25] |  | Blood | Upright (standing) | Hemoglobin A1c [Moles/mole] in Blood by IFCC protocol |
| 2379 | b-hba1c/p | mmol/mol | mmol/mol | 568 | 179 | 35% | name+unit+values | 0.18 | [38, 40, 42, 44, 46, 49, 51, 55, 61] | AF[20,42] AM[20,42] | H[373] |  | Blood |  | Hemoglobin A1c [Moles/mole] in Blood by IFCC protocol |
| 2380 | b-hba1c/p |  |  | 1078 | 392 | 65% | name | 99.07 |  | AM[20,42] | H[10] |  | Blood |  | Hemoglobin A1c [Moles/mole] in Blood by IFCC protocol |
| 2381 | b-hba1chy | mmol/mol | mmol/mol | 261 | 73 | 100% | name+unit+values | 0 | [41, 47, 51, 54, 57, 61, 65, 72, 82] |  |  |  | Blood |  | Hemoglobin A1c [Moles/mole] in Blood by IFCC protocol |
| 2382 | b-hba1cp | % | % | 1574 | 701 | 10% | name+unit+values | 0.19 | [5.8, 6, 6.2, 6.5, 6.7, 7, 7.3, 7.8, 8.4] | AM[4.07,6.16] | N[344];A[1223] |  | Blood |  | Hemoglobin A1c/Hemoglobin.total in Blood |
| 2383 | b-hba1cp | mmol/mol | mmol/mol | 13765 | 2170 | 89% | name+unit+values | 0.02 | [41, 44, 47, 50, 53, 56, 60, 64, 72] | AF[20,42] AM[20,42] | N[996];A[7413];H[27] |  | Blood |  | Hemoglobin A1c [Moles/mole] in Blood by IFCC protocol |
| 2384 | b-hba1cp |  |  | 60 | 54 | 0% | name | 65 |  | AF[18,37.5] AM[17.11,36] | N[17];A[12] |  | Blood |  | Hemoglobin A1c [Moles/mole] in Blood by IFCC protocol |
| 2385 | b-hba1cpi | mmol/mol | mmol/mol | 1300 | 307 | 100% | name+unit+values | 0 | [38, 41, 43, 45, 48, 51, 55, 61, 70] |  | H[6] |  | Blood |  | Hemoglobin A1c [Moles/mole] in Blood by IFCC protocol |
| 2386 | b-hba1cvt | % | % | 7633 | 1183 | 32% | name+unit+values | 0 | [5.8, 6.1, 6.4, 6.6, 6.9, 7.2, 7.6, 8, 8.7] | AF[4,6] AM[4,6] | N[930];A[5127] | B -Hemoglobiini-A1c, vieritutkimus | Blood |  | Hemoglobin A1c/Hemoglobin.total in Blood |
| 2387 | b-hba1cvt | mmol/mol | mmol/mol | 15288 | 3739 | 65% | name+unit+values | 0.01 | [42, 46, 49, 52, 56, 59, 63, 68, 77] | AF[20,41.85] AM[20,41.79] MF[20,42] MM[20,42] | N[1660];A[7039];H[1213] | B -Hemoglobiini-A1c, vieritutkimus | Blood |  | Hemoglobin A1c [Moles/mole] in Blood by IFCC protocol |
| 2388 | b-hba1cvt |  |  | 594 | 292 | 3% | name | 100 |  | AF[15.39,31.2] AM[16.57,33.73] | N[79];A[84] | B -Hemoglobiini-A1c, vieritutkimus | Blood |  | Hemoglobin A1c [Moles/mole] in Blood by IFCC protocol |
| 2389 | b-vthba1c | mmol/mol | mmol/mol | 1184 | 346 | 99% | name+unit+values | 0.08 | [46, 51, 54, 56, 58, 61, 64, 69, 77] | AM[20,42] | A[1107] |  | Blood |  | Hemoglobin A1c [Moles/mole] in Blood by IFCC protocol |
| 2390 | b-vthba1c |  |  | 8 | 8 | 1% | name | 100 |  |  |  |  | Blood |  | Hemoglobin A1c [Moles/mole] in Blood by IFCC protocol |
| 2391 | cb-ghb-a1c | % | % | 21 | 7 | 100% | name+unit | 0 |  |  |  |  | Capillary blood |  | Hemoglobin A1c/Hemoglobin.total in Capillary blood |
| 2392 | cb-hba1c | mmol/mol | mmol/mol | 29 | 8 | 100% | name+unit | 0 |  |  |  |  | Capillary blood |  | Hemoglobin A1c [Moles/mole] in Capillary blood by IFCC protocol |
| 2393 | cb-hba1chy | mmol/mol | mmol/mol | 51 | 35 | 100% | name+unit | 0 |  |  | A[40] |  | Capillary blood |  | Hemoglobin A1c [Moles/mole] in Capillary blood by IFCC protocol |
| 2394 | cb-hba1cnla | mmol/mol | mmol/mol | 212 | 51 | 68% | name+unit | 0 |  |  | A[153] |  | Capillary blood |  | Hemoglobin A1c [Moles/mole] in Capillary blood by IFCC protocol |
| 2395 | cb-hba1cnla |  |  | 102 | 26 | 32% | name | 100 |  |  | A[86] |  | Capillary blood |  | Hemoglobin A1c [Moles/mole] in Capillary blood by IFCC protocol |

