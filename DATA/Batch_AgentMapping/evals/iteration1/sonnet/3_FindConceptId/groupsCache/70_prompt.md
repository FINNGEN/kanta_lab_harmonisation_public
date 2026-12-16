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
Here is group 70.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3016080 | Myeloperoxidase Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 10,370 |
| 3023428 | Smith extractable nuclear Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 117,310 |
| 3008051 | Streptococcus pyogenes Ag [Presence] in Specimen | LOINC | TRUE |  | 1.000 | 33,370 |
| 3008914 | Sjogrens syndrome-B extractable nuclear Ab [Presence] in Serum | LOINC | TRUE |  | 0.997 | 138,580 |
| 3027450 | Sjogrens syndrome-B extractable nuclear Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.996 | 656,440 |
| 3023939 | Sjogrens syndrome-A extractable nuclear Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.993 | 622,390 |
| 3015154 | Sjogrens syndrome-A extractable nuclear Ab [Presence] in Serum | LOINC | TRUE |  | 0.992 | 166,710 |
| 3001079 | Blood group antibody screen [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.980 | 2,520,530 |
| 3041423 | Sjogrens syndrome-A extractable nuclear 60kD Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.975 | 20,970 |
| 3041067 | Sjogrens syndrome-A extractable nuclear 52kD Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.973 | 24,930 |
| 3022594 | Sjogrens syndrome-B extractable nuclear IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.973 | 20,770 |
| 3039348 | Sjogrens syndrome-A extractable nuclear 52kD Ab [Presence] in Serum | LOINC | TRUE |  | 0.972 | 1,380 |
| 3021871 | Sjogrens syndrome-A extractable nuclear IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.971 | 20,970 |
| 3001775 | Smith extractable nuclear Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.969 | 1,116,270 |
| 3030352 | Sjogrens syndrome-B extractable nuclear IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.968 | 64,320 |
| 3043998 | Sjogrens syndrome-A extractable nuclear IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.967 | 83,370 |
| 3043359 | Sjogrens syndrome-B extractable nuclear Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.967 | 264,390 |
| 3040499 | Sjogrens syndrome-A extractable nuclear 60kD Ab [Presence] in Serum | LOINC | TRUE |  | 0.967 | 9,190 |
| 3045440 | Sjogrens syndrome-A extractable nuclear Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.966 | 267,710 |
| 40759849 | Smith extractable nuclear Ab [Presence] in Serum by Immunoblot | LOINC | TRUE |  | 0.963 | 0 |
| 1091134 | Sjogrens syndrome-A extractable nuclear 52kD IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.960 | 0 |
| 3019633 | Sjogrens syndrome-A extractable nuclear Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.959 | 1,523,910 |
| 3005307 | Sjogrens syndrome-B extractable nuclear Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.958 | 1,454,760 |
| 3023452 | Smith extractable nuclear Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.958 | 0 |
| 3000925 | Sjogrens syndrome-B extractable nuclear Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.955 | 4,490 |
| 40759844 | Sjogrens syndrome-B extractable nuclear Ab [Presence] in Serum by Immunoblot | LOINC | TRUE |  | 0.954 | 0 |
| 3019371 | Sjogrens syndrome-A extractable nuclear Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.954 | 2,570 |
| 3022252 | Sjogrens syndrome-A extractable nuclear Ab [Units/volume] in Serum by Immunofluorescence | LOINC | TRUE | 10*3.[arb'U]/L | 0.953 | 0 |
| 3028313 | Sjogrens syndrome-A extractable nuclear Ab+Sjogrens syndrome-B extractable nuclear Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.952 | 23,270 |
| 3003565 | Sjogrens syndrome-B extractable nuclear Ab [Units/volume] in Serum by Immunofluorescence | LOINC | TRUE | 10*3.[arb'U]/L | 0.951 | 2,070 |
| 3002035 | Myeloperoxidase Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.948 | 14,060 |
| 40759843 | Sjogrens syndrome-A extractable nuclear Ab [Presence] in Serum by Immunoblot | LOINC | TRUE |  | 0.947 | 0 |
| 40759669 | Sjogrens syndrome-A extractable nuclear 52kD Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.944 | 9,460 |
| 3017980 | Sjogrens syndrome-B extractable nuclear IgG Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.944 | 35,740 |
| 3045701 | Sjogrens syndrome-A extractable nuclear Ab [Units/volume] in Serum by Immunoblot | LOINC | TRUE | 10*3.[arb'U]/L | 0.943 | 0 |
| 3047144 | Sjogrens syndrome-B extractable nuclear Ab [Units/volume] in Serum by Immunoblot | LOINC | TRUE | 10*3.[arb'U]/L | 0.943 | 0 |
| 40766142 | Sjogrens syndrome-A extractable nuclear 60kD Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.942 | 9,600 |
| 3002398 | Sjogrens syndrome-B extractable nuclear IgG Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.941 | 16,210 |
| 3051565 | Smith extractable nuclear D Ab [Presence] in Serum | LOINC | TRUE |  | 0.940 | 0 |
| 3051553 | Smith extractable nuclear B Ab [Presence] in Serum | LOINC | TRUE |  | 0.937 | 0 |
| 40766271 | Sjogrens syndrome-B extractable nuclear Ab [Presence] in Body fluid | LOINC | TRUE |  | 0.936 | 0 |
| 40766175 | Sjogrens syndrome-A extractable nuclear 52kD Ab [Presence] in Serum by Immunoblot | LOINC | TRUE |  | 0.935 | 0 |
| 40766074 | Sjogrens syndrome-A extractable nuclear 52kD Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.935 | 0 |
| 1469883 | Sjogrens syndrome-A extractable nuclear 60kD IgG Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.934 | 0 |
| 3001219 | Smith extractable nuclear Ab [Presence] in Serum by Immune diffusion (ID) | LOINC | TRUE |  | 0.932 | 3,270 |
| 42868729 | Sjogrens syndrome-A extractable nuclear 52kD IgG Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.932 | 11,370 |
| 3017906 | Streptococcus pyogenes Ag [Presence] in Specimen by Immunoassay | LOINC | TRUE |  | 0.932 | 5,070 |
| 1988945 | Sjogrens syndrome-A extractable nuclear 52kD Ab [Units/volume] in Serum by Line blot | LOINC | TRUE | 10*3.[arb'U]/L | 0.930 | 1,400 |
| 3037431 | Blood group antibody screen.cell II [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.929 | 10,280 |
| 3020614 | Blood group antibody screen.cell I [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.929 | 0 |
| 646971 | Smith extractable nuclear Ab [Measurement] in Serum | LOINC | FALSE |  | 0.929 | 0 |
| 40766272 | Smith extractable nuclear Ab [Presence] in Body fluid | LOINC | TRUE |  | 0.928 | 0 |
| 40766269 | Sjogrens syndrome-A extractable nuclear 52kD Ab [Presence] in Body fluid | LOINC | TRUE |  | 0.928 | 0 |
| 3016351 | Blood group antibody screen [Presence] in Serum or Plasma from Blood product unit | LOINC | TRUE |  | 0.928 | 1,444,220 |
| 3016576 | Blood group antibody screen [Presence] in Serum or Plasma from Donor | LOINC | TRUE |  | 0.923 | 3,570 |
| 42529064 | Sjogrens syndrome-A extractable nuclear 52kD IgG Ab [Presence] in Serum by Line blot | LOINC | TRUE |  | 0.920 | 0 |
| 648261 | Sjogrens syndrome-A extractable nuclear 52kD Ab [Measurement] in Serum | LOINC | FALSE |  | 0.920 | 0 |
| 3000414 | Smith extractable nuclear Ab+Ribonucleoprotein extractable nuclear Ab [Presence] in Serum | LOINC | TRUE |  | 0.919 | 384,390 |
| 1092202 | Streptococcus pyogenes [Presence] in Specimen | LOINC | TRUE |  | 0.919 | 0 |
| 44817152 | Blood group antibody screen [Presence] in Serum or Plasma by GEL | LOINC | TRUE |  | 0.919 | 2,990 |
| 3018121 | Streptococcus pyogenes Ag [Presence] in Serum | LOINC | TRUE |  | 0.916 | 0 |
| 36305515 | Myeloperoxidase Ab [Presence] in Serum by Line blot | LOINC | TRUE |  | 0.912 | 0 |
| 3018201 | Streptococcus pyogenes Ag [Presence] in Specimen by Immunofluorescence | LOINC | TRUE |  | 0.910 | 73,410 |
| 3046011 | Blood group antibody screen [Presence] in Serum or Plasma by Saline method | LOINC | TRUE |  | 0.904 | 0 |
| 3008953 | Blood group antibody screen [Presence] in Serum or Plasma by Warm absorption | LOINC | TRUE |  | 0.904 | 0 |
| 3016836 | Blood group antibody screen [Presence] in Serum or Plasma by Prewarmed | LOINC | TRUE |  | 0.904 | 0 |
| 3014715 | Blood group antibody screen [Presence] in Serum or Plasma by Elution | LOINC | TRUE |  | 0.903 | 1,610 |
| 21494260 | Myeloperoxidase IgG Ab [Presence] in Serum or Plasma by Immunoassay | LOINC | TRUE |  | 0.901 | 0 |
| 646428 | Myeloperoxidase Ab [Measurement] in Serum | LOINC | FALSE |  | 0.900 | 0 |
| 3033319 | Streptococcus pyogenes Ag [Presence] in Throat | LOINC | TRUE |  | 0.890 | 993,040 |
| 3002949 | Streptococcus pyogenes Ag [Presence] in Serum by Agglutination | LOINC | TRUE |  | 0.889 | 0 |
| 37208987 | Myeloperoxidase antibody presence in serum | SNOMED | TRUE |  | 0.887 | 0 |
| 43055142 | Myeloperoxidase IgG Ab [Presence] in Serum or Plasma by Immunofluorescence | LOINC | TRUE |  | 0.884 | 4,510 |
| 21494146 | Myeloperoxidase IgG Ab [Presence] in Serum by Immunoblot | LOINC | TRUE |  | 0.878 | 0 |
| 1091027 | Streptococcus pyogenes DNA [Presence] in Specimen | LOINC | TRUE |  | 0.877 | 0 |
| 3023150 | Myeloperoxidase Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.867 | 97,590 |
| 40766128 | Myeloperoxidase Ab [Presence] in Body fluid by Immunoassay | LOINC | TRUE |  | 0.861 | 0 |
| 3022008 | Streptococcus agalactiae Ag [Presence] in Specimen | LOINC | TRUE |  | 0.861 | 46,680 |
| 3007625 | Streptococcus pneumoniae Ag [Presence] in Specimen | LOINC | TRUE |  | 0.860 | 7,690 |
| 3033533 | Heterophile Ab [Presence] in Serum | LOINC | TRUE |  | 0.844 | 1,320,340 |
| 3026802 | Heterophile Ab [Presence] in Serum or Plasma by Immunoassay | LOINC | TRUE |  | 0.805 | 21,450 |
| 3052310 | Blood group antibody screen [Presence] in Serum or Plasma --after transfusion reaction | LOINC | TRUE |  | 0.801 | 1,090 |
| 3020946 | Heterophile Ab [Presence] in Serum by Latex agglutination | LOINC | TRUE |  | 0.798 | 253,680 |
| 3012732 | Epstein Barr virus nuclear IgM Ab [Presence] in Serum | LOINC | TRUE |  | 0.795 | 0 |
| 42870530 | Heterophile Ab [Presence] in Blood by Immunoassay | LOINC | TRUE |  | 0.790 | 0 |
| 3021849 | Epstein Barr virus nuclear IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.784 | 31,380 |
| 3048929 | Epstein Barr virus Ab [Presence] in Serum | LOINC | TRUE |  | 0.783 | 72,210 |
| 36660727 | Heterophile Ab [Presence] in Serum, Plasma or Blood by Rapid immunoassay | LOINC | TRUE |  | 0.782 | 0 |
| 3033090 | Heterophile Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.780 | 0 |
| 3046383 | Heterophile Ab [Presence] in Control Serum | LOINC | TRUE |  | 0.776 | 0 |
| 3000636 | Histone Ab [Presence] in Serum | LOINC | TRUE |  | 0.768 | 20,000 |
| 3019715 | Histidine [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[arb'U]/L | 0.759 | 0 |
| 3030590 | Histone IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.755 | 0 |
| 3012528 | Ribosomal Ab [Presence] in Serum | LOINC | TRUE |  | 0.754 | 190,160 |
| 42528824 | Thyrotropin receptor Ab [Presence] in Serum | LOINC | TRUE |  | 0.751 | 0 |
| 3040470 | HLA Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.748 | 0 |
| 3034208 | Histone IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.747 | 3,310 |
| 3011436 | Histone Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.746 | 68,630 |
| 3002729 | Histidine ammonia lyase [Enzymatic activity/volume] in Serum | LOINC | TRUE | U/L | 0.739 | 0 |
| 3004885 | Ribosomal Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.739 | 0 |
| 3042733 | HLA Ab [Presence] in Serum | LOINC | TRUE |  | 0.737 | 12,760 |
| 3017800 | H Ab [Presence] in Serum | LOINC | TRUE |  | 0.737 | 0 |
| 3043598 | Phenylalanine hydroxylase Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.736 | 0 |
| 3046175 | Histone Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.736 | 25,180 |
| 40761859 | Histone Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.735 | 0 |
| 3008019 | Hyaluronidase Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.734 | 0 |
| 3021180 | Histone Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.734 | 2,920 |
| 40759836 | Histone Ab [Presence] in Serum by Immunoblot | LOINC | TRUE |  | 0.732 | 0 |
| 3034740 | Histone H2a+H2b Ab [Presence] in Serum | LOINC | TRUE |  | 0.732 | 0 |
| 1091380 | TIF1-gamma Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.730 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1898 | p-vrab-o | estimate | estimate | 10637 | 8201 | 3% | name+unit | 100 |  |  |  | P -Punasoluvasta-aineet, seulonta (kval) | Plasma | Qualitative test (also semi-quantitative) | Erythrocyte antibody screen [Presence] in Plasma |
| 1899 | p-vrab-o |  |  | 302881 | 120027 | 97% | name | 100 |  |  | N[3510];A[4048] | P -Punasoluvasta-aineet, seulonta (kval) | Plasma | Qualitative test (also semi-quantitative) | Erythrocyte antibody screen [Presence] in Plasma |
| 1900 | s-hisabbi |  |  | 24 | 24 | 100% | name | 100 |  |  |  |  | Serum |  | Histidyl-tRNA synthetase Ab [Presence] in Serum |
| 1901 | s-hisabbl |  |  | 4581 | 3899 | 100% | name | 100 |  |  | N[1999] |  | Serum |  | Histidyl-tRNA synthetase Ab [Presence] in Serum |
| 1902 | s-jo1ab | u/ml | u/ml | 162 | 115 | 1% | name+unit+values | 0 | [0.3, 0.4, 0.5, 0.7, 1, 7, 19, 52, 92] | AF[,7] AM[,7] | N[8];A[43];H[18] | S -Histidyyli-tRNA -syntetaasi, vasta-aineet | Serum |  | Histidyl-tRNA synthetase Ab [Units/volume] in Serum |
| 1903 | s-jo1ab |  |  | 12731 | 10562 | 99% | name+values | 99.35 | [0.3, 0.3, 0.4, 0.4, 0.5, 0.5, 0.6, 0.8, 8.7] | AF[0,7] AM[0,7] MF[,7] MM[,7] | N[3624];A[12] | S -Histidyyli-tRNA -syntetaasi, vasta-aineet | Serum |  | Histidyl-tRNA synthetase Ab [Units/volume] in Serum |
| 1904 | s-jo1ab-o |  |  | 938 | 868 | 100% | name | 100 |  |  | N[423] |  | Serum | Qualitative test (also semi-quantitative) | Histidyl-tRNA synthetase Ab [Presence] in Serum |
| 1905 | s-jo1abbi |  |  | 24 | 24 | 100% | name | 100 |  |  |  |  | Serum |  | Histidyl-tRNA synthetase Ab [Presence] in Serum |
| 1906 | s-jo1abbl |  |  | 4637 | 3953 | 100% | name | 100 |  |  | N[2001] |  | Serum |  | Histidyl-tRNA synthetase Ab [Presence] in Serum |
| 1907 | s-monab-o |  |  | 9042 | 8180 | 100% | name | 100 |  |  | N[941];A[227] | S -Mononukleoosi, vasta-aineet (kval) | Serum | Qualitative test (also semi-quantitative) | Infectious mononucleosis heterophile Ab [Presence] in Serum |
| 1908 | s-mpoab-o |  |  | 8 | 8 | 100% | name | 100 |  | AF[0,4] |  |  | Serum | Qualitative test (also semi-quantitative) | Myeloperoxidase Ab [Presence] in Serum |
| 1909 | s-smabbl |  |  | 4587 | 3905 | 100% | name | 100 |  |  | N[2001];A[7] |  | Serum |  | Smith extractable nuclear Ab [Presence] in Serum |
| 1910 | s-ssa-52 | u/ml | u/ml | 332 | 239 | 8% | name+unit+values | 0 | [1.3, 3, 4, 7, 14, 26, 62, 96, 150] |  | A[199] |  | Serum |  | Sjogren's syndrome-A extractable nuclear Ab.52kD [Units/volume] in Serum |
| 1911 | s-ssa-52 |  |  | 3785 | 3160 | 92% | name | 99.71 |  | AF[0,7] AM[0,7] | A[195] |  | Serum |  | Sjogren's syndrome-A extractable nuclear Ab.52kD [Units/volume] in Serum |
| 1912 | s-ssa-60 | u/ml | u/ml | 201 | 145 | 5% | name+unit+values | 0 | [2, 6, 12, 25, 48, 85, 103, 138, 173] |  | A[153] |  | Serum |  | Sjogren's syndrome-A extractable nuclear Ab.60kD [Units/volume] in Serum |
| 1913 | s-ssa-60 |  |  | 3897 | 3240 | 95% | name | 99.74 |  | AF[0,7] AM[0,7] | A[237] |  | Serum |  | Sjogren's syndrome-A extractable nuclear Ab.60kD [Units/volume] in Serum |
| 1914 | s-ssa-ab |  |  | 21 | 21 | 100% | name | 100 |  | AF[0,7] | N[7] |  | Serum | Antibodies | Sjogren's syndrome-A extractable nuclear Ab [Units/volume] in Serum |
| 1915 | s-ssa52-o |  |  | 938 | 868 | 100% | name | 100 |  |  | N[423] |  | Serum | Qualitative test (also semi-quantitative) | Sjogren's syndrome-A extractable nuclear Ab.52kD [Presence] in Serum |
| 1916 | s-ssaab | u/ml | u/ml | 1501 | 988 | 11% | name+unit+values | 0 | [0.6, 3, 11, 17, 27, 43, 65, 99, 149] | AF[0,7] AM[0,7] | N[28];A[797];H[349] | S -Sjögrenin syndroma, A (Ro)-vasta-aineet | Serum |  | Sjogren's syndrome-A extractable nuclear Ab [Units/volume] in Serum |
| 1917 | s-ssaab |  |  | 12329 | 10216 | 89% | name+values | 97.43 | [0.4, 0.6, 0.9, 1.6, 3.2, 6.9, 13, 35, 105] | AF[0,7] AM[0,7] MF[0,7] MM[,7] | N[3308];A[975];H[283] | S -Sjögrenin syndroma, A (Ro)-vasta-aineet | Serum |  | Sjogren's syndrome-A extractable nuclear Ab [Units/volume] in Serum |
| 1918 | s-ssaabbl |  |  | 4637 | 3953 | 100% | name | 100 |  |  | N[2001];A[14] |  | Serum |  | Sjogren's syndrome-A extractable nuclear Ab [Presence] in Serum |
| 1919 | s-ssaanbi |  |  | 19 | 19 | 100% | name | 100 |  |  |  |  | Serum |  | Sjogren's syndrome-A extractable nuclear Ab [Presence] in Serum |
| 1920 | s-ssb-ab |  |  | 19 | 19 | 100% | name | 100 |  |  |  |  | Serum | Antibodies | Sjogren's syndrome-B extractable nuclear Ab [Units/volume] in Serum |
| 1921 | s-ssbab | u/ml | u/ml | 1203 | 786 | 6% | name+unit+values | 0 | [0.5, 1, 2, 5, 10, 19, 39, 80, 150] | AF[0,7] AM[0,7] | N[79];A[506];H[160] | S -Sjögrenin syndroma, B (La)-vasta-aineet | Serum |  | Sjogren's syndrome-B extractable nuclear Ab [Units/volume] in Serum |
| 1922 | s-ssbab |  |  | 17824 | 14174 | 94% | name+values | 98.26 | [0.4, 0.6, 1, 1.1, 1.7, 2.5, 4.1, 10, 71] | AF[0,7] AM[0,7] MF[0,7] MM[,7] | N[4225];A[287];H[36] | S -Sjögrenin syndroma, B (La)-vasta-aineet | Serum |  | Sjogren's syndrome-B extractable nuclear Ab [Units/volume] in Serum |
| 1923 | s-ssbab. |  |  | 9 | 8 | 100% | name | 100 |  |  |  |  | Serum |  | Sjogren's syndrome-B extractable nuclear Ab [Units/volume] in Serum |
| 1924 | s-ssbabbl |  |  | 4644 | 3959 | 100% | name | 99.85 |  |  | N[2001];A[12] |  | Serum |  | Sjogren's syndrome-B extractable nuclear Ab [Presence] in Serum |
| 1925 | s-ssbanbi |  |  | 19 | 19 | 100% | name | 100 |  |  |  |  | Serum |  | Sjogren's syndrome-B extractable nuclear Ab [Presence] in Serum |
| 1926 | s-vrab-o |  |  | 320052 | 124804 | 100% | name | 100 |  |  | N[104229] | S -Veriryhmävasta-aineet, seulonta (kval) | Serum | Qualitative test (also semi-quantitative) | Blood group antibody screen [Presence] in Serum |
| 1927 | straag-o |  |  | 628 | 579 | 100% | name | 100 |  |  | A[57] |  |  | Qualitative test (also semi-quantitative) | Streptococcus pyogenes Ag [Presence] in Specimen |

