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
Here is group 95.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3002179 | Metamyelocytes/Leukocytes in Blood | LOINC | TRUE | % | 1.000 | 8,706,620 |
| 3033923 | Metanephrine [Moles/time] in 24 hour Urine | LOINC | TRUE | umol/(24.h) | 1.000 | 0 |
| 3009340 | Metanephrine [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 1.000 | 11,300 |
| 3036180 | Methadone [Presence] in Urine | LOINC | TRUE |  | 1.000 | 9,729,720 |
| 3013830 | Methadone [Presence] in Urine by Confirmatory method | LOINC | TRUE |  | 1.000 | 770,660 |
| 3014814 | Methamphetamine [Presence] in Urine | LOINC | TRUE |  | 1.000 | 252,300 |
| 3016426 | Methylmalonate [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 1.000 | 615,220 |
| 3012403 | Metanephrines [Moles/time] in 24 hour Urine | LOINC | TRUE | umol/(24.h) | 0.979 | 0 |
| 3012602 | Metanephrines [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.979 | 13,150 |
| 3026576 | Metanephrine [Moles/volume] in 24 hour Urine | LOINC | TRUE | nmol/L | 0.963 | 0 |
| 1988934 | Metanephrine Free [Moles/time] in 24 hour Urine | LOINC | TRUE | mmol/(24.h) | 0.960 | 0 |
| 3009799 | Methylmalonate [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.950 | 63,320 |
| 3032155 | Metanephrine Free [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.947 | 4,520 |
| 3019965 | Metanephrine [Mass/time] in 24 hour Urine | LOINC | TRUE | ug/(24.h) | 0.945 | 67,930 |
| 42869546 | Metanephrines [Moles/volume] in 24 hour Urine | LOINC | TRUE | umol/L | 0.944 | 0 |
| 3015200 | Metanephrine [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.936 | 58,940 |
| 3000213 | Normetanephrine [Moles/time] in 24 hour Urine | LOINC | TRUE | umol/(24.h) | 0.930 | 5,830 |
| 3026179 | Normetanephrine [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.928 | 14,960 |
| 3006636 | Metanephrines [Mass/time] in 24 hour Urine | LOINC | TRUE | ug/(24.h) | 0.926 | 57,830 |
| 3015737 | Metanephrines [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.923 | 40,600 |
| 3015116 | Methadone [Presence] in Specimen | LOINC | TRUE |  | 0.922 | 253,490 |
| 3039550 | Methamphetamine [Presence] in Specimen | LOINC | TRUE |  | 0.921 | 26,740 |
| 3014941 | Methadone [Mass/volume] in Urine by Confirmatory method | LOINC | TRUE | ug/L | 0.921 | 260,110 |
| 3044327 | Metanephrine [Moles/volume] in Urine | LOINC | TRUE | nmol/L | 0.919 | 0 |
| 3051872 | Methadone [Presence] in Serum or Plasma by Confirmatory method | LOINC | TRUE |  | 0.916 | 0 |
| 3032593 | Metanephrine and Normetanephrine panel [Mass/volume] - Serum or Plasma | LOINC | TRUE |  | 0.916 | 1,610 |
| 3013748 | Metanephrine [Mass/volume] in 24 hour Urine | LOINC | TRUE | ug/L | 0.915 | 7,970 |
| 3046603 | Metanephrine Free [Mass/time] in 24 hour Urine | LOINC | TRUE | ug/(24.h) | 0.907 | 0 |
| 40763307 | MGMT gene methylation [Presence] in Tissue by Molecular genetics method | LOINC | TRUE |  | 0.907 | 0 |
| 42868326 | Methylsuccinate [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.905 | 0 |
| 3011402 | Methamphetamine [Presence] in Urine by Screen method | LOINC | TRUE |  | 0.904 | 246,110 |
| 3014028 | Methamphetamine [Presence] in Urine by Confirmatory method | LOINC | TRUE |  | 0.903 | 155,360 |
| 3021531 | Metanephrines [Moles/volume] in Urine | LOINC | TRUE | umol/L | 0.903 | 0 |
| 3024936 | Metamyelocytes/Leukocytes in Body fluid | LOINC | TRUE | % | 0.899 | 1,470 |
| 3043568 | Methadone+Metabolite [Presence] in Serum or Plasma by Confirmatory method | LOINC | TRUE |  | 0.898 | 0 |
| 3042027 | Normetanephrine Free [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.896 | 21,900 |
| 3044552 | Amphetamine+Methamphetamine [Presence] in Urine | LOINC | TRUE |  | 0.895 | 634,720 |
| 3028707 | Methadone [Presence] in Urine by Screen method | LOINC | TRUE |  | 0.891 | 6,580,830 |
| 43055018 | Methadone [Presence] in Saliva (oral fluid) by Confirmatory method | LOINC | TRUE |  | 0.889 | 20,140 |
| 648306 | Methamphetamine [Measurement] in Urine | LOINC | FALSE |  | 0.888 | 0 |
| 3052796 | Metanephrine Free [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.885 | 80,110 |
| 1092282 | Methadone Confirmatory panel - Urine | LOINC | TRUE |  | 0.884 | 0 |
| 3008524 | Methamphetamine [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.884 | 5,360 |
| 3025767 | Methamphetamine [Presence] in Urine by SAMHSA confirm method | LOINC | TRUE |  | 0.882 | 0 |
| 3023562 | Opiates [Presence] in Urine by Confirmatory method | LOINC | TRUE |  | 0.881 | 1,023,680 |
| 3017181 | Myelocytes/Leukocytes in Blood | LOINC | TRUE | % | 0.879 | 7,261,480 |
| 3027944 | Amphetamines [Presence] in Urine | LOINC | TRUE |  | 0.876 | 9,018,420 |
| 3027641 | Methadone [Presence] in Stool | LOINC | TRUE |  | 0.876 | 0 |
| 3034832 | Methadone [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.876 | 114,070 |
| 46236071 | Metanephrine.free and Normetanephrine.free and 3-Methoxytyramine.free panel - Serum or Plasma | LOINC | TRUE |  | 0.873 | 1,380 |
| 3001011 | Methylmalonate [Moles/volume] in Urine | LOINC | TRUE | umol/L | 0.872 | 2,720 |
| 1091049 | Amphetamine [Presence] in Urine | LOINC | TRUE |  | 0.870 | 0 |
| 43055070 | 3-Methylglutarate [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.867 | 0 |
| 648045 | Methadone [Measurement] in Urine | LOINC | FALSE |  | 0.867 | 0 |
| 42868324 | 2-Methylglutarate [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.867 | 0 |
| 3046816 | Methadone [Presence] in Meconium | LOINC | TRUE |  | 0.865 | 8,470 |
| 21490946 | Ethylmalonate [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.865 | 0 |
| 3043115 | 3-Methylglutaconate [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.862 | 0 |
| 3041457 | Methylmalonylcarnitine (C4-DC) [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.861 | 2,180 |
| 3034662 | Methadone+Metabolite [Presence] in Urine by Screen method | LOINC | TRUE |  | 0.860 | 7,670 |
| 3021440 | Promyelocytes/Leukocytes in Blood | LOINC | TRUE | % | 0.859 | 7,261,480 |
| 3039014 | Metamyelocytes [Presence] in Blood | LOINC | TRUE |  | 0.856 | 2,796,900 |
| 21491055 | Catecholamine metabolites panel - Serum or Plasma | LOINC | TRUE |  | 0.856 | 0 |
| 37161643 | Methylmalonate molar concentration in serum | SNOMED | TRUE |  | 0.852 | 0 |
| 3000666 | Metamyelocytes/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.847 | 2,192,280 |
| 3039093 | Metanephrine and Normetanephrine panel - Urine | LOINC | TRUE |  | 0.843 | 0 |
| 3046750 | Metanephrine and Normetanephrine [Interpretation] in Serum or Plasma | LOINC | TRUE |  | 0.839 | 12,440 |
| 40760882 | Metanephrine.free and Normetanephrine.free panel [Moles/volume] - Serum or Plasma | LOINC | TRUE |  | 0.829 | 2,600 |
| 36768123 | Metamyelocytes | Cancer Modifier | TRUE |  | 0.827 | 0 |
| 4306418 | Metamyelocytes present | SNOMED | TRUE |  | 0.826 | 0 |
| 44787071 | Metamyelocytes.neutrophilic/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.823 | 0 |
| 40770910 | Meperidine and Normeperidine panel - Serum or Plasma | LOINC | TRUE |  | 0.796 | 0 |
| 3053333 | Metanephrine and Normetanephrine [Interpretation] in Serum or Plasma Narrative | LOINC | TRUE |  | 0.796 | 0 |
| 1091996 | Metanephrine, Normetanephrine and Total metanephrines panel - 24 hour Urine | LOINC | TRUE |  | 0.795 | 0 |
| 40766799 | MGMT gene methylation score in Tissue by Molecular genetics method | LOINC | TRUE |  | 0.782 | 0 |
| 40761517 | MLH1 gene methylation [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.746 | 0 |
| 40762647 | GSTP1 gene+APC gene methylation [Presence] in Tissue by Molecular genetics method | LOINC | TRUE |  | 0.732 | 0 |
| 44816438 | MGMT (O-6-methylguanine-DNA methyltransferase) (eg, glioblastoma multiforme) promoter methylation analysis | CPT4 | TRUE |  | 0.727 | 21,580 |
| 36203127 | Promoter methylation testing method [Type] in Cancer specimen | LOINC | TRUE |  | 0.709 | 0 |
| 40768498 | SEPT9 gene methylation [Presence] in Plasma by Molecular genetics method | LOINC | TRUE |  | 0.670 | 137,060 |
| 40758474 | VIM gene methylation [Presence] in Stool by Molecular genetics method | LOINC | TRUE |  | 0.669 | 0 |
| 19643766 | MGMT protein expression measurement | OMOP Genomic | FALSE |  | 0.658 | 0 |
| 40761516 | BRAF gene p.Val600Glu [Presence] in Tissue by Molecular genetics method | LOINC | TRUE |  | 0.616 | 9,250 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2599 | du-metnef | umol/24h | umol/24h | 463 | 427 | 25% | name+unit+values | 0 | [0.3, 0.4, 0.5, 0.58, 0.6, 0.7, 0.8, 0.9, 1.2] |  | N[25] | dU-Metanefriini | 24-hour urine |  | Metanephrine [Moles/time] in 24 hour Urine |
| 2600 | du-metnef |  |  | 486 | 445 | 26% | name+values | 30.86 | [0.3, 0.3, 0.4, 0.42, 0.5, 0.6, 0.6, 0.7, 0.9] | AF[0.03,1.52] AM[0.02,1.8] | N[30] | dU-Metanefriini | 24-hour urine |  | Metanephrine [Moles/time] in 24 hour Urine |
| 2601 | l-meta-m | % | % | 2522 | 908 | 78% | name+unit+values | 0 | [0, 0, 0, 1, 1, 1, 2, 2.5, 4] | AF[,0] AM[,0] MF[,0] | N[21];A[1350] |  | Leukocyte | Supine (lying down) | Metamyelocytes/Leukocytes in Blood |
| 2602 | l-metam | % | % | 8994 | 2905 | 100% | name+unit+values | 0 | [0, 0, 0, 0, 0, 1, 1, 2, 3] | AF[,0] AM[,0] MF[,0] | A[4311] |  | Leukocyte |  | Metamyelocytes/Leukocytes in Blood |
| 2603 | l-metam |  |  | 27 | 25 | 0% | name | 100 |  |  | N[13] |  | Leukocyte |  | Metamyelocytes/Leukocytes in Blood |
| 2604 | l-metamy | % | % | 153 | 81 | 75% | name+unit+values | 0 | [0, 0, 0, 0, 0, 0, 0, 0.5, 1] |  |  |  | Leukocyte |  | Metamyelocytes/Leukocytes in Blood |
| 2605 | l-metamye | % | % | 19420 | 5216 | 13% | name+unit+values | 1.54 | [0, 0, 0, 0, 0, 1, 1, 2, 3] | AF[0,0] AM[0,0] MF[0,0] MM[0,0] | N[180];A[6514];H[1401] |  | Leukocyte |  | Metamyelocytes/Leukocytes in Blood |
| 2606 | l-metamye |  |  | 135660 | 32538 | 87% | name+values | 99.64 | [0, 0, 0, 0, 0, 0, 0, 1, 1] | AF[0,0] AM[0,0] MF[0,0] MM[0,0] | N[2187];A[26];H[87] |  | Leukocyte |  | Metamyelocytes/Leukocytes in Blood |
| 2607 | l-metamyel | % | % | 2522 | 753 | 98% | name+unit+values | 0 | [0, 0, 0, 0, 0, 0, 0, 1, 2] | AF[,0] AM[,0] MF[,0] | A[678] |  | Leukocyte |  | Metamyelocytes/Leukocytes in Blood |
| 2608 | l-metmye | % | % | 992 | 411 | 7% | name+unit+values | 0 | [0, 0, 0, 0, 0, 0, 1, 1, 2] | AF[0,0] AM[0,0] | A[285] |  | Leukocyte |  | Metamyelocytes/Leukocytes in Blood |
| 2609 | s-metmal | nmol/l | nmol/l | 212 | 191 | 72% | name+unit+values | 0 | [129, 152, 174, 196, 212, 246, 280, 356, 608] | AF[52.09,331.45] AM[56.57,302.43] | N[46];A[36];H[23] | S -Metyylimalonaatti | Serum |  | Methylmalonate [Moles/volume] in Serum or Plasma |
| 2610 | s-metnef | nmol/l | nmol/l | 5838 | 4565 | 77% | name+unit+values | 2.31 | [0.1, 0.1, 0.1, 0.2, 0.2, 0.2, 0.2, 0.2, 0.3] | AF[0,0.5] AM[0,0.5] MF[,0.5] MM[,0.5] | N[1245];A[89];H[40] |  | Serum |  | Metanephrine [Moles/volume] in Serum or Plasma |
| 2611 | s-metnef |  |  | 1727 | 1372 | 23% | name+values | 87.61 | [0.1, 0.1, 0.1, 0.2, 0.2, 0.2, 0.2, 0.2, 0.3] | AF[0,0.5] AM[0,0.5] | N[367] |  | Serum |  | Metanephrine [Moles/volume] in Serum or Plasma |
| 2612 | s-metnor | nmol/l | nmol/l | 999 | 772 | 13% | name+unit | 100 |  |  |  | S -Metanefriini ja normetanefriini | Serum |  | Metanephrine and Normetanephrine panel - Serum or Plasma |
| 2613 | s-metnor |  |  | 6622 | 5036 | 87% | name | 100 |  |  | N[124] | S -Metanefriini ja normetanefriini | Serum |  | Metanephrine and Normetanephrine panel - Serum or Plasma |
| 2614 | ts-mgmtmet |  |  | 297 | 281 | 95% | name | 100 |  |  | N[84] |  | Tissue |  | MGMT gene promoter methylation [Presence] in Tissue |
| 2615 | u-metad-o |  |  | 32513 | 10853 | 100% | name | 100 |  |  | N[5386];A[532] | U -Metadoni, seulonta (kval); U -Metadoni (kval) | Urine | Qualitative test (also semi-quantitative) | Methadone [Presence] in Urine |
| 2616 | u-metadct |  |  | 374 | 132 | 100% | name | 100 |  |  | N[46];A[45] | U -Metadoni, varmistus | Urine |  | Methadone [Presence] in Urine by Confirmatory method |
| 2617 | u-metam-o |  |  | 6558 | 2640 | 100% | name | 100 |  |  | N[1682];A[46] | U -Metamfetamiini (kval) | Urine | Qualitative test (also semi-quantitative) | Methamphetamine [Presence] in Urine |

