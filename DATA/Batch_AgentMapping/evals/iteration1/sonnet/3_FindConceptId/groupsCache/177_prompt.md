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
Here is group 177.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3001186 | Copper [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 1.000 | 10,320 |
| 44786875 | Dabigatran [Mass/volume] in Platelet poor plasma by Coagulation assay | LOINC | TRUE | ug/L | 1.000 | 0 |
| 3040893 | Potassium [Moles/volume] in Capillary blood | LOINC | TRUE | mmol/L | 1.000 | 544,310 |
| 3023103 | Potassium [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 1.000 | 421,865,550 |
| 3038702 | Sodium [Moles/volume] in Capillary blood | LOINC | TRUE | mmol/L | 1.000 | 544,340 |
| 3021614 | Rheumatoid factor [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 3,621,630 |
| 586526 | SARS-CoV-2 (COVID-19) RNA [Presence] in Nasopharynx by NAA with probe detection | LOINC | TRUE |  | 1.000 | 134,970 |
| 3019550 | Sodium [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 1.000 | 410,617,930 |
| 3042602 | Urea [Moles/volume] in Serum or Plasma --post dialysis | LOINC | TRUE | mmol/L | 1.000 | 0 |
| 3039815 | Urea [Moles/volume] in Serum or Plasma --pre dialysis | LOINC | TRUE | mmol/L | 1.000 | 0 |
| 46235078 | Potassium [Moles/volume] in Serum, Plasma or Blood | LOINC | TRUE | mmol/L | 0.966 | 3,040,140 |
| 723476 | SARS-CoV-2 (COVID-19) RNA [Presence] in Nasopharynx by NAA with non-probe detection | LOINC | TRUE |  | 0.965 | 321,360 |
| 46235784 | Sodium [Moles/volume] in Serum, Plasma or Blood | LOINC | TRUE | mmol/L | 0.965 | 35,200 |
| 3030625 | Rheumatoid factor IgG [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.941 | 37,100 |
| 3009299 | Lupus anticoagulant neutralization platelet [Time] in Platelet poor plasma by Coagulation assay | LOINC | TRUE |  | 0.939 | 58,100 |
| 757677 | SARS-CoV-2 (COVID-19) RNA [Presence] in Nose by NAA with probe detection | LOINC | TRUE |  | 0.939 | 6,690 |
| 3014111 | Lactate [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.938 | 28,332,170 |
| 3038697 | Lupus anticoagulant neutralization platelet [Presence] in Platelet poor plasma by Coagulation assay | LOINC | TRUE |  | 0.936 | 2,790 |
| 3020491 | Glucose [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.933 | 3,902,940 |
| 3005491 | Lactate [Moles/volume] in Plasma venous | LOINC | TRUE | mmol/L | 0.932 | 144,830 |
| 3027126 | Copper [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.932 | 302,810 |
| 3022632 | Rheumatoid factor IgM [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.931 | 53,760 |
| 3041230 | Basic metabolic panel - Blood | LOINC | TRUE |  | 0.930 | 938,260 |
| 715272 | SARS-CoV-2 (COVID-19) N gene [Presence] in Nasopharynx by NAA with probe detection | LOINC | TRUE |  | 0.930 | 38,660 |
| 36033641 | SARS-CoV-2 (COVID-19) Ag [Presence] in Upper respiratory specimen by Rapid immunoassay | LOINC | TRUE |  | 0.927 | 2,410 |
| 706170 | SARS-CoV-2 (COVID-19) RNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.926 | 4,132,310 |
| 3020410 | Lactate [Moles/volume] in Arterial plasma | LOINC | TRUE | mmol/L | 0.925 | 197,850 |
| 3015688 | Rheumatoid factor [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[iU]/L | 0.924 | 38,810 |
| 3034104 | Urea nitrogen [Mass/volume] in Serum or Plasma --post dialysis | LOINC | TRUE | mg/L | 0.923 | 133,530 |
| 3013826 | Glucose [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.921 | 1,504,690 |
| 3047181 | Lactate [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.918 | 2,402,890 |
| 3022164 | Urea nitrogen [Mass/volume] in Serum or Plasma --pre dialysis | LOINC | TRUE | mg/L | 0.918 | 35,780 |
| 3024763 | Rheumatoid factor [Units/volume] in Serum by Nephelometry | LOINC | TRUE | 10*3.[iU]/L | 0.918 | 199,410 |
| 1091917 | Rheumatoid factor [Units/volume] in Specimen | LOINC | TRUE | 10*3.[iU]/L | 0.918 | 0 |
| 46236724 | Urea [Molar ratio] in Serum or Plasma --post dialysis/pre dialysis | LOINC | TRUE | 1 | 0.912 | 0 |
| 46236948 | Glucose [Moles/volume] in Serum, Plasma or Blood | LOINC | TRUE | mmol/L | 0.909 | 0 |
| 36033656 | SARS-CoV-2 (COVID-19) RNA [Presence] in Oropharyngeal wash by NAA with probe detection | LOINC | TRUE |  | 0.909 | 0 |
| 649402 | SARS-CoV-2 (COVID-19) RNA [Presence] in Specimen by NAA with non-probe detection | LOINC | FALSE |  | 0.905 | 0 |
| 723477 | SARS-CoV-2 (COVID-19) Ag [Presence] in Respiratory system specimen by Rapid immunoassay | LOINC | TRUE |  | 0.902 | 3,649,880 |
| 3965194 | SARS-CoV-2 (COVID-19) RNA [Presence] in Throat by NAA with non-probe detection | LOINC | TRUE |  | 0.901 | 0 |
| 3030930 | Rheumatoid factor IgA [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.900 | 43,860 |
| 3965594 | SARS-CoV-2 Ag [Presence] in Nasopharynx by Immunofluorescence | LOINC | TRUE |  | 0.898 | 0 |
| 3000285 | Sodium [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.895 | 15,852,820 |
| 36032419 | SARS-CoV-2 (COVID-19) Ag [Presence] in Upper respiratory specimen by Immunoassay | LOINC | TRUE |  | 0.894 | 17,080 |
| 36031874 | Copper free [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.894 | 0 |
| 3020779 | Urea [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.893 | 0 |
| 3016102 | Rheumatoid factor IgM [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[iU]/L | 0.893 | 58,790 |
| 1470000 | SARS-CoV-2 ORF1ab + N gene [Presence] in Nasopharynx by NAA with probe detection | LOINC | TRUE |  | 0.893 | 0 |
| 3003095 | Rheumatoid factor [Units/volume] in Synovial fluid | LOINC | TRUE | 10*3.[iU]/L | 0.892 | 0 |
| 715260 | SARS-CoV-2 (COVID-19) RNA [Presence] in Saliva (oral fluid) by NAA with probe detection | LOINC | TRUE |  | 0.892 | 11,120 |
| 42870513 | Dabigatran [Units/volume] in Platelet poor plasma by Chromogenic method | LOINC | TRUE | 10*3.[arb'U]/L | 0.890 | 0 |
| 3027627 | Lupus anticoagulant neutralization high phospholipid [Time] in Platelet poor plasma by Coagulation assay | LOINC | TRUE |  | 0.889 | 2,440 |
| 3023800 | Rheumatoid factor [Units/volume] in Body fluid | LOINC | TRUE | 10*3.[iU]/L | 0.889 | 3,200 |
| 3051339 | Copper [Moles/volume] in Blood | LOINC | TRUE | umol/L | 0.887 | 0 |
| 3005456 | Potassium [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.885 | 7,525,580 |
| 3041354 | Potassium [Moles/volume] in Venous blood | LOINC | TRUE | mmol/L | 0.882 | 4,832,210 |
| 757685 | SARS-CoV+SARS-CoV-2 (COVID-19) Ag [Presence] in Respiratory system specimen by Rapid immunoassay | LOINC | TRUE |  | 0.882 | 52,460 |
| 3043706 | Sodium [Moles/volume] in Arterial blood | LOINC | TRUE | mmol/L | 0.882 | 2,453,870 |
| 3041473 | Sodium [Moles/volume] in Venous blood | LOINC | TRUE | mmol/L | 0.882 | 118,510 |
| 3043409 | Potassium [Moles/volume] in Arterial blood | LOINC | TRUE | mmol/L | 0.879 | 4,817,960 |
| 3028271 | Lactate [Moles/volume] in Capillary blood | LOINC | TRUE | mmol/L | 0.877 | 102,780 |
| 3024920 | Potassium [Moles/volume] in Serum or Plasma --3rd specimen | LOINC | TRUE | mmol/L | 0.877 | 0 |
| 3040151 | Glucose [Moles/volume] in Capillary blood | LOINC | TRUE | mmol/L | 0.876 | 0 |
| 3032987 | Sodium [Moles/volume] corrected for glucose in Serum or Plasma | LOINC | TRUE | mmol/L | 0.875 | 18,220 |
| 3039189 | Lupus anticoagulant neutralization dilute phospholipid [Time] in Platelet poor plasma | LOINC | TRUE |  | 0.874 | 28,000 |
| 3004825 | Lactate [Moles/volume] in Body fluid | LOINC | TRUE | mmol/L | 0.873 | 7,220 |
| 3047091 | Lupus anticoagulant neutralization buffer [Time] in Platelet poor plasma by Coagulation assay | LOINC | TRUE |  | 0.871 | 0 |
| 36305238 | Potassium goal [Moles/volume] Serum or Plasma | LOINC | TRUE |  | 0.870 | 0 |
| 3043203 | Urea [Moles/volume] in Dialysis fluid | LOINC | TRUE | mmol/L | 0.869 | 0 |
| 3013098 | Potassium [Moles/volume] in Specimen | LOINC | TRUE | mmol/L | 0.869 | 33,200 |
| 1616911 | Urea [Moles/volume] in Dialysis fluid --1 hour specimen | LOINC | TRUE | mmol/L | 0.868 | 0 |
| 1259791 | Lupus anticoagulant aPTT screening panel - Platelet poor plasma by Coagulation assay | LOINC | TRUE |  | 0.868 | 0 |
| 3027184 | Lupus anticoagulant [Interpretation] in Platelet poor plasma | LOINC | TRUE |  | 0.868 | 113,720 |
| 3026681 | Sodium [Moles/volume] in Specimen | LOINC | TRUE | mmol/L | 0.867 | 34,440 |
| 3035729 | Glucose [Moles/volume] in Body fluid | LOINC | TRUE | mmol/L | 0.866 | 22,960 |
| 37169616 | Lactate molar concentration in plasma | SNOMED | TRUE |  | 0.865 | 0 |
| 3008037 | Lactate [Moles/volume] in Venous blood | LOINC | TRUE | mmol/L | 0.865 | 836,870 |
| 3038515 | Glucose [Moles/volume] in Venous blood | LOINC | TRUE | mmol/L | 0.864 | 14,910 |
| 3044242 | Glucose [Moles/volume] in Arterial blood | LOINC | TRUE | mmol/L | 0.864 | 98,080 |
| 3039651 | Potassium [Moles/volume] in Serum or Plasma --pre dialysis | LOINC | TRUE | mmol/L | 0.863 | 5,800 |
| 3044105 | Urea [Moles/volume] in Dialysis fluid --2 hour specimen | LOINC | TRUE | mmol/L | 0.863 | 0 |
| 3017427 | Lupus anticoagulant neutralization dilute phospholipid [Presence] in Platelet poor plasma | LOINC | TRUE |  | 0.862 | 16,880 |
| 3015399 | Transferrin receptor.soluble [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.862 | 26,540 |
| 3024641 | Urea nitrogen [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.861 | 1,499,880 |
| 3024380 | Potassium [Moles/volume] in Serum or Plasma --2nd specimen | LOINC | TRUE | mmol/L | 0.860 | 0 |
| 3053158 | Urea [Moles/volume] in Dialysis fluid --overnight | LOINC | TRUE | mmol/L | 0.859 | 0 |
| 43055459 | Dabigatran [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.859 | 0 |
| 46235781 | Urea [Moles/volume] in Serum, Plasma or Blood | LOINC | TRUE | mmol/L | 0.859 | 0 |
| 3018405 | Lactate [Moles/volume] in Arterial blood | LOINC | TRUE | mmol/L | 0.857 | 4,651,140 |
| 3048718 | Copper [Moles/volume] in Body fluid | LOINC | TRUE | umol/L | 0.854 | 0 |
| 44816586 | Sodium [Moles/volume] in Serum or Plasma --post dialysis | LOINC | TRUE | mmol/L | 0.852 | 5,770 |
| 3021311 | Cobalt [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.850 | 0 |
| 44786918 | Dabigatran [Mass/volume] in Serum or Plasma by LC/MS/MS | LOINC | TRUE | ug/L | 0.850 | 0 |
| 3044738 | Sodium [Moles/volume] (Maximum value during study) in Serum or Plasma | LOINC | TRUE | mmol/L | 0.848 | 0 |
| 3027112 | dRVVT actual/normal [Presence] in Platelet poor plasma by Coagulation assay | LOINC | TRUE |  | 0.848 | 20,130 |
| 21491077 | Lactyl lactate [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.846 | 0 |
| 3004789 | Transferrin [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.844 | 7,008,090 |
| 36660577 | Edoxaban [Mass/volume] in Platelet poor plasma by Chromogenic method | LOINC | TRUE | ug/L | 0.844 | 0 |
| 3005389 | Copper [Moles/volume] in Specimen | LOINC | TRUE | umol/L | 0.844 | 0 |
| 44816763 | Rivaroxaban [Mass/volume] in Platelet poor plasma by Chromogenic method | LOINC | TRUE | ug/L | 0.839 | 0 |
| 36031387 | Copper free [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.839 | 2,360 |
| 3031219 | Potassium [Moles/volume] in Mixed venous blood | LOINC | TRUE | mmol/L | 0.838 | 228,640 |
| 3031579 | Sodium [Moles/volume] in Mixed venous blood | LOINC | TRUE | mmol/L | 0.836 | 229,070 |
| 3006669 | Glucose [Moles/volume] in Serum or Plasma --pre 12 hour fast | LOINC | TRUE | mmol/L | 0.836 | 0 |
| 3006893 | Glucose [Moles/volume] in Specimen | LOINC | TRUE | mmol/L | 0.835 | 29,300 |
| 40757618 | Glucose [Moles/volume] in Water | LOINC | TRUE | mmol/L | 0.834 | 0 |
| 1091760 | Bivalirudin [Mass/volume] in Platelet poor plasma by Chromogenic method | LOINC | TRUE | ug/L | 0.831 | 0 |
| 1617634 | SARS-CoV-2 (COVID-19) Ab [Presence] in Saliva (oral fluid) by Rapid immunoassay | LOINC | TRUE |  | 0.830 | 0 |
| 3052662 | Ceruloplasmin [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.830 | 0 |
| 44786869 | Apixaban [Mass/volume] in Platelet poor plasma by Chromogenic method | LOINC | TRUE | ug/L | 0.830 | 0 |
| 1989376 | Emicizumab [Mass/volume] in Platelet poor plasma by Coagulation assay | LOINC | TRUE | mg/L | 0.829 | 0 |
| 3045177 | Copper [Moles/volume] in Urine | LOINC | TRUE | umol/L | 0.826 | 0 |
| 3022810 | Sodium [Moles/volume] in Body fluid | LOINC | TRUE | mmol/L | 0.826 | 1,226,520 |
| 3033295 | Lupus anticoagulant neutralization dilute phospholipid actual/normal in Platelet poor plasma by Coagulation assay | LOINC | TRUE |  | 0.823 | 0 |
| 1091110 | SARS-CoV+SARS-CoV-2 (COVID-19) Ag [Presence] in Specimen | LOINC | TRUE |  | 0.822 | 0 |
| 3019174 | dRVVT (LA screen) | LOINC | TRUE | s | 0.822 | 330,650 |
| 40758492 | Argatroban [Mass/volume] in Platelet poor plasma | LOINC | TRUE | mg/L | 0.821 | 0 |
| 4268621 | Lupus anticoagulant assay | SNOMED | TRUE |  | 0.819 | 62,750 |
| 40758907 | Lupus anticoagulant neutralization high phospholipid.factor substitution [Time] in Platelet poor plasma by Coagulation assay --immediately after 1:2 addition of platelet lysate | LOINC | TRUE |  | 0.817 | 0 |
| 3001838 | Sodium [Moles/volume] in Red Blood Cells | LOINC | TRUE | mmol/L | 0.815 | 32,160 |
| 3040976 | Activated protein C resistance [Presence] in Platelet poor plasma by Coagulation assay | LOINC | TRUE |  | 0.811 | 3,070 |
| 3013823 | Potassium [Moles/volume] in Red Blood Cells | LOINC | TRUE | mmol/L | 0.810 | 2,130 |
| 36304850 | Basic metabolic and albumin panel - Serum or Plasma | LOINC | TRUE |  | 0.809 | 0 |
| 3044051 | Lupus anticoagulant neutralization high phospholipid.factor substitution [Time] in Platelet poor plasma by Coagulation assay --immediately after 1:2 addition of normal plasma | LOINC | TRUE |  | 0.808 | 0 |
| 3046569 | Transferrin receptor.soluble [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.804 | 42,230 |
| 3039363 | dRVVT in Control Platelet poor plasma by Coagulation assay | LOINC | TRUE | s | 0.804 | 0 |
| 3046082 | Antithrombin Ag [Presence] in Platelet poor plasma by Immunoassay | LOINC | TRUE |  | 0.804 | 1,190 |
| 46235717 | Delta dRVVT [Time] in Platelet poor plasma by Coagulation assay | LOINC | TRUE | s | 0.799 | 0 |
| 3011961 | Ferritin [Mass/volume] in Blood | LOINC | TRUE | ug/L | 0.798 | 188,280 |
| 3022035 | Basic metabolic 2000 panel - Serum or Plasma | LOINC | TRUE |  | 0.798 | 4,632,130 |
| 3007886 | Transferrin [Mass/volume] in Urine | LOINC | TRUE | mg/L | 0.795 | 0 |
| 3006343 | Basic metabolic 1998 panel - Serum or Plasma | LOINC | TRUE |  | 0.789 | 20,170 |
| 44810401 | Lupus anticoagulant positive | SNOMED | TRUE |  | 0.787 | 0 |
| 37208861 | Transferrin mass concentration in serum | SNOMED | TRUE |  | 0.787 | 0 |
| 37208860 | Transferrin mass concentration in plasma | SNOMED | TRUE |  | 0.785 | 0 |
| 3002903 | Transferrin [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.783 | 35,660 |
| 46235718 | Delta aPTT [Time] in Platelet poor plasma by Coagulation assay | LOINC | TRUE | s | 0.781 | 0 |
| 4016502 | Lupus anticoagulant assay, platelet neutralization method | SNOMED | TRUE |  | 0.776 | 206,030 |
| 3023017 | Iron/Transferrin [Mass Ratio] in Serum or Plasma | LOINC | TRUE | /10*6 | 0.773 | 166,840 |
| 2212090 | Basic metabolic panel (Calcium, total) This panel must include the following: Calcium, total (82310) Carbon dioxide (bicarbonate) (82374) Chloride (82435) Creatinine (82565) Glucose (82947) Potassium (84132) Sodium (84295) Urea nitrogen (BUN) (84520) | CPT4 | TRUE |  | 0.751 | 475,502,670 |
| 3661627 | Serum metabolic panel | SNOMED | TRUE |  | 0.748 | 0 |
| 37171084 | Iron/transferrin molar concentration ratio in blood | SNOMED | TRUE |  | 0.738 | 0 |
| 3964676 | Basic metabolic and hematocrit panel - Blood | LOINC | TRUE |  | 0.738 | 0 |
| 2212089 | Basic metabolic panel (Calcium, ionized) This panel must include the following: Calcium, ionized (82330) Carbon dioxide (bicarbonate) (82374) Chloride (82435) Creatinine (82565) Glucose (82947) Potassium (84132) Sodium (84295) Urea Nitrogen (BUN) (84520) | CPT4 | TRUE |  | 0.733 | 17,103,930 |
| 42868693 | Basic metabolic 2008 panel with ionized calcium - Serum or Plasma | LOINC | TRUE |  | 0.728 | 0 |
| 40757364 | Metabolic panel.small animal - Serum or Plasma | LOINC | TRUE |  | 0.725 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5013 | -pocabrc |  |  | 35243 | 19842 | 100% | name | 100 |  |  | N[23517] |  |  |  | SARS-CoV-2 (COVID-19) Ag [Presence] in Nasopharynx by Rapid immunoassay |
| 5014 | -poccv19 |  |  | 10089 | 7106 | 100% | name | 100 |  |  | N[6323];A[200] |  |  |  | SARS-CoV-2 (COVID-19) Ag [Presence] in Nasopharynx by Rapid immunoassay |
| 5015 | b-trfupfa |  |  | 855 | 640 | 100% | name | 100 |  |  | N[181] |  | Blood |  | Transferrin receptor [Mass/volume] in Blood |
| 5016 | cb-k-veka | mmol/l | mmol/l | 17 | 15 | 100% | name+unit | 0 |  |  | A[6] |  | Capillary blood |  | Potassium [Moles/volume] in Capillary blood |
| 5017 | cb-na-veka | mmol/l | mmol/l | 17 | 15 | 100% | name+unit | 0 |  |  |  |  | Capillary blood |  | Sodium [Moles/volume] in Capillary blood |
| 5018 | np-pikcv19 |  |  | 4239 | 3248 | 100% | name | 100 |  |  | A[91] |  |  |  | SARS-CoV-2 (COVID-19) RNA [Presence] in Nasopharynx by NAA with probe detection |
| 5019 | p-dabi-ta | ug/l | ug/l | 131 | 83 | 62% | name+unit+values | 0.76 | [35, 51, 58, 66, 79, 95, 110, 144, 231] |  | N[53] | P-Dabigatraani, funktionaalinen konsentraatio (estovaikutus trombiiniaikaan) | Plasma |  | Dabigatran [Mass/volume] in Platelet poor plasma by Coagulation assay |
| 5020 | p-dabi-ta |  |  | 79 | 67 | 38% | name | 100 |  |  | N[30] | P-Dabigatraani, funktionaalinen konsentraatio (estovaikutus trombiiniaikaan) | Plasma |  | Dabigatran [Mass/volume] in Platelet poor plasma by Coagulation assay |
| 5021 | p-gluveka | mmol/l | mmol/l | 1581 | 551 | 98% | name+unit+values | 0 | [4.7, 5.1, 5.4, 5.8, 6.2, 6.9, 7.8, 9.2, 12.1] |  |  |  | Plasma |  | Glucose [Moles/volume] in Plasma |
| 5022 | p-gluveka |  |  | 35 | 28 | 2% | name | 100 |  |  |  |  | Plasma |  | Glucose [Moles/volume] in Plasma |
| 5023 | p-k-veka | mmol/l | mmol/l | 22018 | 7621 | 96% | name+unit+values | 0 | [3.5, 3.7, 3.8, 4, 4.1, 4.2, 4.3, 4.5, 4.8] | AF[3.3,4.8] AM[3.3,4.8] MF[3.3,4.8] MM[3.3,4.8] | A[3153] |  | Plasma |  | Potassium [Moles/volume] in Serum or Plasma |
| 5024 | p-k-veka |  |  | 968 | 809 | 4% | name+values | 88.12 | [3.5, 3.8, 3.8, 3.9, 4, 4.1, 4.3, 4.5, 4.7] | AF[3.3,4.8] AM[3.3,4.8] | A[10] |  | Plasma |  | Potassium [Moles/volume] in Serum or Plasma |
| 5025 | p-kupari | umol/l | umol/l | 6 | 6 | 100% | name+unit | 0 |  |  |  |  | Plasma |  | Copper [Moles/volume] in Serum or Plasma |
| 5026 | p-laaptct |  |  | 7460 | 5591 | 100% | name | 100 |  |  | N[2756];A[30] | P -Lupusantikoagulantti, aPTT, varmistus | Plasma |  | Lupus anticoagulant [Presence] in Platelet poor plasma by Coagulation assay --confirmatory |
| 5027 | p-laaptva |  |  | 508 | 425 | 100% | name | 100 |  |  |  |  | Plasma |  | Lupus anticoagulant screen [Time] in Platelet poor plasma by Coagulation assay |
| 5028 | p-lakveka | mmol/l | mmol/l | 1581 | 550 | 98% | name+unit+values | 0 | [0.9, 1, 1.2, 1.3, 1.5, 1.6, 1.8, 2.1, 2.8] |  | A[290] |  | Plasma |  | Lactate [Moles/volume] in Plasma |
| 5029 | p-larvvva |  |  | 486 | 409 | 100% | name | 100 |  |  |  |  | Plasma |  | Lupus anticoagulant dRVVT [Presence] in Platelet poor plasma by Coagulation assay |
| 5030 | p-luakptt |  |  | 166 | 156 | 5% | name | 100 |  |  | A[15] | P -Lupusantikoagulantti, PTT | Plasma |  | Lupus anticoagulant [Time] in Platelet poor plasma by Coagulation assay |
| 5031 | p-lupusak |  |  | 3055 | 2537 | 100% | name | 100 |  |  | N[146];A[10] | P -Lupusantikoagulantti | Plasma |  | Lupus anticoagulant [Presence] in Platelet poor plasma by Coagulation assay |
| 5032 | p-lupusak. |  |  | 6637 | 5093 | 100% | name | 100 |  |  | N[2639];A[27] |  | Plasma |  | Lupus anticoagulant [Presence] in Platelet poor plasma by Coagulation assay |
| 5033 | p-na-veka | mmol/l | mmol/l | 22020 | 7618 | 96% | name+unit+values | 0 | [133, 136, 137, 138, 139, 140, 141, 142, 144] | AF[137,144] AM[137,144] MF[137,144] MM[137,144] | A[7174] |  | Plasma |  | Sodium [Moles/volume] in Serum or Plasma |
| 5034 | p-na-veka |  |  | 964 | 808 | 4% | name+values | 87.97 | [132, 136, 138, 139, 140, 141, 142, 142, 144] | AF[137,144] AM[137,144] MM[137,144] | A[35] |  | Plasma |  | Sodium [Moles/volume] in Serum or Plasma |
| 5035 | p-posturea | mmol/l | mmol/l | 1584 | 157 | 92% | name+unit+values | 0.06 | [2.6, 3.2, 3.7, 4.3, 4.8, 5.4, 6.1, 6.8, 8.1] |  |  |  | Plasma |  | Urea [Moles/volume] in Serum or Plasma --post dialysis |
| 5036 | p-posturea |  |  | 146 | 68 | 8% | name+values | 2.05 | [3, 3, 3, 4, 4, 5, 6, 6, 8] |  |  |  | Plasma |  | Urea [Moles/volume] in Serum or Plasma --post dialysis |
| 5037 | p-preurea | mmol/l | mmol/l | 2928 | 178 | 90% | name+unit+values | 0 | [11.6, 13.4, 14.9, 16.4, 17.7, 19, 20.4, 22.2, 24.9] |  |  |  | Plasma |  | Urea [Moles/volume] in Serum or Plasma --pre dialysis |
| 5038 | p-preurea |  |  | 327 | 105 | 10% | name+values | 0 | [10, 13, 14, 16, 17, 19, 20, 22, 25] |  |  |  | Plasma |  | Urea [Moles/volume] in Serum or Plasma --pre dialysis |
| 5039 | p-reumafa | iu/ml | iu/ml | 66 | 61 | 25% | name+unit+values | 0 | [10.3, 10.7, 11.2, 12.3, 12.8, 15, 18.7, 25.2, 214.8] |  | A[28] |  | Plasma |  | Rheumatoid factor [Units/volume] in Serum or Plasma |
| 5040 | p-reumafa |  |  | 198 | 171 | 75% | name | 100 |  |  |  |  | Plasma |  | Rheumatoid factor [Units/volume] in Serum or Plasma |
| 5041 | vekapak1 |  |  | 306782 | 25977 | 100% | name | 100 |  |  | N[216700] |  |  |  | Basic metabolic panel - Plasma |

