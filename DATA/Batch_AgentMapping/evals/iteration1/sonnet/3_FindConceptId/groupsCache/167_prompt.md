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
Here is group 167.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3029187 | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 1.000 | 2,860,760 |
| 3029435 | Natriuretic peptide.B prohormone N-Terminal [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 0.961 | 1,930 |
| 648637 | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Serum, Plasma or Blood by Immunoassay | LOINC | FALSE |  | 0.957 | 0 |
| 42529224 | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | ng/L | 0.955 | 5,650 |
| 46236287 | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Pleural fluid by Immunoassay | LOINC | TRUE | ng/L | 0.951 | 0 |
| 42870364 | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Blood by Immunoassay | LOINC | TRUE | ng/L | 0.944 | 4,964,660 |
| 1469712 | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Serum, Plasma or Blood by Rapid immunoassay | LOINC | TRUE | ng/L | 0.941 | 0 |
| 649308 | Natriuretic peptide.B prohormone N-Terminal [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.935 | 0 |
| 42529225 | Natriuretic peptide.B prohormone N-Terminal [Moles/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | pmol/L | 0.932 | 0 |
| 1469767 | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Body fluid by Immunoassay | LOINC | TRUE | ng/L | 0.916 | 0 |
| 3011960 | Natriuretic peptide B [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.885 | 6,007,880 |
| 46236288 | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Peritoneal dialysis fluid by Immunoassay | LOINC | TRUE | ng/L | 0.845 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 4727 | -probnppoc | ng/l | ng/l | 17 | 14 | 100% | name+unit | 0 |  |  |  |  |  |  | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Serum or Plasma |
| 4728 | nt-probnp | ng/l | ng/l | 14 | 11 | 100% | name+unit | 0 |  |  |  |  |  |  | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Serum or Plasma |
| 4729 | p-ntprobnp | ng/l | ng/l | 1429 | 409 | 88% | name+unit+values | 0 | [162, 293, 451, 669, 946, 1310, 1878, 2747, 5293] | AF[0,300] AM[0,300] | N[295];A[1134] |  | Plasma |  | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Serum or Plasma |
| 4730 | p-ntprobnp |  |  | 204 | 104 | 12% | name | 100 |  | AF[0,300] | N[85];A[119] |  | Plasma |  | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Serum or Plasma |
| 4731 | p-pbnp-lb | ng/l | ng/l | 1243 | 583 | 88% | name+unit+values | 0 | [112, 182, 286, 449, 697, 1048, 1454, 2139, 3782] | AF[,125] AM[,125] | A[1103] |  | Plasma |  | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Serum or Plasma |
| 4732 | p-pbnp-lb |  |  | 174 | 141 | 12% | name | 100 |  | AM[,125] | A[37] |  | Plasma |  | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Serum or Plasma |
| 4733 | p-pbnp-o | ng/l | ng/l | 223 | 165 | 86% | name+unit+values | 0 | [128, 233, 362, 716, 1077, 1724, 2546, 4639, 5969] |  | A[16];H[78] |  | Plasma | Qualitative test (also semi-quantitative) | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Serum or Plasma |
| 4734 | p-pbnp-o |  |  | 36 | 33 | 14% | name | 100 |  |  | H[12] |  | Plasma | Qualitative test (also semi-quantitative) | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Serum or Plasma |
| 4735 | p-prbnp-vt | ng/l | ng/l | 20 | 16 | 100% | name+unit | 0 |  |  |  |  | Plasma |  | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Serum or Plasma |
| 4736 | p-prbnpvt | ng/l | ng/l | 110 | 94 | 66% | name+unit+values | 0 | [89, 156, 240, 391, 557, 1343, 2173, 2986, 5537] | AF[0,125] AM[0,125] | A[83] |  | Plasma |  | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Serum or Plasma |
| 4737 | p-prbnpvt |  |  | 57 | 41 | 34% | name | 52.63 |  |  | A[26] |  | Plasma |  | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Serum or Plasma |
| 4738 | p-pro-bnp | ng/l | ng/l | 715 | 262 | 96% | name+unit+values | 0 | [75, 158, 322, 557, 868, 1328, 1866, 2519, 4730] | AF[0,631.73] AM[0,434.66] | N[283];A[432] |  | Plasma |  | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Serum or Plasma |
| 4739 | p-pro-bnp |  |  | 31 | 30 | 4% | name | 100 |  | AF[0,388.75] AM[0,371.14] | N[31] |  | Plasma |  | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Serum or Plasma |
| 4740 | p-probnp | ng/l | ng/l | 395377 | 120049 | 95% | name+unit+values | 0.14 | [81, 143, 238, 396, 664, 1090, 1750, 2904, 5863] | AF[0,549.98] AM[0,440.28] MF[0,163.51] MM[0,99.99] | N[40788];A[161167];H[77081];HH[10] | P -Natriureettinen peptidi, B-tyypin N-terminaalinen propeptidi | Plasma |  | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Serum or Plasma |
| 4741 | p-probnp |  |  | 22277 | 16094 | 5% | name | 100 |  | AF[0,291.92] AM[0,255.56] MF[0,143.98] MM[0,83.29] | N[6263];A[654];H[56] | P -Natriureettinen peptidi, B-tyypin N-terminaalinen propeptidi | Plasma |  | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Serum or Plasma |
| 4742 | p-probnp( | ng/l | ng/l | 22 | 19 | 100% | name+unit | 0 |  | AF[0,319.5] AM[0,225.5] | N[8];H[14] |  | Plasma |  | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Serum or Plasma |
| 4743 | p-probnp(k | ng/l | ng/l | 199 | 145 | 96% | name+unit+values | 0 | [48, 110, 184, 299, 434, 592, 818, 1650, 2800] | AF[,460.98] AM[,351.55] | A[105] |  | Plasma |  | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Serum or Plasma |
| 4744 | p-probnp(k |  |  | 8 | 8 | 4% | name | 100 |  |  |  |  | Plasma |  | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Serum or Plasma |
| 4745 | p-probnp(ksks) | ng/l | ng/l | 594 | 298 | 89% | name+unit+values | 0 | [97, 155, 233, 362, 540, 832, 1340, 2280, 3430] | AF[0,489.39] AM[0,382.34] | A[349] |  | Plasma |  | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Serum or Plasma |
| 4746 | p-probnp(ksks) |  |  | 75 | 68 | 11% | name | 100 |  | AF[0,295.62] AM[0,233.79] |  |  | Plasma |  | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Serum or Plasma |
| 4747 | p-probnp(pi) | ng/l | ng/l | 14 | 13 | 100% | name+unit | 0 |  |  |  |  | Plasma |  | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Serum or Plasma |
| 4748 | p-probnp(pika) | ng/l | ng/l | 103 | 61 | 87% | name+unit+values | 0 | [143, 302, 503, 748, 1080, 1523, 2349, 2912, 4372] | AF[0,335.96] AM[0,225.96] | N[18];H[85] |  | Plasma |  | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Serum or Plasma |
| 4749 | p-probnp(pika) |  |  | 15 | 11 | 13% | name | 100 |  |  |  |  | Plasma |  | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Serum or Plasma |
| 4750 | p-probnp-o | ng/l | ng/l | 8 | 7 | 100% | name+unit | 0 |  |  |  |  | Plasma | Qualitative test (also semi-quantitative) | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Serum or Plasma |
| 4751 | p-probnp-p | ng/l | ng/l | 7 | 6 | 100% | name+unit | 0 |  |  |  |  | Plasma | Upright (standing) | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Serum or Plasma |
| 4752 | p-probnp-pika | ng/l | ng/l | 22 | 19 | 65% | name+unit | 0 |  |  |  |  | Plasma |  | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Serum or Plasma |
| 4753 | p-probnp-pika |  |  | 12 | 9 | 35% | name | 100 |  |  |  |  | Plasma |  | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Serum or Plasma |
| 4754 | p-probnpv | ng/l | ng/l | 13 | 9 | 100% | name+unit | 0 |  |  | A[13] |  | Plasma |  | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Serum or Plasma |
| 4755 | p-probnpvt | ng/l | ng/l | 198 | 87 | 85% | name+unit+values | 0 | [110, 201, 320, 458, 733, 1106, 1750, 2468, 3728] | AF[0,125] | N[22];A[176] |  | Plasma |  | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Serum or Plasma |
| 4756 | p-probnpvt |  |  | 34 | 25 | 15% | name | 100 |  | AF[,125] |  |  | Plasma |  | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Serum or Plasma |
| 4757 | p-vprobnp | ng/l | ng/l | 109 | 46 | 100% | name+unit | 0 |  |  | A[96] |  | Plasma |  | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Serum or Plasma |
| 4758 | pf-probnp | ng/l | ng/l | 166 | 134 | 66% | name+unit+values | 1.81 | [160, 317, 626, 946, 1372, 2065, 3277, 5590, 9792] |  |  | Pf-Natriureettinen peptidi, B-tyypin N-terminaalinen propeptidi | Pleural fluid |  | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Pleural fluid |
| 4759 | pf-probnp |  |  | 86 | 83 | 34% | name | 100 |  |  |  | Pf-Natriureettinen peptidi, B-tyypin N-terminaalinen propeptidi | Pleural fluid |  | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Pleural fluid |
| 4760 | ps-probnp | ng/l | ng/l | 10 | 7 | 100% | name+unit | 0 |  |  |  |  | Pharyngeal secretion |  | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Serum or Plasma |
| 4761 | s-probnp | ng/l | ng/l | 2563 | 2138 | 92% | name+unit+values | 0 | [28.2, 42.7, 58.6, 79.8, 109.3, 151, 219, 430, 1290] | AF[0,204.39] AM[0,222.89] | N[849];A[81];H[861] | S -Natriureettinen peptidi, B-tyypin N-terminaalinen propeptidi | Serum |  | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Serum or Plasma |
| 4762 | s-probnp |  |  | 211 | 207 | 8% | name | 93.84 |  |  | N[25];A[14] | S -Natriureettinen peptidi, B-tyypin N-terminaalinen propeptidi | Serum |  | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Serum or Plasma |

