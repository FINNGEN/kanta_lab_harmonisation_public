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
Here is group 121.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3012133 | Amylase [Enzymatic activity/volume] in Body fluid | LOINC | TRUE | U/L | 1.000 | 141,670 |
| 3017315 | Amylase [Enzymatic activity/volume] in Urine | LOINC | TRUE | U/L | 1.000 | 26,340 |
| 3016771 | Amylase [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 1.000 | 7,957,750 |
| 3019396 | Amylase.pancreatic [Enzymatic activity/volume] in Urine | LOINC | TRUE | U/L | 1.000 | 0 |
| 3016417 | Amylase.pancreatic [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 1.000 | 13,270 |
| 3008691 | Amylase [Enzymatic activity/volume] in Peritoneal fluid | LOINC | TRUE | U/L | 1.000 | 110,530 |
| 3015401 | Amylase [Enzymatic activity/volume] in Pleural fluid | LOINC | TRUE | U/L | 1.000 | 49,570 |
| 3005685 | Amylase.salivary [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 1.000 | 6,430 |
| 3027946 | Carbon dioxide [Partial pressure] in Arterial blood | LOINC | TRUE | mm[Hg] | 1.000 | 30,284,470 |
| 3019420 | Tryptase [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 1.000 | 267,340 |
| 46236951 | Amylase [Enzymatic activity/volume] in Serum, Plasma or Blood | LOINC | TRUE | U/L | 0.965 | 25,350 |
| 42868730 | Amylase.pancreatic [Enzymatic activity/volume] in Peritoneal fluid | LOINC | TRUE | U/L | 0.956 | 0 |
| 42868742 | Amylase.pancreatic [Enzymatic activity/volume] in Pleural fluid | LOINC | TRUE | U/L | 0.954 | 0 |
| 40763593 | Tryptase.beta [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.945 | 0 |
| 3014729 | Amylase.P1 [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.935 | 0 |
| 3042084 | Tryptase [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.933 | 0 |
| 3016625 | Amylase S1 [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.933 | 0 |
| 3048601 | Amylase.pancreatic [Enzymatic activity/volume] in Body fluid | LOINC | TRUE | U/L | 0.932 | 6,020 |
| 3033598 | Amylase isoenzymes [Interpretation] in Serum or Plasma | LOINC | TRUE |  | 0.931 | 0 |
| 3004155 | Amylase S2 [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.924 | 0 |
| 3027502 | Tryptase [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.922 | 0 |
| 3025498 | Arylsulfatase [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.922 | 0 |
| 3001415 | Amylase [Enzymatic activity/volume] in 24 hour Urine | LOINC | TRUE | U/L | 0.921 | 0 |
| 3013290 | Carbon dioxide [Partial pressure] in Blood | LOINC | TRUE | mm[Hg] | 0.918 | 14,704,950 |
| 3009039 | Amylase.P2 [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.916 | 0 |
| 40771878 | Amylase [Enzymatic activity/volume] in Serum or Plasma --fasting | LOINC | TRUE | U/L | 0.915 | 0 |
| 3037597 | Macroamylase [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.910 | 1,180 |
| 40762132 | Amylase [Enzymatic activity/volume] in Peritoneal dialysis fluid | LOINC | TRUE | U/L | 0.908 | 0 |
| 3040995 | Amylase [Enzymatic activity/volume] in 12 hour Urine | LOINC | TRUE | U/L | 0.904 | 0 |
| 3036705 | Amylase [Enzymatic activity/volume] in 2 hour Urine | LOINC | TRUE | U/L | 0.904 | 0 |
| 3042655 | Tryptase [Mass/volume] in Body fluid | LOINC | TRUE | ug/L | 0.900 | 0 |
| 3023024 | Carbon dioxide [Partial pressure] in Capillary blood | LOINC | TRUE | mm[Hg] | 0.895 | 1,363,370 |
| 3043739 | Amylase [Enzymatic activity/volume] in Pericardial fluid | LOINC | TRUE | U/L | 0.895 | 0 |
| 3015877 | Amylase.P3 [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.888 | 0 |
| 3021476 | Amylase [Enzymatic activity/volume] in Duodenal fluid | LOINC | TRUE | U/L | 0.887 | 0 |
| 3030968 | Amylase [Enzymatic activity/volume] in Urine collected for unspecified duration | LOINC | TRUE | U/L | 0.884 | 0 |
| 3003932 | Carbon dioxide [Partial pressure] in Arterial cord blood | LOINC | TRUE | mm[Hg] | 0.884 | 103,860 |
| 646602 | Tryptase [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.883 | 0 |
| 3021162 | Amylase [Enzymatic activity/volume] in Specimen | LOINC | TRUE | U/L | 0.882 | 11,860 |
| 3031086 | Tryptase.mature [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.878 | 0 |
| 3048259 | Amylase isoenzymes [Interpretation] in Serum or Plasma Narrative | LOINC | TRUE |  | 0.878 | 0 |
| 46235169 | Amylase [Enzymatic activity/volume] in Blood | LOINC | TRUE | U/L | 0.876 | 59,400 |
| 1450376 | Amylase enzyme activity in urine | SNOMED | TRUE |  | 0.876 | 0 |
| 3045996 | Lipase [Enzymatic activity/volume] in Peritoneal fluid | LOINC | TRUE | U/L | 0.871 | 105,730 |
| 3021447 | Carbon dioxide [Partial pressure] in Venous blood | LOINC | TRUE | mm[Hg] | 0.871 | 1,584,440 |
| 37170103 | Amylase arbitrary concentration in pleural fluid | SNOMED | TRUE |  | 0.870 | 0 |
| 21490848 | Carbon dioxide [Partial pressure] in Pulmonary artery | LOINC | TRUE |  | 0.869 | 0 |
| 4184276 | Amylase measurement, peritoneal fluid | SNOMED | TRUE |  | 0.869 | 0 |
| 3043944 | Alkaline phosphatase [Enzymatic activity/volume] in Peritoneal fluid | LOINC | TRUE | U/L | 0.869 | 0 |
| 3040652 | Amylase [Units/volume] in 24 hour Urine | LOINC | TRUE | [dye'U] | 0.869 | 0 |
| 36303626 | Amylase.pancreatic [Enzymatic activity/volume] in Peritoneal dialysis fluid | LOINC | TRUE | U/L | 0.867 | 0 |
| 3043024 | Amylase [Presence] in Body fluid | LOINC | TRUE |  | 0.862 | 0 |
| 4166837 | Amylase measurement, pleural fluid | SNOMED | TRUE |  | 0.861 | 0 |
| 44816883 | Amylase [Enzymatic activity/volume] in Saliva (oral fluid) | LOINC | TRUE | U/L | 0.860 | 0 |
| 3004142 | Amylase [Enzymatic activity/volume] in Synovial fluid | LOINC | TRUE | U/L | 0.860 | 0 |
| 3048752 | Lipase [Enzymatic activity/volume] in Pleural fluid | LOINC | TRUE | U/L | 0.859 | 1,500 |
| 3046505 | Aldolase [Enzymatic activity/volume] in Pleural fluid | LOINC | TRUE | U/L | 0.858 | 0 |
| 3016801 | Amylase [Enzymatic activity/volume] in Gastric fluid | LOINC | TRUE | U/L | 0.858 | 0 |
| 3017341 | Amylase [Enzymatic activity/volume] in Amniotic fluid | LOINC | TRUE | U/L | 0.849 | 0 |
| 3027480 | Carbon dioxide [Partial pressure] in Body fluid | LOINC | TRUE | mm[Hg] | 0.846 | 1,440 |
| 3021513 | Carbon dioxide [Partial pressure] in Mixed venous blood | LOINC | TRUE | mm[Hg] | 0.843 | 278,560 |
| 1616989 | Carbon dioxide [Partial pressure] in Central venous blood | LOINC | TRUE | mm[Hg] | 0.841 | 0 |
| 3045156 | Carbon dioxide [Partial pressure] adjusted to patient's actual temperature in Arterial blood | LOINC | TRUE | mm[Hg] | 0.838 | 3,062,850 |
| 3020579 | Amylase [Enzymatic activity/time] in 24 hour Urine | LOINC | TRUE | U/(24.h) | 0.830 | 66,140 |
| 37473970 | Arylsulfatase A enzyme activity in plasma | SNOMED | FALSE |  | 0.829 | 0 |
| 3030073 | Trypsin [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.821 | 3,520 |
| 3039358 | Amylase isoenzymes [Interpretation] in Body fluid Narrative | LOINC | TRUE |  | 0.805 | 0 |
| 37172644 | Tryptase enzyme activity in serum | SNOMED | TRUE |  | 0.799 | 0 |
| 3036604 | Creatine kinase isoenzymes [Interpretation] in Serum or Plasma by Electrophoresis | LOINC | TRUE |  | 0.796 | 2,520 |
| 3023763 | Trypsinogen [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.796 | 0 |
| 40759033 | Arylsulfatase [Enzymatic activity/volume] in DBS | LOINC | TRUE | umol/h/L | 0.795 | 0 |
| 4211119 | Arylsulfatase A measurement | SNOMED | TRUE |  | 0.793 | 0 |
| 3014216 | Cerebroside sulfatase [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | umol/h/L | 0.789 | 0 |
| 3009876 | Amylase isoenzyme 3 panel - Serum or Plasma | LOINC | TRUE |  | 0.789 | 0 |
| 40762335 | Arylsulfatase C [Enzymatic activity/mass] in Leukocytes | LOINC | TRUE | mol/h/kg | 0.787 | 0 |
| 3022642 | Arylamidase [Enzymatic activity/volume] in Serum | LOINC | TRUE | U/L | 0.774 | 0 |
| 3010336 | Sulfate [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.770 | 0 |
| 4207979 | Arylsulfatase B measurement | SNOMED | TRUE |  | 0.770 | 0 |
| 3037908 | Alkaline phosphatase isoenzymes [Interpretation] in Serum or Plasma | LOINC | TRUE |  | 0.769 | 3,590 |
| 3025882 | Iduronate-2-Sulfatase [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | nmol/h/L | 0.767 | 0 |
| 3009347 | Lactate dehydrogenase isoenzymes [Interpretation] in Serum or Plasma | LOINC | TRUE |  | 0.758 | 8,190 |
| 3048917 | Creatine kinase isoenzymes [Interpretation] in Serum or Plasma by Electrophoresis Narrative | LOINC | TRUE |  | 0.753 | 0 |
| 4004875 | Amylase isoenzyme measurement | SNOMED | TRUE |  | 0.740 | 423,890 |
| 3010114 | Amylase isoenzyme 7 panel - Serum | LOINC | TRUE |  | 0.733 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3357 | -amyl | u/l | u/l | 4453 | 805 | 92% | name+unit+values | 0.02 | [41, 91, 165, 271, 442, 758, 1320, 2643, 7634] |  | N[1649] |  |  |  | Amylase [Enzymatic activity/volume] in Serum or Plasma |
| 3358 | -amylp | u/l | u/l | 80 | 51 | 84% | name+unit | 0 |  |  | N[56] |  |  |  | Pancreatic amylase [Enzymatic activity/volume] in Serum or Plasma |
| 3359 | -amylp |  |  | 15 | 14 | 16% | name | 100 |  |  | N[9] |  |  |  | Pancreatic amylase [Enzymatic activity/volume] in Serum or Plasma |
| 3360 | ab-artkaas |  |  | 698 | 421 | 100% | name | 100 |  |  |  |  | Arterial blood |  | Carbon dioxide [Partial pressure] in Arterial blood |
| 3361 | as-amyl | u/l | u/l | 293 | 237 | 85% | name+unit+values | 0 | [8, 11, 16, 18, 23, 33, 49, 203, 2228] |  |  | As-Amylaasi | Ascitic fluid |  | Amylase [Enzymatic activity/volume] in Peritoneal fluid |
| 3362 | as-amyl |  |  | 51 | 44 | 15% | name | 100 |  |  |  | As-Amylaasi | Ascitic fluid |  | Amylase [Enzymatic activity/volume] in Peritoneal fluid |
| 3363 | fp-amyl | u/l | u/l | 166 | 120 | 100% | name+unit+values | 0 | [39, 47, 54, 60, 65, 71, 77, 86, 101] |  | A[9] |  | Fasting plasma |  | Amylase [Enzymatic activity/volume] in Serum or Plasma |
| 3364 | fp-amylaasi | u/l | u/l | 20 | 19 | 100% | name+unit | 0 |  |  |  |  | Fasting plasma |  | Amylase [Enzymatic activity/volume] in Serum or Plasma |
| 3365 | p-amyl | u/l | u/l | 393532 | 142269 | 98% | name+unit+values | 0.02 | [26, 34, 41, 47, 53, 59, 68, 80, 104] | AF[25,119.99] AM[25,119.99] MF[26.16,118.55] MM[25.58,119.24] | N[59270];A[48781];L[4841];H[6469] | P -Amylaasi | Plasma |  | Amylase [Enzymatic activity/volume] in Serum or Plasma |
| 3366 | p-amyl |  |  | 6138 | 4243 | 2% | name | 100 |  | AF[25,120] AM[25,120] MF[25,120] MM[25,120] | N[108];A[826];L[792] | P -Amylaasi | Plasma |  | Amylase [Enzymatic activity/volume] in Serum or Plasma |
| 3367 | p-amyl. | u/l | u/l | 60 | 54 | 100% | name+unit | 0 |  |  | A[7] |  | Plasma |  | Amylase [Enzymatic activity/volume] in Serum or Plasma |
| 3368 | p-amylaasi | u/l | u/l | 3263 | 1952 | 98% | name+unit+values | 0.09 | [25, 34, 40, 46, 52, 59, 67, 79, 103] | AF[25,120] AM[25,120] | N[498];A[528] |  | Plasma |  | Amylase [Enzymatic activity/volume] in Serum or Plasma |
| 3369 | p-amylaasi |  |  | 62 | 58 | 2% | name | 100 |  | AF[25,120] AM[25,120] |  |  | Plasma |  | Amylase [Enzymatic activity/volume] in Serum or Plasma |
| 3370 | p-amylp | u/l | u/l | 102430 | 41180 | 85% | name+unit+values | 0 | [15, 20, 23, 27, 30, 34, 40, 51, 83] | AF[5.04,64.98] AM[5.5,64.99] MF[9,52.86] MM[10,54] | N[40641];A[8617];L[1081];H[6516];HH[2312] | P -Amylaasi, haimaperäinen | Plasma |  | Amylase.pancreatic [Enzymatic activity/volume] in Serum or Plasma |
| 3371 | p-amylp |  |  | 18231 | 9379 | 15% | name | 100 |  | AF[0.37,65] AM[0.45,65] | N[15078];A[414];L[286] | P -Amylaasi, haimaperäinen | Plasma |  | Amylase.pancreatic [Enzymatic activity/volume] in Serum or Plasma |
| 3372 | pa-amyl | u/l | u/l | 189 | 89 | 94% | name+unit+values | 0 | [6, 9, 13, 24, 37, 72, 393, 2039, 15620] |  |  | Pa-Amylaasi | Pancreatic juice |  | Amylase [Enzymatic activity/volume] in Pancreatic fluid |
| 3373 | pa-amyl |  |  | 13 | 9 | 6% | name | 100 |  |  |  | Pa-Amylaasi | Pancreatic juice |  | Amylase [Enzymatic activity/volume] in Pancreatic fluid |
| 3374 | pf-amyl | u/l | u/l | 557 | 446 | 69% | name+unit+values | 0 | [12, 16, 20, 24, 28, 33, 39, 48, 64] |  |  | Pf-Amylaasi | Pleural fluid |  | Amylase [Enzymatic activity/volume] in Pleural fluid |
| 3375 | pf-amyl |  |  | 254 | 222 | 31% | name | 100 |  |  |  | Pf-Amylaasi | Pleural fluid |  | Amylase [Enzymatic activity/volume] in Pleural fluid |
| 3376 | s-amyl | u/l | u/l | 11796 | 10044 | 99% | name+unit+values | 0.03 | [33, 40, 45, 50, 54, 60, 66, 75, 91] | AF[24.98,119.96] AM[25,119.93] MF[27.46,116.92] | N[4376];A[160];L[252];H[313] | S -Amylaasi | Serum |  | Amylase [Enzymatic activity/volume] in Serum or Plasma |
| 3377 | s-amyl |  |  | 136 | 124 | 1% | name+values | 22.79 | [34, 40, 46, 53, 62, 67, 85, 124, 159] | AF[26.07,112.86] | N[49];A[18];L[8] | S -Amylaasi | Serum |  | Amylase [Enzymatic activity/volume] in Serum or Plasma |
| 3378 | s-amyl-is |  |  | 448 | 369 | 97% | name | 100 |  |  | N[69] | S -Amylaasi, isoentsyymit | Serum | Isoenzymes | Amylase isoenzymes [Interpretation] in Serum or Plasma by Electrophoresis |
| 3379 | s-amylaasi | u/l | u/l | 64 | 63 | 100% | name+unit+values | 0 | [29, 41, 47, 51, 60, 67, 72, 89, 110] | AF[25.38,117.44] | N[55] |  | Serum |  | Amylase [Enzymatic activity/volume] in Serum or Plasma |
| 3380 | s-amylp | u/l | u/l | 303 | 271 | 82% | name+unit+values | 0 | [15, 20, 26, 30, 36, 43, 54, 69, 142] | AF[9.7,55.18] AM[7.77,53.92] | N[73];A[84];H[15] | S -Amylaasi, haimaperäinen | Serum |  | Amylase.pancreatic [Enzymatic activity/volume] in Serum or Plasma |
| 3381 | s-amylp |  |  | 68 | 63 | 18% | name | 17.65 |  | AF[10.11,53] AM[12.05,53.58] | A[25] | S -Amylaasi, haimaperäinen | Serum |  | Amylase.pancreatic [Enzymatic activity/volume] in Serum or Plasma |
| 3382 | s-amyls | u/l | u/l | 278 | 250 | 82% | name+unit+values | 0 | [13, 19, 24, 29, 35, 45, 68, 82, 121] | AF[16,71.22] AM[15.71,66.54] | N[61];A[92];L[8];H[14] | S -Amylaasi, sylkiperäinen | Serum |  | Amylase.salivary [Enzymatic activity/volume] in Serum or Plasma |
| 3383 | s-amyls |  |  | 62 | 57 | 18% | name | 20.97 |  | AM[16.15,70.77] | A[19] | S -Amylaasi, sylkiperäinen | Serum |  | Amylase.salivary [Enzymatic activity/volume] in Serum or Plasma |
| 3384 | s-amyltot | u/l | u/l | 12 | 11 | 100% | name+unit | 0 |  |  |  |  | Serum |  | Amylase [Enzymatic activity/volume] in Serum or Plasma |
| 3385 | s-aridhas | ug/l | ug/l | 106 | 89 | 67% | name+unit+values | 0 | [141, 203, 233, 284, 324, 360, 420, 485, 645] |  | N[37];A[17];H[7] |  | Serum |  | Arylsulfatase A [Mass/volume] in Serum or Plasma |
| 3386 | s-tryptaasi | ug/l | ug/l | 534 | 421 | 100% | name+unit+values | 0 | [3, 3.8, 4.5, 5.2, 6, 6.8, 8.3, 12.5, 21.2] | AF[,11.68] AM[,12.25] | N[330];A[79];H[24] |  | Serum |  | Tryptase [Mass/volume] in Serum or Plasma |
| 3387 | se-amyl | u/l | u/l | 1785 | 667 | 87% | name+unit+values | 0.78 | [8, 15, 24, 42, 80, 197, 551, 1620, 8901] |  | N[23] | Se-Amylaasi | Secretion |  | Amylase [Enzymatic activity/volume] in Body fluid |
| 3388 | se-amyl |  |  | 277 | 176 | 13% | name | 100 |  |  | N[16] | Se-Amylaasi | Secretion |  | Amylase [Enzymatic activity/volume] in Body fluid |
| 3389 | tryptaasi | ug/l | ug/l | 187 | 132 | 100% | name+unit+values | 0 | [2.9, 3.5, 4.4, 5.4, 6.2, 7.6, 14.7, 26.9, 95.1] | AF[0,13.5] AM[0,13.5] | N[69];A[49];H[11] |  |  |  | Tryptase [Mass/volume] in Serum or Plasma |
| 3390 | u-amyl | u/l | u/l | 2813 | 2261 | 94% | name+unit+values | 0.04 | [40, 61, 85, 111, 143, 184, 245, 330, 543] | AF[17.15,580.56] AM[17.04,580.16] | N[121];A[105];L[40];H[128];HH[34] | U -Amylaasi | Urine |  | Amylase [Enzymatic activity/volume] in Urine |
| 3391 | u-amyl |  |  | 195 | 182 | 6% | name+values | 50.26 | [46, 104, 137, 162, 206, 272, 358, 598, 1056] | AF[22.28,602.22] AM[21,597.14] | N[11];A[20];H[9] | U -Amylaasi | Urine |  | Amylase [Enzymatic activity/volume] in Urine |
| 3392 | u-amylp | u/l | u/l | 115 | 110 | 88% | name+unit+values | 0 | [33, 46, 72, 92, 115, 174, 251, 349, 558] | AM[,380] | N[34];A[8];H[11] | U -Amylaasi, haimaperäinen | Urine |  | Amylase.pancreatic [Enzymatic activity/volume] in Urine |
| 3393 | u-amylp |  |  | 16 | 16 | 12% | name | 25 |  |  |  | U -Amylaasi, haimaperäinen | Urine |  | Amylase.pancreatic [Enzymatic activity/volume] in Urine |

