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
Here is group 54.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3013826 | Glucose [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 1.000 | 1,504,690 |
| 3015024 | Glucose [Moles/volume] in Serum or Plasma --1 hour post dose glucose | LOINC | TRUE | mmol/L | 1.000 | 14,270 |
| 3016701 | Glucose [Moles/volume] in Serum or Plasma --2 hours post dose glucose | LOINC | TRUE | mmol/L | 1.000 | 13,640 |
| 3019047 | Glucose [Moles/volume] in Serum or Plasma --2.5 hours post dose glucose | LOINC | TRUE | mmol/L | 0.971 | 0 |
| 3034101 | Glucose [Moles/volume] in Serum or Plasma --2.6 hours post dose glucose | LOINC | TRUE | mmol/L | 0.970 | 0 |
| 3036895 | Glucose [Moles/volume] in Serum or Plasma --1.5 hours post dose glucose | LOINC | TRUE | mmol/L | 0.969 | 0 |
| 3006520 | Glucose [Moles/volume] in Serum or Plasma --2.3 hours post dose glucose | LOINC | TRUE | mmol/L | 0.965 | 0 |
| 3007619 | Glucose [Moles/volume] in Serum or Plasma --1.6 hours post dose glucose | LOINC | TRUE | mmol/L | 0.963 | 0 |
| 46236948 | Glucose [Moles/volume] in Serum, Plasma or Blood | LOINC | TRUE | mmol/L | 0.963 | 0 |
| 3003912 | Glucose [Moles/volume] in Serum or Plasma --1.3 hours post dose glucose | LOINC | TRUE | mmol/L | 0.962 | 0 |
| 3012413 | Glucose [Moles/volume] in Serum or Plasma --2 hours post meal | LOINC | TRUE | mmol/L | 0.955 | 0 |
| 3040659 | Glucose [Moles/volume] in Serum or Plasma --1 hour post meal | LOINC | TRUE | mmol/L | 0.951 | 0 |
| 3037432 | Glucose [Moles/volume] in Serum or Plasma --1 hour post 100 g glucose PO | LOINC | TRUE | mmol/L | 0.950 | 0 |
| 40757389 | Glucose [Moles/volume] in Serum or Plasma --2 hours post dose insulin IV | LOINC | TRUE | mmol/L | 0.948 | 0 |
| 3039422 | Glucose [Moles/volume] in Serum or Plasma --1 hour post 75 g glucose PO | LOINC | TRUE | mmol/L | 0.947 | 0 |
| 3009154 | Glucose [Moles/volume] in Serum or Plasma --2 hours post 100 g glucose PO | LOINC | TRUE | mmol/L | 0.947 | 0 |
| 3026300 | Glucose [Mass/volume] in Serum or Plasma --2 hours post dose glucose | LOINC | TRUE | mg/L | 0.947 | 435,380 |
| 3010300 | Glucose [Mass/volume] in Serum or Plasma --1 hour post dose glucose | LOINC | TRUE | mg/L | 0.947 | 2,348,200 |
| 3017538 | Glucose [Moles/volume] in Serum or Plasma --2 hours post 75 g glucose PO | LOINC | TRUE | mmol/L | 0.946 | 17,160 |
| 3020869 | Glucose [Moles/volume] in Serum or Plasma --1 hour post 50 g glucose PO | LOINC | TRUE | mmol/L | 0.946 | 0 |
| 3004501 | Glucose [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.905 | 740,310,710 |
| 3007821 | Glucose [Moles/volume] in Serum or Plasma --baseline | LOINC | TRUE | mmol/L | 0.903 | 30,130 |
| 3006669 | Glucose [Moles/volume] in Serum or Plasma --pre 12 hour fast | LOINC | TRUE | mmol/L | 0.899 | 0 |
| 3043536 | Glucose [Moles/volume] in Serum or Plasma --12 AM specimen | LOINC | TRUE | mmol/L | 0.880 | 0 |
| 40762876 | Glucose [Moles/volume] in Serum or Plasma --3 PM specimen | LOINC | TRUE | mmol/L | 0.877 | 0 |
| 3045291 | Glucose [Moles/volume] in Serum or Plasma --12 PM specimen | LOINC | TRUE | mmol/L | 0.874 | 0 |
| 3018251 | Fasting glucose [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.874 | 622,780 |
| 3020491 | Glucose [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.873 | 3,902,940 |
| 3020650 | Glucose [Presence] in Urine | LOINC | TRUE |  | 0.863 | 38,093,470 |
| 3004684 | Galactose [Presence] in Blood | LOINC | TRUE |  | 0.831 | 0 |
| 3014305 | Glucose [Presence] in Blood by Test strip | LOINC | TRUE |  | 0.830 | 3,340 |
| 646334 | Glucose [Measurement] in Blood | LOINC | FALSE |  | 0.812 | 0 |
| 3000483 | Glucose [Mass/volume] in Blood | LOINC | TRUE | mg/L | 0.793 | 61,133,820 |
| 3007308 | Glucose [Presence] in 24 hour Urine | LOINC | TRUE |  | 0.776 | 0 |
| 3005872 | Hemoglobin [Presence] in Blood | LOINC | TRUE |  | 0.775 | 143,870 |
| 3040980 | Glucose [Presence] in Stool | LOINC | TRUE |  | 0.766 | 0 |
| 3009261 | Glucose [Presence] in Urine by Test strip | LOINC | TRUE |  | 0.763 | 19,218,720 |
| 3025791 | Fasting glucose [Presence] in Urine | LOINC | TRUE |  | 0.761 | 3,060 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1483 | fb-gluk-o |  |  | 56 | 48 | 100% | name | 3.57 |  |  |  |  | Fasting blood; Foreign body / implant | Qualitative test (also semi-quantitative) | Glucose [Presence] in Blood |
| 1484 | fp-gluk | mmol/l | mmol/l | 2036668 | 409949 | 98% | name+unit+values | 0.01 | [5, 5.3, 5.5, 5.7, 5.9, 6.1, 6.4, 6.9, 7.9] | AF[4.02,6.01] AM[4.02,6.01] MF[3.94,6.35] MM[3.89,6.55] | N[341826];A[549669];AA[6];L[1476];LL[8];H[327859];HH[379] | fP-Glukoosi | Fasting plasma |  | Glucose [Moles/volume] in Serum or Plasma |
| 1485 | fp-gluk | nmol/l | nmol/l | 551 | 347 | 0% | name+unit+values | 0 | [5.1, 5.4, 5.6, 5.8, 6.1, 6.4, 6.8, 7.6, 9] | AM[4,6.02] | N[6];A[279] | fP-Glukoosi | Fasting plasma |  | Glucose [Moles/volume] in Serum or Plasma |
| 1486 | fp-gluk |  |  | 40040 | 30854 | 2% | name | 100 |  | AF[4.1,6.01] AM[4.12,6.02] MF[4.18,6.01] MM[4.18,6] | N[1299];A[1097];L[367];H[117] | fP-Glukoosi | Fasting plasma |  | Glucose [Moles/volume] in Serum or Plasma |
| 1487 | fp-gluk(0 | mmol/l | mmol/l | 18 | 14 | 100% | name+unit | 0 |  |  |  |  | Fasting plasma |  | Glucose [Moles/volume] in Serum or Plasma |
| 1488 | fp-gluk(0) | mmol/l | mmol/l | 30 | 29 | 100% | name+unit | 0 |  |  | H[6] |  | Fasting plasma |  | Glucose [Moles/volume] in Serum or Plasma |
| 1489 | fp-gluk,fc | mmol/l | mmol/l | 96 | 60 | 100% | name+unit+values | 0 | [5, 5.3, 5.6, 5.9, 6.1, 6.3, 6.8, 7.7, 8.9] | AF[4,6] AM[4,6] | N[46];H[50] |  | Fasting plasma |  | Glucose [Moles/volume] in Serum or Plasma |
| 1490 | fp-gluk-0 | mmol/l | mmol/l | 88 | 73 | 100% | name+unit+values | 0 | [4.6, 4.7, 4.8, 5, 5.2, 5.4, 5.6, 5.9, 6.3] | AF[,6.1] AM[,6.1] | N[12];A[22];H[10] |  | Fasting plasma |  | Glucose [Moles/volume] in Serum or Plasma |
| 1491 | fp-gluk-0h | mmol/l | mmol/l | 156 | 132 | 41% | name+unit+values | 0 | [5.6, 5.9, 6, 6.2, 6.3, 6.4, 6.7, 6.9, 7.2] |  | A[88] |  | Fasting plasma |  | Glucose [Moles/volume] in Serum or Plasma |
| 1492 | fp-gluk-0h |  |  | 229 | 130 | 59% | name+values | 5.68 | [4.5, 4.7, 4.8, 5, 5.1, 5.3, 5.5, 5.9, 6.4] |  |  |  | Fasting plasma |  | Glucose [Moles/volume] in Serum or Plasma |
| 1493 | fp-gluk-1 | mmol/l | mmol/l | 108 | 83 | 100% | name+unit+values | 0 | [5.5, 6.2, 6.8, 7.4, 7.9, 8.4, 8.8, 9.5, 10.2] |  | A[6] |  | Fasting plasma |  | Glucose [Moles/volume] in Serum or Plasma --1 hour post dose glucose |
| 1494 | fp-gluk-2 | mmol/l | mmol/l | 168 | 135 | 95% | name+unit+values | 0 | [4.7, 5.3, 5.7, 6.2, 6.8, 7.1, 7.7, 8.8, 10.2] | AF[0,7.8] AM[3,7.8] | N[74];A[8];H[30] |  | Fasting plasma |  | Glucose [Moles/volume] in Serum or Plasma --2 hours post dose glucose |
| 1495 | fp-gluk-2 |  |  | 9 | 9 | 5% | name | 100 |  |  |  |  | Fasting plasma |  | Glucose [Moles/volume] in Serum or Plasma --2 hours post dose glucose |
| 1496 | fp-gluk-o | mmol/l | mmol/l | 104 | 86 | 95% | name+unit+values | 0 | [4.6, 4.9, 5.2, 5.4, 5.7, 6, 6.3, 6.7, 6.9] | AF[3,6.1] AM[3,6.1] | N[68];H[36] |  | Fasting plasma | Qualitative test (also semi-quantitative) | Glucose [Moles/volume] in Serum or Plasma |
| 1497 | fp-gluk-o |  |  | 6 | 6 | 5% | name | 100 |  |  |  |  | Fasting plasma | Qualitative test (also semi-quantitative) | Glucose [Moles/volume] in Serum or Plasma |
| 1498 | fp-gluk-p | mmol/l | mmol/l | 391 | 273 | 88% | name+unit+values | 0 | [4.8, 5.2, 5.6, 5.9, 6.1, 6.3, 6.5, 6.7, 7.2] | AF[4,6.1] AM[4,6.1] | N[203];H[188] |  | Fasting plasma | Upright (standing) | Glucose [Moles/volume] in Serum or Plasma |
| 1499 | fp-gluk-p |  |  | 51 | 46 | 12% | name | 100 |  | AF[4,6.1] AM[4,6.1] |  |  | Fasting plasma | Upright (standing) | Glucose [Moles/volume] in Serum or Plasma |
| 1500 | fp-gluk/0 | mmol/l | mmol/l | 296 | 265 | 87% | name+unit+values | 0 | [4.5, 4.7, 4.9, 5.2, 5.5, 5.9, 6.2, 6.5, 6.9] |  | N[131];A[15] |  | Fasting plasma |  | Glucose [Moles/volume] in Serum or Plasma |
| 1501 | fp-gluk/0 |  |  | 46 | 39 | 13% | name | 6.52 |  |  |  |  | Fasting plasma |  | Glucose [Moles/volume] in Serum or Plasma |
| 1502 | fp-gluk0 | mmol/l | mmol/l | 1777 | 1283 | 91% | name+unit+values | 0 | [4.6, 4.7, 4.9, 5, 5.2, 5.4, 5.7, 6, 6.5] | AF[4,6] AM[4,6] | N[14];A[174] |  | Fasting plasma |  | Glucose [Moles/volume] in Serum or Plasma |
| 1503 | fp-gluk0 |  |  | 179 | 163 | 9% | name+values | 2.23 | [5, 5.6, 6, 6.2, 6.3, 6.5, 6.7, 6.8, 7.1] | AF[4,6] AM[4,6] | A[112] |  | Fasting plasma |  | Glucose [Moles/volume] in Serum or Plasma |
| 1504 | fp-gluk0h | mmol/l | mmol/l | 20 | 11 | 100% | name+unit | 0 |  |  |  |  | Fasting plasma |  | Glucose [Moles/volume] in Serum or Plasma |
| 1505 | fp-glukgr0 | mmol/l | mmol/l | 33 | 31 | 100% | name+unit | 0 |  |  |  |  | Fasting plasma |  | Glucose [Moles/volume] in Serum or Plasma |
| 1506 | fp-glukos | mmol/l | mmol/l | 977 | 374 | 100% | name+unit+values | 0 | [4.8, 5.1, 5.4, 5.6, 5.9, 6.1, 6.4, 7, 8] | AM[4,6] | N[555];A[422] |  | Fasting plasma |  | Glucose [Moles/volume] in Serum or Plasma |
| 1507 | fp-glukr0 | mmol/l | mmol/l | 173 | 153 | 89% | name+unit+values | 0 | [4.6, 4.9, 5.2, 5.5, 5.9, 6.1, 6.4, 6.6, 7.1] |  |  |  | Fasting plasma |  | Glucose [Moles/volume] in Serum or Plasma |
| 1508 | fp-glukr0 |  |  | 21 | 21 | 11% | name | 4.76 |  |  |  |  | Fasting plasma |  | Glucose [Moles/volume] in Serum or Plasma |
| 1509 | fp-glukr0h | mmol/l | mmol/l | 961 | 889 | 97% | name+unit+values | 0 | [5.4, 5.7, 5.9, 6, 6.2, 6.3, 6.5, 6.8, 7.2] |  | N[13];A[7];H[35] |  | Fasting plasma |  | Glucose [Moles/volume] in Serum or Plasma |
| 1510 | fp-glukr0h |  |  | 33 | 32 | 3% | name | 33.33 |  |  | H[13] |  | Fasting plasma |  | Glucose [Moles/volume] in Serum or Plasma |

