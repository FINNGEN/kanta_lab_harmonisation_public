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
Here is group 39.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3018171 | Choriogonadotropin [Units/volume] in Serum or Plasma | LOINC | TRUE | [iU]/L | 1.000 | 8,059,370 |
| 3002173 | Hemoglobin [Mass/volume] in Arterial blood | LOINC | TRUE | g/L | 1.000 | 10,283,980 |
| 3000963 | Hemoglobin [Mass/volume] in Blood | LOINC | TRUE | g/L | 1.000 | 404,041,080 |
| 3006184 | Hemoglobin [Mass/volume] in Capillary blood | LOINC | TRUE | g/L | 1.000 | 545,330 |
| 3004119 | Hemoglobin [Mass/volume] in Venous blood | LOINC | TRUE | g/L | 1.000 | 622,250 |
| 3052625 | Hemoglobin [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 1.000 | 0 |
| 3003344 | Hemoglobin [Presence] in Urine | LOINC | TRUE |  | 1.000 | 11,072,790 |
| 3035060 | Mercury [Moles/volume] in Blood | LOINC | TRUE | nmol/L | 1.000 | 1,500 |
| 3044316 | Mercury [Moles/volume] in Urine | LOINC | TRUE | nmol/L | 1.000 | 0 |
| 3004248 | Sex hormone binding globulin [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 1.000 | 843,460 |
| 3007628 | Bicarbonate [Moles/volume] standard in Venous blood | LOINC | TRUE | mmol/L | 0.978 | 1,034,110 |
| 3049243 | Free Hemoglobin [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 0.951 | 0 |
| 42529203 | Choriogonadotropin [Units/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | [iU]/L | 0.949 | 2,180 |
| 3029490 | Free Hemoglobin [Presence] in Urine | LOINC | TRUE |  | 0.939 | 45,060 |
| 3044311 | Mercury [Moles/volume] in 24 hour Urine | LOINC | TRUE | nmol/L | 0.937 | 0 |
| 3031166 | Choriogonadotropin [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.937 | 12,330 |
| 3036988 | Choriogonadotropin.intact [Units/volume] in Serum or Plasma | LOINC | TRUE | [iU]/L | 0.936 | 12,210 |
| 3027273 | Bicarbonate [Moles/volume] in Venous blood | LOINC | TRUE | mmol/L | 0.934 | 1,240,060 |
| 3002091 | Choriogonadotropin [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.921 | 46,860 |
| 3022493 | Free Hemoglobin [Mass/volume] in Plasma | LOINC | TRUE | mg/L | 0.920 | 126,150 |
| 3011099 | Sex hormone binding globulin [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.918 | 151,630 |
| 1617100 | Bicarbonate [Moles/volume] standard in Central venous blood | LOINC | TRUE | mmol/L | 0.911 | 0 |
| 1616317 | Hemoglobin [Mass/volume] in Capillary blood by Oximetry | LOINC | TRUE | g/L | 0.903 | 0 |
| 1091321 | Hemoglobin [Mass/volume] in Venous blood by calculation | LOINC | TRUE | g/L | 0.903 | 0 |
| 3006843 | Mercury [Mass/volume] in Urine | LOINC | TRUE | ug/L | 0.902 | 11,900 |
| 3006538 | Bicarbonate [Moles/volume] standard in Mixed venous blood | LOINC | TRUE | mmol/L | 0.901 | 0 |
| 648716 | Choriogonadotropin [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.900 | 0 |
| 1002216 | Hemoglobin [Moles/volume] in Venous blood | LOINC | TRUE | mmol/L | 0.899 | 0 |
| 3011397 | Hemoglobin [Presence] in Urine by Test strip | LOINC | TRUE |  | 0.899 | 39,235,080 |
| 37208988 | Haemoglobin presence in urine | SNOMED | TRUE |  | 0.898 | 0 |
| 3038136 | Choriogonadotropin.beta subunit [Units/volume] in Serum or Plasma | LOINC | TRUE | [iU]/L | 0.897 | 602,210 |
| 21490721 | Hemoglobin [Moles/volume] in Arterial blood | LOINC | TRUE | mmol/L | 0.896 | 0 |
| 3016450 | Mercury [Mass/volume] in Blood | LOINC | TRUE | ug/L | 0.892 | 93,450 |
| 3006239 | Hemoglobin [Mass/volume] in Arterial blood by Oximetry | LOINC | TRUE | g/L | 0.890 | 934,310 |
| 3038624 | Choriogonadotropin.tumor marker [Units/volume] in Serum or Plasma | LOINC | TRUE | [iU]/L | 0.889 | 33,120 |
| 46235392 | Hemoglobin [Mass/volume] in Venous blood by Oximetry | LOINC | TRUE | g/L | 0.889 | 97,550 |
| 3043688 | Hemoglobin [Mass/volume] in Body fluid | LOINC | TRUE | g/L | 0.888 | 10,571,510 |
| 3035067 | Mercury [Moles/time] in 24 hour Urine | LOINC | TRUE | nmol/(24.h) | 0.888 | 0 |
| 3046071 | Choriogonadotropin.intact+Beta subunit [Units/volume] in Serum or Plasma | LOINC | TRUE | [iU]/L | 0.887 | 977,420 |
| 3027484 | Hemoglobin [Mass/volume] in Blood by calculation | LOINC | TRUE | g/L | 0.887 | 8,657,930 |
| 40758310 | Human epididymis protein 4 [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 0.887 | 52,560 |
| 3037641 | Choriogonadotropin [Units/volume] in Body fluid | LOINC | TRUE | [iU]/L | 0.885 | 134,890 |
| 3026820 | Hemoglobin [Mass/volume] in Venous cord blood | LOINC | TRUE | g/L | 0.883 | 0 |
| 3027901 | Hemoglobin [Mass/volume] in Arterial cord blood | LOINC | TRUE | g/L | 0.882 | 0 |
| 3007302 | Hemoglobin [Mass/volume] in Mixed venous blood | LOINC | TRUE | g/L | 0.881 | 156,950 |
| 3040637 | Bicarbonate [Moles/volume] standard in Venous cord blood | LOINC | TRUE | mmol/L | 0.881 | 0 |
| 40760861 | Hemoglobin [Presence] in Urine by Automated test strip | LOINC | TRUE |  | 0.879 | 754,820 |
| 3014218 | Bicarbonate [Moles/volume] standard in Arterial blood | LOINC | TRUE | mmol/L | 0.875 | 3,062,860 |
| 645703 | Hemoglobin [Measurement] in Arterial blood | LOINC | FALSE |  | 0.871 | 0 |
| 3007953 | Mercury [Mass/volume] in 24 hour Urine | LOINC | TRUE | ug/L | 0.869 | 21,740 |
| 649284 | Hemoglobin [Measurement] in Venous blood | LOINC | FALSE |  | 0.868 | 0 |
| 3023511 | Choriogonadotropin [Units/volume] in Urine | LOINC | TRUE | [iU]/L | 0.868 | 54,630 |
| 3007437 | Mercury [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.868 | 0 |
| 3005872 | Hemoglobin [Presence] in Blood | LOINC | TRUE |  | 0.867 | 143,870 |
| 3004490 | Bicarbonate [Moles/volume] standard in Capillary blood | LOINC | TRUE | mmol/L | 0.866 | 0 |
| 3003675 | Hemoglobin [Mass/volume] in Cerebral spinal fluid | LOINC | TRUE | g/L | 0.866 | 0 |
| 3041041 | Hemoglobin [Mass/volume] in Cord blood | LOINC | TRUE | g/L | 0.865 | 2,080 |
| 3033173 | Hemoglobin [Presence] in Specimen | LOINC | TRUE |  | 0.862 | 153,620 |
| 40758903 | Hemoglobin [Mass/volume] in Blood by Oximetry | LOINC | TRUE | g/L | 0.861 | 18,540 |
| 3038248 | Deoxyhemoglobin [Mass/volume] in Blood | LOINC | TRUE | g/L | 0.858 | 100,680 |
| 3030803 | Mercury [Moles/volume] in Red Blood Cells | LOINC | TRUE | nmol/L | 0.857 | 0 |
| 40768055 | Sex hormone binding globulin [Moles/volume] in Serum or Plasma --pre or post XXX challenge | LOINC | TRUE | nmol/L | 0.857 | 0 |
| 1616794 | Bicarbonate [Moles/volume] in Central venous blood | LOINC | TRUE | mmol/L | 0.853 | 0 |
| 3028874 | Hemoglobin [Presence] in Body fluid | LOINC | TRUE |  | 0.852 | 0 |
| 42868453 | Bicarbonate [Moles/volume] standard in Plasma | LOINC | TRUE | mmol/L | 0.850 | 0 |
| 647156 | Mercury [Measurement] in Urine | LOINC | FALSE |  | 0.850 | 0 |
| 3002719 | Hemoglobin [Mass/volume] in Urine | LOINC | TRUE | mg/L | 0.849 | 2,338,500 |
| 3018650 | Bicarbonate [Moles/volume] in Venous cord blood | LOINC | TRUE | mmol/L | 0.848 | 105,290 |
| 40762351 | Hemoglobin [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.846 | 4,612,970 |
| 37161369 | Mercury molar concentration in urine | SNOMED | TRUE |  | 0.845 | 0 |
| 36305091 | Oxyhemoglobin [Mass/volume] in Plasma | LOINC | TRUE | mg/L | 0.844 | 0 |
| 3001257 | Free Hemoglobin [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.836 | 1,036,190 |
| 3034536 | Mercury [Moles/volume] in Saliva (oral fluid) | LOINC | TRUE | nmol/L | 0.835 | 0 |
| 1988692 | Mercury [Moles/volume] in Cerebral spinal fluid | LOINC | TRUE | nmol/L | 0.835 | 0 |
| 40763941 | Hemoglobin [Mass/volume] in Blood from Fetus | LOINC | TRUE | g/L | 0.833 | 16,760 |
| 36303940 | Free Hemoglobin [Mass/volume] in Body fluid | LOINC | TRUE | mg/L | 0.832 | 0 |
| 37151762 | Mercury molar concentration in 24 hr urine | SNOMED | TRUE |  | 0.831 | 0 |
| 1988603 | Mercury [Moles/volume] in Milk | LOINC | TRUE | nmol/L | 0.830 | 0 |
| 36031680 | Human epididymis protein 4 [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.829 | 0 |
| 3029461 | Hemoglobin [Mass/volume] in Arterial cord blood by calculation | LOINC | TRUE | g/L | 0.829 | 5,240 |
| 3036566 | Thyroxine binding globulin [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.828 | 0 |
| 3029469 | Hemoglobin [Mass/volume] in Venous cord blood by calculation | LOINC | TRUE | g/L | 0.826 | 13,790 |
| 3020057 | Protein [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 0.810 | 1,940 |
| 37160909 | Mercury molar concentration in whole blood | SNOMED | TRUE |  | 0.809 | 0 |
| 3024340 | Free Hemoglobin [Moles/volume] in Plasma | LOINC | TRUE | umol/L | 0.808 | 0 |
| 647934 | Free Hemoglobin [Measurement] in Plasma | LOINC | FALSE |  | 0.808 | 0 |
| 3011470 | Myoglobin [Presence] in Urine | LOINC | TRUE |  | 0.806 | 6,480 |
| 1259766 | Hemoglobin [Moles/volume] in Venous cord blood | LOINC | TRUE |  | 0.801 | 0 |
| 3043217 | Albumin [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 0.798 | 0 |
| 3017446 | Testosterone [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.797 | 67,010 |
| 3018975 | Free Hemoglobin [Presence] in Plasma | LOINC | TRUE |  | 0.787 | 0 |
| 37175322 | SHBG (sex hormone binding globulin) molar concentration in plasma | SNOMED | TRUE |  | 0.785 | 0 |
| 42868681 | Estrogen [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.784 | 0 |
| 3025283 | Somatotropin binding protein [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 0.778 | 0 |
| 37169086 | SHBG (sex hormone binding globulin) molar concentration in serum | SNOMED | TRUE |  | 0.772 | 0 |
| 3020924 | Thyroxine binding globulin [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.771 | 29,680 |
| 3038934 | Bilirubin.total [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 0.769 | 0 |
| 43533395 | Sample hemolyzed [Presence] of Cerebral spinal fluid Qualitative | LOINC | TRUE |  | 0.762 | 0 |
| 43055228 | Oxyhemoglobin [Moles/volume] in Cerebral spinal fluid | LOINC | TRUE | mmol/L | 0.750 | 0 |
| 3037249 | Prostate specific Ag [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.728 | 0 |
| 46234781 | Complement C4 [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.714 | 0 |
| 3026725 | Estradiol (E2) [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 0.711 | 50,210 |
| 3014339 | Estrone (E1) [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 0.708 | 0 |
| 21494640 | Etiocholanolone [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.705 | 0 |
| 3036349 | Prostate Specific Ag Free [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.702 | 7,430 |
| 3012631 | Estriol (E3) [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.700 | 0 |
| 3020379 | Vasopressin [Moles/volume] in Plasma | LOINC | TRUE | pmol/L | 0.690 | 0 |
| 3024228 | EPINEPHrine [Moles/volume] in Plasma | LOINC | TRUE | nmol/L | 0.682 | 0 |
| 40769508 | Myeloperoxidase [Moles/volume] in Plasma | LOINC | TRUE | pmol/L | 0.671 | 35,480 |
| 3035963 | Corticotropin [Moles/volume] in Plasma | LOINC | TRUE | pmol/L | 0.668 | 5,670 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 973 | ab-chb | g/l | g/l | 1200 | 536 | 98% | name+unit+values | 0 | [109, 118, 121, 127, 130, 136, 140, 146, 152] |  |  |  | Arterial blood |  | Hemoglobin [Mass/volume] in Arterial blood |
| 974 | ab-chb |  |  | 28 | 25 | 2% | name | 100 |  |  |  |  | Arterial blood |  | Hemoglobin [Mass/volume] in Arterial blood |
| 975 | ab-hb | g/l | g/l | 329964 | 31049 | 97% | name+unit+values | 0 | [87, 94, 99, 104, 109, 116, 122, 130, 140] | AF[117,155] AM[134,167] MF[116.29,154.29] MM[118.69,155.94] | N[64637];A[6488];L[200019];H[1805] |  | Arterial blood |  | Hemoglobin [Mass/volume] in Arterial blood |
| 976 | ab-hb |  |  | 9323 | 2128 | 3% | name | 99.84 |  | AF[117,155] AM[134,167] | N[75] |  | Arterial blood |  | Hemoglobin [Mass/volume] in Arterial blood |
| 977 | ab-thb | g/l | g/l | 48639 | 10234 | 100% | name+unit+values | 0 | [87, 95, 101, 108, 114, 121, 127, 136, 147] | AF[117,155] AM[134,167] MF[117,155] MM[134,167] | A[25922];L[6534];H[343] |  | Arterial blood |  | Hemoglobin [Mass/volume] in Arterial blood |
| 978 | b-hb | g/l | g/l | 11790216 | 477115 | 99% | name+unit+values | 0.02 | [99, 111, 119, 125, 131, 135, 140, 145, 152] | AF[117,155] AM[133.99,167] MF[115.97,151.48] MM[119.78,155.18] | N[2081934];A[2983161];AA[181];L[1425414];LL[25924];H[107624] | B -Hemoglobiini | Blood |  | Hemoglobin [Mass/volume] in Blood |
| 979 | b-hb |  |  | 95871 | 43925 | 1% | name | 100 |  | AF[117.19,155.12] AM[133.77,166.82] MF[117.41,155.48] MM[126.74,161.88] | N[2584];A[24002];AA[16];L[302];H[20] | B -Hemoglobiini | Blood |  | Hemoglobin [Mass/volume] in Blood |
| 980 | b-hb: | g/l | g/l | 625 | 280 | 100% | name+unit+values | 0 | [92, 100, 109, 115, 120, 125, 132, 139, 148] |  | A[385] |  | Blood |  | Hemoglobin [Mass/volume] in Blood |
| 981 | b-hbp | g/l | g/l | 6698 | 4247 | 100% | name+unit+values | 0 | [122, 129, 133, 136, 140, 143, 147, 151, 158] | AF[117,155] AM[134,167] MF[117,155] | N[928];L[703];H[277] |  | Blood |  | Hemoglobin [Mass/volume] in Blood |
| 982 | b-hbp |  |  | 11 | 10 | 0% | name | 100 |  |  |  |  | Blood |  | Hemoglobin [Mass/volume] in Blood |
| 983 | b-hg | nmol/l | nmol/l | 73 | 48 | 57% | name+unit | 4.11 |  |  | N[17];A[12];H[13] | B -Elohopea | Blood |  | Mercury [Moles/volume] in Blood |
| 984 | b-hg |  |  | 56 | 30 | 43% | name | 100 |  |  |  | B -Elohopea | Blood |  | Mercury [Moles/volume] in Blood |
| 985 | b-thb | g/l | g/l | 11963 | 5390 | 98% | name+unit+values | 2.4 | [93, 104, 112, 120, 127, 133, 140, 146, 156] | AF[117,155] AM[134,167] | A[5797] |  | Blood |  | Hemoglobin [Mass/volume] in Blood |
| 986 | b-thb |  |  | 192 | 157 | 2% | name | 93.23 |  | AM[134,167] | A[9] |  | Blood |  | Hemoglobin [Mass/volume] in Blood |
| 987 | cb-chb | g/l | g/l | 262 | 108 | 94% | name+unit+values | 0 | [109, 115, 124, 127, 133, 140, 143, 152, 161] |  |  |  | Capillary blood |  | Hemoglobin [Mass/volume] in Capillary blood |
| 988 | cb-chb |  |  | 16 | 8 | 6% | name | 100 |  |  |  |  | Capillary blood |  | Hemoglobin [Mass/volume] in Capillary blood |
| 989 | cb-hb | g/l | g/l | 16463 | 6313 | 87% | name+unit+values | 0 | [97, 107, 115, 121, 128, 134, 140, 147, 157] | AF[125,160] MF[115.61,147.21] | N[128];A[141];L[16] |  | Capillary blood |  | Hemoglobin [Mass/volume] in Capillary blood |
| 990 | cb-hb |  |  | 2547 | 2040 | 13% | name | 100 |  |  | N[18] |  | Capillary blood |  | Hemoglobin [Mass/volume] in Capillary blood |
| 991 | cb-thb | g/l | g/l | 22 | 19 | 100% | name+unit | 0 |  |  |  |  | Capillary blood |  | Hemoglobin [Mass/volume] in Capillary blood |
| 992 | li-hb |  |  | 52 | 49 | 100% | name | 100 |  |  | N[10] | Li-Hemoglobiini | Cerebrospinal fluid |  | Hemoglobin [Presence] in Cerebral spinal fluid |
| 993 | mb-hb | g/l | g/l | 3102 | 268 | 97% | name+unit+values | 0 | [90, 95, 100, 104, 107, 110, 114, 119, 127] |  | N[82];L[510] |  |  |  | Hemoglobin [Mass/volume] in Blood |
| 994 | mi-2b |  |  | 1433 | 1286 | 100% | name | 100 |  |  | N[26] |  |  |  |  |
| 995 | p-hb | g/l | g/l | 37 | 25 | 0% | name+unit | 0 |  |  |  | P -Hemoglobiini | Plasma |  | Hemoglobin [Mass/volume] in Plasma |
| 996 | p-hb | mg/l | mg/l | 8610 | 1572 | 91% | name+unit+values | 0.12 | [31, 39, 46, 53, 60, 69, 80, 96, 133] | AF[6.09,49.96] AM[8.8,50] MF[,50] MM[0,50] | N[867];A[3808];H[1657] | P -Hemoglobiini | Plasma |  | Hemoglobin.free [Mass/volume] in Plasma |
| 997 | p-hb |  |  | 857 | 678 | 9% | name+values | 53.91 | [58, 89, 111, 124, 133, 140, 148, 153, 159] | AF[10,48.22] AM[10,47.71] | N[82];A[63];H[16];HH[10] | P -Hemoglobiini | Plasma |  | Hemoglobin.free [Mass/volume] in Plasma |
| 998 | p-hcg | iu/l | iu/l | 932 | 406 | 3% | name+unit+values | 0 | [3.6, 10.3, 26.6, 65.5, 184.8, 467.6, 1384, 5083, 14820] | AF[0,4.98] | N[21];A[652] | P -Koriongonadotropiini | Plasma |  | Choriogonadotropin [Units/volume] in Plasma |
| 999 | p-hcg | u/l | u/l | 13836 | 6252 | 44% | name+unit+values | 11.13 | [0, 1.8, 5.4, 25, 103, 348, 1115, 3737, 18600] | AF[0,3.06] AM[0,4.87] MF[0,2.89] | N[374];A[3640];H[2020] | P -Koriongonadotropiini | Plasma |  | Choriogonadotropin [Units/volume] in Plasma |
| 1000 | p-hcg |  |  | 16479 | 8931 | 53% | name+values | 94.95 | [2, 12, 34, 96, 269, 806, 2791, 7190, 31360] | AF[0,3.58] AM[0,4.7] MF[0,4.8] | N[2063];A[96];H[264] | P -Koriongonadotropiini | Plasma |  | Choriogonadotropin [Units/volume] in Plasma |
| 1001 | p-he4 | pmol/l | pmol/l | 2658 | 1988 | 100% | name+unit+values | 0.11 | [39, 43, 47, 51, 56, 63, 73, 93, 146] | AF[0,83.17] | N[184];A[201];H[94] | P -Epididymaalinen antigeeni 4 (HE4) | Plasma |  | Epididymal secretory protein E4 [Moles/volume] in Plasma |
| 1002 | p-he4 |  |  | 7 | 7 | 0% | name | 100 |  |  |  | P -Epididymaalinen antigeeni 4 (HE4) | Plasma |  | Epididymal secretory protein E4 [Moles/volume] in Plasma |
| 1003 | p-shbg | nmol/l | nmol/l | 791 | 465 | 51% | name+unit+values | 0 | [18, 23, 27, 30, 34, 38, 43, 51, 64] | AM[18.34,63.11] | N[17];A[160] |  | Plasma |  | Sex hormone binding globulin [Moles/volume] in Plasma |
| 1004 | p-shbg |  |  | 771 | 423 | 49% | name+values | 4.15 | [17, 22, 26, 31, 35, 41, 47, 56, 71] | AF[31.27,127.18] AM[19.31,66.78] | A[245] |  | Plasma |  | Sex hormone binding globulin [Moles/volume] in Plasma |
| 1005 | s-hcg | iu/l | iu/l | 2282 | 1179 | 9% | name+unit+values | 0 | [2, 4, 11.1, 40.8, 137, 385, 942, 3009, 13610] | AF[0,4.39] AM[0,1.03] | N[168];A[733];H[485] | S -Koriongonadotropiini | Serum |  | Choriogonadotropin [Units/volume] in Serum or Plasma |
| 1006 | s-hcg | u/l | u/l | 6048 | 2835 | 24% | name+unit+values | 0.08 | [6, 20.6, 67, 173, 360, 659, 1450, 4172, 16210] | AF[0,4.97] | N[72];A[305];H[967] | S -Koriongonadotropiini | Serum |  | Choriogonadotropin [Units/volume] in Serum or Plasma |
| 1007 | s-hcg |  |  | 17084 | 9468 | 67% | name+values | 96.34 | [8.2, 18.4, 41, 113, 308.3, 899, 3196, 10000, 38880] | AF[0,4.65] AM[0,1.04] MF[0,4.68] MM[0,1] | N[2809];A[204];H[11] | S -Koriongonadotropiini | Serum |  | Choriogonadotropin [Units/volume] in Serum or Plasma |
| 1008 | s-he4 | pmol/l | pmol/l | 11330 | 8065 | 96% | name+unit+values | 0 | [32, 37, 42, 47, 53, 61, 73, 98, 180] | AF[0,85.63] | N[1349];A[1193];H[586] | S -Epididymaalinen antigeeni 4 (HE4) | Serum |  | Epididymal secretory protein E4 [Moles/volume] in Serum or Plasma |
| 1009 | s-he4 |  |  | 430 | 387 | 4% | name+values | 44.42 | [29, 32, 35, 40, 43, 46, 51, 61, 81] | AF[0,77.78] | N[6];A[21] | S -Epididymaalinen antigeeni 4 (HE4) | Serum |  | Epididymal secretory protein E4 [Moles/volume] in Serum or Plasma |
| 1010 | s-shbg | nmol/l | nmol/l | 33706 | 18032 | 98% | name+unit+values | 0 | [17, 21, 25, 29, 33, 38, 44, 52, 65] | AF[24.72,139.5] AM[16.95,70.81] | N[10671];A[2163];L[1893];LL[16];H[1414] | S -Sukupuolihormoneja sitova globuliini | Serum |  | Sex hormone binding globulin [Moles/volume] in Serum or Plasma |
| 1011 | shbg | nmol/l | nmol/l | 26 | 18 | 100% | name+unit | 0 |  |  |  |  |  |  | Sex hormone binding globulin [Moles/volume] in Serum or Plasma |
| 1012 | u-hb |  |  | 104 | 89 | 100% | name | 92.31 |  |  | N[14] | U -Hemoglobiini | Urine |  | Hemoglobin [Presence] in Urine |
| 1013 | u-hg | nmol/l | nmol/l | 110 | 43 | 79% | name+unit | 0.91 |  |  |  | U -Elohopea | Urine |  | Mercury [Moles/volume] in Urine |
| 1014 | u-hg |  |  | 30 | 23 | 21% | name | 100 |  |  |  | U -Elohopea | Urine |  | Mercury [Moles/volume] in Urine |
| 1015 | ua-hb | g/l | g/l | 181 | 180 | 100% | name+unit+values | 0 | [140, 147, 154, 161, 165, 169, 175, 180, 187] |  | N[51] |  | Umbilical artery blood |  | Hemoglobin [Mass/volume] in Umbilical artery blood |
| 1016 | uv-hb | g/l | g/l | 42 | 42 | 100% | name+unit | 0 |  |  | N[18] |  | Umbilical venous blood |  | Hemoglobin [Mass/volume] in Umbilical vein blood |
| 1017 | vb-hb | g/l | g/l | 65623 | 18443 | 96% | name+unit+values | 0 | [89, 96, 103, 109, 116, 124, 133, 141, 152] | AF[117,155] AM[134,167] MF[114.4,149.02] MM[118.05,152.07] | N[11704];A[10466];L[22081];H[1472] |  | Venous blood |  | Hemoglobin [Mass/volume] in Venous blood |
| 1018 | vb-hb |  |  | 2888 | 1181 | 4% | name+values | 96.05 | [113, 121, 129, 132, 135, 139, 143, 146, 154] | AF[117,155] AM[134,167] | N[19];A[30] |  | Venous blood |  | Hemoglobin [Mass/volume] in Venous blood |
| 1019 | vb-sbc | mmol/l | mmol/l | 86 | 79 | 100% | name+unit+values | 0 | [21.8, 23, 24, 24.8, 25.1, 25.7, 26.6, 27.2, 28.8] |  | A[42] |  | Venous blood |  | Bicarbonate standard [Moles/volume] in Venous blood |
| 1020 | vb-thb | g/l | g/l | 31094 | 11283 | 99% | name+unit+values | 0 | [96, 106, 114, 121, 128, 134, 141, 147, 156] | AF[117,155] AM[134,167] MF[117,155] MM[134,167] | A[7234];L[3267];H[369] |  | Venous blood |  | Hemoglobin [Mass/volume] in Venous blood |
| 1021 | vb-thb |  |  | 303 | 277 | 1% | name | 79.87 |  | AF[117,155] AM[134,167] | A[21];L[12] |  | Venous blood |  | Hemoglobin [Mass/volume] in Venous blood |

