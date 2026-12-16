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
Here is group 124.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3006923 | Alanine aminotransferase [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 1.000 | 246,945,240 |
| 3005136 | Cladosporium herbarum IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 508,870 |
| 3003101 | Alpha 1 antitrypsin [Mass/mass] in Stool | LOINC | TRUE | /10*3 | 0.986 | 1,950 |
| 3026285 | Alpha 1 antitrypsin [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.984 | 522,450 |
| 46236949 | Alanine aminotransferase [Enzymatic activity/volume] in Serum, Plasma or Blood | LOINC | TRUE | U/L | 0.975 | 12,980 |
| 3025684 | Heparin unfractionated [Units/volume] in Platelet poor plasma by Chromogenic method | LOINC | TRUE | 10*3.[arb'U]/L | 0.971 | 759,030 |
| 3007104 | Heparinoid [Units/volume] in Platelet poor plasma by Chromogenic method | LOINC | TRUE | 10*3.[arb'U]/L | 0.965 | 8,520 |
| 40759848 | Cladosporium cladosporioides IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.964 | 0 |
| 3042514 | Cladosporium sp IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.963 | 63,620 |
| 3035400 | Alkaline phosphatase.liver [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.961 | 16,160 |
| 3006832 | Cladosporium herbarum IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.960 | 5,000 |
| 3001467 | Alkaline phosphatase.bone [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.959 | 17,390 |
| 3020013 | Alkaline phosphatase.intestinal [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.959 | 11,270 |
| 3036955 | Alkaline phosphatase.liver/Alkaline phosphatase.total in Serum or Plasma | LOINC | TRUE | % | 0.955 | 100,890 |
| 3019084 | Cladosporium sphaerospermum IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.955 | 13,560 |
| 647567 | Cladosporium herbarum IgE Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.952 | 0 |
| 3014717 | Alpha 1 antitrypsin [Mass/volume] in Stool | LOINC | TRUE | mg/L | 0.948 | 1,080 |
| 44786869 | Apixaban [Mass/volume] in Platelet poor plasma by Chromogenic method | LOINC | TRUE | ug/L | 0.947 | 0 |
| 3006792 | LMW Heparin [Units/volume] in Platelet poor plasma by Chromogenic method | LOINC | TRUE | 10*3.[arb'U]/L | 0.947 | 397,150 |
| 3038057 | Cladosporium herbarum IgM Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.945 | 0 |
| 36660577 | Edoxaban [Mass/volume] in Platelet poor plasma by Chromogenic method | LOINC | TRUE | ug/L | 0.944 | 0 |
| 3023355 | Cladosporium herbarum IgG4 Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.942 | 0 |
| 3051287 | Alpha 1 antitrypsin [Mass/mass] in 24 hour Stool | LOINC | TRUE | /10*3 | 0.941 | 0 |
| 44816763 | Rivaroxaban [Mass/volume] in Platelet poor plasma by Chromogenic method | LOINC | TRUE | ug/L | 0.941 | 0 |
| 3027045 | Alpha 1 antitrypsin MS [Mass/volume] in Serum or Plasma | LOINC | TRUE | g/L | 0.938 | 0 |
| 46235106 | Alanine aminotransferase [Enzymatic activity/volume] in Blood | LOINC | TRUE | U/L | 0.933 | 3,050,320 |
| 42870306 | Alkaline phosphatase.intestinal 3 [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.929 | 0 |
| 42870305 | Alkaline phosphatase.intestinal 2 [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.928 | 0 |
| 3003568 | Cladosporium cladosporioides IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.923 | 0 |
| 46234766 | Alpha 1 antitrypsin [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.922 | 0 |
| 3052829 | Alpha 1 antitrypsin [Mass/mass] in 72 hour Stool | LOINC | TRUE | /10*3 | 0.922 | 0 |
| 44816888 | Alpha 1 antitrypsin [Mass/mass] in Stool.dried | LOINC | TRUE | /10*3 | 0.922 | 0 |
| 40764010 | Cladosporium herbarum IgE Ab/IgE total in Serum | LOINC | TRUE | % | 0.922 | 0 |
| 3010975 | Alpha 1 antitrypsin SS [Mass/volume] in Serum or Plasma | LOINC | TRUE | g/L | 0.918 | 0 |
| 3002670 | Multiple inhalant allergen IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.918 | 42,560 |
| 3051640 | Alpha 1 antitrypsin [Mass/mass] in 48 hour Stool | LOINC | TRUE | /10*3 | 0.916 | 0 |
| 3001127 | Alpha 1 antitrypsin [Mass/volume] in Serum or Plasma by Nephelometry | LOINC | TRUE | mg/L | 0.913 | 13,250 |
| 3036185 | Alkaline phosphatase.liver 2 [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.913 | 44,200 |
| 3026346 | Alpha 1 antitrypsin SZ [Mass/volume] in Serum or Plasma | LOINC | TRUE | g/L | 0.913 | 0 |
| 3035062 | Alkaline phosphatase.liver 1 [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.911 | 2,690 |
| 3025687 | Alpha-1-Antichymotrypsin [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.911 | 2,330 |
| 44816881 | Alpha 1 antitrypsin [Mass/time] in 24 hour Stool | LOINC | TRUE | mg/(24.h) | 0.911 | 0 |
| 42528613 | Edoxaban [Mass/volume] in Serum or Plasma by LC/MS/MS | LOINC | TRUE | ug/L | 0.911 | 0 |
| 3026942 | Alkaline phosphatase.liver 2/Alkaline phosphatase.total in Serum or Plasma | LOINC | TRUE | % | 0.910 | 2,620 |
| 3052018 | Alanine aminotransferase.macromolecular [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.908 | 0 |
| 3005755 | Alanine aminotransferase [Enzymatic activity/volume] in Serum or Plasma by With P-5'-P | LOINC | TRUE | U/L | 0.907 | 5,494,120 |
| 3021434 | Alkaline phosphatase.liver 1/Alkaline phosphatase.total in Serum or Plasma | LOINC | TRUE | % | 0.907 | 2,710 |
| 3035995 | Alkaline phosphatase [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.906 | 233,686,740 |
| 42870512 | Rivaroxaban [Units/volume] in Platelet poor plasma by Chromogenic method | LOINC | TRUE | 10*3.[arb'U]/L | 0.904 | 0 |
| 3013721 | Aspartate aminotransferase [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.903 | 244,847,400 |
| 3001110 | Alkaline phosphatase [Enzymatic activity/volume] in Blood | LOINC | TRUE | U/L | 0.902 | 1,880,530 |
| 1988171 | Alpha 1 antitrypsin [Mass/volume] in Serum or Plasma by Electrophoresis | LOINC | TRUE | mg/L | 0.901 | 0 |
| 3027183 | Alpha 1 antitrypsin ZZ [Mass/volume] in Serum or Plasma | LOINC | TRUE | g/L | 0.899 | 0 |
| 648763 | Alpha 1 antitrypsin [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.898 | 0 |
| 3024856 | Heparin unfractionated [Units/volume] in Platelet poor plasma by Coagulation assay | LOINC | TRUE | 10*3.[arb'U]/L | 0.898 | 149,080 |
| 44786873 | Apixaban [Mass/volume] in Serum or Plasma by LC/MS/MS | LOINC | TRUE | ug/L | 0.898 | 0 |
| 3007957 | LMW Heparin [Units/volume] in Platelet poor plasma by Coagulation assay | LOINC | TRUE | 10*3.[arb'U]/L | 0.896 | 39,720 |
| 40769146 | Heparin unfractionated [Units/volume] in Platelet poor plasma | LOINC | TRUE | 10*3.[arb'U]/L | 0.894 | 168,540 |
| 3045452 | LMW Heparin [Units/volume] in Platelet poor plasma | LOINC | TRUE | 10*3.[arb'U]/L | 0.892 | 75,490 |
| 46235077 | Alkaline phosphatase [Enzymatic activity/volume] in Serum, Plasma or Blood | LOINC | TRUE | U/L | 0.891 | 64,100 |
| 3019056 | Alanine aminotransferase/Aspartate aminotransferase [Enzymatic activity ratio] in Serum or Plasma | LOINC | TRUE | 1 | 0.890 | 20,710 |
| 3012487 | Cardiolipin IgG and IgM panel - Serum | LOINC | TRUE |  | 0.889 | 11,570 |
| 3000784 | Alanine aminotransferase [Enzymatic activity/volume] in Body fluid | LOINC | TRUE | U/L | 0.884 | 6,111,260 |
| 43055442 | Apixaban [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.884 | 1,020 |
| 645672 | Alanine aminotransferase [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.883 | 0 |
| 44786870 | Rivaroxaban [Mass/volume] in Serum or Plasma by LC/MS/MS | LOINC | TRUE | ug/L | 0.882 | 0 |
| 3018910 | Alkaline phosphatase.bone [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.880 | 55,160 |
| 647124 | Alpha 1 antitrypsin [Measurement] in Stool | LOINC | FALSE |  | 0.880 | 0 |
| 3028089 | Alkaline phosphatase isoenzyme [Units/volume] in Serum or Plasma | LOINC | TRUE | [arb'U]/L | 0.879 | 1,647,520 |
| 3027388 | Alanine aminotransferase [Enzymatic activity/volume] in Serum or Plasma by No addition of P-5'-P | LOINC | TRUE | U/L | 0.878 | 3,425,910 |
| 3031022 | Hirudin [Units/volume] in Platelet poor plasma by Chromogenic method | LOINC | TRUE | 10*3.[arb'U]/L | 0.876 | 0 |
| 3007970 | Alkaline phosphatase.bile [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.874 | 0 |
| 21492784 | Miscellaneous allergen IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.873 | 8,190 |
| 3046513 | Cardiolipin IgA and IgG and IgM panel - Serum | LOINC | TRUE |  | 0.871 | 26,040 |
| 3002535 | Plasminogen [Units/volume] in Platelet poor plasma by Chromogenic method | LOINC | TRUE | 10*3/L | 0.870 | 8,500 |
| 3045684 | Alkaline phosphatase.other fractions [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.869 | 2,740 |
| 43055458 | Rivaroxaban [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.869 | 1,050 |
| 3042545 | Alkaline phosphatase.bile/Alkaline phosphatase.total in Serum or Plasma | LOINC | TRUE | % | 0.865 | 0 |
| 3002069 | Alkaline phosphatase.bone/Alkaline phosphatase.total in Serum or Plasma | LOINC | TRUE | % | 0.863 | 107,140 |
| 21493175 | Inhalant Allergen Mix 7 (Dermatophagoides pteronyssinus+Cat dander+Cat epithelium+Horse dander+Dog dander+Rabbit epithelium) IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*6.[iU]/L | 0.863 | 0 |
| 3052285 | Heparin cofactor II Ag [Units/volume] in Platelet poor plasma | LOINC | TRUE | 10*3.[arb'U]/L | 0.863 | 0 |
| 3037908 | Alkaline phosphatase isoenzymes [Interpretation] in Serum or Plasma | LOINC | TRUE |  | 0.862 | 3,590 |
| 3021952 | Alkaline phosphatase isoenzymes [Enzymatic activity/volume] in Serum or Plasma by Heat stability | LOINC | TRUE | U/L | 0.860 | 6,650 |
| 3012689 | House dust Allergopharma IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.860 | 0 |
| 3028622 | Alkaline phosphatase.lung [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.858 | 0 |
| 3001077 | Alkaline phosphatase [Enzymatic activity/volume] in Urine | LOINC | TRUE | U/L | 0.856 | 0 |
| 3005090 | Alkaline phosphatase [Enzymatic activity/volume] in Body fluid | LOINC | TRUE | U/L | 0.855 | 2,542,480 |
| 3020990 | Alkaline phosphatase.intestinal/Alkaline phosphatase.total in Serum or Plasma | LOINC | TRUE | % | 0.855 | 103,530 |
| 37172564 | Rivaroxaban mass concentration in plasma by anti-factor Xa assay | SNOMED | TRUE |  | 0.855 | 0 |
| 37168953 | alpha-1 Antitrypsin mass content in faeces | SNOMED | TRUE |  | 0.854 | 0 |
| 4220699 | Alkaline phosphatase isoenzymes measurement | SNOMED | TRUE |  | 0.850 | 287,460 |
| 3023949 | Allscale IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.849 | 0 |
| 3021222 | Alkaline phosphatase.renal/Alkaline phosphatase.total in Serum or Plasma | LOINC | TRUE | % | 0.847 | 0 |
| 3002214 | Alkaline phosphatase.renal [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.844 | 0 |
| 3028993 | Alkaline phosphatase.macro/Alkaline phosphatase.total in Serum or Plasma | LOINC | TRUE | % | 0.842 | 0 |
| 37169890 | Apixaban mass concentration in plasma | SNOMED | TRUE |  | 0.842 | 0 |
| 3021583 | Cardiolipin Ab [Presence] in Serum | LOINC | TRUE |  | 0.841 | 14,030 |
| 3014174 | Alpha-1-Antichymotrypsin [Units/volume] in Stool | LOINC | TRUE | 10*3.[arb'U]/L | 0.840 | 0 |
| 37155833 | Alkaline phosphatase liver isoenzyme enzyme activity in serum | SNOMED | TRUE |  | 0.839 | 0 |
| 37173026 | Edoxaban level mass concentration in plasma | SNOMED | TRUE |  | 0.839 | 0 |
| 3034550 | Alkaline phosphatase.macrohepatic/Alkaline phosphatase.total in Serum or Plasma | LOINC | TRUE | % | 0.837 | 23,920 |
| 40760155 | Phadiatop inhalant allergen IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.836 | 0 |
| 42870307 | Alkaline phosphatase.placental 2 [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.836 | 0 |
| 3003860 | Alkaline phosphatase.regan [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U | 0.835 | 0 |
| 3037712 | Alkaline phosphatase.regan/Alkaline phosphatase.total in Serum or Plasma | LOINC | TRUE | % | 0.835 | 0 |
| 40759270 | Beta 2 glycoprotein and Cardiolipin Ab and Phosphatidylserine panel - Serum | LOINC | TRUE |  | 0.834 | 0 |
| 42870315 | Inhalant Allergen Mix 7 (Dermatophagoides pteronyssinus+Cat dander+Cat epithelium+Horse dander+Dog dander+Rabbit epithelium) IgE Ab [Units/volume] in Serum by Multidisk | LOINC | TRUE | 10*3.[iU]/L | 0.833 | 0 |
| 3001151 | Sole IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.833 | 2,350 |
| 42870314 | Inhalant Allergen Mix 6 (Alternaria tenuis+Mugwort+Silver birch+Cladosporium herbarum+Timothy grass) IgE Ab [Units/volume] in Serum by Multidisk | LOINC | TRUE | 10*3.[iU]/L | 0.831 | 0 |
| 44786872 | Fondaparinux [Mass/volume] in Platelet poor plasma by Chromogenic method | LOINC | TRUE | mg/L | 0.829 | 0 |
| 3021147 | House dust IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.828 | 143,900 |
| 3043792 | Cardiolipin Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.828 | 2,320 |
| 37208510 | Alkaline phosphatase enzyme activity in serum | SNOMED | TRUE |  | 0.827 | 0 |
| 37169092 | Rivaroxaban mass concentration in plasma | SNOMED | TRUE |  | 0.819 | 0 |
| 3049181 | Alkaline phosphatase isoenzymes [Interpretation] in Serum or Plasma Narrative | LOINC | TRUE |  | 0.816 | 0 |
| 37173318 | Alkaline phosphatase isoenzyme type in serum by electrophoresis | SNOMED | TRUE |  | 0.815 | 0 |
| 3028564 | Alkaline phosphatase isoenz panel - Serum or Plasma | LOINC | TRUE |  | 0.810 | 1,180 |
| 42870513 | Dabigatran [Units/volume] in Platelet poor plasma by Chromogenic method | LOINC | TRUE | 10*3.[arb'U]/L | 0.806 | 0 |
| 646891 | Cardiolipin Ab [Measurement] in Serum | LOINC | FALSE |  | 0.805 | 0 |
| 3018499 | Cardiolipin IgG Ab [Interpretation] in Serum | LOINC | TRUE |  | 0.803 | 13,350 |
| 3028333 | Cardiolipin IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.801 | 13,040 |
| 3007766 | Cardiolipin IgG Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.798 | 10,590 |
| 4195340 | Serum alkaline phosphatase liver isoenzyme measurement | SNOMED | TRUE |  | 0.796 | 0 |
| 37172031 | Alkaline phosphatase bile isoenzyme enzyme activity in serum | SNOMED | TRUE |  | 0.796 | 0 |
| 3020259 | Cardiolipin IgG Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.791 | 2,080 |
| 44786875 | Dabigatran [Mass/volume] in Platelet poor plasma by Coagulation assay | LOINC | TRUE | ug/L | 0.788 | 0 |
| 1091760 | Bivalirudin [Mass/volume] in Platelet poor plasma by Chromogenic method | LOINC | TRUE | ug/L | 0.780 | 0 |
| 44786918 | Dabigatran [Mass/volume] in Serum or Plasma by LC/MS/MS | LOINC | TRUE | ug/L | 0.777 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3478 | alat.itse | u/l | u/l | 6 | 6 | 100% | name+unit | 0 |  |  |  |  |  |  | Alanine aminotransferase [Enzymatic activity/volume] in Serum or Plasma |
| 3479 | cladosp.he | u/ml | u/ml | 69 | 68 | 9% | name+unit+values | 0 | [0, 0.01, 0.01, 0.04, 0.11, 0.41, 0.5, 0.87, 4.4] |  | A[31] |  |  |  | Cladosporium herbarum IgE Ab [Units/volume] in Serum |
| 3480 | cladosp.he |  |  | 680 | 650 | 89% | name | 93.82 |  | AF[0,0.35] AM[,0.35] | N[12];A[14] |  |  |  | Cladosporium herbarum IgE Ab [Units/volume] in Serum |
| 3481 | f-antitry | ug/g | ug/g | 568 | 309 | 80% | name+unit+values | 0.88 | [43, 70, 100, 120, 150, 180, 220, 290, 440] | AF[0,268] | N[226];A[95];H[27] | F -Alfa-1-antitrypsiini | Feces |  | Alpha-1-antitrypsin [Mass/mass] in Stool |
| 3482 | f-antitry |  |  | 142 | 86 | 20% | name | 100 |  |  | N[26];A[54];H[17] | F -Alfa-1-antitrypsiini | Feces |  | Alpha-1-antitrypsin [Mass/mass] in Stool |
| 3483 | p-afxaapi | ug/l | ug/l | 1052 | 644 | 83% | name+unit+values | 0.19 | [28, 41, 54, 69, 88, 114, 138, 177, 252] |  | N[780] | P -Apiksabaani, estovaikutus hyytymistekijä Xa:han | Plasma |  | Apixaban [Mass/volume] in Plasma by Chromogenic method |
| 3484 | p-afxaapi |  |  | 208 | 189 | 17% | name | 100 |  |  | N[128] | P -Apiksabaani, estovaikutus hyytymistekijä Xa:han | Plasma |  | Apixaban [Mass/volume] in Plasma by Chromogenic method |
| 3485 | p-afxaedo | ng/ml | ng/ml | 23 | 12 | 56% | name+unit | 0 |  |  | N[12] | P -Edoksabaani, estovaikutus hyytymistekijä Xa:han | Plasma |  | Edoxaban [Mass/volume] in Plasma by Chromogenic method |
| 3486 | p-afxaedo |  |  | 18 | 17 | 44% | name | 100 |  |  | N[9] | P -Edoksabaani, estovaikutus hyytymistekijä Xa:han | Plasma |  | Edoxaban [Mass/volume] in Plasma by Chromogenic method |
| 3487 | p-afxariv | ug/l | ug/l | 289 | 248 | 60% | name+unit+values | 5.54 | [23, 31, 37, 46, 58, 73, 109, 174, 265] |  | N[139] | P -Rivaroksabaani, estovaikutus hyytymistekijä Xa:han | Plasma |  | Rivaroxaban [Mass/volume] in Plasma by Chromogenic method |
| 3488 | p-afxariv |  |  | 191 | 173 | 40% | name | 100 |  |  | N[96] | P -Rivaroksabaani, estovaikutus hyytymistekijä Xa:han | Plasma |  | Rivaroxaban [Mass/volume] in Plasma by Chromogenic method |
| 3489 | p-antifxa | iu/ml | iu/ml | 25470 | 7465 | 52% | name+unit+values | 0 | [0.13, 0.17, 0.21, 0.25, 0.3, 0.36, 0.43, 0.52, 0.69] |  | N[9364];A[10];HH[68] | P -Antifactori X-aktiivisuus (hepariinin estovaikutus aktivoituneeseen hyytymistekijä X) | Plasma |  | Heparin [Units/volume] in Platelet poor plasma by Chromogenic method |
| 3490 | p-antifxa | u/ml | u/ml | 11380 | 3835 | 23% | name+unit+values | 1.7 | [0.14, 0.2, 0.27, 0.31, 0.4, 0.5, 0.59, 0.7, 0.9] |  | N[87];A[23] | P -Antifactori X-aktiivisuus (hepariinin estovaikutus aktivoituneeseen hyytymistekijä X) | Plasma |  | Heparin [Units/volume] in Platelet poor plasma by Chromogenic method |
| 3491 | p-antifxa |  |  | 12120 | 6784 | 25% | name | 100 |  |  | N[5337];HH[8] | P -Antifactori X-aktiivisuus (hepariinin estovaikutus aktivoituneeseen hyytymistekijä X) | Plasma |  | Heparin [Units/volume] in Platelet poor plasma by Chromogenic method |
| 3492 | pancardp |  |  | 15 | 15 | 100% | name | 100 |  |  |  |  |  |  | Cardiolipin Ab panel - Serum |
| 3493 | phadiatop | u/ml | u/ml | 369 | 360 | 17% | name+unit+values | 0 | [0.45, 0.67, 1.1, 1.6, 2.8, 5.4, 7.4, 13, 28] |  |  |  |  |  | Allergen mix inhalant IgE Ab [Units/volume] in Serum |
| 3494 | phadiatop |  |  | 1814 | 1701 | 83% | name+values | 80.71 | [0.5, 0.82, 1.2, 2, 3.6, 6.2, 10, 18, 35] | AF[,0.35] AM[,0.35] MF[,0.35] | N[7];A[360] |  |  |  | Allergen mix inhalant IgE Ab [Units/volume] in Serum |
| 3495 | s-afmakro | u/l | u/l | 2960 | 2368 | 83% | name+unit+values | 0 | [4, 5, 6, 8, 10, 14, 22, 34, 65] | AF[0,13] AM[0,12.99] | N[634];A[504];H[754] |  | Serum |  | Alkaline phosphatase.macro [Enzymatic activity/volume] in Serum |
| 3496 | s-afmakro |  |  | 588 | 551 | 17% | name+values | 64.12 | [4, 5, 6, 8, 10, 15, 22, 31, 48] | AF[,13] AM[,13] | N[138];A[32];H[58] |  | Serum |  | Alkaline phosphatase.macro [Enzymatic activity/volume] in Serum |
| 3497 | s-afmaks1 | u/l | u/l | 199 | 173 | 94% | name+unit+values | 0 | [24, 33, 41, 49, 56, 64, 72, 84, 114] |  | A[69] |  | Serum |  | Alkaline phosphatase fraction 1 [Enzymatic activity/volume] in Serum |
| 3498 | s-afmaks2 | u/l | u/l | 205 | 180 | 97% | name+unit+values | 0 | [3, 5, 5, 6, 7, 8, 11, 16, 36] |  | A[58] |  | Serum |  | Alkaline phosphatase fraction 2 [Enzymatic activity/volume] in Serum |
| 3499 | s-afmaksa | % | % | 96 | 88 | 3% | name+unit+values | 0 | [38.6, 51.4, 56.6, 64.3, 69.2, 73.5, 77.5, 82.9, 87.6] | AF[19,86] | N[12];A[12] |  | Serum |  | Alkaline phosphatase.liver/Alkaline phosphatase.total in Serum |
| 3500 | s-afmaksa | u/l | u/l | 3077 | 2464 | 83% | name+unit+values | 0 | [25, 38, 47, 57, 68, 81, 96, 128, 204] | AF[0,71] AM[0,71] | N[608];A[621];H[841] |  | Serum |  | Alkaline phosphatase.liver [Enzymatic activity/volume] in Serum |
| 3501 | s-afmaksa |  |  | 553 | 522 | 15% | name+values | 69.44 | [33, 46, 58, 72, 80, 84, 95, 123, 240] | AF[,71.16] AM[,71] | N[130];A[41];H[63] |  | Serum |  | Alkaline phosphatase.liver [Enzymatic activity/volume] in Serum |
| 3502 | s-afos-is | u/l | u/l | 109 | 31 | 1% | name+unit | 0 |  | AF[0,41.2] | N[96] | S -Alkalinen fosfataasi, isoentsyymit | Serum | Isoenzymes | Alkaline phosphatase isoenzymes [Enzymatic activity/volume] in Serum |
| 3503 | s-afos-is |  |  | 9621 | 7565 | 99% | name | 100 |  |  | N[1525] | S -Alkalinen fosfataasi, isoentsyymit | Serum | Isoenzymes | Alkaline phosphatase isoenzymes in Serum |
| 3504 | s-afos1ma | u/l | u/l | 77 | 68 | 100% | name+unit+values | 0 | [27, 42, 51, 54, 72, 80, 98, 111, 168] |  | A[41] |  | Serum |  | Alkaline phosphatase fraction 1 [Enzymatic activity/volume] in Serum |
| 3505 | s-afos2ma | u/l | u/l | 76 | 67 | 100% | name+unit+values | 0 | [5, 5, 6, 8, 12, 15, 20, 25, 55] |  | A[39] |  | Serum |  | Alkaline phosphatase fraction 2 [Enzymatic activity/volume] in Serum |
| 3506 | s-afospit | u/l | u/l | 179 | 157 | 96% | name+unit+values | 0 | [96, 105, 113, 118, 128, 140, 153, 190, 324] | AF[35,105] AM[40,130] | N[7];A[79];H[48] |  | Serum |  | Alkaline phosphatase.bone [Enzymatic activity/volume] in Serum |
| 3507 | s-afospit |  |  | 8 | 8 | 4% | name | 100 |  |  |  |  | Serum |  | Alkaline phosphatase.bone [Enzymatic activity/volume] in Serum |
| 3508 | s-afsuol1 | u/l | u/l | 1064 | 914 | 87% | name+unit+values | 0 | [0, 0, 0, 0, 0, 1, 2, 5, 11] | AF[,13] AM[0,13] | N[12];A[78];H[19] |  | Serum |  | Alkaline phosphatase.intestinal [Enzymatic activity/volume] in Serum |
| 3509 | s-afsuol1 |  |  | 158 | 148 | 13% | name+values | 1.27 | [0, 0, 0, 0, 0, 1, 3, 6, 17] | AF[,13] | A[6];H[17] |  | Serum |  | Alkaline phosphatase.intestinal [Enzymatic activity/volume] in Serum |
| 3510 | s-afsuol3 | u/l | u/l | 1075 | 923 | 87% | name+unit+values | 0 | [0, 0, 0, 0, 0, 0, 0, 1, 2] | AF[,13] AM[0,13] | N[12];A[9] |  | Serum |  | Alkaline phosphatase fraction 3 [Enzymatic activity/volume] in Serum |
| 3511 | s-afsuoli | u/l | u/l | 189 | 160 | 44% | name+unit+values | 0 | [1, 2, 4, 6, 7, 9, 13, 24, 36] | AF[,11.29] AM[,12] | A[52];H[8] |  | Serum |  | Alkaline phosphatase.intestinal [Enzymatic activity/volume] in Serum |
| 3512 | s-antitry | g/l | g/l | 7081 | 6538 | 92% | name+unit+values | 0.11 | [1.11, 1.23, 1.3, 1.4, 1.45, 1.51, 1.6, 1.73, 1.96] | AF[0.97,1.79] AM[0.97,1.79] MF[0.96,1.78] MM[0.96,1.78] | N[1448];A[1122];L[101];H[261] | S -Alfa-1-antitrypsiini | Serum |  | Alpha-1-Antitrypsin [Mass/volume] in Serum or Plasma |
| 3513 | s-antitry |  |  | 645 | 614 | 8% | name+values | 14.88 | [1, 1.18, 1.3, 1.3, 1.4, 1.5, 1.6, 1.8, 2] | AF[0.96,1.78] AM[0.96,1.78] | N[10];A[156];L[6];H[16] | S -Alfa-1-antitrypsiini | Serum |  | Alpha-1-Antitrypsin [Mass/volume] in Serum or Plasma |

