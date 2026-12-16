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
Here is group 88.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 40761511 | CBC panel - Blood by Automated count | LOINC | TRUE |  | 1.000 | 5,911,060 |
| 3013115 | Eosinophils [#/volume] in Blood | LOINC | TRUE | 10*9/L | 1.000 | 255,264,390 |
| 3030703 | Everolimus [Mass/volume] in Blood | LOINC | TRUE | ug/L | 1.000 | 30,850 |
| 3021374 | Sirolimus [Mass/volume] in Blood | LOINC | TRUE | ug/L | 1.000 | 80,270 |
| 3023230 | Hematocrit [Volume Fraction] of Arterial blood by calculation | LOINC | TRUE | % | 1.000 | 3,170,000 |
| 3009542 | Hematocrit [Volume Fraction] of Blood by calculation | LOINC | TRUE | % | 1.000 | 394,980,000 |
| 3034976 | Hematocrit [Volume Fraction] of Venous blood by calculation | LOINC | TRUE | % | 1.000 | 232,970 |
| 3012892 | Hematocrit [Volume Fraction] of Cord blood by calculation | LOINC | TRUE | % | 1.000 | 15,220 |
| 3000963 | Hemoglobin [Mass/volume] in Blood | LOINC | TRUE | g/L | 1.000 | 404,041,080 |
| 3032080 | INR in Blood by Coagulation assay | LOINC | TRUE | 1 | 1.000 | 116,475,150 |
| 3017732 | Neutrophils [#/volume] in Blood | LOINC | TRUE | 10*9/L | 1.000 | 278,180,760 |
| 3019050 | Tissue transglutaminase IgA Ab [Units/volume] in Serum | LOINC | TRUE | [arb'U]/L | 1.000 | 942,420 |
| 3046870 | Tissue transglutaminase IgG Ab [Units/volume] in Serum | LOINC | TRUE | [arb'U] | 0.976 | 388,190 |
| 3046538 | Tissue transglutaminase IgA Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | [arb'U]/L | 0.963 | 125,340 |
| 42869584 | Hematocrit [Pure volume fraction] of Venous blood by calculation | LOINC | TRUE |  | 0.948 | 5,970 |
| 40759657 | Tissue transglutaminase IgG Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | [arb'U] | 0.947 | 31,580 |
| 42869587 | Hematocrit [Pure volume fraction] of Arterial blood by calculation | LOINC | TRUE |  | 0.945 | 0 |
| 3036688 | Tissue transglutaminase IgM Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.945 | 20,170 |
| 647325 | Tissue transglutaminase IgG Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.931 | 0 |
| 3028615 | Eosinophils [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 0.917 | 153,493,630 |
| 3008108 | Hematocrit [Volume Fraction] of Body fluid by calculation | LOINC | TRUE | % | 0.915 | 9,094,230 |
| 3009932 | Eosinophils [#/volume] in Blood by Manual count | LOINC | TRUE | 10*9/L | 0.914 | 1,283,810 |
| 46236054 | Everolimus [Mass/volume] in Blood by LC/MS/MS --trough | LOINC | TRUE | ug/L | 0.906 | 1,750 |
| 3013650 | Neutrophils [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 0.906 | 143,776,910 |
| 647093 | Tissue transglutaminase IgA Ab [Measurement] in Serum | LOINC | FALSE |  | 0.904 | 0 |
| 43055505 | Everolimus [Mass/volume] in Plasma --trough | LOINC | TRUE | ug/L | 0.901 | 0 |
| 43055510 | Sirolimus [Mass/volume] in Plasma --trough | LOINC | TRUE | mg/L | 0.899 | 0 |
| 3032084 | Eosinophils [#/volume] in Body fluid | LOINC | TRUE | 10*9/L | 0.892 | 1,335,220 |
| 3034037 | Hematocrit [Volume Fraction] of Mixed venous blood by calculation | LOINC | TRUE | % | 0.891 | 2,510 |
| 3043688 | Hemoglobin [Mass/volume] in Body fluid | LOINC | TRUE | g/L | 0.888 | 10,571,510 |
| 3032917 | Immature eosinophils [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.887 | 0 |
| 3027484 | Hemoglobin [Mass/volume] in Blood by calculation | LOINC | TRUE | g/L | 0.887 | 8,657,930 |
| 3017501 | Neutrophils [#/volume] in Blood by Manual count | LOINC | TRUE | 10*9/L | 0.886 | 3,885,950 |
| 3021904 | Hematocrit [Volume Fraction] of Cord blood by Automated count | LOINC | TRUE | % | 0.885 | 1,970 |
| 3015586 | Segmented neutrophils [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.884 | 18,074,310 |
| 646194 | Tissue transglutaminase IgG Ab [Measurement] in Serum | LOINC | FALSE |  | 0.882 | 0 |
| 3002173 | Hemoglobin [Mass/volume] in Arterial blood | LOINC | TRUE | g/L | 0.880 | 10,283,980 |
| 3046321 | Neutrophils [#/volume] in Body fluid | LOINC | TRUE | 10*9/L | 0.878 | 1,329,480 |
| 37208678 | Sirolimus mass concentration in whole blood | SNOMED | TRUE |  | 0.878 | 0 |
| 37172731 | Everolimus mass concentration in whole blood | SNOMED | TRUE |  | 0.877 | 0 |
| 40760140 | CBC W Auto Differential panel - Blood | LOINC | TRUE |  | 0.877 | 613,875,770 |
| 3035715 | Granulocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.876 | 2,932,900 |
| 3028813 | Hematocrit [Volume Fraction] of Capillary blood by calculation | LOINC | TRUE | % | 0.872 | 544,310 |
| 1988081 | Hematocrit [Pure volume fraction] of Cord blood by Automated count | LOINC | TRUE | % | 0.872 | 0 |
| 44787047 | Eosinophils [#/volume] in Cord blood | LOINC | TRUE | 10*9/L | 0.871 | 0 |
| 3030905 | Polymorphonuclear cells [#/volume] in Blood | LOINC | FALSE |  | 0.871 | 474,580 |
| 40763527 | Lymphocytes.vacuolated [Presence] in Blood by Light microscopy | LOINC | TRUE |  | 0.870 | 0 |
| 3019909 | Hematocrit [Volume Fraction] of Blood by Centrifugation | LOINC | TRUE | % | 0.867 | 64,470 |
| 3037820 | Gliadin IgA Ab [Units/volume] in Serum | LOINC | TRUE | [arb'U]/L | 0.867 | 78,960 |
| 37209030 | Haematocrit volume fraction of blood | SNOMED | TRUE |  | 0.867 | 0 |
| 3033171 | Tissue transglutaminase IgA Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.866 | 51,640 |
| 42869583 | Hematocrit [Pure volume fraction] of Body fluid by calculation | LOINC | TRUE |  | 0.864 | 0 |
| 3050746 | Hematocrit [Volume Fraction] of Blood by Estimated | LOINC | TRUE | % | 0.862 | 487,640 |
| 40758903 | Hemoglobin [Mass/volume] in Blood by Oximetry | LOINC | TRUE | g/L | 0.861 | 18,540 |
| 3010813 | Leukocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.861 | 375,926,800 |
| 3015183 | Erythrocyte sedimentation rate [Velocity] in Red Blood Cells | LOINC | TRUE | mm/h | 0.860 | 20,843,310 |
| 42869585 | Hematocrit [Pure volume fraction] of Mixed venous blood by calculation | LOINC | TRUE |  | 0.860 | 0 |
| 3022493 | Free Hemoglobin [Mass/volume] in Plasma | LOINC | TRUE | mg/L | 0.859 | 126,150 |
| 3006184 | Hemoglobin [Mass/volume] in Capillary blood | LOINC | TRUE | g/L | 0.858 | 545,330 |
| 3038248 | Deoxyhemoglobin [Mass/volume] in Blood | LOINC | TRUE | g/L | 0.858 | 100,680 |
| 3005176 | Neutrophils [#/volume] in Urine | LOINC | TRUE | 10*6/L | 0.857 | 0 |
| 21493227 | Everolimus [Mass/volume] in DBS | LOINC | TRUE | ug/L | 0.853 | 0 |
| 3051593 | INR in Capillary blood by Coagulation assay | LOINC | TRUE |  | 0.853 | 220,360 |
| 36032083 | Sirolimus [Moles/volume] in Blood by Immunoassay | LOINC | TRUE | nmol/L | 0.853 | 0 |
| 21493246 | Sirolimus [Mass/volume] in DBS | LOINC | TRUE | ug/L | 0.853 | 0 |
| 3004119 | Hemoglobin [Mass/volume] in Venous blood | LOINC | TRUE | g/L | 0.852 | 622,250 |
| 3018199 | Band form neutrophils [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.848 | 5,898,250 |
| 3038720 | Eosinophils [#/volume] in Body fluid by Manual count | LOINC | TRUE | 10*9/L | 0.847 | 25,700 |
| 3006315 | Basophils [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.846 | 252,239,060 |
| 40762351 | Hemoglobin [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.846 | 4,612,970 |
| 3032072 | Eosinophils [#/volume] in Pleural fluid | LOINC | TRUE | 10*9/L | 0.836 | 1,110 |
| 3043107 | Immature eosinophils [#/volume] in Blood by Manual count | LOINC | TRUE | 10*9/L | 0.836 | 0 |
| 3044640 | Blood type and Crossmatch panel - Blood | LOINC | TRUE |  | 0.834 | 318,400 |
| 3026250 | Tacrolimus [Mass/volume] in Blood | LOINC | TRUE | ug/L | 0.834 | 1,049,950 |
| 1091596 | Variant lymphocytes [Presence] in Blood | LOINC | TRUE |  | 0.831 | 0 |
| 3031312 | Sirolimus [Mass] of Dose | LOINC | TRUE | mg | 0.830 | 0 |
| 3050583 | Platelets panel - Blood by Automated count | LOINC | TRUE |  | 0.816 | 0 |
| 3041041 | Hemoglobin [Mass/volume] in Cord blood | LOINC | TRUE | g/L | 0.816 | 2,080 |
| 1001620 | Villous lymphocytes [Presence] in Blood by Light microscopy | LOINC | TRUE |  | 0.816 | 0 |
| 46235383 | Immature lymphocytes [Presence] in Blood | LOINC | TRUE |  | 0.811 | 0 |
| 3002113 | Variant lymphocytes [Presence] in Blood by Light microscopy | LOINC | TRUE |  | 0.809 | 224,070 |
| 3042605 | INR in Platelet poor plasma or blood by Coagulation assay | LOINC | TRUE | 1 | 0.808 | 1,518,890 |
| 3026820 | Hemoglobin [Mass/volume] in Venous cord blood | LOINC | TRUE | g/L | 0.801 | 0 |
| 3013707 | Erythrocyte sedimentation rate [Velocity] in Red Blood Cells by Westergren method | LOINC | TRUE | mm/h | 0.799 | 9,827,300 |
| 40760892 | CBC W Ordered Manual Differential panel - Blood | LOINC | TRUE |  | 0.796 | 237,200 |
| 3031010 | Leukocyte toxic vacuoles [Presence] in Blood by Light microscopy | LOINC | TRUE |  | 0.792 | 212,480 |
| 40762869 | Large granular lymphocytes [Presence] in Blood | LOINC | TRUE |  | 0.791 | 0 |
| 40758902 | Hematocrit [Volume Fraction] of Bone marrow by calculation | LOINC | TRUE | % | 0.790 | 0 |
| 44786840 | Lymphocytes clefted [Presence] in Blood | LOINC | TRUE |  | 0.789 | 0 |
| 3033907 | Neutrophils.vacuolated [Presence] in Blood by Light microscopy | LOINC | TRUE |  | 0.789 | 1,183,730 |
| 4035541 | Blood cell count, automated | SNOMED | TRUE |  | 0.788 | 79,057,890 |
| 40760141 | CBC W Reflex Manual Differential panel - Blood | LOINC | TRUE |  | 0.785 | 0 |
| 40762870 | Lymphoma cells [Presence] in Blood | LOINC | TRUE |  | 0.785 | 0 |
| 42870592 | CBC W Differential panel, method unspecified - Blood | LOINC | TRUE |  | 0.784 | 15,180,960 |
| 3044649 | Blood type and Indirect antibody screen panel - Blood | LOINC | TRUE |  | 0.781 | 591,100 |
| 4319466 | Complete blood count with white cell differential, automated | SNOMED | TRUE |  | 0.781 | 241,509,740 |
| 40765002 | Hematocrit [Volume Fraction] of Blood from Fetus by Automated count | LOINC | TRUE | 1 | 0.781 | 5,240 |
| 3002371 | HLA-DQ2 [Presence] | LOINC | TRUE |  | 0.776 | 27,220 |
| 4098070 | Blood group antibody screening | SNOMED | TRUE |  | 0.775 | 0 |
| 37393419 | Blood group antibody screening test | SNOMED | TRUE |  | 0.775 | 0 |
| 3013688 | Erythrocyte sedimentation rate [Velocity] in Red Blood Cells by 2H Westergren method | LOINC | TRUE |  | 0.775 | 21,710 |
| 3022217 | INR in Platelet poor plasma by Coagulation assay | LOINC | TRUE | 1 | 0.771 | 72,776,170 |
| 3013466 | aPTT in Blood by Coagulation assay | LOINC | TRUE | s | 0.768 | 41,598,930 |
| 3044630 | ABO and Rh group panel - Blood | LOINC | TRUE |  | 0.767 | 519,720 |
| 3039510 | HLA-DQ8 [Presence] | LOINC | TRUE |  | 0.767 | 27,590 |
| 3046992 | HLA-DQ2 and HLA-DQ8 [Interpretation] | LOINC | TRUE |  | 0.764 | 1,750 |
| 42528622 | Erythrocyte sedimentation rate [Velocity] in Red Blood Cells by Photometric method | LOINC | TRUE | mm/h | 0.764 | 74,820 |
| 3045567 | Erythrocyte sedimentation rate [Velocity] in Red Blood Cells by 15 minute reading | LOINC | TRUE |  | 0.763 | 47,550 |
| 3022521 | Erythrocyte sedimentation rate [Velocity] in Red Blood Cells by Wintrobe method | LOINC | TRUE | mm/h | 0.761 | 131,710 |
| 3019251 | Erythrocyte sedimentation rate [Relative Velocity] in Red Blood Cells by Zetafuge | LOINC | TRUE |  | 0.761 | 1,150 |
| 44787055 | CBC W Differential panel - Cord blood | LOINC | TRUE |  | 0.758 | 1,890 |
| 37174416 | Differential count of white blood cells by automated method | SNOMED | TRUE |  | 0.758 | 0 |
| 4015170 | Platelet count, blood, automated | SNOMED | TRUE |  | 0.756 | 7,585,890 |
| 3002417 | Prothrombin time (PT) in Blood by Coagulation assay | LOINC | TRUE | s | 0.754 | 7,019,740 |
| 3016351 | Blood group antibody screen [Presence] in Serum or Plasma from Blood product unit | LOINC | TRUE |  | 0.752 | 1,444,220 |
| 36660223 | HLA-DQA1 and HLA-DQB1 typing panel - Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.751 | 0 |
| 1001526 | Blood group antigens panel - Red Blood Cells | LOINC | TRUE |  | 0.751 | 0 |
| 1259758 | HLA-B gene.g.31431780T>G [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.747 | 0 |
| 3050687 | CBC WO Differential panel - Cord blood | LOINC | TRUE |  | 0.747 | 2,670 |
| 3023062 | HLA-DQ8(3) [Presence] | LOINC | TRUE |  | 0.747 | 0 |
| 2212652 | Blood count; red blood cell (RBC), automated | CPT4 | TRUE |  | 0.745 | 3,202,710 |
| 4212065 | Erythrocyte sedimentation rate measurement | SNOMED | TRUE |  | 0.741 | 9,435,020 |
| 40771890 | Blood group antibody screen [Presence] in Cord blood | LOINC | TRUE |  | 0.738 | 1,410 |
| 3964735 | Blood group antibody screen [Presence] in Blood from Newborn | LOINC | TRUE |  | 0.736 | 0 |
| 44806757 | Blood grouping and crossmatch | SNOMED | TRUE |  | 0.736 | 0 |
| 3035338 | HLA-DQ4 [Presence] | LOINC | TRUE |  | 0.735 | 0 |
| 434481 | Erythrocyte sedimentation rate - finding | SNOMED | TRUE |  | 0.735 | 0 |
| 3042240 | HLA-DQB1*2 [Presence] | LOINC | TRUE |  | 0.730 | 33,160 |
| 40767130 | KIR gene allele 2DL5 [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.728 | 0 |
| 40767131 | KIR gene allele 2DS1 [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.727 | 0 |
| 4261983 | Complete blood count with white cell differential, manual | SNOMED | TRUE |  | 0.722 | 42,801,540 |
| 3031259 | GALT gene allele 1 [Presence] in Blood by Molecular genetics method | LOINC | TRUE |  | 0.721 | 0 |
| 3016290 | aPTT in Control Blood by Coagulation assay | LOINC | TRUE | s | 0.720 | 48,490 |
| 35956728 | ZNF99 (zinc finger protein 99) gene variant measurement | OMOP Genomic | FALSE |  | 0.714 | 0 |
| 40758476 | Ecarin clotting time (ECT) in Blood by Coagulation assay | LOINC | TRUE | s | 0.712 | 0 |
| 3031118 | GALT gene allele 2 [Presence] in Blood by Molecular genetics method | LOINC | TRUE |  | 0.711 | 0 |
| 42869450 | Platelets reticulated/Platelets in Blood by Automated count | LOINC | TRUE | % | 0.707 | 2,535,160 |
| 35964310 | ZNF799 (zinc finger protein 799) gene variant measurement | OMOP Genomic | FALSE |  | 0.704 | 0 |
| 40758365 | HBA2 gene alpha 4.2kb deletion [Presence] in Blood by Molecular genetics method | LOINC | TRUE |  | 0.702 | 0 |
| 3028818 | CFTR gene allele 1 [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.701 | 3,760 |
| 40758380 | HBA2 gene alpha 3.7kb deletion [Presence] in Blood by Molecular genetics method | LOINC | TRUE |  | 0.701 | 0 |
| 35945610 | ZNF79 (zinc finger protein 79) gene variant measurement | OMOP Genomic | FALSE |  | 0.701 | 0 |
| 35948469 | ZNF92 (zinc finger protein 92) gene variant measurement | OMOP Genomic | FALSE |  | 0.701 | 0 |
| 35955008 | ZNF19 (zinc finger protein 19) gene variant measurement | OMOP Genomic | FALSE |  | 0.699 | 0 |
| 40763950 | INR in Platelet poor plasma from Fetus by Coagulation assay | LOINC | TRUE | 1 | 0.697 | 0 |
| 3053181 | Prothrombin time (PT) in Capillary blood by Coagulation assay | LOINC | TRUE | s | 0.695 | 192,170 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2442 | ab-hkr |  |  | 263 | 179 | 23% | name+values | 13.31 | [0.31, 0.34, 0.36, 0.38, 0.4, 0.41, 0.42, 0.45, 0.47] |  | A[70] |  | Arterial blood |  | Hematocrit [Volume Fraction] of Arterial blood |
| 2443 | b-aivoinr | inr | inr | 203 | 188 | 100% | name+unit+values | 0 | [0.9, 1, 1, 1, 1, 1, 1.1, 1.1, 1.6] |  |  |  | Blood |  | INR in Blood by Coagulation assay |
| 2444 | b-dm2alld |  |  | 158 | 157 | 89% | name | 100 |  |  | A[13] | B -Dystrofia myotonica tyyppi 2 (DM2), ZNF9-geenin toistojakson alleelikokojen DNA-tutkimus | Blood |  | ZNF9 gene allele size [Presence] in Blood by Molecular genetics method |
| 2445 | b-everoli | ug/l | ug/l | 275 | 18 | 92% | name+unit | 0 |  |  | A[65] | B -Everolimuusi | Blood |  | Everolimus [Mass/volume] in Blood |
| 2446 | b-everoli |  |  | 23 | 12 | 8% | name | 47.83 |  |  |  | B -Everolimuusi | Blood |  | Everolimus [Mass/volume] in Blood |
| 2447 | b-hbhoi | g/l | g/l | 496 | 377 | 88% | name+unit+values | 0 | [98, 111, 120, 125, 130, 136, 144, 151, 159] |  | A[205] |  | Blood |  | Hemoglobin [Mass/volume] in Blood |
| 2448 | b-hbhoi |  |  | 66 | 33 | 12% | name | 1.52 |  |  |  |  | Blood |  | Hemoglobin [Mass/volume] in Blood |
| 2449 | b-hkr | % | % | 5489471 | 332953 | 47% | name+unit+values | 0 | [30, 33, 36, 38, 39, 41, 42, 43, 45] | AF[34.51,45.42] AM[38.42,49.3] MF[34.83,43.85] MM[35.36,44.77] | N[1713334];A[728265];L[904553];H[94863] | B -Erytrosyytit, tilavuusosuus | Blood |  | Hematocrit [Volume Fraction] of Blood |
| 2450 | b-hkr | osuus | ratio | 6118946 | 299418 | 52% | name+unit+values | 0.04 | [0.31, 0.34, 0.36, 0.38, 0.4, 0.41, 0.42, 0.44, 0.46] | AF[0.35,0.46] AM[0.39,0.5] MF[0.34,0.45] MM[0.35,0.47] | N[640197];A[1695813];AA[165];L[277718];H[31449] | B -Erytrosyytit, tilavuusosuus | Blood |  | Hematocrit [Volume Fraction] of Blood |
| 2451 | b-hkr |  |  | 125713 | 49779 | 1% | name | 100 |  | AF[2.36,3.1] AM[2.18,2.8] MF[5.53,7.25] MM[10.32,13.47] | N[2758];A[35142];AA[8];L[298];H[25] | B -Erytrosyytit, tilavuusosuus | Blood |  | Hematocrit [Volume Fraction] of Blood |
| 2452 | b-hkr.fol | % | % | 28 | 24 | 15% | name+unit | 0 |  |  | A[9] |  | Blood |  | Hematocrit [Volume Fraction] of Blood |
| 2453 | b-hkr.fol |  |  | 153 | 116 | 85% | name+values | 0 | [0.36, 0.37, 0.38, 0.4, 0.41, 0.42, 0.43, 0.45, 0.46] |  | A[32] |  | Blood |  | Hematocrit [Volume Fraction] of Blood |
| 2454 | b-hkrhoi |  |  | 155 | 130 | 90% | name+values | 0 | [0.3, 0.32, 0.36, 0.38, 0.4, 0.42, 0.44, 0.46, 0.49] |  | A[65] |  | Blood |  | Hematocrit [Volume Fraction] of Blood |
| 2455 | b-hkrp | % | % | 1281 | 200 | 99% | name+unit+values | 0 | [35.4, 37.8, 39.4, 40.5, 41.5, 42.6, 43.7, 45, 46.8] | AF[35,46] AM[39,50] | N[1004];L[206] |  | Blood |  | Hematocrit [Volume Fraction] of Blood |
| 2456 | b-hkrp |  |  | 7 | 6 | 1% | name | 100 |  |  |  |  | Blood |  | Hematocrit [Volume Fraction] of Blood |
| 2457 | b-hlakeli |  |  | 3115 | 3043 | 100% | name | 100 |  |  | N[119];A[316] | B -Keliakia, HLA-tautiassosiaatio, DNA-tutkimus | Blood |  | HLA-DQ2 and HLA-DQ8 [Presence] in Blood by Molecular genetics method |
| 2458 | b-pvk |  |  | 1119310 | 97290 | 100% | name | 100 |  |  | N[27831];A[22] | B -Perusverenkuva | Blood |  | CBC panel - Blood by Automated count |
| 2459 | b-pvk+eo |  |  | 1366 | 987 | 100% | name | 100 |  |  |  |  | Blood |  | Eosinophils [#/volume] in Blood |
| 2460 | b-pvk+ne |  |  | 301722 | 44680 | 100% | name | 100 |  |  |  |  | Blood |  | Neutrophils [#/volume] in Blood |
| 2461 | b-pvk+t |  |  | 4812991 | 418254 | 99% | name | 100 |  | AF[55.42,79.15] AM[15.8,34.4] | N[264703];A[51574];L[16] | B -Perusverenkuva ja trombosyytit | Blood |  | CBC panel with platelets - Blood by Automated count |
| 2462 | b-pvk+tkd |  |  | 348491 | 62318 | 100% | name+values | 99.78 | [1, 1, 1, 1, 1, 1, 1, 1, 1] |  | N[4953];A[14] | B -Perusverenkuva, leukosyyttien erittelylaskenta koneella, solujakauma, trombosyytit | Blood |  | CBC panel with Auto differential - Blood by Automated count |
| 2463 | b-pvk+tmd |  |  | 32630 | 14922 | 100% | name | 100 |  |  | N[5011] | B -Perusverenkuva, minidiffi, trombosyytit (erytrosyytit, Hb, leukosyytit, 2-3 leukosyyttiryhmää) | Blood |  | CBC panel with Auto differential - Blood by Automated count |
| 2464 | b-pvkt |  |  | 543141 | 99400 | 100% | name | 100 |  |  | A[46] |  | Blood |  | CBC panel with platelets - Blood by Automated count |
| 2465 | b-pvktkdr |  |  | 6464 | 1616 | 100% | name | 100 |  |  |  |  | Blood |  | CBC panel with Auto differential - Blood by Automated count |
| 2466 | b-pvktnee |  |  | 9809 | 610 | 100% | name | 100 |  |  |  |  | Blood |  | CBC panel with platelets - Blood by Automated count |
| 2467 | b-sikiörh |  |  | 6215 | 4009 | 100% | name | 100 |  |  | N[685];A[717] |  | Blood |  | Erythrocyte sedimentation rate [Length/time] in Blood |
| 2468 | b-sirolim | ug/l | ug/l | 463 | 48 | 90% | name+unit | 0.86 |  |  |  | B -Sirolimuusi | Blood |  | Sirolimus [Mass/volume] in Blood |
| 2469 | b-sirolim |  |  | 52 | 28 | 10% | name | 26.92 |  |  |  | B -Sirolimuusi | Blood |  | Sirolimus [Mass/volume] in Blood |
| 2470 | b-sop.koe |  |  | 174 | 148 | 100% | name | 100 |  |  |  |  | Blood |  | Erythrocyte sedimentation rate [Length/time] in Blood |
| 2471 | b-vakuly | estimate | estimate | 12 | 12 | 30% | name+unit | 0 |  |  |  | B -Lymfosyytit, vakuolisoituneet | Blood |  | Vacuolated lymphocytes [Presence] in Blood |
| 2472 | b-vakuly |  |  | 14 | 12 | 35% | name | 100 |  |  | N[6] | B -Lymfosyytit, vakuolisoituneet | Blood |  | Vacuolated lymphocytes [Presence] in Blood |
| 2473 | b-xkoe | form | form | 2985 | 2561 | 1% | name+unit | 100 |  |  |  | B -Veren sopivuuskoe | Blood |  | Blood group antibody screen and crossmatch panel - Blood |
| 2474 | b-xkoe |  |  | 379116 | 150588 | 99% | name | 100 |  |  | N[81898] | B -Veren sopivuuskoe | Blood |  | Blood group antibody screen and crossmatch panel - Blood |
| 2475 | s-igakeli |  |  | 45286 | 37030 | 100% | name | 100 |  | AF[0.32,] AM[0.07,] MF[0.07,] MM[0.07,] | N[11440];A[49] |  | Serum |  | Tissue transglutaminase IgA Ab [Units/volume] in Serum |
| 2476 | ub-hkr-pu | % | % | 24 | 6 | 100% | name+unit | 0 |  |  |  |  | Umbilical blood |  | Hematocrit [Volume Fraction] of Cord blood |
| 2477 | vb-hkr |  |  | 6 | 6 | 32% | name | 100 |  |  |  |  | Venous blood |  | Hematocrit [Volume Fraction] of Venous blood |

