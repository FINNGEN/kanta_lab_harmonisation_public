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
Here is group 161.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3020460 | C reactive protein [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 1.000 | 19,578,100 |
| 3051387 | C reactive protein [Mass/volume] in Capillary blood | LOINC | TRUE | mg/L | 1.000 | 164,060 |
| 3010156 | C reactive protein [Mass/volume] in Serum or Plasma by High sensitivity method | LOINC | TRUE | mg/L | 1.000 | 6,953,000 |
| 3014521 | Porphyrins [Mass/time] in 24 hour Urine | LOINC | TRUE | ug/(24.h) | 1.000 | 5,080 |
| 3009201 | Thyrotropin [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*-3.[iU]/L | 1.000 | 78,070,970 |
| 3027231 | Wheat IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 500,840 |
| 1091617 | C reactive protein [Mass/volume] in Serum, Plasma or Blood | LOINC | TRUE | mg/L | 0.966 | 0 |
| 3015137 | Wheat dust IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.960 | 0 |
| 3026097 | Wheat IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.954 | 2,330 |
| 40760089 | Porphyrins [Mass/volume] in 24 hour Urine | LOINC | TRUE | ug/L | 0.954 | 0 |
| 648440 | Wheat IgE Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.945 | 0 |
| 3002329 | Wheat smut IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.940 | 3,060 |
| 3016377 | Wheat Bran IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.933 | 6,220 |
| 3023399 | Thyrotropin [Units/volume] in Blood | LOINC | TRUE | 10*-3.[iU]/L | 0.933 | 103,253,800 |
| 3039542 | Porphyrins [Moles/time] in 24 hour Urine | LOINC | TRUE | nmol/(24.h) | 0.932 | 0 |
| 42870365 | C reactive protein [Mass/volume] in Blood by High sensitivity method | LOINC | TRUE | mg/L | 0.931 | 2,422,920 |
| 3027827 | Cultivated Wheat IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.927 | 57,540 |
| 46234771 | C reactive protein [Moles/volume] in Serum or Plasma by High sensitivity method | LOINC | TRUE | nmol/L | 0.921 | 1,340 |
| 46234770 | C reactive protein [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.918 | 0 |
| 37171766 | Porphyrin mass concentration in 24 hr urine | SNOMED | TRUE |  | 0.916 | 0 |
| 3006373 | Porphyrins [Mass/time] in 24 hour Stool | LOINC | TRUE | ug/(24.h) | 0.916 | 0 |
| 3007502 | Uroporphyrin [Mass/time] in 24 hour Urine | LOINC | TRUE | ug/(24.h) | 0.916 | 47,880 |
| 647451 | Wheat IgG Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.908 | 0 |
| 3023552 | Hexacarboxylporphyrin [Mass/time] in 24 hour Urine | LOINC | TRUE | ug/(24.h) | 0.907 | 9,450 |
| 3039291 | Wheat IgE Ab/IgE total in Serum | LOINC | TRUE | % | 0.907 | 0 |
| 3014508 | Pentacarboxylporphyrins [Mass/time] in 24 hour Urine | LOINC | TRUE | ug/(24.h) | 0.902 | 8,980 |
| 3012867 | Porphyrins [Presence] in 24 hour Urine | LOINC | TRUE |  | 0.902 | 0 |
| 3029921 | Porphyrins [Moles/volume] in 24 hour Urine | LOINC | TRUE | nmol/L | 0.901 | 0 |
| 648940 | C reactive protein [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.900 | 0 |
| 3015440 | Wheat Stem Rust IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.900 | 0 |
| 3035320 | C reactive protein [Mass/volume] in Body fluid | LOINC | TRUE | mg/L | 0.899 | 3,540,080 |
| 3016735 | Thyrotropin Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.898 | 2,990 |
| 3027700 | Thyrotropin [Units/volume] in Serum or Plasma --baseline | LOINC | TRUE | 10*-3.[iU]/L | 0.893 | 0 |
| 1469985 | C reactive protein [Mass/volume] in Serum, Plasma or Blood by Rapid immunoassay | LOINC | TRUE | mg/L | 0.888 | 0 |
| 647250 | Thyrotropin [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.884 | 0 |
| 3019025 | Thyrotropin.long acting [Units/volume] in Serum or Plasma | LOINC | TRUE | mol/L | 0.884 | 0 |
| 3028766 | C reactive protein [Titer] in Serum or Plasma | LOINC | TRUE | 1 | 0.881 | 59,270 |
| 3029985 | Thyrotropin [Units/volume] in Serum or Plasma --1st specimen | LOINC | TRUE | 10*-3.[iU]/L | 0.872 | 0 |
| 3000965 | C reactive protein [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.870 | 131,460 |
| 3030198 | Thyrotropin [Units/volume] in Serum or Plasma --5th specimen | LOINC | TRUE | 10*-3.[iU]/L | 0.869 | 0 |
| 3047203 | Thyrotropin [Units/volume] in Serum or Plasma --1 hour post dose TRH | LOINC | TRUE | 10*-3.[iU]/L | 0.866 | 0 |
| 3030538 | Thyrotropin [Units/volume] in Serum or Plasma --4th specimen | LOINC | TRUE | 10*-3.[iU]/L | 0.866 | 0 |
| 3034254 | C reactive protein [Quintile] in Serum or Plasma by High sensitivity method | LOINC | TRUE |  | 0.840 | 5,440 |
| 40762274 | C reactive protein [Mass/volume] in Cerebral spinal fluid by High sensitivity method | LOINC | TRUE | mg/L | 0.837 | 0 |
| 1988606 | C reactive protein [Units/volume] in Body fluid | LOINC | TRUE | [arb'U]/L | 0.822 | 0 |
| 3044417 | C reactive protein [Mass/volume] in Cerebral spinal fluid | LOINC | TRUE | mg/L | 0.815 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 4515 | b-crp | mg/l | mg/l | 5771 | 2963 | 54% | name+unit+values | 0 | [5, 7, 9, 13, 17, 24, 35, 54, 89] | AF[0,9.97] AM[0,9.99] | N[705];A[2020] |  | Blood |  | C reactive protein [Mass/volume] in Serum or Plasma |
| 4516 | b-crp |  |  | 4882 | 3242 | 46% | name | 100 |  | AF[0,9.97] AM[0,9.98] | N[1071];A[50] |  | Blood |  | C reactive protein [Mass/volume] in Blood |
| 4517 | cb-crp |  | mg/l | 5408 | 1445 | 100% | name+unit+values | 37.59 | [6, 9, 12, 16, 23, 32, 44, 65, 95] |  |  |  | Capillary blood |  | C reactive protein [Mass/volume] in Capillary blood |
| 4518 | cb-crp(qr) | mg/l | mg/l | 3605 | 1138 | 64% | name+unit+values | 0.08 | [6, 8, 10, 14, 19, 25, 35, 50, 81] | AF[0,10] | N[1087];A[2518] |  | Capillary blood |  | C reactive protein [Mass/volume] in Capillary blood |
| 4519 | cb-crp(qr) |  |  | 2040 | 923 | 36% | name | 100 |  | AF[0,10] | N[2011];A[29] |  | Capillary blood |  | C reactive protein [Mass/volume] in Capillary blood |
| 4520 | cp-crp-lb | mg/l | mg/l | 247 | 127 | 66% | name+unit+values | 0 | [6, 8.8, 12, 17, 24, 34, 46, 67, 93] |  | A[212] |  |  |  | C reactive protein [Mass/volume] in Serum or Plasma |
| 4521 | cp-crp-lb |  |  | 128 | 92 | 34% | name | 100 |  |  | A[38] |  |  |  | C reactive protein [Mass/volume] in Serum or Plasma |
| 4522 | du-6c-porf |  |  | 6 | 6 | 100% | name | 100 |  |  |  |  | 24-hour urine |  | Porphyrins [Mass/time] in 24 hour Urine |
| 4523 | fp-crp | mg/l | mg/l | 518 | 173 | 29% | name+unit+values | 0 | [14, 18, 26, 35, 46, 56, 74, 109, 154] | AF[,10] AM[,10] | A[431] |  | Fasting plasma |  | C reactive protein [Mass/volume] in Serum or Plasma |
| 4524 | fp-crp |  |  | 1249 | 571 | 71% | name | 100 |  | AF[,10] AM[,10] |  |  | Fasting plasma |  | C reactive protein [Mass/volume] in Serum or Plasma |
| 4525 | p-crp | mg/l | mg/l | 4564989 | 340924 | 70% | name+unit+values | 0.62 | [3, 5, 8, 13, 21, 33, 51, 79, 131] | AF[0,6.45] AM[0,6.44] MF[0,4.94] MM[0,4.5] | N[181939];A[2208705];AA[94];H[1157718];HH[117780] | P -C-reaktiivinen proteiini | Plasma |  | C reactive protein [Mass/volume] in Serum or Plasma |
| 4526 | p-crp |  |  | 1964379 | 318518 | 30% | name | 100 |  | AF[0,5.62] AM[0,5.72] MF[0,4.72] MM[0,4.43] | N[645362];A[21452];H[1684];HH[15] | P -C-reaktiivinen proteiini | Plasma |  | C reactive protein [Mass/volume] in Serum or Plasma |
| 4527 | p-crp-hoi | mg/l | mg/l | 1174 | 336 | 75% | name+unit+values | 0 | [5, 7, 9.1, 14, 20, 30, 44, 66, 106] |  | A[533] |  | Plasma |  | C reactive protein [Mass/volume] in Serum or Plasma |
| 4528 | p-crp-hoi |  |  | 391 | 199 | 25% | name | 100 |  |  |  |  | Plasma |  | C reactive protein [Mass/volume] in Serum or Plasma |
| 4529 | p-crp-hy | mg/l | mg/l | 9241 | 5378 | 57% | name+unit+values | 0 | [7, 9, 12, 16, 21, 30, 42, 60, 94] | AF[0,10] AM[0,10] MF[0,10] MM[0,10] | A[3456];H[2217] |  | Plasma |  | C reactive protein [Mass/volume] in Serum or Plasma |
| 4530 | p-crp-hy |  |  | 6857 | 4518 | 43% | name | 100 |  | AF[0,10] AM[0,10] MF[0,10] MM[0,10] | A[116];H[8] |  | Plasma |  | C reactive protein [Mass/volume] in Serum or Plasma |
| 4531 | p-crp-o | mg/l | mg/l | 42193 | 22443 | 54% | name+unit+values | 0 | [6, 8, 11, 15, 21, 29, 41, 60, 93] | AF[1.21,16.97] AM[0.78,14.67] MF[1.84,10.78] MM[1.82,10.36] | N[4802];A[3353];L[457];H[24215] |  | Plasma | Qualitative test (also semi-quantitative) | C reactive protein [Mass/volume] in Serum or Plasma |
| 4532 | p-crp-o |  |  | 35794 | 21484 | 46% | name | 100 |  | AF[1.01,15.69] AM[0.78,14.67] MF[1.02,10.59] MM[1.67,10.3] | N[8647];A[169];L[1182];H[475] |  | Plasma | Qualitative test (also semi-quantitative) | C reactive protein [Mass/volume] in Serum or Plasma |
| 4533 | p-crp-oma | mg/l | mg/l | 1613 | 702 | 55% | name+unit+values | 0 | [6, 8, 11, 15, 20, 26, 35, 52, 83] | AF[0,10] AM[0,10] MF[0,10] MM[0,10] | N[301];H[1169] |  | Plasma |  | C reactive protein [Mass/volume] in Serum or Plasma |
| 4534 | p-crp-oma |  |  | 1306 | 763 | 45% | name | 100 |  | AF[0,10] AM[0,10] MF[0,10] MM[0,10] | N[578];H[22] |  | Plasma |  | C reactive protein [Mass/volume] in Serum or Plasma |
| 4535 | p-crp-p | mg/l | mg/l | 197 | 133 | 16% | name+unit+values | 0 | [1.2, 2.5, 4.6, 8.6, 15, 21, 30, 45, 70] | AF[,10] AM[,10] | A[107] |  | Plasma | Upright (standing) | C reactive protein [Mass/volume] in Serum or Plasma |
| 4536 | p-crp-p |  |  | 1066 | 588 | 84% | name+values | 29.27 | [4.3, 6, 9, 13, 18, 26, 37, 54, 89] | AF[,10] AM[,10] | A[489] |  | Plasma | Upright (standing) | C reactive protein [Mass/volume] in Serum or Plasma |
| 4537 | p-crp-poc | mg/l | mg/l | 281 | 142 | 52% | name+unit+values | 0 | [4.4, 8, 12, 17, 24, 35, 50, 70, 100] |  | A[45] |  | Plasma |  | C reactive protein [Mass/volume] in Serum or Plasma |
| 4538 | p-crp-poc |  |  | 257 | 150 | 48% | name+values | 46.3 | [1.3, 2.3, 3.8, 6, 9.4, 14, 27, 42, 79] |  |  |  | Plasma |  | C reactive protein [Mass/volume] in Serum or Plasma |
| 4539 | p-crp-vt | mg/l | mg/l | 10035 | 5126 | 67% | name+unit+values | 0.01 | [5, 7, 10, 14, 20, 28, 40, 60, 93] | AF[0,10] AM[0,10] MF[0,10] | N[143];A[4207] |  | Plasma |  | C reactive protein [Mass/volume] in Serum or Plasma |
| 4540 | p-crp-vt |  |  | 5023 | 3375 | 33% | name | 100 |  | AF[0,10] AM[0,10] MF[0,10] | N[265];A[75] |  | Plasma |  | C reactive protein [Mass/volume] in Serum or Plasma |
| 4541 | p-crp. | mg/l | mg/l | 761 | 332 | 73% | name+unit+values | 0 | [2, 4, 9, 13, 19, 27, 40, 62, 106] | AF[,10] | A[502] |  | Plasma |  | C reactive protein [Mass/volume] in Serum or Plasma |
| 4542 | p-crp. |  |  | 275 | 214 | 27% | name | 100 |  | AF[,10] AM[,10] |  |  | Plasma |  | C reactive protein [Mass/volume] in Serum or Plasma |
| 4543 | p-crphoi | mg/l | mg/l | 6246 | 3193 | 57% | name+unit+values | 0 | [6, 8, 12, 16, 22, 31, 45, 63, 97] | AF[,8] AM[,8] MF[,8] MM[,8] | A[4021];H[27] |  | Plasma |  | C reactive protein [Mass/volume] in Serum or Plasma |
| 4544 | p-crphoi |  |  | 4708 | 2741 | 43% | name+values | 95.92 | [9, 12, 16, 21, 28, 32, 40, 59, 91] | AF[,8] AM[,8] MF[,8] MM[,8] | N[14] |  | Plasma |  | C reactive protein [Mass/volume] in Serum or Plasma |
| 4545 | p-crpos | mg/l | mg/l | 385 | 230 | 60% | name+unit+values | 1.56 | [7, 9, 12, 15, 21, 29, 37, 57, 81] |  | A[280] |  | Plasma |  | C reactive protein [Mass/volume] in Serum or Plasma |
| 4546 | p-crpos |  |  | 259 | 180 | 40% | name | 100 |  |  |  |  | Plasma |  | C reactive protein [Mass/volume] in Serum or Plasma |
| 4547 | p-hs-crp | mg/l | mg/l | 1316 | 502 | 95% | name+unit+values | 0 | [0.3, 0.5, 0.7, 1, 1.3, 1.8, 2.55, 3.8, 6.2] | AF[0,3] AM[0,3] | A[287];H[54] |  | Plasma |  | C reactive protein [Mass/volume] in Serum or Plasma by High sensitivity method |
| 4548 | p-hs-crp |  |  | 66 | 53 | 5% | name | 81.82 |  |  | A[11] |  | Plasma |  | C reactive protein [Mass/volume] in Serum or Plasma by High sensitivity method |
| 4549 | s-crp-o | mg/l | mg/l | 4416 | 2387 | 55% | name+unit+values | 0 | [5, 5, 7, 10, 13, 19, 28, 44, 76] | AF[0.01,8.98] AM[0,8.55] | N[1006];A[696];H[804] | S -C-reaktiivinen proteiini (kval) | Serum | Qualitative test (also semi-quantitative) | C reactive protein [Mass/volume] in Serum or Plasma |
| 4550 | s-crp-o |  |  | 3326 | 2207 | 41% | name | 100 |  | AF[0.06,9.76] AM[0,9.12] MF[0,10] | N[700];A[6];L[266] | S -C-reaktiivinen proteiini (kval) | Serum | Qualitative test (also semi-quantitative) | C reactive protein [Mass/volume] in Serum or Plasma |
| 4551 | s-hs-crp | mg/l | mg/l | 8813 | 3829 | 94% | name+unit+values | 0.05 | [0.31, 0.5, 0.73, 1, 1.38, 1.93, 2.79, 4.47, 8.13] | AF[0.05,3] AM[0.05,2.5] | N[1986];A[1035];H[1555] |  | Serum |  | C reactive protein [Mass/volume] in Serum or Plasma by High sensitivity method |
| 4552 | s-hs-crp |  |  | 537 | 384 | 6% | name+values | 75.98 | [0.3, 0.5, 0.81, 1.04, 1.4, 1.79, 2.79, 4.35, 9.6] | AF[0.05,3] AM[0.05,2.5] | N[38];A[46] |  | Serum |  | C reactive protein [Mass/volume] in Serum or Plasma by High sensitivity method |
| 4553 | s-hscrp | mg/l | mg/l | 1048 | 892 | 95% | name+unit+values | 0 | [0.3, 0.5, 0.7, 0.9, 1.2, 1.58, 2.2, 3.34, 5.9] | AF[0.59,2.91] AM[0.21,2.89] | N[562];A[16];H[148] | S -C-reaktiivinen proteiini, herkkä menetelmä | Serum |  | C reactive protein [Mass/volume] in Serum or Plasma by High sensitivity method |
| 4554 | s-hscrp |  |  | 53 | 50 | 5% | name | 100 |  |  | N[14];H[13] | S -C-reaktiivinen proteiini, herkkä menetelmä | Serum |  | C reactive protein [Mass/volume] in Serum or Plasma by High sensitivity method |
| 4555 | tth-screen |  |  | 64145 | 47720 | 100% | name | 100 |  |  |  |  |  |  | Thyrotropin [Units/volume] in Serum or Plasma |
| 4556 | vehnä,ruok | u/ml | u/ml | 43 | 40 | 23% | name+unit | 2.33 |  |  |  |  |  |  | Wheat IgE Ab [Units/volume] in Serum |
| 4557 | vehnä,ruok |  |  | 144 | 143 | 77% | name | 90.28 |  |  | A[14] |  |  |  | Wheat IgE Ab [Units/volume] in Serum |

