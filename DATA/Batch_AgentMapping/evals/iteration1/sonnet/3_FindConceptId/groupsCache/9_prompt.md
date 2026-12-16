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
Here is group 9.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3006315 | Basophils [#/volume] in Blood | LOINC | TRUE | 10*9/L | 1.000 | 252,239,060 |
| 3013115 | Eosinophils [#/volume] in Blood | LOINC | TRUE | 10*9/L | 1.000 | 255,264,390 |
| 3013869 | Basophils/Leukocytes in Blood by Automated count | LOINC | TRUE | % | 1.000 | 164,852,120 |
| 3008342 | Neutrophils/Leukocytes in Blood by Automated count | LOINC | TRUE | % | 1.000 | 142,440,150 |
| 3010457 | Eosinophils/Leukocytes in Blood by Automated count | LOINC | TRUE | % | 1.000 | 169,163,810 |
| 3019198 | Lymphocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 1.000 | 267,765,170 |
| 3002030 | Lymphocytes/Leukocytes in Blood | LOINC | TRUE | % | 1.000 | 280,827,340 |
| 3037511 | Lymphocytes/Leukocytes in Blood by Automated count | LOINC | TRUE | % | 1.000 | 184,384,600 |
| 3001604 | Monocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 1.000 | 263,055,230 |
| 3019069 | Monocytes/Leukocytes in Blood | LOINC | TRUE | % | 1.000 | 276,690,310 |
| 3011948 | Monocytes/Leukocytes in Blood by Automated count | LOINC | TRUE | % | 1.000 | 162,710,420 |
| 3017732 | Neutrophils [#/volume] in Blood | LOINC | TRUE | 10*9/L | 1.000 | 278,180,760 |
| 3018010 | Neutrophils/Leukocytes in Blood | LOINC | TRUE | % | 1.000 | 282,512,310 |
| 3015956 | Eosinophils/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.946 | 4,637,190 |
| 3009797 | Basophils/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.941 | 16,728,500 |
| 3016901 | Lambda lymphocytes [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.936 | 0 |
| 3022407 | Monocytes/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.934 | 9,813,340 |
| 3027368 | Neutrophils/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.925 | 1,878,280 |
| 3013429 | Basophils [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 0.921 | 140,363,950 |
| 3028615 | Eosinophils [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 0.917 | 153,493,630 |
| 3020416 | Erythrocytes [#/volume] in Blood by Automated count | LOINC | TRUE | 10*12/L | 0.917 | 220,404,730 |
| 3033575 | Monocytes [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 0.915 | 137,788,160 |
| 3009932 | Eosinophils [#/volume] in Blood by Manual count | LOINC | TRUE | 10*9/L | 0.914 | 1,283,810 |
| 3033622 | Lymphocytes/Leukocytes in Specimen by Automated count | LOINC | TRUE | % | 0.914 | 353,140 |
| 43055372 | Eosinophils/Leukocytes [Pure number fraction] in Blood by Automated count | LOINC | TRUE |  | 0.913 | 1,670 |
| 3038058 | Lymphocytes/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.911 | 5,701,050 |
| 3011185 | Granulocytes/Leukocytes in Blood by Automated count | LOINC | TRUE | % | 0.910 | 19,828,660 |
| 3027651 | Basophils [#/volume] in Blood by Manual count | LOINC | TRUE | 10*9/L | 0.909 | 5,629,740 |
| 3013650 | Neutrophils [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 0.906 | 143,776,910 |
| 43055373 | Basophils/Leukocytes [Pure number fraction] in Blood by Automated count | LOINC | TRUE |  | 0.906 | 2,740 |
| 3039367 | Monocytes+Macrophages/Leukocytes in Blood | LOINC | TRUE | % | 0.904 | 0 |
| 3030548 | Basophils [#/volume] in Body fluid | LOINC | TRUE | 10*9/L | 0.903 | 1,330,220 |
| 3004327 | Lymphocytes [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 0.903 | 158,057,640 |
| 3034107 | Monocytes [#/volume] in Blood by Manual count | LOINC | TRUE | 10*9/L | 0.901 | 2,504,440 |
| 3032360 | Lymphocytes+Monocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.897 | 0 |
| 43055370 | Monocytes/Leukocytes [Pure number fraction] in Blood by Automated count | LOINC | TRUE |  | 0.894 | 1,670 |
| 43055369 | Neutrophils/Leukocytes [Pure number fraction] in Blood by Automated count | LOINC | TRUE |  | 0.893 | 5,500 |
| 3032084 | Eosinophils [#/volume] in Body fluid | LOINC | TRUE | 10*9/L | 0.892 | 1,335,220 |
| 3003467 | Lymphocytes [#/volume] in Body fluid | LOINC | TRUE | 10*9/L | 0.892 | 2,008,570 |
| 3003215 | Lymphocytes [#/volume] in Blood by Manual count | LOINC | TRUE | 10*9/L | 0.890 | 1,990,990 |
| 43055371 | Lymphocytes/Leukocytes [Pure number fraction] in Blood by Automated count | LOINC | TRUE |  | 0.889 | 1,670 |
| 3038104 | Monocytes/Leukocytes in Body fluid | LOINC | TRUE | % | 0.888 | 2,797,130 |
| 3032917 | Immature eosinophils [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.887 | 0 |
| 3031141 | Monocytes [#/volume] in Body fluid | LOINC | TRUE | 10*9/L | 0.887 | 1,329,820 |
| 3004809 | Band form neutrophils/Leukocytes in Blood | LOINC | TRUE | % | 0.886 | 19,107,730 |
| 3017501 | Neutrophils [#/volume] in Blood by Manual count | LOINC | TRUE | 10*9/L | 0.886 | 3,885,950 |
| 3000060 | B lymphocytes [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.885 | 412,020 |
| 1091665 | Lymphocytes [#/volume] in Specimen | LOINC | TRUE | 10*9/L | 0.885 | 0 |
| 3031781 | Immature monocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.884 | 0 |
| 3015586 | Segmented neutrophils [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.884 | 18,074,310 |
| 3007238 | Nucleated erythrocytes [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 0.883 | 20,005,040 |
| 43055367 | Eosinophils/Leukocytes [Pure number fraction] in Blood by Manual count | LOINC | TRUE |  | 0.883 | 2,520 |
| 3031759 | Lymphoblasts/Leukocytes in Blood | LOINC | TRUE | % | 0.883 | 0 |
| 44787042 | Monocytes [#/volume] in Cord blood | LOINC | TRUE | 10*9/L | 0.881 | 0 |
| 3024574 | Basophils/Leukocytes in Specimen by Manual count | LOINC | TRUE | % | 0.881 | 1,900 |
| 3032946 | Lymphoblasts [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.881 | 0 |
| 3031729 | Lymphocytes Immunoblastic [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.880 | 0 |
| 44787049 | Basophils [#/volume] in Cord blood | LOINC | TRUE | 10*9/L | 0.880 | 0 |
| 42528762 | Erythrocytes [#/volume] in Bone marrow by Automated count | LOINC | TRUE | 10*12/L | 0.879 | 0 |
| 3031368 | Variant lymphocytes/Leukocytes in Blood by Automated count | LOINC | TRUE | % | 0.879 | 287,160 |
| 3013084 | Monocytes Abnormal/Leukocytes in Blood | LOINC | TRUE | % | 0.879 | 0 |
| 3046321 | Neutrophils [#/volume] in Body fluid | LOINC | TRUE | 10*9/L | 0.878 | 1,329,480 |
| 3035933 | Granulocytes/Leukocytes in Blood | LOINC | TRUE | % | 0.878 | 1,185,480 |
| 3012608 | Segmented neutrophils/Leukocytes in Blood by Automated count | LOINC | TRUE | % | 0.876 | 7,427,620 |
| 3035715 | Granulocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.876 | 2,932,900 |
| 1092234 | Monocytes [#/volume] in Blood by Flow cytometry (FC) | LOINC | TRUE | 10*9/L | 0.874 | 0 |
| 3013149 | Basophils+Eosinophils+Monocytes/Leukocytes in Blood by Automated count | LOINC | TRUE | % | 0.872 | 55,060 |
| 44787047 | Eosinophils [#/volume] in Cord blood | LOINC | TRUE | 10*9/L | 0.871 | 0 |
| 3030905 | Polymorphonuclear cells [#/volume] in Blood | LOINC | FALSE |  | 0.871 | 474,580 |
| 3014502 | Neutrophils/Leukocytes in Body fluid | LOINC | TRUE | % | 0.869 | 2,658,390 |
| 43055368 | Basophils/Leukocytes [Pure number fraction] in Blood by Manual count | LOINC | TRUE |  | 0.869 | 0 |
| 3013942 | Lymphocytes/Leukocytes in Synovial fluid by Automated count | LOINC | TRUE | % | 0.869 | 11,050 |
| 3022231 | Eosinophils/Leukocytes in Body fluid by Manual count | LOINC | TRUE | % | 0.866 | 80,500 |
| 3008839 | Basophils/Leukocytes in Body fluid by Manual count | LOINC | TRUE | % | 0.866 | 17,330 |
| 3026260 | Monocytes Abnormal [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.865 | 7,850 |
| 43055365 | Monocytes/Leukocytes [Pure number fraction] in Blood by Manual count | LOINC | TRUE |  | 0.863 | 0 |
| 3017354 | Segmented neutrophils/Leukocytes in Blood | LOINC | TRUE | % | 0.862 | 18,073,290 |
| 3004411 | Monocytes/Leukocytes in Body fluid by Manual count | LOINC | TRUE | % | 0.862 | 79,190 |
| 3010813 | Leukocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.861 | 375,926,800 |
| 3028895 | Lymphoblasts/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.860 | 1,750 |
| 3032890 | Immature basophils [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.860 | 0 |
| 3019402 | Monocytes Abnormal/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.859 | 0 |
| 40761510 | Other cells/Leukocytes in Blood by Automated count | LOINC | TRUE | % | 0.858 | 4,060 |
| 3031805 | Promonocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.858 | 66,730 |
| 3005176 | Neutrophils [#/volume] in Urine | LOINC | TRUE | 10*6/L | 0.857 | 0 |
| 43055364 | Neutrophils/Leukocytes [Pure number fraction] in Blood by Manual count | LOINC | TRUE |  | 0.857 | 0 |
| 3034226 | Lambda lymphocytes/Lymphocytes in Blood | LOINC | TRUE | % | 0.857 | 11,540 |
| 3015233 | Abnormal lymphocytes/Leukocytes in Blood | LOINC | TRUE | % | 0.855 | 5,924,150 |
| 3007357 | Lymphoma cells/Leukocytes in Blood | LOINC | TRUE | % | 0.852 | 0 |
| 3003159 | Erythrocytes [#/volume] in Body fluid by Automated count | LOINC | TRUE | 10*9/L | 0.852 | 80,110 |
| 40763528 | Reticulocytes [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 0.852 | 300,590 |
| 3006504 | Eosinophils/Leukocytes in Blood | LOINC | TRUE | % | 0.851 | 267,035,210 |
| 3035768 | Promonocytes/Leukocytes in Blood | LOINC | TRUE | % | 0.850 | 191,190 |
| 3028079 | Lymphocytes/Leukocytes in Body fluid | LOINC | TRUE | % | 0.849 | 1,809,660 |
| 3020688 | Eosinophils/Leukocytes in Sputum by Manual count | LOINC | TRUE | % | 0.849 | 2,130 |
| 3009864 | Neutrophils.hypersegmented/Leukocytes in Blood | LOINC | TRUE | % | 0.848 | 220,180 |
| 40765001 | Erythrocytes [#/volume] in Blood from Fetus by Automated count | LOINC | TRUE | 10*15/L | 0.848 | 5,240 |
| 3018199 | Band form neutrophils [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.848 | 5,898,250 |
| 3038720 | Eosinophils [#/volume] in Body fluid by Manual count | LOINC | TRUE | 10*9/L | 0.847 | 25,700 |
| 3041717 | Basophils [#/volume] in Body fluid by Manual count | LOINC | TRUE | 10*9/L | 0.846 | 211,920 |
| 3030902 | Basophils [#/volume] in Pleural fluid | LOINC | TRUE | 10*9/L | 0.846 | 0 |
| 40768825 | Basophils [#/volume] in Blood from Fetus by Manual count | LOINC | TRUE | 10*9/L | 0.845 | 0 |
| 3017057 | Lymphocytes+Monocytes/Leukocytes in Blood | LOINC | TRUE | % | 0.840 | 3,530 |
| 3031793 | Immature monocytes/Leukocytes in Blood | LOINC | TRUE | % | 0.838 | 0 |
| 3032072 | Eosinophils [#/volume] in Pleural fluid | LOINC | TRUE | 10*9/L | 0.836 | 1,110 |
| 3026844 | Monocytes+Macrophages/Leukocytes in Specimen by Manual count | LOINC | TRUE | % | 0.836 | 1,550 |
| 3043107 | Immature eosinophils [#/volume] in Blood by Manual count | LOINC | TRUE | 10*9/L | 0.836 | 0 |
| 3040005 | Erythroid cells [#/volume] in Blood or Marrow | LOINC | TRUE | 10*9/L | 0.836 | 0 |
| 3027017 | Erythrocytes [#/volume] in Blood by Manual count | LOINC | TRUE | 10*12/L | 0.833 | 83,150 |
| 40765009 | Nucleated erythrocytes [#/volume] in Blood from Fetus by Automated count | LOINC | TRUE | 10*9/L | 0.833 | 0 |
| 3026514 | Neutrophils/Leukocytes in Sputum | LOINC | TRUE | % | 0.832 | 36,630 |
| 3027359 | Monocytes/Leukocytes in Urine | LOINC | TRUE | % | 0.831 | 0 |
| 3020775 | Erythrocytes [#/volume] in Pleural fluid by Automated count | LOINC | TRUE | 10*9/L | 0.829 | 17,540 |
| 3017161 | Band form neutrophils/Leukocytes in Body fluid | LOINC | TRUE | % | 0.824 | 614,200 |
| 3964927 | Monocytes/Leukocytes in Blood by Flow cytometry (FC) | LOINC | TRUE | % | 0.823 | 0 |
| 3031745 | Lymphocytes Plasmacytoid/Leukocytes in Blood | LOINC | TRUE | % | 0.820 | 20,370 |
| 3013498 | Variant lymphocytes/Leukocytes in Blood | LOINC | TRUE | % | 0.818 | 7,261,480 |
| 3013166 | Neutrophils/Leukocytes in Synovial fluid | LOINC | TRUE | % | 0.810 | 20,710 |
| 3030523 | Basophils.band form/Leukocytes in Bone marrow | LOINC | TRUE | % | 0.808 | 0 |
| 3042527 | Neutrophils.immature/Leukocytes in Blood | LOINC | TRUE | % | 0.804 | 5,527,820 |
| 3025887 | Neutrophils.hypersegmented/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.800 | 5,010 |
| 3022005 | Segmented neutrophils/Leukocytes in Body fluid | LOINC | TRUE | % | 0.798 | 680,130 |
| 3028108 | Segmented neutrophils/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.776 | 10,781,090 |
| 1091122 | Band form neutrophils [Presence] in Blood | LOINC | TRUE |  | 0.774 | 0 |
| 3035839 | Band form neutrophils/Leukocytes in Blood by Automated count | LOINC | TRUE | % | 0.768 | 325,230 |
| 3042845 | Band form neutrophils/Leukocytes in Synovial fluid | LOINC | TRUE | % | 0.756 | 0 |
| 3007591 | Band form neutrophils/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.752 | 6,906,650 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 145 | b-eosinofiilit,absoluuttiset | e9/l | e9/l | 22 | 9 | 100% | name+unit | 0 |  |  |  |  | Blood |  | Eosinophils [#/volume] in Blood |
| 146 | b-erytroblastit,absoluuttiset,automaattidiffi |  |  | 525 | 424 | 5% | name+values | 50.48 | [0, 0, 0, 0, 0, 0, 0, 0, 0] |  | N[182] |  | Blood |  | Erythroblasts [#/volume] in Blood by Automated count |
| 147 | b-monosyytit,absoluuttiset | e9/l | e9/l | 11 | 10 | 35% | name+unit | 18.18 |  |  |  |  | Blood |  | Monocytes [#/volume] in Blood |
| 148 | b-monosyytit,absoluuttiset |  |  | 10 | 7 | 32% | name | 100 |  |  | N[10] |  | Blood |  | Monocytes [#/volume] in Blood |
| 149 | b-neutrofiilitabsoluuttinenarvo | e9/l | e9/l | 204 | 121 | 100% | name+unit+values | 0 | [2.1, 2.61, 3.07, 3.42, 3.9, 4.35, 4.97, 5.87, 8.06] |  | N[96];A[34] |  | Blood |  | Neutrophils [#/volume] in Blood |
| 150 | basofiilit,absol.arvot | e9/l | e9/l | 28314 | 9691 | 93% | name+unit+values | 0 | [0.02, 0.02, 0.03, 0.04, 0.04, 0.05, 0.05, 0.06, 0.08] | AF[0.01,0.09] AM[0.01,0.09] MM[0,0.1] | N[25325];A[279];L[362];H[1147] |  |  |  | Basophils [#/volume] in Blood |
| 151 | basofiilit,absol.arvot |  |  | 2070 | 807 | 7% | name | 100 |  | AF[0.01,0.09] AM[0.01,0.09] | N[20] |  |  |  | Basophils [#/volume] in Blood |
| 152 | basofiilit,absoluuttiset | e9/l | e9/l | 148 | 99 | 94% | name+unit+values | 0 | [0.02, 0.03, 0.03, 0.04, 0.04, 0.05, 0.05, 0.06, 0.08] |  |  |  |  |  | Basophils [#/volume] in Blood |
| 153 | eosinofiilit,absol.arvot | e9/l | e9/l | 28914 | 9984 | 93% | name+unit+values | 0 | [0.03, 0.06, 0.09, 0.12, 0.15, 0.18, 0.22, 0.28, 0.39] | AF[0.01,0.45] AM[0.01,0.45] MM[0,0.32] | N[24341];A[610];L[1112];H[1718] |  |  |  | Eosinophils [#/volume] in Blood |
| 154 | eosinofiilit,absol.arvot |  |  | 2060 | 805 | 7% | name | 100 |  | AF[0.01,0.45] AM[0.01,0.45] | N[20] |  |  |  | Eosinophils [#/volume] in Blood |
| 155 | l-basofiilit,automaatio | % | % | 15896 | 5750 | 98% | name+unit+values | 0 | [0, 0, 0, 1, 1, 1, 1, 1, 1] | AF[0,1] AM[0,1] MF[0,1] MM[0,1] | N[495];A[2206];H[124] |  | Leukocyte |  | Basophils/Leukocytes in Blood by Automated count |
| 156 | l-basofiilit,automaatio |  |  | 263 | 222 | 2% | name+values | 1.9 | [0, 0, 0, 1, 1, 1, 1, 1, 1] | AF[0,1] | N[227] |  | Leukocyte |  | Basophils/Leukocytes in Blood by Automated count |
| 157 | l-eosinofiilit,automaatio | % | % | 15896 | 5750 | 100% | name+unit+values | 0 | [1, 1, 2, 2, 3, 3, 4, 5, 6] | AF[1,6] AM[1,6] | N[454];A[4243];L[122];H[145] |  | Leukocyte |  | Eosinophils/Leukocytes in Blood by Automated count |
| 158 | l-lylymfosyytit,absoluuttiset/tvk | % | % | 104 | 78 | 100% | name+unit+values | 0 | [21, 25, 27, 29, 31, 33, 36, 40, 43] | AF[20,45] AM[20,45] | N[93];A[11] |  | Leukocyte |  | Lymphocytes/Leukocytes in Blood by Automated count |
| 159 | l-lymfosyytit,absoluuttiset | % | % | 20 | 11 | 100% | name+unit | 0 |  |  |  |  | Leukocyte |  | Lymphocytes/Leukocytes in Blood |
| 160 | l-lymfosyytit,automaatio | % | % | 27348 | 10057 | 100% | name+unit+values | 0 | [15, 20, 24, 27, 29, 32, 35, 39, 44] | AF[20,45] AM[20,45] MF[20,45] | N[3954];A[7488];L[89];H[39] |  | Leukocyte |  | Lymphocytes/Leukocytes in Blood by Automated count |
| 161 | l-lymfosyytit,automaatio |  |  | 24 | 19 | 0% | name | 100 |  | AF[20,45] | N[7] |  | Leukocyte |  | Lymphocytes/Leukocytes in Blood by Automated count |
| 162 | l-monosyytit,absoluuttiset | % | % | 21 | 12 | 100% | name+unit | 0 |  |  |  |  | Leukocyte |  | Monocytes/Leukocytes in Blood |
| 163 | l-monosyytit,automaatio | % | % | 27343 | 10057 | 99% | name+unit+values | 0 | [6, 7, 7, 8, 9, 9, 10, 11, 13] | AF[1,11] AM[1,11] MF[1,11] | N[4148];A[5265];H[159] |  | Leukocyte |  | Monocytes/Leukocytes in Blood by Automated count |
| 164 | l-monosyytit,automaatio |  |  | 283 | 238 | 1% | name+values | 8.48 | [6, 7, 7, 8, 8, 9, 10, 11, 13] | AF[1,11] AM[1,11] | N[213];H[54] |  | Leukocyte |  | Monocytes/Leukocytes in Blood by Automated count |
| 165 | l-neutneutrofiilit,absoluuttiset/tvk | % | % | 104 | 78 | 100% | name+unit+values | 0 | [44, 46, 49, 54, 57, 58, 61, 64, 67] | AF[41,81] AM[41,81] |  |  | Leukocyte |  | Neutrophils/Leukocytes in Blood by Automated count |
| 166 | l-neutrofiilit,absoluuttiset | % | % | 20 | 11 | 100% | name+unit | 0 |  |  |  |  | Leukocyte |  | Neutrophils/Leukocytes in Blood |
| 167 | l-neutrofiilit,automaatio | % | % | 27346 | 10057 | 99% | name+unit+values | 0 | [41, 47, 51, 54, 57, 60, 63, 67, 73] | AF[41,81] AM[41,81] MF[41,81] | N[4204];A[3259];L[41];H[13] |  | Leukocyte |  | Neutrophils/Leukocytes in Blood by Automated count |
| 168 | l-neutrofiilit,automaatio |  |  | 321 | 264 | 1% | name+values | 19 | [44, 49, 54, 57, 61, 64, 67, 71, 76] | AF[41,81] AM[41,81] | N[239];L[19];H[9] |  | Leukocyte |  | Neutrophils/Leukocytes in Blood by Automated count |
| 169 | l-neutrofiilit,liuskatumaiset | % | % | 5173 | 1725 | 98% | name+unit+values | 0 | [19, 36, 45, 52, 59, 65, 71, 77, 84] | AF[41,81] AM[41,81] | N[2887];A[1937];L[45];H[27] |  | Leukocyte |  | Neutrophils.segmented/Leukocytes in Blood |
| 170 | l-neutrofiilit,liuskatumaiset |  |  | 113 | 81 | 2% | name | 44.25 |  | AF[41,81] AM[41,81] | N[43];A[29] |  | Leukocyte |  | Neutrophils.segmented/Leukocytes in Blood |
| 171 | l-neutrofiilit,sauvatumaiset | % | % | 5094 | 1711 | 99% | name+unit+values | 0 | [0, 0, 0, 0, 1, 1, 1, 2, 5] | AF[0,5] AM[0,5] | N[4190];A[436] |  | Leukocyte |  | Neutrophils.band form/Leukocytes in Blood |
| 172 | l-neutrofiilit,sauvatumaiset |  |  | 69 | 57 | 1% | name | 11.59 |  | AF[0,5] |  |  | Leukocyte |  | Neutrophils.band form/Leukocytes in Blood |
| 173 | lymfosyytit,absol.arvot | e9/l | e9/l | 30936 | 10117 | 99% | name+unit+values | 0 | [0.84, 1.12, 1.35, 1.54, 1.74, 1.95, 2.2, 2.53, 3.06] | AF[1.2,3.5] AM[1.2,3.5] MM[1.03,4.37] | N[21096];A[1229];L[6157];H[1437] |  |  |  | Lymphocytes [#/volume] in Blood |
| 174 | lymfosyytit,absol.arvot |  |  | 212 | 161 | 1% | name | 100 |  |  |  |  |  |  | Lymphocytes [#/volume] in Blood |
| 175 | lymfosyytit,absoluuttiset | e9/l | e9/l | 152 | 101 | 94% | name+unit+values | 0 | [1.05, 1.26, 1.42, 1.61, 1.74, 1.89, 2.06, 2.21, 2.5] |  | N[115];A[37] |  |  |  | Lymphocytes [#/volume] in Blood |
| 176 | lymfosyytit,absoluuttiset |  |  | 10 | 9 | 6% | name | 0 |  |  |  |  |  |  | Lymphocytes [#/volume] in Blood |
| 177 | monosyytit,absol.arvot | e9/l | e9/l | 27352 | 9105 | 93% | name+unit+values | 0 | [0.35, 0.42, 0.48, 0.53, 0.58, 0.63, 0.7, 0.79, 0.93] | AF[0.2,0.8] AM[0.2,0.8] MM[0.03,0.54] | N[20729];A[694];L[417];H[4476] |  |  |  | Monocytes [#/volume] in Blood |
| 178 | monosyytit,absol.arvot |  |  | 2072 | 808 | 7% | name | 100 |  | AF[0.2,0.8] AM[0.2,0.8] | N[20] |  |  |  | Monocytes [#/volume] in Blood |
| 179 | monosyytit,absoluuttiset | e9/l | e9/l | 150 | 100 | 94% | name+unit+values | 0 | [0.26, 0.3, 0.33, 0.37, 0.41, 0.45, 0.5, 0.54, 0.61] |  | N[143];A[7] |  |  |  | Monocytes [#/volume] in Blood |
| 180 | monosyytit,absoluuttiset |  |  | 10 | 9 | 6% | name | 0 |  |  |  |  |  |  | Monocytes [#/volume] in Blood |
| 181 | monosyytitabsol.arvot | e9/l | e9/l | 1582 | 1111 | 100% | name+unit+values | 0 | [0.33, 0.38, 0.43, 0.46, 0.51, 0.55, 0.6, 0.66, 0.77] | AF[0.2,0.8] AM[0.2,0.8] | N[1449];A[133] |  |  |  | Monocytes [#/volume] in Blood |
| 182 | neutrofiilit,absol.arvot | e9/l | e9/l | 41605 | 13635 | 99% | name+unit+values | 0 | [1.97, 2.54, 2.99, 3.39, 3.82, 4.31, 4.92, 5.83, 7.41] | AF[1.6,6.2] AM[1.6,6.2] MF[1.59,7.29] MM[1.57,7.2] | N[21497];A[3585];L[1565];H[4362] |  |  |  | Neutrophils [#/volume] in Blood |
| 183 | neutrofiilit,absol.arvot |  |  | 278 | 221 | 1% | name | 100 |  | AF[1.6,6.2] AM[1.6,6.2] |  |  |  |  | Neutrophils [#/volume] in Blood |
| 184 | neutrofiilit,absoluuttiset | e9/l | e9/l | 152 | 101 | 94% | name+unit+values | 0 | [1.73, 2.17, 2.67, 3.03, 3.46, 3.84, 4.45, 5.09, 6.33] |  | N[130];A[22] |  |  |  | Neutrophils [#/volume] in Blood |
| 185 | neutrofiilit,absoluuttiset |  |  | 10 | 9 | 6% | name | 0 |  |  |  |  |  |  | Neutrophils [#/volume] in Blood |
| 186 | neutrofiilit.absol.arvot | e9/l | e9/l | 1613 | 1115 | 100% | name+unit+values | 0 | [2.07, 2.56, 2.9, 3.26, 3.58, 4, 4.47, 5.05, 6.07] | AF[1.6,6.2] AM[1.6,6.2] | N[1411];A[202] |  |  |  | Neutrophils [#/volume] in Blood |

