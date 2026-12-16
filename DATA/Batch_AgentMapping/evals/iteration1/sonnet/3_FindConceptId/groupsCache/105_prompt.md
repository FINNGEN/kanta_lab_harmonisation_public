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
Here is group 105.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3048469 | 10-Hydroxycarbazepine [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 1.000 | 0 |
| 3018980 | carBAMazepine [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 1.000 | 6,570 |
| 3003461 | Cardiolipin Ab [Units/volume] in Serum | LOINC | TRUE | [GPL'U] | 1.000 | 1,480 |
| 3035544 | Cardiolipin IgG Ab [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[arb'U]/L | 1.000 | 754,590 |
| 3037492 | Cardiolipin IgM Ab [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[arb'U]/L | 1.000 | 759,510 |
| 3033882 | Carnitine [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 1.000 | 35,900 |
| 3015822 | Parvovirus B19 DNA [Presence] in Serum by NAA with probe detection | LOINC | TRUE |  | 1.000 | 2,590 |
| 3009550 | Parvovirus B19 IgG Ab [Titer] in Serum | LOINC | TRUE | 1 | 1.000 | 0 |
| 3006120 | Parvovirus B19 IgG Ab [Units/volume] in Serum | LOINC | TRUE | 1 | 1.000 | 9,390 |
| 3008321 | Parvovirus B19 IgM Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 5,800 |
| 3032435 | Parvovirus B19 DNA [Presence] in Blood by NAA with probe detection | LOINC | TRUE |  | 0.969 | 0 |
| 3024338 | Parvovirus B19 IgG+IgM Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.966 | 1,200 |
| 3020457 | Parvovirus B19 IgG Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.960 | 107,600 |
| 3015813 | Cardiolipin IgM Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | [MPL'U] | 0.957 | 326,350 |
| 3020259 | Cardiolipin IgG Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.956 | 2,080 |
| 3015064 | Parvovirus B19 IgM Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.953 | 0 |
| 3003196 | Cardiolipin IgA Ab [Units/volume] in Serum or Plasma | LOINC | TRUE | [APL'U] | 0.953 | 500,560 |
| 3001139 | carBAMazepine free [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.953 | 0 |
| 3028639 | carBAMazepine [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.952 | 585,630 |
| 3009041 | Cardiolipin IgG Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | [GPL'U] | 0.952 | 327,920 |
| 3009121 | Parvovirus B19 DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.952 | 3,060 |
| 3000722 | Carnitine free (C0) [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.951 | 15,800 |
| 3006410 | Parvovirus B19 IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.951 | 2,410 |
| 3023950 | Parvovirus B19 RNA [Presence] in Blood by NAA with probe detection | LOINC | TRUE |  | 0.947 | 0 |
| 3043961 | Parvovirus B19 IgM Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.946 | 4,510 |
| 3007221 | Parvovirus B19 Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.943 | 0 |
| 3026515 | Parvovirus B19 IgM Ab [Units/volume] in Serum | LOINC | TRUE | 1 | 0.943 | 9,490 |
| 1617628 | carBAMazepine [Moles/volume] in Serum or Plasma --trough | LOINC | TRUE | umol/L | 0.942 | 0 |
| 3009273 | Parvovirus B19 IgG Ab [Titer] in Serum by Immunofluorescence | LOINC | TRUE | 1 | 0.940 | 0 |
| 3038866 | Parvovirus B19 IgM Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.939 | 0 |
| 3005839 | 10-Hydroxycarbazepine [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.936 | 13,990 |
| 3014431 | Cardiolipin Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.936 | 10,040 |
| 3014002 | Cardiolipin IgM Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.933 | 1,970 |
| 3029274 | Parvovirus B19 DNA [Presence] in Body fluid by NAA with probe detection | LOINC | TRUE |  | 0.933 | 0 |
| 1617081 | carBAMazepine [Moles/volume] in Serum or Plasma --peak | LOINC | TRUE | umol/L | 0.931 | 0 |
| 3017215 | Carnitine esters [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.926 | 7,080 |
| 3051272 | Parvovirus B19 IgG Ab [Units/volume] in Body fluid | LOINC | TRUE | 10*3.[arb'U]/L | 0.926 | 0 |
| 3025310 | Parvovirus B19 RNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.922 | 0 |
| 3032785 | Parvovirus B19 DNA [Presence] in Bone marrow by NAA with probe detection | LOINC | TRUE |  | 0.922 | 0 |
| 3028977 | Parvovirus B19 DNA [Presence] in Urine by NAA with probe detection | LOINC | TRUE |  | 0.920 | 0 |
| 3014661 | Parvovirus B19 IgM Ab [Presence] in Serum by Immunoblot | LOINC | TRUE |  | 0.920 | 0 |
| 3042891 | Cardiolipin IgM Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.919 | 5,140 |
| 3009118 | Cardiolipin IgA Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | [APL'U] | 0.919 | 223,440 |
| 649057 | Parvovirus B19 IgG Ab [Measurement] in Serum | LOINC | FALSE |  | 0.918 | 0 |
| 3024482 | Parvovirus B19 RNA [Presence] in Tissue by NAA with probe detection | LOINC | TRUE |  | 0.917 | 0 |
| 3013573 | Cardiolipin IgA Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.914 | 2,500 |
| 3020147 | Parvovirus B19 IgM Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.912 | 102,120 |
| 3040735 | Parvovirus B19 IgG Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.911 | 0 |
| 3046159 | Cardiolipin IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.911 | 4,430 |
| 3022758 | Parvovirus B19 IgG Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.910 | 4,520 |
| 3027569 | carBAMazepine.bound [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.909 | 40,380 |
| 3010630 | Parvovirus B19 Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.908 | 0 |
| 646897 | carBAMazepine [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.905 | 0 |
| 3025587 | Parvovirus B19 IgM Ab [Titer] in Serum by Immunofluorescence | LOINC | TRUE | 1 | 0.903 | 0 |
| 36305477 | Microsporidia DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.900 | 0 |
| 46235156 | Parvovirus B19 DNA [Presence] in Plasma from Donor by NAA with probe detection | LOINC | TRUE |  | 0.900 | 0 |
| 44816864 | carBAMazepine [Mass/volume] in Serum or Plasma --trough | LOINC | TRUE | mg/L | 0.897 | 0 |
| 3023985 | carBAMazepine free [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.897 | 7,440 |
| 3028415 | carBAMazepine [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.896 | 0 |
| 646891 | Cardiolipin Ab [Measurement] in Serum | LOINC | FALSE |  | 0.894 | 0 |
| 40758717 | OXcarbazepine + 10-Hydroxycarbazepine [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.889 | 0 |
| 3021583 | Cardiolipin Ab [Presence] in Serum | LOINC | TRUE |  | 0.883 | 14,030 |
| 36305992 | Strongyloides stercoralis DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.882 | 0 |
| 646711 | Parvovirus B19 IgM Ab [Measurement] in Serum | LOINC | FALSE |  | 0.880 | 0 |
| 37020300 | Entamoeba histolytica DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.877 | 0 |
| 3005050 | Acylcarnitine [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.876 | 65,010 |
| 37020937 | Giardia lamblia DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.875 | 0 |
| 1175392 | Giardia sp DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.875 | 0 |
| 645568 | Cardiolipin IgG Ab [Measurement] in Serum | LOINC | FALSE |  | 0.874 | 0 |
| 40758329 | Carnitine [Moles/volume] in Body fluid | LOINC | TRUE | umol/L | 0.873 | 0 |
| 3043792 | Cardiolipin Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.872 | 2,320 |
| 40763094 | 10-Hydroxycarbazepine [Mass/volume] in Blood | LOINC | TRUE | mg/L | 0.870 | 0 |
| 646492 | Carnitine [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.870 | 0 |
| 1616599 | Cyclospora cayetanensis DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.870 | 0 |
| 3038191 | Carnitine [Moles/volume] in Urine | LOINC | TRUE | umol/L | 0.869 | 0 |
| 42868763 | Blastocystis hominis DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.867 | 0 |
| 1259863 | Entamoeba hartmanni DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.864 | 0 |
| 36305771 | Cryptosporidium sp DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.863 | 3,220 |
| 1259851 | Entamoeba coli DNA [Presence] in Stool by NAA with probe detection | LOINC | TRUE |  | 0.862 | 0 |
| 3003388 | Carnitine [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.861 | 6,120 |
| 3018524 | Acetylcarnitine (C2) [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.858 | 8,350 |
| 646845 | Carnitine free (C0) [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.857 | 0 |
| 3001690 | Carnitine free (C0) [Moles/volume] in Urine | LOINC | TRUE | umol/L | 0.851 | 0 |
| 3021905 | Carnitine free (C0)/Carnitine.total in Serum or Plasma | LOINC | TRUE | % | 0.850 | 0 |
| 3007766 | Cardiolipin IgG Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.845 | 10,590 |
| 3014435 | Carbamazepine 10,11-Epoxide [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.843 | 0 |
| 3027159 | OXcarbazepine [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.842 | 0 |
| 3048406 | Carbamazepine 10,11-epoxide free [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.841 | 0 |
| 3038126 | Propionylcarnitine (C3) [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.841 | 8,360 |
| 3041117 | Carnitine free (C0) [Moles/volume] in Amniotic fluid | LOINC | TRUE | umol/L | 0.840 | 0 |
| 3038974 | Carnitine esters/Carnitine.free (C0) [Molar ratio] in Serum or Plasma | LOINC | TRUE | 1 | 0.840 | 14,960 |
| 42870532 | Carnitine free (C0) [Moles/volume] in Semen | LOINC | TRUE | umol/L | 0.834 | 0 |
| 3040833 | Carnitine free (C0) [Moles/volume] in Cerebral spinal fluid | LOINC | TRUE | umol/L | 0.833 | 0 |
| 3016754 | Carbamazepine 10,11-Epoxide [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.798 | 7,620 |
| 3019733 | Toxoplasma gondii [Presence] in Stool | LOINC | TRUE |  | 0.795 | 0 |
| 43055077 | 3-Hydroxysuberate [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.792 | 0 |
| 3023894 | Epithelial cells [Presence] in Stool by Light microscopy | LOINC | TRUE |  | 0.756 | 0 |
| 3011954 | Neutrophils [Presence] in Stool | LOINC | TRUE |  | 0.754 | 3,660 |
| 3042694 | Eosinophils [Presence] in Stool by Light microscopy | LOINC | TRUE |  | 0.736 | 80,410 |
| 3043615 | Isospora belli [Presence] in Stool | LOINC | TRUE |  | 0.733 | 3,480 |
| 3053230 | Eosinophils [Presence] in Stool by Wright stain | LOINC | TRUE |  | 0.733 | 1,640 |
| 3041885 | Yeast [Presence] in Stool | LOINC | TRUE |  | 0.732 | 0 |
| 1259712 | Giardia lamblia trophozoites [Presence] in Stool by Microscopy | LOINC | TRUE |  | 0.728 | 0 |
| 1092029 | Giardia lamblia DNA [Presence] in Stool | LOINC | TRUE |  | 0.728 | 0 |
| 1259622 | Giardia lamblia cysts [Presence] in Stool by Microscopy | LOINC | TRUE |  | 0.724 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2906 | f-para-o |  |  | 17041 | 9382 | 100% | name | 100 |  |  | N[2300];A[415] | F -Parasiitit (kval) | Feces | Qualitative test (also semi-quantitative) | Parasites [Presence] in Stool |
| 2907 | f-paranho |  |  | 15618 | 11872 | 100% | name | 100 |  |  | N[3482];A[668] | F -Parasiitit, nukleiinihappo (kval) | Feces |  | Parasites DNA [Presence] in Stool by NAA with probe detection |
| 2908 | p-kardabg | u/ml | u/ml | 4631 | 3607 | 42% | name+unit+values | 0 | [1, 1, 1, 2, 2, 3, 4, 6, 14] | AF[0,10.01] AM[0,10.01] MF[,10] MM[,10] | N[1919];A[258];H[297] | P -Kardiolipiini, IgG-vasta-aineet | Plasma |  | Cardiolipin IgG Ab [Units/volume] in Serum or Plasma |
| 2909 | p-kardabg |  |  | 5411 | 4614 | 49% | name+values | 95.38 | [1, 1, 2, 2, 3, 5, 6, 9, 18] | AF[0,10.22] AM[0,10.25] MF[,10.65] MM[,10.36] | N[1712];A[62];H[48] | P -Kardiolipiini, IgG-vasta-aineet | Plasma |  | Cardiolipin IgG Ab [Units/volume] in Serum or Plasma |
| 2910 | p-kardabm |  |  | 796 | 722 | 41% | name+values | 90.58 | [1, 1, 2, 2, 2, 3, 4, 7, 26] | AF[,11.63] AM[,11.07] | N[93];A[13] | P -Kardiolipiini, IgM-vasta-aineet | Plasma |  | Cardiolipin IgM Ab [Units/volume] in Serum or Plasma |
| 2911 | s-karba | umol/l | umol/l | 3581 | 1194 | 76% | name+unit+values | 0.06 | [18, 22, 25, 28, 30, 33, 35, 39, 44] | AF[19.66,45.26] AM[19.77,45.11] | N[524];A[620];L[113];H[114] | S -Karbamatsepiini | Serum |  | Carbamazepine [Moles/volume] in Serum or Plasma |
| 2912 | s-karba |  |  | 1125 | 643 | 24% | name+values | 59.64 | [18, 22, 26, 28, 30, 32, 34, 38, 42] | AF[19.94,40.4] AM[19.85,41.01] | N[27];A[343];L[136];H[12] | S -Karbamatsepiini | Serum |  | Carbamazepine [Moles/volume] in Serum or Plasma |
| 2913 | s-kardab | titre | titre | 1806 | 298 | 10% | name+unit+values | 0 | [1, 1, 2, 2, 4, 4, 8, 16, 32] | AF[0,0.95] AM[0,0.99] | N[244];A[613];H[672] | S -Kardiolipiini, vasta-aineet | Serum |  | Cardiolipin Ab [Titer] in Serum |
| 2914 | s-kardab |  |  | 15518 | 7535 | 90% | name | 99.41 |  | AF[0,0.98] AM[0,0.99] MF[,1] MM[,1] | N[4266];A[23];H[17] | S -Kardiolipiini, vasta-aineet | Serum |  | Cardiolipin Ab [Units/volume] in Serum |
| 2915 | s-kardabg | u/ml | u/ml | 83 | 64 | 4% | name+unit+values | 0 | [1, 1, 2, 2, 2, 3, 4, 8, 23] |  |  | S -Kardiolipiini, IgG-vasta-aineet | Serum |  | Cardiolipin IgG Ab [Units/volume] in Serum |
| 2916 | s-kardabg |  |  | 1599 | 1429 | 84% | name+values | 95 | [1, 2, 2, 4, 7, 8, 9, 11, 25] | AF[0,13.38] AM[0,13.67] | N[12];A[16] | S -Kardiolipiini, IgG-vasta-aineet | Serum |  | Cardiolipin IgG Ab [Units/volume] in Serum |
| 2917 | s-kardabm |  |  | 1671 | 1528 | 82% | name | 96.53 |  | AF[0,26.6] AM[0,28.79] | N[15];A[31] | S -Kardiolipiini, IgM-vasta-aineet | Serum |  | Cardiolipin IgM Ab [Units/volume] in Serum |
| 2918 | s-karni | umol/l | umol/l | 350 | 114 | 96% | name+unit+values | 0 | [18, 26, 30, 34, 37, 40, 45, 50, 56] |  | N[127];A[50];L[7] | S -Karnitiini | Serum |  | Carnitine [Moles/volume] in Serum or Plasma |
| 2919 | s-karni |  |  | 16 | 15 | 4% | name | 100 |  |  |  | S -Karnitiini | Serum |  | Carnitine [Moles/volume] in Serum or Plasma |
| 2920 | s-karni-v | umol/l | umol/l | 364 | 119 | 98% | name+unit+values | 0 | [12, 17, 20, 22.33, 25, 28, 31, 35, 43] |  | N[107];A[66];L[22];H[12] | S -Karnitiini, vapaa | Serum | Free or unconjugated | Carnitine free [Moles/volume] in Serum or Plasma |
| 2921 | s-karni-v |  |  | 7 | 7 | 2% | name | 100 |  |  |  | S -Karnitiini, vapaa | Serum | Free or unconjugated | Carnitine free [Moles/volume] in Serum or Plasma |
| 2922 | s-ohkarba | umol/l | umol/l | 4339 | 1740 | 84% | name+unit+values | 0.02 | [27, 36, 42, 48, 55, 62, 69, 81, 100] | AF[30.46,155.52] AM[31.94,153.24] | N[1045];A[453];L[231];H[19] | S -Hydroksikarbatsepiini (10-) | Serum |  | 10-Hydroxycarbazepine [Moles/volume] in Serum or Plasma |
| 2923 | s-ohkarba |  |  | 823 | 460 | 16% | name+values | 53.95 | [25, 34, 41, 48, 54, 60, 70, 85, 105] | AF[30.39,127.37] AM[31.9,130.6] | N[7];A[226];L[39] | S -Hydroksikarbatsepiini (10-) | Serum |  | 10-Hydroxycarbazepine [Moles/volume] in Serum or Plasma |
| 2924 | s-parvabg | titre | titre | 561 | 470 | 18% | name+unit+values | 0 | [200, 400, 800, 800, 800, 1600, 1600, 1600, 1600] |  | N[59];A[19] | S -Parvovirus, IgG-vasta-aineet | Serum |  | Parvovirus B19 IgG Ab [Titer] in Serum |
| 2925 | s-parvabg |  |  | 2218 | 1740 | 70% | name+values | 92.11 | [4.6, 10, 27, 46.7, 200, 400, 800, 1600, 1600] | AF[0,3.08] | N[391];A[130];H[44] | S -Parvovirus, IgG-vasta-aineet | Serum |  | Parvovirus B19 IgG Ab [Units/volume] in Serum |
| 2926 | s-parvabm |  |  | 3154 | 2543 | 100% | name | 99.49 |  |  | N[435];A[20] | S -Parvovirus, IgM-vasta-aineet | Serum |  | Parvovirus B19 IgM Ab [Presence] in Serum |
| 2927 | s-parvnho |  |  | 223 | 199 | 100% | name | 100 |  |  | N[54] | S -Parvovirus, nukleiinihappo (kval) | Serum |  | Parvovirus B19 DNA [Presence] in Serum by NAA with probe detection |

