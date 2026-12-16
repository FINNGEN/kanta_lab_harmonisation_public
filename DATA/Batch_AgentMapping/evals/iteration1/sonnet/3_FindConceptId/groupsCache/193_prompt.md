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
Here is group 193.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3043745 | Rheumatoid factor [Presence] in Serum | LOINC | TRUE |  | 1.000 | 580,460 |
| 3021614 | Rheumatoid factor [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 3,621,630 |
| 3030625 | Rheumatoid factor IgG [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.968 | 37,100 |
| 3022632 | Rheumatoid factor IgM [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.962 | 53,760 |
| 3015688 | Rheumatoid factor [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[iU]/L | 0.942 | 38,810 |
| 1091917 | Rheumatoid factor [Units/volume] in Specimen | LOINC | TRUE | 10*3.[iU]/L | 0.934 | 0 |
| 3030930 | Rheumatoid factor IgA [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.933 | 43,860 |
| 3024763 | Rheumatoid factor [Units/volume] in Serum by Nephelometry | LOINC | TRUE | 10*3.[iU]/L | 0.931 | 199,410 |
| 3003095 | Rheumatoid factor [Units/volume] in Synovial fluid | LOINC | TRUE | 10*3.[iU]/L | 0.923 | 0 |
| 3016102 | Rheumatoid factor IgM [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[iU]/L | 0.912 | 58,790 |
| 3023800 | Rheumatoid factor [Units/volume] in Body fluid | LOINC | TRUE | 10*3.[iU]/L | 0.909 | 3,200 |
| 3022120 | Rheumatoid factor [Presence] in Body fluid | LOINC | TRUE |  | 0.887 | 0 |
| 3026797 | Rheumatoid factor [Titer] in Serum | LOINC | TRUE | 1 | 0.881 | 174,500 |
| 3012886 | Rheumatoid factor [Presence] in Serum by Latex agglutination | LOINC | TRUE |  | 0.880 | 190,790 |
| 1246796 | Rheumatoid factor in serum | SNOMED | TRUE |  | 0.879 | 0 |
| 646959 | Rheumatoid factor [Measurement] in Serum | LOINC | FALSE |  | 0.878 | 0 |
| 3042803 | Cryoglobulin Rheumatoid Factor [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.866 | 2,580 |
| 3018407 | Rheumatoid factor [Presence] in Serum by Sheep Cell Agglutination | LOINC | TRUE |  | 0.852 | 8,790 |
| 646400 | Rheumatoid factor IgM [Measurement] in Serum | LOINC | FALSE |  | 0.843 | 0 |
| 3009845 | Rheumatoid factor [Presence] in Synovial fluid by Latex agglutination | LOINC | TRUE |  | 0.798 | 0 |
| 3047029 | Rheumatoid factor [Titer] in Body fluid | LOINC | TRUE | 1 | 0.797 | 0 |
| 3045031 | Rheumatoid factor [Presence] in Body fluid by Latex agglutination | LOINC | TRUE |  | 0.797 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5491 | fp-reumafaktori,määritys |  |  | 28 | 26 | 82% | name | 100 |  |  | N[15] |  | Fasting plasma |  | Rheumatoid factor [Presence] in Plasma |
| 5492 | fs-reumafaktori,määritys | iu/ml | iu/ml | 12 | 12 | 15% | name+unit | 0 |  |  | N[6];A[6] |  | Fasting serum |  | Rheumatoid factor [Units/volume] in Serum |
| 5493 | fs-reumafaktori,määritys |  |  | 61 | 58 | 77% | name | 100 |  |  | N[61] |  | Fasting serum |  | Rheumatoid factor [Presence] in Serum |
| 5494 | fs-reumafaktori,määritys(kvant) | iu/ml | iu/ml | 9 | 9 | 12% | name+unit | 0 |  | AF[0,14] |  |  | Fasting serum |  | Rheumatoid factor [Units/volume] in Serum |
| 5495 | fs-reumafaktori,määritys(kvant) |  |  | 67 | 65 | 88% | name | 100 |  | AF[0,14] | N[67] |  | Fasting serum |  | Rheumatoid factor [Units/volume] in Serum |
| 5496 | p-reumafaktori | iu/ml | iu/ml | 1616 | 1459 | 29% | name+unit+values | 0 | [5, 6, 8, 10, 10.8, 12.1, 15, 22, 47.4] | AF[0,14] AM[0,14] | N[853];A[385];H[128] |  | Plasma |  | Rheumatoid factor [Units/volume] in Plasma |
| 5497 | p-reumafaktori | u/ml | u/ml | 82 | 81 | 1% | name+unit+values | 0 | [8, 9, 9, 10, 10, 11, 12, 15, 27] |  | N[62];A[20] |  | Plasma |  | Rheumatoid factor [Units/volume] in Plasma |
| 5498 | p-reumafaktori |  |  | 3823 | 3355 | 69% | name | 99.48 |  | AF[0,14] AM[0,14] | N[3206];H[7] |  | Plasma |  | Rheumatoid factor [Units/volume] in Plasma |
| 5499 | p-reumafaktori(pi) | iu/ml | iu/ml | 9 | 9 | 17% | name+unit | 0 |  |  |  |  | Plasma |  | Rheumatoid factor [Units/volume] in Plasma |
| 5500 | p-reumafaktori(pi) |  |  | 44 | 43 | 83% | name | 100 |  |  | N[44] |  | Plasma |  | Rheumatoid factor [Units/volume] in Plasma |
| 5501 | p-reumafaktori,määritys | iu/ml | iu/ml | 696 | 641 | 28% | name+unit+values | 0 | [6, 10, 11, 12, 13, 14, 16, 23, 50] | AF[0,15] AM[0,15] | N[307];A[228];H[7] |  | Plasma |  | Rheumatoid factor [Units/volume] in Plasma |
| 5502 | p-reumafaktori,määritys |  |  | 1763 | 1613 | 72% | name | 96.65 |  | AF[0,14] AM[0,14] | N[1397];A[33] |  | Plasma |  | Rheumatoid factor [Units/volume] in Plasma |
| 5503 | p-reumafaktori,rf |  |  | 615 | 555 | 58% | name | 100 |  | AF[0,14] AM[0,14] |  |  | Plasma |  | Rheumatoid factor [Units/volume] in Plasma |
| 5504 | reumafaktori | iu/ml | iu/ml | 126 | 113 | 22% | name+unit+values | 0 | [11, 13, 14, 17, 21, 27, 37, 57, 104] |  | A[87] |  |  |  | Rheumatoid factor [Units/volume] in Serum or Plasma |
| 5505 | reumafaktori |  |  | 451 | 433 | 78% | name | 100 |  | AF[0,] AM[0,] | N[34] |  |  |  | Rheumatoid factor [Units/volume] in Serum or Plasma |
| 5506 | reumafaktori(rf) | iu/ml | iu/ml | 16 | 16 | 100% | name+unit | 0 |  |  |  |  |  |  | Rheumatoid factor [Units/volume] in Serum or Plasma |
| 5507 | reumafaktori,määritys,seerumista | kiu/l | kiu/l | 148 | 140 | 52% | name+unit+values | 0 | [4, 5, 5, 6, 7, 9, 13, 20, 42] |  | A[33];H[10] |  |  |  | Rheumatoid factor [Units/volume] in Serum |
| 5508 | reumafaktori,määritys,seerumista |  |  | 134 | 127 | 48% | name | 100 |  |  |  |  |  |  | Rheumatoid factor [Units/volume] in Serum |
| 5509 | s-reumafaktori | kiu/l | kiu/l | 37 | 33 | 35% | name+unit | 5.41 |  |  | N[25];A[12] |  | Serum |  | Rheumatoid factor [Units/volume] in Serum |
| 5510 | s-reumafaktori |  |  | 70 | 64 | 65% | name | 100 |  |  | N[70] |  | Serum |  | Rheumatoid factor [Units/volume] in Serum |
| 5511 | s-reumafaktori(ko) | kiu/l | kiu/l | 31 | 29 | 48% | name+unit | 6.45 |  |  |  |  | Serum |  | Rheumatoid factor [Units/volume] in Serum |
| 5512 | s-reumafaktori(ko) |  |  | 33 | 32 | 52% | name | 100 |  |  | N[33] |  | Serum |  | Rheumatoid factor [Units/volume] in Serum |
| 5513 | s-reumafaktori,määritys | iu/ml | iu/ml | 33 | 32 | 5% | name+unit | 0 |  | AF[0,14] | N[25];A[8] |  | Serum |  | Rheumatoid factor [Units/volume] in Serum |
| 5514 | s-reumafaktori,määritys | kiu/l | kiu/l | 249 | 236 | 39% | name+unit+values | 0 | [4, 5, 5, 6, 7, 8, 9, 16, 41] |  | N[10];A[56] |  | Serum |  | Rheumatoid factor [Units/volume] in Serum |
| 5515 | s-reumafaktori,määritys |  |  | 352 | 343 | 56% | name | 100 |  | AF[0,14] AM[0,14] | N[104] |  | Serum |  | Rheumatoid factor [Units/volume] in Serum |

