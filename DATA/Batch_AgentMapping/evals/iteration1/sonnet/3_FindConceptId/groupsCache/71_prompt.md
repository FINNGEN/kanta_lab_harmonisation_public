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
Here is group 71.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3015322 | Alpha 1 globulin [Mass/volume] in Serum or Plasma by Electrophoresis | LOINC | TRUE | g/L | 1.000 | 2,246,980 |
| 3005229 | Alpha 2 globulin [Mass/volume] in Serum or Plasma by Electrophoresis | LOINC | TRUE | g/L | 1.000 | 2,244,770 |
| 3043723 | Beta 1 globulin [Mass/volume] in Serum or Plasma by Electrophoresis | LOINC | TRUE | g/L | 1.000 | 486,640 |
| 3043747 | Beta 2 globulin [Mass/volume] in Serum or Plasma by Electrophoresis | LOINC | TRUE | g/L | 1.000 | 489,520 |
| 3046149 | Chlamydia trachomatis IgG Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 3,860 |
| 3019145 | Choriogonadotropin.beta subunit free [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 1.000 | 53,260 |
| 3019497 | Choriogonadotropin.beta subunit free [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 1.000 | 2,860 |
| 3027318 | Ethylene glycol [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 1.000 | 0 |
| 3013750 | Rubella virus IgG Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 283,380 |
| 3036535 | Thyroglobulin [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 1.000 | 473,520 |
| 3025547 | Thyroglobulin Ab [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 1,417,220 |
| 3019050 | Tissue transglutaminase IgA Ab [Units/volume] in Serum | LOINC | TRUE | [arb'U]/L | 1.000 | 942,420 |
| 3046870 | Tissue transglutaminase IgG Ab [Units/volume] in Serum | LOINC | TRUE | [arb'U] | 1.000 | 388,190 |
| 3044115 | Chlamydia trachomatis C IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.985 | 0 |
| 3010937 | Rubella virus Ab [Presence] in Serum | LOINC | TRUE |  | 0.966 | 169,320 |
| 3011465 | Choriogonadotropin.beta subunit free [Units/volume] in Serum or Plasma | LOINC | TRUE | [iU]/L | 0.965 | 17,610 |
| 3046538 | Tissue transglutaminase IgA Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | [arb'U]/L | 0.963 | 125,340 |
| 3047115 | Chlamydia trachomatis B IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.962 | 0 |
| 40759657 | Tissue transglutaminase IgG Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | [arb'U] | 0.961 | 31,580 |
| 3009308 | Rubella virus IgM Ab [Presence] in Serum | LOINC | TRUE |  | 0.960 | 6,520 |
| 3042746 | Chlamydia trachomatis IgG Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.959 | 0 |
| 3038716 | Chlamydia trachomatis IgM Ab [Presence] in Serum | LOINC | TRUE |  | 0.958 | 3,080 |
| 3011996 | Choriogonadotropin.beta subunit [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.956 | 604,090 |
| 3036688 | Tissue transglutaminase IgM Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.955 | 20,170 |
| 3045900 | Chlamydia trachomatis IgA Ab [Presence] in Serum | LOINC | TRUE |  | 0.955 | 0 |
| 3046681 | Beta 2 globulin+Gamma globulin [Mass/volume] in Serum or Plasma by Electrophoresis | LOINC | TRUE | g/L | 0.955 | 0 |
| 3046454 | Chlamydia trachomatis L2 IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.954 | 0 |
| 40759656 | Thyroglobulin Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | 10*3.[iU]/L | 0.954 | 85,080 |
| 40758990 | Choriogonadotropin.beta subunit [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.952 | 150,100 |
| 3025390 | Chlamydia trachomatis Ab [Presence] in Serum | LOINC | TRUE |  | 0.949 | 1,300 |
| 1091524 | Rubella virus IgG Ab [Presence] in Specimen | LOINC | TRUE |  | 0.948 | 0 |
| 40759754 | Thyroglobulin IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.948 | 7,580 |
| 647325 | Tissue transglutaminase IgG Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.947 | 0 |
| 3042894 | Chlamydia trachomatis C IgM Ab [Presence] in Serum | LOINC | TRUE |  | 0.945 | 0 |
| 42529565 | Thyroglobulin IgG Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.943 | 2,700 |
| 3047003 | Chlamydia trachomatis C IgA Ab [Presence] in Serum | LOINC | TRUE |  | 0.939 | 0 |
| 647911 | Choriogonadotropin.beta subunit free [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.939 | 0 |
| 3043953 | Rubella virus IgG Ab [Presence] in Serum or Plasma by Immunoassay | LOINC | TRUE |  | 0.937 | 121,050 |
| 40758988 | Choriogonadotropin.beta subunit free [Mass/volume] in Body fluid | LOINC | TRUE | ug/L | 0.934 | 0 |
| 3007446 | Thyroglobulin [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 0.927 | 0 |
| 3020475 | Ethylene glycol [Mass/volume] in Serum, Plasma or Blood | LOINC | TRUE | mg/L | 0.926 | 13,640 |
| 40766192 | Rubella virus IgG Ab [Presence] in Serum by Latex agglutination | LOINC | TRUE |  | 0.923 | 0 |
| 3038136 | Choriogonadotropin.beta subunit [Units/volume] in Serum or Plasma | LOINC | TRUE | [iU]/L | 0.922 | 602,210 |
| 1091762 | Alpha 1 globulin [Mass/volume] in Serum or Plasma | LOINC | TRUE | g/L | 0.922 | 0 |
| 3021200 | Thyroglobulin Ab [Units/volume] in Serum by Radioimmunoassay (RIA) | LOINC | TRUE | 10*3.[iU]/L | 0.921 | 234,560 |
| 3016520 | Beta globulin [Mass/volume] in Serum or Plasma by Electrophoresis | LOINC | TRUE | g/L | 0.921 | 1,936,440 |
| 1092292 | Alpha 2 globulin [Mass/volume] in Serum or Plasma | LOINC | TRUE | g/L | 0.919 | 0 |
| 3030664 | Beta 1 globulin [Mass/volume] in Body fluid by Electrophoresis | LOINC | TRUE | g/L | 0.916 | 12,710 |
| 3044821 | Beta 2 globulin [Mass/volume] in Body fluid by Electrophoresis | LOINC | TRUE | g/L | 0.916 | 146,840 |
| 3006219 | Thyroglobulin IgM Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.914 | 0 |
| 3046451 | Rubella virus Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.913 | 1,060 |
| 36303650 | Rubella virus Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.912 | 0 |
| 3030947 | Beta 1 globulin/Protein.total in Serum or Plasma by Electrophoresis | LOINC | TRUE | % | 0.910 | 99,000 |
| 3005044 | Rubella virus IgG Ab [Interpretation] in Serum | LOINC | TRUE |  | 0.909 | 70,090 |
| 40757485 | Beta 2 globulin [Mass/volume] in Urine by Electrophoresis | LOINC | TRUE | g/L | 0.908 | 6,790 |
| 40757484 | Beta 1 globulin [Mass/volume] in Urine by Electrophoresis | LOINC | TRUE | g/L | 0.907 | 1,400 |
| 1761631 | Thyroglobulin [Mass/volume] in Body fluid | LOINC | TRUE | ug/L | 0.905 | 0 |
| 647093 | Tissue transglutaminase IgA Ab [Measurement] in Serum | LOINC | FALSE |  | 0.904 | 0 |
| 3012633 | Alpha 1 globulin [Mass/volume] in Body fluid by Electrophoresis | LOINC | TRUE | g/L | 0.903 | 270,020 |
| 3022361 | Alpha 1 globulin [Mass/volume] in Urine by Electrophoresis | LOINC | TRUE | g/L | 0.903 | 21,130 |
| 1002102 | Choriogonadotropin.intact+Beta subunit [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.903 | 0 |
| 646194 | Tissue transglutaminase IgG Ab [Measurement] in Serum | LOINC | FALSE |  | 0.902 | 0 |
| 3024197 | Rubella virus Ab [Presence] in Serum by Latex agglutination | LOINC | TRUE |  | 0.901 | 7,800 |
| 645803 | Choriogonadotropin.beta subunit [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.900 | 0 |
| 3035973 | Thyroperoxidase IgG Ab [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[arb'U]/L | 0.900 | 17,990 |
| 3005901 | Choriogonadotropin.beta subunit free [Moles/volume] in Amniotic fluid | LOINC | TRUE | umol/L | 0.896 | 0 |
| 3037039 | Alpha 2 globulin [Mass/volume] in Urine by Electrophoresis | LOINC | TRUE | mg/L | 0.895 | 15,160 |
| 3030972 | Beta 2 globulin/Protein.total in Serum or Plasma by Electrophoresis | LOINC | TRUE | % | 0.895 | 99,000 |
| 43055428 | Alpha 1 globulin/Protein.total [Pure mass fraction] in Serum or Plasma by Electrophoresis | LOINC | TRUE |  | 0.894 | 49,490 |
| 3010043 | Alpha 2 globulin [Mass/volume] in Body fluid by Electrophoresis | LOINC | TRUE | g/L | 0.893 | 146,640 |
| 1988608 | Beta 2 globulin [Mass/volume] in 24 hour Urine by Electrophoresis | LOINC | TRUE | g/L | 0.890 | 0 |
| 1988171 | Alpha 1 antitrypsin [Mass/volume] in Serum or Plasma by Electrophoresis | LOINC | TRUE | mg/L | 0.889 | 0 |
| 1989002 | Beta 1 globulin [Mass/volume] in 24 hour Urine by Electrophoresis | LOINC | TRUE | g/L | 0.888 | 0 |
| 3011372 | Choriogonadotropin.beta subunit free [Multiple of the median] in Serum or Plasma | LOINC | TRUE | 1 | 0.887 | 0 |
| 43055424 | Alpha 2 globulin/Protein.total [Pure mass fraction] in Serum or Plasma by Electrophoresis | LOINC | TRUE |  | 0.886 | 49,490 |
| 3018997 | Alpha 1 globulin [Mass/volume] in Synovial fluid by Electrophoresis | LOINC | TRUE | g/L | 0.886 | 0 |
| 3024800 | Alpha 1 globulin/Protein.total in Serum or Plasma by Electrophoresis | LOINC | TRUE | % | 0.885 | 455,340 |
| 648243 | Thyroglobulin Ab [Measurement] in Serum | LOINC | FALSE |  | 0.885 | 0 |
| 3045286 | Beta globulin+Gamma globulin [Mass/volume] in Serum or Plasma by Electrophoresis | LOINC | TRUE | g/L | 0.884 | 0 |
| 37169162 | Thyroglobulin mass concentration in plasma | SNOMED | TRUE |  | 0.884 | 0 |
| 37168109 | Thyroglobulin mass concentration in serum | SNOMED | TRUE |  | 0.883 | 0 |
| 3020924 | Thyroxine binding globulin [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.882 | 29,680 |
| 3006330 | Alpha 2 globulin/Protein.total in Serum or Plasma by Electrophoresis | LOINC | TRUE | % | 0.881 | 433,330 |
| 3016735 | Thyrotropin Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.881 | 2,990 |
| 3010709 | Ethylene glycol [Moles/volume] in Specimen | LOINC | TRUE | mmol/L | 0.881 | 0 |
| 40766091 | Thyroglobulin Ab [Units/volume] in Body fluid by Immunoassay | LOINC | TRUE | 10*3.[iU]/L | 0.879 | 0 |
| 3000939 | Alpha 2 globulin [Mass/volume] in Synovial fluid by Electrophoresis | LOINC | TRUE | g/L | 0.876 | 0 |
| 3034172 | Ethylene glycol [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.873 | 0 |
| 3002869 | Propylene glycol [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.869 | 0 |
| 3045225 | Diethylene glycol [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.867 | 0 |
| 3037820 | Gliadin IgA Ab [Units/volume] in Serum | LOINC | TRUE | [arb'U]/L | 0.867 | 78,960 |
| 3033171 | Tissue transglutaminase IgA Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.866 | 51,640 |
| 37169328 | Ethylene glycol mass concentration in serum | SNOMED | TRUE |  | 0.865 | 0 |
| 3036637 | Gluten IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.859 | 1,270 |
| 36031650 | Thyroglobulin [Mass/volume] in Serum or Plasma by Immunoassay --post thyroglobulin antibody neutralization | LOINC | TRUE | ug/L | 0.859 | 0 |
| 3003966 | Gliadin IgG Ab [Units/volume] in Serum | LOINC | TRUE | [arb'U]/L | 0.858 | 72,770 |
| 3034783 | Ethylene glycol [Moles/volume] in Urine | LOINC | TRUE | mmol/L | 0.857 | 0 |
| 37151755 | Ethylene glycol mass concentration in plasma | SNOMED | TRUE |  | 0.857 | 0 |
| 3016991 | Thyroxine (T4) [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.853 | 7,550,590 |
| 3038887 | Thyroglobulin [Mass/volume] in Tissue fine needle aspirate | LOINC | TRUE | ug/L | 0.851 | 1,720 |
| 40762959 | Ethylene glycol [Moles/volume] in Gastric fluid | LOINC | TRUE | mmol/L | 0.843 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1928 | -tyglab |  |  | 13 | 10 | 100% | name | 100 |  |  |  | -Tyreoglobuliini, vasta-aineet |  |  | Thyroglobulin Ab [Units/volume] in Serum or Plasma |
| 1929 | s-a1glob | g/l | g/l | 877 | 411 | 98% | name+unit+values | 0 | [1.4, 1.6, 1.7, 1.9, 2.2, 2.5, 2.7, 3, 3.5] |  | A[83] |  | Serum |  | Alpha 1 globulin [Mass/volume] in Serum or Plasma by Electrophoresis |
| 1930 | s-a2glob | g/l | g/l | 877 | 411 | 98% | name+unit+values | 0 | [5.6, 6, 6.4, 6.7, 7.1, 7.5, 7.8, 8.3, 9.2] |  | A[71] |  | Serum |  | Alpha 2 globulin [Mass/volume] in Serum or Plasma by Electrophoresis |
| 1931 | s-b1glob | g/l | g/l | 877 | 411 | 98% | name+unit+values | 0 | [3.4, 3.7, 3.9, 4.2, 4.4, 4.6, 4.8, 5.1, 5.6] |  | A[138] |  | Serum |  | Beta 1 globulin [Mass/volume] in Serum or Plasma by Electrophoresis |
| 1932 | s-b2glob | g/l | g/l | 877 | 411 | 98% | name+unit+values | 0 | [1.9, 2.1, 2.4, 2.7, 2.9, 3.1, 3.5, 4.1, 5.1] |  | A[149] |  | Serum |  | Beta 2 globulin [Mass/volume] in Serum or Plasma by Electrophoresis |
| 1933 | s-chglabe |  |  | 15 | 14 | 100% | name | 100 |  |  |  |  | Serum |  | Chlamydia trachomatis IgG Ab [Presence] in Serum |
| 1934 | s-etglygc | mmol/l | mmol/l | 37 | 36 | 26% | name+unit | 100 |  |  |  |  | Serum |  | Ethylene glycol [Moles/volume] in Serum or Plasma |
| 1935 | s-etglygc |  |  | 108 | 99 | 74% | name | 100 |  |  |  |  | Serum |  | Ethylene glycol [Moles/volume] in Serum or Plasma |
| 1936 | s-hcg-b-v | pmol/l | pmol/l | 1175 | 464 | 5% | name+unit+values | 1.45 | [1.1, 1.4, 1.9, 3, 5.5, 18, 51.6, 138, 1485] | AF[0,2] AM[0,2] | N[245];A[392];H[273] | S -Koriongonadotropiini-B-alayksikkö, vapaa | Serum | Free or unconjugated | Choriogonadotropin.beta subunit free [Moles/volume] in Serum or Plasma |
| 1937 | s-hcg-b-v | ug/l | ug/l | 18797 | 11787 | 84% | name+unit+values | 0 | [22, 30.4, 38, 45, 53.82, 63.4, 75.84, 93, 123.8] | AF[0,2] AM[0,2] | N[443];A[10] | S -Koriongonadotropiini-B-alayksikkö, vapaa | Serum | Free or unconjugated | Choriogonadotropin.beta subunit free [Mass/volume] in Serum or Plasma |
| 1938 | s-hcg-b-v |  |  | 2338 | 655 | 10% | name | 100 |  | AF[0,2] AM[0,2] | N[674] | S -Koriongonadotropiini-B-alayksikkö, vapaa | Serum | Free or unconjugated | Choriogonadotropin.beta subunit free [Mass/volume] in Serum or Plasma |
| 1939 | s-hcg-b/d | ug/l | ug/l | 205 | 199 | 81% | name+unit+values | 0 | [6.98, 9.24, 12.19, 13.99, 16.62, 19.82, 23.52, 27.81, 38.22] |  | N[75] |  | Serum |  | Choriogonadotropin.beta subunit free [Mass/volume] in Serum or Plasma |
| 1940 | s-hcgbv | ug/l | ug/l | 3404 | 2622 | 82% | name+unit+values | 0.06 | [23, 32.8, 41.4, 49.1, 58, 68, 80, 99, 128.4] |  |  |  | Serum |  | Choriogonadotropin.beta subunit free [Mass/volume] in Serum or Plasma |
| 1941 | s-hcgbv/d | ug/l | ug/l | 19832 | 12675 | 99% | name+unit+values | 0 | [22.5, 30.9, 38.3, 45.8, 54.3, 64.3, 76.9, 93.3, 124] |  | N[4634] |  | Serum |  | Choriogonadotropin.beta subunit free [Mass/volume] in Serum or Plasma |
| 1942 | s-hcgbv/d |  |  | 125 | 119 | 1% | name | 100 |  |  | N[19] |  | Serum |  | Choriogonadotropin.beta subunit free [Mass/volume] in Serum or Plasma |
| 1943 | s-hcgbvtr | ug/l | ug/l | 1332 | 1081 | 100% | name+unit+values | 0 | [21, 30, 39, 47, 57, 69, 83, 102, 134] |  |  |  | Serum |  | Choriogonadotropin.beta subunit free [Mass/volume] in Serum or Plasma |
| 1944 | s-rhglabe |  |  | 16 | 14 | 100% | name | 100 |  |  |  |  | Serum |  | Rubella virus IgG Ab [Presence] in Serum |
| 1945 | s-ttgaba | eliau/ml | eliau/ml | 2716 | 2583 | 2% | name+unit+values | 0 | [0.6, 0.6, 0.7, 0.7, 0.8, 0.9, 1.1, 1.3, 2.1] | AF[,7] AM[,7] | N[12];H[111] | S -Kudostransglutaminaasi, IgA-vasta-aineet | Serum |  | Tissue transglutaminase IgA Ab [Units/volume] in Serum |
| 1946 | s-ttgaba | u/ml | u/ml | 49126 | 37683 | 32% | name+unit+values | 0.02 | [0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 1.1, 1.9] | AF[0,7] AM[0,7] MF[0,7] MM[0,7] | N[13029];A[1734];H[917] | S -Kudostransglutaminaasi, IgA-vasta-aineet | Serum |  | Tissue transglutaminase IgA Ab [Units/volume] in Serum |
| 1947 | s-ttgaba |  |  | 101695 | 79020 | 66% | name | 100 |  | AF[0,7] AM[0,7] MF[0,7] MM[0,7] | N[31607];A[325];H[97] | S -Kudostransglutaminaasi, IgA-vasta-aineet | Serum |  | Tissue transglutaminase IgA Ab [Units/volume] in Serum |
| 1948 | s-ttgabg | eliau/ml | eliau/ml | 34 | 32 | 0% | name+unit | 0 |  |  |  | S -Kudostransglutaminaasi, IgG-vasta-aineet | Serum |  | Tissue transglutaminase IgG Ab [Units/volume] in Serum |
| 1949 | s-ttgabg | u/ml | u/ml | 332 | 282 | 1% | name+unit+values | 5.12 | [0.7, 0.8, 0.9, 1, 1.1, 1.3, 1.6, 11, 98] | AF[0,7.03] AM[0,7] | N[65];A[39];H[33] | S -Kudostransglutaminaasi, IgG-vasta-aineet | Serum |  | Tissue transglutaminase IgG Ab [Units/volume] in Serum |
| 1950 | s-ttgabg |  |  | 27615 | 24306 | 99% | name+values | 99.48 | [0.7, 0.8, 0.9, 1, 1.1, 1.2, 1.3, 1.6, 3.8] | AF[0,8.27] AM[0,8.01] MF[0,8.96] MM[0,9.18] | N[10899];A[14] | S -Kudostransglutaminaasi, IgG-vasta-aineet | Serum |  | Tissue transglutaminase IgG Ab [Units/volume] in Serum |
| 1951 | s-tygl-ab | u/ml | u/ml | 16 | 8 | 21% | name+unit | 0 |  |  |  |  | Serum | Antibodies | Thyroglobulin Ab [Units/volume] in Serum or Plasma |
| 1952 | s-tygl-ab |  |  | 59 | 31 | 79% | name | 100 |  |  |  |  | Serum | Antibodies | Thyroglobulin Ab [Units/volume] in Serum or Plasma |
| 1953 | s-tygl-va | u/ml | u/ml | 1189 | 437 | 11% | name+unit+values | 0.42 | [6.6, 8.5, 20, 24.7, 31.2, 42.3, 68.4, 143, 548] | AF[,42.45] AM[,42.77] | N[64];A[389];H[83] |  | Serum |  | Thyroglobulin [Mass/volume] in Serum or Plasma |
| 1954 | s-tygl-va |  |  | 9327 | 1434 | 89% | name | 99.67 |  | AF[,40.04] AM[,40] | N[2651];A[17] |  | Serum |  | Thyroglobulin [Mass/volume] in Serum or Plasma |
| 1955 | s-tyglab | iu/ml | iu/ml | 1921 | 628 | 17% | name+unit+values | 16.14 | [13, 14, 15, 16, 19, 25, 40, 76, 215] | AF[0,40.95] AM[0,40.44] | N[196];A[356];H[119] | S -Tyreoglobuliini, vasta-aineet | Serum |  | Thyroglobulin Ab [Units/volume] in Serum or Plasma |
| 1956 | s-tyglab | u/ml | u/ml | 1098 | 538 | 10% | name+unit+values | 0 | [1.5, 2, 3, 5.5, 12.5, 22.1, 36, 78, 160] | AF[0,5.16] AM[0,5.93] | N[260];A[330];H[282] | S -Tyreoglobuliini, vasta-aineet | Serum |  | Thyroglobulin Ab [Units/volume] in Serum or Plasma |
| 1957 | s-tyglab |  |  | 8015 | 2918 | 73% | name+values | 97.94 | [12, 13, 14, 16, 19, 37.7, 84, 150, 340] | AF[0,21.53] AM[0,21.02] MF[0,22.25] | N[2821];A[52];H[44] | S -Tyreoglobuliini, vasta-aineet | Serum |  | Thyroglobulin Ab [Units/volume] in Serum or Plasma |

