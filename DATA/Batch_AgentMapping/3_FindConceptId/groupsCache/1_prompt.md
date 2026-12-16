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
Here is group 1.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3024390 | 25-hydroxyvitamin D3 [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 1.000 | 14,300 |
| 3038769 | Chlamydophila pneumoniae IgG Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 1.000 | 0 |
| 3020416 | Erythrocytes [#/volume] in Blood by Automated count | LOINC | TRUE | 10*12/L | 1.000 | 220,404,730 |
| 3024072 | Mycoplasma pneumoniae IgG Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 1.000 | 78,480 |
| 3024605 | Mycoplasma pneumoniae IgM Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 1.000 | 77,760 |
| 3010421 | pH of Blood | LOINC | TRUE | [pH] | 1.000 | 3,403,090 |
| 3016330 | Potassium [Moles/time] in 24 hour Urine | LOINC | TRUE | mmol/(24.h) | 1.000 | 168,220 |
| 3004789 | Transferrin [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 1.000 | 7,008,090 |
| 3026493 | Urate [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 1.000 | 1,228,620 |
| 3023895 | Varicella zoster virus IgG Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 1.000 | 650,280 |
| 3040234 | Chlamydophila pneumoniae IgM Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.976 | 0 |
| 1988265 | Chlamydophila pneumoniae IgA Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.971 | 0 |
| 3022575 | Varicella zoster virus IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.968 | 47,230 |
| 3024489 | Varicella zoster virus IgM Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.967 | 101,380 |
| 36031160 | Varicella zoster virus IgG Ab [Units/volume] in Specimen by Immunoassay | LOINC | TRUE | [arb'U]/L | 0.966 | 0 |
| 3051659 | 25-hydroxyvitamin D2 [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.963 | 0 |
| 3049675 | Varicella zoster virus Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.962 | 1,480 |
| 3008417 | Mycoplasma pneumoniae IgM Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.959 | 9,970 |
| 3006237 | Chlamydophila pneumoniae IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.958 | 0 |
| 3018387 | Mycoplasma pneumoniae IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.955 | 8,510 |
| 3013969 | Varicella zoster virus IgG Ab [Units/volume] in Serum by Immunofluorescence | LOINC | TRUE | 10*3.[arb'U]/L | 0.954 | 0 |
| 3964943 | Varicella zoster virus IgA Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | 1 | 0.952 | 0 |
| 3010796 | Potassium [Moles/volume] in 24 hour Urine | LOINC | TRUE | mmol/L | 0.950 | 40,000 |
| 3001247 | Common Ragweed IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.947 | 497,680 |
| 40771025 | 25-Hydroxyvitamin D3+25-Hydroxyvitamin D2 [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.943 | 340,880 |
| 40760494 | Potassium [Moles/time] in 12 hour Urine | LOINC | TRUE | mmol/(24.h) | 0.940 | 0 |
| 3005245 | Varicella zoster virus IgM Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.937 | 6,500 |
| 3025554 | Western Ragweed IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.937 | 26,030 |
| 3039497 | Nucleated cells [#/volume] in Synovial fluid by Manual count | LOINC | TRUE | 10*9/L | 0.935 | 6,030 |
| 3035919 | Mycoplasma pneumoniae IgG+IgM Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.934 | 0 |
| 3003152 | Marsh Ragweed IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.933 | 0 |
| 3013310 | Southern Ragweed IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.931 | 0 |
| 3025830 | Chlamydophila pneumoniae IgM Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.931 | 1,440 |
| 1988206 | Nucleated cells [#/volume] in Synovial fluid by Automated count | LOINC | TRUE | 10*9/L | 0.930 | 0 |
| 3003159 | Erythrocytes [#/volume] in Body fluid by Automated count | LOINC | TRUE | 10*9/L | 0.929 | 80,110 |
| 3039613 | Potassium [Moles/time] in 1 hour Urine | LOINC | TRUE | mmol/(24.h) | 0.929 | 0 |
| 3002385 | Erythrocyte [DistWidth] in Red Blood Cells | LOINC | TRUE | % | 0.928 | 361,155,380 |
| 3019014 | Varicella zoster virus Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.927 | 69,560 |
| 3018599 | Varicella zoster virus IgM Ab [Units/volume] in Serum by Immunofluorescence | LOINC | TRUE | 10*3.[arb'U]/L | 0.926 | 3,260 |
| 3008228 | False ragweed IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.925 | 16,440 |
| 3020149 | 25-hydroxyvitamin D3 [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.924 | 36,451,450 |
| 3002903 | Transferrin [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.924 | 35,660 |
| 3037777 | Common Ragweed IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.921 | 0 |
| 3037556 | Urate [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.921 | 38,093,470 |
| 3004915 | Chlamydophila pneumoniae IgA Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.918 | 0 |
| 3010303 | Potassium [Moles/time] in 6 hour Urine | LOINC | TRUE | mmol/(24.h) | 0.918 | 0 |
| 1175686 | Chlamydophila pneumoniae IgG Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.917 | 0 |
| 3016661 | Chlamydophila pneumoniae Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.916 | 0 |
| 3007522 | Mycoplasma pneumoniae Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.916 | 0 |
| 3019407 | Mycoplasma pneumoniae IgA Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.916 | 0 |
| 3027383 | Giant Ragweed IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.916 | 20,540 |
| 3040170 | Potassium [Mass/time] in 24 hour Urine | LOINC | TRUE | g/(24.h) | 0.914 | 0 |
| 3051300 | Chlamydophila pneumoniae Ab [Units/volume] in Serum by Immunofluorescence | LOINC | TRUE | 10*3.[arb'U]/L | 0.912 | 0 |
| 3002864 | Erythrocytes [#/volume] in Urine by Automated count | LOINC | TRUE | 10*6/L | 0.907 | 4,886,040 |
| 40762089 | Potassium [Moles/time] in 18 hour Urine | LOINC | TRUE | mmol/(24.h) | 0.907 | 0 |
| 3022136 | Slender Ragweed IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.907 | 6,690 |
| 40761852 | Chlamydophila pneumoniae IgG Ab [Units/volume] in Cerebral spinal fluid by Immunoassay | LOINC | TRUE | 1 | 0.906 | 0 |
| 42528762 | Erythrocytes [#/volume] in Bone marrow by Automated count | LOINC | TRUE | 10*12/L | 0.905 | 0 |
| 3027017 | Erythrocytes [#/volume] in Blood by Manual count | LOINC | TRUE | 10*12/L | 0.905 | 83,150 |
| 3045068 | Mycoplasma pneumoniae IgG Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.905 | 4,630 |
| 3017367 | Potassium [Moles/time] in 24 hour Stool | LOINC | TRUE | mmol/(24.h) | 0.903 | 0 |
| 3033538 | False ragweed IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.903 | 0 |
| 648872 | Transferrin [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.903 | 0 |
| 40765008 | Erythrocyte [DistWidth] in Red Blood Cells from Fetus by Automated count | LOINC | TRUE | % | 0.902 | 0 |
| 40760678 | 25-hydroxyvitamin D3 [Moles/volume] in Serum or Plasma --pre dose calcium | LOINC | TRUE | nmol/L | 0.900 | 0 |
| 3033776 | Desert Ragweed IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.899 | 0 |
| 3010521 | Mycoplasma pneumoniae IgM Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.897 | 102,470 |
| 42529188 | 25-Hydroxyvitamin D3+25-Hydroxyvitamin D2 [Moles/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | nmol/L | 0.897 | 0 |
| 3007238 | Nucleated erythrocytes [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 0.896 | 20,005,040 |
| 40761876 | Mycoplasma pneumoniae IgM Ab [Units/volume] in Cerebral spinal fluid by Immunoassay | LOINC | TRUE | 1 | 0.895 | 0 |
| 3026782 | Osmolality of Urine | LOINC | TRUE | mmol/kg | 0.895 | 1,849,520 |
| 3046609 | Cholecalciferol (Vit D3) [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.893 | 0 |
| 3049536 | 25-hydroxyvitamin D2 [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.893 | 446,260 |
| 1469740 | 24,25-dihydroxyvitamin D3+24,25-dihydroxyvitamin D2 [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.890 | 0 |
| 649454 | 25-hydroxyvitamin D3 [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.890 | 0 |
| 3028566 | Urate [Moles/volume] in Specimen | LOINC | TRUE | mmol/L | 0.886 | 0 |
| 40765001 | Erythrocytes [#/volume] in Blood from Fetus by Automated count | LOINC | TRUE | 10*15/L | 0.886 | 5,240 |
| 40760469 | Potassium [Moles/volume] in 12 hour Urine | LOINC | TRUE | mmol/L | 0.886 | 0 |
| 1988962 | Transferrin [Mass/volume] in Serum or Plasma by Electrophoresis | LOINC | TRUE | mg/L | 0.881 | 0 |
| 40760493 | Potassium [Moles/volume] in 2 hour Urine | LOINC | TRUE | mmol/L | 0.881 | 0 |
| 3026361 | Erythrocytes [#/volume] in Blood | LOINC | TRUE | 10*12/L | 0.879 | 362,010,460 |
| 40758914 | Nucleated cells [#/volume] in Body fluid | LOINC | TRUE | 10*9/L | 0.879 | 85,350 |
| 40760950 | Erythrocytes [#/volume] in Dialysis fluid by Automated count | LOINC | TRUE | 10*12/L | 0.876 | 0 |
| 3049383 | Erythrocyte [DistWidth] in Red Blood Cells from Cord blood | LOINC | TRUE | % | 0.875 | 1,963,280 |
| 3023017 | Iron/Transferrin [Mass Ratio] in Serum or Plasma | LOINC | TRUE | /10*6 | 0.874 | 166,840 |
| 3027874 | Urate [Moles/volume] in Urine | LOINC | TRUE | umol/L | 0.874 | 27,490 |
| 3020775 | Erythrocytes [#/volume] in Pleural fluid by Automated count | LOINC | TRUE | 10*9/L | 0.872 | 17,540 |
| 37208861 | Transferrin mass concentration in serum | SNOMED | TRUE |  | 0.871 | 0 |
| 3031142 | Granulocytes [#/volume] in Synovial fluid | LOINC | TRUE | 10*9/L | 0.871 | 6,450 |
| 647936 | Urate [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.870 | 0 |
| 37208860 | Transferrin mass concentration in plasma | SNOMED | TRUE |  | 0.870 | 0 |
| 3015399 | Transferrin receptor.soluble [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.870 | 26,540 |
| 3007886 | Transferrin [Mass/volume] in Urine | LOINC | TRUE | mg/L | 0.865 | 0 |
| 3000541 | Mononuclear cells [#/volume] in Synovial fluid | LOINC | TRUE | 10*9/L | 0.865 | 6,570 |
| 3044364 | Nucleated erythrocytes [#/volume] in Synovial fluid by Manual count | LOINC | TRUE | 10*9/L | 0.864 | 0 |
| 3015182 | Erythrocyte distribution width [Entitic volume] by Automated count | LOINC | FALSE |  | 0.864 | 39,847,170 |
| 40761570 | Nucleated cells [#/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*9/L | 0.863 | 40,800 |
| 3023599 | MCV [Entitic mean volume] in Red Blood Cells by Automated count | LOINC | TRUE | fL | 0.862 | 221,833,740 |
| 3015187 | Cells [#/volume] in Synovial fluid by Manual count | LOINC | TRUE | 10*9/L | 0.861 | 12,520 |
| 40765175 | Nucleated erythrocytes [#/volume] in Synovial fluid by Automated count | LOINC | TRUE | 10*6/L | 0.861 | 0 |
| 3001122 | Ferritin [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.860 | 17,170,840 |
| 3008359 | Neutrophils [#/volume] in Synovial fluid | LOINC | TRUE | 10*9/L | 0.860 | 9,840 |
| 3008520 | Urate [Moles/volume] in Body fluid | LOINC | TRUE | umol/L | 0.858 | 1,860 |
| 37397922 | Red blood cell osmotic fragility | SNOMED | TRUE |  | 0.846 | 0 |
| 3020779 | Urea [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.845 | 0 |
| 4217997 | Erythrocyte osmotic fragility | SNOMED | TRUE |  | 0.845 | 0 |
| 46235808 | Reticulocyte distribution width [Ratio] in Blood by calculation | LOINC | TRUE | % | 0.842 | 0 |
| 3025315 | Body weight | LOINC | TRUE |  | 0.835 | 2,198,610,450 |
| 3012713 | Urate [Moles/volume] in 24 hour Urine | LOINC | TRUE | umol/L | 0.833 | 0 |
| 3024731 | MCV [Entitic mean volume] in Red Blood Cells | LOINC | TRUE | fL | 0.829 | 360,858,490 |
| 3042301 | Urate [Moles/volume] in Synovial fluid | LOINC | TRUE | umol/L | 0.828 | 0 |
| 21491327 | Allopurinol [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.828 | 0 |
| 3006741 | Osmotic fragility of Red Blood Cells | LOINC | TRUE | % | 0.827 | 0 |
| 4016239 | Erythrocyte mean corpuscular volume determination | SNOMED | TRUE |  | 0.824 | 101,772,550 |
| 3032605 | Osmotic fragility [Interpretation] of Red Blood Cells | LOINC | TRUE |  | 0.822 | 0 |
| 4193226 | Osmolality measurement, urine | SNOMED | TRUE |  | 0.821 | 5,086,180 |
| 3026112 | Erythrocyte mean corpuscular diameter [Length] by Automated count | LOINC | TRUE | um | 0.819 | 85,360 |
| 3039417 | Platelet distribution width [Ratio] in Blood | LOINC | TRUE | % | 0.811 | 18,125,380 |
| 37170631 | Asialotransferrin mass concentration in fluid | SNOMED | TRUE |  | 0.810 | 0 |
| 3049858 | Reticulocyte mean volume [Entitic volume] in Reticulocytes | LOINC | TRUE | fL | 0.806 | 17,080 |
| 3012544 | pH of Venous blood | LOINC | TRUE | [pH] | 0.806 | 1,537,530 |
| 4216420 | Red cell mean osmotic fragility | SNOMED | TRUE |  | 0.804 | 0 |
| 3038908 | pH of Blood product unit | LOINC | TRUE | [pH] | 0.801 | 0 |
| 3009343 | pH of Capillary blood | LOINC | TRUE | [pH] | 0.799 | 682,320 |
| 3002888 | Erythrocyte distribution width [Entitic volume] | LOINC | FALSE |  | 0.790 | 11,134,140 |
| 3006147 | Osmolality of 24 hour Urine | LOINC | TRUE | mmol/kg | 0.788 | 10,800 |
| 3018672 | pH of Body fluid | LOINC | TRUE | [pH] | 0.788 | 3,876,790 |
| 3009744 | MCHC [Entitic Mass/volume] in Red Blood Cells by Automated count | LOINC | TRUE | g/L | 0.786 | 210,549,670 |
| 3019419 | Osmotic fragility of Red Blood Cells by Diluted RBC | LOINC | TRUE | % | 0.784 | 0 |
| 37397924 | Red blood cell distribution width | SNOMED | TRUE |  | 0.783 | 5,390,340 |
| 3036413 | Transferrin.carbohydrate deficient.asialo/Transferrin.carbohydrate deficient.tetrasialo [Mass Ratio] in Serum or Plasma | LOINC | TRUE |  | 0.781 | 1,040 |
| 4012468 | Osmotic fragility | SNOMED | TRUE |  | 0.781 | 1,310 |
| 37398646 | Urine osmolality | SNOMED | TRUE |  | 0.780 | 0 |
| 3002736 | Platelet distribution width [Entitic volume] in Blood by Automated count | LOINC | TRUE | fL | 0.780 | 15,706,740 |
| 3019977 | pH of Arterial blood | LOINC | TRUE | [pH] | 0.779 | 28,990,570 |
| 46284358 | Serum asialotransferrin measurement | SNOMED | TRUE |  | 0.778 | 0 |
| 1988951 | Osmotic fragility panel of Red Blood Cells | LOINC | TRUE |  | 0.776 | 0 |
| 40758490 | Osmolality of Urine--baseline | LOINC | TRUE | mmol/kg | 0.775 | 0 |
| 3046583 | Osmotic fragility [Interpretation] of Red Blood Cells--Incubated | LOINC | TRUE |  | 0.774 | 0 |
| 3019897 | Erythrocyte [DistWidth] in Red Blood Cells by Automated count | LOINC | TRUE | % | 0.773 | 187,023,820 |
| 3021594 | Osmotic fragility of Red Blood Cells--0.50% sodium chloride | LOINC | TRUE | % | 0.773 | 0 |
| 3043111 | Platelet [Entitic mean volume] in Blood by Automated count | LOINC | TRUE | fL | 0.769 | 20,916,600 |
| 3051698 | Osmolality of Urine by calculated by sum of electrolytes | LOINC | TRUE | mmol/kg | 0.769 | 18,180 |
| 3013762 | Body weight Measured | LOINC | TRUE |  | 0.768 | 8,206,560 |
| 46235811 | Reticulocyte corpuscular hemoglobin concentration mean [Mass/volume] in Blood | LOINC | TRUE | g/L | 0.767 | 2,797,090 |
| 1616438 | pH of Central venous blood | LOINC | TRUE | [pH] | 0.759 | 0 |
| 3018418 | pH of Serum or Plasma | LOINC | TRUE | [pH] | 0.754 | 2,714,570 |
| 3012388 | pH of Mixed venous blood | LOINC | TRUE | [pH] | 0.754 | 409,190 |
| 3039385 | Mean sphered cell volume [Entitic volume] in Red Blood Cells | LOINC | TRUE | fL | 0.753 | 0 |
| 40765003 | MCV [Entitic mean volume] in Red Blood Cells from Fetus by Automated count | LOINC | TRUE | fL | 0.752 | 4,570 |
| 3030091 | pH of Blood adjusted to patient's actual temperature | LOINC | TRUE | [pH] | 0.749 | 2,047,740 |
| 40760486 | Osmolality of 12 hour Urine | LOINC | TRUE | mmol/kg | 0.742 | 0 |
| 4237146 | Osmolality | SNOMED | TRUE |  | 0.742 | 0 |
| 36031493 | Protein/Osmolality [Ratio] in Urine | LOINC | TRUE | 1 | 0.740 | 0 |
| 3023166 | Body weight Stated | LOINC | TRUE |  | 0.737 | 424,400 |
| 3028160 | Osmolality of Specimen | LOINC | TRUE | mmol/kg | 0.736 | 30,430 |
| 4016935 | Erythrocyte mean corpuscular diameter determination | SNOMED | TRUE |  | 0.734 | 0 |
| 46234968 | Reticulocyte cellular hemoglobin distribution width [Entitic mass] in Blood by calculation | LOINC | TRUE | pg | 0.731 | 65,900 |
| 42869451 | Hemoglobin [Entitic mass] in Reticulocytes by Automated count | LOINC | TRUE | pg | 0.729 | 182,920 |
| 3012030 | MCH [Entitic mass] by Automated count | LOINC | TRUE | pg | 0.726 | 223,843,360 |
| 4178502 | Body weight measure | SNOMED | TRUE |  | 0.717 | 0 |
| 42536495 | Current body weight | SNOMED | TRUE |  | 0.712 | 0 |
| 3001289 | Erythrocyte mean corpuscular diameter [Length] | LOINC | TRUE | um | 0.711 | 0 |
| 43533918 | Hemoglobin [Entitic substance] in Reticulocytes by Automated count | LOINC | TRUE | fmol | 0.701 | 81,850 |
| 3038553 | Body mass index (BMI) [Ratio] | LOINC | TRUE |  | 0.700 | 1,359,599,690 |
| 43533987 | Body muscle mass/Body weight Measured | LOINC | TRUE |  | 0.688 | 0 |
| 3011054 | Body weight Measured --without clothes | LOINC | TRUE |  | 0.683 | 0 |
| 4181041 | Body weight characteristic | SNOMED | TRUE |  | 0.682 | 0 |
| 46234683 | Body weight - Reported --usual | LOINC | TRUE |  | 0.680 | 1,004,470 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | b-hkr | fl | fl | 9436 | 6419 | 0% | name+unit+values | 0 | [85, 86, 87, 88, 89, 90, 91, 93, 95] | AF[81.96,97.95] AM[82,98] MF[78.17,94.58] MM[76.74,93.33] | N[5953];L[288];H[179] | B -Erytrosyytit, tilavuusosuus | Blood |  | Erythrocyte mean corpuscular volume [Entitic mean volume] in Red Blood Cells by Automated count |
| 2 | b-pvk+t | % | % | 16803 | 6664 | 0% | name+unit+values | 0 | [1, 1, 1, 1, 6, 12, 13, 30, 52] | AF[7.6,26.36] AM[15.07,37.06] | N[10480];A[73];L[191];H[247] | B -Perusverenkuva ja trombosyytit | Blood |  | Erythrocyte distribution width [Ratio] in Blood by Automated count |
| 3 | b-pvk+t | e9/l | e9/l | 5192 | 2524 | 0% | name+unit+values | 0 | [0, 0, 0, 0, 4.4, 5.1, 5.8, 6.6, 7.9] | AF[3.4,4.48] AM[3.4,7.27] | N[2772];L[90];H[411] | B -Perusverenkuva ja trombosyytit | Blood |  | Erythrocytes [#/volume] in Blood by Automated count |
| 4 | b-pvk+t | g/l | g/l | 3042 | 1097 | 0% | name+unit+values | 0 | [322, 327, 330, 333, 335, 338, 341, 344, 349] | AF[320,355] AM[320,355] | N[711];L[193];H[56] | B -Perusverenkuva ja trombosyytit | Blood |  | Erythrocyte mean corpuscular hemoglobin concentration [Mass/volume] in Red Blood Cells by Automated count |
| 5 | b-pvk+t | pg | pg | 3065 | 1108 | 0% | name+unit+values | 0 | [29, 30, 30, 31, 31, 31, 32, 32, 33.5] | AF[27,33] | N[712];L[56];H[313] | B -Perusverenkuva ja trombosyytit | Blood |  | Erythrocyte mean corpuscular hemoglobin [Entitic mass] in Red Blood Cells by Automated count |
| 6 | du-k | mmol | mmol | 2179 | 1788 | 72% | name+unit+values | 0.37 | [39, 50, 59, 68, 77, 86, 95, 108, 133] | AF[60,90] AM[60,90] | N[160];A[1059];L[157];H[205] | dU-Kalium | 24-hour urine |  | Potassium [Moles/time] in 24 hour Urine |
| 7 | e-fragm | % | % | 1827 | 631 | 97% | name+unit+values | 0.05 | [0.2, 0.3, 0.4, 0.5, 0.6, 0.8, 1.1, 1.5, 2.4] |  | N[719] |  | Erythrocyte |  | Erythrocyte osmotic fragility [Fraction] in Red Blood Cells |
| 8 | e-mcv | % | % | 3171 | 1399 | 0% | name+unit+values | 0 | [12.2, 12.6, 12.8, 13, 13.2, 13.3, 13.6, 14, 14.6] | AF[1.68,16.7] AM[0.44,14.46] | N[3102];A[62] | E -Erytrosyytit, keskitilavuus | Erythrocyte |  | Erythrocyte distribution width [Ratio] in Red Blood Cells by Automated count |
| 9 | kalsium,ionisoitunutph | ph | ph | 5806 | 1862 | 98% | name+unit+values | 0 | [7.34, 7.36, 7.37, 7.38, 7.39, 7.4, 7.41, 7.42, 7.44] |  | N[77] |  |  |  | pH of Blood |
| 10 | p-uraatti | umol/l | umol/l | 9913 | 6108 | 88% | name+unit+values | 0.03 | [232, 269, 298, 324, 351, 380, 411, 453, 512] | AF[155,399.31] AM[230,480] | N[881];A[2340];L[23];H[242] |  | Plasma |  | Urate [Moles/volume] in Serum or Plasma |
| 11 | pt-paino | kg | kg | 2695 | 905 | 95% | name+unit+values | 0.19 | [60.7, 67, 72, 75, 80, 83, 87, 93, 102] |  |  |  | Patient |  | Body weight [Mass] |
| 12 | s-chpnabg | eiu | eiu | 2033 | 1866 | 23% | name+unit+values | 0 | [44, 51, 59, 70, 81, 95, 112, 140, 182] |  | N[286];A[26];H[222] | S -Chlamydia pneumoniae, IgG-vasta-aineet | Serum |  | Chlamydophila pneumoniae IgG Ab [Units/volume] in Serum by Immunoassay |
| 13 | s-d-1,25 | pmol/l | pmol/l | 5788 | 4851 | 87% | name+unit+values | 0.03 | [55, 72, 86, 96, 107, 118, 130, 146, 170] | AF[48.23,190.94] AM[48.12,190.36] MF[48,190] MM[48,190] | N[1703];A[500];L[93];H[75] | S -D-vitamiini-1,25-OH | Serum |  | 25-hydroxyvitamin D3 [Moles/volume] in Serum or Plasma |
| 14 | s-mypnabg | eiu | eiu | 9833 | 8233 | 55% | name+unit+values | 0 | [51, 65, 78, 94, 111, 133, 160, 198, 257] | AF[0,42.38] AM[0,41.68] MM[0,45] | N[1170];A[1580];H[717] | S -Mycoplasma pneumoniae, IgG-vasta-aineet | Serum |  | Mycoplasma pneumoniae IgG Ab [Units/volume] in Serum by Immunoassay |
| 15 | s-mypnabm | index | index | 3773 | 3450 | 21% | name+unit+values | 0 | [1.2, 1.8, 2.3, 2.8, 3.4, 4.2, 5.2, 6.9, 9.7] | AF[0,9.85] AM[0,9.9] MF[,10] MM[,10] | N[1221];A[39];H[262] | S -Mycoplasma pneumoniae, IgM-vasta-aineet | Serum |  | Mycoplasma pneumoniae IgM Ab [Units/volume] in Serum by Immunoassay |
| 16 | s-osacdt | mg/l | mg/l | 4577 | 2971 | 91% | name+unit+values | 0 | [29.3, 33, 35.9, 38.2, 40.6, 43.2, 46.4, 50.8, 59.2] |  | N[321] |  | Serum |  | Transferrin.asialo [Mass/volume] in Serum |
| 17 | s-osacdtr | g/l | g/l | 4461 | 2885 | 91% | name+unit+values | 0 | [2.03, 2.22, 2.34, 2.45, 2.55, 2.67, 2.79, 2.94, 3.16] |  | N[317] |  | Serum |  | Transferrin [Mass/volume] in Serum or Plasma |
| 18 | s-pölyer | u/ml | u/ml | 18126 | 16174 | 76% | name+unit+values | 1.56 | [0.03, 0.04, 0.06, 0.12, 0.29, 0.79, 2.21, 5.9, 15.9] | AF[0,0.35] AM[0,0.35] MF[0,0.35] MM[0,0.35] | N[4535];A[2581];H[4286] | S- Pölyerittely, IgE-vasta-aineet | Serum |  | Ragweed IgE Ab [Units/volume] in Serum |
| 19 | s-vzvabg | eiu | eiu | 3821 | 3520 | 39% | name+unit+values | 0 | [26, 39, 50, 58, 66, 72, 78, 85, 95] |  | N[767] | S -Vesirokkovirus, IgG-vasta-aineet | Serum |  | Varicella zoster virus IgG Ab [Units/volume] in Serum by Immunoassay |
| 20 | sy-solut | e6/l | e6/l | 4444 | 2579 | 26% | name+unit+values | 1.01 | [100, 200, 373, 804, 2288, 4620, 8371, 15420, 31020] | AF[0,200] AM[0,200] | N[154];A[1419];H[253] | Sy-Solut | Synovial fluid |  | Nucleated cells [#/volume] in Synovial fluid |
| 21 | u-osmoest | e6/l | e6/l | 2426 | 581 | 5% | name+unit+values | 0 | [330, 380, 480, 520, 590, 660, 700, 810, 920] | AF[467.42,] AM[468.64,] | N[1767];A[659] |  | Urine |  | Osmolality [Osmolality] in Urine |

