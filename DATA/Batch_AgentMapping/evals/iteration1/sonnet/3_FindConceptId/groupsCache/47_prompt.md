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
Here is group 47.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3020460 | C reactive protein [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 1.000 | 19,578,100 |
| 3010156 | C reactive protein [Mass/volume] in Serum or Plasma by High sensitivity method | LOINC | TRUE | mg/L | 1.000 | 6,953,000 |
| 3006906 | Calcium [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 1.000 | 385,861,400 |
| 3015377 | Calcium [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 1.000 | 6,801,420 |
| 3003785 | Carcinoembryonic Ag [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 1.000 | 2,311,620 |
| 3039162 | Centromere protein B Ab [Units/volume] in Serum | LOINC | TRUE | [arb'U] | 1.000 | 340,150 |
| 3014576 | Chloride [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 1.000 | 394,272,380 |
| 3000620 | Complement C3 [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 1.000 | 1,461,830 |
| 3017766 | Complement C4 [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 1.000 | 1,555,450 |
| 3001186 | Copper [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 1.000 | 10,320 |
| 3007220 | Creatine kinase [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 1.000 | 25,107,120 |
| 3022126 | Complement C3b [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.966 | 0 |
| 1091617 | C reactive protein [Mass/volume] in Serum, Plasma or Blood | LOINC | TRUE | mg/L | 0.966 | 0 |
| 40761055 | Complement C4c [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.965 | 2,670 |
| 3000581 | Complement C3c [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.964 | 12,770 |
| 46235783 | Chloride [Moles/volume] in Serum, Plasma or Blood | LOINC | TRUE | mmol/L | 0.955 | 1,125,480 |
| 3005791 | Eosinophil cationic protein (ECP) [Mass/volume] in Serum | LOINC | TRUE | ug/L | 0.948 | 44,250 |
| 3021348 | Complement C4 [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[arb'U]/L | 0.948 | 11,060 |
| 42529202 | Carcinoembryonic Ag [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | ug/L | 0.945 | 516,400 |
| 46234781 | Complement C4 [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.940 | 0 |
| 42529528 | Centromere protein B Ab [Units/volume] in Serum by Line blot | LOINC | TRUE | [arb'U] | 0.935 | 0 |
| 3045762 | Complement C3d [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.933 | 1,620 |
| 3027126 | Copper [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.932 | 302,810 |
| 42870365 | C reactive protein [Mass/volume] in Blood by High sensitivity method | LOINC | TRUE | mg/L | 0.931 | 2,422,920 |
| 3029790 | Creatine kinase.MB [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.931 | 756,270 |
| 648944 | Centromere protein B Ab [Measurement] in Serum | LOINC | FALSE |  | 0.925 | 0 |
| 37208623 | Complement C3 nephritic factor mass concentration in serum | SNOMED | TRUE |  | 0.924 | 0 |
| 3034141 | Complement C3a [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.923 | 7,860 |
| 46234771 | C reactive protein [Moles/volume] in Serum or Plasma by High sensitivity method | LOINC | TRUE | nmol/L | 0.921 | 1,340 |
| 3015531 | Creatine kinase.macromolecular [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.919 | 0 |
| 3009813 | C3 nephritic factor [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.919 | 1,020 |
| 3013735 | Carcinoembryonic Ag [Mass/volume] in Body fluid | LOINC | TRUE | ug/L | 0.918 | 88,120 |
| 46234770 | C reactive protein [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.918 | 0 |
| 3039576 | Calcium [Mass/volume] in Serum or Plasma --baseline | LOINC | TRUE | mg/L | 0.916 | 0 |
| 3001793 | Complement C2 [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.916 | 8,240 |
| 3027665 | Carcinoembryonic Ag [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.915 | 0 |
| 3040757 | Calcium [Moles/volume] in Serum or Plasma --baseline | LOINC | TRUE | mmol/L | 0.912 | 0 |
| 649040 | Complement C4 [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.909 | 0 |
| 3002818 | Complement C1s [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.907 | 0 |
| 37208622 | Complement C3 nephritic factor mass concentration in plasma | SNOMED | TRUE |  | 0.907 | 0 |
| 3013444 | Carcinoembryonic Ag [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[iU]/L | 0.907 | 37,600 |
| 3017692 | Complement C5 [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.904 | 1,420 |
| 3021347 | Calcium.ionized [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.904 | 1,440,160 |
| 648940 | C reactive protein [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.900 | 0 |
| 3045531 | Complement C3 and C4 panel [Mass/volume] - Serum or Plasma | LOINC | TRUE |  | 0.900 | 5,670 |
| 647668 | Carcinoembryonic Ag [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.897 | 0 |
| 3002695 | Complement C4 [Mass/volume] in Body fluid | LOINC | TRUE | mg/L | 0.896 | 0 |
| 36031874 | Copper free [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.894 | 0 |
| 3009804 | Carcinoembryonic Ag [Mass/volume] in Pleural fluid | LOINC | TRUE | ug/L | 0.893 | 33,930 |
| 3042239 | Centromere protein B Ab [Presence] in Serum | LOINC | TRUE |  | 0.892 | 6,120 |
| 3038026 | Centromere Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.892 | 105,230 |
| 647455 | Calcium [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.891 | 0 |
| 3004689 | Complement C3 [Mass/volume] in Body fluid | LOINC | TRUE | mg/L | 0.890 | 0 |
| 3027694 | Calcium.ionized [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.889 | 1,648,920 |
| 3051387 | C reactive protein [Mass/volume] in Capillary blood | LOINC | TRUE | mg/L | 0.889 | 164,060 |
| 3009576 | C4 nephritic factor [Mass/volume] in Serum or Plasma | LOINC | TRUE |  | 0.888 | 0 |
| 1469985 | C reactive protein [Mass/volume] in Serum, Plasma or Blood by Rapid immunoassay | LOINC | TRUE | mg/L | 0.888 | 0 |
| 3018572 | Chloride [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.888 | 6,720,790 |
| 42529527 | Centromere protein A Ab [Units/volume] in Serum by Line blot | LOINC | TRUE | 10*3.[arb'U]/L | 0.887 | 3,020 |
| 3051339 | Copper [Moles/volume] in Blood | LOINC | TRUE | umol/L | 0.887 | 0 |
| 3023980 | Creatine kinase [Enzymatic activity/volume] in Body fluid | LOINC | TRUE | U/L | 0.886 | 85,240 |
| 3005162 | Calcium [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.885 | 5,232,020 |
| 3028766 | C reactive protein [Titer] in Serum or Plasma | LOINC | TRUE | 1 | 0.881 | 59,270 |
| 1616377 | Carcinoembryonic Ag [Mass/volume] in Aspirate | LOINC | TRUE | ug/L | 0.881 | 0 |
| 3035320 | C reactive protein [Mass/volume] in Body fluid | LOINC | TRUE | mg/L | 0.879 | 3,540,080 |
| 3042038 | Carcinoembryonic Ag [Mass/volume] in Peritoneal fluid | LOINC | TRUE | ug/L | 0.878 | 6,280 |
| 37208555 | Creatine kinase enzyme activity in serum | SNOMED | TRUE |  | 0.874 | 0 |
| 37208554 | Creatine kinase enzyme activity in plasma | SNOMED | TRUE |  | 0.874 | 0 |
| 3009024 | Chloride [Moles/volume] in Specimen | LOINC | TRUE | mmol/L | 0.873 | 34,820 |
| 3032503 | Calcium [Mass/volume] in Blood | LOINC | TRUE | mg/L | 0.872 | 172,730 |
| 3040485 | Calcium [Mass/volume] in Serum or Plasma --pre XXX challenge | LOINC | TRUE | mg/L | 0.871 | 0 |
| 3000531 | Carcinoembryonic Ag [Mass/volume] in Semen | LOINC | TRUE | ug/L | 0.871 | 0 |
| 37474106 | Centromere protein B antibody arbitrary concentration in serum | SNOMED | FALSE |  | 0.870 | 0 |
| 3013806 | Calcium [Moles/volume] in Specimen | LOINC | TRUE | mmol/L | 0.870 | 30,270 |
| 3000965 | C reactive protein [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.870 | 131,460 |
| 3008994 | Creatine kinase.BB [Enzymatic activity/volume] in Serum or Plasma by Electrophoresis | LOINC | TRUE | U/L | 0.869 | 10,080 |
| 3016070 | Creatine kinase.MB [Enzymatic activity/volume] in Serum or Plasma by Electrophoresis | LOINC | TRUE | U/L | 0.867 | 42,220 |
| 3016913 | Creatine kinase.MM [Enzymatic activity/volume] in Serum or Plasma by Electrophoresis | LOINC | TRUE | U/L | 0.866 | 10,080 |
| 3043948 | Calcium [Moles/volume] in Serum or Plasma --pre XXX challenge | LOINC | TRUE | mmol/L | 0.866 | 0 |
| 3021993 | C3 nephritic factor [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[arb'U]/L | 0.865 | 0 |
| 3005785 | Creatine kinase.MB [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.863 | 8,158,990 |
| 3005674 | Calcium/Protein [Mass Ratio] in Serum or Plasma | LOINC | TRUE |  | 0.863 | 0 |
| 36303542 | Calcium goal [Mass/volume] Serum or Plasma | LOINC | TRUE |  | 0.861 | 0 |
| 3032543 | Calcium [Moles/volume] in Venous blood | LOINC | TRUE | mmol/L | 0.857 | 0 |
| 3004064 | Calcium [Moles/volume] corrected for total protein in Serum or Plasma | LOINC | TRUE | mmol/L | 0.857 | 439,500 |
| 3017779 | Centromere IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.857 | 14,500 |
| 3026798 | Calcium/Sodium [Mass Ratio] in Serum or Plasma | LOINC | TRUE |  | 0.856 | 0 |
| 3020059 | Calcium [Moles/volume] corrected for albumin in Serum or Plasma | LOINC | TRUE | mmol/L | 0.855 | 2,606,180 |
| 3048718 | Copper [Moles/volume] in Body fluid | LOINC | TRUE | umol/L | 0.854 | 0 |
| 3021311 | Cobalt [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.850 | 0 |
| 3035285 | Chloride [Moles/volume] in Venous blood | LOINC | TRUE | mmol/L | 0.849 | 4,788,950 |
| 3039964 | Chloride [Moles/volume] in Capillary blood | LOINC | TRUE | mmol/L | 0.845 | 78,560 |
| 37474105 | Centromere protein B antibody in serum semi-quantitative result | SNOMED | FALSE |  | 0.844 | 0 |
| 3005389 | Copper [Moles/volume] in Specimen | LOINC | TRUE | umol/L | 0.844 | 0 |
| 40759853 | Centromere protein B Ab [Presence] in Serum by Immunoblot | LOINC | TRUE |  | 0.842 | 0 |
| 3031248 | Chloride [Moles/volume] in Arterial blood | LOINC | TRUE | mmol/L | 0.841 | 534,400 |
| 3034254 | C reactive protein [Quintile] in Serum or Plasma by High sensitivity method | LOINC | TRUE |  | 0.840 | 5,440 |
| 36031387 | Copper free [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.839 | 2,360 |
| 3013194 | Chloride [Moles/volume] in Body fluid | LOINC | TRUE | mmol/L | 0.838 | 350,670 |
| 40762274 | C reactive protein [Mass/volume] in Cerebral spinal fluid by High sensitivity method | LOINC | TRUE | mg/L | 0.837 | 0 |
| 3007733 | Chloride [Moles/volume] in Urine | LOINC | TRUE | mmol/L | 0.834 | 1,267,800 |
| 3052662 | Ceruloplasmin [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.830 | 0 |
| 647778 | C3 nephritic factor [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.830 | 0 |
| 40760208 | Eosinophil cationic protein (ECP) [Mass/volume] in Nasal fluid | LOINC | TRUE | ug/L | 0.829 | 0 |
| 3045177 | Copper [Moles/volume] in Urine | LOINC | TRUE | umol/L | 0.826 | 0 |
| 40757500 | Chloride [Moles/volume] in Serum or Plasma --post dialysis | LOINC | TRUE | mmol/L | 0.821 | 6,590 |
| 4195183 | Complement component 3 nephritic factor measurement | SNOMED | TRUE |  | 0.808 | 0 |
| 3019696 | Complement C4 [Mass/volume] in Synovial fluid | LOINC | TRUE | g/L | 0.808 | 0 |
| 3965552 | Eosinophil derived neurotoxin [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.740 | 0 |
| 1259672 | Eosinophil derived neurotoxin [Mass/volume] in Serum by Immunoassay | LOINC | TRUE | ug/L | 0.734 | 0 |
| 3016604 | IgE [Mass/volume] in Serum | LOINC | TRUE | ug/L | 0.729 | 334,980 |
| 3013115 | Eosinophils [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.711 | 255,264,390 |
| 3032084 | Eosinophils [#/volume] in Body fluid | LOINC | TRUE | 10*9/L | 0.691 | 1,335,220 |
| 3000374 | Elastase.pancreatic [Mass/volume] in Serum | LOINC | TRUE | ug/L | 0.690 | 7,030 |
| 3004185 | IgE.monoclonal [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.690 | 0 |
| 3007675 | Apolipoprotein E [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.683 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1224 | s-c3 | g/l | g/l | 11698 | 7171 | 97% | name+unit+values | 0 | [0.78, 0.91, 0.99, 1.06, 1.14, 1.22, 1.31, 1.41, 1.57] | AF[0.69,1.42] AM[0.69,1.42] MF[0.55,1.48] MM[0.52,1.49] | N[4199];A[1240];L[404];H[1252] | S -Komplementti C3 | Serum |  | Complement C3 [Mass/volume] in Serum or Plasma |
| 1225 | s-c3 |  |  | 397 | 328 | 3% | name+values | 44.33 | [0.83, 0.96, 1.01, 1.06, 1.15, 1.24, 1.3, 1.41, 1.59] | AF[0.7,1.43] AM[0.7,1.43] | A[93] | S -Komplementti C3 | Serum |  | Complement C3 [Mass/volume] in Serum or Plasma |
| 1226 | s-c3h | g/l | g/l | 7 | 7 | 100% | name+unit | 0 |  |  |  |  | Serum |  | Complement C3 nephritic factor [Mass/volume] in Serum |
| 1227 | s-c4 | g/l | g/l | 11512 | 7027 | 96% | name+unit+values | 0 | [0.11, 0.14, 0.17, 0.2, 0.22, 0.25, 0.27, 0.3, 0.35] | AF[0.12,0.35] AM[0.12,0.35] MF[0.12,0.41] MM[0.12,0.41] | N[4404];A[994];L[737];H[687] | S -Komplementti C4 | Serum |  | Complement C4 [Mass/volume] in Serum or Plasma |
| 1228 | s-c4 |  |  | 527 | 369 | 4% | name+values | 58.44 | [0.11, 0.15, 0.18, 0.2, 0.22, 0.24, 0.26, 0.27, 0.31] | AF[0.12,0.36] AM[0.12,0.36] | N[16];A[117];L[67] | S -Komplementti C4 | Serum |  | Complement C4 [Mass/volume] in Serum or Plasma |
| 1229 | s-c4h | g/l | g/l | 7 | 7 | 100% | name+unit | 0 |  |  |  |  | Serum |  | Complement C4 nephritic factor [Mass/volume] in Serum |
| 1230 | s-ca | g/l | g/l | 13 | 10 | 0% | name+unit | 0 |  |  | N[13] | S -Kalsium | Serum |  | Calcium [Mass/volume] in Serum or Plasma |
| 1231 | s-ca | mmol/l | mmol/l | 24988 | 19293 | 99% | name+unit+values | 0 | [2.22, 2.26, 2.3, 2.32, 2.35, 2.37, 2.4, 2.43, 2.48] | AF[2.15,2.51] AM[2.15,2.51] MF[2.15,2.57] MM[2.15,2.6] | N[11730];A[205];L[400];H[1172] | S -Kalsium | Serum |  | Calcium [Moles/volume] in Serum or Plasma |
| 1232 | s-cea | ug/l | ug/l | 95573 | 24900 | 79% | name+unit+values | 0 | [1.1, 1.4, 1.7, 2, 2.4, 3, 4, 6.2, 16.7] | AF[0,4.56] AM[0,4.43] MF[0,4.97] MM[0,4.98] | N[24265];A[18305];H[8101];HH[21] | S -Karsinoembryonaalinen antigeeni | Serum |  | Carcinoembryonic Ag [Mass/volume] in Serum or Plasma |
| 1233 | s-cea |  |  | 25748 | 9456 | 21% | name | 100 |  | AF[0,4.83] AM[0,4.74] MF[0,5] MM[0,4.94] | N[13499];A[200] | S -Karsinoembryonaalinen antigeeni | Serum |  | Carcinoembryonic Ag [Mass/volume] in Serum or Plasma |
| 1234 | s-cenp | u/ml | u/ml | 17 | 12 | 5% | name+unit | 0 |  |  |  |  | Serum |  | Centromere protein B Ab [Units/volume] in Serum |
| 1235 | s-cenp |  |  | 332 | 293 | 95% | name | 100 |  | AF[,7] AM[,7] | A[22] |  | Serum |  | Centromere protein B Ab [Units/volume] in Serum |
| 1236 | s-ck | u/l | u/l | 12713 | 9676 | 99% | name+unit+values | 0 | [55, 69, 81, 94, 109, 128, 154, 197, 289] | AF[34.69,209.64] AM[40.61,292.84] MF[32.86,211.43] | N[3865];A[206];L[214];H[1393] | S -Kreatiinikinaasi | Serum |  | Creatine kinase [Enzymatic activity/volume] in Serum or Plasma |
| 1237 | s-ck |  |  | 104 | 101 | 1% | name | 48.08 |  | AF[32.2,200.67] AM[24,242.14] | N[7];A[14];L[27] | S -Kreatiinikinaasi | Serum |  | Creatine kinase [Enzymatic activity/volume] in Serum or Plasma |
| 1238 | s-cl | mmol/l | mmol/l | 213 | 128 | 100% | name+unit+values | 0 | [98, 100, 101, 102, 103, 104, 105, 106, 108] | AF[98.81,111] AM[98.83,111] | N[68];A[6];L[13] | S -Kloridi | Serum | Clearance | Chloride [Moles/volume] in Serum or Plasma |
| 1239 | s-crp | mg/l | mg/l | 165840 | 81134 | 54% | name+unit+values | 0 | [1, 2, 4.42, 7, 10, 14, 20, 32, 57] | AF[0.02,7.99] AM[0.02,8.22] MF[0,9.72] MM[0,9.57] | N[22169];A[2832];H[88820];HH[7] | S -C-reaktiivinen proteiini | Serum |  | C reactive protein [Mass/volume] in Serum or Plasma |
| 1240 | s-crp |  |  | 138902 | 72551 | 46% | name | 100 |  | AF[0,8.92] AM[0,9] MF[0,9.84] MM[0,9.83] | N[24228];A[13];L[42];H[61] | S -C-reaktiivinen proteiini | Serum |  | C reactive protein [Mass/volume] in Serum or Plasma |
| 1241 | s-cu | umol/l | umol/l | 1718 | 1300 | 92% | name+unit+values | 0 | [11.5, 13, 13.9, 14.9, 15.8, 16.76, 17.9, 19.4, 22] | AF[11.62,25.56] AM[10.86,22.76] | N[581];A[173];L[66];H[30] | S -Kupari | Serum |  | Copper [Moles/volume] in Serum or Plasma |
| 1242 | s-cu |  |  | 155 | 135 | 8% | name+values | 44.52 | [11.8, 13.3, 14.3, 16, 17, 18, 20.7, 22.8, 25.9] | AF[12.15,25.14] | A[22];H[8] | S -Kupari | Serum |  | Copper [Moles/volume] in Serum or Plasma |
| 1243 | s-ecp | mg/l | mg/l | 11 | 11 | 0% | name+unit | 0 |  |  |  | S -Eosinofiilisten granulosyyttien kationinen proteiini | Serum |  | Eosinophil cationic protein [Mass/volume] in Serum |
| 1244 | s-ecp | ug/l | ug/l | 5078 | 1992 | 96% | name+unit+values | 0.02 | [6.8, 9.5, 12, 14.8, 17.5, 20.6, 24.7, 31, 43.2] | AF[0,15.95] AM[0,15.98] MF[0,15.99] MM[,15.93] | N[931];A[1108];H[1743] | S -Eosinofiilisten granulosyyttien kationinen proteiini | Serum |  | Eosinophil cationic protein [Mass/volume] in Serum |
| 1245 | s-ecp |  |  | 208 | 163 | 4% | name+values | 66.35 | [6.2, 9.2, 11.5, 13.9, 15.4, 19.8, 26, 29.3, 44.7] | AF[0,15.76] AM[0,15.74] | N[47];A[19];H[22] | S -Eosinofiilisten granulosyyttien kationinen proteiini | Serum |  | Eosinophil cationic protein [Mass/volume] in Serum |
| 1246 | s-hcrp | mg/l | mg/l | 6473 | 5098 | 52% | name+unit+values | 0 | [0.5, 0.7, 1, 1.4, 1.8, 2.3, 3.1, 4.4, 7.3] | AF[,3] | H[1975] |  | Serum |  | C reactive protein [Mass/volume] in Serum or Plasma by High sensitivity method |
| 1247 | s-hcrp |  |  | 5999 | 4767 | 48% | name | 100 |  | AF[,3] AM[,3] MF[,3] |  |  | Serum |  | C reactive protein [Mass/volume] in Serum or Plasma by High sensitivity method |
| 1248 | s-ucrp | mg/l | mg/l | 3231 | 1928 | 88% | name+unit+values | 0 | [0.4, 0.6, 1, 1.4, 1.9, 2.8, 4.2, 6.4, 10] | AF[,3] | A[1278] |  | Serum |  | C reactive protein [Mass/volume] in Serum or Plasma by High sensitivity method |
| 1249 | s-ucrp |  |  | 422 | 361 | 12% | name+values | 45.97 | [1, 1, 1, 2, 2, 3, 4, 5, 7] | AF[,3] | A[81] |  | Serum |  | C reactive protein [Mass/volume] in Serum or Plasma by High sensitivity method |

