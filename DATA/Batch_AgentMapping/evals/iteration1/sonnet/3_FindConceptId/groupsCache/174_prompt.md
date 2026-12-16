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
Here is group 174.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 40769783 | Troponin T.cardiac [Mass/volume] in Serum or Plasma by High sensitivity method | LOINC | TRUE | ng/L | 0.982 | 1,516,890 |
| 3021337 | Troponin I.cardiac [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.973 | 16,525,740 |
| 3024316 | Viscosity of Plasma | LOINC | TRUE | cP | 0.971 | 12,140 |
| 3019800 | Troponin T.cardiac [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.969 | 2,507,330 |
| 3033745 | Troponin I.cardiac [Mass/volume] in Blood | LOINC | TRUE | ug/L | 0.955 | 38,655,570 |
| 3048529 | Troponin T.cardiac [Mass/volume] in Blood | LOINC | TRUE | ug/L | 0.953 | 11,465,700 |
| 36306105 | Troponin I.cardiac [Mass/volume] in Serum or Plasma by High sensitivity method | LOINC | TRUE | ng/L | 0.952 | 1,614,860 |
| 1469828 | Troponin I.cardiac [Mass/volume] in Serum, Plasma or Blood by High sensitivity method | LOINC | TRUE | ng/L | 0.942 | 0 |
| 3014576 | Chloride [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.941 | 394,272,380 |
| 3014111 | Lactate [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.938 | 28,332,170 |
| 3023103 | Potassium [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.937 | 421,865,550 |
| 3019550 | Sodium [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.935 | 410,617,930 |
| 3005491 | Lactate [Moles/volume] in Plasma venous | LOINC | TRUE | mmol/L | 0.932 | 144,830 |
| 3005456 | Potassium [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.927 | 7,525,580 |
| 3020410 | Lactate [Moles/volume] in Arterial plasma | LOINC | TRUE | mmol/L | 0.925 | 197,850 |
| 3019572 | Troponin T.cardiac [Mass/volume] in Venous blood | LOINC | TRUE | ug/L | 0.923 | 562,590 |
| 3047181 | Lactate [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.918 | 2,402,890 |
| 3018572 | Chloride [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.918 | 6,720,790 |
| 3000285 | Sodium [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.913 | 15,852,820 |
| 46235078 | Potassium [Moles/volume] in Serum, Plasma or Blood | LOINC | TRUE | mmol/L | 0.911 | 3,040,140 |
| 46235784 | Sodium [Moles/volume] in Serum, Plasma or Blood | LOINC | TRUE | mmol/L | 0.910 | 35,200 |
| 3000515 | Antithrombin actual/normal in Platelet poor plasma by Chromogenic method | LOINC | TRUE | % | 0.905 | 142,730 |
| 46235783 | Chloride [Moles/volume] in Serum, Plasma or Blood | LOINC | TRUE | mmol/L | 0.903 | 1,125,480 |
| 3965306 | Troponin T.cardiac [Mass/volume] in 6 hour Serum or Plasma | LOINC | TRUE | ng/L | 0.903 | 0 |
| 1469723 | Troponin I.cardiac [Mass/volume] in Serum, Plasma or Blood by Rapid immunoassay | LOINC | TRUE | ug/L | 0.901 | 0 |
| 1469858 | Troponin T.cardiac [Mass/volume] in Serum, Plasma or Blood by Rapid immunoassay | LOINC | TRUE | ug/L | 0.899 | 0 |
| 3041354 | Potassium [Moles/volume] in Venous blood | LOINC | TRUE | mmol/L | 0.881 | 4,832,210 |
| 3043409 | Potassium [Moles/volume] in Arterial blood | LOINC | TRUE | mmol/L | 0.879 | 4,817,960 |
| 3028271 | Lactate [Moles/volume] in Capillary blood | LOINC | TRUE | mmol/L | 0.877 | 102,780 |
| 3004825 | Lactate [Moles/volume] in Body fluid | LOINC | TRUE | mmol/L | 0.873 | 7,220 |
| 3041473 | Sodium [Moles/volume] in Venous blood | LOINC | TRUE | mmol/L | 0.871 | 118,510 |
| 3005757 | Coagulation factor V activity actual/normal in Platelet poor plasma by Coagulation assay | LOINC | TRUE | % | 0.870 | 14,530 |
| 3002348 | Coagulation factor XII activity actual/normal in Platelet poor plasma by Coagulation assay | LOINC | TRUE | % | 0.870 | 6,310 |
| 3004409 | Coagulation factor X activity actual/normal in Platelet poor plasma by Coagulation assay | LOINC | TRUE | % | 0.870 | 7,810 |
| 3043706 | Sodium [Moles/volume] in Arterial blood | LOINC | TRUE | mmol/L | 0.867 | 2,453,870 |
| 3022810 | Sodium [Moles/volume] in Body fluid | LOINC | TRUE | mmol/L | 0.867 | 1,226,520 |
| 37169616 | Lactate molar concentration in plasma | SNOMED | TRUE |  | 0.865 | 0 |
| 3008037 | Lactate [Moles/volume] in Venous blood | LOINC | TRUE | mmol/L | 0.865 | 836,870 |
| 3035285 | Chloride [Moles/volume] in Venous blood | LOINC | TRUE | mmol/L | 0.864 | 4,788,950 |
| 3040893 | Potassium [Moles/volume] in Capillary blood | LOINC | TRUE | mmol/L | 0.864 | 544,310 |
| 3013194 | Chloride [Moles/volume] in Body fluid | LOINC | TRUE | mmol/L | 0.863 | 350,670 |
| 3011547 | Coagulation factor VII activity actual/normal in Platelet poor plasma by Coagulation assay | LOINC | TRUE | % | 0.863 | 8,740 |
| 3019250 | Coagulation factor VIII activity actual/normal in Platelet poor plasma by Coagulation assay | LOINC | TRUE | % | 0.862 | 358,790 |
| 3038702 | Sodium [Moles/volume] in Capillary blood | LOINC | TRUE | mmol/L | 0.862 | 544,340 |
| 3031248 | Chloride [Moles/volume] in Arterial blood | LOINC | TRUE | mmol/L | 0.861 | 534,400 |
| 3039964 | Chloride [Moles/volume] in Capillary blood | LOINC | TRUE | mmol/L | 0.859 | 78,560 |
| 3005353 | Prothrombin activity actual/normal in Platelet poor plasma by Coagulation assay | LOINC | TRUE | % | 0.859 | 359,320 |
| 3036243 | Potassium [Moles/volume] in Body fluid | LOINC | TRUE | mmol/L | 0.859 | 9,793,470 |
| 3001036 | Coagulation factor VII+Coagulation factor X actual/normal in Platelet poor plasma by Coagulation assay | LOINC | TRUE | % | 0.858 | 0 |
| 3018405 | Lactate [Moles/volume] in Arterial blood | LOINC | TRUE | mmol/L | 0.857 | 4,651,140 |
| 3001850 | Coagulation factor XI activity actual/normal in Platelet poor plasma by Coagulation assay | LOINC | TRUE | % | 0.851 | 10,350 |
| 3020748 | Chloride [Moles/volume] in Water | LOINC | TRUE | mmol/L | 0.848 | 4,170 |
| 21491077 | Lactyl lactate [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.846 | 0 |
| 3009024 | Chloride [Moles/volume] in Specimen | LOINC | TRUE | mmol/L | 0.844 | 34,820 |
| 3013098 | Potassium [Moles/volume] in Specimen | LOINC | TRUE | mmol/L | 0.841 | 33,200 |
| 3006109 | Coagulation factor IX activity actual/normal in Platelet poor plasma by Coagulation assay | LOINC | TRUE | % | 0.840 | 44,230 |
| 3007733 | Chloride [Moles/volume] in Urine | LOINC | TRUE | mmol/L | 0.838 | 1,267,800 |
| 3003771 | Antithrombin Ag actual/normal in Platelet poor plasma by Immunoassay | LOINC | TRUE | % | 0.836 | 114,000 |
| 1091063 | Prothrombin time (PT) factor substitution in Platelet poor plasma by Coagulation assay --immediately after 1:1 addition of normal plasma/control | LOINC | TRUE | 1 | 0.834 | 0 |
| 3026681 | Sodium [Moles/volume] in Specimen | LOINC | TRUE | mmol/L | 0.833 | 34,440 |
| 3013823 | Potassium [Moles/volume] in Red Blood Cells | LOINC | TRUE | mmol/L | 0.832 | 2,130 |
| 3016038 | Potassium [Moles/volume] in Urine | LOINC | TRUE | mmol/L | 0.831 | 589,080 |
| 3003181 | Sodium [Moles/volume] in Urine | LOINC | TRUE | mmol/L | 0.825 | 2,477,530 |
| 3001838 | Sodium [Moles/volume] in Red Blood Cells | LOINC | TRUE | mmol/L | 0.822 | 32,160 |
| 37172998 | Antithrombin III percent activity in plasma | SNOMED | TRUE |  | 0.818 | 0 |
| 3018676 | Antithrombin [Units/volume] in Platelet poor plasma by Chromogenic method | LOINC | TRUE | 10*3.[iU]/L | 0.803 | 34,400 |
| 3032768 | Coagulation factor VIII activity actual/normal in Platelet poor plasma by Chromogenic method | LOINC | TRUE |  | 0.797 | 0 |
| 3030959 | Coagulation factor X activity actual/normal in Platelet poor plasma by Chromogenic method | LOINC | TRUE | % | 0.787 | 4,170 |
| 3026834 | Plasminogen actual/normal in Platelet poor plasma by Chromogenic method | LOINC | TRUE | % | 0.784 | 4,640 |
| 4268295 | Plasma antithrombin III activity | SNOMED | TRUE |  | 0.783 | 1,162,770 |
| 3023479 | Plasmin inhibitor actual/normal in Platelet poor plasma by Chromogenic method | LOINC | TRUE | % | 0.782 | 3,400 |
| 3010190 | Viscosity of Body fluid | LOINC | TRUE | cP | 0.740 | 8,520 |
| 4267527 | Plasma viscosity - finding | SNOMED | TRUE |  | 0.739 | 0 |
| 4058480 | Blood/plasma viscosimetry | SNOMED | TRUE |  | 0.732 | 0 |
| 3028652 | Viscosity of Blood | LOINC | TRUE | cP | 0.722 | 0 |
| 3010493 | Viscosity of Serum | LOINC | TRUE | cP | 0.717 | 27,540 |
| 4153143 | Plasma viscosity measurement | SNOMED | TRUE |  | 0.680 | 0 |
| 3042641 | Viscosity of Water | LOINC | TRUE | cP | 0.666 | 0 |
| 4193621 | Viscosity | SNOMED | TRUE |  | 0.658 | 59,160 |
| 4013086 | Plasma viscosity within reference range | SNOMED | TRUE |  | 0.650 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 4910 | p-at3-spr | % | % | 329 | 313 | 73% | name+unit+values | 0 | [87, 91, 95, 98, 100, 103, 107, 110, 116] | AF[87,111] | A[88] |  | Plasma |  | Antithrombin activity actual/Normal in Plasma by Chromogenic method |
| 4911 | p-at3/spr | % | % | 61 | 58 | 100% | name+unit | 0 |  |  | A[19] |  | Plasma |  | Antithrombin activity actual/Normal in Plasma by Chromogenic method |
| 4912 | p-at3spr | % | % | 55 | 53 | 100% | name+unit | 0 |  |  | A[15] |  | Plasma |  | Antithrombin activity actual/Normal in Plasma by Chromogenic method |
| 4913 | p-clhoi | mmol/l | mmol/l | 161 | 125 | 100% | name+unit+values | 0 | [97, 99, 101, 102, 103, 105, 106, 107, 108] |  | A[17] |  | Plasma |  | Chloride [Moles/volume] in Plasma |
| 4914 | p-k-hoi | mmol/l | mmol/l | 15 | 13 | 100% | name+unit | 0 |  |  |  |  | Plasma |  | Potassium [Moles/volume] in Plasma |
| 4915 | p-k-ses | mmol/l | mmol/l | 571 | 149 | 97% | name+unit+values | 0 | [3.5, 3.7, 3.9, 4, 4.2, 4.3, 4.5, 4.7, 5.26] |  | A[136] |  | Plasma |  | Potassium [Moles/volume] in Plasma |
| 4916 | p-k-ses |  |  | 16 | 15 | 3% | name | 100 |  |  |  |  | Plasma |  | Potassium [Moles/volume] in Plasma |
| 4917 | p-khoi | mmol/l | mmol/l | 47 | 47 | 16% | name+unit | 0 |  |  | A[6] |  | Plasma |  | Potassium [Moles/volume] in Plasma |
| 4918 | p-khoi |  |  | 242 | 195 | 84% | name+values | 0 | [3.4, 3.6, 3.7, 3.9, 4, 4.1, 4.3, 4.5, 4.7] |  | A[28] |  | Plasma |  | Potassium [Moles/volume] in Plasma |
| 4919 | p-lakthoi | mmol/l | mmol/l | 31 | 31 | 12% | name+unit | 0 |  |  | A[6] |  | Plasma |  | Lactate [Moles/volume] in Plasma |
| 4920 | p-lakthoi |  |  | 228 | 188 | 88% | name+values | 0 | [0.75, 0.9, 1.02, 1.13, 1.22, 1.38, 1.59, 1.91, 2.56] |  | A[36] |  | Plasma |  | Lactate [Moles/volume] in Plasma |
| 4921 | p-na-hoi | mmol/l | mmol/l | 15 | 13 | 100% | name+unit | 0 |  |  |  |  | Plasma |  | Sodium [Moles/volume] in Plasma |
| 4922 | p-na-ses | mmol/l | mmol/l | 454 | 141 | 97% | name+unit+values | 0 | [134, 135.3, 137, 138, 139, 140, 141, 143, 144] |  | A[155] |  | Plasma |  | Sodium [Moles/volume] in Plasma |
| 4923 | p-na-ses |  |  | 16 | 15 | 3% | name | 100 |  |  |  |  | Plasma |  | Sodium [Moles/volume] in Plasma |
| 4924 | p-nahoi | mmol/l | mmol/l | 289 | 235 | 100% | name+unit+values | 0 | [132, 134, 135, 137, 139, 140, 141, 142, 144] |  | A[121] |  | Plasma |  | Sodium [Moles/volume] in Plasma |
| 4925 | p-tni-o | ng/l | ng/l | 33 | 29 | 11% | name+unit | 0 |  |  | H[27] | P -Troponiini I (kval) | Plasma | Qualitative test (also semi-quantitative) | Troponin I.cardiac [Mass/volume] in Plasma |
| 4926 | p-tni-o |  |  | 266 | 235 | 89% | name | 100 |  |  | N[173] | P -Troponiini I (kval) | Plasma | Qualitative test (also semi-quantitative) | Troponin I.cardiac [Mass/volume] in Plasma |
| 4927 | p-tnt(pi) |  |  | 12 | 9 | 100% | name | 100 |  |  | N[12] |  | Plasma |  | Troponin T.cardiac [Mass/volume] in Plasma |
| 4928 | p-tnt-hoi | ng/l | ng/l | 20 | 11 | 11% | name+unit | 0 |  |  |  |  | Plasma |  | Troponin T.cardiac [Mass/volume] in Plasma |
| 4929 | p-tnt-hoi |  |  | 157 | 93 | 89% | name | 94.27 |  |  |  |  | Plasma |  | Troponin T.cardiac [Mass/volume] in Plasma |
| 4930 | p-tnt-hy | ng/l | ng/l | 53 | 41 | 7% | name+unit | 1.89 |  | AF[0,40] AM[0,40] |  |  | Plasma |  | Troponin T.cardiac [Mass/volume] in Plasma by High sensitivity method |
| 4931 | p-tnt-hy |  |  | 699 | 517 | 93% | name | 93.85 |  | AF[0,40.14] AM[0,40] |  |  | Plasma |  | Troponin T.cardiac [Mass/volume] in Plasma by High sensitivity method |
| 4932 | p-tnt-lb | ng/l | ng/l | 160 | 85 | 14% | name+unit+values | 0 | [44, 47, 52, 55, 65, 81, 115, 179, 425] | AF[,50] AM[,50] | A[115] |  | Plasma |  | Troponin T.cardiac [Mass/volume] in Plasma |
| 4933 | p-tnt-lb |  |  | 991 | 635 | 86% | name | 100 |  | AF[,50] AM[,50] | A[69] |  | Plasma |  | Troponin T.cardiac [Mass/volume] in Plasma |
| 4934 | p-tnt-o | ng/l | ng/l | 1418 | 862 | 7% | name+unit+values | 0 | [42, 45, 48, 52, 57, 65, 76, 106, 198] | AF[0,40.8] AM[0,40.54] | N[62];A[271];H[1017] | P -Troponiini T (kval) | Plasma | Qualitative test (also semi-quantitative) | Troponin T.cardiac [Mass/volume] in Plasma |
| 4935 | p-tnt-o |  |  | 18148 | 10892 | 93% | name+values | 98.68 | [43, 47, 52, 61, 70, 70, 83, 132, 221] | AF[0,40.56] AM[0,40.87] | N[2453];A[11];H[206] | P -Troponiini T (kval) | Plasma | Qualitative test (also semi-quantitative) | Troponin T.cardiac [Mass/volume] in Plasma |
| 4936 | p-tnt-p |  |  | 15 | 15 | 100% | name | 100 |  |  |  |  | Plasma | Upright (standing) | Troponin T.cardiac [Mass/volume] in Plasma |
| 4937 | p-tnt-poc |  |  | 152 | 86 | 100% | name | 100 |  |  |  |  | Plasma |  | Troponin T.cardiac [Mass/volume] in Plasma by Point of care |
| 4938 | p-tnt-vt | ng/l | ng/l | 1259 | 601 | 13% | name+unit+values | 0.16 | [43, 46, 49, 54, 59, 69, 90, 124, 233] | AF[0,50] AM[0,50] | N[25];A[832] |  | Plasma |  | Troponin T.cardiac [Mass/volume] in Plasma |
| 4939 | p-tnt-vt |  |  | 8733 | 4922 | 87% | name | 99.43 |  | AF[0,50] AM[0,50] | N[859];A[25] |  | Plasma |  | Troponin T.cardiac [Mass/volume] in Plasma |
| 4940 | p-tnthoi | ng/l | ng/l | 11 | 9 | 5% | name+unit | 0 |  |  |  |  | Plasma |  | Troponin T.cardiac [Mass/volume] in Plasma |
| 4941 | p-tnthoi |  |  | 202 | 174 | 95% | name | 100 |  |  |  |  | Plasma |  | Troponin T.cardiac [Mass/volume] in Plasma |
| 4942 | p-tntp | ng/l | ng/l | 19 | 11 | 27% | name+unit | 0 |  |  |  |  | Plasma |  | Troponin T.cardiac [Mass/volume] in Plasma |
| 4943 | p-tntp |  |  | 51 | 36 | 73% | name | 100 |  | AF[,50] AM[,50] | N[51] |  | Plasma |  | Troponin T.cardiac [Mass/volume] in Plasma |
| 4944 | p-tt-hus | % | % | 15 | 14 | 56% | name+unit | 0 |  |  |  |  | Plasma |  | Coagulation tissue factor induced.activity actual/Normal in Platelet poor plasma by Coagulation assay |
| 4945 | p-tt-hus |  |  | 12 | 12 | 44% | name | 16.67 |  |  |  |  | Plasma |  | Coagulation tissue factor induced.activity actual/Normal in Platelet poor plasma by Coagulation assay |
| 4946 | p-tt-spa | % | % | 450 | 400 | 78% | name+unit+values | 0.22 | [62, 74, 80, 87, 92, 97, 102, 110, 122] | AF[72.62,129.62] AM[70.71,129] | N[12];A[120] |  | Plasma |  | Coagulation tissue factor induced.activity actual/Normal in Platelet poor plasma by Coagulation assay |
| 4947 | p-tt-spa |  |  | 124 | 120 | 22% | name+values | 12.9 | [77, 84, 89, 96, 101, 107, 113, 120, 128] | AF[74.92,123.12] AM[75,123] | A[28] |  | Plasma |  | Coagulation tissue factor induced.activity actual/Normal in Platelet poor plasma by Coagulation assay |
| 4948 | p-tt-spr | % | % | 512 | 464 | 84% | name+unit+values | 0.2 | [72, 81, 86, 90, 95, 100, 107, 112, 124] | AF[75,123] AM[75,123] | A[115] |  | Plasma |  | Coagulation tissue factor induced.activity actual/Normal in Platelet poor plasma by Coagulation assay |
| 4949 | p-tt-spr |  |  | 97 | 89 | 16% | name+values | 13.4 | [65, 81, 86, 93, 99, 104, 111, 118, 123] |  | A[21] |  | Plasma |  | Coagulation tissue factor induced.activity actual/Normal in Platelet poor plasma by Coagulation assay |
| 4950 | p-ttspr | % | % | 66 | 60 | 92% | name+unit+values | 0 | [78, 83, 86, 90, 96, 100, 107, 113, 115] |  | A[7] |  | Plasma |  | Coagulation tissue factor induced.activity actual/Normal in Platelet poor plasma by Coagulation assay |
| 4951 | p-ttspr |  |  | 6 | 6 | 8% | name | 100 |  |  |  |  | Plasma |  | Coagulation tissue factor induced.activity actual/Normal in Platelet poor plasma by Coagulation assay |
| 4952 | p-viskos |  |  | 36 | 21 | 8% | name | 100 |  |  | A[17] | P -Viskositeetti | Plasma |  | Viscosity in Plasma |
| 4953 | pt-nkäsp |  |  | 7 | 6 | 100% | name | 100 |  |  |  |  | Patient |  |  |

