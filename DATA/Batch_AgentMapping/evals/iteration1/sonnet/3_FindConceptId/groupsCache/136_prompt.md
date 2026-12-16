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
Here is group 136.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3004789 | Transferrin [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 1.000 | 7,008,090 |
| 40769427 | Triglyceride [Moles/volume] in Peritoneal fluid | LOINC | TRUE | mmol/L | 1.000 | 0 |
| 3042010 | Triglyceride [Moles/volume] in Pleural fluid | LOINC | TRUE | mmol/L | 1.000 | 0 |
| 3025839 | Triglyceride [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 1.000 | 3,225,460 |
| 3023386 | Triglyceride [Mass/volume] in Peritoneal fluid | LOINC | TRUE | mg/L | 0.953 | 13,990 |
| 3034207 | Triglyceride [Mass/volume] in Pleural fluid | LOINC | TRUE | mg/L | 0.947 | 17,880 |
| 3022192 | Triglyceride [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.926 | 122,062,100 |
| 3048773 | Triglyceride [Moles/volume] in Serum or Plasma --fasting | LOINC | TRUE | mmol/L | 0.925 | 0 |
| 3002903 | Transferrin [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.924 | 35,660 |
| 3005080 | Thrombin time in Control Platelet poor plasma by Coagulation assay | LOINC | TRUE | s | 0.908 | 1,570 |
| 42868436 | Triglyceride [Moles/volume] in Pericardial fluid | LOINC | TRUE | mmol/L | 0.905 | 0 |
| 648872 | Transferrin [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.903 | 0 |
| 3038920 | Triglyceride in VLDL [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.898 | 1,410 |
| 3019038 | Triglyceride [Moles/volume] in Serum or Plasma --12 hours fasting | LOINC | TRUE | mmol/L | 0.894 | 0 |
| 42868692 | Triglyceride [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.892 | 54,410 |
| 3012789 | Triglyceride [Moles/volume] in Specimen | LOINC | TRUE | mmol/L | 0.887 | 7,410 |
| 40762129 | Triglyceride [Mass/volume] in Peritoneal dialysis fluid | LOINC | TRUE | mg/L | 0.884 | 0 |
| 3050630 | Triglyceride in HDL 3 [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.883 | 0 |
| 1988962 | Transferrin [Mass/volume] in Serum or Plasma by Electrophoresis | LOINC | TRUE | mg/L | 0.881 | 0 |
| 3023017 | Iron/Transferrin [Mass Ratio] in Serum or Plasma | LOINC | TRUE | /10*6 | 0.874 | 166,840 |
| 3026101 | Triglyceride [Moles/volume] in Body fluid | LOINC | TRUE | mmol/L | 0.873 | 11,160 |
| 3039084 | Triglyceride [Moles/volume] in Synovial fluid | LOINC | TRUE | mmol/L | 0.873 | 0 |
| 37208861 | Transferrin mass concentration in serum | SNOMED | TRUE |  | 0.871 | 0 |
| 37208860 | Transferrin mass concentration in plasma | SNOMED | TRUE |  | 0.870 | 0 |
| 3015399 | Transferrin receptor.soluble [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.870 | 26,540 |
| 3007886 | Transferrin [Mass/volume] in Urine | LOINC | TRUE | mg/L | 0.865 | 0 |
| 42868409 | Thrombin time.high dose in Platelet poor plasma by Coagulation assay | LOINC | TRUE | s | 0.865 | 0 |
| 3001122 | Ferritin [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.860 | 17,170,840 |
| 3040324 | Triglyceride in HDL 2 [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.858 | 0 |
| 3037666 | Prothrombin time (PT) in Platelet poor plasma by Coagulation 1:1 saline | LOINC | TRUE | s | 0.857 | 3,020 |
| 46235718 | Delta aPTT [Time] in Platelet poor plasma by Coagulation assay | LOINC | TRUE | s | 0.854 | 0 |
| 3033891 | Prothrombin time (PT) in Control Platelet poor plasma by Coagulation assay | LOINC | TRUE | s | 0.822 | 795,060 |
| 3048415 | Thrombin time in Platelet poor plasma by Coagulation assay --after addition of heparinase | LOINC | TRUE | s | 0.818 | 1,250 |
| 3022217 | INR in Platelet poor plasma by Coagulation assay | LOINC | TRUE | 1 | 0.816 | 72,776,170 |
| 40757502 | Cholesterol [Moles/volume] in Peritoneal fluid | LOINC | TRUE | mmol/L | 0.816 | 0 |
| 42868732 | Triglyceride in peritoneal fluid/Triglyceride in serum | LOINC | TRUE | 1 | 0.815 | 0 |
| 3014391 | Thrombin time [Interpretation] in Blood | LOINC | TRUE |  | 0.808 | 2,290 |
| 3042605 | INR in Platelet poor plasma or blood by Coagulation assay | LOINC | TRUE | 1 | 0.805 | 1,518,890 |
| 3018677 | aPTT in Platelet poor plasma by Coagulation assay | LOINC | TRUE | s | 0.803 | 30,113,660 |
| 3041133 | Prothrombin time (PT) in Platelet poor plasma by Coagulation assay --baseline | LOINC | TRUE | s | 0.794 | 0 |
| 3023055 | Clot Lysis [Time] in Platelet poor plasma by Coagulation assay | LOINC | TRUE | min | 0.786 | 25,530 |
| 3042131 | Prothrombin time (PT) PIVKA sensitive actual/normal in Platelet poor plasma by Coagulation assay | LOINC | TRUE | % | 0.784 | 0 |
| 3001036 | Coagulation factor VII+Coagulation factor X actual/normal in Platelet poor plasma by Coagulation assay | LOINC | TRUE | % | 0.783 | 0 |
| 3046629 | Coagulation factor II inhibitor [Units/volume] in Platelet poor plasma by Coagulation assay | LOINC | TRUE | 10*3.[arb'U]/L | 0.776 | 1,050 |
| 1091858 | Prothrombin time (PT) factor substitution [Time Ratio] in Control Platelet poor plasma by Coagulation assay --2H post incubation with 1:1 normal plasma | LOINC | TRUE |  | 0.775 | 0 |
| 3039709 | Prothrombin time (PT) PIVKA insensitive actual/normal in Platelet poor plasma by Coagulation assay | LOINC | TRUE | % | 0.773 | 0 |
| 3008561 | Activated protein C resistance [Time Ratio] in Platelet poor plasma by Coagulation assay | LOINC | TRUE | 1 | 0.770 | 29,200 |
| 36031978 | Prothrombin time (PT) factor substitution in Platelet poor plasma by Coagulation assay --immediately after 1:1 addition of normal plasma | LOINC | TRUE | s | 0.770 | 0 |
| 40763297 | Ecarin clotting time (ECT) in Platelet poor plasma by Coagulation assay | LOINC | TRUE | s | 0.769 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3852 | -transf | g/l | g/l | 148 | 87 | 32% | name+unit+values | 3.38 | [2.02, 2.28, 2.41, 2.52, 2.62, 2.75, 2.93, 3.1, 3.29] |  | N[16] |  |  |  | Transferrin [Mass/volume] in Serum or Plasma |
| 3853 | -transf |  |  | 316 | 300 | 68% | name+values | 0.32 | [2.01, 2.21, 2.31, 2.44, 2.54, 2.63, 2.76, 2.88, 3.12] |  | N[65] |  |  |  | Transferrin [Mass/volume] in Serum or Plasma |
| 3854 | -trigly | mmol/l | mmol/l | 234 | 183 | 91% | name+unit+values | 0 | [0.27, 0.44, 0.63, 0.87, 1.11, 1.34, 1.97, 3.36, 5.75] |  | N[86] |  |  |  | Triglyceride [Moles/volume] in Serum or Plasma |
| 3855 | -trigly |  |  | 22 | 21 | 9% | name | 31.82 |  |  |  |  |  |  | Triglyceride [Moles/volume] in Serum or Plasma |
| 3856 | as-trigly | mmol/l | mmol/l | 75 | 61 | 91% | name+unit+values | 1.33 | [0.36, 0.4, 0.5, 0.62, 0.8, 1.2, 2.1, 3.8, 7.3] |  |  | As-Triglyseridit | Ascitic fluid |  | Triglyceride [Moles/volume] in Peritoneal fluid |
| 3857 | as-trigly |  |  | 7 | 7 | 9% | name | 100 |  |  |  | As-Triglyseridit | Ascitic fluid |  | Triglyceride [Moles/volume] in Peritoneal fluid |
| 3858 | fp-trans | g/l | g/l | 56 | 46 | 100% | name+unit | 0 |  | AF[1.95,3.48] | N[41];A[15] |  | Fasting plasma |  | Transferrin [Mass/volume] in Serum or Plasma |
| 3859 | fp-transf | g/l | g/l | 175849 | 64067 | 99% | name+unit+values | 0.02 | [1.55, 1.77, 1.9, 2.07, 2.2, 2.35, 2.5, 2.7, 3] | AF[1.87,3.35] AM[1.86,3.35] MF[1.82,3.25] MM[1.85,3.3] | N[54646];A[30506];L[16595];LL[12];H[3276] | fP-Transferriini | Fasting plasma |  | Transferrin [Mass/volume] in Serum or Plasma |
| 3860 | fp-transf |  |  | 1254 | 1047 | 1% | name | 100 |  | AF[1.86,3.36] AM[1.9,3.45] | N[27];A[12] | fP-Transferriini | Fasting plasma |  | Transferrin [Mass/volume] in Serum or Plasma |
| 3861 | fp-trigl | mmol/l | mmol/l | 8568 | 1590 | 99% | name+unit+values | 0 | [0.76, 0.92, 1.06, 1.21, 1.36, 1.53, 1.75, 2.06, 2.55] | AF[0,1.96] AM[0,1.95] | N[6594];A[1974] |  | Fasting plasma |  | Triglyceride [Moles/volume] in Serum or Plasma |
| 3862 | fp-trigl |  |  | 91 | 88 | 1% | name+values | 14.29 | [0.7, 0.8, 0.8, 1, 1.1, 1.2, 1.4, 1.7, 2.1] | AM[0.41,2.52] |  |  | Fasting plasma |  | Triglyceride [Moles/volume] in Serum or Plasma |
| 3863 | fp-trigly | mmol/l | mmol/l | 1397666 | 350744 | 99% | name+unit+values | 0 | [0.7, 0.83, 0.96, 1.1, 1.21, 1.4, 1.6, 1.9, 2.42] | AF[0.4,1.99] AM[0.39,1.98] MF[0.31,1.7] MM[0.3,1.69] | N[257025];A[158847];AA[14];L[107];H[76611] | fP-Triglyseridit | Fasting plasma |  | Triglyceride [Moles/volume] in Serum or Plasma |
| 3864 | fp-trigly |  |  | 19123 | 15715 | 1% | name | 100 |  | AF[0.41,1.8] AM[0.39,1.78] | N[653];A[811];H[9] | fP-Triglyseridit | Fasting plasma |  | Triglyceride [Moles/volume] in Serum or Plasma |
| 3865 | fs-transf | g/l | g/l | 31803 | 15728 | 96% | name+unit+values | 0 | [1.7, 1.9, 2.1, 2.2, 2.4, 2.5, 2.7, 2.83, 3.11] | AF[1.83,3.28] AM[1.81,3.24] MF[1.9,3.43] MM[1.95,3.5] | N[4729];A[5619];L[571];H[541] | fS-Transferriini | Fasting serum |  | Transferrin [Mass/volume] in Serum or Plasma |
| 3866 | fs-transf |  |  | 769 | 507 | 2% | name+values | 77.37 | [1.9, 2.16, 2.35, 2.49, 2.67, 2.79, 2.98, 3.3, 3.6] | AF[1.8,3.2] AM[1.8,3.2] | N[9];A[160];L[14];H[17] | fS-Transferriini | Fasting serum |  | Transferrin [Mass/volume] in Serum or Plasma |
| 3867 | fs-trigly | mmol/l | mmol/l | 283728 | 117110 | 100% | name+unit+values | 0 | [0.69, 0.83, 0.97, 1.1, 1.26, 1.43, 1.66, 1.99, 2.55] | AF[0.01,1.9] AM[0.01,1.89] MF[0,1.82] MM[,1.86] | N[62431];A[3709];H[59326] | fS-Triglyseridit | Fasting serum |  | Triglyceride [Moles/volume] in Serum or Plasma |
| 3868 | fs-trigly |  |  | 829 | 719 | 0% | name | 100 |  | AF[0.11,1.99] AM[0,1.94] | N[61];H[11] | fS-Triglyseridit | Fasting serum |  | Triglyceride [Moles/volume] in Serum or Plasma |
| 3869 | p-traihus | s | s | 15 | 15 | 29% | name+unit | 0 |  |  |  |  | Plasma |  | Thrombin time [Time] in Platelet poor plasma by Coagulation assay |
| 3870 | p-traihus |  |  | 36 | 34 | 71% | name | 2.78 |  | AF[16,19] AM[16,19] | N[19] |  | Plasma |  | Thrombin time [Time] in Platelet poor plasma by Coagulation assay |
| 3871 | p-traika | s | s | 153 | 147 | 43% | name+unit+values | 0 | [19, 19, 20, 20, 20, 21, 22, 23, 26] |  | A[17] |  | Plasma |  | Thrombin time [Time] in Platelet poor plasma by Coagulation assay |
| 3872 | p-traika |  |  | 206 | 199 | 57% | name | 80.1 |  |  |  |  | Plasma |  | Thrombin time [Time] in Platelet poor plasma by Coagulation assay |
| 3873 | p-traispr |  |  | 447 | 408 | 80% | name | 100 |  |  | N[6] |  | Plasma |  | Thrombin time [Time] in Platelet poor plasma by Coagulation assay |
| 3874 | p-trigly | mmol/l | mmol/l | 346901 | 159543 | 99% | name+unit+values | 0 | [0.7, 0.85, 0.98, 1.1, 1.24, 1.4, 1.62, 1.92, 2.48] | AF[0.45,1.99] AM[0.45,1.99] MF[0.3,1.9] MM[0.3,1.9] | N[150212];A[30149];H[30236];I[10] | P -Triglyseridit | Plasma |  | Triglyceride [Moles/volume] in Serum or Plasma |
| 3875 | p-trigly |  |  | 2786 | 2475 | 1% | name | 100 |  | AF[0.45,2.01] AM[0.45,1.95] | N[30];A[13] | P -Triglyseridit | Plasma |  | Triglyceride [Moles/volume] in Serum or Plasma |
| 3876 | pf-trigly | mmol/l | mmol/l | 598 | 481 | 65% | name+unit+values | 0.67 | [0.16, 0.2, 0.24, 0.28, 0.31, 0.4, 0.46, 0.6, 1.83] |  | N[6];A[15] | Pf-Triglyseridit | Pleural fluid |  | Triglyceride [Moles/volume] in Pleural fluid |
| 3877 | pf-trigly |  |  | 329 | 292 | 35% | name | 100 |  |  |  | Pf-Triglyseridit | Pleural fluid |  | Triglyceride [Moles/volume] in Pleural fluid |
| 3878 | pt-ttr+inr | % | % | 1974 | 196 | 76% | name+unit+values | 0 | [36, 52, 60, 68, 73, 78, 83, 91, 99] |  |  |  | Patient |  | Coagulation tissue factor induced.INR [Ratio] in Platelet poor plasma by Coagulation assay |
| 3879 | pt-ttr+inr |  |  | 609 | 202 | 24% | name | 100 |  |  |  |  | Patient |  | Coagulation tissue factor induced.INR [Ratio] in Platelet poor plasma by Coagulation assay |
| 3880 | s-trigly | mmol/l | mmol/l | 50745 | 40506 | 100% | name+unit+values | 0 | [0.7, 0.8, 0.92, 1.08, 1.2, 1.4, 1.6, 1.9, 2.4] | AF[0,2] AM[0,2] | N[40336];A[153];H[8415];I[6] | S -Triglyseridit | Serum |  | Triglyceride [Moles/volume] in Serum or Plasma |
| 3881 | s-trigly |  |  | 173 | 163 | 0% | name | 95.95 |  |  |  | S -Triglyseridit | Serum |  | Triglyceride [Moles/volume] in Serum or Plasma |

