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
Here is group 182.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3024390 | 25-hydroxyvitamin D3 [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 1.000 | 14,300 |
| 40771025 | 25-Hydroxyvitamin D3+25-Hydroxyvitamin D2 [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 1.000 | 340,880 |
| 3028286 | Albumin [Mass/volume] in Serum or Plasma by Electrophoresis | LOINC | TRUE | g/L | 1.000 | 1,860,420 |
| 3001467 | Alkaline phosphatase.bone [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 1.000 | 17,390 |
| 3035400 | Alkaline phosphatase.liver [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 1.000 | 16,160 |
| 3015322 | Alpha 1 globulin [Mass/volume] in Serum or Plasma by Electrophoresis | LOINC | TRUE | g/L | 1.000 | 2,246,980 |
| 3005229 | Alpha 2 globulin [Mass/volume] in Serum or Plasma by Electrophoresis | LOINC | TRUE | g/L | 1.000 | 2,244,770 |
| 3043723 | Beta 1 globulin [Mass/volume] in Serum or Plasma by Electrophoresis | LOINC | TRUE | g/L | 1.000 | 486,640 |
| 3043747 | Beta 2 globulin [Mass/volume] in Serum or Plasma by Electrophoresis | LOINC | TRUE | g/L | 1.000 | 489,520 |
| 3037551 | Cancer Ag 125 [Units/volume] in Serum or Plasma | LOINC | TRUE | [arb'U] | 1.000 | 1,562,240 |
| 3006588 | Cancer Ag 15-3 [Units/volume] in Serum or Plasma | LOINC | TRUE | [arb'U] | 1.000 | 422,700 |
| 3022914 | Cancer Ag 19-9 [Units/volume] in Serum or Plasma | LOINC | TRUE | [arb'U] | 1.000 | 1,531,330 |
| 3009035 | Cobalamin (Vitamin B12) [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 1.000 | 175,910 |
| 42529200 | Cancer Ag 15-3 [Units/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | [arb'U] | 0.964 | 67,130 |
| 3051659 | 25-hydroxyvitamin D2 [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.963 | 0 |
| 42529199 | Cancer Ag 125 [Units/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | [arb'U] | 0.963 | 177,910 |
| 3046681 | Beta 2 globulin+Gamma globulin [Mass/volume] in Serum or Plasma by Electrophoresis | LOINC | TRUE | g/L | 0.955 | 0 |
| 42529201 | Cancer Ag 19-9 [Units/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | [arb'U] | 0.953 | 415,740 |
| 3002368 | Cancer Ag 125 [Units/volume] in Serum or Plasma by Dilution | LOINC | TRUE | [arb'U] | 0.949 | 0 |
| 40765040 | 25-Hydroxyvitamin D3+25-Hydroxyvitamin D2 [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.949 | 12,297,920 |
| 3036185 | Alkaline phosphatase.liver 2 [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.946 | 44,200 |
| 645470 | Cancer Ag 125 [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.945 | 0 |
| 645908 | Cancer Ag 15-3 [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.940 | 0 |
| 3035062 | Alkaline phosphatase.liver 1 [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.940 | 2,690 |
| 3027089 | Cancer Ag 15-3 [Units/volume] in Body fluid | LOINC | TRUE | 10*3.[arb'U]/L | 0.938 | 38,870 |
| 42529188 | 25-Hydroxyvitamin D3+25-Hydroxyvitamin D2 [Moles/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | nmol/L | 0.937 | 0 |
| 1469740 | 24,25-dihydroxyvitamin D3+24,25-dihydroxyvitamin D2 [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.931 | 0 |
| 3035995 | Alkaline phosphatase [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.930 | 233,686,740 |
| 3002384 | Cancer Ag 125 [Units/volume] in Body fluid | LOINC | TRUE | 10*3.[arb'U]/L | 0.928 | 144,830 |
| 3020472 | Cancer Ag 19-9 [Units/volume] in Body fluid | LOINC | TRUE | 10*3.[arb'U]/L | 0.925 | 39,160 |
| 3020149 | 25-hydroxyvitamin D3 [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.924 | 36,451,450 |
| 647002 | Cancer Ag 19-9 [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.922 | 0 |
| 1091762 | Alpha 1 globulin [Mass/volume] in Serum or Plasma | LOINC | TRUE | g/L | 0.922 | 0 |
| 3000593 | Cobalamin (Vitamin B12) [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.921 | 25,971,160 |
| 3016520 | Beta globulin [Mass/volume] in Serum or Plasma by Electrophoresis | LOINC | TRUE | g/L | 0.921 | 1,936,440 |
| 1092292 | Alpha 2 globulin [Mass/volume] in Serum or Plasma | LOINC | TRUE | g/L | 0.919 | 0 |
| 3030664 | Beta 1 globulin [Mass/volume] in Body fluid by Electrophoresis | LOINC | TRUE | g/L | 0.916 | 12,710 |
| 3044821 | Beta 2 globulin [Mass/volume] in Body fluid by Electrophoresis | LOINC | TRUE | g/L | 0.916 | 146,840 |
| 646074 | 25-Hydroxyvitamin D3+25-Hydroxyvitamin D2 [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.915 | 0 |
| 3018910 | Alkaline phosphatase.bone [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.912 | 55,160 |
| 3030947 | Beta 1 globulin/Protein.total in Serum or Plasma by Electrophoresis | LOINC | TRUE | % | 0.910 | 99,000 |
| 3007835 | Cancer Ag 125 [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.909 | 19,940 |
| 3007970 | Alkaline phosphatase.bile [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.909 | 0 |
| 40757485 | Beta 2 globulin [Mass/volume] in Urine by Electrophoresis | LOINC | TRUE | g/L | 0.908 | 6,790 |
| 40757484 | Beta 1 globulin [Mass/volume] in Urine by Electrophoresis | LOINC | TRUE | g/L | 0.907 | 1,400 |
| 3008512 | Albumin [Mass/volume] in Urine by Electrophoresis | LOINC | TRUE | g/L | 0.907 | 111,620 |
| 3012633 | Alpha 1 globulin [Mass/volume] in Body fluid by Electrophoresis | LOINC | TRUE | g/L | 0.903 | 270,020 |
| 3000337 | Cancer Ag 15-3 [Units/volume] in Pleural fluid | LOINC | TRUE | [arb'U]/L | 0.903 | 0 |
| 3022361 | Alpha 1 globulin [Mass/volume] in Urine by Electrophoresis | LOINC | TRUE | g/L | 0.903 | 21,130 |
| 46235077 | Alkaline phosphatase [Enzymatic activity/volume] in Serum, Plasma or Blood | LOINC | TRUE | U/L | 0.903 | 64,100 |
| 3027160 | Cancer Ag 125 [Units/volume] in Pleural fluid | LOINC | TRUE | [arb'U]/L | 0.901 | 0 |
| 1989343 | Cancer Ag 242 [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[iU]/L | 0.901 | 0 |
| 40760678 | 25-hydroxyvitamin D3 [Moles/volume] in Serum or Plasma --pre dose calcium | LOINC | TRUE | nmol/L | 0.900 | 0 |
| 3045561 | Albumin [Mass/volume] in Body fluid by Electrophoresis | LOINC | TRUE | g/L | 0.899 | 0 |
| 3028622 | Alkaline phosphatase.lung [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.897 | 0 |
| 1616400 | Cancer Ag 15-3 [Units/volume] in Aspirate | LOINC | TRUE | 10*3.[arb'U]/L | 0.897 | 0 |
| 3031327 | Cancer Ag 15-3 [Units/volume] in Peritoneal fluid | LOINC | TRUE | [arb'U]/L | 0.897 | 0 |
| 3044042 | Cancer Ag 50 [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[arb'U]/L | 0.895 | 0 |
| 3037039 | Alpha 2 globulin [Mass/volume] in Urine by Electrophoresis | LOINC | TRUE | mg/L | 0.895 | 15,160 |
| 3030972 | Beta 2 globulin/Protein.total in Serum or Plasma by Electrophoresis | LOINC | TRUE | % | 0.895 | 99,000 |
| 43055428 | Alpha 1 globulin/Protein.total [Pure mass fraction] in Serum or Plasma by Electrophoresis | LOINC | TRUE |  | 0.894 | 49,490 |
| 3046609 | Cholecalciferol (Vit D3) [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.893 | 0 |
| 3049536 | 25-hydroxyvitamin D2 [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.893 | 446,260 |
| 3010043 | Alpha 2 globulin [Mass/volume] in Body fluid by Electrophoresis | LOINC | TRUE | g/L | 0.893 | 146,640 |
| 3020013 | Alkaline phosphatase.intestinal [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.892 | 11,270 |
| 1988608 | Beta 2 globulin [Mass/volume] in 24 hour Urine by Electrophoresis | LOINC | TRUE | g/L | 0.890 | 0 |
| 649454 | 25-hydroxyvitamin D3 [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.890 | 0 |
| 1988171 | Alpha 1 antitrypsin [Mass/volume] in Serum or Plasma by Electrophoresis | LOINC | TRUE | mg/L | 0.889 | 0 |
| 3001090 | Cancer Ag 549 [Units/volume] in Serum or Plasma | LOINC | TRUE | [arb'U]/L | 0.889 | 0 |
| 645900 | Alkaline phosphatase.bone [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.888 | 0 |
| 1989002 | Beta 1 globulin [Mass/volume] in 24 hour Urine by Electrophoresis | LOINC | TRUE | g/L | 0.888 | 0 |
| 3002590 | Prealbumin [Mass/volume] in Serum or Plasma by Electrophoresis | LOINC | TRUE | mg/L | 0.888 | 8,740 |
| 43055424 | Alpha 2 globulin/Protein.total [Pure mass fraction] in Serum or Plasma by Electrophoresis | LOINC | TRUE |  | 0.886 | 49,490 |
| 43055432 | Albumin/Protein.total [Pure mass fraction] in Serum or Plasma by Electrophoresis | LOINC | TRUE |  | 0.886 | 49,490 |
| 3018997 | Alpha 1 globulin [Mass/volume] in Synovial fluid by Electrophoresis | LOINC | TRUE | g/L | 0.886 | 0 |
| 3003279 | Alkaline phosphatase.liver [Enzymatic activity/volume] in Serum or Plasma by Heat stability | LOINC | TRUE | U/L | 0.885 | 0 |
| 3024800 | Alpha 1 globulin/Protein.total in Serum or Plasma by Electrophoresis | LOINC | TRUE | % | 0.885 | 455,340 |
| 36659751 | 24,25-dihydroxyvitamin D3+24,25-dihydroxyvitamin D2 [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.885 | 0 |
| 3025483 | Cancer Ag 19-9 [Units/volume] in Pleural fluid | LOINC | TRUE | 10*3.[arb'U]/L | 0.885 | 0 |
| 3032226 | Cancer Ag 19-9 [Units/volume] in Peritoneal fluid | LOINC | TRUE | [arb'U]/L | 0.885 | 0 |
| 3045286 | Beta globulin+Gamma globulin [Mass/volume] in Serum or Plasma by Electrophoresis | LOINC | TRUE | g/L | 0.884 | 0 |
| 40757507 | Cobalamin (Vitamin B12) [Moles/volume] in Body fluid | LOINC | TRUE | umol/L | 0.884 | 0 |
| 1616793 | Cancer Ag 125 [Units/volume] in Aspirate | LOINC | TRUE | 10*3.[arb'U]/L | 0.883 | 0 |
| 3006330 | Alpha 2 globulin/Protein.total in Serum or Plasma by Electrophoresis | LOINC | TRUE | % | 0.881 | 433,330 |
| 3006742 | Cancer Ag 15-3 [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.881 | 9,160 |
| 3024552 | Cancer Ag 19-9 [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.879 | 90,820 |
| 3046948 | Albumin/Globulin [Mass Ratio] in Serum or Plasma by Electrophoresis | LOINC | TRUE | 1 | 0.878 | 99,050 |
| 3031930 | Cancer Ag 15-3 [Units/volume] in Pericardial fluid | LOINC | TRUE | [arb'U]/L | 0.877 | 0 |
| 3002923 | Cancer Ag 125 [Units/volume] in Body fluid by Dilution | LOINC | TRUE | 10*3.[arb'U]/L | 0.877 | 0 |
| 3002214 | Alkaline phosphatase.renal [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.877 | 0 |
| 3000939 | Alpha 2 globulin [Mass/volume] in Synovial fluid by Electrophoresis | LOINC | TRUE | g/L | 0.876 | 0 |
| 3030511 | Albumin [Mass/volume] in 24 hour Urine by Electrophoresis | LOINC | TRUE | mg/L | 0.874 | 0 |
| 3965752 | Albumin [Mass/volume] in Serum or Plasma by Nephelometry | LOINC | TRUE | g/L | 0.870 | 0 |
| 3024561 | Albumin [Mass/volume] in Serum or Plasma | LOINC | TRUE | g/L | 0.869 | 246,772,240 |
| 36031904 | 25-Hydroxyvitamin D3+25-Hydroxyvitamin D2 [Mass/volume] in Capillary blood | LOINC | TRUE | ug/L | 0.869 | 0 |
| 3009581 | Albumin [Mass/volume] in Synovial fluid by Electrophoresis | LOINC | TRUE | g/L | 0.868 | 0 |
| 1617235 | Cancer Ag 19-9 [Units/volume] in Aspirate | LOINC | TRUE | 10*3.[arb'U]/L | 0.867 | 0 |
| 40759002 | Hydroxocobalamin [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.854 | 0 |
| 40757509 | Cobalamin (Vitamin B12) [Moles/volume] in Urine | LOINC | TRUE | umol/L | 0.851 | 0 |
| 3011152 | Cobalamin (Vitamin B12) [Mass/volume] in Blood | LOINC | TRUE | ng/L | 0.841 | 96,780 |
| 3027515 | Transcobalamin II [Moles/volume] in Serum | LOINC | TRUE | pmol/L | 0.839 | 0 |
| 3032748 | Cancer Ag 19-9 [Units/volume] in Pericardial fluid | LOINC | TRUE | [arb'U]/L | 0.835 | 0 |
| 3021311 | Cobalt [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.820 | 0 |
| 3022648 | Aquacobalamin [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.816 | 0 |
| 40757508 | Cobalamin (Vitamin B12) [Mass/volume] in Body fluid | LOINC | TRUE | mg/L | 0.810 | 376,120 |
| 3016724 | Homocysteine [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.809 | 1,050,440 |
| 43054903 | Holo-transcobalamin II [Moles/volume] in Serum | LOINC | TRUE | pmol/L | 0.769 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5121 | b12-vitamiini | pmol/l | pmol/l | 245 | 231 | 97% | name+unit+values | 0 | [278, 327, 385, 422, 460, 501, 574, 655, 812] | AF[145,570] AM[145,570] | N[169];A[76] |  |  |  | Cobalamin (Vitamin B12) [Moles/volume] in Serum or Plasma |
| 5122 | b12-vitamiini |  |  | 7 | 7 | 3% | name | 100 |  |  |  |  |  |  | Cobalamin (Vitamin B12) [Moles/volume] in Serum or Plasma |
| 5123 | ca12-5antigeeni | u/ml | u/ml | 560 | 296 | 98% | name+unit+values | 0 | [6.5, 9, 11, 12.2, 15.2, 19.9, 26, 36.9, 118.2] | AF[0,35] | N[26];A[56];H[61] |  |  |  | Cancer Ag 125 [Units/volume] in Serum or Plasma |
| 5124 | ca12-5antigeeni |  |  | 11 | 10 | 2% | name | 100 |  |  |  |  |  |  | Cancer Ag 125 [Units/volume] in Serum or Plasma |
| 5125 | ca15-3antigeeni | u/ml | u/ml | 201 | 117 | 100% | name+unit+values | 0 | [11, 15, 22, 24, 29, 33, 43, 122, 345] |  | A[105];H[11] |  |  |  | Cancer Ag 15-3 [Units/volume] in Serum or Plasma |
| 5126 | ca19-9antigeeni | u/ml | u/ml | 509 | 298 | 88% | name+unit+values | 0 | [6, 8, 11, 15.7, 24, 39, 84, 216, 1140] |  | A[139];H[94] |  |  |  | Cancer Ag 19-9 [Units/volume] in Serum or Plasma |
| 5127 | ca19-9antigeeni |  |  | 71 | 38 | 12% | name | 100 |  |  |  |  |  |  | Cancer Ag 19-9 [Units/volume] in Serum or Plasma |
| 5128 | d-vitamiini-25-oh | nmol/l | nmol/l | 3477 | 2710 | 98% | name+unit+values | 0 | [49, 58, 65, 72, 79, 85, 93, 103, 119] | AF[50,375] AM[50,] | N[467];A[394] |  |  |  | 25-Hydroxyvitamin D3+25-Hydroxyvitamin D2 [Moles/volume] in Serum or Plasma |
| 5129 | d-vitamiini-25-oh |  |  | 68 | 57 | 2% | name | 100 |  | AF[50,] AM[50,] | N[6];A[8] |  |  |  | 25-Hydroxyvitamin D3+25-Hydroxyvitamin D2 [Moles/volume] in Serum or Plasma |
| 5130 | maksa-1-isoentsyymi | u/l | u/l | 136 | 130 | 94% | name+unit+values | 0 | [33, 45, 51, 60, 66, 81, 92, 110, 172] | AF[0,68] AM[0,67] | N[62];A[27];H[28] |  |  |  | Alkaline phosphatase.liver [Enzymatic activity/volume] in Serum or Plasma |
| 5131 | maksa-1-isoentsyymi |  |  | 9 | 9 | 6% | name | 100 |  |  |  |  |  |  | Alkaline phosphatase.liver [Enzymatic activity/volume] in Serum or Plasma |
| 5132 | maksa-2-isoentsyymi | u/l | u/l | 119 | 113 | 94% | name+unit+values | 0 | [4, 6, 7, 9, 10, 17, 24, 50, 76] | AF[0,12] AM[0,12] | N[58];A[27];H[23] |  |  |  | Alkaline phosphatase.bone [Enzymatic activity/volume] in Serum or Plasma |
| 5133 | maksa-2-isoentsyymi |  |  | 7 | 7 | 6% | name | 100 |  |  |  |  |  |  | Alkaline phosphatase.bone [Enzymatic activity/volume] in Serum or Plasma |
| 5134 | p-b12-vitamiini(pi) | pmol/l | pmol/l | 27 | 23 | 100% | name+unit | 0 |  |  | N[19];A[8] |  | Plasma |  | Cobalamin (Vitamin B12) [Moles/volume] in Plasma |
| 5135 | p-ca12-5antigeeni | u/ml | u/ml | 953 | 403 | 99% | name+unit+values | 0 | [7.7, 9.2, 10.7, 13.1, 16, 21.3, 33, 54, 109] | AF[0,35] | N[562];A[266] |  | Plasma |  | Cancer Ag 125 [Units/volume] in Plasma |
| 5136 | p-ca12-5antigeeni |  |  | 6 | 6 | 1% | name | 0 |  | AF[,35] |  |  | Plasma |  | Cancer Ag 125 [Units/volume] in Plasma |
| 5137 | p-ca19-9antigeeni | u/ml | u/ml | 958 | 435 | 89% | name+unit+values | 0 | [5.5, 7.4, 10.4, 14.5, 22.5, 46.1, 112, 313, 1148] |  | N[458];A[444] |  | Plasma |  | Cancer Ag 19-9 [Units/volume] in Plasma |
| 5138 | p-ca19-9antigeeni |  |  | 117 | 57 | 11% | name | 100 |  |  | N[91] |  | Plasma |  | Cancer Ag 19-9 [Units/volume] in Plasma |
| 5139 | p-d-vitamiini-25-oh | nmol/l | nmol/l | 1647 | 1524 | 100% | name+unit+values | 0.06 | [51, 59, 66, 71, 77, 84, 91, 100, 114] | AF[50,] AM[50,] | N[1177];A[150] |  | Plasma |  | 25-Hydroxyvitamin D3+25-Hydroxyvitamin D2 [Moles/volume] in Plasma |
| 5140 | p-d-vitamiini-25-oh |  |  | 7 | 7 | 0% | name | 0 |  |  | A[7] |  | Plasma |  | 25-Hydroxyvitamin D3+25-Hydroxyvitamin D2 [Moles/volume] in Plasma |
| 5141 | p-dvitamiini-25-oh | nmol/l | nmol/l | 28 | 25 | 100% | name+unit | 0 |  |  |  |  | Plasma |  | 25-Hydroxyvitamin D3+25-Hydroxyvitamin D2 [Moles/volume] in Plasma |
| 5142 | s-albumiini-fraktio | g/l | g/l | 3544 | 1631 | 98% | name+unit+values | 0 | [33.3, 37.1, 38.9, 40.3, 41.6, 42.8, 44.1, 45.4, 47.1] | AF[41.76,53.42] AM[41.83,53.46] | N[1952];A[1541] |  | Serum |  | Albumin [Mass/volume] in Serum or Plasma by Electrophoresis |
| 5143 | s-albumiinifraktio | g/l | g/l | 1063 | 459 | 100% | name+unit+values | 0 | [31.8, 34.5, 36.5, 38, 39.5, 40.8, 41.9, 43.1, 44.4] | AF[31,46.5] | N[7];A[120] |  | Serum |  | Albumin [Mass/volume] in Serum or Plasma by Electrophoresis |
| 5144 | s-alfa-1-fraktio | g/l | g/l | 4594 | 2077 | 98% | name+unit+values | 0 | [1.4, 1.6, 1.7, 1.9, 2.1, 2.4, 2.6, 2.9, 3.3] | AF[1.28,2.84] AM[1.3,2.89] | N[2686];A[827] |  | Serum |  | Alpha 1 globulin [Mass/volume] in Serum or Plasma by Electrophoresis |
| 5145 | s-alfa-2-fraktio | g/l | g/l | 4589 | 2075 | 98% | name+unit+values | 0 | [5.5, 6, 6.4, 6.7, 7, 7.3, 7.6, 8.1, 8.9] | AF[5,8.71] AM[4.99,8.75] | N[2702];A[813] |  | Serum |  | Alpha 2 globulin [Mass/volume] in Serum or Plasma by Electrophoresis |
| 5146 | s-alfa-2-fraktio |  |  | 91 | 88 | 2% | name+values | 3.3 | [5.8, 6.1, 6.5, 6.9, 7.3, 7.6, 8.2, 8.6, 9.7] | AF[5.03,9.57] | N[74] |  | Serum |  | Alpha 2 globulin [Mass/volume] in Serum or Plasma by Electrophoresis |
| 5147 | s-b12-vitamiini | pmol/l | pmol/l | 1030 | 946 | 96% | name+unit+values | 0.39 | [231, 289, 329, 371, 424, 490, 565, 681, 862] | AF[167.82,654.82] AM[158.05,621.41] | N[115];A[291];H[20] |  | Serum |  | Cobalamin (Vitamin B12) [Moles/volume] in Serum or Plasma |
| 5148 | s-b12-vitamiini |  |  | 46 | 42 | 4% | name | 73.91 |  |  | N[10];A[18] |  | Serum |  | Cobalamin (Vitamin B12) [Moles/volume] in Serum or Plasma |
| 5149 | s-b12-vitamiini(ko) | pmol/l | pmol/l | 51 | 47 | 100% | name+unit | 5.88 |  | AF[151.32,667.22] AM[146.4,661.6] |  |  | Serum |  | Cobalamin (Vitamin B12) [Moles/volume] in Serum or Plasma |
| 5150 | s-b12-vitamiini(pi) | pmol/l | pmol/l | 39 | 34 | 100% | name+unit | 0 |  |  |  |  | Serum |  | Cobalamin (Vitamin B12) [Moles/volume] in Serum or Plasma |
| 5151 | s-beta-1-fraktio | g/l | g/l | 4579 | 2066 | 98% | name+unit+values | 0 | [3.5, 3.7, 3.9, 4.1, 4.2, 4.4, 4.6, 4.8, 5.2] | AF[3.67,5.77] AM[3.66,5.77] | N[2823];A[782] |  | Serum |  | Beta 1 globulin [Mass/volume] in Serum or Plasma by Electrophoresis |
| 5152 | s-beta-2-fraktio | g/l | g/l | 4550 | 2046 | 98% | name+unit+values | 0 | [1.9, 2.2, 2.4, 2.6, 2.8, 3.1, 3.4, 4, 4.9] | AF[1.21,3.86] AM[1.23,3.89] | N[2749];A[891] |  | Serum |  | Beta 2 globulin [Mass/volume] in Serum or Plasma by Electrophoresis |
| 5153 | s-ca12-5antigeeni | u/ml | u/ml | 570 | 224 | 96% | name+unit+values | 0 | [7, 9, 11, 14, 19, 27, 52, 95, 281] |  | A[205] |  | Serum |  | Cancer Ag 125 [Units/volume] in Serum or Plasma |
| 5154 | s-ca12-5antigeeni |  |  | 23 | 20 | 4% | name | 100 |  |  |  |  | Serum |  | Cancer Ag 125 [Units/volume] in Serum or Plasma |
| 5155 | s-d-vitamiini-25-oh | nmol/l | nmol/l | 10069 | 6741 | 99% | name+unit+values | 0.02 | [49, 59, 67, 73, 79, 85, 93, 103, 120] | AF[50,350] AM[50,375] MF[50,] MM[50,] | N[2204];A[897];L[159] |  | Serum |  | 25-Hydroxyvitamin D3+25-Hydroxyvitamin D2 [Moles/volume] in Serum or Plasma |
| 5156 | s-d-vitamiini-25-oh |  |  | 53 | 43 | 1% | name | 83.02 |  |  |  |  | Serum |  | 25-Hydroxyvitamin D3+25-Hydroxyvitamin D2 [Moles/volume] in Serum or Plasma |
| 5157 | s-d3-vitamiini-25-oh | nmol/l | nmol/l | 53 | 51 | 100% | name+unit | 0 |  |  |  |  | Serum |  | 25-Hydroxyvitamin D3 [Moles/volume] in Serum or Plasma |
| 5158 | s-maksa-1-isoentsyymi | u/l | u/l | 303 | 279 | 92% | name+unit+values | 0.33 | [30, 42, 51, 58, 67, 75, 90, 110, 174] |  | N[21];A[102];H[30] |  | Serum |  | Alkaline phosphatase.liver [Enzymatic activity/volume] in Serum or Plasma |
| 5159 | s-maksa-1-isoentsyymi |  |  | 27 | 24 | 8% | name | 100 |  |  |  |  | Serum |  | Alkaline phosphatase.liver [Enzymatic activity/volume] in Serum or Plasma |
| 5160 | s-maksa-2-isoentsyymi | u/l | u/l | 301 | 277 | 92% | name+unit+values | 0 | [4, 5, 6, 8, 10, 13, 19, 29, 53] |  | N[27];A[97];H[24] |  | Serum |  | Alkaline phosphatase.bone [Enzymatic activity/volume] in Serum or Plasma |
| 5161 | s-maksa-2-isoentsyymi |  |  | 27 | 24 | 8% | name | 100 |  |  |  |  | Serum |  | Alkaline phosphatase.bone [Enzymatic activity/volume] in Serum or Plasma |

