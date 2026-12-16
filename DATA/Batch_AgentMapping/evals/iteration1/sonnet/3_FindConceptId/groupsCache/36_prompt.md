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
Here is group 36.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3027923 | C peptide [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 1.000 | 25,620 |
| 3018840 | Calcitonin [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 1.000 | 0 |
| 3015377 | Calcium [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 1.000 | 6,801,420 |
| 3006407 | Chromogranin A [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 1.000 | 65,850 |
| 3014702 | Chromogranin A [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 1.000 | 26,030 |
| 3041449 | Collagen crosslinked C-telopeptide [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 1.000 | 321,910 |
| 3022948 | Iron [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 1.000 | 324,020 |
| 3000067 | Parathyrin.intact [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 1.000 | 4,824,320 |
| 3010566 | Parathyrin.intact [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 1.000 | 116,490 |
| 3018418 | pH of Serum or Plasma | LOINC | TRUE | [pH] | 1.000 | 2,714,570 |
| 3003458 | Phosphate [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 1.000 | 2,606,590 |
| 3023709 | Somatotropin [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 1.000 | 815,480 |
| 3046904 | Somatotropin [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*-3.[iU]/L | 1.000 | 4,980 |
| 3040526 | Collagen crosslinked C-telopeptide [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.961 | 0 |
| 3051252 | Vasoactive intestinal peptide [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 0.955 | 0 |
| 1175563 | Parathyrin.1-84 [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | ng/L | 0.955 | 0 |
| 3006406 | Somatotropin Ab [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[arb'U]/L | 0.954 | 0 |
| 36031886 | Parathyrin.1-84 [Moles/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | pmol/L | 0.953 | 0 |
| 3052240 | Parathyrin.intact [Moles/volume] in Serum or Plasma --baseline | LOINC | TRUE | pmol/L | 0.946 | 0 |
| 3010084 | C peptide [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.944 | 510,920 |
| 3033973 | Parathyrin.intact [Mass/volume] in Serum or Plasma --baseline | LOINC | TRUE | ng/L | 0.944 | 2,330 |
| 3002400 | Iron [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.934 | 16,730,830 |
| 645314 | Parathyrin.intact [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.932 | 0 |
| 40762896 | Parathyrin.intact [Mass/volume] in Body fluid | LOINC | TRUE | ng/L | 0.931 | 1,800 |
| 3032836 | C peptide [Moles/volume] in Serum or Plasma --fasting | LOINC | TRUE | nmol/L | 0.931 | 0 |
| 3010989 | Calcitonin [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.927 | 111,180 |
| 3014157 | Somatotropin [Mass/volume] in Serum or Plasma --baseline | LOINC | TRUE | ug/L | 0.926 | 3,820 |
| 3049183 | Collagen crosslinked C-telopeptide [Mass/volume] in Urine | LOINC | TRUE | ug/L | 0.924 | 0 |
| 1616938 | Parathyrin.intact [Moles/volume] in Body fluid | LOINC | TRUE | pmol/L | 0.921 | 0 |
| 3050084 | Parathyrin [Mass/volume] in Serum or Plasma --pre dose calcium | LOINC | TRUE | ng/L | 0.918 | 0 |
| 36303407 | Parathyrin.intact goal [Mass/volume] Serum or Plasma | LOINC | TRUE |  | 0.917 | 0 |
| 3028961 | Parathyrin.intact [Mass/volume] in Serum or Plasma --5th specimen | LOINC | TRUE | ng/L | 0.917 | 0 |
| 3030413 | Parathyrin.intact [Mass/volume] in Serum or Plasma --4th specimen | LOINC | TRUE | ng/L | 0.915 | 0 |
| 3040757 | Calcium [Moles/volume] in Serum or Plasma --baseline | LOINC | TRUE | mmol/L | 0.912 | 0 |
| 3008440 | Collagen crosslinked N-telopeptide [Moles/volume] in Serum | LOINC | TRUE | umol/L | 0.912 | 35,490 |
| 646521 | Somatotropin [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.911 | 0 |
| 40761970 | Somatotropin [Mass/volume] in Serum or Plasma --31st specimen | LOINC | TRUE | ug/L | 0.911 | 0 |
| 3011904 | Phosphate [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.909 | 54,640,470 |
| 3029258 | Somatotropin [Units/volume] in Serum or Plasma --1 AM specimen | LOINC | TRUE | 10*-3.[iU]/L | 0.907 | 0 |
| 3030808 | C peptide [Moles/volume] in Serum or Plasma --6th specimen | LOINC | TRUE | nmol/L | 0.907 | 0 |
| 40762042 | Somatotropin [Mass/volume] in Serum or Plasma --12th specimen | LOINC | TRUE | ug/L | 0.907 | 0 |
| 3041066 | Chromogranin A [Mass/volume] in Body fluid | LOINC | TRUE | ug/L | 0.907 | 0 |
| 40761978 | Somatotropin [Mass/volume] in Serum or Plasma --21st specimen | LOINC | TRUE | ug/L | 0.906 | 0 |
| 3030298 | C peptide [Moles/volume] in Serum or Plasma --1st specimen | LOINC | TRUE | nmol/L | 0.905 | 0 |
| 3006906 | Calcium [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.904 | 385,861,400 |
| 3029605 | C peptide [Moles/volume] in Serum or Plasma --5th specimen | LOINC | TRUE | nmol/L | 0.904 | 0 |
| 3028054 | Vasoactive intestinal peptide [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.904 | 17,460 |
| 3050769 | C peptide [Moles/volume] in Serum or Plasma --pre dose glucose | LOINC | TRUE | nmol/L | 0.904 | 0 |
| 3021347 | Calcium.ionized [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.904 | 1,440,160 |
| 40761971 | Somatotropin [Mass/volume] in Serum or Plasma --30th specimen | LOINC | TRUE | ug/L | 0.903 | 0 |
| 40761939 | Somatotropin [Mass/volume] in Serum or Plasma --19th specimen | LOINC | TRUE | ug/L | 0.903 | 0 |
| 40761976 | Somatotropin [Mass/volume] in Serum or Plasma --23rd specimen | LOINC | TRUE | ug/L | 0.903 | 0 |
| 40761937 | Somatotropin [Mass/volume] in Serum or Plasma --24th specimen | LOINC | TRUE | ug/L | 0.903 | 0 |
| 3030208 | C peptide [Moles/volume] in Serum or Plasma --7th specimen | LOINC | TRUE | nmol/L | 0.902 | 0 |
| 3029593 | C peptide [Moles/volume] in Serum or Plasma --3rd specimen | LOINC | TRUE | nmol/L | 0.902 | 0 |
| 40759040 | C peptide [Moles/volume] in Serum or Plasma --post meal | LOINC | TRUE | nmol/L | 0.901 | 0 |
| 3032176 | Somatotropin [Units/volume] in Serum or Plasma --10 PM specimen | LOINC | TRUE | 10*-3.[iU]/L | 0.900 | 0 |
| 3028953 | Somatotropin [Units/volume] in Serum or Plasma --12 PM specimen | LOINC | TRUE | 10*-3.[iU]/L | 0.898 | 0 |
| 40761054 | Collagen crosslinked C-telopeptide [Mass/volume] in 24 hour Urine | LOINC | TRUE | ng/L | 0.897 | 0 |
| 645212 | Chromogranin A [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.897 | 0 |
| 37172556 | Vasoactive intestinal peptide molar concentration in plasma | SNOMED | TRUE |  | 0.896 | 0 |
| 3030425 | Somatotropin [Units/volume] in Serum or Plasma --10:30 PM specimen | LOINC | TRUE | 10*-3.[iU]/L | 0.896 | 0 |
| 37473900 | Chromogranin A mass concentration in serum | SNOMED | FALSE |  | 0.893 | 0 |
| 3029050 | Somatotropin [Units/volume] in Serum or Plasma --1:30 am specimen | LOINC | TRUE | 10*-3.[iU]/L | 0.893 | 0 |
| 3044942 | Collagen crosslinked N-telopeptide [Mass/volume] in Urine | LOINC | TRUE | ug/L | 0.893 | 4,680 |
| 3033036 | Somatotropin [Units/volume] in Serum or Plasma --12:30 PM specimen | LOINC | TRUE | 10*-3.[iU]/L | 0.892 | 0 |
| 44816885 | Collagen crosslinked C-telopeptide [Z-score] in Serum or Plasma | LOINC | TRUE | 1 | 0.890 | 0 |
| 3034504 | Parathyrin.C-terminal [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 0.889 | 0 |
| 3052201 | Parathyrin.intact [Moles/volume] in Serum or Plasma --5 minutes post excision | LOINC | TRUE | pmol/L | 0.889 | 0 |
| 3018913 | Phosphate [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.887 | 0 |
| 3005162 | Calcium [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.885 | 5,232,020 |
| 645187 | Iron [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.884 | 0 |
| 3009237 | Chromogranin A [Units/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | [arb'U]/L | 0.883 | 7,790 |
| 40761986 | Calcitonin [Mass/volume] in Serum or Plasma --baseline | LOINC | TRUE | ng/L | 0.878 | 0 |
| 37151702 | Chromogranin A molar concentration in serum | SNOMED | TRUE |  | 0.875 | 0 |
| 40762631 | Calcitonin [Moles/volume] in Serum or Plasma --post XXX challenge | LOINC | TRUE | pmol/L | 0.875 | 0 |
| 3013294 | Phosphate [Moles/volume] in Specimen | LOINC | TRUE | mmol/L | 0.871 | 3,840 |
| 3013806 | Calcium [Moles/volume] in Specimen | LOINC | TRUE | mmol/L | 0.870 | 30,270 |
| 37171010 | Vasoactive intestinal peptide mass concentration in plasma | SNOMED | TRUE |  | 0.868 | 0 |
| 3043948 | Calcium [Moles/volume] in Serum or Plasma --pre XXX challenge | LOINC | TRUE | mmol/L | 0.866 | 0 |
| 3039628 | Collagen crosslinked C-telopeptide [Mass/time] in 24 hour Urine | LOINC | TRUE | mg/(24.h) | 0.862 | 0 |
| 37172763 | Chromogranin A molar concentration in plasma | SNOMED | TRUE |  | 0.862 | 0 |
| 3046728 | Iron [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.861 | 2,930 |
| 3010424 | Ferritin [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 0.859 | 132,980 |
| 3032543 | Calcium [Moles/volume] in Venous blood | LOINC | TRUE | mmol/L | 0.857 | 0 |
| 3004064 | Calcium [Moles/volume] corrected for total protein in Serum or Plasma | LOINC | TRUE | mmol/L | 0.857 | 439,500 |
| 40759093 | Phosphate [Moles/volume] in Serum or Plasma --post dialysis | LOINC | TRUE | mmol/L | 0.856 | 0 |
| 646465 | Collagen crosslinked C-telopeptide [Measurement] in Urine | LOINC | FALSE |  | 0.855 | 0 |
| 649431 | Phosphate [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.855 | 0 |
| 3020059 | Calcium [Moles/volume] corrected for albumin in Serum or Plasma | LOINC | TRUE | mmol/L | 0.855 | 2,606,180 |
| 3029693 | Calcitonin [Mass/volume] in Serum or Plasma --5th specimen | LOINC | TRUE | ng/L | 0.853 | 0 |
| 37172253 | Collagen N-telopeptide fragments mass concentration in serum | SNOMED | TRUE |  | 0.853 | 0 |
| 40762332 | Chromogranin A [Units/volume] in Body fluid | LOINC | TRUE | [arb'U]/L | 0.852 | 0 |
| 3029392 | Calcitonin [Mass/volume] in Serum or Plasma --3rd specimen | LOINC | TRUE | ng/L | 0.847 | 0 |
| 46236276 | Calcitonin [Moles/volume] in Serum or Plasma --1 minute post XXX challenge | LOINC | TRUE | pmol/L | 0.847 | 0 |
| 647560 | Vasoactive intestinal peptide [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.846 | 0 |
| 3021862 | Iron [Interpretation] in Serum or Plasma | LOINC | TRUE |  | 0.845 | 78,030 |
| 3030722 | Calcitonin [Mass/volume] in Serum or Plasma --6th specimen | LOINC | TRUE | ng/L | 0.845 | 0 |
| 3030197 | Calcitonin [Mass/volume] in Serum or Plasma --1st specimen | LOINC | TRUE | ng/L | 0.845 | 0 |
| 3029418 | Calcitonin [Mass/volume] in Serum or Plasma --7th specimen | LOINC | TRUE | ng/L | 0.844 | 0 |
| 3032491 | Iron [Mass/volume] in Serum or Plasma --1st specimen | LOINC | TRUE | ug/L | 0.842 | 0 |
| 3002903 | Transferrin [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.840 | 35,660 |
| 3052662 | Ceruloplasmin [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.839 | 0 |
| 3039416 | Vasoactive intestinal peptide [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.835 | 0 |
| 37169922 | Vasoactive intestinal peptide mass concentration in serum | SNOMED | TRUE |  | 0.834 | 0 |
| 3031053 | Iron [Mass/volume] in Serum or Plasma --5th specimen | LOINC | TRUE | ug/L | 0.833 | 0 |
| 3026160 | Phosphate [Moles/volume] in Body fluid | LOINC | TRUE | mmol/L | 0.832 | 0 |
| 3004706 | Phosphoserine [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.828 | 4,340 |
| 37163397 | Chromogranin B molar concentration in serum | SNOMED | TRUE |  | 0.826 | 0 |
| 3022229 | Phosphate [Moles/volume] in Urine | LOINC | TRUE | mmol/L | 0.825 | 16,340 |
| 3010421 | pH of Blood | LOINC | TRUE | [pH] | 0.820 | 3,403,090 |
| 40762318 | Chromogranin A [Units/volume] in Cerebral spinal fluid | LOINC | TRUE | [arb'U]/L | 0.818 | 0 |
| 37173001 | Vasoactive intestinal polypeptide mass concentration in serum | SNOMED | TRUE |  | 0.817 | 0 |
| 40758334 | Vasoactive intestinal peptide [Mass/volume] in Cerebral spinal fluid | LOINC | TRUE | ng/L | 0.816 | 0 |
| 3018329 | Vasoactive intestinal peptide [Mass/time] in 24 hour Urine | LOINC | TRUE | ng/(24.h) | 0.801 | 0 |
| 3018672 | pH of Body fluid | LOINC | TRUE | [pH] | 0.762 | 3,876,790 |
| 3009343 | pH of Capillary blood | LOINC | TRUE | [pH] | 0.758 | 682,320 |
| 3012544 | pH of Venous blood | LOINC | TRUE | [pH] | 0.751 | 1,537,530 |
| 1616438 | pH of Central venous blood | LOINC | TRUE | [pH] | 0.738 | 0 |
| 3019977 | pH of Arterial blood | LOINC | TRUE | [pH] | 0.732 | 28,990,570 |
| 40491344 | Measurement of pH of serum or plasma of fetal blood specimen | SNOMED | TRUE |  | 0.732 | 0 |
| 3038908 | pH of Blood product unit | LOINC | TRUE | [pH] | 0.730 | 0 |
| 3012388 | pH of Mixed venous blood | LOINC | TRUE | [pH] | 0.729 | 409,190 |
| 40485069 | Measurement of pH of plasma of arterial blood specimen at 37 degrees Celsius | SNOMED | TRUE |  | 0.728 | 0 |
| 3019225 | pH of Specimen | LOINC | TRUE | [pH] | 0.713 | 881,140 |
| 3030171 | Hydrogen ion [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.712 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 889 | fp-ca | mmol/l | mmol/l | 64672 | 31052 | 99% | name+unit+values | 0 | [2.2, 2.26, 2.29, 2.33, 2.35, 2.38, 2.42, 2.45, 2.51] | AF[2.15,2.51] AM[2.15,2.51] MF[2.15,2.52] MM[2.15,2.51] | N[5563];A[8916];L[298];H[712] | fP-Kalsium | Fasting plasma |  | Calcium [Moles/volume] in Serum or Plasma |
| 890 | fp-ca |  |  | 417 | 397 | 1% | name | 100 |  | AF[2.15,2.51] AM[2.15,2.51] | N[22];A[7] | fP-Kalsium | Fasting plasma |  | Calcium [Moles/volume] in Serum or Plasma |
| 891 | fp-cga | nmol/l | nmol/l | 10783 | 3352 | 95% | name+unit+values | 0.04 | [0.7, 1, 1.7, 2.2, 2.7, 3.4, 4.4, 7.5, 18.1] | AF[0,2.49] AM[0,2.48] MM[,2.58] | N[2820];A[4233];H[1292] | fP-Kromograniini A | Fasting plasma |  | Chromogranin A [Moles/volume] in Serum or Plasma |
| 892 | fp-cga |  |  | 621 | 405 | 5% | name+values | 76.97 | [1.9, 2.3, 2.5, 2.9, 3.1, 3.7, 4.5, 5.8, 8] | AF[,2.95] AM[,2.88] | N[82];A[133];H[19] | fP-Kromograniini A | Fasting plasma |  | Chromogranin A [Moles/volume] in Serum or Plasma |
| 893 | fp-ctx | ug/l | ug/l | 1474 | 889 | 74% | name+unit+values | 0.34 | [0.09, 0.14, 0.19, 0.25, 0.3, 0.38, 0.48, 0.61, 0.82] | AF[0,0.73] | N[283];A[89];H[15] |  | Fasting plasma |  | Collagen crosslinked C-telopeptide [Mass/volume] in Serum or Plasma |
| 894 | fp-ctx |  |  | 493 | 375 | 25% | name+values | 17.04 | [0.11, 0.19, 0.26, 0.33, 0.41, 0.53, 0.63, 0.86, 1.5] | AF[0.15,5.93] AM[0.12,0.79] | N[60];A[66];L[10];H[10] |  | Fasting plasma |  | Collagen crosslinked C-telopeptide [Mass/volume] in Serum or Plasma |
| 895 | fp-fe | umol/l | umol/l | 170684 | 63198 | 99% | name+unit+values | 0.03 | [5, 7, 8.7, 10.3, 11.9, 13.6, 15.5, 18, 22] | AF[9,34] AM[9,34] MF[8.76,33.21] MM[8.82,33.31] | N[49631];A[32146];L[22762];H[1108] | fP-Rauta | Fasting plasma |  | Iron [Moles/volume] in Serum or Plasma |
| 896 | fp-fe |  |  | 1548 | 1267 | 1% | name | 100 |  | AF[9,34] AM[9,33.99] | N[38];A[19];L[13] | fP-Rauta | Fasting plasma |  | Iron [Moles/volume] in Serum or Plasma |
| 897 | fp-ph |  |  | 1029 | 558 | 100% | name+values | 0.39 | [7.33, 7.35, 7.36, 7.37, 7.38, 7.39, 7.4, 7.41, 7.43] |  | N[22] |  | Fasting plasma |  | pH of Plasma |
| 898 | fp-pi | mmol/l | mmol/l | 197986 | 35518 | 99% | name+unit+values | 0.09 | [0.78, 0.9, 0.99, 1.07, 1.15, 1.24, 1.37, 1.54, 1.84] | AF[0.76,1.41] AM[0.71,1.27] MF[0.93,1.57] MM[1.03,1.7] | N[20309];A[67993];L[2280];H[6880] | fP-Fosfaatti, epäorgaaninen | Fasting plasma |  | Phosphate [Moles/volume] in Serum or Plasma |
| 899 | fp-pi |  |  | 1610 | 1089 | 1% | name | 100 |  | AF[0.76,1.41] AM[0.71,1.28] | N[20];A[36] | fP-Fosfaatti, epäorgaaninen | Fasting plasma |  | Phosphate [Moles/volume] in Serum or Plasma |
| 900 | fp-pth | ng/l | ng/l | 143203 | 34759 | 79% | name+unit+values | 0 | [32, 48, 64, 80, 100, 128, 169, 239, 390] | AF[16.1,72.11] AM[16.23,72.26] MF[16.49,73.81] MM[16.63,74.45] | N[17267];A[61404];L[1304];H[34211];HH[50] | fP-Parathormoni | Fasting plasma |  | Parathyrin.intact [Mass/volume] in Serum or Plasma |
| 901 | fp-pth | pmol/l | pmol/l | 33183 | 9376 | 18% | name+unit+values | 0.24 | [3.7, 5, 6.5, 8.2, 10.5, 13.6, 18.6, 27.1, 44] | AF[1.73,7.49] AM[1.64,7.07] MF[1.6,6.9] MM[1.6,6.9] | N[1714];A[16851];L[135];H[5364] | fP-Parathormoni | Fasting plasma |  | Parathyrin.intact [Moles/volume] in Serum or Plasma |
| 902 | fp-pth |  |  | 4086 | 2302 | 2% | name | 100 |  | AF[13.87,61.96] AM[13.72,61.11] MF[15.16,67.56] MM[14.31,63.51] | N[95];A[1316];L[469] | fP-Parathormoni | Fasting plasma |  | Parathyrin.intact [Mass/volume] in Serum or Plasma |
| 903 | fp-vip | pmol/l | pmol/l | 434 | 310 | 87% | name+unit+values | 1.38 | [5.4, 7.8, 9.7, 11, 12, 14, 16, 20, 27] | AF[0.15,23.41] AM[0,23] | N[106];A[38] | fP-Vasoaktiivinen intestinaalinen peptidi | Fasting plasma |  | Vasoactive intestinal peptide [Moles/volume] in Plasma |
| 904 | fp-vip |  |  | 65 | 59 | 13% | name | 83.08 |  |  | N[12] | fP-Vasoaktiivinen intestinaalinen peptidi | Fasting plasma |  | Vasoactive intestinal peptide [Moles/volume] in Plasma |
| 905 | fs-ca | mmol/l | mmol/l | 1580 | 1112 | 99% | name+unit+values | 0 | [2.25, 2.3, 2.33, 2.36, 2.39, 2.41, 2.44, 2.47, 2.52] | AF[2.15,2.51] | N[8];A[157];H[37] |  | Fasting serum |  | Calcium [Moles/volume] in Serum or Plasma |
| 906 | fs-cga | nmol/l | nmol/l | 6435 | 1973 | 95% | name+unit+values | 0.22 | [0.7, 0.9, 1.2, 1.4, 1.9, 2.5, 3.4, 5.3, 12.9] | AF[0.1,2.1] AM[0,2.1] | N[169];A[2483];H[159] | fS-Kromograniini A | Fasting serum |  | Chromogranin A [Moles/volume] in Serum or Plasma |
| 907 | fs-cga | ug/l | ug/l | 11 | 9 | 0% | name+unit | 0 |  |  |  | fS-Kromograniini A | Fasting serum |  | Chromogranin A [Mass/volume] in Serum or Plasma |
| 908 | fs-ct | pmol/l | pmol/l | 660 | 116 | 60% | name+unit+values | 2.42 | [1.5, 3.8, 8.6, 18.8, 38.9, 80, 173.1, 298, 1121] |  | N[16];A[409];H[112] | fS-Kalsitoniini | Fasting serum | Confirmation, confirmatory test | Calcitonin [Moles/volume] in Serum or Plasma |
| 909 | fs-ct |  |  | 444 | 243 | 40% | name | 94.37 |  | AF[,1.5] | N[82];A[24] | fS-Kalsitoniini | Fasting serum | Confirmation, confirmatory test | Calcitonin [Moles/volume] in Serum or Plasma |
| 910 | fs-fe | umol/l | umol/l | 44959 | 21495 | 97% | name+unit+values | 0 | [5, 7.5, 9, 11, 13, 15, 17, 20, 24] | AF[9,34] AM[9,34] MF[8.87,33.57] MM[8.71,33.14] | N[4910];A[11156];L[1320];H[209] | fS-Rauta | Fasting serum |  | Iron [Moles/volume] in Serum or Plasma |
| 911 | fs-fe |  |  | 1241 | 816 | 3% | name+values | 52.86 | [5, 7, 9, 10, 12, 13.4, 15, 18, 23] | AF[9,34] AM[9,34] | N[293];A[344];AA[22];L[32] | fS-Rauta | Fasting serum |  | Iron [Moles/volume] in Serum or Plasma |
| 912 | fs-gh | mu/l | mu/l | 238 | 92 | 4% | name+unit+values | 0 | [0.43, 0.61, 0.84, 1.17, 1.61, 2.63, 3.61, 5.46, 19.3] | AF[0,14.3] |  | fS-Kasvuhormoni | Fasting serum |  | Somatotropin [Units/volume] in Serum or Plasma |
| 913 | fs-gh | ug/l | ug/l | 4555 | 1662 | 85% | name+unit+values | 1.45 | [0.1, 0.19, 0.32, 0.51, 0.76, 1.17, 1.75, 2.86, 5.01] | AF[0.12,9.72] AM[0.05,2.53] | N[721];A[235];L[12];H[46] | fS-Kasvuhormoni | Fasting serum |  | Somatotropin [Mass/volume] in Serum or Plasma |
| 914 | fs-ph | ph | ph | 33046 | 9444 | 100% | name+unit+values | 0 | [7.34, 7.36, 7.37, 7.38, 7.39, 7.4, 7.41, 7.42, 7.44] | AF[7.32,7.42] AM[7.32,7.42] MM[7.32,7.42] | N[241];A[814] |  | Fasting serum |  | pH of Serum or Plasma |
| 915 | fs-ph |  |  | 87 | 73 | 0% | name | 100 |  | AM[7.32,7.42] | N[6] |  | Fasting serum |  | pH of Serum or Plasma |
| 916 | fs-pi | mmol/l | mmol/l | 3171 | 2458 | 100% | name+unit+values | 0 | [0.91, 0.99, 1.04, 1.09, 1.14, 1.18, 1.23, 1.29, 1.38] | AF[0.85,1.5] AM[0.75,1.41] | N[1643];A[46];L[101];H[84] | fS-Fosfaatti, epäorgaaninen | Fasting serum |  | Phosphate [Moles/volume] in Serum or Plasma |
| 917 | fs-pp | pmol/l | pmol/l | 1224 | 500 | 77% | name+unit+values | 0.33 | [17.2, 24.5, 31.7, 40, 49.1, 64.8, 80.4, 112, 161] | AF[0,100] AM[0,100] | N[265];A[192];H[91] | fS-Haimaperäinen peptidi | Fasting serum |  | C peptide [Moles/volume] in Serum or Plasma |
| 918 | fs-pp |  |  | 365 | 174 | 23% | name | 100 |  | AF[,100] AM[,100] | N[87];A[17] | fS-Haimaperäinen peptidi | Fasting serum |  | C peptide [Moles/volume] in Serum or Plasma |

