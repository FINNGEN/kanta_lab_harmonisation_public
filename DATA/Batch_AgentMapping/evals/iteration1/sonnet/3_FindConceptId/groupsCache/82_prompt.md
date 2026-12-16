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
Here is group 82.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3027946 | Carbon dioxide [Partial pressure] in Arterial blood | LOINC | TRUE | mm[Hg] | 1.000 | 30,284,470 |
| 3013290 | Carbon dioxide [Partial pressure] in Blood | LOINC | TRUE | mm[Hg] | 1.000 | 14,704,950 |
| 3023024 | Carbon dioxide [Partial pressure] in Capillary blood | LOINC | TRUE | mm[Hg] | 1.000 | 1,363,370 |
| 3021447 | Carbon dioxide [Partial pressure] in Venous blood | LOINC | TRUE | mm[Hg] | 1.000 | 1,584,440 |
| 3021513 | Carbon dioxide [Partial pressure] in Mixed venous blood | LOINC | TRUE | mm[Hg] | 1.000 | 278,560 |
| 1616989 | Carbon dioxide [Partial pressure] in Central venous blood | LOINC | TRUE | mm[Hg] | 1.000 | 0 |
| 1616654 | Oxygen [Partial pressure] in Central venous blood | LOINC | TRUE | mm[Hg] | 1.000 | 0 |
| 3038071 | Oxygen [Partial pressure] in Mixed venous blood | LOINC | TRUE | mm[Hg] | 1.000 | 416,130 |
| 3024354 | Oxygen [Partial pressure] in Venous blood | LOINC | TRUE | mm[Hg] | 1.000 | 3,880,820 |
| 3027801 | Oxygen [Partial pressure] in Arterial blood | LOINC | TRUE | mm[Hg] | 1.000 | 30,240,600 |
| 3027315 | Oxygen [Partial pressure] in Blood | LOINC | TRUE | mm[Hg] | 1.000 | 2,596,140 |
| 3028626 | Oxygen [Partial pressure] in Capillary blood | LOINC | TRUE | mm[Hg] | 1.000 | 682,270 |
| 3006278 | Deoxyhemoglobin/Hemoglobin.total in Venous blood | LOINC | TRUE | % | 0.932 | 81,480 |
| 3007998 | Deoxyhemoglobin/Hemoglobin.total in Capillary blood | LOINC | TRUE | % | 0.930 | 0 |
| 3004839 | Deoxyhemoglobin/Hemoglobin.total in Arterial blood | LOINC | TRUE | % | 0.928 | 555,650 |
| 3011689 | Deoxyhemoglobin/Hemoglobin.total in Blood | LOINC | TRUE | % | 0.913 | 336,840 |
| 3004097 | Oxygen content in Capillary blood | LOINC | TRUE | mol/L | 0.902 | 29,550 |
| 3027480 | Carbon dioxide [Partial pressure] in Body fluid | LOINC | TRUE | mm[Hg] | 0.895 | 1,440 |
| 3007696 | Carbon dioxide [Partial pressure] in Venous cord blood | LOINC | TRUE | mm[Hg] | 0.893 | 149,390 |
| 3003932 | Carbon dioxide [Partial pressure] in Arterial cord blood | LOINC | TRUE | mm[Hg] | 0.890 | 103,860 |
| 1617445 | Oxygen content in Central venous blood | LOINC | TRUE | mol/L | 0.887 | 0 |
| 42869591 | Oxyhemoglobin/Hemoglobin.total [Pure mass fraction] in Venous blood | LOINC | TRUE |  | 0.882 | 12,030 |
| 42869593 | Oxyhemoglobin/Hemoglobin.total [Pure mass fraction] in Capillary blood | LOINC | TRUE |  | 0.882 | 0 |
| 3016846 | Oxygen content in Mixed venous blood | LOINC | TRUE | mol/L | 0.882 | 55,160 |
| 42869594 | Oxyhemoglobin/Hemoglobin.total [Pure mass fraction] in Arterial blood | LOINC | TRUE |  | 0.880 | 5,200 |
| 3029473 | pH of Arterial blood adjusted to patient's actual temperature | LOINC | TRUE | [pH] | 0.878 | 3,062,840 |
| 3045156 | Carbon dioxide [Partial pressure] adjusted to patient's actual temperature in Arterial blood | LOINC | TRUE | mm[Hg] | 0.877 | 3,062,850 |
| 3026677 | Oxygen [Partial pressure] in Venous cord blood | LOINC | TRUE | mm[Hg] | 0.877 | 117,690 |
| 3021706 | Oxygen [Partial pressure] in Arterial cord blood | LOINC | TRUE | mm[Hg] | 0.876 | 151,370 |
| 3010251 | Oxygen [Partial pressure] in Body fluid | LOINC | TRUE | mm[Hg] | 0.874 | 0 |
| 3029797 | Carbon dioxide [Partial pressure] in Capillary blood by Transcutaneous CO2 monitor | LOINC | TRUE |  | 0.874 | 0 |
| 3002142 | Oxygen [Partial pressure] in Gas | LOINC | TRUE | mm[Hg] | 0.874 | 0 |
| 3001938 | Carbon dioxide [Partial pressure] (8 hour minimum) in Capillary blood | LOINC | TRUE |  | 0.874 | 0 |
| 3024317 | Carboxyhemoglobin/Hemoglobin.total in Capillary blood | LOINC | TRUE | % | 0.872 | 4,530 |
| 1616289 | Carbon dioxide [Partial pressure] adjusted to patient's actual temperature in Central venous blood | LOINC | TRUE | mm[Hg] | 0.872 | 0 |
| 3025516 | Carbon dioxide [Partial pressure] in Capillary blood --pre XXX treatment | LOINC | TRUE |  | 0.871 | 0 |
| 3013932 | Carbon dioxide [Partial pressure] in Blood Postductal | LOINC | TRUE |  | 0.870 | 0 |
| 21490848 | Carbon dioxide [Partial pressure] in Pulmonary artery | LOINC | TRUE |  | 0.869 | 0 |
| 3011972 | Carbon dioxide [Partial pressure] in Cord blood | LOINC | TRUE | mm[Hg] | 0.867 | 86,160 |
| 3036839 | Oxygen [Partial pressure] in Capillary blood --pre treatment | LOINC | TRUE |  | 0.867 | 0 |
| 3011648 | Oxygen content in Venous blood | LOINC | TRUE | mol/L | 0.866 | 1,080,290 |
| 1617410 | Deoxyhemoglobin/Hemoglobin.total in Central venous blood | LOINC | TRUE | % | 0.865 | 0 |
| 42869595 | Oxyhemoglobin/Hemoglobin.total [Pure mass fraction] in Blood | LOINC | TRUE |  | 0.865 | 149,840 |
| 3003892 | Carbon dioxide [Partial pressure] in Capillary blood --pre bronchodilation | LOINC | TRUE |  | 0.865 | 0 |
| 3022023 | Deoxyhemoglobin/Hemoglobin.total in Mixed venous blood | LOINC | TRUE | % | 0.864 | 0 |
| 3028646 | Oxygen [Partial pressure] in Cord blood | LOINC | TRUE | mm[Hg] | 0.859 | 111,720 |
| 3034758 | Carbon dioxide [Partial pressure] in Blood Preductal | LOINC | TRUE |  | 0.859 | 0 |
| 40762366 | Oxygen capacity [Volume Fraction] in Arterial blood | LOINC | TRUE | % | 0.855 | 98,620 |
| 3029306 | Carbon dioxide [Partial pressure] adjusted to patient's actual temperature in Mixed venous blood | LOINC | TRUE | mm[Hg] | 0.854 | 85,140 |
| 42537369 | Partial pressure of carbon dioxide in umbilical cord arterial blood | SNOMED | TRUE |  | 0.851 | 0 |
| 3035968 | Oxygen [Partial pressure] in Capillary blood --post treatment | LOINC | TRUE |  | 0.850 | 0 |
| 3018465 | Oxygen saturation in Mixed venous blood | LOINC | TRUE |  | 0.850 | 2,218,670 |
| 3010517 | Carboxyhemoglobin/Hemoglobin.total in Venous blood | LOINC | TRUE | % | 0.848 | 328,480 |
| 42869606 | Oxygen saturation [Pure mass fraction] in Capillary blood | LOINC | TRUE | % | 0.847 | 1,070 |
| 3013121 | Carbon dioxide [Partial pressure] in Amniotic fluid | LOINC | TRUE | mm[Hg] | 0.847 | 0 |
| 3017333 | Oxygen [Partial pressure] saturation adjusted to 0.5 in Mixed venous blood | LOINC | TRUE | mm[Hg] | 0.846 | 0 |
| 1616373 | Oxygen saturation in Central venous blood | LOINC | TRUE | % | 0.844 | 0 |
| 3017553 | Oxygen [Partial pressure] (8 hour minimum) in Capillary blood | LOINC | TRUE |  | 0.844 | 0 |
| 3000173 | Oxyhemoglobin/Hemoglobin.total (8 hour minimum) in Arterial blood | LOINC | TRUE |  | 0.844 | 0 |
| 3022803 | Oxygen [Partial pressure] adjusted to patient's actual temperature in Arterial blood | LOINC | TRUE | mm[Hg] | 0.843 | 3,062,860 |
| 3028653 | Carboxyhemoglobin/Hemoglobin.total in Arterial blood | LOINC | TRUE | % | 0.842 | 4,826,990 |
| 42869592 | Oxyhemoglobin/Hemoglobin.total [Pure mass fraction] in Mixed venous blood | LOINC | TRUE |  | 0.840 | 0 |
| 3033203 | Carbon dioxide [Partial pressure] adjusted to patient's actual temperature in Blood | LOINC | TRUE | mm[Hg] | 0.840 | 2,067,450 |
| 44806429 | Partial pressure of oxygen in umbilical cord venous blood | SNOMED | TRUE |  | 0.839 | 0 |
| 3041290 | Carbon dioxide [Partial pressure] adjusted to patient's actual temperature in Venous blood | LOINC | TRUE | mm[Hg] | 0.839 | 404,140 |
| 4048220 | Blood oxygen pressure | SNOMED | TRUE |  | 0.837 | 0 |
| 3025543 | Methemoglobin/Hemoglobin.total in Capillary blood | LOINC | TRUE | % | 0.837 | 4,740 |
| 37175121 | PO2 (partial pressure of oxygen) in arterial blood | SNOMED | TRUE |  | 0.835 | 0 |
| 3021002 | Oxygen [Partial pressure] in Inhaled gas | LOINC | TRUE | mm[Hg] | 0.834 | 0 |
| 3017569 | Oxygen content in Arterial blood | LOINC | TRUE | mol/L | 0.833 | 2,069,150 |
| 4020554 | Oxyhemoglobin, total measurement | SNOMED | TRUE |  | 0.833 | 1,080 |
| 3038170 | Oxyhemoglobin/Hemoglobin.total (8 hour maximum) in Arterial blood | LOINC | TRUE |  | 0.832 | 110,050 |
| 3030109 | pH of Arterial cord blood adjusted to patient's actual temperature | LOINC | TRUE | [pH] | 0.832 | 0 |
| 3016798 | Oxygen [Partial pressure] saturation adjusted to 0.5 in Venous blood | LOINC | TRUE | mm[Hg] | 0.829 | 187,720 |
| 42869600 | Oxygen saturation [Pure mass fraction] in Venous blood | LOINC | TRUE | % | 0.829 | 32,190 |
| 3032759 | Carbon dioxide [Partial pressure] adjusted to patient's actual temperature in Arterial cord blood | LOINC | TRUE | mm[Hg] | 0.828 | 19,920 |
| 42869609 | Deoxyhemoglobin/Hemoglobin.total [Pure mass fraction] in Arterial blood | LOINC | TRUE |  | 0.827 | 0 |
| 3006217 | Methemoglobin/Hemoglobin.total in Arterial blood | LOINC | TRUE | % | 0.826 | 4,375,210 |
| 4160052 | Capillary oxygen content | SNOMED | TRUE |  | 0.826 | 0 |
| 3042462 | Carbon dioxide [Partial pressure] adjusted to patient's actual temperature in Capillary blood | LOINC | TRUE | mm[Hg] | 0.823 | 0 |
| 3024889 | Methemoglobin/Hemoglobin.total in Venous blood | LOINC | TRUE | % | 0.821 | 331,590 |
| 1617274 | Carbon dioxide, total [Moles/volume] in Central venous blood | LOINC | TRUE | mmol/L | 0.820 | 0 |
| 40767503 | Oxygen content in Capillary blood by calculation | LOINC | TRUE | % | 0.820 | 0 |
| 42537408 | Partial pressure of carbon dioxide in umbilical cord venous blood | SNOMED | TRUE |  | 0.819 | 0 |
| 3023081 | Carboxyhemoglobin/Hemoglobin.total in Blood | LOINC | TRUE | % | 0.819 | 1,158,940 |
| 3024928 | Oxygen saturation in Venous blood | LOINC | TRUE |  | 0.818 | 3,100,570 |
| 42869601 | Oxygen saturation [Pure mass fraction] in Mixed venous blood | LOINC | TRUE | % | 0.817 | 0 |
| 1617238 | Oxygen [Partial pressure] adjusted to patient's actual temperature in Central venous blood | LOINC | TRUE | mm[Hg] | 0.814 | 0 |
| 3013702 | Oxygen [Partial pressure] adjusted to patient's actual temperature in Blood | LOINC | TRUE | mm[Hg] | 0.812 | 3,226,740 |
| 3021901 | Oxygen saturation in Capillary blood | LOINC | TRUE |  | 0.809 | 682,180 |
| 42869607 | Oxygen saturation [Pure mass fraction] in Arterial blood | LOINC | TRUE | % | 0.804 | 417,580 |
| 3033254 | Oxygen [Partial pressure] adjusted to patient's actual temperature in Arterial cord blood | LOINC | TRUE | mm[Hg] | 0.804 | 13,990 |
| 3019240 | Oxygen [Partial pressure] adjusted to patient's actual temperature in Capillary blood | LOINC | TRUE | mm[Hg] | 0.801 | 63,360 |
| 3019977 | pH of Arterial blood | LOINC | TRUE | [pH] | 0.799 | 28,990,570 |
| 3002173 | Hemoglobin [Mass/volume] in Arterial blood | LOINC | TRUE | g/L | 0.798 | 10,283,980 |
| 3028813 | Hematocrit [Volume Fraction] of Capillary blood by calculation | LOINC | TRUE | % | 0.796 | 544,310 |
| 3004119 | Hemoglobin [Mass/volume] in Venous blood | LOINC | TRUE | g/L | 0.795 | 622,250 |
| 40762495 | Oxygen capacity [Moles/volume] in Arterial blood | LOINC | TRUE | mmol/L | 0.795 | 28,970 |
| 1616317 | Hemoglobin [Mass/volume] in Capillary blood by Oximetry | LOINC | TRUE | g/L | 0.794 | 0 |
| 3019464 | Oxygen [Partial pressure] adjusted to patient's actual temperature in Mixed venous blood | LOINC | TRUE | mm[Hg] | 0.794 | 87,190 |
| 3004529 | Oxygen [Partial pressure] adjusted to patient's actual temperature in Venous blood | LOINC | TRUE | mm[Hg] | 0.792 | 194,680 |
| 3022806 | Fractional oxyhemoglobin in Capillary blood | LOINC | TRUE | % | 0.791 | 50,250 |
| 3024206 | Oxygen [Partial pressure] in Blood Postductal | LOINC | TRUE |  | 0.789 | 0 |
| 3052598 | Oxygen [Partial pressure] adjusted to patient's actual temperature in Cord blood | LOINC | TRUE | mm[Hg] | 0.788 | 0 |
| 3044904 | Oxygen content in Blood | LOINC | TRUE | mol/L | 0.785 | 655,970 |
| 3030238 | pH of Mixed venous blood adjusted to patient's actual temperature | LOINC | TRUE | [pH] | 0.782 | 84,960 |
| 40763791 | Oxygen content in Venous blood by calculation | LOINC | TRUE | % | 0.782 | 7,280 |
| 1469660 | pH of Arterial cord blood by calculation adjusted to eucapnic level | LOINC | TRUE | [pH] | 0.779 | 0 |
| 3016502 | Oxygen saturation in Arterial blood | LOINC | TRUE | % | 0.778 | 52,179,580 |
| 3023230 | Hematocrit [Volume Fraction] of Arterial blood by calculation | LOINC | TRUE | % | 0.775 | 3,170,000 |
| 3006184 | Hemoglobin [Mass/volume] in Capillary blood | LOINC | TRUE | g/L | 0.773 | 545,330 |
| 3030091 | pH of Blood adjusted to patient's actual temperature | LOINC | TRUE | [pH] | 0.772 | 2,047,740 |
| 42869587 | Hematocrit [Pure volume fraction] of Arterial blood by calculation | LOINC | TRUE |  | 0.770 | 0 |
| 3030441 | Oxygen [Partial pressure] adjusted to patient's actual temperature in Venous cord blood | LOINC | TRUE | mm[Hg] | 0.769 | 22,460 |
| 1617447 | pH of Central venous blood adjusted to patient's actual temperature | LOINC | TRUE | [pH] | 0.764 | 0 |
| 3006598 | pH of Arterial cord blood | LOINC | TRUE | [pH] | 0.759 | 1,096,240 |
| 3038999 | pH of Venous blood adjusted to patient's actual temperature | LOINC | TRUE | [pH] | 0.756 | 404,160 |
| 3040135 | pH of Capillary blood adjusted to patient's actual temperature | LOINC | TRUE | [pH] | 0.753 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2259 | ab-hbo2 | % | % | 323634 | 30441 | 100% | name+unit+values | 0 | [90.7, 93, 94, 95, 95.5, 96, 97, 97, 98] | AF[94,98] AM[94,98] MF[94,98] MM[94,98] | N[163379];A[6366];L[78133];H[25017] | aB-Oksihemoglobiini | Arterial blood |  | Oxyhemoglobin/Hemoglobin.total in Arterial blood |
| 2260 | ab-hbo2 |  |  | 331 | 276 | 0% | name | 94.56 |  | AF[94,98] | N[83] | aB-Oksihemoglobiini | Arterial blood |  | Oxyhemoglobin/Hemoglobin.total in Arterial blood |
| 2261 | ab-o2hb | % | % | 1876 | 624 | 96% | name+unit+values | 3.36 | [88.5, 90.9, 92.3, 93.3, 94, 94.7, 95.5, 96.1, 96.8] | AM[95,100] | A[1151] |  | Arterial blood |  | Oxyhemoglobin/Hemoglobin.total in Arterial blood |
| 2262 | ab-o2hb |  |  | 76 | 66 | 4% | name | 100 |  | AM[95,100] |  |  | Arterial blood |  | Oxyhemoglobin/Hemoglobin.total in Arterial blood |
| 2263 | ab-pco2 | kpa | kpa | 429283 | 52761 | 98% | name+unit+values | 0 | [4.1, 4.5, 4.7, 5, 5.2, 5.4, 5.6, 5.9, 6.5] | AF[4.5,6] AM[4.5,6] MF[4.59,6] MM[4.59,6] | N[181931];A[51222];L[57712];LL[190];H[49515];HH[1490] | aB-Hiilidioksidiosapaine | Arterial blood |  | Carbon dioxide [Partial pressure] in Arterial blood |
| 2264 | ab-pco2 |  |  | 10305 | 2806 | 2% | name | 100 |  | AF[4.5,6] AM[4.5,6] MM[4.5,6] | N[50];A[3180] | aB-Hiilidioksidiosapaine | Arterial blood |  | Carbon dioxide [Partial pressure] in Arterial blood |
| 2265 | ab-pco2(t) | kpa | kpa | 5147 | 1547 | 98% | name+unit+values | 0 | [3.8, 4.2, 4.53, 4.8, 5, 5.3, 5.6, 6.1, 7.1] | AF[4.53,6] AM[4.54,6] | A[2480] |  | Arterial blood |  | Carbon dioxide [Partial pressure] in Arterial blood by temperature corrected |
| 2266 | ab-ph(t) |  |  | 5275 | 1584 | 100% | name+values | 1.73 | [7.31, 7.37, 7.4, 7.42, 7.43, 7.45, 7.46, 7.48, 7.5] | AF[7.35,7.45] AM[7.35,7.45] | A[2407] |  | Arterial blood |  | pH of Arterial blood by temperature corrected |
| 2267 | ab-po2 | kpa | kpa | 428650 | 52730 | 98% | name+unit+values | 0 | [8.1, 9.1, 9.9, 10.6, 11.4, 12.5, 13.8, 16.2, 21.6] | AF[9.75,12.8] AM[9.68,12.74] MF[11.95,13.98] MM[11.98,14] | N[105565];A[91960];L[63015];LL[1531];H[121832];HH[387] | aB-Happiosapaine | Arterial blood |  | Oxygen [Partial pressure] in Arterial blood |
| 2268 | ab-po2 |  |  | 10304 | 2816 | 2% | name | 100 |  | AF[10.91,12.98] AM[10.93,12.98] MM[10.98,13] | N[56];A[7019] | aB-Happiosapaine | Arterial blood |  | Oxygen [Partial pressure] in Arterial blood |
| 2269 | ab-po2(t) | kpa | kpa | 5149 | 1547 | 98% | name+unit+values | 0 | [7.6, 8.6, 9.3, 9.9, 10.5, 11.2, 12, 13.1, 15.1] | AF[11.05,14.21] AM[11.06,14.16] | A[3499] |  | Arterial blood |  | Oxygen [Partial pressure] in Arterial blood by temperature corrected |
| 2270 | ab-to2c | ml/dl | ml/dl | 1861 | 616 | 96% | name+unit+values | 3.39 | [11.3, 11.8, 12.3, 12.9, 13.4, 14.1, 14.9, 16, 17.4] | AM[15.8,25] | A[1414] |  | Arterial blood |  | Oxygen [Volume/volume] in Arterial blood |
| 2271 | ab-to2c |  |  | 76 | 66 | 4% | name | 100 |  | AM[15.8,25] |  |  | Arterial blood |  | Oxygen [Volume/volume] in Arterial blood |
| 2272 | b-pco2 | kpa | kpa | 35552 | 9169 | 97% | name+unit+values | 1.79 | [4.2, 4.5, 4.7, 4.9, 5.1, 5.3, 5.6, 5.9, 6.6] | AF[4.5,6] AM[4.5,6] MF[4.5,6] | A[12569] |  | Blood |  | Carbon dioxide [Partial pressure] in Blood |
| 2273 | b-pco2 |  |  | 1250 | 797 | 3% | name+values | 53.44 | [4.2, 4.5, 4.7, 4.9, 5.1, 5.4, 5.7, 6.2, 6.9] | AF[4.5,6] AM[4.5,6] MM[4.5,6] | A[251] |  | Blood |  | Carbon dioxide [Partial pressure] in Blood |
| 2274 | b-po2 | kpa | kpa | 35845 | 9220 | 97% | name+unit+values | 1.78 | [6.2, 7, 7.6, 8, 8.5, 8.9, 9.5, 10.2, 11.3] | AF[10,14.7] AM[10,14.7] MF[10,14.7] MM[10,14.7] | A[27367] |  | Blood |  | Oxygen [Partial pressure] in Blood |
| 2275 | b-po2 |  |  | 1253 | 797 | 3% | name+values | 53.63 | [6.2, 6.8, 7.2, 7.6, 8, 8.4, 8.9, 9.5, 10.3] | AF[10,14.7] AM[10,14.7] MM[10,14.7] | A[526] |  | Blood |  | Oxygen [Partial pressure] in Blood |
| 2276 | cb-o2hb | % | % | 8903 | 4951 | 99% | name+unit+values | 2.22 | [82.6, 86.5, 88.6, 90.1, 91.1, 92.1, 93.1, 94, 95.1] |  |  |  | Capillary blood |  | Oxyhemoglobin/Hemoglobin.total in Capillary blood |
| 2277 | cb-o2hb |  |  | 79 | 72 | 1% | name | 100 |  |  |  |  | Capillary blood |  | Oxyhemoglobin/Hemoglobin.total in Capillary blood |
| 2278 | cb-pco2 | kpa | kpa | 124716 | 31008 | 99% | name+unit+values | 0 | [4.2, 4.5, 4.8, 4.93, 5.1, 5.3, 5.6, 5.9, 6.6] | AF[4.51,6.01] AM[4.51,6] MF[4.59,6] MM[4.59,6.01] | N[16884];A[39372];L[3064];H[2640] | cB-Hiilidioksidiosapaine | Capillary blood |  | Carbon dioxide [Partial pressure] in Capillary blood |
| 2279 | cb-pco2 |  |  | 1672 | 1330 | 1% | name | 100 |  | AF[4.5,6] AM[4.5,6] MF[4.5,6] MM[4.51,6.01] | N[68];A[87] | cB-Hiilidioksidiosapaine | Capillary blood |  | Carbon dioxide [Partial pressure] in Capillary blood |
| 2280 | cb-po2 | kpa | kpa | 51879 | 12604 | 98% | name+unit+values | 0 | [6.3, 7, 7.6, 8.2, 8.7, 9.3, 9.9, 10.7, 11.9] | AF[9.58,13.76] AM[9.7,13.74] MF[11.08,13.37] MM[10.96,13.4] | N[5757];A[5097];L[89];LL[93];H[10] | cB-Happiosapaine | Capillary blood |  | Oxygen [Partial pressure] in Capillary blood |
| 2281 | cb-po2 |  |  | 1063 | 892 | 2% | name | 100 |  | AF[9.12,13.96] AM[9.27,13.92] | N[12];A[57] | cB-Happiosapaine | Capillary blood |  | Oxygen [Partial pressure] in Capillary blood |
| 2282 | cb-to2c | % | % | 7533 | 2851 | 45% | name+unit+values | 0 | [11.8, 13.2, 14.2, 15.1, 15.9, 16.8, 17.7, 18.6, 20] |  |  |  | Capillary blood |  | Oxygen content [Volume Fraction] in Capillary blood |
| 2283 | cb-to2c | ml/dl | ml/dl | 8900 | 4949 | 53% | name+unit+values | 2.22 | [12, 13.5, 14.7, 15.6, 16.5, 17.4, 18.1, 19, 20.2] |  |  |  | Capillary blood |  | Oxygen [Volume/volume] in Capillary blood |
| 2284 | cb-to2c |  |  | 391 | 346 | 2% | name | 100 |  |  |  |  | Capillary blood |  | Oxygen [Volume/volume] in Capillary blood |
| 2285 | mb-pco2 | kpa | kpa | 3447 | 316 | 96% | name+unit+values | 0 | [4.7, 5, 5.2, 5.4, 5.6, 5.88, 6.2, 6.5, 6.74] |  | N[268];A[63];L[12];H[310] |  |  |  | Carbon dioxide [Partial pressure] in Mixed venous blood |
| 2286 | mb-po2 | kpa | kpa | 3444 | 314 | 96% | name+unit+values | 0 | [4.4, 4.8, 5.3, 6, 9.1, 10.5, 11.5, 12.5, 13.8] |  | A[237];L[591] |  |  |  | Oxygen [Partial pressure] in Mixed venous blood |
| 2287 | pb-hbo2 | % | % | 50 | 22 | 100% | name+unit | 0 |  |  |  |  |  |  | Oxyhemoglobin/Hemoglobin.total in Blood |
| 2288 | ua-pco2 | kpa | kpa | 396 | 383 | 87% | name+unit+values | 0.25 | [5, 5.9, 6.4, 6.8, 7.1, 7.6, 8, 8.4, 9.5] |  | N[62] |  | Umbilical artery blood |  | Carbon dioxide [Partial pressure] in Umbilical artery blood |
| 2289 | ua-pco2 |  |  | 57 | 57 | 13% | name | 17.54 |  |  |  |  | Umbilical artery blood |  | Carbon dioxide [Partial pressure] in Umbilical artery blood |
| 2290 | ua-po2 | kpa | kpa | 385 | 372 | 87% | name+unit+values | 0.26 | [1.9, 2.2, 2.5, 2.8, 3.1, 3.4, 3.7, 4.2, 5] |  | N[61] |  | Umbilical artery blood |  | Oxygen [Partial pressure] in Umbilical artery blood |
| 2291 | ua-po2 |  |  | 60 | 60 | 13% | name | 21.67 |  |  |  |  | Umbilical artery blood |  | Oxygen [Partial pressure] in Umbilical artery blood |
| 2292 | vb-hbo2 | % | % | 36606 | 10881 | 100% | name+unit+values | 0 | [41, 54, 61, 66, 70, 74, 79, 86, 94] | AF[64,80] AM[64,80] MF[64,80] MM[64,80] | N[12702];A[429];L[12820];H[9891] | vB-Oksihemoglobiini | Venous blood |  | Oxyhemoglobin/Hemoglobin.total in Venous blood |
| 2293 | vb-hbo2 |  |  | 46 | 46 | 0% | name | 100 |  |  | N[16] | vB-Oksihemoglobiini | Venous blood |  | Oxyhemoglobin/Hemoglobin.total in Venous blood |
| 2294 | vb-o2hb | % | % | 802 | 114 | 97% | name+unit+values | 2.99 | [54.6, 58.8, 61.4, 64.4, 67.3, 69.6, 71.5, 74.9, 79.4] |  | A[395] |  | Venous blood |  | Oxyhemoglobin/Hemoglobin.total in Venous blood |
| 2295 | vb-o2hb |  |  | 26 | 15 | 3% | name | 100 |  |  |  |  | Venous blood |  | Oxyhemoglobin/Hemoglobin.total in Venous blood |
| 2296 | vb-pco2 | kpa | kpa | 208104 | 49733 | 99% | name+unit+values | 0 | [4.7, 5.1, 5.3, 5.6, 5.8, 6, 6.3, 6.6, 7.1] | AF[5.37,7.28] AM[5.36,7.27] MF[5.32,7.29] MM[5.31,7.29] | N[53439];A[45267];L[24878];LL[10];H[6062];HH[312] | vB-Hiilidioksidiosapaine | Venous blood |  | Carbon dioxide [Partial pressure] in Venous blood |
| 2297 | vb-pco2 |  |  | 2660 | 1801 | 1% | name | 100 |  | AF[5.32,7.29] AM[5.31,7.28] MF[5.3,7.3] MM[5.31,7.3] | N[148];A[26] | vB-Hiilidioksidiosapaine | Venous blood |  | Carbon dioxide [Partial pressure] in Venous blood |
| 2298 | vb-po2 | kpa | kpa | 151068 | 41887 | 99% | name+unit+values | 0 | [2.8, 3.4, 3.8, 4.3, 4.7, 5.1, 5.7, 6.5, 8.2] | AF[4,6.64] AM[4,6.64] MF[4,6.69] MM[4,6.69] | N[28928];A[45794];L[17651];LL[376];H[12199];HH[78] | vB-Happiosapaine | Venous blood |  | Oxygen [Partial pressure] in Venous blood |
| 2299 | vb-po2 |  |  | 1543 | 1290 | 1% | name | 100 |  | AF[4,6.68] AM[4,6.68] MF[4,6.7] MM[4,6.69] | N[67];A[41] | vB-Happiosapaine | Venous blood |  | Oxygen [Partial pressure] in Venous blood |
| 2300 | vb-to2c | ml/dl | ml/dl | 801 | 113 | 97% | name+unit+values | 3 | [8.1, 9.4, 10.1, 10.9, 12, 13.1, 14.2, 14.9, 16.4] |  | A[343] |  | Venous blood |  | Oxygen [Volume/volume] in Venous blood |
| 2301 | vb-to2c |  |  | 26 | 15 | 3% | name | 100 |  |  |  |  | Venous blood |  | Oxygen [Volume/volume] in Venous blood |
| 2302 | zb-pco2 | kpa | kpa | 4840 | 734 | 82% | name+unit+values | 0 | [5.1, 5.5, 5.7, 5.9, 6.1, 6.3, 6.5, 6.8, 7.1] | AF[5,6.7] AM[5,6.7] | N[125];A[1152];H[32] | zB-Hiilidioksidiosapaine | Central blood |  | Carbon dioxide [Partial pressure] in Central venous blood |
| 2303 | zb-pco2 |  |  | 1066 | 143 | 18% | name | 100 |  |  |  | zB-Hiilidioksidiosapaine | Central blood |  | Carbon dioxide [Partial pressure] in Central venous blood |
| 2304 | zb-po2 | kpa | kpa | 4857 | 734 | 82% | name+unit+values | 0 | [3.8, 4.2, 4.4, 4.7, 4.9, 5.2, 5.4, 5.8, 6.4] | AF[4,6.1] AM[4,6.1] | N[72];A[1147];H[87] | zB-Happiosapaine | Central blood |  | Oxygen [Partial pressure] in Central venous blood |

