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
Here is group 126.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3022096 | Basophils/Leukocytes in Blood | LOINC | TRUE | % | 1.000 | 262,177,290 |
| 3013115 | Eosinophils [#/volume] in Blood | LOINC | TRUE | 10*9/L | 1.000 | 255,264,390 |
| 3006504 | Eosinophils/Leukocytes in Blood | LOINC | TRUE | % | 1.000 | 267,035,210 |
| 3015956 | Eosinophils/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 1.000 | 4,637,190 |
| 3001893 | Eosinophils/Leukocytes in Pleural fluid | LOINC | TRUE | % | 1.000 | 64,780 |
| 3019069 | Monocytes/Leukocytes in Blood | LOINC | TRUE | % | 1.000 | 276,690,310 |
| 3000285 | Sodium [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 1.000 | 15,852,820 |
| 3010457 | Eosinophils/Leukocytes in Blood by Automated count | LOINC | TRUE | % | 0.946 | 169,163,810 |
| 3022231 | Eosinophils/Leukocytes in Body fluid by Manual count | LOINC | TRUE | % | 0.930 | 80,500 |
| 43055367 | Eosinophils/Leukocytes [Pure number fraction] in Blood by Manual count | LOINC | TRUE |  | 0.925 | 2,520 |
| 46235784 | Sodium [Moles/volume] in Serum, Plasma or Blood | LOINC | TRUE | mmol/L | 0.920 | 35,200 |
| 3028615 | Eosinophils [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 0.917 | 153,493,630 |
| 3009932 | Eosinophils [#/volume] in Blood by Manual count | LOINC | TRUE | 10*9/L | 0.914 | 1,283,810 |
| 3043706 | Sodium [Moles/volume] in Arterial blood | LOINC | TRUE | mmol/L | 0.914 | 2,453,870 |
| 3041473 | Sodium [Moles/volume] in Venous blood | LOINC | TRUE | mmol/L | 0.911 | 118,510 |
| 3020688 | Eosinophils/Leukocytes in Sputum by Manual count | LOINC | TRUE | % | 0.911 | 2,130 |
| 3016970 | Eosinophils/Leukocytes in Urine by Manual count | LOINC | TRUE | % | 0.907 | 221,780 |
| 3039367 | Monocytes+Macrophages/Leukocytes in Blood | LOINC | TRUE | % | 0.904 | 0 |
| 3011136 | Eosinophils/Leukocytes in Bronchial specimen by Manual count | LOINC | TRUE | % | 0.900 | 7,070 |
| 3046337 | Immature eosinophils/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.897 | 0 |
| 3038702 | Sodium [Moles/volume] in Capillary blood | LOINC | TRUE | mmol/L | 0.895 | 544,340 |
| 3022810 | Sodium [Moles/volume] in Body fluid | LOINC | TRUE | mmol/L | 0.893 | 1,226,520 |
| 3032084 | Eosinophils [#/volume] in Body fluid | LOINC | TRUE | 10*9/L | 0.892 | 1,335,220 |
| 3021302 | Basophils/Leukocytes in Body fluid | LOINC | TRUE | % | 0.889 | 1,744,760 |
| 3038104 | Monocytes/Leukocytes in Body fluid | LOINC | TRUE | % | 0.888 | 2,797,130 |
| 3032917 | Immature eosinophils [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.887 | 0 |
| 3010034 | Eosinophils/Leukocytes in Pleural fluid by Manual count | LOINC | TRUE | % | 0.885 | 34,500 |
| 3021453 | Eosinophils/Leukocytes in Body fluid | LOINC | TRUE | % | 0.885 | 1,803,510 |
| 3013084 | Monocytes Abnormal/Leukocytes in Blood | LOINC | TRUE | % | 0.879 | 0 |
| 3019550 | Sodium [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.878 | 410,617,930 |
| 3004809 | Band form neutrophils/Leukocytes in Blood | LOINC | TRUE | % | 0.875 | 19,107,730 |
| 44787047 | Eosinophils [#/volume] in Cord blood | LOINC | TRUE | 10*9/L | 0.871 | 0 |
| 3002272 | Eosinophils/Leukocytes in Specimen | LOINC | TRUE | % | 0.870 | 1,650 |
| 3022055 | Basophils/Leukocytes in Specimen | LOINC | TRUE | % | 0.864 | 9,500 |
| 3021940 | Eosinophils/Leukocytes in Sputum | LOINC | TRUE | % | 0.861 | 36,630 |
| 3032072 | Eosinophils [#/volume] in Pleural fluid | LOINC | TRUE | 10*9/L | 0.855 | 1,110 |
| 3001838 | Sodium [Moles/volume] in Red Blood Cells | LOINC | TRUE | mmol/L | 0.853 | 32,160 |
| 3032929 | Immature eosinophils/Leukocytes in Blood | LOINC | TRUE | % | 0.853 | 0 |
| 3003181 | Sodium [Moles/volume] in Urine | LOINC | TRUE | mmol/L | 0.851 | 2,477,530 |
| 3035768 | Promonocytes/Leukocytes in Blood | LOINC | TRUE | % | 0.850 | 191,190 |
| 3035611 | Eosinophils/Leukocytes in Synovial fluid | LOINC | TRUE | % | 0.849 | 31,280 |
| 3019298 | Eosinophils/Leukocytes in Peritoneal fluid | LOINC | TRUE | % | 0.848 | 89,410 |
| 3038720 | Eosinophils [#/volume] in Body fluid by Manual count | LOINC | TRUE | 10*9/L | 0.847 | 25,700 |
| 3013869 | Basophils/Leukocytes in Blood by Automated count | LOINC | TRUE | % | 0.846 | 164,852,120 |
| 3006315 | Basophils [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.846 | 252,239,060 |
| 3018010 | Neutrophils/Leukocytes in Blood | LOINC | TRUE | % | 0.844 | 282,512,310 |
| 3026681 | Sodium [Moles/volume] in Specimen | LOINC | TRUE | mmol/L | 0.843 | 34,440 |
| 3021056 | Basophils/Leukocytes in Sputum | LOINC | TRUE | % | 0.842 | 0 |
| 3011948 | Monocytes/Leukocytes in Blood by Automated count | LOINC | TRUE | % | 0.839 | 162,710,420 |
| 3009797 | Basophils/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.838 | 16,728,500 |
| 3022407 | Monocytes/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.838 | 9,813,340 |
| 3031793 | Immature monocytes/Leukocytes in Blood | LOINC | TRUE | % | 0.838 | 0 |
| 3030571 | Basophils/Leukocytes in Pleural fluid | LOINC | TRUE | % | 0.837 | 57,750 |
| 3005377 | Eosinophils/Leukocytes in Stool | LOINC | TRUE | % | 0.836 | 0 |
| 3043107 | Immature eosinophils [#/volume] in Blood by Manual count | LOINC | TRUE | 10*9/L | 0.836 | 0 |
| 37392144 | Band neutrophil count | SNOMED | TRUE |  | 0.833 | 0 |
| 43055306 | Eosinophils/Leukocytes [Pure number fraction] in Pleural fluid by Manual count | LOINC | TRUE |  | 0.833 | 0 |
| 3027359 | Monocytes/Leukocytes in Urine | LOINC | TRUE | % | 0.831 | 0 |
| 3026051 | Granulocytes/Leukocytes in Pleural fluid | LOINC | TRUE | % | 0.830 | 48,290 |
| 3964927 | Monocytes/Leukocytes in Blood by Flow cytometry (FC) | LOINC | TRUE | % | 0.823 | 0 |
| 1091949 | Eosinophils/Leukocytes in Urine sediment | LOINC | TRUE | % | 0.823 | 0 |
| 3000121 | Eosinophils/Leukocytes in Bronchial specimen | LOINC | TRUE | % | 0.820 | 9,610 |
| 44787105 | Basophils/Leukocytes in Blood from Fetus | LOINC | TRUE | % | 0.815 | 0 |
| 3010557 | Basophils+Eosinophils+Monocytes/Leukocytes in Blood | LOINC | TRUE | % | 0.815 | 150,000 |
| 3035839 | Band form neutrophils/Leukocytes in Blood by Automated count | LOINC | TRUE | % | 0.813 | 325,230 |
| 3006867 | Basophils/Leukocytes in Nose | LOINC | TRUE | % | 0.811 | 5,310 |
| 3018199 | Band form neutrophils [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.810 | 5,898,250 |
| 3035933 | Granulocytes/Leukocytes in Blood | LOINC | TRUE | % | 0.810 | 1,185,480 |
| 3017161 | Band form neutrophils/Leukocytes in Body fluid | LOINC | TRUE | % | 0.810 | 614,200 |
| 1989444 | Band form neutrophils/Leukocytes [Pure number fraction] in Blood by Automated count | LOINC | TRUE |  | 0.803 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3552 | b-eosin | e9/l | e9/l | 33276 | 12749 | 100% | name+unit+values | 0 | [0.04, 0.08, 0.11, 0.14, 0.17, 0.21, 0.25, 0.32, 0.44] | AF[0.03,0.44] AM[0.03,0.44] MF[0.03,0.44] MM[0.03,0.44] | N[8];A[5579] |  | Blood |  | Eosinophils [#/volume] in Blood |
| 3553 | b-eosin |  |  | 72 | 57 | 0% | name | 100 |  | AF[0.03,0.44] |  |  | Blood |  | Eosinophils [#/volume] in Blood |
| 3554 | eosin | % | % | 18343 | 13259 | 97% | name+unit+values | 0 | [1, 1.5, 1.9, 2.3, 2.7, 3.2, 3.8, 4.5, 5.9] | AF[1,6] AM[1,6] MF[1,6] | L[1633];H[1698] |  |  |  | Eosinophils/Leukocytes in Blood |
| 3555 | eosin |  |  | 495 | 60 | 3% | name | 9.7 |  | AF[1,6] AM[1,6] | A[462];L[17] |  |  |  | Eosinophils/Leukocytes in Blood |
| 3556 | i-statna | mmol/l | mmol/l | 1409 | 667 | 100% | name+unit+values | 0 | [133, 135, 137, 138, 139, 140, 141, 142, 143] |  |  |  |  |  | Sodium [Moles/volume] in Blood |
| 3557 | l-baso(a) | % | % | 142479 | 38369 | 100% | name+unit+values | 0 | [0, 0, 0, 1, 1, 1, 1, 1, 1] | AF[0,1] AM[0,1] MF[0,1] MM[0,1] | N[8727];A[5710];H[4751] |  | Leukocyte |  | Basophils/Leukocytes in Blood |
| 3558 | l-baso(a) |  |  | 496 | 393 | 0% | name | 100 |  | AF[0,1] AM[0,1] |  |  | Leukocyte |  | Basophils/Leukocytes in Blood |
| 3559 | l-eos(a) | % | % | 142543 | 38375 | 100% | name+unit+values | 0 | [0, 1, 2, 2, 2, 3, 4, 4, 6] | AF[1,6] AM[1,6] MF[0.4,5.79] MM[0.25,5.75] | N[7867];A[14038];L[9616];H[6780] |  | Leukocyte |  | Eosinophils/Leukocytes in Blood |
| 3560 | l-eos(a) |  |  | 495 | 392 | 0% | name | 100 |  | AF[1,6] AM[1,6] |  |  | Leukocyte |  | Eosinophils/Leukocytes in Blood |
| 3561 | l-eos-hy | % | % | 144 | 121 | 96% | name+unit+values | 1.39 | [0, 0, 1, 1, 1, 2, 2, 3, 3] |  | A[39] |  | Leukocyte |  | Eosinophils/Leukocytes in Blood by Manual count |
| 3562 | l-eos-hy |  |  | 6 | 6 | 4% | name | 100 |  |  |  |  | Leukocyte |  | Eosinophils/Leukocytes in Blood by Manual count |
| 3563 | l-eos-kd | % | % | 111 | 56 | 100% | name+unit | 0 |  | AM[1,6] | N[63];L[35];H[13] |  | Leukocyte |  | Eosinophils/Leukocytes in Blood by Manual count |
| 3564 | l-eos-m | % | % | 7452 | 2232 | 91% | name+unit+values | 0.01 | [0, 0, 1, 1, 1, 2, 3, 3.5, 5] | AF[1,6] AM[1,6] | N[17];A[2746] |  | Leukocyte | Supine (lying down) | Eosinophils/Leukocytes in Blood |
| 3565 | l-eos-m |  |  | 775 | 356 | 9% | name+values | 47.23 | [0, 0, 1, 1, 1, 2, 3, 3, 5] | AF[1,6] AM[1,6] | N[38];A[286] |  | Leukocyte | Supine (lying down) | Eosinophils/Leukocytes in Blood |
| 3566 | l-eosin | % | % | 103921 | 22348 | 100% | name+unit+values | 0 | [1, 1, 2, 2, 3, 3, 4, 5, 6] | AF[1,5.01] AM[1,5.01] MF[0.94,4.9] MM[0.95,5.14] | A[24712] |  | Leukocyte |  | Eosinophils/Leukocytes in Blood |
| 3567 | l-eosin |  |  | 303 | 216 | 0% | name | 100 |  | AF[1,5.04] AM[1,5.05] | A[9] |  | Leukocyte |  | Eosinophils/Leukocytes in Blood |
| 3568 | l-mono(a) | % | % | 680666 | 85641 | 99% | name+unit+values | 0 | [6, 7, 8, 8, 9, 10, 11, 12, 13] | AF[1,11] AM[1,11] MF[3.79,9.23] MM[3.82,9.17] | N[243017];A[68175];L[1401];H[94283] |  | Leukocyte |  | Monocytes/Leukocytes in Blood |
| 3569 | l-mono(a) |  |  | 3490 | 1314 | 1% | name | 100 |  | AF[1,11] AM[1,11] MM[4,9] | N[1062];A[19];H[11] |  | Leukocyte |  | Monocytes/Leukocytes in Blood |
| 3570 | l-sauv | % | % | 4062 | 1063 | 99% | name+unit+values | 0 | [0, 0, 0, 0, 1, 1, 2, 3, 6] | AF[0,5] AM[0,5] | A[464] |  | Leukocyte |  | Band neutrophils/Leukocytes in Blood |
| 3571 | l-sauva | % | % | 4828 | 1346 | 95% | name+unit+values | 0 | [0, 0, 0, 0, 1, 1, 2, 3.5, 6] | AF[0.58,5.69] AM[0.53,5.79] MM[0.71,5.29] | N[63];A[1648] |  | Leukocyte |  | Band neutrophils/Leukocytes in Blood |
| 3572 | l-sauva |  |  | 244 | 141 | 5% | name+values | 43.03 | [0, 0, 0, 0, 1, 1, 2, 2.5, 4] | AF[0.98,6] AM[0.96,5.89] | N[136];A[62] |  | Leukocyte |  | Band neutrophils/Leukocytes in Blood |
| 3573 | l-sauvat | % | % | 3143 | 1179 | 93% | name+unit+values | 0.03 | [0, 0, 0, 0, 1, 1, 2, 3, 4] | AF[1,6] AM[1,6] | A[1334] |  | Leukocyte |  | Band neutrophils/Leukocytes in Blood |
| 3574 | l-sauvat |  |  | 224 | 180 | 7% | name | 100 |  | AF[1,6] AM[1,6] |  |  | Leukocyte |  | Band neutrophils/Leukocytes in Blood |
| 3575 | pf-eosinof | % | % | 10 | 9 | 100% | name+unit | 0 |  |  |  |  | Pleural fluid |  | Eosinophils/Leukocytes in Pleural fluid |

