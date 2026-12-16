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
Here is group 35.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3027035 | Albumin [Mass/time] in 24 hour Urine | LOINC | TRUE | mg/(24.h) | 1.000 | 136,390 |
| 3050449 | Albumin [Mass/time] in Urine collected for unspecified duration | LOINC | TRUE |  | 1.000 | 108,160 |
| 3012516 | Albumin [Mass/volume] in Urine | LOINC | TRUE | g/L | 1.000 | 18,841,060 |
| 3041198 | Albumin [Mass/volume] in Peritoneal dialysis fluid | LOINC | TRUE | g/L | 1.000 | 0 |
| 3026692 | Albumin [Mass/volume] in Peritoneal fluid | LOINC | TRUE | g/L | 1.000 | 117,040 |
| 3011544 | Albumin [Mass/volume] in Pleural fluid | LOINC | TRUE | g/L | 1.000 | 41,740 |
| 3024561 | Albumin [Mass/volume] in Serum or Plasma | LOINC | TRUE | g/L | 1.000 | 246,772,240 |
| 3023430 | Cat dander IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 487,440 |
| 3002568 | Complement factor B [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 1.000 | 5,710 |
| 3022948 | Iron [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 1.000 | 324,020 |
| 3007930 | Methemoglobin/Hemoglobin.total in Blood | LOINC | TRUE | % | 1.000 | 785,300 |
| 3013742 | Prealbumin [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 1.000 | 2,829,810 |
| 3019832 | Treponema pallidum Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 2,043,280 |
| 3027238 | Thyroperoxidase Ab [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[iU]/L | 0.977 | 2,028,510 |
| 3003557 | Cat dander IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.970 | 90,660 |
| 3030625 | Rheumatoid factor IgG [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.968 | 37,100 |
| 3021614 | Rheumatoid factor [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[iU]/L | 0.966 | 3,621,630 |
| 3008960 | Albumin [Mass/volume] in 24 hour Urine | LOINC | TRUE | mg/L | 0.963 | 25,290 |
| 3022632 | Rheumatoid factor IgM [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.962 | 53,760 |
| 3022392 | Complement factor Bb [Mass/volume] in Serum or Plasma | LOINC | TRUE |  | 0.960 | 0 |
| 3015154 | Sjogrens syndrome-A extractable nuclear Ab [Presence] in Serum | LOINC | TRUE |  | 0.960 | 166,710 |
| 3008914 | Sjogrens syndrome-B extractable nuclear Ab [Presence] in Serum | LOINC | TRUE |  | 0.959 | 138,580 |
| 3008025 | Ribonucleoprotein extractable nuclear Ab [Presence] in Serum | LOINC | TRUE |  | 0.957 | 103,210 |
| 3033268 | Albumin [Mass/time] in Urine collected for unspecified duration --supine | LOINC | TRUE |  | 0.952 | 0 |
| 3021871 | Sjogrens syndrome-A extractable nuclear IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.950 | 20,970 |
| 3022594 | Sjogrens syndrome-B extractable nuclear IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.949 | 20,770 |
| 3040499 | Sjogrens syndrome-A extractable nuclear 60kD Ab [Presence] in Serum | LOINC | TRUE |  | 0.947 | 9,190 |
| 3025412 | Methemoglobin/Hemoglobin.total in Red Blood Cells | LOINC | TRUE | % | 0.945 | 0 |
| 3039348 | Sjogrens syndrome-A extractable nuclear 52kD Ab [Presence] in Serum | LOINC | TRUE |  | 0.944 | 1,380 |
| 3015688 | Rheumatoid factor [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[iU]/L | 0.942 | 38,810 |
| 3011520 | Treponema pallidum Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.940 | 261,010 |
| 3023428 | Smith extractable nuclear Ab [Presence] in Serum | LOINC | TRUE |  | 0.940 | 117,310 |
| 3004786 | Treponema pallidum Ab [Presence] in Serum by Agglutination | LOINC | TRUE |  | 0.939 | 82,360 |
| 3006217 | Methemoglobin/Hemoglobin.total in Arterial blood | LOINC | TRUE | % | 0.936 | 4,375,210 |
| 40759598 | Thyroperoxidase Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | 10*3.[iU]/L | 0.935 | 99,600 |
| 1091917 | Rheumatoid factor [Units/volume] in Specimen | LOINC | TRUE | 10*3.[iU]/L | 0.934 | 0 |
| 3002400 | Iron [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.934 | 16,730,830 |
| 3019633 | Sjogrens syndrome-A extractable nuclear Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.933 | 1,523,910 |
| 3035973 | Thyroperoxidase IgG Ab [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[arb'U]/L | 0.933 | 17,990 |
| 3030930 | Rheumatoid factor IgA [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.933 | 43,860 |
| 3011981 | Treponema pallidum IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.932 | 1,142,110 |
| 3024763 | Rheumatoid factor [Units/volume] in Serum by Nephelometry | LOINC | TRUE | 10*3.[iU]/L | 0.931 | 199,410 |
| 40765808 | Cat dander IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.930 | 0 |
| 3024889 | Methemoglobin/Hemoglobin.total in Venous blood | LOINC | TRUE | % | 0.928 | 331,590 |
| 3001775 | Smith extractable nuclear Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.926 | 1,116,270 |
| 40766142 | Sjogrens syndrome-A extractable nuclear 60kD Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.925 | 9,600 |
| 3024286 | Treponema pallidum Ab [Presence] in Serum by Immobilization | LOINC | TRUE |  | 0.925 | 0 |
| 40759331 | Cat dander IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.925 | 0 |
| 3005228 | Sjogrens syndrome-A extractable nuclear IgG Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.923 | 16,270 |
| 3003095 | Rheumatoid factor [Units/volume] in Synovial fluid | LOINC | TRUE | 10*3.[iU]/L | 0.923 | 0 |
| 3005307 | Sjogrens syndrome-B extractable nuclear Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.923 | 1,454,760 |
| 40766074 | Sjogrens syndrome-A extractable nuclear 52kD Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.922 | 0 |
| 3019942 | Ribonucleoprotein extractable nuclear Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.922 | 996,760 |
| 3028061 | Treponema pallidum Ab [Presence] in Serum by Hemagglutination | LOINC | TRUE |  | 0.920 | 170,480 |
| 3015352 | Thyroperoxidase Ab [Units/volume] in Serum or Plasma by Radioimmunoassay (RIA) | LOINC | TRUE | 10*3.[iU]/L | 0.920 | 97,480 |
| 3035514 | Cat dander IgE Ab/IgE total in Serum | LOINC | TRUE | % | 0.920 | 0 |
| 3016587 | Treponema sp Ab [Presence] in Serum | LOINC | TRUE |  | 0.919 | 23,850 |
| 3017925 | Prealbumin [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | mg/L | 0.918 | 57,440 |
| 3002398 | Sjogrens syndrome-B extractable nuclear IgG Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.918 | 16,210 |
| 3025543 | Methemoglobin/Hemoglobin.total in Capillary blood | LOINC | TRUE | % | 0.916 | 4,740 |
| 40759849 | Smith extractable nuclear Ab [Presence] in Serum by Immunoblot | LOINC | TRUE |  | 0.916 | 0 |
| 3044974 | Prealbumin [Mass/volume] in Serum or Plasma by Nephelometry | LOINC | TRUE | mg/L | 0.916 | 6,780 |
| 37172388 | Albumin mass concentration in 24 hr urine | SNOMED | TRUE |  | 0.916 | 0 |
| 3009107 | Complement factor B [Mass/volume] in Body fluid | LOINC | TRUE |  | 0.915 | 0 |
| 3004772 | Treponema pallidum Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.915 | 518,360 |
| 40759844 | Sjogrens syndrome-B extractable nuclear Ab [Presence] in Serum by Immunoblot | LOINC | TRUE |  | 0.914 | 0 |
| 3014133 | Dog dander IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.914 | 483,290 |
| 3000925 | Sjogrens syndrome-B extractable nuclear Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.914 | 4,490 |
| 40760151 | Treponema pallidum Ab [Presence] in Serum by Immunoblot | LOINC | TRUE |  | 0.912 | 0 |
| 3016102 | Rheumatoid factor IgM [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[iU]/L | 0.912 | 58,790 |
| 3023452 | Smith extractable nuclear Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.912 | 0 |
| 3008335 | Albumin [Mass/volume] in Peritoneal fluid --4 hours post peritoneal dialysis | LOINC | TRUE | g/L | 0.911 | 0 |
| 46237024 | Prealbumin [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.910 | 0 |
| 3013159 | Ribonucleoprotein extractable nuclear Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.909 | 0 |
| 3006550 | Complement factor Ba [Mass/volume] in Serum or Plasma | LOINC | TRUE |  | 0.909 | 0 |
| 37173623 | Albumin mass concentration in urine | SNOMED | TRUE |  | 0.909 | 0 |
| 3023800 | Rheumatoid factor [Units/volume] in Body fluid | LOINC | TRUE | 10*3.[iU]/L | 0.909 | 3,200 |
| 3016915 | Albumin [Mass/volume] in Peritoneal fluid --2 hours post peritoneal dialysis | LOINC | TRUE | g/L | 0.908 | 0 |
| 3010055 | Treponema pallidum Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.908 | 0 |
| 3017995 | Smith extractable nuclear IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.903 | 60,460 |
| 21492476 | Cat dander native (nFel d) 1 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.903 | 1,600 |
| 40766271 | Sjogrens syndrome-B extractable nuclear Ab [Presence] in Body fluid | LOINC | TRUE |  | 0.902 | 0 |
| 42529566 | Thyroperoxidase IgG Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.902 | 2,990 |
| 3000414 | Smith extractable nuclear Ab+Ribonucleoprotein extractable nuclear Ab [Presence] in Serum | LOINC | TRUE |  | 0.901 | 384,390 |
| 3025760 | Thyroperoxidase IgM Ab [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[arb'U]/L | 0.901 | 0 |
| 40759842 | Ribonucleoprotein extractable nuclear Ab [Presence] in Serum by Immunoblot | LOINC | TRUE |  | 0.899 | 0 |
| 40757478 | Albumin [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.898 | 613,550 |
| 645998 | Albumin [Measurement] in Urine | LOINC | FALSE |  | 0.898 | 0 |
| 3036357 | Ribonucleoprotein extractable nuclear IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.897 | 6,870 |
| 3044590 | Delta aminolevulinate [Moles/volume] in Urine | LOINC | TRUE | umol/L | 0.897 | 0 |
| 3051553 | Smith extractable nuclear B Ab [Presence] in Serum | LOINC | TRUE |  | 0.897 | 0 |
| 3018097 | Albumin [Mass/time] in 24 hour Urine by Electrophoresis | LOINC | TRUE | mg/(24.h) | 0.896 | 20,000 |
| 647466 | Prealbumin [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.896 | 0 |
| 3965752 | Albumin [Mass/volume] in Serum or Plasma by Nephelometry | LOINC | TRUE | g/L | 0.893 | 0 |
| 37174109 | Complement factor B mass concentration in plasma | SNOMED | TRUE |  | 0.893 | 0 |
| 46236875 | Albumin [Mass/volume] by Electrophoresis in Urine collected for unspecified duration | LOINC | TRUE | mg/L | 0.892 | 0 |
| 37208984 | Extractable nuclear antibody presence in serum | SNOMED | TRUE |  | 0.891 | 0 |
| 3043429 | Thyroperoxidase Ab [Titer] in Serum or Plasma | LOINC | TRUE | 1 | 0.890 | 73,150 |
| 3025313 | Albumin [Mass/volume] in Body fluid | LOINC | TRUE | g/L | 0.890 | 529,700 |
| 3019999 | Cat serum albumin IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.889 | 1,620 |
| 3002000 | Albumin [Mass/volume] in Specimen | LOINC | TRUE | g/L | 0.889 | 20,960 |
| 3016735 | Thyrotropin Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.889 | 2,990 |
| 40766093 | Thyroperoxidase Ab [Units/volume] in Body fluid by Immunoassay | LOINC | TRUE | 10*3.[iU]/L | 0.888 | 95,280 |
| 42870501 | Ribonucleoprotein extractable nuclear 63kD Ab [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.888 | 0 |
| 3042122 | Albumin [Mass/volume] in Pericardial fluid | LOINC | TRUE | g/L | 0.888 | 0 |
| 646542 | Albumin [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.888 | 0 |
| 3026621 | Complement factor H [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.887 | 2,400 |
| 648215 | Thyroperoxidase Ab [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.885 | 0 |
| 3001219 | Smith extractable nuclear Ab [Presence] in Serum by Immune diffusion (ID) | LOINC | TRUE |  | 0.885 | 3,270 |
| 645187 | Iron [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.884 | 0 |
| 3029158 | Smith extractable nuclear Ab+Ribonucleoprotein extractable nuclear IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.884 | 0 |
| 3013293 | Extractable nuclear Ab [Presence] in Serum | LOINC | TRUE |  | 0.883 | 76,040 |
| 1260115 | Albumin [Mass/volume] in Serum by Immunoassay | LOINC | TRUE | g/L | 0.882 | 0 |
| 3002590 | Prealbumin [Mass/volume] in Serum or Plasma by Electrophoresis | LOINC | TRUE | mg/L | 0.880 | 8,740 |
| 3016848 | Dog dander IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.880 | 0 |
| 40766266 | Ribonucleoprotein extractable nuclear Ab [Presence] in Body fluid | LOINC | TRUE |  | 0.879 | 0 |
| 3002331 | Protein [Mass/volume] in Peritoneal fluid | LOINC | TRUE | g/L | 0.878 | 101,760 |
| 37170500 | Cat dander specific IgE antibody arbitrary concentration in serum | SNOMED | TRUE |  | 0.877 | 0 |
| 36305571 | Albumin goal [Mass/volume] Serum or Plasma | LOINC | TRUE |  | 0.877 | 0 |
| 3002459 | Albumin/Globulin [Mass Ratio] in Peritoneal fluid | LOINC | TRUE | 1 | 0.876 | 0 |
| 3021973 | Delta aminolevulinate [Moles/volume] in 24 hour Urine | LOINC | TRUE | umol/L | 0.876 | 0 |
| 3049506 | Microalbumin [Mass/time] in Urine collected for unspecified duration | LOINC | TRUE | mg/(24.h) | 0.876 | 42,620 |
| 40763957 | Albumin [Mass/volume] in Urine from Fetus | LOINC | TRUE | mg/L | 0.876 | 0 |
| 42869638 | Methemoglobin/Hemoglobin.total [Pure mass fraction] in Blood | LOINC | TRUE | % | 0.874 | 0 |
| 3033926 | Protein [Mass/volume] in Peritoneal dialysis fluid | LOINC | TRUE | g/L | 0.874 | 19,610 |
| 40759063 | Methemoglobin/Hemoglobin.total in Cord blood | LOINC | TRUE | % | 0.871 | 0 |
| 37208508 | Albumin mass concentration in plasma | SNOMED | TRUE |  | 0.871 | 0 |
| 3028286 | Albumin [Mass/volume] in Serum or Plasma by Electrophoresis | LOINC | TRUE | g/L | 0.869 | 1,860,420 |
| 3022126 | Complement C3b [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.868 | 0 |
| 3018721 | Albumin [Mass/volume] in Serum or Plasma --2 hours post peritoneal dialysis | LOINC | TRUE | g/L | 0.868 | 0 |
| 3008721 | Complement factor I [Mass/volume] in Serum or Plasma | LOINC | TRUE |  | 0.867 | 2,410 |
| 3002952 | Albumin/Globulin [Mass Ratio] in Pleural fluid | LOINC | TRUE | 1 | 0.866 | 0 |
| 3021423 | Complement factor D [Mass/volume] in Serum or Plasma | LOINC | TRUE |  | 0.865 | 0 |
| 3005577 | Microalbumin [Mass/time] in 24 hour Urine | LOINC | TRUE | mg/(24.h) | 0.864 | 448,440 |
| 3008512 | Albumin [Mass/volume] in Urine by Electrophoresis | LOINC | TRUE | g/L | 0.864 | 111,620 |
| 3030511 | Albumin [Mass/volume] in 24 hour Urine by Electrophoresis | LOINC | TRUE | mg/L | 0.863 | 0 |
| 3031282 | Methemoglobin/Hemoglobin.total in Mixed venous blood | LOINC | TRUE | % | 0.863 | 2,840 |
| 1616557 | Methemoglobin/Hemoglobin.total in Central venous blood | LOINC | TRUE | % | 0.861 | 0 |
| 3040509 | Prealbumin [Mass/time] in 24 hour Urine | LOINC | TRUE | g/(24.h) | 0.861 | 0 |
| 3046728 | Iron [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.861 | 2,930 |
| 3039522 | Prealbumin [Mass/volume] in Urine | LOINC | TRUE | mg/L | 0.860 | 0 |
| 1761744 | Microalbumin [Mass/volume] in Urine collected for unspecified duration | LOINC | TRUE | mg/L | 0.859 | 0 |
| 3010424 | Ferritin [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 0.859 | 132,980 |
| 40763956 | Albumin [Mass/volume] in Serum or Plasma from Fetus | LOINC | TRUE | g/L | 0.859 | 5,520 |
| 40766122 | Extractable nuclear Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.858 | 47,090 |
| 3036524 | Smith extractable nuclear Ab+Ribonucleoprotein extractable nuclear Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.858 | 24,410 |
| 42869636 | Methemoglobin/Hemoglobin.total [Pure mass fraction] in Capillary blood | LOINC | TRUE | % | 0.855 | 0 |
| 3002997 | Globulin [Mass/volume] in Peritoneal fluid | LOINC | TRUE | g/L | 0.855 | 0 |
| 3025380 | Albumin [Mass/volume] in Synovial fluid | LOINC | TRUE | g/L | 0.853 | 1,219,680 |
| 3001793 | Complement C2 [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.851 | 8,240 |
| 3025987 | Albumin [Presence] in Urine | LOINC | TRUE |  | 0.851 | 1,355,120 |
| 3021862 | Iron [Interpretation] in Serum or Plasma | LOINC | TRUE |  | 0.845 | 78,030 |
| 3004149 | Delta aminolevulinate [Moles/time] in 24 hour Urine | LOINC | TRUE | umol/(24.h) | 0.844 | 2,250 |
| 3036187 | Delta aminolevulinate [Mass/volume] in Urine | LOINC | TRUE | mg/L | 0.843 | 0 |
| 3032491 | Iron [Mass/volume] in Serum or Plasma --1st specimen | LOINC | TRUE | ug/L | 0.842 | 0 |
| 37171030 | 5-Aminolaevulinic acid molar concentration in urine | SNOMED | TRUE |  | 0.841 | 0 |
| 3002903 | Transferrin [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.840 | 35,660 |
| 3052662 | Ceruloplasmin [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.839 | 0 |
| 3003434 | Protein [Mass/volume] in Pleural fluid | LOINC | TRUE | g/L | 0.838 | 140,500 |
| 3029791 | Prealbumin [Mass/volume] in Cord blood | LOINC | TRUE | mg/L | 0.838 | 0 |
| 649393 | Delta aminolevulinate [Measurement] in Urine | LOINC | FALSE |  | 0.836 | 0 |
| 3023942 | Albumin [Mass/volume] in Amniotic fluid | LOINC | TRUE | g/L | 0.836 | 0 |
| 3031053 | Iron [Mass/volume] in Serum or Plasma --5th specimen | LOINC | TRUE | ug/L | 0.833 | 0 |
| 3006772 | Delta aminolevulinate [Mass/volume] in 24 hour Urine | LOINC | TRUE | mg/L | 0.829 | 0 |
| 3000187 | Globulin [Mass/volume] in Pleural fluid | LOINC | TRUE | g/L | 0.828 | 0 |
| 37163386 | Aminolaevulinic acid molar concentration in 24 hr urine | SNOMED | TRUE |  | 0.825 | 0 |
| 40760543 | Extractable nuclear Ab [Presence] in Serum by Immunoblot | LOINC | TRUE |  | 0.824 | 0 |
| 40479187 | Measurement of albumin in pleural fluid specimen | SNOMED | TRUE |  | 0.813 | 0 |
| 3013150 | Protein [Mass/volume] in Peritoneal dialysis fluid --6th specimen | LOINC | TRUE | g/L | 0.813 | 0 |
| 3048789 | Delta aminolevulinate [Moles/volume] in Serum | LOINC | TRUE | umol/L | 0.812 | 0 |
| 37170413 | Prealbumin molar concentration in serum | SNOMED | TRUE |  | 0.810 | 0 |
| 3015201 | Protein [Mass/volume] in Dialysis fluid | LOINC | TRUE | g/L | 0.809 | 1,150 |
| 648729 | TIF1-gamma Ab [Presence] in Serum or Plasma | LOINC | FALSE |  | 0.809 | 0 |
| 36304932 | Beta-2-Microglobulin [Mass/volume] in Peritoneal dialysis fluid | LOINC | TRUE | mg/L | 0.808 | 0 |
| 646529 | TIF1-gamma IgG Ab [Presence] in Serum by Immunoassay | LOINC | FALSE |  | 0.805 | 0 |
| 3005151 | Delta aminolevulinate [Mass/time] in 24 hour Urine | LOINC | TRUE | mg/(24.h) | 0.803 | 1,310 |
| 646881 | TIF1-gamma Ab [Measurement] in Serum | LOINC | FALSE |  | 0.783 | 0 |
| 42528593 | TIF1-gamma Ab [Presence] in Serum by Line blot | LOINC | TRUE |  | 0.764 | 4,730 |
| 1091380 | TIF1-gamma Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.760 | 0 |
| 42529123 | TIF1-gamma IgG Ab [Presence] in Serum by Line blot | LOINC | TRUE |  | 0.756 | 0 |
| 36032110 | Interferon beta IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.756 | 0 |
| 42868445 | Human upstream binding factor IgG Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.746 | 0 |
| 36031500 | TIF1-gamma Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.745 | 2,710 |
| 3037738 | Interferon beta Ab [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.743 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 850 | as-alb | g/l | g/l | 1254 | 910 | 74% | name+unit+values | 1.2 | [4, 5.8, 7.2, 9.5, 13, 16, 18, 21, 23.8] |  | N[105] | As-Albumiini | Ascitic fluid |  | Albumin [Mass/volume] in Peritoneal fluid |
| 851 | as-alb | mg/l | mg/l | 28 | 18 | 2% | name+unit | 0 |  |  |  | As-Albumiini | Ascitic fluid |  | Albumin [Mass/volume] in Peritoneal fluid |
| 852 | as-alb |  |  | 414 | 359 | 24% | name | 90.34 |  |  | N[48] | As-Albumiini | Ascitic fluid |  | Albumin [Mass/volume] in Peritoneal fluid |
| 853 | cu-alb |  |  | 6833 | 3459 | 48% | name | 100 |  | AF[0,20] AM[0,19.8] | N[215];A[7] | cU-Albumiini | Collected urine |  | Albumin [Mass/volume] in Urine |
| 854 | du-alb | mg | mg/24h | 1272 | 650 | 70% | name+unit+values | 0 | [7, 10, 17, 35, 59, 108, 185, 416, 1311] | AF[0,29.47] AM[0,29.13] | N[62];A[686];H[43];HH[18] | dU-Albumiini | 24-hour urine |  | Albumin [Mass/time] in 24 hour Urine |
| 855 | du-alb |  | mg/24h | 493 | 363 | 27% | name+unit+values | 84.18 | [9, 17, 44, 87, 133, 248, 369, 652, 1303] | AF[0,29.89] AM[0,29.82] | N[40];A[45];H[16] | dU-Albumiini | 24-hour urine |  | Albumin [Mass/time] in 24 hour Urine |
| 856 | du-alb | mg/24h | mg/24h | 65 | 55 | 4% | name+unit | 0 |  |  | A[6];H[20] | dU-Albumiini | 24-hour urine |  | Albumin [Mass/time] in 24 hour Urine |
| 857 | enaab |  |  | 44 | 34 | 100% | name | 100 |  |  |  |  |  |  | Extractable nuclear antigen antibodies [Presence] in Serum |
| 858 | kissa | u/ml | u/ml | 151 | 147 | 18% | name+unit+values | 0.66 | [0.41, 0.77, 1.3, 1.6, 2.2, 3.9, 6.5, 9.5, 20] |  | A[139] |  |  |  | Cat dander IgE Ab [Units/volume] in Serum |
| 859 | kissa |  |  | 638 | 608 | 77% | name+values | 77.27 | [0.16, 0.44, 0.8, 1.2, 2.1, 3, 4.8, 6.8, 15] | AF[0,0.35] AM[,0.35] | N[11];A[135] |  |  |  | Cat dander IgE Ab [Units/volume] in Serum |
| 860 | meta | % | % | 1219 | 376 | 93% | name+unit+values | 0 | [0, 0, 0, 0, 0, 0, 0, 1, 2] |  | A[309] |  |  |  | Methemoglobin/Hemoglobin.total in Blood |
| 861 | metam | % | % | 4666 | 1698 | 100% | name+unit+values | 0 | [0, 0, 0, 0, 0, 0, 1, 1, 3] | AF[,0] AM[,0] MF[,0] | N[6];A[1728] |  |  |  | Methemoglobin/Hemoglobin.total in Blood |
| 862 | nu-alb | ug/min | ug/min | 1957 | 1277 | 52% | name+unit+values | 0 | [2, 3, 6, 10, 17, 28, 51, 96, 217] | AF[0,20] AM[0,20] | N[41];A[735];H[168] |  | Night (morning) urine |  | Albumin [Mass/time] in Urine collected for unspecified duration |
| 863 | nu-alb |  |  | 1810 | 1224 | 48% | name | 100 |  | AF[0,20] AM[0,20] | N[57] |  | Night (morning) urine |  | Albumin [Mass/time] in Urine collected for unspecified duration |
| 864 | nu-dala | umol/l | umol/l | 31 | 29 | 100% | name+unit | 0 |  |  |  | nU-Delta-aminolevulinaatti, yövirtsasta (aamuvirtsasta) | Night (morning) urine |  | Aminolevulinate [Moles/volume] in Urine |
| 865 | p-alb | g/l | g/l | 978643 | 190356 | 97% | name+unit+values | 0.01 | [25, 29, 32, 34, 36, 37, 38, 39.7, 41] | AF[35.26,45.39] AM[35.12,45.24] MF[36.51,49.86] MM[36.7,50.21] | N[155134];A[336626];L[114110];LL[17];H[3886] | P -Albumiini | Plasma |  | Albumin [Mass/volume] in Plasma |
| 866 | p-alb |  |  | 27050 | 11631 | 3% | name | 100 |  | AF[35.4,45.45] AM[35.22,45.26] MM[35.75,49.5] | N[87];A[11048];L[10] | P -Albumiini | Plasma |  | Albumin [Mass/volume] in Plasma |
| 867 | p-fakb | g/l | g/l | 120 | 114 | 77% | name+unit+values | 0 | [0.14, 0.16, 0.18, 0.2, 0.21, 0.21, 0.23, 0.26, 0.3] |  |  | P -Faktori B | Plasma |  | Complement factor B [Mass/volume] in Serum or Plasma |
| 868 | p-fakb |  |  | 35 | 31 | 23% | name | 28.57 |  |  | N[8] | P -Faktori B | Plasma |  | Complement factor B [Mass/volume] in Serum or Plasma |
| 869 | pd-alb | mg/l | mg/l | 81 | 12 | 100% | name+unit | 0 |  |  |  | Pd-Albumiini | Peritoneal dialysis fluid |  | Albumin [Mass/volume] in Peritoneal dialysis fluid |
| 870 | pf-alb | g/l | g/l | 449 | 392 | 89% | name+unit+values | 0.89 | [8.1, 10.6, 12.8, 14.8, 17.6, 20.1, 22.3, 24.1, 27] |  |  | Pf-Albumiini | Pleural fluid |  | Albumin [Mass/volume] in Pleural fluid |
| 871 | pf-alb | mg/l | mg/l | 9 | 7 | 2% | name+unit | 0 |  |  |  | Pf-Albumiini | Pleural fluid |  | Albumin [Mass/volume] in Pleural fluid |
| 872 | pf-alb |  |  | 46 | 44 | 9% | name | 100 |  |  |  | Pf-Albumiini | Pleural fluid |  | Albumin [Mass/volume] in Pleural fluid |
| 873 | prealb | g/l | g/l | 2003 | 1727 | 97% | name+unit+values | 0 | [0.11, 0.15, 0.18, 0.2, 0.22, 0.24, 0.26, 0.28, 0.31] | AF[0.1,0.4] AM[0.1,0.4] MF[0.1,0.4] MM[0.1,0.4] | N[1121];A[84];L[103];H[11] |  |  |  | Prealbumin [Mass/volume] in Serum or Plasma |
| 874 | prealb |  |  | 66 | 64 | 3% | name+values | 0 | [0.18, 0.2, 0.21, 0.23, 0.25, 0.26, 0.28, 0.31, 0.33] | AF[0.1,0.4] AM[0.1,0.4] | N[31] |  |  |  | Prealbumin [Mass/volume] in Serum or Plasma |
| 875 | rauta | umol/l | umol/l | 4737 | 2896 | 97% | name+unit+values | 0 | [5.2, 7.4, 9.2, 10.9, 12.5, 14.2, 16.1, 18.6, 22.9] | AF[9,34] AM[9,34] MM[6.33,27.67] | N[3068];A[127];L[1227];H[91] |  |  |  | Iron [Moles/volume] in Serum or Plasma |
| 876 | reuma |  |  | 264 | 255 | 100% | name | 100 |  |  |  |  |  |  | Rheumatoid factor [Units/volume] in Serum |
| 877 | rnpab |  |  | 47 | 37 | 100% | name | 100 |  |  |  |  |  |  | Ribonucleoprotein extractable nuclear antigen Ab [Presence] in Serum |
| 878 | s-alb | g/l | g/l | 27699 | 19421 | 99% | name+unit+values | 0 | [34, 37, 38, 39, 40, 41, 42, 43, 45] | AF[35.59,45.94] AM[35.41,46.4] MF[35.73,47.55] | N[9358];A[1899];L[1954];H[597] | S -Albumiini | Serum |  | Albumin [Mass/volume] in Serum or Plasma |
| 879 | s-alb | mg/g | mg/g | 7 | 7 | 0% | name+unit | 0 |  |  |  | S -Albumiini | Serum |  | Albumin [Mass/volume] in Serum or Plasma |
| 880 | smab |  |  | 47 | 37 | 100% | name | 100 |  |  |  |  |  |  | Smith extractable nuclear antigen Ab [Presence] in Serum |
| 881 | ssaab |  |  | 46 | 36 | 100% | name | 100 |  |  |  |  |  |  | Sjogren syndrome A extractable nuclear antigen Ab [Presence] in Serum |
| 882 | ssbab |  |  | 47 | 37 | 100% | name | 100 |  |  |  |  |  |  | Sjogren syndrome B extractable nuclear antigen Ab [Presence] in Serum |
| 883 | tif1y |  |  | 1433 | 1286 | 100% | name | 100 |  |  | N[26] |  |  |  | Transcription intermediary factor 1 gamma Ab [Presence] in Serum |
| 884 | tpoab | u/ml | u/ml | 9 | 9 | 53% | name+unit | 0 |  |  |  |  |  |  | Thyroperoxidase Ab [Units/volume] in Serum |
| 885 | tpoab |  |  | 8 | 8 | 47% | name | 100 |  |  |  |  |  |  | Thyroperoxidase Ab [Units/volume] in Serum |
| 886 | trpaab |  |  | 5538 | 3825 | 100% | name | 100 |  |  |  |  |  |  | Treponema pallidum Ab [Presence] in Serum |
| 887 | u-alb | mg/l | mg/l | 333366 | 104603 | 65% | name+unit+values | 0.23 | [3.4, 5, 6, 8, 12, 19.7, 36.6, 84, 276] | AF[0,24.07] AM[0,24.12] MF[0,24.61] MM[0,24.81] | N[46372];A[50064];H[38978] | U -Albumiini | Urine |  | Albumin [Mass/volume] in Urine |
| 888 | u-alb |  |  | 178361 | 80898 | 35% | name | 100 |  | AF[0,24.46] AM[0,24.42] MF[0,24.97] MM[0,24.9] | N[41951];A[572];AA[11];H[25] | U -Albumiini | Urine |  | Albumin [Mass/volume] in Urine |

