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
Here is group 191.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3008486 | Thyroxine (T4) free [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 1.000 | 1,747,240 |
| 3026989 | Triiodothyronine (T3) Free [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 1.000 | 153,240 |
| 3008598 | Thyroxine (T4) free [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.949 | 29,415,200 |
| 3014620 | Thyroxine (T4) [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.948 | 16,320 |
| 42529255 | Triiodothyronine (T3) Free [Moles/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | pmol/L | 0.941 | 0 |
| 3026925 | Triiodothyronine (T3) Free [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.940 | 4,863,590 |
| 3008304 | Triiodothyronine (T3) [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.938 | 8,360 |
| 42529232 | Thyroxine (T4) free [Moles/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | pmol/L | 0.934 | 0 |
| 646156 | Thyroxine (T4) free [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.895 | 0 |
| 647113 | Triiodothyronine (T3) Free [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.893 | 0 |
| 42529254 | Triiodothyronine (T3) [Moles/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | nmol/L | 0.892 | 0 |
| 42868691 | Thyroxine (T4) free [Moles/volume] in Serum or Plasma by Dialysis | LOINC | TRUE | pmol/L | 0.887 | 0 |
| 40761932 | Thyroxine (T4) free [Mass/volume] in Serum or Plasma --baseline | LOINC | TRUE | ng/L | 0.882 | 0 |
| 3027828 | Triiodothyronine (T3).reverse [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.882 | 1,580 |
| 42529233 | Thyroxine (T4) free [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | ng/L | 0.881 | 502,830 |
| 42529231 | Thyroxine (T4) [Moles/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | nmol/L | 0.880 | 0 |
| 3010340 | Triiodothyronine (T3) [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.879 | 3,023,810 |
| 42529256 | Triiodothyronine (T3) Free [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | ng/L | 0.878 | 62,250 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5434 | p-trijodityroniini,vapaa | pmol/l | pmol/l | 887 | 465 | 92% | name+unit+values | 0 | [3.6, 3.9, 4.2, 4.4, 4.6, 4.7, 4.9, 5.2, 5.6] | AF[3.1,6.8] AM[3.1,6.8] | N[374];A[44];L[8];H[7] |  | Plasma |  | Triiodothyronine (T3) Free [Moles/volume] in Serum or Plasma |
| 5435 | p-trijodityroniini,vapaa |  |  | 73 | 68 | 8% | name+values | 5.48 | [3.9, 4.2, 4.3, 4.7, 4.8, 5, 5.2, 5.5, 6] | AF[3.1,6.8] |  |  | Plasma |  | Triiodothyronine (T3) Free [Moles/volume] in Serum or Plasma |
| 5436 | p-trijodityroniini,vapaa,plasmasta | pmol/l | pmol/l | 685 | 296 | 100% | name+unit+values | 0 | [3.8, 4.2, 4.4, 4.6, 4.8, 5, 5.2, 5.5, 6.3] | AF[2.6,6.06] | N[29];A[67] |  | Plasma |  | Triiodothyronine (T3) Free [Moles/volume] in Serum or Plasma |
| 5437 | p-tyroksiini,vapaa | pmol/l | pmol/l | 43759 | 25054 | 100% | name+unit+values | 0 | [12.8, 14, 14.6, 15.1, 16, 16.7, 17.4, 18.3, 20] | AF[10.97,22.23] AM[10.99,22.27] MF[11.1,22.52] | N[20876];A[1664];L[230];H[393] |  | Plasma |  | Thyroxine (T4) free [Moles/volume] in Serum or Plasma |
| 5438 | p-tyroksiini,vapaa |  |  | 120 | 98 | 0% | name | 100 |  | AF[11,22.69] AM[11,22.88] | A[20] |  | Plasma |  | Thyroxine (T4) free [Moles/volume] in Serum or Plasma |
| 5439 | p-tyroksiini,vapaa(ko) | pmol/l | pmol/l | 214 | 153 | 100% | name+unit+values | 0 | [13, 13, 14, 14, 15, 16, 16, 17, 18] | AF[10.16,20.94] AM[10.2,21] |  |  | Plasma |  | Thyroxine (T4) free [Moles/volume] in Serum or Plasma |
| 5440 | p-tyroksiini,vapaa(pi) | pmol/l | pmol/l | 114 | 88 | 100% | name+unit+values | 0 | [8.9, 9.2, 9.8, 10.2, 10.6, 11.1, 11.5, 12.1, 13.3] | AF[7,16] AM[7,16] |  |  | Plasma |  | Thyroxine (T4) free [Moles/volume] in Serum or Plasma |
| 5441 | s-tyroksiini,vapaa | pmol/l | pmol/l | 697 | 522 | 99% | name+unit+values | 0.14 | [12, 12.9, 13.55, 14, 14.66, 15.34, 15.93, 16.9, 18.3] | AF[10.06,20.97] AM[10.12,20.97] | N[674] |  | Serum |  | Thyroxine (T4) free [Moles/volume] in Serum or Plasma |
| 5442 | s-tyroksiini,vapaa |  |  | 10 | 10 | 1% | name | 100 |  |  |  |  | Serum |  | Thyroxine (T4) free [Moles/volume] in Serum or Plasma |
| 5443 | trijodityroniini,vapaa | pmol/l | pmol/l | 591 | 292 | 93% | name+unit+values | 0 | [3.4, 3.8, 4.1, 4.3, 4.5, 4.7, 4.9, 5.4, 5.8] | AF[3.1,6.79] AM[3.1,6.8] | N[102];A[49] |  |  |  | Triiodothyronine (T3) Free [Moles/volume] in Serum or Plasma |
| 5444 | trijodityroniini,vapaa |  |  | 42 | 12 | 7% | name | 100 |  |  |  |  |  |  | Triiodothyronine (T3) Free [Moles/volume] in Serum or Plasma |
| 5445 | trijodityroniini,vapaa(t3v) | pmol/l | pmol/l | 491 | 318 | 99% | name+unit+values | 0 | [3.8, 4, 4.2, 4.4, 4.6, 4.8, 5, 5.3, 5.8] | AF[3.1,6.78] AM[3.1,6.79] | N[466];A[25] |  |  |  | Triiodothyronine (T3) Free [Moles/volume] in Serum or Plasma |
| 5446 | trijodityroniini,vapaa(t3v) |  |  | 7 | 7 | 1% | name | 100 |  |  |  |  |  |  | Triiodothyronine (T3) Free [Moles/volume] in Serum or Plasma |
| 5447 | tyroksiini,vapaa | pmol/l | pmol/l | 808 | 704 | 56% | name+unit+values | 0 | [12.6, 13.7, 14.3, 15, 15.7, 16.3, 17.1, 18, 19.1] | AF[11.01,21.99] AM[11,22] | N[761];A[47] |  |  |  | Thyroxine (T4) free [Moles/volume] in Serum or Plasma |
| 5448 | tyroksiini,vapaa |  |  | 643 | 224 | 44% | name | 100 |  |  | N[305] |  |  |  | Thyroxine (T4) free [Moles/volume] in Serum or Plasma |
| 5449 | tyroksiini,vapaa(t4v) | pmol/l | pmol/l | 782 | 578 | 94% | name+unit+values | 0 | [12.9, 13.6, 14.3, 15, 15.6, 16.2, 17, 18.1, 19.7] | AF[11,22] AM[11,22] | N[748];A[34] |  |  |  | Thyroxine (T4) free [Moles/volume] in Serum or Plasma |
| 5450 | tyroksiini,vapaa(t4v) |  |  | 49 | 45 | 6% | name | 100 |  |  |  |  |  |  | Thyroxine (T4) free [Moles/volume] in Serum or Plasma |

