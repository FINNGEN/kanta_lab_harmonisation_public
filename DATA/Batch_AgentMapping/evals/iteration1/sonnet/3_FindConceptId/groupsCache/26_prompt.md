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
Here is group 26.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3008152 | Bicarbonate [Moles/volume] in Arterial blood | LOINC | TRUE | mmol/L | 1.000 | 24,831,800 |
| 3015235 | Bicarbonate [Moles/volume] in Capillary blood | LOINC | TRUE | mmol/L | 1.000 | 953,280 |
| 3023081 | Carboxyhemoglobin/Hemoglobin.total in Blood | LOINC | TRUE | % | 1.000 | 1,158,940 |
| 3044242 | Glucose [Moles/volume] in Arterial blood | LOINC | TRUE | mmol/L | 1.000 | 98,080 |
| 3002173 | Hemoglobin [Mass/volume] in Arterial blood | LOINC | TRUE | g/L | 1.000 | 10,283,980 |
| 3000963 | Hemoglobin [Mass/volume] in Blood | LOINC | TRUE | g/L | 1.000 | 404,041,080 |
| 3022217 | INR in Platelet poor plasma by Coagulation assay | LOINC | TRUE | 1 | 1.000 | 72,776,170 |
| 3028271 | Lactate [Moles/volume] in Capillary blood | LOINC | TRUE | mmol/L | 1.000 | 102,780 |
| 3008037 | Lactate [Moles/volume] in Venous blood | LOINC | TRUE | mmol/L | 1.000 | 836,870 |
| 3009744 | MCHC [Entitic Mass/volume] in Red Blood Cells by Automated count | LOINC | TRUE | g/L | 1.000 | 210,549,670 |
| 3025839 | Triglyceride [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 1.000 | 3,225,460 |
| 3000067 | Parathyrin.intact [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.976 | 4,824,320 |
| 3042605 | INR in Platelet poor plasma or blood by Coagulation assay | LOINC | TRUE | 1 | 0.970 | 1,518,890 |
| 3028653 | Carboxyhemoglobin/Hemoglobin.total in Arterial blood | LOINC | TRUE | % | 0.946 | 4,826,990 |
| 3014218 | Bicarbonate [Moles/volume] standard in Arterial blood | LOINC | TRUE | mmol/L | 0.937 | 3,062,860 |
| 40762896 | Parathyrin.intact [Mass/volume] in Body fluid | LOINC | TRUE | ng/L | 0.937 | 1,800 |
| 3004490 | Bicarbonate [Moles/volume] standard in Capillary blood | LOINC | TRUE | mmol/L | 0.936 | 0 |
| 3019550 | Sodium [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.935 | 410,617,930 |
| 3005491 | Lactate [Moles/volume] in Plasma venous | LOINC | TRUE | mmol/L | 0.931 | 144,830 |
| 1175563 | Parathyrin.1-84 [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | ng/L | 0.930 | 0 |
| 3024317 | Carboxyhemoglobin/Hemoglobin.total in Capillary blood | LOINC | TRUE | % | 0.929 | 4,530 |
| 3033973 | Parathyrin.intact [Mass/volume] in Serum or Plasma --baseline | LOINC | TRUE | ng/L | 0.927 | 2,330 |
| 3010566 | Parathyrin.intact [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 0.926 | 116,490 |
| 3022192 | Triglyceride [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.926 | 122,062,100 |
| 3048773 | Triglyceride [Moles/volume] in Serum or Plasma --fasting | LOINC | TRUE | mmol/L | 0.925 | 0 |
| 3002106 | Lactate [Mass/volume] in Venous blood | LOINC | TRUE | mg/L | 0.918 | 2,740 |
| 3010517 | Carboxyhemoglobin/Hemoglobin.total in Venous blood | LOINC | TRUE | % | 0.918 | 328,480 |
| 3000285 | Sodium [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.913 | 15,852,820 |
| 3031266 | Glucose [Mass/volume] in Arterial blood | LOINC | TRUE | mg/L | 0.913 | 794,670 |
| 3005949 | Lactate [Moles/volume] in Mixed venous blood | LOINC | TRUE | mmol/L | 0.913 | 27,320 |
| 3050084 | Parathyrin [Mass/volume] in Serum or Plasma --pre dose calcium | LOINC | TRUE | ng/L | 0.912 | 0 |
| 3040968 | Lactate [Mass/volume] in Capillary blood | LOINC | TRUE | mg/L | 0.912 | 2,370 |
| 46235784 | Sodium [Moles/volume] in Serum, Plasma or Blood | LOINC | TRUE | mmol/L | 0.910 | 35,200 |
| 645314 | Parathyrin.intact [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.907 | 0 |
| 3047181 | Lactate [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.907 | 2,402,890 |
| 3006576 | Bicarbonate [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.904 | 9,677,810 |
| 36303407 | Parathyrin.intact goal [Mass/volume] Serum or Plasma | LOINC | TRUE |  | 0.902 | 0 |
| 3028961 | Parathyrin.intact [Mass/volume] in Serum or Plasma --5th specimen | LOINC | TRUE | ng/L | 0.902 | 0 |
| 40765007 | MCHC [Entitic Mass/volume] in Red Blood Cells from Fetus by Automated count | LOINC | TRUE | g/L | 0.899 | 0 |
| 3038920 | Triglyceride in VLDL [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.898 | 1,410 |
| 3029044 | Parathyrin.intact [Mass/volume] in Serum or Plasma --1st specimen | LOINC | TRUE | ng/L | 0.898 | 0 |
| 21490721 | Hemoglobin [Moles/volume] in Arterial blood | LOINC | TRUE | mmol/L | 0.896 | 0 |
| 3020491 | Glucose [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.894 | 3,902,940 |
| 3019038 | Triglyceride [Moles/volume] in Serum or Plasma --12 hours fasting | LOINC | TRUE | mmol/L | 0.894 | 0 |
| 3017809 | Bicarbonate [Moles/volume] in Arterial cord blood | LOINC | TRUE | mmol/L | 0.892 | 584,490 |
| 42868692 | Triglyceride [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.892 | 54,410 |
| 3006239 | Hemoglobin [Mass/volume] in Arterial blood by Oximetry | LOINC | TRUE | g/L | 0.890 | 934,310 |
| 3003338 | MCHC [Entitic Mass/volume] in Red Blood Cells | LOINC | TRUE | g/L | 0.890 | 412,003,450 |
| 3043688 | Hemoglobin [Mass/volume] in Body fluid | LOINC | TRUE | g/L | 0.888 | 10,571,510 |
| 3012789 | Triglyceride [Moles/volume] in Specimen | LOINC | TRUE | mmol/L | 0.887 | 7,410 |
| 3027484 | Hemoglobin [Mass/volume] in Blood by calculation | LOINC | TRUE | g/L | 0.887 | 8,657,930 |
| 36305056 | Carboxyhemoglobin/Hemoglobin.total in Arterial blood by Pulse oximetry | LOINC | TRUE |  | 0.885 | 0 |
| 3050630 | Triglyceride in HDL 3 [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.883 | 0 |
| 42869645 | Carboxyhemoglobin/Hemoglobin.total [Pure mass fraction] in Blood | LOINC | TRUE |  | 0.879 | 0 |
| 3018405 | Lactate [Moles/volume] in Arterial blood | LOINC | TRUE | mmol/L | 0.878 | 4,651,140 |
| 40763950 | INR in Platelet poor plasma from Fetus by Coagulation assay | LOINC | TRUE | 1 | 0.874 | 0 |
| 3040151 | Glucose [Moles/volume] in Capillary blood | LOINC | TRUE | mmol/L | 0.873 | 0 |
| 3038515 | Glucose [Moles/volume] in Venous blood | LOINC | TRUE | mmol/L | 0.873 | 14,910 |
| 1616670 | Carboxyhemoglobin/Hemoglobin.total in Central venous blood | LOINC | TRUE | % | 0.871 | 0 |
| 3041473 | Sodium [Moles/volume] in Venous blood | LOINC | TRUE | mmol/L | 0.871 | 118,510 |
| 645703 | Hemoglobin [Measurement] in Arterial blood | LOINC | FALSE |  | 0.871 | 0 |
| 3012030 | MCH [Entitic mass] by Automated count | LOINC | TRUE | pg | 0.870 | 223,843,360 |
| 40766250 | Carboxyhemoglobin/Hemoglobin.total in Arterial cord blood | LOINC | TRUE | % | 0.869 | 0 |
| 3043706 | Sodium [Moles/volume] in Arterial blood | LOINC | TRUE | mmol/L | 0.867 | 2,453,870 |
| 3022810 | Sodium [Moles/volume] in Body fluid | LOINC | TRUE | mmol/L | 0.867 | 1,226,520 |
| 3018677 | aPTT in Platelet poor plasma by Coagulation assay | LOINC | TRUE | s | 0.865 | 30,113,660 |
| 3034030 | Carboxyhemoglobin/Hemoglobin.total in Mixed venous blood | LOINC | TRUE | % | 0.863 | 11,410 |
| 3038702 | Sodium [Moles/volume] in Capillary blood | LOINC | TRUE | mmol/L | 0.862 | 544,340 |
| 40758903 | Hemoglobin [Mass/volume] in Blood by Oximetry | LOINC | TRUE | g/L | 0.861 | 18,540 |
| 40759053 | Lactate [Moles/volume] in Cord blood | LOINC | TRUE | mmol/L | 0.861 | 0 |
| 3020410 | Lactate [Moles/volume] in Arterial plasma | LOINC | TRUE | mmol/L | 0.859 | 197,850 |
| 3022493 | Free Hemoglobin [Mass/volume] in Plasma | LOINC | TRUE | mg/L | 0.859 | 126,150 |
| 3026101 | Triglyceride [Moles/volume] in Body fluid | LOINC | TRUE | mmol/L | 0.859 | 11,160 |
| 3006184 | Hemoglobin [Mass/volume] in Capillary blood | LOINC | TRUE | g/L | 0.858 | 545,330 |
| 3038248 | Deoxyhemoglobin [Mass/volume] in Blood | LOINC | TRUE | g/L | 0.858 | 100,680 |
| 3040324 | Triglyceride in HDL 2 [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.858 | 0 |
| 42869643 | Carboxyhemoglobin/Hemoglobin.total [Pure mass fraction] in Capillary blood | LOINC | TRUE |  | 0.858 | 0 |
| 648264 | Glucose [Measurement] in Arterial blood | LOINC | FALSE |  | 0.852 | 0 |
| 3027901 | Hemoglobin [Mass/volume] in Arterial cord blood | LOINC | TRUE | g/L | 0.852 | 0 |
| 3004119 | Hemoglobin [Mass/volume] in Venous blood | LOINC | TRUE | g/L | 0.852 | 622,250 |
| 3014111 | Lactate [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.851 | 28,332,170 |
| 3027273 | Bicarbonate [Moles/volume] in Venous blood | LOINC | TRUE | mmol/L | 0.851 | 1,240,060 |
| 3041008 | Bicarbonate [Moles/volume] standard in Arterial cord blood | LOINC | TRUE | mmol/L | 0.850 | 0 |
| 3037749 | Bicarbonate [Moles/volume] in Cord blood | LOINC | TRUE | mmol/L | 0.849 | 41,200 |
| 3004825 | Lactate [Moles/volume] in Body fluid | LOINC | TRUE | mmol/L | 0.847 | 7,220 |
| 46236948 | Glucose [Moles/volume] in Serum, Plasma or Blood | LOINC | TRUE | mmol/L | 0.847 | 0 |
| 40762352 | Hemoglobin A1c/Hemoglobin.total in Blood by IFCC protocol | LOINC | TRUE | % | 0.847 | 2,545,970 |
| 40762351 | Hemoglobin [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.846 | 4,612,970 |
| 3005673 | Hemoglobin A1c/Hemoglobin.total in Blood by HPLC | LOINC | TRUE | % | 0.846 | 3,919,530 |
| 40765129 | Hemoglobin A1c/Hemoglobin.total in Blood by JDS/JSCC protocol | LOINC | TRUE | % | 0.841 | 0 |
| 3004410 | Hemoglobin A1c/Hemoglobin.total in Blood | LOINC | TRUE | % | 0.840 | 107,300,520 |
| 3037666 | Prothrombin time (PT) in Platelet poor plasma by Coagulation 1:1 saline | LOINC | TRUE | s | 0.835 | 3,020 |
| 1761753 | Glucose [Moles/volume] in Mixed venous blood | LOINC | TRUE | mmol/L | 0.834 | 0 |
| 3007628 | Bicarbonate [Moles/volume] standard in Venous blood | LOINC | TRUE | mmol/L | 0.834 | 1,034,110 |
| 3013826 | Glucose [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.834 | 1,504,690 |
| 1616794 | Bicarbonate [Moles/volume] in Central venous blood | LOINC | TRUE | mmol/L | 0.833 | 0 |
| 3035173 | Hydrogen ion [Moles/volume] in Arterial blood | LOINC | TRUE | mmol/L | 0.833 | 0 |
| 3026681 | Sodium [Moles/volume] in Specimen | LOINC | TRUE | mmol/L | 0.833 | 34,440 |
| 3016293 | Bicarbonate [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.831 | 32,866,510 |
| 1617100 | Bicarbonate [Moles/volume] standard in Central venous blood | LOINC | TRUE | mmol/L | 0.831 | 0 |
| 40762530 | MCHC [Entitic Moles/volume] in Red Blood Cells | LOINC | TRUE | mmol/L | 0.830 | 0 |
| 3031248 | Chloride [Moles/volume] in Arterial blood | LOINC | TRUE | mmol/L | 0.829 | 534,400 |
| 3030992 | aPTT in Pooled Platelet poor plasma by Coagulation assay | LOINC | TRUE | s | 0.826 | 0 |
| 3003181 | Sodium [Moles/volume] in Urine | LOINC | TRUE | mmol/L | 0.825 | 2,477,530 |
| 3051314 | MCHC [Entitic Mass/volume] in Red Blood Cells from Cord blood | LOINC | TRUE | g/L | 0.824 | 1,350 |
| 3039326 | INR in Platelet poor plasma by Coagulation assay --post heparin neutralization | LOINC | TRUE | 1 | 0.823 | 0 |
| 3001257 | Free Hemoglobin [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.823 | 1,036,190 |
| 3001838 | Sodium [Moles/volume] in Red Blood Cells | LOINC | TRUE | mmol/L | 0.822 | 32,160 |
| 3035729 | Glucose [Moles/volume] in Body fluid | LOINC | TRUE | mmol/L | 0.821 | 22,960 |
| 36303940 | Free Hemoglobin [Mass/volume] in Body fluid | LOINC | TRUE | mg/L | 0.819 | 0 |
| 3029461 | Hemoglobin [Mass/volume] in Arterial cord blood by calculation | LOINC | TRUE | g/L | 0.818 | 5,240 |
| 3038102 | aPTT in Control Platelet poor plasma by Coagulation assay | LOINC | TRUE | s | 0.818 | 702,620 |
| 3007263 | Hemoglobin A1c/Hemoglobin.total in Blood by calculation | LOINC | TRUE | % | 0.817 | 242,730 |
| 3023599 | MCV [Entitic mean volume] in Red Blood Cells by Automated count | LOINC | TRUE | fL | 0.814 | 221,833,740 |
| 40757420 | Hemoglobin [Mass/volume] in Blood from Blood product unit | LOINC | TRUE | g/L | 0.810 | 0 |
| 3033891 | Prothrombin time (PT) in Control Platelet poor plasma by Coagulation assay | LOINC | TRUE | s | 0.804 | 795,060 |
| 3016407 | Fibrinogen [Mass/volume] in Platelet poor plasma by Coagulation assay | LOINC | TRUE | mg/L | 0.798 | 7,649,810 |
| 3005446 | Hemoglobin A1/Hemoglobin.total in Blood | LOINC | TRUE | % | 0.796 | 124,890 |
| 3031973 | Hemoglobin A/Hemoglobin.total in Blood by HPLC | LOINC | TRUE | % | 0.781 | 37,940 |
| 3003309 | Hemoglobin A1c/Hemoglobin.total in Blood by Electrophoresis | LOINC | TRUE | % | 0.777 | 22,940 |
| 42869630 | Hemoglobin A1c/Hemoglobin.total [Pure mass fraction] in Blood | LOINC | TRUE |  | 0.774 | 0 |
| 36032094 | Hemoglobin A1c/Hemoglobin.total in DBS | LOINC | TRUE | % | 0.765 | 23,240 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 538 | bikarbonaatti(aktuaali),kapillaariveri | mmol/l | mmol/l | 3757 | 1650 | 97% | name+unit+values | 0 | [18.5, 20.6, 22.1, 23.2, 24.2, 25.3, 26.5, 28.1, 30.9] | AF[22,27] AM[22,27] MF[22,27] MM[22,27] | N[622];A[952];L[531];H[559] |  |  |  | Bicarbonate [Moles/volume] in Capillary blood |
| 539 | bikarbonaatti(aktuaali),valtimoveri | mmol/l | mmol/l | 1419 | 714 | 95% | name+unit+values | 0 | [20.1, 22.3, 23.5, 24.7, 25.8, 26.8, 28, 29.3, 32] | AF[22,27] AM[22,27] | N[150];A[469];L[54];H[277] |  |  |  | Bicarbonate [Moles/volume] in Arterial blood |
| 540 | e-hemoglobiini(massakonsentraatio) | g/l | g/l | 45365 | 7875 | 100% | name+unit+values | 0 | [314, 320, 324, 327, 329, 332, 335, 339, 344] | AF[320,355] AM[320,355] | N[3478];A[9422] |  | Erythrocyte |  | Hemoglobin [Mass/volume] in Red Blood Cells |
| 541 | e-hemoglobiini(massakonsentraatio) |  |  | 23 | 22 | 0% | name | 100 |  |  |  |  | Erythrocyte |  | Hemoglobin [Mass/volume] in Red Blood Cells |
| 542 | e-hemoglobiini,keskimassakonsentraatio | g/l | g/l | 162880 | 39427 | 100% | name+unit+values | 0 | [314, 320, 324, 327, 330, 332, 335, 339, 343] | AF[317.98,357.06] AM[318,357.03] MF[315.5,357.33] MM[317.58,357.9] | N[80653];A[15532];L[9401];H[138] |  | Erythrocyte |  | MCHC [Entitic Mass/volume] in Red Blood Cells by Automated count |
| 543 | e-hemoglobiini,keskimassakonsentraatio |  |  | 350 | 285 | 0% | name | 96 |  | AF[318.42,356.71] AM[318.33,356.96] | N[159] |  | Erythrocyte |  | MCHC [Entitic Mass/volume] in Red Blood Cells by Automated count |
| 544 | glukoosi(verikaasulaite),valtimoveri | mmol/l | mmol/l | 870 | 451 | 95% | name+unit+values | 0 | [5.3, 5.9, 6.5, 6.9, 7.5, 8.2, 9.1, 10.3, 12.9] | AF[4,6] AM[4,6] | N[55];A[442];H[241] |  |  |  | Glucose [Moles/volume] in Arterial blood |
| 545 | hemoglobiini(totaali),valtimoveri | g/l | g/l | 1379 | 690 | 92% | name+unit+values | 0 | [89, 99, 108, 115, 123, 129, 135, 142, 153] | AF[117,155] AM[134,167] | N[82];A[438];L[346];H[34] |  |  |  | Hemoglobin [Mass/volume] in Arterial blood |
| 546 | hemoglobiini,hiilimonoksidi,veri | % | % | 7839 | 3951 | 95% | name+unit+values | 0.01 | [0.8, 1, 1.1, 1.1, 1.2, 1.3, 1.5, 1.6, 2] | AF[,2.3] AM[,2.3] MF[,2.3] MM[,2.3] | N[221];A[547];H[26] |  |  |  | Carboxyhemoglobin/Hemoglobin.total in Blood |
| 547 | hemoglobiini,hiilimonoksidi,veri |  |  | 380 | 324 | 5% | name | 91.84 |  | AF[,2.3] AM[,2.3] |  |  |  |  | Carboxyhemoglobin/Hemoglobin.total in Blood |
| 548 | hemoglobiini,keskimassakonsentraatio(e-mchc) | g/l | g/l | 61 | 53 | 100% | name+unit | 0 |  | AF[320,355] AM[320,355] |  |  |  |  | MCHC [Entitic Mass/volume] in Red Blood Cells by Automated count |
| 549 | hemoglobiini,pikatesti,veri | g/l | g/l | 402 | 365 | 79% | name+unit+values | 0 | [113, 121, 128, 133, 136, 141, 144, 149, 156] |  | A[84];L[20] |  |  |  | Hemoglobin [Mass/volume] in Blood |
| 550 | hemoglobiini,pikatesti,veri |  |  | 106 | 73 | 21% | name+values | 2.83 | [87, 98, 107, 115, 119, 123, 129, 137, 143] |  | N[14] |  |  |  | Hemoglobin [Mass/volume] in Blood |
| 551 | hemoglobiini-a1c,glykoitunut(b-hba1c) | mmol/mol | mmol/mol | 1452 | 796 | 98% | name+unit+values | 0 | [33, 35, 36, 37, 38, 39, 41, 44, 50] | AM[20,42] | N[1109];A[343] |  |  |  | Hemoglobin A1c/Hemoglobin.total in Blood by IFCC protocol |
| 552 | hemoglobiini-a1c,glykoitunut(b-hba1c) |  |  | 31 | 30 | 2% | name | 100 |  |  | N[31] |  |  |  | Hemoglobin A1c/Hemoglobin.total in Blood by IFCC protocol |
| 553 | laktaatti(verikaasulaite),kapillaariveri | mmol/l | mmol/l | 660 | 403 | 95% | name+unit+values | 0 | [0.9, 1, 1.2, 1.4, 1.6, 1.8, 2, 2.3, 3.2] | AF[0.5,1.6] AM[0.5,1.6] | N[169];A[132];H[169] |  |  |  | Lactate [Moles/volume] in Capillary blood |
| 554 | laktaatti(verikaasulaite),kapillaariveri |  |  | 36 | 36 | 5% | name | 100 |  |  |  |  |  |  | Lactate [Moles/volume] in Capillary blood |
| 555 | laktaatti(verikaasulaite),laskimoveri | mmol/l | mmol/l | 7055 | 3698 | 96% | name+unit+values | 0 | [0.8, 0.9, 1.1, 1.2, 1.4, 1.5, 1.8, 2.1, 2.9] | AF[0.5,2.2] AM[0.5,2.2] MF[0.5,2.2] MM[0.5,2.2] | N[44];A[1273];H[11] |  |  |  | Lactate [Moles/volume] in Venous blood |
| 556 | laktaatti(verikaasulaite),laskimoveri |  |  | 321 | 285 | 4% | name | 100 |  | AF[0.5,2.2] AM[0.5,2.2] |  |  |  |  | Lactate [Moles/volume] in Venous blood |
| 557 | natrium(verikaasulaite),plasma | mmol/l | mmol/l | 7886 | 3962 | 96% | name+unit+values | 0 | [130, 134, 136, 138, 139, 140, 141, 142, 144] | AF[137,144] AM[137,144] MF[137,144] MM[137,144] | N[151];A[2958];L[125];H[33] |  |  |  | Sodium [Moles/volume] in Plasma |
| 558 | parathormoni,plasmasta,paastotilassa | ng/l | ng/l | 2184 | 851 | 99% | name+unit+values | 0 | [45, 62, 82, 102, 126, 158, 207, 298, 469] | AF[15,70] AM[15,70] | A[1560];H[90] |  |  |  | Parathyrin.intact [Mass/volume] in Plasma |
| 559 | parathormoni,plasmasta,paastotilassa |  |  | 11 | 10 | 1% | name | 100 |  |  |  |  |  |  | Parathyrin.intact [Mass/volume] in Plasma |
| 560 | triglyseriditplasmasta,paastotila | mmol/l | mmol/l | 1584 | 889 | 100% | name+unit+values | 0 | [0.61, 0.73, 0.84, 0.94, 1.07, 1.22, 1.4, 1.66, 2.07] |  | N[1315];A[269] |  |  |  | Triglyceride [Moles/volume] in Serum or Plasma |
| 561 | triglyseriditplasmasta,paastotila(ko) | mmol/l | mmol/l | 103 | 100 | 100% | name+unit+values | 0 | [0.66, 0.74, 0.84, 0.97, 1.03, 1.17, 1.31, 1.65, 1.95] |  | N[94];A[9] |  |  |  | Triglyceride [Moles/volume] in Serum or Plasma |
| 562 | tromboplastiiniaika,inr-tulos | inr | inr | 2730 | 383 | 94% | name+unit+values | 0 | [1.1, 1.7, 2, 2.2, 2.4, 2.5, 2.7, 3, 3.3] | AM[0.9,1.2] | N[61];A[2368] |  |  |  | INR in Platelet poor plasma by Coagulation assay |
| 563 | tromboplastiiniaika,inr-tulos |  |  | 186 | 59 | 6% | name | 100 |  | AF[0.9,1.2] AM[0.9,1.2] | N[94] |  |  |  | INR in Platelet poor plasma by Coagulation assay |
| 564 | tromboplastiiniaika,inr-tulostus | inr | inr | 14781 | 3196 | 84% | name+unit+values | 0 | [1, 1.1, 1.2, 1.7, 2.1, 2.3, 2.5, 2.8, 3.2] | AF[0.9,1.2] AM[0.9,1.2] | N[24];A[8952] |  |  |  | INR in Platelet poor plasma by Coagulation assay |
| 565 | tromboplastiiniaika,inr-tulostus |  |  | 2187 | 787 | 12% | name | 100 |  | AF[0.9,1.2] AM[0.92,1.23] | A[14] |  |  |  | INR in Platelet poor plasma by Coagulation assay |
| 566 | tromboplastiiniaika,inr-tulostus,plasma | inr | inr | 14065 | 3217 | 98% | name+unit+values | 0 | [1, 1, 1.1, 1.1, 1.3, 1.7, 2.2, 2.6, 3] | AF[0.9,1.2] AM[0.9,1.2] MF[0.9,1.2] | N[49];A[4167];L[31];H[3069] |  |  |  | INR in Platelet poor plasma by Coagulation assay |
| 567 | tromboplastiiniaika,inr-tulostus,plasma |  |  | 276 | 200 | 2% | name | 91.3 |  | AF[0.9,1.2] AM[0.9,1.2] | A[20] |  |  |  | INR in Platelet poor plasma by Coagulation assay |
| 568 | tromboplastiiniaika,inr-tulostus,plasmasta | inr | inr | 22193 | 4580 | 91% | name+unit+values | 0 | [1, 1, 1.1, 1.5, 2, 2.2, 2.5, 2.7, 3.2] | AF[2,3] AM[2,3] | A[13488];L[239];H[78] |  |  |  | INR in Platelet poor plasma by Coagulation assay |
| 569 | tromboplastiiniaika,inr-tulostus,plasmasta |  |  | 2323 | 765 | 9% | name | 100 |  | AF[2,3] AM[2,3] | A[39] |  |  |  | INR in Platelet poor plasma by Coagulation assay |

