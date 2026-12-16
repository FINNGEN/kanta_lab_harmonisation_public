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
Here is group 76.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3006257 | Acetylcholine receptor Ab [Moles/volume] in Serum | LOINC | TRUE | nmol/L | 1.000 | 23,290 |
| 3045604 | Chlamydia sp Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 0 |
| 3047161 | Corynebacterium diphtheriae Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 0 |
| 3019768 | Coxiella burnetii Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 0 |
| 3029436 | Respiratory syncytial virus Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 0 |
| 3027753 | Salmonella sp Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 0 |
| 3017897 | Schistosoma sp Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 0 |
| 3007566 | Smooth muscle Ab [Titer] in Serum | LOINC | TRUE | 1 | 1.000 | 100,280 |
| 3019832 | Treponema pallidum Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 2,043,280 |
| 3000016 | Trichinella spiralis Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 0 |
| 3035767 | Trypanosoma cruzi Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 1,030 |
| 3008623 | Trichinella sp Ab [Presence] in Serum | LOINC | TRUE |  | 0.975 | 0 |
| 3053011 | Corynebacterium diphtheriae toxin IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.973 | 0 |
| 40771478 | Acetylcholine receptor Ab [Moles/volume] in Serum by Immunoassay | LOINC | TRUE | nmol/L | 0.961 | 0 |
| 3041203 | Respiratory syncytial virus IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.958 | 0 |
| 3028924 | Trypanosoma cruzi IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.956 | 2,140 |
| 3021260 | Coxiella burnetii Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.956 | 0 |
| 3028339 | Corynebacterium diphtheriae IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.956 | 3,610 |
| 3010454 | Acetylcholine receptor binding Ab [Moles/volume] in Serum | LOINC | TRUE | nmol/L | 0.954 | 70,260 |
| 3001102 | Acetylcholine receptor Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.952 | 3,310 |
| 3017423 | Schistosoma sp Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.952 | 0 |
| 3011685 | Trichinella spiralis Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.950 | 0 |
| 3009903 | Trichinella spiralis IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.949 | 0 |
| 3021336 | Corynebacterium diphtheriae toxin Ab [Presence] in Serum | LOINC | TRUE |  | 0.947 | 2,180 |
| 3045814 | Toxocara cati Ab [Presence] in Serum | LOINC | TRUE |  | 0.946 | 0 |
| 3033682 | Smooth muscle Ab [Titer] in Serum by Immunofluorescence | LOINC | TRUE | 1 | 0.944 | 117,990 |
| 3011520 | Treponema pallidum Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.940 | 261,010 |
| 3013417 | Coxiella burnetii IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.940 | 0 |
| 3048583 | Corynebacterium diphtheriae toxin IgG Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[iU]/L | 0.940 | 0 |
| 3044835 | Schistosoma sp IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.940 | 5,980 |
| 3034744 | Schistosoma sp Ab [Presence] in Serum by Hemagglutination | LOINC | TRUE |  | 0.940 | 0 |
| 3004786 | Treponema pallidum Ab [Presence] in Serum by Agglutination | LOINC | TRUE |  | 0.939 | 82,360 |
| 3032026 | Corynebacterium diphtheriae toxin Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.939 | 1,160 |
| 3001021 | Coxiella burnetii Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.938 | 0 |
| 3047007 | Chlamydophila sp Ab [Presence] in Serum | LOINC | TRUE |  | 0.938 | 0 |
| 3046973 | Corynebacterium diphtheriae IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.938 | 0 |
| 3021204 | Schistosoma mansoni Ab [Presence] in Serum | LOINC | TRUE |  | 0.934 | 0 |
| 3027637 | Coxiella burnetii IgM Ab [Presence] in Serum | LOINC | TRUE |  | 0.933 | 0 |
| 3011981 | Treponema pallidum IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.932 | 1,142,110 |
| 40760439 | Trypanosoma cruzi Ab [Presence] in Serum or Plasma by Immunoassay | LOINC | TRUE |  | 0.931 | 1,580 |
| 3002048 | Salmonella typhimurium Ab [Presence] in Serum | LOINC | TRUE |  | 0.931 | 0 |
| 3008421 | Schistosoma sp Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.930 | 0 |
| 36305624 | Trypanosoma cruzi IgG Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.930 | 0 |
| 3019530 | Chlamydia sp IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.928 | 0 |
| 3023649 | Toxocara canis IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.926 | 2,960 |
| 3018923 | Trichinella spiralis Ab [Presence] in Serum by Latex agglutination | LOINC | TRUE |  | 0.925 | 0 |
| 40761881 | Corynebacterium diphtheriae IgG Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.925 | 0 |
| 3024286 | Treponema pallidum Ab [Presence] in Serum by Immobilization | LOINC | TRUE |  | 0.925 | 0 |
| 3041059 | Respiratory syncytial virus IgG Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.925 | 0 |
| 40763607 | Trypanosoma cruzi Ab [Presence] in Serum from Donor | LOINC | TRUE |  | 0.924 | 16,370 |
| 3002621 | Streptococcal DNAse B [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.923 | 20,970 |
| 3014373 | Corynebacterium diphtheriae Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.921 | 0 |
| 3029163 | Trypanosoma cruzi IgM Ab [Presence] in Serum | LOINC | TRUE |  | 0.921 | 0 |
| 1469959 | Trypanosoma cruzi Ab [Presence] in Serum by Confirmatory method | LOINC | TRUE |  | 0.921 | 0 |
| 3025390 | Chlamydia trachomatis Ab [Presence] in Serum | LOINC | TRUE |  | 0.921 | 1,300 |
| 3015350 | Toxocara sp Ab [Presence] in Serum | LOINC | TRUE |  | 0.921 | 0 |
| 3028061 | Treponema pallidum Ab [Presence] in Serum by Hemagglutination | LOINC | TRUE |  | 0.920 | 170,480 |
| 3002655 | Coxiella burnetii Ab [Presence] in Serum by Complement fixation | LOINC | TRUE |  | 0.920 | 0 |
| 3016587 | Treponema sp Ab [Presence] in Serum | LOINC | TRUE |  | 0.919 | 23,850 |
| 3043403 | Acetylcholine receptor blocking Ab [Moles/volume] in Serum | LOINC | TRUE | nmol/L | 0.919 | 1,270 |
| 3027171 | Acetylcholine receptor binding Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.918 | 4,490 |
| 3025569 | Chlamydia sp IgA Ab [Presence] in Serum | LOINC | TRUE |  | 0.918 | 0 |
| 3022505 | Trichinella spiralis IgA Ab [Presence] in Serum | LOINC | TRUE |  | 0.918 | 0 |
| 3019166 | Trichinella spiralis IgM Ab [Presence] in Serum | LOINC | TRUE |  | 0.916 | 0 |
| 3035283 | Acetylcholine receptor ganglionic neuronal Ab [Moles/volume] in Serum | LOINC | TRUE | umol/L | 0.915 | 16,610 |
| 3017728 | Trichinella spiralis IgG Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.915 | 0 |
| 3004772 | Treponema pallidum Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.915 | 518,360 |
| 42868420 | Respiratory syncytial virus IgA Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.914 | 0 |
| 3004596 | Chlamydia sp IgM Ab [Presence] in Serum | LOINC | TRUE |  | 0.914 | 0 |
| 42868451 | Respiratory syncytial virus IgM Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.914 | 0 |
| 3037911 | Trypanosoma cruzi Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.913 | 6,370 |
| 40760151 | Treponema pallidum Ab [Presence] in Serum by Immunoblot | LOINC | TRUE |  | 0.912 | 0 |
| 3053270 | Smooth muscle IgG Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.912 | 3,120 |
| 649133 | Trypanosoma cruzi Ab [Measurement] in Serum | LOINC | FALSE |  | 0.911 | 0 |
| 3002814 | Trichinella spiralis Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.911 | 0 |
| 649452 | Respiratory syncytial virus Ab [Measurement] in Serum | LOINC | FALSE |  | 0.911 | 0 |
| 3001432 | Salmonella paratyphi A O Ab [Presence] in Serum | LOINC | TRUE |  | 0.910 | 0 |
| 3015944 | Coxiella burnetii Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.910 | 0 |
| 3028284 | Coxiella burnetii phase 2 IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.909 | 2,640 |
| 3043151 | Coxiella burnetii phase 1 IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.908 | 2,650 |
| 3010055 | Treponema pallidum Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.908 | 0 |
| 3015291 | Toxocara canis IgA Ab [Presence] in Serum | LOINC | TRUE |  | 0.908 | 0 |
| 647800 | Salmonella sp Ab [Measurement] in Serum | LOINC | FALSE |  | 0.908 | 0 |
| 3015057 | Respiratory syncytial virus Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.907 | 0 |
| 3028312 | Toxocara canis IgM Ab [Presence] in Serum | LOINC | TRUE |  | 0.907 | 0 |
| 3035832 | Corynebacterium diphtheriae Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.907 | 0 |
| 645669 | Acetylcholine receptor Ab [Measurement] in Serum | LOINC | FALSE |  | 0.906 | 0 |
| 3043428 | Acetylcholine receptor modulation Ab [Moles/volume] in Serum | LOINC | TRUE | nmol/L | 0.905 | 0 |
| 3046771 | Trypanosoma cruzi IgG Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.904 | 0 |
| 3012669 | Trichinella spiralis IgA Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.903 | 0 |
| 3043245 | Coxiella burnetii Ab [Interpretation] in Serum | LOINC | TRUE |  | 0.901 | 0 |
| 1616941 | Acetylcholine receptor binding IgG+IgM Ab [Moles/volume] in Serum by Immunoassay | LOINC | TRUE | nmol/L | 0.898 | 1,540 |
| 3038705 | Toxocara canis IgG Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.898 | 4,980 |
| 3016073 | Schistosoma haematobium Ab [Presence] in Serum | LOINC | TRUE |  | 0.898 | 0 |
| 1175559 | Corynebacterium diphtheriae toxin IgG Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.898 | 0 |
| 3021097 | Corynebacterium diphtheriae Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[iU]/L | 0.897 | 41,190 |
| 3032642 | Schistosoma sp Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.896 | 0 |
| 3036071 | Salmonella sp Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.894 | 0 |
| 40760028 | Chlamydia sp IgG Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.894 | 0 |
| 648720 | Corynebacterium diphtheriae toxin IgG Ab [Measurement] in Serum | LOINC | FALSE |  | 0.893 | 0 |
| 3003751 | Salmonella paratyphi B O Ab [Presence] in Serum | LOINC | TRUE |  | 0.892 | 0 |
| 3004087 | Chlamydia trachomatis F Ab [Presence] in Serum | LOINC | TRUE |  | 0.892 | 0 |
| 3011614 | Schistosoma mansoni Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.892 | 0 |
| 1988748 | Schistosoma sp 70kD Ab [Presence] in Serum by Immunoblot | LOINC | TRUE |  | 0.891 | 0 |
| 3005305 | Respiratory syncytial virus Ab [Presence] in Serum --1st specimen | LOINC | TRUE |  | 0.891 | 0 |
| 3003721 | Smooth muscle Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.890 | 18,430 |
| 3005011 | Chlamydia sp Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.890 | 0 |
| 3006946 | Chlamydia trachomatis H Ab [Presence] in Serum | LOINC | TRUE |  | 0.889 | 0 |
| 3040929 | Toxocara canis IgM Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.887 | 0 |
| 3003550 | Salmonella paratyphi A H Ab [Presence] in Serum | LOINC | TRUE |  | 0.887 | 1,040 |
| 3012191 | Salmonella typhi O Ab [Presence] in Serum | LOINC | TRUE |  | 0.886 | 13,150 |
| 40766088 | Smooth muscle Ab [Titer] in Body fluid by Immunofluorescence | LOINC | TRUE | 1 | 0.886 | 0 |
| 3005825 | Salmonella arizonae Ab [Presence] in Serum | LOINC | TRUE |  | 0.885 | 0 |
| 3005932 | Smooth muscle Ab [Presence] in Serum | LOINC | TRUE |  | 0.885 | 190,210 |
| 3000909 | Salmonella paratyphi A Ab [Presence] in Serum | LOINC | TRUE |  | 0.884 | 13,150 |
| 649156 | Corynebacterium diphtheriae Ab [Measurement] in Serum | LOINC | FALSE |  | 0.884 | 0 |
| 3027410 | Respiratory syncytial virus Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.882 | 58,520 |
| 3000783 | Respiratory syncytial virus Ab [Presence] in Serum --2nd specimen | LOINC | TRUE |  | 0.882 | 0 |
| 40760111 | Trichinella sp IgG Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.879 | 0 |
| 648544 | Smooth muscle Ab [Measurement] in Serum | LOINC | FALSE |  | 0.878 | 0 |
| 648820 | Corynebacterium diphtheriae IgG Ab [Measurement] in Serum | LOINC | FALSE |  | 0.877 | 0 |
| 3034927 | Smooth muscle Ab [Titer] in Cerebral spinal fluid | LOINC | TRUE | 1 | 0.871 | 0 |
| 3041069 | Gliadin Ab [Presence] in Serum | LOINC | TRUE |  | 0.865 | 0 |
| 36031863 | Toxocara sp IgG Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.865 | 0 |
| 3017317 | Gliadin IgA Ab [Presence] in Serum | LOINC | TRUE |  | 0.863 | 15,150 |
| 3001475 | Streptococcal DNAse B [Titer] in Serum | LOINC | TRUE | 1 | 0.862 | 6,240 |
| 3023296 | Striated muscle Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.856 | 17,270 |
| 3032541 | Toxocara canis Ab [Titer] in Specimen | LOINC | TRUE | 1 | 0.851 | 0 |
| 1988987 | Toxocara canis 24-35kD IgG Ab [Presence] in Serum by Immunoblot | LOINC | TRUE |  | 0.851 | 0 |
| 3017830 | Gliadin IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.849 | 14,400 |
| 40766090 | Smooth muscle Ab [Titer] in Cerebral spinal fluid by Immunofluorescence | LOINC | TRUE | 1 | 0.840 | 0 |
| 3030555 | Tissue transglutaminase IgA Ab [Presence] in Serum | LOINC | TRUE |  | 0.831 | 72,570 |
| 37173511 | Corynebacterium diphtheriae antibody in serum qualitative result | SNOMED | TRUE |  | 0.831 | 0 |
| 3041414 | Tissue transglutaminase Ab [Presence] in Serum | LOINC | TRUE |  | 0.828 | 9,020 |
| 3049189 | Streptococcus sp exoenzyme Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.827 | 0 |
| 3041421 | Tissue transglutaminase IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.822 | 20,350 |
| 3019418 | Deoxyribonuclease Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.805 | 5,020 |
| 3048403 | Gliadin peptide IgA Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.803 | 21,630 |
| 3050371 | Gliadin peptide IgG Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.797 | 92,610 |
| 40771552 | Enterocyte IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.797 | 0 |
| 3017722 | Streptococcus pyogenes enzyme Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.793 | 0 |
| 40771553 | Enterocyte IgA Ab [Presence] in Serum | LOINC | TRUE |  | 0.793 | 0 |
| 3013495 | Streptokinase Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.787 | 0 |
| 3036455 | Streptobacillus moniliformis Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.783 | 0 |
| 3011310 | Streptococcus pneumoniae Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.780 | 0 |
| 3021236 | Streptolysin O Ab [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[iU]/L | 0.779 | 227,730 |
| 3037275 | Staphylococcus aureus Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.771 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2107 | s-achr-ab | nmol/l | nmol/l | 633 | 561 | 20% | name+unit+values | 4.9 | [0.07, 0.08, 0.09, 0.1, 0.12, 0.25, 1.09, 5.8, 13.84] | AF[,0.25] AM[0,0.25] | N[56];A[176];H[58] | S -Asetyylikoliinireseptori, vasta-aineet | Serum | Antibodies | Acetylcholine receptor Ab [Moles/volume] in Serum |
| 2108 | s-achr-ab |  |  | 2551 | 2410 | 80% | name+values | 94.59 | [0.07, 0.08, 0.08, 0.09, 0.09, 0.1, 0.14, 2.17, 14.2] | AF[0,0.25] AM[0,0.25] | N[835];A[47] | S -Asetyylikoliinireseptori, vasta-aineet | Serum | Antibodies | Acetylcholine receptor Ab [Moles/volume] in Serum |
| 2109 | s-chlaab |  |  | 981 | 627 | 100% | name | 100 |  |  | N[50] | S -Chlamydia, vasta-aineet | Serum |  | Chlamydia sp Ab [Presence] in Serum |
| 2110 | s-cobuab |  |  | 356 | 311 | 100% | name | 100 |  |  | N[80] | S -Coxiella burnetii, vasta-aineet | Serum |  | Coxiella burnetii Ab [Presence] in Serum |
| 2111 | s-codiab | iu/ml | iu/ml | 427 | 348 | 67% | name+unit+values | 0 | [0.02, 0.06, 0.09, 0.14, 0.24, 0.35, 0.48, 0.7, 0.95] |  | N[106];A[59];L[67];H[12] | S -Corynebacterium diphtheriae, vasta-aineet | Serum |  | Corynebacterium diphtheriae toxoid IgG Ab [Units/volume] in Serum |
| 2112 | s-codiab |  |  | 132 | 114 | 21% | name | 71.97 |  |  | N[43];A[19];L[12] | S -Corynebacterium diphtheriae, vasta-aineet | Serum |  | Corynebacterium diphtheriae Ab [Presence] in Serum |
| 2113 | s-keliab |  |  | 9351 | 6608 | 100% | name | 100 |  |  | N[418] |  | Serum |  | Celiac disease Ab [Presence] in Serum |
| 2114 | s-rsvab |  |  | 11 | 11 | 10% | name | 100 |  |  |  | S -RS-virus, vasta-aineet | Serum |  | Respiratory syncytial virus Ab [Presence] in Serum |
| 2115 | s-salmab |  |  | 1703 | 1555 | 99% | name | 97.53 |  |  | N[364] | S -Salmonella, vasta-aineet | Serum |  | Salmonella sp Ab [Presence] in Serum |
| 2116 | s-schiab |  |  | 10 | 10 | 100% | name | 100 |  |  |  | S -Schistosoma, vasta-aineet | Serum |  | Schistosoma sp Ab [Presence] in Serum |
| 2117 | s-sili-ab | titre | titre | 11 | 11 | 22% | name+unit | 0 |  |  |  |  | Serum | Antibodies | Smooth muscle Ab [Titer] in Serum |
| 2118 | s-sili-ab |  |  | 40 | 40 | 78% | name | 100 |  | AF[0,62.86] |  |  | Serum | Antibodies | Smooth muscle Ab [Titer] in Serum |
| 2119 | s-siliab | titre | titre | 1781 | 1506 | 10% | name+unit+values | 0.39 | [40, 40, 40, 50, 80, 80, 80, 160, 250] | AF[0,65.99] AM[0,64.29] MF[0,51.07] MM[,50] | N[175];A[599];H[162] | S -Sileälihas, vasta-aineet | Serum |  | Smooth muscle Ab [Titer] in Serum |
| 2120 | s-siliab |  |  | 16323 | 13119 | 90% | name+values | 99.19 | [40, 40, 40, 50, 80, 80, 160, 160, 320] | AF[0,51.63] AM[0,50.59] MF[0,50.06] MM[0,49.68] | N[4386];A[120];H[14] | S -Sileälihas, vasta-aineet | Serum |  | Smooth muscle Ab [Titer] in Serum |
| 2121 | s-strdnab | u/ml | u/ml | 131 | 116 | 23% | name+unit+values | 0.76 | [105, 115, 130, 163, 180, 233, 312, 467, 717] |  | N[19];A[44];H[16] | S -Streptococcus DNAasi, vasta-aineet | Serum |  | Streptococcus DNase B Ab [Units/volume] in Serum |
| 2122 | s-strdnab |  |  | 438 | 416 | 77% | name | 98.63 |  | AF[,200] AM[0,200.07] | N[123] | S -Streptococcus DNAasi, vasta-aineet | Serum |  | Streptococcus DNase B Ab [Units/volume] in Serum |
| 2123 | s-tocaab |  |  | 44 | 43 | 35% | name | 50 |  |  | N[6] | S -Toxocara canis/cati, vasta-aineet | Serum |  | Toxocara canis+cati Ab [Presence] in Serum |
| 2124 | s-trciabe |  |  | 24 | 22 | 100% | name | 100 |  |  |  |  | Serum |  | Trypanosoma cruzi Ab [Presence] in Serum |
| 2125 | s-trpaab |  |  | 105263 | 55438 | 100% | name | 99.99 |  | AF[0,0.9] AM[0,0.9] | N[15522];A[801];H[9] | S -Treponema pallidum, vasta-aineet | Serum |  | Treponema pallidum Ab [Presence] in Serum |
| 2126 | s-trspab |  |  | 38 | 37 | 31% | name | 28.95 |  |  |  | S -Trichinella spiralis, vasta-aineet | Serum |  | Trichinella spiralis Ab [Presence] in Serum |
| 2127 | s-trviabg |  |  | 7 | 7 | 100% | name | 100 |  |  |  |  | Serum |  | Trichinella Ab [Presence] in Serum |

