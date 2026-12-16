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
Here is group 135.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3045788 | Cell count panel - Pleural fluid | LOINC | TRUE |  | 1.000 | 0 |
| 3044007 | Cell count panel - Peritoneal fluid | LOINC | TRUE |  | 1.000 | 10,420 |
| 3044290 | Cell count panel - Cerebral spinal fluid | LOINC | TRUE |  | 1.000 | 15,300 |
| 3026361 | Erythrocytes [#/volume] in Blood | LOINC | TRUE | 10*12/L | 1.000 | 362,010,460 |
| 3010910 | Erythrocytes [#/volume] in Body fluid | LOINC | TRUE | 10*9/L | 1.000 | 11,519,080 |
| 3035124 | Erythrocytes [#/area] in Urine sediment by Microscopy high power field | LOINC | TRUE | /[HPF] | 1.000 | 72,649,860 |
| 3002582 | Erythrocytes [#/volume] in Urine | LOINC | TRUE | 10*6/L | 1.000 | 2,559,630 |
| 3027475 | Erythrocytes [#/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*9/L | 1.000 | 91,870 |
| 3028308 | Erythrocytes [#/volume] in Pleural fluid | LOINC | TRUE | 10*9/L | 1.000 | 18,640 |
| 3010144 | Erythrocytes [#/volume] in Synovial fluid | LOINC | TRUE | 10*9/L | 1.000 | 24,580 |
| 3009613 | Erythrocytes [#/volume] in Peritoneal fluid | LOINC | TRUE | 10*9/L | 1.000 | 37,580 |
| 1092301 | Erythrocytes [#/volume] in Urine sediment | LOINC | TRUE | 10*12/L | 0.960 | 0 |
| 3001494 | Erythrocytes [#/volume] in Urine sediment by Microscopy high power field | LOINC | TRUE | 10*3/L | 0.944 | 12,195,060 |
| 21493866 | Erythrocytes [#/volume] in Peritoneal dialysis fluid by Automated count | LOINC | TRUE | 10*12/L | 0.935 | 0 |
| 3044298 | Cell count and Differential panel - Cerebral spinal fluid | LOINC | TRUE |  | 0.931 | 30,610 |
| 3040573 | Erythrocytes [#/volume] in Peritoneal dialysis fluid by Manual count | LOINC | TRUE | 10*6/L | 0.930 | 22,960 |
| 3020762 | Erythrocytes [#/volume] in Peritoneal fluid by Manual count | LOINC | TRUE | 10*9/L | 0.930 | 191,850 |
| 3005064 | Erythrocytes [#/volume] in Synovial fluid by Automated count | LOINC | TRUE | 10*9/L | 0.928 | 14,430 |
| 3000078 | Erythrocytes [#/volume] in Synovial fluid by Manual count | LOINC | TRUE | 10*9/L | 0.927 | 626,240 |
| 3014341 | Erythrocytes [#/volume] in Pleural fluid by Manual count | LOINC | TRUE | 10*9/L | 0.927 | 131,280 |
| 3012986 | Erythrocytes [#/volume] in Cerebral spinal fluid by Automated count | LOINC | TRUE | 10*9/L | 0.927 | 21,630 |
| 40760952 | Erythrocytes [#/volume] in Peritoneal fluid by Automated count | LOINC | TRUE | 10*9/L | 0.926 | 10,390 |
| 3044320 | Cell count and Differential panel - Peritoneal fluid | LOINC | TRUE |  | 0.923 | 0 |
| 3020775 | Erythrocytes [#/volume] in Pleural fluid by Automated count | LOINC | TRUE | 10*9/L | 0.922 | 17,540 |
| 3010409 | Erythrocytes [#/volume] in Cerebral spinal fluid by Manual count | LOINC | TRUE | 10*9/L | 0.920 | 14,509,840 |
| 3044282 | Cell count and Differential panel - Pleural fluid | LOINC | TRUE |  | 0.918 | 0 |
| 3034840 | Erythrocytes [#/volume] in Pericardial fluid | LOINC | TRUE | 10*6/L | 0.912 | 1,480 |
| 3026237 | Erythrocytes [#/volume] in Body fluid by Manual count | LOINC | TRUE | 10*9/L | 0.910 | 228,560 |
| 40770429 | Erythrocytes [#/volume] in Pleural fluid from Fetus | LOINC | TRUE | 10*6/L | 0.910 | 0 |
| 3015637 | Nucleated erythrocytes [#/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*6/L | 0.901 | 0 |
| 3003159 | Erythrocytes [#/volume] in Body fluid by Automated count | LOINC | TRUE | 10*9/L | 0.901 | 80,110 |
| 3002864 | Erythrocytes [#/volume] in Urine by Automated count | LOINC | TRUE | 10*6/L | 0.900 | 4,886,040 |
| 40761550 | Erythrocyte clumps [#/area] in Urine sediment by Microscopy high power field | LOINC | TRUE | /[HPF] | 0.898 | 84,430 |
| 3001695 | Erythrocytes [#/volume] in Urine by Manual count | LOINC | TRUE | 10*6/L | 0.898 | 221,540 |
| 40761545 | Erythrocytes.dysmorphic [Presence] in Urine sediment by Light microscopy | LOINC | TRUE |  | 0.897 | 151,950 |
| 40757361 | Cell count and Diff panel with Gluc and Prot - Cerebral spinal fluid | LOINC | TRUE |  | 0.893 | 0 |
| 4016234 | Cell count, pleural fluid | SNOMED | TRUE |  | 0.892 | 0 |
| 3040005 | Erythroid cells [#/volume] in Blood or Marrow | LOINC | TRUE | 10*9/L | 0.891 | 0 |
| 42870590 | Cell count panel - Pericardial fluid | LOINC | TRUE |  | 0.891 | 0 |
| 3045424 | Erythrocytes [Presence] in Urine | LOINC | TRUE |  | 0.889 | 10,082,680 |
| 3028129 | Nucleated erythrocytes [#/volume] in Body fluid | LOINC | TRUE | 10*9/L | 0.888 | 12,080 |
| 3052191 | Erythrocytes [#/volume] in Cord blood | LOINC | TRUE | 10*15/L | 0.886 | 0 |
| 1092445 | Erythrocytes [#/area] in Urine sediment | LOINC | TRUE | /[HPF] | 0.884 | 0 |
| 3009105 | Erythrocytes [#/volume] in Urine by Test strip | LOINC | TRUE | 10*6/L | 0.883 | 21,201,480 |
| 3020416 | Erythrocytes [#/volume] in Blood by Automated count | LOINC | TRUE | 10*12/L | 0.879 | 220,404,730 |
| 4016233 | Cell count, peritoneal fluid | SNOMED | TRUE |  | 0.878 | 0 |
| 40760857 | Erythrocytes [#/volume] in Urine by Automated test strip | LOINC | TRUE | 10*6/L | 0.876 | 211,150 |
| 3027017 | Erythrocytes [#/volume] in Blood by Manual count | LOINC | TRUE | 10*12/L | 0.875 | 83,150 |
| 1091059 | Erythrocytes [Presence] in Urine sediment | LOINC | TRUE |  | 0.870 | 0 |
| 40763641 | Cell count and Differential panel - Peritoneal dialysis fluid | LOINC | TRUE |  | 0.870 | 0 |
| 3034578 | Cells Counted Total [#] in Body fluid | LOINC | TRUE | 1 | 0.869 | 111,490 |
| 3001490 | Nucleated erythrocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.864 | 33,315,770 |
| 4281824 | Cell count and differential, peritoneal fluid | SNOMED | TRUE |  | 0.862 | 0 |
| 40761861 | Erythrocytes [#/area] in Semen by Microscopy high power field | LOINC | TRUE | /[HPF] | 0.861 | 4,230 |
| 3029409 | Erythrocytes [#/area] in Synovial fluid by Light microscopy | LOINC | TRUE | /[HPF] | 0.861 | 0 |
| 4220540 | Cell count and differential, pleural fluid | SNOMED | TRUE |  | 0.860 | 0 |
| 3047130 | Erythrocytes [#/volume] in Cerebral spinal fluid by Manual count --3rd tube | LOINC | TRUE | 10*6/L | 0.859 | 0 |
| 3010189 | Epithelial cells [#/area] in Urine sediment by Microscopy high power field | LOINC | TRUE | /[HPF] | 0.858 | 71,435,870 |
| 3041096 | Erythrocytes [Presence] in Urine by Automated | LOINC | TRUE |  | 0.857 | 3,715,640 |
| 40760950 | Erythrocytes [#/volume] in Dialysis fluid by Automated count | LOINC | TRUE | 10*12/L | 0.856 | 0 |
| 3043031 | Erythrocytes [#/volume] in Cerebral spinal fluid by Manual count --4th tube | LOINC | TRUE | 10*6/L | 0.855 | 0 |
| 3021589 | Normoblasts [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.854 | 186,550 |
| 46235775 | Erythrocytes [#/volume] in Cerebral spinal fluid by Manual count --1st tube | LOINC | TRUE | 10*6/L | 0.853 | 0 |
| 37397907 | Pleural fluid cell count | SNOMED | TRUE |  | 0.853 | 0 |
| 4014487 | Cell count, cerebrospinal fluid | SNOMED | TRUE |  | 0.852 | 57,690 |
| 44817126 | Erythrocytes [#/area] in Synovial fluid by Microscopy high power field | LOINC | TRUE | /[HPF] | 0.852 | 0 |
| 3038646 | Erythrocytes [#/volume] in Dialysis fluid by Manual count | LOINC | TRUE | 10*12/L | 0.851 | 1,640 |
| 40765174 | Nucleated erythrocytes [#/volume] in Cerebral spinal fluid by Automated count | LOINC | TRUE | 10*6/L | 0.850 | 0 |
| 3048402 | Erythrocytes [#/area] in Urine sediment by Automated count | LOINC | TRUE | /[HPF] | 0.849 | 1,298,800 |
| 3046467 | Erythrocytes [#/volume] in Cerebral spinal fluid by Manual count --2nd tube | LOINC | TRUE | 10*6/L | 0.849 | 0 |
| 3044941 | Cell count panel - Synovial fluid | LOINC | TRUE |  | 0.849 | 2,680 |
| 3011397 | Hemoglobin [Presence] in Urine by Test strip | LOINC | TRUE |  | 0.847 | 39,235,080 |
| 3025298 | Erythrocytes [#/volume] in Pericardial fluid by Manual count | LOINC | TRUE | 10*6/L | 0.847 | 3,210 |
| 1988124 | Erythrocytes.dysmorphic [Presence] in Urine sediment by Computer assisted method | LOINC | TRUE |  | 0.846 | 0 |
| 40765175 | Nucleated erythrocytes [#/volume] in Synovial fluid by Automated count | LOINC | TRUE | 10*6/L | 0.845 | 0 |
| 40771454 | Erythrocytes [#/volume] by Light microscopy in Urine sediment collected for unspecified duration | LOINC | TRUE | 10*6/L | 0.842 | 0 |
| 3044039 | Cell count panel - Body fluid | LOINC | TRUE |  | 0.842 | 35,050 |
| 4286658 | Cell count and differential, cerebrospinal fluid | SNOMED | TRUE |  | 0.841 | 135,040 |
| 3042421 | RBC casts [#/area] in Urine sediment by Microscopy high power field | LOINC | TRUE | /[HPF] | 0.839 | 2,001,330 |
| 40762348 | Cell count and Differential panel - Pericardial fluid | LOINC | TRUE |  | 0.839 | 0 |
| 3046030 | Erythrocytes [Presence] in Urine sediment by Light microscopy | LOINC | TRUE |  | 0.835 | 827,210 |
| 3051266 | Erythrocytes.non-dysmorphic [Presence] in Urine sediment by Light microscopy | LOINC | TRUE |  | 0.834 | 0 |
| 3037520 | Pronormoblasts [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.831 | 0 |
| 3035211 | Cells Counted Total [#] in Peritoneal fluid | LOINC | TRUE | 1 | 0.829 | 11,100 |
| 3028053 | Eosinophils [#/area] in Urine sediment by Microscopy high power field | LOINC | TRUE | /[HPF] | 0.829 | 28,720 |
| 4212803 | Bone marrow aspirate examination | SNOMED | TRUE |  | 0.825 | 0 |
| 3032724 | Siderocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.823 | 0 |
| 3004206 | Cells Counted Total [#] in Cerebral spinal fluid | LOINC | TRUE | 1 | 0.820 | 215,500 |
| 3005792 | Cells identified in Body fluid | LOINC | TRUE |  | 0.819 | 9,390 |
| 3048879 | Bone marrow aspiration report | LOINC | TRUE |  | 0.817 | 6,490 |
| 4241221 | Cell count, body fluid | SNOMED | TRUE |  | 0.817 | 2,502,160 |
| 3040249 | Reticulocytes.mature [#/volume] in Blood | LOINC | TRUE | 10*3/L | 0.808 | 0 |
| 3023520 | Reticulocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.808 | 2,797,090 |
| 3043133 | Erythrocytes.dysmorphic [#/volume] in Urine by Light microscopy | LOINC | TRUE | 10*6/L | 0.807 | 63,330 |
| 4014489 | Cell count, urine | SNOMED | TRUE |  | 0.803 | 0 |
| 3008151 | Cells [#/volume] in Body fluid by Manual count | LOINC | TRUE | 10*9/L | 0.797 | 16,870 |
| 37399247 | CSF (cerebrospinal fluid) cell count | SNOMED | TRUE |  | 0.797 | 0 |
| 40760861 | Hemoglobin [Presence] in Urine by Automated test strip | LOINC | TRUE |  | 0.797 | 754,820 |
| 1988796 | Erythrocytes.non-dysmorphic [Presence] in Urine sediment by Computer assisted method | LOINC | TRUE |  | 0.795 | 0 |
| 3038315 | Erythrocytes.dysmorphic/Erythrocytes in Urine sediment by Light microscopy | LOINC | TRUE | % | 0.795 | 94,110 |
| 37169914 | Cell count in fluid | SNOMED | TRUE |  | 0.788 | 0 |
| 4016232 | Manual cell count, body fluid | SNOMED | TRUE |  | 0.788 | 0 |
| 1077392 | Presence of erythrocytes in urine | SNOMED | TRUE |  | 0.785 | 0 |
| 40761572 | Other cells [#] in Body fluid by Manual count | LOINC | TRUE | 1 | 0.784 | 34,080 |
| 3044045 | Cell count and Differential panel - Body fluid | LOINC | TRUE |  | 0.780 | 130,020 |
| 46234829 | Other cells/Leukocytes in Body fluid by Manual count | LOINC | TRUE | % | 0.779 | 15,480 |
| 40770435 | Cells Counted Total [#] in Bronchial specimen | LOINC | TRUE | 1 | 0.779 | 2,620 |
| 36304340 | Urinary cell count CNAMTS panel - 3 hour Urine | LOINC | TRUE |  | 0.774 | 0 |
| 3029287 | Urinalysis microscopic panel [#/volume] - Urine by Automated count | LOINC | TRUE |  | 0.773 | 131,020 |
| 1988274 | Cells Counted Total [#] in Bronchoalveolar lavage | LOINC | TRUE | 1 | 0.771 | 0 |
| 3043714 | Erythrocytes [Presence] in Stool | LOINC | TRUE |  | 0.770 | 15,200 |
| 40761535 | Cells panel - Urine sediment | LOINC | TRUE |  | 0.767 | 0 |
| 3041668 | Urinalysis microscopic panel [#/area] - Urine sediment by Automated count | LOINC | TRUE |  | 0.745 | 69,690 |
| 3045142 | Bone marrow Pathology biopsy report | LOINC | TRUE |  | 0.703 | 10,470 |
| 43530786 | Microscopic cytologic examination of specimen from female genital tract | SNOMED | TRUE |  | 0.697 | 174,020 |
| 3011241 | Epithelial cells [Presence] in Vaginal fluid by Wet preparation | LOINC | TRUE |  | 0.693 | 3,590 |
| 44786882 | Other observations in Bone marrow Narrative | LOINC | TRUE |  | 0.685 | 0 |
| 4192429 | Bone marrow trephine examination | SNOMED | TRUE |  | 0.684 | 0 |
| 40760874 | Microscopic exam [Interpretation] of Bone marrow by Cytology | LOINC | TRUE |  | 0.683 | 2,770 |
| 4258831 | Microscopic examination of vaginal Papanicolaou smear | SNOMED | TRUE |  | 0.682 | 162,980 |
| 3040595 | Microscopic observation [Identifier] in Vaginal fluid by Cyto stain.thin prep | LOINC | TRUE |  | 0.682 | 0 |
| 40768802 | Bone marrow Pathology biopsy report Narrative | LOINC | TRUE |  | 0.682 | 0 |
| 44786887 | Cellularity assessment in Bone marrow Narrative | LOINC | TRUE |  | 0.681 | 1,390 |
| 4043761 | Bone marrow examination | SNOMED | TRUE |  | 0.679 | 803,960 |
| 4243800 | Bone marrow staining and interpretation | SNOMED | TRUE |  | 0.677 | 634,320 |
| 3045744 | Candida sp identified in Vaginal fluid by Cyto stain | LOINC | TRUE |  | 0.673 | 30,830 |
| 3050380 | Cytology report of Cervical or vaginal smear or scraping Cyto stain | LOINC | TRUE |  | 0.666 | 1,477,760 |
| 3043090 | Cervical AndOr vaginal cytology study | LOINC | TRUE |  | 0.662 | 140,080 |
| 3028208 | Granulocytes/Leukocytes in Vaginal fluid | LOINC | TRUE | % | 0.661 | 0 |
| 3034773 | Microscopic observation [Identifier] in Vaginal fluid by Non-gynecological cytology method | LOINC | TRUE |  | 0.659 | 0 |
| 3038262 | Epithelial cells.parabasal [Presence] in Vaginal fluid by Light microscopy | LOINC | TRUE |  | 0.657 | 1,010 |
| 3031958 | Clinical finding present [Identifier] Population Investigation | LOINC | TRUE |  | 0.650 | 0 |
| 3031172 | Patient physical | LOINC | TRUE |  | 0.650 | 0 |
| 3015434 | Physical findings of Pupil | LOINC | TRUE |  | 0.630 | 0 |
| 3029137 | Clinical finding present [Identifier] Population Narrative Investigation | LOINC | TRUE |  | 0.629 | 0 |
| 3013755 | Physical findings of Calf | LOINC | TRUE |  | 0.617 | 0 |
| 3019591 | Physical findings of Chest | LOINC | TRUE |  | 0.616 | 0 |
| 3026673 | Physical findings of General status | LOINC | TRUE |  | 0.615 | 0 |
| 3004956 | Physical findings of Heart | LOINC | TRUE |  | 0.612 | 0 |
| 3013303 | Physical findings of Lung | LOINC | TRUE |  | 0.608 | 0 |
| 3016331 | Physical findings of Chest Narrative | LOINC | TRUE |  | 0.600 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3809 | -syto |  |  | 5695 | 4049 | 100% | name | 100 |  |  | N[356];A[16];AA[838] | -Irtosolututkimus, muu |  |  | Cells Counted and identified in Body fluid |
| 3810 | as-eryt | e6/l | e6/l | 2136 | 1197 | 82% | name+unit+values | 0 | [67, 200, 380, 600, 1000, 1530, 2690, 5000, 14000] |  | N[632];A[381] | As-Erytrosyytit | Ascitic fluid |  | Erythrocytes [#/volume] in Peritoneal fluid |
| 3811 | as-eryt |  |  | 471 | 255 | 18% | name | 85.99 |  |  | N[13];H[7] | As-Erytrosyytit | Ascitic fluid |  | Erythrocytes [#/volume] in Peritoneal fluid |
| 3812 | as-syto |  |  | 5451 | 4725 | 100% | name | 100 |  |  | N[974];A[33];AA[804] | As-Peritoneaalinesteen irtosolututkimus | Ascitic fluid |  | Cell count panel - Peritoneal fluid |
| 3813 | b-erybla | e9/l | e9/l | 1256425 | 99802 | 99% | name+unit+values | 0.31 | [0, 0, 0, 0, 0, 0, 0, 0, 0] | AF[0,0.02] AM[0,0.02] MF[0,0.02] MM[0,0.02] | N[228338];A[31312];H[8345] |  | Blood |  | Erythroblasts [#/volume] in Blood |
| 3814 | b-erybla |  |  | 16161 | 9888 | 1% | name | 100 |  | AF[0,0.02] AM[0,0.02] MF[0,0.02] | N[1220];A[21] |  | Blood |  | Erythroblasts [#/volume] in Blood |
| 3815 | b-eryt | e12/l | e12/l | 11537204 | 476727 | 99% | name+unit+values | 0.02 | [3.3, 3.7, 3.96, 4.17, 4.33, 4.5, 4.65, 4.82, 5.08] | AF[3.9,5.2] AM[4.27,5.7] MF[3.96,5.21] MM[4.1,5.31] | N[2135867];A[2720489];L[1341883];H[106809];HH[150] | B -Erytrosyytit | Blood |  | Erythrocytes [#/volume] in Blood |
| 3816 | b-eryt | e9/l | e9/l | 777 | 638 | 0% | name+unit+values | 0 | [3.9, 4.18, 4.34, 4.46, 4.57, 4.68, 4.82, 4.96, 5.17] |  | N[646] | B -Erytrosyytit | Blood |  | Erythrocytes [#/volume] in Blood |
| 3817 | b-eryt |  |  | 94422 | 42583 | 1% | name | 100 |  | AF[3.9,5.2] AM[4.26,5.7] MF[3.93,5.22] MM[4.17,5.45] | N[2646];A[21476];L[252];H[14] | B -Erytrosyytit | Blood |  | Erythrocytes [#/volume] in Blood |
| 3818 | b-erytbl | e9/l | e9/l | 1110 | 613 | 34% | name+unit+values | 0 | [0, 0, 0, 0, 0, 0, 0, 0, 0] | AF[,0.02] AM[,0.02] | N[1110] |  | Blood |  | Erythroblasts [#/volume] in Blood |
| 3819 | b-erytbl |  |  | 619 | 275 | 19% | name+values | 56.06 | [0, 0, 0, 0, 0, 0, 0, 0, 0] |  | A[87] |  | Blood |  | Erythroblasts [#/volume] in Blood |
| 3820 | b-erytp | e12/l | e12/l | 7635 | 4767 | 100% | name+unit+values | 0 | [4.07, 4.3, 4.4, 4.5, 4.67, 4.8, 4.9, 5, 5.29] | AF[3.86,5.2] AM[4.22,5.7] MF[3.85,5.2] MM[4.2,5.7] | N[1167];L[576];H[241] |  | Blood |  | Erythrocytes [#/volume] in Blood |
| 3821 | b-erytp |  |  | 13 | 12 | 0% | name | 100 |  |  |  |  | Blood |  | Erythrocytes [#/volume] in Blood |
| 3822 | bf-syto |  |  | 5928 | 5183 | 100% | name | 100 |  |  | N[393];A[34];AA[244] | Bf-Bronkuseritteen irtosolututkimus | Bronchial fluid |  | Cell count panel - Bronchial fluid |
| 3823 | bm-notto |  |  | 364 | 338 | 100% | name | 100 |  |  | N[19] |  | Bone marrow |  | Bone marrow aspirate findings |
| 3824 | e-erytbla | e9/l | e9/l | 20587 | 2926 | 97% | name+unit+values | 0 | [0, 0, 0, 0, 0, 0, 0, 0, 0.01] | AF[,0.02] AM[,0.02] | A[397] |  | Erythrocyte |  | Erythroblasts [#/volume] in Blood |
| 3825 | e-erytbla |  |  | 730 | 492 | 3% | name | 100 |  | AF[,0.02] AM[,0.02] |  |  | Erythrocyte |  | Erythroblasts [#/volume] in Blood |
| 3826 | eryt | e6/l | e6/l | 10128 | 5945 | 91% | name+unit+values | 0 | [3.7, 6, 7.8, 9.7, 11.7, 13.8, 17, 23.5, 43.4] | AF[0,20] AM[0,20] | A[339];H[2089];HH[41] |  |  |  | Erythrocytes [#/volume] in Body fluid |
| 3827 | fl-notto |  |  | 21 | 21 | 100% | name | 100 |  |  | N[10] |  | Vaginal discharge |  | Cytology findings in Vaginal fluid |
| 3828 | li-eryt | e6/l | e6/l | 15593 | 10512 | 97% | name+unit+values | 0.12 | [0, 0, 1, 2, 4, 12, 47, 230, 2145] | AF[0,0.27] AM[0,0.27] MF[0,0.74] MM[0,0.14] | N[1460];A[7387];H[2924] | Li-Erytrosyytit | Cerebrospinal fluid |  | Erythrocytes [#/volume] in Cerebral spinal fluid |
| 3829 | li-eryt |  |  | 549 | 477 | 3% | name+values | 73.04 | [0, 0, 0, 0, 2, 6, 15, 74, 530] | AF[0,0.98] AM[0,0.96] | A[156];H[46] | Li-Erytrosyytit | Cerebrospinal fluid |  | Erythrocytes [#/volume] in Cerebral spinal fluid |
| 3830 | li-syto |  |  | 1186 | 975 | 100% | name | 100 |  |  | N[198];AA[20] | Li-Likvorin irtosolututkimus | Cerebrospinal fluid |  | Cell count panel - Cerebral spinal fluid |
| 3831 | pd-eryt | e6/l | e6/l | 388 | 70 | 82% | name+unit+values | 0 | [1, 4, 9, 18, 35, 81, 109, 200, 500] |  | N[13] |  | Peritoneal dialysis fluid |  | Erythrocytes [#/volume] in Peritoneal dialysis fluid |
| 3832 | pd-eryt |  |  | 86 | 20 | 18% | name | 100 |  |  |  |  | Peritoneal dialysis fluid |  | Erythrocytes [#/volume] in Peritoneal dialysis fluid |
| 3833 | pf-eryt | e6/l | e6/l | 5833 | 4050 | 85% | name+unit+values | 0 | [300, 750, 1470, 2700, 5000, 8970, 16200, 36800, 109000] |  | N[2314];A[121] | Pf-Erytrosyytit | Pleural fluid |  | Erythrocytes [#/volume] in Pleural fluid |
| 3834 | pf-eryt |  |  | 1029 | 855 | 15% | name+values | 87.17 | [400, 700, 1188, 2000, 2800, 4600, 11700, 20600, 53300] |  | N[44] | Pf-Erytrosyytit | Pleural fluid |  | Erythrocytes [#/volume] in Pleural fluid |
| 3835 | pf-syto |  |  | 6855 | 4500 | 100% | name | 100 |  |  | N[919];A[33];AA[958] | Pf-Pleuranesteen irtosolututkimus | Pleural fluid |  | Cell count panel - Pleural fluid |
| 3836 | pt-notto |  |  | 2853 | 832 | 100% | name | 100 |  |  | N[34] |  | Patient |  | Clinical finding in Patient |
| 3837 | pt-notto1 |  |  | 126737 | 12262 | 100% | name | 100 |  |  | N[128] |  | Patient |  | Clinical finding in Patient |
| 3838 | sy-eryt | e6/l | e6/l | 3691 | 2729 | 60% | name+unit+values | 0 | [37, 106, 340, 814, 2100, 5600, 12000, 30000, 86500] | AF[0,2] AM[0,2] | N[71];A[1056];H[396];HH[228] | Sy-Erytrosyytit | Synovial fluid |  | Erythrocytes [#/volume] in Synovial fluid |
| 3839 | sy-eryt | e9/l | e9/l | 35 | 33 | 1% | name+unit | 0 |  |  |  | Sy-Erytrosyytit | Synovial fluid |  | Erythrocytes [#/volume] in Synovial fluid |
| 3840 | sy-eryt |  |  | 2452 | 1848 | 40% | name+values | 87.81 | [55, 180, 490, 1310, 2090, 4000, 8620, 20400, 66000] | AF[0,0.25] | N[153];A[37];H[58];HH[70] | Sy-Erytrosyytit | Synovial fluid |  | Erythrocytes [#/volume] in Synovial fluid |
| 3841 | u-eryt | e6/l | e6/l | 457553 | 135616 | 95% | name+unit+values | 0.07 | [1.3, 3, 5, 7, 9.5, 13, 20, 36, 120] | AF[0,14.6] AM[0,14.65] MF[0,14.9] MM[0,14.36] | N[100205];A[74783];H[73843] | U -Erytrosyytit | Urine |  | Erythrocytes [#/volume] in Urine |
| 3842 | u-eryt | u/field | u/field | 3775 | 2014 | 1% | name+unit+values | 0.74 | [0, 0, 0, 0, 1, 1, 2, 3, 5] | AF[0,2] AM[0,2] | N[1291];A[102];H[19] | U -Erytrosyytit | Urine |  | Erythrocytes [#/area] in Urine sediment by Microscopy high power field |
| 3843 | u-eryt |  |  | 19189 | 12395 | 4% | name | 100 |  | AF[0,13.89] AM[0,13.67] MF[0,15.68] MM[0,14.62] | N[2528];A[4108];H[3595] | U -Erytrosyytit | Urine |  | Erythrocytes [#/volume] in Urine |
| 3844 | u-eryt-o | estimate | estimate | 112171 | 40237 | 24% | name+unit+values | 5.39 | [0, 0, 0, 0, 0, 0, 0, 0, 0] |  | N[5959] | U -Erytrosyytit (kval) | Urine | Qualitative test (also semi-quantitative) | Erythrocytes [Presence] in Urine by Test strip |
| 3845 | u-eryt-o |  |  | 352839 | 123314 | 76% | name+values | 69.24 | [0, 0, 0, 1, 1, 1, 2, 2, 3] |  | N[36461];A[47727] | U -Erytrosyytit (kval) | Urine | Qualitative test (also semi-quantitative) | Erythrocytes [Presence] in Urine by Test strip |
| 3846 | u-eryt. | e6/l | e6/l | 10 | 8 | 3% | name+unit | 0 |  |  |  |  | Urine |  | Erythrocytes [#/volume] in Urine |
| 3847 | u-eryt. |  |  | 320 | 290 | 97% | name+values | 1.25 | [2.6, 3.8, 4.4, 5.7, 7.3, 10.2, 13.2, 22.4, 76.8] |  |  |  | Urine |  | Erythrocytes [#/volume] in Urine |
| 3848 | u-erytdys |  |  | 362 | 323 | 100% | name | 100 |  |  | N[23];A[16] | U -Erytrosyytit, dysmorfiset | Urine |  | Dysmorphic erythrocytes [Presence] in Urine |
| 3849 | u-erytla | e6/l | e6/l | 2595 | 1462 | 97% | name+unit+values | 0.04 | [5, 6, 8, 9, 12, 15, 20, 31, 73] | AF[,20] AM[,20] | A[841] |  | Urine |  | Erythrocytes [#/volume] in Urine |
| 3850 | u-erytla |  |  | 83 | 69 | 3% | name | 100 |  | AF[,20] AM[,20] | A[18] |  | Urine |  | Erythrocytes [#/volume] in Urine |
| 3851 | u-syto |  |  | 31936 | 12050 | 100% | name | 100 |  |  | N[6847];A[45];AA[330] | U -Virtsan irtosolututkimus | Urine |  | Cell count panel - Urine |

