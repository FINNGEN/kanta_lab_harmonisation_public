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
Here is group 11.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 1091200 | Bacteria [#/volume] in Urine | LOINC | TRUE | 10*6/L | 1.000 | 0 |
| 3006315 | Basophils [#/volume] in Blood | LOINC | TRUE | 10*9/L | 1.000 | 252,239,060 |
| 3013429 | Basophils [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 1.000 | 140,363,950 |
| 3022096 | Basophils/Leukocytes in Blood | LOINC | TRUE | % | 1.000 | 262,177,290 |
| 3009797 | Basophils/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 1.000 | 16,728,500 |
| 3015956 | Eosinophils/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 1.000 | 4,637,190 |
| 3018095 | Leukocytes [#/volume] in Urine | LOINC | TRUE | 10*6/L | 1.000 | 1,687,850 |
| 3038058 | Lymphocytes/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 1.000 | 5,701,050 |
| 3022407 | Monocytes/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 1.000 | 9,813,340 |
| 3012215 | Mononuclear cells/Leukocytes in Synovial fluid | LOINC | TRUE | % | 1.000 | 8,420 |
| 3017732 | Neutrophils [#/volume] in Blood | LOINC | TRUE | 10*9/L | 1.000 | 278,180,760 |
| 3027368 | Neutrophils/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 1.000 | 1,878,280 |
| 3010457 | Eosinophils/Leukocytes in Blood by Automated count | LOINC | TRUE | % | 0.946 | 169,163,810 |
| 3013869 | Basophils/Leukocytes in Blood by Automated count | LOINC | TRUE | % | 0.941 | 164,852,120 |
| 3024574 | Basophils/Leukocytes in Specimen by Manual count | LOINC | TRUE | % | 0.938 | 1,900 |
| 3027651 | Basophils [#/volume] in Blood by Manual count | LOINC | TRUE | 10*9/L | 0.938 | 5,629,740 |
| 3011948 | Monocytes/Leukocytes in Blood by Automated count | LOINC | TRUE | % | 0.934 | 162,710,420 |
| 3008839 | Basophils/Leukocytes in Body fluid by Manual count | LOINC | TRUE | % | 0.931 | 17,330 |
| 3022231 | Eosinophils/Leukocytes in Body fluid by Manual count | LOINC | TRUE | % | 0.930 | 80,500 |
| 3004411 | Monocytes/Leukocytes in Body fluid by Manual count | LOINC | TRUE | % | 0.927 | 79,190 |
| 3008342 | Neutrophils/Leukocytes in Blood by Automated count | LOINC | TRUE | % | 0.925 | 142,440,150 |
| 43055367 | Eosinophils/Leukocytes [Pure number fraction] in Blood by Manual count | LOINC | TRUE |  | 0.925 | 2,520 |
| 3028895 | Lymphoblasts/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.922 | 1,750 |
| 3019947 | Neutrophils/Leukocytes in Body fluid by Manual count | LOINC | TRUE | % | 0.914 | 108,200 |
| 1761482 | Bacteria [#/volume] in Urine by Culture | LOINC | TRUE | 10*6/L | 0.913 | 0 |
| 3003540 | Lymphocytes/Leukocytes in Body fluid by Manual count | LOINC | TRUE | % | 0.913 | 88,370 |
| 3024557 | Granulocytes/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.913 | 1,536,140 |
| 3029315 | Leukocytes [#/volume] in Urine by Automated count | LOINC | TRUE | 10*6/L | 0.911 | 2,363,030 |
| 43055365 | Monocytes/Leukocytes [Pure number fraction] in Blood by Manual count | LOINC | TRUE |  | 0.911 | 0 |
| 3037511 | Lymphocytes/Leukocytes in Blood by Automated count | LOINC | TRUE | % | 0.911 | 184,384,600 |
| 3020688 | Eosinophils/Leukocytes in Sputum by Manual count | LOINC | TRUE | % | 0.911 | 2,130 |
| 43055368 | Basophils/Leukocytes [Pure number fraction] in Blood by Manual count | LOINC | TRUE |  | 0.910 | 0 |
| 3002521 | Monocytes/Leukocytes in Urine by Manual count | LOINC | TRUE | % | 0.909 | 0 |
| 3005489 | Leukocytes [#/volume] in Urine by Manual count | LOINC | TRUE | 10*6/L | 0.908 | 1,484,820 |
| 3010241 | Lymphoma cells/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.907 | 0 |
| 43055364 | Neutrophils/Leukocytes [Pure number fraction] in Blood by Manual count | LOINC | TRUE |  | 0.907 | 0 |
| 3016970 | Eosinophils/Leukocytes in Urine by Manual count | LOINC | TRUE | % | 0.907 | 221,780 |
| 3013650 | Neutrophils [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 0.906 | 143,776,910 |
| 3010332 | Basophils/Leukocytes in Sputum by Manual count | LOINC | TRUE | % | 0.904 | 0 |
| 3030548 | Basophils [#/volume] in Body fluid | LOINC | TRUE | 10*9/L | 0.903 | 1,330,220 |
| 3011136 | Eosinophils/Leukocytes in Bronchial specimen by Manual count | LOINC | TRUE | % | 0.900 | 7,070 |
| 43055366 | Lymphocytes/Leukocytes [Pure number fraction] in Blood by Manual count | LOINC | TRUE |  | 0.897 | 0 |
| 3046337 | Immature eosinophils/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.897 | 0 |
| 3003611 | Monocytes/Leukocytes in Synovial fluid by Manual count | LOINC | TRUE | % | 0.896 | 67,380 |
| 3005940 | Basophils/Leukocytes in Bronchial specimen by Manual count | LOINC | TRUE | % | 0.896 | 2,500 |
| 3019402 | Monocytes Abnormal/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.896 | 0 |
| 3031040 | Bacteria [#/volume] in Urine by Automated count | LOINC | TRUE | 10*6/L | 0.895 | 2,363,030 |
| 3037234 | Variant lymphocytes/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.894 | 2,936,410 |
| 3026844 | Monocytes+Macrophages/Leukocytes in Specimen by Manual count | LOINC | TRUE | % | 0.893 | 1,550 |
| 3009361 | Monocytes/Leukocytes in Synovial fluid | LOINC | TRUE | % | 0.892 | 11,070 |
| 3021753 | Lymphocytes clefted/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.892 | 0 |
| 3031004 | Mononuclear cells/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.892 | 1,488,010 |
| 3009923 | Basophils/cells in Bone marrow by Manual count | LOINC | TRUE | % | 0.891 | 8,390 |
| 40760945 | Basophils/Leukocytes in Synovial fluid by Manual count | LOINC | TRUE | % | 0.890 | 18,850 |
| 3000518 | Abnormal lymphocytes/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.890 | 49,270 |
| 3024184 | Promonocytes/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.890 | 6,080 |
| 3021302 | Basophils/Leukocytes in Body fluid | LOINC | TRUE | % | 0.889 | 1,744,760 |
| 36031714 | Neutrophils/Leukocytes in Sputum by Manual count | LOINC | TRUE | % | 0.889 | 0 |
| 3014749 | Leukocytes [#/volume] in Urine by Test strip | LOINC | TRUE | 10*6/L | 0.889 | 4,275,810 |
| 3028108 | Segmented neutrophils/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.888 | 10,781,090 |
| 3013166 | Neutrophils/Leukocytes in Synovial fluid | LOINC | TRUE | % | 0.888 | 20,710 |
| 1092217 | Leukocytes [#/area] in Urine sediment | LOINC | TRUE | /[HPF] | 0.888 | 0 |
| 3009490 | Mononuclear cells/Leukocytes in Synovial fluid by Manual count | LOINC | TRUE | % | 0.887 | 33,060 |
| 3017501 | Neutrophils [#/volume] in Blood by Manual count | LOINC | TRUE | 10*9/L | 0.886 | 3,885,950 |
| 3003215 | Lymphocytes [#/volume] in Blood by Manual count | LOINC | TRUE | 10*9/L | 0.886 | 1,990,990 |
| 3015586 | Segmented neutrophils [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.884 | 18,074,310 |
| 44787049 | Basophils [#/volume] in Cord blood | LOINC | TRUE | 10*9/L | 0.880 | 0 |
| 40761899 | Leukocytes [#/volume] in Urine by Automated test strip | LOINC | TRUE | 10*6/L | 0.880 | 94,940 |
| 42868528 | Mononuclear cells/Leukocytes in Synovial fluid by Automated count | LOINC | TRUE | % | 0.880 | 0 |
| 3046321 | Neutrophils [#/volume] in Body fluid | LOINC | TRUE | 10*9/L | 0.878 | 1,329,480 |
| 3035715 | Granulocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.876 | 2,932,900 |
| 43055373 | Basophils/Leukocytes [Pure number fraction] in Blood by Automated count | LOINC | TRUE |  | 0.875 | 2,740 |
| 3022340 | Neutrophils/Leukocytes in Pleural fluid by Manual count | LOINC | TRUE | % | 0.874 | 19,950 |
| 3040949 | Neutrophils/Leukocytes in Synovial fluid by Manual count | LOINC | TRUE | % | 0.874 | 30,900 |
| 40768825 | Basophils [#/volume] in Blood from Fetus by Manual count | LOINC | TRUE | 10*9/L | 0.874 | 0 |
| 3030905 | Polymorphonuclear cells [#/volume] in Blood | LOINC | FALSE |  | 0.871 | 474,580 |
| 3010813 | Leukocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.868 | 375,926,800 |
| 3006571 | Granulocytes/Leukocytes in Synovial fluid | LOINC | TRUE | % | 0.866 | 8,120 |
| 3022055 | Basophils/Leukocytes in Specimen | LOINC | TRUE | % | 0.864 | 9,500 |
| 3033861 | Mononuclear cells/Leukocytes in Body fluid | LOINC | TRUE | % | 0.863 | 28,650 |
| 3034459 | Mononuclear cells/Leukocytes in Pleural fluid | LOINC | TRUE | % | 0.862 | 36,910 |
| 3028615 | Eosinophils [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 0.861 | 153,493,630 |
| 3031142 | Granulocytes [#/volume] in Synovial fluid | LOINC | TRUE | 10*9/L | 0.860 | 6,450 |
| 3032890 | Immature basophils [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.860 | 0 |
| 3013950 | Basophils+Eosinophils+Monocytes [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 0.860 | 55,330 |
| 1091309 | Bacteria [#/area] in Urine sediment | LOINC | TRUE | 10*6/L | 0.859 | 0 |
| 3041717 | Basophils [#/volume] in Body fluid by Manual count | LOINC | TRUE | 10*9/L | 0.858 | 211,920 |
| 3005176 | Neutrophils [#/volume] in Urine | LOINC | TRUE | 10*6/L | 0.857 | 0 |
| 1091922 | Leukocytes [#/volume] in Urethra by Wet preparation | LOINC | TRUE | 10*6/L | 0.857 | 0 |
| 3000541 | Mononuclear cells [#/volume] in Synovial fluid | LOINC | TRUE | 10*9/L | 0.853 | 6,570 |
| 3022174 | Leukocytes [#/volume] in Body fluid | LOINC | TRUE | 10*9/L | 0.852 | 11,507,800 |
| 3018199 | Band form neutrophils [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.848 | 5,898,250 |
| 3013115 | Eosinophils [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.848 | 255,264,390 |
| 3030902 | Basophils [#/volume] in Pleural fluid | LOINC | TRUE | 10*9/L | 0.846 | 0 |
| 43055312 | Mononuclear cells/Leukocytes [Pure number fraction] in Synovial fluid by Manual count | LOINC | TRUE |  | 0.843 | 0 |
| 3010095 | Monocytes+Macrophages/Leukocytes in Synovial fluid | LOINC | TRUE | % | 0.843 | 4,660 |
| 3021056 | Basophils/Leukocytes in Sputum | LOINC | TRUE | % | 0.842 | 0 |
| 645382 | Bacteria [Measurement] in Urine | LOINC | FALSE |  | 0.836 | 0 |
| 43055310 | Granulocytes/Leukocytes [Pure number fraction] in Synovial fluid by Manual count | LOINC | TRUE |  | 0.834 | 0 |
| 1092248 | Bacteria [#/area] in Urine sediment by Microscopy | LOINC | TRUE | /[HPF] | 0.834 | 0 |
| 3030913 | Segmented neutrophils/Leukocytes in Synovial fluid | LOINC | TRUE | % | 0.834 | 14,850 |
| 3013509 | Granulocytes/Leukocytes in Synovial fluid by Manual count | LOINC | TRUE | % | 0.820 | 25,690 |
| 3015292 | Granulocytes [Presence] in Synovial fluid by Wright stain | LOINC | TRUE |  | 0.818 | 0 |
| 3028923 | Bacteria [#/area] in Urine sediment by Automated count | LOINC | TRUE | /[HPF] | 0.816 | 6,735,360 |
| 44787105 | Basophils/Leukocytes in Blood from Fetus | LOINC | TRUE | % | 0.815 | 0 |
| 3010557 | Basophils+Eosinophils+Monocytes/Leukocytes in Blood | LOINC | TRUE | % | 0.815 | 150,000 |
| 3006867 | Basophils/Leukocytes in Nose | LOINC | TRUE | % | 0.811 | 5,310 |
| 3035933 | Granulocytes/Leukocytes in Blood | LOINC | TRUE | % | 0.810 | 1,185,480 |
| 36304419 | Bacteria [Presence] in Urine | LOINC | TRUE |  | 0.809 | 560,830 |
| 1989355 | Bacilliform bacteria [#/volume] in Urine sediment by Automated count | LOINC | TRUE | 10*6/L | 0.800 | 0 |
| 3022036 | Colony count [#/volume] in Urine | LOINC | TRUE | 10*6/L | 0.795 | 131,340 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 208 | b-basofiilisetleukosyytit | e9/l | e9/l | 39981 | 13057 | 97% | name+unit+values | 0 | [0.01, 0.02, 0.03, 0.04, 0.04, 0.05, 0.06, 0.09, 0.14] | AF[0.02,0.17] AM[0.02,0.15] MM[0.02,0.15] | N[9743];A[1307];L[17];H[487] |  | Blood |  | Basophils [#/volume] in Blood by Automated count |
| 209 | basofiilisetleukosyytit | % | % | 79 | 64 | 50% | name+unit+values | 0 | [0, 0, 1, 1, 1, 1, 1, 1, 1] | AF[0,1] AM[0,1] |  |  |  |  | Basophils/Leukocytes in Blood |
| 210 | basofiilisetleukosyytit | e9/l | e9/l | 78 | 64 | 50% | name+unit+values | 0 | [0.02, 0.03, 0.03, 0.04, 0.04, 0.05, 0.05, 0.06, 0.08] | AF[0.01,0.09] AM[0.01,0.09] |  |  |  |  | Basophils [#/volume] in Blood |
| 211 | basofiilisetleukosyytit(b-baso) | e9/l | e9/l | 61 | 53 | 100% | name+unit | 0 |  | AF[0,0.1] AM[0,0.1] | N[61] |  |  |  | Basophils [#/volume] in Blood |
| 212 | l-basofiilisetlaukosyytit | % | % | 79 | 70 | 100% | name+unit+values | 3.8 | [0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1, 1.1, 1.2] |  |  |  | Leukocyte |  | Basophils/Leukocytes in Blood |
| 213 | l-basofiilisetleukosyytit | % | % | 19755 | 6410 | 100% | name+unit+values | 0.01 | [0, 0, 1, 1, 1, 1, 1, 1, 1] | AF[0,1] AM[0,1] MF[0,1] MM[0,1] | N[434];A[1601];H[30] |  | Leukocyte |  | Basophils/Leukocytes in Blood |
| 214 | l-basofiilisetleukosyytit |  |  | 85 | 72 | 0% | name | 100 |  | AF[0,1] AM[0,1] |  |  | Leukocyte |  | Basophils/Leukocytes in Blood |
| 215 | l-leukosyytit,basofiiliset,mikroskopointi | % | % | 2222 | 846 | 99% | name+unit+values | 0 | [0, 0, 0, 1, 1, 1, 1, 2, 2] | AF[0,1] AM[0,1] | N[555];A[324];H[161] |  | Leukocyte |  | Basophils/Leukocytes in Blood by Manual count |
| 216 | l-leukosyytit,basofiiliset,mikroskopointi |  |  | 28 | 24 | 1% | name | 10.71 |  |  | N[13] |  | Leukocyte |  | Basophils/Leukocytes in Blood by Manual count |
| 217 | l-leukosyytit,eosinofiiliset,mikroskopointi | % | % | 2220 | 848 | 99% | name+unit+values | 0 | [0, 0, 1, 1, 1, 2, 3, 4, 5] | AF[1,6] AM[1,6] | N[503];A[480];L[161];H[50] |  | Leukocyte |  | Eosinophils/Leukocytes in Blood by Manual count |
| 218 | l-leukosyytit,eosinofiiliset,mikroskopointi |  |  | 32 | 22 | 1% | name | 9.38 |  | AF[1,6] |  |  | Leukocyte |  | Eosinophils/Leukocytes in Blood by Manual count |
| 219 | l-lymfosyytit,mikroskopointi | % | % | 2222 | 853 | 98% | name+unit+values | 0 | [9, 16, 23, 30, 36, 41.5, 48, 57, 69] | AF[18,52] AM[18,52] | N[415];A[717];L[160];H[148] |  | Leukocyte |  | Lymphocytes/Leukocytes in Blood by Manual count |
| 220 | l-lymfosyytit,mikroskopointi |  |  | 43 | 28 | 2% | name | 6.98 |  | AM[18,52] |  |  | Leukocyte |  | Lymphocytes/Leukocytes in Blood by Manual count |
| 221 | l-monosyytit,mikroskopointi | % | % | 2231 | 862 | 98% | name+unit+values | 0 | [2, 3, 4, 5, 6, 7, 8, 11, 16] | AF[4,12] AM[4,12] | N[439];A[680];L[154];H[130] |  | Leukocyte |  | Monocytes/Leukocytes in Blood by Manual count |
| 222 | l-monosyytit,mikroskopointi |  |  | 35 | 22 | 2% | name | 8.57 |  | AM[4,12] |  |  | Leukocyte |  | Monocytes/Leukocytes in Blood by Manual count |
| 223 | l-neutrofiilit,mikroskopointi | % | % | 2294 | 900 | 99% | name+unit+values | 0 | [20, 31, 39, 45, 51, 56, 62, 69, 80] | AF[35,72] AM[35,72] | N[546];A[685];L[134];H[108] |  | Leukocyte |  | Neutrophils/Leukocytes in Blood by Manual count |
| 224 | l-neutrofiilit,mikroskopointi |  |  | 34 | 24 | 1% | name | 11.76 |  | AM[35,72] | A[28] |  | Leukocyte |  | Neutrophils/Leukocytes in Blood by Manual count |
| 225 | neutrofiilisetleukosyytitmd | e9/l | e9/l | 15 | 15 | 100% | name+unit | 0 |  |  | N[15] |  |  |  | Neutrophils [#/volume] in Blood |
| 226 | sy-mononukleaarisetleukosyytit,nivelnesteestä | % | % | 7 | 7 | 100% | name+unit | 0 |  |  | N[7] |  | Synovial fluid |  | Mononuclear cells/Leukocytes in Synovial fluid |
| 227 | sy-polymorfologisetleukosyytit,nivelnesteestä | % | % | 7 | 7 | 100% | name+unit | 0 |  |  | N[7] |  | Synovial fluid |  | Polymorphonuclear cells/Leukocytes in Synovial fluid |
| 228 | u-bakteerit,virtsatieinfektionseulonta | e6/l | e6/l | 1610 | 932 | 95% | name+unit+values | 0 | [1, 2, 5, 7, 15, 40, 154, 1564, 16370] |  | N[6] |  | Urine |  | Bacteria [#/volume] in Urine |
| 229 | u-bakteerit,virtsatieinfektionseulonta |  |  | 90 | 71 | 5% | name | 100 |  |  |  |  | Urine |  | Bacteria [#/volume] in Urine |
| 230 | u-leukosyytit,virtsatieinfektionseulonta | e6/l | e6/l | 1619 | 937 | 95% | name+unit+values | 0 | [1, 1, 2, 4, 8, 18, 46, 154, 818] |  | N[6] |  | Urine |  | Leukocytes [#/volume] in Urine |
| 231 | u-leukosyytit,virtsatieinfektionseulonta |  |  | 81 | 63 | 5% | name | 100 |  |  |  |  | Urine |  | Leukocytes [#/volume] in Urine |

