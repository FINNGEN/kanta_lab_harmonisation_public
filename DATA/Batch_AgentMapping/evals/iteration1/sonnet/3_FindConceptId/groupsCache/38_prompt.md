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
Here is group 38.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3040794 | Aluminum [Moles/volume] in Urine | LOINC | TRUE | umol/L | 1.000 | 0 |
| 3010838 | Calcium [Moles/time] in 24 hour Urine | LOINC | TRUE | mmol/(24.h) | 1.000 | 18,770 |
| 3018133 | Calcium [Moles/volume] in Urine | LOINC | TRUE | mmol/L | 1.000 | 17,260 |
| 3006567 | Chloride [Moles/time] in 24 hour Urine | LOINC | TRUE | mmol/(24.h) | 1.000 | 94,380 |
| 3007733 | Chloride [Moles/volume] in Urine | LOINC | TRUE | mmol/L | 1.000 | 1,267,800 |
| 3044336 | Cobalt [Moles/volume] in Urine | LOINC | TRUE | nmol/L | 1.000 | 0 |
| 3012565 | Volume of 24 hour Urine | LOINC | TRUE | mL | 1.000 | 1,170,300 |
| 3033942 | Copper [Moles/time] in 24 hour Urine | LOINC | TRUE | nmol/(24.h) | 1.000 | 0 |
| 3045177 | Copper [Moles/volume] in Urine | LOINC | TRUE | umol/L | 1.000 | 0 |
| 3025504 | Homovanillate [Moles/time] in 24 hour Urine | LOINC | TRUE | umol/(24.h) | 1.000 | 0 |
| 3017937 | Magnesium [Moles/time] in 24 hour Urine | LOINC | TRUE | mmol/(24.h) | 1.000 | 19,690 |
| 3012095 | Magnesium [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 1.000 | 4,765,280 |
| 3017400 | Magnesium [Moles/volume] in Urine | LOINC | TRUE | mmol/L | 1.000 | 5,780 |
| 3023112 | Vanillylmandelate [Moles/time] in 24 hour Urine | LOINC | TRUE | umol/(24.h) | 1.000 | 0 |
| 3002752 | Chloride [Moles/volume] in 24 hour Urine | LOINC | TRUE | mmol/L | 0.966 | 29,180 |
| 3020863 | Homovanillate [Moles/volume] in 24 hour Urine | LOINC | TRUE | umol/L | 0.964 | 0 |
| 3026738 | Copper [Moles/volume] in 24 hour Urine | LOINC | TRUE | umol/L | 0.963 | 0 |
| 3024689 | Vanillylmandelate [Moles/volume] in 24 hour Urine | LOINC | TRUE | umol/L | 0.961 | 0 |
| 3009630 | Calcium [Moles/volume] in 24 hour Urine | LOINC | TRUE | mmol/L | 0.958 | 0 |
| 3025734 | Magnesium [Moles/volume] in 24 hour Urine | LOINC | TRUE | mmol/L | 0.951 | 1,830 |
| 40760460 | Chloride [Moles/time] in 12 hour Urine | LOINC | TRUE | mmol/(24.h) | 0.946 | 0 |
| 3044343 | Cobalt [Moles/volume] in 24 hour Urine | LOINC | TRUE | nmol/L | 0.943 | 0 |
| 3001736 | Aluminum [Moles/volume] in 24 hour Urine | LOINC | TRUE | nmol/L | 0.941 | 0 |
| 3025591 | Vanillylmandelate [Mass/time] in 24 hour Urine | LOINC | TRUE | mg/(24.h) | 0.941 | 33,120 |
| 3034411 | Homovanillate [Mass/time] in 24 hour Urine | LOINC | TRUE | mg/(24.h) | 0.939 | 5,750 |
| 3024085 | Cobalt [Mass/volume] in Urine | LOINC | TRUE | ug/L | 0.939 | 2,320 |
| 3041568 | Calcium [Moles/time] in 12 hour Urine | LOINC | TRUE | mmol/(24.h) | 0.937 | 0 |
| 3010973 | Magnesium [Moles/time] in 4 hour Urine | LOINC | TRUE | mmol/(24.h) | 0.936 | 0 |
| 3013561 | Magnesium [Moles/time] in 2 hour Urine | LOINC | TRUE | mmol/(24.h) | 0.935 | 0 |
| 3041519 | Chloride [Mass/time] in 24 hour Urine | LOINC | TRUE | g/(24.h) | 0.932 | 1,670 |
| 3023851 | Copper [Mass/time] in 24 hour Urine | LOINC | TRUE | ug/(24.h) | 0.924 | 15,780 |
| 3018601 | Magnesium [Mass/time] in 24 hour Urine | LOINC | TRUE | mg/(24.h) | 0.924 | 88,550 |
| 40762092 | Chloride [Moles/time] in 18 hour Urine | LOINC | TRUE | mmol/(24.h) | 0.922 | 0 |
| 3001420 | Magnesium [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.917 | 79,472,720 |
| 3002374 | Vanillylmandelate [Mass/volume] in 24 hour Urine | LOINC | TRUE | mg/L | 0.916 | 2,180 |
| 3007687 | Calcium [Mass/time] in 24 hour Urine | LOINC | TRUE | mg/(24.h) | 0.915 | 420,040 |
| 3039921 | Calcium [Moles/time] in 1 hour Urine | LOINC | TRUE | mmol/(24.h) | 0.914 | 0 |
| 3017768 | Volume [Flow] of 24 hour Urine | LOINC | TRUE | L/(24.h) | 0.914 | 200,510 |
| 3019738 | Magnesium [Mass/volume] in Urine | LOINC | TRUE | mg/L | 0.912 | 198,810 |
| 40760458 | Chloride [Moles/volume] in 12 hour Urine | LOINC | TRUE | mmol/L | 0.912 | 0 |
| 44816594 | Magnesium [Moles/volume] in 12 hour Urine | LOINC | TRUE | mmol/L | 0.911 | 0 |
| 3028506 | Copper [Mass/volume] in Urine | LOINC | TRUE | ug/L | 0.909 | 10,190 |
| 3021197 | Magnesium Ionized [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.908 | 249,540 |
| 3009964 | Vanillylmandelate [Moles/volume] in Urine | LOINC | TRUE | umol/L | 0.908 | 0 |
| 3039719 | Homovanillate [Mass/volume] in 24 hour Urine | LOINC | TRUE | mg/L | 0.906 | 0 |
| 3004454 | Aluminum [Mass/volume] in Urine | LOINC | TRUE | ug/L | 0.906 | 0 |
| 3023016 | Homovanillate [Moles/volume] in Urine | LOINC | TRUE | umol/L | 0.905 | 29,780 |
| 3026941 | Chloride [Moles/time] in 24 hour Stool | LOINC | TRUE | mmol/(24.h) | 0.905 | 0 |
| 40760459 | Chloride [Moles/volume] in 2 hour Urine | LOINC | TRUE | mmol/L | 0.899 | 0 |
| 3015367 | Cobalt [Mass/volume] in 24 hour Urine | LOINC | TRUE | ug/L | 0.897 | 0 |
| 3036347 | Cobalt [Moles/time] in 24 hour Urine | LOINC | TRUE | nmol/(24.h) | 0.896 | 0 |
| 3004849 | Copper [Mass/volume] in 24 hour Urine | LOINC | TRUE | ug/L | 0.894 | 3,370 |
| 645657 | Cobalt [Measurement] in Urine | LOINC | FALSE |  | 0.894 | 0 |
| 3006661 | Calcium [Mass/volume] in Urine | LOINC | TRUE | mg/L | 0.893 | 227,120 |
| 3007755 | Magnesium [Moles/time] in 24 hour Stool | LOINC | TRUE | mmol/(24.h) | 0.891 | 0 |
| 648268 | Vanillylmandelate [Measurement] in Urine | LOINC | FALSE |  | 0.888 | 0 |
| 3006828 | Magnesium [Mass/volume] in 24 hour Urine | LOINC | TRUE | mg/L | 0.887 | 11,350 |
| 40769425 | Vanillylmandelate/Body weight [Moles/kg/time] in 24 hour Urine | LOINC | TRUE | umol/(24.h)/kg | 0.886 | 0 |
| 3017730 | Calcium [Mass/volume] in 24 hour Urine | LOINC | TRUE | mg/L | 0.886 | 117,290 |
| 42869545 | Calcium [Moles/volume] in Urine collected for unspecified duration | LOINC | TRUE | mmol/L | 0.882 | 0 |
| 3033836 | Magnesium [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.882 | 312,000 |
| 3004741 | Calcium [Moles/time] in 2 hour Urine --12 hours fasting | LOINC | TRUE | mmol/(24.h) | 0.879 | 0 |
| 3036649 | Aluminum [Moles/time] in 24 hour Urine | LOINC | TRUE | nmol/(24.h) | 0.879 | 0 |
| 40760482 | Magnesium [Mass/time] in 12 hour Urine | LOINC | TRUE | mg/(24.h) | 0.878 | 0 |
| 37169906 | Magnesium molar concentration in 24 hr urine | SNOMED | TRUE |  | 0.877 | 0 |
| 40758958 | Chloride [Moles/volume] in 24 hour Stool | LOINC | TRUE | mmol/L | 0.874 | 0 |
| 37169561 | Cobalt molar concentration in urine | SNOMED | TRUE |  | 0.874 | 0 |
| 3025848 | Cobalt [Moles/volume] in Blood | LOINC | TRUE | umol/L | 0.873 | 0 |
| 648684 | Copper [Measurement] in Urine | LOINC | FALSE |  | 0.871 | 0 |
| 648483 | Homovanillate [Measurement] in Urine | LOINC | FALSE |  | 0.869 | 0 |
| 37164053 | Calcium molar concentration in 24 hr urine | SNOMED | TRUE |  | 0.868 | 0 |
| 3035870 | Volume of 24 hour Specimen | LOINC | TRUE | mL | 0.868 | 18,700 |
| 3011226 | Vanillylmandelate/Creatinine [Molar ratio] in 24 hour Urine | LOINC | TRUE | /10*3 | 0.867 | 0 |
| 3017835 | Volume of 4 hour Urine | LOINC | TRUE | mL | 0.866 | 0 |
| 3037311 | Chloride [Moles/volume] in Urine collected for unspecified duration | LOINC | TRUE | mmol/L | 0.866 | 0 |
| 3008429 | Aluminum [Mass/volume] in 24 hour Urine | LOINC | TRUE | ug/L | 0.865 | 0 |
| 21494503 | Aluminum [Moles/volume] in Body fluid | LOINC | TRUE | umol/L | 0.865 | 0 |
| 40768058 | Magnesium [Moles/volume] corrected for albumin in Serum or Plasma | LOINC | TRUE | mmol/L | 0.862 | 0 |
| 37169314 | Copper molar concentration in 24 hr urine | SNOMED | TRUE |  | 0.862 | 0 |
| 37169610 | Magnesium molar concentration in urine | SNOMED | TRUE |  | 0.862 | 0 |
| 3043842 | Homovanillate panel - 24 hour Urine | LOINC | TRUE |  | 0.861 | 0 |
| 3009024 | Chloride [Moles/volume] in Specimen | LOINC | TRUE | mmol/L | 0.860 | 34,820 |
| 3019414 | Vanillylmandelate [Mass/volume] in Urine | LOINC | TRUE | mg/L | 0.860 | 21,290 |
| 3017170 | Calcium [Mass/time] in 12 hour Urine | LOINC | TRUE | mg/(24.h) | 0.860 | 0 |
| 3009562 | Homovanillate/Creatinine [Molar ratio] in 24 hour Urine | LOINC | TRUE | /10*3 | 0.859 | 0 |
| 3026434 | Volume of 12 hour Urine | LOINC | TRUE | mL | 0.859 | 0 |
| 42528608 | Aluminum [Moles/volume] in Blood | LOINC | TRUE | nmol/L | 0.859 | 0 |
| 36660507 | Chloride [Moles/volume] in Urine from Fetus | LOINC | TRUE | mmol/L | 0.857 | 0 |
| 3027356 | Cobalt [Mass/time] in 24 hour Urine | LOINC | TRUE | ug/(24.h) | 0.857 | 6,030 |
| 3005389 | Copper [Moles/volume] in Specimen | LOINC | TRUE | umol/L | 0.856 | 0 |
| 646694 | Magnesium [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.853 | 0 |
| 3015126 | Vanillylmandelate/Creatinine [Mass Ratio] in 24 hour Urine | LOINC | TRUE | /10*3 | 0.852 | 1,470 |
| 3025665 | Magnesium [Moles/volume] in Specimen | LOINC | TRUE | mmol/L | 0.852 | 7,170 |
| 3021311 | Cobalt [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.849 | 0 |
| 3013949 | Homovanillate [Mass/volume] in Urine | LOINC | TRUE | mg/L | 0.849 | 5,030 |
| 3019241 | Homovanillate [Presence] in Urine | LOINC | TRUE |  | 0.848 | 0 |
| 3001260 | Chloride [Moles/volume] in Stool | LOINC | TRUE | mmol/L | 0.847 | 11,010 |
| 37161182 | Copper molar concentration in urine | SNOMED | TRUE |  | 0.847 | 0 |
| 3048718 | Copper [Moles/volume] in Body fluid | LOINC | TRUE | umol/L | 0.846 | 0 |
| 3051339 | Copper [Moles/volume] in Blood | LOINC | TRUE | umol/L | 0.844 | 0 |
| 648856 | Aluminum [Measurement] in Urine | LOINC | FALSE |  | 0.844 | 0 |
| 3042811 | Magnesium Ionized [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.844 | 2,808,100 |
| 3008034 | Magnesium [Moles/volume] in Stool | LOINC | TRUE | mmol/L | 0.843 | 0 |
| 3013806 | Calcium [Moles/volume] in Specimen | LOINC | TRUE | mmol/L | 0.843 | 30,270 |
| 3042353 | Volume of 72 hour Urine | LOINC | TRUE | mL | 0.842 | 0 |
| 3017058 | Calcium [Moles/volume] in Stool | LOINC | TRUE | mmol/L | 0.841 | 0 |
| 3022345 | Volume of 8 hour Urine | LOINC | TRUE | mL | 0.837 | 0 |
| 40759058 | Magnesium [Moles/volume] in Serum or Plasma --post dialysis | LOINC | TRUE | mmol/L | 0.836 | 0 |
| 3000578 | Aluminum [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.833 | 1,020 |
| 3009090 | Calcium [Moles/volume] in Urine --2nd specimen post XXX challenge | LOINC | TRUE | mmol/L | 0.831 | 0 |
| 21491387 | Aluminum [Moles/volume] in Water | LOINC | TRUE | nmol/L | 0.829 | 0 |
| 3015711 | Magnesium [Moles/volume] in Body fluid | LOINC | TRUE | mmol/L | 0.828 | 18,910 |
| 3020381 | Volume of 2 hour Urine | LOINC | TRUE | mL | 0.824 | 0 |
| 3014553 | Volume of 10 hour Urine | LOINC | TRUE | mL | 0.821 | 0 |
| 3035140 | Volume of 24 hour Stool | LOINC | TRUE | mL | 0.821 | 0 |
| 3039936 | Copper/Creatinine [Molar ratio] in 24 hour Urine | LOINC | TRUE | /10*6 | 0.820 | 0 |
| 4237633 | 24 hour urine measurement | SNOMED | TRUE |  | 0.774 | 0 |
| 21492887 | Urine collection associated observations panel - 24 hour Urine | LOINC | TRUE |  | 0.774 | 0 |
| 3004775 | Volume in Urine collected for unspecified duration | LOINC | TRUE | mL | 0.758 | 540,620 |
| 4150339 | 24 hour urine sample volume measurement | SNOMED | TRUE |  | 0.714 | 23,290 |
| 3008071 | Urine output 24 hour | LOINC | TRUE |  | 0.709 | 0 |
| 3016750 | Collection duration of Urine | LOINC | TRUE | h | 0.708 | 1,005,460 |
| 3015749 | Type of Urine collection method | LOINC | TRUE |  | 0.704 | 153,390 |
| 4164903 | Microalbuminuria measurement, 24-hour collection, urine | SNOMED | TRUE |  | 0.701 | 0 |
| 4191836 | 24 hour urine output | SNOMED | TRUE |  | 0.692 | 0 |
| 3017817 | Protein [Mass] in Urine collected for unspecified duration | LOINC | TRUE | g | 0.673 | 7,700 |
| 3037052 | Creatinine [Mass/volume] in Urine collected for unspecified duration | LOINC | TRUE | mg/L | 0.667 | 299,840 |
| 3015872 | Creatinine [Molar amount] in Urine collected for unspecified duration | LOINC | TRUE | mmol | 0.662 | 4,320 |
| 3035511 | Protein [Mass/volume] in Urine collected for unspecified duration | LOINC | TRUE | mg/L | 0.661 | 154,850 |
| 4065542 | Measurement of urine volume over 6 hours | SNOMED | TRUE |  | 0.657 | 0 |
| 3024240 | Urea [Molar amount] in Urine collected for unspecified duration | LOINC | TRUE | mmol | 0.656 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 942 | cu-vm | ml | ml | 2756 | 1051 | 77% | name+unit+values | 0.07 | [297, 375, 450, 524, 604, 682, 783, 909, 1100] |  | N[461] |  | Collected urine |  | Collection duration of Urine |
| 943 | cu-vm |  |  | 828 | 599 | 23% | name+values | 11.47 | [282, 375, 448, 517, 596, 673, 789, 938, 1165] |  | N[710] |  | Collected urine |  | Collection duration of Urine |
| 944 | du-ca | mmol | mmol/24h | 14429 | 8046 | 88% | name+unit+values | 0.08 | [1.77, 2.76, 3.64, 4.5, 5.4, 6.31, 7.4, 8.7, 10.71] | AF[1.38,6.74] AM[1.4,6.89] MF[1.29,6.36] | N[1703];A[4628];L[210];H[1334] | dU-Kalsium | 24-hour urine |  | Calcium [Moles/time] in 24 hour Urine |
| 945 | du-ca | mmol/24h | mmol/24h | 208 | 156 | 1% | name+unit+values | 0 | [1.72, 2.94, 3.61, 4.41, 5.44, 6.5, 7.7, 9.1, 10.8] | AF[2.5,7.52] | N[17];A[46];L[14];H[34] | dU-Kalsium | 24-hour urine |  | Calcium [Moles/time] in 24 hour Urine |
| 946 | du-ca |  |  | 1843 | 1309 | 11% | name | 100 |  | AF[1.29,6.05] AM[1.3,6.26] | N[24];A[184];L[25] | dU-Kalsium | 24-hour urine |  | Calcium [Moles/time] in 24 hour Urine |
| 947 | du-cl |  |  | 99 | 86 | 19% | name | 44.44 |  | AF[100.45,242.73] AM[102.5,222.5] | N[8];A[32];H[6] | dU-Kloridi | 24-hour urine | Clearance | Chloride [Moles/time] in 24 hour Urine |
| 948 | du-cu | umol/24h | umol/24h | 133 | 107 | 34% | name+unit+values | 0.75 | [0.13, 0.16, 0.18, 0.21, 0.27, 0.34, 0.64, 3.09, 8.91] |  | N[13];A[37] | dU-Kupari | 24-hour urine |  | Copper [Moles/time] in 24 hour Urine |
| 949 | du-cu |  |  | 167 | 133 | 42% | name | 90.42 |  |  | N[21] | dU-Kupari | 24-hour urine |  | Copper [Moles/time] in 24 hour Urine |
| 950 | du-hva |  |  | 21 | 19 | 46% | name | 14.29 |  |  |  | dU-Homovanillinaatti | 24-hour urine |  | Homovanillate [Moles/time] in 24 hour Urine |
| 951 | du-mg |  |  | 165 | 139 | 21% | name | 72.12 |  | AF[0.6,12] | N[7];A[8] | dU-Magnesium | 24-hour urine |  | Magnesium [Moles/time] in 24 hour Urine |
| 952 | du-moma | umol/24h | umol/24h | 23 | 22 | 14% | name+unit | 17.39 |  |  |  | dU-Metoksihydroksimandelaatti | 24-hour urine |  | Vanillylmandelate [Moles/time] in 24 hour Urine |
| 953 | du-moma |  |  | 64 | 57 | 39% | name | 20.31 |  | AF[10,40] | A[6] | dU-Metoksihydroksimandelaatti | 24-hour urine |  | Vanillylmandelate [Moles/time] in 24 hour Urine |
| 954 | du-vm | ml | ml | 866 | 478 | 92% | name+unit+values | 0 | [1036, 1280, 1530, 1739, 1930, 2161, 2399, 2690, 3031] |  | N[62] |  | 24-hour urine |  | Collection duration of 24 hour Urine |
| 955 | du-vm |  |  | 72 | 62 | 8% | name | 55.56 |  |  | N[32] |  | 24-hour urine |  | Collection duration of 24 hour Urine |
| 956 | du-vmml | ml | ml | 261 | 132 | 78% | name+unit+values | 0.38 | [710, 1100, 1450, 1650, 1850, 2100, 2350, 2600, 2900] |  | N[65] |  | 24-hour urine |  | Volume of 24 hour Urine |
| 957 | du-vmml |  |  | 74 | 61 | 22% | name | 8.11 |  |  |  |  | 24-hour urine |  | Volume of 24 hour Urine |
| 958 | p-mg | mmol/l | mmol/l | 278449 | 73965 | 99% | name+unit+values | 0.03 | [0.64, 0.7, 0.74, 0.77, 0.8, 0.83, 0.86, 0.89, 0.94] | AF[0.71,0.96] AM[0.71,0.95] MF[0.7,0.99] MM[0.7,0.99] | N[56509];A[53948];L[21250];LL[231];H[8795];HH[36] | P -Magnesium | Plasma |  | Magnesium [Moles/volume] in Serum or Plasma |
| 959 | p-mg |  |  | 2373 | 1508 | 1% | name | 100 |  | AF[0.71,0.94] AM[0.71,0.94] MF[0.71,0.94] MM[0.71,0.94] | N[24];A[442];L[12];LL[35] | P -Magnesium | Plasma |  | Magnesium [Moles/volume] in Serum or Plasma |
| 960 | s-mg | mmol/l | mmol/l | 7304 | 5834 | 100% | name+unit+values | 0 | [0.77, 0.8, 0.83, 0.85, 0.86, 0.88, 0.9, 0.92, 0.95] | AF[0.71,0.94] AM[0.71,0.94] MF[0.71,0.94] | N[3288];A[209];L[152];H[642] | S -Magnesium | Serum |  | Magnesium [Moles/volume] in Serum or Plasma |
| 961 | s-mg |  |  | 25 | 24 | 0% | name | 100 |  |  |  | S -Magnesium | Serum |  | Magnesium [Moles/volume] in Serum or Plasma |
| 962 | u-al | umol/l | umol/l | 87 | 68 | 47% | name+unit+values | 3.45 | [0.1, 0.12, 0.2, 0.2, 0.28, 0.35, 0.43, 0.7, 1.7] | AM[0,0.52] | N[34] | U -Alumiini | Urine |  | Aluminum [Moles/volume] in Urine |
| 963 | u-ca | mmol/l | mmol/l | 2229 | 1048 | 92% | name+unit+values | 0 | [0.73, 1.19, 1.6, 2.01, 2.51, 3.08, 3.8, 4.68, 6.41] |  | N[312] | U -Kalsium | Urine |  | Calcium [Moles/volume] in Urine |
| 964 | u-ca |  |  | 188 | 154 | 8% | name+values | 66.49 | [1.03, 1.34, 1.77, 1.9, 2.02, 2.25, 2.9, 4.11, 5] |  | N[15] | U -Kalsium | Urine |  | Calcium [Moles/volume] in Urine |
| 965 | u-cl | mmol/l | mmol/l | 211 | 131 | 86% | name+unit+values | 1.42 | [30, 50, 63, 74, 86, 96, 113, 132, 174] |  | N[36] | U -Kloridi | Urine | Clearance | Chloride [Moles/volume] in Urine |
| 966 | u-cl |  |  | 35 | 22 | 14% | name | 74.29 |  |  |  | U -Kloridi | Urine | Clearance | Chloride [Moles/volume] in Urine |
| 967 | u-co | nmol/l | nmol/l | 205 | 79 | 66% | name+unit+values | 2.44 | [4, 6, 9, 16, 24, 37, 57, 91, 164] | AM[0,25] | N[21];H[58] | U -Koboltti | Urine |  | Cobalt [Moles/volume] in Urine |
| 968 | u-co |  |  | 74 | 52 | 24% | name | 100 |  |  | N[8] | U -Koboltti | Urine |  | Cobalt [Moles/volume] in Urine |
| 969 | u-cu | umol/l | umol/l | 43 | 40 | 52% | name+unit | 2.33 |  |  |  | U -Kupari | Urine |  | Copper [Moles/volume] in Urine |
| 970 | u-cu |  |  | 40 | 38 | 48% | name | 85 |  |  |  | U -Kupari | Urine |  | Copper [Moles/volume] in Urine |
| 971 | u-mg | mmol/l | mmol/l | 138 | 110 | 84% | name+unit+values | 0.72 | [0.82, 1.31, 1.62, 2, 2.29, 2.97, 3.57, 4.3, 6.38] |  | N[19] | U -Magnesium | Urine |  | Magnesium [Moles/volume] in Urine |
| 972 | u-mg |  |  | 27 | 26 | 16% | name | 37.04 |  |  |  | U -Magnesium | Urine |  | Magnesium [Moles/volume] in Urine |

