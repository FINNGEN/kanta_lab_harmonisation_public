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
Here is group 96.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3027923 | C peptide [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 1.000 | 25,620 |
| 3003785 | Carcinoembryonic Ag [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 1.000 | 2,311,620 |
| 3038026 | Centromere Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 1.000 | 105,230 |
| 3012920 | Ethanol [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 1.000 | 8,811,250 |
| 3020191 | Ethanol [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 1.000 | 167,900 |
| 3008402 | Methanol [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 1.000 | 0 |
| 3012787 | Ethosuximide [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 1.000 | 0 |
| 3029080 | Hemoglobin [Entitic mass] in Reticulocytes | LOINC | TRUE | pg | 1.000 | 265,960 |
| 3027945 | Reticulocytes/Erythrocytes in Blood | LOINC | TRUE | % | 1.000 | 3,837,440 |
| 3023520 | Reticulocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 1.000 | 2,797,090 |
| 3017633 | Methanol [Presence] in Serum or Plasma | LOINC | TRUE |  | 1.000 | 8,430 |
| 3009410 | PHENobarbital [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 1.000 | 1,650 |
| 3019779 | Phenytoin [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 1.000 | 4,720 |
| 44816559 | Phosphatidylethanol [Mass/volume] in Blood | LOINC | TRUE | ug/L | 1.000 | 15,780 |
| 3013676 | Sertraline [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 1.000 | 0 |
| 3016072 | Theophylline [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 1.000 | 396,380 |
| 3018851 | Theophylline [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 1.000 | 0 |
| 3009201 | Thyrotropin [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*-3.[iU]/L | 1.000 | 78,070,970 |
| 3043747 | Beta 2 globulin [Mass/volume] in Serum or Plasma by Electrophoresis | LOINC | TRUE | g/L | 0.989 | 489,520 |
| 3043723 | Beta 1 globulin [Mass/volume] in Serum or Plasma by Electrophoresis | LOINC | TRUE | g/L | 0.989 | 486,640 |
| 3036509 | Ethosuximide [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.955 | 3,510 |
| 36305075 | Vedolizumab [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | mg/L | 0.951 | 2,500 |
| 3046681 | Beta 2 globulin+Gamma globulin [Mass/volume] in Serum or Plasma by Electrophoresis | LOINC | TRUE | g/L | 0.949 | 0 |
| 42529202 | Carcinoembryonic Ag [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | ug/L | 0.945 | 516,400 |
| 3010084 | C peptide [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.944 | 510,920 |
| 3001190 | Centromere Ab [Units/volume] in Body fluid | LOINC | TRUE | 10*3.[arb'U]/L | 0.941 | 0 |
| 3009264 | Phenytoin Free [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.936 | 0 |
| 36305882 | Vedolizumab Ab [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | ug/L | 0.934 | 2,510 |
| 3000244 | Sertraline [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.934 | 1,640 |
| 36304315 | Certolizumab Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.934 | 0 |
| 3023399 | Thyrotropin [Units/volume] in Blood | LOINC | TRUE | 10*-3.[iU]/L | 0.933 | 103,253,800 |
| 36303722 | Certolizumab [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | mg/L | 0.933 | 0 |
| 3032836 | C peptide [Moles/volume] in Serum or Plasma --fasting | LOINC | TRUE | nmol/L | 0.931 | 0 |
| 3022616 | Phenytoin [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.930 | 1,442,670 |
| 646468 | Centromere Ab [Measurement] in Serum | LOINC | FALSE |  | 0.927 | 0 |
| 3025411 | PHENobarbital [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.926 | 338,000 |
| 3010884 | Ethanol [Mass/volume] in Serum or Plasma by Gas chromatography | LOINC | TRUE | mg/L | 0.924 | 154,780 |
| 3018173 | Methanol [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.924 | 15,100 |
| 3039162 | Centromere protein B Ab [Units/volume] in Serum | LOINC | TRUE | [arb'U] | 0.921 | 340,150 |
| 3010473 | Theophylline [Moles/volume] in Serum or Plasma --trough | LOINC | TRUE | umol/L | 0.921 | 0 |
| 3016520 | Beta globulin [Mass/volume] in Serum or Plasma by Electrophoresis | LOINC | TRUE | g/L | 0.920 | 1,936,440 |
| 40763528 | Reticulocytes [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 0.920 | 300,590 |
| 21494222 | Theophylline free [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.919 | 0 |
| 3017779 | Centromere IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.919 | 14,500 |
| 3013735 | Carcinoembryonic Ag [Mass/volume] in Body fluid | LOINC | TRUE | ug/L | 0.918 | 88,120 |
| 3027665 | Carcinoembryonic Ag [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.915 | 0 |
| 43055507 | Theophylline [Mass/volume] in Serum or Plasma --trough | LOINC | TRUE | mg/L | 0.915 | 0 |
| 3043964 | Ethosuximide [Mass/volume] in Serum or Plasma --trough | LOINC | TRUE | mg/L | 0.915 | 0 |
| 3027116 | Methanol [Presence] in Serum or Plasma by Screen method | LOINC | TRUE |  | 0.915 | 0 |
| 645949 | Ethanol [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.914 | 0 |
| 3009072 | Theophylline [Mass/volume] in Blood | LOINC | TRUE | mg/L | 0.912 | 23,770 |
| 1175553 | Vedolizumab and Vedolizumab Ab panel [Mass/volume] - Serum or Plasma | LOINC | TRUE |  | 0.912 | 0 |
| 42869451 | Hemoglobin [Entitic mass] in Reticulocytes by Automated count | LOINC | TRUE | pg | 0.911 | 182,920 |
| 3033099 | Centromere Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.910 | 3,300 |
| 3044821 | Beta 2 globulin [Mass/volume] in Body fluid by Electrophoresis | LOINC | TRUE | g/L | 0.909 | 146,840 |
| 3030664 | Beta 1 globulin [Mass/volume] in Body fluid by Electrophoresis | LOINC | TRUE | g/L | 0.909 | 12,710 |
| 3035727 | Normephenytoin [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.907 | 0 |
| 3013444 | Carcinoembryonic Ag [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[iU]/L | 0.907 | 37,600 |
| 1616674 | Phenytoin [Moles/volume] in Serum or Plasma --trough | LOINC | TRUE | umol/L | 0.907 | 0 |
| 3030808 | C peptide [Moles/volume] in Serum or Plasma --6th specimen | LOINC | TRUE | nmol/L | 0.907 | 0 |
| 3009928 | Theophylline [Moles/volume] in Serum or Plasma --peak | LOINC | TRUE | umol/L | 0.906 | 0 |
| 646946 | Methanol [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.905 | 0 |
| 3030298 | C peptide [Moles/volume] in Serum or Plasma --1st specimen | LOINC | TRUE | nmol/L | 0.905 | 0 |
| 3040249 | Reticulocytes.mature [#/volume] in Blood | LOINC | TRUE | 10*3/L | 0.904 | 0 |
| 3029605 | C peptide [Moles/volume] in Serum or Plasma --5th specimen | LOINC | TRUE | nmol/L | 0.904 | 0 |
| 3042375 | Immature reticulocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.904 | 16,060 |
| 3050769 | C peptide [Moles/volume] in Serum or Plasma --pre dose glucose | LOINC | TRUE | nmol/L | 0.904 | 0 |
| 40757485 | Beta 2 globulin [Mass/volume] in Urine by Electrophoresis | LOINC | TRUE | g/L | 0.902 | 6,790 |
| 3030208 | C peptide [Moles/volume] in Serum or Plasma --7th specimen | LOINC | TRUE | nmol/L | 0.902 | 0 |
| 1175847 | Vedolizumab [Mass/volume] in Serum or Plasma by LC/MS/MS --trough | LOINC | TRUE | mg/L | 0.902 | 0 |
| 3965349 | Certolizumab Ab [Mass/volume] in Serum or Plasma by SPR | LOINC | TRUE | ug/L | 0.902 | 0 |
| 3029593 | C peptide [Moles/volume] in Serum or Plasma --3rd specimen | LOINC | TRUE | nmol/L | 0.902 | 0 |
| 40759040 | C peptide [Moles/volume] in Serum or Plasma --post meal | LOINC | TRUE | nmol/L | 0.901 | 0 |
| 40768057 | Phenytoin [Moles/volume] corrected for albumin in Serum or Plasma | LOINC | TRUE | umol/L | 0.900 | 110,400 |
| 40757484 | Beta 1 globulin [Mass/volume] in Urine by Electrophoresis | LOINC | TRUE | g/L | 0.899 | 1,400 |
| 3016735 | Thyrotropin Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.898 | 2,990 |
| 647668 | Carcinoembryonic Ag [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.897 | 0 |
| 3041154 | Reticulocytes [#/volume] in Blood by Manual count | LOINC | TRUE | 10*9/L | 0.897 | 17,700 |
| 1617337 | Theophylline [Mass/volume] in Serum or Plasma --peak | LOINC | TRUE | mg/L | 0.896 | 0 |
| 3037637 | Reticulocytes [#/volume] in Blood by calculation | LOINC | TRUE |  | 0.895 | 0 |
| 3027700 | Thyrotropin [Units/volume] in Serum or Plasma --baseline | LOINC | TRUE | 10*-3.[iU]/L | 0.893 | 0 |
| 3033954 | Theophylline [Mass/volume] in Serum or Plasma by Screen method | LOINC | TRUE | mg/L | 0.893 | 0 |
| 3009804 | Carcinoembryonic Ag [Mass/volume] in Pleural fluid | LOINC | TRUE | ug/L | 0.893 | 33,930 |
| 3030947 | Beta 1 globulin/Protein.total in Serum or Plasma by Electrophoresis | LOINC | TRUE | % | 0.892 | 99,000 |
| 1616571 | Phenytoin [Moles/volume] in Serum or Plasma --peak | LOINC | TRUE | umol/L | 0.890 | 0 |
| 3039119 | Reticulocytes.mid [#/volume] in Blood | LOINC | TRUE | 10*3/L | 0.889 | 0 |
| 3011419 | Ethanolamine [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.889 | 30,200 |
| 3030972 | Beta 2 globulin/Protein.total in Serum or Plasma by Electrophoresis | LOINC | TRUE | % | 0.885 | 99,000 |
| 3040395 | PHENobarbital [Moles/volume] in Urine | LOINC | TRUE | umol/L | 0.885 | 0 |
| 3045286 | Beta globulin+Gamma globulin [Mass/volume] in Serum or Plasma by Electrophoresis | LOINC | TRUE | g/L | 0.885 | 0 |
| 647250 | Thyrotropin [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.884 | 0 |
| 3019025 | Thyrotropin.long acting [Units/volume] in Serum or Plasma | LOINC | TRUE | mol/L | 0.884 | 0 |
| 3015953 | Ethanolamine [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.883 | 21,600 |
| 1988608 | Beta 2 globulin [Mass/volume] in 24 hour Urine by Electrophoresis | LOINC | TRUE | g/L | 0.883 | 0 |
| 1616377 | Carcinoembryonic Ag [Mass/volume] in Aspirate | LOINC | TRUE | ug/L | 0.881 | 0 |
| 3013845 | Theophylline [Mass/volume] in Body fluid | LOINC | TRUE | mg/L | 0.880 | 0 |
| 1989002 | Beta 1 globulin [Mass/volume] in 24 hour Urine by Electrophoresis | LOINC | TRUE | g/L | 0.880 | 0 |
| 648453 | Theophylline [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.880 | 0 |
| 3007629 | Mephobarbital [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.879 | 0 |
| 3026400 | Ethanol [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.879 | 50,870 |
| 3011946 | Mephenytoin [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.879 | 0 |
| 649330 | PHENobarbital [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.878 | 0 |
| 3042498 | Ethosuximide [Mass/volume] in Serum or Plasma --peak | LOINC | TRUE | mg/L | 0.878 | 0 |
| 3042038 | Carcinoembryonic Ag [Mass/volume] in Peritoneal fluid | LOINC | TRUE | ug/L | 0.878 | 6,280 |
| 37168954 | Ethanol mass concentration in serum | SNOMED | TRUE |  | 0.877 | 0 |
| 3006083 | Ethosuximide [Mass/volume] in Body fluid | LOINC | TRUE | mg/L | 0.877 | 0 |
| 3014825 | Centromere Ab [Presence] in Serum | LOINC | TRUE |  | 0.876 | 96,340 |
| 3022989 | PENTobarbital [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.876 | 0 |
| 44816802 | Sertraline [Mass/volume] in Serum or Plasma --trough | LOINC | TRUE | ug/L | 0.876 | 0 |
| 648525 | Sertraline [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.875 | 0 |
| 3005893 | Phenytoin Free [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.875 | 224,660 |
| 648056 | Phenytoin [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.875 | 0 |
| 3001626 | Ethanol [Moles/volume] in Specimen | LOINC | TRUE | mmol/L | 0.875 | 19,090 |
| 3043759 | Theophylline [Moles/volume] in Urine | LOINC | TRUE | umol/L | 0.874 | 0 |
| 37175333 | Ethosuximide mass concentration in serum | SNOMED | TRUE |  | 0.873 | 0 |
| 37169694 | Theophylline mass concentration in serum | SNOMED | TRUE |  | 0.873 | 0 |
| 3029985 | Thyrotropin [Units/volume] in Serum or Plasma --1st specimen | LOINC | TRUE | 10*-3.[iU]/L | 0.872 | 0 |
| 4135655 | Immature reticulocyte fraction | SNOMED | TRUE |  | 0.871 | 464,510 |
| 3045233 | Primidone+PHENobarbital [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.871 | 0 |
| 3008938 | Methanol [Moles/volume] in Specimen | LOINC | TRUE | mmol/L | 0.871 | 23,120 |
| 3000531 | Carcinoembryonic Ag [Mass/volume] in Semen | LOINC | TRUE | ug/L | 0.871 | 0 |
| 42529528 | Centromere protein B Ab [Units/volume] in Serum by Line blot | LOINC | TRUE | [arb'U] | 0.870 | 0 |
| 3035294 | Centromere Ab [Titer] in Body fluid | LOINC | TRUE | 1 | 0.870 | 0 |
| 3008390 | Methanol [Presence] in Blood | LOINC | TRUE |  | 0.870 | 3,500 |
| 3030198 | Thyrotropin [Units/volume] in Serum or Plasma --5th specimen | LOINC | TRUE | 10*-3.[iU]/L | 0.869 | 0 |
| 3024886 | PHENobarbital [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.867 | 0 |
| 3047203 | Thyrotropin [Units/volume] in Serum or Plasma --1 hour post dose TRH | LOINC | TRUE | 10*-3.[iU]/L | 0.866 | 0 |
| 3030538 | Thyrotropin [Units/volume] in Serum or Plasma --4th specimen | LOINC | TRUE | 10*-3.[iU]/L | 0.866 | 0 |
| 648928 | Centromere Ab [Measurement] in Body fluid | LOINC | FALSE |  | 0.865 | 0 |
| 44816817 | PHENobarbital [Mass/volume] in Serum or Plasma --trough | LOINC | TRUE | mg/L | 0.864 | 0 |
| 3014565 | Sertraline [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.863 | 0 |
| 3006476 | PHENobarbital Free [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.862 | 1,330 |
| 3004788 | Methanol [Presence] in Urine | LOINC | TRUE |  | 0.861 | 13,450 |
| 37169716 | Ethosuximide mass concentration in plasma | SNOMED | TRUE |  | 0.861 | 0 |
| 42529527 | Centromere protein A Ab [Units/volume] in Serum by Line blot | LOINC | TRUE | 10*3.[arb'U]/L | 0.860 | 3,020 |
| 3022857 | Norsertraline [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.859 | 8,460 |
| 647819 | Reticulocytes [Measurement] in Blood | LOINC | FALSE |  | 0.859 | 0 |
| 3040378 | Normethsuximide [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.854 | 0 |
| 40765010 | Reticulocytes [#/volume] in Blood from Fetus by Automated count | LOINC | TRUE | 10*9/L | 0.852 | 0 |
| 43533918 | Hemoglobin [Entitic substance] in Reticulocytes by Automated count | LOINC | TRUE | fmol | 0.849 | 81,850 |
| 3021367 | Citalopram [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.848 | 0 |
| 3001888 | Ethyl acetate [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.848 | 0 |
| 3041718 | Phensuximide [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.847 | 0 |
| 3016106 | Ethanol [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.846 | 26,390 |
| 3017085 | Methionine [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.845 | 30,640 |
| 40768829 | Reticulocytes [#/volume] in Blood from Fetus by Manual count | LOINC | TRUE | 10*9/L | 0.843 | 0 |
| 37168981 | Ethanol mass concentration in plasma | SNOMED | TRUE |  | 0.843 | 0 |
| 648944 | Centromere protein B Ab [Measurement] in Serum | LOINC | FALSE |  | 0.841 | 0 |
| 645874 | Centromere IgG Ab [Measurement] in Serum | LOINC | FALSE |  | 0.840 | 0 |
| 3015616 | Isopropanol [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.840 | 0 |
| 44816560 | Sertraline [Mass/volume] in Urine | LOINC | TRUE | ug/L | 0.840 | 4,600 |
| 44816751 | Ethanol [Mass/volume] in Blood Estimated from serum or plasma level | LOINC | TRUE | mg/L | 0.840 | 10,740 |
| 3029348 | Methyl ethyl ketone [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.839 | 0 |
| 37163729 | Vedolizamab mass concentration in serum | SNOMED | TRUE |  | 0.839 | 0 |
| 3017648 | Methsuximide [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.836 | 0 |
| 3014230 | Methadone [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.836 | 0 |
| 3002809 | Reticulocytes/Erythrocytes in Blood by Manual | LOINC | TRUE | % | 0.834 | 210,660 |
| 648732 | Reticulocyte - RBC Hemoglobin [Entitic mass difference] in Blood | LOINC | FALSE |  | 0.832 | 0 |
| 46235199 | Phosphatidylethanol [Presence] in Blood by Screen method | LOINC | TRUE |  | 0.831 | 1,050 |
| 3007124 | Reticulocytes/Erythrocytes in Blood by Automated count | LOINC | TRUE | % | 0.824 | 2,886,790 |
| 36304617 | Golimumab [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | mg/L | 0.822 | 0 |
| 3021077 | Phosphoethanolamine [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.821 | 1,540 |
| 1091897 | Risankizumab [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.821 | 0 |
| 3036203 | Isopropanol [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.821 | 6,080 |
| 3003594 | Reticulocytes.punctate/Erythrocytes in Blood | LOINC | TRUE | % | 0.819 | 0 |
| 36304052 | Adalimumab Ab [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[arb'U]/L | 0.819 | 0 |
| 3002500 | Reticulocytes.aggregate/Erythrocytes in Blood | LOINC | TRUE | % | 0.819 | 7,260 |
| 3042299 | inFLIXimab [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.817 | 14,130 |
| 44786774 | Adalimumab [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.816 | 10,020 |
| 3964626 | Phosphatidylethanol panel - Blood | LOINC | TRUE |  | 0.816 | 0 |
| 3008524 | Methamphetamine [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.815 | 5,360 |
| 3041157 | Methanol [Presence] in Gastric fluid | LOINC | TRUE |  | 0.814 | 0 |
| 3036505 | Phosphoethanolamine [Moles/volume] in Blood | LOINC | TRUE | umol/L | 0.812 | 0 |
| 3037118 | Maprotiline [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.811 | 0 |
| 40758683 | Mirtazapine [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.810 | 0 |
| 1175178 | Eculizumab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.809 | 0 |
| 36305036 | Ustekinumab Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.806 | 0 |
| 36305790 | Ustekinumab [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | mg/L | 0.805 | 2,400 |
| 37174401 | Immature reticulocyte percent in blood | SNOMED | TRUE |  | 0.798 | 0 |
| 37208697 | Reticulocyte count in blood | SNOMED | TRUE |  | 0.797 | 0 |
| 36306063 | Golimumab Ab [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | ug/L | 0.791 | 0 |
| 3027677 | Phosphoethanolamine [Mass/volume] in Urine | LOINC | TRUE | mg/L | 0.789 | 0 |
| 36768057 | Reticulocytes | Cancer Modifier | TRUE |  | 0.787 | 0 |
| 3046000 | Immature reticulocytes/Reticulocytes.total in Blood | LOINC | TRUE | % | 0.786 | 749,130 |
| 36305389 | Ustekinumab Ab [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | ug/L | 0.786 | 2,010 |
| 44786773 | Adalimumab Ab [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.776 | 7,420 |
| 1175645 | Adalimumab Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.775 | 2,360 |
| 3011562 | Phosphoethanolamine [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.768 | 6,980 |
| 1616374 | PLPEth [Mass/volume] in Blood | LOINC | TRUE | ug/L | 0.767 | 4,000 |
| 3000443 | Phosphoethanolamine [Mass/volume] in Amniotic fluid | LOINC | TRUE | mg/L | 0.767 | 0 |
| 40761116 | Natalizumab Ab [Presence] in Serum | LOINC | TRUE |  | 0.756 | 0 |
| 3014104 | Phosphoethanolamine [Mass/volume] in Cerebral spinal fluid | LOINC | TRUE | mg/L | 0.750 | 0 |
| 709999 | Vedolizumab | CPT4 | TRUE |  | 0.747 | 10,660 |
| 46234968 | Reticulocyte cellular hemoglobin distribution width [Entitic mass] in Blood by calculation | LOINC | TRUE | pg | 0.744 | 65,900 |
| 40765011 | Immature reticulocytes/Reticulocytes.total in Blood from Fetus by Automated count | LOINC | TRUE | % | 0.733 | 1,040 |
| 44806758 | Red cell phenotyping | SNOMED | TRUE |  | 0.727 | 0 |
| 46235808 | Reticulocyte distribution width [Ratio] in Blood by calculation | LOINC | TRUE | % | 0.724 | 0 |
| 3032518 | Natalizumab Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.723 | 0 |
| 37393044 | Red blood cell genotype | SNOMED | TRUE |  | 0.722 | 0 |
| 649422 | Adalimumab Ab [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.721 | 0 |
| 3003338 | MCHC [Entitic Mass/volume] in Red Blood Cells | LOINC | TRUE | g/L | 0.719 | 412,003,450 |
| 3051314 | MCHC [Entitic Mass/volume] in Red Blood Cells from Cord blood | LOINC | TRUE | g/L | 0.714 | 1,350 |
| 46235811 | Reticulocyte corpuscular hemoglobin concentration mean [Mass/volume] in Blood | LOINC | TRUE | g/L | 0.711 | 2,797,090 |
| 3041041 | Hemoglobin [Mass/volume] in Cord blood | LOINC | TRUE | g/L | 0.698 | 2,080 |
| 3044303 | Reticulocytes.mid/Reticulocytes.total in Blood | LOINC | TRUE | % | 0.691 | 0 |
| 37174441 | Immature platelet fraction percent in blood | SNOMED | TRUE |  | 0.690 | 0 |
| 36303759 | P2 phenotype [Presence] on Red Blood Cells | LOINC | TRUE |  | 0.684 | 0 |
| 3045461 | Apolipoprotein E phenotype [Identifier] in Blood | LOINC | TRUE |  | 0.676 | 0 |
| 3029783 | Galactose 1 phosphate uridyl transferase phenotype [Type] in Blood | LOINC | TRUE |  | 0.663 | 0 |
| 36203544 | Bombay phenotype [Presence] on Red Blood Cells | LOINC | TRUE |  | 0.663 | 0 |
| 37398156 | Rhesus blood group phenotyping | SNOMED | TRUE |  | 0.661 | 0 |
| 36305911 | P2 phenotype [Presence] on Red Blood Cells from Blood product unit | LOINC | TRUE |  | 0.657 | 0 |
| 3012764 | Erythrocyte [Morphology] in Blood | LOINC | TRUE |  | 0.656 | 4,277,320 |
| 4131371 | Red cell genotype determination | SNOMED | TRUE |  | 0.651 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2618 | b-peth | umol/l | mg/l | 22834 | 12098 | 53% | name+unit+values | 1.37 | [0.06, 0.1, 0.14, 0.21, 0.29, 0.41, 0.59, 0.88, 1.4] | AF[0,0.3] AM[0,0.3] | N[5013];A[4964];H[5655] |  | Blood |  | Phosphatidylethanol [Mass/volume] in Blood |
| 2619 | b-peth |  |  | 20184 | 14029 | 47% | name | 100 |  | AF[0,0.3] AM[0,0.3] MF[,0.3] MM[0,0.3] | N[9912];A[90];H[111] |  | Blood |  | Phosphatidylethanol [Mass/volume] in Blood |
| 2620 | b-retik | e9/l | e9/l | 104946 | 41861 | 92% | name+unit+values | 3.02 | [37, 46.8, 54, 61, 68, 76, 86.1, 101.7, 131.4] | AF[29.07,101.27] AM[28.99,100.93] MF[28.21,99] MM[28.02,103.41] | N[25791];A[14877];L[1501];H[7055] | B -Retikulosyytit | Blood |  | Reticulocytes [#/volume] in Blood |
| 2621 | b-retik |  |  | 8888 | 4453 | 8% | name | 100 |  | AF[28.89,105.6] AM[28.95,105.19] | N[316];A[97] | B -Retikulosyytit | Blood |  | Reticulocytes [#/volume] in Blood |
| 2622 | b-retind | osuus | % | 11249 | 5142 | 82% | name+unit+values | 0.61 | [0.4, 0.5, 0.7, 0.8, 0.9, 1, 1.2, 1.4, 1.9] |  | N[165] |  | Blood |  | Immature reticulocyte fraction [Ratio] in Blood |
| 2623 | b-retind |  |  | 2429 | 1626 | 18% | name | 100 |  |  | N[18] |  | Blood |  | Immature reticulocyte fraction [Ratio] in Blood |
| 2624 | c-pepta | nmol/l | nmol/l | 13 | 10 | 100% | name+unit | 0 |  |  |  |  |  |  | C peptide [Moles/volume] in Serum or Plasma |
| 2625 | e-fenoty |  |  | 5197 | 1528 | 100% | name | 100 |  |  | N[744] | E -Fenotyypitys | Erythrocyte |  | Erythrocyte phenotype in Blood |
| 2626 | e-rethe | pg | pg | 12794 | 6012 | 98% | name+unit+values | 0.53 | [28, 30, 32, 33, 34, 35, 35, 36, 38] | AF[32,39] AM[32,39] MF[32,39] MM[32,39] | N[1091];A[2490];L[1202];H[118] |  | Erythrocyte |  | Hemoglobin [Entitic mass] in Reticulocytes |
| 2627 | e-rethe |  |  | 275 | 199 | 2% | name | 90.55 |  | AF[32,39] AM[32,39] | A[29] |  | Erythrocyte |  | Hemoglobin [Entitic mass] in Reticulocytes |
| 2628 | e-retik | % | % | 146132 | 54575 | 99% | name+unit+values | 0.05 | [0.9, 1.1, 1.3, 1.5, 1.7, 1.9, 2.2, 2.6, 3.6] | AF[0.65,2.14] AM[0.65,2.14] MF[0.72,2.33] MM[0.73,2.41] | N[23731];A[31441];L[1282];LL[17];H[13613];HH[17] | E -Retikulosyytit | Erythrocyte |  | Reticulocytes/Erythrocytes in Blood |
| 2629 | e-retik |  |  | 1757 | 1111 | 1% | name | 100 |  | AF[0.64,2.11] AM[0.64,2.12] MF[0.74,2.4] MM[0.73,2.61] | N[196];A[266] | E -Retikulosyytit | Erythrocyte |  | Reticulocytes/Erythrocytes in Blood |
| 2630 | p-etoh | g/l | g/l | 50 | 37 | 0% | name+unit | 0 |  |  |  | P -Etanoli | Plasma |  | Ethanol [Mass/volume] in Serum or Plasma |
| 2631 | p-etoh | mmol/l | mmol/l | 1073 | 821 | 10% | name+unit+values | 25.82 | [18.8, 31, 39.7, 47.3, 52, 58.4, 65, 74.8, 88.7] |  | A[153] | P -Etanoli | Plasma |  | Ethanol [Moles/volume] in Serum or Plasma |
| 2632 | p-pegtsh | mu/l | mu/l | 19 | 15 | 100% | name+unit | 0 |  | AF[0.3,4.2] AM[0.3,4.2] | A[11] |  | Plasma |  | Thyrotropin [Units/volume] in Serum or Plasma |
| 2633 | s-beeta-1 | g/l | g/l | 274 | 235 | 98% | name+unit+values | 0 | [3.6, 3.8, 4, 4.2, 4.3, 4.4, 4.6, 4.7, 5.2] |  | N[15];L[7];H[9] |  | Serum |  | Beta-1 globulin [Mass/volume] in Serum or Plasma by Electrophoresis |
| 2634 | s-beeta-2 | g/l | g/l | 273 | 234 | 98% | name+unit+values | 0 | [2.5, 2.7, 3, 3.2, 3.5, 3.6, 3.9, 4.1, 4.7] |  | N[13];H[13] |  | Serum |  | Beta-2 globulin [Mass/volume] in Serum or Plasma by Electrophoresis |
| 2635 | s-beta-1 | g/l | g/l | 32472 | 14041 | 100% | name+unit+values | 0 | [3.3, 3.6, 3.7, 3.9, 4, 4.2, 4.4, 4.6, 5] | AF[3.37,5.78] AM[3.36,5.77] MF[3.3,5.7] | N[13502];A[1905];L[1652];H[558] |  | Serum |  | Beta-1 globulin [Mass/volume] in Serum or Plasma by Electrophoresis |
| 2636 | s-beta-1 |  |  | 57 | 55 | 0% | name | 100 |  | AM[3.3,5.7] | N[14] |  | Serum |  | Beta-1 globulin [Mass/volume] in Serum or Plasma by Electrophoresis |
| 2637 | s-beta-2 | g/l | g/l | 32421 | 14013 | 100% | name+unit+values | 0 | [2.2, 2.6, 2.8, 3.1, 3.3, 3.6, 4, 4.5, 5.4] | AF[2.01,5.07] AM[2.03,5.1] MF[2.1,5.2] | N[12785];A[2272];L[648];H[2408] |  | Serum |  | Beta-2 globulin [Mass/volume] in Serum or Plasma by Electrophoresis |
| 2638 | s-beta-2 |  |  | 57 | 55 | 0% | name | 100 |  | AM[2.1,5.2] | N[14] |  | Serum |  | Beta-2 globulin [Mass/volume] in Serum or Plasma by Electrophoresis |
| 2639 | s-beta1 | g/l | g/l | 1836 | 1021 | 95% | name+unit+values | 0 | [3.6, 3.8, 4.1, 4.2, 4.5, 4.6, 4.9, 5.1, 5.5] | AF[2.39,7.53] AM[2.25,7.7] | N[362];A[190] |  | Serum |  | Beta-1 globulin [Mass/volume] in Serum or Plasma by Electrophoresis |
| 2640 | s-beta2 | g/l | g/l | 1843 | 1029 | 95% | name+unit+values | 0 | [2, 2.2, 2.5, 2.8, 3, 3.4, 3.8, 4.3, 5.3] | AF[1.86,7.01] AM[1.92,7.37] | N[347];A[219] |  | Serum |  | Beta-2 globulin [Mass/volume] in Serum or Plasma by Electrophoresis |
| 2641 | s-ceakym | ug/l | ug/l | 141 | 118 | 93% | name+unit+values | 0 | [1.4, 1.8, 2.2, 2.6, 3, 3.9, 4.8, 6.7, 12.8] |  | A[39] |  | Serum |  | Carcinoembryonic Ag [Mass/volume] in Serum or Plasma |
| 2642 | s-etoh | g/l | g/l | 84 | 63 | 3% | name+unit+values | 0 | [0.23, 1.31, 1.71, 2.08, 2.31, 2.48, 2.67, 3.12, 3.63] |  |  | S -Etanoli | Serum |  | Ethanol [Mass/volume] in Serum or Plasma |
| 2643 | s-etoh | mmol/l | mmol/l | 74 | 68 | 2% | name+unit+values | 0 | [16, 24, 37, 43, 47, 52, 55, 61.6, 83] |  | A[11] | S -Etanoli | Serum |  | Ethanol [Moles/volume] in Serum or Plasma |
| 2644 | s-etosux | umol/l | umol/l | 64 | 16 | 100% | name+unit | 0 |  |  | N[29] | S -Etosuksimidi | Serum |  | Ethosuximide [Moles/volume] in Serum or Plasma |
| 2645 | s-fenob | umol/l | umol/l | 232 | 27 | 90% | name+unit | 0 |  |  | A[29] | S -Fenobarbitaali | Serum |  | Phenobarbital [Moles/volume] in Serum or Plasma |
| 2646 | s-fenob |  |  | 25 | 17 | 10% | name | 100 |  |  | A[13] | S -Fenobarbitaali | Serum |  | Phenobarbital [Moles/volume] in Serum or Plasma |
| 2647 | s-fenyt | umol/l | umol/l | 1456 | 452 | 82% | name+unit+values | 0.07 | [16, 26, 34, 39, 45, 50, 57, 65, 78] | AF[40,79.97] AM[40,80] | N[104];A[589];L[108];H[26] | S -Fenytoiini | Serum |  | Phenytoin [Moles/volume] in Serum or Plasma |
| 2648 | s-fenyt |  |  | 325 | 129 | 18% | name | 70.77 |  | AF[40,80] | A[161];L[23] | S -Fenytoiini | Serum |  | Phenytoin [Moles/volume] in Serum or Plasma |
| 2649 | s-meoh | mmol/l | mmol/l | 50 | 45 | 7% | name+unit | 74 |  |  |  | S -Metanoli | Serum |  | Methanol [Moles/volume] in Serum or Plasma |
| 2650 | s-meoh |  |  | 690 | 534 | 93% | name | 100 |  |  | N[153] | S -Metanoli | Serum |  | Methanol [Presence] in Serum or Plasma |
| 2651 | s-sentab | u/ml | u/ml | 449 | 289 | 14% | name+unit+values | 0 | [0.5, 0.6, 1, 1.6, 17, 46, 90, 130, 181] | AF[0,7] | A[226];H[26] | S -Sentromeeri, vasta-aineet | Serum |  | Centromere Ab [Units/volume] in Serum |
| 2652 | s-sentab |  |  | 2691 | 1899 | 86% | name+values | 91.97 | [0.4, 0.5, 0.6, 0.8, 1, 1.2, 1.6, 3.9, 33] | AF[0,7] AM[0,7] | N[196];A[158];H[18] | S -Sentromeeri, vasta-aineet | Serum |  | Centromere Ab [Units/volume] in Serum |
| 2653 | s-sentbab | u/ml | u/ml | 106 | 81 | 2% | name+unit+values | 0 | [10, 17, 23, 33, 49, 66, 94, 120, 160] | AF[0,7] AM[,7] | H[69] | S -Sentromeeri (CENP-B), vasta-aineet | Serum |  | Centromere B Ab [Units/volume] in Serum |
| 2654 | s-sentbab |  |  | 5643 | 4988 | 98% | name | 100 |  | AF[0,7] AM[0,7] | N[2686];A[50];H[55] | S -Sentromeeri (CENP-B), vasta-aineet | Serum |  | Centromere B Ab [Units/volume] in Serum |
| 2655 | s-serto | mg/l | mg/l | 115 | 97 | 91% | name+unit+values | 0 | [9.5, 18, 23, 26, 28, 30, 35, 38, 53] |  | N[24] | S -Sertolitsumabipegoli | Serum |  | Certolizumab pegol [Mass/volume] in Serum or Plasma |
| 2656 | s-serto |  |  | 11 | 10 | 9% | name | 100 |  |  |  | S -Sertolitsumabipegoli | Serum |  | Certolizumab pegol [Mass/volume] in Serum or Plasma |
| 2657 | s-sertoab | au/ml | au/ml | 19 | 16 | 26% | name+unit | 5.26 |  |  |  | S -Sertolitsumabipegoli, vasta-aineet | Serum |  | Certolizumab pegol Ab [Units/volume] in Serum or Plasma |
| 2658 | s-sertoab |  |  | 55 | 48 | 74% | name | 81.82 |  |  | H[9] | S -Sertolitsumabipegoli, vasta-aineet | Serum |  | Certolizumab pegol Ab [Units/volume] in Serum or Plasma |
| 2659 | s-sertral | nmol/l | nmol/l | 96 | 73 | 75% | name+unit+values | 0 | [33, 63, 82, 101, 114, 150, 215.8, 236.7, 312] | AM[70,552.86] | N[34];A[18];L[7] | S -Sertraliini | Serum |  | Sertraline [Moles/volume] in Serum or Plasma |
| 2660 | s-sertral |  |  | 32 | 25 | 25% | name | 50 |  | AF[60.62,538.12] | A[9];L[6] | S -Sertraliini | Serum |  | Sertraline [Moles/volume] in Serum or Plasma |
| 2661 | s-teofy | mg/l | mg/l | 10 | 9 | 1% | name+unit | 0 |  |  |  | S -Teofylliini | Serum |  | Theophylline [Mass/volume] in Serum or Plasma |
| 2662 | s-teofy | umol/l | umol/l | 621 | 346 | 77% | name+unit+values | 0 | [20, 28, 34, 40, 45, 52, 58, 69, 84] | AF[29.09,100.23] AM[33,102.67] | N[96];A[200];L[30];H[6] | S -Teofylliini | Serum |  | Theophylline [Moles/volume] in Serum or Plasma |
| 2663 | s-vedol | mg/l | mg/l | 1630 | 571 | 88% | name+unit+values | 0 | [11, 14, 18, 21, 24, 28, 32, 37, 44] |  | N[552] | S -Vedolitsumabi | Serum |  | Vedolizumab [Mass/volume] in Serum or Plasma |
| 2664 | s-vedol |  |  | 223 | 122 | 12% | name+values | 13 | [5.8, 9.1, 13, 17, 21, 26, 29, 33, 39] |  | N[172] | S -Vedolitsumabi | Serum |  | Vedolizumab [Mass/volume] in Serum or Plasma |
| 2665 | s-vedolpa |  |  | 1670 | 541 | 100% | name | 100 |  |  | N[677] |  | Serum |  | Vedolizumab Ab [Presence] in Serum or Plasma |

