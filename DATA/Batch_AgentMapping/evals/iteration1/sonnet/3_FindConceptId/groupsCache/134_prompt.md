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
Here is group 134.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3005082 | Progesterone [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 1.000 | 47,990 |
| 3021440 | Promyelocytes/Leukocytes in Blood | LOINC | TRUE | % | 1.000 | 7,261,480 |
| 3020876 | Protein [Mass/time] in 24 hour Urine | LOINC | TRUE | g/(24.h) | 1.000 | 1,339,360 |
| 3037121 | Protein [Mass/volume] in Urine | LOINC | TRUE | mg/L | 1.000 | 18,259,490 |
| 3019473 | Protein [Mass/volume] in Cerebral spinal fluid | LOINC | TRUE | mg/L | 1.000 | 750,640 |
| 3033926 | Protein [Mass/volume] in Peritoneal dialysis fluid | LOINC | TRUE | g/L | 1.000 | 19,610 |
| 3002331 | Protein [Mass/volume] in Peritoneal fluid | LOINC | TRUE | g/L | 1.000 | 101,760 |
| 3003434 | Protein [Mass/volume] in Pleural fluid | LOINC | TRUE | g/L | 1.000 | 140,500 |
| 3036670 | Protein [Mass/volume] in Synovial fluid | LOINC | TRUE | g/L | 1.000 | 65,100 |
| 3020630 | Protein [Mass/volume] in Serum or Plasma | LOINC | TRUE | g/L | 1.000 | 233,663,530 |
| 3014051 | Protein [Presence] in Urine by Test strip | LOINC | TRUE |  | 1.000 | 73,560,830 |
| 3019077 | Protein [Presence] in 24 hour Urine by Test strip | LOINC | TRUE |  | 0.943 | 1,410 |
| 3011705 | Protein [Mass/volume] in 24 hour Urine | LOINC | TRUE | mg/L | 0.941 | 1,065,270 |
| 3033812 | Protein [Mass/time] in 12 hour Urine | LOINC | TRUE | g/(24.h) | 0.937 | 0 |
| 40760845 | Protein [Presence] in Urine by Automated test strip | LOINC | TRUE |  | 0.935 | 3,715,660 |
| 40762085 | Protein [Mass/time] in 18 hour Urine | LOINC | TRUE | g/(24.h) | 0.931 | 0 |
| 3040816 | Protein [Mass/time] in 1 hour Urine | LOINC | TRUE | g/(24.h) | 0.929 | 0 |
| 3015201 | Protein [Mass/volume] in Dialysis fluid | LOINC | TRUE | g/L | 0.928 | 1,150 |
| 37174200 | Protein mass concentration in pleural fluid | SNOMED | TRUE |  | 0.919 | 0 |
| 42529227 | Progesterone [Moles/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | nmol/L | 0.919 | 0 |
| 3028250 | Protein [Mass/time] in 6 hour Urine | LOINC | TRUE | g/(24.h) | 0.916 | 151,250 |
| 3017756 | Protein [Units/volume] in Urine | LOINC | TRUE | 10*3.[arb'U]/L | 0.915 | 999,130 |
| 3035074 | Protein [Mass/volume] in Peritoneal dialysis fluid --3rd specimen | LOINC | TRUE | g/L | 0.908 | 0 |
| 3013150 | Protein [Mass/volume] in Peritoneal dialysis fluid --6th specimen | LOINC | TRUE | g/L | 0.908 | 0 |
| 3009348 | Protein [Mass/volume] in Peritoneal dialysis fluid --5th specimen | LOINC | TRUE | g/L | 0.906 | 0 |
| 3027144 | Progesterone [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.905 | 1,865,960 |
| 3052251 | Progesterone [Moles/volume] in Serum or Plasma --baseline | LOINC | TRUE | nmol/L | 0.905 | 0 |
| 3019982 | Protein [Mass/volume] in Peritoneal dialysis fluid --4th specimen | LOINC | TRUE | g/L | 0.903 | 0 |
| 3034774 | Protein [Mass/volume] in Peritoneal dialysis fluid --2nd specimen | LOINC | TRUE | g/L | 0.899 | 0 |
| 3035433 | Protein [Mass/volume] in Peritoneal dialysis fluid --8th specimen | LOINC | TRUE | g/L | 0.897 | 0 |
| 3017810 | Protein [Mass/volume] in Peritoneal dialysis fluid --7th specimen | LOINC | TRUE | g/L | 0.897 | 0 |
| 3017817 | Protein [Mass] in Urine collected for unspecified duration | LOINC | TRUE | g | 0.894 | 7,700 |
| 46234960 | Protein [Mass/volume] in Cerebral spinal fluid --3rd tube | LOINC | TRUE | kg/L | 0.892 | 0 |
| 3020738 | Protein Fractions [Interpretation] in 24 hour Urine by Electrophoresis | LOINC | TRUE |  | 0.891 | 50,620 |
| 3027225 | Protein nitrogen [Mass/time] in 24 hour Urine | LOINC | TRUE | g/(24.h) | 0.889 | 0 |
| 3039271 | Protein [Mass/time] in 12 hour Urine --resting | LOINC | TRUE | g/(24.h) | 0.889 | 0 |
| 46234959 | Protein [Mass/volume] in Cerebral spinal fluid --2nd tube | LOINC | TRUE | kg/L | 0.887 | 0 |
| 3005897 | Protein [Mass/volume] in Urine by Test strip | LOINC | TRUE | mg/L | 0.886 | 129,934,090 |
| 37208677 | Protein mass concentration in urine | SNOMED | TRUE |  | 0.886 | 0 |
| 3035511 | Protein [Mass/volume] in Urine collected for unspecified duration | LOINC | TRUE | mg/L | 0.886 | 154,850 |
| 3001237 | Protein [Mass/volume] in 12 hour Urine | LOINC | TRUE | mg/L | 0.885 | 39,890 |
| 1469680 | Protein [Mass/volume] in Blood | LOINC | TRUE | g/L | 0.885 | 0 |
| 3045121 | Protein [Mass/volume] in Pericardial fluid | LOINC | TRUE | g/L | 0.885 | 5,120 |
| 3023316 | Promyelocytes/Leukocytes in Body fluid | LOINC | TRUE | % | 0.884 | 7,400 |
| 3040443 | Protein [Mass/time] in 12 hour Urine --upright | LOINC | TRUE | g/(24.h) | 0.884 | 0 |
| 3037185 | Protein [Presence] in Urine | LOINC | TRUE |  | 0.883 | 38,093,470 |
| 37171137 | Protein mass concentration in 24 hr urine | SNOMED | TRUE |  | 0.883 | 0 |
| 46235202 | Protein [Mass/volume] in Cerebral spinal fluid --4th tube | LOINC | TRUE | kg/L | 0.880 | 0 |
| 21494890 | Protein electrophoresis panel - 24 hour Urine | LOINC | TRUE |  | 0.880 | 2,370 |
| 3004268 | Protein electrophoresis panel - Cerebral spinal fluid | LOINC | TRUE |  | 0.879 | 1,280 |
| 46234958 | Protein [Mass/volume] in Cerebral spinal fluid --1st tube | LOINC | TRUE | g/L | 0.878 | 0 |
| 3006670 | Protein Fractions [Interpretation] in Cerebral spinal fluid by Electrophoresis | LOINC | TRUE |  | 0.878 | 4,800 |
| 647761 | Protein [Measurement] in Urine | LOINC | FALSE |  | 0.876 | 0 |
| 3026692 | Albumin [Mass/volume] in Peritoneal fluid | LOINC | TRUE | g/L | 0.874 | 117,040 |
| 3007822 | Protein Fractions [Interpretation] in Urine by Electrophoresis | LOINC | TRUE |  | 0.872 | 126,280 |
| 3002997 | Globulin [Mass/volume] in Peritoneal fluid | LOINC | TRUE | g/L | 0.867 | 0 |
| 3017181 | Myelocytes/Leukocytes in Blood | LOINC | TRUE | % | 0.867 | 7,261,480 |
| 3044927 | Protein electrophoresis panel - Urine | LOINC | TRUE |  | 0.864 | 10,820 |
| 3023530 | 17-Hydroxyprogesterone [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.862 | 3,310 |
| 3020057 | Protein [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 0.861 | 1,940 |
| 3002179 | Metamyelocytes/Leukocytes in Blood | LOINC | TRUE | % | 0.860 | 8,706,620 |
| 3035956 | Protein Fractions [Interpretation] in Serum or Plasma by Electrophoresis | LOINC | TRUE |  | 0.859 | 915,250 |
| 3014695 | Myeloblasts/Leukocytes in Blood | LOINC | TRUE | % | 0.858 | 0 |
| 3048591 | Protein fractions 3 panel - Serum or Plasma | LOINC | TRUE |  | 0.857 | 0 |
| 37169147 | Protein, total mass concentration in CSF | SNOMED | TRUE |  | 0.856 | 0 |
| 3048240 | Protein Fractions [Interpretation] in 24 hour Urine by Electrophoresis Narrative | LOINC | TRUE |  | 0.856 | 11,630 |
| 3029872 | Protein [Mass/volume] in Urine by Automated test strip | LOINC | TRUE | mg/L | 0.853 | 1,383,240 |
| 3011587 | Promyelocytes/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.852 | 888,630 |
| 3034213 | Progesterone [Mass/volume] in Serum or Plasma --baseline | LOINC | TRUE | g/L | 0.849 | 0 |
| 3030028 | Progesterone [Moles/volume] in Serum or Plasma --1st specimen post XXX challenge | LOINC | TRUE | nmol/L | 0.848 | 0 |
| 3029937 | Albumin [Presence] in Urine by Test strip | LOINC | TRUE |  | 0.848 | 535,060 |
| 645424 | Progesterone [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.848 | 0 |
| 3027984 | Protein [Mass/volume] in Specimen | LOINC | TRUE | g/L | 0.845 | 26,960 |
| 3000242 | Tau protein [Mass/volume] in Cerebral spinal fluid | LOINC | TRUE | ng/L | 0.845 | 0 |
| 3045768 | Protein and Glucose panel [Mass/volume] - Cerebral spinal fluid | LOINC | TRUE |  | 0.844 | 0 |
| 3005184 | Globulin [Mass/volume] in Cerebral spinal fluid | LOINC | TRUE | g/L | 0.843 | 0 |
| 3005029 | Protein [Mass/volume] in Body fluid | LOINC | TRUE | g/L | 0.843 | 485,620 |
| 3004588 | Protein electrophoresis panel - Serum or Plasma | LOINC | TRUE |  | 0.843 | 76,920 |
| 3010774 | Pregnenolone [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.842 | 0 |
| 37208676 | Protein mass concentration in serum | SNOMED | TRUE |  | 0.842 | 0 |
| 3000187 | Globulin [Mass/volume] in Pleural fluid | LOINC | TRUE | g/L | 0.842 | 0 |
| 42529226 | Progesterone [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | ug/L | 0.841 | 15,450 |
| 3011544 | Albumin [Mass/volume] in Pleural fluid | LOINC | TRUE | g/L | 0.839 | 41,740 |
| 3036416 | Protein.monoclonal [Mass/volume] in Urine | LOINC | TRUE | mg/L | 0.836 | 40,520 |
| 3049874 | Protein Fractions [Interpretation] in Urine by Electrophoresis Narrative | LOINC | TRUE |  | 0.835 | 39,440 |
| 3049204 | Protein Fractions [Interpretation] in Cerebral spinal fluid by Electrophoresis Narrative | LOINC | TRUE |  | 0.834 | 0 |
| 3024561 | Albumin [Mass/volume] in Serum or Plasma | LOINC | TRUE | g/L | 0.832 | 246,772,240 |
| 3025380 | Albumin [Mass/volume] in Synovial fluid | LOINC | TRUE | g/L | 0.829 | 1,219,680 |
| 3019361 | Globulin [Mass/volume] in Synovial fluid | LOINC | TRUE | g/L | 0.828 | 0 |
| 3022709 | Promyelocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.826 | 1,606,090 |
| 37208675 | Protein mass concentration in plasma | SNOMED | TRUE |  | 0.825 | 0 |
| 1616736 | Protein/Creatinine Qualitative in Urine by Test strip | LOINC | TRUE |  | 0.824 | 0 |
| 1761396 | Protein fractions.oligoclonal bands panel - Serum and CSF by Isoelectric focusing | LOINC | TRUE |  | 0.821 | 0 |
| 3004923 | Protein C [Mass/volume] in Plasma | LOINC | TRUE |  | 0.821 | 58,160 |
| 3009261 | Glucose [Presence] in Urine by Test strip | LOINC | TRUE |  | 0.817 | 19,218,720 |
| 36660607 | Microalbumin [Presence] in Urine by Test strip | LOINC | TRUE |  | 0.817 | 0 |
| 3001510 | Protein [Mass/volume] in Amniotic fluid | LOINC | TRUE | g/L | 0.817 | 1,190 |
| 3034212 | Protein Fractions [Interpretation] in Urine by Immunofixation | LOINC | TRUE |  | 0.816 | 40,640 |
| 3048263 | Protein Fractions [Interpretation] in Serum or Plasma by Electrophoresis Narrative | LOINC | TRUE |  | 0.814 | 122,040 |
| 1091125 | Protein.monoclonal [Mass/volume] in Serum or Plasma | LOINC | TRUE | g/L | 0.811 | 0 |
| 3031114 | Protein.monoclonal/Protein.total in 24 hour Urine by Electrophoresis | LOINC | TRUE | % | 0.810 | 282,640 |
| 36768344 | Promyelocytes | Cancer Modifier | TRUE |  | 0.807 | 0 |
| 3035768 | Promonocytes/Leukocytes in Blood | LOINC | TRUE | % | 0.806 | 191,190 |
| 3031190 | Immunoelectrophoresis panel - 24 hour Urine | LOINC | TRUE |  | 0.805 | 2,000 |
| 3038222 | Protein Fractions [Interpretation] in Serum or Plasma by Immunofixation | LOINC | TRUE |  | 0.802 | 300,300 |
| 43055411 | Protein.monoclonal/Protein.total [Pure mass fraction] in 24 hour Urine by Electrophoresis | LOINC | TRUE |  | 0.795 | 0 |
| 1001530 | Calprotectin [Mass/volume] in Synovial fluid | LOINC | TRUE | mg/L | 0.791 | 0 |
| 3008366 | Immunoelectrophoresis panel - Urine | LOINC | TRUE |  | 0.787 | 14,550 |
| 3032070 | Protein Fractions [Interpretation] in Serum or Plasma | LOINC | TRUE |  | 0.786 | 2,610 |
| 3052366 | Protein Fractions [Interpretation] in Body fluid by Electrophoresis | LOINC | TRUE |  | 0.783 | 0 |
| 3007862 | Albumin/Protein.total in Cerebral spinal fluid by Electrophoresis | LOINC | TRUE | % | 0.779 | 3,240 |
| 40758523 | Protein and Glucose panel - Cerebral spinal fluid | LOINC | TRUE |  | 0.771 | 15,900 |
| 3007424 | Albumin/Protein.total in Serum or Plasma by Electrophoresis | LOINC | TRUE | % | 0.768 | 251,470 |
| 3046859 | Protein.monoclonal/Protein.total in Serum or Plasma by Electrophoresis | LOINC | TRUE | % | 0.767 | 83,190 |
| 3041917 | Immunoelectrophoresis for Cerebral spinal fluid | LOINC | TRUE |  | 0.765 | 0 |
| 43055433 | Albumin/Protein.total [Pure mass fraction] in Cerebral spinal fluid by Electrophoresis | LOINC | TRUE |  | 0.758 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3775 | as-prot | g/l | g/l | 1040 | 799 | 72% | name+unit+values | 0.1 | [7.1, 11.9, 16.6, 23.6, 28, 32.6, 36.5, 39.3, 44] | AF[0,30] AM[0,30] | N[262];A[179] | As-Proteiini | Ascitic fluid |  | Protein [Mass/volume] in Peritoneal fluid |
| 3776 | as-prot |  |  | 409 | 302 | 28% | name | 83.62 |  | AF[,30] AM[0,30] | N[148];A[9] | As-Proteiini | Ascitic fluid |  | Protein [Mass/volume] in Peritoneal fluid |
| 3777 | cu-prot | g | g | 34 | 29 | 36% | name+unit | 0 |  |  |  | cU-Proteiini | Collected urine |  | Protein [Mass/time] in Urine collection |
| 3778 | cu-prot |  |  | 42 | 30 | 45% | name | 100 |  |  |  | cU-Proteiini | Collected urine |  | Protein [Mass/time] in Urine collection |
| 3779 | du-prot | g | g/24h | 6031 | 2567 | 27% | name+unit+values | 0.96 | [0.12, 0.2, 0.34, 0.5, 0.8, 1.19, 1.7, 2.52, 4.11] | AF[0.01,0.1] AM[0.02,0.1] | N[55];A[5251];H[131] | dU-Proteiini | 24-hour urine |  | Protein [Mass/time] in 24 hour Urine |
| 3780 | du-prot | g/24h | g/24h | 147 | 98 | 1% | name+unit+values | 0 | [0.09, 0.14, 0.19, 0.25, 0.47, 0.78, 1.02, 1.66, 2.9] |  | A[48];H[63] | dU-Proteiini | 24-hour urine |  | Protein [Mass/time] in 24 hour Urine |
| 3781 | du-prot | mg | mg | 11113 | 4279 | 49% | name+unit+values | 0 | [99, 153, 252, 412, 652, 1007, 1580, 2523, 4354] | AF[0,126.09] AM[0,124.97] | N[217];A[7283];H[2015];HH[29] | dU-Proteiini | 24-hour urine |  | Protein [Mass/time] in 24 hour Urine |
| 3782 | du-prot | mg/24h | mg/24h | 204 | 97 | 1% | name+unit+values | 0 | [78, 113, 237, 384, 598, 968, 1308, 1719, 3427] | AF[0,103.33] AM[0,125] | N[13];A[132];H[22] | dU-Proteiini | 24-hour urine |  | Protein [Mass/time] in 24 hour Urine |
| 3783 | du-prot |  |  | 4980 | 2574 | 22% | name | 100 |  | AF[0,90.28] AM[0,85.96] | N[314];A[735];H[53] | dU-Proteiini | 24-hour urine |  | Protein [Mass/time] in 24 hour Urine |
| 3784 | du-prot-fr |  |  | 9283 | 4484 | 100% | name | 100 |  |  | N[1345];A[132] | dU-Proteiini, fraktiot | 24-hour urine | Fractions | Protein fractions panel - 24 hour Urine by Electrophoresis |
| 3785 | du-prot. | mg | mg/24h | 1702 | 1075 | 83% | name+unit+values | 0 | [130, 172, 216, 289, 419, 600, 954, 1630, 3350] | AF[0,148.35] AM[0,149.05] | N[199];A[111];H[1366] |  | 24-hour urine |  | Protein [Mass/time] in 24 hour Urine |
| 3786 | l-prom | % | % | 11801 | 3690 | 100% | name+unit+values | 0 | [0, 0, 0, 0, 0, 0, 0, 0, 1] | AF[0,0] AM[0,0] MF[,0] | N[118];A[1147];H[150] |  | Leukocyte |  | Promyelocytes/Leukocytes in Blood |
| 3787 | l-prom |  |  | 45 | 42 | 0% | name | 100 |  |  | N[13] |  | Leukocyte |  | Promyelocytes/Leukocytes in Blood |
| 3788 | li-prot | g/l | g/l | 233 | 206 | 1% | name+unit+values | 0 | [0.25, 0.29, 0.33, 0.36, 0.4, 0.48, 0.54, 0.64, 1.03] |  | A[100] | Li-Proteiini | Cerebrospinal fluid |  | Protein [Mass/volume] in Cerebral spinal fluid |
| 3789 | li-prot | mg/l | mg/l | 16561 | 12108 | 94% | name+unit+values | 0.1 | [215, 270, 315, 357, 400, 453, 526, 637, 920] | AF[203.88,535.59] AM[214.77,550.81] MF[157.64,461.72] MM[155.38,458.5] | N[2823];A[4241];L[272];H[991] | Li-Proteiini | Cerebrospinal fluid |  | Protein [Mass/volume] in Cerebral spinal fluid |
| 3790 | li-prot |  |  | 769 | 675 | 4% | name+values | 56.44 | [242, 288, 330, 371, 408, 435, 507, 593, 790] | AF[173.03,516.85] AM[179.23,533.82] | N[9];A[136];L[9];H[23] | Li-Proteiini | Cerebrospinal fluid |  | Protein [Mass/volume] in Cerebral spinal fluid |
| 3791 | li-prot-fr |  |  | 83 | 74 | 100% | name | 100 |  |  | N[10];A[50] | Li-Proteiini, fraktiot | Cerebrospinal fluid | Fractions | Protein fractions panel - Cerebral spinal fluid by Electrophoresis |
| 3792 | pd-prot | g/l | g/l | 718 | 137 | 87% | name+unit+values | 0.56 | [0.38, 0.5, 0.65, 0.82, 1.12, 1.57, 2.5, 2.9, 3.8] |  | A[198] | Pd-Proteiini | Peritoneal dialysis fluid |  | Protein [Mass/volume] in Peritoneal dialysis fluid |
| 3793 | pd-prot |  |  | 103 | 42 | 13% | name | 100 |  |  | N[16] | Pd-Proteiini | Peritoneal dialysis fluid |  | Protein [Mass/volume] in Peritoneal dialysis fluid |
| 3794 | pf-prot | g/l | g/l | 7977 | 5585 | 89% | name+unit+values | 0.13 | [17, 22.3, 27, 31, 35, 38, 41, 44.3, 48] | AF[0,30] AM[0,30] | N[1531];A[2014];H[145] | Pf-Proteiini | Pleural fluid |  | Protein [Mass/volume] in Pleural fluid |
| 3795 | pf-prot |  |  | 988 | 843 | 11% | name+values | 79.66 | [15.9, 19, 22.9, 27.3, 32, 37, 40.7, 44, 47.7] | AF[0,30] AM[0,30] | N[309];A[15] | Pf-Proteiini | Pleural fluid |  | Protein [Mass/volume] in Pleural fluid |
| 3796 | s-prog | nmol/l | nmol/l | 4601 | 3131 | 91% | name+unit+values | 0 | [1.4, 8.1, 20.3, 27.7, 35, 41.3, 49.7, 61.4, 82.8] |  | N[861];A[35] | S -Progesteroni | Serum |  | Progesterone [Moles/volume] in Serum or Plasma |
| 3797 | s-prog |  |  | 431 | 378 | 9% | name+values | 65.43 | [0.5, 1.6, 4.1, 12.9, 23.9, 29.6, 35.9, 45, 52.9] |  | N[18];A[7] | S -Progesteroni | Serum |  | Progesterone [Moles/volume] in Serum or Plasma |
| 3798 | s-prot | g/l | g/l | 100543 | 37983 | 99% | name+unit+values | 0.01 | [57, 61, 63, 65, 67, 69, 70.8, 73, 76.3] | AF[62,78.12] AM[62,78.15] MF[62.12,78.33] | N[19652];A[21929];L[6656];LL[9];H[1901] | S -Proteiini | Serum |  | Protein [Mass/volume] in Serum or Plasma |
| 3799 | s-prot |  |  | 1113 | 681 | 1% | name | 100 |  | AF[62,78] AM[62,78] | N[14];A[174] | S -Proteiini | Serum |  | Protein [Mass/volume] in Serum or Plasma |
| 3800 | s-prot-fr |  |  | 73748 | 29952 | 100% | name | 99.99 |  |  | N[11366];A[935] | S -Proteiini, fraktiot | Serum | Fractions | Protein fractions panel - Serum or Plasma by Electrophoresis |
| 3801 | sy-prot | g/l | g/l | 809 | 687 | 49% | name+unit+values | 1.36 | [28, 33, 36, 39, 41, 44, 47, 50, 54] | AF[11.49,27.97] AM[11.48,27.38] | N[12];A[659];H[25] | Sy-Proteiini | Synovial fluid |  | Protein [Mass/volume] in Synovial fluid |
| 3802 | sy-prot |  |  | 830 | 700 | 51% | name+values | 87.95 | [26, 31, 32, 34.7, 36.5, 38.5, 41, 45, 47] | AF[12.36,27.27] AM[10.08,29.58] | N[156];A[77];H[11] | Sy-Proteiini | Synovial fluid |  | Protein [Mass/volume] in Synovial fluid |
| 3803 | u-prot | g/l | g/l | 13346 | 3457 | 24% | name+unit+values | 2.44 | [0.06, 0.09, 0.1, 0.12, 0.2, 0.23, 0.4, 0.6, 1.1] | AF[0,0.1] AM[0,0.12] MF[0,0.1] MM[0,0.1] | N[336];A[8488];H[154] | U -Proteiini | Urine |  | Protein [Mass/volume] in Urine |
| 3804 | u-prot | mg/l | mg/l | 18972 | 5770 | 34% | name+unit+values | 0 | [1, 57, 79, 99, 123, 155, 205, 310, 743] | AF[0,171.62] AM[0,165.92] MF[0,170.38] MM[0,175.17] | N[4583];A[3933];H[3093];HH[36] | U -Proteiini | Urine |  | Protein [Mass/volume] in Urine |
| 3805 | u-prot |  |  | 22982 | 9501 | 42% | name | 100 |  | AF[0,43.37] AM[0,43.19] MF[0,133.9] MM[0,163.82] | N[4245];A[85] | U -Proteiini | Urine |  | Protein [Mass/volume] in Urine |
| 3806 | u-prot-fr |  |  | 4807 | 4031 | 100% | name | 100 |  |  | N[283];A[27] | U -Proteiini, fraktiot | Urine | Fractions | Protein fractions panel - Urine by Electrophoresis |
| 3807 | u-prot-o |  |  | 409494 | 139744 | 100% | name+values | 91.69 | [0, 0, 1, 1, 1, 1, 1, 2, 2] |  | N[147130];A[21776] | U -Proteiini (kval) | Urine | Qualitative test (also semi-quantitative) | Protein [Presence] in Urine by Test strip |
| 3808 | u-prot-o. |  |  | 25728 | 11456 | 100% | name | 99.96 |  |  | N[6955] |  | Urine |  | Protein [Presence] in Urine by Test strip |

