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
Here is group 53.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3020399 | Glucose [Mass/volume] in Urine | LOINC | TRUE | mg/L | 1.000 | 12,905,940 |
| 3005570 | Glucose [Moles/volume] in Urine | LOINC | TRUE | mmol/L | 1.000 | 72,710 |
| 3044242 | Glucose [Moles/volume] in Arterial blood | LOINC | TRUE | mmol/L | 1.000 | 98,080 |
| 3020491 | Glucose [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 1.000 | 3,902,940 |
| 3040151 | Glucose [Moles/volume] in Capillary blood | LOINC | TRUE | mmol/L | 1.000 | 0 |
| 3038515 | Glucose [Moles/volume] in Venous blood | LOINC | TRUE | mmol/L | 1.000 | 14,910 |
| 3013826 | Glucose [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 1.000 | 1,504,690 |
| 3020044 | Glucose [Moles/volume] in Cerebral spinal fluid | LOINC | TRUE | mmol/L | 1.000 | 7,120 |
| 3016701 | Glucose [Moles/volume] in Serum or Plasma --2 hours post dose glucose | LOINC | TRUE | mmol/L | 1.000 | 13,640 |
| 3015024 | Glucose [Moles/volume] in Serum or Plasma --1 hour post dose glucose | LOINC | TRUE | mmol/L | 1.000 | 14,270 |
| 3020618 | Glucose [Moles/volume] in Synovial fluid | LOINC | TRUE | mmol/L | 1.000 | 0 |
| 3009261 | Glucose [Presence] in Urine by Test strip | LOINC | TRUE |  | 1.000 | 19,218,720 |
| 3019047 | Glucose [Moles/volume] in Serum or Plasma --2.5 hours post dose glucose | LOINC | TRUE | mmol/L | 0.971 | 0 |
| 3034101 | Glucose [Moles/volume] in Serum or Plasma --2.6 hours post dose glucose | LOINC | TRUE | mmol/L | 0.970 | 0 |
| 3036895 | Glucose [Moles/volume] in Serum or Plasma --1.5 hours post dose glucose | LOINC | TRUE | mmol/L | 0.969 | 0 |
| 3006520 | Glucose [Moles/volume] in Serum or Plasma --2.3 hours post dose glucose | LOINC | TRUE | mmol/L | 0.965 | 0 |
| 3007619 | Glucose [Moles/volume] in Serum or Plasma --1.6 hours post dose glucose | LOINC | TRUE | mmol/L | 0.963 | 0 |
| 46236948 | Glucose [Moles/volume] in Serum, Plasma or Blood | LOINC | TRUE | mmol/L | 0.963 | 0 |
| 3003912 | Glucose [Moles/volume] in Serum or Plasma --1.3 hours post dose glucose | LOINC | TRUE | mmol/L | 0.962 | 0 |
| 3012413 | Glucose [Moles/volume] in Serum or Plasma --2 hours post meal | LOINC | TRUE | mmol/L | 0.955 | 0 |
| 3006669 | Glucose [Moles/volume] in Serum or Plasma --pre 12 hour fast | LOINC | TRUE | mmol/L | 0.955 | 0 |
| 3040659 | Glucose [Moles/volume] in Serum or Plasma --1 hour post meal | LOINC | TRUE | mmol/L | 0.951 | 0 |
| 3037432 | Glucose [Moles/volume] in Serum or Plasma --1 hour post 100 g glucose PO | LOINC | TRUE | mmol/L | 0.950 | 0 |
| 40757389 | Glucose [Moles/volume] in Serum or Plasma --2 hours post dose insulin IV | LOINC | TRUE | mmol/L | 0.948 | 0 |
| 3039422 | Glucose [Moles/volume] in Serum or Plasma --1 hour post 75 g glucose PO | LOINC | TRUE | mmol/L | 0.947 | 0 |
| 3009154 | Glucose [Moles/volume] in Serum or Plasma --2 hours post 100 g glucose PO | LOINC | TRUE | mmol/L | 0.947 | 0 |
| 3026300 | Glucose [Mass/volume] in Serum or Plasma --2 hours post dose glucose | LOINC | TRUE | mg/L | 0.947 | 435,380 |
| 3010300 | Glucose [Mass/volume] in Serum or Plasma --1 hour post dose glucose | LOINC | TRUE | mg/L | 0.947 | 2,348,200 |
| 3017538 | Glucose [Moles/volume] in Serum or Plasma --2 hours post 75 g glucose PO | LOINC | TRUE | mmol/L | 0.946 | 17,160 |
| 3020869 | Glucose [Moles/volume] in Serum or Plasma --1 hour post 50 g glucose PO | LOINC | TRUE | mmol/L | 0.946 | 0 |
| 3030260 | Glucose [Presence] in Urine by Automated test strip | LOINC | TRUE |  | 0.942 | 3,683,640 |
| 3022548 | Glucose [Mass/volume] in Cerebral spinal fluid | LOINC | TRUE | mg/L | 0.927 | 172,140 |
| 3001978 | Glucose [Mass/volume] in Synovial fluid | LOINC | TRUE | mg/L | 0.918 | 6,770 |
| 46236367 | Glucose [Moles/volume] in Serum, Plasma or Blood --2 hours post meal | LOINC | TRUE | mmol/L | 0.914 | 0 |
| 3031266 | Glucose [Mass/volume] in Arterial blood | LOINC | TRUE | mg/L | 0.913 | 794,670 |
| 3007034 | Glucose [Mass/volume] in 24 hour Urine | LOINC | TRUE | mg/L | 0.912 | 94,660 |
| 3033408 | Glucose [Mass/volume] in Venous blood | LOINC | TRUE | mg/L | 0.912 | 348,250 |
| 3014305 | Glucose [Presence] in Blood by Test strip | LOINC | TRUE |  | 0.912 | 3,340 |
| 3035381 | Glucose [Moles/volume] in 24 hour Urine | LOINC | TRUE | mmol/L | 0.912 | 0 |
| 3018251 | Fasting glucose [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.911 | 622,780 |
| 3001501 | Glucose [Moles/volume] in Capillary blood by Glucometer | LOINC | TRUE | mmol/L | 0.910 | 15,729,290 |
| 3002574 | Fasting glucose [Presence] in Urine by Test strip | LOINC | TRUE |  | 0.910 | 596,910 |
| 3004501 | Glucose [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.905 | 740,310,710 |
| 3004077 | Glucose [Mass/volume] in Capillary blood | LOINC | TRUE | mg/L | 0.904 | 14,238,870 |
| 3007821 | Glucose [Moles/volume] in Serum or Plasma --baseline | LOINC | TRUE | mmol/L | 0.903 | 30,130 |
| 3042469 | Glucose [Moles/volume] in Serum or Plasma --pre-meal | LOINC | TRUE | mmol/L | 0.902 | 0 |
| 3024629 | Glucose [Mass/volume] in Urine by Test strip | LOINC | TRUE | mg/L | 0.901 | 130,388,900 |
| 46235168 | Fasting glucose [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.897 | 0 |
| 1761753 | Glucose [Moles/volume] in Mixed venous blood | LOINC | TRUE | mmol/L | 0.893 | 0 |
| 46235205 | Glucose [Moles/volume] in Cerebral spinal fluid --3rd tube | LOINC | TRUE | mmol/L | 0.890 | 0 |
| 44816585 | Glucose [Moles/volume] in 12 hour Urine | LOINC | TRUE | mmol/L | 0.889 | 0 |
| 3048522 | Glucose [Moles/volume] in Serum or Plasma --pre dose glucose | LOINC | TRUE | mmol/L | 0.889 | 0 |
| 3043536 | Glucose [Moles/volume] in Serum or Plasma --12 AM specimen | LOINC | TRUE | mmol/L | 0.889 | 0 |
| 46236950 | Fasting glucose [Moles/volume] in Serum, Plasma or Blood | LOINC | TRUE | mmol/L | 0.885 | 0 |
| 3019474 | Glucose [Mass/volume] in Serum or Plasma --pre 12 hour fast | LOINC | TRUE | mg/L | 0.885 | 0 |
| 3020650 | Glucose [Presence] in Urine | LOINC | TRUE |  | 0.882 | 38,093,470 |
| 3035729 | Glucose [Moles/volume] in Body fluid | LOINC | TRUE | mmol/L | 0.881 | 22,960 |
| 46235204 | Glucose [Moles/volume] in Cerebral spinal fluid --2nd tube | LOINC | TRUE | mmol/L | 0.879 | 0 |
| 46235203 | Glucose [Moles/volume] in Cerebral spinal fluid --1st tube | LOINC | TRUE | mmol/L | 0.878 | 0 |
| 40762876 | Glucose [Moles/volume] in Serum or Plasma --3 PM specimen | LOINC | TRUE | mmol/L | 0.877 | 0 |
| 3045291 | Glucose [Moles/volume] in Serum or Plasma --12 PM specimen | LOINC | TRUE | mmol/L | 0.874 | 0 |
| 3003453 | Glucose [Presence] in Urine by Test strip --30 minutes post dose glucose | LOINC | TRUE |  | 0.873 | 414,910 |
| 3008770 | Glucose [Moles/volume] in Urine by Test strip | LOINC | TRUE | mmol/L | 0.873 | 4,910 |
| 46235206 | Glucose [Moles/volume] in Cerebral spinal fluid --4th tube | LOINC | TRUE | mmol/L | 0.871 | 0 |
| 3000483 | Glucose [Mass/volume] in Blood | LOINC | TRUE | mg/L | 0.871 | 61,133,820 |
| 3019493 | Glucose [Presence] in Urine by Test strip --1 hour post dose glucose | LOINC | TRUE |  | 0.871 | 8,430 |
| 40766113 | Fasting glucose [Mass/volume] in Urine | LOINC | TRUE | mg/L | 0.870 | 6,760 |
| 3966401 | Fasting glucose [Moles/volume] in Venous blood | LOINC | TRUE | mmol/L | 0.868 | 0 |
| 44786994 | Glucose [Moles/volume] in Urine collected for unspecified duration | LOINC | TRUE | mmol/L | 0.866 | 0 |
| 3005589 | Glucose [Presence] in Urine by Test strip --1.5 hours post dose glucose | LOINC | TRUE |  | 0.865 | 0 |
| 645854 | Glucose [Measurement] in Urine | LOINC | FALSE |  | 0.865 | 0 |
| 3041651 | Fasting glucose [Moles/volume] in Urine | LOINC | TRUE | mmol/L | 0.863 | 0 |
| 3035214 | Glucose [Mass/volume] in Urine collected for unspecified duration | LOINC | TRUE | mg/L | 0.859 | 74,260 |
| 3020632 | Glucose [Mass/volume] in Urine --12 hours fasting | LOINC | TRUE | mg/L | 0.858 | 0 |
| 37151665 | Glucose molar concentration in CSF | SNOMED | TRUE |  | 0.853 | 0 |
| 648264 | Glucose [Measurement] in Arterial blood | LOINC | FALSE |  | 0.852 | 0 |
| 40762249 | Glucose [Moles/volume] in Urine by Automated test strip | LOINC | TRUE | mmol/L | 0.852 | 251,660 |
| 3045498 | Galactose [Moles/volume] in Urine | LOINC | TRUE | mmol/L | 0.852 | 0 |
| 648698 | Glucose [Measurement] in Venous blood | LOINC | FALSE |  | 0.850 | 0 |
| 3000361 | Glucose [Moles/time] in 24 hour Urine | LOINC | TRUE | mmol/(24.h) | 0.847 | 0 |
| 3006893 | Glucose [Moles/volume] in Specimen | LOINC | TRUE | mmol/L | 0.841 | 29,300 |
| 3039896 | Glucose [Mass/volume] in Urine by Automated test strip | LOINC | TRUE | mg/L | 0.840 | 754,820 |
| 3005478 | Glucose [Mass/time] in 24 hour Urine | LOINC | TRUE | g/(24.h) | 0.839 | 154,370 |
| 647347 | Glucose [Measurement] in Capillary blood | LOINC | FALSE |  | 0.835 | 0 |
| 40757618 | Glucose [Moles/volume] in Water | LOINC | TRUE | mmol/L | 0.834 | 0 |
| 3036782 | Glucose [Moles/volume] in Pleural fluid | LOINC | TRUE | mmol/L | 0.817 | 0 |
| 1091284 | Glucose [Moles/volume] in Interstitial fluid | LOINC | TRUE | mmol/L | 0.815 | 0 |
| 3023929 | Glycine [Moles/volume] in Cerebral spinal fluid | LOINC | TRUE | umol/L | 0.815 | 0 |
| 40757417 | Glycolate [Moles/volume] in Cerebral spinal fluid | LOINC | TRUE | umol/L | 0.810 | 0 |
| 3023044 | Glucose [Moles/volume] in Peritoneal fluid | LOINC | TRUE | mmol/L | 0.805 | 0 |
| 3042173 | Glucose [Moles/volume] in Pericardial fluid | LOINC | TRUE | mmol/L | 0.801 | 0 |
| 3040563 | Glucose [Moles/volume] in Vitreous fluid | LOINC | TRUE | mmol/L | 0.800 | 0 |
| 3040806 | Glucose [Moles/volume] in Nonbiological fluid | LOINC | TRUE | mmol/L | 0.789 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1449 | 120mgluk | mmol/l | mmol/l | 1309 | 816 | 98% | name+unit+values | 0 | [4.8, 5.3, 5.7, 6.1, 6.5, 6.8, 7.3, 7.8, 8.8] |  | N[595] |  |  |  | Glucose [Moles/volume] in Serum or Plasma --2 hours post dose glucose |
| 1450 | 120mp-glu | mmol/l | mmol/l | 97 | 95 | 30% | name+unit+values | 0 | [4.8, 5.5, 5.8, 6.2, 7.1, 8.2, 8.8, 10.5, 12.5] |  | N[53] |  |  |  | Glucose [Moles/volume] in Plasma --2 hours post dose glucose |
| 1451 | 120mp-gluk | mmol/l | mmol/l | 508 | 397 | 100% | name+unit+values | 0 | [5, 5.8, 6.3, 6.9, 7.5, 8.4, 9.2, 10.5, 12] |  | N[508] |  |  |  | Glucose [Moles/volume] in Plasma --2 hours post dose glucose |
| 1452 | 1hgluk | mmol/l | mmol/l | 386 | 265 | 91% | name+unit+values | 0 | [5.5, 6.1, 6.6, 7.1, 7.5, 8, 8.6, 9.2, 10] |  |  |  |  |  | Glucose [Moles/volume] in Serum or Plasma --1 hour post dose glucose |
| 1453 | 2hgluk | mmol/l | mmol/l | 1465 | 1090 | 93% | name+unit+values | 0 | [4.6, 5.4, 5.9, 6.4, 6.9, 7.6, 8.5, 9.6, 11.4] |  | N[15] |  |  |  | Glucose [Moles/volume] in Serum or Plasma --2 hours post dose glucose |
| 1454 | 60mgluk | mmol/l | mmol/l | 1173 | 708 | 98% | name+unit+values | 0 | [5.5, 6.2, 6.8, 7.2, 7.6, 8.1, 8.6, 9.3, 10.2] |  | N[526] |  |  |  | Glucose [Moles/volume] in Serum or Plasma --1 hour post dose glucose |
| 1455 | ab-gluk | mmol/l | mmol/l | 3961 | 2037 | 93% | name+unit+values | 0 | [5.3, 5.8, 6.3, 6.8, 7.4, 8, 8.8, 10.1, 13] | AF[4,6] AM[4,6] | A[2409] |  | Arterial blood |  | Glucose [Moles/volume] in Arterial blood |
| 1456 | ap-gluk | mmol/l | mmol/l | 1509 | 778 | 93% | name+unit+values | 0 | [5.1, 5.6, 6, 6.3, 6.8, 7.5, 8.4, 10, 12.6] |  | A[118] |  |  |  | Glucose [Moles/volume] in Arterial blood |
| 1457 | b-gluk | mmol/l | mmol/l | 663 | 352 | 44% | name+unit+values | 0 | [4.9, 5.4, 5.7, 6, 6.5, 7.1, 8, 9.4, 11.8] | AF[3.99,6.09] AM[3.84,6.22] | N[107];A[301];H[9] | B -Glukoosi | Blood |  | Glucose [Moles/volume] in Blood |
| 1458 | b-gluk |  |  | 841 | 687 | 56% | name+values | 5.23 | [5.1, 5.5, 5.8, 6.2, 6.7, 7.4, 8.4, 10.1, 13.4] |  | N[48] | B -Glukoosi | Blood |  | Glucose [Moles/volume] in Blood |
| 1459 | cb-gluk | mmol/l | mmol/l | 4603 | 2817 | 91% | name+unit+values | 0.02 | [4.8, 5.2, 5.6, 5.9, 6.4, 7, 7.8, 9.2, 12.7] | AF[3.99,6.01] AM[3.98,6.03] MF[3.97,6.05] MM[4.02,6] | N[245];A[1417];L[15];H[657];HH[116] | cB-Glukoosi | Capillary blood |  | Glucose [Moles/volume] in Capillary blood |
| 1460 | cb-gluk |  |  | 478 | 409 | 9% | name+values | 43.1 | [5.2, 5.6, 5.9, 6.3, 6.8, 7.3, 8.2, 10.3, 13.9] | AF[3.99,6.01] AM[4,6] | N[13];H[7] | cB-Glukoosi | Capillary blood |  | Glucose [Moles/volume] in Capillary blood |
| 1461 | cb-glukr | mmol/l | mmol/l | 107 | 96 | 100% | name+unit+values | 0 | [4.4, 4.6, 4.8, 5.1, 5.4, 5.8, 6.2, 6.5, 6.7] |  |  |  | Capillary blood |  | Glucose [Moles/volume] in Capillary blood |
| 1462 | fb-gluc | mmol/l | mmol/l | 220 | 27 | 100% | name+unit | 0 |  | AF[3.3,5.6] AM[3.3,5.6] |  |  | Fasting blood; Foreign body / implant |  | Glucose [Moles/volume] in Blood --fasting |
| 1463 | fb-gluk | mmol/l | mmol/l | 334 | 165 | 43% | name+unit+values | 0 | [5, 5.5, 6, 6.5, 7.1, 7.6, 8.8, 9.9, 12.7] | AF[3.34,5.65] AM[3.31,5.6] | N[45];A[194];H[22] | fB-Glukoosi | Fasting blood; Foreign body / implant |  | Glucose [Moles/volume] in Blood --fasting |
| 1464 | fb-gluk |  |  | 446 | 374 | 57% | name+values | 13.45 | [4.9, 5.1, 5.3, 5.4, 5.6, 5.8, 5.9, 6.1, 6.6] |  | N[40];A[39] | fB-Glukoosi | Fasting blood; Foreign body / implant |  | Glucose [Moles/volume] in Blood --fasting |
| 1465 | fs-gluk | mmol/l | mmol/l | 18673 | 11336 | 98% | name+unit+values | 0 | [4.8, 5, 5.1, 5.3, 5.5, 5.6, 5.8, 6.1, 6.7] | AF[4.08,6] AM[4.08,6] MF[4.15,6] | N[6603];A[1637];L[44];H[2521] | fS-Glukoosi | Fasting serum |  | Glucose [Moles/volume] in Serum or Plasma --fasting |
| 1466 | fs-gluk |  |  | 437 | 390 | 2% | name+values | 31.81 | [4.8, 5, 5.2, 5.3, 5.5, 5.6, 5.8, 6, 6.7] | AF[4.02,6] AM[4.03,6] | N[254];A[39];L[21] | fS-Glukoosi | Fasting serum |  | Glucose [Moles/volume] in Serum or Plasma --fasting |
| 1467 | li-gluk | mmol/l | mmol/l | 14177 | 10834 | 94% | name+unit+values | 0.08 | [2.9, 3.1, 3.3, 3.4, 3.5, 3.7, 3.8, 4.1, 4.8] | AF[2.45,4.27] AM[2.47,4.27] MF[2.3,4.29] MM[2.3,4.3] | N[2908];A[2390];L[115];H[527] | Li-Glukoosi | Cerebrospinal fluid |  | Glucose [Moles/volume] in Cerebral spinal fluid |
| 1468 | li-gluk |  |  | 892 | 777 | 6% | name+values | 42.94 | [3, 3.1, 3.2, 3.4, 3.5, 3.7, 4, 4.1, 4.9] | AF[2.29,4.18] AM[2.29,4.16] MF[2.3,4.3] MM[2.3,4.3] | A[189];L[8];H[11] | Li-Glukoosi | Cerebrospinal fluid |  | Glucose [Moles/volume] in Cerebral spinal fluid |
| 1469 | oma-gluk | mmol/l | mmol/l | 18900 | 3038 | 98% | name+unit+values | 0 | [5.4, 6.1, 6.8, 7.5, 8.3, 9.3, 10.5, 12, 14.6] |  |  |  |  |  | Glucose [Moles/volume] in Capillary blood |
| 1470 | oma-gluk |  |  | 292 | 223 | 2% | name | 100 |  |  |  |  |  |  | Glucose [Moles/volume] in Capillary blood |
| 1471 | p-omagluk |  |  | 11398 | 4352 | 89% | name | 100 |  |  |  |  | Plasma |  | Glucose [Moles/volume] in Plasma |
| 1472 | pika-gluk | mmol/l | mmol/l | 1899 | 740 | 97% | name+unit+values | 0 | [5.3, 5.8, 6.2, 6.7, 7.3, 8.2, 9.2, 10.8, 13.8] |  | N[26] |  |  |  | Glucose [Moles/volume] in Capillary blood |
| 1473 | pika-gluk |  |  | 54 | 38 | 3% | name | 38.89 |  |  |  |  |  |  | Glucose [Moles/volume] in Capillary blood |
| 1474 | s-gluk | mmol/l | mmol/l | 363 | 294 | 95% | name+unit+values | 0.28 | [4.7, 5, 5.2, 5.5, 5.8, 6.3, 7, 8.4, 10.9] | AF[4.04,7.16] AM[4.09,6.5] | N[79];A[35];H[61] | S -Glukoosi | Serum |  | Glucose [Moles/volume] in Serum or Plasma |
| 1475 | s-gluk |  |  | 18 | 17 | 5% | name | 100 |  |  |  | S -Glukoosi | Serum |  | Glucose [Moles/volume] in Serum or Plasma |
| 1476 | sy-gluk | mmol/l | mmol/l | 119 | 114 | 71% | name+unit+values | 0 | [1.3, 2.7, 3.5, 4.5, 4.9, 5.5, 5.9, 6.5, 7.8] |  | A[9] | Sy-Glukoosi | Synovial fluid |  | Glucose [Moles/volume] in Synovial fluid |
| 1477 | sy-gluk |  |  | 48 | 45 | 29% | name | 100 |  |  |  | Sy-Glukoosi | Synovial fluid |  | Glucose [Moles/volume] in Synovial fluid |
| 1478 | u-gluk | g/l | g/l | 18 | 12 | 0% | name+unit | 11.11 |  |  |  | U -Glukoosi | Urine |  | Glucose [Mass/volume] in Urine |
| 1479 | u-gluk | mmol/l | mmol/l | 46 | 30 | 1% | name+unit | 0 |  |  | N[11];A[12] | U -Glukoosi | Urine |  | Glucose [Moles/volume] in Urine |
| 1480 | u-gluk |  |  | 8196 | 4230 | 99% | name+values | 92.98 | [0, 0, 0, 0, 0, 1, 2, 3, 4] |  | N[140] | U -Glukoosi | Urine |  | Glucose [Presence] in Urine by Test strip |
| 1481 | vb-gluk | mmol/l | mmol/l | 16908 | 5741 | 96% | name+unit+values | 0 | [5.1, 5.5, 5.8, 6.3, 6.7, 7.3, 8.2, 9.6, 12] | AF[4,6] AM[4,6] MF[4,6] MM[4,6] | A[11078] |  | Venous blood |  | Glucose [Moles/volume] in Venous blood |
| 1482 | vb-gluk |  |  | 634 | 543 | 4% | name+values | 81.39 | [5.3, 5.6, 5.9, 6.1, 6.7, 7.2, 7.8, 9, 11.8] | AF[4,6] AM[4,6] | A[66] |  | Venous blood |  | Glucose [Moles/volume] in Venous blood |

