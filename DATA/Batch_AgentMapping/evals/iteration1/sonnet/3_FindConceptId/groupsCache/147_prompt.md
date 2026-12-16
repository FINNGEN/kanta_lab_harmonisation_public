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
Here is group 147.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3001218 | Citrate [Mass/time] in 24 hour Urine | LOINC | TRUE | mg/(24.h) | 1.000 | 99,790 |
| 3012989 | Citrate [Moles/time] in 24 hour Urine | LOINC | TRUE | mmol/(24.h) | 1.000 | 0 |
| 3023030 | Cortisol Free [Moles/time] in 24 hour Urine | LOINC | TRUE | nmol/(24.h) | 1.000 | 5,250 |
| 46235129 | Cortisol Free [Moles/volume] in 24 hour Urine | LOINC | TRUE | nmol/L | 1.000 | 0 |
| 3000213 | Normetanephrine [Moles/time] in 24 hour Urine | LOINC | TRUE | umol/(24.h) | 1.000 | 5,830 |
| 3009588 | Normetanephrine [Moles/volume] in 24 hour Urine | LOINC | TRUE | nmol/L | 1.000 | 0 |
| 3026179 | Normetanephrine [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 1.000 | 14,960 |
| 3052592 | Norovirus Ag [Presence] in Stool | LOINC | TRUE |  | 1.000 | 7,250 |
| 3018363 | Organic acids [Presence] in Urine | LOINC | TRUE |  | 1.000 | 13,740 |
| 3025886 | Oxalate [Mass/time] in 24 hour Urine | LOINC | TRUE | mg/(24.h) | 1.000 | 100,770 |
| 3027570 | Oxalate [Moles/time] in 24 hour Urine | LOINC | TRUE | umol/(24.h) | 1.000 | 5,760 |
| 3012565 | Volume of 24 hour Urine | LOINC | TRUE | mL | 1.000 | 1,170,300 |
| 3036603 | Volume of Urine | LOINC | TRUE | mL | 1.000 | 621,310 |
| 3024765 | Citrate [Moles/volume] in 24 hour Urine | LOINC | TRUE | nmol/L | 0.959 | 0 |
| 3037739 | Cortisol Free [Moles/volume] in Urine | LOINC | TRUE | nmol/L | 0.957 | 4,930 |
| 3045207 | Oxalate [Moles/volume] in 24 hour Urine | LOINC | TRUE | umol/L | 0.956 | 0 |
| 3019529 | Immunofixation for Cerebral spinal fluid | LOINC | TRUE |  | 0.954 | 1,240 |
| 40760457 | Citrate [Mass/time] in 12 hour Urine | LOINC | TRUE | mg/(24.h) | 0.954 | 0 |
| 40760489 | Oxalate [Mass/time] in 12 hour Urine | LOINC | TRUE | mg/(24.h) | 0.953 | 0 |
| 3042027 | Normetanephrine Free [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.953 | 21,900 |
| 3036931 | Citrate [Mass/volume] in 24 hour Urine | LOINC | TRUE | mg/L | 0.952 | 24,320 |
| 3038056 | Oxalate [Mass/volume] in 24 hour Urine | LOINC | TRUE | mg/L | 0.952 | 9,480 |
| 3045191 | Normetanephrine [Moles/volume] in Urine | LOINC | TRUE | nmol/L | 0.950 | 0 |
| 3047189 | Immunofixation for 24 hour Urine | LOINC | TRUE |  | 0.949 | 30,790 |
| 3027328 | Cortisol Free [Moles/time] in 24 hour Urine by HPLC | LOINC | TRUE | nmol/(24.h) | 0.949 | 0 |
| 3026283 | Cortisol Free [Moles/volume] in 24 hour Urine by HPLC | LOINC | TRUE | nmol/L | 0.948 | 0 |
| 3003700 | Normetanephrine [Mass/volume] in 24 hour Urine | LOINC | TRUE | mg/L | 0.944 | 36,310 |
| 3035015 | Normetanephrine [Mass/time] in 24 hour Urine | LOINC | TRUE | ug/(24.h) | 0.941 | 78,140 |
| 3017704 | Immunofixation for Urine | LOINC | TRUE |  | 0.938 | 214,990 |
| 3030823 | Cortisol [Moles/volume] in 24 hour Urine | LOINC | TRUE | nmol/L | 0.937 | 0 |
| 3046858 | Cortisol Free [Mass/volume] in 24 hour Urine | LOINC | TRUE | ug/L | 0.936 | 7,390 |
| 3014564 | Cortisol Free [Mass/time] in 24 hour Urine | LOINC | TRUE | ug/(24.h) | 0.935 | 74,100 |
| 3020911 | Cortisol [Moles/time] in 24 hour Urine | LOINC | TRUE | nmol/(24.h) | 0.934 | 0 |
| 3026576 | Metanephrine [Moles/volume] in 24 hour Urine | LOINC | TRUE | nmol/L | 0.932 | 0 |
| 3012403 | Metanephrines [Moles/time] in 24 hour Urine | LOINC | TRUE | umol/(24.h) | 0.932 | 0 |
| 3033923 | Metanephrine [Moles/time] in 24 hour Urine | LOINC | TRUE | umol/(24.h) | 0.931 | 0 |
| 42529122 | Norovirus Ag [Presence] in Stool by Rapid immunoassay | LOINC | TRUE |  | 0.931 | 0 |
| 42869546 | Metanephrines [Moles/volume] in 24 hour Urine | LOINC | TRUE | umol/L | 0.931 | 0 |
| 3009340 | Metanephrine [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.929 | 11,300 |
| 1259627 | Norovirus Ag [Presence] in Specimen | LOINC | TRUE |  | 0.929 | 0 |
| 3016851 | Normetanephrine [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.927 | 71,820 |
| 3012602 | Metanephrines [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.926 | 13,150 |
| 3035201 | Calcium oxalate [Mass/time] in 24 hour Urine | LOINC | TRUE |  | 0.923 | 20,250 |
| 3012503 | Cortisol Free [Moles/time] in 24 hour Urine by Radioimmunoassay (RIA) | LOINC | TRUE | nmol/(24.h) | 0.916 | 0 |
| 3008295 | Osmolality of Serum or Plasma | LOINC | TRUE | mmol/kg | 0.914 | 39,991,130 |
| 3017768 | Volume [Flow] of 24 hour Urine | LOINC | TRUE | L/(24.h) | 0.914 | 200,510 |
| 40760487 | Oxalate [Mass/volume] in 12 hour Urine | LOINC | TRUE | mg/L | 0.910 | 0 |
| 3010085 | Cortisol Free [Mass/time] in 12 hour Urine | LOINC | TRUE | ug/(24.h) | 0.910 | 0 |
| 3014492 | Cortisol Free [Mass/time] in 48 hour Urine | LOINC | TRUE | ug/(24.h) | 0.910 | 0 |
| 40760455 | Citrate [Mass/volume] in 12 hour Urine | LOINC | TRUE | mg/L | 0.909 | 0 |
| 3025680 | Cortisol Free [Moles/volume] in 24 hour Urine by Radioimmunoassay (RIA) | LOINC | TRUE | nmol/L | 0.909 | 0 |
| 3042198 | Norovirus genogroup I Ag [Presence] in Stool | LOINC | TRUE |  | 0.901 | 0 |
| 40760456 | Citrate [Mass/volume] in 2 hour Urine | LOINC | TRUE | mg/L | 0.900 | 0 |
| 40760488 | Oxalate [Mass/volume] in 2 hour Urine | LOINC | TRUE | mg/L | 0.899 | 0 |
| 3050714 | Immunofixation for Cerebral spinal fluid Narrative | LOINC | TRUE |  | 0.899 | 0 |
| 1988934 | Metanephrine Free [Moles/time] in 24 hour Urine | LOINC | TRUE | mmol/(24.h) | 0.896 | 0 |
| 3026782 | Osmolality of Urine | LOINC | TRUE | mmol/kg | 0.895 | 1,849,520 |
| 3034481 | Normetanephrine [Mass/volume] in Urine | LOINC | TRUE | mg/L | 0.892 | 8,330 |
| 3049200 | Immunofixation for 24 hour Urine Narrative | LOINC | TRUE |  | 0.892 | 3,390 |
| 3044319 | Citrate [Moles/volume] in Urine | LOINC | TRUE | mmol/L | 0.891 | 0 |
| 3033554 | Citrate [Mass/volume] in Urine | LOINC | TRUE | mg/L | 0.890 | 5,680 |
| 1259564 | Norovirus genogroup II Ag [Presence] in Stool | LOINC | TRUE |  | 0.890 | 0 |
| 37160120 | Citrate molar concentration in 24 hr urine | SNOMED | TRUE |  | 0.887 | 0 |
| 37397937 | Urine volume | SNOMED | TRUE |  | 0.885 | 8,790 |
| 3037756 | Immunofixation for Serum or Plasma | LOINC | TRUE |  | 0.882 | 441,910 |
| 40760574 | Normetanephrine Free [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.881 | 34,470 |
| 648411 | Organic acids [Measurement] in Urine | LOINC | FALSE |  | 0.880 | 0 |
| 37168947 | Oxalate molar concentration in 24 hr urine | SNOMED | TRUE |  | 0.879 | 0 |
| 3007236 | Organic acids [Mass/volume] in Urine | LOINC | TRUE |  | 0.879 | 2,850 |
| 3032155 | Metanephrine Free [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.878 | 4,520 |
| 3005936 | Oxalate [Mass/volume] in Urine | LOINC | TRUE | mg/L | 0.878 | 25,130 |
| 3001204 | Oxalate [Moles/volume] in Urine | LOINC | TRUE | umol/L | 0.877 | 0 |
| 3053294 | Immunofixation for Urine Narrative | LOINC | TRUE |  | 0.874 | 10,520 |
| 3014977 | Organic acids [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.873 | 5,780 |
| 3043580 | Citrate/Creatinine [Mass Ratio] in 24 hour Urine | LOINC | TRUE | /10*9 | 0.873 | 5,800 |
| 4309124 | Serum immunofixation | SNOMED | TRUE |  | 0.871 | 11,300 |
| 4098368 | Immunofixation | SNOMED | TRUE |  | 0.870 | 0 |
| 3035870 | Volume of 24 hour Specimen | LOINC | TRUE | mL | 0.868 | 18,700 |
| 4310464 | Urine immunofixation | SNOMED | TRUE |  | 0.866 | 0 |
| 3017835 | Volume of 4 hour Urine | LOINC | TRUE | mL | 0.866 | 0 |
| 3015737 | Metanephrines [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.862 | 40,600 |
| 3011639 | Organic acids [Units/volume] in Urine | LOINC | TRUE |  | 0.860 | 0 |
| 3026434 | Volume of 12 hour Urine | LOINC | TRUE | mL | 0.859 | 0 |
| 37394139 | Other urine volume | SNOMED | TRUE |  | 0.858 | 0 |
| 3008909 | Norovirus RNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.851 | 87,530 |
| 3041917 | Immunoelectrophoresis for Cerebral spinal fluid | LOINC | TRUE |  | 0.850 | 0 |
| 3041314 | Citrate [Molar amount] in Urine collected for unspecified duration | LOINC | TRUE | mmol | 0.845 | 0 |
| 4288145 | Immunofixation electrophoresis | SNOMED | TRUE |  | 0.843 | 0 |
| 3042353 | Volume of 72 hour Urine | LOINC | TRUE | mL | 0.842 | 0 |
| 3030626 | Immunofixation for Body fluid | LOINC | TRUE |  | 0.841 | 0 |
| 3022345 | Volume of 8 hour Urine | LOINC | TRUE | mL | 0.837 | 0 |
| 3052992 | Immunofixation for Serum or Plasma Narrative | LOINC | TRUE |  | 0.835 | 39,130 |
| 3003635 | IgG [Presence] in Cerebral spinal fluid by Immunofixation | LOINC | TRUE |  | 0.834 | 0 |
| 3015162 | Norovirus [Presence] in Stool by Electron microscopy | LOINC | TRUE |  | 0.832 | 0 |
| 40760569 | Immunoelectrophoresis for 24 hour Urine | LOINC | TRUE |  | 0.830 | 0 |
| 3044503 | IgG [Presence] in 24 hour Urine by Immunofixation | LOINC | TRUE |  | 0.829 | 0 |
| 3045239 | IgM [Presence] in 24 hour Urine by Immunofixation | LOINC | TRUE |  | 0.829 | 0 |
| 3002542 | IgM [Presence] in Cerebral spinal fluid by Immunofixation | LOINC | TRUE |  | 0.829 | 0 |
| 3020381 | Volume of 2 hour Urine | LOINC | TRUE | mL | 0.824 | 0 |
| 3008284 | Rotavirus Ag [Presence] in Stool | LOINC | TRUE |  | 0.823 | 42,410 |
| 3030613 | Organic acids pattern [Interpretation] in Urine | LOINC | TRUE |  | 0.822 | 5,220 |
| 3014553 | Volume of 10 hour Urine | LOINC | TRUE | mL | 0.821 | 0 |
| 3035140 | Volume of 24 hour Stool | LOINC | TRUE | mL | 0.821 | 0 |
| 4193226 | Osmolality measurement, urine | SNOMED | TRUE |  | 0.821 | 5,086,180 |
| 37393836 | Urine organic acids | SNOMED | TRUE |  | 0.817 | 0 |
| 2212800 | Immunofixation electrophoresis; serum | CPT4 | TRUE |  | 0.817 | 7,928,790 |
| 40758035 | Norovirus genogroup I RNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.812 | 10,430 |
| 21493479 | Norovirus genogroup I+II RNA [Presence] in Stool by NAA with non-probe detection | LOINC | TRUE |  | 0.811 | 69,620 |
| 3048283 | Immunoelectrophoresis for Cerebral spinal fluid Narrative | LOINC | TRUE |  | 0.806 | 0 |
| 3035317 | IgA [Presence] in Cerebral spinal fluid by Immunofixation | LOINC | TRUE |  | 0.805 | 0 |
| 3046345 | IgM.monoclonal [Presence] in Cerebral spinal fluid by Immunofixation | LOINC | TRUE |  | 0.801 | 0 |
| 4145209 | Hourly urine volume | SNOMED | TRUE |  | 0.800 | 0 |
| 3049233 | Organic acids panel - Urine | LOINC | TRUE |  | 0.793 | 0 |
| 3015227 | Volume of 5 hour Urine | LOINC | TRUE | mL | 0.790 | 0 |
| 3050721 | Organic acids pattern [Interpretation] in Urine Narrative | LOINC | TRUE |  | 0.788 | 2,620 |
| 3006147 | Osmolality of 24 hour Urine | LOINC | TRUE | mmol/kg | 0.788 | 10,800 |
| 4260822 | Osmolality measurement, serum | SNOMED | TRUE |  | 0.784 | 113,150 |
| 4293730 | Plasma osmolality | SNOMED | TRUE |  | 0.783 | 2,390 |
| 37398646 | Urine osmolality | SNOMED | TRUE |  | 0.780 | 0 |
| 4153273 | Urine organic acid level | SNOMED | TRUE |  | 0.776 | 0 |
| 40758490 | Osmolality of Urine--baseline | LOINC | TRUE | mmol/kg | 0.775 | 0 |
| 3034739 | Osmolality of Serum or Plasma by calculated by sum of electrolytes | LOINC | TRUE | mmol/kg | 0.772 | 13,986,230 |
| 3051698 | Osmolality of Urine by calculated by sum of electrolytes | LOINC | TRUE | mmol/kg | 0.769 | 18,180 |
| 1002308 | Osmolality of Serum or Plasma--3 hours post fluid fast | LOINC | TRUE | mmol/kg | 0.767 | 0 |
| 1002022 | Osmolality of Serum or Plasma--1 hour post fluid fast | LOINC | TRUE | mmol/kg | 0.765 | 0 |
| 37392177 | Serum osmolality | SNOMED | TRUE |  | 0.763 | 0 |
| 3025742 | Calcium/Osmolality [Ratio] in Serum or Plasma | LOINC | TRUE |  | 0.762 | 0 |
| 1002018 | Osmolality of Serum or Plasma--4 hours post fluid fast | LOINC | TRUE | mmol/kg | 0.759 | 0 |
| 3004775 | Volume in Urine collected for unspecified duration | LOINC | TRUE | mL | 0.758 | 540,620 |
| 1002012 | Osmolality of Serum or Plasma--2 hours post fluid fast | LOINC | TRUE | mmol/kg | 0.756 | 0 |
| 1002133 | Osmolality of Serum or Plasma--5 hours post fluid fast | LOINC | TRUE | mmol/kg | 0.755 | 0 |
| 40760486 | Osmolality of 12 hour Urine | LOINC | TRUE | mmol/kg | 0.742 | 0 |
| 4237146 | Osmolality | SNOMED | TRUE |  | 0.742 | 0 |
| 36031493 | Protein/Osmolality [Ratio] in Urine | LOINC | TRUE | 1 | 0.740 | 0 |
| 3028160 | Osmolality of Specimen | LOINC | TRUE | mmol/kg | 0.736 | 30,430 |
| 2212501 | Osmolality; blood | CPT4 | TRUE |  | 0.716 | 4,869,150 |
| 1002040 | Osmolality of Serum or Plasma--6 hours post fluid fast | LOINC | TRUE | mmol/kg | 0.713 | 0 |
| 3016750 | Collection duration of Urine | LOINC | TRUE | h | 0.708 | 1,005,460 |
| 3015749 | Type of Urine collection method | LOINC | TRUE |  | 0.704 | 153,390 |
| 21492887 | Urine collection associated observations panel - 24 hour Urine | LOINC | TRUE |  | 0.689 | 0 |
| 3017817 | Protein [Mass] in Urine collected for unspecified duration | LOINC | TRUE | g | 0.673 | 7,700 |
| 3037052 | Creatinine [Mass/volume] in Urine collected for unspecified duration | LOINC | TRUE | mg/L | 0.667 | 299,840 |
| 3015872 | Creatinine [Molar amount] in Urine collected for unspecified duration | LOINC | TRUE | mmol | 0.662 | 4,320 |
| 3035511 | Protein [Mass/volume] in Urine collected for unspecified duration | LOINC | TRUE | mg/L | 0.661 | 154,850 |
| 4065542 | Measurement of urine volume over 6 hours | SNOMED | TRUE |  | 0.657 | 0 |
| 3024240 | Urea [Molar amount] in Urine collected for unspecified duration | LOINC | TRUE | mmol | 0.656 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 4168 | cu-aika(s) | s | s | 1457 | 669 | 93% | name+unit+values | 0 | [25080, 27060, 28320, 29460, 30420, 31440, 32490, 33780, 36000] |  |  |  | Collected urine |  | Collection duration of Urine |
| 4169 | cu-aika(s) |  |  | 102 | 98 | 7% | name+values | 32.35 | [27660, 28500, 29340, 30360, 31380, 33000, 34020, 35400, 37200] |  |  |  | Collected urine |  | Collection duration of Urine |
| 4170 | cu-tilav | ml | ml | 2549 | 1068 | 71% | name+unit+values | 0.04 | [340, 440, 550, 630, 710, 800, 950, 1100, 1350] |  | N[14] |  | Collected urine |  | Volume of Urine |
| 4171 | cu-tilav |  |  | 1023 | 703 | 29% | name+values | 22.58 | [320, 430, 500, 580, 665, 760, 870, 990, 1260] |  |  |  | Collected urine |  | Volume of Urine |
| 4172 | cu-tilavu | ml | ml | 8 | 7 | 100% | name+unit | 0 |  |  |  |  | Collected urine |  | Volume of Urine |
| 4173 | du-immfix |  |  | 3538 | 1963 | 100% | name | 100 |  |  | N[769];A[92] | dU-Immunofiksaatiotutkimus | 24-hour urine |  | Immunofixation study in 24 hour Urine |
| 4174 | du-kors-v | nmol | nmol/24h | 2523 | 1745 | 85% | name+unit+values | 0.2 | [26, 38, 50, 63, 76, 95, 121, 164, 256] | AF[30,144.07] AM[30,144.05] MF[30,144] | N[397];A[671];L[78];H[165] | dU-Kortisoli, vapaa | 24-hour urine | Free or unconjugated | Cortisol free [Moles/time] in 24 hour Urine |
| 4175 | du-kors-v | nmol/24h | nmol/24h | 86 | 78 | 3% | name+unit+values | 0 | [42.2, 51.6, 63.2, 74.2, 85.3, 94.7, 115.6, 141.6, 173.3] | AF[27.59,141.19] | A[11];H[11] | dU-Kortisoli, vapaa | 24-hour urine | Free or unconjugated | Cortisol free [Moles/time] in 24 hour Urine |
| 4176 | du-kors-v | nmol/l | nmol/l | 48 | 42 | 2% | name+unit | 0 |  | AF[30,144.65] AM[30,144.75] | N[13];A[7] | dU-Kortisoli, vapaa | 24-hour urine | Free or unconjugated | Cortisol free [Moles/volume] in 24 hour Urine |
| 4177 | du-normet | umol/24h | umol/24h | 466 | 427 | 24% | name+unit+values | 0 | [0.9, 1.1, 1.2, 1.4, 1.5, 1.7, 2, 2.3, 2.8] |  | N[24];A[57] | dU-Normetanefriini | 24-hour urine |  | Normetanephrine [Moles/time] in 24 hour Urine |
| 4178 | du-normet | umol/l | umol/l | 13 | 12 | 1% | name+unit | 0 |  |  |  | dU-Normetanefriini | 24-hour urine |  | Normetanephrine [Moles/volume] in 24 hour Urine |
| 4179 | du-oksal | mg/24h | mg/24h | 169 | 139 | 17% | name+unit+values | 1.18 | [13.4, 18.5, 23.1, 27.9, 31.7, 36, 39.8, 49, 63.2] |  | N[7];A[71] | dU-Oksalaatti | 24-hour urine |  | Oxalate [Mass/time] in 24 hour Urine |
| 4180 | du-oksal | umol/24h | umol/24h | 794 | 535 | 78% | name+unit+values | 0 | [157, 212, 253, 290, 330, 371, 429, 504, 636] | AF[46,353] AM[80,502] | N[252];A[177];H[78] | dU-Oksalaatti | 24-hour urine |  | Oxalate [Moles/time] in 24 hour Urine |
| 4181 | du-sitraat | mg/24h | mg/24h | 227 | 140 | 33% | name+unit+values | 0 | [77, 129, 205, 277, 344, 404, 466, 530, 722] |  | N[55];A[76];L[20];H[19] | dU-Sitraatti | 24-hour urine |  | Citrate [Mass/time] in 24 hour Urine |
| 4182 | du-sitraat | mmol/24h | mmol/24h | 175 | 116 | 25% | name+unit+values | 0 | [0.6, 0.8, 1.4, 1.6, 1.9, 2.2, 2.6, 3.1, 3.7] |  | N[23];A[76] | dU-Sitraatti | 24-hour urine |  | Citrate [Moles/time] in 24 hour Urine |
| 4183 | du-tilav | ml | ml | 3559 | 1921 | 89% | name+unit+values | 0.93 | [800, 1150, 1400, 1650, 1900, 2150, 2400, 2700, 3150] |  |  |  | 24-hour urine |  | Volume of 24 hour Urine |
| 4184 | du-tilav |  |  | 462 | 335 | 11% | name+values | 22.08 | [1150, 1400, 1620, 1810, 2010, 2200, 2400, 2720, 3500] |  |  |  | 24-hour urine |  | Volume of 24 hour Urine |
| 4185 | du-tilavu | ml | ml | 611 | 317 | 96% | name+unit+values | 0 | [1200, 1500, 1770, 2000, 2200, 2400, 2550, 2860, 3200] |  |  |  | 24-hour urine |  | Volume of 24 hour Urine |
| 4186 | du-tilavu |  |  | 27 | 27 | 4% | name | 44.44 |  |  |  |  | 24-hour urine |  | Volume of 24 hour Urine |
| 4187 | du-virtsam | l | l | 56 | 27 | 100% | name+unit | 0 |  |  |  |  | 24-hour urine |  | Volume of 24 hour Urine |
| 4188 | f-noroag |  |  | 1048 | 800 | 100% | name | 100 |  |  |  |  | Feces |  | Norovirus Ag [Presence] in Stool |
| 4189 | li-immfix |  |  | 19 | 15 | 100% | name | 100 |  |  | A[7] | Li-Immunofiksaatiotutkimus | Cerebrospinal fluid |  | Immunofixation study in Cerebral spinal fluid |
| 4190 | nu-osmol | mosm/kgh2o | mosm/kgh2o | 37 | 35 | 69% | name+unit | 0 |  |  | A[25];L[6] | nU-Osmolaliteetti | Night (morning) urine |  | Osmolality [Osmolality] in Urine |
| 4191 | nu-osmol |  |  | 17 | 15 | 31% | name | 52.94 |  |  |  | nU-Osmolaliteetti | Night (morning) urine |  | Osmolality [Osmolality] in Urine |
| 4192 | p-osmol | mosm/kgh2o | mosm/kgh2o | 1028 | 700 | 89% | name+unit+values | 0 | [255, 266, 276, 283, 289, 294, 298, 305, 321] |  | N[173];A[342];L[255];H[111] | P -Osmolaliteetti | Plasma |  | Osmolality [Osmolality] in Plasma |
| 4193 | p-osmol |  |  | 131 | 121 | 11% | name+values | 3.82 | [252, 262, 267, 276, 279, 288, 292, 296, 299] | AF[283.54,299.27] AM[283.67,299.33] | L[63];H[12] | P -Osmolaliteetti | Plasma |  | Osmolality [Osmolality] in Plasma |
| 4194 | s-immfix |  |  | 15667 | 9229 | 98% | name | 100 |  |  | N[1800];A[385] | S -Immunofiksaatiotutkimus | Serum |  | Immunofixation study in Serum |
| 4195 | s-normet | nmol/l | nmol/l | 8836 | 6658 | 96% | name+unit+values | 0.06 | [0.3, 0.4, 0.4, 0.5, 0.6, 0.6, 0.7, 0.9, 1.1] | AF[0,0.9] AM[0,0.9] MF[,0.9] MM[,0.9] | N[1994];A[1120];H[433] | S -Normetanefriini | Serum |  | Normetanephrine [Moles/volume] in Serum or Plasma |
| 4196 | s-normet | umol/l | umol/l | 10 | 7 | 0% | name+unit | 0 |  |  |  | S -Normetanefriini | Serum |  | Normetanephrine [Moles/volume] in Serum or Plasma |
| 4197 | s-normet |  |  | 321 | 298 | 4% | name+values | 19.94 | [0.3, 0.4, 0.5, 0.5, 0.6, 0.7, 0.8, 1, 1.2] | AF[0,0.9] AM[0,0.9] | N[33];A[45];H[20] | S -Normetanefriini | Serum |  | Normetanephrine [Moles/volume] in Serum or Plasma |
| 4198 | s-osmol | mosm/kgh2o | mosm/kgh2o | 5706 | 3865 | 87% | name+unit+values | 0.12 | [254, 264, 272, 279, 285, 289, 292, 296, 302] | AF[284.68,299.97] AM[284.77,299.97] MF[285,300] MM[285,300] | N[437];A[2770];L[333];H[94] | S -Osmolaliteetti | Serum |  | Osmolality [Osmolality] in Serum or Plasma |
| 4199 | s-osmol |  |  | 815 | 675 | 12% | name+values | 19.39 | [255, 263, 267, 272, 277, 283, 288, 292, 297] | AF[282,299.97] AM[281.87,299.94] | N[30];A[321];L[108];H[27] | S -Osmolaliteetti | Serum |  | Osmolality [Osmolality] in Serum or Plasma |
| 4200 | u-immfix |  |  | 3801 | 2298 | 100% | name | 100 |  |  | N[147];A[16] | U -Immunofiksaatiotutkimus | Urine |  | Immunofixation study in Urine |
| 4201 | u-orgah |  |  | 128 | 111 | 94% | name | 100 |  |  | N[19] | U -Orgaaniset hapot, semikvantitatiivinen | Urine |  | Organic acids [Presence] in Urine |
| 4202 | u-osmest | mosm/kgh2o | mosm/kgh2o | 100007 | 33720 | 98% | name+unit+values | 0.24 | [262, 327, 378, 425, 476, 526, 584, 660, 768] | AF[50,1200] AM[50,1200] MF[50,1200] MM[50,1200] | N[3091];A[90] |  | Urine |  | Osmolality [Osmolality] in Urine |
| 4203 | u-osmest |  |  | 2326 | 1932 | 2% | name | 100 |  | AF[50,1200] AM[50,1200] MF[50,1200] MM[50,1200] | N[22] |  | Urine |  | Osmolality [Osmolality] in Urine |
| 4204 | u-osmoest | mosm/kgh2o | mosm/kgh2o | 31197 | 8629 | 63% | name+unit+values | 0 | [335, 440, 520, 550, 630, 700, 740, 850, 1000] | AF[493.59,1200] AM[496.32,1200] MF[500,] MM[500,] | N[9518];A[7922] |  | Urine |  | Osmolality [Osmolality] in Urine |
| 4205 | u-osmoest | mosm/l | mosm/kgh2o | 14299 | 5124 | 29% | name+unit+values | 0.03 | [170, 300, 340, 380, 460, 550, 590, 720, 840] | AF[400,] AM[400,] | N[2032];A[6170] |  | Urine |  | Osmolality [Osmolality] in Urine |
| 4206 | u-osmoest |  |  | 1464 | 1149 | 3% | name | 100 |  | AF[445.92,] AM[462.2,1200] | N[89];A[6] |  | Urine |  | Osmolality [Osmolality] in Urine |
| 4207 | u-osmoie | mosm/kgh2o | mosm/kgh2o | 281 | 129 | 47% | name+unit+values | 0 | [284, 353, 396, 429, 457, 508, 552, 619, 721] |  | A[11] |  | Urine |  | Osmolality [Osmolality] in Urine |
| 4208 | u-osmoie |  |  | 323 | 260 | 53% | name+values | 13.93 | [402, 448, 508, 553, 597, 656, 711, 793, 944] | AF[233.33,900] AM[281.82,900] | N[52] |  | Urine |  | Osmolality [Osmolality] in Urine |
| 4209 | u-osmol | mosm/kgh2o | mosm/kgh2o | 11357 | 8195 | 97% | name+unit+values | 0.09 | [172, 230, 278, 321, 367, 415, 471, 543, 642] | AF[60.45,1199.21] AM[57.64,1198.98] MF[50,1200] MM[50,1200] | N[2580];A[1086];L[45];LL[11] | U -Osmolaliteetti | Urine |  | Osmolality [Osmolality] in Urine |
| 4210 | u-osmol |  |  | 350 | 288 | 3% | name | 100 |  | AF[50,1200] AM[59.62,1200] | N[13];A[57] | U -Osmolaliteetti | Urine |  | Osmolality [Osmolality] in Urine |
| 4211 | u-osmole | mosm/kgh2o | mosm/kgh2o | 84024 | 35853 | 90% | name+unit+values | 0 | [347, 419, 474, 525, 573, 628, 687, 762, 869] | AF[197.95,900] AM[178.91,900] MF[175,900] MM[150,900] | N[1170];A[267] |  | Urine |  | Osmolality [Osmolality] in Urine |
| 4212 | u-osmole |  |  | 9240 | 6527 | 10% | name | 100 |  | AF[187.18,900] AM[168.57,900] | N[1059];A[12] |  | Urine |  | Osmolality [Osmolality] in Urine |

