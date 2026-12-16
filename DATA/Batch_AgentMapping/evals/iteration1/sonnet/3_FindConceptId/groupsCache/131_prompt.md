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
Here is group 131.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3017732 | Neutrophils [#/volume] in Blood | LOINC | TRUE | 10*9/L | 1.000 | 278,180,760 |
| 3013650 | Neutrophils [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 1.000 | 143,776,910 |
| 3017501 | Neutrophils [#/volume] in Blood by Manual count | LOINC | TRUE | 10*9/L | 1.000 | 3,885,950 |
| 3018010 | Neutrophils/Leukocytes in Blood | LOINC | TRUE | % | 1.000 | 282,512,310 |
| 3008342 | Neutrophils/Leukocytes in Blood by Automated count | LOINC | TRUE | % | 1.000 | 142,440,150 |
| 3013166 | Neutrophils/Leukocytes in Synovial fluid | LOINC | TRUE | % | 1.000 | 20,710 |
| 3018562 | Neutrophils/Leukocytes in Cerebral spinal fluid | LOINC | TRUE | % | 1.000 | 68,730 |
| 3000919 | Neutrophils/Leukocytes in Pleural fluid | LOINC | TRUE | % | 1.000 | 79,580 |
| 3019580 | Neutrophils/Leukocytes in Cerebral spinal fluid by Microscopy | LOINC | TRUE | % | 0.934 | 0 |
| 3031163 | Eosinophils [#/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*9/L | 0.926 | 16,350 |
| 3027368 | Neutrophils/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.925 | 1,878,280 |
| 3042847 | Granulocytes/Leukocytes in Cerebral spinal fluid | LOINC | TRUE | % | 0.921 | 4,810 |
| 3022640 | Eosinophils/Leukocytes in Cerebral spinal fluid | LOINC | TRUE | % | 0.916 | 126,470 |
| 3033463 | Neutrophils [#/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*9/L | 0.916 | 59,040 |
| 3011185 | Granulocytes/Leukocytes in Blood by Automated count | LOINC | TRUE | % | 0.910 | 19,828,660 |
| 3035611 | Eosinophils/Leukocytes in Synovial fluid | LOINC | TRUE | % | 0.907 | 31,280 |
| 3038972 | Neutrophils [#/volume] in Body fluid by Manual count | LOINC | TRUE | 10*9/L | 0.907 | 657,990 |
| 3038784 | Granulocytes [#/volume] in Blood by Manual count | LOINC | TRUE | 10*9/L | 0.907 | 5,830 |
| 3027270 | Segmented neutrophils [#/volume] in Blood by Manual count | LOINC | TRUE | 10*9/L | 0.906 | 482,080 |
| 3006571 | Granulocytes/Leukocytes in Synovial fluid | LOINC | TRUE | % | 0.903 | 8,120 |
| 3026051 | Granulocytes/Leukocytes in Pleural fluid | LOINC | TRUE | % | 0.903 | 48,290 |
| 3034531 | Granulocytes [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 0.899 | 26,001,190 |
| 3017900 | Segmented neutrophils/Leukocytes in Cerebral spinal fluid | LOINC | TRUE | % | 0.894 | 6,520 |
| 3015117 | Neutrophils [#/volume] in Urine by Manual count | LOINC | TRUE | 10*6/L | 0.894 | 0 |
| 43055369 | Neutrophils/Leukocytes [Pure number fraction] in Blood by Automated count | LOINC | TRUE |  | 0.893 | 5,500 |
| 3003282 | Leukocytes [#/volume] in Blood by Manual count | LOINC | TRUE | 10*9/L | 0.893 | 5,093,210 |
| 3022340 | Neutrophils/Leukocytes in Pleural fluid by Manual count | LOINC | TRUE | % | 0.893 | 19,950 |
| 3040949 | Neutrophils/Leukocytes in Synovial fluid by Manual count | LOINC | TRUE | % | 0.893 | 30,900 |
| 3007458 | Neutrophils/Leukocytes in Cerebral spinal fluid by Manual count | LOINC | TRUE | % | 0.888 | 37,930 |
| 3014886 | Neutrophils [#/volume] in Urine by Automated count | LOINC | TRUE | 10*6/L | 0.887 | 0 |
| 3000905 | Leukocytes [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 0.885 | 213,920,280 |
| 3015586 | Segmented neutrophils [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.884 | 18,074,310 |
| 3030862 | Granulocytes [#/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*9/L | 0.881 | 0 |
| 3046321 | Neutrophils [#/volume] in Body fluid | LOINC | TRUE | 10*9/L | 0.878 | 1,329,480 |
| 3035933 | Granulocytes/Leukocytes in Blood | LOINC | TRUE | % | 0.878 | 1,185,480 |
| 3012608 | Segmented neutrophils/Leukocytes in Blood by Automated count | LOINC | TRUE | % | 0.876 | 7,427,620 |
| 3035715 | Granulocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.876 | 2,932,900 |
| 3027651 | Basophils [#/volume] in Blood by Manual count | LOINC | TRUE | 10*9/L | 0.876 | 5,629,740 |
| 3032385 | Segmented neutrophils [#/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*9/L | 0.875 | 15,130 |
| 40768822 | Neutrophils [#/volume] in Blood from Fetus by Manual count | LOINC | TRUE | 10*9/L | 0.875 | 0 |
| 3020829 | Basophils/Leukocytes in Cerebral spinal fluid | LOINC | TRUE | % | 0.875 | 88,090 |
| 3030884 | Polymorphonuclear cells [#/volume] in Cerebral spinal fluid | LOINC | FALSE |  | 0.873 | 53,660 |
| 3030924 | Segmented neutrophils/Leukocytes in Pleural fluid | LOINC | TRUE | % | 0.872 | 0 |
| 3031150 | Eosinophils [#/volume] in Cerebral spinal fluid by Manual count | LOINC | TRUE | 10*9/L | 0.872 | 53,680 |
| 3030905 | Polymorphonuclear cells [#/volume] in Blood | LOINC | FALSE |  | 0.871 | 474,580 |
| 42868407 | Basophils+Mast cells/Leukocytes in Cerebral spinal fluid | LOINC | TRUE | % | 0.869 | 0 |
| 3014502 | Neutrophils/Leukocytes in Body fluid | LOINC | TRUE | % | 0.869 | 2,658,390 |
| 3028502 | Macrophages/Leukocytes in Cerebral spinal fluid | LOINC | TRUE | % | 0.868 | 8,950 |
| 3030913 | Segmented neutrophils/Leukocytes in Synovial fluid | LOINC | TRUE | % | 0.867 | 14,850 |
| 3018353 | Neutrophils [#/volume] in Cerebral spinal fluid by Automated count | LOINC | TRUE | 10*9/L | 0.867 | 4,090 |
| 3005207 | Neutrophils/Leukocytes in Pericardial fluid | LOINC | TRUE | % | 0.866 | 1,400 |
| 3013429 | Basophils [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 0.865 | 140,363,950 |
| 3001465 | Band form neutrophils [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 0.863 | 325,080 |
| 3010813 | Leukocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.861 | 375,926,800 |
| 3037577 | Monocytes/Leukocytes in Cerebral spinal fluid | LOINC | TRUE | % | 0.860 | 68,730 |
| 3030870 | Basophils [#/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*9/L | 0.859 | 7,170 |
| 3020951 | Lymphocytes/Leukocytes in Cerebral spinal fluid | LOINC | TRUE | % | 0.859 | 68,730 |
| 3005176 | Neutrophils [#/volume] in Urine | LOINC | TRUE | 10*6/L | 0.857 | 0 |
| 43055364 | Neutrophils/Leukocytes [Pure number fraction] in Blood by Manual count | LOINC | TRUE |  | 0.857 | 0 |
| 3021538 | Neutrophils [#/volume] in Pleural fluid | LOINC | TRUE | 10*9/L | 0.856 | 4,140 |
| 3029170 | Macrophages/Leukocytes in Synovial fluid | LOINC | TRUE | % | 0.855 | 39,950 |
| 3018887 | Neutrophils [#/volume] in Cerebral spinal fluid by Manual count | LOINC | TRUE | 10*9/L | 0.855 | 53,740 |
| 3013869 | Basophils/Leukocytes in Blood by Automated count | LOINC | TRUE | % | 0.852 | 164,852,120 |
| 42868408 | Basophils+Mast cells/Leukocytes in Synovial fluid | LOINC | TRUE | % | 0.852 | 0 |
| 3014528 | Neutrophils [#/volume] in Pleural fluid by Automated count | LOINC | TRUE | 10*9/L | 0.851 | 0 |
| 3004995 | Neutrophils/Leukocytes in Peritoneal fluid | LOINC | TRUE | % | 0.850 | 27,380 |
| 3018199 | Band form neutrophils [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.848 | 5,898,250 |
| 3018948 | Eosinophils/Leukocytes in Cerebral spinal fluid by Manual count | LOINC | TRUE | % | 0.848 | 53,180 |
| 3037511 | Lymphocytes/Leukocytes in Blood by Automated count | LOINC | TRUE | % | 0.847 | 184,384,600 |
| 3008359 | Neutrophils [#/volume] in Synovial fluid | LOINC | TRUE | 10*9/L | 0.846 | 9,840 |
| 40760503 | Eosinophils/Leukocytes in Synovial fluid by Manual count | LOINC | TRUE | % | 0.846 | 22,680 |
| 3035319 | Basophils/Leukocytes in Synovial fluid | LOINC | TRUE | % | 0.845 | 15,780 |
| 3016543 | Leukocytes [#/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*6/L | 0.841 | 149,180 |
| 3026514 | Neutrophils/Leukocytes in Sputum | LOINC | TRUE | % | 0.832 | 36,630 |
| 3017354 | Segmented neutrophils/Leukocytes in Blood | LOINC | TRUE | % | 0.828 | 18,073,290 |
| 43055315 | Eosinophils/Leukocytes [Pure number fraction] in Synovial fluid by Manual count | LOINC | TRUE |  | 0.818 | 0 |
| 3042527 | Neutrophils.immature/Leukocytes in Blood | LOINC | TRUE | % | 0.804 | 5,527,820 |
| 3006504 | Eosinophils/Leukocytes in Blood | LOINC | TRUE | % | 0.804 | 267,035,210 |
| 3040168 | Immature granulocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.798 | 22,683,030 |
| 3006315 | Basophils [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.773 | 252,239,060 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3662 | -neut | % | ratio | 1172 | 341 | 100% | name+unit+values | 0 | [0.426, 0.469, 0.504, 0.531, 0.557, 0.588, 0.621, 0.659, 0.722] |  | A[130] |  |  |  | Neutrophils/Leukocytes in Blood |
| 3663 | b-neu | % | % | 2479 | 1037 | 40% | name+unit+values | 0 | [40, 46, 50, 54, 57, 60, 63, 67, 72] | AF[41,81] AM[41,81] MF[41,81] | A[360] |  | Blood |  | Neutrophils/Leukocytes in Blood by Automated count |
| 3664 | b-neu | e9/l | e9/l | 3653 | 1173 | 60% | name+unit+values | 0 | [1.97, 2.44, 2.8, 3.17, 3.58, 4.02, 4.61, 5.53, 6.91] | AF[1.5,6.7] AM[1.5,6.7] MF[1.5,6.7] | A[531] |  | Blood |  | Neutrophils [#/volume] in Blood by Automated count |
| 3665 | b-neu/abs | e9/l | e9/l | 2097 | 641 | 100% | name+unit+values | 0 | [1.9, 2.3, 2.7, 3, 3.3, 3.8, 4.3, 5, 6.2] |  |  |  | Blood |  | Neutrophils [#/volume] in Blood by Automated count |
| 3666 | b-neut | % | % | 25622 | 15005 | 1% | name+unit+values | 0.02 | [42, 47, 50.5, 53.5, 56.1, 59, 62, 66, 71] | AF[40.11,79.2] AM[40.17,79.31] MF[40.2,76.2] MM[39,73.5] | N[2980];A[499];L[1454];H[449] | B -Neutrofiilit | Blood |  | Neutrophils/Leukocytes in Blood by Automated count |
| 3667 | b-neut | e9/l | e9/l | 2638717 | 266453 | 98% | name+unit+values | 0.03 | [1.69, 2.3, 2.76, 3.2, 3.67, 4.2, 4.85, 5.8, 7.57] | AF[1.54,6.67] AM[1.54,6.66] MF[1.52,6.84] MM[1.53,6.78] | N[626178];A[367796];L[63079];LL[6103];H[136016] | B -Neutrofiilit | Blood |  | Neutrophils [#/volume] in Blood by Automated count |
| 3668 | b-neut |  |  | 36097 | 11185 | 1% | name | 100 |  | AF[1.6,6.5] AM[1.58,6.46] MF[1.58,6.45] MM[1.52,6.66] | N[3139];A[8221];L[956];LL[1535];H[6] | B -Neutrofiilit | Blood |  | Neutrophils [#/volume] in Blood |
| 3669 | b-neutab | e9/l | e9/l | 108 | 88 | 100% | name+unit+values | 0 | [2.34, 2.62, 2.88, 3.38, 3.77, 4.3, 4.82, 5.5, 6.63] |  | H[9] |  | Blood |  | Neutrophils [#/volume] in Blood by Automated count |
| 3670 | b-neutabs | e9/l | e9/l | 5579 | 1190 | 100% | name+unit+values | 0 | [1.9, 2.5, 2.9, 3.3, 3.7, 4.1, 4.6, 5.35, 6.7] | AF[1.7,7] AM[1.7,7] | N[78];A[561] |  | Blood |  | Neutrophils [#/volume] in Blood by Automated count |
| 3671 | b-neutabs |  |  | 14 | 11 | 0% | name | 100 |  |  |  |  | Blood |  | Neutrophils [#/volume] in Blood |
| 3672 | b-neutmik |  |  | 20 | 12 | 100% | name | 100 |  |  |  |  | Blood |  | Neutrophils [#/volume] in Blood by Manual count |
| 3673 | b-neutp | % | % | 184 | 162 | 100% | name+unit+values | 0 | [41, 46, 51, 54, 58, 61, 65, 68, 73] |  | L[14] |  | Blood |  | Neutrophils/Leukocytes in Blood |
| 3674 | b-neutr | % | % | 2372 | 414 | 8% | name+unit+values | 0 | [43.1, 47.6, 51.8, 55, 57.9, 61, 64.4, 68.4, 74.4] | AF[39.88,74.78] AM[39.96,74.93] | N[59];A[308] |  | Blood |  | Neutrophils/Leukocytes in Blood by Automated count |
| 3675 | b-neutr | e9/l | e9/l | 28857 | 11196 | 92% | name+unit+values | 0 | [2.01, 2.51, 2.94, 3.35, 3.76, 4.23, 4.81, 5.62, 7.11] | AF[1.5,6.7] AM[1.5,6.7] MF[1.53,6.92] | N[107];A[4654] |  | Blood |  | Neutrophils [#/volume] in Blood by Automated count |
| 3676 | b-neutr |  |  | 74 | 68 | 0% | name | 100 |  |  |  |  | Blood |  | Neutrophils [#/volume] in Blood |
| 3677 | b-neutrof | e9/l | e9/l | 11558 | 6969 | 100% | name+unit+values | 0 | [2.2, 2.7, 3.1, 3.5, 3.9, 4.4, 4.97, 5.8, 7.3] | AF[1.5,6.7] AM[1.5,6.7] MF[1.5,6.7] MM[1.5,6.7] | A[440];L[92];H[1101] |  | Blood |  | Neutrophils [#/volume] in Blood by Automated count |
| 3678 | b-neutrof |  |  | 40 | 36 | 0% | name | 15 |  | AF[1.5,6.7] AM[1.5,6.7] | A[23] |  | Blood |  | Neutrophils [#/volume] in Blood |
| 3679 | b-pseutro | e9/l | e9/l | 222 | 176 | 90% | name+unit+values | 0 | [53, 81, 94, 114, 142, 165, 196, 226, 263] |  |  |  | Blood |  | Pseudoneutrophils [#/volume] in Blood |
| 3680 | l-neut | % | % | 411075 | 77554 | 97% | name+unit+values | 0.07 | [40, 47, 51.6, 55, 58, 62, 65, 70, 76] | AF[37.22,75.06] AM[37.26,75.08] MF[38.92,75.33] MM[38.82,74.92] | N[27530];A[55979];L[5096];H[7587];HH[42] |  | Leukocyte |  | Neutrophils/Leukocytes in Blood by Automated count |
| 3681 | l-neut | e9/l | e9/l | 4519 | 1546 | 1% | name+unit+values | 0 | [1.98, 2.49, 2.91, 3.37, 3.8, 4.3, 4.9, 5.7, 7] | AF[1.6,6.3] AM[1.6,6.3] MF[1.6,6.3] | N[64];A[730] |  | Leukocyte |  | Neutrophils [#/volume] in Blood by Automated count |
| 3682 | l-neut(a) | % | % | 681298 | 85656 | 99% | name+unit+values | 0 | [41, 48, 52, 55, 59, 62, 66, 70, 77] | AF[41,81] AM[41,81] MF[36.38,75.9] MM[36.2,75.93] | N[274824];A[42948];L[35780];H[22861] |  | Leukocyte |  | Neutrophils/Leukocytes in Blood by Automated count |
| 3683 | l-neut(a) |  |  | 3467 | 1313 | 1% | name | 100 |  | AF[41,81] AM[41,81] MM[38.22,76.56] | N[1054];A[19] |  | Leukocyte |  | Neutrophils/Leukocytes in Blood by Automated count |
| 3684 | l-neut-hy | % | % | 146 | 123 | 100% | name+unit+values | 1.37 | [47, 56, 58, 62, 65, 68, 72, 76, 81] |  | A[19] |  | Leukocyte |  | Neutrophils/Leukocytes in Blood |
| 3685 | l-neut-kd | % | % | 111 | 56 | 100% | name+unit | 0 |  | AM[40,75] | N[88];L[13];H[10] |  | Leukocyte |  | Neutrophils/Leukocytes in Blood |
| 3686 | l-neut-m | % | % | 7328 | 2222 | 91% | name+unit+values | 0 | [20, 31, 39, 46, 52, 58, 65, 73, 82] | AF[35,72] AM[35,72] | N[17];A[3217] |  | Leukocyte | Supine (lying down) | Neutrophils/Leukocytes in Blood --supine |
| 3687 | l-neut-m |  |  | 764 | 339 | 9% | name+values | 48.17 | [10, 17, 21.5, 26, 35, 43, 52, 62, 78] | AF[35,72] AM[35,72] | N[31];A[413] |  | Leukocyte | Supine (lying down) | Neutrophils/Leukocytes in Blood --supine |
| 3688 | l-neutp | % | % | 88 | 72 | 100% | name+unit+values | 0 | [45.6, 50.9, 54.4, 56.4, 58.9, 62, 67, 70.1, 75.1] |  | H[9] |  | Leukocyte |  | Neutrophils/Leukocytes in Blood |
| 3689 | l-neutr | % | % | 109397 | 23559 | 99% | name+unit+values | 0 | [44, 49, 53, 56, 59, 62, 66, 70, 76] | AF[40.87,80.68] AM[40.85,80.64] MF[41.25,80.25] MM[40.74,79.22] | N[5230];A[12601] |  | Leukocyte |  | Neutrophils/Leukocytes in Blood by Automated count |
| 3690 | l-neutr | e9/l | e9/l | 296 | 39 | 0% | name+unit | 0 |  |  | A[65] |  | Leukocyte |  | Neutrophils [#/volume] in Blood |
| 3691 | l-neutr |  |  | 309 | 223 | 0% | name | 100 |  | AF[40.56,79.89] AM[40.42,79.75] | N[9] |  | Leukocyte |  | Neutrophils/Leukocytes in Blood by Automated count |
| 3692 | l-neutrof | % | % | 1733 | 461 | 100% | name+unit+values | 0 | [41, 47, 51, 53, 56, 59, 62, 66, 71] | AF[40,76] AM[40,76] | A[246] |  | Leukocyte |  | Neutrophils/Leukocytes in Blood |
| 3693 | li-neut | % | % | 331 | 206 | 74% | name+unit+values | 0 | [0, 1, 4, 16, 33, 54, 68, 78, 88] |  |  |  | Cerebrospinal fluid |  | Neutrophils/Leukocytes in Cerebral spinal fluid |
| 3694 | li-neut |  |  | 115 | 112 | 26% | name | 100 |  |  |  |  | Cerebrospinal fluid |  | Neutrophils/Leukocytes in Cerebral spinal fluid |
| 3695 | li-neut+eo | % | % | 622 | 479 | 37% | name+unit+values | 64.15 | [0, 1, 3, 9, 26, 38, 58, 65, 80] | AF[0,6] AM[0,6] | A[137] |  | Cerebrospinal fluid |  | Neutrophils+Eosinophils/Leukocytes in Cerebral spinal fluid |
| 3696 | li-neut+eo | e6/l | e6/l | 80 | 60 | 5% | name+unit | 2.5 |  |  | A[37] |  | Cerebrospinal fluid |  | Neutrophils+Eosinophils [#/volume] in Cerebral spinal fluid |
| 3697 | li-neut+eo |  |  | 975 | 841 | 58% | name | 100 |  | AF[0,5.99] AM[0,6] |  |  | Cerebrospinal fluid |  | Neutrophils+Eosinophils/Leukocytes in Cerebral spinal fluid |
| 3698 | li-neutrof |  |  | 59 | 55 | 61% | name | 100 |  |  |  |  | Cerebrospinal fluid |  | Neutrophils/Leukocytes in Cerebral spinal fluid |
| 3699 | neut | % | % | 74114 | 20294 | 94% | name+unit+values | 0 | [43, 48.9, 52.1, 56, 59, 62, 65, 69, 75] | AF[40.43,78.84] AM[40.37,78.67] MF[40.93,79.46] MM[40.81,80.04] | N[17854];A[8312];L[636];H[713] |  |  |  | Neutrophils/Leukocytes in Blood |
| 3700 | neut | e9/l | e9/l | 4351 | 591 | 6% | name+unit+values | 0 | [1.9, 2.5, 3, 3.4, 3.9, 4.4, 5.1, 5.9, 7.3] | AF[1.6,6.3] AM[1.6,6.3] | A[1001] |  |  |  | Neutrophils [#/volume] in Blood |
| 3701 | neut |  |  | 274 | 203 | 0% | name | 100 |  | AF[39.29,75.11] AM[39.57,75.08] | N[65] |  |  |  | Neutrophils/Leukocytes in Blood |
| 3702 | neutro | % | % | 7687 | 5978 | 100% | name+unit+values | 0 | [49, 54, 58, 60.2, 64, 66, 69, 73, 78] | AF[40,75] AM[40,75] MF[40,75] MM[40,75] | L[181];H[1135] |  |  |  | Neutrophils/Leukocytes in Blood |
| 3703 | neutro |  |  | 26 | 25 | 0% | name | 23.08 |  | AF[40,75] | A[9] |  |  |  | Neutrophils/Leukocytes in Blood |
| 3704 | neutrof | % | % | 432 | 50 | 80% | name+unit | 0 |  |  | N[6] |  |  |  | Neutrophils/Leukocytes in Blood |
| 3705 | neutrof |  |  | 108 | 17 | 20% | name | 20.37 |  |  |  |  |  |  | Neutrophils/Leukocytes in Blood |
| 3706 | neutros | % | % | 18074 | 13208 | 100% | name+unit+values | 0 | [42.9, 47.4, 50.4, 53.1, 55.5, 57.9, 60.6, 63.7, 68.1] | AF[40,75] AM[40,75] MF[40,75] | L[1072];H[493] |  |  |  | Neutrophils/Leukocytes in Blood |
| 3707 | neutros |  |  | 32 | 31 | 0% | name | 81.25 |  | AF[40,75] AM[40,75] | L[19] |  |  |  | Neutrophils/Leukocytes in Blood |
| 3708 | pf-neut | % | % | 1292 | 974 | 89% | name+unit+values | 3.33 | [2, 3, 5, 7, 10, 16, 25, 44, 71] |  | A[30] |  | Pleural fluid |  | Neutrophils/Leukocytes in Pleural fluid |
| 3709 | pf-neut |  |  | 165 | 133 | 11% | name | 100 |  |  |  |  | Pleural fluid |  | Neutrophils/Leukocytes in Pleural fluid |
| 3710 | sy-neut | % | % | 1433 | 1027 | 86% | name+unit+values | 0 | [6, 15, 33, 52, 67, 78, 85, 90, 94] |  | N[8];A[211] |  | Synovial fluid |  | Neutrophils/Leukocytes in Synovial fluid |
| 3711 | sy-neut |  |  | 242 | 217 | 14% | name+values | 62.81 | [5, 26, 43, 56, 74, 82, 86, 89, 95] |  |  |  | Synovial fluid |  | Neutrophils/Leukocytes in Synovial fluid |
| 3712 | sy-neut+eo | % | % | 2019 | 1307 | 62% | name+unit+values | 15.8 | [10, 27, 46, 60, 71, 79, 86, 90, 94] | AF[0,25] AM[0,25] | N[13];A[625] |  | Synovial fluid |  | Neutrophils+Eosinophils/Leukocytes in Synovial fluid |
| 3713 | sy-neut+eo |  |  | 1246 | 980 | 38% | name+values | 90.85 | [18, 39, 50, 62, 73, 77, 84, 89, 92] | AF[0,25] AM[0,25] | N[6];A[64];H[24] |  | Synovial fluid |  | Neutrophils+Eosinophils/Leukocytes in Synovial fluid |
| 3714 | xxneut | % | % | 199 | 161 | 100% | name+unit+values | 0 | [45, 49, 52, 55, 57, 59, 63, 65, 70] | AF[41,81] AM[41,81] | N[185];A[14] |  |  |  | Neutrophils/Leukocytes in Blood |

