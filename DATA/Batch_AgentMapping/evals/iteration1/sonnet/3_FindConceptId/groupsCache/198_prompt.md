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
Here is group 198.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3035995 | Alkaline phosphatase [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 1.000 | 233,686,740 |
| 3008152 | Bicarbonate [Moles/volume] in Arterial blood | LOINC | TRUE | mmol/L | 1.000 | 24,831,800 |
| 3015235 | Bicarbonate [Moles/volume] in Capillary blood | LOINC | TRUE | mmol/L | 1.000 | 953,280 |
| 3006270 | Folate [Moles/volume] in Blood | LOINC | TRUE | nmol/L | 1.000 | 0 |
| 3019309 | Folate [Moles/volume] in Red Blood Cells | LOINC | TRUE | nmol/L | 1.000 | 5,340 |
| 3047181 | Lactate [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 1.000 | 2,402,890 |
| 3016436 | Lactate dehydrogenase [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE |  | 1.000 | 11,396,950 |
| 3001784 | Prostate Specific Ag Free/Prostate specific Ag.total in Serum or Plasma | LOINC | TRUE | % | 0.970 | 2,174,130 |
| 3005783 | Lactate dehydrogenase 1 [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.964 | 1,060 |
| 46235077 | Alkaline phosphatase [Enzymatic activity/volume] in Serum, Plasma or Blood | LOINC | TRUE | U/L | 0.960 | 64,100 |
| 3017861 | Lactate dehydrogenase 2 [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.959 | 21,760 |
| 3006769 | Lactate dehydrogenase 3 [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.949 | 0 |
| 3025124 | Lactate dehydrogenase 4 [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.945 | 0 |
| 3022250 | Lactate dehydrogenase [Enzymatic activity/volume] in Serum or Plasma by Lactate to pyruvate reaction | LOINC | TRUE | U/L | 0.944 | 16,976,410 |
| 3027010 | Lactate dehydrogenase 5 [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.942 | 0 |
| 3014218 | Bicarbonate [Moles/volume] standard in Arterial blood | LOINC | TRUE | mmol/L | 0.937 | 3,062,860 |
| 3004490 | Bicarbonate [Moles/volume] standard in Capillary blood | LOINC | TRUE | mmol/L | 0.936 | 0 |
| 3035400 | Alkaline phosphatase.liver [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.930 | 16,160 |
| 3005225 | Lactate dehydrogenase [Enzymatic activity/volume] in Serum or Plasma by Pyruvate to lactate reaction | LOINC | TRUE | U/L | 0.929 | 404,010 |
| 3035569 | Folate [Mass/volume] in Red Blood Cells | LOINC | TRUE | ug/L | 0.928 | 903,400 |
| 3002385 | Erythrocyte [DistWidth] in Red Blood Cells | LOINC | TRUE | % | 0.928 | 361,155,380 |
| 3020013 | Alkaline phosphatase.intestinal [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.918 | 11,270 |
| 3001110 | Alkaline phosphatase [Enzymatic activity/volume] in Blood | LOINC | TRUE | U/L | 0.918 | 1,880,530 |
| 3007869 | Lactate dehydrogenase [Enzymatic activity/volume] in Specimen | LOINC | TRUE | U/L | 0.917 | 150,490 |
| 3007970 | Alkaline phosphatase.bile [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.913 | 0 |
| 3020233 | Acid phosphatase [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.913 | 8,620 |
| 3001467 | Alkaline phosphatase.bone [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.911 | 17,390 |
| 3028271 | Lactate [Moles/volume] in Capillary blood | LOINC | TRUE | mmol/L | 0.907 | 102,780 |
| 3002112 | Folate [Mass/volume] in Blood | LOINC | TRUE | ug/L | 0.907 | 9,457,600 |
| 3002214 | Alkaline phosphatase.renal [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.905 | 0 |
| 3006576 | Bicarbonate [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.904 | 9,677,810 |
| 3003860 | Alkaline phosphatase.regan [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U | 0.903 | 0 |
| 3008037 | Lactate [Moles/volume] in Venous blood | LOINC | TRUE | mmol/L | 0.903 | 836,870 |
| 3018405 | Lactate [Moles/volume] in Arterial blood | LOINC | TRUE | mmol/L | 0.902 | 4,651,140 |
| 3016213 | Lactate dehydrogenase 2 [Enzymatic activity/volume] in Serum or Plasma by Electrophoresis | LOINC | TRUE | U/L | 0.902 | 0 |
| 3021960 | Folate [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.898 | 172,080 |
| 43055410 | Prostate Specific Ag Free/Prostate specific Ag.total [Pure mass fraction] in Serum or Plasma | LOINC | TRUE |  | 0.896 | 0 |
| 3004825 | Lactate [Moles/volume] in Body fluid | LOINC | TRUE | mmol/L | 0.894 | 7,220 |
| 40762125 | Lactate [Mass/volume] in Blood | LOINC | TRUE | mg/L | 0.893 | 489,350 |
| 3017809 | Bicarbonate [Moles/volume] in Arterial cord blood | LOINC | TRUE | mmol/L | 0.892 | 584,490 |
| 3014111 | Lactate [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.890 | 28,332,170 |
| 3027273 | Bicarbonate [Moles/volume] in Venous blood | LOINC | TRUE | mmol/L | 0.888 | 1,240,060 |
| 40765008 | Erythrocyte [DistWidth] in Red Blood Cells from Fetus by Automated count | LOINC | TRUE | % | 0.887 | 0 |
| 3007628 | Bicarbonate [Moles/volume] standard in Venous blood | LOINC | TRUE | mmol/L | 0.886 | 1,034,110 |
| 3020410 | Lactate [Moles/volume] in Arterial plasma | LOINC | TRUE | mmol/L | 0.877 | 197,850 |
| 40759053 | Lactate [Moles/volume] in Cord blood | LOINC | TRUE | mmol/L | 0.874 | 0 |
| 3049383 | Erythrocyte [DistWidth] in Red Blood Cells from Cord blood | LOINC | TRUE | % | 0.869 | 1,963,280 |
| 3005491 | Lactate [Moles/volume] in Plasma venous | LOINC | TRUE | mmol/L | 0.868 | 144,830 |
| 3015182 | Erythrocyte distribution width [Entitic volume] by Automated count | LOINC | FALSE |  | 0.864 | 39,847,170 |
| 40762329 | Prostate Specific Ag Free/Prostate specific Ag.total in Body fluid | LOINC | TRUE | % | 0.861 | 3,770 |
| 3005013 | Prostate Specific Ag Free [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.852 | 1,397,470 |
| 649172 | Prostate Specific Ag Free [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.852 | 0 |
| 3041008 | Bicarbonate [Moles/volume] standard in Arterial cord blood | LOINC | TRUE | mmol/L | 0.850 | 0 |
| 3037749 | Bicarbonate [Moles/volume] in Cord blood | LOINC | TRUE | mmol/L | 0.849 | 41,200 |
| 3001138 | Prostate Specific Ag Free [Units/volume] in Serum or Plasma | LOINC | TRUE | [iU]/L | 0.842 | 109,040 |
| 37208755 | Folate mass concentration in red blood cells | SNOMED | TRUE |  | 0.840 | 0 |
| 46235808 | Reticulocyte distribution width [Ratio] in Blood by calculation | LOINC | TRUE | % | 0.839 | 0 |
| 40762328 | Prostate Specific Ag Free/Prostate specific Ag.total in Pleural fluid | LOINC | TRUE | % | 0.834 | 0 |
| 1616794 | Bicarbonate [Moles/volume] in Central venous blood | LOINC | TRUE | mmol/L | 0.833 | 0 |
| 3035173 | Hydrogen ion [Moles/volume] in Arterial blood | LOINC | TRUE | mmol/L | 0.833 | 0 |
| 3016293 | Bicarbonate [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.831 | 32,866,510 |
| 1617100 | Bicarbonate [Moles/volume] standard in Central venous blood | LOINC | TRUE | mmol/L | 0.831 | 0 |
| 3031248 | Chloride [Moles/volume] in Arterial blood | LOINC | TRUE | mmol/L | 0.829 | 534,400 |
| 645985 | Folate [Measurement] in Blood | LOINC | FALSE |  | 0.827 | 0 |
| 646862 | Prostate specific Ag [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.825 | 0 |
| 37172678 | Folate molar concentration in whole blood | SNOMED | TRUE |  | 0.824 | 0 |
| 3036349 | Prostate Specific Ag Free [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.821 | 7,430 |
| 3002131 | Prostate specific Ag [Units/volume] in Serum or Plasma | LOINC | TRUE | [iU]/L | 0.820 | 73,930 |
| 3036987 | Folate [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.819 | 15,426,500 |
| 3006538 | Bicarbonate [Moles/volume] standard in Mixed venous blood | LOINC | TRUE | mmol/L | 0.818 | 0 |
| 3040637 | Bicarbonate [Moles/volume] standard in Venous cord blood | LOINC | TRUE | mmol/L | 0.813 | 0 |
| 3018650 | Bicarbonate [Moles/volume] in Venous cord blood | LOINC | TRUE | mmol/L | 0.813 | 105,290 |
| 3025817 | Bicarbonate [Moles/volume] in Mixed venous blood | LOINC | TRUE | mmol/L | 0.806 | 275,350 |
| 3005794 | Folate [Presence] in Blood | LOINC | TRUE |  | 0.805 | 0 |
| 3039417 | Platelet distribution width [Ratio] in Blood | LOINC | TRUE | % | 0.801 | 18,125,380 |
| 42868453 | Bicarbonate [Moles/volume] standard in Plasma | LOINC | TRUE | mmol/L | 0.794 | 0 |
| 3049133 | Carbon dioxide, total [Moles/volume] in Venous blood by calculation | LOINC | TRUE | mmol/L | 0.790 | 105,020 |
| 3002888 | Erythrocyte distribution width [Entitic volume] | LOINC | FALSE |  | 0.790 | 11,134,140 |
| 3038734 | Carbon dioxide, total [Moles/volume] in Capillary blood by calculation | LOINC | TRUE | mmol/L | 0.788 | 219,590 |
| 37397924 | Red blood cell distribution width | SNOMED | TRUE |  | 0.783 | 5,390,340 |
| 3037663 | Carbon dioxide, total [Moles/volume] in Arterial blood by calculation | LOINC | TRUE | mmol/L | 0.782 | 1,719,230 |
| 3031349 | 5-Methyltetrahydrofolate [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.780 | 0 |
| 37208757 | Folate substance concentration in red blood cells | SNOMED | TRUE |  | 0.778 | 0 |
| 3030296 | Molybdenum [Moles/volume] in Red Blood Cells | LOINC | TRUE | nmol/L | 0.771 | 0 |
| 3002736 | Platelet distribution width [Entitic volume] in Blood by Automated count | LOINC | TRUE | fL | 0.768 | 15,706,740 |
| 3019897 | Erythrocyte [DistWidth] in Red Blood Cells by Automated count | LOINC | TRUE | % | 0.766 | 187,023,820 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5607 | !psavapaanjatotaalinsuhde | % | % | 7 | 7 | 35% | name+unit | 0 |  |  |  |  |  |  | Prostate specific Ag.free/Prostate specific Ag.total in Serum or Plasma |
| 5608 | !psavapaanjatotaalinsuhde |  |  | 13 | 9 | 65% | name | 100 |  |  |  |  |  |  | Prostate specific Ag.free/Prostate specific Ag.total in Serum or Plasma |
| 5609 | ab-aktuaalibikarbonaatti | mmol/l | mmol/l | 18272 | 5665 | 100% | name+unit+values | 0 | [19, 21, 22.7, 24, 24.9, 25.9, 27, 28.2, 31] | AF[21,28] AM[21,28] | N[4488];A[4675];L[808];H[878] |  | Arterial blood |  | Bicarbonate [Moles/volume] in Arterial blood |
| 5610 | ab-bikarbonaatti | mmol/l | mmol/l | 848 | 480 | 99% | name+unit+values | 0 | [18.9, 21, 22, 23.5, 24.3, 25, 27, 28, 31] |  | A[113];L[177];H[236] |  | Arterial blood |  | Bicarbonate [Moles/volume] in Arterial blood |
| 5611 | ab-standardibikarbonaatti | mmol/l | mmol/l | 5929 | 2824 | 99% | name+unit+values | 0 | [19.8, 21.8, 23, 23.8, 24.5, 25.3, 26, 27.1, 28.9] | AF[22,26] AM[22,26] | N[1839];A[2198];L[401];H[452] |  | Arterial blood |  | Bicarbonate [Moles/volume] in Arterial blood by calculation --standard |
| 5612 | alkalinenfosfataasi | u/l | u/l | 7240 | 4832 | 94% | name+unit+values | 0 | [52, 59, 66, 72, 79, 86, 96, 111, 143] | AF[35,105] AM[35,105] | N[5495];A[29];L[62];H[1593] |  |  |  | Alkaline phosphatase [Enzymatic activity/volume] in Serum or Plasma |
| 5613 | alkalinenfosfataasi(afos) | u/l | u/l | 18 | 18 | 75% | name+unit | 0 |  | AF[35,105] AM[35,105] |  |  |  |  | Alkaline phosphatase [Enzymatic activity/volume] in Serum or Plasma |
| 5614 | alkalinenfosfataasi(afos) |  |  | 6 | 6 | 25% | name | 100 |  |  | N[6] |  |  |  | Alkaline phosphatase [Enzymatic activity/volume] in Serum or Plasma |
| 5615 | cb-bikarbonaatti | mmol/l | mmol/l | 754 | 304 | 98% | name+unit+values | 0 | [19, 21, 23, 23.5, 24.3, 25.1, 27, 29, 33] |  | A[196];L[67];H[139] |  | Capillary blood |  | Bicarbonate [Moles/volume] in Capillary blood |
| 5616 | cb-bikarbonaatti |  |  | 16 | 14 | 2% | name | 100 |  |  |  |  | Capillary blood |  | Bicarbonate [Moles/volume] in Capillary blood |
| 5617 | cb-standardibikarbonaatti | mmol/l | mmol/l | 15822 | 6592 | 99% | name+unit+values | 0 | [20, 22.1, 23.3, 24.1, 24.9, 25.6, 26.5, 27.8, 30.1] | AF[22,26] AM[22,26] MF[22,26] | N[7019];A[8208];L[56];H[148] |  | Capillary blood |  | Bicarbonate [Moles/volume] in Capillary blood by calculation --standard |
| 5618 | cb-standardibikarbonaatti |  |  | 142 | 109 | 1% | name | 52.11 |  | AF[22,26] AM[22,26] | N[76] |  | Capillary blood |  | Bicarbonate [Moles/volume] in Capillary blood by calculation --standard |
| 5619 | e-kokojakauma | % | % | 33553 | 8740 | 100% | name+unit+values | 0 | [12.5, 12.9, 13.2, 13.4, 13.7, 14.1, 14.6, 15.4, 16.8] | AF[0,15] AM[0,14.53] MF[0,15] MM[0,14.42] | N[13160];A[6307];H[2662] |  | Erythrocyte |  | Erythrocyte distribution width [Ratio] in Red Blood Cells by Automated count |
| 5620 | e-punasolujenkokojakaum | % | % | 83929 | 47733 | 100% | name+unit+values | 0 | [12.2, 12.6, 12.9, 13.2, 13.6, 14.1, 14.5, 15, 15.7] | AF[,15] AM[,14] | N[6442];H[2848] |  | Erythrocyte |  | Erythrocyte distribution width [Ratio] in Red Blood Cells by Automated count |
| 5621 | e-punasolujenkokojakauma | % | % | 293622 | 63502 | 99% | name+unit+values | 0 | [12, 13, 13, 13, 14, 14, 14, 15, 17] | AF[0,15] AM[0,14] MF[0,15] MM[0,14.66] | N[46898];A[68426];H[4161] |  | Erythrocyte |  | Erythrocyte distribution width [Ratio] in Red Blood Cells by Automated count |
| 5622 | e-punasolujenkokojakauma |  |  | 2195 | 1193 | 1% | name+values | 58.45 | [15, 15, 16, 16, 16, 16, 17, 18, 20] | AF[0,15] AM[0,14] | N[159];A[874] |  | Erythrocyte |  | Erythrocyte distribution width [Ratio] in Red Blood Cells by Automated count |
| 5623 | e-rdw,kokojakauma | % | % | 214 | 121 | 100% | name+unit+values | 0 | [12, 13, 13, 13, 13, 13, 14, 14, 14] |  | N[200];A[14] |  | Erythrocyte |  | Erythrocyte distribution width [Ratio] in Red Blood Cells by Automated count |
| 5624 | fb-folaatti(k-pks:n)(ko) | nmol/l | nmol/l | 9 | 9 | 100% | name+unit | 0 |  |  | N[9] |  | Fasting blood; Foreign body / implant |  | Folate [Moles/volume] in Blood |
| 5625 | folaatti(fe-folaat) | nmol/l | nmol/l | 320 | 288 | 96% | name+unit+values | 0 | [1455, 1637, 1740, 1864, 2017, 2153, 2306, 2524, 2767] | AF[1145.49,2762.11] AM[1155.52,2784.33] | N[292];A[28] |  |  |  | Folate [Moles/volume] in Red Blood Cells |
| 5626 | folaatti(fe-folaat) |  |  | 12 | 11 | 4% | name | 100 |  |  |  |  |  |  | Folate [Moles/volume] in Red Blood Cells |
| 5627 | fs-alkalinenfosfataasi | u/l | u/l | 114 | 59 | 100% | name+unit | 0 |  |  | N[84] |  | Fasting serum |  | Alkaline phosphatase [Enzymatic activity/volume] in Serum or Plasma |
| 5628 | laktaatti,verestä,pikatesti | mmol/l | mmol/l | 975 | 665 | 99% | name+unit+values | 0 | [0.7, 0.9, 1, 1.2, 1.4, 1.6, 1.8, 2.2, 3] |  | A[202] |  |  |  | Lactate [Moles/volume] in Blood |
| 5629 | laktaatti,verestä,pikatesti |  |  | 14 | 13 | 1% | name | 100 |  |  | A[6] |  |  |  | Lactate [Moles/volume] in Blood |
| 5630 | laktaattidehydrogenaasi | u/l | u/l | 176 | 157 | 95% | name+unit+values | 0 | [167, 179, 193, 203, 217, 230, 246, 270, 327] | AF[108.76,236.05] | N[117];H[48] |  |  |  | Lactate dehydrogenase [Enzymatic activity/volume] in Serum or Plasma |
| 5631 | laktaattidehydrogenaasi |  |  | 9 | 8 | 5% | name | 100 |  |  |  |  |  |  | Lactate dehydrogenase [Enzymatic activity/volume] in Serum or Plasma |
| 5632 | p-alkalinenfosfataasi | u/l | u/l | 44236 | 12931 | 99% | name+unit+values | 0 | [52, 61, 67, 74, 81, 89, 99, 114, 154] | AF[35,105] AM[35,105] | N[1111];A[11557] |  | Plasma |  | Alkaline phosphatase [Enzymatic activity/volume] in Serum or Plasma |
| 5633 | p-laktaattidehydrogenaasi | u/l | u/l | 5474 | 1534 | 96% | name+unit+values | 0 | [164, 179, 191, 204, 218, 233, 255, 287, 373] | AF[114.99,248.36] AM[114.99,248.57] | N[16];A[1905] |  | Plasma |  | Lactate dehydrogenase [Enzymatic activity/volume] in Serum or Plasma |
| 5634 | p-laktaattidehydrogenaasi |  |  | 212 | 169 | 4% | name+values | 58.96 | [165, 177, 188, 193, 200, 220, 244, 268, 289] | AF[113.24,246.22] AM[113.95,249.74] | N[64];A[25] |  | Plasma |  | Lactate dehydrogenase [Enzymatic activity/volume] in Serum or Plasma |
| 5635 | psa-vapaa/totaali-suhde,plasmasta | % | % | 1486 | 617 | 23% | name+unit+values | 0 | [8, 11, 14, 16, 18, 21, 25, 30, 40] | AM[15,] | A[512] |  |  |  | Prostate specific Ag.free/Prostate specific Ag.total in Serum or Plasma |
| 5636 | psa-vapaa/totaali-suhde,plasmasta |  |  | 5117 | 1717 | 77% | name | 100 |  |  |  |  |  |  | Prostate specific Ag.free/Prostate specific Ag.total in Serum or Plasma |
| 5637 | psavapaanjatotaalinsuhde | % | % | 75 | 49 | 28% | name+unit | 0 |  |  | N[45] |  |  |  | Prostate specific Ag.free/Prostate specific Ag.total in Serum or Plasma |
| 5638 | psavapaanjatotaalinsuhde |  |  | 194 | 136 | 72% | name | 100 |  |  | N[94] |  |  |  | Prostate specific Ag.free/Prostate specific Ag.total in Serum or Plasma |
| 5639 | punasolujenkokojakauma | % | % | 302256 | 79052 | 99% | name+unit+values | 0 | [12, 13, 13, 13, 14, 14, 15, 15, 17] | AF[0,15] AM[0,14] MF[0,15] MM[0,14.88] | N[153988];A[37432];H[45114] |  |  |  | Erythrocyte distribution width [Ratio] in Red Blood Cells by Automated count |
| 5640 | punasolujenkokojakauma |  |  | 4224 | 2849 | 1% | name | 99.55 |  | AF[0,15] AM[0,14] | N[119] |  |  |  | Erythrocyte distribution width [Ratio] in Red Blood Cells by Automated count |
| 5641 | punasolujenkokojakautuma | % | % | 683 | 372 | 100% | name+unit+values | 0 | [13, 13, 13, 13, 13, 14, 14, 14, 15] |  | N[622];A[61] |  |  |  | Erythrocyte distribution width [Ratio] in Red Blood Cells by Automated count |
| 5642 | s-alkalinenfosfataasi | u/l | u/l | 432 | 369 | 100% | name+unit+values | 0 | [55, 67, 79, 94, 113, 123, 137, 156, 216] | AF[35,105] AM[35,105] | N[216];A[143] |  | Serum |  | Alkaline phosphatase [Enzymatic activity/volume] in Serum or Plasma |
| 5643 | s-psa,vapaanjatotaalinsuhde | % | % | 14 | 11 | 32% | name+unit | 0 |  |  |  |  | Serum |  | Prostate specific Ag.free/Prostate specific Ag.total in Serum or Plasma |
| 5644 | s-psa,vapaanjatotaalinsuhde |  |  | 30 | 26 | 68% | name | 100 |  |  |  |  | Serum |  | Prostate specific Ag.free/Prostate specific Ag.total in Serum or Plasma |
| 5645 | s-psavapaanjatotaalinsuhde | % | % | 125 | 87 | 27% | name+unit+values | 0 | [11, 13, 15, 17, 19, 21, 24, 27, 32] | AM[15,] | N[87];A[24] |  | Serum |  | Prostate specific Ag.free/Prostate specific Ag.total in Serum or Plasma |
| 5646 | s-psavapaanjatotaalinsuhde |  |  | 345 | 272 | 73% | name | 100 |  |  | N[158] |  | Serum |  | Prostate specific Ag.free/Prostate specific Ag.total in Serum or Plasma |
| 5647 | vb-standardibikarbonaatti | mmol/l | mmol/l | 21042 | 7694 | 100% | name+unit+values | 0 | [20.1, 22, 23.1, 24, 24.8, 25.4, 26.1, 27.1, 28.9] | AF[24,28] AM[24,28] MF[24,28] MM[24,28] | N[5516];A[7630];L[2045];H[916];HH[10] |  | Venous blood |  | Bicarbonate [Moles/volume] in Venous blood by calculation --standard |

