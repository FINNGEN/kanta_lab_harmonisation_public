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
Here is group 41.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3013707 | Erythrocyte sedimentation rate [Velocity] in Red Blood Cells by Westergren method | LOINC | TRUE | mm/h | 1.000 | 9,827,300 |
| 3019198 | Lymphocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 1.000 | 267,765,170 |
| 3004327 | Lymphocytes [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 1.000 | 158,057,640 |
| 3037511 | Lymphocytes/Leukocytes in Blood by Automated count | LOINC | TRUE | % | 1.000 | 184,384,600 |
| 3002030 | Lymphocytes/Leukocytes in Blood | LOINC | TRUE | % | 1.000 | 280,827,340 |
| 3020951 | Lymphocytes/Leukocytes in Cerebral spinal fluid | LOINC | TRUE | % | 1.000 | 68,730 |
| 40759057 | Lysozyme [Mass/volume] in Cerebral spinal fluid | LOINC | TRUE | mg/L | 1.000 | 0 |
| 40758047 | Lysozyme [Mass/volume] in Pleural fluid | LOINC | TRUE | mg/L | 1.000 | 0 |
| 3008343 | Lysozyme [Mass/volume] in Urine | LOINC | TRUE | mg/L | 1.000 | 0 |
| 3012110 | Lysozyme [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 1.000 | 16,840 |
| 3013688 | Erythrocyte sedimentation rate [Velocity] in Red Blood Cells by 2H Westergren method | LOINC | TRUE |  | 0.947 | 21,710 |
| 3016901 | Lambda lymphocytes [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.936 | 0 |
| 3044293 | Lysozyme [Mass/volume] in 24 hour Urine | LOINC | TRUE | mg/L | 0.932 | 0 |
| 3022529 | Lysozyme [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.932 | 0 |
| 3003215 | Lymphocytes [#/volume] in Blood by Manual count | LOINC | TRUE | 10*9/L | 0.925 | 1,990,990 |
| 40759160 | Lysozyme [Units/volume] in Urine | LOINC | TRUE | [arb'U]/L | 0.923 | 0 |
| 3028022 | Lymphocytes [#/volume] in Specimen by Automated count | LOINC | TRUE | 10*9/L | 0.923 | 13,629,720 |
| 3004740 | Lysozyme [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.917 | 0 |
| 3033622 | Lymphocytes/Leukocytes in Specimen by Automated count | LOINC | TRUE | % | 0.914 | 353,140 |
| 3015772 | Abnormal lymphocytes/Leukocytes in Cerebral spinal fluid | LOINC | TRUE | % | 0.912 | 1,470 |
| 3038058 | Lymphocytes/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.911 | 5,701,050 |
| 3000905 | Leukocytes [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 0.907 | 213,920,280 |
| 3008266 | Variant lymphocytes/Leukocytes in Cerebral spinal fluid | LOINC | TRUE | % | 0.904 | 68,730 |
| 649285 | Lysozyme [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.897 | 0 |
| 3032360 | Lymphocytes+Monocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.897 | 0 |
| 3046553 | Variant lymphocytes [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 0.895 | 4,030 |
| 3003467 | Lymphocytes [#/volume] in Body fluid | LOINC | TRUE | 10*9/L | 0.892 | 2,008,570 |
| 43055371 | Lymphocytes/Leukocytes [Pure number fraction] in Blood by Automated count | LOINC | TRUE |  | 0.889 | 1,670 |
| 3022521 | Erythrocyte sedimentation rate [Velocity] in Red Blood Cells by Wintrobe method | LOINC | TRUE | mm/h | 0.886 | 131,710 |
| 3000060 | B lymphocytes [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.885 | 412,020 |
| 1091665 | Lymphocytes [#/volume] in Specimen | LOINC | TRUE | 10*9/L | 0.885 | 0 |
| 3031759 | Lymphoblasts/Leukocytes in Blood | LOINC | TRUE | % | 0.883 | 0 |
| 3032946 | Lymphoblasts [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.881 | 0 |
| 3031729 | Lymphocytes Immunoblastic [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.880 | 0 |
| 646085 | Lysozyme [Measurement] in Urine | LOINC | FALSE |  | 0.879 | 0 |
| 3031368 | Variant lymphocytes/Leukocytes in Blood by Automated count | LOINC | TRUE | % | 0.879 | 287,160 |
| 3053157 | Plasma cells/Leukocytes in Cerebral spinal fluid | LOINC | TRUE | % | 0.875 | 0 |
| 3036663 | Lymphocytes/Leukocytes in Cerebral spinal fluid by Manual count | LOINC | TRUE | % | 0.874 | 2,620,500 |
| 3028502 | Macrophages/Leukocytes in Cerebral spinal fluid | LOINC | TRUE | % | 0.873 | 8,950 |
| 3033306 | Mononuclear cells/Leukocytes in Cerebral spinal fluid | LOINC | TRUE | % | 0.871 | 85,270 |
| 3037577 | Monocytes/Leukocytes in Cerebral spinal fluid | LOINC | TRUE | % | 0.869 | 68,730 |
| 3013942 | Lymphocytes/Leukocytes in Synovial fluid by Automated count | LOINC | TRUE | % | 0.869 | 11,050 |
| 3019087 | Lysozyme [Mass/time] in 24 hour Urine | LOINC | TRUE | ug/(24.h) | 0.867 | 0 |
| 3026710 | Lymphocytes [#/volume] in Blood by Flow cytometry (FC) | LOINC | TRUE | 10*6/L | 0.866 | 14,860 |
| 3018562 | Neutrophils/Leukocytes in Cerebral spinal fluid | LOINC | TRUE | % | 0.866 | 68,730 |
| 46235371 | Lysozyme [Moles/volume] in 24 hour Urine | LOINC | TRUE | umol/L | 0.864 | 0 |
| 3012683 | Lysozyme [Mass/volume] in Body fluid | LOINC | TRUE | kg/L | 0.864 | 1,040 |
| 3028920 | Lymphocytes Immunoblastic [#/volume] in Blood by Manual count | LOINC | TRUE | 10*9/L | 0.861 | 0 |
| 3028895 | Lymphoblasts/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.860 | 1,750 |
| 40761510 | Other cells/Leukocytes in Blood by Automated count | LOINC | TRUE | % | 0.858 | 4,060 |
| 3034226 | Lambda lymphocytes/Lymphocytes in Blood | LOINC | TRUE | % | 0.857 | 11,540 |
| 3015233 | Abnormal lymphocytes/Leukocytes in Blood | LOINC | TRUE | % | 0.855 | 5,924,150 |
| 3004560 | Lymphocytes [#/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*9/L | 0.853 | 108,590 |
| 3007357 | Lymphoma cells/Leukocytes in Blood | LOINC | TRUE | % | 0.852 | 0 |
| 3028079 | Lymphocytes/Leukocytes in Body fluid | LOINC | TRUE | % | 0.849 | 1,809,660 |
| 3017057 | Lymphocytes+Monocytes/Leukocytes in Blood | LOINC | TRUE | % | 0.840 | 3,530 |
| 4272950 | Sedimentation rate, Westergren | SNOMED | TRUE |  | 0.830 | 0 |
| 40759159 | Lysozyme [Units] in 24 hour Urine | LOINC | TRUE | /(24.h) | 0.827 | 0 |
| 4193912 | Lysozyme measurement, urine | SNOMED | TRUE |  | 0.824 | 0 |
| 42528622 | Erythrocyte sedimentation rate [Velocity] in Red Blood Cells by Photometric method | LOINC | TRUE | mm/h | 0.822 | 74,820 |
| 3031745 | Lymphocytes Plasmacytoid/Leukocytes in Blood | LOINC | TRUE | % | 0.820 | 20,370 |
| 3013498 | Variant lymphocytes/Leukocytes in Blood | LOINC | TRUE | % | 0.818 | 7,261,480 |
| 3008278 | IgA [Mass/volume] in Cerebral spinal fluid | LOINC | TRUE | mg/L | 0.817 | 2,310 |
| 3019473 | Protein [Mass/volume] in Cerebral spinal fluid | LOINC | TRUE | mg/L | 0.811 | 750,640 |
| 3024862 | Lysine [Mass/volume] in Cerebral spinal fluid | LOINC | TRUE | mg/L | 0.798 | 0 |
| 3042382 | Hyaluronate [Mass/volume] in Pleural fluid | LOINC | TRUE | ug/L | 0.798 | 0 |
| 1617210 | Lysozyme IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.797 | 0 |
| 3003434 | Protein [Mass/volume] in Pleural fluid | LOINC | TRUE | g/L | 0.795 | 140,500 |
| 4212065 | Erythrocyte sedimentation rate measurement | SNOMED | TRUE |  | 0.792 | 9,435,020 |
| 3015401 | Amylase [Enzymatic activity/volume] in Pleural fluid | LOINC | TRUE | U/L | 0.786 | 49,570 |
| 3007368 | IgG [Mass/volume] in Cerebral spinal fluid | LOINC | TRUE | mg/L | 0.786 | 25,880 |
| 3005184 | Globulin [Mass/volume] in Cerebral spinal fluid | LOINC | TRUE | g/L | 0.783 | 0 |
| 3006706 | IgM [Mass/volume] in Cerebral spinal fluid | LOINC | TRUE | mg/L | 0.781 | 1,390 |
| 3048752 | Lipase [Enzymatic activity/volume] in Pleural fluid | LOINC | TRUE | U/L | 0.772 | 1,500 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1047 | b-la | mm/h | mm/h | 1479880 | 333692 | 98% | name+unit+values | 0.01 | [2, 4, 5, 7, 9, 12, 17, 25, 38] | AF[0.41,27.16] AM[0.42,20.26] MF[0.86,16.21] MM[0.9,14.58] | N[323495];A[205793];AA[63];H[83286];HH[7] | B -Lasko | Blood |  | Erythrocyte sedimentation rate by Westergren method |
| 1048 | b-la |  |  | 24062 | 17356 | 2% | name | 100 |  | AF[0.35,24.71] AM[0.56,16.7] MF[0.44,17.78] MM[0.57,14.6] | N[1296];A[1640];L[56];H[83] | B -Lasko | Blood |  | Erythrocyte sedimentation rate by Westergren method |
| 1049 | b-lap | mm/h | mm/h | 2727 | 2271 | 100% | name+unit+values | 0 | [2, 3, 5, 5, 7, 8, 10, 15, 23] | AF[,20] AM[,20] MF[,20] | H[234] |  | Blood |  | Erythrocyte sedimentation rate by Westergren method |
| 1050 | b-ly | % | % | 21101 | 13564 | 2% | name+unit+values | 0 | [18, 22.5, 25.8, 28, 30.5, 33, 35.4, 38.5, 43] | AF[20,45] AM[20,44.99] MF[20.91,45] MM[22.5,48.33] | N[2293];A[776];L[2072];H[1395] | B -Lymfosyytit | Blood |  | Lymphocytes/Leukocytes in Blood by Automated count |
| 1051 | b-ly | e9/l | e9/l | 1202579 | 187252 | 98% | name+unit+values | 0 | [0.86, 1.12, 1.34, 1.53, 1.71, 1.92, 2.16, 2.46, 2.94] | AF[1.25,3.72] AM[1.25,3.71] MF[1.24,3.8] MM[1.26,3.71] | N[309724];A[194368];L[125236];H[18208] | B -Lymfosyytit | Blood |  | Lymphocytes [#/volume] in Blood by Automated count |
| 1052 | b-ly |  |  | 8761 | 4062 | 1% | name | 100 |  | AF[1.49,4.19] AM[1.37,3.94] MF[1.21,3.68] | N[1317];A[1078];L[107] | B -Lymfosyytit | Blood |  | Lymphocytes [#/volume] in Blood by Automated count |
| 1053 | b-lym | % | % | 2560 | 1108 | 51% | name+unit+values | 0 | [16, 20, 23, 26, 29, 32, 36, 40, 46] | AF[20,45] AM[20,45] MF[20,45] | A[807] |  | Blood |  | Lymphocytes/Leukocytes in Blood by Automated count |
| 1054 | b-lym | e9/l | e9/l | 2469 | 1034 | 49% | name+unit+values | 0 | [0.98, 1.21, 1.42, 1.61, 1.82, 2.05, 2.32, 2.66, 3.24] | AF[1.3,3.6] AM[1.3,3.6] MF[1.3,3.6] | A[767] |  | Blood |  | Lymphocytes [#/volume] in Blood by Automated count |
| 1055 | b-lyp | % | % | 175 | 153 | 100% | name+unit+values | 0 | [17, 22, 26, 29, 33, 36, 39, 42, 46] |  | L[18];H[22] |  | Blood |  | Lymphocytes/Leukocytes in Blood by Automated count |
| 1056 | l-ly | % | % | 146733 | 33039 | 95% | name+unit+values | 0 | [12.6, 18, 22, 25, 28, 31, 34.5, 38.5, 45] | AF[18.5,48.96] AM[18.28,48.45] MF[19.44,46.78] MM[20.02,50.76] | N[10520];A[38220];L[1136];H[1515];HH[78] |  | Leukocyte |  | Lymphocytes/Leukocytes in Blood |
| 1057 | l-ly | e9/l | e9/l | 2847 | 1081 | 2% | name+unit+values | 0 | [1.1, 1.3, 1.5, 1.7, 1.83, 2, 2.2, 2.5, 2.9] | AF[1.2,3.5] AM[1.2,3.5] | A[489] |  | Leukocyte |  | Lymphocytes [#/volume] in Blood |
| 1058 | l-ly |  |  | 4314 | 2029 | 3% | name | 100 |  | AF[17.91,51.75] AM[17.92,51.8] MF[18,52] | N[150];A[913];L[6] |  | Leukocyte |  | Lymphocytes [#/volume] in Blood |
| 1059 | l-lym | % | % | 178 | 152 | 100% | name+unit+values | 0 | [18.4, 23, 26.1, 29, 30, 33, 35, 40, 44] | AF[20,40] AM[20,40] | N[19];A[14];L[15];H[13] |  | Leukocyte |  | Lymphocytes/Leukocytes in Blood |
| 1060 | l-lyp | % | % | 88 | 72 | 100% | name+unit+values | 0 | [17.3, 21, 24.9, 28.2, 31.6, 34, 37, 39.1, 42.9] |  | L[14];H[7] |  | Leukocyte |  | Lymphocytes/Leukocytes in Blood |
| 1061 | li-ly | % | % | 341 | 209 | 60% | name+unit+values | 0 | [6, 11, 19, 29, 45, 63, 73, 86, 91] |  |  |  | Cerebrospinal fluid |  | Lymphocytes/Leukocytes in Cerebral spinal fluid |
| 1062 | li-ly |  |  | 224 | 212 | 40% | name | 100 |  |  |  |  | Cerebrospinal fluid |  | Lymphocytes/Leukocytes in Cerebral spinal fluid |
| 1063 | li-lzm | mg/l | mg/l | 165 | 155 | 82% | name+unit+values | 0.61 | [0.02, 0.02, 0.03, 0.03, 0.04, 0.04, 0.05, 0.06, 0.1] |  | A[16] | Li-Lysotsyymi | Cerebrospinal fluid |  | Lysozyme [Mass/volume] in Cerebral spinal fluid |
| 1064 | li-lzm |  |  | 37 | 36 | 18% | name | 100 |  |  |  | Li-Lysotsyymi | Cerebrospinal fluid |  | Lysozyme [Mass/volume] in Cerebral spinal fluid |
| 1065 | pf-lzm | mg/l | mg/l | 387 | 334 | 93% | name+unit+values | 0.52 | [1.1, 1.4, 2.1, 7, 9.8, 11.2, 13, 16, 20.1] |  | N[33] | Pf-Lysotsyymi | Pleural fluid |  | Lysozyme [Mass/volume] in Pleural fluid |
| 1066 | pf-lzm |  |  | 31 | 29 | 7% | name | 100 |  |  |  | Pf-Lysotsyymi | Pleural fluid |  | Lysozyme [Mass/volume] in Pleural fluid |
| 1067 | s-lzm | mg/l | mg/l | 27437 | 12861 | 99% | name+unit+values | 0.02 | [1.9, 8.3, 10, 11.3, 12.6, 14, 15, 17, 20] | AF[0.26,10.39] AM[0.26,10.33] MF[0.22,9.97] MM[0.32,9.38] | N[1729];A[11287];H[4759] | S -Lysotsyymi | Serum |  | Lysozyme [Mass/volume] in Serum or Plasma |
| 1068 | s-lzm |  |  | 336 | 286 | 1% | name | 100 |  | AF[0.03,11.66] AM[0.17,10.67] | A[126];H[59] | S -Lysotsyymi | Serum |  | Lysozyme [Mass/volume] in Serum or Plasma |
| 1069 | u-lzm | mg/l | mg/l | 17 | 17 | 100% | name+unit | 0 |  |  |  | U -Lysotsyymi | Urine |  | Lysozyme [Mass/volume] in Urine |

