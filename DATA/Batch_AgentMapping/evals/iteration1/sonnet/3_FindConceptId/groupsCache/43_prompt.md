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
Here is group 43.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3007164 | IgA [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 1.000 | 4,188,400 |
| 3028026 | IgM [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 1.000 | 2,325,670 |
| 3005719 | IgG [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 1.000 | 2,866,830 |
| 3005322 | IgE [Units/volume] in Serum or Plasma | LOINC | TRUE | [iU]/L | 1.000 | 6,386,470 |
| 3047185 | IgG [Mass/volume] in Urine | LOINC | TRUE | mg/L | 1.000 | 0 |
| 3016244 | Insulin [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*-3.[iU]/L | 1.000 | 993,040 |
| 3007847 | Interleukin 2 Receptor Soluble [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[arb'U]/L | 1.000 | 4,530 |
| 3023091 | Interleukin 6 [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 1.000 | 48,020 |
| 3046594 | Interleukin 8 [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 1.000 | 6,500 |
| 3014326 | Insulin-like growth factor-I [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.986 | 17,620 |
| 3019083 | Insulin-like growth factor [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 0.978 | 3,940 |
| 3016135 | IgD [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.970 | 13,240 |
| 46235736 | Interleukin 2 Receptor Soluble [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.946 | 9,460 |
| 42529219 | IgE [Units/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | [iU]/L | 0.944 | 158,440 |
| 3043509 | Interleukin 2 receptor alpha chain soluble [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[arb'U]/L | 0.942 | 1,040 |
| 3044301 | Interleukin 2 Receptor Soluble [Moles/volume] in Serum or Plasma | LOINC | TRUE |  | 0.939 | 0 |
| 3017626 | IgA.secretory [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.936 | 0 |
| 3022466 | Insulin [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.935 | 44,990 |
| 3051636 | IgG [Mass/volume] in 24 hour Urine | LOINC | TRUE | mg/L | 0.934 | 0 |
| 3044138 | Interleukin 2 receptor [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[arb'U]/L | 0.931 | 0 |
| 1002121 | Insulin [Units/volume] mean in Serum or Plasma | LOINC | TRUE | 10*-3.[iU]/L | 0.930 | 0 |
| 46234776 | IgM [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.927 | 0 |
| 3013273 | Insulin-like growth factor-I [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.926 | 397,450 |
| 3038045 | IgG [Mass/volume] in Urine by Immunoassay | LOINC | TRUE | mg/L | 0.926 | 0 |
| 44816758 | IgM.kappa [Mass/volume] in Serum or Plasma | LOINC | TRUE | g/L | 0.923 | 1,930 |
| 46234772 | IgA [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.922 | 0 |
| 3009104 | Interleukin 6 [Units/volume] in Serum or Plasma | LOINC | TRUE |  | 0.920 | 57,430 |
| 649439 | Interleukin 2 Receptor Soluble [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.920 | 0 |
| 46234775 | IgG [Moles/volume] in Urine | LOINC | TRUE | umol/L | 0.918 | 0 |
| 44816756 | IgA.kappa [Mass/volume] in Serum or Plasma | LOINC | TRUE | g/L | 0.918 | 2,270 |
| 3009413 | Insulin [Units/volume] in Serum or Plasma --fasting | LOINC | TRUE | 10*-3.[iU]/L | 0.913 | 196,340 |
| 3046340 | Immune complex IgE [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[arb'U]/L | 0.911 | 28,190 |
| 3052427 | Insulin-like growth factor-I [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[iU]/L | 0.909 | 4,600 |
| 3037452 | IgG [Mass/volume] in Urine by Electrophoresis | LOINC | TRUE | mg/L | 0.904 | 0 |
| 46235426 | IgG [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.903 | 0 |
| 646715 | IgG [Measurement] in Urine | LOINC | FALSE |  | 0.902 | 0 |
| 649467 | Insulin [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.901 | 0 |
| 3011007 | Insulin-like growth factor-II [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.901 | 42,820 |
| 40759807 | IgD [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.901 | 0 |
| 44816757 | IgA.lambda [Mass/volume] in Serum or Plasma | LOINC | TRUE | g/L | 0.901 | 2,270 |
| 44816759 | IgM.lambda [Mass/volume] in Serum or Plasma | LOINC | TRUE | g/L | 0.900 | 1,940 |
| 646777 | Interleukin 6 [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.900 | 0 |
| 3010771 | Insulin Free [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*-3.[iU]/L | 0.898 | 28,100 |
| 3016523 | Insulin [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 0.897 | 5,170 |
| 3037124 | Interleukin 2 [Units/volume] in Serum or Plasma | LOINC | TRUE |  | 0.897 | 0 |
| 3013765 | Hay IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.897 | 0 |
| 40759603 | Insulin [Units/volume] in Serum or Plasma --baseline | LOINC | TRUE | 10*-3.[iU]/L | 0.897 | 8,570 |
| 3033291 | Interleukin 6 [Mass/volume] in Body fluid | LOINC | TRUE | ng/L | 0.896 | 0 |
| 645702 | IgE [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.895 | 0 |
| 3024218 | Fig IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.894 | 0 |
| 40759044 | IgG [Mass/time] in 24 hour Urine | LOINC | TRUE | mg/(24.h) | 0.894 | 0 |
| 46234773 | IgE [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | ug/L | 0.892 | 0 |
| 3016604 | IgE [Mass/volume] in Serum | LOINC | TRUE | ug/L | 0.891 | 334,980 |
| 3011873 | Insulin [Units/volume] in Serum or Plasma --12 hours fasting | LOINC | TRUE | 10*-3.[iU]/L | 0.890 | 1,500 |
| 3045741 | Immune complex IgA [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.890 | 0 |
| 3032395 | Interleukin 8 [Mass/volume] in Body fluid | LOINC | TRUE | ng/L | 0.889 | 0 |
| 1091526 | Gamma globulin [Mass/volume] in Serum or Plasma | LOINC | TRUE | g/L | 0.888 | 0 |
| 3045510 | Insulin.bound [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*-3.[iU]/L | 0.888 | 0 |
| 44816755 | IgG.lambda [Mass/volume] in Serum or Plasma | LOINC | TRUE | g/L | 0.886 | 2,280 |
| 3001151 | Sole IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.883 | 2,350 |
| 646158 | Fig IgE Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.882 | 0 |
| 3047712 | IgA [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.881 | 9,720 |
| 40759510 | Sole IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.880 | 0 |
| 3016365 | IgD.monoclonal [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.879 | 0 |
| 3034621 | Interleukin 12 [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.877 | 3,110 |
| 40759244 | IgM [Mass/volume] in Urine | LOINC | TRUE | mg/L | 0.877 | 0 |
| 3053118 | Interleukin 2 receptor [Units/volume] in Specimen | LOINC | TRUE | 10*3.[arb'U]/L | 0.874 | 1,040 |
| 649081 | IgD [Measurement] in Serum | LOINC | FALSE |  | 0.874 | 0 |
| 44816754 | IgG.kappa [Mass/volume] in Serum or Plasma | LOINC | TRUE | g/L | 0.873 | 2,450 |
| 3044155 | Interleukin 6 [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.873 | 0 |
| 3025467 | IgA.secretory [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[arb'U]/L | 0.872 | 0 |
| 40759365 | Dates IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.872 | 0 |
| 3044296 | Interleukin 1 [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.872 | 0 |
| 3045699 | Interleukin 2 [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.871 | 4,550 |
| 1616361 | Interleukin 16 [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.870 | 0 |
| 3024139 | IgG subclass 3 [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.869 | 119,340 |
| 3021479 | IgA [Mass/volume] in Body fluid | LOINC | TRUE | mg/L | 0.869 | 14,020 |
| 3043414 | Insulin-like growth factor binding protein 3 [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.868 | 0 |
| 40759242 | IgA [Mass/volume] in Urine | LOINC | TRUE | mg/L | 0.867 | 0 |
| 1617536 | Interleukin 22 [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.865 | 0 |
| 3024980 | IgG subclass 4 [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.865 | 133,420 |
| 37208788 | IgM (immunoglobulin M) mass concentration in serum | SNOMED | TRUE |  | 0.865 | 0 |
| 3045714 | Immune complex.IgM [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.864 | 0 |
| 3031696 | IgD [Mass/volume] in Urine | LOINC | TRUE | mg/L | 0.863 | 0 |
| 3016475 | IgM [Mass/volume] in Body fluid | LOINC | TRUE | mg/L | 0.862 | 149,740 |
| 3043144 | Interleukin 18 [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.860 | 0 |
| 3024516 | IgM.monoclonal [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.860 | 0 |
| 3028192 | IgG subclass 2 [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.857 | 119,360 |
| 40759046 | IgM [Mass/volume] in Serum by Electrophoresis | LOINC | TRUE | mg/L | 0.857 | 0 |
| 3027135 | IgG subclass 1 [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.857 | 120,460 |
| 3033284 | Insulin-like growth factor-I [Mass/volume] in Serum or Plasma --baseline | LOINC | TRUE | ug/L | 0.856 | 0 |
| 3015390 | IgG [Mass/volume] in Body fluid | LOINC | TRUE | mg/L | 0.855 | 10,800 |
| 3007059 | Interleukin 2 receptor [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.855 | 2,530 |
| 3007922 | Insulin-like growth factor-I [Mass/volume] in Blood | LOINC | TRUE | ug/L | 0.854 | 447,590 |
| 40759531 | Vanilla IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.854 | 0 |
| 3047387 | IgG [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.854 | 485,610 |
| 3007361 | Insulin-like growth factor-I [Units/volume] in Blood | LOINC | TRUE | 10*3.[iU]/L | 0.854 | 0 |
| 1617088 | Interleukin 9 [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.853 | 0 |
| 647581 | Insulin-like growth factor-I [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.852 | 0 |
| 3046862 | IgG/Creatinine [Mass Ratio] in Urine | LOINC | TRUE | /10*3 | 0.849 | 0 |
| 3018810 | IgG.monoclonal [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.846 | 0 |
| 3045431 | Immune complex.IgG [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.845 | 0 |
| 3001804 | Interleukin 1 beta [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.844 | 11,060 |
| 1617121 | Chemokine (C-C motif) ligand 8 [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.844 | 0 |
| 40759459 | Orange IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.844 | 0 |
| 42868569 | Interleukin 7 [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.839 | 0 |
| 3015964 | IgM [Mass/volume] in Urine by Immunoassay | LOINC | TRUE | mg/L | 0.833 | 0 |
| 3034046 | IgD [Mass/volume] in Cerebral spinal fluid | LOINC | TRUE | mg/L | 0.822 | 0 |
| 3044358 | IgD [Presence] in Serum | LOINC | TRUE |  | 0.822 | 21,030 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1109 | fp-insu | mu/l | mu/l | 1965 | 1261 | 93% | name+unit+values | 0.46 | [4, 5, 7, 9, 12, 14.4, 19, 24, 36] | AF[2.76,24.96] AM[2.84,24.97] | N[247];A[362];H[11] | fP-Insuliini | Fasting plasma |  | Insulin [Units/volume] in Serum or Plasma |
| 1110 | fp-insu |  |  | 157 | 118 | 7% | name+values | 37.58 | [7, 8, 12, 14, 17, 20, 23, 27, 34] | AF[2.71,25] AM[2.64,25] | A[35] | fP-Insuliini | Fasting plasma |  | Insulin [Units/volume] in Serum or Plasma |
| 1111 | p-iga | g/l | g/l | 66484 | 43229 | 97% | name+unit+values | 0.09 | [0.8, 1.2, 1.5, 1.76, 2.04, 2.37, 2.77, 3.33, 4.48] | AF[0.52,4.02] AM[0.88,4.84] MF[0.5,3.93] MM[0.84,4.71] | N[13055];A[7438];L[2212];H[2437] | P -Immunoglobuliini A | Plasma |  | IgA [Mass/volume] in Serum or Plasma |
| 1112 | p-iga |  |  | 1973 | 897 | 3% | name | 100 |  | AF[0.52,4.02] AM[0.88,4.84] MM[0.88,4.84] | N[18];A[758];L[818] | P -Immunoglobuliini A | Plasma |  | IgA [Mass/volume] in Serum or Plasma |
| 1113 | p-ige | u/ml | u/ml | 6133 | 4642 | 94% | name+unit+values | 0.34 | [6.2, 12.1, 21, 34, 51, 82, 136, 241, 618] | AF[0,100.1] AM[0,100.05] MF[0,118.18] MM[0,103.08] | N[740];A[1337];H[838] | P -Immunoglobuliini E | Plasma |  | IgE [Units/volume] in Serum or Plasma |
| 1114 | p-ige |  |  | 404 | 367 | 6% | name+values | 34.65 | [6, 12.8, 23, 31, 40.3, 70, 112, 182, 303] | AF[0,100.09] AM[0,100.12] | N[185];A[32];H[57] | P -Immunoglobuliini E | Plasma |  | IgE [Units/volume] in Serum or Plasma |
| 1115 | p-igg | g/l | g/l | 84759 | 28258 | 100% | name+unit+values | 0 | [5.1, 6.6, 7.8, 8.8, 9.7, 10.7, 11.8, 13.4, 16.6] | AF[6.79,15] AM[6.79,15] MF[6.78,14.98] MM[6.79,14.99] | N[17307];A[18306];L[6657];H[4000] | P -Immunoglobuliini G | Plasma |  | IgG [Mass/volume] in Serum or Plasma |
| 1116 | p-igg |  |  | 396 | 298 | 0% | name | 100 |  | AF[6.79,15] AM[6.8,15] | A[97];L[28] | P -Immunoglobuliini G | Plasma |  | IgG [Mass/volume] in Serum or Plasma |
| 1117 | p-igm | g/l | g/l | 44276 | 23073 | 97% | name+unit+values | 0.01 | [0.27, 0.41, 0.57, 0.71, 0.9, 1.1, 1.38, 1.86, 3.62] | AF[0.47,2.83] AM[0.36,2.59] MF[0.47,2.81] MM[0.36,2.57] | N[9143];A[8082];L[4067];H[2242] | P -Immunoglobuliini M | Plasma |  | IgM [Mass/volume] in Serum or Plasma |
| 1118 | p-igm |  |  | 1396 | 592 | 3% | name | 100 |  | AF[0.47,2.84] AM[0.36,2.59] | A[878];L[396] | P -Immunoglobuliini M | Plasma |  | IgM [Mass/volume] in Serum or Plasma |
| 1119 | p-il2r | u/ml | u/ml | 8100 | 3122 | 99% | name+unit+values | 0.04 | [233, 280, 328, 383, 452, 545, 692, 965, 1808] | AF[160,620] AM[160,620] MF[160,620] MM[160,620] | N[2967];A[1531];L[52];H[1329] | P -Interleukiini-2:n reseptori, liukoinen | Plasma |  | Interleukin 2 receptor soluble [Units/volume] in Serum or Plasma |
| 1120 | p-il2r |  |  | 99 | 90 | 1% | name | 75.76 |  | AF[160,620] AM[160,620] | A[15];H[8] | P -Interleukiini-2:n reseptori, liukoinen | Plasma |  | Interleukin 2 receptor soluble [Units/volume] in Serum or Plasma |
| 1121 | p-il6 | ng/l | ng/l | 652 | 467 | 65% | name+unit+values | 0.31 | [3.1, 4.9, 7.9, 13, 19.8, 28.6, 48.6, 84.5, 197] |  | N[31];A[131];H[69] | P -Interleukiini 6 | Plasma |  | Interleukin 6 [Mass/volume] in Serum or Plasma |
| 1122 | p-il6 |  |  | 354 | 322 | 35% | name+values | 67.51 | [6.83, 9.64, 13.6, 18.8, 22.9, 28.9, 38, 51, 70.9] |  | N[32] | P -Interleukiini 6 | Plasma |  | Interleukin 6 [Mass/volume] in Serum or Plasma |
| 1123 | p-il8 | ng/l | ng/l | 36 | 29 | 62% | name+unit | 0 |  |  | N[22] | P -Interleukiini 8 | Plasma |  | Interleukin 8 [Mass/volume] in Serum or Plasma |
| 1124 | p-il8 |  |  | 22 | 15 | 38% | name | 100 |  |  | N[9] | P -Interleukiini 8 | Plasma |  | Interleukin 8 [Mass/volume] in Serum or Plasma |
| 1125 | s-iga | g/l | g/l | 40973 | 33665 | 98% | name+unit+values | 0.05 | [1.05, 1.35, 1.56, 1.77, 1.99, 2.23, 2.53, 2.94, 3.68] | AF[0.55,4.01] AM[0.83,4.62] MF[0.49,3.77] MM[0.54,3.7] | N[11510];A[2514];L[257];H[1011] | S -Immunoglobuliini A | Serum |  | IgA [Mass/volume] in Serum or Plasma |
| 1126 | s-iga |  |  | 860 | 655 | 2% | name | 100 |  | AF[0.56,4.02] AM[0.83,4.65] | N[32];A[243];L[115] | S -Immunoglobuliini A | Serum |  | IgA [Mass/volume] in Serum or Plasma |
| 1127 | s-igd | g/l | g/l | 33 | 20 | 5% | name+unit | 6.06 |  |  |  | S -Immunoglobuliini D | Serum |  | IgD [Mass/volume] in Serum or Plasma |
| 1128 | s-igd | mg/l | mg/l | 197 | 111 | 33% | name+unit+values | 3.05 | [13, 17.9, 21, 27, 38, 54, 79, 164, 391] |  | N[22];A[31] | S -Immunoglobuliini D | Serum |  | IgD [Mass/volume] in Serum or Plasma |
| 1129 | s-ige | u/l | u/l | 9 | 9 | 0% | name+unit | 0 |  | AF[,110] |  | S -Immunoglobuliini E | Serum |  | IgE [Units/volume] in Serum or Plasma |
| 1130 | s-ige | u/ml | u/ml | 38087 | 28989 | 96% | name+unit+values | 0.01 | [8, 15, 23.2, 36, 54, 84, 137, 247, 599] | AF[0,106.96] AM[0,106.94] MF[0,144.22] MM[0,146.42] | N[8047];A[9136];H[3935];HH[33] | S -Immunoglobuliini E | Serum |  | IgE [Units/volume] in Serum or Plasma |
| 1131 | s-ige |  |  | 1461 | 1186 | 4% | name | 100 |  | AF[0,108.16] AM[0,107.61] | N[319];A[141] | S -Immunoglobuliini E | Serum |  | IgE [Units/volume] in Serum or Plasma |
| 1132 | s-igf1 | nmol/l | nmol/l | 10402 | 4140 | 97% | name+unit+values | 0.03 | [9, 12, 15, 17, 20, 22.1, 26, 31, 41] | AF[7.24,31.98] AM[7.39,32.94] | N[2359];A[914];L[158];H[326] | S -Insuliinin kaltainen kasvutekijä 1 | Serum |  | Insulin-like growth factor I [Moles/volume] in Serum or Plasma |
| 1133 | s-igf1 |  |  | 370 | 311 | 3% | name+values | 45.41 | [11, 14, 16, 18, 21, 23, 25, 28, 32] | AF[6.96,34.21] AM[8.61,36.4] | N[12];A[46];L[13] | S -Insuliinin kaltainen kasvutekijä 1 | Serum |  | Insulin-like growth factor I [Moles/volume] in Serum or Plasma |
| 1134 | s-igg | g/l | g/l | 23733 | 12806 | 96% | name+unit+values | 0.01 | [5.6, 7.2, 8.22, 9.1, 9.96, 10.8, 11.8, 13.2, 16] | AF[6.84,15.19] AM[6.85,15.2] MF[6.87,15.22] MM[7.02,15.64] | N[2777];A[5930];L[494];H[340] | S -Immunoglobuliini G | Serum |  | IgG [Mass/volume] in Serum or Plasma |
| 1135 | s-igg |  |  | 887 | 588 | 4% | name | 100 |  | AF[6.77,15] AM[6.77,15] | N[6];A[237] | S -Immunoglobuliini G | Serum |  | IgG [Mass/volume] in Serum or Plasma |
| 1136 | s-igg1 | g/l | g/l | 7183 | 5173 | 99% | name+unit+values | 0 | [3.84, 4.65, 5.2, 5.72, 6.26, 6.81, 7.45, 8.33, 9.88] | AF[4.85,11.39] AM[4.91,11.59] | N[1011];A[1466];L[265];H[116] | S -Immunoglobuliini G, alaluokka 1 | Serum |  | IgG1 [Mass/volume] in Serum or Plasma |
| 1137 | s-igg1 |  |  | 57 | 50 | 1% | name | 100 |  |  | A[12] | S -Immunoglobuliini G, alaluokka 1 | Serum |  | IgG1 [Mass/volume] in Serum or Plasma |
| 1138 | s-igg2 | g/l | g/l | 7169 | 5167 | 99% | name+unit+values | 0 | [1.3, 1.77, 2.1, 2.39, 2.69, 3.05, 3.41, 3.97, 4.8] | AF[1.49,6.37] AM[1.48,6.24] | N[1123];A[868];L[234];H[41] | S -Immunoglobuliini G, alaluokka 2 | Serum |  | IgG2 [Mass/volume] in Serum or Plasma |
| 1139 | s-igg2 |  |  | 61 | 51 | 1% | name | 100 |  |  | A[21] | S -Immunoglobuliini G, alaluokka 2 | Serum |  | IgG2 [Mass/volume] in Serum or Plasma |
| 1140 | s-igg3 | g/l | g/l | 7138 | 5141 | 99% | name+unit+values | 0 | [0.13, 0.17, 0.21, 0.25, 0.29, 0.34, 0.42, 0.52, 0.69] | AF[0.19,1.07] AM[0.18,1.05] | N[968];A[1054];L[410];H[33] | S -Immunoglobuliini G, alaluokka 3 | Serum |  | IgG3 [Mass/volume] in Serum or Plasma |
| 1141 | s-igg3 |  |  | 90 | 83 | 1% | name | 100 |  | AF[0.2,1.1] AM[0.2,1.1] | A[34];L[20] | S -Immunoglobuliini G, alaluokka 3 | Serum |  | IgG3 [Mass/volume] in Serum or Plasma |
| 1142 | s-igg4 | g/l | g/l | 13137 | 8248 | 98% | name+unit+values | 0 | [0.11, 0.21, 0.317, 0.44, 0.583, 0.786, 1.07, 1.58, 2.72] | AF[0.08,1.42] AM[0.08,1.42] | N[3168];A[2248];L[277];H[966] | S -Immunoglobuliini G, alaluokka 4 | Serum |  | IgG4 [Mass/volume] in Serum or Plasma |
| 1143 | s-igg4 |  |  | 319 | 256 | 2% | name | 100 |  | AF[0.08,1.4] AM[0.08,1.41] | A[153];L[77] | S -Immunoglobuliini G, alaluokka 4 | Serum |  | IgG4 [Mass/volume] in Serum or Plasma |
| 1144 | s-igm | g/l | g/l | 11497 | 7764 | 89% | name+unit+values | 0.03 | [0.31, 0.48, 0.63, 0.78, 0.94, 1.12, 1.36, 1.72, 2.54] | AF[0.48,2.82] AM[0.4,2.6] MF[0.52,2.79] MM[0.5,2.55] | N[1648];A[2492];L[397];H[186] | S -Immunoglobuliini M | Serum |  | IgM [Mass/volume] in Serum or Plasma |
| 1145 | s-igm |  |  | 1415 | 923 | 11% | name+values | 45.51 | [0.31, 0.48, 0.65, 0.82, 0.99, 1.2, 1.51, 2.33, 5.5] | AF[0.47,2.84] AM[0.36,2.59] | A[624];L[10] | S -Immunoglobuliini M | Serum |  | IgM [Mass/volume] in Serum or Plasma |
| 1146 | s-insu | mu/l | mu/l | 8592 | 2370 | 97% | name+unit+values | 0 | [4, 7, 10.1, 14.2, 20.6, 31, 52, 79, 131] | AF[2.03,20.21] AM[2.01,20.11] MF[2.01,20.11] MM[2,20.03] | N[977];A[1418];L[112];H[471] | S -Insuliini | Serum |  | Insulin [Units/volume] in Serum or Plasma |
| 1147 | s-insu |  |  | 240 | 176 | 3% | name+values | 53.75 | [3.6, 4.9, 7.1, 10.7, 14.5, 17.7, 26, 33.9, 44.8] | AF[2,20] AM[2,20] MF[2,20] MM[2,20] | A[45];L[20];H[21] | S -Insuliini | Serum |  | Insulin [Units/volume] in Serum or Plasma |
| 1148 | u-igg | mg/l | mg/l | 7 | 7 | 7% | name+unit | 0 |  |  |  | U -Immunoglobuliini G | Urine |  | IgG [Mass/volume] in Urine |
| 1149 | u-igg |  |  | 93 | 88 | 93% | name | 41.94 |  |  |  | U -Immunoglobuliini G | Urine |  | IgG [Mass/volume] in Urine |

