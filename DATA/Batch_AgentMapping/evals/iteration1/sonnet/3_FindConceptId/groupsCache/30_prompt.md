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
Here is group 30.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3018677 | aPTT in Platelet poor plasma by Coagulation assay | LOINC | TRUE | s | 1.000 | 30,113,660 |
| 3035637 | Corticotropin [Mass/volume] in Plasma | LOINC | TRUE | ng/L | 1.000 | 444,180 |
| 3035963 | Corticotropin [Moles/volume] in Plasma | LOINC | TRUE | pmol/L | 1.000 | 5,670 |
| 3026910 | Gamma glutamyl transferase [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 1.000 | 38,093,470 |
| 3046279 | Procalcitonin [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 1.000 | 3,378,780 |
| 3021337 | Troponin I.cardiac [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 1.000 | 16,525,740 |
| 3019800 | Troponin T.cardiac [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 1.000 | 2,507,330 |
| 36306105 | Troponin I.cardiac [Mass/volume] in Serum or Plasma by High sensitivity method | LOINC | TRUE | ng/L | 1.000 | 1,614,860 |
| 1469828 | Troponin I.cardiac [Mass/volume] in Serum, Plasma or Blood by High sensitivity method | LOINC | TRUE | ng/L | 0.988 | 0 |
| 40769783 | Troponin T.cardiac [Mass/volume] in Serum or Plasma by High sensitivity method | LOINC | TRUE | ng/L | 0.971 | 1,516,890 |
| 3033745 | Troponin I.cardiac [Mass/volume] in Blood | LOINC | TRUE | ug/L | 0.952 | 38,655,570 |
| 3048529 | Troponin T.cardiac [Mass/volume] in Blood | LOINC | TRUE | ug/L | 0.948 | 11,465,700 |
| 3037384 | Protein C actual/normal in Platelet poor plasma by Chromogenic method | LOINC | TRUE | % | 0.946 | 29,520 |
| 3005080 | Thrombin time in Control Platelet poor plasma by Coagulation assay | LOINC | TRUE | s | 0.941 | 1,570 |
| 3030992 | aPTT in Pooled Platelet poor plasma by Coagulation assay | LOINC | TRUE | s | 0.937 | 0 |
| 3038102 | aPTT in Control Platelet poor plasma by Coagulation assay | LOINC | TRUE | s | 0.933 | 702,620 |
| 44817130 | Procalcitonin [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | ug/L | 0.929 | 412,750 |
| 1988947 | Procalcitonin [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.927 | 0 |
| 3015399 | Transferrin receptor.soluble [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.926 | 26,540 |
| 1469723 | Troponin I.cardiac [Mass/volume] in Serum, Plasma or Blood by Rapid immunoassay | LOINC | TRUE | ug/L | 0.925 | 0 |
| 3033670 | Parathyrin related protein [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 0.925 | 75,230 |
| 1469858 | Troponin T.cardiac [Mass/volume] in Serum, Plasma or Blood by Rapid immunoassay | LOINC | TRUE | ug/L | 0.924 | 0 |
| 648404 | Procalcitonin [Mass/volume] in Serum, Plasma or Blood by Immunoassay | LOINC | FALSE |  | 0.922 | 0 |
| 3004789 | Transferrin [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.922 | 7,008,090 |
| 3965306 | Troponin T.cardiac [Mass/volume] in 6 hour Serum or Plasma | LOINC | TRUE | ng/L | 0.921 | 0 |
| 3019572 | Troponin T.cardiac [Mass/volume] in Venous blood | LOINC | TRUE | ug/L | 0.918 | 562,590 |
| 40763074 | Corticotropin [Moles/volume] in Plasma --baseline | LOINC | TRUE | pmol/L | 0.917 | 0 |
| 3031076 | Corticotropin [Mass/volume] in Plasma --baseline | LOINC | TRUE | ng/L | 0.916 | 19,350 |
| 3018676 | Antithrombin [Units/volume] in Platelet poor plasma by Chromogenic method | LOINC | TRUE | 10*3.[iU]/L | 0.910 | 34,400 |
| 42868409 | Thrombin time.high dose in Platelet poor plasma by Coagulation assay | LOINC | TRUE | s | 0.905 | 0 |
| 649327 | Procalcitonin [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.905 | 0 |
| 3000515 | Antithrombin actual/normal in Platelet poor plasma by Chromogenic method | LOINC | TRUE | % | 0.901 | 142,730 |
| 46235718 | Delta aPTT [Time] in Platelet poor plasma by Coagulation assay | LOINC | TRUE | s | 0.898 | 0 |
| 3031315 | Corticotropin [Mass/volume] in Plasma --3 PM specimen | LOINC | TRUE | ng/L | 0.897 | 0 |
| 3032992 | Corticotropin [Mass/volume] in Plasma --6 PM specimen | LOINC | TRUE | ng/L | 0.896 | 0 |
| 40761661 | Corticotropin [Mass/volume] in Plasma --2 PM specimen | LOINC | TRUE | ng/L | 0.895 | 0 |
| 3966498 | Troponin T. cardiac [Mass/volume] in 2 hour 5th generation Serum or Plasma | LOINC | TRUE | ng/L | 0.895 | 0 |
| 3019599 | Protein S actual/normal in Platelet poor plasma by Chromogenic method | LOINC | TRUE | % | 0.894 | 19,870 |
| 3027206 | Corticotropin [Mass/volume] in Plasma by Radioimmunoassay (RIA) | LOINC | TRUE | ng/L | 0.894 | 58,370 |
| 3042436 | aPTT in Platelet poor plasma by Coagulation assay --baseline | LOINC | TRUE | s | 0.894 | 0 |
| 3052667 | Corticotropin [Mass/volume] in Plasma --12 PM specimen | LOINC | TRUE | ng/L | 0.893 | 0 |
| 3020287 | Protein C actual/normal in Platelet poor plasma by Coagulation assay | LOINC | TRUE | % | 0.893 | 80,090 |
| 40761634 | Corticotropin [Mass/volume] in Plasma --10 PM specimen | LOINC | TRUE | ng/L | 0.893 | 0 |
| 3051361 | Corticotropin [Mass/volume] in Plasma --4 PM specimen | LOINC | TRUE | ng/L | 0.893 | 0 |
| 40761662 | Corticotropin [Moles/volume] in Plasma --2 PM specimen | LOINC | TRUE | pmol/L | 0.891 | 0 |
| 3037666 | Prothrombin time (PT) in Platelet poor plasma by Coagulation 1:1 saline | LOINC | TRUE | s | 0.891 | 3,020 |
| 40761635 | Corticotropin [Moles/volume] in Plasma --10 PM specimen | LOINC | TRUE | pmol/L | 0.889 | 0 |
| 40766287 | aPTT actual/normal in Platelet poor plasma by Coagulation assay | LOINC | TRUE | 1 | 0.889 | 0 |
| 3028465 | Gamma glutamyl transferase [Enzymatic activity/volume] in Body fluid | LOINC | TRUE | U/L | 0.888 | 12,653,490 |
| 40761643 | Corticotropin [Moles/volume] in Plasma --12 PM specimen | LOINC | TRUE | pmol/L | 0.885 | 0 |
| 40761710 | Corticotropin [Moles/volume] in Plasma --6 PM specimen | LOINC | TRUE | pmol/L | 0.885 | 0 |
| 40761633 | Corticotropin [Moles/volume] in Plasma --10 AM specimen | LOINC | TRUE | pmol/L | 0.884 | 0 |
| 40761704 | Corticotropin [Moles/volume] in Plasma --4 PM specimen | LOINC | TRUE | pmol/L | 0.883 | 0 |
| 40761642 | Corticotropin [Moles/volume] in Plasma --12 AM specimen | LOINC | TRUE | pmol/L | 0.882 | 0 |
| 3045509 | PT and aPTT panel - Platelet poor plasma by Coagulation assay | LOINC | TRUE |  | 0.882 | 160,480 |
| 3028515 | Gamma glutamyl transferase [Enzymatic activity/volume] in Urine | LOINC | TRUE | U/L | 0.879 | 0 |
| 37161966 | Procalcitonin mass concentration in serum | SNOMED | TRUE |  | 0.874 | 0 |
| 3046569 | Transferrin receptor.soluble [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.873 | 42,230 |
| 36659885 | Transthyretin [Mass] in Blood | LOINC | TRUE | u | 0.872 | 0 |
| 3032971 | Troponin I.cardiac [Mass/volume] in Serum or Plasma by Detection limit <= 0.01 ng/mL | LOINC | TRUE | ug/L | 0.871 | 480,220 |
| 3052968 | aPTT in Platelet poor plasma by Coagulation assay --after addition of APC | LOINC | TRUE | s | 0.870 | 10,610 |
| 3024182 | Parathyrin.mid molecule [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 0.870 | 0 |
| 3034504 | Parathyrin.C-terminal [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 0.869 | 0 |
| 37168951 | Procalcitonin mass concentration in plasma | SNOMED | TRUE |  | 0.866 | 0 |
| 3001149 | Protein C [Units/volume] in Platelet poor plasma by Chromogenic method | LOINC | TRUE | 10*3.[iU]/L | 0.866 | 8,120 |
| 3022217 | INR in Platelet poor plasma by Coagulation assay | LOINC | TRUE | 1 | 0.865 | 72,776,170 |
| 3002903 | Transferrin [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.864 | 35,660 |
| 37208545 | Cardiac troponin I mass concentration in serum by high sensitivity technique | SNOMED | TRUE |  | 0.864 | 0 |
| 3010307 | Gamma glutamyl transferase/Aspartate aminotransferase [Enzymatic activity ratio] in Serum or Plasma | LOINC | TRUE |  | 0.864 | 0 |
| 3002022 | Protein C Ag actual/normal in Platelet poor plasma by Immunoassay | LOINC | TRUE | % | 0.861 | 40,750 |
| 3014914 | Antithrombin [Moles/volume] in Platelet poor plasma by Chromogenic method | LOINC | TRUE |  | 0.858 | 5,490 |
| 3048415 | Thrombin time in Platelet poor plasma by Coagulation assay --after addition of heparinase | LOINC | TRUE | s | 0.857 | 1,250 |
| 3037534 | Parathyrin related protein [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.852 | 32,160 |
| 3033891 | Prothrombin time (PT) in Control Platelet poor plasma by Coagulation assay | LOINC | TRUE | s | 0.848 | 795,060 |
| 3032768 | Coagulation factor VIII activity actual/normal in Platelet poor plasma by Chromogenic method | LOINC | TRUE |  | 0.846 | 0 |
| 3008009 | Antithrombin Ag [Units/volume] in Platelet poor plasma by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.845 | 25,090 |
| 3026834 | Plasminogen actual/normal in Platelet poor plasma by Chromogenic method | LOINC | TRUE | % | 0.838 | 4,640 |
| 648872 | Transferrin [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.838 | 0 |
| 3023017 | Iron/Transferrin [Mass Ratio] in Serum or Plasma | LOINC | TRUE | /10*6 | 0.838 | 166,840 |
| 3030959 | Coagulation factor X activity actual/normal in Platelet poor plasma by Chromogenic method | LOINC | TRUE | % | 0.837 | 4,170 |
| 3003771 | Antithrombin Ag actual/normal in Platelet poor plasma by Immunoassay | LOINC | TRUE | % | 0.836 | 114,000 |
| 3036669 | Protein S actual/normal in Platelet poor plasma by Coagulation assay | LOINC | TRUE | % | 0.836 | 118,250 |
| 3005353 | Prothrombin activity actual/normal in Platelet poor plasma by Coagulation assay | LOINC | TRUE | % | 0.836 | 359,320 |
| 37208636 | Gamma-glutamyl transferase enzyme activity in plasma | SNOMED | TRUE |  | 0.834 | 0 |
| 3022979 | Gamma glutamyl cysteine synthetase [Enzymatic activity/volume] in Serum | LOINC | TRUE | U/L | 0.833 | 0 |
| 3010989 | Calcitonin [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.830 | 111,180 |
| 3010566 | Parathyrin.intact [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 0.830 | 116,490 |
| 37208861 | Transferrin mass concentration in serum | SNOMED | TRUE |  | 0.829 | 0 |
| 3013721 | Aspartate aminotransferase [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.829 | 244,847,400 |
| 37208637 | Gamma-glutamyl transferase enzyme activity in serum | SNOMED | TRUE |  | 0.828 | 0 |
| 3011832 | Coagulation factor VIII activity [Units/volume] in Platelet poor plasma by Chromogenic method | LOINC | TRUE | 10*3.[arb'U]/L | 0.825 | 2,190 |
| 3002863 | Parathyrin.mid molecule [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.824 | 0 |
| 3001693 | Parathyrin.N-terminal [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.822 | 5,420 |
| 3016005 | Antithrombin Ag [Mass/volume] in Platelet poor plasma by Immunoassay | LOINC | TRUE | mg/L | 0.822 | 15,100 |
| 37208860 | Transferrin mass concentration in plasma | SNOMED | TRUE |  | 0.821 | 0 |
| 3026365 | Gamma glutamyl transferase [Enzymatic activity/volume] in Semen | LOINC | TRUE | U/L | 0.821 | 0 |
| 36032012 | Gamma glutamyl transferase [Enzymatic activity/volume] in DBS | LOINC | TRUE | U/L | 0.821 | 0 |
| 3001122 | Ferritin [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.818 | 17,170,840 |
| 3005063 | Parathyrin.C-terminal [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.816 | 16,820 |
| 3041133 | Prothrombin time (PT) in Platelet poor plasma by Coagulation assay --baseline | LOINC | TRUE | s | 0.814 | 0 |
| 1988962 | Transferrin [Mass/volume] in Serum or Plasma by Electrophoresis | LOINC | TRUE | mg/L | 0.813 | 0 |
| 3049710 | Thrombin time.factor substitution in Platelet poor plasma by Coagulation assay --immediately after addition of bovine thrombin | LOINC | TRUE | s | 0.811 | 2,030 |
| 3036262 | Plasminogen activator inhibitor 1 [Units/volume] in Platelet poor plasma by Chromogenic method | LOINC | TRUE | 10*3.[arb'U]/L | 0.808 | 1,170 |
| 3013742 | Prealbumin [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.807 | 2,829,810 |
| 3036535 | Thyroglobulin [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.805 | 473,520 |
| 3020924 | Thyroxine binding globulin [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.802 | 29,680 |
| 3018174 | Transcortin [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.797 | 8,660 |
| 1616938 | Parathyrin.intact [Moles/volume] in Body fluid | LOINC | TRUE | pmol/L | 0.797 | 0 |
| 3965143 | Calprotectin [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.795 | 0 |
| 3000067 | Parathyrin.intact [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.793 | 4,824,320 |
| 36659679 | Transthyretin width at half peak height [Mass] in Blood | LOINC | TRUE | u | 0.792 | 0 |
| 3016991 | Thyroxine (T4) [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.792 | 7,550,590 |
| 3010340 | Triiodothyronine (T3) [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.787 | 3,023,810 |
| 3018840 | Calcitonin [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 0.774 | 0 |
| 44791466 | Procalcitonin measurement | SNOMED | TRUE |  | 0.750 | 20,641,500 |
| 3010620 | Calcitonin Ab [Presence] in Serum | LOINC | TRUE |  | 0.749 | 0 |
| 46286859 | Serum procalcitonin measurement | SNOMED | TRUE |  | 0.745 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 663 | fp-gt | u/l | u/l | 772 | 452 | 99% | name+unit+values | 0 | [16, 20, 24, 28, 33, 40, 50, 67, 104] |  | A[218] |  | Fasting plasma |  | Gamma glutamyl transferase [Enzymatic activity/volume] in Serum or Plasma |
| 664 | fp-gt |  |  | 11 | 9 | 1% | name | 0 |  |  | A[11] |  | Fasting plasma |  | Gamma glutamyl transferase [Enzymatic activity/volume] in Serum or Plasma |
| 665 | p-acth | ng/l | ng/l | 10871 | 6800 | 87% | name+unit+values | 0.39 | [8, 11, 14, 17, 21, 25, 31, 40, 66] | AF[6.93,50.58] AM[6.98,50.45] MF[7,46.1] MM[7,46.29] | N[2706];A[1189];L[14];H[447] | P -Adrenokortikotropiini | Plasma |  | Corticotropin [Mass/volume] in Plasma |
| 666 | p-acth | pmol/l | pmol/l | 7 | 7 | 0% | name+unit | 0 |  |  |  | P -Adrenokortikotropiini | Plasma |  | Corticotropin [Moles/volume] in Plasma |
| 667 | p-aptt | s | s | 152220 | 69071 | 98% | name+unit+values | 0.05 | [24.6, 26, 27, 28, 30, 31, 33, 36, 45] | AF[25.62,35.02] AM[25.63,35.1] MF[26.83,36.07] MM[26.96,36.16] | N[29753];A[35081];L[7881];H[10291] | P -Tromboplastiiniaika, aktivoitu, partiaalinen | Plasma |  | aPTT in Platelet poor plasma by Coagulation assay |
| 668 | p-aptt |  |  | 3262 | 2381 | 2% | name | 100 |  | AF[24.78,32.18] AM[24.89,32.69] MF[26.8,35.46] MM[26.44,35.34] | N[155];A[1251];L[24];H[169] | P -Tromboplastiiniaika, aktivoitu, partiaalinen | Plasma |  | aPTT in Platelet poor plasma by Coagulation assay |
| 669 | p-aptt. | s | s | 829 | 761 | 96% | name+unit+values | 0 | [25, 26, 28, 29, 30, 31, 32, 34, 39] | AF[27.08,36.27] | N[204];A[171];L[74];H[42] |  | Plasma |  | aPTT in Platelet poor plasma by Coagulation assay |
| 670 | p-aptt. |  |  | 38 | 37 | 4% | name | 28.95 |  |  | N[7];A[7] |  | Plasma |  | aPTT in Platelet poor plasma by Coagulation assay |
| 671 | p-at3 | % | % | 35169 | 12575 | 98% | name+unit+values | 0.01 | [55, 68, 78, 86, 92, 98, 104, 111, 121] | AF[85.07,122.94] AM[85.02,123.2] MF[84.93,123.33] MM[84.93,123.77] | N[9358];A[7803];L[6548];H[1392] | P -Antitrombiini III | Plasma |  | Antithrombin III activity/normal [Units/volume] in Platelet poor plasma by Chromogenic method |
| 672 | p-at3 |  |  | 770 | 661 | 2% | name+values | 51.69 | [78, 89, 93, 98, 102, 107, 110, 115, 120] | AF[86.04,115.9] AM[85.76,116.05] | N[56];A[167];L[41];H[33] | P -Antitrombiini III | Plasma |  | Antithrombin III activity/normal [Units/volume] in Platelet poor plasma by Chromogenic method |
| 673 | p-at3. | % | % | 4852 | 4357 | 95% | name+unit+values | 0 | [83, 91, 96, 100, 104, 108, 112, 117, 124] | AF[84.98,124.67] AM[84.98,124.73] MF[84.97,124.51] MM[85,125] | N[1515];A[658];L[246];H[221] |  | Plasma |  | Antithrombin III activity/normal [Units/volume] in Platelet poor plasma by Chromogenic method |
| 674 | p-at3. |  |  | 272 | 260 | 5% | name+values | 21.32 | [88, 93, 98, 100, 105, 109, 113, 118, 123] | AF[84.45,115.73] AM[84.75,120.75] | N[15];A[36];L[8];H[46] |  | Plasma |  | Antithrombin III activity/normal [Units/volume] in Platelet poor plasma by Chromogenic method |
| 675 | p-gt | u/l | u/l | 868237 | 255488 | 98% | name+unit+values | 0.02 | [15, 19, 23, 29, 37, 48, 67, 102, 195] | AF[2.17,41.27] AM[3.26,62.15] MF[3.59,47.98] MM[2.84,51.92] | N[161449];A[240265];AA[113];L[158];H[95421];HH[55] | P -Glutamyylitransferaasi | Plasma |  | Gamma glutamyl transferase [Enzymatic activity/volume] in Serum or Plasma |
| 676 | p-gt |  |  | 17251 | 11371 | 2% | name | 100 |  | AF[3.16,40.72] AM[2.01,60.72] MF[,46.84] MM[10,51.14] | N[1119];A[2795];H[31] | P -Glutamyylitransferaasi | Plasma |  | Gamma glutamyl transferase [Enzymatic activity/volume] in Serum or Plasma |
| 677 | p-hstni | ng/l | ng/l | 3259 | 1193 | 100% | name+unit+values | 0 | [1, 2, 3, 4, 6, 9, 14, 26, 62] | AF[0,16] AM[0,34] | A[709] |  | Plasma |  | Troponin I.cardiac [Mass/volume] in Serum or Plasma by High sensitivity method |
| 678 | p-pc | % | % | 7499 | 6739 | 90% | name+unit+values | 0.01 | [82, 95, 103, 110, 116, 123, 130, 139, 152] | AF[73.76,137.44] AM[73.81,138.12] MF[73.88,139.12] MM[73.94,140.17] | N[1904];A[1343];L[179];H[545];HH[11] | P -Proteiini C | Plasma |  | Protein C activity/normal in Platelet poor plasma by Chromogenic method |
| 679 | p-pc |  |  | 802 | 765 | 10% | name+values | 23.32 | [85, 97, 105, 109, 116, 123, 130, 138, 154] | AF[73.35,131.19] AM[73.37,131.57] | N[47];A[175];L[25];H[7];HH[15] | P -Proteiini C | Plasma |  | Protein C activity/normal in Platelet poor plasma by Chromogenic method |
| 680 | p-pct | ng/ml | ng/ml | 1499 | 842 | 5% | name+unit+values | 0 | [0.1, 0.1, 0.2, 0.3, 0.4, 0.6, 1.2, 2.7, 9.2] | AF[0,0.5] AM[0,0.5] | A[563] | P -Prokalsitoniini | Plasma |  | Procalcitonin [Mass/volume] in Serum or Plasma |
| 681 | p-pct | ug/l | ug/l | 27026 | 14028 | 91% | name+unit+values | 0.87 | [0.07, 0.1, 0.13, 0.18, 0.26, 0.39, 0.66, 1.35, 4.91] | AF[0,0.11] AM[0,0.11] MF[0,0.08] MM[0,0.26] | N[184];A[16846];H[5003] | P -Prokalsitoniini | Plasma |  | Procalcitonin [Mass/volume] in Serum or Plasma |
| 682 | p-pct |  |  | 1156 | 925 | 4% | name | 100 |  | AF[0,0.13] AM[0,0.12] | N[100];A[61];H[65] | P -Prokalsitoniini | Plasma |  | Procalcitonin [Mass/volume] in Serum or Plasma |
| 683 | p-pct-o |  |  | 15 | 13 | 100% | name | 100 |  |  |  |  | Plasma | Qualitative test (also semi-quantitative) | Procalcitonin [Presence] in Serum or Plasma |
| 684 | p-pthrp | pmol/l | pmol/l | 128 | 111 | 14% | name+unit+values | 14.84 | [0.68, 0.77, 0.92, 1.1, 1.4, 1.9, 2.8, 3.5, 6.9] |  | N[11];A[43];H[12] | P -Parathormonin kaltainen peptidi | Plasma |  | Parathyrin-related peptide [Moles/volume] in Plasma |
| 685 | p-pthrp |  |  | 788 | 720 | 86% | name | 97.46 |  | AF[0,1.3] AM[0,1.83] | N[109];A[8] | P -Parathormonin kaltainen peptidi | Plasma |  | Parathyrin-related peptide [Moles/volume] in Plasma |
| 686 | p-tfr | mg/l | mg/l | 204689 | 84473 | 92% | name+unit+values | 0.01 | [0.9, 1.5, 2.2, 2.6, 3, 3.4, 4, 4.8, 6.4] | AF[1.36,3.58] AM[1.41,3.85] MF[0.34,2.55] MM[0.11,2.38] | N[46683];A[44009];L[800];H[20802] | P -Transferriinireseptori, liukoinen | Plasma |  | Transferrin receptor [Mass/volume] in Serum or Plasma |
| 687 | p-tfr |  |  | 17356 | 12822 | 8% | name | 100 |  | AF[0.03,1.3] AM[0.04,1.58] MF[0,1.69] MM[0.02,1.78] | N[9800];A[32];H[29] | P -Transferriinireseptori, liukoinen | Plasma |  | Transferrin receptor [Mass/volume] in Serum or Plasma |
| 688 | p-tni | ng/l | ng/l | 237473 | 59301 | 70% | name+unit+values | 0 | [4, 5, 7, 10, 15, 24, 45, 114, 706] | AF[0,39.08] AM[0,43.37] MF[,36.67] MM[,39.26] | N[76977];A[38699];H[37294] | P -Troponiini I | Plasma |  | Troponin I.cardiac [Mass/volume] in Serum or Plasma |
| 689 | p-tni | ug/l | ug/l | 26726 | 8120 | 8% | name+unit+values | 0 | [0.01, 0.013, 0.02, 0.024, 0.031, 0.05, 0.077, 0.156, 0.68] | AF[0,0.03] AM[0,0.04] | N[239];A[13396] | P -Troponiini I | Plasma |  | Troponin I.cardiac [Mass/volume] in Serum or Plasma |
| 690 | p-tni |  |  | 75603 | 35446 | 22% | name | 100 |  | AF[0,23.98] AM[0,19.1] MF[,28.4] MM[,32.8] | N[19176];A[2058];H[10] | P -Troponiini I | Plasma |  | Troponin I.cardiac [Mass/volume] in Serum or Plasma |
| 691 | p-tni. | ng/l | ng/l | 6 | 6 | 3% | name+unit | 0 |  |  |  |  | Plasma |  | Troponin I.cardiac [Mass/volume] in Serum or Plasma |
| 692 | p-tni. | ug/l | ug/l | 155 | 125 | 82% | name+unit+values | 0 | [0, 0, 0, 0, 0, 0, 0.01, 0.02, 0.06] |  | A[12] |  | Plasma |  | Troponin I.cardiac [Mass/volume] in Serum or Plasma |
| 693 | p-tni. |  |  | 28 | 27 | 15% | name | 100 |  |  |  |  | Plasma |  | Troponin I.cardiac [Mass/volume] in Serum or Plasma |
| 694 | p-tnih | ng/l | ng/l | 1972 | 1012 | 82% | name+unit+values | 0 | [4, 6, 8, 11, 16, 28, 54, 162, 1644] | AM[,57] | A[621] |  | Plasma |  | Troponin I.cardiac [Mass/volume] in Serum or Plasma by High sensitivity method |
| 695 | p-tnih |  |  | 440 | 344 | 18% | name | 100 |  | AM[,57] |  |  | Plasma |  | Troponin I.cardiac [Mass/volume] in Serum or Plasma by High sensitivity method |
| 696 | p-tnl | ng/l | ng/l | 124 | 100 | 37% | name+unit+values | 0 | [3, 4, 5, 7, 10, 13, 29, 80, 247] |  | A[34] |  | Plasma |  | Troponin I.cardiac [Mass/volume] in Serum or Plasma |
| 697 | p-tnl | ug/l | ug/l | 179 | 105 | 53% | name+unit+values | 0 | [0, 0, 0, 0, 0, 0.01, 0.01, 0.02, 0.05] | AF[,0.04] AM[,0.04] | N[158];H[21] |  | Plasma |  | Troponin I.cardiac [Mass/volume] in Serum or Plasma |
| 698 | p-tnt | ng/l | ng/l | 462943 | 114713 | 85% | name+unit+values | 0.91 | [7, 9, 12, 15, 19, 25, 34, 50, 102] | AF[0,15.47] AM[0,16.01] MF[0,15.18] MM[0,15.78] | N[27048];A[228280];H[40907] | P -Troponiini T | Plasma |  | Troponin T.cardiac [Mass/volume] in Serum or Plasma |
| 699 | p-tnt | ug/l | ug/l | 76 | 61 | 0% | name+unit+values | 3.95 | [8, 11, 20, 27, 33, 45, 65, 84, 199] | AM[0,15.11] | A[56] | P -Troponiini T | Plasma |  | Troponin T.cardiac [Mass/volume] in Serum or Plasma |
| 700 | p-tnt |  |  | 83057 | 50186 | 15% | name | 100 |  | AF[0,24.2] AM[0,31.42] MF[0,18.1] MM[0,21.23] | N[8716];A[153] | P -Troponiini T | Plasma |  | Troponin T.cardiac [Mass/volume] in Serum or Plasma |
| 701 | p-tt | % | % | 505490 | 115981 | 99% | name+unit+values | 0.01 | [51, 65, 74, 82, 88, 95, 102, 110, 122] | AF[70.02,129.97] AM[70.01,129.99] MF[70.01,129.99] MM[70,130] | N[188017];A[65803];L[71086];H[13937] | P -Tromboplastiiniaika | Plasma |  | Thrombin time in Platelet poor plasma by Coagulation assay |
| 702 | p-tt |  |  | 4857 | 3727 | 1% | name | 100 |  | AF[70.15,129.8] AM[70.08,129.88] MF[70,130] MM[70.09,129.87] | N[263];A[1250];L[162];H[735] | P -Tromboplastiiniaika | Plasma |  | Thrombin time in Platelet poor plasma by Coagulation assay |
| 703 | p-tt- | % | % | 1432 | 250 | 98% | name+unit+values | 0 | [60.1, 72, 78, 83, 89, 95, 102, 112, 122] | AF[70,130] AM[70,130] MF[70,130] MM[70,130] | A[320] |  | Plasma |  | Thrombin time in Platelet poor plasma by Coagulation assay |
| 704 | p-tt- |  |  | 29 | 16 | 2% | name | 100 |  |  |  |  | Plasma |  | Thrombin time in Platelet poor plasma by Coagulation assay |
| 705 | p-tt. | % | % | 5633 | 4961 | 94% | name+unit+values | 0 | [64, 79, 87, 93, 100, 106, 112, 120, 131] | AF[70,130] AM[70,130] MF[70,130] MM[70,130] | N[1700];A[700];L[315];H[287] |  | Plasma |  | Thrombin time in Platelet poor plasma by Coagulation assay |
| 706 | p-tt. |  |  | 332 | 317 | 6% | name+values | 31.93 | [52, 80, 90, 99, 106, 114, 121, 130, 140] | AF[70,130] AM[70,130] | N[22];A[56];L[27];H[38] |  | Plasma |  | Thrombin time in Platelet poor plasma by Coagulation assay |
| 707 | p-ttr | % | % | 1114 | 419 | 93% | name+unit+values | 0 | [51, 61, 68, 74, 79, 83, 89, 95, 100] |  |  |  | Plasma |  | Transthyretin [Mass/volume] in Serum or Plasma |
| 708 | p-ttr |  |  | 89 | 66 | 7% | name | 89.89 |  |  | L[6] |  | Plasma |  | Transthyretin [Mass/volume] in Serum or Plasma |
| 709 | s-pct | ug/l | ug/l | 4513 | 2740 | 77% | name+unit+values | 0 | [0.06, 0.09, 0.12, 0.17, 0.23, 0.34, 0.54, 1, 3.05] | AF[,0.05] AM[,0.05] MF[,0.05] | N[8];A[3267];H[655] | S -Prokalsitoniini | Serum |  | Procalcitonin [Mass/volume] in Serum or Plasma |
| 710 | s-pct |  |  | 1382 | 588 | 23% | name+values | 91.53 | [1.4, 2, 10.1, 11.9, 16, 23.7, 28.7, 42.9, 69.5] | AF[,0.05] AM[,0.05] | N[42];A[544] | S -Prokalsitoniini | Serum |  | Procalcitonin [Mass/volume] in Serum or Plasma |
| 711 | s-tfr | mg/l | mg/l | 84856 | 40329 | 98% | name+unit+values | 0 | [1, 1.2, 1.5, 1.9, 2.31, 2.8, 3.3, 4.1, 5.6] | AF[1.25,2.96] AM[1.35,3.14] MF[1.27,3.38] MM[1.37,3.28] | N[8563];A[17812];L[701];H[8443];HH[79] | S -Transferriinireseptori, liukoinen | Serum |  | Transferrin receptor [Mass/volume] in Serum or Plasma |
| 712 | s-tfr |  |  | 1564 | 1309 | 2% | name | 100 |  | AF[0.84,1.89] AM[0.83,1.86] | N[11];A[376] | S -Transferriinireseptori, liukoinen | Serum |  | Transferrin receptor [Mass/volume] in Serum or Plasma |

