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
Here is group 141.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3020564 | Creatinine [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 1.000 | 6,797,280 |
| 3009508 | Creatinine [Moles/volume] in Urine | LOINC | TRUE | mmol/L | 1.000 | 880,220 |
| 3011985 | Renin [Units/volume] in Plasma | LOINC | TRUE | 10*-3.[iU]/L | 1.000 | 12,690 |
| 37021550 | Renin [Units/volume] in Plasma --upright | LOINC | TRUE | 10*-3.[iU]/L | 1.000 | 0 |
| 37019676 | Renin [Units/volume] in Plasma --supine | LOINC | TRUE | [iU]/L | 1.000 | 0 |
| 3020779 | Urea [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 1.000 | 0 |
| 46235781 | Urea [Moles/volume] in Serum, Plasma or Blood | LOINC | TRUE | mmol/L | 0.968 | 0 |
| 46235076 | Creatinine [Moles/volume] in Serum, Plasma or Blood | LOINC | TRUE | umol/L | 0.967 | 40,030 |
| 3024641 | Urea nitrogen [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.953 | 1,499,880 |
| 3049149 | Renin [Mass/volume] in Plasma --upright | LOINC | TRUE | ng/L | 0.950 | 0 |
| 3025262 | Renin [Mass/volume] in Plasma --supine | LOINC | TRUE | ng/L | 0.946 | 0 |
| 3024848 | Renin [Enzymatic activity/volume] in Plasma --upright | LOINC | TRUE | ng/mL/h | 0.942 | 5,450 |
| 3001620 | Renin [Enzymatic activity/volume] in Plasma --supine | LOINC | TRUE | ng/mL/h | 0.939 | 2,660 |
| 3034204 | Urea [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.933 | 2,687,660 |
| 3037310 | Renin [Mass/volume] in Plasma | LOINC | TRUE | ng/L | 0.932 | 36,120 |
| 3007808 | Renin [Enzymatic activity/volume] in Plasma | LOINC | TRUE | ng/mL/h | 0.915 | 267,720 |
| 3016723 | Creatinine [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.908 | 409,586,930 |
| 3013539 | Creatinine [Moles/volume] in 24 hour Urine | LOINC | TRUE | umol/L | 0.908 | 6,710 |
| 40762887 | Creatinine [Moles/volume] in Blood | LOINC | TRUE | umol/L | 0.907 | 192,550 |
| 1260102 | Creatinine [Moles/volume] in Serum or Plasma by LC/MS/MS | LOINC | TRUE | umol/L | 0.906 | 0 |
| 43534077 | Urea [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.897 | 1,086,630 |
| 3041735 | Creatinine [Moles/volume] in Serum or Plasma --baseline | LOINC | TRUE | umol/L | 0.894 | 0 |
| 3039815 | Urea [Moles/volume] in Serum or Plasma --pre dialysis | LOINC | TRUE | mmol/L | 0.893 | 0 |
| 3026726 | Creatinine [Moles/volume] in Specimen | LOINC | TRUE | umol/L | 0.893 | 17,660 |
| 3040006 | Creatinine [Moles/volume] in 12 hour Urine | LOINC | TRUE | umol/L | 0.885 | 0 |
| 3037459 | Creatinine [Moles/volume] in Body fluid | LOINC | TRUE | umol/L | 0.885 | 1,900 |
| 3017250 | Creatinine [Mass/volume] in Urine | LOINC | TRUE | mg/L | 0.884 | 35,760,710 |
| 3006442 | Creatine [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.884 | 3,020 |
| 3005124 | Urea [Moles/volume] in Specimen | LOINC | TRUE | mmol/L | 0.882 | 0 |
| 3013682 | Urea nitrogen [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.881 | 237,270,300 |
| 645941 | Urea [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.880 | 0 |
| 3040510 | Creatinine [Moles/time] in 1 hour Urine | LOINC | TRUE | mmol/(24.h) | 0.879 | 0 |
| 3038830 | Creatinine [Moles/volume] in Urine --baseline | LOINC | TRUE | mmol/L | 0.878 | 0 |
| 3002733 | Renin [Enzymatic activity/volume] in Plasma --baseline | LOINC | TRUE | ng/mL/h | 0.876 | 7,830 |
| 648850 | Renin [Measurement] in Plasma | LOINC | FALSE |  | 0.874 | 0 |
| 3040495 | Creatinine [Moles/volume] in Serum or Plasma --pre dialysis | LOINC | TRUE | mmol/L | 0.873 | 0 |
| 43534101 | Urea [Moles/volume] in Arterial blood | LOINC | TRUE | mmol/L | 0.871 | 0 |
| 40760095 | Renin [Mass/volume] in Plasma --upright+1 hour post XXX challenge | LOINC | TRUE | ug/L | 0.864 | 0 |
| 3005770 | Creatinine renal clearance in 24 hour Urine and Serum or Plasma | LOINC | TRUE | mL/min | 0.860 | 6,709,600 |
| 40762117 | Renin [Enzymatic activity/volume] in Plasma --supine+30 minutes post XXX challenge | LOINC | TRUE | ng/mL/h | 0.855 | 0 |
| 3022988 | Creatinine renal clearance in 2 hour Urine and Serum or Plasma | LOINC | TRUE | mL/min | 0.842 | 9,650 |
| 3027108 | Creatinine renal clearance/1.73 sq M in 24 hour Urine and Serum or Plasma | LOINC | TRUE | mL/min | 0.841 | 114,030 |
| 3034605 | Creatinine renal clearance/1.73 sq M in 2 hour Urine and Serum or Plasma | LOINC | TRUE | mL/min | 0.832 | 0 |
| 3018252 | Creatinine renal clearance in 4 hour Urine and Serum or Plasma | LOINC | TRUE | mL/min | 0.831 | 0 |
| 3018775 | Creatinine renal clearance in 6 hour Urine and Serum or Plasma | LOINC | TRUE | mL/min | 0.828 | 0 |
| 3006873 | Creatinine renal clearance in 12 hour Urine and Serum or Plasma | LOINC | TRUE | mL/min | 0.825 | 0 |
| 3007659 | Creatinine renal clearance/1.73 sq M in 12 hour Urine and Serum or Plasma | LOINC | TRUE | mL/min | 0.822 | 0 |
| 3022053 | Creatinine renal clearance/1.73 sq M in 4 hour Urine and Serum or Plasma | LOINC | TRUE | mL/min | 0.819 | 0 |
| 3004917 | Creatinine renal clearance in 8 hour Urine and Serum or Plasma | LOINC | TRUE | mL/min | 0.815 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3997 | fp-renin | mu/l | mu/l | 188 | 161 | 51% | name+unit+values | 2.13 | [6.8, 9.3, 13, 17, 22, 30, 48, 79, 180] | AF[5.27,49.88] AM[5.24,49.77] | A[53] | fP-Reniini | Fasting plasma |  | Renin [Units/volume] in Plasma |
| 3998 | fp-renin |  |  | 179 | 150 | 49% | name+values | 24.02 | [8, 13.4, 19, 22, 32, 48, 75, 100, 170] | AF[5.02,48.83] AM[5,48.89] | A[25];L[9];H[46] | fP-Reniini | Fasting plasma |  | Renin [Units/volume] in Plasma |
| 3999 | fp-renin-m | mu/l | mu/l | 71 | 66 | 72% | name+unit+values | 2.82 | [2.6, 4.6, 6.6, 8.7, 14.9, 24, 36.4, 58, 131.3] |  | A[21] | fP-Reniini, makuu | Fasting plasma | Supine (lying down) | Renin [Units/volume] in Plasma --supine |
| 4000 | fp-renin-m |  |  | 28 | 27 | 28% | name | 64.29 |  |  | A[12] | fP-Reniini, makuu | Fasting plasma | Supine (lying down) | Renin [Units/volume] in Plasma --supine |
| 4001 | fp-renin-p | mu/l | mu/l | 848 | 648 | 75% | name+unit+values | 0 | [5.6, 9.6, 14, 19.8, 28, 39, 59.4, 100, 218.4] | AF[4.55,47.83] | A[308] | fP-Reniini, pysty | Fasting plasma | Upright (standing) | Renin [Units/volume] in Plasma --upright |
| 4002 | fp-renin-p |  |  | 277 | 232 | 25% | name+values | 23.1 | [3.3, 6.7, 10.3, 16, 22.2, 30, 45.5, 96, 183.1] | AF[4.4,46.18] AM[4.42,46.21] | A[131] | fP-Reniini, pysty | Fasting plasma | Upright (standing) | Renin [Units/volume] in Plasma --upright |
| 4003 | fp-reninm | mu/l | mu/l | 1660 | 1119 | 91% | name+unit+values | 0.54 | [3, 5, 8.8, 12.3, 17.5, 25.9, 39.3, 68.7, 151.3] | AF[4.41,46.06] AM[4.4,46] | N[23];A[498];L[53];H[59] | fP-Reniini, konsentraatio | Fasting plasma |  | Renin [Units/volume] in Plasma |
| 4004 | fp-reninm |  |  | 158 | 135 | 9% | name | 64.56 |  | AF[4.4,46] | N[13];A[46];L[17];H[6] | fP-Reniini, konsentraatio | Fasting plasma |  | Renin [Units/volume] in Plasma |
| 4005 | p-areninm | mu/l | mu/l | 6 | 6 | 22% | name+unit | 0 |  |  |  |  | Plasma |  | Renin [Units/volume] in Plasma |
| 4006 | p-areninm |  |  | 21 | 21 | 78% | name | 9.52 |  |  |  |  | Plasma |  | Renin [Units/volume] in Plasma |
| 4007 | p-krea(gf | umol/l | umol/l | 14 | 11 | 36% | name+unit | 0 |  |  |  |  | Plasma |  | Creatinine [Moles/volume] in Serum or Plasma |
| 4008 | p-krea(gf |  |  | 25 | 21 | 64% | name | 24 |  |  |  |  | Plasma |  | Creatinine [Moles/volume] in Serum or Plasma |
| 4009 | p-krea(gfre) | umol/l | umol/l | 92 | 63 | 100% | name+unit+values | 0 | [61, 66, 71, 74, 79, 84, 90, 97, 111] | AF[,90] AM[,100] | A[17] |  | Plasma |  | Creatinine [Moles/volume] in Serum or Plasma |
| 4010 | p-krea-hoi | umol/l | umol/l | 15 | 13 | 100% | name+unit | 0 |  |  | A[7] |  | Plasma |  | Creatinine [Moles/volume] in Serum or Plasma |
| 4011 | p-krea-vt | umol/l | umol/l | 2816 | 1388 | 76% | name+unit+values | 0 | [50, 58, 64, 69, 75, 82, 91, 104, 137] |  | N[127];A[542] |  | Plasma |  | Creatinine [Moles/volume] in Serum or Plasma |
| 4012 | p-krea-vt |  |  | 776 | 332 | 21% | name+values | 3.35 | [53, 61, 70, 77, 84, 93, 105, 122, 153] | AF[50,90] AM[60,100] | N[167];A[257] |  | Plasma |  | Creatinine [Moles/volume] in Serum or Plasma |
| 4013 | p-kreahoi | umol/l | umol/l | 282 | 229 | 100% | name+unit+values | 0 | [51, 60, 68, 73, 82, 93, 102, 121, 170] |  | A[125] |  | Plasma |  | Creatinine [Moles/volume] in Serum or Plasma |
| 4014 | p-oreninm |  |  | 21 | 21 | 100% | name | 9.52 |  |  |  |  | Plasma |  | Renin [Units/volume] in Plasma |
| 4015 | p-reniinm | mu/l | mu/l | 38 | 33 | 83% | name+unit | 0 |  | AF[4.4,46.1] | N[14];H[9] |  | Plasma |  | Renin [Units/volume] in Plasma |
| 4016 | p-reniinm |  |  | 8 | 7 | 17% | name | 100 |  |  |  |  | Plasma |  | Renin [Units/volume] in Plasma |
| 4017 | p-reninm | mu/l | mu/l | 8339 | 5310 | 91% | name+unit+values | 0.32 | [3.1, 5.9, 9.8, 14.8, 21, 31.5, 48.7, 84, 184.3] | AF[4.4,46.06] AM[4.4,46.05] | N[1269];A[1261];L[213];H[464] | P -Reniini, konsentraatio | Plasma |  | Renin [Units/volume] in Plasma |
| 4018 | p-reninm |  |  | 838 | 700 | 9% | name+values | 49.05 | [3.3, 5.5, 8.4, 13.2, 19, 26.7, 39, 65, 150] | AF[4.43,46.36] AM[4.45,46.26] | N[35];A[267];H[9] | P -Reniini, konsentraatio | Plasma |  | Renin [Units/volume] in Plasma |
| 4019 | p-urea-de | mmol/l | mmol/l | 1912 | 94 | 98% | name+unit+values | 0 | [13.3, 15.3, 16.7, 18, 19.1, 20.3, 21.6, 23.3, 25.9] |  |  |  | Plasma |  | Urea [Moles/volume] in Serum or Plasma |
| 4020 | p-urea-dj | mmol/l | mmol/l | 7790 | 711 | 97% | name+unit+values | 0.01 | [2.8, 3.4, 3.8, 4.3, 4.8, 5.3, 5.8, 6.6, 8.2] |  | N[1932] |  | Plasma |  | Urea [Moles/volume] in Serum or Plasma |
| 4021 | p-urea-dj |  |  | 245 | 143 | 3% | name | 66.53 |  |  | N[57] |  | Plasma |  | Urea [Moles/volume] in Serum or Plasma |
| 4022 | p-vreninm | mu/l | mu/l | 7 | 7 | 27% | name+unit | 0 |  |  |  |  | Plasma |  | Renin [Units/volume] in Plasma |
| 4023 | p-vreninm |  |  | 19 | 19 | 73% | name | 0 |  |  |  |  | Plasma |  | Renin [Units/volume] in Plasma |
| 4024 | pt-krea-cl | ml/s/173m2 | ml/s/173m2 | 288 | 229 | 38% | name+unit+values | 0 | [0.13, 0.19, 0.3, 0.45, 0.92, 1.27, 1.58, 1.89, 2.42] |  | N[7];A[184] | Pt-Kreatiniinin poistuma | Patient | Clearance | Creatinine renal clearance [Volume Rate/Area] in Urine and Serum or Plasma |
| 4025 | pt-krea-cl |  |  | 191 | 140 | 25% | name | 71.2 |  | AF[1.21,2.11] | N[13];A[19];L[16] | Pt-Kreatiniinin poistuma | Patient | Clearance | Creatinine renal clearance [Volume Rate/Area] in Urine and Serum or Plasma |
| 4026 | u-kreaetg | mmol/l | mmol/l | 92 | 32 | 92% | name+unit | 0 |  |  |  |  | Urine |  | Creatinine [Moles/volume] in Urine |
| 4027 | u-kreaetg |  |  | 8 | 6 | 8% | name | 0 |  |  |  |  | Urine |  | Creatinine [Moles/volume] in Urine |
| 4028 | u-kreahuu | mmol/l | mmol/l | 213 | 84 | 88% | name+unit+values | 0 | [2, 3, 4.2, 7.2, 8.9, 10.7, 13.5, 16, 19.8] | AF[2,] | N[47];A[21] |  | Urine |  | Creatinine [Moles/volume] in Urine |
| 4029 | u-kreahuu |  |  | 30 | 16 | 12% | name | 100 |  |  | N[17] |  | Urine |  | Creatinine [Moles/volume] in Urine |
| 4030 | u-kreint | mmol/l | mmol/l | 9 | 9 | 100% | name+unit | 0 |  |  |  |  | Urine |  | Creatinine [Moles/volume] in Urine |
| 4031 | u-kreintp | mmol/l | mmol/l | 913 | 606 | 98% | name+unit+values | 0 | [2.4, 3.3, 4, 4.9, 5.9, 6.9, 8.3, 10.3, 13.5] | AF[3,16.86] | N[443];A[42];L[138];H[56] |  | Urine |  | Creatinine [Moles/volume] in Urine |
| 4032 | u-kreintp |  |  | 14 | 14 | 2% | name | 100 |  |  |  |  | Urine |  | Creatinine [Moles/volume] in Urine |

