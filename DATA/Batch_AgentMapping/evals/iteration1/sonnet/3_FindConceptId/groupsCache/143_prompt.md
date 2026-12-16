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
Here is group 143.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3017179 | Broad casts [#/area] in Urine sediment by Microscopy low power field | LOINC | TRUE | /[LPF] | 1.000 | 2,258,340 |
| 3011483 | Granular casts [#/area] in Urine sediment by Microscopy low power field | LOINC | TRUE | /[LPF] | 1.000 | 8,578,880 |
| 3030467 | Casts [#/volume] in Urine by Automated count | LOINC | TRUE | 10*6/L | 1.000 | 211,150 |
| 1092199 | Hyaline casts [#/volume] in Urine | LOINC | TRUE | 10*6/L | 1.000 | 0 |
| 3030981 | Hyaline casts [#/volume] in Urine by Automated count | LOINC | TRUE | 10*6/L | 1.000 | 813,770 |
| 3010189 | Epithelial cells [#/area] in Urine sediment by Microscopy high power field | LOINC | TRUE | /[HPF] | 1.000 | 71,435,870 |
| 3000850 | Epithelial cells [#/volume] in Urine | LOINC | TRUE | 10*6/L | 1.000 | 667,050 |
| 3022509 | Hyaline casts [#/area] in Urine sediment by Microscopy low power field | LOINC | TRUE | /[LPF] | 1.000 | 15,340,670 |
| 3020851 | Waxy casts [#/area] in Urine sediment by Microscopy low power field | LOINC | TRUE | /[LPF] | 1.000 | 3,055,720 |
| 3049714 | Procollagen type I.N-terminal propeptide [Mass/volume] in Serum | LOINC | TRUE | ug/L | 0.991 | 129,690 |
| 1469831 | Hyaline casts [#/volume] in Urine sediment by Automated count | LOINC | TRUE | 10*6/L | 0.988 | 0 |
| 21491346 | Pathologic casts [#/volume] in Urine by Automated count | LOINC | TRUE | 10*6/L | 0.984 | 0 |
| 36303442 | Epithelial cells [#/volume] in Urine by Automated | LOINC | TRUE | 10*6/L | 0.974 | 211,150 |
| 42869547 | Procollagen type III.N-terminal propeptide [Mass/volume] in Serum | LOINC | TRUE | ug/L | 0.972 | 3,910 |
| 40760866 | Procollagen type III.N-terminal propeptide [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.969 | 0 |
| 3035851 | Transitional cells [#/area] in Urine sediment by Microscopy high power field | LOINC | TRUE | /[HPF] | 0.969 | 2,001,330 |
| 3001008 | Epithelial cells.squamous [#/area] in Urine sediment by Microscopy high power field | LOINC | TRUE | /[HPF] | 0.965 | 11,910,750 |
| 3044844 | Fine Granular Casts [#/area] in Urine sediment by Microscopy low power field | LOINC | TRUE | /[LPF] | 0.954 | 762,580 |
| 3029879 | Epithelial cells.squamous [#/volume] in Urine by Automated count | LOINC | TRUE | 10*6/L | 0.954 | 208,750 |
| 3030306 | Epithelial cells.non-squamous [#/volume] in Urine by Automated count | LOINC | TRUE | 10*6/L | 0.953 | 33,740 |
| 46236075 | Procollagen type I.N-terminal propeptide [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | ug/L | 0.946 | 17,060 |
| 3004391 | Epithelial cells [#/volume] in Urine by Manual count | LOINC | TRUE | 10*6/L | 0.943 | 139,050 |
| 3038235 | Waxy casts [#/area] in Urine sediment by Microscopy high power field | LOINC | TRUE | /[HPF] | 0.942 | 0 |
| 36304079 | Mucus [Presence] in Urine sediment | LOINC | TRUE |  | 0.941 | 592,760 |
| 21491345 | Pathologic casts [#/area] in Urine by Automated count | LOINC | TRUE | /[HPF] | 0.940 | 0 |
| 3029741 | Coarse Granular Casts [#/area] in Urine sediment by Microscopy low power field | LOINC | TRUE | /[LPF] | 0.938 | 194,760 |
| 3042062 | Epithelial cells.non-squamous [#/area] in Urine sediment by Microscopy high power field | LOINC | TRUE | /[HPF] | 0.932 | 4,094,730 |
| 3043722 | Hyaline casts [#/area] in Urine sediment by Automated count | LOINC | TRUE | /[HPF] | 0.928 | 6,848,910 |
| 3043366 | Epithelial cells [#/area] in Urine sediment by Microscopy low power field | LOINC | TRUE | /[LPF] | 0.928 | 463,900 |
| 3015023 | Epithelial cells.renal [#/area] in Urine sediment by Microscopy high power field | LOINC | TRUE | /[HPF] | 0.925 | 3,211,370 |
| 3002587 | RBC casts [#/area] in Urine sediment by Microscopy low power field | LOINC | TRUE | /[LPF] | 0.924 | 4,914,540 |
| 3047065 | Granular casts [#/area] in Urine sediment by Microscopy high power field | LOINC | TRUE | /[HPF] | 0.921 | 7,140 |
| 3009220 | Epithelial cells.squamous [#/volume] in Urine sediment | LOINC | TRUE | 10*3/L | 0.921 | 4,177,890 |
| 3046561 | Hyaline casts [#/area] in Urine sediment by Microscopy high power field | LOINC | TRUE | /[HPF] | 0.916 | 1,335,990 |
| 3047166 | Epithelial cells [#/area] in Urine sediment by Automated count | LOINC | TRUE | /[HPF] | 0.913 | 162,840 |
| 3045874 | Casts [#/area] in Urine sediment by Automated count | LOINC | TRUE | /[HPF] | 0.911 | 221,840 |
| 37208672 | Procollagen type III N-terminal propeptide mass concentration in serum | SNOMED | TRUE |  | 0.911 | 0 |
| 3005658 | Casts [#/area] in Urine sediment by Microscopy low power field | LOINC | TRUE | /[LPF] | 0.910 | 36,778,250 |
| 3046266 | Transitional cells [#/area] in Urine sediment by Microscopy low power field | LOINC | TRUE | /[LPF] | 0.908 | 20,680 |
| 3011760 | Epithelial cells.extrarenal [#/area] in Urine sediment by Microscopy high power field | LOINC | TRUE | /[HPF] | 0.906 | 50,240 |
| 36306016 | Hyaline casts [#/area] in Urine sediment | LOINC | TRUE | /[LPF] | 0.903 | 78,630 |
| 1091601 | Epithelial cells [#/area] in Urine sediment | LOINC | TRUE | /[LPF] | 0.897 | 0 |
| 3028330 | Procollagen type III [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.897 | 0 |
| 3043749 | Fine Granular Casts [#/area] in Urine sediment by Microscopy high power field | LOINC | TRUE | /[HPF] | 0.895 | 36,360 |
| 3046731 | Epithelial cells.squamous [#/area] in Urine sediment by Microscopy low power field | LOINC | TRUE | /[LPF] | 0.894 | 154,750 |
| 3042588 | Mixed cellular casts [#/area] in Urine sediment by Microscopy low power field | LOINC | TRUE | /[LPF] | 0.892 | 2,008,470 |
| 3020322 | Bladder cells [#/area] in Urine sediment by Microscopy high power field | LOINC | TRUE | /[HPF] | 0.891 | 0 |
| 36305963 | Granular casts [#/area] in Urine sediment | LOINC | TRUE | /[LPF] | 0.890 | 560,830 |
| 3029162 | Epithelial cells.squamous [#/area] in Urine sediment by Automated count | LOINC | TRUE | /[HPF] | 0.886 | 6,848,910 |
| 3041412 | Epithelial cells.non-squamous [#/area] in Urine sediment by Automated count | LOINC | TRUE | /[HPF] | 0.885 | 186,910 |
| 37208671 | Procollagen type III N-terminal propeptide arbitrary concentration in serum | SNOMED | TRUE |  | 0.883 | 0 |
| 1091356 | Transitional cells [#/area] in Urine sediment | LOINC | TRUE | /[HPF] | 0.882 | 0 |
| 1091094 | Granular casts [#/area] in Urine | LOINC | TRUE | /[HPF] | 0.882 | 0 |
| 1988296 | Hyaline-granular casts [#/volume] in Urine sediment by Computer assisted method | LOINC | TRUE | 10*6/L | 0.881 | 0 |
| 40759746 | Procollagen type III [Mass/volume] in Serum | LOINC | TRUE | ug/L | 0.878 | 0 |
| 36304467 | Waxy casts [#/area] in Urine sediment | LOINC | TRUE | /[LPF] | 0.877 | 39,310 |
| 3043863 | Epithelial casts [#/area] in Urine sediment by Microscopy high power field | LOINC | TRUE | /[HPF] | 0.876 | 0 |
| 3030974 | Coarse Granular Casts [#/area] in Urine sediment by Microscopy high power field | LOINC | TRUE | /[HPF] | 0.876 | 1,330 |
| 1091227 | Hyaline casts [#/area] in Urine by Computer assisted method | LOINC | TRUE | /[HPF] | 0.875 | 0 |
| 3020297 | Epithelial cells.renal [#/volume] in Urine sediment | LOINC | TRUE | 10*3/L | 0.870 | 71,820 |
| 3024290 | Epithelial casts [#/area] in Urine sediment by Microscopy low power field | LOINC | TRUE | /[LPF] | 0.870 | 2,258,340 |
| 3041957 | Epithelial cells.non-squamous [#/area] in Urine sediment by Microscopy low power field | LOINC | TRUE | /[LPF] | 0.870 | 259,220 |
| 3039359 | Mucus [Presence] in Urine by Automated | LOINC | TRUE |  | 0.868 | 893,020 |
| 3006175 | Mucus [Presence] in Urine sediment by Light microscopy | LOINC | TRUE |  | 0.868 | 21,739,590 |
| 1092420 | Epithelial cells.non-squamous [#/area] in Urine sediment | LOINC | TRUE | /[HPF] | 0.866 | 0 |
| 1092008 | Casts [#/area] in Urine sediment | LOINC | TRUE | /[HPF] | 0.861 | 0 |
| 3030605 | Pseudocasts [#/area] in Urine sediment by Microscopy low power field | LOINC | TRUE | /[LPF] | 0.860 | 0 |
| 1092204 | Epithelial cells.squamous [#/area] in Urine sediment | LOINC | TRUE | /[HPF] | 0.859 | 0 |
| 43055193 | Pathologic casts [Presence] in Urine by Automated | LOINC | TRUE |  | 0.858 | 14,660 |
| 3021530 | Procollagen type I [Mass/volume] in Serum | LOINC | TRUE | ug/L | 0.857 | 1,690 |
| 3002052 | WBC casts [#/area] in Urine sediment by Microscopy low power field | LOINC | TRUE | /[LPF] | 0.855 | 5,594,120 |
| 3042421 | RBC casts [#/area] in Urine sediment by Microscopy high power field | LOINC | TRUE | /[HPF] | 0.855 | 2,001,330 |
| 3039904 | Epithelial cells.renal [#/volume] in Urine by Computer assisted method | LOINC | TRUE | 10*6/L | 0.854 | 19,440 |
| 1092035 | Epithelial cells.squamous [#/area] in Urine by Computer assisted method | LOINC | TRUE | /[HPF] | 0.849 | 0 |
| 4213656 | Procollagen type III N-terminal propeptide level | SNOMED | TRUE |  | 0.843 | 0 |
| 3039902 | Granular casts [#/volume] in Urine by Computer assisted method | LOINC | TRUE | 10*6/L | 0.843 | 7,430 |
| 3030405 | Hyaline casts [Presence] in Urine by Automated | LOINC | TRUE |  | 0.841 | 130,030 |
| 36303515 | Broad casts [#/area] in Urine sediment | LOINC | TRUE | /[LPF] | 0.839 | 0 |
| 3041661 | Epithelial casts [#/volume] in Urine by Computer assisted method | LOINC | TRUE | 10*6/L | 0.837 | 0 |
| 36304849 | RBC casts [#/area] in Urine sediment | LOINC | TRUE | /[LPF] | 0.835 | 39,310 |
| 3015913 | Fatty casts [#/area] in Urine sediment by Microscopy low power field | LOINC | TRUE | /[LPF] | 0.834 | 1,259,170 |
| 1091481 | Hyaline casts [Presence] in Urine sediment | LOINC | TRUE |  | 0.834 | 0 |
| 647537 | Epithelial cells [Measurement] in Urine sediment | LOINC | FALSE |  | 0.833 | 0 |
| 3041673 | Urinalysis type of non-squamous epithelial cells panel [#/volume] - Urine by Computer assisted method | LOINC | TRUE |  | 0.832 | 414,850 |
| 3032238 | Epithelial cells.non-squamous [Presence] in Urine by Automated | LOINC | TRUE |  | 0.831 | 41,670 |
| 3002864 | Erythrocytes [#/volume] in Urine by Automated count | LOINC | TRUE | 10*6/L | 0.831 | 4,886,040 |
| 3040799 | Casts [Presence] in Urine by Automated | LOINC | TRUE |  | 0.830 | 31,820 |
| 3041694 | Casts type not specified [#/volume] in Urine by Computer assisted method | LOINC | TRUE | 10*6/L | 0.828 | 0 |
| 1092007 | Epithelial cells.non-squamous [Presence] in Urine | LOINC | TRUE |  | 0.825 | 0 |
| 36304468 | Casts [Presence] in Urine | LOINC | TRUE |  | 0.824 | 11,270 |
| 3046825 | Epithelial cells.renal [#/area] in Urine sediment by Microscopy low power field | LOINC | TRUE | /[LPF] | 0.822 | 0 |
| 3035124 | Erythrocytes [#/area] in Urine sediment by Microscopy high power field | LOINC | TRUE | /[HPF] | 0.822 | 72,649,860 |
| 647683 | Hyaline casts [Measurement] in Urine sediment | LOINC | FALSE |  | 0.822 | 0 |
| 3041130 | Mixed cellular casts [#/volume] in Urine by Computer assisted method | LOINC | TRUE | 10*6/L | 0.812 | 0 |
| 3040501 | WBC casts [#/volume] in Urine by Computer assisted method | LOINC | TRUE | 10*6/L | 0.811 | 0 |
| 1091548 | Mucus [#/area] in Urine sediment | LOINC | TRUE | /[LPF] | 0.807 | 0 |
| 1091888 | Epithelial cells.renal [#/area] in Urine sediment | LOINC | TRUE | /[HPF] | 0.804 | 0 |
| 1092319 | Casts [Presence] in Urine sediment | LOINC | TRUE |  | 0.801 | 0 |
| 3042209 | Waxy casts [#/volume] in Urine sediment | LOINC | TRUE | 10*3/L | 0.801 | 560,830 |
| 4166553 | Procollagen type I amino-terminal propeptide level | SNOMED | TRUE |  | 0.796 | 7,090 |
| 3965477 | Pathologic casts [Presence] in Urine sediment by Light microscopy | LOINC | TRUE |  | 0.796 | 0 |
| 44812286 | Serum procollagen type III N-terminal propeptide measurement | SNOMED | TRUE |  | 0.790 | 0 |
| 3041980 | Urinalysis type of cast panel [#/volume] - Urine by Computer assisted method | LOINC | TRUE |  | 0.783 | 0 |
| 44812287 | Serum procollagen type I N-terminal propeptide measurement | SNOMED | TRUE |  | 0.781 | 0 |
| 1469591 | Tubular cells [#/volume] in Urine sediment | LOINC | TRUE | /uL | 0.778 | 0 |
| 40761537 | Casts [Type] in Urine sediment by Light microscopy | LOINC | TRUE |  | 0.759 | 633,130 |
| 3024008 | Mucus [Presence] in Sputum by Light microscopy | LOINC | TRUE |  | 0.725 | 0 |
| 3032269 | Mucus [Presence] in Stool by Light microscopy | LOINC | TRUE |  | 0.720 | 0 |
| 36303790 | Epithelial cells [Presence] in Urine | LOINC | TRUE |  | 0.720 | 34,860 |
| 3029363 | Mucus [#/volume] in Urine by Automated count | LOINC | TRUE | 10*6/L | 0.710 | 376,460 |
| 3033262 | Mucus [#/area] in Urine sediment by Automated count | LOINC | TRUE | /[HPF] | 0.707 | 429,760 |
| 36304419 | Bacteria [Presence] in Urine | LOINC | TRUE |  | 0.704 | 560,830 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 4058 | lieriöt | e6/l | e6/l | 32470 | 15827 | 97% | name+unit+values | 0 | [0, 0, 0, 0, 0, 0.1, 0.28, 0.42, 1] | AF[0,1] AM[0,1] MF[0,1] MM[0,1] | N[12895];A[1004];H[1826] |  |  |  | Casts [#/volume] in Urine by Automated count |
| 4059 | lieriöt |  |  | 1087 | 982 | 3% | name | 100 |  |  | N[516] |  |  |  | Casts [#/volume] in Urine |
| 4060 | s-piiinp | u/ml | u/ml | 31 | 30 | 1% | name+unit | 0 |  |  | H[15] | S -Prokollageeni III:n aminoterminaalinen propeptidi | Serum |  | Procollagen type III N-terminal propeptide [Units/volume] in Serum or Plasma |
| 4061 | s-piiinp | ug/l | ug/l | 2148 | 1312 | 89% | name+unit+values | 0.14 | [5.2, 6.2, 7.05, 8, 8.9, 9.7, 11, 12.45, 15.3] | AF[3.87,9.54] AM[,8.1] | N[63];A[677];H[79] | S -Prokollageeni III:n aminoterminaalinen propeptidi | Serum |  | Procollagen type III N-terminal propeptide [Mass/volume] in Serum or Plasma |
| 4062 | s-pinp | ug/l | ug/l | 3765 | 1753 | 97% | name+unit+values | 0 | [17.5, 23, 30, 36, 45, 57, 72, 99, 175] | AF[15,59] AM[15,59] | N[541];A[839];L[37];H[316] | S -Prokollageeni I:n aminoterminaalinen propeptidi | Serum |  | Procollagen type I N-terminal propeptide [Mass/volume] in Serum or Plasma |
| 4063 | s-pinp |  |  | 134 | 112 | 3% | name | 93.28 |  | AF[15,59] AM[15,59] | A[61] | S -Prokollageeni I:n aminoterminaalinen propeptidi | Serum |  | Procollagen type I N-terminal propeptide [Mass/volume] in Serum or Plasma |
| 4064 | u-epi | e6/l | e6/l | 8723 | 2678 | 98% | name+unit+values | 0 | [0.2, 0.8, 1, 1.7, 2.2, 3.4, 5, 8.8, 18.4] | AF[0,10] AM[0,10] MF[0,10] MM[0,10] |  |  | Urine |  | Epithelial cells [#/volume] in Urine by Automated count |
| 4065 | u-epi |  |  | 199 | 183 | 2% | name | 100 |  | AF[0,10] |  |  | Urine |  | Epithelial cells [#/volume] in Urine |
| 4066 | u-epilevy | e6/l | e6/l | 15950 | 8480 | 98% | name+unit+values | 0 | [0, 0.1, 0.3, 0.6, 1, 1.4, 2.5, 4.8, 11.6] | AF[0,10] AM[0,10] MF[0,10] MM[0,10] | A[771];H[1052] |  | Urine |  | Squamous epithelial cells [#/volume] in Urine by Automated count |
| 4067 | u-epilevy |  |  | 248 | 233 | 2% | name | 100 |  | AF[0,10] | A[9];H[8] |  | Urine |  | Squamous epithelial cells [#/volume] in Urine |
| 4068 | u-epipien | e6/l | e6/l | 17739 | 9134 | 99% | name+unit+values | 0 | [0.1, 0.2, 0.4, 0.6, 0.9, 1.1, 1.7, 2.7, 5.2] | AF[0,1] AM[0,1] MF[0,1] MM[0,1] | A[3247];H[3945] |  | Urine |  | Small round epithelial cells [#/volume] in Urine by Automated count |
| 4069 | u-epipien |  |  | 240 | 226 | 1% | name | 100 |  |  |  |  | Urine |  | Small round epithelial cells [#/volume] in Urine |
| 4070 | u-epit | e6/l | e6/l | 189498 | 74467 | 94% | name+unit+values | 0.13 | [0.2, 1, 1, 1.8, 2, 3.1, 5, 8, 16.3] | AF[0,10] AM[0,10] MF[0,10] MM[0,10] | N[3511];A[19793];H[2070] |  | Urine |  | Epithelial cells [#/volume] in Urine by Automated count |
| 4071 | u-epit | u/field | u/field | 324 | 235 | 0% | name+unit+values | 0 | [0, 0, 0, 0, 1, 1, 2, 2, 4] |  | A[47] |  | Urine |  | Epithelial cells [#/area] in Urine sediment by Microscopy high power field |
| 4072 | u-epit |  |  | 10746 | 7848 | 5% | name | 100 |  | AF[0,10] AM[0,10] MF[0,10] MM[0,10] | N[1072];A[112];H[18] |  | Urine |  | Epithelial cells [#/volume] in Urine |
| 4073 | u-epitel |  | u/field | 1994 | 844 | 59% | name+unit+values | 43.78 | [0, 0, 0, 0, 1, 1, 1, 1, 2] | AF[0,4] AM[0,4] | N[1937];A[57] |  | Urine |  | Epithelial cells [#/area] in Urine sediment by Microscopy high power field |
| 4074 | u-epitel | u/field | u/field | 1382 | 506 | 41% | name+unit+values | 0 | [0, 0, 0, 0, 0, 0, 0, 1, 2] |  | N[1382] |  | Urine |  | Epithelial cells [#/area] in Urine sediment by Microscopy high power field |
| 4075 | u-epitla | e6/l | e6/l | 2612 | 1465 | 98% | name+unit+values | 0.04 | [0, 1, 1, 2, 3, 3, 5, 8, 14] | AF[,10] AM[,10] | A[393] |  | Urine |  | Non-squamous epithelial cells [#/volume] in Urine by Automated count |
| 4076 | u-epitla |  |  | 66 | 59 | 2% | name | 100 |  |  |  |  | Urine |  | Non-squamous epithelial cells [#/volume] in Urine |
| 4077 | u-epitlevy | u/field | u/field | 14 | 11 | 100% | name+unit | 0 |  |  |  |  | Urine |  | Squamous epithelial cells [#/area] in Urine sediment by Microscopy high power field |
| 4078 | u-erylier |  |  | 24 | 23 | 49% | name | 100 |  |  |  |  | Urine |  | Erythrocyte casts [#/area] in Urine sediment by Microscopy low power field |
| 4079 | u-gralier |  |  | 24 | 23 | 49% | name | 100 |  |  |  |  | Urine |  | Granular casts [#/area] in Urine sediment by Microscopy low power field |
| 4080 | u-hyalie | e6/l | e6/l | 15275 | 4893 | 97% | name+unit+values | 0 | [0, 0, 0, 0, 0, 0, 0, 0, 1] | AF[,1] AM[,1] MF[,1] | N[828];A[1403] |  | Urine |  | Hyaline casts [#/volume] in Urine by Automated count |
| 4081 | u-hyalie |  |  | 467 | 333 | 3% | name | 98.07 |  | AF[,1] AM[,1] | N[20];A[54] |  | Urine |  | Hyaline casts [#/volume] in Urine |
| 4082 | u-hyalier | e6/l | e6/l | 11470 | 4233 | 93% | name+unit+values | 0 | [0, 0, 0, 0, 0, 0.1, 0.1, 0.3, 0.6] | AF[0,1] AM[0,1] | N[1124];A[1014] |  | Urine |  | Hyaline casts [#/volume] in Urine by Automated count |
| 4083 | u-hyalier | u/field | u/field | 109 | 104 | 1% | name+unit+values | 8.26 | [0, 1, 1, 1, 1, 1, 1, 1, 2] |  |  |  | Urine |  | Hyaline casts [#/area] in Urine sediment by Microscopy low power field |
| 4084 | u-jyvlier | u/field | u/field | 51 | 50 | 64% | name+unit | 17.65 |  |  |  |  | Urine |  | Waxy casts [#/area] in Urine sediment by Microscopy low power field |
| 4085 | u-jyvlier |  |  | 29 | 28 | 36% | name | 75.86 |  |  |  |  | Urine |  | Waxy casts [#/area] in Urine sediment by Microscopy low power field |
| 4086 | u-levyep | e6/l | e6/l | 235415 | 74712 | 95% | name+unit+values | 0 | [0, 0, 0, 0, 0.6, 1, 2, 4, 10] | AF[0,10] AM[0,10] MF[,10] MM[,10] | N[139283];A[6803];H[16371] |  | Urine |  | Squamous epithelial cells [#/volume] in Urine by Automated count |
| 4087 | u-levyep | u/field | u/field | 396 | 341 | 0% | name+unit+values | 2.27 | [0, 1, 1, 1, 1, 1, 1, 2, 3] |  |  |  | Urine |  | Squamous epithelial cells [#/area] in Urine sediment by Microscopy high power field |
| 4088 | u-levyep |  |  | 11335 | 8478 | 5% | name | 100 |  | AF[,10] AM[0,10] MF[,10] | N[2793];A[155];H[797] |  | Urine |  | Squamous epithelial cells [#/volume] in Urine |
| 4089 | u-levyepi | e6/l | e6/l | 14 | 12 | 1% | name+unit | 0 |  |  |  |  | Urine |  | Squamous epithelial cells [#/volume] in Urine by Automated count |
| 4090 | u-levyepi | u/field | u/field | 1272 | 519 | 90% | name+unit+values | 0 | [0, 0, 0, 0, 0, 1, 1, 1, 2] |  |  |  | Urine |  | Squamous epithelial cells [#/area] in Urine sediment by Microscopy high power field |
| 4091 | u-lier | e6/l | e6/l | 370269 | 108127 | 98% | name+unit+values | 0.06 | [0, 0, 0, 0, 0, 0, 0.13, 1, 2] | AF[0,6.27] AM[0,6.32] MF[0,5.83] MM[0,6.49] | N[151019];A[8860];H[6158] |  | Urine |  | Casts [#/volume] in Urine by Automated count |
| 4092 | u-lier |  |  | 5661 | 4569 | 2% | name | 100 |  | AF[0,7.36] AM[0,8] MF[0,5.93] MM[0,5.82] | N[1783];A[163];H[107] |  | Urine |  | Casts [#/volume] in Urine |
| 4093 | u-lieri?t | e6/l | e6/l | 408 | 296 | 98% | name+unit+values | 0 | [0, 0, 0, 0, 0, 0, 0, 0, 1] | AF[,1] | N[380];A[28] |  | Urine |  | Casts [#/volume] in Urine by Automated count |
| 4094 | u-lieri?t |  |  | 7 | 7 | 2% | name | 100 |  |  | N[7] |  | Urine |  | Casts [#/volume] in Urine |
| 4095 | u-lieriö | e6/l | e6/l | 5122 | 1640 | 68% | name+unit+values | 0 | [0, 0, 0, 0, 0, 0, 0, 0.1, 1] | AF[0,1] AM[0,1] MF[,1] | N[17];A[733] |  | Urine |  | Casts [#/volume] in Urine by Automated count |
| 4096 | u-lieriö |  | e6/l | 2459 | 1022 | 32% | name+unit+values | 14.4 | [0, 0, 0, 0, 0.11, 0.11, 0.23, 0.34, 0.81] | AF[,1] AM[,1] | N[25];A[395] |  | Urine |  | Casts [#/volume] in Urine by Automated count |
| 4097 | u-lieriöt | e6/l | e6/l | 83480 | 34112 | 98% | name+unit+values | 0 | [0, 0, 0, 0, 0, 0, 0.14, 0.42, 1] | AF[0,2.87] AM[0,2.45] MF[0,2.15] MM[0,1.32] | N[15783];A[5341];H[1040] |  | Urine |  | Casts [#/volume] in Urine by Automated count |
| 4098 | u-lieriöt |  |  | 1415 | 1171 | 2% | name | 100 |  | AF[0,1.12] AM[0,1.09] | N[388];A[45] |  | Urine |  | Casts [#/volume] in Urine |
| 4099 | u-lierla | e6/l | e6/l | 2609 | 1465 | 97% | name+unit+values | 0.04 | [0, 0, 0, 0, 0, 0, 0, 1, 1] | AF[,10] AM[,10] | A[15] |  | Urine |  | Pathological casts [#/volume] in Urine by Automated count |
| 4100 | u-lierla |  |  | 67 | 60 | 3% | name | 100 |  |  |  |  | Urine |  | Pathological casts [#/volume] in Urine |
| 4101 | u-lima |  |  | 22 | 21 | 69% | name | 100 |  |  |  |  | Urine |  | Mucus [Presence] in Urine |
| 4102 | u-muulier | e6/l | e6/l | 11538 | 4271 | 93% | name+unit+values | 0 | [0, 0, 0, 0, 0, 0, 0.13, 0.14, 0.41] | AF[0,1] AM[0,1] | N[1277];A[850] |  | Urine |  | Other casts [#/volume] in Urine by Automated count |
| 4103 | u-muulier |  |  | 846 | 607 | 7% | name+values | 36.52 | [0, 0, 0, 0, 0, 0, 0, 0, 0.13] | AF[0,1] AM[0,1] | N[477];A[78] |  | Urine |  | Other casts [#/volume] in Urine |
| 4104 | u-pien.ep | e6/l | e6/l | 1002 | 851 | 95% | name+unit+values | 0 | [0, 0.1, 0.2, 0.4, 0.5, 0.8, 1.1, 1.7, 3.1] |  | H[7] |  | Urine |  | Small round epithelial cells [#/volume] in Urine by Automated count |
| 4105 | u-pien.ep |  |  | 57 | 56 | 5% | name | 100 |  |  |  |  | Urine |  | Small round epithelial cells [#/volume] in Urine |
| 4106 | u-pienep | e6/l | e6/l | 218798 | 69568 | 96% | name+unit+values | 0 | [0, 0, 0, 0, 0, 1, 1, 2, 4] | AF[0,9.77] AM[0,9.57] MF[,9.96] MM[,9.92] | N[149885];A[5046];H[4060] |  | Urine |  | Small round epithelial cells [#/volume] in Urine by Automated count |
| 4107 | u-pienep |  |  | 10036 | 7523 | 4% | name | 100 |  | AF[,6.58] AM[0,2.91] | N[2804];A[6];H[38] |  | Urine |  | Small round epithelial cells [#/volume] in Urine |
| 4108 | u-tubulep | u/field | u/field | 123 | 112 | 68% | name+unit+values | 7.32 | [0, 1, 1, 1, 1, 1, 1, 1, 2] |  |  |  | Urine |  | Renal tubular epithelial cells [#/area] in Urine sediment by Microscopy high power field |
| 4109 | u-tubulep |  |  | 58 | 56 | 32% | name | 37.93 |  |  |  |  | Urine |  | Renal tubular epithelial cells [#/area] in Urine sediment by Microscopy high power field |
| 4110 | u-vahlier |  |  | 24 | 23 | 48% | name | 100 |  |  |  |  | Urine |  | Broad casts [#/area] in Urine sediment by Microscopy low power field |
| 4111 | u-välimep | u/field | u/field | 200 | 179 | 71% | name+unit+values | 4.5 | [1, 1, 1, 1, 1, 1, 1, 1, 2] |  |  |  | Urine |  | Transitional epithelial cells [#/area] in Urine sediment by Microscopy high power field |
| 4112 | u-välimep |  |  | 83 | 80 | 29% | name | 26.51 |  |  |  |  | Urine |  | Transitional epithelial cells [#/area] in Urine sediment by Microscopy high power field |

