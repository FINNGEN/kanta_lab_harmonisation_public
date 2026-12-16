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
Here is group 94.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3020229 | Cytomegalovirus DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 1.000 | 15,780 |
| 3008733 | Herpes simplex virus DNA [Presence] in Cerebral spinal fluid by NAA with probe detection | LOINC | TRUE |  | 1.000 | 8,210 |
| 3007543 | Herpes simplex virus DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 1.000 | 6,550 |
| 3044254 | Respiratory syncytial virus RNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 1.000 | 666,060 |
| 3016894 | Varicella zoster virus DNA [Presence] in Cerebral spinal fluid by NAA with probe detection | LOINC | TRUE |  | 1.000 | 6,000 |
| 3012202 | Varicella zoster virus DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 1.000 | 16,430 |
| 3023671 | Herpes simplex virus 1 DNA [Presence] in Cerebral spinal fluid by NAA with probe detection | LOINC | TRUE |  | 0.989 | 12,870 |
| 3033564 | Herpes simplex virus 2 DNA [Presence] in Cerebral spinal fluid by NAA with probe detection | LOINC | TRUE |  | 0.986 | 12,340 |
| 3035069 | Herpes simplex virus 1 DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.986 | 174,160 |
| 3005156 | Respiratory syncytial virus A RNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.984 | 59,790 |
| 3032995 | BK virus DNA [#/volume] (viral load) in Cerebral spinal fluid by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.983 | 0 |
| 3032492 | JC virus DNA [#/volume] (viral load) in Cerebral spinal fluid by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.980 | 2,990 |
| 3022058 | Hepatitis B virus DNA [Presence] in Serum or Plasma by NAA with probe detection | LOINC | TRUE |  | 0.979 | 18,100 |
| 3021125 | Hepatitis C virus RNA [Presence] in Serum or Plasma by NAA with probe detection | LOINC | TRUE |  | 0.979 | 723,080 |
| 21493354 | Varicella zoster virus DNA [Presence] in Cerebral spinal fluid by NAA with non-probe detection | LOINC | TRUE |  | 0.976 | 8,850 |
| 3003752 | BK virus DNA [Units/volume] (viral load) in Urine by NAA with probe detection | LOINC | TRUE | 10*3.[iU]/L | 0.976 | 3,270 |
| 3034629 | BK virus DNA [#/volume] (viral load) in Urine by NAA with probe detection | LOINC | TRUE | 10*6/L | 0.976 | 23,960 |
| 3033230 | Cytomegalovirus DNA [#/volume] (viral load) in Specimen by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.976 | 237,200 |
| 3032390 | JC virus DNA [#/volume] (viral load) in Urine by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.975 | 0 |
| 3050099 | BK virus DNA [#/volume] (viral load) in Specimen by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.974 | 42,540 |
| 648911 | Epstein Barr virus DNA [Units/volume] (viral load) in Specimen by NAA with probe detection | LOINC | FALSE |  | 0.974 | 0 |
| 3002781 | Herpes simplex virus 1+2 DNA [Presence] in Cerebral spinal fluid by NAA with probe detection | LOINC | TRUE |  | 0.974 | 4,340 |
| 3030558 | Cytomegalovirus DNA [Units/volume] (viral load) in Specimen by NAA with probe detection | LOINC | TRUE | 10*3.[iU]/L | 0.972 | 34,700 |
| 3030394 | Hepatitis B virus DNA [#/volume] (viral load) in Specimen by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.972 | 1,440 |
| 3019978 | Herpes simplex virus 2 DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.972 | 174,040 |
| 36659945 | Varicella zoster virus DNA [Presence] in Specimen by NAA with non-probe detection | LOINC | TRUE |  | 0.972 | 0 |
| 3000453 | Epstein Barr virus DNA [#/volume] (viral load) in Specimen by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.971 | 365,840 |
| 648689 | Respiratory syncytial virus RNA [Presence] in Specimen by NAA with non-probe detection | LOINC | FALSE |  | 0.970 | 0 |
| 3028369 | Herpes simplex virus 1+2 DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.967 | 52,990 |
| 37020813 | Herpes simplex virus DNA [Presence] in Genital specimen by NAA with probe detection | LOINC | TRUE |  | 0.966 | 0 |
| 37021152 | Respiratory syncytial virus RNA [Presence] in Respiratory system specimen by NAA with probe detection | LOINC | TRUE |  | 0.966 | 1,529,540 |
| 3000108 | Respiratory syncytial virus B RNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.963 | 59,780 |
| 1091042 | Respiratory syncytial virus RNA [Presence] in Bronchial specimen by NAA with probe detection | LOINC | TRUE |  | 0.962 | 0 |
| 36203323 | Respiratory syncytial virus RNA [Presence] in Upper respiratory specimen by NAA with probe detection | LOINC | TRUE |  | 0.962 | 263,600 |
| 3016770 | Hepatitis C virus RNA [#/volume] (viral load) in Serum or Plasma by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.962 | 63,740 |
| 3008075 | Hepatitis C virus RNA [Presence] in Blood by NAA with probe detection | LOINC | TRUE |  | 0.961 | 765,570 |
| 3027346 | Hepatitis B virus DNA [#/volume] (viral load) in Serum or Plasma by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.960 | 131,840 |
| 36660681 | Herpes simplex virus 1 DNA [Presence] in Specimen by NAA with non-probe detection | LOINC | TRUE |  | 0.960 | 0 |
| 37020750 | Herpes simplex virus 1 DNA [Presence] in Genital specimen by NAA with probe detection | LOINC | TRUE |  | 0.959 | 4,590 |
| 3003955 | Hepatitis B virus DNA [Presence] in Blood by NAA with probe detection | LOINC | TRUE |  | 0.959 | 47,380 |
| 649109 | Epstein Barr virus DNA [log units/volume] (viral load) in Specimen by NAA with probe detection | LOINC | FALSE |  | 0.957 | 0 |
| 21493356 | Herpes simplex virus 1 DNA [Presence] in Cerebral spinal fluid by NAA with non-probe detection | LOINC | TRUE |  | 0.957 | 8,850 |
| 1176171 | Respiratory syncytial virus RNA [Presence] in Lower respiratory specimen by NAA with probe detection | LOINC | TRUE |  | 0.957 | 0 |
| 3032567 | Hepatitis B virus DNA [Units/volume] (viral load) in Serum or Plasma by NAA with probe detection | LOINC | TRUE | 10*3.[iU]/L | 0.957 | 944,520 |
| 3018447 | Hepatitis C virus RNA [Units/volume] (viral load) in Serum or Plasma by NAA with probe detection | LOINC | TRUE | 10*6.[iU]/L | 0.955 | 2,322,600 |
| 3965036 | BK virus DNA [Log #/volume] (viral load) in Cerebral spinal fluid by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.954 | 0 |
| 37020352 | Herpes simplex virus 2 DNA [Presence] in Genital specimen by NAA with probe detection | LOINC | TRUE |  | 0.952 | 4,590 |
| 3965836 | BK virus DNA [Units/volume] (viral load) in Blood by NAA with probe detection | LOINC | TRUE | 10*3.[iU]/L | 0.952 | 0 |
| 21493357 | Herpes simplex virus 2 DNA [Presence] in Cerebral spinal fluid by NAA with non-probe detection | LOINC | TRUE |  | 0.952 | 8,850 |
| 3000504 | BK virus DNA [Units/volume] (viral load) in Serum or Plasma by NAA with probe detection | LOINC | TRUE | 10*3.[iU]/L | 0.952 | 19,980 |
| 1469726 | Herpes virus 7 DNA [Presence] in Cerebral spinal fluid by NAA with probe detection | LOINC | TRUE |  | 0.952 | 0 |
| 3043849 | Epstein Barr virus DNA [Units/volume] (viral load) in Serum or Plasma by NAA with probe detection | LOINC | TRUE | 10*3.[iU]/L | 0.952 | 6,480 |
| 36660536 | Herpes simplex virus 2 DNA [Presence] in Specimen by NAA with non-probe detection | LOINC | TRUE |  | 0.951 | 0 |
| 3966736 | BK virus DNA [Units/volume] (viral load) in Cerebral spinal fluid by NAA with probe detection | LOINC | TRUE | 10*3.[iU]/L | 0.951 | 0 |
| 36031666 | Cytomegalovirus DNA [log units/volume] (viral load) in Specimen by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.950 | 15,560 |
| 3033445 | BK virus DNA [#/volume] (viral load) in Serum or Plasma by NAA with probe detection | LOINC | TRUE | 10*6/L | 0.950 | 104,940 |
| 648284 | BK virus DNA [log units/volume] (viral load) in Urine by NAA with probe detection | LOINC | FALSE |  | 0.949 | 0 |
| 3033278 | JC virus DNA [#/volume] (viral load) in Blood by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.949 | 0 |
| 3046896 | Herpes virus 6 DNA [Presence] in Cerebral spinal fluid by NAA with probe detection | LOINC | TRUE |  | 0.949 | 1,200 |
| 3032185 | JC virus DNA [#/volume] (viral load) in Serum or Plasma by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.948 | 0 |
| 40765218 | Herpes virus 6A DNA [Presence] in Cerebral spinal fluid by NAA with probe detection | LOINC | TRUE |  | 0.948 | 0 |
| 3965617 | Respiratory syncytial virus A RNA [Presence] in Respiratory system specimen by NAA with probe detection | LOINC | TRUE |  | 0.948 | 0 |
| 1761340 | JC virus DNA [Log #/volume] (viral load) in Cerebral spinal fluid by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.948 | 0 |
| 3050079 | Epstein Barr virus DNA [#/volume] (viral load) in Serum or Plasma by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.947 | 86,920 |
| 43055120 | Cytomegalovirus DNA [Units/volume] (viral load) in Serum or Plasma by NAA with probe detection | LOINC | TRUE | 10*3.[iU]/L | 0.946 | 141,110 |
| 3029226 | BK virus DNA [#/volume] (viral load) in Blood by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.946 | 39,480 |
| 3000384 | Varicella zoster virus DNA [Presence] in Serum by NAA with probe detection | LOINC | TRUE |  | 0.946 | 1,190 |
| 1091048 | Respiratory syncytial virus A RNA [Presence] in Bronchial specimen by NAA with probe detection | LOINC | TRUE |  | 0.944 | 0 |
| 1175766 | BK virus DNA [Log #/volume] (viral load) in Urine by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.943 | 3,410 |
| 3037329 | Epstein Barr virus DNA [#/volume] (viral load) in Blood by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.943 | 101,270 |
| 3050637 | Epstein Barr virus DNA [Log #/volume] (viral load) in Specimen by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.943 | 24,690 |
| 3048505 | Hepatitis B virus DNA [log units/volume] (viral load) in Serum or Plasma by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.943 | 150,150 |
| 1001833 | Epstein Barr virus DNA [Units/volume] (viral load) in Blood by NAA with probe detection | LOINC | TRUE | 10*3.[iU]/L | 0.943 | 0 |
| 1091630 | Varicella zoster virus DNA [Presence] in Genital specimen by NAA with probe detection | LOINC | TRUE |  | 0.942 | 0 |
| 3965572 | JC virus DNA [Units/volume] (viral load) in Urine by NAA with probe detection | LOINC | TRUE | 10*3.[iU]/L | 0.941 | 0 |
| 3012381 | Cytomegalovirus DNA [#/volume] (viral load) in Serum or Plasma by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.941 | 114,420 |
| 1761690 | JC virus DNA [Log #/volume] (viral load) in Urine by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.941 | 0 |
| 3033070 | Hepatitis B virus DNA [Log #/volume] (viral load) in Specimen by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.941 | 0 |
| 40765219 | Herpes virus 6B DNA [Presence] in Cerebral spinal fluid by NAA with probe detection | LOINC | TRUE |  | 0.940 | 0 |
| 1761722 | Cytomegalovirus DNA [Units/volume] (viral load) in Blood by NAA with probe detection | LOINC | TRUE | 10*3.[iU]/L | 0.940 | 10,980 |
| 3006559 | Hepatitis B virus DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.940 | 0 |
| 3046422 | BK virus DNA [Log #/volume] (viral load) in Specimen by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.940 | 23,210 |
| 3029173 | BK virus DNA [Presence] in Urine by NAA with probe detection | LOINC | TRUE |  | 0.940 | 2,300 |
| 3034868 | Hepatitis C virus RNA [log units/volume] (viral load) in Serum or Plasma by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.939 | 931,260 |
| 3015451 | Hepatitis C virus RNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.939 | 20,130 |
| 1091275 | Cytomegalovirus DNA [Presence] in Genital specimen by NAA with probe detection | LOINC | TRUE |  | 0.939 | 0 |
| 3038616 | Cytomegalovirus DNA [Log #/volume] (viral load) in Specimen by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.938 | 69,890 |
| 43534011 | Herpes simplex virus DNA [Identifier] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.937 | 0 |
| 3029830 | JC virus DNA [Units/volume] (viral load) in Cerebral spinal fluid by NAA with probe detection | LOINC | TRUE | 10*3.[arb'U]/L | 0.937 | 0 |
| 36304546 | Varicella zoster virus DNA [Presence] in Body fluid by NAA with probe detection | LOINC | TRUE |  | 0.935 | 0 |
| 3966373 | JC virus DNA [Units/volume] (viral load) in Plasma by NAA with probe detection | LOINC | TRUE | 10*3.[iU]/L | 0.935 | 0 |
| 649459 | Epstein Barr virus DNA [log units/volume] (viral load) in Serum or Plasma by NAA with probe detection | LOINC | FALSE |  | 0.935 | 0 |
| 36204206 | Varicella zoster virus strain DNA [Type] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.934 | 0 |
| 37020966 | Varicella zoster virus DNA [Presence] in Upper respiratory specimen by NAA with probe detection | LOINC | TRUE |  | 0.934 | 0 |
| 3005197 | Varicella zoster virus DNA [Presence] in Blood by NAA with probe detection | LOINC | TRUE |  | 0.934 | 2,340 |
| 3965054 | Varicella zoster virus DNA [Presence] in Respiratory system specimen by NAA with probe detection | LOINC | TRUE |  | 0.934 | 0 |
| 3033240 | Hepatitis B virus DNA [Units/volume] (viral load) in Specimen by NAA with probe detection | LOINC | TRUE | 10*3.[iU]/L | 0.933 | 81,480 |
| 3024974 | Cytomegalovirus DNA [#/volume] (viral load) in Blood by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.933 | 380,060 |
| 3036104 | Varicella zoster virus DNA [Presence] in Tissue by NAA with probe detection | LOINC | TRUE |  | 0.933 | 12,900 |
| 36305298 | Varicella zoster virus DNA [Presence] in Aspirate by NAA with probe detection | LOINC | TRUE |  | 0.933 | 0 |
| 3049396 | BK virus DNA [Presence] in Cerebral spinal fluid by NAA with probe detection | LOINC | TRUE |  | 0.933 | 0 |
| 3036431 | JC virus DNA [Presence] in Urine by NAA with probe detection | LOINC | TRUE |  | 0.932 | 0 |
| 3032264 | BK virus DNA [Units/volume] (viral load) in Specimen by NAA with probe detection | LOINC | TRUE | 10*3.[arb'U]/L | 0.931 | 50,300 |
| 3043717 | JC virus DNA [Presence] in Cerebral spinal fluid by NAA with probe detection | LOINC | TRUE |  | 0.930 | 1,800 |
| 3049680 | Hepatitis C virus RNA [Log #/volume] (viral load) in Serum or Plasma by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.930 | 51,110 |
| 3014258 | Epstein Barr virus DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.930 | 9,650 |
| 3029536 | Hepatitis C virus RNA [Units/volume] (viral load) in Specimen by NAA with probe detection | LOINC | TRUE | 10*3.[iU]/L | 0.929 | 11,770 |
| 3965270 | JC virus DNA [log units/volume] (viral load) in Cerebral spinal fluid by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.929 | 0 |
| 3032193 | JC virus DNA [#/volume] (viral load) in Tissue by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.929 | 0 |
| 3046542 | Hepatitis B virus DNA [Log #/volume] (viral load) in Serum or Plasma by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.928 | 17,980 |
| 3029019 | Hepatitis C virus RNA [#/volume] (viral load) in Specimen by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.928 | 0 |
| 3031321 | Epstein Barr virus DNA [#/volume] (viral load) in Tissue by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.928 | 0 |
| 1259474 | Hepatitis B virus RNA [#/volume] (viral load) in Serum or Plasma by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.927 | 0 |
| 646149 | BK virus DNA [log units/volume] (viral load) in Serum or Plasma by NAA with probe detection | LOINC | FALSE |  | 0.927 | 0 |
| 3021884 | Cytomegalovirus DNA [Presence] in Blood by NAA with probe detection | LOINC | TRUE |  | 0.927 | 97,540 |
| 3006735 | Hepatitis A virus RNA [Presence] in Serum by NAA with probe detection | LOINC | TRUE |  | 0.927 | 0 |
| 3022900 | Hepatitis B virus polymerase DNA [Presence] in Blood by NAA with probe detection | LOINC | TRUE |  | 0.927 | 0 |
| 3032460 | BK virus DNA [#/volume] (viral load) in Tissue by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.925 | 0 |
| 1761893 | Epstein Barr virus DNA [Log #/volume] (viral load) in Serum or Plasma by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.924 | 0 |
| 1001594 | Epstein Barr virus DNA [log units/volume] (viral load) in Blood by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.924 | 0 |
| 3023434 | Cytomegalovirus DNA [Presence] in Tissue by NAA with probe detection | LOINC | TRUE |  | 0.924 | 0 |
| 43055121 | Cytomegalovirus DNA [log units/volume] (viral load) in Serum or Plasma by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.924 | 59,880 |
| 1092059 | BK virus DNA [#/volume] in Specimen | LOINC | TRUE | 10*3/L | 0.924 | 0 |
| 3965327 | JC virus DNA [log units/volume] (viral load) in Urine by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.922 | 0 |
| 3029039 | Cytomegalovirus DNA [#/volume] (viral load) in Tissue by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.922 | 0 |
| 3042659 | BK virus DNA [Log #/volume] (viral load) in Serum or Plasma by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.920 | 25,120 |
| 3050332 | BK virus DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.920 | 31,780 |
| 1761741 | JC virus DNA [Log #/volume] (viral load) in Serum or Plasma by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.920 | 0 |
| 3031287 | JC virus DNA [#/volume] (viral load) in Specimen by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.920 | 0 |
| 3032976 | Hepatitis B virus DNA [Units/volume] (viral load) in Tissue by NAA with probe detection | LOINC | TRUE | 10*3.[iU]/L | 0.919 | 0 |
| 3028952 | Hepatitis C virus RNA [#/volume] (viral load) in Tissue by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.919 | 0 |
| 1092297 | Epstein Barr virus DNA [#/volume] in Specimen by Molecular genetics method | LOINC | TRUE | 10*3/L | 0.919 | 0 |
| 1761344 | Epstein Barr virus DNA [Log #/volume] (viral load) in Blood by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.918 | 0 |
| 3036097 | Cytomegalovirus DNA [Presence] in Bronchial specimen by NAA with probe detection | LOINC | TRUE |  | 0.918 | 3,860 |
| 1761336 | Cytomegalovirus DNA [log units/volume] (viral load) in Blood by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.918 | 0 |
| 1761426 | BK virus DNA [Log #/volume] (viral load) in Blood by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.918 | 0 |
| 36204312 | Varicella zoster virus DNA [Presence] in Amniotic fluid by NAA with probe detection | LOINC | TRUE |  | 0.915 | 0 |
| 3022489 | Cytomegalovirus DNA [Units/volume] (viral load) in Specimen by Probe with signal amplification | LOINC | TRUE | 10*3.[arb'U]/L | 0.915 | 69,910 |
| 3031304 | Hepatitis B virus DNA [#/volume] (viral load) in Tissue by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.915 | 0 |
| 1761458 | Varicella zoster virus DNA [Log #/volume] (viral load) in Cerebral spinal fluid by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.914 | 0 |
| 3052840 | Varicella zoster virus DNA [#/volume] (viral load) in Cerebral spinal fluid by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.914 | 4,880 |
| 3031301 | Hepatitis C virus RNA [Units/volume] (viral load) in Tissue by NAA with probe detection | LOINC | TRUE | 10*3.[iU]/L | 0.913 | 0 |
| 3021488 | Cytomegalovirus DNA [Presence] in Serum or Plasma by NAA with probe detection | LOINC | TRUE |  | 0.912 | 49,050 |
| 3032151 | Hepatitis B virus DNA [log units/volume] (viral load) in Specimen by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.912 | 0 |
| 3000409 | Cytomegalovirus DNA [Presence] in Urine by NAA with probe detection | LOINC | TRUE |  | 0.911 | 3,940 |
| 40757337 | Cytomegalovirus DNA [Log #/volume] (viral load) in Serum or Plasma by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.911 | 22,160 |
| 3032962 | Cytomegalovirus DNA [#/volume] (viral load) in Urine by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.911 | 13,260 |
| 3964883 | Cytomegalovirus DNA [Units/volume] (viral load) in Urine by NAA with probe detection | LOINC | TRUE | 10*3.[iU]/L | 0.910 | 0 |
| 3007514 | Hepatitis B virus DNA [Presence] in Tissue by NAA with probe detection | LOINC | TRUE |  | 0.909 | 0 |
| 3029541 | JC virus DNA [Units/volume] (viral load) in Blood by NAA with probe detection | LOINC | TRUE | 10*3.[arb'U]/L | 0.907 | 0 |
| 3965014 | JC virus DNA [Units/volume] (viral load) in Serum or Plasma by NAA with probe detection | LOINC | TRUE | 10*3.[iU]/L | 0.907 | 0 |
| 3029015 | Hepatitis C virus RNA [log units/volume] (viral load) in Specimen by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.906 | 2,650 |
| 3026949 | Hepatitis B virus DNA [#/volume] (viral load) in Serum by Probe with signal amplification | LOINC | TRUE | 10*9/L | 0.906 | 12,780 |
| 3039401 | Hepatitis C virus RNA [Presence] in Body fluid by NAA with probe detection | LOINC | TRUE |  | 0.906 | 0 |
| 3032770 | Hepatitis B virus DNA [log units/volume] (viral load) in Tissue by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.905 | 0 |
| 3004590 | BK virus DNA [Presence] in Serum or Plasma by NAA with probe detection | LOINC | TRUE |  | 0.904 | 9,540 |
| 3965191 | Cytomegalovirus DNA [Presence] in Respiratory system specimen by NAA with probe detection | LOINC | TRUE |  | 0.903 | 0 |
| 3024429 | Hepatitis C virus RNA [Units/volume] (viral load) in Serum or Plasma by Probe with amplification | LOINC | TRUE | 10*3.[iU]/L | 0.903 | 91,000 |
| 648782 | Epstein Barr virus DNA [Presence] in Serum or Plasma by NAA with probe detection | LOINC | FALSE |  | 0.903 | 0 |
| 3012570 | Epstein Barr virus DNA [Presence] in Blood by NAA with probe detection | LOINC | TRUE |  | 0.902 | 21,310 |
| 3032450 | Hepatitis B virus DNA [Log #/volume] (viral load) in Tissue by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.902 | 0 |
| 3014759 | Hepatitis C virus RNA [#/volume] (viral load) in Serum or Plasma by Probe with signal amplification | LOINC | TRUE | 10*9/L | 0.901 | 17,410 |
| 3002653 | Hepatitis C virus genotype [Identifier] in Serum or Plasma by NAA with probe detection | LOINC | TRUE |  | 0.901 | 656,620 |
| 3030389 | Hepatitis C virus RNA [Log #/volume] (viral load) in Tissue by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.900 | 0 |
| 3033276 | Epstein Barr virus DNA [#/volume] (viral load) in Urine by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.900 | 0 |
| 3050934 | HIV 1+Hepatitis C virus RNA [Presence] in Serum or Plasma by NAA with probe detection | LOINC | TRUE |  | 0.899 | 0 |
| 36303912 | Cytomegalovirus DNA [Presence] in Lower respiratory specimen by NAA with probe detection | LOINC | TRUE |  | 0.898 | 0 |
| 3031933 | Hepatitis C virus RNA [Log #/volume] (viral load) in Specimen by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.898 | 81,780 |
| 3003728 | Hepatitis G virus RNA [Presence] in Serum by NAA with probe detection | LOINC | TRUE |  | 0.897 | 0 |
| 649280 | Hepatitis A virus RNA [Presence] in Blood by NAA with probe detection | LOINC | FALSE |  | 0.896 | 0 |
| 3030378 | Hepatitis B virus precore TAG [Presence] in Serum by NAA with probe detection | LOINC | TRUE |  | 0.895 | 1,600 |
| 3043907 | Cytomegalovirus DNA [#/volume] (viral load) in Cerebral spinal fluid by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.894 | 5,380 |
| 3031336 | Hepatitis C virus RNA [log units/volume] (viral load) in Tissue by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.893 | 0 |
| 3029032 | BK virus DNA [#/volume] (viral load) in Bone marrow by NAA with probe detection | LOINC | TRUE | 10*3/L | 0.893 | 0 |
| 3014918 | Hepatitis C virus RNA [Presence] in Tissue by NAA with probe detection | LOINC | TRUE |  | 0.891 | 0 |
| 3026432 | Hepatitis C virus RNA [Units/volume] (viral load) in Serum or Plasma by Probe with signal amplification | LOINC | TRUE | 10*3.[iU]/L | 0.889 | 120,570 |
| 1092389 | Cytomegalovirus DNA [Presence] in Specimen by Molecular genetics method | LOINC | TRUE |  | 0.888 | 0 |
| 3053003 | Hepatitis C virus genotype [Identifier] in Blood by NAA with probe detection | LOINC | TRUE |  | 0.883 | 3,600 |
| 3030141 | Hepatitis C virus RNA panel (viral load) in Serum or Plasma by NAA with probe detection | LOINC | TRUE |  | 0.882 | 13,080 |
| 43055043 | BK virus subtype in Urine by NAA with probe detection | LOINC | TRUE |  | 0.882 | 0 |
| 3048542 | Hepatitis C virus genotype [Identifier] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.881 | 3,170 |
| 3044784 | Hepatitis B Virus YMDD [Presence] in Serum or Plasma by NAA with probe detection | LOINC | TRUE |  | 0.877 | 1,010 |
| 1176173 | BK virus + JC virus DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.866 | 0 |
| 3037636 | JC virus DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.856 | 4,570 |
| 37021073 | Hepatitis C virus genotype in Serum or Plasma by Sequencing | LOINC | TRUE |  | 0.854 | 455,660 |
| 1091299 | Hepatitis B virus genotype [Identifier] in Serum or Plasma by Sequencing | LOINC | TRUE |  | 0.852 | 0 |
| 3031927 | Hepatitis C virus genotype [Identifier] in Tissue by NAA with probe detection | LOINC | TRUE |  | 0.835 | 0 |
| 43533679 | Hepatitis C virus NS3 gene mutations detected [Identifier] by Genotype method | LOINC | TRUE |  | 0.830 | 4,110 |
| 3034914 | Vaccinia virus DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.829 | 0 |
| 43533680 | Hepatitis C virus NS5 gene mutations detected [Identifier] by Genotype method | LOINC | TRUE |  | 0.829 | 22,240 |
| 3041623 | Adenovirus DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.825 | 722,170 |
| 3035401 | Herpes virus 6 DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.825 | 9,070 |
| 3034305 | Orthopoxvirus DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.824 | 5,790 |
| 1761732 | Parapoxvirus DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.823 | 0 |
| 42528657 | Hepatitis C virus genotype 1 [Type] in Serum or Plasma by NAA with probe detection | LOINC | TRUE |  | 0.823 | 0 |
| 3029511 | Human papilloma virus DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.822 | 170,440 |
| 42528658 | Hepatitis C virus genotype 3 [Presence] in Serum or Plasma by NAA with probe detection | LOINC | TRUE |  | 0.808 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2560 | -bkvnh |  |  | 868 | 211 | 100% | name | 100 |  |  | N[58];A[134] | -BK-virus, nukleiinihappo (kvant) |  |  | BK virus DNA [#/volume] in Specimen by NAA with probe detection |
| 2561 | -cmvnh | iu/ml | iu/ml | 216 | 93 | 7% | name+unit+values | 0 | [41, 62, 96, 150, 236, 528, 1226, 3278, 16580] |  | N[25];A[41] | -Cytomegalovirus, nukleiinihappo (kvant) |  |  | Cytomegalovirus DNA [Units/volume] in Specimen by NAA with probe detection |
| 2562 | -cmvnh | u/ml | u/ml | 290 | 166 | 9% | name+unit+values | 0 | [100, 150, 200, 250, 400, 800, 1500, 3800, 20000] |  | N[8] | -Cytomegalovirus, nukleiinihappo (kvant) |  |  | Cytomegalovirus DNA [Units/volume] in Specimen by NAA with probe detection |
| 2563 | -cmvnh |  |  | 2595 | 1638 | 84% | name | 100 |  |  | N[211];A[64] | -Cytomegalovirus, nukleiinihappo (kvant) |  |  | Cytomegalovirus DNA [#/volume] in Specimen by NAA with probe detection |
| 2564 | -cmvnho |  |  | 1724 | 1417 | 100% | name | 99.59 |  |  | N[18];A[41] | -Cytomegalovirus, nukleiinihappo (kval) |  |  | Cytomegalovirus DNA [Presence] in Specimen by NAA with probe detection |
| 2565 | -ebvnh | u/ml | u/ml | 135 | 79 | 11% | name+unit+values | 2.22 | [50, 100, 100, 200, 400, 850, 2600, 18000, 120000] |  | N[6] | -Epstein-Barrin virus, nukleiinihappo (kvant) |  |  | Epstein Barr virus DNA [Units/volume] in Specimen by NAA with probe detection |
| 2566 | -ebvnh |  |  | 1078 | 798 | 88% | name | 100 |  |  | N[68];A[34] | -Epstein-Barrin virus, nukleiinihappo (kvant) |  |  | Epstein Barr virus DNA [#/volume] in Specimen by NAA with probe detection |
| 2567 | -hbvnh |  |  | 113 | 82 | 100% | name | 100 |  |  | N[37] | -Hepatiitti B -virus, nukleiinihappo (kvant) |  |  | Hepatitis B virus DNA [#/volume] in Specimen by NAA with probe detection |
| 2568 | -hsvnho |  |  | 7973 | 6600 | 100% | name | 100 |  |  | N[1289];A[921] | -Herpes simplex -virus, nukleiinihappo (kval) |  |  | Herpes simplex virus DNA [Presence] in Specimen by NAA with probe detection |
| 2569 | -rsvnho |  |  | 108524 | 58232 | 100% | name | 100 |  |  | N[30459];A[1737] | -RS-virus, nukleiinihappo (kval) |  |  | Respiratory syncytial virus RNA [Presence] in Specimen by NAA with probe detection |
| 2570 | -vzvnho |  |  | 3293 | 2768 | 100% | name | 100 |  |  | N[656];A[260] | -Vesirokkovirus, nukleiinihappo (kval) |  |  | Varicella zoster virus DNA [Presence] in Specimen by NAA with probe detection |
| 2571 | li-bkvnh |  |  | 21 | 19 | 100% | name | 100 |  |  |  | Li-BK-virus, nukleiinihappo (kvant) | Cerebrospinal fluid |  | BK virus DNA [#/volume] in Cerebral spinal fluid by NAA with probe detection |
| 2572 | li-hsvnho |  |  | 3115 | 2775 | 100% | name | 100 |  |  | N[576];A[22] | Li-Herpes simplex -virus, nukleiinihappo (kval) | Cerebrospinal fluid |  | Herpes simplex virus DNA [Presence] in Cerebral spinal fluid by NAA with probe detection |
| 2573 | li-jcvnh |  |  | 120 | 107 | 100% | name | 100 |  |  | N[37] | Li-JC-virus, nukleiinihappo (kvant) | Cerebrospinal fluid |  | JC virus DNA [#/volume] in Cerebral spinal fluid by NAA with probe detection |
| 2574 | li-vzvnho |  |  | 3055 | 2700 | 100% | name | 100 |  |  | N[536];A[33] | Li-Vesirokkovirus, nukleiinihappo (kval) | Cerebrospinal fluid |  | Varicella zoster virus DNA [Presence] in Cerebral spinal fluid by NAA with probe detection |
| 2575 | p-bkvnh | iu/ml | iu/ml | 1022 | 137 | 17% | name+unit+values | 0 | [35, 62, 130, 280, 530, 1200, 3100, 11000, 49000] |  | A[804] | P -BK-virus, nukleiinihappo (kvant) | Plasma |  | BK virus DNA [Units/volume] in Plasma by NAA with probe detection |
| 2576 | p-bkvnh | u/ml | u/ml | 148 | 36 | 2% | name+unit | 0 |  |  |  | P -BK-virus, nukleiinihappo (kvant) | Plasma |  | BK virus DNA [Units/volume] in Plasma by NAA with probe detection |
| 2577 | p-bkvnh |  |  | 4953 | 884 | 81% | name | 100 |  |  | N[1470] | P -BK-virus, nukleiinihappo (kvant) | Plasma |  | BK virus DNA [#/volume] in Plasma by NAA with probe detection |
| 2578 | p-cmvnh | iu/ml | iu/ml | 10470 | 1760 | 16% | name+unit+values | 0.55 | [42, 56, 76, 110, 160, 245, 440, 918, 3100] | AF[,20] AM[,20] | N[195];A[5892];H[39] | P -Cytomegalovirus, nukleiinihappo (kvant) | Plasma |  | Cytomegalovirus DNA [Units/volume] in Plasma by NAA with probe detection |
| 2579 | p-cmvnh | u/ml | u/ml | 1466 | 268 | 2% | name+unit+values | 0 | [100, 150, 200, 250, 400, 600, 900, 1700, 4700] |  |  | P -Cytomegalovirus, nukleiinihappo (kvant) | Plasma |  | Cytomegalovirus DNA [Units/volume] in Plasma by NAA with probe detection |
| 2580 | p-cmvnh |  |  | 52104 | 10294 | 81% | name | 99.91 |  | AF[,20.08] AM[,20.02] | N[9578];A[338] | P -Cytomegalovirus, nukleiinihappo (kvant) | Plasma |  | Cytomegalovirus DNA [#/volume] in Plasma by NAA with probe detection |
| 2581 | p-ebvnh | iu/ml | iu/ml | 1536 | 454 | 6% | name+unit+values | 0 | [43, 59, 81, 120, 200, 330, 640, 1409, 5827] |  | N[21];A[1037] | P -Epstein-Barrin virus, nukleiinihappo (kvant) | Plasma |  | Epstein Barr virus DNA [Units/volume] in Plasma by NAA with probe detection |
| 2582 | p-ebvnh | u/ml | u/ml | 738 | 265 | 3% | name+unit+values | 8.81 | [50, 50, 100, 200, 300, 600, 1700, 5300, 35000] |  |  | P -Epstein-Barrin virus, nukleiinihappo (kvant) | Plasma |  | Epstein Barr virus DNA [Units/volume] in Plasma by NAA with probe detection |
| 2583 | p-ebvnh |  |  | 24349 | 7985 | 90% | name | 100 |  |  | N[5880];A[26] | P -Epstein-Barrin virus, nukleiinihappo (kvant) | Plasma |  | Epstein Barr virus DNA [#/volume] in Plasma by NAA with probe detection |
| 2584 | p-hbvnh |  |  | 111 | 105 | 100% | name | 100 |  |  |  | P -Hepatiitti B -virus, nukleiinihappo (kvant) | Plasma |  | Hepatitis B virus DNA [#/volume] in Plasma by NAA with probe detection |
| 2585 | p-hcvnh | iu/ml | iu/ml | 213 | 154 | 15% | name+unit+values | 0 | [680, 15000, 91000, 210000, 440000, 1000000, 2200000, 4600000, 8300000] |  | A[118] | P -Hepatiitti C -virus, nukleiinihappo (kvant) | Plasma |  | Hepatitis C virus RNA [Units/volume] in Plasma by NAA with probe detection |
| 2586 | p-hcvnh |  |  | 1245 | 967 | 85% | name | 98.15 |  | AF[,12.51] AM[,12.46] | N[319];A[18] | P -Hepatiitti C -virus, nukleiinihappo (kvant) | Plasma |  | Hepatitis C virus RNA [#/volume] in Plasma by NAA with probe detection |
| 2587 | p-jcvnh |  |  | 943 | 140 | 96% | name | 100 |  |  | N[317] | P -JC-virus, nukleiinihappo (kvant) | Plasma |  | JC virus DNA [#/volume] in Plasma by NAA with probe detection |
| 2588 | povnh |  |  | 1238 | 240 | 100% | name | 100 |  |  | A[224] |  |  |  | Polyomavirus DNA [Presence] in Specimen by NAA with probe detection |
| 2589 | s-hbvnh | iu/ml | iu/ml | 150 | 61 | 7% | name+unit | 18 |  |  | N[8];A[69] | S -Hepatiitti B -virus, nukleiinihappo (kvant) | Serum |  | Hepatitis B virus DNA [Units/volume] in Serum by NAA with probe detection |
| 2590 | s-hbvnh |  |  | 2044 | 1246 | 93% | name | 100 |  |  | N[520];A[94] | S -Hepatiitti B -virus, nukleiinihappo (kvant) | Serum |  | Hepatitis B virus DNA [#/volume] in Serum by NAA with probe detection |
| 2591 | s-hbvnho |  |  | 1384 | 1102 | 100% | name | 100 |  |  | N[121];A[12] | S -Hepatiitti B -virus, nukleiinihappo (kval) | Serum |  | Hepatitis B virus DNA [Presence] in Serum by NAA with probe detection |
| 2592 | s-hcvnh | iu/ml | iu/ml | 136 | 109 | 4% | name+unit | 58.82 |  |  | A[9] | S -Hepatiitti C -virus, nukleiinihappo (kvant) | Serum |  | Hepatitis C virus RNA [Units/volume] in Serum by NAA with probe detection |
| 2593 | s-hcvnh |  |  | 2853 | 1827 | 93% | name | 98.88 |  |  | N[187];A[62] | S -Hepatiitti C -virus, nukleiinihappo (kvant) | Serum |  | Hepatitis C virus RNA [#/volume] in Serum by NAA with probe detection |
| 2594 | s-hcvnho |  |  | 5371 | 3556 | 100% | name | 100 |  |  | N[1416];A[617] | S -Hepatiitti C -virus, nukleiinihappo (kval) | Serum |  | Hepatitis C virus RNA [Presence] in Serum by NAA with probe detection |
| 2595 | s-hcvnhty |  |  | 723 | 605 | 100% | name+values | 87.83 | [1, 1, 2, 3, 3, 3, 3, 3, 4] |  | N[29];A[133] | S -Hepatiitti C virus, genotyypin määritys | Serum |  | Hepatitis C virus genotype [Identifier] in Serum by Genotyping |
| 2596 | u-bkvnh | u/ml | u/ml | 194 | 70 | 19% | name+unit+values | 0 | [5100, 8100, 16300, 23300, 36000, 79000, 228000, 540000, 3488000] |  | N[15];A[82] | U -BK-virus, nukleiinihappo (kvant) | Urine |  | BK virus DNA [Units/volume] in Urine by NAA with probe detection |
| 2597 | u-bkvnh |  |  | 797 | 207 | 80% | name | 100 |  |  | N[256];A[15] | U -BK-virus, nukleiinihappo (kvant) | Urine |  | BK virus DNA [#/volume] in Urine by NAA with probe detection |
| 2598 | u-jcvnh |  |  | 898 | 213 | 90% | name | 100 |  |  | N[292] | U -JC-virus, nukleiinihappo (kvant) | Urine |  | JC virus DNA [#/volume] in Urine by NAA with probe detection |

