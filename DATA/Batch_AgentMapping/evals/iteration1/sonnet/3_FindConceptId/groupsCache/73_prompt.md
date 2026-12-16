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
Here is group 73.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3009677 | Dengue virus Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 2,130 |
| 3020961 | Endomysium IgA Ab [Titer] in Serum | LOINC | TRUE | 1 | 1.000 | 14,650 |
| 3032773 | Endomysium IgG Ab [Titer] in Serum | LOINC | TRUE | 1 | 1.000 | 1,640 |
| 3042164 | Endomysium IgG Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 0 |
| 3048929 | Epstein Barr virus Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 72,210 |
| 3021849 | Epstein Barr virus nuclear IgG Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 31,380 |
| 3008105 | Epstein Barr virus capsid IgM Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 867,410 |
| 3015681 | Epstein Barr virus capsid IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 1.000 | 116,540 |
| 3008360 | Epstein Barr virus capsid IgM Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 1.000 | 112,770 |
| 3007080 | Epstein Barr virus nuclear IgG Ab [Units/volume] in Serum | LOINC | TRUE | 1 | 1.000 | 78,420 |
| 36306090 | Helicobacter pylori [Presence] in Tissue by Organism specific culture | LOINC | TRUE |  | 1.000 | 16,300 |
| 3038177 | Helicobacter pylori Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 349,210 |
| 3013139 | Helicobacter pylori Ag [Presence] in Stool | LOINC | TRUE |  | 1.000 | 78,460 |
| 3018195 | Helicobacter pylori IgA Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 1.000 | 90,710 |
| 3004806 | Helicobacter pylori IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 1.000 | 45,800 |
| 3037487 | Legionella pneumophila Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 0 |
| 3030421 | Legionella pneumophila IgG Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 0 |
| 3034702 | Rabies virus Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 1.000 | 0 |
| 3020071 | Venlafaxine [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 1.000 | 1,100 |
| 3045519 | Venlafaxine [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 1.000 | 0 |
| 40769153 | Epstein Barr virus nuclear 1 IgG Ab [Units/volume] in Serum | LOINC | TRUE | 1 | 0.984 | 2,210 |
| 3001409 | Leptospira sp IgM Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.984 | 0 |
| 3003593 | Leptospira sp IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.981 | 0 |
| 3034239 | Legionella pneumophila 1 IgM Ab [Presence] in Serum | LOINC | TRUE |  | 0.980 | 0 |
| 3014720 | Leptospira sp IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.980 | 0 |
| 3015869 | Leptospira sp IgM Ab [Presence] in Serum | LOINC | TRUE |  | 0.979 | 0 |
| 3032743 | Legionella sp IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.978 | 0 |
| 21494567 | Legionella sp IgM Ab [Presence] in Serum | LOINC | TRUE |  | 0.978 | 0 |
| 3034232 | Legionella pneumophila 1 IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.978 | 0 |
| 3006585 | Epstein Barr virus capsid IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.973 | 823,320 |
| 3022706 | Epstein Barr virus capsid IgA Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.972 | 0 |
| 3016284 | Epstein Barr virus nuclear Ab [Units/volume] in Serum | LOINC | TRUE | 1 | 0.971 | 3,180 |
| 3016278 | Endomysium IgA Ab [Presence] in Serum | LOINC | TRUE |  | 0.970 | 434,680 |
| 3006033 | Epstein Barr virus nuclear IgM Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.970 | 1,250 |
| 3012732 | Epstein Barr virus nuclear IgM Ab [Presence] in Serum | LOINC | TRUE |  | 0.969 | 0 |
| 3001820 | Epstein Barr virus nuclear Ab [Presence] in Serum | LOINC | TRUE |  | 0.969 | 645,790 |
| 3003538 | Epstein Barr virus nuclear IgG Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[iU]/L | 0.968 | 250,540 |
| 1617047 | Legionella pneumophila IgM Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.968 | 0 |
| 3007844 | Epstein Barr virus capsid IgM Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 1 | 0.966 | 324,400 |
| 3018143 | Epstein Barr virus capsid IgG Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.965 | 332,130 |
| 3039545 | Legionella pneumophila 1 Ab [Presence] in Serum | LOINC | TRUE |  | 0.963 | 0 |
| 3005572 | Legionella non-pneumophila Ab [Presence] in Serum | LOINC | TRUE |  | 0.961 | 0 |
| 3029795 | Epstein Barr virus capsid Ab [Presence] in Serum | LOINC | TRUE |  | 0.959 | 0 |
| 3017612 | Epstein Barr virus nuclear IgG Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.958 | 33,440 |
| 3005413 | Rabies virus Ab [Units/volume] in Specimen | LOINC | TRUE | 10*3.[arb'U]/L | 0.956 | 0 |
| 3039041 | Endomysium IgG Ab [Titer] in Serum by Immunofluorescence | LOINC | TRUE | 1 | 0.956 | 0 |
| 3027696 | Helicobacter pylori Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.955 | 0 |
| 3003250 | Legionella pneumophila atypical IgM Ab [Presence] in Serum | LOINC | TRUE |  | 0.955 | 0 |
| 3041463 | Helicobacter pylori IgM Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.955 | 0 |
| 40761127 | Rabies virus IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.955 | 0 |
| 3043060 | Rabies virus Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.955 | 0 |
| 3038846 | Helicobacter pylori IgA Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.955 | 0 |
| 3019209 | Epstein Barr virus capsid IgM Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.954 | 29,500 |
| 3016410 | Helicobacter pylori IgA Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 1 | 0.953 | 68,040 |
| 3013058 | Helicobacter pylori IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.952 | 135,490 |
| 3019583 | Endomysium IgA Ab [Titer] in Serum by Immunofluorescence | LOINC | TRUE | 1 | 0.952 | 25,270 |
| 42528615 | Etanercept [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | mg/L | 0.951 | 0 |
| 3023403 | Dengue virus Ab [Presence] in Specimen | LOINC | TRUE |  | 0.951 | 0 |
| 3011229 | Endomysium Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.950 | 5,300 |
| 3016776 | Epstein Barr virus nuclear IgG Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.948 | 0 |
| 3017494 | Dengue virus 1 Ab [Presence] in Serum | LOINC | TRUE |  | 0.948 | 0 |
| 1091389 | Endomysium IgG Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.948 | 0 |
| 3018343 | Dengue virus 2 Ab [Presence] in Serum | LOINC | TRUE |  | 0.948 | 0 |
| 3040958 | Leptospira sp IgM Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.948 | 0 |
| 3006410 | Parvovirus B19 IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.947 | 2,410 |
| 3040368 | Epstein Barr virus nuclear IgG Ab [Units/volume] in Serum by Immunofluorescence | LOINC | TRUE | 10*3.[arb'U]/L | 0.947 | 0 |
| 3040400 | Epstein Barr virus capsid IgM Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.946 | 2,200 |
| 3005593 | Pancreatic islet cell Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.946 | 18,100 |
| 3008321 | Parvovirus B19 IgM Ab [Presence] in Serum | LOINC | TRUE |  | 0.946 | 5,800 |
| 3027491 | Helicobacter pylori IgG Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 1 | 0.946 | 385,060 |
| 3022717 | Dengue virus IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.946 | 0 |
| 3017895 | Helicobacter pylori Ab [Units/volume] in Serum | LOINC | TRUE | 1 | 0.945 | 29,460 |
| 40759634 | Legionella pneumophila IgG Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.944 | 0 |
| 3009031 | Leptospira sp IgM Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.944 | 0 |
| 3007894 | Helicobacter pylori IgM Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.944 | 166,590 |
| 3004679 | Leptospira sp IgG Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.943 | 0 |
| 3045274 | Streptococcus pneumoniae IgG Ab [Mass/volume] in Serum | LOINC | TRUE | ug/L | 0.943 | 0 |
| 3022222 | Epstein Barr virus Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.943 | 8,020 |
| 3050794 | Legionella sp Ab [Presence] in Serum | LOINC | TRUE |  | 0.942 | 1,220 |
| 3027721 | Dengue virus IgM Ab [Presence] in Serum | LOINC | TRUE |  | 0.942 | 0 |
| 3036761 | Dengue virus Ag [Presence] in Serum | LOINC | TRUE |  | 0.941 | 0 |
| 3042408 | Leptospira sp IgG Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.941 | 0 |
| 3018886 | Dengue virus 3 Ab [Presence] in Serum | LOINC | TRUE |  | 0.940 | 0 |
| 3000013 | Legionella pneumophila atypical Ab [Presence] in Serum | LOINC | TRUE |  | 0.938 | 0 |
| 3016100 | Helicobacter pylori Ag [Presence] in Stool by Immunoassay | LOINC | TRUE |  | 0.938 | 263,890 |
| 3014854 | Endomysium Ab [Presence] in Serum | LOINC | TRUE |  | 0.937 | 5,780 |
| 3009698 | Epstein Barr virus capsid IgM Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.935 | 4,120 |
| 40765581 | Venlafaxine+O-desmethylvenlafaxine [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.935 | 0 |
| 3027352 | Epstein Barr virus nuclear IgM Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.934 | 0 |
| 3044713 | Legionella pneumophila 1+3+4+5+6+8 IgM Ab [Presence] in Serum | LOINC | TRUE |  | 0.934 | 0 |
| 3006627 | Epstein Barr virus early IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.933 | 178,240 |
| 3052891 | Venlafaxine+O-desmethylvenlafaxine [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.933 | 0 |
| 3019231 | Epstein Barr virus capsid IgG Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.931 | 32,010 |
| 3036456 | Epstein Barr virus capsid IgG Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.931 | 94,500 |
| 3033242 | Legionella pneumophila 1+2+3+4+5+6 IgM Ab [Presence] in Serum | LOINC | TRUE |  | 0.930 | 3,290 |
| 3014193 | Dengue virus 4 Ab [Presence] in Serum | LOINC | TRUE |  | 0.929 | 0 |
| 3002861 | Epstein Barr virus early IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.929 | 47,160 |
| 3046839 | Endomysium IgA Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.927 | 8,420 |
| 3022474 | Helicobacter pylori IgA Ab [Presence] in Serum | LOINC | TRUE |  | 0.927 | 9,400 |
| 3038554 | Epstein Barr virus capsid IgG Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.926 | 9,520 |
| 3050440 | Epstein Barr virus Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.926 | 0 |
| 3007533 | Epstein Barr virus nuclear Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.926 | 1,040 |
| 40760072 | Leptospira interrogans IgM Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.925 | 0 |
| 3046293 | Islet cell 512 Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.924 | 1,490 |
| 3008834 | Endomysium IgA Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.922 | 16,090 |
| 3023426 | Legionella longbeachae 2 IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.922 | 0 |
| 21492861 | Helicobacter pylori Ag [Presence] in Stool by Rapid immunoassay | LOINC | TRUE |  | 0.921 | 1,420 |
| 3019338 | Dengue virus 1 Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.919 | 0 |
| 645401 | Endomysium IgG Ab [Measurement] in Serum | LOINC | FALSE |  | 0.919 | 0 |
| 3033477 | Epstein Barr virus early Ab [Presence] in Serum | LOINC | TRUE |  | 0.918 | 353,770 |
| 3011945 | Helicobacter pylori IgM Ab [Presence] in Serum | LOINC | TRUE |  | 0.918 | 4,720 |
| 42528614 | Etanercept Ab [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | ug/L | 0.917 | 0 |
| 3023388 | Rabies virus Ab [Units/volume] in Tissue | LOINC | TRUE | 10*3.[arb'U]/L | 0.917 | 0 |
| 3022758 | Parvovirus B19 IgG Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.916 | 4,520 |
| 648182 | Rabies virus Ab [Measurement] in Serum | LOINC | FALSE |  | 0.916 | 0 |
| 40763392 | Venlafaxine [Moles/volume] in Specimen | LOINC | TRUE | nmol/L | 0.916 | 0 |
| 40763265 | Venlafaxine [Mass/volume] in Blood | LOINC | TRUE | ug/L | 0.915 | 0 |
| 3005257 | Leptospira sp Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.915 | 0 |
| 646932 | Endomysium IgA Ab [Measurement] in Serum | LOINC | FALSE |  | 0.915 | 0 |
| 3043961 | Parvovirus B19 IgM Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.915 | 4,510 |
| 3040735 | Parvovirus B19 IgG Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.913 | 0 |
| 3042689 | Endomysium IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.911 | 1,660 |
| 3021457 | Helicobacter pylori Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.910 | 27,120 |
| 3010921 | Helicobacter pylori IgM Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 1 | 0.909 | 16,270 |
| 3036814 | Helicobacter pylori [Presence] in Specimen by Organism specific culture | LOINC | TRUE |  | 0.909 | 22,400 |
| 3001770 | Rabies virus Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.908 | 0 |
| 3030009 | Streptococcus pneumoniae capsular polysaccharide IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.908 | 0 |
| 3016759 | Leptospira sp Ab [Presence] in Serum | LOINC | TRUE |  | 0.908 | 5,170 |
| 3010131 | Rabies virus Ab [Units/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*3.[arb'U]/L | 0.905 | 0 |
| 3038866 | Parvovirus B19 IgM Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.903 | 0 |
| 3017915 | Endomysium Ab [Titer] in Serum by Immunofluorescence | LOINC | TRUE | 1 | 0.902 | 12,760 |
| 646872 | Helicobacter pylori IgA Ab [Measurement] in Serum | LOINC | FALSE |  | 0.901 | 0 |
| 645582 | Endomysium IgM Ab [Units/volume] in Serum | LOINC | FALSE |  | 0.900 | 0 |
| 3026193 | Helicobacter pylori Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.900 | 4,800 |
| 3000124 | Streptococcus pneumoniae Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.897 | 0 |
| 649355 | Helicobacter pylori IgG Ab [Measurement] in Serum | LOINC | FALSE |  | 0.895 | 0 |
| 649462 | Venlafaxine [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.895 | 0 |
| 3012379 | Pseudorabies virus Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.894 | 0 |
| 3016693 | Leptospira interrogans Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.893 | 0 |
| 3014661 | Parvovirus B19 IgM Ab [Presence] in Serum by Immunoblot | LOINC | TRUE |  | 0.893 | 0 |
| 40763266 | Venlafaxine [Mass/volume] in Body fluid | LOINC | TRUE | ug/L | 0.893 | 0 |
| 3043253 | Streptococcus pneumoniae IgG Ab [Mass/volume] in Serum by Immunoassay | LOINC | TRUE | mg/L | 0.893 | 0 |
| 37170470 | Venlafaxine mass concentration in serum | SNOMED | TRUE |  | 0.891 | 0 |
| 40763037 | Venlafaxine [Moles/volume] in Urine | LOINC | TRUE | nmol/L | 0.891 | 0 |
| 3018680 | Endomysium Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.891 | 0 |
| 42869324 | Rabies virus Ab [Units/volume] in Cerebral spinal fluid by Immunoassay | LOINC | TRUE | 1 | 0.890 | 0 |
| 3009519 | Leptospira interrogans Ab [Presence] in Serum | LOINC | TRUE |  | 0.889 | 0 |
| 3002039 | Venlafaxine [Mass/volume] in Urine | LOINC | TRUE | ug/L | 0.889 | 11,480 |
| 3009550 | Parvovirus B19 IgG Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.889 | 0 |
| 3023593 | Bordetella pertussis Ab [Presence] in Serum | LOINC | TRUE |  | 0.887 | 0 |
| 3034493 | Leptospira sp IgM Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.886 | 0 |
| 37158668 | Presence of Helicobacter pylori in stool | SNOMED | TRUE |  | 0.884 | 0 |
| 3033647 | Leptospira sp IgG Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.884 | 0 |
| 3047331 | Helicobacter pylori [Presence] in Gastric fluid by Organism specific culture | LOINC | TRUE |  | 0.883 | 0 |
| 3007221 | Parvovirus B19 Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.882 | 0 |
| 3002498 | Leptospira sp IgM Ab [Units/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*3.[arb'U]/L | 0.882 | 0 |
| 36203504 | Bordetella pertussis.pertussis toxin IgG Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.882 | 0 |
| 646253 | Leptospira sp IgM Ab [Measurement] in Serum | LOINC | FALSE |  | 0.880 | 0 |
| 43055512 | Venlafaxine+O-desmethylvenlafaxine [Mass/volume] in Serum or Plasma --trough | LOINC | TRUE | mg/L | 0.879 | 0 |
| 648272 | Helicobacter pylori Ag [Measurement] in Stool | LOINC | FALSE |  | 0.879 | 0 |
| 3005425 | Helicobacter pylori Ab [Units/volume] in Serum by Immunofluorescence | LOINC | TRUE | 10*3.[arb'U]/L | 0.879 | 0 |
| 648262 | Leptospira sp IgG Ab [Measurement] in Serum | LOINC | FALSE |  | 0.879 | 0 |
| 3048480 | O-desmethylvenlafaxine [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.877 | 0 |
| 3051620 | Helicobacter pylori IgM Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.877 | 12,350 |
| 3016155 | Leptospira sp IgM Ab [Units/volume] in Cerebral spinal fluid by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.875 | 0 |
| 40759806 | Pancreatic islet cell IgG Ab [Titer] in Serum by Immunofluorescence | LOINC | TRUE | 1 | 0.875 | 2,620 |
| 3018870 | Pancreatic islet cell Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.874 | 35,930 |
| 645126 | Helicobacter pylori Ab [Measurement] in Serum | LOINC | FALSE |  | 0.874 | 0 |
| 3026353 | Helicobacter pylori Ab [Titer] in Serum by Latex agglutination | LOINC | TRUE | 1 | 0.874 | 0 |
| 3015064 | Parvovirus B19 IgM Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.874 | 0 |
| 3008616 | Leptospira sp Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.872 | 0 |
| 3029920 | Streptococcus pneumoniae capsular polysaccharide IgG2 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.870 | 0 |
| 40763578 | Helicobacter pylori IgG Ab [Presence] in Serum by Immunoblot | LOINC | TRUE |  | 0.869 | 0 |
| 3000954 | Leptospira sp IgG Ab [Units/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*3.[arb'U]/L | 0.869 | 0 |
| 36304847 | Helicobacter pylori [Presence] in Stool by Organism specific culture | LOINC | TRUE |  | 0.869 | 0 |
| 3022344 | Streptococcus pneumoniae IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.869 | 0 |
| 3029357 | Streptococcus pneumoniae capsular polysaccharide IgG Ab [Mass/volume] in Serum by Immunoassay | LOINC | TRUE | mg/L | 0.868 | 0 |
| 649289 | Pancreatic islet cell Ab [Measurement] in Serum | LOINC | FALSE |  | 0.868 | 0 |
| 3046518 | Leptospira interrogans IgG Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.868 | 0 |
| 3023871 | Helicobacter pylori IgG Ab [Presence] in Serum or Plasma by Immunoassay | LOINC | TRUE |  | 0.867 | 105,650 |
| 3030880 | Pancreatic islet cell Ab [Moles/volume] in Serum | LOINC | TRUE | nmol/L | 0.867 | 76,900 |
| 3007870 | Leptospira sp IgG Ab [Units/volume] in Cerebral spinal fluid by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.863 | 0 |
| 3007732 | Bordetella pertussis IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.856 | 2,640 |
| 648416 | Islet cell 512 Ab [Measurement] in Serum | LOINC | FALSE |  | 0.854 | 0 |
| 21494711 | Islet cell 512 Ab [Moles/volume] in Serum | LOINC | TRUE | nmol/L | 0.854 | 2,420 |
| 3016273 | Islet cell 512 Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.853 | 14,660 |
| 3019628 | Pancreatic islet cell Ab [Presence] in Serum | LOINC | TRUE |  | 0.852 | 4,670 |
| 648685 | Streptococcus pneumoniae IgG Ab [Measurement] in Serum | LOINC | FALSE |  | 0.851 | 0 |
| 40763038 | Venlafaxine [Moles/volume] in Gastric fluid | LOINC | TRUE | nmol/L | 0.851 | 0 |
| 3008309 | Venlafaxine [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.849 | 0 |
| 37170117 | BP180 (bullous pemphigoid 180 kiloDalton) antibody arbitrary concentration in serum | SNOMED | TRUE |  | 0.848 | 0 |
| 3015099 | Bordetella pertussis IgA Ab [Presence] in Serum | LOINC | TRUE |  | 0.846 | 0 |
| 3045434 | Bordetella pertussis.pertussis toxin IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.845 | 0 |
| 3030716 | Streptococcus pneumoniae capsular polysaccharide IgG2 Ab [Mass/volume] in Serum by Immunoassay | LOINC | TRUE | mg/L | 0.845 | 0 |
| 645929 | Helicobacter pylori IgM Ab [Measurement] in Serum | LOINC | FALSE |  | 0.845 | 0 |
| 3025151 | Streptococcus pneumoniae IgM Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.842 | 0 |
| 3018553 | Bordetella parapertussis Ab [Presence] in Serum | LOINC | TRUE |  | 0.842 | 0 |
| 21490708 | Bordetella pertussis.pertussis toxin IgG Ab [Presence] in Serum by Line blot | LOINC | TRUE |  | 0.842 | 0 |
| 3046486 | Bordetella pertussis Yamaguchi Ab [Presence] in Serum | LOINC | TRUE |  | 0.839 | 0 |
| 646807 | Bordetella pertussis.pertussis toxin IgG Ab [Measurement] in Serum | LOINC | FALSE |  | 0.837 | 0 |
| 44816663 | Bordetella pertussis.pertussis toxin IgA Ab [Presence] in Serum by Line blot | LOINC | TRUE |  | 0.836 | 0 |
| 1175949 | Helicobacter pylori DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.835 | 0 |
| 44786774 | Adalimumab [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.823 | 10,020 |
| 3042299 | inFLIXimab [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.815 | 14,130 |
| 3050930 | Basement membrane zone BP180 IgG Ab [Units/volume] in Serum or Plasma | LOINC | TRUE | [arb'U] | 0.810 | 1,190 |
| 1246418 | Detection of Helicobacter pylori antigen in stool | SNOMED | TRUE |  | 0.809 | 0 |
| 3026480 | Teichoate Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.807 | 0 |
| 3036055 | Teichoate Ab [Presence] in Serum | LOINC | TRUE |  | 0.802 | 0 |
| 1175178 | Eculizumab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.798 | 0 |
| 3045090 | Basement membrane zone BP180 Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.797 | 0 |
| 37172611 | BP230 (bullous pemphigoid 230 kiloDalton) antibody arbitrary concentration in serum | SNOMED | TRUE |  | 0.796 | 0 |
| 3011878 | Mycoplasma sp+Ureaplasma sp [Presence] in Tissue by Organism specific culture | LOINC | TRUE |  | 0.794 | 0 |
| 3018182 | Toxoplasma gondii [Presence] in Tissue by Organism specific culture | LOINC | TRUE |  | 0.793 | 0 |
| 36031836 | Tocilizumab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.793 | 0 |
| 3018239 | Cytomegalovirus [Presence] in Tissue by Organism specific culture | LOINC | TRUE |  | 0.792 | 0 |
| 46284869 | Serum BP180 (bullous pemphigoid 180 kiloDalton) antibody measurement | SNOMED | TRUE |  | 0.792 | 0 |
| 3039495 | Lysozyme Ab [Presence] in Serum | LOINC | TRUE |  | 0.791 | 0 |
| 3015729 | Leptospira sp [Presence] in Tissue by Organism specific culture | LOINC | TRUE |  | 0.786 | 0 |
| 21491451 | Anakinra [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.786 | 0 |
| 36303365 | Adalimumab [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | mg/L | 0.785 | 0 |
| 1091897 | Risankizumab [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.784 | 0 |
| 44786773 | Adalimumab Ab [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.784 | 7,420 |
| 3020811 | Streptococcus sp Ab [Presence] in Serum | LOINC | TRUE |  | 0.783 | 2,240 |
| 3046725 | Actinomyces sp Ab [Presence] in Serum | LOINC | TRUE |  | 0.782 | 0 |
| 40760848 | Basement membrane zone BP180 Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.782 | 2,930 |
| 3010312 | Streptococcus sp Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.780 | 2,692,210 |
| 3032502 | Helicobacter pylori Ag [Presence] in Tissue by Immune stain | LOINC | TRUE |  | 0.779 | 1,880 |
| 40484957 | Helicobacter pylori isolated in gastric fluid by organism specific culture | SNOMED | TRUE |  | 0.779 | 0 |
| 3009684 | Actinomyces sp Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.772 | 0 |
| 3007370 | Saccharopolyspora rectivirgula Ab [Presence] in Serum | LOINC | TRUE |  | 0.769 | 8,120 |
| 37155263 | Pemphigoid antibody arbitrary concentration in serum | SNOMED | TRUE |  | 0.766 | 0 |
| 3038625 | Basement membrane zone BP230 IgG Ab [Units/volume] in Serum or Plasma | LOINC | TRUE | [arb'U] | 0.753 | 1,220 |
| 46284868 | Serum BP230 (bullous pemphigoid 230 kiloDalton) antibody measurement | SNOMED | TRUE |  | 0.751 | 0 |
| 3012650 | Thermoactinomyces candidus Ab [Presence] in Serum | LOINC | TRUE |  | 0.750 | 14,050 |
| 40757291 | Ki Ab [Presence] in Serum | LOINC | TRUE |  | 0.749 | 0 |
| 649103 | Teichoate Ab [Measurement] in Serum | LOINC | FALSE |  | 0.747 | 0 |
| 3051055 | Staphylolysin Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.746 | 0 |
| 3008752 | Teichoate Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.746 | 0 |
| 3004861 | Intercellular substance Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.746 | 1,130 |
| 3037225 | Intercellular substance Ab [Presence] in Serum | LOINC | TRUE |  | 0.744 | 13,030 |
| 3028394 | Thermoactinomyces vulgaris Ab [Presence] in Serum | LOINC | TRUE |  | 0.744 | 5,720 |
| 3031458 | I Ab [Titer] in Serum or Plasma | LOINC | TRUE | 1 | 0.742 | 0 |
| 3027814 | Streptococcus pyogenes enzyme Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.742 | 1,260 |
| 3001307 | Neutrophil Ab [Presence] in Serum | LOINC | TRUE |  | 0.741 | 7,470 |
| 3051255 | Basement membrane zone BP230 IgG Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | [arb'U] | 0.740 | 2,660 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2005 | f-hepy-ag |  |  | 25 | 22 | 100% | name | 100 |  |  |  |  | Feces | Antigen | Helicobacter pylori Ag [Presence] in Stool |
| 2006 | f-hepyag |  |  | 42181 | 33717 | 100% | name | 100 |  |  | N[7629];A[1857] | F -Helicobacter pylori, antigeeni | Feces |  | Helicobacter pylori Ag [Presence] in Stool |
| 2007 | s-dengab |  |  | 249 | 220 | 100% | name | 100 |  |  | N[10] | S -Denguevirus, vasta-aineet | Serum |  | Dengue virus Ab [Presence] in Serum |
| 2008 | s-ebvab |  |  | 14833 | 11324 | 100% | name | 100 |  |  | N[2912] | S -Epstein-Barrin virus, vasta-aineet | Serum |  | Epstein Barr virus Ab [Presence] in Serum |
| 2009 | s-ebvabg | u/ml | u/ml | 7912 | 6548 | 54% | name+unit+values | 0 | [66, 100, 130, 152, 180, 210, 280, 387, 565] | AF[0,20] AM[0,20] | N[1696];A[582];H[295] | S -Epstein-Barrin virus, IgG-vasta-aineet | Serum |  | Epstein Barr virus capsid IgG Ab [Units/volume] in Serum |
| 2010 | s-ebvabg |  |  | 5864 | 4503 | 40% | name+values | 92.85 | [45, 65, 84, 100, 140, 171, 249, 330, 460] | AF[0,20] AM[0,20] | N[1194];A[480];H[91] | S -Epstein-Barrin virus, IgG-vasta-aineet | Serum |  | Epstein Barr virus capsid IgG Ab [Units/volume] in Serum |
| 2011 | s-ebvabm | u/ml | u/ml | 201 | 184 | 1% | name+unit+values | 0.5 | [13.4, 16, 19.5, 23, 26, 31.6, 40, 55, 114] | AF[,20] AM[,20] | N[23];A[74];H[54] | S -Epstein-Barrin virus, IgM-vasta-aineet | Serum |  | Epstein Barr virus capsid IgM Ab [Units/volume] in Serum |
| 2012 | s-ebvabm |  |  | 14577 | 11232 | 99% | name | 99.65 |  | AF[0,20] | N[3007];A[177] | S -Epstein-Barrin virus, IgM-vasta-aineet | Serum |  | Epstein Barr virus capsid IgM Ab [Presence] in Serum |
| 2013 | s-ebvnabg | u/ml | u/ml | 291 | 263 | 63% | name+unit+values | 2.06 | [24.7, 58, 107, 150, 189, 254, 340, 397, 490] | AF[,5] AM[,5] | A[11];H[75] | S -Eppstein-Barrin virus, tuma-antigeeni, IgG-vasta-aineet | Serum |  | Epstein Barr virus nuclear IgG Ab [Units/volume] in Serum |
| 2014 | s-ebvnabg |  |  | 170 | 164 | 37% | name | 100 |  |  | N[15];H[8] | S -Eppstein-Barrin virus, tuma-antigeeni, IgG-vasta-aineet | Serum |  | Epstein Barr virus nuclear IgG Ab [Presence] in Serum |
| 2015 | s-emaba | titre | titre | 1044 | 832 | 4% | name+unit+values | 8.62 | [10, 10, 20, 40, 50, 80, 160, 200, 640] | AF[0,7.51] AM[0,7.4] MF[,5] | N[35];A[422];H[234] | S -Endomysium, IgA-vasta-aineet | Serum |  | Endomysium IgA Ab [Titer] in Serum |
| 2016 | s-emaba |  |  | 26851 | 23953 | 96% | name+values | 99.42 | [10, 10, 40, 40, 50, 160, 160, 250, 640] | AF[0,6.41] AM[0,6.48] MF[0,5.25] MM[0,5.49] | N[4322];A[108];H[24] | S -Endomysium, IgA-vasta-aineet | Serum |  | Endomysium IgA Ab [Titer] in Serum |
| 2017 | s-emabg | titre | titre | 20 | 18 | 0% | name+unit | 30 |  |  |  | S -Endomysium, IgG-vasta-aineet | Serum |  | Endomysium IgG Ab [Titer] in Serum |
| 2018 | s-emabg |  |  | 4771 | 4313 | 100% | name | 100 |  | AF[0,5.88] AM[0,5.96] MF[0,5] MM[0,5] | N[1286];A[8] | S -Endomysium, IgG-vasta-aineet | Serum |  | Endomysium IgG Ab [Presence] in Serum |
| 2019 | s-etane | mg/l | mg/l | 274 | 210 | 84% | name+unit+values | 2.55 | [0.6, 1, 1.2, 1.4, 1.6, 1.9, 2.1, 2.4, 3.2] |  | N[30];A[46] | S -Etanersepti | Serum |  | Etanercept [Mass/volume] in Serum or Plasma |
| 2020 | s-etane |  |  | 54 | 47 | 16% | name | 42.59 |  |  | A[19] | S -Etanersepti | Serum |  | Etanercept [Mass/volume] in Serum or Plasma |
| 2021 | s-evirab |  |  | 156 | 150 | 100% | name | 100 |  |  |  |  | Serum |  | Rabies virus Ab [Units/volume] in Serum |
| 2022 | s-hepyab |  |  | 9938 | 8292 | 100% | name | 100 |  |  | N[1485] | S -Helicobacter pylori, vasta-aineet | Serum |  | Helicobacter pylori Ab [Presence] in Serum |
| 2023 | s-hepyaba | u/ml | u/ml | 4518 | 4265 | 43% | name+unit+values | 0 | [0.1, 3.6, 10, 10.5, 11, 12, 13.7, 18, 33.8] | AF[0,17.41] AM[0,16.89] | N[1141];A[437];H[686] | S -Helicobacter pylori, IgA-vasta-aineet | Serum |  | Helicobacter pylori IgA Ab [Units/volume] in Serum |
| 2024 | s-hepyaba |  |  | 5906 | 5590 | 56% | name+values | 91.23 | [10.1, 11, 12, 13.4, 16.6, 22, 30, 47, 72] | AF[0,10.8] AM[0,10.1] | N[520];A[214];H[250] | S -Helicobacter pylori, IgA-vasta-aineet | Serum |  | Helicobacter pylori IgA Ab [Units/volume] in Serum |
| 2025 | s-hepyabg | titre | titre | 62 | 58 | 0% | name+unit | 0 |  |  |  | S -Helicobacter pylori, IgG-vasta-aineet | Serum |  | Helicobacter pylori IgG Ab [Titer] in Serum |
| 2026 | s-hepyabg | u/ml | u/ml | 5761 | 5297 | 26% | name+unit+values | 0 | [0.1, 0.1, 0.7, 10, 11, 12.4, 17.6, 56, 168] | AF[0,24.12] AM[0,24.17] | N[1191];A[1435];H[861] | S -Helicobacter pylori, IgG-vasta-aineet | Serum |  | Helicobacter pylori IgG Ab [Units/volume] in Serum |
| 2027 | s-hepyabg |  |  | 14646 | 13591 | 67% | name | 100 |  | AF[0,16.28] AM[0,14.4] MF[0,43.38] | N[3456];A[134];H[45] | S -Helicobacter pylori, IgG-vasta-aineet | Serum |  | Helicobacter pylori IgG Ab [Units/volume] in Serum |
| 2028 | s-langab | titre | titre | 71 | 67 | 10% | name+unit+values | 4.23 | [10, 10, 100, 100, 100, 100, 100, 100, 100] |  | A[42];H[7] | S -Langerhansin saareke, vasta-aineet | Serum |  | Islet cell Ab [Titer] in Serum |
| 2029 | s-legiab |  |  | 471 | 419 | 100% | name | 100 |  |  | N[75] | S -Legionella, vasta-aineet | Serum |  | Legionella pneumophila Ab [Presence] in Serum |
| 2030 | s-legiabg |  |  | 376 | 340 | 97% | name | 100 |  |  | N[72] | S -Legionella, IgG-vasta-aineet | Serum |  | Legionella pneumophila IgG Ab [Presence] in Serum |
| 2031 | s-legiabm |  |  | 386 | 350 | 100% | name | 96.11 |  |  | N[67] | S -Legionella, IgM-vasta-aineet | Serum |  | Legionella pneumophila IgM Ab [Presence] in Serum |
| 2032 | s-leptabg | u/ml | u/ml | 30 | 22 | 40% | name+unit | 3.33 |  |  |  | S -Leptospira, IgG-vasta-aineet | Serum |  | Leptospira IgG Ab [Units/volume] in Serum |
| 2033 | s-leptabg |  |  | 45 | 38 | 60% | name | 100 |  |  |  | S -Leptospira, IgG-vasta-aineet | Serum |  | Leptospira IgG Ab [Presence] in Serum |
| 2034 | s-leptabm | u/ml | u/ml | 36 | 28 | 48% | name+unit | 0 |  |  | A[12] | S -Leptospira, IgM-vasta-aineet | Serum |  | Leptospira IgM Ab [Units/volume] in Serum |
| 2035 | s-leptabm |  |  | 39 | 33 | 52% | name | 100 |  |  |  | S -Leptospira, IgM-vasta-aineet | Serum |  | Leptospira IgM Ab [Presence] in Serum |
| 2036 | s-pavaabe |  |  | 16 | 14 | 100% | name | 100 |  |  |  |  | Serum |  | Parvovirus B19 Ab [Presence] in Serum |
| 2037 | s-pebrabe |  |  | 16 | 14 | 100% | name | 100 |  |  |  |  | Serum |  | Pertussis toxin Ab [Presence] in Serum |
| 2038 | s-pemfiab | u/ml | u/ml | 1342 | 590 | 25% | name+unit+values | 0 | [9, 11, 14, 17, 21, 28, 37, 50, 77] | AF[0,9.02] AM[0,9] | N[14];A[892];H[296] | S -Pemfigoidi, BP180-antigeeni, vasta-aineet | Serum |  | Bullous pemphigoid 180 Ab [Units/volume] in Serum |
| 2039 | s-pemfiab |  |  | 3781 | 2988 | 71% | name | 98.94 |  | AF[0,9.06] AM[,9.1] | N[1095];A[83];H[28] | S -Pemfigoidi, BP180-antigeeni, vasta-aineet | Serum |  | Bullous pemphigoid 180 Ab [Units/volume] in Serum |
| 2040 | s-pespabg | mg/l | mg/l | 6 | 6 | 100% | name+unit | 0 |  |  |  |  | Serum |  | Pneumococcus IgG Ab [Mass/volume] in Serum |
| 2041 | s-teikab | titre | titre | 14 | 14 | 3% | name+unit | 0 |  |  |  | S -Teikkohappo, vasta-aineet | Serum |  | Teichoic acid Ab [Titer] in Serum |
| 2042 | s-teikab |  |  | 418 | 390 | 97% | name | 100 |  | AF[,2] AM[,2] | N[85] | S -Teikkohappo, vasta-aineet | Serum |  | Teichoic acid Ab [Presence] in Serum |
| 2043 | s-venlaf | nmol/l | nmol/l | 430 | 270 | 66% | name+unit+values | 0.93 | [94, 144, 204.8, 264, 340.6, 426, 610, 859, 1230] |  | N[211] | S -Venlafaksiini | Serum |  | Venlafaxine [Moles/volume] in Serum or Plasma |
| 2044 | s-venlaf | ug/l | ug/l | 12 | 12 | 2% | name+unit | 0 |  |  |  | S -Venlafaksiini | Serum |  | Venlafaxine [Mass/volume] in Serum or Plasma |
| 2045 | ts-hepyvi |  |  | 1910 | 1811 | 100% | name | 100 |  |  | N[345];A[238] | Ts-Helicobacter pylori, viljely | Tissue |  | Helicobacter pylori [Presence] in Tissue by Organism specific culture |

