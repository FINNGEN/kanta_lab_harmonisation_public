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
Here is group 33.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3020460 | C reactive protein [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 1.000 | 19,578,100 |
| 3007220 | Creatine kinase [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 1.000 | 25,107,120 |
| 3016330 | Potassium [Moles/time] in 24 hour Urine | LOINC | TRUE | mmol/(24.h) | 1.000 | 168,220 |
| 3043409 | Potassium [Moles/volume] in Arterial blood | LOINC | TRUE | mmol/L | 1.000 | 4,817,960 |
| 3040893 | Potassium [Moles/volume] in Capillary blood | LOINC | TRUE | mmol/L | 1.000 | 544,310 |
| 3023103 | Potassium [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 1.000 | 421,865,550 |
| 3043706 | Sodium [Moles/volume] in Arterial blood | LOINC | TRUE | mmol/L | 1.000 | 2,453,870 |
| 3038702 | Sodium [Moles/volume] in Capillary blood | LOINC | TRUE | mmol/L | 1.000 | 544,340 |
| 3016038 | Potassium [Moles/volume] in Urine | LOINC | TRUE | mmol/L | 1.000 | 589,080 |
| 3002079 | Sodium [Moles/time] in 24 hour Urine | LOINC | TRUE | mmol/(24.h) | 1.000 | 239,200 |
| 3041473 | Sodium [Moles/volume] in Venous blood | LOINC | TRUE | mmol/L | 1.000 | 118,510 |
| 3019550 | Sodium [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 1.000 | 410,617,930 |
| 3003181 | Sodium [Moles/volume] in Urine | LOINC | TRUE | mmol/L | 1.000 | 2,477,530 |
| 46235078 | Potassium [Moles/volume] in Serum, Plasma or Blood | LOINC | TRUE | mmol/L | 0.966 | 3,040,140 |
| 1091617 | C reactive protein [Mass/volume] in Serum, Plasma or Blood | LOINC | TRUE | mg/L | 0.966 | 0 |
| 46235784 | Sodium [Moles/volume] in Serum, Plasma or Blood | LOINC | TRUE | mmol/L | 0.965 | 35,200 |
| 3010796 | Potassium [Moles/volume] in 24 hour Urine | LOINC | TRUE | mmol/L | 0.950 | 40,000 |
| 3014485 | Sodium [Moles/volume] in 24 hour Urine | LOINC | TRUE | mmol/L | 0.942 | 184,850 |
| 40760494 | Potassium [Moles/time] in 12 hour Urine | LOINC | TRUE | mmol/(24.h) | 0.940 | 0 |
| 3029790 | Creatine kinase.MB [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.931 | 756,270 |
| 3023636 | Sodium [Moles/time] in 12 hour Urine | LOINC | TRUE | mmol/(24.h) | 0.930 | 0 |
| 3039613 | Potassium [Moles/time] in 1 hour Urine | LOINC | TRUE | mmol/(24.h) | 0.929 | 0 |
| 3041697 | Sodium [Moles/time] in 1 hour Urine | LOINC | TRUE | mmol/(24.h) | 0.923 | 0 |
| 3008007 | Sodium [Mass/time] in 24 hour Urine | LOINC | TRUE | mg/(24.h) | 0.920 | 9,290 |
| 3015531 | Creatine kinase.macromolecular [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.919 | 0 |
| 46234770 | C reactive protein [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.918 | 0 |
| 3010303 | Potassium [Moles/time] in 6 hour Urine | LOINC | TRUE | mmol/(24.h) | 0.918 | 0 |
| 3031579 | Sodium [Moles/volume] in Mixed venous blood | LOINC | TRUE | mmol/L | 0.914 | 229,070 |
| 3000285 | Sodium [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.914 | 15,852,820 |
| 3040170 | Potassium [Mass/time] in 24 hour Urine | LOINC | TRUE | g/(24.h) | 0.914 | 0 |
| 3005456 | Potassium [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.909 | 7,525,580 |
| 3015574 | Sodium [Moles/time] in 6 hour Urine | LOINC | TRUE | mmol/(24.h) | 0.908 | 0 |
| 40762089 | Potassium [Moles/time] in 18 hour Urine | LOINC | TRUE | mmol/(24.h) | 0.907 | 0 |
| 3010156 | C reactive protein [Mass/volume] in Serum or Plasma by High sensitivity method | LOINC | TRUE | mg/L | 0.905 | 6,953,000 |
| 40760495 | Sodium [Moles/volume] in 2 hour Urine | LOINC | TRUE | mmol/L | 0.904 | 0 |
| 3017367 | Potassium [Moles/time] in 24 hour Stool | LOINC | TRUE | mmol/(24.h) | 0.903 | 0 |
| 3041354 | Potassium [Moles/volume] in Venous blood | LOINC | TRUE | mmol/L | 0.902 | 4,832,210 |
| 40762087 | Sodium [Moles/time] in 18 hour Urine | LOINC | TRUE | mmol/(24.h) | 0.900 | 0 |
| 648940 | C reactive protein [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.900 | 0 |
| 40760469 | Potassium [Moles/volume] in 12 hour Urine | LOINC | TRUE | mmol/L | 0.898 | 0 |
| 40760493 | Potassium [Moles/volume] in 2 hour Urine | LOINC | TRUE | mmol/L | 0.897 | 0 |
| 40760484 | Sodium [Moles/volume] in 12 hour Urine | LOINC | TRUE | mmol/L | 0.895 | 0 |
| 44816583 | Sodium [Moles/volume] in 4 hour Urine | LOINC | TRUE | mmol/L | 0.893 | 0 |
| 3005622 | Sodium [Moles/time] in 24 hour Stool | LOINC | TRUE | mmol/(24.h) | 0.892 | 0 |
| 3051387 | C reactive protein [Mass/volume] in Capillary blood | LOINC | TRUE | mg/L | 0.889 | 164,060 |
| 3034249 | Sodium [Moles/volume] in Urine collected for unspecified duration | LOINC | TRUE | mmol/L | 0.888 | 11,710 |
| 1469985 | C reactive protein [Mass/volume] in Serum, Plasma or Blood by Rapid immunoassay | LOINC | TRUE | mg/L | 0.888 | 0 |
| 3023980 | Creatine kinase [Enzymatic activity/volume] in Body fluid | LOINC | TRUE | U/L | 0.886 | 85,240 |
| 3028766 | C reactive protein [Titer] in Serum or Plasma | LOINC | TRUE | 1 | 0.881 | 59,270 |
| 3035320 | C reactive protein [Mass/volume] in Body fluid | LOINC | TRUE | mg/L | 0.879 | 3,540,080 |
| 3024920 | Potassium [Moles/volume] in Serum or Plasma --3rd specimen | LOINC | TRUE | mmol/L | 0.877 | 0 |
| 3034280 | Potassium [Moles/volume] in Urine collected for unspecified duration | LOINC | TRUE | mmol/L | 0.877 | 137,270 |
| 3032987 | Sodium [Moles/volume] corrected for glucose in Serum or Plasma | LOINC | TRUE | mmol/L | 0.875 | 18,220 |
| 37208555 | Creatine kinase enzyme activity in serum | SNOMED | TRUE |  | 0.874 | 0 |
| 37208554 | Creatine kinase enzyme activity in plasma | SNOMED | TRUE |  | 0.874 | 0 |
| 3000965 | C reactive protein [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.870 | 131,460 |
| 36305238 | Potassium goal [Moles/volume] Serum or Plasma | LOINC | TRUE |  | 0.870 | 0 |
| 3008994 | Creatine kinase.BB [Enzymatic activity/volume] in Serum or Plasma by Electrophoresis | LOINC | TRUE | U/L | 0.869 | 10,080 |
| 3013098 | Potassium [Moles/volume] in Specimen | LOINC | TRUE | mmol/L | 0.869 | 33,200 |
| 3016070 | Creatine kinase.MB [Enzymatic activity/volume] in Serum or Plasma by Electrophoresis | LOINC | TRUE | U/L | 0.867 | 42,220 |
| 3026681 | Sodium [Moles/volume] in Specimen | LOINC | TRUE | mmol/L | 0.867 | 34,440 |
| 3016913 | Creatine kinase.MM [Enzymatic activity/volume] in Serum or Plasma by Electrophoresis | LOINC | TRUE | U/L | 0.866 | 10,080 |
| 3005785 | Creatine kinase.MB [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.863 | 8,158,990 |
| 3039651 | Potassium [Moles/volume] in Serum or Plasma --pre dialysis | LOINC | TRUE | mmol/L | 0.863 | 5,800 |
| 3024380 | Potassium [Moles/volume] in Serum or Plasma --2nd specimen | LOINC | TRUE | mmol/L | 0.860 | 0 |
| 36659714 | Sodium [Moles/volume] in Urine from Fetus | LOINC | TRUE | mmol/L | 0.860 | 0 |
| 44816586 | Sodium [Moles/volume] in Serum or Plasma --post dialysis | LOINC | TRUE | mmol/L | 0.852 | 5,770 |
| 3022810 | Sodium [Moles/volume] in Body fluid | LOINC | TRUE | mmol/L | 0.850 | 1,226,520 |
| 3031219 | Potassium [Moles/volume] in Mixed venous blood | LOINC | TRUE | mmol/L | 0.848 | 228,640 |
| 3044738 | Sodium [Moles/volume] (Maximum value during study) in Serum or Plasma | LOINC | TRUE | mmol/L | 0.848 | 0 |
| 36660348 | Potassium [Moles/volume] in Urine from Fetus | LOINC | TRUE | mmol/L | 0.847 | 0 |
| 3045783 | Sodium and Potassium panel [Moles/volume] - Serum or Plasma | LOINC | TRUE |  | 0.837 | 0 |
| 3036243 | Potassium [Moles/volume] in Body fluid | LOINC | TRUE | mmol/L | 0.824 | 9,793,470 |
| 3008152 | Bicarbonate [Moles/volume] in Arterial blood | LOINC | TRUE | mmol/L | 0.821 | 24,831,800 |
| 3001838 | Sodium [Moles/volume] in Red Blood Cells | LOINC | TRUE | mmol/L | 0.815 | 32,160 |
| 3013823 | Potassium [Moles/volume] in Red Blood Cells | LOINC | TRUE | mmol/L | 0.810 | 2,130 |
| 3027995 | Electrolytes 1998 panel - Serum or Plasma | LOINC | TRUE |  | 0.804 | 23,910 |
| 3037839 | Renal function 2000 panel - Serum or Plasma | LOINC | TRUE |  | 0.762 | 655,680 |
| 3000288 | Sodium/Potassium [Molar ratio] in Serum or Plasma | LOINC | TRUE |  | 0.756 | 0 |
| 3039047 | Heavy metals panel - Serum or Plasma | LOINC | TRUE |  | 0.748 | 0 |
| 1761868 | Lipid panel - Serum or Plasma | LOINC | TRUE |  | 0.745 | 0 |
| 40770913 | Hypoglycemics panel - Serum or Plasma | LOINC | TRUE |  | 0.744 | 0 |
| 646557 | Potassium [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.741 | 0 |
| 3032166 | Volatiles panel - Serum or Plasma | LOINC | TRUE |  | 0.740 | 0 |
| 3015620 | Creatine kinase panel - Serum or Plasma | LOINC | TRUE |  | 0.739 | 136,230 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 775 | ab-k | mmol/l | mmol/l | 1089 | 614 | 97% | name+unit+values | 0 | [3.4, 3.6, 3.8, 3.9, 4, 4.1, 4.2, 4.5, 4.8] | AM[3.3,4.8] | A[159] |  | Arterial blood |  | Potassium [Moles/volume] in Arterial blood |
| 776 | ap-na | mmol/l | mmol/l | 50288 | 10809 | 100% | name+unit+values | 0.07 | [131, 133, 135, 136, 137, 138, 139, 140, 142] | AF[137,144] AM[137,144] MF[137,144] MM[137,144] | N[16];A[18534];L[4460];LL[632];H[452] |  |  | Native preparation | Sodium [Moles/volume] in Arterial blood |
| 777 | ap-na |  |  | 240 | 225 | 0% | name | 92.92 |  | AM[137,144] | A[11];L[6] |  |  | Native preparation | Sodium [Moles/volume] in Arterial blood |
| 778 | cb-k | mmol/l | mmol/l | 61 | 11 | 100% | name+unit | 0 |  |  | A[37] |  | Capillary blood |  | Potassium [Moles/volume] in Capillary blood |
| 779 | cb-na | mmol/l | mmol/l | 57 | 9 | 100% | name+unit | 0 |  |  |  |  | Capillary blood | Native preparation | Sodium [Moles/volume] in Capillary blood |
| 780 | cp-na | mmol/l | mmol/l | 305 | 133 | 94% | name+unit+values | 0 | [132, 134, 136, 137, 138, 139, 140, 142, 143] |  | A[13] |  |  | Native preparation | Sodium [Moles/volume] in Serum or Plasma |
| 781 | cp-na |  |  | 18 | 10 | 6% | name | 100 |  |  |  |  |  | Native preparation | Sodium [Moles/volume] in Serum or Plasma |
| 782 | crp,tk |  | mg/l | 13305 | 4161 | 100% | name+unit+values | 33.01 | [2, 5, 7, 11, 15, 22, 30, 46, 73] | AF[0,10] AM[,10] MF[,10] MM[,10] | N[7830];H[5428] |  |  |  | C reactive protein [Mass/volume] in Serum or Plasma |
| 783 | crp-p | mg/l | mg/l | 1050 | 388 | 74% | name+unit+values | 0 | [7, 11, 15, 21, 28, 36, 49, 68, 105] | AF[0,10] AM[0,10] | N[205];A[845] |  |  | Upright (standing) | C reactive protein [Mass/volume] in Serum or Plasma |
| 784 | crp-p |  |  | 364 | 251 | 26% | name | 100 |  | AF[0,10] AM[0,10] | N[350];A[14] |  |  | Upright (standing) | C reactive protein [Mass/volume] in Serum or Plasma |
| 785 | du-k | mmol/24h | mmol/24h | 19 | 19 | 1% | name+unit | 0 |  |  |  | dU-Kalium | 24-hour urine |  | Potassium [Moles/time] in 24 hour Urine |
| 786 | du-k |  |  | 840 | 658 | 28% | name+values | 74.64 | [41, 50, 57, 67, 78, 89, 103, 114, 132] | AF[60,90] AM[60,90] | N[14];A[120];L[14];H[27] | dU-Kalium | 24-hour urine |  | Potassium [Moles/time] in 24 hour Urine |
| 787 | du-na | mmol | mmol/24h | 2947 | 2295 | 73% | name+unit+values | 0.24 | [77, 98, 115, 133, 152, 170, 194, 225, 274] | AF[127.24,240.11] AM[128.67,240.09] | N[448];A[1095];L[167];H[116] | dU-Natrium | 24-hour urine | Native preparation | Sodium [Moles/time] in 24 hour Urine |
| 788 | du-na | mmol/24h | mmol/24h | 62 | 54 | 2% | name+unit | 0 |  |  | L[13] | dU-Natrium | 24-hour urine | Native preparation | Sodium [Moles/time] in 24 hour Urine |
| 789 | fp-ck | u/l | u/l | 70 | 46 | 100% | name+unit | 0 |  |  | A[8] |  | Fasting plasma |  | Creatine kinase [Enzymatic activity/volume] in Serum or Plasma |
| 790 | fp-k | mmol/l | mmol/l | 4399 | 1405 | 100% | name+unit+values | 0 | [3.6, 3.8, 3.9, 3.9, 4, 4.1, 4.2, 4.3, 4.5] | AF[3.42,4.8] AM[3.45,4.8] | A[279] |  | Fasting plasma |  | Potassium [Moles/volume] in Serum or Plasma |
| 791 | fp-na | mmol/l | mmol/l | 6047 | 1562 | 100% | name+unit+values | 0 | [136, 138, 139, 140, 140, 141, 141, 142, 143] | AF[137,144] AM[137,144] | A[920] |  | Fasting plasma | Native preparation | Sodium [Moles/volume] in Serum or Plasma |
| 792 | fp-na |  |  | 18 | 18 | 0% | name | 11.11 |  |  |  |  | Fasting plasma | Native preparation | Sodium [Moles/volume] in Serum or Plasma |
| 793 | p-ck | u/l | u/l | 295984 | 131822 | 98% | name+unit+values | 0.04 | [43, 58, 71, 86, 104, 129, 169, 252, 539] | AF[34.91,210] AM[41.21,295.11] MF[34.46,206.91] MM[48.36,396.38] | N[50705];A[57995];L[5150];H[15697];HH[60] | P -Kreatiinikinaasi | Plasma |  | Creatine kinase [Enzymatic activity/volume] in Serum or Plasma |
| 794 | p-ck |  |  | 4617 | 3543 | 2% | name | 100 |  | AF[35,210] AM[41.95,303.36] | N[76];A[843];L[242] | P -Kreatiinikinaasi | Plasma |  | Creatine kinase [Enzymatic activity/volume] in Serum or Plasma |
| 795 | p-k | mmol/l | mmol/l | 8010147 | 428004 | 99% | name+unit+values | 0.03 | [3.5, 3.7, 3.8, 3.9, 4, 4.1, 4.2, 4.3, 4.6] | AF[3.35,4.83] AM[3.36,4.83] MF[3.31,5.12] MM[3.31,5.14] | N[2311816];A[472058];AA[250];L[122630];LL[8884];H[111947];HH[4717] | P -Kalium | Plasma |  | Potassium [Moles/volume] in Serum or Plasma |
| 796 | p-k |  |  | 106074 | 54980 | 1% | name | 100 |  | AF[3.44,4.81] AM[3.44,4.8] MF[3.42,4.86] MM[3.38,4.87] | N[3388];A[3962];AA[18];L[33];H[86] | P -Kalium | Plasma |  | Potassium [Moles/volume] in Serum or Plasma |
| 797 | p-na | mmol/l | mmol/l | 7876560 | 428034 | 99% | name+unit+values | 0.02 | [134, 136, 138, 139, 140, 140, 141, 142, 143] | AF[137,144.41] AM[137,144.42] MF[137,144.84] MM[137,144.87] | N[1836407];A[1192275];AA[19];L[634526];LL[8935];H[90631];HH[520] | P -Natrium | Plasma | Native preparation | Sodium [Moles/volume] in Serum or Plasma |
| 798 | p-na |  |  | 89310 | 45771 | 1% | name | 100 |  | AF[137,144.02] AM[137,144.02] MF[137,144.03] MM[137,144.12] | N[1334];A[6987];AA[12];L[64];H[12] | P -Natrium | Plasma | Native preparation | Sodium [Moles/volume] in Serum or Plasma |
| 799 | p-na. | mmol/l | mmol/l | 1467 | 727 | 100% | name+unit+values | 0 | [135, 137, 138, 140, 141, 141, 142, 143, 144] | AF[137,145] | A[295] |  | Plasma |  | Sodium [Moles/volume] in Serum or Plasma |
| 800 | p-na: | mmol/l | mmol/l | 621 | 280 | 100% | name+unit+values | 0 | [132, 134, 135, 136, 138, 139, 140, 141, 142] |  | A[266] |  | Plasma |  | Sodium [Moles/volume] in Serum or Plasma |
| 801 | p-nak |  |  | 261989 | 31393 | 100% | name | 100 |  |  |  |  | Plasma |  | Sodium and Potassium panel - Serum or Plasma |
| 802 | p-nap | mmol/l | mmol/l | 342 | 109 | 100% | name+unit+values | 0.29 | [133, 135, 137, 139, 140, 141, 142, 143, 145] | AF[137,145] AM[137,145] | N[224];L[91];H[27] |  | Plasma |  | Sodium [Moles/volume] in Serum or Plasma |
| 803 | s-k | mmol/l | mmol/l | 158734 | 80052 | 99% | name+unit+values | 0 | [3.8, 4, 4.1, 4.2, 4.2, 4.3, 4.4, 4.5, 4.6] | AF[3.58,5.02] AM[3.59,5.02] MF[3.6,5.05] MM[3.57,5.02] | N[60650];A[255];L[2666];H[1676] | S -Kalium | Serum |  | Potassium [Moles/volume] in Serum or Plasma |
| 804 | s-k |  |  | 1609 | 1325 | 1% | name+values | 78.31 | [3.6, 4, 4.1, 4.2, 4.2, 4.3, 4.4, 4.6, 4.8] | AF[3.6,5.02] AM[3.61,5.07] | N[176];L[364] | S -Kalium | Serum |  | Potassium [Moles/volume] in Serum or Plasma |
| 805 | s-na | mmol/l | mmol/l | 141108 | 75514 | 99% | name+unit+values | 0 | [137, 139, 139, 140, 140, 141, 141, 142, 143] | AF[136.98,145.02] AM[136.97,145.03] MF[136.95,145.13] MM[137,145] | N[53253];A[559];L[7513];H[525] | S -Natrium | Serum | Native preparation | Sodium [Moles/volume] in Serum or Plasma |
| 806 | s-na |  |  | 1010 | 794 | 1% | name+values | 69.6 | [134, 137, 138, 139, 140, 140, 141, 141, 142] | AF[136.9,145.09] AM[136.81,145.19] | N[160];A[12];L[291] | S -Natrium | Serum | Native preparation | Sodium [Moles/volume] in Serum or Plasma |
| 807 | u-k | mmol/l | mmol/l | 3795 | 2826 | 89% | name+unit+values | 0.34 | [12, 17, 22, 27, 32, 38, 44, 53, 71] |  | N[546] | U -Kalium | Urine |  | Potassium [Moles/volume] in Urine |
| 808 | u-k |  |  | 489 | 440 | 11% | name+values | 24.54 | [13, 17, 21, 24, 28, 33, 39, 47, 59] |  | N[42] | U -Kalium | Urine |  | Potassium [Moles/volume] in Urine |
| 809 | u-na | mmol/l | mmol/l | 9746 | 6910 | 77% | name+unit+values | 1.22 | [24, 32, 40, 48, 57, 68, 81, 98, 128] |  | N[1269] | U -Natrium | Urine | Native preparation | Sodium [Moles/volume] in Urine |
| 810 | u-na |  |  | 2974 | 2419 | 23% | name+values | 77.27 | [27, 36, 43, 52, 60, 68, 78, 92, 111] |  | N[189] | U -Natrium | Urine | Native preparation | Sodium [Moles/volume] in Urine |
| 811 | vp-na | mmol/l | mmol/l | 10895 | 4607 | 98% | name+unit+values | 0 | [133, 135, 137, 138, 139, 140, 140, 141, 143] | AF[137,145] AM[137,145] MF[137,145] MM[137,145] | A[3165] |  |  | Native preparation | Sodium [Moles/volume] in Venous blood |
| 812 | vp-na |  |  | 174 | 169 | 2% | name | 100 |  |  |  |  |  | Native preparation | Sodium [Moles/volume] in Venous blood |

