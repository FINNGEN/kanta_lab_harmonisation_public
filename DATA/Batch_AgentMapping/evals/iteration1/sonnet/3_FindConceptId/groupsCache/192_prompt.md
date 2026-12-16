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
Here is group 192.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3005772 | Bilirubin.conjugated [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 1.000 | 14,420 |
| 3014576 | Chloride [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 1.000 | 394,272,380 |
| 3007220 | Creatine kinase [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 1.000 | 25,107,120 |
| 3005785 | Creatine kinase.MB [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 1.000 | 8,158,990 |
| 3020564 | Creatinine [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 1.000 | 6,797,280 |
| 3009508 | Creatinine [Moles/volume] in Urine | LOINC | TRUE | mmol/L | 1.000 | 880,220 |
| 3030366 | Cystatin C [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 1.000 | 680,530 |
| 3013826 | Glucose [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 1.000 | 1,504,690 |
| 3023103 | Potassium [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 1.000 | 421,865,550 |
| 3011985 | Renin [Units/volume] in Plasma | LOINC | TRUE | 10*-3.[iU]/L | 1.000 | 12,690 |
| 3019550 | Sodium [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 1.000 | 410,617,930 |
| 3004789 | Transferrin [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 1.000 | 7,008,090 |
| 3019800 | Troponin T.cardiac [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 1.000 | 2,507,330 |
| 3052931 | Troponin T.cardiac [Presence] in Blood | LOINC | TRUE |  | 1.000 | 0 |
| 46235076 | Creatinine [Moles/volume] in Serum, Plasma or Blood | LOINC | TRUE | umol/L | 0.967 | 40,030 |
| 46235078 | Potassium [Moles/volume] in Serum, Plasma or Blood | LOINC | TRUE | mmol/L | 0.966 | 3,040,140 |
| 46235784 | Sodium [Moles/volume] in Serum, Plasma or Blood | LOINC | TRUE | mmol/L | 0.965 | 35,200 |
| 46236948 | Glucose [Moles/volume] in Serum, Plasma or Blood | LOINC | TRUE | mmol/L | 0.963 | 0 |
| 3021337 | Troponin I.cardiac [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.957 | 16,525,740 |
| 46235783 | Chloride [Moles/volume] in Serum, Plasma or Blood | LOINC | TRUE | mmol/L | 0.955 | 1,125,480 |
| 3048529 | Troponin T.cardiac [Mass/volume] in Blood | LOINC | TRUE | ug/L | 0.948 | 11,465,700 |
| 42529209 | Creatine kinase.MB [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | ug/L | 0.947 | 957,450 |
| 3029790 | Creatine kinase.MB [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.942 | 756,270 |
| 649335 | Creatine kinase.MB [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.940 | 0 |
| 3033236 | Creatine kinase.MB [Mass/volume] in Blood | LOINC | TRUE | ug/L | 0.940 | 12,645,080 |
| 3042837 | Troponin T.cardiac [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.937 | 218,840 |
| 40769783 | Troponin T.cardiac [Mass/volume] in Serum or Plasma by High sensitivity method | LOINC | TRUE | ng/L | 0.933 | 1,516,890 |
| 3037310 | Renin [Mass/volume] in Plasma | LOINC | TRUE | ng/L | 0.932 | 36,120 |
| 37021550 | Renin [Units/volume] in Plasma --upright | LOINC | TRUE | 10*-3.[iU]/L | 0.926 | 0 |
| 40762887 | Creatinine [Moles/volume] in Blood | LOINC | TRUE | umol/L | 0.925 | 192,550 |
| 1469858 | Troponin T.cardiac [Mass/volume] in Serum, Plasma or Blood by Rapid immunoassay | LOINC | TRUE | ug/L | 0.924 | 0 |
| 3002903 | Transferrin [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.924 | 35,660 |
| 37019676 | Renin [Units/volume] in Plasma --supine | LOINC | TRUE | [iU]/L | 0.923 | 0 |
| 3965306 | Troponin T.cardiac [Mass/volume] in 6 hour Serum or Plasma | LOINC | TRUE | ng/L | 0.921 | 0 |
| 3015531 | Creatine kinase.macromolecular [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.919 | 0 |
| 3019572 | Troponin T.cardiac [Mass/volume] in Venous blood | LOINC | TRUE | ug/L | 0.918 | 562,590 |
| 3007808 | Renin [Enzymatic activity/volume] in Plasma | LOINC | TRUE | ng/mL/h | 0.915 | 267,720 |
| 3033745 | Troponin I.cardiac [Mass/volume] in Blood | LOINC | TRUE | ug/L | 0.913 | 38,655,570 |
| 3019676 | Bilirubin.conjugated [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.909 | 2,341,830 |
| 3043995 | Bilirubin.conjugated+indirect [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.909 | 0 |
| 3048150 | Creatine kinase.MB [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.909 | 2,250 |
| 3016723 | Creatinine [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.908 | 409,586,930 |
| 3013539 | Creatinine [Moles/volume] in 24 hour Urine | LOINC | TRUE | umol/L | 0.908 | 6,710 |
| 1260102 | Creatinine [Moles/volume] in Serum or Plasma by LC/MS/MS | LOINC | TRUE | umol/L | 0.906 | 0 |
| 3004501 | Glucose [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.905 | 740,310,710 |
| 3007821 | Glucose [Moles/volume] in Serum or Plasma --baseline | LOINC | TRUE | mmol/L | 0.903 | 30,130 |
| 648872 | Transferrin [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.903 | 0 |
| 3965683 | Creatine kinase.MB [Moles/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | mmol/L | 0.902 | 0 |
| 36306105 | Troponin I.cardiac [Mass/volume] in Serum or Plasma by High sensitivity method | LOINC | TRUE | ng/L | 0.900 | 1,614,860 |
| 3006669 | Glucose [Moles/volume] in Serum or Plasma --pre 12 hour fast | LOINC | TRUE | mmol/L | 0.899 | 0 |
| 3966498 | Troponin T. cardiac [Mass/volume] in 2 hour 5th generation Serum or Plasma | LOINC | TRUE | ng/L | 0.895 | 0 |
| 3041735 | Creatinine [Moles/volume] in Serum or Plasma --baseline | LOINC | TRUE | umol/L | 0.894 | 0 |
| 3016311 | Creatine kinase.MB/Creatine kinase.total in Serum or Plasma | LOINC | TRUE | % | 0.893 | 829,190 |
| 3026726 | Creatinine [Moles/volume] in Specimen | LOINC | TRUE | umol/L | 0.893 | 17,660 |
| 3964702 | Creatinine [Moles/volume] in Venous blood | LOINC | TRUE | umol/L | 0.888 | 0 |
| 3018572 | Chloride [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.888 | 6,720,790 |
| 3023980 | Creatine kinase [Enzymatic activity/volume] in Body fluid | LOINC | TRUE | U/L | 0.886 | 85,240 |
| 3051083 | Cystatin C [Mass/volume] in Urine | LOINC | TRUE | mg/L | 0.886 | 1,190 |
| 3040006 | Creatinine [Moles/volume] in 12 hour Urine | LOINC | TRUE | umol/L | 0.885 | 0 |
| 3005456 | Potassium [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.885 | 7,525,580 |
| 3037459 | Creatinine [Moles/volume] in Body fluid | LOINC | TRUE | umol/L | 0.885 | 1,900 |
| 3017250 | Creatinine [Mass/volume] in Urine | LOINC | TRUE | mg/L | 0.884 | 35,760,710 |
| 3006442 | Creatine [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.884 | 3,020 |
| 3016070 | Creatine kinase.MB [Enzymatic activity/volume] in Serum or Plasma by Electrophoresis | LOINC | TRUE | U/L | 0.882 | 42,220 |
| 1988962 | Transferrin [Mass/volume] in Serum or Plasma by Electrophoresis | LOINC | TRUE | mg/L | 0.881 | 0 |
| 3043536 | Glucose [Moles/volume] in Serum or Plasma --12 AM specimen | LOINC | TRUE | mmol/L | 0.880 | 0 |
| 3040510 | Creatinine [Moles/time] in 1 hour Urine | LOINC | TRUE | mmol/(24.h) | 0.879 | 0 |
| 3006140 | Bilirubin.total [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.879 | 4,943,730 |
| 3038830 | Creatinine [Moles/volume] in Urine --baseline | LOINC | TRUE | mmol/L | 0.878 | 0 |
| 3038245 | Bilirubin.conjugated [Moles/volume] in Body fluid | LOINC | TRUE | umol/L | 0.878 | 0 |
| 3000285 | Sodium [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.878 | 15,852,820 |
| 40762876 | Glucose [Moles/volume] in Serum or Plasma --3 PM specimen | LOINC | TRUE | mmol/L | 0.877 | 0 |
| 3024920 | Potassium [Moles/volume] in Serum or Plasma --3rd specimen | LOINC | TRUE | mmol/L | 0.877 | 0 |
| 3032987 | Sodium [Moles/volume] corrected for glucose in Serum or Plasma | LOINC | TRUE | mmol/L | 0.875 | 18,220 |
| 3049149 | Renin [Mass/volume] in Plasma --upright | LOINC | TRUE | ng/L | 0.874 | 0 |
| 3002733 | Renin [Enzymatic activity/volume] in Plasma --baseline | LOINC | TRUE | ng/mL/h | 0.874 | 7,830 |
| 648850 | Renin [Measurement] in Plasma | LOINC | FALSE |  | 0.874 | 0 |
| 37208555 | Creatine kinase enzyme activity in serum | SNOMED | TRUE |  | 0.874 | 0 |
| 3023017 | Iron/Transferrin [Mass Ratio] in Serum or Plasma | LOINC | TRUE | /10*6 | 0.874 | 166,840 |
| 3045291 | Glucose [Moles/volume] in Serum or Plasma --12 PM specimen | LOINC | TRUE | mmol/L | 0.874 | 0 |
| 3018251 | Fasting glucose [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.874 | 622,780 |
| 37208554 | Creatine kinase enzyme activity in plasma | SNOMED | TRUE |  | 0.874 | 0 |
| 3020491 | Glucose [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.873 | 3,902,940 |
| 3009024 | Chloride [Moles/volume] in Specimen | LOINC | TRUE | mmol/L | 0.873 | 34,820 |
| 3040495 | Creatinine [Moles/volume] in Serum or Plasma --pre dialysis | LOINC | TRUE | mmol/L | 0.873 | 0 |
| 3001620 | Renin [Enzymatic activity/volume] in Plasma --supine | LOINC | TRUE | ng/mL/h | 0.872 | 2,660 |
| 3025262 | Renin [Mass/volume] in Plasma --supine | LOINC | TRUE | ng/L | 0.872 | 0 |
| 37208861 | Transferrin mass concentration in serum | SNOMED | TRUE |  | 0.871 | 0 |
| 37208860 | Transferrin mass concentration in plasma | SNOMED | TRUE |  | 0.870 | 0 |
| 3015399 | Transferrin receptor.soluble [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.870 | 26,540 |
| 36305238 | Potassium goal [Moles/volume] Serum or Plasma | LOINC | TRUE |  | 0.870 | 0 |
| 3008994 | Creatine kinase.BB [Enzymatic activity/volume] in Serum or Plasma by Electrophoresis | LOINC | TRUE | U/L | 0.869 | 10,080 |
| 3048863 | Creatine kinase.MB/Creatine kinase.total [Ratio] in Serum or Plasma | LOINC | TRUE | % | 0.869 | 91,670 |
| 3013098 | Potassium [Moles/volume] in Specimen | LOINC | TRUE | mmol/L | 0.869 | 33,200 |
| 3041354 | Potassium [Moles/volume] in Venous blood | LOINC | TRUE | mmol/L | 0.867 | 4,832,210 |
| 3026681 | Sodium [Moles/volume] in Specimen | LOINC | TRUE | mmol/L | 0.867 | 34,440 |
| 3016913 | Creatine kinase.MM [Enzymatic activity/volume] in Serum or Plasma by Electrophoresis | LOINC | TRUE | U/L | 0.866 | 10,080 |
| 3007886 | Transferrin [Mass/volume] in Urine | LOINC | TRUE | mg/L | 0.865 | 0 |
| 3039651 | Potassium [Moles/volume] in Serum or Plasma --pre dialysis | LOINC | TRUE | mmol/L | 0.863 | 5,800 |
| 3024380 | Potassium [Moles/volume] in Serum or Plasma --2nd specimen | LOINC | TRUE | mmol/L | 0.860 | 0 |
| 3001122 | Ferritin [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.860 | 17,170,840 |
| 3041473 | Sodium [Moles/volume] in Venous blood | LOINC | TRUE | mmol/L | 0.858 | 118,510 |
| 37208599 | Cystatin C mass concentration in plasma | SNOMED | TRUE |  | 0.857 | 0 |
| 3043409 | Potassium [Moles/volume] in Arterial blood | LOINC | TRUE | mmol/L | 0.854 | 4,817,960 |
| 3012965 | Cystine [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.853 | 1,120 |
| 44816586 | Sodium [Moles/volume] in Serum or Plasma --post dialysis | LOINC | TRUE | mmol/L | 0.852 | 5,770 |
| 3028638 | Bilirubin.direct [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.851 | 334,670 |
| 37208600 | Cystatin C mass concentration in serum | SNOMED | TRUE |  | 0.850 | 0 |
| 3035285 | Chloride [Moles/volume] in Venous blood | LOINC | TRUE | mmol/L | 0.849 | 4,788,950 |
| 3044738 | Sodium [Moles/volume] (Maximum value during study) in Serum or Plasma | LOINC | TRUE | mmol/L | 0.848 | 0 |
| 3038702 | Sodium [Moles/volume] in Capillary blood | LOINC | TRUE | mmol/L | 0.847 | 544,340 |
| 3039964 | Chloride [Moles/volume] in Capillary blood | LOINC | TRUE | mmol/L | 0.845 | 78,560 |
| 3020768 | Bilirubin.delta [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.844 | 0 |
| 3043706 | Sodium [Moles/volume] in Arterial blood | LOINC | TRUE | mmol/L | 0.844 | 2,453,870 |
| 3007242 | Bilirubin.indirect [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.844 | 200,610 |
| 46235782 | Bilirubin.total [Moles/volume] in Serum, Plasma or Blood | LOINC | TRUE | umol/L | 0.843 | 0 |
| 46235895 | Troponin I.cardiac [Presence] in Serum, Plasma or Blood by Rapid immunoassay | LOINC | TRUE |  | 0.841 | 0 |
| 3031248 | Chloride [Moles/volume] in Arterial blood | LOINC | TRUE | mmol/L | 0.841 | 534,400 |
| 3013194 | Chloride [Moles/volume] in Body fluid | LOINC | TRUE | mmol/L | 0.838 | 350,670 |
| 40757511 | Cystatin C [Mass/volume] in 24 hour Urine | LOINC | TRUE | mg/L | 0.837 | 0 |
| 3007733 | Chloride [Moles/volume] in Urine | LOINC | TRUE | mmol/L | 0.834 | 1,267,800 |
| 3026603 | Cystine+Cysteine [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.830 | 0 |
| 3043744 | Bilirubin.conjugated+indirect [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.824 | 802,490 |
| 40757500 | Chloride [Moles/volume] in Serum or Plasma --post dialysis | LOINC | TRUE | mmol/L | 0.821 | 6,590 |
| 3005335 | Cystine [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.812 | 30,050 |
| 645624 | Troponin T.cardiac [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.811 | 0 |
| 3020900 | Cysteine [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.809 | 0 |
| 36304662 | Troponin T.cardiac [Interpretation] in Serum or Plasma Qualitative by High sensitivity method | LOINC | TRUE |  | 0.768 | 303,020 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5451 | bilirubiinikonjugaatit | umol/l | umol/l | 58 | 46 | 100% | name+unit | 0 |  | AF[0.58,5] AM[0.56,5] | N[32];H[26] |  |  |  | Bilirubin.conjugated [Moles/volume] in Serum or Plasma |
| 5452 | fp-reniini,konsentraatio | mu/l | mu/l | 426 | 273 | 97% | name+unit+values | 0 | [2.7, 4.2, 7.1, 10.8, 15.4, 22.4, 37.1, 71.9, 155.9] | AF[4.4,46] AM[4.4,46] | N[159];A[129];L[27];H[42] |  | Fasting plasma |  | Renin [Units/volume] in Plasma |
| 5453 | fp-reniini,konsentraatio |  |  | 14 | 11 | 3% | name | 100 |  |  |  |  | Fasting plasma |  | Renin [Units/volume] in Plasma |
| 5454 | kreatiniini(4600p-krea) | umol/l | umol/l | 2462 | 1317 | 100% | name+unit+values | 0 | [59, 64, 68, 71, 75, 79, 84, 89, 98] | AF[50,90] AM[60,100] | N[2207];A[255] |  |  |  | Creatinine [Moles/volume] in Serum or Plasma |
| 5455 | kreatiniini(krea) | umol/l | umol/l | 1301 | 960 | 95% | name+unit+values | 0 | [60, 64, 68, 72, 76, 81, 85, 90, 96] | AF[50,90] AM[60,100] | N[1164];A[137] |  |  |  | Creatinine [Moles/volume] in Serum or Plasma |
| 5456 | kreatiniini(p-krea) | umol/l | umol/l | 1819 | 1178 | 99% | name+unit+values | 0 | [59, 64, 68, 72, 76, 81, 86, 91, 98] | AF[50,90] AM[60,100] | N[1595];A[224] |  |  |  | Creatinine [Moles/volume] in Serum or Plasma |
| 5457 | kreatiniini(p-krea) |  |  | 16 | 15 | 1% | name | 100 |  |  | N[16] |  |  |  | Creatinine [Moles/volume] in Serum or Plasma |
| 5458 | kreatiniini(u-maniposat.) | mmol/l | mmol/l | 394 | 150 | 97% | name+unit+values | 0 | [1.6, 2.7, 3.9, 5.5, 7.3, 9.7, 11.7, 14.3, 17.1] |  |  |  |  |  | Creatinine [Moles/volume] in Urine |
| 5459 | kreatiniini,pikatesti | umol/l | umol/l | 756 | 426 | 100% | name+unit+values | 0 | [61, 68, 74, 80, 85, 93, 101, 112, 127] |  | A[262] |  |  |  | Creatinine [Moles/volume] in Serum or Plasma |
| 5460 | kreatiniini,plasmasta | umol/l | umol/l | 108 | 105 | 40% | name+unit+values | 0 | [54, 59, 64, 68, 71, 77, 83, 102, 231] | AF[50,90] AM[60,100] | N[80] |  |  |  | Creatinine [Moles/volume] in Plasma |
| 5461 | kystatiinic(4507p-kysc) | mg/l | mg/l | 23 | 19 | 100% | name+unit | 0 |  | AF[0,1.09] AM[0,1.16] |  |  |  |  | Cystatin C [Mass/volume] in Serum or Plasma |
| 5462 | kystatiinic(p-kysc) | mg/l | mg/l | 17 | 16 | 100% | name+unit | 0 |  | AF[0,1.28] AM[0,1.23] |  |  |  |  | Cystatin C [Mass/volume] in Serum or Plasma |
| 5463 | p-bilirubiinikonjugaatit | umol/l | umol/l | 2738 | 1360 | 90% | name+unit+values | 0 | [3, 3, 4, 4, 5, 6, 8, 11, 28] | AF[0,5] AM[0,5] | N[45];A[1304];H[13] |  | Plasma |  | Bilirubin.conjugated [Moles/volume] in Serum or Plasma |
| 5464 | p-bilirubiinikonjugaatit |  |  | 308 | 228 | 10% | name | 100 |  | AF[0,5] AM[0,5] | N[8] |  | Plasma |  | Bilirubin.conjugated [Moles/volume] in Serum or Plasma |
| 5465 | p-bilirubiinikonjugaatit(ko) | umol/l | umol/l | 25 | 22 | 100% | name+unit | 4 |  |  |  |  | Plasma |  | Bilirubin.conjugated [Moles/volume] in Serum or Plasma |
| 5466 | p-glukoosipikahoitoyksiköt | mmol/l | mmol/l | 300 | 198 | 39% | name+unit+values | 0 | [5, 5.5, 6, 6.4, 7.1, 8.5, 9.4, 11, 15] |  | A[9] |  | Plasma |  | Glucose [Moles/volume] in Serum or Plasma |
| 5467 | p-glukoosipikahoitoyksiköt |  |  | 465 | 327 | 61% | name+values | 0 | [5.1, 5.5, 5.9, 6.4, 6.7, 7.2, 8.2, 9.3, 11.1] |  | A[8] |  | Plasma |  | Glucose [Moles/volume] in Serum or Plasma |
| 5468 | p-kaliumpikahoitoyksiköt | mmol/l | mmol/l | 111 | 98 | 27% | name+unit+values | 0 | [3.3, 3.6, 3.8, 3.9, 4, 4.1, 4.2, 4.3, 4.7] |  | L[7];H[8] |  | Plasma |  | Potassium [Moles/volume] in Serum or Plasma |
| 5469 | p-kaliumpikahoitoyksiköt |  |  | 306 | 212 | 73% | name+values | 0.65 | [3.2, 3.5, 3.6, 3.8, 3.9, 4, 4.2, 4.3, 4.7] |  | A[55] |  | Plasma |  | Potassium [Moles/volume] in Serum or Plasma |
| 5470 | p-kloridipika,hoitoyksiköt | mmol/l | mmol/l | 326 | 215 | 100% | name+unit+values | 0 | [96, 100, 101, 102, 104, 105, 106, 107, 109] |  | L[27];H[14] |  | Plasma |  | Chloride [Moles/volume] in Serum or Plasma |
| 5471 | p-kreatiinikinaasi,mb-alayksikkö,massa | ug/l | ug/l | 97 | 84 | 81% | name+unit+values | 0 | [1, 2, 2, 3, 4, 5, 6, 9.4, 19] |  | A[33] |  | Plasma |  | Creatine kinase.MB [Mass/volume] in Serum or Plasma |
| 5472 | p-kreatiinikinaasi,mb-alayksikkö,massa |  |  | 23 | 20 | 19% | name | 100 |  |  |  |  | Plasma |  | Creatine kinase.MB [Mass/volume] in Serum or Plasma |
| 5473 | p-kreatiinikinaasi,plasmasta | u/l | u/l | 34 | 26 | 100% | name+unit | 0 |  | AF[35,210] |  |  | Plasma |  | Creatine kinase [Enzymatic activity/volume] in Serum or Plasma |
| 5474 | p-kreatiniinipikahoitoyksiköt | umol/l | umol/l | 418 | 281 | 100% | name+unit+values | 0 | [51, 58, 66, 73, 79, 90, 102, 119, 156] |  | L[52];H[154] |  | Plasma |  | Creatinine [Moles/volume] in Serum or Plasma |
| 5475 | p-kreatiniinitykslab(osat.) | umol/l | umol/l | 112 | 111 | 100% | name+unit+values | 0 | [55, 59, 62, 65, 68, 71, 74, 79, 83] |  | N[104];A[8] |  | Plasma |  | Creatinine [Moles/volume] in Serum or Plasma |
| 5476 | p-natriumpika,hoitoyksiköt | mmol/l | mmol/l | 425 | 281 | 100% | name+unit+values | 0 | [132, 135, 137, 138, 139, 140, 141, 143, 145] |  | L[126];H[45] |  | Plasma |  | Sodium [Moles/volume] in Serum or Plasma |
| 5477 | p-reniini,konsentraatio | mu/l | mu/l | 97 | 80 | 92% | name+unit+values | 0 | [1.7, 3.4, 6.4, 9.1, 11.9, 17, 31, 50.6, 133.4] | AF[4.4,46] | N[8] |  | Plasma |  | Renin [Units/volume] in Plasma |
| 5478 | p-reniini,konsentraatio |  |  | 9 | 9 | 8% | name | 100 |  |  |  |  | Plasma |  | Renin [Units/volume] in Plasma |
| 5479 | reniini,konsentraatio | mu/l | mu/l | 79 | 70 | 87% | name+unit+values | 0 | [4.9, 9.1, 13, 16, 22, 28, 37, 65, 110] |  |  |  |  |  | Renin [Units/volume] in Plasma |
| 5480 | reniini,konsentraatio |  |  | 12 | 12 | 13% | name | 100 |  |  |  |  |  |  | Renin [Units/volume] in Plasma |
| 5481 | reniini,konsentraatio,plasmasta | mu/l | mu/l | 11 | 11 | 100% | name+unit | 0 |  |  |  |  |  |  | Renin [Units/volume] in Plasma |
| 5482 | transferriini(4567fp-transf) | g/l | g/l | 39 | 29 | 100% | name+unit | 0 |  | AF[1.99,3.58] AM[2,3.6] |  |  |  |  | Transferrin [Mass/volume] in Serum or Plasma |
| 5483 | transferriini(fp-transf) | g/l | g/l | 25 | 21 | 100% | name+unit | 0 |  | AF[1.9,3.5] AM[1.91,3.51] |  |  |  |  | Transferrin [Mass/volume] in Serum or Plasma |
| 5484 | troponiinit(4532p-tnt) | ng/l | ng/l | 30 | 27 | 62% | name+unit | 0 |  | AF[0,14.31] AM[0,14.18] | N[23];A[7] |  |  |  | Troponin T.cardiac [Mass/volume] in Serum or Plasma |
| 5485 | troponiinit(4532p-tnt) |  |  | 18 | 17 | 38% | name | 100 |  |  | N[18] |  |  |  | Troponin T.cardiac [Mass/volume] in Serum or Plasma |
| 5486 | troponiinit(p-tnt) | ng/l | ng/l | 35 | 32 | 51% | name+unit | 0 |  |  |  |  |  |  | Troponin T.cardiac [Mass/volume] in Serum or Plasma |
| 5487 | troponiinit(p-tnt) |  |  | 34 | 31 | 49% | name | 100 |  | AM[0,15] | N[34] |  |  |  | Troponin T.cardiac [Mass/volume] in Serum or Plasma |
| 5488 | troponiinit(pikatesti)(b-tnt-o) |  |  | 57 | 50 | 100% | name | 100 |  | AF[0,50] AM[0,50] | N[57] |  |  |  | Troponin T.cardiac [Presence] in Blood |
| 5489 | u-kreatiniinimmol/l(u-albkre) | mmol/l | mmol/l | 1616 | 1116 | 99% | name+unit+values | 0 | [3.1, 4.1, 5, 5.8, 6.7, 7.8, 9.1, 10.68, 13.3] |  | N[32] |  | Urine |  | Creatinine [Moles/volume] in Urine |
| 5490 | u-kreatiniinimmol/l(u-albkre) |  |  | 18 | 17 | 1% | name | 100 |  |  |  |  | Urine |  | Creatinine [Moles/volume] in Urine |

