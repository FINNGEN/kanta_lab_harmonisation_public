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
Here is group 67.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3026220 | Chlamydophila pneumoniae Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 0 |
| 3035420 | Mycoplasma pneumoniae Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 5,340 |
| 3004915 | Chlamydophila pneumoniae IgA Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 1.000 | 0 |
| 3006237 | Chlamydophila pneumoniae IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 1.000 | 0 |
| 3025830 | Chlamydophila pneumoniae IgM Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 1.000 | 1,440 |
| 3008436 | Chlamydophila pneumoniae IgG Ab [Titer] in Serum | LOINC | TRUE | 1 | 1.000 | 5,540 |
| 3008417 | Mycoplasma pneumoniae IgM Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 1.000 | 9,970 |
| 3018387 | Mycoplasma pneumoniae IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 1.000 | 8,510 |
| 3035919 | Mycoplasma pneumoniae IgG+IgM Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.971 | 0 |
| 3017913 | Chlamydophila pneumoniae IgM Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.968 | 42,170 |
| 1988265 | Chlamydophila pneumoniae IgA Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.965 | 0 |
| 3040234 | Chlamydophila pneumoniae IgM Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.963 | 0 |
| 3024605 | Mycoplasma pneumoniae IgM Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.959 | 77,760 |
| 3038769 | Chlamydophila pneumoniae IgG Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.958 | 0 |
| 3012741 | Chlamydophila pneumoniae IgA Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.958 | 3,540 |
| 3013085 | Chlamydophila pneumoniae Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.956 | 0 |
| 3016661 | Chlamydophila pneumoniae Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.955 | 0 |
| 3024072 | Mycoplasma pneumoniae IgG Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.955 | 78,480 |
| 3019407 | Mycoplasma pneumoniae IgA Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.953 | 0 |
| 3007522 | Mycoplasma pneumoniae Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.949 | 0 |
| 3021082 | Mycoplasma pneumoniae IgM Ab [Presence] in Serum | LOINC | TRUE |  | 0.949 | 20,860 |
| 3045607 | Chlamydophila pneumoniae IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.945 | 0 |
| 3003471 | Chlamydophila pneumoniae IgG Ab [Titer] in Serum by Immunofluorescence | LOINC | TRUE | 1 | 0.942 | 22,820 |
| 3046684 | Mycoplasma pneumoniae IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.941 | 6,540 |
| 3017558 | Chlamydophila pneumoniae IgM Ab [Presence] in Serum | LOINC | TRUE |  | 0.938 | 1,100 |
| 40758297 | Mycoplasma sp Ab [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 0.936 | 0 |
| 3027545 | Mycoplasma pneumoniae Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.934 | 0 |
| 3028849 | Mycoplasma pneumoniae Ab [Titer] in Cerebral spinal fluid | LOINC | TRUE | 1 | 0.933 | 0 |
| 3033391 | Mycoplasma pneumoniae IgG Ab [Titer] in Cerebral spinal fluid | LOINC | TRUE | 1 | 0.933 | 0 |
| 3037677 | Mycoplasma pneumoniae IgM Ab [Titer] in Cerebral spinal fluid | LOINC | TRUE | 1 | 0.932 | 0 |
| 649481 | Mycoplasma pneumoniae IgM Ab [Measurement] in Cerebral spinal fluid | LOINC | FALSE |  | 0.932 | 0 |
| 3016357 | Mycoplasma pneumoniae IgA Ab [Presence] in Serum | LOINC | TRUE |  | 0.931 | 0 |
| 3044802 | Chlamydophila pneumoniae IgA Ab [Presence] in Serum | LOINC | TRUE |  | 0.930 | 0 |
| 647751 | Mycoplasma pneumoniae IgG Ab [Measurement] in Cerebral spinal fluid | LOINC | FALSE |  | 0.925 | 0 |
| 648979 | Mycoplasma pneumoniae Ab [Measurement] in Cerebral spinal fluid | LOINC | FALSE |  | 0.922 | 0 |
| 3002303 | Chlamydophila pneumoniae IgM Ab [Titer] in Serum by Immunofluorescence | LOINC | TRUE | 1 | 0.920 | 25,840 |
| 3004575 | Chlamydophila pneumoniae IgA Ab [Titer] in Serum by Immunofluorescence | LOINC | TRUE | 1 | 0.919 | 12,320 |
| 647742 | Chlamydophila pneumoniae IgG Ab [Measurement] in Serum | LOINC | FALSE |  | 0.915 | 0 |
| 3043175 | Chlamydia sp IgG Ab [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 0.915 | 0 |
| 648293 | Chlamydophila pneumoniae IgA Ab [Measurement] in Serum | LOINC | FALSE |  | 0.914 | 0 |
| 648793 | Chlamydophila pneumoniae IgM Ab [Measurement] in Cerebral spinal fluid | LOINC | FALSE |  | 0.912 | 0 |
| 646775 | Chlamydophila pneumoniae IgM Ab [Measurement] in Serum | LOINC | FALSE |  | 0.911 | 0 |
| 3012621 | Mycoplasma pneumoniae IgG Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.909 | 5,990 |
| 3047061 | Chlamydophila pneumoniae Ab [Titer] in Serum by Immunofluorescence | LOINC | TRUE | 1 | 0.909 | 0 |
| 3010092 | Mycoplasma pneumoniae IgM Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.909 | 13,300 |
| 1175686 | Chlamydophila pneumoniae IgG Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.908 | 0 |
| 647204 | Mycoplasma pneumoniae IgG Ab [Measurement] in Serum | LOINC | FALSE |  | 0.908 | 0 |
| 646282 | Mycoplasma pneumoniae IgM Ab [Measurement] in Serum | LOINC | FALSE |  | 0.907 | 0 |
| 649049 | Chlamydophila pneumoniae IgG Ab [Measurement] in Cerebral spinal fluid | LOINC | FALSE |  | 0.905 | 0 |
| 3015694 | Chlamydophila pneumoniae IgG Ab [Titer] in Cerebral spinal fluid | LOINC | TRUE | 1 | 0.905 | 0 |
| 3044569 | Mycoplasma pneumoniae Ab [Presence] in Body fluid | LOINC | TRUE |  | 0.904 | 1,100 |
| 1175715 | Chlamydophila pneumoniae IgM Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.904 | 0 |
| 3010521 | Mycoplasma pneumoniae IgM Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.903 | 102,470 |
| 1988423 | Chlamydophila pneumoniae IgA Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.902 | 0 |
| 3051300 | Chlamydophila pneumoniae Ab [Units/volume] in Serum by Immunofluorescence | LOINC | TRUE | 10*3.[arb'U]/L | 0.901 | 0 |
| 3017074 | Chlamydophila pneumoniae IgM Ab [Titer] in Cerebral spinal fluid | LOINC | TRUE | 1 | 0.901 | 0 |
| 3010633 | Mycoplasma sp Ab [Presence] in Serum | LOINC | TRUE |  | 0.901 | 130,720 |
| 3026395 | Mycoplasma pneumoniae Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.900 | 18,210 |
| 3045068 | Mycoplasma pneumoniae IgG Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.899 | 4,630 |
| 3043505 | Chlamydia trachomatis IgM Ab [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 0.899 | 0 |
| 3021705 | Mycoplasma pneumoniae Ab [Titer] in Cerebral spinal fluid by Immunofluorescence | LOINC | TRUE | 1 | 0.897 | 0 |
| 3002823 | Mycoplasma pneumoniae IgG Ab [Units/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*3.[arb'U]/L | 0.896 | 0 |
| 3036198 | Mycoplasma pneumoniae IgM Ab [Titer] in Cerebral spinal fluid by Immunofluorescence | LOINC | TRUE | 1 | 0.895 | 0 |
| 3009705 | Mycoplasma pneumoniae IgG Ab [Titer] in Cerebral spinal fluid by Immunofluorescence | LOINC | TRUE | 1 | 0.895 | 0 |
| 647448 | Chlamydophila pneumoniae Ab [Measurement] in Serum | LOINC | FALSE |  | 0.893 | 0 |
| 3035929 | Mycoplasma pneumoniae Ab [Units/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*3.[arb'U]/L | 0.893 | 0 |
| 3043172 | Chlamydia trachomatis IgG Ab [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 0.892 | 0 |
| 3016955 | Mycoplasma pneumoniae IgM Ab [Units/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*3.[arb'U]/L | 0.888 | 0 |
| 3007936 | Chlamydophila pneumoniae IgG Ab [Units/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*3.[arb'U]/L | 0.881 | 0 |
| 3043851 | Chlamydia trachomatis IgA Ab [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 0.877 | 0 |
| 646753 | Chlamydophila pneumoniae IgA Ab [Measurement] in Cerebral spinal fluid | LOINC | FALSE |  | 0.875 | 0 |
| 3022052 | Chlamydophila pneumoniae IgM Ab [Units/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*3.[arb'U]/L | 0.874 | 0 |
| 3021473 | Chlamydophila pneumoniae IgM Ab [Titer] in Cerebral spinal fluid by Immunofluorescence | LOINC | TRUE | 1 | 0.874 | 0 |
| 3017552 | Chlamydophila pneumoniae IgA Ab [Titer] in Cerebral spinal fluid | LOINC | TRUE | 1 | 0.872 | 0 |
| 3009486 | Mycoplasma pneumoniae Ab [Titer] in Cerebral spinal fluid by Complement fixation | LOINC | TRUE | 1 | 0.868 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1823 | li-chpnabg |  |  | 25 | 22 | 100% | name | 100 |  |  |  | Li-Chlamydia pneumoniae, IgG-vasta-aineet | Cerebrospinal fluid |  | Chlamydia pneumoniae IgG Ab [Presence] in Cerebral spinal fluid |
| 1824 | li-chpnabm |  |  | 25 | 22 | 100% | name | 100 |  |  |  | Li-Chlamydia pneumoniae, IgM-vasta-aineet | Cerebrospinal fluid |  | Chlamydia pneumoniae IgM Ab [Presence] in Cerebral spinal fluid |
| 1825 | li-mypnab |  |  | 663 | 594 | 100% | name | 100 |  |  | N[16] | Li-Mycoplasma pneumoniae, vasta-aineet | Cerebrospinal fluid |  | Mycoplasma pneumoniae Ab [Presence] in Cerebral spinal fluid |
| 1826 | li-mypnabg |  |  | 1340 | 1208 | 98% | name | 100 |  |  | N[29] | Li-Mycoplasma pneumoniae, IgG-vasta-aineet | Cerebrospinal fluid |  | Mycoplasma pneumoniae IgG Ab [Presence] in Cerebral spinal fluid |
| 1827 | li-mypnabm |  |  | 1363 | 1230 | 100% | name | 100 |  |  | N[28] | Li-Mycoplasma pneumoniae, IgM-vasta-aineet | Cerebrospinal fluid |  | Mycoplasma pneumoniae IgM Ab [Presence] in Cerebral spinal fluid |
| 1828 | s-chpnab |  |  | 8967 | 7412 | 100% | name | 100 |  |  | N[1212];A[37] | S -Chlamydia pneumoniae, vasta-aineet | Serum |  | Chlamydophila pneumoniae Ab [Presence] in Serum |
| 1829 | s-chpnaba | au/ml | au/ml | 9 | 8 | 0% | name+unit | 0 |  |  |  | S -Chlamydia pneumoniae, IgA-vasta-aineet | Serum |  | Chlamydophila pneumoniae IgA Ab [Units/volume] in Serum |
| 1830 | s-chpnaba | u/ml | u/ml | 1789 | 1562 | 40% | name+unit+values | 0 | [0.1, 5.9, 7.8, 10.1, 13, 16.3, 20.3, 29.2, 45] | AF[,16.44] AM[,15.93] | N[368];A[80];H[589] | S -Chlamydia pneumoniae, IgA-vasta-aineet | Serum |  | Chlamydophila pneumoniae IgA Ab [Units/volume] in Serum |
| 1831 | s-chpnaba |  |  | 2375 | 2210 | 53% | name+values | 71.79 | [2.2, 2.6, 3.1, 3.5, 4, 4.7, 5.4, 6.4, 8.4] |  | N[344];A[6];H[60] | S -Chlamydia pneumoniae, IgA-vasta-aineet | Serum |  | Chlamydophila pneumoniae IgA Ab [Units/volume] in Serum |
| 1832 | s-chpnabg | au/ml | au/ml | 29 | 22 | 0% | name+unit | 0 |  |  |  | S -Chlamydia pneumoniae, IgG-vasta-aineet | Serum |  | Chlamydophila pneumoniae IgG Ab [Units/volume] in Serum |
| 1833 | s-chpnabg | titre | titre | 435 | 387 | 5% | name+unit+values | 0 | [32, 32, 64, 64, 64, 128, 128, 128, 256] |  | N[24] | S -Chlamydia pneumoniae, IgG-vasta-aineet | Serum |  | Chlamydophila pneumoniae IgG Ab [Titer] in Serum |
| 1834 | s-chpnabg | u/ml | u/ml | 2940 | 2590 | 33% | name+unit+values | 0 | [6.4, 9.7, 12.9, 18.2, 32, 48, 64, 88, 160.9] | AF[0,15.99] AM[0,15.79] | N[213];A[99];H[1524] | S -Chlamydia pneumoniae, IgG-vasta-aineet | Serum |  | Chlamydophila pneumoniae IgG Ab [Units/volume] in Serum |
| 1835 | s-chpnabm | u/ml | u/ml | 28 | 27 | 0% | name+unit | 0 |  | AF[,10] | H[20] | S -Chlamydia pneumoniae, IgM-vasta-aineet | Serum |  | Chlamydophila pneumoniae IgM Ab [Units/volume] in Serum |
| 1836 | s-chpnabm |  |  | 7775 | 6997 | 89% | name+values | 82.59 | [0.1, 0.14, 0.2, 0.29, 0.64, 2.9, 3.9, 5.2, 7.5] | AF[0,0.9] AM[0,0.9] | N[954];A[23];H[95] | S -Chlamydia pneumoniae, IgM-vasta-aineet | Serum |  | Chlamydophila pneumoniae IgM Ab [Units/volume] in Serum |
| 1837 | s-mypnab |  |  | 20250 | 15326 | 100% | name | 99.94 |  |  | N[3020];A[33] | S -Mycoplasma pneumoniae, vasta-aineet | Serum |  | Mycoplasma pneumoniae Ab [Presence] in Serum |
| 1838 | s-mypnabg | au/ml | au/ml | 2413 | 2230 | 14% | name+unit+values | 0 | [0.5, 1, 1.6, 2.3, 3.1, 4.6, 6.7, 11, 21] | AF[0,10.08] AM[0,10.11] MF[,10] | N[687];A[36];H[466] | S -Mycoplasma pneumoniae, IgG-vasta-aineet | Serum |  | Mycoplasma pneumoniae IgG Ab [Units/volume] in Serum |
| 1839 | s-mypnabg |  |  | 5173 | 4756 | 29% | name | 100 |  | AF[0,17.92] AM[0,14.57] MF[,10] | N[685];A[43] | S -Mycoplasma pneumoniae, IgG-vasta-aineet | Serum |  | Mycoplasma pneumoniae IgG Ab [Units/volume] in Serum |
| 1840 | s-mypnabm |  |  | 13088 | 11118 | 72% | name | 100 |  | AF[0,2.44] AM[0,1.69] | N[1995];A[212];H[6] | S -Mycoplasma pneumoniae, IgM-vasta-aineet | Serum |  | Mycoplasma pneumoniae IgM Ab [Units/volume] in Serum |

