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
Here is group 51.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3027114 | Cholesterol [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 1.000 | 125,403,880 |
| 3019900 | Cholesterol [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 1.000 | 3,139,390 |
| 3041918 | Cholesterol [Moles/volume] in Pleural fluid | LOINC | TRUE | mmol/L | 1.000 | 14,550 |
| 3013115 | Eosinophils [#/volume] in Blood | LOINC | TRUE | 10*9/L | 1.000 | 255,264,390 |
| 3028615 | Eosinophils [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 1.000 | 153,493,630 |
| 3010457 | Eosinophils/Leukocytes in Blood by Automated count | LOINC | TRUE | % | 1.000 | 169,163,810 |
| 3001893 | Eosinophils/Leukocytes in Pleural fluid | LOINC | TRUE | % | 1.000 | 64,780 |
| 3035611 | Eosinophils/Leukocytes in Synovial fluid | LOINC | TRUE | % | 1.000 | 31,280 |
| 3006504 | Eosinophils/Leukocytes in Blood | LOINC | TRUE | % | 1.000 | 267,035,210 |
| 3022640 | Eosinophils/Leukocytes in Cerebral spinal fluid | LOINC | TRUE | % | 1.000 | 126,470 |
| 3008401 | Mugwort IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 184,260 |
| 40759632 | Porphyrins [Mass/mass] in Stool | LOINC | TRUE | /10*6 | 1.000 | 0 |
| 3039542 | Porphyrins [Moles/time] in 24 hour Urine | LOINC | TRUE | nmol/(24.h) | 1.000 | 0 |
| 3042628 | Porphyrins [Moles/volume] in Urine | LOINC | TRUE | nmol/L | 1.000 | 0 |
| 3011048 | Pyruvate [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 1.000 | 0 |
| 3021614 | Rheumatoid factor [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 3,621,630 |
| 3042552 | Rheumatoid factor [Units/volume] in Pleural fluid | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 0 |
| 3003095 | Rheumatoid factor [Units/volume] in Synovial fluid | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 0 |
| 3009652 | Porphyrins [Mass/volume] in Stool | LOINC | TRUE |  | 0.964 | 0 |
| 3029921 | Porphyrins [Moles/volume] in 24 hour Urine | LOINC | TRUE | nmol/L | 0.964 | 0 |
| 3033827 | Mugwort IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.963 | 0 |
| 3005010 | Porphyrins [Mass/mass] in 24 hour Stool | LOINC | TRUE | /10*6 | 0.955 | 0 |
| 646444 | Mugwort IgE Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.952 | 0 |
| 3043745 | Rheumatoid factor [Presence] in Serum | LOINC | TRUE |  | 0.951 | 580,460 |
| 3015956 | Eosinophils/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.946 | 4,637,190 |
| 3030625 | Rheumatoid factor IgG [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.941 | 37,100 |
| 3009932 | Eosinophils [#/volume] in Blood by Manual count | LOINC | TRUE | 10*9/L | 0.940 | 1,283,810 |
| 3044546 | Porphyrins [Moles/mass] in Stool | LOINC | TRUE | umol/kg | 0.938 | 0 |
| 3033364 | Cholesterol [Mass/volume] in Pleural fluid | LOINC | TRUE | mg/L | 0.936 | 21,530 |
| 3042400 | Pyruvate [Moles/volume] in Venous blood | LOINC | TRUE | mmol/L | 0.935 | 0 |
| 3014521 | Porphyrins [Mass/time] in 24 hour Urine | LOINC | TRUE | ug/(24.h) | 0.932 | 5,080 |
| 3022632 | Rheumatoid factor IgM [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.931 | 53,760 |
| 3040192 | Pyruvate [Moles/volume] in Arterial blood | LOINC | TRUE | mmol/L | 0.929 | 0 |
| 3013797 | California Mugwort IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.927 | 0 |
| 3025602 | Rheumatoid factor [Units/volume] in Synovial fluid by Nephelometry | LOINC | TRUE | 10*3.[iU]/L | 0.924 | 0 |
| 3015688 | Rheumatoid factor [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[iU]/L | 0.924 | 38,810 |
| 3008945 | Porphyrins [Mass/volume] in Urine | LOINC | TRUE | ug/L | 0.923 | 0 |
| 3008254 | Cholesterol esters [Mass/volume] in Serum or Plasma | LOINC | TRUE |  | 0.923 | 0 |
| 40758961 | Cholesterol esters [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.922 | 0 |
| 40765940 | Mugwort IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.920 | 0 |
| 3040902 | Mugwort IgE Ab/IgE total in Serum | LOINC | TRUE | % | 0.919 | 0 |
| 3024763 | Rheumatoid factor [Units/volume] in Serum by Nephelometry | LOINC | TRUE | 10*3.[iU]/L | 0.918 | 199,410 |
| 1091917 | Rheumatoid factor [Units/volume] in Specimen | LOINC | TRUE | 10*3.[iU]/L | 0.918 | 0 |
| 3022912 | Hexacarboxylporphyrin [Moles/time] in 24 hour Urine | LOINC | TRUE | umol/(24.h) | 0.917 | 0 |
| 3008212 | Porphyrins [Units/volume] in Urine | LOINC | TRUE |  | 0.915 | 0 |
| 3003589 | Porphyrins [Moles/time] in 24 hour Stool | LOINC | TRUE | umol/(24.h) | 0.915 | 0 |
| 3006373 | Porphyrins [Mass/time] in 24 hour Stool | LOINC | TRUE | ug/(24.h) | 0.914 | 0 |
| 43055372 | Eosinophils/Leukocytes [Pure number fraction] in Blood by Automated count | LOINC | TRUE |  | 0.913 | 1,670 |
| 40759446 | Mugwort IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.913 | 0 |
| 3045529 | Hexacarboxylporphyrins [Mass/mass] in Stool | LOINC | TRUE | /10*6 | 0.912 | 0 |
| 3023800 | Rheumatoid factor [Units/volume] in Body fluid | LOINC | TRUE | 10*3.[iU]/L | 0.912 | 3,200 |
| 3035910 | Uroporphyrin [Moles/time] in 24 hour Urine | LOINC | TRUE | nmol/(24.h) | 0.912 | 0 |
| 3001308 | Cholesterol in LDL [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.908 | 3,110,520 |
| 3007070 | Cholesterol in HDL [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.908 | 120,196,300 |
| 40768471 | Mugwort native (nArt v) 3 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.908 | 0 |
| 3044929 | Cholesterol.in chylomicrons [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.908 | 0 |
| 1001934 | Hexacarboxylporphyrin III [Moles/time] in 24 hour Urine | LOINC | TRUE | nmol/(24.h) | 0.907 | 0 |
| 3036483 | Protoporphyrin [Moles/time] in 24 hour Urine | LOINC | TRUE | umol/(24.h) | 0.906 | 0 |
| 3023602 | Cholesterol in HDL [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.905 | 3,073,020 |
| 3006203 | Pentacarboxylporphyrins [Moles/time] in 24 hour Urine | LOINC | TRUE | umol/(24.h) | 0.905 | 0 |
| 3038413 | Eosinophils/Leukocytes in Peritoneal dialysis fluid by Manual count | LOINC | TRUE | % | 0.904 | 20,480 |
| 3016447 | Pyruvate [Mass/volume] in Blood | LOINC | TRUE | mg/L | 0.903 | 49,610 |
| 1616619 | Hexacarboxylporphyrins [Moles/volume] in Urine | LOINC | TRUE | nmol/L | 0.903 | 0 |
| 44787075 | Cholestanol [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.902 | 0 |
| 40759674 | Porphyrins [Mass/time] in 72 hour Stool | LOINC | TRUE | ug/(24.h) | 0.902 | 0 |
| 3015768 | Cholestanol [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.900 | 1,080 |
| 3030930 | Rheumatoid factor IgA [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.900 | 43,860 |
| 3028437 | Cholesterol in LDL [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.900 | 124,476,490 |
| 40757504 | Cholesterol.non-esterified [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.898 | 0 |
| 3013888 | Pyruvate [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.897 | 8,180 |
| 3019298 | Eosinophils/Leukocytes in Peritoneal fluid | LOINC | TRUE | % | 0.896 | 89,410 |
| 3044324 | Pentacarboxylporphyrins [Mass/mass] in Stool | LOINC | TRUE | /10*6 | 0.896 | 0 |
| 40762025 | Protoporphyrin [Mass/mass] in Stool | LOINC | TRUE | /10*6 | 0.896 | 0 |
| 3013643 | Uroporphyrin [Moles/volume] in Urine | LOINC | TRUE | nmol/L | 0.895 | 0 |
| 3011918 | Hexacarboxylporphyrin [Mass/volume] in Stool | LOINC | TRUE | ug/L | 0.895 | 0 |
| 3022487 | Cholesterol in VLDL [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.894 | 28,650 |
| 3016102 | Rheumatoid factor IgM [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[iU]/L | 0.893 | 58,790 |
| 44817191 | Cholesterol sulfate [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.893 | 0 |
| 3032084 | Eosinophils [#/volume] in Body fluid | LOINC | TRUE | 10*9/L | 0.892 | 1,335,220 |
| 40766188 | Mugwort native (nArt v) 1 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.892 | 0 |
| 21491001 | Cholesterol [Moles/volume] in Pericardial fluid | LOINC | TRUE | mmol/L | 0.891 | 0 |
| 3049873 | Cholesterol [Mass/volume] in Serum or Plasma ultracentrifugate | LOINC | TRUE | mg/L | 0.890 | 0 |
| 3030326 | Porphyrins [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.888 | 1,360 |
| 3015548 | Cholesterol [Moles/volume] in Specimen | LOINC | TRUE | mmol/L | 0.888 | 17,040 |
| 3032917 | Immature eosinophils [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.887 | 0 |
| 645821 | Cholesterol [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.887 | 0 |
| 40760089 | Porphyrins [Mass/volume] in 24 hour Urine | LOINC | TRUE | ug/L | 0.887 | 0 |
| 40760503 | Eosinophils/Leukocytes in Synovial fluid by Manual count | LOINC | TRUE | % | 0.886 | 22,680 |
| 3018948 | Eosinophils/Leukocytes in Cerebral spinal fluid by Manual count | LOINC | TRUE | % | 0.886 | 53,180 |
| 3010034 | Eosinophils/Leukocytes in Pleural fluid by Manual count | LOINC | TRUE | % | 0.885 | 34,500 |
| 3028195 | Cholesterol.non-esterified [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.885 | 0 |
| 3021453 | Eosinophils/Leukocytes in Body fluid | LOINC | TRUE | % | 0.885 | 1,803,510 |
| 3044333 | Pentacarboxylporphyrins [Moles/volume] in Urine | LOINC | TRUE | nmol/L | 0.884 | 0 |
| 43055367 | Eosinophils/Leukocytes [Pure number fraction] in Blood by Manual count | LOINC | TRUE |  | 0.883 | 2,520 |
| 40757502 | Cholesterol [Moles/volume] in Peritoneal fluid | LOINC | TRUE | mmol/L | 0.883 | 0 |
| 3026177 | Porphyrins [Presence] in Body fluid | LOINC | TRUE |  | 0.881 | 0 |
| 645572 | Rheumatoid factor [Measurement] in Synovial fluid | LOINC | FALSE |  | 0.874 | 0 |
| 44786798 | Granulocytes/Leukocytes in Peritoneal dialysis fluid | LOINC | TRUE | % | 0.873 | 0 |
| 44787047 | Eosinophils [#/volume] in Cord blood | LOINC | TRUE | 10*9/L | 0.871 | 0 |
| 3002272 | Eosinophils/Leukocytes in Specimen | LOINC | TRUE | % | 0.870 | 1,650 |
| 3011492 | Wormwood IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.870 | 26,820 |
| 3041537 | Cholesterol [Moles/volume] in Synovial fluid | LOINC | TRUE | mmol/L | 0.869 | 0 |
| 3022231 | Eosinophils/Leukocytes in Body fluid by Manual count | LOINC | TRUE | % | 0.866 | 80,500 |
| 3013429 | Basophils [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 0.866 | 140,363,950 |
| 3012844 | Porphyrins [Presence] in Urine | LOINC | TRUE |  | 0.863 | 1,130 |
| 3022120 | Rheumatoid factor [Presence] in Body fluid | LOINC | TRUE |  | 0.863 | 0 |
| 3020829 | Basophils/Leukocytes in Cerebral spinal fluid | LOINC | TRUE | % | 0.862 | 88,090 |
| 3021940 | Eosinophils/Leukocytes in Sputum | LOINC | TRUE | % | 0.861 | 36,630 |
| 3043107 | Immature eosinophils [#/volume] in Blood by Manual count | LOINC | TRUE | 10*9/L | 0.860 | 0 |
| 40768824 | Eosinophils [#/volume] in Blood from Fetus by Manual count | LOINC | TRUE | 10*9/L | 0.858 | 0 |
| 3012886 | Rheumatoid factor [Presence] in Serum by Latex agglutination | LOINC | TRUE |  | 0.856 | 190,790 |
| 3032072 | Eosinophils [#/volume] in Pleural fluid | LOINC | TRUE | 10*9/L | 0.855 | 1,110 |
| 3038720 | Eosinophils [#/volume] in Body fluid by Manual count | LOINC | TRUE | 10*9/L | 0.855 | 25,700 |
| 3032929 | Immature eosinophils/Leukocytes in Blood | LOINC | TRUE | % | 0.853 | 0 |
| 1246796 | Rheumatoid factor in serum | SNOMED | TRUE |  | 0.851 | 0 |
| 3018562 | Neutrophils/Leukocytes in Cerebral spinal fluid | LOINC | TRUE | % | 0.850 | 68,730 |
| 3016988 | Pyruvate [Mass/volume] in Arterial blood | LOINC | TRUE | mg/L | 0.849 | 0 |
| 3031163 | Eosinophils [#/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*9/L | 0.849 | 16,350 |
| 3020688 | Eosinophils/Leukocytes in Sputum by Manual count | LOINC | TRUE | % | 0.849 | 2,130 |
| 3011570 | Cholesterol [Moles/volume] in Body fluid | LOINC | TRUE | mmol/L | 0.847 | 0 |
| 3000705 | Pyruvate [Mass/volume] in Blood --baseline | LOINC | TRUE | mg/L | 0.847 | 0 |
| 3035373 | Porphyrins [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.846 | 5,610 |
| 3042847 | Granulocytes/Leukocytes in Cerebral spinal fluid | LOINC | TRUE | % | 0.846 | 4,810 |
| 3006315 | Basophils [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.846 | 252,239,060 |
| 646959 | Rheumatoid factor [Measurement] in Serum | LOINC | FALSE |  | 0.846 | 0 |
| 3020123 | Porphyrins [Interpretation] in Serum or Plasma | LOINC | TRUE |  | 0.845 | 0 |
| 3032048 | Eosinophils [#/volume] in Synovial fluid | LOINC | TRUE | 10*9/L | 0.845 | 2,370 |
| 3026797 | Rheumatoid factor [Titer] in Serum | LOINC | TRUE | 1 | 0.844 | 174,500 |
| 42868407 | Basophils+Mast cells/Leukocytes in Cerebral spinal fluid | LOINC | TRUE | % | 0.844 | 0 |
| 3035319 | Basophils/Leukocytes in Synovial fluid | LOINC | TRUE | % | 0.843 | 15,780 |
| 3011259 | Rheumatoid factor [Units/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*3.[iU]/L | 0.843 | 0 |
| 3013650 | Neutrophils [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 0.841 | 143,776,910 |
| 3027452 | Rheumatoid factor [Units/volume] in Body fluid by Nephelometry | LOINC | TRUE | 10*3.[iU]/L | 0.841 | 11,970 |
| 3030571 | Basophils/Leukocytes in Pleural fluid | LOINC | TRUE | % | 0.837 | 57,750 |
| 43055315 | Eosinophils/Leukocytes [Pure number fraction] in Synovial fluid by Manual count | LOINC | TRUE |  | 0.836 | 0 |
| 3005377 | Eosinophils/Leukocytes in Stool | LOINC | TRUE | % | 0.836 | 0 |
| 3006571 | Granulocytes/Leukocytes in Synovial fluid | LOINC | TRUE | % | 0.835 | 8,120 |
| 42868408 | Basophils+Mast cells/Leukocytes in Synovial fluid | LOINC | TRUE | % | 0.834 | 0 |
| 3014971 | Pyruvate [Moles/volume] in Cerebral spinal fluid | LOINC | TRUE | mmol/L | 0.834 | 1,950 |
| 43055354 | Eosinophils/Leukocytes [Pure number fraction] in Cerebral spinal fluid by Manual count | LOINC | TRUE |  | 0.833 | 0 |
| 43055306 | Eosinophils/Leukocytes [Pure number fraction] in Pleural fluid by Manual count | LOINC | TRUE |  | 0.833 | 0 |
| 37170994 | Pyruvate molar concentration in whole blood | SNOMED | TRUE |  | 0.832 | 0 |
| 3012867 | Porphyrins [Presence] in 24 hour Urine | LOINC | TRUE |  | 0.831 | 0 |
| 3026051 | Granulocytes/Leukocytes in Pleural fluid | LOINC | TRUE | % | 0.830 | 48,290 |
| 3018407 | Rheumatoid factor [Presence] in Serum by Sheep Cell Agglutination | LOINC | TRUE |  | 0.830 | 8,790 |
| 3012610 | Eosinophils/Leukocytes in Peritoneal fluid by Manual count | LOINC | TRUE | % | 0.829 | 0 |
| 1091949 | Eosinophils/Leukocytes in Urine sediment | LOINC | TRUE | % | 0.823 | 0 |
| 3028502 | Macrophages/Leukocytes in Cerebral spinal fluid | LOINC | TRUE | % | 0.822 | 8,950 |
| 3000121 | Eosinophils/Leukocytes in Bronchial specimen | LOINC | TRUE | % | 0.820 | 9,610 |
| 40760949 | Eosinophils/Leukocytes in Dialysis fluid by Manual count | LOINC | TRUE | % | 0.820 | 0 |
| 40761896 | Mononuclear cells/Leukocytes in Peritoneal dialysis fluid | LOINC | TRUE | % | 0.819 | 20,300 |
| 3018390 | Pyruvate [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.818 | 2,780 |
| 3035602 | Porphyrins [Presence] in Stool | LOINC | TRUE |  | 0.817 | 0 |
| 4143609 | Blood cell morphology | SNOMED | TRUE |  | 0.816 | 0 |
| 3002651 | Cholesterol [Mass/volume] in Peritoneal fluid | LOINC | TRUE | mg/L | 0.816 | 5,080 |
| 1091931 | Rheumatoid Factor IgM and IgA antibody panel - Serum or Plasma | LOINC | TRUE |  | 0.811 | 0 |
| 40760031 | Cholesterol [Mass/volume] in Pericardial fluid | LOINC | TRUE | mg/L | 0.810 | 0 |
| 37155987 | Porphyrins, total molar concentration in plasma | SNOMED | TRUE |  | 0.809 | 0 |
| 646400 | Rheumatoid factor IgM [Measurement] in Serum | LOINC | FALSE |  | 0.805 | 0 |
| 3052988 | Porphyrins [Interpretation] in Serum or Plasma Narrative | LOINC | TRUE |  | 0.797 | 1,210 |
| 3032363 | Basophils/Leukocytes in Peritoneal fluid | LOINC | TRUE | % | 0.791 | 65,470 |
| 3032059 | Eosinophils [#/volume] in Peritoneal fluid | LOINC | TRUE | 10*9/L | 0.790 | 0 |
| 3015987 | Protoporphyrin [Presence] in Red Blood Cells | LOINC | TRUE |  | 0.786 | 0 |
| 3041780 | Neutrophils/Leukocytes in Peritoneal dialysis fluid by Manual count | LOINC | TRUE | % | 0.786 | 6,270 |
| 4094422 | White blood cell morphology | SNOMED | TRUE |  | 0.778 | 0 |
| 3008757 | Leukocyte morphology finding [Identifier] in Blood | LOINC | TRUE |  | 0.739 | 1,063,690 |
| 3014029 | Erythrocyte shape [Morphology] in Blood | LOINC | TRUE |  | 0.725 | 122,460 |
| 3012764 | Erythrocyte [Morphology] in Blood | LOINC | TRUE |  | 0.724 | 4,277,320 |
| 4266755 | Red blood cell morphology | SNOMED | TRUE |  | 0.719 | 0 |
| 3048249 | Leukocytes+Platelets [Morphology] in Blood | LOINC | TRUE |  | 0.702 | 0 |
| 40761066 | Erythrocytes [Morphology] in Body fluid by Light microscopy | LOINC | TRUE |  | 0.686 | 8,040 |
| 3022525 | Erythrocyte size [Morphology] in Blood | LOINC | TRUE |  | 0.685 | 0 |
| 3031750 | Smear morphology panel - Blood | LOINC | TRUE |  | 0.676 | 65,850 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1377 | -eos | % | ratio | 1176 | 341 | 100% | name+unit+values | 0 | [0.006, 0.013, 0.019, 0.023, 0.027, 0.033, 0.04, 0.051, 0.067] |  | A[309] |  |  |  | Eosinophils/Leukocytes in Blood |
| 1378 | -rf | iu/ml | iu/ml | 7 | 7 | 21% | name+unit | 100 |  |  |  |  |  |  | Rheumatoid factor [Units/volume] in Serum or Plasma |
| 1379 | -rf |  |  | 26 | 26 | 79% | name | 100 |  |  |  |  |  |  | Rheumatoid factor [Units/volume] in Serum or Plasma |
| 1380 | as-eos | % | % | 98 | 71 | 84% | name+unit+values | 0 | [0, 0, 0, 0, 0, 0, 1, 1, 2] |  |  |  | Ascitic fluid |  | Eosinophils/Leukocytes in Ascitic fluid |
| 1381 | as-eos |  |  | 18 | 16 | 16% | name | 100 |  |  |  |  | Ascitic fluid |  | Eosinophils/Leukocytes in Ascitic fluid |
| 1382 | b-eos | % | % | 25788 | 14018 | 2% | name+unit+values | 0 | [1, 1.4, 2, 2.2, 2.9, 3.1, 4, 4.9, 6.2] | AF[0.99,5.24] AM[0.98,5.27] MF[1,5] | N[762];A[1369];L[1527];H[2393] | B -Eosinofiilit | Blood |  | Eosinophils/Leukocytes in Blood by Automated count |
| 1383 | b-eos | e6/l | e6/l | 172 | 132 | 0% | name+unit+values | 2.33 | [40, 90, 140, 170, 200, 240, 300, 370, 500] | AF[26.75,362.83] AM[24.5,340.07] | N[50];A[28] | B -Eosinofiilit | Blood |  | Eosinophils [#/volume] in Blood by Automated count |
| 1384 | b-eos | e9/l | e9/l | 1568651 | 234181 | 97% | name+unit+values | 0.02 | [0.02, 0.06, 0.1, 0.12, 0.15, 0.19, 0.23, 0.3, 0.4] | AF[0.03,0.43] AM[0.03,0.44] MF[0.04,0.41] MM[0.03,0.4] | N[398145];A[167816];L[72071];H[48041] | B -Eosinofiilit | Blood |  | Eosinophils [#/volume] in Blood by Automated count |
| 1385 | b-eos |  |  | 22413 | 8789 | 1% | name | 100 |  | AF[0.01,0.44] AM[0.02,0.48] MF[0,0.33] MM[0.01,0.35] | N[1586];A[1426];L[92] | B -Eosinofiilit | Blood |  | Eosinophils [#/volume] in Blood by Automated count |
| 1386 | b-morfo |  |  | 5181 | 4507 | 97% | name | 100 |  |  | N[677];A[30] | B -Solujen morfologinen tarkastelu | Blood |  | Cell morphology in Blood |
| 1387 | b-pyruv | umol/l | umol/l | 407 | 305 | 90% | name+unit+values | 1.23 | [44, 58, 69, 76, 84, 91, 99, 108, 128] |  | A[229];H[25] | B -Pyruvaatti | Blood |  | Pyruvate [Moles/volume] in Blood |
| 1388 | b-pyruv |  |  | 46 | 38 | 10% | name | 100 |  |  | A[9] | B -Pyruvaatti | Blood |  | Pyruvate [Moles/volume] in Blood |
| 1389 | du-porf |  |  | 12 | 10 | 100% | name | 100 |  |  |  | dU-Porfyriinit | 24-hour urine |  | Porphyrins [Moles/time] in 24 hour Urine |
| 1390 | f-porf |  |  | 53 | 48 | 100% | name | 100 |  |  |  | F -Porfyriinit | Feces |  | Porphyrins [Mass/mass] in Stool |
| 1391 | fp-kol | mmol/l | mmol/l | 1462861 | 357125 | 99% | name+unit+values | 0 | [3.2, 3.6, 4, 4.3, 4.6, 4.9, 5.2, 5.6, 6.2] | AF[0.84,5.02] AM[0.76,5.02] MF[0.38,5] MM[0.25,5] | N[225549];A[233357];H[134569] | fP-Kolesteroli | Fasting plasma |  | Cholesterol [Moles/volume] in Serum or Plasma |
| 1392 | fp-kol |  |  | 20106 | 16439 | 1% | name | 100 |  | AF[0.87,5.01] AM[0.9,5.01] MF[,5] MM[,5] | N[505];A[1017];H[24] | fP-Kolesteroli | Fasting plasma |  | Cholesterol [Moles/volume] in Serum or Plasma |
| 1393 | fp-rf | iu/ml | iu/ml | 35 | 32 | 21% | name+unit | 0 |  |  | A[23] |  | Fasting plasma |  | Rheumatoid factor [Units/volume] in Serum or Plasma |
| 1394 | fp-rf |  |  | 130 | 119 | 79% | name | 95.38 |  |  | A[6] |  | Fasting plasma |  | Rheumatoid factor [Units/volume] in Serum or Plasma |
| 1395 | fp-rf-o |  |  | 80 | 73 | 100% | name | 100 |  |  | A[7] |  | Fasting plasma | Qualitative test (also semi-quantitative) | Rheumatoid factor [Presence] in Serum or Plasma |
| 1396 | fs-kol | mmol/l | mmol/l | 278474 | 116055 | 100% | name+unit+values | 0 | [3.7, 4.1, 4.4, 4.7, 5, 5.3, 5.6, 5.9, 6.4] | AF[0.03,5] AM[0.03,5] MF[,5] MM[,5] | N[42866];A[7988];H[125302] | fS-Kolesteroli | Fasting serum |  | Cholesterol [Moles/volume] in Serum or Plasma |
| 1397 | fs-kol |  |  | 542 | 477 | 0% | name | 100 |  | AF[1.3,5.01] AM[0,5] | N[62];H[27] | fS-Kolesteroli | Fasting serum |  | Cholesterol [Moles/volume] in Serum or Plasma |
| 1398 | fs-rf | iu/ml | iu/ml | 1088 | 966 | 21% | name+unit+values | 0 | [7, 9, 10, 12, 15, 18, 25.2, 41, 107.9] | AF[0,14.18] AM[0,14.11] | A[527];H[41] |  | Fasting serum |  | Rheumatoid factor [Units/volume] in Serum or Plasma |
| 1399 | fs-rf | kiu/l | kiu/l | 98 | 90 | 2% | name+unit+values | 0 | [5, 5, 6, 8, 9, 10, 11, 14, 29] |  | A[19] |  | Fasting serum |  | Rheumatoid factor [Units/volume] in Serum or Plasma |
| 1400 | fs-rf |  |  | 3875 | 3364 | 77% | name+values | 91.02 | [6, 7, 8, 9, 9, 10, 12, 17, 29] | AF[0,14.06] AM[0,14.03] MF[0,14.07] MM[,14.11] | A[88] |  | Fasting serum |  | Rheumatoid factor [Units/volume] in Serum or Plasma |
| 1401 | l-eos | % | % | 1021444 | 151654 | 99% | name+unit+values | 0.03 | [0, 1, 1, 2, 2, 3, 4, 4, 6] | AF[0.97,6] AM[0.97,6] MF[0.1,5.33] MM[0.09,5.3] | N[262591];A[152991];L[69650];H[39149];HH[9] | L -Eosinofiilit | Leukocyte |  | Eosinophils/Leukocytes in Blood |
| 1402 | l-eos | e9/l | e9/l | 4141 | 1351 | 0% | name+unit+values | 0 | [0, 0.02, 0.08, 0.11, 0.15, 0.19, 0.23, 0.29, 0.38] | AF[0.01,0.41] AM[0.01,0.4] MF[0.01,0.4] | N[192];A[1044] | L -Eosinofiilit | Leukocyte |  | Eosinophils [#/volume] in Blood |
| 1403 | l-eos |  |  | 9608 | 4581 | 1% | name | 100 |  | AF[0.98,6] AM[0.98,5.99] MF[0.44,4.37] MM[0.2,4.95] | N[1414];A[1340];L[13] | L -Eosinofiilit | Leukocyte |  | Eosinophils/Leukocytes in Blood |
| 1404 | li-eos | % | % | 231 | 154 | 75% | name+unit+values | 0 | [0, 0, 0, 0, 0, 1, 1, 2, 7] |  |  |  | Cerebrospinal fluid |  | Eosinophils/Leukocytes in Cerebral spinal fluid |
| 1405 | li-eos |  |  | 79 | 78 | 25% | name | 100 |  |  |  |  | Cerebrospinal fluid |  | Eosinophils/Leukocytes in Cerebral spinal fluid |
| 1406 | p-kol | mmol/l | mmol/l | 370108 | 165336 | 99% | name+unit+values | 0 | [3, 3.4, 3.7, 4, 4.3, 4.6, 4.9, 5.3, 5.9] | AF[0.06,5] AM[0.07,5] MF[,5] MM[2.7,5] | N[142256];A[42110];H[47337] | P -Kolesteroli | Plasma |  | Cholesterol [Moles/volume] in Serum or Plasma |
| 1407 | p-kol |  |  | 3648 | 3213 | 1% | name | 100 |  | AF[0,5] AM[0,5] | N[199];A[6] | P -Kolesteroli | Plasma |  | Cholesterol [Moles/volume] in Serum or Plasma |
| 1408 | p-porf-o |  |  | 298 | 271 | 100% | name | 100 |  |  | N[36] |  | Plasma | Qualitative test (also semi-quantitative) | Porphyrins [Presence] in Plasma |
| 1409 | p-rf | iu/ml | iu/ml | 18603 | 15479 | 31% | name+unit+values | 4.26 | [6, 8, 10, 11.2, 13.4, 17, 24, 43, 99] | AF[0,14.25] AM[0,14.3] MF[0,14.15] MM[0,14] | N[3500];A[5095];H[3276] | P -Reumafaktori, määritys | Plasma |  | Rheumatoid factor [Units/volume] in Serum or Plasma |
| 1410 | p-rf | u/ml | u/ml | 823 | 727 | 1% | name+unit+values | 0 | [10, 11, 13, 15, 20, 27, 42, 75, 145] | AF[0,14.02] AM[0,14.03] | N[42];A[513] | P -Reumafaktori, määritys | Plasma |  | Rheumatoid factor [Units/volume] in Serum or Plasma |
| 1411 | p-rf |  |  | 40266 | 33643 | 67% | name | 100 |  | AF[0,14.28] AM[0,14.27] MF[0,14.09] MM[0,14.05] | N[9928];A[46];H[22] | P -Reumafaktori, määritys | Plasma |  | Rheumatoid factor [Units/volume] in Serum or Plasma |
| 1412 | pd-eos | % | % | 126 | 23 | 100% | name+unit | 0 |  |  |  |  | Peritoneal dialysis fluid |  | Eosinophils/Leukocytes in Peritoneal dialysis fluid |
| 1413 | pf-eos | % | % | 1318 | 992 | 82% | name+unit+values | 3.57 | [0, 0, 0, 0, 1, 1, 2, 3, 7] |  |  |  | Pleural fluid |  | Eosinophils/Leukocytes in Pleural fluid |
| 1414 | pf-eos |  |  | 299 | 243 | 18% | name | 100 |  |  |  |  | Pleural fluid |  | Eosinophils/Leukocytes in Pleural fluid |
| 1415 | pf-kol | mmol/l | mmol/l | 674 | 545 | 63% | name+unit+values | 0 | [0.67, 0.95, 1.1, 1.3, 1.5, 1.8, 2, 2.3, 2.8] |  | H[22] | Pf-Kolesteroli | Pleural fluid |  | Cholesterol [Moles/volume] in Pleural fluid |
| 1416 | pf-kol |  |  | 390 | 349 | 37% | name | 98.46 |  |  |  | Pf-Kolesteroli | Pleural fluid |  | Cholesterol [Moles/volume] in Pleural fluid |
| 1417 | pf-rf | iu/ml | iu/ml | 127 | 117 | 37% | name+unit+values | 19.69 | [0, 0, 3, 5, 7, 9, 16, 27, 57] |  | A[18] |  | Pleural fluid |  | Rheumatoid factor [Units/volume] in Pleural fluid |
| 1418 | pf-rf |  |  | 218 | 210 | 63% | name | 100 |  |  |  |  | Pleural fluid |  | Rheumatoid factor [Units/volume] in Pleural fluid |
| 1419 | pujo | u/ml | u/ml | 120 | 117 | 15% | name+unit+values | 0 | [0.05, 0.35, 0.45, 0.56, 0.82, 1.2, 1.7, 4.6, 7.4] |  | A[96] |  |  |  | Mugwort IgE Ab [Units/volume] in Serum |
| 1420 | pujo |  |  | 649 | 625 | 80% | name+values | 81.51 | [0, 0.4, 0.49, 0.63, 0.81, 1, 1.4, 2.3, 4] | AF[0,0.35] AM[,0.35] | N[14];A[104] |  |  |  | Mugwort IgE Ab [Units/volume] in Serum |
| 1421 | s-kol | mg/ml | mg/ml | 9 | 9 | 0% | name+unit | 0 |  |  |  | S -Kolesteroli | Serum |  | Cholesterol [Mass/volume] in Serum or Plasma |
| 1422 | s-kol | mmol/l | mmol/l | 54860 | 42194 | 99% | name+unit+values | 0 | [3.5, 3.9, 4.2, 4.5, 4.8, 5, 5.3, 5.7, 6.1] | AF[0,5] AM[0,5] | N[31049];A[341];H[22247] | S -Kolesteroli | Serum |  | Cholesterol [Moles/volume] in Serum or Plasma |
| 1423 | s-pujoe | u/ml | u/ml | 5346 | 4852 | 47% | name+unit+values | 0.02 | [0.01, 0.02, 0.03, 0.06, 0.12, 0.21, 0.37, 0.76, 1.91] | AF[0,0.35] AM[0,0.35] MF[0,0.35] MM[0,0.35] | N[1925];A[582];H[1024] | S -Pujon siitepöly (w6), IgE-vasta-aineet | Serum |  | Mugwort IgE Ab [Units/volume] in Serum |
| 1424 | s-pujoe |  |  | 5505 | 5285 | 48% | name+values | 91.28 | [0, 0.02, 0.06, 0.13, 0.25, 0.39, 0.65, 1.1, 2.87] | AF[0,0.35] AM[0,0.35] MF[0,0.35] MM[0,0.35] | N[1142];A[118];H[94] | S -Pujon siitepöly (w6), IgE-vasta-aineet | Serum |  | Mugwort IgE Ab [Units/volume] in Serum |
| 1425 | s-rf | iu/l | iu/l | 9 | 9 | 0% | name+unit | 0 |  |  |  | S -Reumafaktori, määritys | Serum |  | Rheumatoid factor [Units/volume] in Serum or Plasma |
| 1426 | s-rf | iu/ml | iu/ml | 12892 | 11581 | 28% | name+unit+values | 0 | [7, 8.8, 9.6, 10.3, 11, 12, 14, 21, 52.8] | AF[0,15.18] AM[0,15.33] MF[0,14.39] MM[0,14.3] | N[2060];A[1259];H[2112] | S -Reumafaktori, määritys | Serum |  | Rheumatoid factor [Units/volume] in Serum or Plasma |
| 1427 | s-rf | kiu/l | kiu/l | 6015 | 5299 | 13% | name+unit+values | 0 | [5, 6, 7, 8, 9, 10, 12, 16, 34] | AF[0,14.05] AM[0,14.06] MF[0,14.07] | N[724];A[1076];H[243] | S -Reumafaktori, määritys | Serum |  | Rheumatoid factor [Units/volume] in Serum or Plasma |
| 1428 | s-rf | u/ml | u/ml | 275 | 261 | 1% | name+unit+values | 0 | [5, 6, 7, 8, 9, 10, 11, 15.8, 36] | AF[0,14.89] | N[26];A[47] | S -Reumafaktori, määritys | Serum |  | Rheumatoid factor [Units/volume] in Serum or Plasma |
| 1429 | s-rf |  |  | 26737 | 23619 | 58% | name | 100 |  | AF[0,16.68] AM[0,16.08] MF[0,14.69] MM[0,14.26] | N[8175];A[61] | S -Reumafaktori, määritys | Serum |  | Rheumatoid factor [Units/volume] in Serum or Plasma |
| 1430 | sy-eos | % | % | 361 | 204 | 80% | name+unit+values | 0 | [0, 0, 0, 0.1, 0.1, 0.3, 0.4, 0.7, 1.9] |  | N[6] |  | Synovial fluid |  | Eosinophils/Leukocytes in Synovial fluid |
| 1431 | sy-eos |  |  | 92 | 79 | 20% | name | 100 |  |  |  |  | Synovial fluid |  | Eosinophils/Leukocytes in Synovial fluid |
| 1432 | sy-rf |  |  | 29 | 29 | 100% | name | 100 |  |  |  |  | Synovial fluid |  | Rheumatoid factor [Units/volume] in Synovial fluid |
| 1433 | u-porf |  |  | 22 | 20 | 100% | name | 100 |  |  |  | U -Porfyriinit | Urine |  | Porphyrins [Moles/volume] in Urine |
| 1434 | xxeos | % | % | 199 | 161 | 100% | name+unit+values | 0 | [1, 2, 2, 2, 3, 3, 3, 4, 6] | AF[1,5] AM[1,5] | N[170];A[29] |  |  |  | Eosinophils/Leukocytes in Blood |

