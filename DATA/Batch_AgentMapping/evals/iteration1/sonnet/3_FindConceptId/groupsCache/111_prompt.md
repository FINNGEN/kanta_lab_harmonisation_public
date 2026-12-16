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
Here is group 111.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 1091200 | Bacteria [#/volume] in Urine | LOINC | TRUE | 10*6/L | 1.000 | 0 |
| 36304419 | Bacteria [Presence] in Urine | LOINC | TRUE |  | 1.000 | 560,830 |
| 3023368 | Bacteria identified in Blood by Culture | LOINC | TRUE |  | 1.000 | 6,429,010 |
| 3002619 | Bacteria identified in Specimen by Culture | LOINC | TRUE |  | 1.000 | 12,736,890 |
| 3016914 | Bacteria identified in Cerebral spinal fluid by Culture | LOINC | TRUE |  | 1.000 | 87,480 |
| 40763091 | Bacteria identified in Peritoneal dialysis fluid by Culture | LOINC | TRUE |  | 1.000 | 6,480 |
| 3023419 | Bacteria identified in Sputum by Culture | LOINC | TRUE |  | 1.000 | 992,120 |
| 3026008 | Bacteria identified in Urine by Culture | LOINC | TRUE |  | 1.000 | 49,285,820 |
| 3003714 | Bacteria identified in Wound by Culture | LOINC | TRUE |  | 1.000 | 1,260,350 |
| 3013146 | Bacteria identified in Wound by Aerobe culture | LOINC | TRUE |  | 0.974 | 91,620 |
| 3025099 | Bacteria identified in Sputum by Respiratory culture | LOINC | TRUE |  | 0.945 | 835,070 |
| 1092302 | Bacteria identified in Surgical wound by Culture | LOINC | TRUE |  | 0.935 | 0 |
| 1175982 | Bacteria identified in Peritoneal dialysis fluid by Aerobe culture | LOINC | TRUE |  | 0.934 | 0 |
| 3043814 | Bacteria identified in Wound deep by Culture | LOINC | TRUE |  | 0.932 | 3,840 |
| 3018368 | Bacteria identified in Wound deep by Aerobe culture | LOINC | TRUE |  | 0.929 | 18,870 |
| 3027969 | Bacteria identified in Wound by Anaerobe culture | LOINC | TRUE |  | 0.926 | 10,420 |
| 1175346 | Bacteria identified in Peritoneal dialysis fluid by Anaerobe culture | LOINC | TRUE |  | 0.925 | 0 |
| 3024461 | Microorganism identified in Specimen by Culture | LOINC | TRUE |  | 0.924 | 3,642,490 |
| 3025037 | Bacteria identified in Peritoneal fluid by Culture | LOINC | TRUE |  | 0.923 | 154,390 |
| 3025233 | Bacteria identified in Sputum by Aerobe culture | LOINC | TRUE |  | 0.921 | 29,730 |
| 3014137 | Bacteria identified in Wound shallow by Aerobe culture | LOINC | TRUE |  | 0.919 | 26,470 |
| 3009451 | Bacteria identified in 24 hour Urine by Culture | LOINC | TRUE |  | 0.916 | 46,470 |
| 1761482 | Bacteria [#/volume] in Urine by Culture | LOINC | TRUE | 10*6/L | 0.913 | 0 |
| 40763313 | Bacteria identified in Bone marrow by Culture | LOINC | TRUE |  | 0.912 | 0 |
| 3014398 | Bacteria identified in Bone by Aerobe culture | LOINC | TRUE |  | 0.909 | 60,660 |
| 36305419 | Bacteria identified in Cerebral spinal fluid by Aerobe culture | LOINC | TRUE |  | 0.908 | 0 |
| 3045560 | Bacteria # 2 identified in Specimen by Culture | LOINC | TRUE |  | 0.907 | 191,810 |
| 3017227 | Bacteria identified in Wound deep by Anaerobe culture | LOINC | TRUE |  | 0.903 | 18,330 |
| 3027247 | Bacteria identified in Specimen | LOINC | TRUE |  | 0.899 | 85,160 |
| 3019479 | Bacteria # 2 identified in Urine by Culture | LOINC | TRUE |  | 0.896 | 9,020 |
| 3031040 | Bacteria [#/volume] in Urine by Automated count | LOINC | TRUE | 10*6/L | 0.895 | 2,363,030 |
| 3013867 | Bacteria identified in Specimen by Aerobe culture | LOINC | TRUE |  | 0.895 | 1,859,200 |
| 3046647 | Bacteria # 4 identified in Specimen by Culture | LOINC | TRUE |  | 0.895 | 119,400 |
| 3014320 | Bacteria identified in Urethra by Culture | LOINC | TRUE |  | 0.893 | 45,780 |
| 3023764 | Bacteria identified in Specimen by Respiratory culture | LOINC | TRUE |  | 0.892 | 1,460,670 |
| 3053320 | Bacteria # 2 identified in Blood by Culture | LOINC | TRUE |  | 0.891 | 0 |
| 3045058 | Bacteria # 3 identified in Specimen by Culture | LOINC | TRUE |  | 0.891 | 149,150 |
| 3043867 | Bacteria # 8 identified in Specimen by Culture | LOINC | TRUE |  | 0.891 | 0 |
| 3024362 | Bacteria identified in Dialysis fluid by Culture | LOINC | TRUE |  | 0.890 | 0 |
| 1091871 | Bacteria identified in Surgical wound by Anaerobe culture | LOINC | TRUE |  | 0.889 | 0 |
| 3044420 | Bacteria # 6 identified in Specimen by Culture | LOINC | TRUE |  | 0.888 | 0 |
| 3003392 | Bacteria # 4 identified in Urine by Culture | LOINC | TRUE |  | 0.885 | 8,980 |
| 46234834 | Bacteria identified in Bone by Anaerobe+Aerobe culture | LOINC | TRUE |  | 0.884 | 62,530 |
| 1092182 | Bacteria [Presence] in Urine sediment by Microscopy | LOINC | TRUE |  | 0.881 | 0 |
| 3046484 | Bacteria # 8 identified in Urine by Culture | LOINC | TRUE |  | 0.879 | 0 |
| 36303545 | Bacteria identified in Cerebral spinal fluid by Anaerobe culture | LOINC | TRUE |  | 0.879 | 0 |
| 3045335 | Bacteria # 7 identified in Urine by Culture | LOINC | TRUE |  | 0.879 | 0 |
| 1246791 | Identification of bacteria in sputum by culture | SNOMED | TRUE |  | 0.879 | 0 |
| 3003113 | Bacteria # 5 identified in Urine by Culture | LOINC | TRUE |  | 0.878 | 0 |
| 3005024 | Bacteria # 3 identified in Urine by Culture | LOINC | TRUE |  | 0.877 | 8,980 |
| 1092049 | Bacteria identified in Bronchial specimen by Culture | LOINC | TRUE |  | 0.877 | 0 |
| 3005745 | Bacteria identified in Blood by Aerobe culture | LOINC | TRUE |  | 0.876 | 69,300 |
| 3002013 | Bacteria # 6 identified in Urine by Culture | LOINC | TRUE |  | 0.876 | 0 |
| 3035734 | Bacteria # 2 identified in Wound deep by Aerobe culture | LOINC | TRUE |  | 0.875 | 0 |
| 3040138 | Bacteria identified in Sputum tracheal aspirate by Culture | LOINC | TRUE |  | 0.875 | 0 |
| 3035133 | Fungus identified in Wound by Culture | LOINC | TRUE |  | 0.874 | 11,950 |
| 3036465 | Bacteria # 4 identified in Wound deep by Aerobe culture | LOINC | TRUE |  | 0.874 | 0 |
| 3049876 | Bacteria # 3 identified in Blood by Culture | LOINC | TRUE |  | 0.872 | 0 |
| 3000943 | Bacteria # 2 identified in Peritoneal fluid by Culture | LOINC | TRUE |  | 0.870 | 0 |
| 3036247 | Bacteria # 3 identified in Wound deep by Aerobe culture | LOINC | TRUE |  | 0.869 | 0 |
| 3016528 | Bacteria # 4 identified in Peritoneal fluid by Culture | LOINC | TRUE |  | 0.867 | 0 |
| 3012809 | Bacteria # 2 identified in Bone by Aerobe culture | LOINC | TRUE |  | 0.867 | 0 |
| 3032172 | Bacteria [Presence] in Urine by Automated | LOINC | TRUE |  | 0.862 | 2,897,760 |
| 3013301 | Bacteria # 4 identified in Bone by Aerobe culture | LOINC | TRUE |  | 0.862 | 0 |
| 3021618 | Bacteria # 5 identified in Peritoneal fluid by Culture | LOINC | TRUE |  | 0.860 | 0 |
| 36305689 | Fungus identified in Peritoneal dialysis fluid by Culture | LOINC | TRUE |  | 0.860 | 1,430 |
| 3010799 | Bacteria # 3 identified in Peritoneal fluid by Culture | LOINC | TRUE |  | 0.860 | 0 |
| 3002996 | Fungus identified in Cerebral spinal fluid by Culture | LOINC | TRUE |  | 0.859 | 6,910 |
| 1091309 | Bacteria [#/area] in Urine sediment | LOINC | TRUE | 10*6/L | 0.859 | 0 |
| 3000448 | Bacteria # 2 identified in Sputum by Aerobe culture | LOINC | TRUE |  | 0.858 | 0 |
| 3027326 | Bacteria # 3 identified in Bone by Aerobe culture | LOINC | TRUE |  | 0.857 | 0 |
| 3014365 | Bacteria # 6 identified in Bone by Aerobe culture | LOINC | TRUE |  | 0.855 | 0 |
| 3010729 | Bacteria # 5 identified in Bone by Aerobe culture | LOINC | TRUE |  | 0.853 | 0 |
| 3004562 | Bacteria [Presence] in Urine sediment by Light microscopy | LOINC | TRUE |  | 0.852 | 16,579,350 |
| 3002611 | Bacteria # 4 identified in Sputum by Aerobe culture | LOINC | TRUE |  | 0.851 | 0 |
| 3016727 | Bacteria identified in Body fluid by Culture | LOINC | TRUE |  | 0.851 | 598,290 |
| 42529407 | Salmonella sp [Presence] in Stool by Culture | LOINC | TRUE |  | 0.851 | 11,640 |
| 1469525 | Bacteria identified in Pus by Culture | LOINC | TRUE |  | 0.851 | 0 |
| 40770955 | Bacteria identified in Blood product unit by Culture | LOINC | TRUE |  | 0.850 | 3,860 |
| 3020072 | Bacteria # 6 identified in Sputum by Aerobe culture | LOINC | TRUE |  | 0.850 | 0 |
| 3035949 | Bacteria identified in Bone marrow by Aerobe culture | LOINC | TRUE |  | 0.850 | 0 |
| 3000088 | Virus identified in Cerebral spinal fluid by Culture | LOINC | TRUE |  | 0.847 | 2,970 |
| 3044495 | Bacteria identified in Tissue by Culture | LOINC | TRUE |  | 0.846 | 3,220,380 |
| 3006673 | Bacteria identified in Blood by Anaerobe culture | LOINC | TRUE |  | 0.842 | 8,950 |
| 3043614 | Bacteria identified in Aspirate by Culture | LOINC | TRUE |  | 0.840 | 55,840 |
| 1259619 | Campylobacter and Salmonella and Shigella and Yersinia sp identified in Stool by Organism specific culture | LOINC | TRUE |  | 0.840 | 0 |
| 42529406 | Shigella sp [Presence] in Stool by Culture | LOINC | TRUE |  | 0.838 | 0 |
| 46235131 | Bacteria identified in Cerebral spinal fluid by Latex agglutination | LOINC | TRUE |  | 0.837 | 0 |
| 42529408 | Campylobacter sp [Presence] in Stool by Culture | LOINC | TRUE |  | 0.836 | 0 |
| 645382 | Bacteria [Measurement] in Urine | LOINC | FALSE |  | 0.836 | 0 |
| 1092248 | Bacteria [#/area] in Urine sediment by Microscopy | LOINC | TRUE | /[HPF] | 0.834 | 0 |
| 3042736 | Bacteria [Presence] in Specimen | LOINC | TRUE |  | 0.829 | 0 |
| 3028923 | Bacteria [#/area] in Urine sediment by Automated count | LOINC | TRUE | /[HPF] | 0.816 | 6,735,360 |
| 1092178 | Bacteria [Presence] in Urine by Computer assisted method | LOINC | TRUE |  | 0.815 | 0 |
| 3028269 | Bacteria identified in Vaginal fluid by Aerobe culture | LOINC | TRUE |  | 0.812 | 115,580 |
| 3015055 | Bacteria identified in Amniotic fluid by Culture | LOINC | TRUE |  | 0.811 | 0 |
| 42529410 | Plesiomonas shigelloides [Presence] in Stool by Culture | LOINC | TRUE |  | 0.810 | 0 |
| 3016298 | Mycobacterium sp identified in Cerebral spinal fluid by Organism specific culture | LOINC | TRUE |  | 0.809 | 7,880 |
| 1259757 | Campylobacter and Salmonella and Shigella sp identified in Stool by Organism specific culture | LOINC | TRUE |  | 0.804 | 0 |
| 1989355 | Bacilliform bacteria [#/volume] in Urine sediment by Automated count | LOINC | TRUE | 10*6/L | 0.800 | 0 |
| 1259916 | Salmonella and Shigella and Campylobacter and E. coli sp identified in Stool by Organism specific culture | LOINC | TRUE |  | 0.799 | 0 |
| 3022036 | Colony count [#/volume] in Urine | LOINC | TRUE | 10*6/L | 0.795 | 131,340 |
| 1761492 | Campylobacter sp [Presence] in Stool by Organism specific culture | LOINC | TRUE |  | 0.793 | 0 |
| 1091706 | Campylobacter and Salmonella and Shigella sp # 3 identified in Stool by Organism specific culture | LOINC | TRUE |  | 0.791 | 0 |
| 3001886 | Microscopic observation [Identifier] in Cerebral spinal fluid by Gram stain | LOINC | TRUE |  | 0.790 | 712,310 |
| 3011298 | Bacteria identified in Specimen by Anaerobe culture | LOINC | TRUE |  | 0.789 | 565,670 |
| 3027190 | Salmonella enteritidis [Presence] in Stool by Organism specific culture | LOINC | TRUE |  | 0.788 | 0 |
| 3043578 | Bacteria # 5 identified in Specimen by Culture | LOINC | TRUE |  | 0.783 | 108,580 |
| 3033386 | Bacteria [Presence] in Cerebral spinal fluid by Light microscopy | LOINC | TRUE |  | 0.781 | 0 |
| 648891 | Bacteria [Measurement] in Urine sediment | LOINC | FALSE |  | 0.771 | 0 |
| 36303261 | Leukocytes [Presence] in Cerebral spinal fluid by Gram stain | LOINC | TRUE |  | 0.771 | 0 |
| 4057441 | Identification of microorganisms in CSF | SNOMED | TRUE |  | 0.758 | 0 |
| 3000855 | Microscopic observation [Identifier] in Vaginal fluid by Gram stain | LOINC | TRUE |  | 0.755 | 0 |
| 647359 | Yeast [Presence] in Vaginal fluid by Gram stain | LOINC | FALSE |  | 0.748 | 0 |
| 3026005 | Bacteria identified in Cervix by Anaerobe culture | LOINC | TRUE |  | 0.732 | 0 |
| 36304965 | Erythrocytes [Presence] in Cerebral spinal fluid by Gram stain | LOINC | TRUE |  | 0.731 | 0 |
| 3045330 | Bacteria identified in Cervix by Culture | LOINC | TRUE |  | 0.730 | 77,980 |
| 645261 | Granulocytes [Presence] in Vaginal fluid by Gram stain | LOINC | FALSE |  | 0.726 | 0 |
| 3022087 | Bacteria identified in Cervix by Aerobe culture | LOINC | TRUE |  | 0.721 | 0 |
| 3045744 | Candida sp identified in Vaginal fluid by Cyto stain | LOINC | TRUE |  | 0.720 | 30,830 |
| 36304468 | Casts [Presence] in Urine | LOINC | TRUE |  | 0.718 | 11,270 |
| 3047074 | Bacteria [Presence] in Vaginal fluid by Wet preparation | LOINC | TRUE |  | 0.717 | 14,770 |
| 3037185 | Protein [Presence] in Urine | LOINC | TRUE |  | 0.710 | 38,093,470 |
| 1469798 | Fungus identified in Vaginal fluid by Culture | LOINC | TRUE |  | 0.709 | 0 |
| 1092452 | Blood [Presence] in Urine | LOINC | TRUE |  | 0.707 | 0 |
| 36303858 | Crystals [Presence] in Urine | LOINC | TRUE |  | 0.707 | 1,940 |
| 46236998 | Fibers [Presence] in Urine | LOINC | TRUE |  | 0.694 | 0 |
| 3026159 | Suberate [Presence] in Urine | LOINC | TRUE |  | 0.692 | 1,940 |
| 1092319 | Casts [Presence] in Urine sediment | LOINC | TRUE |  | 0.692 | 0 |
| 1092215 | Amorphous sediment [Presence] in Urine sediment | LOINC | TRUE |  | 0.682 | 0 |
| 3019889 | Broad casts [Presence] in Urine sediment by Light microscopy | LOINC | TRUE |  | 0.681 | 1,400 |
| 36303790 | Epithelial cells [Presence] in Urine | LOINC | TRUE |  | 0.676 | 34,860 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3042 | -baktvi |  |  | 1842 | 1440 | 100% | name | 100 |  |  | N[94] | -Bakteeri, viljely |  |  | Bacteria identified in Specimen by Culture |
| 3043 | -baktvr |  |  | 22911 | 13298 | 100% | name | 100 |  |  | N[1111];A[642] | -Bakteeri, värjäys |  |  | Bacteria identified in Specimen by Gram stain |
| 3044 | b-baktjvi |  |  | 31163 | 14815 | 100% | name | 100 |  |  | N[3461];A[7300] | B -Bakteeri, jatkoviljely | Blood |  | Bacteria identified in Blood by Culture |
| 3045 | b-baktvi |  |  | 536752 | 126945 | 100% | name | 100 |  |  | N[95458];A[4115] | B -Bakteeri, viljely | Blood |  | Bacteria identified in Blood by Culture |
| 3046 | b-baktvi. |  |  | 2240 | 934 | 100% | name | 100 |  |  |  |  | Blood |  | Bacteria identified in Blood by Culture |
| 3047 | bo-baktvi |  |  | 314 | 251 | 100% | name | 100 |  |  |  |  | Bone |  | Bacteria identified in Bone by Culture |
| 3048 | ex-baktvi |  |  | 15349 | 5822 | 100% | name | 100 |  |  | N[773];A[3006] | Ex-Bakteeri, viljely | Expectorate (sputum) |  | Bacteria identified in Sputum by Culture |
| 3049 | f-baktvi1 |  |  | 33380 | 26722 | 100% | name | 100 |  |  | N[3211];A[200] | F -Bakteeri, viljely 1 (Salmonella, Shigella, Yersinia, Campylobacter) | Feces |  | Salmonella+Shigella+Yersinia+Campylobacter [Presence] in Stool by Culture |
| 3050 | fl-baktvr |  |  | 12518 | 7927 | 100% | name | 100 |  |  | N[2164];A[3113] | Fl-Bakteeri, värjäys | Vaginal discharge |  | Bacteria identified in Vaginal fluid by Gram stain |
| 3051 | li-baktvi |  |  | 7493 | 4953 | 100% | name | 100 |  |  | N[776];A[147] | Li-Bakteeri, viljely | Cerebrospinal fluid |  | Bacteria identified in Cerebral spinal fluid by Culture |
| 3052 | li-baktvr |  |  | 3826 | 2441 | 100% | name | 100 |  |  | N[801] | Li-Bakteeri, värjäys | Cerebrospinal fluid |  | Bacteria identified in Cerebral spinal fluid by Gram stain |
| 3053 | pd-baktvi |  |  | 980 | 268 | 100% | name | 100 |  |  | N[119];A[81] | Pd-Bakteeri, viljely peritoneaalidialyysinesteestä | Peritoneal dialysis fluid |  | Bacteria identified in Peritoneal dialysis fluid by Culture |
| 3054 | pu-baktvi1 |  |  | 140459 | 67343 | 100% | name | 100 |  |  | N[17244];A[18979] | Pu-Bakteeri, viljely 1 (anaerobi + aerobiviljely, syvämärkä) | Pus |  | Bacteria identified in Wound by Aerobic and Anaerobic culture |
| 3055 | pu-baktvi2 |  |  | 102865 | 57148 | 100% | name | 100 |  |  | N[11446];A[19581] | Pu-Bakteeri, viljely 2 (aerobiviljely, pintamärkä) | Pus |  | Bacteria identified in Wound by Aerobic culture |
| 3056 | pu-baktvi3 |  |  | 22 | 20 | 100% | name | 100 |  |  | A[12] |  | Pus |  | Bacteria identified in Wound by Culture |
| 3057 | u-bact |  |  | 4569 | 3399 | 100% | name+values | 19.15 | [0.9, 2.9, 4.9, 9.2, 17.8, 36.4, 89, 322.4, 1910] |  | N[31] |  | Urine |  | Bacteria [#/volume] in Urine |
| 3058 | u-bakt | e6/l | e6/l | 12886 | 3692 | 3% | name+unit+values | 0 | [1, 2, 4, 6, 13, 30, 94, 551, 5242] | AF[0,70] AM[0,70] MF[0,70] MM[0,70] | A[4145];H[10] |  | Urine |  | Bacteria [#/volume] in Urine |
| 3059 | u-bakt | estimate | estimate | 14086 | 7463 | 3% | name+unit | 99.67 |  |  |  |  | Urine |  | Bacteria [Presence] in Urine |
| 3060 | u-bakt |  |  | 398476 | 120981 | 94% | name+values | 99.75 | [0, 0, 0, 0, 0, 0, 0, 1, 3] | AF[0,70] AM[0,70] | N[110163];A[5074] |  | Urine |  | Bacteria [Presence] in Urine |
| 3061 | u-baktbv | e6/l | e6/l | 3962 | 1595 | 98% | name+unit+values | 0 | [1, 2, 4, 7, 16, 44, 169, 1231, 12900] |  |  |  | Urine |  | Bacteria [#/volume] in Urine |
| 3062 | u-baktbv |  |  | 93 | 77 | 2% | name | 100 |  |  |  |  | Urine |  | Bacteria [Presence] in Urine |
| 3063 | u-bakteerit | e6/l | e6/l | 2619 | 1164 | 9% | name+unit+values | 0 | [1, 4, 7, 16, 45, 173, 950, 7155, 27360] | AF[0,70] AM[0,70] | N[23];A[12];H[1202] |  | Urine |  | Bacteria [#/volume] in Urine |
| 3064 | u-bakteerit |  |  | 28089 | 14366 | 91% | name | 99.97 |  | AF[0,70] AM[0,70] | N[1514];A[130] |  | Urine |  | Bacteria [Presence] in Urine |
| 3065 | u-baktevi |  |  | 19430 | 7823 | 100% | name | 100 |  |  | N[1059];A[625] | U -Bakteeri, erikoisviljely | Urine |  | Bacteria identified in Urine by Culture |
| 3066 | u-baktjvi |  |  | 421434 | 133768 | 100% | name | 100 |  |  | N[39824];A[100986] | U -Bakteeri, jatkoviljely | Urine |  | Bacteria identified in Urine by Culture |
| 3067 | u-baktjvi. |  |  | 11571 | 3971 | 100% | name | 100 |  |  | N[20];A[1815] |  | Urine |  | Bacteria identified in Urine by Culture |
| 3068 | u-baktseu |  |  | 39889 | 9826 | 100% | name | 100 |  |  | N[15801] |  | Urine |  | Bacteria [Presence] in Urine |
| 3069 | u-baktvi | e6/l | e6/l | 60 | 23 | 0% | name+unit | 0 |  |  |  | U -Bakteeri, viljely | Urine |  | Bacteria identified in Urine by Culture |
| 3070 | u-baktvi |  |  | 1406212 | 298630 | 100% | name | 100 |  |  | N[193752];A[19790] | U -Bakteeri, viljely | Urine |  | Bacteria identified in Urine by Culture |
| 3071 | u-partik |  |  | 14758 | 4858 | 100% | name | 100 |  |  | N[21] |  | Urine |  | Particles [Presence] in Urine |

