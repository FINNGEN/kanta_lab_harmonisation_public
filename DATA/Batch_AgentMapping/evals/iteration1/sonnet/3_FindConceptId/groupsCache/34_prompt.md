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
Here is group 34.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3034552 | Adenosine deaminase [Enzymatic activity/volume] in Cerebral spinal fluid | LOINC | TRUE | U/L | 1.000 | 12,680 |
| 3024474 | Albumin [Mass/volume] in Cerebral spinal fluid | LOINC | TRUE | mg/L | 1.000 | 109,580 |
| 3000242 | Tau protein [Mass/volume] in Cerebral spinal fluid | LOINC | TRUE | ng/L | 1.000 | 0 |
| 3025159 | Blasts/Leukocytes in Blood | LOINC | TRUE | % | 1.000 | 7,261,480 |
| 3007368 | IgG [Mass/volume] in Cerebral spinal fluid | LOINC | TRUE | mg/L | 1.000 | 25,880 |
| 3006706 | IgM [Mass/volume] in Cerebral spinal fluid | LOINC | TRUE | mg/L | 1.000 | 1,390 |
| 3019198 | Lymphocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 1.000 | 267,765,170 |
| 3002030 | Lymphocytes/Leukocytes in Blood | LOINC | TRUE | % | 1.000 | 280,827,340 |
| 3018010 | Neutrophils/Leukocytes in Blood | LOINC | TRUE | % | 1.000 | 282,512,310 |
| 3009991 | Angiotensin converting enzyme [Enzymatic activity/volume] in Cerebral spinal fluid | LOINC | TRUE | U/L | 0.985 | 12,630 |
| 3042810 | Amyloid beta 42 peptide [Mass/volume] in Cerebral spinal fluid | LOINC | TRUE | ng/L | 0.953 | 0 |
| 42868555 | Amyloid beta 40 peptide [Mass/volume] in Cerebral spinal fluid | LOINC | TRUE | ng/L | 0.950 | 0 |
| 3965947 | Tau protein [Mass/volume] in Cerebral spinal fluid by Immunoassay | LOINC | TRUE | ng/L | 0.942 | 0 |
| 3016901 | Lambda lymphocytes [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.936 | 0 |
| 46234774 | IgG [Moles/volume] in Cerebral spinal fluid | LOINC | TRUE | umol/L | 0.930 | 0 |
| 46234765 | Albumin [Moles/volume] in Cerebral spinal fluid | LOINC | TRUE | umol/L | 0.920 | 0 |
| 648938 | Albumin [Measurement] in Cerebral spinal fluid | LOINC | FALSE |  | 0.915 | 0 |
| 3010279 | Albumin [Mass/volume] in Cerebral spinal fluid by Electrophoresis | LOINC | TRUE | mg/L | 0.914 | 17,700 |
| 40761564 | Tau protein/Protein.total in Cerebral spinal fluid | LOINC | TRUE | % | 0.914 | 0 |
| 3004327 | Lymphocytes [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 0.903 | 158,057,640 |
| 3032360 | Lymphocytes+Monocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.897 | 0 |
| 3008278 | IgA [Mass/volume] in Cerebral spinal fluid | LOINC | TRUE | mg/L | 0.894 | 2,310 |
| 37169927 | IgG mass concentration in CSF | SNOMED | TRUE |  | 0.894 | 0 |
| 37169128 | Albumin mass concentration in CSF | SNOMED | TRUE |  | 0.893 | 0 |
| 3003467 | Lymphocytes [#/volume] in Body fluid | LOINC | TRUE | 10*9/L | 0.892 | 2,008,570 |
| 3003215 | Lymphocytes [#/volume] in Blood by Manual count | LOINC | TRUE | 10*9/L | 0.890 | 1,990,990 |
| 3005184 | Globulin [Mass/volume] in Cerebral spinal fluid | LOINC | TRUE | g/L | 0.886 | 0 |
| 3004809 | Band form neutrophils/Leukocytes in Blood | LOINC | TRUE | % | 0.886 | 19,107,730 |
| 3000060 | B lymphocytes [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.885 | 412,020 |
| 1091665 | Lymphocytes [#/volume] in Specimen | LOINC | TRUE | 10*9/L | 0.885 | 0 |
| 3026596 | Blasts/Leukocytes in Body fluid | LOINC | TRUE | % | 0.884 | 1,060 |
| 3031759 | Lymphoblasts/Leukocytes in Blood | LOINC | TRUE | % | 0.883 | 0 |
| 3032946 | Lymphoblasts [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.881 | 0 |
| 3031729 | Lymphocytes Immunoblastic [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.880 | 0 |
| 3041244 | Adenosine deaminase [Enzymatic activity/volume] in Synovial fluid | LOINC | TRUE | U/L | 0.880 | 0 |
| 3034046 | IgD [Mass/volume] in Cerebral spinal fluid | LOINC | TRUE | mg/L | 0.879 | 0 |
| 3007798 | IgG/Albumin [Mass Ratio] in Cerebral spinal fluid | LOINC | TRUE | 1 | 0.878 | 28,440 |
| 3035933 | Granulocytes/Leukocytes in Blood | LOINC | TRUE | % | 0.878 | 1,185,480 |
| 3011901 | Tau protein [Mass/volume] in Serum | LOINC | TRUE | ng/L | 0.876 | 0 |
| 3009960 | Adenosine deaminase [Enzymatic activity/volume] in Blood | LOINC | TRUE | U/L | 0.870 | 1,650 |
| 3014502 | Neutrophils/Leukocytes in Body fluid | LOINC | TRUE | % | 0.869 | 2,658,390 |
| 3043217 | Albumin [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 0.869 | 0 |
| 3037437 | Adenosine deaminase [Enzymatic activity/volume] in Body fluid | LOINC | TRUE | U/L | 0.866 | 4,130 |
| 3043499 | Albumin/Creatinine [Mass Ratio] in Cerebral spinal fluid | LOINC | TRUE | 1 | 0.862 | 0 |
| 3034226 | Lambda lymphocytes/Lymphocytes in Blood | LOINC | TRUE | % | 0.857 | 11,540 |
| 3022852 | IgG/Protein.total in Cerebral spinal fluid | LOINC | TRUE | % | 0.855 | 0 |
| 3015233 | Abnormal lymphocytes/Leukocytes in Blood | LOINC | TRUE | % | 0.855 | 5,924,150 |
| 3022932 | Gamma globulin [Mass/volume] in Cerebral spinal fluid by Electrophoresis | LOINC | TRUE | mg/L | 0.853 | 1,460 |
| 3007357 | Lymphoma cells/Leukocytes in Blood | LOINC | TRUE | % | 0.852 | 0 |
| 3036428 | Adenosine deaminase [Enzymatic activity/volume] in Pleural fluid | LOINC | TRUE | U/L | 0.852 | 19,740 |
| 1617024 | Amyloid beta 42 peptide/Amyloid beta 40 peptide [Mass Ratio] in Cerebral spinal fluid | LOINC | TRUE | 1 | 0.852 | 2,500 |
| 3000911 | Albumin/Globulin [Mass Ratio] in Cerebral spinal fluid | LOINC | TRUE | 1 | 0.852 | 0 |
| 3049201 | IgM.intrathecally synthesized [Mass/volume] in Serum and CSF | LOINC | TRUE | mg/L | 0.851 | 0 |
| 3028079 | Lymphocytes/Leukocytes in Body fluid | LOINC | TRUE | % | 0.849 | 1,809,660 |
| 3008342 | Neutrophils/Leukocytes in Blood by Automated count | LOINC | TRUE | % | 0.847 | 142,440,150 |
| 3029213 | Adenosine deaminase [Enzymatic activity/volume] in Pericardial fluid | LOINC | TRUE | U/L | 0.846 | 22,240 |
| 3019473 | Protein [Mass/volume] in Cerebral spinal fluid | LOINC | TRUE | mg/L | 0.845 | 750,640 |
| 3052649 | Adenosine deaminase [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.843 | 9,710 |
| 3017057 | Lymphocytes+Monocytes/Leukocytes in Blood | LOINC | TRUE | % | 0.840 | 3,530 |
| 3023643 | Blasts/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.840 | 903,970 |
| 3027368 | Neutrophils/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.838 | 1,878,280 |
| 3043102 | Amyloid beta 42 peptide [Mass/volume] in Plasma | LOINC | TRUE | ng/L | 0.832 | 3,850 |
| 3042151 | Tau protein/Amyloid beta 42 peptide [Ratio] in Cerebral spinal fluid | LOINC | TRUE |  | 0.832 | 1,850 |
| 3026514 | Neutrophils/Leukocytes in Sputum | LOINC | TRUE | % | 0.832 | 36,630 |
| 3025380 | Albumin [Mass/volume] in Synovial fluid | LOINC | TRUE | g/L | 0.831 | 1,219,680 |
| 3037140 | Angiotensin II [Mass/volume] in Cerebral spinal fluid | LOINC | TRUE | ng/L | 0.830 | 0 |
| 42868556 | Amyloid beta 40 peptide [Mass/volume] in Plasma | LOINC | TRUE | ng/L | 0.829 | 3,790 |
| 3017354 | Segmented neutrophils/Leukocytes in Blood | LOINC | TRUE | % | 0.828 | 18,073,290 |
| 3033252 | Adenosine deaminase [Enzymatic activity/volume] in Peritoneal fluid | LOINC | TRUE | U/L | 0.827 | 7,600 |
| 3000477 | Aspartate aminotransferase [Enzymatic activity/volume] in Cerebral spinal fluid | LOINC | TRUE | U/L | 0.826 | 0 |
| 3002542 | IgM [Presence] in Cerebral spinal fluid by Immunofixation | LOINC | TRUE |  | 0.826 | 0 |
| 3016475 | IgM [Mass/volume] in Body fluid | LOINC | TRUE | mg/L | 0.825 | 149,740 |
| 3017161 | Band form neutrophils/Leukocytes in Body fluid | LOINC | TRUE | % | 0.824 | 614,200 |
| 3050404 | Influenza virus A IgM Ab [Mass/volume] in Cerebral spinal fluid | LOINC | TRUE | g/L | 0.823 | 0 |
| 3037511 | Lymphocytes/Leukocytes in Blood by Automated count | LOINC | TRUE | % | 0.821 | 184,384,600 |
| 3031745 | Lymphocytes Plasmacytoid/Leukocytes in Blood | LOINC | TRUE | % | 0.820 | 20,370 |
| 3036335 | Angiotensin converting enzyme [Enzymatic activity/volume] in Blood | LOINC | TRUE | U/L | 0.818 | 8,170 |
| 3013498 | Variant lymphocytes/Leukocytes in Blood | LOINC | TRUE | % | 0.818 | 7,261,480 |
| 44787103 | Blasts/Leukocytes in Blood from Fetus | LOINC | TRUE | % | 0.817 | 0 |
| 44816943 | Adenosine deaminase [Enzymatic activity/volume] in DBS | LOINC | TRUE | umol/h/L | 0.817 | 0 |
| 3014695 | Myeloblasts/Leukocytes in Blood | LOINC | TRUE | % | 0.816 | 0 |
| 3013166 | Neutrophils/Leukocytes in Synovial fluid | LOINC | TRUE | % | 0.810 | 20,710 |
| 3040491 | Angiotensin converting enzyme [Enzymatic activity/volume] in Pleural fluid | LOINC | TRUE | U/L | 0.808 | 0 |
| 3030523 | Basophils.band form/Leukocytes in Bone marrow | LOINC | TRUE | % | 0.808 | 0 |
| 37151711 | ACE (angiotensin converting enzyme) enzyme activity in CSF | SNOMED | TRUE |  | 0.808 | 0 |
| 3042527 | Neutrophils.immature/Leukocytes in Blood | LOINC | TRUE | % | 0.804 | 5,527,820 |
| 3006504 | Eosinophils/Leukocytes in Blood | LOINC | TRUE | % | 0.804 | 267,035,210 |
| 44787098 | Blasts/Leukocytes in Cord blood | LOINC | TRUE | % | 0.798 | 0 |
| 3964616 | Tau protein/Tau protein.phosphorilated 181 [Mass Ratio] in Cerebral spinal fluid | LOINC | TRUE | % | 0.796 | 0 |
| 3039179 | Angiotensin converting enzyme [Enzymatic activity/volume] in Peritoneal fluid | LOINC | TRUE | U/L | 0.795 | 0 |
| 1617460 | Apolipoprotein E [Mass/volume] in Cerebral spinal fluid | LOINC | TRUE | mg/L | 0.794 | 0 |
| 3028907 | Blasts/Leukocytes in Synovial fluid | LOINC | TRUE | % | 0.794 | 0 |
| 3028880 | Blasts/Leukocytes in Pleural fluid | LOINC | TRUE | % | 0.793 | 0 |
| 3045755 | Tau protein [Presence] in Body fluid | LOINC | TRUE |  | 0.792 | 0 |
| 46234960 | Protein [Mass/volume] in Cerebral spinal fluid --3rd tube | LOINC | TRUE | kg/L | 0.790 | 0 |
| 46234959 | Protein [Mass/volume] in Cerebral spinal fluid --2nd tube | LOINC | TRUE | kg/L | 0.788 | 0 |
| 3034780 | Angiotensin converting enzyme [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.785 | 208,090 |
| 1091122 | Band form neutrophils [Presence] in Blood | LOINC | TRUE |  | 0.774 | 0 |
| 3014152 | Creatine kinase [Enzymatic activity/volume] in Cerebral spinal fluid | LOINC | TRUE | U/L | 0.771 | 0 |
| 3035839 | Band form neutrophils/Leukocytes in Blood by Automated count | LOINC | TRUE | % | 0.768 | 325,230 |
| 3009385 | Beta-2-Microglobulin [Mass/volume] in Cerebral spinal fluid | LOINC | TRUE | mg/L | 0.765 | 4,840 |
| 3042845 | Band form neutrophils/Leukocytes in Synovial fluid | LOINC | TRUE | % | 0.756 | 0 |
| 1091801 | Beta-Amyloid 1-42 and 1-40 panel - Cerebral spinal fluid | LOINC | TRUE |  | 0.754 | 0 |
| 3007591 | Band form neutrophils/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.752 | 6,906,650 |
| 21493955 | Temperature of Extremity | LOINC | TRUE |  | 0.661 | 0 |
| 3046698 | Temperature of Semen | LOINC | TRUE | Cel | 0.661 | 0 |
| 4091283 | Temperature of medium | SNOMED | TRUE |  | 0.658 | 0 |
| 44809581 | Major histocompatibility class I percentage of lymphocytes | SNOMED | TRUE |  | 0.645 | 0 |
| 46236185 | Specimen temperature device Institution inventory number | LOINC | TRUE |  | 0.641 | 0 |
| 37172012 | MHC class-1 (major histocompatibility class I) lymphocyte percent in blood | SNOMED | TRUE |  | 0.632 | 0 |
| 3019225 | pH of Specimen | LOINC | TRUE | [pH] | 0.625 | 881,140 |
| 3049406 | HLA-B*51 [Type] in Leukocytes | LOINC | TRUE |  | 0.625 | 0 |
| 4037613 | Human leukocyte antigen A antigen phenotyping | SNOMED | TRUE |  | 0.623 | 0 |
| 40761781 | Temperature of Urine | LOINC | TRUE | Cel | 0.622 | 81,410 |
| 4021679 | Consistency of specimen | SNOMED | TRUE |  | 0.620 | 0 |
| 40763790 | Room temperature | LOINC | TRUE |  | 0.620 | 0 |
| 3038340 | HLA-B w4+w6 [Type] in Leukocytes | LOINC | TRUE |  | 0.620 | 0 |
| 4037616 | Human leukocyte antigen DR antigen phenotyping | SNOMED | TRUE |  | 0.620 | 0 |
| 4338230 | HLA class II serotyping | SNOMED | TRUE |  | 0.619 | 0 |
| 4037614 | Human leukocyte antigen DP antigen phenotyping | SNOMED | TRUE |  | 0.618 | 0 |
| 3046596 | Color of Specimen | LOINC | TRUE |  | 0.618 | 1,045,520 |
| 21492846 | Environment temperature during transport | LOINC | TRUE | Cel | 0.616 | 0 |
| 4039893 | Human leukocyte antigen DR beta antigen phenotyping | SNOMED | TRUE |  | 0.615 | 0 |
| 3031230 | HLA-DR Ag [Type] in Tissue | LOINC | TRUE |  | 0.614 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 813 | -lymph | % | % | 1159 | 333 | 100% | name+unit+values | 0 | [0.167, 0.216, 0.245, 0.272, 0.298, 0.322, 0.352, 0.383, 0.424] |  | A[251] |  |  |  | Lymphocytes/Leukocytes in Blood |
| 814 | l-bla | % | % | 10971 | 3261 | 100% | name+unit+values | 0 | [0, 0, 0, 0, 0, 0, 0, 0, 0] | AF[,0] AM[,0] MF[,0] | A[899] |  | Leukocyte |  | Blasts/Leukocytes in Blood |
| 815 | l-bla |  |  | 28 | 26 | 0% | name | 100 |  |  | N[13] |  | Leukocyte |  | Blasts/Leukocytes in Blood |
| 816 | l-nlt | % | % | 9646 | 3084 | 100% | name+unit+values | 0 | [22, 35, 44, 51, 57, 63, 69, 76, 83] | AF[40.95,80.84] AM[40.97,80.92] | N[128];A[3592] |  | Leukocyte |  | Neutrophils/Leukocytes in Blood |
| 817 | l-nlt |  |  | 27 | 25 | 0% | name | 100 |  |  | N[13] |  | Leukocyte |  | Neutrophils/Leukocytes in Blood |
| 818 | l-nst | % | % | 9164 | 2985 | 98% | name+unit+values | 0 | [0, 0, 0, 0, 1, 1, 1, 2, 5] | AF[0,5.02] AM[0,5.01] | N[125];A[761] |  | Leukocyte |  | Neutrophils.band form/Leukocytes in Blood |
| 819 | l-nst |  |  | 144 | 93 | 2% | name | 100 |  | AF[0,5.97] AM[0,5.94] | N[131] |  | Leukocyte |  | Neutrophils.band form/Leukocytes in Blood |
| 820 | li-ace | u/l | u/l | 1244 | 1149 | 40% | name+unit+values | 2.73 | [0.8, 0.8, 0.9, 0.9, 1, 1, 1.1, 1.2, 1.6] | AF[,1.2] AM[,1.2] | N[194];A[157];H[72] | Li-Angiotensiini-1-konvertaasi | Cerebrospinal fluid |  | Angiotensin I converting enzyme [Enzymatic activity/volume] in Cerebral spinal fluid |
| 821 | li-ace |  |  | 1848 | 1758 | 60% | name | 97.4 |  | AF[0,1.2] AM[0,1.2] | N[264];A[11] | Li-Angiotensiini-1-konvertaasi | Cerebrospinal fluid |  | Angiotensin I converting enzyme [Enzymatic activity/volume] in Cerebral spinal fluid |
| 822 | li-ada | u/l | u/l | 75 | 68 | 25% | name+unit+values | 5.33 | [1, 1, 1.1, 1.2, 1.5, 2.2, 3, 4.6, 6.2] |  | A[22];H[8] | Li-Adenosiinideaminaasi | Cerebrospinal fluid |  | Adenosine deaminase [Enzymatic activity/volume] in Cerebral spinal fluid |
| 823 | li-ada |  |  | 220 | 213 | 75% | name | 100 |  |  | N[8] | Li-Adenosiinideaminaasi | Cerebrospinal fluid |  | Adenosine deaminase [Enzymatic activity/volume] in Cerebral spinal fluid |
| 824 | li-alb | g/l | g/l | 34 | 33 | 1% | name+unit | 0 |  |  | A[7] | Li-Albumiini | Cerebrospinal fluid |  | Albumin [Mass/volume] in Cerebral spinal fluid |
| 825 | li-alb | mg/l | mg/l | 3942 | 3628 | 88% | name+unit+values | 0 | [118, 145, 166, 188, 211, 241, 275, 330, 439] | AF[79.67,312.33] | N[636];A[693];L[16];H[109] | Li-Albumiini | Cerebrospinal fluid |  | Albumin [Mass/volume] in Cerebral spinal fluid |
| 826 | li-alb |  |  | 522 | 486 | 12% | name+values | 34.1 | [0.142, 0.171, 0.203, 0.23, 0.267, 0.328, 0.433, 125, 238] | AF[66.88,255.5] AM[51.43,222.99] | A[98] | Li-Albumiini | Cerebrospinal fluid |  | Albumin [Mass/volume] in Cerebral spinal fluid |
| 827 | li-bam40 | ng/l | ng/l | 66 | 66 | 38% | name+unit+values | 0 | [4416, 5280, 6160, 7280, 7900, 9360, 10500, 12400, 14800] |  |  |  | Cerebrospinal fluid |  | Beta amyloid 40 [Mass/volume] in Cerebral spinal fluid |
| 828 | li-bam40 |  |  | 109 | 109 | 62% | name+values | 3.67 | [5130, 6474, 7710, 8350, 9310, 10100, 11200, 12400, 13900] |  |  |  | Cerebrospinal fluid |  | Beta amyloid 40 [Mass/volume] in Cerebral spinal fluid |
| 829 | li-bam42 | ng/l | ng/l | 2111 | 2062 | 71% | name+unit+values | 0.38 | [342, 426, 497, 593, 671, 778, 887, 1057, 1331] | AF[622,] AM[560.36,] | N[317];A[554];L[272];H[6] | Li-Beeta-amyloidi 42 proteiini | Cerebrospinal fluid |  | Beta amyloid 42 [Mass/volume] in Cerebral spinal fluid |
| 830 | li-bam42 |  |  | 852 | 834 | 29% | name+values | 77.11 | [302, 375, 447, 506, 570, 617, 710, 811, 1095] | AF[598.83,] AM[593.65,] | N[48];A[96];H[12] | Li-Beeta-amyloidi 42 proteiini | Cerebrospinal fluid |  | Beta amyloid 42 [Mass/volume] in Cerebral spinal fluid |
| 831 | li-igg | g/l | g/l | 37 | 36 | 1% | name+unit | 0 |  |  | A[10] | Li-Immunoglobuliini G | Cerebrospinal fluid |  | IgG [Mass/volume] in Cerebral spinal fluid |
| 832 | li-igg | mg/l | mg/l | 4132 | 3561 | 84% | name+unit+values | 0 | [14, 18, 22, 26, 31, 36, 44, 55, 82] | AF[12,40.33] | N[400];A[1207];L[77];H[234];HH[6] | Li-Immunoglobuliini G | Cerebrospinal fluid |  | IgG [Mass/volume] in Cerebral spinal fluid |
| 833 | li-igg |  |  | 737 | 679 | 15% | name+values | 30.66 | [0.02, 0.026, 0.035, 0.054, 0.134, 18, 26.9, 36, 51.4] | AF[0,28.34] AM[0,25.02] | A[229];L[20] | Li-Immunoglobuliini G | Cerebrospinal fluid |  | IgG [Mass/volume] in Cerebral spinal fluid |
| 834 | li-igm | mg/l | mg/l | 11 | 7 | 100% | name+unit | 0 |  |  |  | Li-Immunoglobuliini M | Cerebrospinal fluid |  | IgM [Mass/volume] in Cerebral spinal fluid |
| 835 | li-tau | ng/l | ng/l | 2177 | 2127 | 74% | name+unit+values | 0.28 | [130, 162, 189, 216, 246, 288, 347, 424, 550] | AF[0,336.06] AM[,393.3] | N[409];A[443];H[242] | Li-Tau proteiini | Cerebrospinal fluid |  | Tau protein [Mass/volume] in Cerebral spinal fluid |
| 836 | li-tau |  |  | 775 | 758 | 26% | name+values | 74.45 | [204, 247, 301, 362, 421, 505, 566, 641, 763] | AF[0,385.92] AM[0,383.74] | N[17];A[105];H[14] | Li-Tau proteiini | Cerebrospinal fluid |  | Tau protein [Mass/volume] in Cerebral spinal fluid |
| 837 | ly-hla |  |  | 137 | 112 | 100% | name | 100 |  |  | N[9] | Ly-Kudosantigeeni | Lymphocyte |  | HLA class I and II antigens in Lymphocytes |
| 838 | lymf | % | % | 60722 | 17633 | 74% | name+unit+values | 0 | [13, 18, 22, 25, 28, 31, 34, 38, 43] | AF[20,45.07] AM[19.99,45.07] MF[20.02,45.02] MM[19.94,45.18] | N[7642];A[17179];L[1907];H[642] |  |  |  | Lymphocytes/Leukocytes in Blood |
| 839 | lymf | e9/l | e9/l | 20585 | 8761 | 25% | name+unit+values | 0 | [0.99, 1.22, 1.42, 1.6, 1.79, 1.98, 2.21, 2.5, 3] | AF[1.48,4] AM[1.71,4.52] MF[1.29,3.62] MM[1.3,3.6] | N[173];A[5839];L[13] |  |  |  | Lymphocytes [#/volume] in Blood |
| 840 | lymfo | % | % | 7686 | 5975 | 100% | name+unit+values | 0 | [17, 21, 25, 27, 30, 33, 35, 38, 43] | AF[20,45] AM[20,45] MF[20,45] MM[20,45] | L[1178];H[456] |  |  |  | Lymphocytes/Leukocytes in Blood |
| 841 | lymfo |  |  | 26 | 25 | 0% | name | 19.23 |  | AF[20,45] | A[10] |  |  |  | Lymphocytes/Leukocytes in Blood |
| 842 | lymfos | % | % | 18429 | 13252 | 99% | name+unit+values | 0 | [21, 24.8, 27.6, 29.9, 32.1, 34.3, 36.6, 39.5, 43.6] | AF[20,45] AM[20,45] MF[20,45] | L[1475];H[1414] |  |  |  | Lymphocytes/Leukocytes in Blood |
| 843 | lymfos |  |  | 221 | 55 | 1% | name | 21.27 |  | AF[20,45] AM[20,45] | A[189];L[18] |  |  |  | Lymphocytes/Leukocytes in Blood |
| 844 | lymph | % | % | 7960 | 1526 | 64% | name+unit+values | 0 | [16.5, 21.7, 25, 28, 30.7, 33, 36, 39.5, 44.4] | AF[20,45] AM[20,45] MF[20,45] | A[2008] |  |  |  | Lymphocytes/Leukocytes in Blood |
| 845 | lymph | e9/l | e9/l | 4350 | 591 | 35% | name+unit+values | 0 | [1.2, 1.4, 1.6, 1.8, 2, 2.2, 2.4, 2.7, 3.1] | AF[1.2,3.5] AM[1.2,3.5] | A[758] |  |  |  | Lymphocytes [#/volume] in Blood |
| 846 | lymph |  |  | 72 | 38 | 1% | name | 0 |  |  |  |  |  |  | Lymphocytes/Leukocytes in Blood |
| 847 | lymängd | e9/l | e9/l | 10719 | 1993 | 100% | name+unit+values | 0 | [1, 1.3, 1.5, 1.68, 1.85, 2.03, 2.26, 2.56, 3.01] | AF[1.29,3.59] AM[1.28,3.58] | N[8211];A[2508] |  |  |  | Lymphocytes [#/volume] in Blood |
| 848 | lymängd |  |  | 27 | 13 | 0% | name | 100 |  | AF[1.26,3.56] AM[1.3,3.6] |  |  |  |  | Lymphocytes [#/volume] in Blood |
| 849 | lämpöt. | °c | °c | 103 | 75 | 100% | name+unit+values | 0 | [37, 37, 37, 37, 37, 37, 37, 37, 37] |  |  |  |  |  | Temperature of Specimen |

