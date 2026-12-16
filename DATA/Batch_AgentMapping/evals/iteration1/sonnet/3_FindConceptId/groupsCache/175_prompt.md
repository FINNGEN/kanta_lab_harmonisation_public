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
Here is group 175.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3019250 | Coagulation factor VIII activity actual/normal in Platelet poor plasma by Coagulation assay | LOINC | TRUE | % | 1.000 | 358,790 |
| 3002348 | Coagulation factor XII activity actual/normal in Platelet poor plasma by Coagulation assay | LOINC | TRUE | % | 1.000 | 6,310 |
| 3011547 | Coagulation factor VII activity actual/normal in Platelet poor plasma by Coagulation assay | LOINC | TRUE | % | 1.000 | 8,740 |
| 3001850 | Coagulation factor XI activity actual/normal in Platelet poor plasma by Coagulation assay | LOINC | TRUE | % | 1.000 | 10,350 |
| 3006109 | Coagulation factor IX activity actual/normal in Platelet poor plasma by Coagulation assay | LOINC | TRUE | % | 1.000 | 44,230 |
| 3016407 | Fibrinogen [Mass/volume] in Platelet poor plasma by Coagulation assay | LOINC | TRUE | mg/L | 1.000 | 7,649,810 |
| 3016628 | Fibrinogen Ag [Mass/volume] in Platelet poor plasma by Immunoassay | LOINC | TRUE | mg/L | 1.000 | 16,840 |
| 3000963 | Hemoglobin [Mass/volume] in Blood | LOINC | TRUE | g/L | 1.000 | 404,041,080 |
| 3027279 | Herpes simplex virus Ag [Presence] in Specimen by Immunofluorescence | LOINC | TRUE |  | 1.000 | 2,390 |
| 40763480 | Human metapneumovirus Ag [Presence] in Specimen | LOINC | TRUE |  | 1.000 | 7,830 |
| 3002022 | Protein C Ag actual/normal in Platelet poor plasma by Immunoassay | LOINC | TRUE | % | 1.000 | 40,750 |
| 3037201 | Protein S Ag actual/normal in Platelet poor plasma by Immunoassay | LOINC | TRUE | % | 1.000 | 48,140 |
| 3001684 | Respiratory syncytial virus Ag [Presence] in Specimen | LOINC | TRUE |  | 1.000 | 15,420 |
| 3036035 | von Willebrand factor (vWf) Ag actual/normal in Platelet poor plasma by Immunoassay | LOINC | TRUE | % | 1.000 | 49,160 |
| 3006549 | Herpes simplex virus 1 Ag [Presence] in Specimen by Immunofluorescence | LOINC | TRUE |  | 0.970 | 36,120 |
| 40770918 | von Willebrand factor (vWf).activity actual/normal in Platelet poor plasma by Immunoassay | LOINC | TRUE | % | 0.968 | 6,870 |
| 3020629 | Protein S Free Ag actual/normal in Platelet poor plasma by Immunoassay | LOINC | TRUE | % | 0.965 | 41,160 |
| 3026785 | Coagulation factor VII activity actual/normal [Molar ratio] in Platelet poor plasma by Coagulation assay | LOINC | TRUE | % | 0.961 | 0 |
| 3026618 | Herpes simplex virus 2 Ag [Presence] in Specimen by Immunofluorescence | LOINC | TRUE |  | 0.952 | 28,140 |
| 36304905 | Coagulation factor IX activity actual/normal in Platelet poor plasma by Chromogenic method | LOINC | TRUE | % | 0.948 | 0 |
| 3037950 | Fibrinogen Ag [Mass/volume] in Platelet poor plasma by Nephelometry | LOINC | TRUE | mg/L | 0.944 | 22,600 |
| 3007602 | Herpes simplex virus Ag [Presence] in Genital specimen by Immunofluorescence | LOINC | TRUE |  | 0.944 | 0 |
| 3032768 | Coagulation factor VIII activity actual/normal in Platelet poor plasma by Chromogenic method | LOINC | TRUE |  | 0.943 | 0 |
| 3020426 | Respiratory syncytial virus Ag [Presence] in Specimen by Immunoassay | LOINC | TRUE |  | 0.942 | 59,180 |
| 44816701 | von Willebrand factor (vWf).activity actual/normal in Control Platelet poor plasma by Immunoassay | LOINC | TRUE | % | 0.942 | 0 |
| 3001036 | Coagulation factor VII+Coagulation factor X actual/normal in Platelet poor plasma by Coagulation assay | LOINC | TRUE | % | 0.942 | 0 |
| 3005880 | Parainfluenza virus 3 Ag [Presence] in Specimen | LOINC | TRUE |  | 0.941 | 113,860 |
| 3005757 | Coagulation factor V activity actual/normal in Platelet poor plasma by Coagulation assay | LOINC | TRUE | % | 0.938 | 14,530 |
| 3005444 | Respiratory syncytial virus Ag [Presence] in Specimen by Immunofluorescence | LOINC | TRUE |  | 0.936 | 459,470 |
| 3010464 | Parainfluenza virus 1 Ag [Presence] in Specimen | LOINC | TRUE |  | 0.935 | 113,860 |
| 3025899 | Herpes simplex virus Ag [Presence] in Specimen by Immunoassay | LOINC | TRUE |  | 0.935 | 0 |
| 3004409 | Coagulation factor X activity actual/normal in Platelet poor plasma by Coagulation assay | LOINC | TRUE | % | 0.935 | 7,810 |
| 3001964 | Herpes simplex virus Ag [Presence] in Specimen | LOINC | TRUE |  | 0.934 | 2,150 |
| 3039848 | Human metapneumovirus Ag [Presence] in Specimen by Immunofluorescence | LOINC | TRUE |  | 0.934 | 5,330 |
| 3004489 | Herpes simplex virus 1 Ag [Presence] in Genital specimen by Immunofluorescence | LOINC | TRUE |  | 0.934 | 0 |
| 3021578 | Parainfluenza virus 2 Ag [Presence] in Specimen | LOINC | TRUE |  | 0.933 | 113,860 |
| 3017528 | Coagulation factor IX Ag actual/normal in Platelet poor plasma by Immunoassay | LOINC | TRUE | % | 0.933 | 0 |
| 3003771 | Antithrombin Ag actual/normal in Platelet poor plasma by Immunoassay | LOINC | TRUE | % | 0.932 | 114,000 |
| 3020287 | Protein C actual/normal in Platelet poor plasma by Coagulation assay | LOINC | TRUE | % | 0.930 | 80,090 |
| 3024402 | Coagulation factor VII+Acarboxy Ag activity actual/normal in Platelet poor plasma by Immunoassay | LOINC | TRUE | % | 0.927 | 0 |
| 3005948 | Herpes simplex virus Ag [Presence] in Skin by Immunofluorescence | LOINC | TRUE |  | 0.926 | 0 |
| 3024942 | Coagulation factor VIII inhibitor [Units/volume] in Platelet poor plasma by Coagulation assay | LOINC | TRUE | [beth'U] | 0.926 | 5,320 |
| 3020066 | Coagulation factor XIII activity actual/normal in Platelet poor plasma by Chromogenic method | LOINC | TRUE | % | 0.925 | 5,040 |
| 3029847 | von Willebrand factor (vWf).collagen binding activity actual/normal in Platelet poor plasma by Immunoassay | LOINC | TRUE | % | 0.925 | 4,520 |
| 3023002 | Herpes simplex virus 2 Ag [Presence] in Genital specimen by Immunofluorescence | LOINC | TRUE |  | 0.924 | 0 |
| 3036669 | Protein S actual/normal in Platelet poor plasma by Coagulation assay | LOINC | TRUE | % | 0.923 | 118,250 |
| 3011699 | Coagulation factor VIII inhibitor [Presence] in Platelet poor plasma by Coagulation assay | LOINC | TRUE |  | 0.922 | 10,620 |
| 3033904 | Coagulation factor XI Ag actual/normal in Platelet poor plasma by Immunoassay | LOINC | TRUE | % | 0.920 | 0 |
| 3026136 | Coagulation factor VIII activity actual/normal in Platelet poor plasma by Coagulation.2 stage | LOINC | TRUE | % | 0.920 | 1,060 |
| 44816700 | von Willebrand factor (vWf).activity actual/normal in Platelet poor plasma by Immunoassay --immediately after 1:1 addition of normal plasma | LOINC | TRUE | % | 0.918 | 0 |
| 3030424 | Coagulation factor VII Ag actual/normal in Platelet poor plasma by Immunoassay | LOINC | TRUE | % | 0.917 | 1,530 |
| 3002124 | von Willebrand factor (vWf) Ag [Units/volume] in Platelet poor plasma by Immunoassay | LOINC | TRUE | 10*3.[iU]/L | 0.915 | 9,140 |
| 3052074 | Coagulation factor VIII Ag actual/normal in Platelet poor plasma by Immunoassay | LOINC | TRUE | % | 0.915 | 2,770 |
| 3042899 | Herpes simplex virus Ag [Presence] in Bronchial specimen by Immunofluorescence | LOINC | TRUE |  | 0.915 | 0 |
| 3005353 | Prothrombin activity actual/normal in Platelet poor plasma by Coagulation assay | LOINC | TRUE | % | 0.914 | 359,320 |
| 3023693 | von Willebrand factor (vWf) multimers in Platelet poor plasma by Immunoblot | LOINC | TRUE |  | 0.913 | 5,320 |
| 3006987 | Fibrinopeptide A Ag [Mass/volume] in Platelet poor plasma by Immunoassay | LOINC | TRUE | ug/L | 0.913 | 0 |
| 3034792 | Coagulation factor XII Ag actual/normal in Platelet poor plasma by Immunoassay | LOINC | TRUE | % | 0.913 | 0 |
| 3052964 | Fibrinogen [Mass/volume] in Platelet poor plasma by Coagulation.derived | LOINC | TRUE | g/L | 0.912 | 243,480 |
| 1617530 | von Willebrand factor (vWf) cleaving protease actual/normal in Platelet poor plasma by Immunoassay | LOINC | TRUE | % | 0.912 | 5,100 |
| 3037384 | Protein C actual/normal in Platelet poor plasma by Chromogenic method | LOINC | TRUE | % | 0.909 | 29,520 |
| 37021263 | Human metapneumovirus Ag [Presence] in Upper respiratory specimen by Immunofluorescence | LOINC | TRUE |  | 0.908 | 0 |
| 36304759 | Respiratory syncytial virus Ag [Presence] in Lower respiratory specimen by Immunofluorescence | LOINC | TRUE |  | 0.908 | 0 |
| 3007204 | Coagulation factor IX activated [Units/volume] in Platelet poor plasma by Coagulation assay | LOINC | TRUE | 10*3.[arb'U]/L | 0.908 | 0 |
| 3000425 | Parainfluenza virus Ag [Presence] in Specimen | LOINC | TRUE |  | 0.906 | 0 |
| 3002907 | Coagulation factor XII activated [Units/volume] in Platelet poor plasma by Coagulation assay | LOINC | TRUE | 10*3.[arb'U]/L | 0.906 | 0 |
| 3005821 | Fibrinopeptide B Ag [Mass/volume] in Platelet poor plasma by Immunoassay | LOINC | TRUE | ug/L | 0.904 | 0 |
| 3000515 | Antithrombin actual/normal in Platelet poor plasma by Chromogenic method | LOINC | TRUE | % | 0.904 | 142,730 |
| 3013178 | Coagulation factor XIII Ag actual/normal in Platelet poor plasma by Immunoassay | LOINC | TRUE | % | 0.904 | 0 |
| 647304 | Coagulation factor VIII inhibitor [Measurement] in Platelet poor plasma | LOINC | FALSE |  | 0.903 | 0 |
| 43534000 | von Willebrand factor (vWf).activity [Units/volume] in Platelet poor plasma by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.900 | 6,840 |
| 3036874 | Protein C Ag [Units/volume] in Platelet poor plasma by Immunoassay | LOINC | TRUE | 10*3.[iU]/L | 0.900 | 70,210 |
| 3019599 | Protein S actual/normal in Platelet poor plasma by Chromogenic method | LOINC | TRUE | % | 0.900 | 19,870 |
| 3013706 | Coagulation factor VIII inhibitor [Presence] in Platelet poor plasma by Chromogenic method | LOINC | TRUE |  | 0.899 | 0 |
| 1001737 | Fibrin monomer [Mass/volume] in Platelet poor plasma by Immunoassay | LOINC | TRUE | g/L | 0.898 | 0 |
| 37021514 | Human metapneumovirus Ag [Presence] in Lower respiratory specimen by Immunofluorescence | LOINC | TRUE |  | 0.898 | 0 |
| 3021508 | Respiratory syncytial virus Ag [Presence] in Throat | LOINC | TRUE |  | 0.898 | 0 |
| 3041934 | Coagulation factor XI activated [Units/volume] in Platelet poor plasma by Coagulation assay | LOINC | TRUE | 10*3.[arb'U]/L | 0.898 | 0 |
| 43054971 | Protein S Ag [Units/volume] in Platelet poor plasma by Immunoassay | LOINC | TRUE | 10*3.[iU]/L | 0.898 | 1,990 |
| 3046856 | Respiratory syncytial virus Ag [Presence] in Nose | LOINC | TRUE |  | 0.895 | 13,490 |
| 3019247 | Parainfluenza virus 1 Ag [Presence] in Specimen by Immunofluorescence | LOINC | TRUE |  | 0.892 | 1,100 |
| 3019908 | Coagulation factor VIII Ag [Mass/volume] in Platelet poor plasma by Immunoassay | LOINC | TRUE |  | 0.891 | 0 |
| 3008807 | Plasminogen Ag [Units/volume] in Platelet poor plasma by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.890 | 0 |
| 1001704 | Coagulation factor VIII inhibitor [Units/volume] in Platelet poor plasma by Chromogenic method | LOINC | TRUE | 10*3.[beth'U]/L | 0.889 | 0 |
| 3043688 | Hemoglobin [Mass/volume] in Body fluid | LOINC | TRUE | g/L | 0.888 | 10,571,510 |
| 3009449 | Parainfluenza virus 3 Ag [Presence] in Specimen by Immunofluorescence | LOINC | TRUE |  | 0.888 | 0 |
| 3026121 | Parainfluenza virus 2 Ag [Presence] in Specimen by Immunofluorescence | LOINC | TRUE |  | 0.887 | 0 |
| 3026591 | Protein S Free Ag [Units/volume] in Platelet poor plasma by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.887 | 10,000 |
| 3027484 | Hemoglobin [Mass/volume] in Blood by calculation | LOINC | TRUE | g/L | 0.887 | 8,657,930 |
| 36660563 | Coagulation factor VIII inhibitor [Interpretation] in Platelet poor plasma by Chromogenic method | LOINC | TRUE |  | 0.886 | 0 |
| 3005679 | Fibrinogen fragments Ag [Units/volume] in Platelet poor plasma by Immunoassay | LOINC | TRUE |  | 0.885 | 0 |
| 40771500 | Respiratory syncytial virus Ag [Presence] in Nasopharynx by Immunoassay | LOINC | TRUE |  | 0.885 | 1,320 |
| 3023609 | Respiratory syncytial virus Ag [Presence] in Throat by Immunoassay | LOINC | TRUE |  | 0.884 | 0 |
| 3027146 | Parainfluenza virus 1+2+3 Ag [Presence] in Specimen | LOINC | TRUE |  | 0.884 | 0 |
| 3018839 | von Willebrand factor (vWf) multimers in Platelet poor plasma by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.883 | 0 |
| 3026131 | Fibrinogen Ag/Fibrinogen [Mass Ratio] in Platelet poor plasma | LOINC | TRUE |  | 0.882 | 0 |
| 43534059 | Respiratory syncytial virus Ag [Presence] in Nasopharynx by Rapid immunoassay | LOINC | TRUE |  | 0.881 | 1,340 |
| 3002681 | Prothrombin Ag actual/normal in Platelet poor plasma by Immunoassay | LOINC | TRUE | % | 0.881 | 0 |
| 3002173 | Hemoglobin [Mass/volume] in Arterial blood | LOINC | TRUE | g/L | 0.880 | 10,283,980 |
| 3013744 | Bovine respiratory syncytial virus Ag [Presence] in Specimen | LOINC | TRUE |  | 0.880 | 0 |
| 646825 | Fibrinogen [Measurement] in Platelet poor plasma | LOINC | FALSE |  | 0.879 | 0 |
| 36305650 | Human metapneumovirus Ag [Presence] in Nasopharynx by Immunofluorescence | LOINC | TRUE |  | 0.877 | 0 |
| 3024478 | Coagulation factor VII inhibitor [Units/volume] in Platelet poor plasma by Coagulation assay | LOINC | TRUE | [beth'U] | 0.876 | 0 |
| 3042194 | Human metapneumovirus RNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.875 | 330,480 |
| 40770421 | Human metapneumovirus A RNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.872 | 0 |
| 36031948 | Coagulation factor VIII activity and inhibitor panel - Platelet poor plasma by Coagulation assay | LOINC | TRUE |  | 0.871 | 0 |
| 40763479 | Parainfluenza virus 4 Ag [Presence] in Specimen | LOINC | TRUE |  | 0.870 | 0 |
| 36305893 | Parainfluenza virus 3 Ag [Presence] in Lower respiratory specimen by Immunofluorescence | LOINC | TRUE |  | 0.868 | 0 |
| 3018928 | Fibrinogen [Mass/volume] in Platelet poor plasma by Heat denaturation | LOINC | TRUE | g/L | 0.866 | 0 |
| 3046629 | Coagulation factor II inhibitor [Units/volume] in Platelet poor plasma by Coagulation assay | LOINC | TRUE | 10*3.[arb'U]/L | 0.866 | 1,050 |
| 36304216 | Parainfluenza virus 1 Ag [Presence] in Lower respiratory specimen by Immunofluorescence | LOINC | TRUE |  | 0.866 | 0 |
| 3023945 | Coagulation factor V Ag actual/normal in Platelet poor plasma by Immunoassay | LOINC | TRUE | % | 0.865 | 0 |
| 3022602 | Parainfluenza virus 3 Ag [Presence] in Throat | LOINC | TRUE |  | 0.865 | 0 |
| 3010846 | Coagulation factor VIII Ab [Units/volume] in Platelet poor plasma by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.865 | 0 |
| 3007399 | Protein C Ag [Mass/volume] in Platelet poor plasma | LOINC | TRUE |  | 0.865 | 1,930 |
| 3035613 | Coagulation factor XIII activated [Units/volume] in Platelet poor plasma by Coagulation assay | LOINC | TRUE | 10*3.[arb'U]/L | 0.865 | 1,190 |
| 36304243 | Parainfluenza virus 2 Ag [Presence] in Lower respiratory specimen by Immunofluorescence | LOINC | TRUE |  | 0.864 | 0 |
| 3009629 | Parainfluenza virus 1 Ag [Presence] in Throat | LOINC | TRUE |  | 0.864 | 0 |
| 40758903 | Hemoglobin [Mass/volume] in Blood by Oximetry | LOINC | TRUE | g/L | 0.861 | 18,540 |
| 3000804 | Protein S+Acarboxy Free Ag [Units/volume] in Platelet poor plasma by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.861 | 0 |
| 3016196 | Parainfluenza virus 2 Ag [Presence] in Throat | LOINC | TRUE |  | 0.860 | 0 |
| 3002962 | Parainfluenza virus Ag [Presence] in Specimen by Immunofluorescence | LOINC | TRUE |  | 0.859 | 1,360 |
| 3022493 | Free Hemoglobin [Mass/volume] in Plasma | LOINC | TRUE | mg/L | 0.859 | 126,150 |
| 3006184 | Hemoglobin [Mass/volume] in Capillary blood | LOINC | TRUE | g/L | 0.858 | 545,330 |
| 3038248 | Deoxyhemoglobin [Mass/volume] in Blood | LOINC | TRUE | g/L | 0.858 | 100,680 |
| 647029 | Human metapneumovirus RNA [Presence] in Specimen by NAA with non-probe detection | LOINC | FALSE |  | 0.857 | 0 |
| 40770422 | Human metapneumovirus B RNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.856 | 0 |
| 3034186 | von Willebrand factor (vWf) multimers [Presence] in Platelet poor plasma | LOINC | TRUE |  | 0.856 | 10,530 |
| 1091752 | Human metapneumovirus RNA [Presence] in Bronchial specimen by NAA with probe detection | LOINC | TRUE |  | 0.855 | 0 |
| 3004119 | Hemoglobin [Mass/volume] in Venous blood | LOINC | TRUE | g/L | 0.852 | 622,250 |
| 46236092 | Parainfluenza virus 2 Ag [Presence] in Nasopharynx by Immunofluorescence | LOINC | TRUE |  | 0.850 | 0 |
| 46236093 | Parainfluenza virus 3 Ag [Presence] in Nasopharynx by Immunofluorescence | LOINC | TRUE |  | 0.849 | 0 |
| 646647 | Antithrombin Ag [Measurement] in Platelet poor plasma | LOINC | FALSE |  | 0.848 | 0 |
| 36303398 | Protein S Ag and protein S Ag.free panel - Platelet poor plasma by Immunoassay | LOINC | TRUE |  | 0.847 | 0 |
| 40762351 | Hemoglobin [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.846 | 4,612,970 |
| 3016005 | Antithrombin Ag [Mass/volume] in Platelet poor plasma by Immunoassay | LOINC | TRUE | mg/L | 0.841 | 15,100 |
| 3037533 | von Willebrand factor (vWf) ristocetin cofactor actual/normal in Platelet poor plasma by Platelet aggregation | LOINC | TRUE | % | 0.837 | 45,690 |
| 3002906 | Protein S+Acarboxy Ag [Units/volume] in Platelet poor plasma by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.836 | 0 |
| 3022519 | Antithrombin [Interpretation] in Platelet poor plasma | LOINC | TRUE |  | 0.833 | 5,430 |
| 3031627 | von Willebrand factor (vWf).collagen binding activity/von Willebrand factor Ag [Ratio] in Platelet poor plasma by Immunoassay | LOINC | TRUE | 1 | 0.833 | 3,970 |
| 3046082 | Antithrombin Ag [Presence] in Platelet poor plasma by Immunoassay | LOINC | TRUE |  | 0.831 | 1,190 |
| 3000401 | Fibrin+Fibrinogen fragments [Mass/volume] in Platelet poor plasma | LOINC | TRUE | mg/L | 0.829 | 54,090 |
| 3024976 | Plasminogen Ag [Mass/volume] in Platelet poor plasma | LOINC | TRUE | ng/L | 0.828 | 0 |
| 3008009 | Antithrombin Ag [Units/volume] in Platelet poor plasma by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.827 | 25,090 |
| 3015449 | Antithrombin Ag [Moles/volume] in Platelet poor plasma by Immunoassay | LOINC | TRUE |  | 0.817 | 0 |
| 40766287 | aPTT actual/normal in Platelet poor plasma by Coagulation assay | LOINC | TRUE | 1 | 0.817 | 0 |
| 1469953 | von Willebrand factor activity.ristocetin cofactor (GPIbR) actual/normal in Platelet poor plasma by Turbidimetry | LOINC | TRUE | % | 0.811 | 0 |
| 3042272 | von Willebrand factor (vWf) cleaving protease actual/normal in Platelet poor plasma by Chromogenic method | LOINC | TRUE | % | 0.802 | 5,640 |
| 4268631 | von Willebrand factor multimer assay | SNOMED | TRUE |  | 0.780 | 106,620 |
| 37398404 | von Willebrand factor multimeric analysis | SNOMED | TRUE |  | 0.779 | 0 |
| 3031847 | von Willebrand factor (vWf) Ag [Units/volume] in Platelet poor plasma | LOINC | TRUE | 10*3.[arb'U]/L | 0.753 | 3,910 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 4954 | -hsvag |  |  | 1971 | 1299 | 100% | name | 100 |  |  | N[27];A[48] | -Herpes simplex -virus, antigeeni |  |  | Herpes simplex virus Ag [Presence] in Specimen by Immunofluorescence |
| 4955 | -pin1ag |  |  | 1185 | 1031 | 100% | name | 100 |  |  |  | -Parainfluenssa 1 -virus, antigeeni |  |  | Human parainfluenza virus 1 Ag [Presence] in Specimen |
| 4956 | -pin2ag |  |  | 1186 | 1033 | 100% | name | 100 |  |  |  | -Parainfluenssa 2 -virus, antigeeni |  |  | Human parainfluenza virus 2 Ag [Presence] in Specimen |
| 4957 | -pin3ag |  |  | 1186 | 1032 | 100% | name | 100 |  |  | A[6] | -Parainfluenssa 3 -virus, antigeeni |  |  | Human parainfluenza virus 3 Ag [Presence] in Specimen |
| 4958 | -rsvag |  |  | 2706 | 2373 | 100% | name | 100 |  |  | N[56];A[10] | -RS virus, antigeeni |  |  | Respiratory syncytial virus Ag [Presence] in Specimen |
| 4959 | hb(nla) | g/l | g/l | 1062 | 149 | 100% | name+unit+values | 0 | [110, 115, 118, 121, 124, 127, 130, 135, 140] |  |  |  |  |  | Hemoglobin [Mass/volume] in Blood |
| 4960 | hmpvag |  |  | 301 | 210 | 100% | name | 100 |  |  |  |  |  |  | Human metapneumovirus Ag [Presence] in Specimen |
| 4961 | p-at3-ag | % | % | 7 | 7 | 100% | name+unit | 0 |  |  |  |  | Plasma | Antigen | Antithrombin III Ag actual/normal in Platelet poor plasma |
| 4962 | p-at3ag | % | % | 62 | 52 | 83% | name+unit | 0 |  |  | N[15];A[11];L[7] | P -Antitrombiini III, antigeeni | Plasma |  | Antithrombin III Ag actual/normal in Platelet poor plasma |
| 4963 | p-at3ag |  |  | 13 | 13 | 17% | name | 38.46 |  |  |  | P -Antitrombiini III, antigeeni | Plasma |  | Antithrombin III Ag actual/normal in Platelet poor plasma |
| 4964 | p-fibr | g/l | g/l | 42173 | 15172 | 98% | name+unit+values | 0.04 | [1.7, 2.2, 2.5, 2.8, 3.2, 3.5, 4, 4.5, 5.5] | AF[1.98,4] AM[1.97,4] MF[1.96,4] MM[1.97,4] | N[10707];A[9880];L[2659];LL[171];H[6023] | P -Fibrinogeeni | Plasma |  | Fibrinogen [Mass/volume] in Platelet poor plasma by Coagulation assay |
| 4965 | p-fibr |  |  | 747 | 398 | 2% | name | 100 |  | AF[1.97,4] AM[1.95,4] MF[1.91,4] MM[1.77,4] | N[59];A[337];L[14];LL[9];H[32] | P -Fibrinogeeni | Plasma |  | Fibrinogen [Mass/volume] in Platelet poor plasma by Coagulation assay |
| 4966 | p-fibr. | g/l | g/l | 813 | 745 | 95% | name+unit+values | 0 | [2.1, 2.4, 2.7, 2.9, 3.2, 3.4, 3.7, 4.2, 5] | AF[1.99,4] | N[217];A[131];L[24];H[75] |  | Plasma |  | Fibrinogen [Mass/volume] in Platelet poor plasma by Coagulation assay |
| 4967 | p-fibr. |  |  | 43 | 42 | 5% | name | 16.28 |  | AF[1.9,4] | N[7];A[8] |  | Plasma |  | Fibrinogen [Mass/volume] in Platelet poor plasma by Coagulation assay |
| 4968 | p-fibrag | g/l | g/l | 32 | 19 | 100% | name+unit | 0 |  |  | N[9] | P -Fibrinogeeni, antigeeni | Plasma |  | Fibrinogen Ag [Mass/volume] in Platelet poor plasma by Immunoassay |
| 4969 | p-fibrspr | g/l | g/l | 138 | 132 | 77% | name+unit+values | 0.72 | [2.7, 3.1, 3.4, 3.6, 3.8, 4, 4.2, 4.6, 5.3] | AF[1.8,4] | A[54] |  | Plasma |  | Fibrinogen [Mass/volume] in Platelet poor plasma by Coagulation assay |
| 4970 | p-fibrspr |  |  | 41 | 38 | 23% | name | 17.07 |  | AF[1.8,4] | A[7] |  | Plasma |  | Fibrinogen [Mass/volume] in Platelet poor plasma by Coagulation assay |
| 4971 | p-fii | % | % | 888 | 794 | 47% | name+unit+values | 0.34 | [62, 77, 83, 88, 93, 98, 102, 107, 113] | AF[78.11,115.37] AM[76,121.33] | N[117];A[235];L[35] | P -Protrombiini | Plasma |  | Coagulation factor II activity actual/normal in Platelet poor plasma by Coagulation assay |
| 4972 | p-fii |  |  | 1014 | 945 | 53% | name+values | 88.46 | [77, 84, 88, 91, 93, 97, 101, 106, 112] | AF[78.94,113] AM[76,121.33] | N[232];A[28] | P -Protrombiini | Plasma |  | Coagulation factor II activity actual/normal in Platelet poor plasma by Coagulation assay |
| 4973 | p-fix | % | % | 1519 | 1158 | 95% | name+unit+values | 0 | [46, 71, 83, 93, 101, 110, 118, 128, 143] | AF[70.3,138.67] AM[70.95,138.95] | N[439];A[260];L[101];H[74] | P -Hyytymistekijä IX | Plasma |  | Coagulation factor IX activity actual/normal in Platelet poor plasma by Coagulation assay |
| 4974 | p-fix |  |  | 83 | 76 | 5% | name | 39.76 |  | AF[73.11,137.67] | N[11];A[8] | P -Hyytymistekijä IX | Plasma |  | Coagulation factor IX activity actual/normal in Platelet poor plasma by Coagulation assay |
| 4975 | p-fvii | % | % | 1891 | 1605 | 90% | name+unit+values | 0.16 | [48, 69, 86, 96, 104, 113, 123, 135, 151] | AF[76.57,165.73] AM[76.67,165] | N[379];A[300];L[157];H[29] | P -Hyytymistekijä VII | Plasma |  | Coagulation factor VII activity actual/normal in Platelet poor plasma by Coagulation assay |
| 4976 | p-fvii |  |  | 200 | 182 | 10% | name+values | 26.5 | [67, 82, 91, 98, 107, 114, 125, 138, 162] | AF[77.28,160.4] | N[8];A[21] | P -Hyytymistekijä VII | Plasma |  | Coagulation factor VII activity actual/normal in Platelet poor plasma by Coagulation assay |
| 4977 | p-fviii | % | % | 6596 | 4380 | 89% | name+unit+values | 0.05 | [82, 107, 127, 150, 171, 195, 224, 263, 325] | AF[66.77,152.61] AM[68.01,155.49] MF[68.7,156.74] MM[69.13,157.72] | N[1318];A[1066];L[214];H[2771] | P -Hyytymistekijä VIII | Plasma |  | Coagulation factor VIII activity actual/normal in Platelet poor plasma by Coagulation assay |
| 4978 | p-fviii |  |  | 821 | 600 | 11% | name+values | 54.93 | [86, 101, 113, 125, 140, 162, 180, 202, 234] | AF[63.16,147.75] AM[65.38,151.97] | N[37];A[134];L[12];H[119] | P -Hyytymistekijä VIII | Plasma |  | Coagulation factor VIII activity actual/normal in Platelet poor plasma by Coagulation assay |
| 4979 | p-fviii. | % | % | 28772 | 11058 | 93% | name+unit+values | 0 | [100, 128, 149, 171, 193, 217, 246, 283, 344] | AF[60.33,158.99] AM[59.93,158.89] MF[59.36,158.35] MM[59.57,158.33] | N[3856];A[9842];L[238];H[9486] |  | Plasma |  | Coagulation factor VIII activity actual/normal in Platelet poor plasma by Coagulation assay |
| 4980 | p-fviii. |  |  | 2054 | 1133 | 7% | name+values | 76.24 | [102, 122, 137, 154, 170, 188, 206, 229, 275] | AF[60.22,159.29] AM[60.74,159.08] MF[59.11,158.67] | N[575];A[195];L[6];H[342] |  | Plasma |  | Coagulation factor VIII activity actual/normal in Platelet poor plasma by Coagulation assay |
| 4981 | p-fviiiab |  |  | 68 | 35 | 67% | name | 100 |  |  | N[10] | P -Hyytymistekijä VIII, vasta-aineet | Plasma |  | Coagulation factor VIII inhibitor [Titer] in Platelet poor plasma by Coagulation assay |
| 4982 | p-fxi | % | % | 403 | 298 | 30% | name+unit+values | 0 | [49, 64, 75, 82, 90, 97, 105, 116, 141] | AF[66.59,123.76] | N[84];A[84];L[23];H[32] | P -Hyytymistekijä XI | Plasma |  | Coagulation factor XI activity actual/normal in Platelet poor plasma by Coagulation assay |
| 4983 | p-fxi |  |  | 923 | 855 | 70% | name | 98.92 |  |  | N[255];H[11] | P -Hyytymistekijä XI | Plasma |  | Coagulation factor XI activity actual/normal in Platelet poor plasma by Coagulation assay |
| 4984 | p-fxii | % | % | 374 | 286 | 29% | name+unit+values | 0.27 | [39, 49, 59, 67, 76, 86, 95, 104, 120] | AF[55.69,145.69] | N[82];A[78];L[24];H[12] | P -Hyytymistekijä XII | Plasma |  | Coagulation factor XII activity actual/normal in Platelet poor plasma by Coagulation assay |
| 4985 | p-fxii |  |  | 930 | 862 | 71% | name | 98.82 |  | AF[56.57,146.57] | N[257];A[10] | P -Hyytymistekijä XII | Plasma |  | Coagulation factor XII activity actual/normal in Platelet poor plasma by Coagulation assay |
| 4986 | p-fxiii | % | % | 2289 | 1288 | 93% | name+unit+values | 0.13 | [47, 57, 68, 78, 90, 100, 114, 127, 142] | AF[75.37,155.9] AM[75.85,155.97] | N[516];A[418];L[449];H[24] | P -Hyytymistekijä XIII | Plasma |  | Coagulation factor XIII activity actual/normal in Platelet poor plasma |
| 4987 | p-fxiii |  |  | 178 | 163 | 7% | name+values | 24.16 | [92, 100, 108, 115, 122, 128, 133, 137, 152] | AF[68.47,154.75] | N[15];A[15] | P -Hyytymistekijä XIII | Plasma |  | Coagulation factor XIII activity actual/normal in Platelet poor plasma |
| 4988 | p-pc-ag | % | % | 16 | 16 | 100% | name+unit | 0 |  |  | A[6] | P -Proteiini C, antigeeni | Plasma | Antigen | Protein C Ag actual/normal in Platelet poor plasma by Immunoassay |
| 4989 | p-ps-ag | % | % | 10 | 10 | 100% | name+unit | 0 |  |  |  | P -Proteiini S, antigeeni | Plasma | Antigen | Protein S Ag actual/normal in Platelet poor plasma by Immunoassay |
| 4990 | p-ps-agv | % | % | 6028 | 5354 | 93% | name+unit+values | 0 | [65, 77, 84, 90, 96, 102, 109, 118, 131] | AF[53.05,133.46] AM[66.2,149.76] MF[50,137] MM[66,150] | N[2265];A[374];L[161];H[176] | P -Proteiini S, antigeeni, vapaa | Plasma |  | Protein S Ag.free actual/normal in Platelet poor plasma by Immunoassay |
| 4991 | p-ps-agv |  |  | 478 | 449 | 7% | name+values | 22.59 | [56, 72, 79, 85, 90, 98, 105, 114, 125] | AF[54.62,132.63] AM[68.84,147.08] | N[51];A[43];L[22] | P -Proteiini S, antigeeni, vapaa | Plasma |  | Protein S Ag.free actual/normal in Platelet poor plasma by Immunoassay |
| 4992 | p-vwf-ag | % | % | 3542 | 1785 | 95% | name+unit+values | 0.03 | [48, 69, 91, 108, 131, 155, 190, 221, 249] | AF[50,189.96] AM[50,189.98] | N[913];A[712];L[168];H[553] | P -von Willebrand-tekijä, antigeeni | Plasma | Antigen | von Willebrand factor (vWF) Ag actual/normal in Platelet poor plasma by Immunoassay |
| 4993 | p-vwf-ag |  |  | 168 | 139 | 5% | name+values | 48.21 | [42, 62, 79, 92, 115, 131, 161, 185, 221] | AF[50.12,186.47] AM[50.38,182.12] | N[13];A[39];H[8] | P -von Willebrand-tekijä, antigeeni | Plasma | Antigen | von Willebrand factor (vWF) Ag actual/normal in Platelet poor plasma by Immunoassay |
| 4994 | p-vwf-akt | % | % | 4679 | 2463 | 93% | name+unit+values | 0.06 | [39, 62, 79.1, 94, 110, 127, 153, 186, 244] | AF[49.96,190.43] AM[49.98,190.13] | N[1118];A[773];L[238];H[434] | P -von Willebrand -tekijä, aktiivisuus (GPIb sitoutuminen) | Plasma |  | von Willebrand factor (vWF) activity actual/normal in Platelet poor plasma by Immunoassay |
| 4995 | p-vwf-akt |  |  | 350 | 244 | 7% | name+values | 76.57 | [56, 74, 82, 95, 101, 109, 130, 153, 220] | AF[49.89,190.29] AM[49.78,190.02] | N[21];A[83];L[18];H[62] | P -von Willebrand -tekijä, aktiivisuus (GPIb sitoutuminen) | Plasma |  | von Willebrand factor (vWF) activity actual/normal in Platelet poor plasma by Immunoassay |
| 4996 | p-vwf-ty |  |  | 57 | 46 | 100% | name | 100 |  |  | N[32] | P -von Willebrand-tekijä, multimeerit | Plasma | Typing | von Willebrand factor (vWF) multimers in Platelet poor plasma by Electrophoresis |
| 4997 | p-vwfcb | % | % | 102 | 69 | 93% | name+unit+values | 0 | [20, 34, 41, 47, 52, 61, 72, 85, 94] |  | N[14];A[37];L[12] | P -von Willebrand -tekijä, kollageenin sitomiskyky | Plasma |  | von Willebrand factor (vWF) collagen binding activity actual/normal in Platelet poor plasma |
| 4998 | p-vwfcb |  |  | 8 | 8 | 7% | name | 100 |  |  |  | P -von Willebrand -tekijä, kollageenin sitomiskyky | Plasma |  | von Willebrand factor (vWF) collagen binding activity actual/normal in Platelet poor plasma |

