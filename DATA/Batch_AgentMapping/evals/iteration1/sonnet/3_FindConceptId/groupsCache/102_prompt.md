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
Here is group 102.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3023006 | Beef IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 162,720 |
| 3015076 | Soybean IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 493,640 |
| 3017415 | Bell Pepper IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 2,310 |
| 3025296 | Carrot IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 43,460 |
| 3011897 | Casein IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 41,530 |
| 3023430 | Cat dander IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 487,440 |
| 3014133 | Dog dander IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 483,290 |
| 3010422 | Chicken meat IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 63,750 |
| 3014599 | Egg white IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 414,710 |
| 3003633 | Ovomucoid IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 23,010 |
| 3027859 | Formaldehyde IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 4,040 |
| 3017894 | Mustard IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 11,200 |
| 3006840 | Garlic IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 63,860 |
| 3035153 | Lemon IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 11,760 |
| 3008401 | Mugwort IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 184,260 |
| 3018001 | Oat IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 64,180 |
| 3025966 | Peach IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 144,700 |
| 3027020 | Pear IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 15,300 |
| 3017497 | Pine Nut IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 20,430 |
| 3005333 | Pork IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 156,800 |
| 3009883 | Potato IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 67,840 |
| 3020934 | Sesame Seed IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 237,500 |
| 3016848 | Dog dander IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.971 | 0 |
| 3003557 | Cat dander IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.970 | 90,660 |
| 3037515 | Green Pepper IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.968 | 7,700 |
| 3000936 | Kiwifruit IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.968 | 29,570 |
| 3033827 | Mugwort IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.963 | 0 |
| 3017949 | Bell Pepper IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.962 | 0 |
| 3009766 | Sesame Seed IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.954 | 0 |
| 646444 | Mugwort IgE Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.952 | 0 |
| 645327 | Beef IgE Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.950 | 0 |
| 647896 | Sesame Seed IgE Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.950 | 0 |
| 3013227 | Oat IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.949 | 0 |
| 3005272 | Casein IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.949 | 0 |
| 3007579 | Soybean dust IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.948 | 0 |
| 40759832 | Dog dander+Dog epithelium IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.948 | 0 |
| 645200 | Peach IgE Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.948 | 0 |
| 645796 | Potato IgE Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.947 | 0 |
| 3034097 | Oat+Barley IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.946 | 0 |
| 645507 | Oat IgE Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.946 | 0 |
| 3021612 | Potato IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.946 | 0 |
| 3020114 | Formaldehyde IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.945 | 0 |
| 646924 | Garlic IgE Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.945 | 0 |
| 3006118 | Egg white IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.945 | 2,500 |
| 649179 | Soybean IgE Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.944 | 0 |
| 3035728 | Oat pollen IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.944 | 10,160 |
| 3017242 | Casein IgA Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.944 | 0 |
| 3003432 | Oat smut IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.944 | 0 |
| 648462 | Carrot IgE Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.944 | 0 |
| 3019043 | Carrot IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.944 | 0 |
| 3022799 | Garlic IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.943 | 0 |
| 648161 | Pork IgE Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.941 | 0 |
| 3016979 | Mustard IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.941 | 0 |
| 3036271 | Casein IgG4 Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.940 | 0 |
| 3018352 | Whole Egg IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.940 | 112,440 |
| 3011829 | Common Millet IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.939 | 0 |
| 649525 | Chicken meat IgE Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.938 | 0 |
| 648297 | Pear IgE Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.936 | 0 |
| 40765809 | Dog dander IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.932 | 0 |
| 3025327 | Soybean IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.930 | 1,000 |
| 40765808 | Cat dander IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.930 | 0 |
| 3028519 | Lemon IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.930 | 0 |
| 3015123 | Egg yolk IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.928 | 46,600 |
| 3013797 | California Mugwort IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.927 | 0 |
| 3024490 | Pork IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.926 | 0 |
| 40759331 | Cat dander IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.925 | 0 |
| 3020886 | Egg white IgG4 Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.924 | 0 |
| 3038020 | Peach IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.923 | 0 |
| 40759369 | Dog dander IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.923 | 0 |
| 647802 | Chicken egg white IgE Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.923 | 0 |
| 3003632 | Red Pepper IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.921 | 0 |
| 3035514 | Cat dander IgE Ab/IgE total in Serum | LOINC | TRUE | % | 0.920 | 0 |
| 1616397 | Ovomucoid IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.920 | 0 |
| 40765940 | Mugwort IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.920 | 0 |
| 3040902 | Mugwort IgE Ab/IgE total in Serum | LOINC | TRUE | % | 0.919 | 0 |
| 3013102 | Wild Oats IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.918 | 0 |
| 649359 | Pine Nut IgG Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.916 | 0 |
| 3020874 | Milk IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.916 | 229,430 |
| 647710 | Kiwi (Actinidia deliciosa) IgE Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.916 | 0 |
| 40764091 | Pine Nut IgE Ab/IgE total in Serum | LOINC | TRUE | % | 0.916 | 0 |
| 40764094 | Dog dander IgE Ab/IgE total in Serum | LOINC | TRUE | % | 0.915 | 0 |
| 3006013 | Black Pepper IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.915 | 10,140 |
| 3038430 | Chicken IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.915 | 7,090 |
| 648374 | Sesame Seed IgG Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.915 | 0 |
| 3014170 | Green Pepper IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.914 | 0 |
| 40763972 | Garlic IgE Ab/IgE total in Serum | LOINC | TRUE | % | 0.913 | 0 |
| 40759446 | Mugwort IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.913 | 0 |
| 3041927 | Chicken meat IgE Ab/IgE total in Serum | LOINC | TRUE | % | 0.911 | 0 |
| 3035253 | Carrot IgE Ab/IgE total in Serum | LOINC | TRUE | % | 0.911 | 0 |
| 3000998 | Ovalbumin IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.911 | 21,300 |
| 646195 | Mustard seed IgE Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.911 | 0 |
| 3008901 | Turkey meat IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.910 | 13,030 |
| 3001916 | Formaldehyde IgM Ab [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[arb'U]/L | 0.909 | 0 |
| 3046343 | Peach IgE Ab/IgE total in Serum | LOINC | TRUE | % | 0.908 | 0 |
| 40763457 | Sesame Seed IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.908 | 1,460 |
| 648846 | Oat IgG Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.908 | 0 |
| 40768471 | Mugwort native (nArt v) 3 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.908 | 0 |
| 3009578 | Black Bean IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.907 | 0 |
| 3027319 | Pine IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.906 | 0 |
| 645377 | Casein IgG Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.906 | 0 |
| 40764074 | Sesame Seed IgE Ab/IgE total in Serum | LOINC | TRUE | % | 0.906 | 0 |
| 40764092 | Beef IgE Ab/IgE total in Serum | LOINC | TRUE | % | 0.906 | 0 |
| 40769114 | Carrot recombinant (rDau c) 1 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.904 | 0 |
| 3001488 | Cow milk IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.904 | 280,480 |
| 21492476 | Cat dander native (nFel d) 1 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.903 | 1,600 |
| 3002538 | Oyster IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.903 | 36,660 |
| 648042 | Garlic IgG Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.903 | 0 |
| 3014124 | Kiwifruit IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.902 | 0 |
| 3014935 | Beef IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.902 | 0 |
| 3037032 | Potato IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.902 | 4,360 |
| 648327 | Potato IgG Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.901 | 0 |
| 3023867 | Veal IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.901 | 0 |
| 40759327 | Carrot IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.901 | 0 |
| 646766 | Carrot IgG Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.900 | 0 |
| 646185 | Egg white IgG Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.900 | 0 |
| 40759550 | Potato IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.900 | 0 |
| 40763429 | Garlic IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.900 | 1,140 |
| 40763987 | Oat IgE Ab/IgE total in Serum | LOINC | TRUE | % | 0.899 | 0 |
| 40764032 | Soybean IgE Ab/IgE total in Serum | LOINC | TRUE | % | 0.899 | 0 |
| 40764002 | Casein IgE Ab/IgE total in Serum | LOINC | TRUE | % | 0.899 | 0 |
| 40759507 | Sesame Seed IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.898 | 0 |
| 3029844 | Mustard IgE Ab/IgE total in Serum | LOINC | TRUE | % | 0.898 | 0 |
| 3019229 | Porcine Gelatin IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.897 | 0 |
| 3025365 | Pea IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.897 | 27,550 |
| 40763415 | Carrot IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.896 | 0 |
| 3005904 | Sweet potato IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.896 | 6,200 |
| 3016500 | Fruit IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.896 | 0 |
| 3003888 | Timothy IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.896 | 340,140 |
| 40768460 | Soybean native (nGly m) 6 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.895 | 0 |
| 21492310 | Peach natural (nPru p) 3 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.894 | 0 |
| 37170334 | Timothy grass pollen specific IgE antibody arbitrary concentration in serum | SNOMED | TRUE |  | 0.893 | 0 |
| 40764068 | Pear IgE Ab/IgE total in Serum | LOINC | TRUE | % | 0.893 | 0 |
| 40766188 | Mugwort native (nArt v) 1 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.892 | 0 |
| 43533744 | Soybean native (nGly m) 5 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.892 | 0 |
| 3012199 | Lime IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.892 | 7,760 |
| 3027999 | Pepper tree IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.892 | 14,920 |
| 3022559 | Bovine Gelatin IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.891 | 0 |
| 3021889 | Green Bean IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.891 | 14,090 |
| 3017166 | Chili Pepper IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.890 | 6,990 |
| 3005111 | Jalepeno Pepper IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.890 | 0 |
| 3038357 | Casein IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.889 | 12,210 |
| 3019999 | Cat serum albumin IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.889 | 1,620 |
| 40764108 | Pork IgE Ab/IgE total in Serum | LOINC | TRUE | % | 0.889 | 0 |
| 40759386 | Garlic IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.889 | 0 |
| 3015075 | Pear IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.889 | 0 |
| 646974 | Lemon IgG Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.888 | 0 |
| 3013292 | Chicken feather IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.888 | 16,030 |
| 40763439 | Mustard IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.887 | 0 |
| 37171033 | Kiwi fruit specific IgE antibody arbitrary concentration in serum | SNOMED | TRUE |  | 0.887 | 0 |
| 37170423 | Pine nut specific IgE antibody arbitrary concentration in serum | SNOMED | TRUE |  | 0.886 | 0 |
| 3018411 | Mung Bean IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.886 | 0 |
| 3046124 | Kiwifruit IgE Ab/IgE total in Serum | LOINC | TRUE | % | 0.886 | 0 |
| 3018469 | Dog Fennel IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.886 | 38,270 |
| 40759328 | Casein IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.886 | 1,140 |
| 3007519 | White Pepper IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.886 | 0 |
| 648488 | Peach IgG Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.886 | 0 |
| 36032051 | Lemon grass IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.886 | 0 |
| 649237 | Dog IgE Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.886 | 0 |
| 3008136 | Dog epithelium IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.886 | 97,180 |
| 40762482 | Peach recombinant (rPru p) 3 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.884 | 0 |
| 40764007 | Lemon IgE Ab/IgE total in Serum | LOINC | TRUE | % | 0.884 | 0 |
| 3035623 | Beet IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.883 | 0 |
| 40761870 | Peach recombinant (rPru p) 1 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.883 | 0 |
| 3006130 | Red Beet IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.883 | 2,700 |
| 3035654 | Conalbumin IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.882 | 0 |
| 3014392 | Foxtail Millet IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.881 | 0 |
| 3021661 | Pineapple IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.881 | 28,880 |
| 36032290 | Stone pine IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.881 | 0 |
| 37170336 | Chicken meat specific IgE antibody arbitrary concentration in serum | SNOMED | TRUE |  | 0.881 | 0 |
| 40761869 | Peach recombinant (rPru p) 4 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.880 | 0 |
| 3020341 | Common Millet IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.879 | 0 |
| 40759563 | Pork IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.878 | 0 |
| 40759419 | Kiwifruit IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.878 | 0 |
| 37170500 | Cat dander specific IgE antibody arbitrary concentration in serum | SNOMED | TRUE |  | 0.877 | 0 |
| 3027165 | Pistachio IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.876 | 58,800 |
| 1761698 | Sesamum indicum 1 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.U/L | 0.876 | 0 |
| 1616396 | Wild garlic (Allium ursinum) IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.875 | 0 |
| 646996 | Pork IgG Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.875 | 0 |
| 3028043 | Goose meat IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.873 | 0 |
| 3000279 | Paper IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.873 | 0 |
| 3001839 | Horseradish IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.873 | 247,580 |
| 645661 | Chicken meat IgG Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.872 | 0 |
| 37170412 | Carrot specific IgE antibody arbitrary concentration in serum | SNOMED | TRUE |  | 0.872 | 0 |
| 3018050 | Australian pine IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.871 | 64,450 |
| 40759449 | Mustard IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.871 | 0 |
| 3011492 | Wormwood IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.870 | 26,820 |
| 3002636 | Chicken serum proteins IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.870 | 2,210 |
| 3018314 | Swine epithelium IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.870 | 0 |
| 3035222 | Pork IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.869 | 2,980 |
| 3018487 | Sunflower Seed IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.868 | 9,840 |
| 37170658 | Potato specific IgE antibody arbitrary concentration in serum | SNOMED | TRUE |  | 0.867 | 0 |
| 40765825 | Kiwifruit IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.867 | 0 |
| 3003061 | Caraway IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.867 | 0 |
| 645877 | Kiwi (Actinidia deliciosa) IgG Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.866 | 0 |
| 3013902 | Perch IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.866 | 2,340 |
| 3027908 | Berry IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.865 | 0 |
| 37171136 | Formaldehyde specific IgE antibody arbitrary concentration in serum | SNOMED | TRUE |  | 0.864 | 0 |
| 648788 | White mustard IgG Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.864 | 0 |
| 40763436 | Lemon IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.863 | 0 |
| 3007456 | Orange IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.863 | 59,940 |
| 37170523 | Mustard specific IgE antibody arbitrary concentration in serum | SNOMED | TRUE |  | 0.862 | 0 |
| 3036545 | Malt IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.860 | 264,030 |
| 40768484 | Kiwi native (nAct d) 2 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.859 | 0 |
| 3001151 | Sole IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.859 | 2,350 |
| 3008662 | Pear Pollen IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.859 | 0 |
| 37170436 | Garlic specific IgE antibody arbitrary concentration in serum | SNOMED | TRUE |  | 0.859 | 0 |
| 3000442 | Sweet potato IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.857 | 0 |
| 3024218 | Fig IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.855 | 0 |
| 645764 | Timothy IgE Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.854 | 0 |
| 3012494 | Peanut IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.854 | 541,180 |
| 3023235 | Rice IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.853 | 64,040 |
| 3045395 | Glutaraldehyde IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.849 | 0 |
| 3013765 | Hay IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.849 | 0 |
| 3004977 | Onion IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.843 | 20,470 |
| 3044591 | Timothy recombinant (rPhl p) 12 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.837 | 0 |
| 3001389 | Timothy recombinant (rPhl p) 1 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.836 | 0 |
| 4213300 | Timothy grass specific IgE antibody measurement | SNOMED | TRUE |  | 0.836 | 0 |
| 3007438 | Timothy recombinant (rPhl p) 11 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.835 | 0 |
| 3007518 | Tomato IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.835 | 78,570 |
| 3019708 | Timothy recombinant (rPhl p) 2 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.830 | 0 |
| 3044598 | Timothy recombinant (rPhl p) 1 + 5b IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.829 | 0 |
| 3035102 | Timothy recombinant (rPhl p) 5 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.828 | 0 |
| 3028005 | Isocyanate IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.826 | 0 |
| 3016175 | Maleic anhydride IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.815 | 0 |
| 3966263 | Formaldehyde IgE Ab [Presence] in Serum by Radioallergosorbent test (RAST) | LOINC | TRUE |  | 0.814 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2812 | s-aukusie | u/ml | u/ml | 25 | 25 | 100% | name+unit | 0 |  |  | N[8] |  | Serum |  | Mugwort IgE Ab [Units/volume] in Serum |
| 2813 | s-formale | u/ml | u/ml | 8 | 8 | 14% | name+unit | 25 |  |  |  | S -Formaldehydi (k80), IgE-vasta-aineet | Serum |  | Formaldehyde IgE Ab [Units/volume] in Serum |
| 2814 | s-formale |  |  | 50 | 49 | 86% | name | 100 |  |  |  | S -Formaldehydi (k80), IgE-vasta-aineet | Serum |  | Formaldehyde IgE Ab [Units/volume] in Serum |
| 2815 | s-hirssie | u/ml | u/ml | 13 | 13 | 100% | name+unit | 7.69 |  |  |  | S -Hirssi (f55), IgE-vasta-aineet | Serum |  | Millet IgE Ab [Units/volume] in Serum |
| 2816 | s-kanalie | u/ml | u/ml | 28 | 27 | 78% | name+unit | 0 |  |  | N[13] |  | Serum |  | Chicken meat IgE Ab [Units/volume] in Serum |
| 2817 | s-kanalie |  |  | 8 | 8 | 22% | name | 100 |  |  |  |  | Serum |  | Chicken meat IgE Ab [Units/volume] in Serum |
| 2818 | s-karmpue | u/ml | u/ml | 9 | 9 | 47% | name+unit | 11.11 |  |  |  |  | Serum |  | Pork IgE Ab [Units/volume] in Serum |
| 2819 | s-karmpue |  |  | 10 | 8 | 53% | name | 100 |  |  |  |  | Serum |  | Pork IgE Ab [Units/volume] in Serum |
| 2820 | s-kaseiie | u/ml | u/ml | 251 | 199 | 93% | name+unit+values | 0.8 | [0.01, 0.01, 0.02, 0.05, 0.14, 0.52, 1.2, 3.62, 23.4] |  | N[14];A[94];H[17] |  | Serum |  | Casein IgE Ab [Units/volume] in Serum |
| 2821 | s-kaseiie |  |  | 20 | 19 | 7% | name | 60 |  |  |  |  | Serum |  | Casein IgE Ab [Units/volume] in Serum |
| 2822 | s-kaurae | u/ml | u/ml | 166 | 166 | 50% | name+unit+values | 7.83 | [0.01, 0.02, 0.03, 0.03, 0.06, 0.11, 0.18, 0.3, 0.7] |  | N[40];A[12];H[12] | S -Kaurajauho (f7), IgE-vasta-aineet | Serum |  | Oat IgE Ab [Units/volume] in Serum |
| 2823 | s-kaurae |  |  | 169 | 160 | 50% | name | 94.67 |  |  | N[37] | S -Kaurajauho (f7), IgE-vasta-aineet | Serum |  | Oat IgE Ab [Units/volume] in Serum |
| 2824 | s-kaurjae | u/ml | u/ml | 84 | 82 | 63% | name+unit+values | 0 | [0.01, 0.02, 0.02, 0.03, 0.04, 0.05, 0.09, 0.27, 1.32] | AF[,0.35] | A[13] |  | Serum |  | Oat IgE Ab [Units/volume] in Serum |
| 2825 | s-kiivie | u/ml | u/ml | 107 | 106 | 74% | name+unit+values | 1.87 | [0, 0, 0.01, 0.02, 0.04, 0.08, 0.18, 0.45, 1] |  | N[39];A[13];H[12] | S -Kiivi (f84), IgE-vasta-aineet | Serum |  | Kiwi fruit IgE Ab [Units/volume] in Serum |
| 2826 | s-kiivie |  |  | 38 | 36 | 26% | name | 100 |  |  |  | S -Kiivi (f84), IgE-vasta-aineet | Serum |  | Kiwi fruit IgE Ab [Units/volume] in Serum |
| 2827 | s-kisshie | u/ml | u/ml | 4568 | 4215 | 51% | name+unit+values | 1.6 | [0, 0.02, 0.1, 0.24, 0.55, 1.19, 2.39, 5, 13.3] | AF[0,0.35] AM[0,0.35] MF[,0.35] MM[,0.35] | N[1305];A[779];H[1534] | S -Kissan hilse (e1), IgE-vasta-aineet | Serum |  | Cat dander IgE Ab [Units/volume] in Serum |
| 2828 | s-kisshie |  |  | 4310 | 4149 | 48% | name+values | 91.9 | [0, 0.09, 0.24, 0.48, 0.87, 1.75, 3.72, 6.87, 16.9] | AF[0,0.35] AM[0,0.35] MF[,0.35] MM[,0.35] | N[869];A[147];H[89] | S -Kissan hilse (e1), IgE-vasta-aineet | Serum |  | Cat dander IgE Ab [Units/volume] in Serum |
| 2829 | s-koirhie | u/ml | u/ml | 4550 | 4202 | 52% | name+unit+values | 1.56 | [0.02, 0.06, 0.12, 0.21, 0.37, 0.75, 1.54, 3.45, 8.9] | AF[0,0.35] AM[0,0.35] MF[,0.35] MM[,0.35] | N[1345];A[680];H[1452] | S- Koiran hilse (e5), IgE-vasta-aineet | Serum |  | Dog dander IgE Ab [Units/volume] in Serum |
| 2830 | s-koirhie |  |  | 4176 | 4026 | 48% | name+values | 91.38 | [0.02, 0.11, 0.21, 0.35, 0.57, 1.09, 1.95, 3.7, 8.42] | AF[0,0.35] AM[0,0.35] MF[,0.35] MM[,0.35] | N[791];A[143];H[75] | S- Koiran hilse (e5), IgE-vasta-aineet | Serum |  | Dog dander IgE Ab [Units/volume] in Serum |
| 2831 | s-munavae | u/ml | u/ml | 1217 | 985 | 32% | name+unit+values | 0.49 | [0.04, 0.12, 0.19, 0.29, 0.39, 0.57, 0.95, 2.19, 12.5] | AF[0,0.35] AM[0,0.35] MF[0,0.35] MM[,0.35] | N[206];A[281];H[328] | S -Munanvalkuainen (f1), IgE-vasta-aineet | Serum |  | Egg white IgE Ab [Units/volume] in Serum |
| 2832 | s-munavae |  |  | 2620 | 2551 | 68% | name+values | 96.34 | [0.09, 0.15, 0.25, 0.35, 0.42, 0.51, 0.7, 1.55, 3.14] | AF[0,0.35] AM[0,0.35] MF[0,0.35] MM[,0.35] | N[510];A[28];H[26] | S -Munanvalkuainen (f1), IgE-vasta-aineet | Serum |  | Egg white IgE Ab [Units/volume] in Serum |
| 2833 | s-naudlie | u/ml | u/ml | 24 | 22 | 100% | name+unit | 4.17 |  |  | N[11] | S -Naudanliha (f27), IgE-vasta-aineet | Serum |  | Beef IgE Ab [Units/volume] in Serum |
| 2834 | s-nkaseie | u/ml | u/ml | 206 | 157 | 64% | name+unit+values | 0.49 | [0.01, 0.02, 0.05, 0.15, 0.23, 0.49, 0.78, 3.92, 21] |  | N[103];A[8];H[80] | S -Kaseiini, natiivi (f78, nBos d 8), IgE vasta-aineet | Serum |  | Casein IgE Ab [Units/volume] in Serum |
| 2835 | s-nurnate | u/ml | u/ml | 85 | 83 | 78% | name+unit+values | 0 | [0.06, 0.4, 0.7, 1.71, 2.53, 5.04, 10.1, 16.1, 30] | AF[,0.35] | A[36];H[33] | S -Nurminatan siitepöly (g4), IgE-vasta-aineet | Serum |  | Timothy grass pollen IgE Ab [Units/volume] in Serum |
| 2836 | s-nurnate |  |  | 24 | 24 | 22% | name | 66.67 |  |  | A[6] | S -Nurminatan siitepöly (g4), IgE-vasta-aineet | Serum |  | Timothy grass pollen IgE Ab [Units/volume] in Serum |
| 2837 | s-ovomuke | u/ml | u/ml | 467 | 309 | 86% | name+unit+values | 0.21 | [0, 0.01, 0.05, 0.18, 0.48, 1.41, 3.39, 8.4, 34.5] |  | N[70];A[128];H[116] |  | Serum |  | Ovomucoid IgE Ab [Units/volume] in Serum |
| 2838 | s-ovomuke |  |  | 73 | 68 | 14% | name | 82.19 |  |  |  |  | Serum |  | Ovomucoid IgE Ab [Units/volume] in Serum |
| 2839 | s-paprike | u/ml | u/ml | 115 | 112 | 76% | name+unit+values | 1.74 | [0, 0, 0, 0.01, 0.01, 0.01, 0.01, 0.04, 0.15] |  | N[40] | S -Paprika (f218), IgE-vasta-aineet | Serum |  | Bell pepper IgE Ab [Units/volume] in Serum |
| 2840 | s-paprike |  |  | 36 | 32 | 24% | name | 100 |  |  | N[8] | S -Paprika (f218), IgE-vasta-aineet | Serum |  | Bell pepper IgE Ab [Units/volume] in Serum |
| 2841 | s-persike | u/ml | u/ml | 45 | 44 | 73% | name+unit | 2.22 |  |  | N[6];A[17] | S -Persikka (f95), IgE-vasta-aineet | Serum |  | Peach IgE Ab [Units/volume] in Serum |
| 2842 | s-persike |  |  | 17 | 16 | 27% | name | 100 |  |  |  | S -Persikka (f95), IgE-vasta-aineet | Serum |  | Peach IgE Ab [Units/volume] in Serum |
| 2843 | s-perunae | u/ml | u/ml | 51 | 49 | 69% | name+unit | 3.92 |  |  | N[13];A[7] | S -Peruna (f35), IgE-vasta-aineet | Serum |  | Potato IgE Ab [Units/volume] in Serum |
| 2844 | s-perunae |  |  | 23 | 23 | 31% | name | 100 |  |  |  | S -Peruna (f35), IgE-vasta-aineet | Serum |  | Potato IgE Ab [Units/volume] in Serum |
| 2845 | s-pinsiee | u/ml | u/ml | 31 | 29 | 74% | name+unit | 3.23 |  |  | N[18] |  | Serum |  | Pine nut IgE Ab [Units/volume] in Serum |
| 2846 | s-pinsiee |  |  | 11 | 9 | 26% | name | 100 |  |  |  |  | Serum |  | Pine nut IgE Ab [Units/volume] in Serum |
| 2847 | s-porkkae | u/ml | u/ml | 76 | 76 | 63% | name+unit+values | 5.26 | [0, 0, 0.01, 0.02, 0.03, 0.05, 0.14, 0.41, 1.48] | AF[0,0.35] | N[27];A[7];H[9] | S -Porkkana (f31), IgE-vasta-aineet | Serum |  | Carrot IgE Ab [Units/volume] in Serum |
| 2848 | s-porkkae |  |  | 45 | 43 | 37% | name | 100 |  |  |  | S -Porkkana (f31), IgE-vasta-aineet | Serum |  | Carrot IgE Ab [Units/volume] in Serum |
| 2849 | s-pääryne | u/ml | u/ml | 29 | 29 | 100% | name+unit | 0 |  |  | N[9] |  | Serum |  | Pear IgE Ab [Units/volume] in Serum |
| 2850 | s-seessie | u/ml | u/ml | 47 | 46 | 53% | name+unit | 4.26 |  |  | N[25];H[10] | S -Seesaminsiemen (f10), IgE-vasta-aineet | Serum |  | Sesame seed IgE Ab [Units/volume] in Serum |
| 2851 | s-seessie |  |  | 41 | 41 | 47% | name | 100 |  |  | N[12] | S -Seesaminsiemen (f10), IgE-vasta-aineet | Serum |  | Sesame seed IgE Ab [Units/volume] in Serum |
| 2852 | s-sinappe | u/ml | u/ml | 31 | 29 | 100% | name+unit | 6.45 |  |  | N[10];H[6] |  | Serum |  | Mustard IgE Ab [Units/volume] in Serum |
| 2853 | s-sitruue |  |  | 32 | 28 | 36% | name | 71.88 |  |  |  |  | Serum |  | Lemon IgE Ab [Units/volume] in Serum |
| 2854 | s-soijae | u/ml | u/ml | 320 | 296 | 50% | name+unit+values | 0 | [0.01, 0.01, 0.03, 0.05, 0.11, 0.18, 0.39, 0.86, 2.77] | AF[0,0.35] AM[,0.35] MF[0,0.35] MM[,0.35] | N[24];A[68];H[31] |  | Serum |  | Soybean IgE Ab [Units/volume] in Serum |
| 2855 | s-soijape | u/ml | u/ml | 596 | 555 | 20% | name+unit+values | 2.52 | [0.01, 0.04, 0.08, 0.12, 0.17, 0.26, 0.37, 0.65, 1.39] | AF[,0.35] AM[,0.35] MF[,0.35] MM[,0.35] | N[209];A[42];H[126] | S -Soijapapu (f14), IgE-vasta-aineet | Serum |  | Soybean IgE Ab [Units/volume] in Serum |
| 2856 | s-soijape |  |  | 2459 | 2386 | 80% | name | 98.33 |  | AF[0,0.35] AM[0,0.35] MF[,0.35] MM[,0.35] | N[491] | S -Soijapapu (f14), IgE-vasta-aineet | Serum |  | Soybean IgE Ab [Units/volume] in Serum |
| 2857 | s-valksie | u/ml | u/ml | 48 | 48 | 68% | name+unit | 2.08 |  |  | N[20] |  | Serum |  | Garlic IgE Ab [Units/volume] in Serum |
| 2858 | s-valksie |  |  | 23 | 19 | 32% | name | 100 |  |  |  |  | Serum |  | Garlic IgE Ab [Units/volume] in Serum |

