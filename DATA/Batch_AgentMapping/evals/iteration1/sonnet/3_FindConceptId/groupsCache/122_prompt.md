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
Here is group 122.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3012516 | Albumin [Mass/volume] in Urine | LOINC | TRUE | g/L | 1.000 | 18,841,060 |
| 3008960 | Albumin [Mass/volume] in 24 hour Urine | LOINC | TRUE | mg/L | 1.000 | 25,290 |
| 3024561 | Albumin [Mass/volume] in Serum or Plasma | LOINC | TRUE | g/L | 1.000 | 246,772,240 |
| 3029937 | Albumin [Presence] in Urine by Test strip | LOINC | TRUE |  | 1.000 | 535,060 |
| 3000690 | Aldosterone [Moles/time] in 24 hour Urine | LOINC | TRUE | nmol/(24.h) | 1.000 | 0 |
| 3019985 | Aldosterone [Moles/volume] in 24 hour Urine | LOINC | TRUE | pmol/L | 1.000 | 0 |
| 3001788 | Aldosterone [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 1.000 | 3,460 |
| 3004280 | Aldosterone [Moles/volume] in Serum or Plasma --supine | LOINC | TRUE | pmol/L | 1.000 | 0 |
| 3003171 | Aldosterone [Moles/volume] in Serum or Plasma --upright | LOINC | TRUE | pmol/L | 1.000 | 0 |
| 3032057 | Clostridioides difficile [Presence] in Stool | LOINC | TRUE |  | 1.000 | 64,100 |
| 1260115 | Albumin [Mass/volume] in Serum by Immunoassay | LOINC | TRUE | g/L | 0.969 | 0 |
| 3027035 | Albumin [Mass/time] in 24 hour Urine | LOINC | TRUE | mg/(24.h) | 0.963 | 136,390 |
| 3023270 | Clostridioides difficile toxin B [Presence] in Stool | LOINC | TRUE |  | 0.961 | 264,680 |
| 3032068 | Clostridioides difficile toxin A+B [Presence] in Stool | LOINC | TRUE |  | 0.956 | 4,120,010 |
| 3000831 | Aldosterone [Mass/volume] in Serum or Plasma --upright | LOINC | TRUE | ng/L | 0.954 | 5,470 |
| 3005294 | Aldosterone [Mass/volume] in Serum or Plasma --supine | LOINC | TRUE | ng/L | 0.950 | 2,930 |
| 43055432 | Albumin/Protein.total [Pure mass fraction] in Serum or Plasma by Electrophoresis | LOINC | TRUE |  | 0.947 | 49,490 |
| 3024457 | Aldosterone [Mass/volume] in 24 hour Urine | LOINC | TRUE | ng/L | 0.935 | 1,820 |
| 3007424 | Albumin/Protein.total in Serum or Plasma by Electrophoresis | LOINC | TRUE | % | 0.934 | 251,470 |
| 3011337 | Aldosterone [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.934 | 319,330 |
| 3019677 | Aldosterone [Mass/time] in 24 hour Urine | LOINC | TRUE | ug/(24.h) | 0.930 | 19,790 |
| 3004541 | Aldosterone [Moles/volume] in Urine | LOINC | TRUE | pmol/L | 0.928 | 0 |
| 3050449 | Albumin [Mass/time] in Urine collected for unspecified duration | LOINC | TRUE |  | 0.923 | 108,160 |
| 37172388 | Albumin mass concentration in 24 hr urine | SNOMED | TRUE |  | 0.917 | 0 |
| 3027953 | Aldolase [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.913 | 427,700 |
| 3965752 | Albumin [Mass/volume] in Serum or Plasma by Nephelometry | LOINC | TRUE | g/L | 0.909 | 0 |
| 37173623 | Albumin mass concentration in urine | SNOMED | TRUE |  | 0.909 | 0 |
| 3046948 | Albumin/Globulin [Mass Ratio] in Serum or Plasma by Electrophoresis | LOINC | TRUE | 1 | 0.905 | 99,050 |
| 3028286 | Albumin [Mass/volume] in Serum or Plasma by Electrophoresis | LOINC | TRUE | g/L | 0.901 | 1,860,420 |
| 40757478 | Albumin [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.898 | 613,550 |
| 645998 | Albumin [Measurement] in Urine | LOINC | FALSE |  | 0.898 | 0 |
| 3009004 | Clostridioides difficile toxin A [Presence] in Stool by Immunoassay | LOINC | TRUE |  | 0.898 | 54,420 |
| 43533877 | Aldosterone-18-glucuronide [Moles/time] in 24 hour Urine | LOINC | TRUE | umol/(24.h) | 0.897 | 0 |
| 43533876 | Aldosterone-18-glucuronide [Moles/volume] in 24 hour Urine | LOINC | TRUE | nmol/L | 0.896 | 0 |
| 3025987 | Albumin [Presence] in Urine | LOINC | TRUE |  | 0.896 | 1,355,120 |
| 3030511 | Albumin [Mass/volume] in 24 hour Urine by Electrophoresis | LOINC | TRUE | mg/L | 0.895 | 0 |
| 3007225 | Aldosterone free [Mass/time] in 24 hour Urine | LOINC | TRUE | ug/(24.h) | 0.895 | 0 |
| 3016585 | Aldosterone [Mass/volume] in Serum or Plasma --baseline | LOINC | TRUE | ng/L | 0.892 | 8,420 |
| 40758600 | Aldosterone [Moles/volume] in Serum or Plasma --1 hour post dose corticotropin | LOINC | TRUE | pmol/L | 0.892 | 0 |
| 3044936 | Clostridioides difficile toxin A+B [Presence] in Stool by Immunoassay | LOINC | TRUE |  | 0.891 | 449,910 |
| 3046198 | Clostridioides difficile toxin B [Presence] in Stool by Cytotoxin tissue culture assay | LOINC | TRUE |  | 0.890 | 34,040 |
| 3002000 | Albumin [Mass/volume] in Specimen | LOINC | TRUE | g/L | 0.889 | 20,960 |
| 646542 | Albumin [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.888 | 0 |
| 36660607 | Microalbumin [Presence] in Urine by Test strip | LOINC | TRUE |  | 0.888 | 0 |
| 3033268 | Albumin [Mass/time] in Urine collected for unspecified duration --supine | LOINC | TRUE |  | 0.884 | 0 |
| 648209 | Aldosterone [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.884 | 0 |
| 3033031 | Aldosterone [Moles/volume] in Serum or Plasma --post XXX challenge | LOINC | TRUE | pmol/L | 0.883 | 0 |
| 43055434 | Albumin/Protein.total [Pure mass fraction] in Body fluid by Electrophoresis | LOINC | TRUE |  | 0.882 | 0 |
| 1091171 | Clostridioides difficile toxin A+B tcdA+tcdB genes [Presence] in Stool | LOINC | TRUE |  | 0.882 | 0 |
| 3013754 | Clostridioides difficile [Presence] in Stool by Agglutination | LOINC | TRUE |  | 0.881 | 27,050 |
| 3030162 | Aldosterone [Moles/volume] in Serum or Plasma --pre or post XXX challenge | LOINC | TRUE | pmol/L | 0.881 | 0 |
| 3025307 | Clostridioides difficile toxin A+B [Presence] in Stool by Cytotoxin tissue culture assay | LOINC | TRUE |  | 0.879 | 17,460 |
| 43055431 | Albumin/Protein.total [Pure mass fraction] in Urine by Electrophoresis | LOINC | TRUE |  | 0.877 | 1,720 |
| 36305571 | Albumin goal [Mass/volume] Serum or Plasma | LOINC | TRUE |  | 0.877 | 0 |
| 43055430 | Albumin/Protein.total [Pure mass fraction] in 24 hour Urine by Electrophoresis | LOINC | TRUE |  | 0.876 | 0 |
| 40763957 | Albumin [Mass/volume] in Urine from Fetus | LOINC | TRUE | mg/L | 0.876 | 0 |
| 3018097 | Albumin [Mass/time] in 24 hour Urine by Electrophoresis | LOINC | TRUE | mg/(24.h) | 0.870 | 20,000 |
| 3023155 | Clostridioides difficile [Presence] in Stool by Aerobe culture | LOINC | TRUE |  | 0.866 | 29,070 |
| 3005031 | Microalbumin [Mass/volume] in 24 hour Urine | LOINC | TRUE | mg/L | 0.866 | 115,560 |
| 3013566 | Clostridioides difficile [Presence] in Stool by Organism specific culture | LOINC | TRUE |  | 0.865 | 60,350 |
| 3009514 | Albumin/Globulin [Mass Ratio] in 24 hour Urine | LOINC | TRUE | 1 | 0.864 | 5,320 |
| 3008512 | Albumin [Mass/volume] in Urine by Electrophoresis | LOINC | TRUE | g/L | 0.864 | 111,620 |
| 3013915 | Aldosterone [Mass/volume] in Blood | LOINC | TRUE | ng/L | 0.863 | 2,300 |
| 3014955 | Aldosterone [Mass/volume] in Urine | LOINC | TRUE | ng/L | 0.862 | 12,550 |
| 1092158 | Clostridioides difficile toxin genes [Presence] in Stool by Molecular genetics method | LOINC | TRUE |  | 0.861 | 0 |
| 3025313 | Albumin [Mass/volume] in Body fluid | LOINC | TRUE | g/L | 0.861 | 529,700 |
| 40763913 | Albumin [Mass/volume] in Serum or Plasma by Bromocresol purple (BCP) dye binding method | LOINC | TRUE | g/L | 0.859 | 12,696,550 |
| 40763956 | Albumin [Mass/volume] in Serum or Plasma from Fetus | LOINC | TRUE | g/L | 0.859 | 5,520 |
| 3010926 | Albumin/Protein.total in Urine by Electrophoresis | LOINC | TRUE | % | 0.859 | 279,700 |
| 3017925 | Prealbumin [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | mg/L | 0.858 | 57,440 |
| 3005071 | Albumin/Protein.total in Body fluid by Electrophoresis | LOINC | TRUE | % | 0.856 | 6,330 |
| 646051 | Clostridioides difficile [Measurement] in Stool | LOINC | FALSE |  | 0.851 | 0 |
| 3040682 | Aldosterone [Molar amount] in Urine collected for unspecified duration | LOINC | TRUE | mmol | 0.850 | 0 |
| 3014051 | Protein [Presence] in Urine by Test strip | LOINC | TRUE |  | 0.848 | 73,560,830 |
| 40763912 | Albumin [Mass/volume] in Serum or Plasma by Bromocresol green (BCG) dye binding method | LOINC | TRUE | g/L | 0.848 | 3,340,880 |
| 3009821 | Phosphofructokinase [Enzymatic activity/volume] in Serum | LOINC | TRUE | U/L | 0.847 | 0 |
| 3025656 | Prealbumin/Protein.total in Serum or Plasma by Electrophoresis | LOINC | TRUE | % | 0.846 | 5,070 |
| 46236953 | Albumin [Mass/volume] in Serum, Plasma or Blood by Bromocresol purple (BCP) dye binding method | LOINC | TRUE | g/L | 0.846 | 2,060 |
| 3031598 | Aldosterone [Moles/volume] in Serum or Plasma --pre XXX challenge | LOINC | TRUE | pmol/L | 0.843 | 0 |
| 37173398 | Aldosterone mass concentration in 24 hr urine | SNOMED | TRUE |  | 0.842 | 0 |
| 3051552 | Clostridioides difficile toxin genes [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.838 | 5,518,630 |
| 3032449 | Aldolase [Enzymatic activity/volume] in Body fluid | LOINC | TRUE | U/L | 0.829 | 0 |
| 3022159 | Fructokinase [Enzymatic activity/volume] in Serum | LOINC | TRUE | U/L | 0.821 | 0 |
| 3012727 | Beta fructofuranosidase [Enzymatic activity/volume] in Serum | LOINC | TRUE | U/L | 0.812 | 0 |
| 3003805 | Alpha fucosidase [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | umol/h/L | 0.812 | 0 |
| 3019077 | Protein [Presence] in 24 hour Urine by Test strip | LOINC | TRUE |  | 0.811 | 1,410 |
| 3036634 | Albumin [Presence] in 24 hour Urine by Electrophoresis | LOINC | TRUE |  | 0.809 | 29,280 |
| 3026076 | Alpha hydroxybutyrate dehydrogenase [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.809 | 0 |
| 37171037 | Aldolase enzyme activity in serum | SNOMED | TRUE |  | 0.808 | 0 |
| 3011397 | Hemoglobin [Presence] in Urine by Test strip | LOINC | TRUE |  | 0.808 | 39,235,080 |
| 40760845 | Protein [Presence] in Urine by Automated test strip | LOINC | TRUE |  | 0.804 | 3,715,660 |
| 3003204 | Glucose phosphate isomerase [Enzymatic activity/volume] in Serum | LOINC | TRUE | U/L | 0.799 | 0 |
| 3046055 | Albumin [Presence] in Body fluid | LOINC | TRUE |  | 0.796 | 0 |
| 3009286 | Phosphofructokinase [Enzymatic activity/volume] in Blood | LOINC | TRUE | U/L | 0.796 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3394 | album | g/l | g/l | 346 | 112 | 71% | name+unit+values | 0 | [35.2, 38.2, 39.1, 40.4, 41.4, 42.8, 43.9, 45.8, 47.3] |  | A[159] |  |  |  | Albumin [Mass/volume] in Serum or Plasma |
| 3395 | album | mg/l | mg/l | 113 | 31 | 23% | name+unit | 0 |  |  |  |  |  |  | Albumin [Mass/volume] in Urine |
| 3396 | cu-alb-mi |  |  | 1840 | 1256 | 20% | name | 100 |  | AF[0,20] AM[0,20] | N[187] | cU-Albumiini, mikroalbuminuria | Collected urine | Micro | Albumin [Mass/volume] in Urine |
| 3397 | du-albumi | mg/l | mg/l | 57 | 34 | 100% | name+unit | 0 |  |  |  |  | 24-hour urine |  | Albumin [Mass/volume] in 24 hour Urine |
| 3398 | du-aldos | nmol/24h | nmol/24h | 31 | 26 | 2% | name+unit | 0 |  |  |  | dU-Aldosteroni | 24-hour urine |  | Aldosterone [Moles/time] in 24 hour Urine |
| 3399 | du-aldos | nmol/l | nmol/l | 40 | 35 | 3% | name+unit | 0 |  |  | N[15];H[8] | dU-Aldosteroni | 24-hour urine |  | Aldosterone [Moles/volume] in 24 hour Urine |
| 3400 | f-cldiag |  |  | 444 | 354 | 100% | name | 100 |  |  |  | F -Clostridium difficile, antigeeni | Feces |  | Clostridioides difficile [Presence] in Stool |
| 3401 | f-cldiseul |  |  | 1079 | 831 | 100% | name | 100 |  |  |  |  | Feces |  | Clostridioides difficile [Presence] in Stool |
| 3402 | f-clditox |  |  | 1085 | 902 | 100% | name | 100 |  |  | N[9];A[29] | F -Clostridium difficile -toksiini | Feces |  | Clostridioides difficile toxin [Presence] in Stool |
| 3403 | fp-aldos | pmol/l | pmol/l | 829 | 686 | 91% | name+unit+values | 0.12 | [100, 179, 233, 290, 346, 411, 483, 599, 839] | AF[60,971.64] AM[60.06,979.97] | N[85];A[53];H[27] | fP-Aldosteroni | Fasting plasma |  | Aldosterone [Moles/volume] in Plasma |
| 3404 | nu-alb-mi | ug/min | ug/min | 165 | 126 | 51% | name+unit+values | 0 | [5, 9, 20, 32, 69, 109, 177, 296, 530] | AM[,20] | N[26];A[67];H[26] | nU-Albumiini, mikroalbuminuria | Night (morning) urine | Micro | Albumin [Mass/time] in Urine |
| 3405 | nu-alb-mi |  |  | 147 | 122 | 45% | name | 72.79 |  | AF[,20] AM[,19.12] | N[89];A[27] | nU-Albumiini, mikroalbuminuria | Night (morning) urine | Micro | Albumin [Mass/time] in Urine |
| 3406 | p-aldos | pmol/l | pmol/l | 983 | 793 | 93% | name+unit+values | 0 | [87, 146, 189, 236, 289, 348, 418, 543, 781] | AF[60,962.64] AM[60,980] | N[90];A[98] | P -Aldosteroni | Plasma |  | Aldosterone [Moles/volume] in Plasma |
| 3407 | p-aldos |  |  | 74 | 71 | 7% | name | 89.19 |  |  | N[7];A[20] | P -Aldosteroni | Plasma |  | Aldosterone [Moles/volume] in Plasma |
| 3408 | s-aaldos | pmol/l | pmol/l | 125 | 115 | 100% | name+unit+values | 0.8 | [507, 660, 768, 840, 900, 1080, 1140, 1450, 2210] |  |  |  | Serum |  | Aldosterone [Moles/volume] in Serum or Plasma |
| 3409 | s-alb-fr | g/l | g/l | 85 | 73 | 92% | name+unit+values | 0 | [36, 38.7, 39.7, 40.9, 42.6, 44.9, 46, 47.3, 48.4] |  |  |  | Serum | Fractions | Albumin/Protein.total [Mass Ratio] in Serum or Plasma by Electrophoresis |
| 3410 | s-alb/li | g/l | g/l | 55 | 52 | 100% | name+unit | 0 |  |  |  |  | Serum |  | Albumin [Mass/volume] in Serum or Plasma |
| 3411 | s-albimm |  |  | 48 | 46 | 100% | name | 2.08 |  |  |  |  | Serum |  | Albumin [Mass/volume] in Serum or Plasma by Immunoassay |
| 3412 | s-albind | g/l | g/l | 815 | 754 | 84% | name+unit+values | 0.12 | [34.4, 37.6, 39.4, 40.8, 42.1, 43.1, 44.1, 45.2, 47.1] |  | A[186] |  | Serum |  | Albumin [Mass/volume] in Serum or Plasma |
| 3413 | s-albind |  |  | 156 | 141 | 16% | name+values | 25.64 | [33.3, 36.6, 39, 39.9, 41, 42, 42.9, 43.4, 46] | AF[34.8,46.1] AM[36.1,47.5] | A[23] |  | Serum |  | Albumin [Mass/volume] in Serum or Plasma |
| 3414 | s-albu | g/l | g/l | 617 | 171 | 98% | name+unit+values | 0 | [35, 36.9, 38.5, 39.9, 40.8, 41.9, 43.2, 44.8, 46.8] | AF[39.2,46.27] AM[39.22,46.29] | N[26];A[312] |  | Serum |  | Albumin [Mass/volume] in Serum or Plasma |
| 3415 | s-albu |  |  | 10 | 10 | 2% | name | 40 |  |  |  |  | Serum |  | Albumin [Mass/volume] in Serum or Plasma |
| 3416 | s-album | g/l | g/l | 30234 | 13147 | 100% | name+unit+values | 0 | [31.1, 34.4, 36.3, 37.7, 38.9, 40, 41.1, 42.3, 44] | AF[31.65,46.92] AM[31.44,46.78] MF[31,46.5] | N[13715];A[2052];L[1701];H[307] |  | Serum |  | Albumin [Mass/volume] in Serum or Plasma |
| 3417 | s-album |  |  | 56 | 54 | 0% | name | 100 |  | AM[31,46.5] | N[14] |  | Serum |  | Albumin [Mass/volume] in Serum or Plasma |
| 3418 | s-aldol | u/l | u/l | 3521 | 2409 | 85% | name+unit+values | 0.09 | [3, 3.9, 4, 4.9, 5, 6, 6.1, 7, 10] | AF[0.84,7.3] AM[0.93,7.37] | N[752];A[697];H[194] | S -Aldolaasi | Serum |  | Fructose-bisphosphate aldolase [Enzymatic activity/volume] in Serum or Plasma |
| 3419 | s-aldol |  |  | 618 | 526 | 15% | name+values | 76.21 | [2.9, 3.6, 4.1, 4.4, 5.3, 5.7, 6.1, 7.2, 9.7] | AF[1.3,6.53] AM[2.02,7.75] | N[22];A[101] | S -Aldolaasi | Serum |  | Fructose-bisphosphate aldolase [Enzymatic activity/volume] in Serum or Plasma |
| 3420 | s-aldos | pmol/l | pmol/l | 5875 | 4547 | 81% | name+unit+values | 0.78 | [83, 118, 155, 198, 242, 298, 368, 467, 681] | AF[0.05,520.24] AM[0,520] MF[0,520] MM[0,520] | N[1512];A[325];H[385] | S -Aldosteroni | Serum |  | Aldosterone [Moles/volume] in Serum or Plasma |
| 3421 | s-aldos |  |  | 1378 | 1143 | 19% | name+values | 72.79 | [93, 129, 170, 215, 272, 341, 443, 556, 862] | AF[0,520] AM[0,520] MF[0,520] | N[403];A[28];H[25] | S -Aldosteroni | Serum |  | Aldosterone [Moles/volume] in Serum or Plasma |
| 3422 | s-aldos-m | pmol/l | pmol/l | 88 | 80 | 57% | name+unit+values | 0 | [47, 57, 78, 116, 132, 212, 261, 316, 926] |  | A[33] | S -Aldosteroni, makuu | Serum | Supine (lying down) | Aldosterone [Moles/volume] in Serum or Plasma --supine |
| 3423 | s-aldos-m |  |  | 66 | 66 | 43% | name | 68.18 |  |  |  | S -Aldosteroni, makuu | Serum | Supine (lying down) | Aldosterone [Moles/volume] in Serum or Plasma --supine |
| 3424 | s-aldos-p | pmol/l | pmol/l | 824 | 707 | 71% | name+unit+values | 0 | [78, 113, 152, 192, 235, 291, 365, 472, 643] | AF[0,520] AM[,520] | N[7];A[126];H[14] | S -Aldosteroni, pysty | Serum | Upright (standing) | Aldosterone [Moles/volume] in Serum or Plasma --upright |
| 3425 | s-aldos-p |  |  | 329 | 271 | 29% | name+values | 21.88 | [81, 123, 173, 225, 283, 335, 403, 554, 806] | AF[,520] AM[,520] | A[30];H[23] | S -Aldosteroni, pysty | Serum | Upright (standing) | Aldosterone [Moles/volume] in Serum or Plasma --upright |
| 3426 | s-valdos | pmol/l | pmol/l | 157 | 112 | 100% | name+unit+values | 0.64 | [3420, 10100, 18900, 27800, 42200, 61900, 85900, 108000, 194000] |  |  |  | Serum |  | Aldosterone [Moles/volume] in Serum or Plasma |
| 3427 | u-alb-lb | mg/l | mg/l | 70 | 51 | 58% | name+unit | 0 |  |  | A[22] |  | Urine |  | Albumin [Mass/volume] in Urine |
| 3428 | u-alb-lb |  |  | 50 | 44 | 42% | name | 100 |  |  |  |  | Urine |  | Albumin [Mass/volume] in Urine |
| 3429 | u-alb-mi | mg/l | mg/l | 7488 | 2787 | 71% | name+unit+values | 0 | [3, 4, 5.1, 7, 10.6, 17, 32, 75.2, 290] | AF[,25] AM[,25] | N[1299];A[89] |  | Urine | Micro | Albumin [Mass/volume] in Urine |
| 3430 | u-alb-mi |  |  | 3032 | 1676 | 29% | name | 100 |  | AF[,25] AM[,25] | N[542] |  | Urine | Micro | Albumin [Mass/volume] in Urine |
| 3431 | u-alb-o | estimate | estimate | 185667 | 53392 | 38% | name+unit+values | 2.57 | [0, 0, 0, 0, 0, 0, 0, 0, 0] |  | N[8181];A[204] | U -Albumiini (kval) | Urine | Qualitative test (also semi-quantitative) | Albumin [Presence] in Urine by Test strip |
| 3432 | u-alb-o |  |  | 304328 | 75586 | 62% | name | 100 |  | AF[0,0] AM[0,0] MM[0,0] | N[24247];A[39393] | U -Albumiini (kval) | Urine | Qualitative test (also semi-quantitative) | Albumin [Presence] in Urine by Test strip |

