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
Here is group 99.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3004982 | Buprenorphine [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 1.000 | 243,670 |
| 3026906 | Gabapentin [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 1.000 | 0 |
| 3003195 | risperiDONE [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 1.000 | 4,360 |
| 3038864 | risperiDONE [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 1.000 | 0 |
| 3017414 | Tyrophagus putrescentiae IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 0 |
| 40766207 | Peanut recombinant (rAra h) 8 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.994 | 43,150 |
| 40761847 | Hazelnut recombinant (rCor a) 8 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.994 | 13,890 |
| 40761873 | Peanut recombinant (rAra h) 1 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.990 | 43,260 |
| 40767665 | Peanut recombinant (rAra h) 9 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.989 | 43,100 |
| 40762482 | Peach recombinant (rPru p) 3 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.988 | 0 |
| 40761872 | Peanut recombinant (rAra h) 2 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.988 | 43,280 |
| 40761871 | Peanut recombinant (rAra h) 3 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.987 | 43,100 |
| 42870531 | Hazelnut recombinant (rCor a) 1 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.987 | 13,920 |
| 40761870 | Peach recombinant (rPru p) 1 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.985 | 0 |
| 21494261 | Hazelnut recombinant (rCor a) 14 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.983 | 13,680 |
| 40761869 | Peach recombinant (rPru p) 4 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.981 | 0 |
| 42528717 | Cashew nut recombinant (rAna o) 3 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*6.[iU]/L | 0.981 | 9,050 |
| 40767664 | Hazelnut recombinant (rCor a) 1.0401 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.979 | 0 |
| 40767662 | Cashew nut recombinant (rAna o) 2 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.979 | 0 |
| 40767663 | Brazil Nut recombinant (rBer e) 1 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.977 | 5,860 |
| 1175134 | Peanut recombinant (rAra h) 6 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*6.[iU]/L | 0.977 | 29,220 |
| 46234844 | Buprenorphine [Mass/volume] in Serum, Plasma or Blood | LOINC | TRUE | ug/L | 0.976 | 0 |
| 40767668 | Hazelnut recombinant (rCor a) 1.0101 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.975 | 0 |
| 21494262 | English walnut recombinant (rJug r) 3 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.969 | 10,950 |
| 21494263 | English walnut recombinant (rJug r) 1 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.964 | 10,960 |
| 648441 | Tyrophagus putrescentiae IgE Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.963 | 0 |
| 3007542 | Rye IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.940 | 142,600 |
| 43055490 | risperiDONE [Mass/volume] in Serum or Plasma --trough | LOINC | TRUE | mg/L | 0.940 | 0 |
| 1617381 | Peanut recombinant (rAra h) 1 IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.921 | 0 |
| 1617349 | Peanut recombinant (rAra h) 8 IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.921 | 0 |
| 1989642 | Tyrophagus putrescentiae IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.919 | 0 |
| 1617117 | Hazelnut recombinant (rCor a) 9 IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.918 | 0 |
| 1616926 | Peanut recombinant (rAra h) 9 IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.914 | 0 |
| 3038267 | risperiDONE+9-Hydroxyrisperidone [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.914 | 0 |
| 1988495 | Tyrophagus putrescentiae IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.914 | 0 |
| 1616383 | Peanut recombinant (rAra h) 2 IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.914 | 0 |
| 1616935 | Peanut recombinant (rAra h) 3 IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.912 | 0 |
| 1988765 | English walnut recombinant (rJug r) 3 IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.911 | 0 |
| 40768453 | Hazelnut native (nCor a) 9 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.910 | 13,850 |
| 1988729 | Peach recombinant (rPru p) 3 IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.910 | 0 |
| 648775 | risperiDONE [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.910 | 0 |
| 647589 | Buprenorphine [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.909 | 0 |
| 3007015 | Cashew nut IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.907 | 189,160 |
| 21492310 | Peach natural (nPru p) 3 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.907 | 0 |
| 3007315 | Brazil Nut IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.906 | 73,550 |
| 3002082 | risperiDONE+9-Hydroxyrisperidone [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.905 | 2,870 |
| 1988191 | Cashew nut recombinant (rAna o) 3 IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.904 | 0 |
| 3012932 | Hazelnut IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.903 | 174,410 |
| 1616436 | Hazelnut recombinant (rCor a) 14 IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.903 | 0 |
| 3050904 | Buprenorphine [Mass/volume] in Serum or Plasma by Confirmatory method | LOINC | TRUE | ug/L | 0.901 | 0 |
| 3013412 | Gabapentin [Mass/volume] in Serum, Plasma or Blood | LOINC | TRUE | mg/L | 0.901 | 40,430 |
| 3025966 | Peach IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.900 | 144,700 |
| 1988926 | English walnut recombinant (rJug r) 1 IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.899 | 0 |
| 3007065 | Rye IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.897 | 0 |
| 3965040 | Brazil Nut recombinant (rBer e) 1 IgE Ab [Presence] in Serum by Radioallergosorbent test (RAST) | LOINC | TRUE |  | 0.897 | 0 |
| 3965713 | Cashew nut recombinant (rAna o) 3 IgE Ab [Presence] in Serum by Radioallergosorbent test (RAST) | LOINC | TRUE |  | 0.895 | 0 |
| 3006302 | Buprenorphine [Mass/volume] in Urine | LOINC | TRUE | ug/L | 0.891 | 2,360,400 |
| 3003419 | risperiDONE [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.887 | 0 |
| 37155636 | Buprenorphine mass concentration in serum | SNOMED | TRUE |  | 0.885 | 0 |
| 3021262 | Cultivated Rye IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.885 | 5,410 |
| 3006451 | Walnut IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.885 | 384,870 |
| 3965440 | Hazelnut recombinant (rCor a) 1 IgE Ab [Presence] in Serum by Radioallergosorbent test (RAST) | LOINC | TRUE |  | 0.885 | 0 |
| 649194 | Rye IgE Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.884 | 0 |
| 3039741 | Norbuprenorphine [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.883 | 45,780 |
| 37172925 | rJug r 1 Walnut specific IgE antibody arbitrary concentration in serum | SNOMED | TRUE |  | 0.879 | 0 |
| 3966203 | Peach recombinant (rPru p) 1 IgE Ab [Presence] in Serum by Radioallergosorbent test (RAST) | LOINC | TRUE |  | 0.877 | 0 |
| 3965763 | Peach recombinant (rPru p) 3 IgE Ab [Presence] in Serum by Radioallergosorbent test (RAST) | LOINC | TRUE |  | 0.876 | 0 |
| 21492313 | Cherry recombinant (rPru av) 3 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.876 | 0 |
| 3011841 | English Walnut IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.875 | 2,380 |
| 3052670 | Pregabalin [Moles/volume] in Serum or Plasma | LOINC | TRUE |  | 0.875 | 0 |
| 40764073 | Rye IgE Ab/IgE total in Serum | LOINC | TRUE | % | 0.875 | 0 |
| 21492312 | Cherry recombinant (rPru av) 4 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.874 | 0 |
| 42528737 | Food Allergen Mix 75 (Cow milk+Egg white+Cod+Wheat) IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*6.[iU]/L | 0.873 | 0 |
| 647643 | Cashew nut IgE Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.873 | 0 |
| 647241 | Brazil Nut IgE Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.870 | 0 |
| 37173010 | Buprenorphine mass concentration in plasma | SNOMED | TRUE |  | 0.869 | 0 |
| 3042125 | Rye IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.866 | 1,560 |
| 3024774 | Black Walnut IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.864 | 5,070 |
| 3017140 | Aspergillus terreus IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.863 | 0 |
| 40758057 | Tetranychus urticae IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.863 | 0 |
| 3004817 | Food Allergen Mix 5 (Peanut+Cow milk+Egg white+Cod+Soybean+Wheat) IgE Ab [Units/volume] in Serum by Multidisk | LOINC | TRUE | 10*3.[iU]/L | 0.862 | 0 |
| 3966303 | English walnut recombinant (rJug r) 1 IgE Ab [Presence] in Serum by Radioallergosorbent test (RAST) | LOINC | TRUE |  | 0.862 | 0 |
| 40768454 | English Walnut native (nJug r) 1 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.862 | 0 |
| 3000978 | Cashew nut IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.862 | 0 |
| 3966268 | English walnut recombinant (rJug r) 3 IgE Ab [Presence] in Serum by Radioallergosorbent test (RAST) | LOINC | TRUE |  | 0.859 | 0 |
| 40768456 | English Walnut native (nJug r) 3 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.859 | 0 |
| 36305319 | Buprenorphine-3-glucuronide [Mass/volume] in Serum or Plasma by Confirmatory method | LOINC | TRUE | ug/L | 0.859 | 0 |
| 37170483 | Brazil nut specific IgE antibody arbitrary concentration in serum | SNOMED | TRUE |  | 0.858 | 0 |
| 44816855 | Gabapentin [Mass/volume] in Serum or Plasma --trough | LOINC | TRUE | mg/L | 0.858 | 0 |
| 3027231 | Wheat IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.858 | 500,840 |
| 3011951 | Aspergillus fumigatus IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.856 | 510,120 |
| 3010301 | Wild rye grass IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.855 | 0 |
| 3006062 | Alternaria sp IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.853 | 19,250 |
| 3011580 | Brazil Nut IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.853 | 0 |
| 3006021 | Tryptase IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.853 | 0 |
| 46234846 | Norbuprenorphine [Mass/volume] in Serum, Plasma or Blood | LOINC | TRUE | ug/L | 0.853 | 0 |
| 1617600 | Aspergillus repens IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.852 | 0 |
| 40759564 | Rye IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.851 | 0 |
| 3023194 | 9-Hydroxyrisperidone [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.850 | 3,560 |
| 3044532 | 9-Hydroxyrisperidone [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.849 | 0 |
| 37170546 | Rye grain specific IgE antibody arbitrary concentration in serum | SNOMED | TRUE |  | 0.849 | 0 |
| 37173203 | rBer e 1 Brazil nut specific IgE antibody arbitrary concentration in serum | SNOMED | TRUE |  | 0.845 | 0 |
| 3042333 | Brazil Nut IgE Ab/IgE total in Serum | LOINC | TRUE | % | 0.838 | 0 |
| 3008543 | Brazilian Rubber Tree IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.837 | 1,020 |
| 3018508 | Resperine [Mass/volume] in Serum or Plasma | LOINC | TRUE |  | 0.833 | 0 |
| 1761539 | Cariprazine [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.832 | 0 |
| 40759319 | Brazil Nut IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.830 | 0 |
| 42868413 | Food Allergen Mix fx73 (Beef+Chicken+Pork) IgE Ab [Units/volume] in Serum by Multidisk | LOINC | TRUE | 10*3.[iU]/L | 0.829 | 0 |
| 3053140 | Gentamicin [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.828 | 1,030 |
| 3009176 | Food Allergen Mix 5 (Peanut+Cow milk+Egg white+Cod+Soybean+Wheat) IgE Ab [Presence] in Serum by Multidisk | LOINC | TRUE |  | 0.820 | 0 |
| 3038463 | Food Allergen Mix 74 (Herring+Cod+Plaice+Mackerel) IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.818 | 0 |
| 3020269 | Mesoridazine [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.817 | 0 |
| 3013236 | Food Allergen Mix 5 (Peanut+Cow milk+Egg white+Cod+Soybean+Wheat) IgE Ab RAST class [Presence] in Serum by Multidisk | LOINC | TRUE |  | 0.815 | 2,140 |
| 44816894 | Food Allergen Mix 7A (Peanut+Cow milk+Egg white+Soybean+Wheat+Rice) IgE Ab [Units/volume] in Serum by Multidisk | LOINC | TRUE | 10*3.[iU]/L | 0.813 | 0 |
| 3031430 | Propofol [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.813 | 0 |
| 3009607 | Anileridine [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.809 | 0 |
| 3050351 | Pregabalin [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.809 | 1,050 |
| 37165309 | Gabapentin mass concentration in serum | SNOMED | TRUE |  | 0.808 | 0 |
| 3022515 | Vigabatrin [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.807 | 0 |
| 3052944 | ARIPiprazole [Moles/volume] in Serum or Plasma | LOINC | TRUE |  | 0.807 | 0 |
| 40758678 | Methocarbamol [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.804 | 0 |
| 3019378 | Topiramate [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.803 | 0 |
| 3031593 | Food Allergen Mix 30 (Peanut+White bean+Soybean+Lentil+ Peas) IgE Ab [Units/volume] in Serum by Multidisk | LOINC | TRUE | 10*3.[iU]/L | 0.802 | 0 |
| 3030714 | Food Allergen Mix 27 (Hazelnut+Codfish+Soybean+Wheat) IgE Ab [Units/volume] in Serum by Multidisk | LOINC | TRUE | 10*3.[iU]/L | 0.802 | 0 |
| 3030225 | Food Allergen Mix 26 (Peanut+Cow milk+Egg white+Mustard) IgE Ab [Units/volume] in Serum by Multidisk | LOINC | TRUE | 10*3.[iU]/L | 0.801 | 0 |
| 3035096 | Alfentanil [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.792 | 0 |
| 3021201 | Thiopental [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.783 | 0 |
| 3021789 | Ketamine [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.783 | 1,210 |
| 3010087 | Midazolam [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.777 | 38,830 |
| 3004944 | Lidocaine [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.770 | 79,230 |
| 3020548 | Tetracaine [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.767 | 0 |
| 3014488 | Bupivacaine [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.766 | 0 |
| 3032664 | Prilocaine [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.760 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2728 | s-anaspes |  |  | 9 | 9 | 100% | name | 100 |  |  |  |  | Serum |  | Anaesthetic drug [Mass/volume] in Serum or Plasma |
| 2729 | s-bupre | ng/ml | ng/ml | 46 | 21 | 18% | name+unit | 4.35 |  |  |  | S -Buprenorfiini | Serum |  | Buprenorphine [Mass/volume] in Serum or Plasma |
| 2730 | s-bupre | ug/l | ug/l | 103 | 46 | 39% | name+unit | 0 |  |  |  | S -Buprenorfiini | Serum |  | Buprenorphine [Mass/volume] in Serum or Plasma |
| 2731 | s-bupre |  |  | 113 | 46 | 43% | name | 84.96 |  |  |  | S -Buprenorfiini | Serum |  | Buprenorphine [Mass/volume] in Serum or Plasma |
| 2732 | s-gabapen | umol/l | umol/l | 27 | 23 | 66% | name+unit | 7.41 |  |  | N[8];A[11] | S -Gabapentiini | Serum |  | Gabapentin [Moles/volume] in Serum or Plasma |
| 2733 | s-gabapen |  |  | 14 | 14 | 34% | name | 100 |  |  |  | S -Gabapentiini | Serum |  | Gabapentin [Moles/volume] in Serum or Plasma |
| 2734 | s-ranao3e | u/ml | u/ml | 549 | 495 | 81% | name+unit+values | 2.19 | [0, 0, 0, 0.01, 0.02, 0.05, 0.21, 1.21, 9.48] |  | N[91];A[74];H[72] | S -Cashewpähkinä, rekombinantti (rAna o 3, f443), IgE vasta-aineet | Serum |  | Cashew nut recombinant (rAna o 3) IgE Ab [Units/volume] in Serum |
| 2735 | s-ranao3e |  |  | 125 | 117 | 19% | name+values | 48 | [0, 0, 0, 0, 0, 0, 0, 0, 0.01] |  |  | S -Cashewpähkinä, rekombinantti (rAna o 3, f443), IgE vasta-aineet | Serum |  | Cashew nut recombinant (rAna o 3) IgE Ab [Units/volume] in Serum |
| 2736 | s-rarah1e | u/ml | u/ml | 340 | 326 | 48% | name+unit+values | 6.18 | [0, 0, 0, 0, 0.01, 0.01, 0.02, 0.06, 0.5] |  | N[12];A[34] | S -Maapähkinä, rekombinantti (rAra h 1, f422), IgE vasta-aineet | Serum |  | Peanut recombinant (rAra h 1) IgE Ab [Units/volume] in Serum |
| 2737 | s-rarah1e |  |  | 367 | 349 | 52% | name+values | 67.57 | [0, 0, 0, 0, 0, 0, 0, 0, 0.04] |  | N[153];A[8] | S -Maapähkinä, rekombinantti (rAra h 1, f422), IgE vasta-aineet | Serum |  | Peanut recombinant (rAra h 1) IgE Ab [Units/volume] in Serum |
| 2738 | s-rarah2e | u/ml | u/ml | 928 | 767 | 69% | name+unit+values | 2.37 | [0, 0, 0, 0.01, 0.02, 0.03, 0.16, 1.34, 16.9] |  | N[198];A[115];H[119] | S -Maapähkinä, rekombinantti (rAra h 2, f423), IgE vasta-aineet | Serum |  | Peanut recombinant (rAra h 2) IgE Ab [Units/volume] in Serum |
| 2739 | s-rarah2e |  |  | 408 | 383 | 31% | name+values | 64.95 | [0, 0, 0, 0, 0, 0, 0.01, 0.1, 1.05] |  | N[142];A[23] | S -Maapähkinä, rekombinantti (rAra h 2, f423), IgE vasta-aineet | Serum |  | Peanut recombinant (rAra h 2) IgE Ab [Units/volume] in Serum |
| 2740 | s-rarah3e | u/ml | u/ml | 332 | 319 | 47% | name+unit+values | 6.33 | [0, 0, 0, 0.01, 0.01, 0.02, 0.02, 0.06, 0.25] |  | N[13];A[27] | S -Maapähkinä, rekombinantti (rAra h 3, f424), IgE vasta-aineet | Serum |  | Peanut recombinant (rAra h 3) IgE Ab [Units/volume] in Serum |
| 2741 | s-rarah3e |  |  | 368 | 347 | 53% | name+values | 70.65 | [0, 0, 0, 0, 0, 0, 0, 0.01, 0.04] |  | N[153];A[7] | S -Maapähkinä, rekombinantti (rAra h 3, f424), IgE vasta-aineet | Serum |  | Peanut recombinant (rAra h 3) IgE Ab [Units/volume] in Serum |
| 2742 | s-rarah8e | u/ml | u/ml | 265 | 247 | 56% | name+unit+values | 4.91 | [0, 0.04, 0.27, 0.9, 2.21, 3.71, 6.99, 12, 21.1] |  | N[9];A[137];H[18] | S -Maapähkinä, rekombinantti (rAra h 8 PR-10, f352), IgE vasta-aineet | Serum |  | Peanut recombinant (rAra h 8) IgE Ab [Units/volume] in Serum |
| 2743 | s-rarah8e |  |  | 209 | 207 | 44% | name | 88.04 |  |  | N[107];A[19] | S -Maapähkinä, rekombinantti (rAra h 8 PR-10, f352), IgE vasta-aineet | Serum |  | Peanut recombinant (rAra h 8) IgE Ab [Units/volume] in Serum |
| 2744 | s-rarah9e | u/ml | u/ml | 311 | 297 | 47% | name+unit+values | 4.82 | [0, 0, 0, 0.01, 0.01, 0.02, 0.05, 0.2, 0.86] |  | N[12];A[33];H[12] | S -Maapähkinä, rekombinantti (rAra h 9 LTP, f427), IgE vasta-aineet | Serum |  | Peanut recombinant (rAra h 9) IgE Ab [Units/volume] in Serum |
| 2745 | s-rarah9e |  |  | 344 | 331 | 53% | name+values | 69.48 | [0, 0, 0, 0, 0, 0, 0, 0.01, 0.14] |  | N[149] | S -Maapähkinä, rekombinantti (rAra h 9 LTP, f427), IgE vasta-aineet | Serum |  | Peanut recombinant (rAra h 9) IgE Ab [Units/volume] in Serum |
| 2746 | s-rbere1e | u/ml | u/ml | 455 | 421 | 86% | name+unit+values | 0 | [0, 0, 0.01, 0.01, 0.01, 0.02, 0.02, 0.05, 0.21] |  | N[99];A[14];H[21] | S -Parapähkinä, rekombinantti (rBer e 1, f354), IgE vasta-aineet | Serum |  | Brazil nut recombinant (rBer e 1) IgE Ab [Units/volume] in Serum |
| 2747 | s-rcora1e | u/ml | u/ml | 267 | 261 | 80% | name+unit+values | 2.62 | [0, 0.45, 1.33, 2.77, 4.99, 8.9, 15.8, 24.8, 38.5] |  | N[8];A[181];H[12] | S -Hasselpähkinä, rekombinantti (rCor a 1 PR-10, f428), IgE vasta-aineet | Serum |  | Hazelnut recombinant (rCor a 1) IgE Ab [Units/volume] in Serum |
| 2748 | s-rcora1e |  |  | 66 | 64 | 20% | name | 27.27 |  |  | A[39] | S -Hasselpähkinä, rekombinantti (rCor a 1 PR-10, f428), IgE vasta-aineet | Serum |  | Hazelnut recombinant (rCor a 1) IgE Ab [Units/volume] in Serum |
| 2749 | s-rcora8e | u/ml | u/ml | 401 | 394 | 66% | name+unit+values | 4.49 | [0, 0, 0, 0, 0.01, 0.01, 0.02, 0.07, 0.28] |  | N[63];A[30] | S -Hasselpähkinä, rekombinantti (rCor a 8 LTP, f425), IgE vasta-aineet | Serum |  | Hazelnut recombinant (rCor a 8) IgE Ab [Units/volume] in Serum |
| 2750 | s-rcora8e |  |  | 209 | 193 | 34% | name+values | 59.33 | [0, 0, 0, 0, 0, 0, 0, 0, 0.13] |  | N[14] | S -Hasselpähkinä, rekombinantti (rCor a 8 LTP, f425), IgE vasta-aineet | Serum |  | Hazelnut recombinant (rCor a 8) IgE Ab [Units/volume] in Serum |
| 2751 | s-rcora9e | u/ml | u/ml | 459 | 436 | 76% | name+unit+values | 4.58 | [0, 0, 0, 0.01, 0.01, 0.02, 0.06, 0.2, 1.71] |  | N[274];A[13];H[55] | S -Hasselpähkinä, rekombinantti (rCor a 9, f440), IgE vasta-aineet | Serum |  | Hazelnut recombinant (rCor a 9) IgE Ab [Units/volume] in Serum |
| 2752 | s-rcora9e |  |  | 145 | 131 | 24% | name | 91.03 |  |  | N[16] | S -Hasselpähkinä, rekombinantti (rCor a 9, f440), IgE vasta-aineet | Serum |  | Hazelnut recombinant (rCor a 9) IgE Ab [Units/volume] in Serum |
| 2753 | s-risper | nmol/l | nmol/l | 436 | 281 | 34% | name+unit+values | 3.67 | [2.9, 4.1, 5.9, 8, 11, 14.6, 22.2, 36, 68.3] |  | N[78] | S -Risperidoni | Serum |  | Risperidone [Moles/volume] in Serum or Plasma |
| 2754 | s-risper | ug/l | ug/l | 12 | 9 | 1% | name+unit | 0 |  |  |  | S -Risperidoni | Serum |  | Risperidone [Mass/volume] in Serum or Plasma |
| 2755 | s-rjugr1e | u/ml | u/ml | 555 | 503 | 83% | name+unit+values | 2.7 | [0, 0, 0, 0.01, 0.01, 0.02, 0.08, 0.56, 8.26] |  | N[116];A[55];H[57] | S -Saksanpähkinä, rekombinantti (rJug r 1, f441), IgE vasta-aineet | Serum |  | Walnut recombinant (rJug r 1) IgE Ab [Units/volume] in Serum |
| 2756 | s-rjugr1e |  |  | 116 | 112 | 17% | name+values | 37.07 | [0, 0, 0, 0, 0, 0, 0, 0, 0.01] |  | N[8] | S -Saksanpähkinä, rekombinantti (rJug r 1, f441), IgE vasta-aineet | Serum |  | Walnut recombinant (rJug r 1) IgE Ab [Units/volume] in Serum |
| 2757 | s-rjugr3e | u/ml | u/ml | 324 | 318 | 83% | name+unit+values | 3.4 | [0, 0, 0.01, 0.01, 0.02, 0.04, 0.1, 0.36, 1.6] |  | N[78];A[44];H[19] | S -Saksanpähkinä, rekombinantti (rJug r 3, f442), IgE vasta-aineet | Serum |  | Walnut recombinant (rJug r 3) IgE Ab [Units/volume] in Serum |
| 2758 | s-rjugr3e |  |  | 68 | 66 | 17% | name | 48.53 |  |  | N[6] | S -Saksanpähkinä, rekombinantti (rJug r 3, f442), IgE vasta-aineet | Serum |  | Walnut recombinant (rJug r 3) IgE Ab [Units/volume] in Serum |
| 2759 | s-rprup3e | u/ml | u/ml | 414 | 401 | 94% | name+unit+values | 0.97 | [0, 0, 0.01, 0.01, 0.01, 0.02, 0.04, 0.1, 0.6] |  | N[202];A[37];H[14] | S -Persikka, rekombinantti (rPru p 3 LTP, f420), IgE vasta-aineet | Serum |  | Peach recombinant (rPru p 3) IgE Ab [Units/volume] in Serum |
| 2760 | s-rprup3e |  |  | 27 | 25 | 6% | name | 33.33 |  |  |  | S -Persikka, rekombinantti (rPru p 3 LTP, f420), IgE vasta-aineet | Serum |  | Peach recombinant (rPru p 3) IgE Ab [Units/volume] in Serum |
| 2761 | s-ruise | u/ml | u/ml | 166 | 164 | 48% | name+unit+values | 6.63 | [0.01, 0.01, 0.02, 0.03, 0.04, 0.1, 0.23, 0.34, 0.98] |  | N[44];A[16];H[11] | S -Ruisjauho (f5), IgE-vasta-aineet | Serum |  | Rye flour IgE Ab [Units/volume] in Serum |
| 2762 | s-ruise |  |  | 183 | 171 | 52% | name | 93.99 |  |  | N[41] | S -Ruisjauho (f5), IgE-vasta-aineet | Serum |  | Rye flour IgE Ab [Units/volume] in Serum |
| 2763 | s-ruok5er | u/ml | u/ml | 1894 | 1826 | 41% | name+unit+values | 1.85 | [0.03, 0.06, 0.1, 0.12, 0.15, 0.19, 0.27, 0.39, 0.77] | AF[0,0.35] AM[,0.35] MF[,0.35] MM[,0.35] | N[534];A[73];H[240] | S- Ruoka-aine-erittely (fx5), IgE-vasta-aineet | Serum |  | Food mix fx5 (egg white, milk, fish, wheat, peanut, soybean) IgE Ab [Units/volume] in Serum |
| 2764 | s-tputree | u/ml | u/ml | 91 | 90 | 54% | name+unit+values | 8.79 | [0, 0, 0, 0.01, 0.02, 0.06, 0.19, 0.4, 1.17] |  | A[11];H[6] | S -Tyrophagus putrescentiae d72), IgE-vasta-aineet | Serum |  | Tyrophagus putrescentiae IgE Ab [Units/volume] in Serum |
| 2765 | s-tputree |  |  | 78 | 74 | 46% | name | 92.31 |  |  | N[16] | S -Tyrophagus putrescentiae d72), IgE-vasta-aineet | Serum |  | Tyrophagus putrescentiae IgE Ab [Units/volume] in Serum |

