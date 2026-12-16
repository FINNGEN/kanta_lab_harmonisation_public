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
Here is group 115.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3019198 | Lymphocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 1.000 | 267,765,170 |
| 3002030 | Lymphocytes/Leukocytes in Blood | LOINC | TRUE | % | 1.000 | 280,827,340 |
| 3020951 | Lymphocytes/Leukocytes in Cerebral spinal fluid | LOINC | TRUE | % | 1.000 | 68,730 |
| 3004437 | Lymphocytes/Leukocytes in Peritoneal fluid | LOINC | TRUE | % | 1.000 | 61,580 |
| 3005532 | Lymphocytes/Leukocytes in Pleural fluid | LOINC | TRUE | % | 1.000 | 80,160 |
| 3003329 | Lymphocytes/Leukocytes in Synovial fluid | LOINC | TRUE | % | 1.000 | 50,660 |
| 3016901 | Lambda lymphocytes [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.936 | 0 |
| 3004560 | Lymphocytes [#/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*9/L | 0.933 | 108,590 |
| 3015772 | Abnormal lymphocytes/Leukocytes in Cerebral spinal fluid | LOINC | TRUE | % | 0.912 | 1,470 |
| 3043989 | Variant lymphocytes/Leukocytes in Peritoneal fluid | LOINC | TRUE | % | 0.910 | 21,010 |
| 43055189 | Lymphocytes [#/area] in Urine sediment by Microscopy high power field | LOINC | TRUE | /[HPF] | 0.905 | 0 |
| 3008266 | Variant lymphocytes/Leukocytes in Cerebral spinal fluid | LOINC | TRUE | % | 0.904 | 68,730 |
| 3004327 | Lymphocytes [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 0.903 | 158,057,640 |
| 3046317 | Variant lymphocytes/Leukocytes in Synovial fluid | LOINC | TRUE | % | 0.901 | 3,660 |
| 3046289 | Variant lymphocytes/Leukocytes in Pleural fluid | LOINC | TRUE | % | 0.900 | 18,630 |
| 3016304 | Abnormal lymphocytes/Leukocytes in Synovial fluid | LOINC | TRUE | % | 0.897 | 0 |
| 3030850 | Monocytes [#/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*9/L | 0.897 | 94,080 |
| 3032360 | Lymphocytes+Monocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.897 | 0 |
| 40761896 | Mononuclear cells/Leukocytes in Peritoneal dialysis fluid | LOINC | TRUE | % | 0.895 | 20,300 |
| 3003467 | Lymphocytes [#/volume] in Body fluid | LOINC | TRUE | 10*9/L | 0.892 | 2,008,570 |
| 3030836 | Monocytes+Macrophages [#/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*9/L | 0.892 | 0 |
| 3003215 | Lymphocytes [#/volume] in Blood by Manual count | LOINC | TRUE | 10*9/L | 0.890 | 1,990,990 |
| 3026397 | Monocytes+Macrophages/Leukocytes in Cerebral spinal fluid | LOINC | TRUE | % | 0.888 | 40,970 |
| 3000060 | B lymphocytes [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.885 | 412,020 |
| 1091665 | Lymphocytes [#/volume] in Specimen | LOINC | TRUE | 10*9/L | 0.885 | 0 |
| 3037577 | Monocytes/Leukocytes in Cerebral spinal fluid | LOINC | TRUE | % | 0.884 | 68,730 |
| 3002006 | Lymphocytes/Leukocytes in Peritoneal fluid by Manual count | LOINC | TRUE | % | 0.884 | 135,040 |
| 3031759 | Lymphoblasts/Leukocytes in Blood | LOINC | TRUE | % | 0.883 | 0 |
| 3032946 | Lymphoblasts [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.881 | 0 |
| 3031729 | Lymphocytes Immunoblastic [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.880 | 0 |
| 3021855 | Mononuclear cells [#/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*9/L | 0.879 | 4,680 |
| 3030833 | Lymphocytes [#/volume] in Peritoneal fluid | LOINC | TRUE | 10*9/L | 0.878 | 7,670 |
| 3011245 | Lymphocytes [#/volume] in Cerebral spinal fluid by Manual count | LOINC | TRUE | 10*9/L | 0.877 | 53,810 |
| 3002328 | Lymphocytes/Leukocytes in Pleural fluid by Manual count | LOINC | TRUE | % | 0.876 | 95,650 |
| 3013942 | Lymphocytes/Leukocytes in Synovial fluid by Automated count | LOINC | TRUE | % | 0.875 | 11,050 |
| 3053157 | Plasma cells/Leukocytes in Cerebral spinal fluid | LOINC | TRUE | % | 0.875 | 0 |
| 3036663 | Lymphocytes/Leukocytes in Cerebral spinal fluid by Manual count | LOINC | TRUE | % | 0.874 | 2,620,500 |
| 3028502 | Macrophages/Leukocytes in Cerebral spinal fluid | LOINC | TRUE | % | 0.873 | 8,950 |
| 3033306 | Mononuclear cells/Leukocytes in Cerebral spinal fluid | LOINC | TRUE | % | 0.871 | 85,270 |
| 3022764 | Mononuclear cells/Leukocytes in Peritoneal fluid | LOINC | TRUE | % | 0.870 | 58,800 |
| 3020927 | Lymphocytes/Leukocytes in Synovial fluid by Manual count | LOINC | TRUE | % | 0.870 | 113,720 |
| 3010095 | Monocytes+Macrophages/Leukocytes in Synovial fluid | LOINC | TRUE | % | 0.870 | 4,660 |
| 1092217 | Leukocytes [#/area] in Urine sediment | LOINC | TRUE | /[HPF] | 0.869 | 0 |
| 3031199 | Monocytes+Macrophages/Leukocytes in Pleural fluid | LOINC | TRUE | % | 0.868 | 0 |
| 3031773 | Variant lymphocytes [#/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*9/L | 0.867 | 1,070 |
| 3030845 | Lymphocytes [#/volume] in Pleural fluid | LOINC | TRUE | 10*9/L | 0.867 | 3,820 |
| 3009361 | Monocytes/Leukocytes in Synovial fluid | LOINC | TRUE | % | 0.866 | 11,070 |
| 3016543 | Leukocytes [#/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*6/L | 0.866 | 149,180 |
| 3018562 | Neutrophils/Leukocytes in Cerebral spinal fluid | LOINC | TRUE | % | 0.866 | 68,730 |
| 3032038 | Abnormal lymphocytes [#/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*9/L | 0.865 | 0 |
| 3041920 | Lymphocytes/Leukocytes in Peritoneal dialysis fluid by Manual count | LOINC | TRUE | % | 0.864 | 6,270 |
| 3043387 | Monocytes/Leukocytes in Pleural fluid | LOINC | TRUE | % | 0.863 | 78,870 |
| 1761806 | Plasma cells/Leukocytes in Synovial fluid | LOINC | TRUE | % | 0.857 | 0 |
| 3034226 | Lambda lymphocytes/Lymphocytes in Blood | LOINC | TRUE | % | 0.857 | 11,540 |
| 3008838 | Granulocytes/Leukocytes in Peritoneal fluid | LOINC | TRUE | % | 0.855 | 88,370 |
| 3015233 | Abnormal lymphocytes/Leukocytes in Blood | LOINC | TRUE | % | 0.855 | 5,924,150 |
| 3032064 | Lymphocytes [#/volume] in Synovial fluid | LOINC | TRUE | 10*9/L | 0.854 | 4,660 |
| 3033483 | Monocytes/Leukocytes in Peritoneal fluid | LOINC | TRUE | % | 0.854 | 28,960 |
| 3007357 | Lymphoma cells/Leukocytes in Blood | LOINC | TRUE | % | 0.852 | 0 |
| 44786798 | Granulocytes/Leukocytes in Peritoneal dialysis fluid | LOINC | TRUE | % | 0.852 | 0 |
| 3004995 | Neutrophils/Leukocytes in Peritoneal fluid | LOINC | TRUE | % | 0.851 | 27,380 |
| 3029170 | Macrophages/Leukocytes in Synovial fluid | LOINC | TRUE | % | 0.850 | 39,950 |
| 3028079 | Lymphocytes/Leukocytes in Body fluid | LOINC | TRUE | % | 0.849 | 1,809,660 |
| 3020392 | Lymphocytes/Leukocytes in Pericardial fluid | LOINC | TRUE | % | 0.846 | 1,400 |
| 3032882 | Unidentified cells/Leukocytes in Peritoneal fluid | LOINC | TRUE | % | 0.846 | 0 |
| 3030051 | Monocytes [#/volume] in Cerebral spinal fluid by Manual count | LOINC | TRUE | 10*9/L | 0.844 | 53,790 |
| 3013166 | Neutrophils/Leukocytes in Synovial fluid | LOINC | TRUE | % | 0.844 | 20,710 |
| 3034459 | Mononuclear cells/Leukocytes in Pleural fluid | LOINC | TRUE | % | 0.844 | 36,910 |
| 3017057 | Lymphocytes+Monocytes/Leukocytes in Blood | LOINC | TRUE | % | 0.840 | 3,530 |
| 3012215 | Mononuclear cells/Leukocytes in Synovial fluid | LOINC | TRUE | % | 0.838 | 8,420 |
| 3029856 | Leukocytes [#/volume] in Peritoneal dialysis fluid | LOINC | TRUE | 10*9/L | 0.836 | 6,270 |
| 3000919 | Neutrophils/Leukocytes in Pleural fluid | LOINC | TRUE | % | 0.836 | 79,580 |
| 40762526 | Lymphocytes/Leukocytes in Dialysis fluid | LOINC | TRUE | % | 0.833 | 4,430 |
| 3040477 | Monocytes/Leukocytes in Peritoneal dialysis fluid by Manual count | LOINC | TRUE | % | 0.825 | 0 |
| 3037511 | Lymphocytes/Leukocytes in Blood by Automated count | LOINC | TRUE | % | 0.821 | 184,384,600 |
| 3031745 | Lymphocytes Plasmacytoid/Leukocytes in Blood | LOINC | TRUE | % | 0.820 | 20,370 |
| 3013498 | Variant lymphocytes/Leukocytes in Blood | LOINC | TRUE | % | 0.818 | 7,261,480 |
| 44786796 | Mononuclear cells [#/volume] in Peritoneal dialysis fluid | LOINC | TRUE | 10*9/L | 0.810 | 0 |
| 3051014 | Leukocytes [#/area] in Urine sediment by Automated count | LOINC | TRUE | /[HPF] | 0.797 | 1,429,420 |
| 3043507 | Leukocytes [#/area] in Urine sediment by Microscopy low power field | LOINC | TRUE | /[LPF] | 0.797 | 29,270 |
| 1091765 | Leukocyte clumps [#/area] in Urine sediment | LOINC | TRUE | /[HPF] | 0.791 | 0 |
| 3038944 | Lymphocytes [#/area] in Semen by Microscopy high power field | LOINC | TRUE | /[HPF] | 0.787 | 0 |
| 3035583 | Leukocytes [#/area] in Urine sediment by Microscopy high power field | LOINC | TRUE | /[HPF] | 0.782 | 76,162,200 |
| 1091601 | Epithelial cells [#/area] in Urine sediment | LOINC | TRUE | /[LPF] | 0.781 | 0 |
| 1091831 | Leukocytes [#/area] in Urine by Computer assisted method | LOINC | TRUE | /[HPF] | 0.775 | 0 |
| 3038058 | Lymphocytes/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.725 | 5,701,050 |
| 3026462 | Lymphocytes clefted/Leukocytes in Blood | LOINC | TRUE | % | 0.712 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3148 | as-lymf | % | % | 67 | 44 | 29% | name+unit | 8.96 |  |  |  |  | Ascitic fluid |  | Lymphocytes/Leukocytes in Peritoneal fluid |
| 3149 | as-lymf |  |  | 166 | 62 | 71% | name | 100 |  |  |  |  | Ascitic fluid |  | Lymphocytes/Leukocytes in Peritoneal fluid |
| 3150 | b-lymf | % | % | 4435 | 971 | 1% | name+unit+values | 0 | [15.6, 20.1, 23.6, 26.6, 29.1, 32, 35, 38.4, 43] | AF[20,45] AM[20,45] | A[596] |  | Blood |  | Lymphocytes/Leukocytes in Blood |
| 3151 | b-lymf | e9/l | e9/l | 293224 | 54598 | 98% | name+unit+values | 0.1 | [0.87, 1.14, 1.36, 1.56, 1.75, 1.95, 2.2, 2.5, 3] | AF[1.17,3.52] AM[1.17,3.51] MF[1.04,4.06] MM[1.03,4.17] | N[15363];A[56351];L[15855];H[4091] |  | Blood |  | Lymphocytes [#/volume] in Blood |
| 3152 | b-lymf |  |  | 2934 | 1772 | 1% | name | 100 |  | AF[1.2,3.5] AM[1.2,3.5] MF[1.01,4.45] MM[1.02,4.4] | N[29];A[58];L[11] |  | Blood |  | Lymphocytes [#/volume] in Blood |
| 3153 | b-lymf-m | % | % | 131 | 63 | 90% | name+unit+values | 0 | [13, 20, 27, 36, 42, 46, 52, 61, 68] |  | A[61] |  | Blood | Supine (lying down) | Lymphocytes/Leukocytes in Blood --supine |
| 3154 | b-lymf-m |  |  | 15 | 12 | 10% | name | 0 |  |  | A[6] |  | Blood | Supine (lying down) | Lymphocytes/Leukocytes in Blood --supine |
| 3155 | b-lymfo | e9/l | e9/l | 324 | 216 | 79% | name+unit+values | 0 | [1.14, 1.46, 1.66, 1.85, 1.99, 2.16, 2.26, 2.44, 2.66] |  | A[10] |  | Blood |  | Lymphocytes [#/volume] in Blood |
| 3156 | b-lymfo |  |  | 87 | 53 | 21% | name | 0 |  |  | A[87] |  | Blood |  | Lymphocytes [#/volume] in Blood |
| 3157 | b-lymfos | % | % | 173 | 146 | 1% | name+unit+values | 0 | [23.1, 27.5, 29.4, 31.1, 33.6, 36.2, 39.2, 41.6, 47.3] |  |  |  | Blood |  | Lymphocytes/Leukocytes in Blood |
| 3158 | b-lymfos | e9/l | e9/l | 25991 | 10225 | 99% | name+unit+values | 0 | [0.92, 1.15, 1.34, 1.51, 1.68, 1.87, 2.09, 2.38, 2.88] | AF[1.3,3.6] AM[1.3,3.6] MF[1.22,3.85] | A[8139] |  | Blood |  | Lymphocytes [#/volume] in Blood |
| 3159 | b-lymfos |  |  | 57 | 42 | 0% | name | 100 |  |  |  |  | Blood |  | Lymphocytes [#/volume] in Blood |
| 3160 | b-lymfosy | e9/l | e9/l | 7752 | 6035 | 100% | name+unit+values | 0 | [1.2, 1.4, 1.6, 1.77, 1.9, 2.1, 2.3, 2.5, 2.9] | AF[1.3,3.6] AM[1.3,3.6] MF[1.3,3.6] MM[1.3,3.6] | L[965];H[221] |  | Blood |  | Lymphocytes [#/volume] in Blood |
| 3161 | b-lymfosy |  |  | 25 | 23 | 0% | name | 24 |  | AF[1.3,3.6] | A[8] |  | Blood |  | Lymphocytes [#/volume] in Blood |
| 3162 | l-lymf | % | % | 312096 | 57895 | 99% | name+unit+values | 0.09 | [12, 18, 21, 25, 28, 31, 34, 38, 44] | AF[21.97,51.63] AM[21.87,51.52] MF[23.29,47.05] MM[24.08,46.94] | N[18595];A[83799];L[21243];H[2247] |  | Leukocyte |  | Lymphocytes/Leukocytes in Blood |
| 3163 | l-lymf | e9/l | e9/l | 2327 | 847 | 1% | name+unit+values | 0 | [1.05, 1.39, 1.62, 1.82, 2.03, 2.23, 2.46, 2.77, 3.31] | AF[1.18,3.44] AM[1.19,3.48] MF[1.2,3.5] | N[94];A[513] |  | Leukocyte |  | Lymphocytes [#/volume] in Blood |
| 3164 | l-lymf |  |  | 2024 | 1462 | 1% | name | 100 |  | AF[22.47,52.05] AM[22.57,52.12] MF[24.5,47] | N[72];A[57];L[6] |  | Leukocyte |  | Lymphocytes/Leukocytes in Blood |
| 3165 | l-lymf(a) | % | % | 681212 | 85653 | 99% | name+unit+values | 0 | [12, 17, 21, 24, 27, 30, 34, 38, 44] | AF[20,45] AM[20,45] MF[14.37,48.18] MM[14.31,48.41] | N[206402];A[96570];L[107655];H[31236] |  | Leukocyte |  | Lymphocytes/Leukocytes in Blood |
| 3166 | l-lymf(a) |  |  | 3488 | 1313 | 1% | name | 100 |  | AF[20,45] AM[20,45] MM[13,45.78] | N[1062];A[44];L[11] |  | Leukocyte |  | Lymphocytes/Leukocytes in Blood |
| 3167 | l-lymf-hy | % | % | 146 | 123 | 100% | name+unit+values | 1.37 | [12, 16, 20, 23, 26, 28, 32, 35, 41] |  | A[50] |  | Leukocyte |  | Lymphocytes/Leukocytes in Blood |
| 3168 | l-lymf-kd | % | % | 111 | 56 | 100% | name+unit | 0 |  | AM[20,45] | N[80];L[14];H[17] |  | Leukocyte |  | Lymphocytes/Leukocytes in Blood |
| 3169 | l-lymf-m | % | % | 6722 | 2040 | 90% | name+unit+values | 0 | [8, 13, 20, 27, 34, 40, 47, 56, 69] | AF[18,52] AM[18,52] | N[15];A[3337] |  | Leukocyte | Supine (lying down) | Lymphocytes/Leukocytes in Blood --supine |
| 3170 | l-lymf-m |  |  | 767 | 353 | 10% | name+values | 47.98 | [12, 21, 31, 42, 51, 61.5, 70, 75, 84] | AF[18,52] AM[18,52] | N[46];A[481] |  | Leukocyte | Supine (lying down) | Lymphocytes/Leukocytes in Blood --supine |
| 3171 | l-lymfo | % | % | 47 | 30 | 100% | name+unit | 0 |  |  | A[28] |  | Leukocyte |  | Lymphocytes/Leukocytes in Blood |
| 3172 | l-lymfos | % | % | 105186 | 22513 | 100% | name+unit+values | 0 | [13, 18, 21, 24, 27, 30, 33, 36, 42] | AF[20,45] AM[20,45] MF[20.31,45] MM[20.21,45.1] | A[32488] |  | Leukocyte |  | Lymphocytes/Leukocytes in Blood |
| 3173 | l-lymfos |  |  | 303 | 215 | 0% | name | 100 |  | AF[20,45] AM[20,45] | A[8] |  | Leukocyte |  | Lymphocytes/Leukocytes in Blood |
| 3174 | l-lymfosy | % | % | 73 | 63 | 100% | name+unit+values | 0 | [18.1, 20.3, 22, 25, 27.7, 30.7, 32, 34, 39.8] |  | L[11] |  | Leukocyte |  | Lymphocytes/Leukocytes in Blood |
| 3175 | li-ly+mono | % | % | 11 | 10 | 100% | name+unit | 0 |  |  |  |  | Cerebrospinal fluid |  | Lymphocytes+Monocytes/Leukocytes in Cerebral spinal fluid |
| 3176 | li-lymf | % | % | 91 | 62 | 48% | name+unit+values | 0 | [22, 48, 71, 79, 86, 94, 96, 98, 99] |  |  |  | Cerebrospinal fluid |  | Lymphocytes/Leukocytes in Cerebral spinal fluid |
| 3177 | li-lymf |  |  | 98 | 95 | 52% | name | 100 |  |  |  |  | Cerebrospinal fluid |  | Lymphocytes/Leukocytes in Cerebral spinal fluid |
| 3178 | li-lymf+mo | e6/l | e6/l | 80 | 60 | 75% | name+unit | 2.5 |  |  | A[57] |  | Cerebrospinal fluid |  | Lymphocytes+Monocytes [#/volume] in Cerebral spinal fluid |
| 3179 | li-lymf+mo |  |  | 26 | 25 | 25% | name | 100 |  |  |  |  | Cerebrospinal fluid |  | Lymphocytes+Monocytes [#/volume] in Cerebral spinal fluid |
| 3180 | li-lymfosy |  |  | 58 | 54 | 60% | name | 100 |  |  |  |  | Cerebrospinal fluid |  | Lymphocytes/Leukocytes in Cerebral spinal fluid |
| 3181 | pd-lymf+mo | % | % | 145 | 25 | 45% | name+unit | 6.9 |  |  |  |  | Peritoneal dialysis fluid |  | Lymphocytes+Monocytes/Leukocytes in Peritoneal dialysis fluid |
| 3182 | pd-lymf+mo |  |  | 175 | 36 | 55% | name | 100 |  |  |  |  | Peritoneal dialysis fluid |  | Lymphocytes+Monocytes/Leukocytes in Peritoneal dialysis fluid |
| 3183 | pf-ly+mo | % | % | 25 | 19 | 100% | name+unit | 0 |  |  |  |  | Pleural fluid |  | Lymphocytes+Monocytes/Leukocytes in Pleural fluid |
| 3184 | pf-ly+mono | % | % | 135 | 102 | 87% | name+unit+values | 0 | [27.7, 45.6, 67, 76.6, 85.1, 91, 93.9, 96.4, 97.7] |  |  |  | Pleural fluid |  | Lymphocytes+Monocytes/Leukocytes in Pleural fluid |
| 3185 | pf-ly+mono |  |  | 21 | 17 | 13% | name | 66.67 |  |  |  |  | Pleural fluid |  | Lymphocytes+Monocytes/Leukocytes in Pleural fluid |
| 3186 | pf-lymf | % | % | 173 | 136 | 55% | name+unit+values | 2.31 | [10, 18, 38, 57, 73, 83, 89.5, 95, 97] |  |  |  | Pleural fluid |  | Lymphocytes/Leukocytes in Pleural fluid |
| 3187 | pf-lymf |  |  | 142 | 117 | 45% | name | 100 |  |  |  |  | Pleural fluid |  | Lymphocytes/Leukocytes in Pleural fluid |
| 3188 | sy-ly+mono | % | % | 338 | 206 | 74% | name+unit+values | 0 | [6.8, 11.4, 16.5, 24, 33, 42.6, 58.3, 80.4, 91.3] |  | N[7] |  | Synovial fluid |  | Lymphocytes+Monocytes/Leukocytes in Synovial fluid |
| 3189 | sy-ly+mono |  |  | 118 | 86 | 26% | name | 60.17 |  |  |  |  | Synovial fluid |  | Lymphocytes+Monocytes/Leukocytes in Synovial fluid |
| 3190 | sy-lymf | % | % | 525 | 353 | 50% | name+unit+values | 2.48 | [4, 6, 8, 10, 16, 22, 30, 53, 81] |  |  |  | Synovial fluid |  | Lymphocytes/Leukocytes in Synovial fluid |
| 3191 | sy-lymf |  |  | 521 | 439 | 50% | name+values | 77.35 | [4, 7, 10, 13, 17, 24, 34, 60, 76] |  |  |  | Synovial fluid |  | Lymphocytes/Leukocytes in Synovial fluid |
| 3192 | sy-lymfos | % | % | 13 | 12 | 100% | name+unit | 0 |  |  |  |  | Synovial fluid |  | Lymphocytes/Leukocytes in Synovial fluid |
| 3193 | u-lymf | u/field | u/field | 13 | 12 | 32% | name+unit | 100 |  |  |  |  | Urine |  | Lymphocytes [#/area] in Urine sediment |
| 3194 | u-lymf |  |  | 28 | 27 | 68% | name | 64.29 |  |  |  |  | Urine |  | Lymphocytes [#/area] in Urine sediment |
| 3195 | xxlymf | % | % | 199 | 161 | 100% | name+unit+values | 0 | [19, 24, 27, 29, 31, 33, 35, 39, 42] | AF[20,45] AM[20,45] | N[167];A[32] |  |  |  | Lymphocytes/Leukocytes in Blood |

