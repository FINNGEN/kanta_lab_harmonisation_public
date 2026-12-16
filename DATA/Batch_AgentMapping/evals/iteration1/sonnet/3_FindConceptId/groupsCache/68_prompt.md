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
Here is group 68.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3023593 | Bordetella pertussis Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 0 |
| 3025149 | Bordetella pertussis IgA Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 1.000 | 1,000 |
| 3026048 | Bordetella pertussis IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 1.000 | 11,090 |
| 3008640 | Bordetella pertussis IgG Ab [Titer] in Serum | LOINC | TRUE | 1 | 1.000 | 0 |
| 3004072 | Borrelia burgdorferi Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 2,297,670 |
| 3025090 | Borrelia burgdorferi Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 1.000 | 2,360 |
| 3016888 | Borrelia burgdorferi IgG Ab [Units/volume] in Serum | LOINC | TRUE | 1 | 1.000 | 5,430 |
| 3008230 | Borrelia burgdorferi IgM Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 1.000 | 5,430 |
| 3012952 | Borrelia burgdorferi IgG Ab [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 1.000 | 0 |
| 3011050 | Borrelia burgdorferi IgM Ab [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 1.000 | 0 |
| 3000535 | Borrelia burgdorferi IgG Ab [Presence] in Serum by Immunoblot | LOINC | TRUE |  | 1.000 | 547,830 |
| 3037859 | Borrelia burgdorferi IgM Ab [Presence] in Serum by Immunoblot | LOINC | TRUE |  | 1.000 | 555,580 |
| 3010380 | Borrelia burgdorferi IgG Ab [Units/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*3.[arb'U]/L | 1.000 | 0 |
| 3014973 | Borrelia burgdorferi IgM Ab [Units/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*3.[arb'U]/L | 1.000 | 0 |
| 3042683 | Measles virus Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 24,270 |
| 3013339 | Measles virus IgG Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 278,700 |
| 3013137 | Measles virus IgG Ab [Titer] in Serum | LOINC | TRUE | 1 | 1.000 | 17,310 |
| 3011392 | Toxoplasma gondii Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 4,840 |
| 3030642 | Toxoplasma gondii IgA Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 0 |
| 3034844 | Toxoplasma gondii IgM Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 34,720 |
| 3023835 | Toxoplasma gondii IgG Ab [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 1.000 | 0 |
| 3022577 | Toxoplasma gondii IgM Ab [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 1.000 | 0 |
| 3014959 | Toxoplasma gondii IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 1.000 | 89,280 |
| 3007442 | Borrelia burgdorferi IgG+IgM Ab [Presence] in Serum by Immunoblot | LOINC | TRUE |  | 0.981 | 18,130 |
| 3031896 | Borrelia burgdorferi 37kD IgG Ab [Presence] in Serum by Immunoblot | LOINC | TRUE |  | 0.976 | 0 |
| 3011166 | Borrelia burgdorferi Ab [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 0.975 | 1,690 |
| 3044883 | Borrelia burgdorferi IgG+IgM Ab [Units/volume] in Serum | LOINC | TRUE | 1 | 0.974 | 362,220 |
| 3014994 | Measles virus IgM Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.973 | 4,840 |
| 3046173 | Borrelia burgdorferi 31kD IgG Ab [Presence] in Serum by Immunoblot | LOINC | TRUE |  | 0.973 | 0 |
| 648275 | Borrelia burgdorferi 25kD IgG Ab [Presence] in Serum by Immunoblot | LOINC | FALSE |  | 0.971 | 0 |
| 3021767 | Borrelia burgdorferi 28kD IgG Ab [Presence] in Serum by Immunoblot | LOINC | TRUE |  | 0.971 | 290,810 |
| 3016179 | Bordetella pertussis IgM Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.971 | 0 |
| 3046252 | Borrelia burgdorferi 31kD IgM Ab [Presence] in Serum by Immunoblot | LOINC | TRUE |  | 0.971 | 0 |
| 3031893 | Borrelia burgdorferi 35kD IgG Ab [Presence] in Serum by Immunoblot | LOINC | TRUE |  | 0.970 | 0 |
| 3029513 | Borrelia burgdorferi 37kD IgM Ab [Presence] in Serum by Immunoblot | LOINC | TRUE |  | 0.970 | 0 |
| 3045329 | Borrelia burgdorferi 34kD IgG Ab [Presence] in Serum by Immunoblot | LOINC | TRUE |  | 0.970 | 0 |
| 3026699 | Borrelia burgdorferi 23kD IgG Ab [Presence] in Serum by Immunoblot | LOINC | TRUE |  | 0.969 | 292,960 |
| 3012304 | Borrelia burgdorferi Ab [Units/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*3.[arb'U]/L | 0.969 | 1,770 |
| 3020679 | Measles virus IgM Ab [Presence] in Serum | LOINC | TRUE |  | 0.969 | 4,980 |
| 3031329 | Borrelia burgdorferi 35kD IgM Ab [Presence] in Serum by Immunoblot | LOINC | TRUE |  | 0.968 | 0 |
| 3014671 | Borrelia burgdorferi 23kD IgM Ab [Presence] in Serum by Immunoblot | LOINC | TRUE |  | 0.967 | 287,670 |
| 3030663 | Borrelia burgdorferi 25kD IgM Ab [Presence] in Serum by Immunoblot | LOINC | TRUE |  | 0.966 | 0 |
| 3045805 | Borrelia burgdorferi 34kD IgM Ab [Presence] in Serum by Immunoblot | LOINC | TRUE |  | 0.966 | 0 |
| 3001463 | Borrelia burgdorferi IgG Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.966 | 6,430 |
| 3020518 | Borrelia burgdorferi IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.965 | 163,120 |
| 3031664 | Bordetella pertussis IgA Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | [arb'U] | 0.965 | 4,030 |
| 3002450 | Borrelia burgdorferi 66kD IgM Ab [Presence] in Serum by Immunoblot | LOINC | TRUE |  | 0.965 | 0 |
| 3008811 | Toxoplasma gondii Ab [Units/volume] in Serum | LOINC | TRUE | [arb'U]/L | 0.964 | 0 |
| 3026883 | Bordetella pertussis IgM Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.963 | 0 |
| 3022384 | Toxoplasma gondii IgM Ab [Presence] in Cerebral spinal fluid by Immunoassay | LOINC | TRUE |  | 0.963 | 0 |
| 3037670 | Bordetella pertussis IgG Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[iU]/L | 0.962 | 9,480 |
| 3015547 | Borrelia burgdorferi IgM Ab [Units/volume] in Cerebral spinal fluid by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.962 | 0 |
| 3035695 | Borrelia burgdorferi IgM Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 1 | 0.962 | 250,920 |
| 3003645 | Borrelia burgdorferi Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.960 | 249,450 |
| 3025018 | Bordetella pertussis Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.960 | 0 |
| 3009011 | Borrelia burgdorferi IgG Ab [Units/volume] in Cerebral spinal fluid by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.960 | 0 |
| 3032029 | Measles virus IgG Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.959 | 320,810 |
| 3009871 | Measles virus Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.959 | 0 |
| 3006487 | Toxoplasma gondii IgG Ab [Presence] in Cerebral spinal fluid by Immunoassay | LOINC | TRUE |  | 0.959 | 1,230 |
| 3027529 | Toxoplasma gondii IgM Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.959 | 4,160 |
| 3012459 | Borrelia burgdorferi IgA Ab [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 0.958 | 0 |
| 42529197 | Borrelia burgdorferi IgG Ab [Presence] in Cerebral spinal fluid by Immunoassay | LOINC | TRUE |  | 0.957 | 0 |
| 44816722 | Toxoplasma gondii IgA Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.956 | 0 |
| 1616427 | Borrelia burgdorferi IgM Ab [Presence] in Cerebral spinal fluid by Immunoassay | LOINC | TRUE |  | 0.955 | 0 |
| 3032587 | Borrelia burgdorferi Ab [Units/volume] in Specimen | LOINC | TRUE | 10*3.[arb'U]/L | 0.955 | 0 |
| 3018553 | Bordetella parapertussis Ab [Presence] in Serum | LOINC | TRUE |  | 0.954 | 0 |
| 3045030 | Measles virus Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.954 | 22,580 |
| 3006957 | Toxoplasma gondii IgG Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.954 | 140,690 |
| 3024995 | Toxoplasma gondii IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.954 | 27,570 |
| 3045857 | Borrelia burgdorferi IgM Ab [Units/volume] in Cerebral spinal fluid by Immunoblot | LOINC | TRUE | 10*3.[arb'U]/L | 0.953 | 0 |
| 21491429 | Borrelia burgdorferi IgG Ab [Presence] in Cerebral spinal fluid by Immunofluorescence | LOINC | TRUE |  | 0.952 | 0 |
| 3017397 | Borrelia burgdorferi IgM Ab [Units/volume] in Cerebral spinal fluid by Immunofluorescence | LOINC | TRUE | 10*3.[arb'U]/L | 0.951 | 0 |
| 3027672 | Toxoplasma gondii IgG+IgM Ab [Presence] in Serum | LOINC | TRUE |  | 0.950 | 0 |
| 3012749 | Borrelia burgdorferi IgG Ab [Presence] in Cerebral spinal fluid by Immunoblot | LOINC | TRUE |  | 0.949 | 1,980 |
| 3007732 | Bordetella pertussis IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.949 | 2,640 |
| 3040801 | Bordetella parapertussis IgG Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.949 | 0 |
| 3019249 | Bordetella pertussis Ab [Presence] in Specimen | LOINC | TRUE |  | 0.948 | 2,360 |
| 3041972 | Borrelia burgdorferi 49736 IgM Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.948 | 0 |
| 3020616 | Bordetella pertussis Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.948 | 0 |
| 3015707 | Borrelia burgdorferi IgM Ab [Presence] in Cerebral spinal fluid by Immunoblot | LOINC | TRUE |  | 0.947 | 1,720 |
| 3039868 | Borrelia burgdorferi 49736 IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.947 | 0 |
| 3045020 | Borrelia burgdorferi IgA Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.947 | 0 |
| 3008452 | Borrelia burgdorferi IgG Ab [Units/volume] in Cerebral spinal fluid by Immunofluorescence | LOINC | TRUE | 10*3.[arb'U]/L | 0.946 | 0 |
| 3013451 | Toxoplasma gondii IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.945 | 0 |
| 40760110 | Toxoplasma gondii IgG Ab avidity [Presence] in Serum or Plasma by Immunoassay | LOINC | TRUE |  | 0.945 | 1,790 |
| 3000145 | Toxoplasma gondii IgE Ab [Presence] in Serum | LOINC | TRUE |  | 0.945 | 0 |
| 3021877 | Borrelia burgdorferi Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.944 | 138,650 |
| 3018921 | Toxoplasma gondii IgA Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.942 | 0 |
| 3036563 | Toxoplasma gondii Ab [Presence] in Serum by Agglutination | LOINC | TRUE |  | 0.941 | 0 |
| 3017382 | Toxoplasma gondii IgM Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 1 | 0.941 | 92,190 |
| 3026308 | Bordetella pertussis IgG Ab [Titer] in Serum by Immunofluorescence | LOINC | TRUE | 1 | 0.940 | 0 |
| 3013859 | Borrelia burgdorferi IgG+IgM Ab [Presence] in Serum | LOINC | TRUE |  | 0.939 | 68,920 |
| 3003111 | Measles virus IgG Ab [Titer] in Serum by Immunofluorescence | LOINC | TRUE | 1 | 0.938 | 9,940 |
| 3015099 | Bordetella pertussis IgA Ab [Presence] in Serum | LOINC | TRUE |  | 0.938 | 0 |
| 3021623 | Borrelia burgdorferi IgM Ab [Presence] in Serum | LOINC | TRUE |  | 0.938 | 315,360 |
| 3021526 | Borrelia burgdorferi Ab [Units/volume] in Cerebral spinal fluid by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.937 | 2,530 |
| 3045152 | Toxoplasma gondii IgM Ab [Presence] in Serum by Agglutination | LOINC | TRUE |  | 0.936 | 0 |
| 3034367 | Borrelia burgdorferi C6 Ab [Units/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*3.[arb'U]/L | 0.936 | 0 |
| 3037988 | Bordetella pertussis IgM Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | [arb'U] | 0.936 | 9,080 |
| 3046555 | Borrelia burgdorferi Ab [Units/volume] in Serum by Immunoblot | LOINC | TRUE | 10*3.[arb'U]/L | 0.935 | 14,100 |
| 3040772 | Toxoplasma gondii HS Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.935 | 0 |
| 3044150 | Borrelia sp Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.935 | 1,450 |
| 3026555 | Bordetella pertussis.pertussis toxin IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.935 | 7,000 |
| 3033610 | Borrelia burgdorferi Ag [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.935 | 0 |
| 3014356 | Borrelia burgdorferi Ab [Presence] in Cerebral spinal fluid by Immunoassay | LOINC | TRUE |  | 0.934 | 3,690 |
| 3038943 | Toxoplasma gondii IgM Ab [Presence] in Serum or Plasma by Immunoassay | LOINC | TRUE |  | 0.934 | 31,440 |
| 3026011 | Bordetella pertussis.pertussis toxin IgA Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.934 | 2,980 |
| 3026994 | Bordetella pertussis filamentous hemagglutinin IgA Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.933 | 1,720 |
| 645653 | Toxoplasma gondii IgG Ab avidity [Measurement] in Serum | LOINC | FALSE |  | 0.929 | 0 |
| 3029498 | Toxoplasma gondii IgG Ab [Units/volume] in Body fluid | LOINC | TRUE | 10*3.[arb'U]/L | 0.928 | 0 |
| 3032041 | Measles virus IgM Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.928 | 0 |
| 3012034 | Toxoplasma gondii IgM Ab [Titer] in Cerebral spinal fluid | LOINC | TRUE | 1 | 0.928 | 0 |
| 3011527 | Toxoplasma gondii IgG Ab [Titer] in Cerebral spinal fluid | LOINC | TRUE | 1 | 0.928 | 0 |
| 3026758 | Borrelia burgdorferi IgA Ab [Presence] in Serum | LOINC | TRUE |  | 0.927 | 0 |
| 645509 | Borrelia burgdorferi IgM Ab [Measurement] in Cerebral spinal fluid | LOINC | FALSE |  | 0.926 | 0 |
| 3033197 | Toxoplasma gondii IgM Ab [Presence] in Serum or Plasma by Immunofluorescence | LOINC | TRUE |  | 0.925 | 0 |
| 3009382 | Toxoplasma gondii IgA Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.924 | 0 |
| 3021103 | Borrelia burgdorferi IgM Ab [Units/volume] in Body fluid | LOINC | TRUE | 10*3.[arb'U]/L | 0.924 | 0 |
| 3008860 | Bordetella pertussis IgM Ab [Presence] in Serum | LOINC | TRUE |  | 0.922 | 4,510 |
| 647442 | Bordetella pertussis IgG Ab [Measurement] in Serum | LOINC | FALSE |  | 0.922 | 0 |
| 3012971 | Bordetella pertussis filamentous hemagglutinin IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.921 | 7,420 |
| 645325 | Bordetella pertussis IgA Ab [Measurement] in Serum | LOINC | FALSE |  | 0.920 | 0 |
| 40761025 | Borrelia burgdorferi C6 Ab [Presence] in Serum | LOINC | TRUE |  | 0.920 | 21,440 |
| 3032265 | Toxoplasma gondii Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.920 | 0 |
| 3037402 | Toxoplasma gondii Ab [Presence] in Serum by Latex agglutination | LOINC | TRUE |  | 0.919 | 0 |
| 647405 | Toxoplasma gondii IgM Ab [Measurement] in Cerebral spinal fluid | LOINC | FALSE |  | 0.919 | 0 |
| 3038536 | Toxoplasma gondii IgG Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.918 | 35,450 |
| 3011207 | Borrelia burgdorferi Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.916 | 3,320 |
| 3037254 | Bordetella pertussis Ab [Titer] in Serum by Agglutination | LOINC | TRUE | 1 | 0.916 | 0 |
| 3017912 | Bordetella pertussis IgG Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.916 | 0 |
| 645522 | Toxoplasma gondii IgG Ab [Measurement] in Cerebral spinal fluid | LOINC | FALSE |  | 0.915 | 0 |
| 3011745 | Borrelia burgdorferi Ab [Presence] in Serum by Hemagglutination | LOINC | TRUE |  | 0.915 | 0 |
| 3013927 | Measles virus IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.914 | 33,290 |
| 3038125 | Measles virus Ag [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.914 | 0 |
| 3022711 | Measles virus IgM Ab [Titer] in Serum by Immunofluorescence | LOINC | TRUE | 1 | 0.913 | 6,020 |
| 3008427 | Bordetella pertussis IgA Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.913 | 7,820 |
| 3046486 | Bordetella pertussis Yamaguchi Ab [Presence] in Serum | LOINC | TRUE |  | 0.912 | 0 |
| 646536 | Toxoplasma gondii IgM Ab [Presence] in Serum by Immunoblot | LOINC | FALSE |  | 0.912 | 0 |
| 648467 | Measles virus Ab [Measurement] in Serum | LOINC | FALSE |  | 0.912 | 0 |
| 649110 | Measles virus IgG Ab [Measurement] in Serum | LOINC | FALSE |  | 0.912 | 0 |
| 3011556 | Bordetella pertussis Ab [Titer] in Specimen | LOINC | TRUE | 1 | 0.910 | 0 |
| 3025932 | Borrelia burgdorferi Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.908 | 0 |
| 3051277 | Toxoplasma gondii [Presence] in Cerebral spinal fluid by Immunofluorescence | LOINC | TRUE |  | 0.903 | 0 |
| 40763483 | Toxoplasma gondii IgA Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.902 | 0 |
| 44816739 | Toxoplasma gondii IgE Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.901 | 0 |
| 3047087 | Bordetella pertussis filamentous hemagglutinin IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.899 | 2,540 |
| 3013750 | Rubella virus IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.894 | 283,380 |
| 3025566 | Toxoplasma gondii IgG Ab [Units/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*3.[arb'U]/L | 0.891 | 3,800 |
| 3005088 | Toxoplasma gondii IgM Ab [Titer] in Cerebral spinal fluid by Immunofluorescence | LOINC | TRUE | 1 | 0.891 | 0 |
| 3032863 | Rubella virus IgG Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.890 | 72,010 |
| 3012284 | Measles virus IgM Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.889 | 8,000 |
| 40760109 | Toxoplasma gondii IgG Ab avidity [Ratio] in Serum by Immunoassay | LOINC | TRUE | % | 0.874 | 0 |
| 46284247 | Serum toxoplasma IgG avidity test | SNOMED | TRUE |  | 0.855 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1841 | li-borabgv | au/ml | au/ml | 17 | 17 | 33% | name+unit | 0 |  |  |  |  | Cerebrospinal fluid |  | Borrelia burgdorferi IgG Ab [Units/volume] in Cerebral spinal fluid |
| 1842 | li-borabgv |  |  | 34 | 32 | 67% | name | 64.71 |  |  | A[9] |  | Cerebrospinal fluid |  | Borrelia burgdorferi IgG Ab [Presence] in Cerebral spinal fluid |
| 1843 | li-borabmv | au/ml | au/ml | 14 | 13 | 27% | name+unit | 0 |  |  |  |  | Cerebrospinal fluid |  | Borrelia burgdorferi IgM Ab [Units/volume] in Cerebral spinal fluid |
| 1844 | li-borabmv |  |  | 37 | 35 | 73% | name | 72.97 |  |  | A[6] |  | Cerebrospinal fluid |  | Borrelia burgdorferi IgM Ab [Presence] in Cerebral spinal fluid |
| 1845 | li-toxoabg |  |  | 20 | 19 | 100% | name | 100 |  |  |  | Li-Toxoplasma, IgG-vasta-aineet | Cerebrospinal fluid |  | Toxoplasma gondii IgG Ab [Presence] in Cerebral spinal fluid |
| 1846 | li-toxoabm |  |  | 21 | 20 | 100% | name | 100 |  |  |  | Li-Toxoplasma, IgM-vasta-aineet | Cerebrospinal fluid |  | Toxoplasma gondii IgM Ab [Presence] in Cerebral spinal fluid |
| 1847 | s-bopeab |  |  | 4312 | 3658 | 100% | name | 100 |  |  | N[619] | S -Bordetella pertussis, vasta-aineet | Serum |  | Bordetella pertussis Ab [Presence] in Serum |
| 1848 | s-bopeaba | iu/ml | iu/ml | 1117 | 1037 | 27% | name+unit+values | 0 | [1.3, 1.8, 2.1, 2.8, 3.5, 4.7, 7.2, 13.3, 23] | AF[0,11.23] AM[0,11.51] | N[263];A[87];H[155] | S -Bordetella pertussis, IgA-vasta-aineet | Serum |  | Bordetella pertussis IgA Ab [Units/volume] in Serum |
| 1849 | s-bopeaba |  |  | 3015 | 2845 | 73% | name+values | 95.72 | [3, 5, 7, 11, 15, 20, 25, 29, 44] | AF[0,12.19] AM[0,11.97] MF[,13.86] MM[0,12] | N[678];A[80];H[39] | S -Bordetella pertussis, IgA-vasta-aineet | Serum |  | Bordetella pertussis IgA Ab [Units/volume] in Serum |
| 1850 | s-bopeabg | iu/ml | iu/ml | 1233 | 1145 | 35% | name+unit+values | 0 | [1.3, 3.6, 6.1, 8.4, 11.3, 16, 27, 51, 91] | AF[0,40] AM[0,40] MF[,40] | N[269];A[101];H[193] | S -Bordetella pertussis, IgG-vasta-aineet | Serum |  | Bordetella pertussis IgG Ab [Units/volume] in Serum |
| 1851 | s-bopeabg | titre | titre | 64 | 58 | 2% | name+unit | 0 |  | AF[0,12862.86] AM[0,12862.86] |  | S -Bordetella pertussis, IgG-vasta-aineet | Serum |  | Bordetella pertussis IgG Ab [Titer] in Serum |
| 1852 | s-borabgjt |  |  | 752 | 635 | 100% | name | 100 |  |  | N[7];A[10] |  | Serum |  | Borrelia burgdorferi IgG Ab [Presence] in Serum by Immunoblot |
| 1853 | s-borabgv | au/ml | au/ml | 321 | 261 | 30% | name+unit+values | 0 | [8, 12, 22, 32, 48, 66, 91, 121, 155] |  | A[180];H[65] |  | Serum |  | Borrelia burgdorferi IgG Ab [Units/volume] in Serum |
| 1854 | s-borabmjt |  |  | 768 | 647 | 100% | name | 100 |  |  | N[7];A[8] |  | Serum |  | Borrelia burgdorferi IgM Ab [Presence] in Serum by Immunoblot |
| 1855 | s-borabmv | au/ml | au/ml | 622 | 514 | 58% | name+unit+values | 0 | [3, 5, 7, 9, 12, 15, 18, 29, 50] |  | A[116];H[52] |  | Serum |  | Borrelia burgdorferi IgM Ab [Units/volume] in Serum |
| 1856 | s-borrab | au/ml | au/ml | 18 | 12 | 0% | name+unit | 0 |  |  |  | S -Borrelia, vasta-aineet | Serum |  | Borrelia burgdorferi Ab [Units/volume] in Serum |
| 1857 | s-borrab |  |  | 43907 | 32560 | 100% | name | 99.92 |  | AF[0,172.25] AM[0,250.91] | N[6536];A[80] | S -Borrelia, vasta-aineet | Serum |  | Borrelia burgdorferi Ab [Presence] in Serum |
| 1858 | s-borrabg | au/ml | au/ml | 2248 | 1780 | 5% | name+unit+values | 0 | [8.4, 12, 15.6, 20.1, 28, 38.4, 58, 89, 140] | AF[0,10] AM[0,10] | N[239];A[126];H[1128] | S -Borrelia, IgG-vasta-aineet | Serum |  | Borrelia burgdorferi IgG Ab [Units/volume] in Serum |
| 1859 | s-borrabg | u/ml | u/ml | 27 | 21 | 0% | name+unit | 0 |  | AF[0,4] | A[18] | S -Borrelia, IgG-vasta-aineet | Serum |  | Borrelia burgdorferi IgG Ab [Units/volume] in Serum |
| 1860 | s-borrabg |  |  | 36893 | 29791 | 88% | name+values | 98.94 | [10, 11, 12, 15, 18, 23, 31, 39, 47] | AF[0,9.81] AM[0,9.69] MF[0,9.22] MM[0,12.67] | N[6936];A[523];H[363] | S -Borrelia, IgG-vasta-aineet | Serum |  | Borrelia burgdorferi IgG Ab [Units/volume] in Serum |
| 1861 | s-borrabm | au/ml | au/ml | 3953 | 3309 | 9% | name+unit+values | 0 | [3.2, 4.6, 6.3, 8.3, 12, 19, 24.6, 36, 57.2] | AF[0,17.99] AM[0,18] MF[0,18] MM[0,18] | N[1308];A[117];H[1310] | S -Borrelia, IgM-vasta-aineet | Serum |  | Borrelia burgdorferi IgM Ab [Units/volume] in Serum |
| 1862 | s-borrabm |  |  | 31812 | 26011 | 76% | name+values | 97.95 | [10, 11, 12, 13, 14, 16, 19, 23, 31] | AF[0,14.81] AM[0,13.33] MF[0,11.09] MM[0,34.52] | N[5461];A[321];H[423] | S -Borrelia, IgM-vasta-aineet | Serum |  | Borrelia burgdorferi IgM Ab [Units/volume] in Serum |
| 1863 | s-borrigg | u/ml | u/ml | 58 | 52 | 72% | name+unit | 0 |  |  | A[8] |  | Serum |  | Borrelia burgdorferi IgG Ab [Units/volume] in Serum |
| 1864 | s-morbab |  |  | 1165 | 1099 | 100% | name | 100 |  |  | N[357] | S -Tuhkarokkovirus, vasta-aineet | Serum |  | Measles virus Ab [Presence] in Serum |
| 1865 | s-morbabg | titre | titre | 300 | 299 | 14% | name+unit+values | 0 | [320, 640, 1280, 1280, 2560, 2560, 5120, 5120, 10240] |  | N[43] | S -Tuhkarokkovirus, IgG-vasta-aineet | Serum |  | Measles virus IgG Ab [Titer] in Serum |
| 1866 | s-morbabg |  |  | 1695 | 1602 | 81% | name | 98.53 |  |  | N[662];A[63] | S -Tuhkarokkovirus, IgG-vasta-aineet | Serum |  | Measles virus IgG Ab [Presence] in Serum |
| 1867 | s-toxoab |  |  | 7714 | 6022 | 100% | name | 100 |  |  | N[1537] | S -Toxoplasma, vasta-aineet | Serum |  | Toxoplasma gondii Ab [Presence] in Serum |
| 1868 | s-toxoaba |  |  | 2120 | 1815 | 100% | name | 100 |  |  | N[1331] | S -Toxoplasma, IgA-vasta-aineet | Serum |  | Toxoplasma gondii IgA Ab [Presence] in Serum |
| 1869 | s-toxoabg | iu/ml | iu/ml | 895 | 791 | 12% | name+unit+values | 0 | [3.6, 5.2, 7.4, 10, 13, 17, 25, 34, 56] |  | N[205];A[115] | S -Toxoplasma, IgG-vasta-aineet | Serum |  | Toxoplasma gondii IgG Ab [Units/volume] in Serum |
| 1870 | s-toxoabg |  |  | 6512 | 5170 | 88% | name+values | 98.71 | [3.1, 4.2, 6, 9.1, 10.5, 13.9, 23, 35.7, 69] | AF[0,1.6] | N[1477];A[53] | S -Toxoplasma, IgG-vasta-aineet | Serum |  | Toxoplasma gondii IgG Ab [Units/volume] in Serum |
| 1871 | s-toxoabm |  |  | 7096 | 5733 | 100% | name | 100 |  |  | N[1523];A[22] | S -Toxoplasma, IgM-vasta-aineet | Serum |  | Toxoplasma gondii IgM Ab [Presence] in Serum |
| 1872 | s-toxoavi |  |  | 2879 | 2448 | 98% | name+values | 96.98 | [0.4, 0.46, 0.53, 0.56, 0.64, 7, 51, 76, 84] |  | N[1385] | S -Toxoplasma, vasta-aineet, aviditeetti | Serum |  | Toxoplasma gondii IgG Ab avidity [Presence] in Serum |

