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
Here is group 181.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3024561 | Albumin [Mass/volume] in Serum or Plasma | LOINC | TRUE | g/L | 1.000 | 246,772,240 |
| 3012516 | Albumin [Mass/volume] in Urine | LOINC | TRUE | g/L | 1.000 | 18,841,060 |
| 3006140 | Bilirubin.total [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 1.000 | 4,943,730 |
| 3048689 | Calprotectin [Mass/mass] in Stool | LOINC | TRUE | /10*6 | 1.000 | 327,940 |
| 3000081 | cloZAPine [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 1.000 | 0 |
| 3001122 | Ferritin [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 1.000 | 17,170,840 |
| 3016724 | Homocysteine [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 1.000 | 1,050,440 |
| 3019800 | Troponin T.cardiac [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 1.000 | 2,507,330 |
| 3024172 | Erythropoietin (EPO) [Units/volume] in Serum or Plasma | LOINC | TRUE | [iU]/L | 0.980 | 359,580 |
| 46235782 | Bilirubin.total [Moles/volume] in Serum, Plasma or Blood | LOINC | TRUE | umol/L | 0.970 | 0 |
| 3021337 | Troponin I.cardiac [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.957 | 16,525,740 |
| 42529010 | Calprotectin [Mass/volume] in Stool | LOINC | TRUE | mg/L | 0.949 | 11,860 |
| 3048529 | Troponin T.cardiac [Mass/volume] in Blood | LOINC | TRUE | ug/L | 0.948 | 11,465,700 |
| 3016728 | Homocystine [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.939 | 37,650 |
| 40758310 | Human epididymis protein 4 [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 0.936 | 52,560 |
| 40769783 | Troponin T.cardiac [Mass/volume] in Serum or Plasma by High sensitivity method | LOINC | TRUE | ng/L | 0.933 | 1,516,890 |
| 3013751 | cloZAPine [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.933 | 44,920 |
| 3002960 | cloZAPine+Norclozapine [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.932 | 0 |
| 1469858 | Troponin T.cardiac [Mass/volume] in Serum, Plasma or Blood by Rapid immunoassay | LOINC | TRUE | ug/L | 0.924 | 0 |
| 3008960 | Albumin [Mass/volume] in 24 hour Urine | LOINC | TRUE | mg/L | 0.923 | 25,290 |
| 3037585 | Homocysteine [Mass/volume] in Serum or Plasma | LOINC | TRUE |  | 0.921 | 101,550 |
| 3965306 | Troponin T.cardiac [Mass/volume] in 6 hour Serum or Plasma | LOINC | TRUE | ng/L | 0.921 | 0 |
| 3019572 | Troponin T.cardiac [Mass/volume] in Venous blood | LOINC | TRUE | ug/L | 0.918 | 562,590 |
| 40757494 | Bilirubin.total [Moles/volume] in Blood | LOINC | TRUE | umol/L | 0.915 | 494,300 |
| 3011961 | Ferritin [Mass/volume] in Blood | LOINC | TRUE | ug/L | 0.915 | 188,280 |
| 3033745 | Troponin I.cardiac [Mass/volume] in Blood | LOINC | TRUE | ug/L | 0.913 | 38,655,570 |
| 40763353 | cloZAPine [Moles/volume] in Specimen | LOINC | TRUE | nmol/L | 0.912 | 0 |
| 37173623 | Albumin mass concentration in urine | SNOMED | TRUE |  | 0.909 | 0 |
| 3015242 | Ferritin [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | ug/L | 0.905 | 1,296,910 |
| 3024128 | Bilirubin.total [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.905 | 239,247,560 |
| 3010424 | Ferritin [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 0.903 | 132,980 |
| 3036768 | Bilirubin.total [Moles/volume] in Specimen | LOINC | TRUE | mmol/L | 0.902 | 381,120 |
| 43055127 | Homocyst(e)ine [Moles/volume] in Serum or Plasma --fasting | LOINC | TRUE | umol/L | 0.902 | 0 |
| 36306105 | Troponin I.cardiac [Mass/volume] in Serum or Plasma by High sensitivity method | LOINC | TRUE | ng/L | 0.900 | 1,614,860 |
| 3045127 | Homocystine Free [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.899 | 0 |
| 40757478 | Albumin [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.898 | 613,550 |
| 645998 | Albumin [Measurement] in Urine | LOINC | FALSE |  | 0.898 | 0 |
| 3966498 | Troponin T. cardiac [Mass/volume] in 2 hour 5th generation Serum or Plasma | LOINC | TRUE | ng/L | 0.895 | 0 |
| 3965752 | Albumin [Mass/volume] in Serum or Plasma by Nephelometry | LOINC | TRUE | g/L | 0.893 | 0 |
| 3008832 | Norclozapine [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.892 | 0 |
| 645964 | Ferritin [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.890 | 0 |
| 36031680 | Human epididymis protein 4 [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.890 | 0 |
| 36305726 | Ferritin goal [Mass/volume] Serum or Plasma | LOINC | TRUE |  | 0.890 | 0 |
| 3002000 | Albumin [Mass/volume] in Specimen | LOINC | TRUE | g/L | 0.889 | 20,960 |
| 646542 | Albumin [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.888 | 0 |
| 3029389 | cloZAPine [Moles/volume] in Urine | LOINC | TRUE | nmol/L | 0.888 | 0 |
| 3045688 | Homocysteine cysteine disulfide [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.885 | 1,680 |
| 3014626 | cloZAPine [Mass/volume] in Serum or Plasma --trough | LOINC | TRUE | ug/L | 0.883 | 1,050 |
| 1260115 | Albumin [Mass/volume] in Serum by Immunoassay | LOINC | TRUE | g/L | 0.882 | 0 |
| 3000310 | cloZAPine+Norclozapine [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.881 | 9,400 |
| 3041404 | Ferritin [Mass/volume] in Body fluid | LOINC | TRUE | ug/L | 0.879 | 1,065,490 |
| 3005772 | Bilirubin.conjugated [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.879 | 14,420 |
| 3027035 | Albumin [Mass/time] in 24 hour Urine | LOINC | TRUE | mg/(24.h) | 0.879 | 136,390 |
| 645421 | cloZAPine [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.878 | 0 |
| 36305571 | Albumin goal [Mass/volume] Serum or Plasma | LOINC | TRUE |  | 0.877 | 0 |
| 40763957 | Albumin [Mass/volume] in Urine from Fetus | LOINC | TRUE | mg/L | 0.876 | 0 |
| 40758998 | Homocysteine [Moles/volume] in Body fluid | LOINC | TRUE | umol/L | 0.874 | 8,990 |
| 1616780 | Bilirubin.total [Moles/volume] in Capillary blood | LOINC | TRUE | umol/L | 0.873 | 0 |
| 3020768 | Bilirubin.delta [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.873 | 0 |
| 3002400 | Iron [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.872 | 16,730,830 |
| 649466 | Bilirubin.total [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.872 | 0 |
| 36659885 | Transthyretin [Mass] in Blood | LOINC | TRUE | u | 0.872 | 0 |
| 3028286 | Albumin [Mass/volume] in Serum or Plasma by Electrophoresis | LOINC | TRUE | g/L | 0.869 | 1,860,420 |
| 37208752 | Ferritin mass concentration in plasma | SNOMED | TRUE |  | 0.869 | 0 |
| 3028638 | Bilirubin.direct [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.868 | 334,670 |
| 647726 | Homocysteine [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.867 | 0 |
| 3021066 | Homocystine [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[arb'U]/L | 0.867 | 18,380 |
| 37208753 | Ferritin mass concentration in serum | SNOMED | TRUE |  | 0.866 | 0 |
| 3017622 | Homocysteine [Moles/volume] in Urine | LOINC | TRUE | umol/L | 0.865 | 1,160 |
| 3020208 | cloZAPine [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.865 | 1,790 |
| 3008512 | Albumin [Mass/volume] in Urine by Electrophoresis | LOINC | TRUE | g/L | 0.864 | 111,620 |
| 647414 | Erythropoietin (EPO) [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.862 | 0 |
| 3025313 | Albumin [Mass/volume] in Body fluid | LOINC | TRUE | g/L | 0.861 | 529,700 |
| 40763956 | Albumin [Mass/volume] in Serum or Plasma from Fetus | LOINC | TRUE | g/L | 0.859 | 5,520 |
| 37169939 | Calprotectin mass content in faeces | SNOMED | TRUE |  | 0.858 | 0 |
| 3025987 | Albumin [Presence] in Urine | LOINC | TRUE |  | 0.851 | 1,355,120 |
| 37172388 | Albumin mass concentration in 24 hr urine | SNOMED | TRUE |  | 0.850 | 0 |
| 3965143 | Calprotectin [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.819 | 0 |
| 3004789 | Transferrin [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.808 | 7,008,090 |
| 3013742 | Prealbumin [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.807 | 2,829,810 |
| 37169081 | Erythropoietin mass concentration in plasma | SNOMED | TRUE |  | 0.806 | 0 |
| 3036535 | Thyroglobulin [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.805 | 473,520 |
| 3020924 | Thyroxine binding globulin [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.802 | 29,680 |
| 37168460 | Erythropoietin mass concentration in serum | SNOMED | TRUE |  | 0.797 | 0 |
| 3018174 | Transcortin [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.797 | 8,660 |
| 3035485 | Oxytocin [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[arb'U]/L | 0.797 | 0 |
| 3037534 | Parathyrin related protein [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.794 | 32,160 |
| 36659679 | Transthyretin width at half peak height [Mass] in Blood | LOINC | TRUE | u | 0.792 | 0 |
| 3016991 | Thyroxine (T4) [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.792 | 7,550,590 |
| 3010340 | Triiodothyronine (T3) [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.787 | 3,023,810 |
| 3034356 | Lactoferrin [Mass/volume] in Stool | LOINC | TRUE | kg/L | 0.780 | 29,140 |
| 3036969 | Erythropoietin (EPO) given [Units/volume] of Dose | LOINC | TRUE | [iU]/L | 0.779 | 0 |
| 3021387 | Prolactin [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*-3.[iU]/L | 0.773 | 79,800 |
| 3018171 | Choriogonadotropin [Units/volume] in Serum or Plasma | LOINC | TRUE | [iU]/L | 0.773 | 8,059,370 |
| 3016244 | Insulin [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*-3.[iU]/L | 0.765 | 993,040 |
| 1001530 | Calprotectin [Mass/volume] in Synovial fluid | LOINC | TRUE | mg/L | 0.759 | 0 |
| 3009201 | Thyrotropin [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*-3.[iU]/L | 0.755 | 78,070,970 |
| 3042044 | Coproporphyrin [Mass/mass] in Stool | LOINC | TRUE |  | 0.751 | 0 |
| 40759632 | Porphyrins [Mass/mass] in Stool | LOINC | TRUE | /10*6 | 0.750 | 0 |
| 40484574 | Quantitative measurement of calprotectin in stool specimen | SNOMED | TRUE |  | 0.749 | 15,820 |
| 3051707 | Protein [Mass/volume] in Stool | LOINC | TRUE | g/L | 0.747 | 0 |
| 46234781 | Complement C4 [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.728 | 0 |
| 3029400 | C peptide [Moles/volume] in Serum or Plasma --4th specimen | LOINC | TRUE | nmol/L | 0.727 | 0 |
| 3037249 | Prostate specific Ag [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.726 | 0 |
| 3033670 | Parathyrin related protein [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 0.712 | 75,230 |
| 40758355 | Pancreatic polypeptide [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 0.711 | 0 |
| 3009576 | C4 nephritic factor [Mass/volume] in Serum or Plasma | LOINC | TRUE |  | 0.709 | 0 |
| 3027923 | C peptide [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 0.704 | 25,620 |
| 645878 | C peptide [Mass/volume] in Serum or Plasma --4th specimen | LOINC | FALSE |  | 0.704 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5085 | albumiini | g/l | g/l | 9082 | 4675 | 86% | name+unit+values | 0 | [30, 33, 35, 36, 37, 38, 39.4, 41, 43] | AF[35.33,45.23] AM[35.85,45.33] | N[4335];A[1625];L[1817];H[20] |  |  |  | Albumin [Mass/volume] in Serum or Plasma |
| 5086 | albumiini | mg/l | mg/l | 539 | 203 | 5% | name+unit+values | 0 | [3, 6, 9, 13, 23, 38, 58, 110, 413] | AF[0,] AM[0,] | N[40];A[7] |  |  |  | Albumin [Mass/volume] in Urine |
| 5087 | erytropoietiini | iu/l | iu/l | 186 | 173 | 85% | name+unit+values | 0 | [5.1, 7, 8, 9.2, 10.8, 12.9, 16.1, 18.8, 27.8] |  | A[25] |  |  |  | Erythropoietin [Units/volume] in Serum or Plasma |
| 5088 | f-kalprotektiini | ug/g | ug/g | 1704 | 1246 | 91% | name+unit+values | 0 | [18, 27, 39, 56, 75, 104, 157, 249, 503] | AF[0,100.25] AM[0,100.14] | N[457];A[457];H[240] |  | Feces |  | Calprotectin [Mass/mass] in Stool |
| 5089 | ferritiini | ug/l | ug/l | 434 | 364 | 82% | name+unit+values | 0 | [20, 31, 42, 53, 65, 81, 99, 145, 235] | AF[13,150] AM[30,400] | N[349];A[85] |  |  |  | Ferritin [Mass/volume] in Serum or Plasma |
| 5090 | ferritiini |  |  | 98 | 77 | 18% | name | 100 |  |  | N[23] |  |  |  | Ferritin [Mass/volume] in Serum or Plasma |
| 5091 | ferritiini(ferrit) | ug/l | ug/l | 94 | 73 | 100% | name+unit+values | 0 | [14, 21, 28, 41, 55, 67, 80, 107, 161] | AF[13,150] AM[30,400] | N[78];A[16] |  |  |  | Ferritin [Mass/volume] in Serum or Plasma |
| 5092 | he4proteiini | pmol/l | pmol/l | 10 | 10 | 100% | name+unit | 0 |  |  | N[10] |  |  |  | Epididymis protein 4 [Moles/volume] in Serum or Plasma |
| 5093 | homokysteiini | umol/l | umol/l | 15 | 12 | 100% | name+unit | 0 |  |  |  |  |  |  | Homocysteine [Moles/volume] in Serum or Plasma |
| 5094 | klotsapiini | nmol/l | nmol/l | 899 | 190 | 92% | name+unit+values | 0 | [659, 877, 1078, 1293, 1446, 1615, 1817, 2072, 2466] | AF[1100,1800] | N[19];A[552] |  |  |  | Clozapine [Moles/volume] in Serum or Plasma |
| 5095 | p-albumiini | g/l | g/l | 12207 | 5745 | 99% | name+unit+values | 0.01 | [27, 32, 34, 35, 37, 38, 39, 40, 41] | AF[35.13,45.06] AM[34.92,45.01] | N[781];A[4452];L[27] |  | Plasma |  | Albumin [Mass/volume] in Serum or Plasma |
| 5096 | p-albumiini |  |  | 114 | 100 | 1% | name | 92.98 |  | AF[34.5,45] AM[34.56,45] |  |  | Plasma |  | Albumin [Mass/volume] in Serum or Plasma |
| 5097 | p-bilirubiini | umol/l | umol/l | 25741 | 7795 | 99% | name+unit+values | 0 | [5, 7, 8, 9, 10, 12, 14, 17, 26] | AF[0,20.3] AM[0,20.38] MF[0,20] MM[0,20] | N[344];A[3708];H[32] |  | Plasma |  | Bilirubin.total [Moles/volume] in Serum or Plasma |
| 5098 | p-bilirubiini(ko) | umol/l | umol/l | 16 | 16 | 100% | name+unit | 0 |  |  | N[16] |  | Plasma |  | Bilirubin.total [Moles/volume] in Serum or Plasma |
| 5099 | p-ferritiini | ug/l | ug/l | 18667 | 10201 | 100% | name+unit+values | 0 | [15, 23, 33, 45, 61, 84, 122, 185, 327] | AF[13.93,138.45] AM[25.54,308.52] | N[4857];A[4482];L[590];H[818] |  | Plasma |  | Ferritin [Mass/volume] in Serum or Plasma |
| 5100 | p-ferritiini |  |  | 75 | 64 | 0% | name | 100 |  | AF[14.33,133.33] AM[30,400] | A[17] |  | Plasma |  | Ferritin [Mass/volume] in Serum or Plasma |
| 5101 | p-homokysteiini | umol/l | umol/l | 57 | 49 | 100% | name+unit | 0 |  |  | A[24] |  | Plasma |  | Homocysteine [Moles/volume] in Serum or Plasma |
| 5102 | p-prealbumiini | g/l | g/l | 1856 | 1306 | 98% | name+unit+values | 0 | [0.1, 0.13, 0.16, 0.17, 0.19, 0.21, 0.22, 0.24, 0.26] | AF[0.23,0.37] | N[7];A[1343] |  | Plasma |  | Transthyretin [Mass/volume] in Serum or Plasma |
| 5103 | p-prealbumiini |  |  | 32 | 28 | 2% | name | 100 |  |  | A[12] |  | Plasma |  | Transthyretin [Mass/volume] in Serum or Plasma |
| 5104 | p-troponiinit | ng/l | ng/l | 13376 | 5980 | 90% | name+unit+values | 0 | [8, 10, 13, 16, 21, 26, 35, 51, 95] | AF[0,14.34] AM[0,14.31] | N[568];A[8212];H[163] |  | Plasma |  | Troponin T.cardiac [Mass/volume] in Serum or Plasma |
| 5105 | prealbumiini | g/l | g/l | 160 | 130 | 100% | name+unit+values | 0 | [0.12, 0.15, 0.18, 0.19, 0.21, 0.23, 0.25, 0.26, 0.3] | AF[0.19,0.39] | N[101] |  |  |  | Transthyretin [Mass/volume] in Serum or Plasma |
| 5106 | s-albumiini | g/l | g/l | 817 | 749 | 99% | name+unit+values | 0 | [38, 40, 41, 41, 42, 43, 44, 45, 46] | AF[36.04,46.53] AM[36.06,46.79] | N[673];A[81];L[16] |  | Serum |  | Albumin [Mass/volume] in Serum or Plasma |
| 5107 | s-albumiini |  |  | 6 | 6 | 1% | name | 100 |  |  |  |  | Serum |  | Albumin [Mass/volume] in Serum or Plasma |
| 5108 | s-bilirubiini | umol/l | umol/l | 60 | 58 | 100% | name+unit | 0 |  | AF[4.86,24.89] AM[5,25] | N[53] |  | Serum |  | Bilirubin.total [Moles/volume] in Serum or Plasma |
| 5109 | s-erytropoietiini | iu/l | iu/l | 168 | 153 | 28% | name+unit+values | 0 | [3.1, 5.4, 6.8, 8.1, 9.4, 11, 12.6, 16.6, 30] |  | N[30];A[26];L[10] |  | Serum |  | Erythropoietin [Units/volume] in Serum or Plasma |
| 5110 | s-erytropoietiini | u/l | u/l | 408 | 388 | 69% | name+unit+values | 0.25 | [3.8, 5.6, 6.8, 8.2, 9.3, 11.2, 12.6, 15.4, 23.3] | AF[5.31,22.38] AM[5.37,21.98] | N[69];A[96];L[9];H[6] |  | Serum |  | Erythropoietin [Units/volume] in Serum or Plasma |
| 5111 | s-erytropoietiini |  |  | 19 | 18 | 3% | name | 100 |  |  | A[10] |  | Serum |  | Erythropoietin [Units/volume] in Serum or Plasma |
| 5112 | s-ferritiini | ug/l | ug/l | 751 | 465 | 98% | name+unit+values | 0.8 | [9, 14, 20, 30, 40, 55, 71, 100, 167] | AF[10.02,214.95] | N[603];A[134] |  | Serum |  | Ferritin [Mass/volume] in Serum or Plasma |
| 5113 | s-ferritiini |  |  | 17 | 16 | 2% | name | 100 |  |  |  |  | Serum |  | Ferritin [Mass/volume] in Serum or Plasma |
| 5114 | s-ferritiini(ko) | ug/l | ug/l | 97 | 74 | 100% | name+unit+values | 0 | [11, 16, 22, 26, 29, 36, 49, 61, 93] | AF[10.11,287.83] AM[22,322] | N[88];A[9] |  | Serum |  | Ferritin [Mass/volume] in Serum or Plasma |
| 5115 | s-ferritiini(pi) | ug/l | ug/l | 267 | 147 | 100% | name+unit+values | 0 | [20, 32, 39, 47, 63, 79, 108, 144, 207] | AF[13.51,150] AM[30,400] | N[215];A[52] |  | Serum |  | Ferritin [Mass/volume] in Serum or Plasma |
| 5116 | s-klotsapiini | nmol/l | nmol/l | 2618 | 476 | 85% | name+unit+values | 0 | [643, 919, 1160, 1366, 1555, 1771, 2020, 2340, 2890] | AF[1100,1800] AM[1100,1800] | N[198];A[1093];L[109];H[166] |  | Serum |  | Clozapine [Moles/volume] in Serum or Plasma |
| 5117 | s-prealbumiini | g/l | g/l | 597 | 463 | 48% | name+unit+values | 0 | [0.12, 0.15, 0.17, 0.19, 0.21, 0.23, 0.24, 0.26, 0.29] |  | N[67];A[258];L[23] |  | Serum |  | Transthyretin [Mass/volume] in Serum or Plasma |
| 5118 | s-prealbumiini |  |  | 45 | 37 | 4% | name | 100 |  |  |  |  | Serum |  | Transthyretin [Mass/volume] in Serum or Plasma |
| 5119 | u-albumiini | mg/l | mg/l | 28827 | 17423 | 64% | name+unit+values | 0 | [4, 5, 6, 9, 12, 19, 32, 67, 199.5] | AF[0,25] AM[0,25] | N[8092];A[2713];H[1627] |  | Urine |  | Albumin [Mass/volume] in Urine |
| 5120 | u-albumiini |  |  | 16275 | 12214 | 36% | name | 100 |  | AF[0,25] AM[0,25] | N[5091] |  | Urine |  | Albumin [Mass/volume] in Urine |

