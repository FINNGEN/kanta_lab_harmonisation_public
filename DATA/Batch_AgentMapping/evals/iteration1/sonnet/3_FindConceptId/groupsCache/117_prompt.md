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
Here is group 117.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3006270 | Folate [Moles/volume] in Blood | LOINC | TRUE | nmol/L | 1.000 | 0 |
| 3021960 | Folate [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 1.000 | 172,080 |
| 3019309 | Folate [Moles/volume] in Red Blood Cells | LOINC | TRUE | nmol/L | 1.000 | 5,340 |
| 3000185 | Iron saturation [Mass Fraction] in Serum or Plasma | LOINC | TRUE | % | 1.000 | 9,230,980 |
| 3009814 | Iron saturation [Molar fraction] in Serum or Plasma | LOINC | TRUE | % | 0.941 | 308,110 |
| 3036987 | Folate [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.929 | 15,426,500 |
| 3035569 | Folate [Mass/volume] in Red Blood Cells | LOINC | TRUE | ug/L | 0.928 | 903,400 |
| 3002112 | Folate [Mass/volume] in Blood | LOINC | TRUE | ug/L | 0.907 | 9,457,600 |
| 3002400 | Iron [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.872 | 16,730,830 |
| 3031349 | 5-Methyltetrahydrofolate [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.869 | 0 |
| 646693 | Folate [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.867 | 0 |
| 37208684 | Iron saturation in plasma | SNOMED | TRUE |  | 0.865 | 0 |
| 37208683 | Iron saturation in serum | SNOMED | TRUE |  | 0.840 | 0 |
| 37208755 | Folate mass concentration in red blood cells | SNOMED | TRUE |  | 0.840 | 0 |
| 37172606 | Folate mass concentration in plasma | SNOMED | TRUE |  | 0.833 | 0 |
| 645985 | Folate [Measurement] in Blood | LOINC | FALSE |  | 0.827 | 0 |
| 37172678 | Folate molar concentration in whole blood | SNOMED | TRUE |  | 0.824 | 0 |
| 3023017 | Iron/Transferrin [Mass Ratio] in Serum or Plasma | LOINC | TRUE | /10*6 | 0.815 | 166,840 |
| 3022948 | Iron [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.814 | 324,020 |
| 37208790 | Iron mass concentration in plasma | SNOMED | TRUE |  | 0.809 | 0 |
| 3005794 | Folate [Presence] in Blood | LOINC | TRUE |  | 0.805 | 0 |
| 3001122 | Ferritin [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.802 | 17,170,840 |
| 3032491 | Iron [Mass/volume] in Serum or Plasma --1st specimen | LOINC | TRUE | ug/L | 0.802 | 0 |
| 36303967 | Iron saturation goal Serum or Plasma | LOINC | TRUE |  | 0.796 | 105,460 |
| 37208756 | Folate mass concentration in serum | SNOMED | TRUE |  | 0.793 | 0 |
| 3027878 | Tetrahydrofolate [Mass/volume] in Plasma | LOINC | TRUE | ug/L | 0.788 | 0 |
| 3021072 | Fluoride [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.785 | 0 |
| 37208757 | Folate substance concentration in red blood cells | SNOMED | TRUE |  | 0.778 | 0 |
| 37208792 | Iron substance concentration in plasma | SNOMED | TRUE |  | 0.776 | 0 |
| 3030296 | Molybdenum [Moles/volume] in Red Blood Cells | LOINC | TRUE | nmol/L | 0.771 | 0 |
| 37208752 | Ferritin mass concentration in plasma | SNOMED | TRUE |  | 0.756 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3239 | -tffesat | % | % | 61 | 54 | 100% | name+unit | 0 |  |  | A[8] |  |  |  | Iron saturation [Mass Fraction] in Serum or Plasma |
| 3240 | -trfe-sa | % | % | 262 | 147 | 100% | name+unit+values | 0 | [7, 11, 14, 17, 19, 22, 27, 32, 41] | AF[15,50] AM[15,50] | N[32];A[93] |  |  |  | Iron saturation [Mass Fraction] in Serum or Plasma |
| 3241 | -trfesat | % | % | 63344 | 27750 | 99% | name+unit+values | 0.04 | [9, 13.1, 17, 20, 23, 26, 30, 34, 42] | AF[14.89,50.74] AM[14.92,50.95] MF[14.95,49.85] MM[14.89,49.75] | N[12109];A[5306];L[4069];H[1099] | -Transferriinin rautakyllästeisyys |  |  | Iron saturation [Mass Fraction] in Serum or Plasma |
| 3242 | -trfesat |  |  | 728 | 625 | 1% | name | 100 |  | AF[15,50] AM[14.98,50.15] | N[71];A[41] | -Transferriinin rautakyllästeisyys |  |  | Iron saturation [Mass Fraction] in Serum or Plasma |
| 3243 | fb-folaat | nmol/l | nmol/l | 2987 | 2572 | 84% | name+unit+values | 0.03 | [138, 182, 234, 297, 359, 419, 481, 547, 647] | AF[204.17,] AM[218.1,] | N[156];A[10];L[13] | fB-Folaatti | Fasting blood; Foreign body / implant |  | Folate [Moles/volume] in Blood |
| 3244 | fb-folaat |  |  | 581 | 533 | 16% | name+values | 54.04 | [233, 280, 323, 359, 386, 419, 470, 544, 641] |  | N[255];A[9] | fB-Folaatti | Fasting blood; Foreign body / implant |  | Folate [Moles/volume] in Blood |
| 3245 | fb-folaatti | nmol/l | nmol/l | 43 | 42 | 100% | name+unit | 0 |  |  |  |  | Fasting blood; Foreign body / implant |  | Folate [Moles/volume] in Blood |
| 3246 | fb-folat | nmol/l | nmol/l | 247 | 218 | 96% | name+unit+values | 0 | [116, 141, 164, 203, 256, 338, 384, 444, 579] | AF[150,] AM[150,] | N[247] |  | Fasting blood; Foreign body / implant |  | Folate [Moles/volume] in Blood |
| 3247 | fb-folat |  |  | 11 | 11 | 4% | name | 100 |  |  | N[11] |  | Fasting blood; Foreign body / implant |  | Folate [Moles/volume] in Blood |
| 3248 | fe-folaat | nmol/l | nmol/l | 103929 | 69609 | 83% | name+unit+values | 0.17 | [342, 435, 540, 687.5, 910, 1220, 1518, 1799, 2234] | AF[590.87,1839.34] AM[591.38,1839.69] MF[550.13,1751.65] MM[712.6,1972] | N[4382];A[11569];AA[48];L[352];H[2593];HH[166] | fE-Folaatti | Fasting erythrocyte |  | Folate [Moles/volume] in Red Blood Cells |
| 3249 | fe-folaat |  |  | 21403 | 15148 | 17% | name | 100 |  | AF[686.51,1993.85] AM[705.11,2018.13] | N[572];A[1646];L[43];H[121];HH[26] | fE-Folaatti | Fasting erythrocyte |  | Folate [Moles/volume] in Red Blood Cells |
| 3250 | fe-folaatt | nmol/l | nmol/l | 173 | 154 | 100% | name+unit+values | 0 | [1045, 1127, 1208, 1331, 1453, 1567, 1823, 2041, 2545] |  | A[34] |  | Fasting erythrocyte |  | Folate [Moles/volume] in Red Blood Cells |
| 3251 | fe-folaatti | nmol/l | nmol/l | 15 | 14 | 100% | name+unit | 0 |  | AF[208,972] |  |  | Fasting erythrocyte |  | Folate [Moles/volume] in Red Blood Cells |
| 3252 | fe-folat | nmol/l | nmol/l | 71 | 56 | 100% | name+unit | 0 |  | AF[283.89,1390.42] AM[284,1388] | N[58];A[13] |  | Fasting erythrocyte |  | Folate [Moles/volume] in Red Blood Cells |
| 3253 | fp-folaat | nmol/l | nmol/l | 855 | 701 | 97% | name+unit+values | 0 | [7.5, 10.4, 12.6, 14.9, 18.1, 22, 28.5, 36, 45.4] | AF[8.42,41] AM[8.13,40.8] | N[39];A[270] | fP-Folaatti | Fasting plasma |  | Folate [Moles/volume] in Plasma |
| 3254 | fp-folaat |  |  | 25 | 24 | 3% | name | 100 |  |  |  | fP-Folaatti | Fasting plasma |  | Folate [Moles/volume] in Plasma |
| 3255 | fp-tffesat | % | % | 1121 | 322 | 98% | name+unit+values | 0 | [11, 15, 20, 24, 27, 30, 33, 38, 45] |  |  |  | Fasting plasma |  | Iron saturation [Mass Fraction] in Plasma |
| 3256 | fp-tffesat |  |  | 28 | 19 | 2% | name | 100 |  |  |  |  | Fasting plasma |  | Iron saturation [Mass Fraction] in Plasma |
| 3257 | fp-trfe-sa | % | % | 1262 | 658 | 84% | name+unit+values | 0 | [11, 14, 17, 20, 22, 25, 28, 32, 38] | AF[17,50] AM[17,50] | A[396] |  | Fasting plasma |  | Iron saturation [Mass Fraction] in Plasma |
| 3258 | fp-trfe-sa |  |  | 234 | 97 | 16% | name+values | 51.28 | [5, 8, 11, 12, 13, 15, 17, 21, 40] |  | A[88] |  | Fasting plasma |  | Iron saturation [Mass Fraction] in Plasma |
| 3259 | fp-trfesat | % | % | 98266 | 35128 | 98% | name+unit+values | 0.03 | [9, 13, 16, 19, 22, 25, 28, 33, 40] | AF[16.86,51.9] AM[16.84,51.86] MF[16.9,51.86] MM[16.82,51.72] | N[31921];A[12114];L[17265];H[2123] |  | Fasting plasma |  | Iron saturation [Mass Fraction] in Plasma |
| 3260 | fp-trfesat |  |  | 2401 | 1942 | 2% | name | 100 |  | AF[16.52,51.52] AM[16.04,51.04] | N[23] |  | Fasting plasma |  | Iron saturation [Mass Fraction] in Plasma |
| 3261 | fs-folaat | nmol/l | nmol/l | 222038 | 131118 | 93% | name+unit+values | 0.05 | [7.4, 9.6, 11.7, 14, 16.9, 20.8, 26.1, 33.5, 43.6] | AF[7.24,138.42] AM[7.22,64.45] MF[7.16,40.68] MM[7.23,40.48] | N[82438];A[13733];L[8108];H[777];HH[10] | fS-Folaatti | Fasting serum |  | Folate [Moles/volume] in Serum or Plasma |
| 3262 | fs-folaat |  |  | 16017 | 12769 | 7% | name | 100 |  | AF[7.59,413.62] AM[7.54,43.59] MF[7.64,41.68] MM[7.61,40] | N[5944];A[1519];L[981];H[171] | fS-Folaatti | Fasting serum |  | Folate [Moles/volume] in Serum or Plasma |
| 3263 | fs-folaatti | nmol/l | nmol/l | 12083 | 10199 | 91% | name+unit+values | 0 | [6.9, 8.9, 11, 13.4, 16.6, 21, 27.7, 36.8, 48.5] | AF[7.24,43.29] AM[7.27,44.15] | N[5521];A[911];L[426] |  | Fasting serum |  | Folate [Moles/volume] in Serum or Plasma |
| 3264 | fs-folaatti |  |  | 1244 | 1084 | 9% | name | 100 |  | AF[7.41,] AM[7.39,] | N[256];A[252] |  | Fasting serum |  | Folate [Moles/volume] in Serum or Plasma |
| 3265 | fs-tffesat | % | % | 26 | 25 | 100% | name+unit | 0 |  |  | L[10] |  | Fasting serum |  | Iron saturation [Mass Fraction] in Serum or Plasma |
| 3266 | fs-trfesat | % | % | 1915 | 1017 | 14% | name+unit+values | 0 | [7, 11, 14, 17, 20, 23, 27, 32, 39] | AF[16.8,51.94] AM[17,52] | A[7];L[67];H[11] |  | Fasting serum |  | Iron saturation [Mass Fraction] in Serum or Plasma |
| 3267 | fs-trfesat | osuus | ratio | 11503 | 5198 | 81% | name+unit+values | 0 | [0.09, 0.13, 0.16, 0.19, 0.22, 0.25, 0.29, 0.34, 0.42] | AF[0.15,0.45] AM[0.15,0.45] MF[0.15,0.45] MM[0.15,0.45] | N[202];A[3842];L[46] |  | Fasting serum |  | Iron saturation [Mass Fraction] in Serum or Plasma |
| 3268 | fs-trfesat |  |  | 692 | 439 | 5% | name | 100 |  | AF[0.15,0.45] AM[0.15,0.45] | A[143] |  | Fasting serum |  | Iron saturation [Mass Fraction] in Serum or Plasma |
| 3269 | p-tffesat | % | % | 2969 | 1611 | 94% | name+unit+values | 0 | [9, 13, 16, 19, 22, 25, 29, 33, 40] | AF[12,61] AM[14,59] | A[216];L[395];H[41] |  | Plasma |  | Iron saturation [Mass Fraction] in Plasma |
| 3270 | p-tffesat |  |  | 176 | 113 | 6% | name | 75 |  |  |  |  | Plasma |  | Iron saturation [Mass Fraction] in Plasma |
| 3271 | tffesat | % | % | 3996 | 2697 | 87% | name+unit+values | 0 | [7.7, 10.9, 14, 17, 19.8, 22.9, 26.3, 30.6, 37.1] |  |  |  |  |  | Iron saturation [Mass Fraction] in Serum or Plasma |
| 3272 | tffesat |  |  | 575 | 442 | 13% | name | 100 |  |  |  |  |  |  | Iron saturation [Mass Fraction] in Serum or Plasma |
| 3273 | transf-sat | % | % | 1644 | 689 | 99% | name+unit+values | 0 | [9, 12, 15, 18, 21, 23, 26, 31, 37] | AF[15,50] AM[15,50] | A[504] |  |  |  | Iron saturation [Mass Fraction] in Serum or Plasma |
| 3274 | transf-sat |  |  | 21 | 20 | 1% | name | 9.52 |  | AF[15,50] | A[12] |  |  |  | Iron saturation [Mass Fraction] in Serum or Plasma |
| 3275 | trfesat | % | % | 140 | 103 | 100% | name+unit+values | 0 | [6.6, 12, 17, 21.5, 25, 29, 33, 39.7, 44.2] |  | N[52];L[21];H[7] |  |  |  | Iron saturation [Mass Fraction] in Serum or Plasma |

