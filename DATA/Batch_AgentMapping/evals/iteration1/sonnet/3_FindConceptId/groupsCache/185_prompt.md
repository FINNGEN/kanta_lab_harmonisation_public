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
Here is group 185.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3008152 | Bicarbonate [Moles/volume] in Arterial blood | LOINC | TRUE | mmol/L | 1.000 | 24,831,800 |
| 3027273 | Bicarbonate [Moles/volume] in Venous blood | LOINC | TRUE | mmol/L | 1.000 | 1,240,060 |
| 3000620 | Complement C3 [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 1.000 | 1,461,830 |
| 3017766 | Complement C4 [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 1.000 | 1,555,450 |
| 3044416 | Complement C4 [Mass/volume] in Pleural fluid | LOINC | TRUE | mg/L | 1.000 | 0 |
| 3009261 | Glucose [Presence] in Urine by Test strip | LOINC | TRUE |  | 1.000 | 19,218,720 |
| 3021601 | Nitrite [Presence] in Urine by Test strip | LOINC | TRUE |  | 1.000 | 124,044,480 |
| 3012544 | pH of Venous blood | LOINC | TRUE | [pH] | 1.000 | 1,537,530 |
| 3022621 | pH of Urine by Test strip | LOINC | TRUE | [pH] | 1.000 | 125,016,930 |
| 3014051 | Protein [Presence] in Urine by Test strip | LOINC | TRUE |  | 1.000 | 73,560,830 |
| 3017446 | Testosterone [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 1.000 | 67,010 |
| 3018301 | Testosterone Free [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 0.975 | 32,580 |
| 3022126 | Complement C3b [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.966 | 0 |
| 40761055 | Complement C4c [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.965 | 2,670 |
| 3000581 | Complement C3c [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.964 | 12,770 |
| 3030758 | Nitrite [Presence] in Urine by Automated test strip | LOINC | TRUE |  | 0.952 | 3,676,940 |
| 3021348 | Complement C4 [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[arb'U]/L | 0.948 | 11,060 |
| 3019077 | Protein [Presence] in 24 hour Urine by Test strip | LOINC | TRUE |  | 0.943 | 1,410 |
| 3030260 | Glucose [Presence] in Urine by Automated test strip | LOINC | TRUE |  | 0.942 | 3,683,640 |
| 46234781 | Complement C4 [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.940 | 0 |
| 3007628 | Bicarbonate [Moles/volume] standard in Venous blood | LOINC | TRUE | mmol/L | 0.938 | 1,034,110 |
| 3014218 | Bicarbonate [Moles/volume] standard in Arterial blood | LOINC | TRUE | mmol/L | 0.937 | 3,062,860 |
| 40760845 | Protein [Presence] in Urine by Automated test strip | LOINC | TRUE |  | 0.935 | 3,715,660 |
| 3045762 | Complement C3d [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.933 | 1,620 |
| 3034141 | Complement C3a [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.923 | 7,860 |
| 3046135 | Complement C4 [Mass/volume] in Pericardial fluid | LOINC | TRUE | mg/L | 0.921 | 0 |
| 3043323 | Complement C3 [Mass/volume] in Pleural fluid | LOINC | TRUE | mg/L | 0.919 | 0 |
| 3001793 | Complement C2 [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.916 | 8,240 |
| 3018418 | pH of Serum or Plasma | LOINC | TRUE | [pH] | 0.914 | 2,714,570 |
| 3014305 | Glucose [Presence] in Blood by Test strip | LOINC | TRUE |  | 0.912 | 3,340 |
| 42529563 | Testosterone [Moles/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | nmol/L | 0.910 | 0 |
| 3042812 | Nitrite [Presence] in Urine | LOINC | TRUE |  | 0.910 | 8,603,460 |
| 3002574 | Fasting glucose [Presence] in Urine by Test strip | LOINC | TRUE |  | 0.910 | 596,910 |
| 40758648 | Testosterone [Moles/volume] in Serum or Plasma --baseline | LOINC | TRUE | nmol/L | 0.909 | 0 |
| 649040 | Complement C4 [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.909 | 0 |
| 3002818 | Complement C1s [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.907 | 0 |
| 3009531 | Nitrite [Mass/volume] in Urine by Test strip | LOINC | TRUE | g/L | 0.904 | 6,760,160 |
| 3006576 | Bicarbonate [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.904 | 9,677,810 |
| 3017692 | Complement C5 [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.904 | 1,420 |
| 1616794 | Bicarbonate [Moles/volume] in Central venous blood | LOINC | TRUE | mmol/L | 0.902 | 0 |
| 3008893 | Testosterone [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.901 | 6,572,560 |
| 3029305 | pH of Urine by Automated test strip | LOINC | TRUE | [pH] | 0.901 | 4,841,100 |
| 3024629 | Glucose [Mass/volume] in Urine by Test strip | LOINC | TRUE | mg/L | 0.901 | 130,388,900 |
| 3045531 | Complement C3 and C4 panel [Mass/volume] - Serum or Plasma | LOINC | TRUE |  | 0.900 | 5,670 |
| 3046437 | Complement C4 [Mass/volume] in Peritoneal fluid | LOINC | TRUE | mg/L | 0.898 | 0 |
| 3031015 | pH of 24 hour Urine by Test strip | LOINC | TRUE | [pH] | 0.898 | 2,700 |
| 3016049 | Testosterone Free [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.897 | 3,283,860 |
| 3002695 | Complement C4 [Mass/volume] in Body fluid | LOINC | TRUE | mg/L | 0.896 | 0 |
| 3018650 | Bicarbonate [Moles/volume] in Venous cord blood | LOINC | TRUE | mmol/L | 0.895 | 105,290 |
| 3025817 | Bicarbonate [Moles/volume] in Mixed venous blood | LOINC | TRUE | mmol/L | 0.892 | 275,350 |
| 3017809 | Bicarbonate [Moles/volume] in Arterial cord blood | LOINC | TRUE | mmol/L | 0.892 | 584,490 |
| 3019696 | Complement C4 [Mass/volume] in Synovial fluid | LOINC | TRUE | g/L | 0.892 | 0 |
| 3004689 | Complement C3 [Mass/volume] in Body fluid | LOINC | TRUE | mg/L | 0.890 | 0 |
| 3038571 | Testosterone.free+weakly bound [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.890 | 0 |
| 1616438 | pH of Central venous blood | LOINC | TRUE | [pH] | 0.888 | 0 |
| 3005897 | Protein [Mass/volume] in Urine by Test strip | LOINC | TRUE | mg/L | 0.886 | 129,934,090 |
| 36032269 | Testosterone Free [Moles/volume] in Serum or Plasma by calculation | LOINC | TRUE | pmol/L | 0.884 | 3,660 |
| 3012388 | pH of Mixed venous blood | LOINC | TRUE | [pH] | 0.883 | 409,190 |
| 3037185 | Protein [Presence] in Urine | LOINC | TRUE |  | 0.883 | 38,093,470 |
| 3020650 | Glucose [Presence] in Urine | LOINC | TRUE |  | 0.882 | 38,093,470 |
| 1617100 | Bicarbonate [Moles/volume] standard in Central venous blood | LOINC | TRUE | mmol/L | 0.877 | 0 |
| 3003453 | Glucose [Presence] in Urine by Test strip --30 minutes post dose glucose | LOINC | TRUE |  | 0.873 | 414,910 |
| 3008770 | Glucose [Moles/volume] in Urine by Test strip | LOINC | TRUE | mmol/L | 0.873 | 4,910 |
| 3036664 | Testosterone Free [Moles/volume] in Serum or Plasma by Radioimmunoassay (RIA) | LOINC | TRUE | pmol/L | 0.872 | 7,350 |
| 3019493 | Glucose [Presence] in Urine by Test strip --1 hour post dose glucose | LOINC | TRUE |  | 0.871 | 8,430 |
| 648106 | Testosterone Free [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.867 | 0 |
| 37208989 | Nitrite presence in urine | SNOMED | TRUE |  | 0.866 | 0 |
| 3005589 | Glucose [Presence] in Urine by Test strip --1.5 hours post dose glucose | LOINC | TRUE |  | 0.865 | 0 |
| 42868714 | Testosterone Free [Moles/volume] in Serum or Plasma by Detection limit <= 3.47 pmol/L | LOINC | TRUE | pmol/L | 0.864 | 0 |
| 3015235 | Bicarbonate [Moles/volume] in Capillary blood | LOINC | TRUE | mmol/L | 0.858 | 953,280 |
| 3045920 | Complement C3 [Mass/volume] in Pericardial fluid | LOINC | TRUE | mg/L | 0.858 | 0 |
| 645536 | Testosterone [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.858 | 0 |
| 3006538 | Bicarbonate [Moles/volume] standard in Mixed venous blood | LOINC | TRUE | mmol/L | 0.855 | 0 |
| 3035161 | Testosterone [Moles/volume] in Urine | LOINC | TRUE | umol/L | 0.855 | 0 |
| 40762331 | Testosterone [Moles/volume] in Body fluid | LOINC | TRUE | nmol/L | 0.855 | 0 |
| 3030830 | pH of Body fluid by Test strip | LOINC | TRUE | [pH] | 0.851 | 0 |
| 3041008 | Bicarbonate [Moles/volume] standard in Arterial cord blood | LOINC | TRUE | mmol/L | 0.850 | 0 |
| 3029937 | Albumin [Presence] in Urine by Test strip | LOINC | TRUE |  | 0.848 | 535,060 |
| 3040637 | Bicarbonate [Moles/volume] standard in Venous cord blood | LOINC | TRUE | mmol/L | 0.847 | 0 |
| 40761929 | Testosterone [Mass/volume] in Serum or Plasma --baseline | LOINC | TRUE | ug/L | 0.846 | 0 |
| 3006462 | Nitrate [Presence] in Urine | LOINC | TRUE |  | 0.842 | 102,610 |
| 3022670 | pH of Venous cord blood | LOINC | TRUE | [pH] | 0.841 | 114,270 |
| 1092223 | Testosterone [Mass/volume] in Serum or Plasma by LC/MS/MS | LOINC | TRUE | ng/L | 0.839 | 0 |
| 3046784 | Complement C3 [Mass/volume] in Peritoneal fluid | LOINC | TRUE | mg/L | 0.838 | 0 |
| 43055234 | pH of Vaginal fluid by Test strip | LOINC | TRUE | [pH] | 0.836 | 0 |
| 3035173 | Hydrogen ion [Moles/volume] in Arterial blood | LOINC | TRUE | mmol/L | 0.833 | 0 |
| 3015736 | pH of Urine | LOINC | TRUE | [pH] | 0.833 | 15,315,560 |
| 3031248 | Chloride [Moles/volume] in Arterial blood | LOINC | TRUE | mmol/L | 0.829 | 534,400 |
| 3029872 | Protein [Mass/volume] in Urine by Automated test strip | LOINC | TRUE | mg/L | 0.828 | 1,383,240 |
| 1616736 | Protein/Creatinine Qualitative in Urine by Test strip | LOINC | TRUE |  | 0.824 | 0 |
| 3010421 | pH of Blood | LOINC | TRUE | [pH] | 0.820 | 3,403,090 |
| 4198266 | Nitrite detected in urine | SNOMED | TRUE |  | 0.819 | 0 |
| 36660607 | Microalbumin [Presence] in Urine by Test strip | LOINC | TRUE |  | 0.817 | 0 |
| 44806428 | pH of umbilical cord venous blood | SNOMED | TRUE |  | 0.811 | 0 |
| 3000330 | Specific gravity of Urine by Test strip | LOINC | TRUE | 1 | 0.805 | 125,271,600 |
| 40771046 | pH of Peritoneal fluid by Test strip | LOINC | TRUE | [pH] | 0.800 | 0 |
| 1469687 | pH of Urine by pH-metry | LOINC | TRUE | [pH] | 0.798 | 0 |
| 3019977 | pH of Arterial blood | LOINC | TRUE | [pH] | 0.791 | 28,990,570 |
| 4065777 | Urine nitrite | SNOMED | TRUE |  | 0.789 | 15,320 |
| 3009343 | pH of Capillary blood | LOINC | TRUE | [pH] | 0.786 | 682,320 |
| 3037242 | Nitrite [Mass/volume] in Urine | LOINC | TRUE | g/L | 0.786 | 2,313,390 |
| 40761558 | Sulfites [Presence] in Urine by Test strip | LOINC | TRUE |  | 0.784 | 0 |
| 40770969 | pH of Synovial fluid by Test strip | LOINC | TRUE | [pH] | 0.772 | 0 |
| 3018672 | pH of Body fluid | LOINC | TRUE | [pH] | 0.762 | 3,876,790 |
| 606776 | Finding of venous blood pH | SNOMED | TRUE |  | 0.756 | 0 |
| 3038999 | pH of Venous blood adjusted to patient's actual temperature | LOINC | TRUE | [pH] | 0.743 | 404,160 |
| 3038908 | pH of Blood product unit | LOINC | TRUE | [pH] | 0.730 | 0 |
| 40485069 | Measurement of pH of plasma of arterial blood specimen at 37 degrees Celsius | SNOMED | TRUE |  | 0.714 | 0 |
| 3019225 | pH of Specimen | LOINC | TRUE | [pH] | 0.714 | 881,140 |
| 40491344 | Measurement of pH of serum or plasma of fetal blood specimen | SNOMED | TRUE |  | 0.702 | 0 |
| 3030171 | Hydrogen ion [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.687 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5225 | ab-he-tase,ab-hco3 | mmol/l | mmol/l | 16 | 13 | 100% | name+unit | 0 |  |  | N[7];H[9] |  | Arterial blood |  | Bicarbonate [Moles/volume] in Arterial blood |
| 5226 | ab-vekaas5,chco3- | mmol/l | mmol/l | 16 | 15 | 100% | name+unit | 0 |  | AF[21,28] AM[21,28] |  |  | Arterial blood |  | Bicarbonate [Moles/volume] in Arterial blood |
| 5227 | multistix-,ph |  |  | 92 | 68 | 100% | name+values | 0 | [5, 5, 5, 5, 5.5, 6, 6, 6.5, 7] |  |  |  |  |  | pH of Urine by Test strip |
| 5228 | multistix-vieri,ph |  |  | 134 | 97 | 100% | name+values | 1.49 | [5, 5, 5, 6, 6, 6, 6, 6.5, 7] |  |  |  |  |  | pH of Urine by Test strip |
| 5229 | paastoplasmanph |  |  | 174 | 114 | 100% | name+values | 0 | [7.3, 7.33, 7.35, 7.37, 7.38, 7.39, 7.4, 7.42, 7.45] |  |  |  |  |  | pH of Plasma |
| 5230 | paastoseeruminph |  |  | 2310 | 998 | 100% | name+values | 0.22 | [7.35, 7.37, 7.39, 7.4, 7.41, 7.42, 7.43, 7.44, 7.45] |  | N[8] |  |  |  | pH of Serum |
| 5231 | pf-komplementtic4 | g/l | g/l | 16 | 12 | 70% | name+unit | 0 |  |  |  |  | Pleural fluid |  | Complement C4 [Mass/volume] in Pleural fluid |
| 5232 | pf-komplementtic4 |  |  | 7 | 7 | 30% | name | 100 |  |  |  |  | Pleural fluid |  | Complement C4 [Mass/volume] in Pleural fluid |
| 5233 | pikau-stix,u-ph |  |  | 1494 | 946 | 100% | name+values | 0.74 | [5.5, 5.5, 5.5, 6, 6, 6, 6.5, 7, 7] |  |  |  |  |  | pH of Urine by Test strip |
| 5234 | s-komplementtic3 | g/l | g/l | 210 | 176 | 100% | name+unit+values | 0 | [0.87, 0.99, 1.08, 1.19, 1.24, 1.32, 1.4, 1.49, 1.65] | AF[0.9,1.79] AM[0.9,1.8] | N[64];A[51] |  | Serum |  | Complement C3 [Mass/volume] in Serum or Plasma |
| 5235 | s-komplementtic4 | g/l | g/l | 145 | 111 | 100% | name+unit+values | 0 | [0.11, 0.17, 0.22, 0.23, 0.25, 0.26, 0.29, 0.33, 0.37] |  | A[42] |  | Serum |  | Complement C4 [Mass/volume] in Serum or Plasma |
| 5236 | s-testosteroni | nmol/l | nmol/l | 1119 | 730 | 97% | name+unit+values | 0.18 | [4.7, 7.2, 9.1, 11, 13, 14.7, 17, 20, 24] | AF[0.4,2.01] AM[9.95,37.82] | N[609];A[200];L[141];H[13] |  | Serum |  | Testosterone [Moles/volume] in Serum or Plasma |
| 5237 | s-testosteroni,vapaa | pmol/l | pmol/l | 11 | 10 | 100% | name+unit | 0 |  |  |  |  | Serum |  | Testosterone.free [Moles/volume] in Serum or Plasma |
| 5238 | testosteroni | nmol/l | nmol/l | 249 | 156 | 86% | name+unit+values | 0 | [7.9, 10.2, 12, 13.5, 15.2, 17.2, 19.4, 22.5, 29.1] | AF[0.4,2] AM[10,38] | N[200];A[49] |  |  |  | Testosterone [Moles/volume] in Serum or Plasma |
| 5239 | testosteroni,vapaa | pmol/l | pmol/l | 11 | 9 | 100% | name+unit | 0 |  |  |  |  |  |  | Testosterone.free [Moles/volume] in Serum or Plasma |
| 5240 | u-kemseul,glu |  |  | 3993 | 1216 | 100% | name | 100 |  |  |  |  | Urine |  | Glucose [Presence] in Urine by Test strip |
| 5241 | u-kemseul,gluk |  |  | 11618 | 4763 | 100% | name+values | 97.75 | [1, 1, 2, 3, 3, 3, 3, 3, 4] |  | N[3256] |  | Urine |  | Glucose [Presence] in Urine by Test strip |
| 5242 | u-kemseul,nitr |  |  | 5947 | 1991 | 100% | name | 100 |  |  |  |  | Urine |  | Nitrite [Presence] in Urine by Test strip |
| 5243 | u-kemseul,ph |  |  | 9754 | 3191 | 100% | name+values | 15.59 | [5.5, 5.5, 6, 6, 6, 6, 6.5, 7, 7] |  |  |  | Urine |  | pH of Urine by Test strip |
| 5244 | u-kemseul,pro |  |  | 3972 | 1211 | 100% | name | 99.67 |  |  |  |  | Urine |  | Protein [Presence] in Urine by Test strip |
| 5245 | u-kemseul,prot |  |  | 6363 | 2188 | 100% | name+values | 89.56 | [1, 1, 1, 1, 1, 2, 2, 2, 2] |  |  |  | Urine |  | Protein [Presence] in Urine by Test strip |
| 5246 | u-kemseul,u-ph |  |  | 2019 | 605 | 100% | name+values | 0.74 | [5.5, 6, 6.5, 6.5, 7, 7, 7, 7, 7.5] |  |  |  | Urine |  | pH of Urine by Test strip |
| 5247 | u-kemseula,u-ph |  |  | 328 | 112 | 100% | name+values | 0.61 | [5.5, 5.5, 5.5, 6, 6.5, 7, 7, 7, 7.5] |  |  |  | Urine |  | pH of Urine by Test strip |
| 5248 | u-tutk-1,ph |  |  | 2547 | 694 | 100% | name+values | 1.49 | [5.5, 5.5, 5.5, 6, 6, 6.5, 6.5, 7, 7] |  |  |  | Urine |  | pH of Urine by Test strip |
| 5249 | u-tutk-1,u-ph |  |  | 194 | 75 | 100% | name+values | 1.03 | [5.5, 6, 6.5, 7, 7, 7, 7, 7.5, 7.5] |  |  |  | Urine |  | pH of Urine by Test strip |
| 5250 | vb-he-tase,vb-hco3 | mmol/l | mmol/l | 330 | 240 | 100% | name+unit+values | 0 | [21.7, 23.2, 24.3, 25.4, 26.2, 26.9, 27.5, 28.6, 30.2] | AF[24,28] AM[24.88,28.91] | N[162];L[87];H[81] |  | Venous blood |  | Bicarbonate [Moles/volume] in Venous blood |
| 5251 | vb-he-tase,vb-ph |  |  | 385 | 279 | 100% | name+values | 0.52 | [7.34, 7.36, 7.38, 7.39, 7.4, 7.41, 7.43, 7.44, 7.48] | AF[7.32,7.42] AM[7.32,7.42] | N[234];L[19];H[120] |  | Venous blood |  | pH of Venous blood |
| 5252 | vb-vekaas5,chco3 | mmol/l | mmol/l | 75 | 44 | 100% | name+unit | 0 |  | AF[21,28] AM[21,28] | N[42];H[14] |  | Venous blood |  | Bicarbonate [Moles/volume] in Venous blood |

