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
Here is group 130.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3001604 | Monocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 1.000 | 263,055,230 |
| 3019069 | Monocytes/Leukocytes in Blood | LOINC | TRUE | % | 1.000 | 276,690,310 |
| 3037577 | Monocytes/Leukocytes in Cerebral spinal fluid | LOINC | TRUE | % | 1.000 | 68,730 |
| 3031199 | Monocytes+Macrophages/Leukocytes in Pleural fluid | LOINC | TRUE | % | 1.000 | 0 |
| 3010095 | Monocytes+Macrophages/Leukocytes in Synovial fluid | LOINC | TRUE | % | 1.000 | 4,660 |
| 3012215 | Mononuclear cells/Leukocytes in Synovial fluid | LOINC | TRUE | % | 1.000 | 8,420 |
| 3017181 | Myelocytes/Leukocytes in Blood | LOINC | TRUE | % | 1.000 | 7,261,480 |
| 3021440 | Promyelocytes/Leukocytes in Blood | LOINC | TRUE | % | 1.000 | 7,261,480 |
| 3005895 | Myoglobin [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 1.000 | 972,310 |
| 3035109 | Mycobacterium sp DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.966 | 7,670 |
| 3026397 | Monocytes+Macrophages/Leukocytes in Cerebral spinal fluid | LOINC | TRUE | % | 0.953 | 40,970 |
| 3043387 | Monocytes/Leukocytes in Pleural fluid | LOINC | TRUE | % | 0.948 | 78,870 |
| 3009361 | Monocytes/Leukocytes in Synovial fluid | LOINC | TRUE | % | 0.937 | 11,070 |
| 3005702 | Mycobacterium sp identified in Specimen by Organism specific culture | LOINC | TRUE |  | 0.929 | 492,150 |
| 40760006 | Myoglobin [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.924 | 0 |
| 42529223 | Myoglobin [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | ug/L | 0.921 | 0 |
| 3014639 | Mycobacterium sp DNA [Presence] in Bronchial specimen by NAA with probe detection | LOINC | TRUE |  | 0.916 | 0 |
| 3029170 | Macrophages/Leukocytes in Synovial fluid | LOINC | TRUE | % | 0.915 | 39,950 |
| 3033575 | Monocytes [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 0.915 | 137,788,160 |
| 4077505 | Myelocytes in blood | SNOMED | TRUE |  | 0.914 | 0 |
| 3019711 | Mycobacterium sp DNA [Presence] in Sputum by NAA with probe detection | LOINC | TRUE |  | 0.912 | 0 |
| 3011423 | Mycobacterium sp identified in Isolate | LOINC | TRUE |  | 0.910 | 9,020 |
| 3028502 | Macrophages/Leukocytes in Cerebral spinal fluid | LOINC | TRUE | % | 0.908 | 8,950 |
| 3015893 | Mycobacterium sp DNA [Presence] in Urine by NAA with probe detection | LOINC | TRUE |  | 0.907 | 0 |
| 3001525 | Mycobacterium sp DNA [Presence] in Tissue by NAA with probe detection | LOINC | TRUE |  | 0.906 | 0 |
| 3033306 | Mononuclear cells/Leukocytes in Cerebral spinal fluid | LOINC | TRUE | % | 0.904 | 85,270 |
| 3039367 | Monocytes+Macrophages/Leukocytes in Blood | LOINC | TRUE | % | 0.904 | 0 |
| 3024394 | Myelocytes/Leukocytes in Body fluid | LOINC | TRUE | % | 0.901 | 754,790 |
| 3034107 | Monocytes [#/volume] in Blood by Manual count | LOINC | TRUE | 10*9/L | 0.901 | 2,504,440 |
| 3014162 | Mycobacterium tuberculosis DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.899 | 32,500 |
| 3016649 | Mycobacterium sp identified in Tissue by Organism specific culture | LOINC | TRUE |  | 0.899 | 12,170 |
| 647588 | Myoglobin [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.898 | 0 |
| 3051245 | Myoglobin [Mass/volume] in Blood | LOINC | TRUE | ug/L | 0.898 | 9,000 |
| 3027467 | Mycoplasma sp DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.898 | 43,790 |
| 3027544 | Mycobacterium sp identified in Sputum by Organism specific culture | LOINC | TRUE |  | 0.896 | 513,680 |
| 3037194 | Monocytes/Leukocytes in Cerebral spinal fluid by Manual count | LOINC | TRUE | % | 0.895 | 2,971,760 |
| 3025955 | Monocytes+Macrophages/Leukocytes in Pleural fluid by Manual count | LOINC | TRUE | % | 0.895 | 14,930 |
| 3013388 | Monocytes+Macrophages/Leukocytes in Synovial fluid by Manual count | LOINC | TRUE | % | 0.891 | 21,420 |
| 3013286 | Monocytes+Macrophages [Presence] in Pleural fluid by Light microscopy | LOINC | TRUE |  | 0.890 | 0 |
| 3048086 | Mycobacterium tuberculosis complex DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.889 | 38,380 |
| 3015479 | Mycobacterium sp identified in Blood by Organism specific culture | LOINC | TRUE |  | 0.888 | 18,300 |
| 3038104 | Monocytes/Leukocytes in Body fluid | LOINC | TRUE | % | 0.888 | 2,797,130 |
| 3031435 | Monocytes+Macrophages [#/volume] in Pleural fluid | LOINC | TRUE | 10*9/L | 0.888 | 0 |
| 3031141 | Monocytes [#/volume] in Body fluid | LOINC | TRUE | 10*9/L | 0.887 | 1,329,820 |
| 3009490 | Mononuclear cells/Leukocytes in Synovial fluid by Manual count | LOINC | TRUE | % | 0.887 | 33,060 |
| 1092318 | Mycobacterium sp identified in Pus by Organism specific culture | LOINC | TRUE |  | 0.887 | 0 |
| 3023316 | Promyelocytes/Leukocytes in Body fluid | LOINC | TRUE | % | 0.884 | 7,400 |
| 3031781 | Immature monocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.884 | 0 |
| 37171080 | Myoglobin mass concentration in serum | SNOMED | TRUE |  | 0.883 | 0 |
| 1469540 | Mycobacterium sp identified in Skin by Organism specific culture | LOINC | TRUE |  | 0.881 | 0 |
| 3015241 | Mycobacterium sp identified in Aspirate by Organism specific culture | LOINC | TRUE |  | 0.881 | 4,080 |
| 44787042 | Monocytes [#/volume] in Cord blood | LOINC | TRUE | 10*9/L | 0.881 | 0 |
| 42868528 | Mononuclear cells/Leukocytes in Synovial fluid by Automated count | LOINC | TRUE | % | 0.880 | 0 |
| 3008258 | Mycobacterium sp identified in Body fluid by Organism specific culture | LOINC | TRUE |  | 0.879 | 11,000 |
| 3013084 | Monocytes Abnormal/Leukocytes in Blood | LOINC | TRUE | % | 0.879 | 0 |
| 3002179 | Metamyelocytes/Leukocytes in Blood | LOINC | TRUE | % | 0.878 | 8,706,620 |
| 3014630 | Monocytes+Macrophages [Presence] in Synovial fluid by Light microscopy | LOINC | TRUE |  | 0.878 | 0 |
| 3011066 | Myoglobin [Mass/volume] in Urine | LOINC | TRUE | ug/L | 0.878 | 42,840 |
| 1092208 | Mycobacterium sp identified in Stool by Organism specific culture | LOINC | TRUE |  | 0.876 | 0 |
| 1092234 | Monocytes [#/volume] in Blood by Flow cytometry (FC) | LOINC | TRUE | 10*9/L | 0.874 | 0 |
| 3013432 | Monocytes+Macrophages/Leukocytes in Cerebral spinal fluid by Manual count | LOINC | TRUE | % | 0.872 | 36,710 |
| 3031457 | Monocytes+Macrophages [#/volume] in Synovial fluid | LOINC | TRUE | 10*9/L | 0.871 | 0 |
| 3028048 | Mycobacterium tuberculosis DNA [Presence] in Bronchial specimen by NAA with probe detection | LOINC | TRUE |  | 0.870 | 1,200 |
| 3014695 | Myeloblasts/Leukocytes in Blood | LOINC | TRUE | % | 0.869 | 0 |
| 3020951 | Lymphocytes/Leukocytes in Cerebral spinal fluid | LOINC | TRUE | % | 0.869 | 68,730 |
| 3001391 | Mycobacterium sp DNA [Presence] in Cerebral spinal fluid by NAA with probe detection | LOINC | TRUE |  | 0.868 | 0 |
| 3012671 | Monocytes+Macrophages/Leukocytes in Body fluid | LOINC | TRUE | % | 0.865 | 34,270 |
| 3026260 | Monocytes Abnormal [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.865 | 7,850 |
| 3033861 | Mononuclear cells/Leukocytes in Body fluid | LOINC | TRUE | % | 0.863 | 28,650 |
| 3034459 | Mononuclear cells/Leukocytes in Pleural fluid | LOINC | TRUE | % | 0.862 | 36,910 |
| 3018562 | Neutrophils/Leukocytes in Cerebral spinal fluid | LOINC | TRUE | % | 0.862 | 68,730 |
| 3020829 | Basophils/Leukocytes in Cerebral spinal fluid | LOINC | TRUE | % | 0.860 | 88,090 |
| 3031805 | Promonocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.858 | 66,730 |
| 3031189 | Monocytes+Macrophages/Leukocytes in Peritoneal fluid | LOINC | TRUE | % | 0.857 | 0 |
| 3006346 | Myoglobin [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.855 | 132,490 |
| 3032360 | Lymphocytes+Monocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.853 | 0 |
| 3000541 | Mononuclear cells [#/volume] in Synovial fluid | LOINC | TRUE | 10*9/L | 0.853 | 6,570 |
| 3011587 | Promyelocytes/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.852 | 888,630 |
| 3018229 | Myelocytes/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.850 | 1,870,090 |
| 3035768 | Promonocytes/Leukocytes in Blood | LOINC | TRUE | % | 0.850 | 191,190 |
| 43055312 | Mononuclear cells/Leukocytes [Pure number fraction] in Synovial fluid by Manual count | LOINC | TRUE |  | 0.843 | 0 |
| 3011948 | Monocytes/Leukocytes in Blood by Automated count | LOINC | TRUE | % | 0.839 | 162,710,420 |
| 3022407 | Monocytes/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.838 | 9,813,340 |
| 3031793 | Immature monocytes/Leukocytes in Blood | LOINC | TRUE | % | 0.838 | 0 |
| 3020837 | Myoglobin [Mass/volume] in 24 hour Urine | LOINC | TRUE | ug/L | 0.837 | 0 |
| 44787068 | Myelocytes.neutrophilic/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.833 | 0 |
| 3027359 | Monocytes/Leukocytes in Urine | LOINC | TRUE | % | 0.831 | 0 |
| 3022709 | Promyelocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.826 | 1,606,090 |
| 3964927 | Monocytes/Leukocytes in Blood by Flow cytometry (FC) | LOINC | TRUE | % | 0.823 | 0 |
| 36770405 | Myelocytes | Cancer Modifier | TRUE |  | 0.821 | 0 |
| 36768344 | Promyelocytes | Cancer Modifier | TRUE |  | 0.807 | 0 |
| 37171097 | Myoglobin mass concentration in urine | SNOMED | TRUE |  | 0.792 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3620 | -mono | % | ratio | 1159 | 333 | 100% | name+unit+values | 0 | [0.069, 0.078, 0.084, 0.089, 0.096, 0.102, 0.11, 0.119, 0.139] |  | A[495] |  |  |  | Monocytes/Leukocytes in Blood |
| 3621 | -myconho |  |  | 7 | 6 | 100% | name | 100 |  |  |  | -Mycobacterium, nukleiinihappo (kval) |  |  | Mycobacterium sp [Presence] in Specimen by NAA with probe detection |
| 3622 | -mycoty |  |  | 540 | 342 | 100% | name | 100 |  |  | N[52] | -Mycobacterium, tyypitys |  |  | Mycobacterium sp identified in Isolate by Organism specific culture |
| 3623 | b-mono | % | % | 4619 | 1317 | 6% | name+unit+values | 0 | [6, 7, 8, 9, 9.3, 10, 11, 12, 14] | AF[1,11] AM[1,11] MF[1,11] | A[625] |  | Blood |  | Monocytes/Leukocytes in Blood |
| 3624 | b-mono | e9/l | e9/l | 69738 | 13435 | 94% | name+unit+values | 0 | [0.33, 0.4, 0.49, 0.5, 0.6, 0.62, 0.7, 0.8, 0.94] | AF[0.19,0.83] AM[0.19,0.83] MF[0.2,0.84] MM[0.21,0.82] | N[12097];A[10880];L[18];H[737] |  | Blood |  | Monocytes [#/volume] in Blood |
| 3625 | b-monocyt | % | % | 8 | 7 | 100% | name+unit | 0 |  |  |  |  | Blood |  | Monocytes/Leukocytes in Blood |
| 3626 | b-monos | % | % | 21583 | 13919 | 1% | name+unit+values | 0 | [5.9, 7, 7.6, 8.1, 9, 9.7, 10.4, 11.4, 13] | AF[1.21,11.2] AM[1.21,11.21] MF[1.2,10.2] MM[1.83,11.83] | N[1142];A[127];L[14];H[3958] | B -Monosyytit | Blood |  | Monocytes/Leukocytes in Blood |
| 3627 | b-monos | e9/l | e9/l | 1432238 | 222713 | 97% | name+unit+values | 0.02 | [0.33, 0.4, 0.47, 0.51, 0.57, 0.62, 0.7, 0.8, 0.94] | AF[0.2,0.81] AM[0.2,0.81] MF[0.17,0.75] MM[0.16,0.74] | N[360186];A[169170];L[8891];H[100118] | B -Monosyytit | Blood |  | Monocytes [#/volume] in Blood |
| 3628 | b-monos |  |  | 21037 | 8023 | 1% | name | 100 |  | AF[0.2,0.83] AM[0.2,0.82] MF[0.05,0.57] MM[0.04,0.56] | N[1446];A[1019];L[121];H[6] | B -Monosyytit | Blood |  | Monocytes [#/volume] in Blood |
| 3629 | l-lmono | % | % | 124 | 94 | 57% | name+unit+values | 0 | [5.8, 6.5, 6.9, 7.3, 7.9, 8.3, 9.3, 9.7, 10.6] | AF[1.78,9.44] AM[1.67,9.67] | N[93];A[31] |  | Leukocyte |  | Monocytes/Leukocytes in Blood |
| 3630 | l-mono | % | % | 65566 | 14530 | 97% | name+unit+values | 0 | [4, 6, 7, 8, 9, 9.2, 10, 11.6, 14] | AF[2.51,10.55] AM[2.42,10.62] MF[2.95,10.01] MM[3.04,9.96] | N[7418];A[19187];H[134] |  | Leukocyte |  | Monocytes/Leukocytes in Blood |
| 3631 | l-mono | e9/l | e9/l | 1397 | 432 | 2% | name+unit+values | 0 | [0.38, 0.45, 0.5, 0.55, 0.6, 0.67, 0.76, 0.89, 1.07] | AF[0.2,0.8] AM[0.2,0.8] | A[378] |  | Leukocyte |  | Monocytes [#/volume] in Blood |
| 3632 | l-mono |  |  | 348 | 193 | 1% | name | 100 |  | AF[1.86,10.57] AM[2.05,10.62] | N[33] |  | Leukocyte |  | Monocytes/Leukocytes in Blood |
| 3633 | l-mono+muu | % | % | 1440 | 1221 | 100% | name+unit+values | 0 | [4.6, 5.9, 6.9, 7.9, 8.7, 9.7, 10.7, 11.9, 13.9] | AF[2,12] AM[2,12] MF[2,12] MM[2,12] | L[6];H[279] |  | Leukocyte |  | Monocytes/Leukocytes in Blood |
| 3634 | l-mono-hy | % | % | 144 | 121 | 96% | name+unit+values | 1.39 | [3, 4, 5, 5, 5, 6, 7, 7, 8] |  | A[7] |  | Leukocyte |  | Monocytes/Leukocytes in Blood |
| 3635 | l-mono-hy |  |  | 6 | 6 | 4% | name | 100 |  |  |  |  | Leukocyte |  | Monocytes/Leukocytes in Blood |
| 3636 | l-mono-kd | % | % | 111 | 56 | 100% | name+unit | 0 |  | AM[1,8] | N[34];H[77] |  | Leukocyte |  | Monocytes/Leukocytes in Blood |
| 3637 | l-mono-m | % | % | 297 | 92 | 100% | name+unit+values | 0 | [1, 2.5, 3, 4, 5, 6, 7.5, 9.5, 12] |  | A[130] |  | Leukocyte | Supine (lying down) | Monocytes/Leukocytes in Blood |
| 3638 | l-monos | % | % | 476373 | 89779 | 98% | name+unit+values | 0.06 | [5.2, 7, 7.5, 8, 9, 10, 10.2, 11.8, 13] | AF[2.52,11.14] AM[2.49,11.14] MF[1.11,7.58] MM[0.92,6.91] | N[23508];A[90768];L[1503];H[13803];HH[43] |  | Leukocyte |  | Monocytes/Leukocytes in Blood |
| 3639 | l-monos | e9/l | e9/l | 2593 | 806 | 1% | name+unit+values | 0 | [0.33, 0.39, 0.45, 0.5, 0.54, 0.59, 0.65, 0.73, 0.87] | AF[0.2,0.8] AM[0.2,0.8] MF[0.2,0.8] | N[70];A[337] |  | Leukocyte |  | Monocytes [#/volume] in Blood |
| 3640 | l-monos |  |  | 6246 | 3467 | 1% | name | 100 |  | AF[3.71,11.73] AM[3.65,11.67] MF[2.43,9.29] MM[0.44,5.79] | N[175];A[957] |  | Leukocyte |  | Monocytes/Leukocytes in Blood |
| 3641 | l-monos-m | % | % | 6557 | 2000 | 89% | name+unit+values | 0 | [1.5, 3, 4, 5, 6, 7, 8, 10, 14] | AF[4,12] AM[4,12] | N[18];A[2701] |  | Leukocyte | Supine (lying down) | Monocytes/Leukocytes in Blood |
| 3642 | l-monos-m |  |  | 773 | 354 | 11% | name+values | 47.22 | [1, 2, 3, 4, 5, 6, 8, 10, 15] | AF[4,12] AM[4,12] | N[60];A[363] |  | Leukocyte | Supine (lying down) | Monocytes/Leukocytes in Blood |
| 3643 | l-myel | % | % | 15503 | 4964 | 97% | name+unit+values | 0 | [0, 0, 0, 0, 1, 1, 1, 2, 4] | AF[0,0] AM[0,0] MF[0,0] MM[0,0] | N[288];A[6710];H[702] |  | Leukocyte |  | Myelocytes/Leukocytes in Blood |
| 3644 | l-myel |  |  | 516 | 292 | 3% | name | 100 |  |  | N[460] |  | Leukocyte |  | Myelocytes/Leukocytes in Blood |
| 3645 | l-myel-m | % | % | 2822 | 1038 | 80% | name+unit+values | 0 | [0, 0, 1, 1, 1, 1, 2, 3, 5] | AF[,0] AM[,0] MF[,0] | N[20];A[1689] |  | Leukocyte | Supine (lying down) | Myelocytes/Leukocytes in Blood |
| 3646 | l-myelo | % | % | 173 | 68 | 72% | name+unit+values | 0 | [0, 0, 0, 0, 0, 0, 0, 0.5, 2.5] |  |  |  | Leukocyte |  | Myelocytes/Leukocytes in Blood |
| 3647 | l-myelos | % | % | 23040 | 6213 | 13% | name+unit+values | 1.3 | [0, 0, 0, 0, 0, 1, 1, 2, 4] | AF[0,0] AM[0,0] MF[0,0] MM[0,0] | N[164];A[8829];H[1655] |  | Leukocyte |  | Myelocytes/Leukocytes in Blood |
| 3648 | l-myelos |  |  | 149001 | 33828 | 87% | name+values | 99.64 | [0, 0, 0, 0, 0, 0, 1, 1, 2] | AF[0,0] AM[0,0] MF[0,0] MM[0,0] | N[2274];A[82];H[128] |  | Leukocyte |  | Myelocytes/Leukocytes in Blood |
| 3649 | l-promyel | % | % | 23969 | 6547 | 14% | name+unit+values | 1.25 | [0, 0, 0, 0, 0, 0, 0, 0, 1] | AF[0,0] AM[0,0] MF[0,0] MM[0,0] | N[348];A[2876];H[602] |  | Leukocyte |  | Promyelocytes/Leukocytes in Blood |
| 3650 | l-promyel |  |  | 149440 | 33897 | 86% | name+values | 99.61 | [0, 0, 0, 0, 0, 0, 0, 0, 0] | AF[0,0] AM[0,0] MF[0,0] MM[0,0] | N[2935];A[23];H[24] |  | Leukocyte |  | Promyelocytes/Leukocytes in Blood |
| 3651 | li-monos | % | % | 309 | 184 | 80% | name+unit+values | 0 | [1, 3, 5, 7, 9, 11, 14, 20, 30] |  |  |  | Cerebrospinal fluid |  | Monocytes/Leukocytes in Cerebral spinal fluid |
| 3652 | li-monos |  |  | 78 | 77 | 20% | name | 100 |  |  |  |  | Cerebrospinal fluid |  | Monocytes/Leukocytes in Cerebral spinal fluid |
| 3653 | p-myogl | ug/l | ug/l | 36693 | 16044 | 95% | name+unit+values | 0.22 | [35, 48, 66, 93, 135, 212, 362, 694, 1848] | AF[6.36,54.98] AM[6.17,72.35] MF[0,50.64] MM[0.34,70.14] | N[3255];A[18090];L[64];H[8232] | P -Myoglobiini | Plasma |  | Myoglobin [Mass/volume] in Serum or Plasma |
| 3654 | p-myogl |  |  | 1989 | 1432 | 5% | name+values | 63 | [34, 45, 58, 79, 106, 141, 214, 359, 929] | AF[24.69,57.34] AM[27.64,71.86] MF[25,55.89] MM[28,71] | N[55];A[725];L[71];H[163] | P -Myoglobiini | Plasma |  | Myoglobin [Mass/volume] in Serum or Plasma |
| 3655 | pf-monit | % | % | 34 | 27 | 100% | name+unit | 0 |  |  |  |  | Pleural fluid |  | Monocytes+Macrophages/Leukocytes in Pleural fluid |
| 3656 | s-myogl | ug/l | ug/l | 583 | 318 | 94% | name+unit+values | 0 | [43, 57, 76, 108, 175, 318, 677, 1617, 5510] | AF[14.78,59.67] AM[23,65] | A[371];H[12];HH[69] | S -Myoglobiini | Serum |  | Myoglobin [Mass/volume] in Serum or Plasma |
| 3657 | s-myogl |  |  | 39 | 38 | 6% | name | 20.51 |  |  | H[9];HH[7] | S -Myoglobiini | Serum |  | Myoglobin [Mass/volume] in Serum or Plasma |
| 3658 | sy-monit | % | % | 69 | 50 | 100% | name+unit | 0 |  |  |  |  | Synovial fluid |  | Monocytes+Macrophages/Leukocytes in Synovial fluid |
| 3659 | sy-monon | % | % | 165 | 128 | 96% | name+unit+values | 0 | [5, 8, 13, 18, 31, 43, 61, 79, 92] |  | A[129] |  | Synovial fluid |  | Mononuclear cells/Leukocytes in Synovial fluid |
| 3660 | sy-monon |  |  | 6 | 6 | 4% | name | 100 |  |  |  |  | Synovial fluid |  | Mononuclear cells/Leukocytes in Synovial fluid |
| 3661 | xxmono | % | % | 199 | 161 | 100% | name+unit+values | 0 | [6, 6, 7, 7, 8, 8, 9, 10, 11] | AF[1,11] AM[1,11] | N[187];A[12] |  |  |  | Monocytes/Leukocytes in Blood |

