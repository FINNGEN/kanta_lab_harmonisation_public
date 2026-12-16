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
Here is group 132.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 1092217 | Leukocytes [#/area] in Urine sediment | LOINC | TRUE | /[HPF] | 1.000 | 0 |
| 3018095 | Leukocytes [#/volume] in Urine | LOINC | TRUE | 10*6/L | 1.000 | 1,687,850 |
| 3010813 | Leukocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 1.000 | 375,926,800 |
| 3022174 | Leukocytes [#/volume] in Body fluid | LOINC | TRUE | 10*9/L | 1.000 | 11,507,800 |
| 3023199 | Leukocytes [#/volume] in Pleural fluid | LOINC | TRUE | 10*9/L | 1.000 | 73,380 |
| 3000475 | Leukocytes [#/volume] in Synovial fluid | LOINC | TRUE | 10*6/L | 1.000 | 33,280 |
| 3016543 | Leukocytes [#/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*6/L | 1.000 | 149,180 |
| 3029856 | Leukocytes [#/volume] in Peritoneal dialysis fluid | LOINC | TRUE | 10*9/L | 1.000 | 6,270 |
| 3023487 | Leukocytes [#/volume] in Peritoneal fluid | LOINC | TRUE | 10*9/L | 1.000 | 32,990 |
| 1988100 | Leukocytes [#/volume] in Peritoneal dialysis fluid by Automated count | LOINC | TRUE | 10*9/L | 0.946 | 0 |
| 3033206 | Leukocytes other [#/volume] in Peritoneal fluid | LOINC | TRUE | 10*9/L | 0.941 | 0 |
| 3040562 | Leukocytes [#/volume] in Peritoneal dialysis fluid by Manual count | LOINC | TRUE | 10*9/L | 0.940 | 0 |
| 3033183 | Leukocytes other [#/volume] in Pleural fluid | LOINC | TRUE | 10*9/L | 0.936 | 0 |
| 3011710 | Leukocytes other [#/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*9/L | 0.935 | 0 |
| 3002125 | Leukocytes [#/volume] in Cerebral spinal fluid by Automated count | LOINC | TRUE | 10*6/L | 0.934 | 17,720 |
| 3002858 | Leukocytes [#/volume] in Peritoneal fluid by Manual count | LOINC | TRUE | 10*9/L | 0.934 | 157,370 |
| 3033822 | Leukocytes [#/volume] in Peritoneal fluid by Automated count | LOINC | TRUE | 10*9/L | 0.933 | 19,060 |
| 3033195 | Leukocytes other [#/volume] in Synovial fluid | LOINC | TRUE | 10*9/L | 0.931 | 0 |
| 3023694 | Leukocytes [#/volume] in Cerebral spinal fluid by Manual count | LOINC | TRUE | 10*6/L | 0.928 | 132,110 |
| 3051014 | Leukocytes [#/area] in Urine sediment by Automated count | LOINC | TRUE | /[HPF] | 0.924 | 1,429,420 |
| 3033878 | Leukocytes [#/volume] in Synovial fluid by Manual count | LOINC | TRUE | 10*6/L | 0.924 | 137,020 |
| 3037822 | Leukocytes [#/volume] in Pleural fluid by Manual count | LOINC | TRUE | 10*9/L | 0.924 | 106,750 |
| 3038189 | Leukocytes [#/volume] in Synovial fluid by Automated count | LOINC | TRUE | 10*6/L | 0.923 | 13,300 |
| 3037296 | Leukocytes [#/volume] in Pleural fluid by Automated count | LOINC | TRUE | 10*9/L | 0.921 | 12,230 |
| 3026446 | Leukocytes [#/volume] in Body fluid by Manual count | LOINC | TRUE | 10*9/L | 0.919 | 267,510 |
| 3033169 | Leukocytes other [#/volume] in Body fluid | LOINC | TRUE | 10*9/L | 0.919 | 121,490 |
| 40760954 | Leukocytes [#/volume] in Body fluid by Automated count | LOINC | TRUE | 10*9/L | 0.917 | 57,400 |
| 3012720 | Neutrophils [#/volume] in Peritoneal fluid | LOINC | TRUE | 10*9/L | 0.914 | 0 |
| 3052389 | Leukocytes [#/volume] corrected for nucleated erythrocytes in Cerebral spinal fluid | LOINC | TRUE | 10*9/L | 0.911 | 0 |
| 3029315 | Leukocytes [#/volume] in Urine by Automated count | LOINC | TRUE | 10*6/L | 0.911 | 2,363,030 |
| 3005489 | Leukocytes [#/volume] in Urine by Manual count | LOINC | TRUE | 10*6/L | 0.908 | 1,484,820 |
| 3008511 | Leukocytes other [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.905 | 21,580 |
| 3033463 | Neutrophils [#/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*9/L | 0.905 | 59,040 |
| 3030833 | Lymphocytes [#/volume] in Peritoneal fluid | LOINC | TRUE | 10*9/L | 0.904 | 7,670 |
| 42868609 | Leukocytes [#/volume] corrected for nucleated erythrocytes in Pleural fluid | LOINC | TRUE | 10*9/L | 0.902 | 0 |
| 3004560 | Lymphocytes [#/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*9/L | 0.902 | 108,590 |
| 3031154 | Granulocytes [#/volume] in Peritoneal fluid | LOINC | TRUE | 10*9/L | 0.901 | 40,790 |
| 3051232 | Leukocytes [#/volume] in Dialysis fluid | LOINC | TRUE | 10*9/L | 0.901 | 0 |
| 44786797 | Granulocytes [#/volume] in Peritoneal dialysis fluid | LOINC | TRUE | 10*9/L | 0.898 | 0 |
| 40771016 | Leukocytes other [#/volume] in Peritoneal fluid by Manual count | LOINC | TRUE | 10*9/L | 0.896 | 0 |
| 3008359 | Neutrophils [#/volume] in Synovial fluid | LOINC | TRUE | 10*9/L | 0.896 | 9,840 |
| 3035583 | Leukocytes [#/area] in Urine sediment by Microscopy high power field | LOINC | TRUE | /[HPF] | 0.895 | 76,162,200 |
| 3043507 | Leukocytes [#/area] in Urine sediment by Microscopy low power field | LOINC | TRUE | /[LPF] | 0.894 | 29,270 |
| 3009328 | Leukocytes [#/volume] in Pericardial fluid | LOINC | TRUE | 10*6/L | 0.894 | 1,480 |
| 3030845 | Lymphocytes [#/volume] in Pleural fluid | LOINC | TRUE | 10*9/L | 0.890 | 3,820 |
| 3037442 | Leukocytes other [#/volume] in Cerebral spinal fluid by Manual count | LOINC | TRUE | 10*9/L | 0.890 | 1,020 |
| 3014749 | Leukocytes [#/volume] in Urine by Test strip | LOINC | TRUE | 10*6/L | 0.889 | 4,275,810 |
| 3030862 | Granulocytes [#/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*9/L | 0.889 | 0 |
| 3003467 | Lymphocytes [#/volume] in Body fluid | LOINC | TRUE | 10*9/L | 0.887 | 2,008,570 |
| 3000905 | Leukocytes [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 0.887 | 213,920,280 |
| 3031142 | Granulocytes [#/volume] in Synovial fluid | LOINC | TRUE | 10*9/L | 0.886 | 6,450 |
| 3021538 | Neutrophils [#/volume] in Pleural fluid | LOINC | TRUE | 10*9/L | 0.886 | 4,140 |
| 40771017 | Leukocytes other [#/volume] in Pleural fluid by Manual count | LOINC | TRUE | 10*9/L | 0.886 | 0 |
| 3003282 | Leukocytes [#/volume] in Blood by Manual count | LOINC | TRUE | 10*9/L | 0.885 | 5,093,210 |
| 40771018 | Leukocytes other [#/volume] in Synovial fluid by Manual count | LOINC | TRUE | 10*9/L | 0.883 | 0 |
| 3044435 | Leukocytes [#/volume] in Cerebral spinal fluid --3rd tube | LOINC | TRUE | 10*6/L | 0.882 | 0 |
| 3032064 | Lymphocytes [#/volume] in Synovial fluid | LOINC | TRUE | 10*9/L | 0.881 | 4,660 |
| 40761899 | Leukocytes [#/volume] in Urine by Automated test strip | LOINC | TRUE | 10*6/L | 0.880 | 94,940 |
| 3019198 | Lymphocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.878 | 267,765,170 |
| 1091831 | Leukocytes [#/area] in Urine by Computer assisted method | LOINC | TRUE | /[HPF] | 0.878 | 0 |
| 44786796 | Mononuclear cells [#/volume] in Peritoneal dialysis fluid | LOINC | TRUE | 10*9/L | 0.877 | 0 |
| 3053267 | Leukocytes [#/volume] corrected for nucleated erythrocytes in Body fluid | LOINC | TRUE | 10*9/L | 0.874 | 0 |
| 3001657 | Leukocytes [#/volume] corrected for nucleated erythrocytes in Blood | LOINC | TRUE | 10*9/L | 0.873 | 1,860,570 |
| 3046321 | Neutrophils [#/volume] in Body fluid | LOINC | TRUE | 10*9/L | 0.872 | 1,329,480 |
| 1091765 | Leukocyte clumps [#/area] in Urine sediment | LOINC | TRUE | /[HPF] | 0.868 | 0 |
| 3040554 | Leukocytes [#/area] in Urethra by Wet preparation | LOINC | TRUE | /[HPF] | 0.866 | 0 |
| 3032393 | Leukocytes [#/volume] in Blood by Estimate | LOINC | TRUE | 10*9/L | 0.862 | 5,921,990 |
| 3047146 | Leukocytes [#/volume] in Blood from Blood product unit | LOINC | TRUE | 10*9/L | 0.857 | 2,900 |
| 1091922 | Leukocytes [#/volume] in Urethra by Wet preparation | LOINC | TRUE | 10*6/L | 0.857 | 0 |
| 647892 | Leukocytes [Measurement] in Urine sediment | LOINC | FALSE |  | 0.856 | 0 |
| 3005176 | Neutrophils [#/volume] in Urine | LOINC | TRUE | 10*6/L | 0.849 | 0 |
| 36032273 | Leukocytes [#/area] in Prostatic fluid by Light microscopy | LOINC | TRUE | 1 | 0.843 | 0 |
| 3048433 | Leukocytes [#/volume] in Cord blood | LOINC | TRUE | 10*9/L | 0.835 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3715 | as-leuk | e6/l | e6/l | 3089 | 1580 | 94% | name+unit+values | 0 | [60, 102, 148, 200, 288, 394, 582, 986, 2312] |  | N[799];A[175];HH[9] | As-Leukosyytit | Ascitic fluid |  | Leukocytes [#/volume] in Peritoneal fluid |
| 3716 | as-leuk |  |  | 200 | 133 | 6% | name | 61 |  | AF[,1000] AM[,1000] |  | As-Leukosyytit | Ascitic fluid |  | Leukocytes [#/volume] in Peritoneal fluid |
| 3717 | b-leuc | e9/l | e9/l | 4051 | 1240 | 100% | name+unit+values | 0 | [4.6, 5.3, 5.9, 6.4, 7, 7.6, 8.3, 9.3, 11.2] | AF[3.4,8.2] AM[3.4,8.2] MF[3.4,8.2] | A[1248];H[101] |  | Blood |  | Leukocytes [#/volume] in Blood |
| 3718 | b-leuc |  |  | 6 | 6 | 0% | name | 0 |  |  |  |  | Blood |  | Leukocytes [#/volume] in Blood |
| 3719 | b-leuk | e9/l | e9/l | 10999117 | 474065 | 99% | name+unit+values | 0.02 | [4.4, 5.1, 5.7, 6.3, 6.9, 7.6, 8.4, 9.5, 11.6] | AF[3.4,8.2] AM[3.4,8.2] MF[4.55,12.94] MM[4.66,13.38] | N[2174939];A[2496987];AA[373];L[121416];LL[5496];H[1205870];HH[1565] | B -Leukosyytit | Blood |  | Leukocytes [#/volume] in Blood |
| 3720 | b-leuk |  |  | 93207 | 41163 | 1% | name | 100 |  | AF[3.4,8.2] AM[3.4,8.2] MF[3.76,9.79] MM[4.11,11.4] | N[2295];A[22665];AA[16];L[238];H[72] | B -Leukosyytit | Blood |  | Leukocytes [#/volume] in Blood |
| 3721 | cb-leuk | e9/l | e9/l | 915 | 541 | 95% | name+unit+values | 0 | [4.8, 5.7, 6.4, 7, 7.7, 8.3, 9.3, 10.4, 12.3] | AF[4,10] AM[4,10] | N[668];A[247] |  | Capillary blood |  | Leukocytes [#/volume] in Capillary blood |
| 3722 | cb-leuk |  |  | 53 | 8 | 5% | name | 3.77 |  |  |  |  | Capillary blood |  | Leukocytes [#/volume] in Capillary blood |
| 3723 | fb-leuk | e9/l | e9/l | 405590 | 43721 | 99% | name+unit+values | 0 | [4.5, 5.1, 5.7, 6.1, 6.6, 7.2, 7.9, 8.8, 10.4] | AF[3.4,8.21] AM[3.4,8.21] MF[3.7,9.6] MM[3.9,10.46] | N[19007];A[17692];AA[46];L[5829];H[87024];HH[52] |  | Fasting blood; Foreign body / implant |  | Leukocytes [#/volume] in Blood |
| 3724 | fb-leuk |  |  | 2978 | 2508 | 1% | name | 100 |  | AF[3.4,8.2] AM[3.39,8.2] | N[10];A[17];H[29] |  | Fasting blood; Foreign body / implant |  | Leukocytes [#/volume] in Blood |
| 3725 | leuk | e6/l | e6/l | 7422 | 4494 | 77% | name+unit+values | 0 | [0.5, 0.9, 1.2, 2, 3.3, 5.8, 10.8, 24.4, 69.2] | AF[0,10] AM[0,10] | A[590];H[1623];HH[74] |  |  |  | Leukocytes [#/volume] in Urine |
| 3726 | leuk | u/field | u/field | 9 | 8 | 0% | name+unit | 0 |  |  |  |  |  |  | Leukocytes [#/area] in Urine sediment |
| 3727 | li-leuk | e6/l | e6/l | 14895 | 10215 | 94% | name+unit+values | 1.39 | [0, 0, 1, 1, 2, 3, 5, 11, 60] | AF[0,4.83] AM[0,4.81] MF[0,4.98] MM[0,5] | N[2911];A[3073];H[1136];HH[29] | Li-Leukosyytit | Cerebrospinal fluid |  | Leukocytes [#/volume] in Cerebral spinal fluid |
| 3728 | li-leuk |  |  | 1019 | 866 | 6% | name+values | 85.87 | [0, 0, 1, 1, 1, 2, 3, 6, 25] | AF[0,4.95] AM[0,4.95] | N[6];A[100];H[11] | Li-Leukosyytit | Cerebrospinal fluid |  | Leukocytes [#/volume] in Cerebral spinal fluid |
| 3729 | pd-leuk | e6/l | e6/l | 2579 | 240 | 99% | name+unit+values | 0 | [10, 22, 45, 80, 153, 307, 642, 1502, 4194] |  | N[579];A[259] | Pd-Leukosyytit | Peritoneal dialysis fluid |  | Leukocytes [#/volume] in Peritoneal dialysis fluid |
| 3730 | pd-leuk |  |  | 39 | 25 | 1% | name | 100 |  |  |  | Pd-Leukosyytit | Peritoneal dialysis fluid |  | Leukocytes [#/volume] in Peritoneal dialysis fluid |
| 3731 | pd-leuk. | e6/l | e6/l | 143 | 38 | 100% | name+unit | 0 |  |  | N[13] |  | Peritoneal dialysis fluid |  | Leukocytes [#/volume] in Peritoneal dialysis fluid |
| 3732 | pf-leuk | e6/l | e6/l | 7574 | 5228 | 95% | name+unit+values | 0 | [133, 243, 386, 563, 800, 1160, 1695, 2601, 4999] | AF[0,1000] AM[0,1000] | N[1941];A[1003];L[62];H[92];HH[11] | Pf-Leukosyytit | Pleural fluid |  | Leukocytes [#/volume] in Pleural fluid |
| 3733 | pf-leuk | e9/l | e9/l | 49 | 47 | 1% | name+unit | 0 |  |  | H[11] | Pf-Leukosyytit | Pleural fluid |  | Leukocytes [#/volume] in Pleural fluid |
| 3734 | pf-leuk |  |  | 362 | 314 | 5% | name+values | 70.44 | [113, 192, 320, 390, 595, 762, 960, 1379, 2490] | AF[,1000] AM[,1000] | N[20];A[13] | Pf-Leukosyytit | Pleural fluid |  | Leukocytes [#/volume] in Pleural fluid |
| 3735 | se-leuk | e6/l | e6/l | 739 | 149 | 99% | name+unit+values | 0.14 | [10, 20, 41, 70, 130, 286, 755, 2024, 5801] |  | N[23] | Se-Leukosyytit | Secretion |  | Leukocytes [#/volume] in Body fluid |
| 3736 | se-leuk |  |  | 10 | 10 | 1% | name | 100 |  |  |  | Se-Leukosyytit | Secretion |  | Leukocytes [#/volume] in Body fluid |
| 3737 | sy-leuk | e6/l | e6/l | 15655 | 10167 | 87% | name+unit+values | 0 | [109, 240, 509, 1314, 3164, 6300, 11080, 19300, 37560] | AF[9.67,200] AM[9.47,199.98] | N[2779];A[4987];H[353] | Sy-Leukosyytit | Synovial fluid |  | Leukocytes [#/volume] in Synovial fluid |
| 3738 | sy-leuk | e9/l | e9/l | 29 | 27 | 0% | name+unit | 0 |  |  | A[14] | Sy-Leukosyytit | Synovial fluid |  | Leukocytes [#/volume] in Synovial fluid |
| 3739 | sy-leuk |  |  | 2292 | 2000 | 13% | name+values | 56.54 | [100, 240, 440, 1140, 2850, 4896, 8440, 14510, 27570] | AF[10,197.44] AM[9.97,197.93] | N[324];A[608] | Sy-Leukosyytit | Synovial fluid |  | Leukocytes [#/volume] in Synovial fluid |
| 3740 | uleuk | u/field | u/field | 9 | 9 | 100% | name+unit | 0 |  |  |  |  |  |  | Leukocytes [#/area] in Urine sediment |

