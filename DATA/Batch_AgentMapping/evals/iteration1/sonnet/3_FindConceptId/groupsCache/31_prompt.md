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
Here is group 31.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3031248 | Chloride [Moles/volume] in Arterial blood | LOINC | TRUE | mmol/L | 1.000 | 534,400 |
| 3014576 | Chloride [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 1.000 | 394,272,380 |
| 3005757 | Coagulation factor V activity actual/normal in Platelet poor plasma by Coagulation assay | LOINC | TRUE | % | 1.000 | 14,530 |
| 3004409 | Coagulation factor X activity actual/normal in Platelet poor plasma by Coagulation assay | LOINC | TRUE | % | 1.000 | 7,810 |
| 3000620 | Complement C3 [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 1.000 | 1,461,830 |
| 3045762 | Complement C3d [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 1.000 | 1,620 |
| 3017766 | Complement C4 [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 1.000 | 1,555,450 |
| 3044416 | Complement C4 [Mass/volume] in Pleural fluid | LOINC | TRUE | mg/L | 1.000 | 0 |
| 3017935 | Complement C4d [Mass/volume] in Plasma | LOINC | TRUE | mg/L | 1.000 | 0 |
| 3022948 | Iron [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 1.000 | 324,020 |
| 3016436 | Lactate dehydrogenase [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE |  | 1.000 | 11,396,950 |
| 3035880 | pH of Pleural fluid | LOINC | TRUE | [pH] | 1.000 | 82,250 |
| 3003458 | Phosphate [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 1.000 | 2,606,590 |
| 3023103 | Potassium [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 1.000 | 421,865,550 |
| 3010015 | Selenium [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 1.000 | 0 |
| 3020717 | Zinc [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 1.000 | 29,220 |
| 3036669 | Protein S actual/normal in Platelet poor plasma by Coagulation assay | LOINC | TRUE | % | 0.971 | 118,250 |
| 46235078 | Potassium [Moles/volume] in Serum, Plasma or Blood | LOINC | TRUE | mmol/L | 0.966 | 3,040,140 |
| 3022126 | Complement C3b [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.966 | 0 |
| 40761055 | Complement C4c [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.965 | 2,670 |
| 3000581 | Complement C3c [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.964 | 12,770 |
| 3005783 | Lactate dehydrogenase 1 [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.964 | 1,060 |
| 40758355 | Pancreatic polypeptide [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 0.962 | 0 |
| 3017861 | Lactate dehydrogenase 2 [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.959 | 21,760 |
| 46235783 | Chloride [Moles/volume] in Serum, Plasma or Blood | LOINC | TRUE | mmol/L | 0.955 | 1,125,480 |
| 3030959 | Coagulation factor X activity actual/normal in Platelet poor plasma by Chromogenic method | LOINC | TRUE | % | 0.954 | 4,170 |
| 3006769 | Lactate dehydrogenase 3 [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.949 | 0 |
| 3021348 | Complement C4 [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[arb'U]/L | 0.948 | 11,060 |
| 3025124 | Lactate dehydrogenase 4 [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.945 | 0 |
| 3022250 | Lactate dehydrogenase [Enzymatic activity/volume] in Serum or Plasma by Lactate to pyruvate reaction | LOINC | TRUE | U/L | 0.944 | 16,976,410 |
| 3027010 | Lactate dehydrogenase 5 [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.942 | 0 |
| 46234781 | Complement C4 [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.940 | 0 |
| 3019250 | Coagulation factor VIII activity actual/normal in Platelet poor plasma by Coagulation assay | LOINC | TRUE | % | 0.938 | 358,790 |
| 3011547 | Coagulation factor VII activity actual/normal in Platelet poor plasma by Coagulation assay | LOINC | TRUE | % | 0.936 | 8,740 |
| 3002348 | Coagulation factor XII activity actual/normal in Platelet poor plasma by Coagulation assay | LOINC | TRUE | % | 0.935 | 6,310 |
| 3002400 | Iron [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.934 | 16,730,830 |
| 3005225 | Lactate dehydrogenase [Enzymatic activity/volume] in Serum or Plasma by Pyruvate to lactate reaction | LOINC | TRUE | U/L | 0.929 | 404,010 |
| 3001850 | Coagulation factor XI activity actual/normal in Platelet poor plasma by Coagulation assay | LOINC | TRUE | % | 0.925 | 10,350 |
| 3023945 | Coagulation factor V Ag actual/normal in Platelet poor plasma by Immunoassay | LOINC | TRUE | % | 0.925 | 0 |
| 3034141 | Complement C3a [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.923 | 7,860 |
| 3046135 | Complement C4 [Mass/volume] in Pericardial fluid | LOINC | TRUE | mg/L | 0.921 | 0 |
| 3043323 | Complement C3 [Mass/volume] in Pleural fluid | LOINC | TRUE | mg/L | 0.919 | 0 |
| 3019652 | Selenium [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.918 | 47,590 |
| 3007869 | Lactate dehydrogenase [Enzymatic activity/volume] in Specimen | LOINC | TRUE | U/L | 0.917 | 150,490 |
| 3020783 | Coagulation factor X Ag actual/normal in Platelet poor plasma by Immunoassay | LOINC | TRUE | % | 0.917 | 0 |
| 3001793 | Complement C2 [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.916 | 8,240 |
| 3020287 | Protein C actual/normal in Platelet poor plasma by Coagulation assay | LOINC | TRUE | % | 0.913 | 80,090 |
| 3017394 | Zinc [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.910 | 272,840 |
| 3011904 | Phosphate [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.909 | 54,640,470 |
| 21491252 | Selenium [Moles/volume] in Blood | LOINC | TRUE | umol/L | 0.909 | 0 |
| 649040 | Complement C4 [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.909 | 0 |
| 3002818 | Complement C1s [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.907 | 0 |
| 3001036 | Coagulation factor VII+Coagulation factor X actual/normal in Platelet poor plasma by Coagulation assay | LOINC | TRUE | % | 0.907 | 0 |
| 3005075 | Coagulation factor X+Acarboxy Ag actual/normal in Platelet poor plasma by Immunoassay | LOINC | TRUE | % | 0.907 | 0 |
| 3043668 | Complement C4d [Mass/volume] in Plasma by Immunoassay | LOINC | TRUE | mg/L | 0.905 | 0 |
| 3018572 | Chloride [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.905 | 6,720,790 |
| 3017692 | Complement C5 [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.904 | 1,420 |
| 3016213 | Lactate dehydrogenase 2 [Enzymatic activity/volume] in Serum or Plasma by Electrophoresis | LOINC | TRUE | U/L | 0.902 | 0 |
| 3019599 | Protein S actual/normal in Platelet poor plasma by Chromogenic method | LOINC | TRUE | % | 0.901 | 19,870 |
| 3005353 | Prothrombin activity actual/normal in Platelet poor plasma by Coagulation assay | LOINC | TRUE | % | 0.900 | 359,320 |
| 3045531 | Complement C3 and C4 panel [Mass/volume] - Serum or Plasma | LOINC | TRUE |  | 0.900 | 5,670 |
| 3046437 | Complement C4 [Mass/volume] in Peritoneal fluid | LOINC | TRUE | mg/L | 0.898 | 0 |
| 3026785 | Coagulation factor VII activity actual/normal [Molar ratio] in Platelet poor plasma by Coagulation assay | LOINC | TRUE | % | 0.898 | 0 |
| 3037201 | Protein S Ag actual/normal in Platelet poor plasma by Immunoassay | LOINC | TRUE | % | 0.896 | 48,140 |
| 3002695 | Complement C4 [Mass/volume] in Body fluid | LOINC | TRUE | mg/L | 0.896 | 0 |
| 3050998 | Immune Complex C3d [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.892 | 1,170 |
| 3019696 | Complement C4 [Mass/volume] in Synovial fluid | LOINC | TRUE | g/L | 0.892 | 0 |
| 3004689 | Complement C3 [Mass/volume] in Body fluid | LOINC | TRUE | mg/L | 0.890 | 0 |
| 3035285 | Chloride [Moles/volume] in Venous blood | LOINC | TRUE | mmol/L | 0.889 | 4,788,950 |
| 3018913 | Phosphate [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.887 | 0 |
| 37174187 | Complement C3d mass concentration in plasma | SNOMED | TRUE |  | 0.886 | 0 |
| 3005456 | Potassium [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.885 | 7,525,580 |
| 645187 | Iron [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.884 | 0 |
| 3020629 | Protein S Free Ag actual/normal in Platelet poor plasma by Immunoassay | LOINC | TRUE | % | 0.883 | 41,160 |
| 3023589 | Pancreatic polypeptide [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.878 | 2,670 |
| 3024920 | Potassium [Moles/volume] in Serum or Plasma --3rd specimen | LOINC | TRUE | mmol/L | 0.877 | 0 |
| 3018418 | pH of Serum or Plasma | LOINC | TRUE | [pH] | 0.874 | 2,714,570 |
| 3009024 | Chloride [Moles/volume] in Specimen | LOINC | TRUE | mmol/L | 0.873 | 34,820 |
| 3039964 | Chloride [Moles/volume] in Capillary blood | LOINC | TRUE | mmol/L | 0.873 | 78,560 |
| 3013294 | Phosphate [Moles/volume] in Specimen | LOINC | TRUE | mmol/L | 0.871 | 3,840 |
| 3002346 | Protein S [Units/volume] in Platelet poor plasma by Coagulation assay | LOINC | TRUE | 10*3.[iU]/L | 0.871 | 52,420 |
| 36305238 | Potassium goal [Moles/volume] Serum or Plasma | LOINC | TRUE |  | 0.870 | 0 |
| 3013098 | Potassium [Moles/volume] in Specimen | LOINC | TRUE | mmol/L | 0.869 | 33,200 |
| 3032482 | Selenium [Moles/volume] in Urine | LOINC | TRUE | umol/L | 0.868 | 0 |
| 3041354 | Potassium [Moles/volume] in Venous blood | LOINC | TRUE | mmol/L | 0.867 | 4,832,210 |
| 3009214 | Lutropin [Units/volume] in Serum or Plasma | LOINC | TRUE | [iU]/L | 0.866 | 2,042,340 |
| 3039651 | Potassium [Moles/volume] in Serum or Plasma --pre dialysis | LOINC | TRUE | mmol/L | 0.863 | 5,800 |
| 646935 | Zinc [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.862 | 0 |
| 3052010 | Complement C3c [Mass/volume] in Body fluid | LOINC | TRUE | g/L | 0.862 | 0 |
| 3046728 | Iron [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.861 | 2,930 |
| 3024380 | Potassium [Moles/volume] in Serum or Plasma --2nd specimen | LOINC | TRUE | mmol/L | 0.860 | 0 |
| 3010424 | Ferritin [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 0.859 | 132,980 |
| 3045920 | Complement C3 [Mass/volume] in Pericardial fluid | LOINC | TRUE | mg/L | 0.858 | 0 |
| 40759093 | Phosphate [Moles/volume] in Serum or Plasma --post dialysis | LOINC | TRUE | mmol/L | 0.856 | 0 |
| 3002022 | Protein C Ag actual/normal in Platelet poor plasma by Immunoassay | LOINC | TRUE | % | 0.856 | 40,750 |
| 649431 | Phosphate [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.855 | 0 |
| 3030251 | pH of Pleural fluid by Test strip | LOINC | TRUE | [pH] | 0.855 | 0 |
| 3043409 | Potassium [Moles/volume] in Arterial blood | LOINC | TRUE | mmol/L | 0.854 | 4,817,960 |
| 3037384 | Protein C actual/normal in Platelet poor plasma by Chromogenic method | LOINC | TRUE | % | 0.851 | 29,520 |
| 3007042 | Complement iC3 [Mass/volume] in Plasma | LOINC | TRUE |  | 0.848 | 0 |
| 3046746 | Zinc [Moles/volume] in Specimen | LOINC | TRUE | umol/L | 0.847 | 0 |
| 3039627 | Selenium [Moles/volume] in Red Blood Cells | LOINC | TRUE | umol/L | 0.846 | 0 |
| 3044223 | Zinc [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.846 | 0 |
| 3021862 | Iron [Interpretation] in Serum or Plasma | LOINC | TRUE |  | 0.845 | 78,030 |
| 3032491 | Iron [Mass/volume] in Serum or Plasma --1st specimen | LOINC | TRUE | ug/L | 0.842 | 0 |
| 36031546 | Pancreatic polypeptide [Mass/volume] in Serum or Plasma --fasting | LOINC | TRUE | ng/L | 0.840 | 0 |
| 3002903 | Transferrin [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.840 | 35,660 |
| 3052662 | Ceruloplasmin [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.839 | 0 |
| 3046784 | Complement C3 [Mass/volume] in Peritoneal fluid | LOINC | TRUE | mg/L | 0.838 | 0 |
| 3013194 | Chloride [Moles/volume] in Body fluid | LOINC | TRUE | mmol/L | 0.838 | 350,670 |
| 37155453 | Selenium molar concentration in serum | SNOMED | TRUE |  | 0.837 | 0 |
| 42529220 | Lutropin [Units/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | [iU]/L | 0.836 | 25,920 |
| 3007733 | Chloride [Moles/volume] in Urine | LOINC | TRUE | mmol/L | 0.834 | 1,267,800 |
| 3031053 | Iron [Mass/volume] in Serum or Plasma --5th specimen | LOINC | TRUE | ug/L | 0.833 | 0 |
| 3022420 | Complement C4a [Mass/volume] in Plasma | LOINC | TRUE | mg/L | 0.833 | 21,030 |
| 1761323 | Chloride [Moles/volume] in Mixed venous blood | LOINC | TRUE | mmol/L | 0.833 | 0 |
| 3026160 | Phosphate [Moles/volume] in Body fluid | LOINC | TRUE | mmol/L | 0.832 | 0 |
| 3008152 | Bicarbonate [Moles/volume] in Arterial blood | LOINC | TRUE | mmol/L | 0.829 | 24,831,800 |
| 3004706 | Phosphoserine [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.828 | 4,340 |
| 37170947 | Pancreatic polypeptide mass concentration in plasma | SNOMED | TRUE |  | 0.826 | 0 |
| 3022229 | Phosphate [Moles/volume] in Urine | LOINC | TRUE | mmol/L | 0.825 | 16,340 |
| 3011306 | Selenium [Mass/volume] in Blood | LOINC | TRUE | ug/L | 0.822 | 10,440 |
| 40757500 | Chloride [Moles/volume] in Serum or Plasma --post dialysis | LOINC | TRUE | mmol/L | 0.821 | 6,590 |
| 3010421 | pH of Blood | LOINC | TRUE | [pH] | 0.820 | 3,403,090 |
| 3043112 | pH of Pericardial fluid | LOINC | TRUE | [pH] | 0.820 | 3,100 |
| 4136739 | Pleural fluid pH measurement | SNOMED | TRUE |  | 0.817 | 0 |
| 37151686 | Selenium molar concentration in plasma | SNOMED | TRUE |  | 0.816 | 0 |
| 3015377 | Calcium [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.814 | 6,801,420 |
| 3013059 | Manganese [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.814 | 0 |
| 3009201 | Thyrotropin [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*-3.[iU]/L | 0.809 | 78,070,970 |
| 37172664 | PP (pancreatic polypeptide) molar concentration in serum | SNOMED | TRUE |  | 0.808 | 0 |
| 3051732 | Lutropin [Units/volume] in Serum or Plasma --pre 100 ug luteinizing releasing hormone IV | LOINC | TRUE | [iU]/L | 0.806 | 0 |
| 3018171 | Choriogonadotropin [Units/volume] in Serum or Plasma | LOINC | TRUE | [iU]/L | 0.806 | 8,059,370 |
| 3001186 | Copper [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.804 | 10,320 |
| 3045527 | Zinc [Moles/volume] in Urine | LOINC | TRUE | nmol/L | 0.803 | 0 |
| 37172760 | Luteinising hormone arbitrary concentration in serum | SNOMED | TRUE |  | 0.803 | 0 |
| 3036078 | Lutropin [Moles/volume] in Serum or Plasma | LOINC | TRUE |  | 0.801 | 150,640 |
| 3025119 | Lutropin [Units/volume] in Serum or Plasma --baseline | LOINC | TRUE | [iU]/L | 0.801 | 0 |
| 36032414 | Pancreatic polypeptide [Mass/volume] in Serum or Plasma --10M post sham feeding | LOINC | TRUE | ng/L | 0.800 | 0 |
| 3021387 | Prolactin [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*-3.[iU]/L | 0.800 | 79,800 |
| 3001560 | Silver [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.797 | 0 |
| 3024897 | Lutropin [Units/volume] in Serum or Plasma --1 hour post 100 ug luteinizing releasing hormone IV | LOINC | TRUE | [iU]/L | 0.795 | 0 |
| 36032407 | Pancreatic polypeptide [Mass/volume] in Serum or Plasma --25M post sham feeding | LOINC | TRUE | ng/L | 0.794 | 0 |
| 3012095 | Magnesium [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.794 | 4,765,280 |
| 3035138 | Selenium [Mass/volume] in Specimen | LOINC | TRUE | ug/L | 0.794 | 0 |
| 36031916 | Pancreatic polypeptide [Mass/volume] in Serum or Plasma --15M post sham feeding | LOINC | TRUE | ng/L | 0.793 | 0 |
| 36031351 | Pancreatic polypeptide [Mass/volume] in Serum or Plasma --30M post sham feeding | LOINC | TRUE | ng/L | 0.793 | 0 |
| 36031951 | Pancreatic polypeptide [Mass/volume] in Serum or Plasma --5M post sham feeding | LOINC | TRUE | ng/L | 0.792 | 0 |
| 3023037 | pH of Peritoneal fluid | LOINC | TRUE | [pH] | 0.789 | 68,040 |
| 3018672 | pH of Body fluid | LOINC | TRUE | [pH] | 0.762 | 3,876,790 |
| 3009343 | pH of Capillary blood | LOINC | TRUE | [pH] | 0.758 | 682,320 |
| 3012544 | pH of Venous blood | LOINC | TRUE | [pH] | 0.751 | 1,537,530 |
| 1616438 | pH of Central venous blood | LOINC | TRUE | [pH] | 0.738 | 0 |
| 21493904 | pH of Lower respiratory specimen | LOINC | TRUE | [pH] | 0.736 | 0 |
| 3019977 | pH of Arterial blood | LOINC | TRUE | [pH] | 0.732 | 28,990,570 |
| 3008065 | pH of Synovial fluid | LOINC | TRUE | [pH] | 0.732 | 8,110 |
| 3038908 | pH of Blood product unit | LOINC | TRUE | [pH] | 0.730 | 0 |
| 40770970 | pH of Pericardial fluid by Test strip | LOINC | TRUE | [pH] | 0.729 | 0 |
| 3012388 | pH of Mixed venous blood | LOINC | TRUE | [pH] | 0.729 | 409,190 |
| 3016098 | Osmolality of Pleural fluid | LOINC | TRUE | mmol/kg | 0.723 | 0 |
| 40485069 | Measurement of pH of plasma of arterial blood specimen at 37 degrees Celsius | SNOMED | TRUE |  | 0.714 | 0 |
| 3017758 | pH of Cerebral spinal fluid | LOINC | TRUE | [pH] | 0.706 | 70,670 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 713 | ap-cl | mmol/l | mmol/l | 271 | 208 | 76% | name+unit+values | 0 | [96, 102, 104, 106, 107, 109, 110, 111, 114] |  | A[141] |  |  | Clearance | Chloride [Moles/volume] in Arterial blood |
| 714 | ap-cl |  |  | 84 | 81 | 24% | name | 100 |  |  |  |  |  | Clearance | Chloride [Moles/volume] in Arterial blood |
| 715 | p-c3 | g/l | g/l | 15252 | 8809 | 95% | name+unit+values | 0.05 | [0.75, 0.87, 0.95, 1.03, 1.1, 1.18, 1.26, 1.36, 1.5] | AF[0.73,1.46] AM[0.73,1.45] MF[0.71,1.41] MM[0.71,1.41] | N[1418];A[2814];L[327];H[357] | P -Komplementti C3 | Plasma |  | Complement C3 [Mass/volume] in Serum or Plasma |
| 716 | p-c3 |  |  | 757 | 655 | 5% | name+values | 9.51 | [0.8, 0.89, 0.96, 1.02, 1.1, 1.15, 1.23, 1.33, 1.48] | AF[0.7,1.39] AM[0.7,1.4] | N[6];A[121];L[7];H[16] | P -Komplementti C3 | Plasma |  | Complement C3 [Mass/volume] in Serum or Plasma |
| 717 | p-c3d |  |  | 15 | 13 | 100% | name | 13.33 |  |  | H[8] |  | Plasma |  | Complement C3d [Mass/volume] in Serum or Plasma |
| 718 | p-c4 | g/l | g/l | 14858 | 8584 | 94% | name+unit+values | 0.23 | [0.1, 0.13, 0.16, 0.18, 0.2, 0.22, 0.24, 0.27, 0.31] | AF[0.12,0.35] AM[0.12,0.35] MF[0.12,0.34] MM[0.12,0.34] | N[1626];A[2235];L[375];H[105] | P -Komplementti C4 | Plasma |  | Complement C4 [Mass/volume] in Serum or Plasma |
| 719 | p-c4 |  |  | 983 | 726 | 6% | name+values | 33.57 | [0.1, 0.14, 0.17, 0.19, 0.2, 0.23, 0.25, 0.28, 0.32] | AF[0.12,0.34] AM[0.12,0.34] | N[9];A[291];L[76];H[12] | P -Komplementti C4 | Plasma |  | Complement C4 [Mass/volume] in Serum or Plasma |
| 720 | p-c4d | mg/l | mg/l | 6 | 6 | 29% | name+unit | 0 |  |  |  |  | Plasma |  | Complement C4d [Mass/volume] in Plasma |
| 721 | p-c4d |  |  | 15 | 13 | 71% | name | 6.67 |  |  |  |  | Plasma |  | Complement C4d [Mass/volume] in Plasma |
| 722 | p-cl | mmol/l | mmol/l | 456928 | 58130 | 100% | name+unit+values | 0.01 | [98, 101, 103, 104, 105, 107, 108, 109, 111] | AF[98.17,110.98] AM[98.27,110.97] MF[93.88,112.47] MM[93.59,112.66] | N[228595];A[21642];L[31166];LL[402];H[31980];HH[16] | P -Kloridi | Plasma | Clearance | Chloride [Moles/volume] in Serum or Plasma |
| 723 | p-cl: | mmol/l | mmol/l | 616 | 280 | 100% | name+unit+values | 0 | [99, 102, 104, 105, 106, 107, 108, 109, 111] |  | A[100] |  | Plasma |  | Chloride [Moles/volume] in Serum or Plasma |
| 724 | p-fe | umol/l | umol/l | 2840 | 1754 | 79% | name+unit+values | 0 | [5.5, 7.7, 9.5, 11.2, 13.2, 14.9, 16.9, 19.4, 23.3] | AF[9,34] AM[9,34] MF[9,34] | A[211];L[584];H[45] |  | Plasma |  | Iron [Moles/volume] in Serum or Plasma |
| 725 | p-fe |  |  | 760 | 564 | 21% | name+values | 35.66 | [5.1, 6.8, 8.6, 10, 12.2, 14, 16.4, 19.5, 23.5] |  | L[162];H[13] |  | Plasma |  | Iron [Moles/volume] in Serum or Plasma |
| 726 | p-fv | % | % | 7244 | 3039 | 96% | name+unit+values | 0.04 | [44, 59, 70, 80, 90, 100, 111, 123, 140] | AF[66.34,139.89] AM[66.09,139.98] MF[65.67,140] MM[66.07,140] | N[1716];A[1556];L[886];H[275] | P -Hyytymistekijä V | Plasma |  | Coagulation factor V activity actual/normal in Platelet poor plasma by Coagulation assay |
| 727 | p-fv |  |  | 266 | 235 | 4% | name+values | 40.98 | [69, 81, 89, 96, 101, 105, 112, 120, 134] | AF[73.98,139.22] AM[72.89,139.56] | N[14];A[46];L[7] | P -Hyytymistekijä V | Plasma |  | Coagulation factor V activity actual/normal in Platelet poor plasma by Coagulation assay |
| 728 | p-fx | % | % | 932 | 789 | 48% | name+unit+values | 0.32 | [46, 65, 76, 83, 91, 98, 105, 112, 123] | AF[74.73,133.2] AM[75,134] | N[89];A[223];L[81] | P -Hyytymistekijä X | Plasma |  | Coagulation factor X activity actual/normal in Platelet poor plasma by Coagulation assay |
| 729 | p-fx |  |  | 997 | 924 | 52% | name+values | 88.06 | [66, 79, 83, 90, 95, 99, 106, 113, 121] | AF[73.19,128.56] AM[75,134] | N[228];A[20] | P -Hyytymistekijä X | Plasma |  | Coagulation factor X activity actual/normal in Platelet poor plasma by Coagulation assay |
| 730 | p-k. | mmol/l | mmol/l | 1513 | 743 | 100% | name+unit+values | 0 | [3.5, 3.7, 3.8, 3.9, 4, 4.1, 4.2, 4.4, 4.6] | AF[3.3,4.9] | A[87] |  | Plasma |  | Potassium [Moles/volume] in Serum or Plasma |
| 731 | p-k: | mmol/l | mmol/l | 625 | 280 | 100% | name+unit+values | 0 | [3.5, 3.7, 3.9, 4, 4.1, 4.3, 4.5, 4.6, 4.9] |  | A[85] |  | Plasma |  | Potassium [Moles/volume] in Serum or Plasma |
| 732 | p-kp | mmol/l | mmol/l | 346 | 110 | 100% | name+unit+values | 0 | [3.4, 3.6, 3.7, 3.8, 3.9, 4, 4.1, 4.3, 4.6] | AF[3.5,4.8] AM[3.5,4.8] | N[299];L[37];H[10] |  | Plasma |  | Potassium [Moles/volume] in Serum or Plasma |
| 733 | p-ld | u/l | u/l | 239597 | 53783 | 99% | name+unit+values | 0.04 | [166, 183, 197, 211, 226, 243, 267, 308, 410] | AF[111.81,234.06] AM[112.3,236.76] | N[47600];A[77170];L[287];H[31227] | P -Laktaattidehydrogenaasi | Plasma |  | Lactate dehydrogenase [Enzymatic activity/volume] in Serum or Plasma |
| 734 | p-ld |  |  | 3166 | 1810 | 1% | name | 100 |  | AF[110.58,232.52] AM[110.5,231.95] | N[120];A[727];H[30] | P -Laktaattidehydrogenaasi | Plasma |  | Lactate dehydrogenase [Enzymatic activity/volume] in Serum or Plasma |
| 735 | p-lh | u/l | u/l | 4926 | 3708 | 81% | name+unit+values | 0 | [2.7, 4, 5, 6, 7.2, 8.7, 11.1, 17, 31] | AF[7.3,55.52] AM[1.7,8.6] | N[418];A[734];L[15];H[54] | P -Luteinisoiva hormoni | Plasma |  | Luteinizing hormone [Units/volume] in Serum or Plasma |
| 736 | p-lh |  |  | 1128 | 918 | 19% | name+values | 19.15 | [2.8, 4, 5, 6, 7.1, 8.8, 11, 16, 27] | AF[7.7,59] AM[1.7,8.6] | N[25];A[315];L[10];H[8] | P -Luteinisoiva hormoni | Plasma |  | Luteinizing hormone [Units/volume] in Serum or Plasma |
| 737 | p-ph |  |  | 8494 | 5051 | 100% | name+values | 5.14 | [7.33, 7.35, 7.37, 7.38, 7.39, 7.4, 7.41, 7.43, 7.45] |  | N[1532];A[33] |  | Plasma |  | pH of Plasma |
| 738 | p-pi | mmol/l | mmol/l | 199521 | 29258 | 99% | name+unit+values | 0 | [0.74, 0.87, 0.96, 1.05, 1.13, 1.22, 1.34, 1.5, 1.78] | AF[0.76,1.41] AM[0.71,1.29] MF[1.18,1.85] MM[1.18,1.83] | N[53414];A[39531];L[10522];H[25642];HH[7] | P -Fosfaatti, epäorgaaninen | Plasma |  | Phosphate [Moles/volume] in Serum or Plasma |
| 739 | p-pi |  |  | 2778 | 968 | 1% | name | 100 |  | AF[0.76,1.41] AM[0.71,1.31] MF[0.84,1.48] | N[19];A[1107];L[23] | P -Fosfaatti, epäorgaaninen | Plasma |  | Phosphate [Moles/volume] in Serum or Plasma |
| 740 | p-pp | pmol/l | pmol/l | 96 | 41 | 86% | name+unit | 0 |  |  | N[30];A[19] | P -Haimaperäinen peptidi | Plasma |  | Pancreatic polypeptide [Moles/volume] in Plasma |
| 741 | p-pp |  |  | 16 | 13 | 14% | name | 100 |  |  | N[6] | P -Haimaperäinen peptidi | Plasma |  | Pancreatic polypeptide [Moles/volume] in Plasma |
| 742 | p-ps | % | % | 1650 | 1581 | 79% | name+unit+values | 0.06 | [65, 77, 83, 90, 96, 101, 109, 116, 130] | AF[57,103] AM[72,139] MF[57,103] | N[20];A[468];L[9];H[18] | P -Proteiini S | Plasma | Basic screening | Protein S activity actual/normal in Platelet poor plasma by Coagulation assay |
| 743 | p-ps |  |  | 443 | 425 | 21% | name+values | 28.67 | [68, 79, 88, 94, 100, 107, 113, 121, 132] | AF[57,103] AM[72,139] | A[119];L[30];H[16] | P -Proteiini S | Plasma | Basic screening | Protein S activity actual/normal in Platelet poor plasma by Coagulation assay |
| 744 | p-se | umol/l | umol/l | 1210 | 608 | 95% | name+unit+values | 0.08 | [0.92, 1.06, 1.16, 1.24, 1.31, 1.38, 1.46, 1.55, 1.7] | AF[0.66,1.52] AM[0.64,1.52] | N[293];A[198];H[219] | P -Seleeni | Plasma |  | Selenium [Moles/volume] in Serum or Plasma |
| 745 | p-se |  |  | 58 | 48 | 5% | name | 43.1 |  | AF[0.75,1.52] |  | P -Seleeni | Plasma |  | Selenium [Moles/volume] in Serum or Plasma |
| 746 | p-zn | umol/l | umol/l | 4140 | 2587 | 93% | name+unit+values | 0.19 | [8.6, 9.6, 10.3, 11, 11.7, 12.1, 13, 14, 15.8] | AF[9.27,20.71] AM[10.94,23.18] | N[1306];A[718];L[167];H[66] | P -Sinkki | Plasma |  | Zinc [Moles/volume] in Serum or Plasma |
| 747 | p-zn |  |  | 296 | 244 | 7% | name+values | 32.43 | [7.5, 9, 10, 11, 11.6, 12, 12.5, 13, 14.1] | AF[9.29,21.2] AM[11.06,23.46] | N[35];A[52];L[6] | P -Sinkki | Plasma |  | Zinc [Moles/volume] in Serum or Plasma |
| 748 | pf-c4 | g/l | g/l | 131 | 116 | 70% | name+unit+values | 2.29 | [0.02, 0.03, 0.04, 0.05, 0.06, 0.08, 0.08, 0.1, 0.12] |  |  | Pf-Komplementti C4 | Pleural fluid |  | Complement C4 [Mass/volume] in Pleural fluid |
| 749 | pf-c4 |  |  | 55 | 51 | 30% | name | 87.27 |  |  |  | Pf-Komplementti C4 | Pleural fluid |  | Complement C4 [Mass/volume] in Pleural fluid |
| 750 | pf-ph | ph | ph | 29 | 20 | 1% | name+unit | 0 |  |  |  |  | Pleural fluid |  | pH of Pleural fluid |
| 751 | pf-ph |  |  | 2812 | 2212 | 99% | name+values | 9.07 | [7.2, 7.31, 7.39, 7.4, 7.44, 7.48, 7.5, 7.51, 7.57] |  | N[349];A[171];L[46];LL[6] |  | Pleural fluid |  | pH of Pleural fluid |

