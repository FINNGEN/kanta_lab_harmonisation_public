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
Here is group 64.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3043525 | Herpes simplex virus Ab [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 1.000 | 0 |
| 3045300 | Herpes simplex virus IgG Ab [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 1.000 | 0 |
| 3014150 | Varicella zoster virus Ab [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 1.000 | 0 |
| 3035300 | Varicella zoster virus IgG Ab [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 1.000 | 0 |
| 3004655 | Varicella zoster virus Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 131,930 |
| 3003220 | Varicella zoster virus IgG Ab [Titer] in Serum | LOINC | TRUE | 1 | 1.000 | 12,650 |
| 3022575 | Varicella zoster virus IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 1.000 | 47,230 |
| 3005245 | Varicella zoster virus IgM Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 1.000 | 6,500 |
| 3031072 | Herpes simplex virus 1 IgG Ab [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 0.984 | 0 |
| 3007695 | Herpes simplex virus 2 IgG Ab [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 0.978 | 0 |
| 3034994 | Herpes simplex virus 2 IgM Ab [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 0.977 | 0 |
| 3015417 | Herpes simplex virus 1 Ab [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 0.973 | 0 |
| 3044212 | Herpes simplex virus 1+2 IgM Ab [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 0.971 | 0 |
| 3023895 | Varicella zoster virus IgG Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.968 | 650,280 |
| 3037456 | Varicella zoster virus IgM Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.966 | 8,190 |
| 3047073 | Herpes simplex virus 2 Ab [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 0.965 | 0 |
| 3014148 | Varicella zoster virus Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.964 | 82,680 |
| 3045907 | Herpes simplex virus 1+2 IgG Ab [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 0.964 | 0 |
| 42868421 | Varicella zoster virus IgM Ab [Presence] in Cerebral spinal fluid by Immunoassay | LOINC | TRUE |  | 0.964 | 0 |
| 1001779 | Varicella zoster virus Ab.IgM+total [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 0.964 | 0 |
| 1259730 | Varicella zoster virus IgG Ab [Presence] in Cerebral spinal fluid by Immunoassay | LOINC | TRUE |  | 0.963 | 0 |
| 3024489 | Varicella zoster virus IgM Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.962 | 101,380 |
| 3022386 | Varicella zoster virus IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.960 | 528,850 |
| 3043257 | Herpes virus 6 IgG Ab [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 0.959 | 0 |
| 3042715 | Varicella zoster virus Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.958 | 32,350 |
| 3034368 | Herpes virus 6 IgM Ab [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 0.957 | 0 |
| 3018599 | Varicella zoster virus IgM Ab [Units/volume] in Serum by Immunofluorescence | LOINC | TRUE | 10*3.[arb'U]/L | 0.953 | 3,260 |
| 3019014 | Varicella zoster virus Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.953 | 69,560 |
| 42868412 | Herpes simplex virus 1 IgM Ab [Presence] in Cerebral spinal fluid by Immunoassay | LOINC | TRUE |  | 0.951 | 0 |
| 3013969 | Varicella zoster virus IgG Ab [Units/volume] in Serum by Immunofluorescence | LOINC | TRUE | 10*3.[arb'U]/L | 0.950 | 0 |
| 3046517 | Herpes simplex virus 1+2 Ab [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 0.949 | 0 |
| 3049057 | Herpes simplex virus Ag [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 0.948 | 0 |
| 3022358 | Varicella zoster virus IgG Ab [Titer] in Serum by Immunofluorescence | LOINC | TRUE | 1 | 0.948 | 1,190 |
| 36305436 | Herpes simplex virus 1 IgM Ab [Presence] in Cerebral spinal fluid by Immunofluorescence | LOINC | TRUE |  | 0.947 | 0 |
| 3016065 | Varicella zoster virus IgM Ab [Presence] in Serum | LOINC | TRUE |  | 0.943 | 6,460 |
| 3037241 | Varicella zoster virus IgM Ab [Titer] in Cerebral spinal fluid | LOINC | TRUE | 1 | 0.939 | 0 |
| 3004318 | Varicella zoster virus IgG Ab [Titer] in Cerebral spinal fluid | LOINC | TRUE | 1 | 0.939 | 0 |
| 1259720 | Varicella zoster virus IgA Ab [Presence] in Cerebral spinal fluid by Immunoassay | LOINC | TRUE |  | 0.935 | 0 |
| 3023365 | Varicella zoster virus Ab [Titer] in Cerebral spinal fluid | LOINC | TRUE | 1 | 0.935 | 0 |
| 36031160 | Varicella zoster virus IgG Ab [Units/volume] in Specimen by Immunoassay | LOINC | TRUE | [arb'U]/L | 0.934 | 0 |
| 3000212 | Varicella zoster virus IgG Ab [Units/volume] in Body fluid | LOINC | TRUE | 10*3.[arb'U]/L | 0.933 | 15,560 |
| 648538 | Varicella zoster virus IgM Ab [Measurement] in Cerebral spinal fluid | LOINC | FALSE |  | 0.931 | 0 |
| 3009678 | Varicella zoster virus IgG Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.929 | 160,990 |
| 646147 | Varicella zoster virus IgG Ab [Measurement] in Cerebral spinal fluid | LOINC | FALSE |  | 0.924 | 0 |
| 3049675 | Varicella zoster virus Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.923 | 1,480 |
| 645375 | Varicella zoster virus Ab [Measurement] in Cerebral spinal fluid | LOINC | FALSE |  | 0.923 | 0 |
| 3007850 | Varicella zoster virus Ab [Presence] in Serum by Latex agglutination | LOINC | TRUE |  | 0.922 | 0 |
| 648909 | Varicella zoster virus IgG Ab [Measurement] in Serum | LOINC | FALSE |  | 0.919 | 0 |
| 3964943 | Varicella zoster virus IgA Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | 1 | 0.917 | 0 |
| 3046821 | Varicella zoster virus Ab [Titer] in Serum by Immunofluorescence | LOINC | TRUE | 1 | 0.916 | 5,970 |
| 3014278 | Varicella zoster virus IgM Ab [Titer] in Serum by Immunofluorescence | LOINC | TRUE | 1 | 0.916 | 5,640 |
| 647613 | Varicella zoster virus IgM Ab [Measurement] in Serum | LOINC | FALSE |  | 0.916 | 0 |
| 3034676 | Varicella zoster virus IgG Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.914 | 0 |
| 36305885 | Varicella zoster virus Ag [Presence] in Cerebral spinal fluid by Immunofluorescence | LOINC | TRUE |  | 0.914 | 0 |
| 3012561 | Varicella zoster virus IgG Ab [Units/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*3.[arb'U]/L | 0.913 | 0 |
| 3012220 | Varicella zoster virus IgM Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.910 | 20,630 |
| 645220 | Herpes virus 6 IgG Ab [Measurement] in Cerebral spinal fluid | LOINC | FALSE |  | 0.905 | 0 |
| 647044 | Herpes virus 6 IgM Ab [Measurement] in Cerebral spinal fluid | LOINC | FALSE |  | 0.903 | 0 |
| 646049 | Varicella zoster virus Ab [Measurement] in Serum | LOINC | FALSE |  | 0.900 | 0 |
| 3028805 | Herpes virus 6 IgG Ab [Titer] in Cerebral spinal fluid | LOINC | TRUE | 1 | 0.900 | 0 |
| 3001651 | Herpes virus 6 IgG Ab [Units/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*3.[arb'U]/L | 0.893 | 0 |
| 3031058 | Herpes virus 6 IgM Ab [Titer] in Cerebral spinal fluid | LOINC | TRUE | 1 | 0.892 | 0 |
| 3000631 | Herpes virus 6 IgM Ab [Units/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*3.[arb'U]/L | 0.882 | 0 |
| 3033996 | Cytomegalovirus IgM Ab [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 0.874 | 0 |
| 3006966 | Herpes virus 6 IgM Ab [Titer] in Cerebral spinal fluid by Immunofluorescence | LOINC | TRUE | 1 | 0.866 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1772 | li-hhv6abg |  |  | 289 | 275 | 95% | name | 100 |  |  | N[6] | Li-Human herpesvirus-6, IgG-vasta-aineet | Cerebrospinal fluid |  | Human herpesvirus 6 IgG Ab [Presence] in Cerebral spinal fluid |
| 1773 | li-hhv6abm |  |  | 303 | 289 | 100% | name | 100 |  |  | N[7] | Li-Human herpesvirus-6, IgM-vasta-aineet | Cerebrospinal fluid |  | Human herpesvirus 6 IgM Ab [Presence] in Cerebral spinal fluid |
| 1774 | li-hsv1abg |  |  | 518 | 483 | 98% | name | 100 |  |  | N[12] | Li-Herpes simplex -virus tyyppi 1, IgG-vasta-aineet | Cerebrospinal fluid |  | Human herpesvirus 1 IgG Ab [Presence] in Cerebral spinal fluid |
| 1775 | li-hsv2abg |  |  | 524 | 491 | 100% | name | 100 |  |  | N[12] | Li-Herpes simplex -virus tyyppi 2, IgG-vasta-aineet | Cerebrospinal fluid |  | Human herpesvirus 2 IgG Ab [Presence] in Cerebral spinal fluid |
| 1776 | li-hsvab |  |  | 709 | 617 | 100% | name | 100 |  |  | N[20] | Li-Herpes simplex -virus, vasta-aineet | Cerebrospinal fluid |  | Herpes simplex virus Ab [Presence] in Cerebral spinal fluid |
| 1777 | li-hsvabg |  |  | 573 | 514 | 76% | name | 100 |  |  | N[9] | Li-Herpes simplex -virus, IgG-vasta-aineet | Cerebrospinal fluid |  | Herpes simplex virus IgG Ab [Presence] in Cerebral spinal fluid |
| 1778 | li-hsvabm |  |  | 1355 | 1217 | 100% | name | 100 |  |  | N[24] | Li-Herpes simplex -virus, IgM-vasta-aineet | Cerebrospinal fluid |  | Herpes simplex virus IgM Ab [Presence] in Cerebral spinal fluid |
| 1779 | li-vzvab |  |  | 646 | 570 | 100% | name | 100 |  |  | N[7] | Li-Vesirokkovirus, vasta-aineet | Cerebrospinal fluid |  | Varicella zoster virus Ab [Presence] in Cerebral spinal fluid |
| 1780 | li-vzvabg |  |  | 1117 | 1017 | 92% | name | 100 |  |  | N[7] | Li-Vesirokkovirus, IgG-vasta-aineet | Cerebrospinal fluid |  | Varicella zoster virus IgG Ab [Presence] in Cerebral spinal fluid |
| 1781 | li-vzvabm |  |  | 1208 | 1094 | 100% | name | 100 |  |  | N[11] | Li-Vesirokkovirus, IgM-vasta-aineet | Cerebrospinal fluid |  | Varicella zoster virus IgM Ab [Presence] in Cerebral spinal fluid |
| 1782 | s-vzvab |  |  | 8817 | 7533 | 100% | name | 100 |  |  | N[1956] | S -Vesirokkovirus, vasta-aineet | Serum |  | Varicella zoster virus Ab [Presence] in Serum |
| 1783 | s-vzvabg | iu/l | iu/l | 1514 | 1360 | 15% | name+unit+values | 0 | [334, 485, 787, 1089, 1454, 1885, 2354, 3025, 3811] |  | N[521] | S -Vesirokkovirus, IgG-vasta-aineet | Serum |  | Varicella zoster virus IgG Ab [Units/volume] in Serum |
| 1784 | s-vzvabg | miu/ml | miu/ml | 1567 | 1494 | 16% | name+unit+values | 0 | [366.5, 589, 803.2, 1006, 1290, 1500, 1756, 2018, 2480] | AF[0,149.3] AM[0,148.97] | N[123];A[71];H[144] | S -Vesirokkovirus, IgG-vasta-aineet | Serum |  | Varicella zoster virus IgG Ab [Units/volume] in Serum |
| 1785 | s-vzvabg | titre | titre | 9 | 9 | 0% | name+unit | 11.11 |  |  | N[9] | S -Vesirokkovirus, IgG-vasta-aineet | Serum |  | Varicella zoster virus IgG Ab [Titer] in Serum |
| 1786 | s-vzvabg | u/l | u/l | 60 | 57 | 1% | name+unit | 0 |  | AF[0,49.9] | A[19];H[21] | S -Vesirokkovirus, IgG-vasta-aineet | Serum |  | Varicella zoster virus IgG Ab [Units/volume] in Serum |
| 1787 | s-vzvabm |  |  | 8800 | 7855 | 100% | name+values | 98.69 | [0.1, 0.2, 0.2, 0.2, 0.2, 0.3, 0.3, 0.4, 0.5] | AF[0,0.89] | N[1851];A[54] | S -Vesirokkovirus, IgM-vasta-aineet | Serum |  | Varicella zoster virus IgM Ab [Units/volume] in Serum |

