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
Here is group 116.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3008364 | Apolipoprotein A-I [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 1.000 | 472,610 |
| 3014791 | Apolipoprotein B [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 1.000 | 559,670 |
| 40758562 | Immature cells/Leukocytes in Blood | LOINC | TRUE | % | 1.000 | 7,261,480 |
| 3004905 | Lipase [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 1.000 | 23,907,220 |
| 1761868 | Lipid panel - Serum or Plasma | LOINC | TRUE |  | 1.000 | 0 |
| 3034459 | Mononuclear cells/Leukocytes in Pleural fluid | LOINC | TRUE | % | 1.000 | 36,910 |
| 3012215 | Mononuclear cells/Leukocytes in Synovial fluid | LOINC | TRUE | % | 1.000 | 8,420 |
| 3034387 | Apolipoprotein B-100 [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.965 | 78,440 |
| 3018876 | Apolipoprotein A [Mass/volume] in Serum or Plasma | LOINC | TRUE | g/L | 0.958 | 1,910 |
| 3013320 | Apolipoprotein B-48 [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.935 | 0 |
| 36660394 | Lipid and glucose panel - Serum or Plasma | LOINC | TRUE |  | 0.930 | 0 |
| 46234768 | Apolipoprotein A-I [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.925 | 0 |
| 3020951 | Lymphocytes/Leukocytes in Cerebral spinal fluid | LOINC | TRUE | % | 0.925 | 68,730 |
| 3022452 | Apolipoprotein B-150 [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.923 | 0 |
| 46234767 | Apolipoprotein B [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.919 | 0 |
| 3016568 | Apolipoprotein C-I [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.915 | 0 |
| 3033561 | Apolipoprotein A-II [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.915 | 0 |
| 40762155 | Lipoprofile panel - Serum or Plasma | LOINC | TRUE |  | 0.913 | 2,660 |
| 3018796 | Apolipoprotein A-III [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.910 | 0 |
| 3030345 | Segmented neutrophils/Leukocytes in Peritoneal fluid | LOINC | TRUE | % | 0.909 | 0 |
| 3030924 | Segmented neutrophils/Leukocytes in Pleural fluid | LOINC | TRUE | % | 0.906 | 0 |
| 40760809 | Lipid panel with direct LDL - Serum or Plasma | LOINC | TRUE |  | 0.904 | 919,580 |
| 3030913 | Segmented neutrophils/Leukocytes in Synovial fluid | LOINC | TRUE | % | 0.903 | 14,850 |
| 3015586 | Segmented neutrophils [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.902 | 18,074,310 |
| 3023221 | Lipoprotein lipase [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.899 | 274,120 |
| 3010946 | Lipid 1996 panel - Serum or Plasma | LOINC | TRUE |  | 0.899 | 483,130 |
| 3037429 | Mononuclear cells/Leukocytes in Pleural fluid by Manual count | LOINC | TRUE | % | 0.897 | 26,140 |
| 3004995 | Neutrophils/Leukocytes in Peritoneal fluid | LOINC | TRUE | % | 0.896 | 27,380 |
| 3000192 | Neutrophils.hypersegmented [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.894 | 9,670 |
| 1175909 | Lipoprotein metabolism panel - Serum or Plasma | LOINC | TRUE |  | 0.893 | 0 |
| 3009361 | Monocytes/Leukocytes in Synovial fluid | LOINC | TRUE | % | 0.892 | 11,070 |
| 3003969 | Apolipoprotein C [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.890 | 0 |
| 3043387 | Monocytes/Leukocytes in Pleural fluid | LOINC | TRUE | % | 0.889 | 78,870 |
| 3026397 | Monocytes+Macrophages/Leukocytes in Cerebral spinal fluid | LOINC | TRUE | % | 0.888 | 40,970 |
| 3009490 | Mononuclear cells/Leukocytes in Synovial fluid by Manual count | LOINC | TRUE | % | 0.887 | 33,060 |
| 3050479 | Immature granulocytes/Leukocytes in Blood | LOINC | TRUE | % | 0.887 | 33,833,080 |
| 3004809 | Band form neutrophils/Leukocytes in Blood | LOINC | TRUE | % | 0.886 | 19,107,730 |
| 3000919 | Neutrophils/Leukocytes in Pleural fluid | LOINC | TRUE | % | 0.886 | 79,580 |
| 42868549 | Mononuclear cells/Leukocytes in Pleural fluid by Automated count | LOINC | TRUE | % | 0.886 | 0 |
| 3037577 | Monocytes/Leukocytes in Cerebral spinal fluid | LOINC | TRUE | % | 0.884 | 68,730 |
| 3013166 | Neutrophils/Leukocytes in Synovial fluid | LOINC | TRUE | % | 0.882 | 20,710 |
| 42868528 | Mononuclear cells/Leukocytes in Synovial fluid by Automated count | LOINC | TRUE | % | 0.880 | 0 |
| 3017661 | Apolipoprotein C-II [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.877 | 2,430 |
| 3007675 | Apolipoprotein E [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.877 | 0 |
| 37208505 | Apolipoprotein B mass concentration in serum | SNOMED | TRUE |  | 0.876 | 0 |
| 40759157 | Apolipoprotein B/Cholesterol in LDL [Mass Ratio] in Serum or Plasma | LOINC | TRUE | 1 | 0.876 | 0 |
| 3033306 | Mononuclear cells/Leukocytes in Cerebral spinal fluid | LOINC | TRUE | % | 0.869 | 85,270 |
| 3033043 | Mononuclear cells/Leukocytes in Pericardial fluid | LOINC | TRUE | % | 0.869 | 2,680 |
| 3032608 | Segmented neutrophils [#/volume] in Pleural fluid | LOINC | TRUE | 10*9/L | 0.868 | 0 |
| 3032375 | Segmented neutrophils [#/volume] in Peritoneal fluid | LOINC | TRUE | 10*9/L | 0.867 | 0 |
| 3031793 | Immature monocytes/Leukocytes in Blood | LOINC | TRUE | % | 0.866 | 0 |
| 3026286 | Lipase [Enzymatic activity/volume] in Body fluid | LOINC | TRUE | U/L | 0.863 | 30,930 |
| 3033861 | Mononuclear cells/Leukocytes in Body fluid | LOINC | TRUE | % | 0.863 | 28,650 |
| 3032893 | Mononuclear cells [#/volume] in Pleural fluid | LOINC | TRUE | 10*9/L | 0.862 | 172,770 |
| 3008266 | Variant lymphocytes/Leukocytes in Cerebral spinal fluid | LOINC | TRUE | % | 0.862 | 68,730 |
| 3017354 | Segmented neutrophils/Leukocytes in Blood | LOINC | TRUE | % | 0.862 | 18,073,290 |
| 3031201 | Segmented neutrophils [#/volume] in Synovial fluid | LOINC | TRUE | 10*9/L | 0.860 | 0 |
| 37208812 | Lipase enzyme activity in serum | SNOMED | TRUE |  | 0.858 | 0 |
| 3006469 | Lipase [Enzymatic activity/volume] in Urine | LOINC | TRUE | U/L | 0.856 | 4,020 |
| 3022764 | Mononuclear cells/Leukocytes in Peritoneal fluid | LOINC | TRUE | % | 0.855 | 58,800 |
| 3015772 | Abnormal lymphocytes/Leukocytes in Cerebral spinal fluid | LOINC | TRUE | % | 0.853 | 1,470 |
| 3000541 | Mononuclear cells [#/volume] in Synovial fluid | LOINC | TRUE | 10*9/L | 0.853 | 6,570 |
| 4037130 | Lipid panel | SNOMED | TRUE |  | 0.851 | 84,851,320 |
| 3031199 | Monocytes+Macrophages/Leukocytes in Pleural fluid | LOINC | TRUE | % | 0.849 | 0 |
| 3009864 | Neutrophils.hypersegmented/Leukocytes in Blood | LOINC | TRUE | % | 0.848 | 220,180 |
| 3017732 | Neutrophils [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.847 | 278,180,760 |
| 3036663 | Lymphocytes/Leukocytes in Cerebral spinal fluid by Manual count | LOINC | TRUE | % | 0.846 | 2,620,500 |
| 43055312 | Mononuclear cells/Leukocytes [Pure number fraction] in Synovial fluid by Manual count | LOINC | TRUE |  | 0.843 | 0 |
| 3005937 | Neutrophils.hypersegmented [#/volume] in Blood by Manual count | LOINC | TRUE | 10*9/L | 0.843 | 6,020 |
| 3010095 | Monocytes+Macrophages/Leukocytes in Synovial fluid | LOINC | TRUE | % | 0.843 | 4,660 |
| 3019355 | Segmented neutrophils [#/volume] in Body fluid | LOINC | TRUE | 10*9/L | 0.839 | 330,410 |
| 3008838 | Granulocytes/Leukocytes in Peritoneal fluid | LOINC | TRUE | % | 0.837 | 88,370 |
| 321533 | Immature white blood cells | SNOMED | TRUE |  | 0.830 | 6,400 |
| 3023999 | Neutrophils/Leukocytes in Peritoneal fluid by Manual count | LOINC | TRUE | % | 0.829 | 24,210 |
| 36305170 | Lipoprotein associated phospholipase A2 [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.829 | 126,240 |
| 3027270 | Segmented neutrophils [#/volume] in Blood by Manual count | LOINC | TRUE | 10*9/L | 0.828 | 482,080 |
| 3022340 | Neutrophils/Leukocytes in Pleural fluid by Manual count | LOINC | TRUE | % | 0.824 | 19,950 |
| 3017161 | Band form neutrophils/Leukocytes in Body fluid | LOINC | TRUE | % | 0.824 | 614,200 |
| 3048752 | Lipase [Enzymatic activity/volume] in Pleural fluid | LOINC | TRUE | U/L | 0.824 | 1,500 |
| 3023411 | Lipase [Enzymatic activity/volume] in 24 hour Urine | LOINC | TRUE | U/L | 0.822 | 0 |
| 3004740 | Lysozyme [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.822 | 0 |
| 3032904 | Immature basophils/Leukocytes in Blood | LOINC | TRUE | % | 0.822 | 0 |
| 3042527 | Neutrophils.immature/Leukocytes in Blood | LOINC | TRUE | % | 0.821 | 5,527,820 |
| 3012720 | Neutrophils [#/volume] in Peritoneal fluid | LOINC | TRUE | 10*9/L | 0.820 | 0 |
| 3016771 | Amylase [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.818 | 7,957,750 |
| 3006571 | Granulocytes/Leukocytes in Synovial fluid | LOINC | TRUE | % | 0.818 | 8,120 |
| 3040949 | Neutrophils/Leukocytes in Synovial fluid by Manual count | LOINC | TRUE | % | 0.817 | 30,900 |
| 3018010 | Neutrophils/Leukocytes in Blood | LOINC | TRUE | % | 0.817 | 282,512,310 |
| 3965527 | Cardiovascular risk panel - Serum or Plasma | LOINC | TRUE |  | 0.815 | 0 |
| 3026051 | Granulocytes/Leukocytes in Pleural fluid | LOINC | TRUE | % | 0.813 | 48,290 |
| 3021538 | Neutrophils [#/volume] in Pleural fluid | LOINC | TRUE | 10*9/L | 0.811 | 4,140 |
| 3022005 | Segmented neutrophils/Leukocytes in Body fluid | LOINC | TRUE | % | 0.809 | 680,130 |
| 40771529 | Immature granulocytes/Leukocytes in Body fluid | LOINC | TRUE | % | 0.809 | 0 |
| 3030523 | Basophils.band form/Leukocytes in Bone marrow | LOINC | TRUE | % | 0.808 | 0 |
| 3030644 | Segmented neutrophils/Leukocytes in Pericardial fluid | LOINC | TRUE | % | 0.802 | 0 |
| 43055328 | Neutrophils/Leukocytes [Pure number fraction] in Peritoneal fluid by Manual count | LOINC | TRUE |  | 0.802 | 0 |
| 3008359 | Neutrophils [#/volume] in Synovial fluid | LOINC | TRUE | 10*9/L | 0.800 | 9,840 |
| 3025887 | Neutrophils.hypersegmented/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.800 | 5,010 |
| 3012608 | Segmented neutrophils/Leukocytes in Blood by Automated count | LOINC | TRUE | % | 0.799 | 7,427,620 |
| 3032929 | Immature eosinophils/Leukocytes in Blood | LOINC | TRUE | % | 0.799 | 0 |
| 3042649 | Unidentified cells/Leukocytes in Blood | LOINC | TRUE | % | 0.797 | 10,500 |
| 40770913 | Hypoglycemics panel - Serum or Plasma | LOINC | TRUE |  | 0.791 | 0 |
| 3034022 | Lactate dehydrogenase panel - Serum or Plasma | LOINC | TRUE |  | 0.790 | 871,840 |
| 3030905 | Polymorphonuclear cells [#/volume] in Blood | LOINC | FALSE |  | 0.787 | 474,580 |
| 37019495 | Oxysterols panel - Serum or Plasma | LOINC | TRUE |  | 0.782 | 0 |
| 3028108 | Segmented neutrophils/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.776 | 10,781,090 |
| 1091122 | Band form neutrophils [Presence] in Blood | LOINC | TRUE |  | 0.774 | 0 |
| 4195505 | Plasma lipid measurement | SNOMED | TRUE |  | 0.768 | 0 |
| 3035839 | Band form neutrophils/Leukocytes in Blood by Automated count | LOINC | TRUE | % | 0.768 | 325,230 |
| 3042845 | Band form neutrophils/Leukocytes in Synovial fluid | LOINC | TRUE | % | 0.756 | 0 |
| 3007591 | Band form neutrophils/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.752 | 6,906,650 |
| 36659882 | Cholesterol and triglyceride panel - Body fluid | LOINC | TRUE |  | 0.750 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3196 | -liik.im | % | % | 4159 | 1283 | 100% | name+unit+values | 0.05 | [2, 7, 18, 29, 38, 46, 54, 62, 74] |  | N[2232] |  |  |  | Immature cells/Leukocytes in Blood |
| 3197 | -liik.np | % | % | 4158 | 1282 | 100% | name+unit+values | 0 | [1, 2, 4, 5, 6, 8, 9, 12, 15] |  | N[2231] |  |  |  | Neutrophils.band form/Leukocytes in Blood |
| 3198 | as-liuskat | % | % | 16 | 9 | 40% | name+unit | 0 |  |  |  |  | Ascitic fluid |  | Neutrophils.segmented/Leukocytes in Peritoneal fluid |
| 3199 | as-liuskat |  |  | 24 | 12 | 60% | name | 100 |  |  |  |  | Ascitic fluid |  | Neutrophils.segmented/Leukocytes in Peritoneal fluid |
| 3200 | b-liuskat | e9/l | e9/l | 28127 | 8520 | 99% | name+unit+values | 0 | [1.93, 2.47, 2.91, 3.34, 3.79, 4.31, 4.97, 5.87, 7.59] | AF[1.6,6.2] AM[1.6,6.2] MF[1.6,6.2] MM[1.6,6.2] | A[6390] |  | Blood |  | Neutrophils.segmented [#/volume] in Blood |
| 3201 | b-liuskat |  |  | 282 | 233 | 1% | name+values | 74.82 | [2.05, 2.48, 2.81, 3.25, 3.58, 4.05, 5.55, 6.05, 8.22] | AF[1.6,6.2] AM[1.6,6.2] | A[16] |  | Blood |  | Neutrophils.segmented [#/volume] in Blood |
| 3202 | fp-lipaas | u/l | u/l | 2257 | 508 | 96% | name+unit+values | 0 | [20, 26, 31, 34, 37, 41, 46, 54, 71] | AF[,50] AM[0,50] MM[,50] | N[697];A[420];H[48] |  | Fasting plasma |  | Lipase [Enzymatic activity/volume] in Serum or Plasma |
| 3203 | fp-lipidit |  |  | 364650 | 127247 | 100% | name | 100 |  |  | N[65522] | fP-Lipidit | Fasting plasma |  | Lipid panel - Serum or Plasma |
| 3204 | fs-lipaas | u/l | u/l | 2067 | 381 | 99% | name+unit+values | 0 | [17, 22, 26, 30, 35, 41, 48, 61, 95] | AF[10.76,58.24] AM[12.3,59.46] | N[386];A[402];H[56] | fS-Lipaasi | Fasting serum |  | Lipase [Enzymatic activity/volume] in Serum or Plasma |
| 3205 | fs-lipaas |  |  | 22 | 22 | 1% | name | 27.27 |  | AF[10.5,58.62] | A[6] | fS-Lipaasi | Fasting serum |  | Lipase [Enzymatic activity/volume] in Serum or Plasma |
| 3206 | fs-lipidit |  |  | 147640 | 72060 | 99% | name | 99.95 |  |  | N[28807];A[70] | fS-Lipidit | Fasting serum |  | Lipid panel - Serum or Plasma |
| 3207 | fs-lipoa1 | g/l | g/l | 4188 | 3136 | 99% | name+unit+values | 0 | [1.24, 1.32, 1.39, 1.45, 1.51, 1.58, 1.65, 1.75, 1.9] | AF[1.4,2.11] AM[1.2,2.1] | N[854];A[37];L[585];H[10] | fS-Lipoproteiini, apo A1 | Fasting serum |  | Apolipoprotein A-I [Mass/volume] in Serum or Plasma |
| 3208 | fs-lipob | g/l | g/l | 5635 | 3738 | 98% | name+unit+values | 0 | [0.62, 0.71, 0.78, 0.85, 0.91, 0.98, 1.06, 1.16, 1.31] | AF[0.58,0.91] AM[0.57,0.91] | N[683];A[746];L[11];H[1969] | fS-Lipoproteiini, apo B | Fasting serum |  | Apolipoprotein B [Mass/volume] in Serum or Plasma |
| 3209 | fs-lipob |  |  | 92 | 87 | 2% | name+values | 29.35 | [0.68, 0.82, 0.92, 0.97, 1.02, 1.09, 1.16, 1.23, 1.31] | AF[,0.9] AM[0.6,0.92] | A[41] | fS-Lipoproteiini, apo B | Fasting serum |  | Apolipoprotein B [Mass/volume] in Serum or Plasma |
| 3210 | l-liusk | % | % | 2756 | 855 | 95% | name+unit+values | 0 | [13, 27, 36, 44, 50, 56, 62, 69, 77] | AF[40,75] AM[40,75] | A[1272] |  | Leukocyte |  | Neutrophils.segmented/Leukocytes in Blood |
| 3211 | l-liuska | % | % | 4519 | 1275 | 98% | name+unit+values | 0 | [10, 22.5, 35, 44, 51, 58, 64, 71, 79] | AF[38.79,72.98] AM[39.15,73.58] | N[63];A[2126] |  | Leukocyte |  | Neutrophils.segmented/Leukocytes in Blood |
| 3212 | l-liuska |  |  | 112 | 78 | 2% | name | 24.11 |  | AF[40,75] AM[39.75,74.58] | N[34];A[42] |  | Leukocyte |  | Neutrophils.segmented/Leukocytes in Blood |
| 3213 | l-liuskat | % | % | 31510 | 8828 | 99% | name+unit+values | 0 | [40, 47, 52, 55, 59, 62, 66, 71, 78] | AF[37,75] AM[37,75] MF[37,75] MM[37,75] | A[5983] |  | Leukocyte |  | Neutrophils.segmented/Leukocytes in Blood |
| 3214 | l-liuskat |  |  | 208 | 167 | 1% | name | 100 |  | AF[37,75] AM[37,75] |  |  | Leukocyte |  | Neutrophils.segmented/Leukocytes in Blood |
| 3215 | li-l/yksit | % | % | 148 | 94 | 11% | name+unit+values | 0 | [11, 24, 32, 45, 54, 70, 90, 96, 100] |  |  |  | Cerebrospinal fluid |  | Lymphocytes+Monocytes/Leukocytes in Cerebral spinal fluid |
| 3216 | li-l/yksit |  |  | 1176 | 935 | 89% | name | 100 |  |  |  |  | Cerebrospinal fluid |  | Lymphocytes+Monocytes/Leukocytes in Cerebral spinal fluid |
| 3217 | p-lipidit |  |  | 77378 | 33956 | 100% | name | 100 |  |  | N[6370] | P -Lipidit | Plasma |  | Lipid panel - Plasma |
| 3218 | p-lipoa1 | g/l | g/l | 446 | 439 | 100% | name+unit+values | 0.22 | [1.23, 1.34, 1.44, 1.52, 1.6, 1.68, 1.76, 1.87, 2.05] | AF[1.4,] AM[1.2,] | N[301];A[32];L[27] | P -Lipoproteiini, apo A1 | Plasma |  | Apolipoprotein A-I [Mass/volume] in Serum or Plasma |
| 3219 | p-lipob | g/l | g/l | 2556 | 2507 | 99% | name+unit+values | 0.04 | [0.6, 0.67, 0.73, 0.8, 0.85, 0.9, 0.96, 1.04, 1.16] | AF[0,0.9] AM[,0.9] | N[1442];A[21];H[994] | P -Lipoproteiini, apo B | Plasma |  | Apolipoprotein B [Mass/volume] in Serum or Plasma |
| 3220 | p-lipob |  |  | 33 | 31 | 1% | name | 24.24 |  | AF[0,0.9] AM[0,0.9] | N[19];H[6] | P -Lipoproteiini, apo B | Plasma |  | Apolipoprotein B [Mass/volume] in Serum or Plasma |
| 3221 | pf-l/liusk | % | % | 332 | 252 | 75% | name+unit+values | 0 | [2, 4, 6, 11, 17, 26, 40, 58, 77] |  | A[53] |  | Pleural fluid |  | Neutrophils.segmented/Leukocytes in Pleural fluid |
| 3222 | pf-l/liusk |  |  | 108 | 88 | 25% | name | 100 |  |  |  |  | Pleural fluid |  | Neutrophils.segmented/Leukocytes in Pleural fluid |
| 3223 | pf-l/yksit | % | % | 332 | 252 | 75% | name+unit+values | 0 | [23, 42, 60, 74, 83, 89, 94, 96, 98] |  | A[53] |  | Pleural fluid |  | Mononuclear cells/Leukocytes in Pleural fluid |
| 3224 | pf-l/yksit |  |  | 108 | 88 | 25% | name | 100 |  |  |  |  | Pleural fluid |  | Mononuclear cells/Leukocytes in Pleural fluid |
| 3225 | pf-liuskat | % | % | 71 | 59 | 46% | name+unit | 0 |  |  | A[28] |  | Pleural fluid |  | Neutrophils.segmented/Leukocytes in Pleural fluid |
| 3226 | pf-liuskat |  |  | 83 | 68 | 54% | name | 80.72 |  |  |  |  | Pleural fluid |  | Neutrophils.segmented/Leukocytes in Pleural fluid |
| 3227 | pf-yksit | % | % | 34 | 27 | 100% | name+unit | 0 |  |  |  |  | Pleural fluid |  | Mononuclear cells/Leukocytes in Pleural fluid |
| 3228 | s-lipoa1 | g/l | g/l | 23142 | 20971 | 99% | name+unit+values | 0 | [1.2, 1.3, 1.4, 1.4, 1.5, 1.5, 1.6, 1.7, 1.8] | AF[1.3,2.1] AM[1.1,2.1] | N[21576];L[1060];H[360] | S -Lipoproteiini, apo A1 | Serum |  | Apolipoprotein A-I [Mass/volume] in Serum or Plasma |
| 3229 | s-lipoa1 |  |  | 137 | 128 | 1% | name | 100 |  |  |  | S -Lipoproteiini, apo A1 | Serum |  | Apolipoprotein A-I [Mass/volume] in Serum or Plasma |
| 3230 | s-lipob | g/l | g/l | 23143 | 20972 | 99% | name+unit+values | 0 | [0.6, 0.7, 0.7, 0.8, 0.8, 0.9, 1, 1, 1.2] | AF[0.6,1.3] AM[0.6,1.4] | N[21552];L[1065];H[380] | S -Lipoproteiini, apo B | Serum |  | Apolipoprotein B [Mass/volume] in Serum or Plasma |
| 3231 | s-lipob |  |  | 137 | 128 | 1% | name | 100 |  |  |  | S -Lipoproteiini, apo B | Serum |  | Apolipoprotein B [Mass/volume] in Serum or Plasma |
| 3232 | sy-l/liusk | % | % | 683 | 518 | 65% | name+unit+values | 0 | [10, 23, 45, 62, 74, 81, 87, 91, 95] |  | A[59] |  | Synovial fluid |  | Neutrophils.segmented/Leukocytes in Synovial fluid |
| 3233 | sy-l/liusk |  |  | 360 | 313 | 35% | name | 96.94 |  |  | N[23] |  | Synovial fluid |  | Neutrophils.segmented/Leukocytes in Synovial fluid |
| 3234 | sy-l/yksit | % | % | 683 | 518 | 65% | name+unit+values | 0 | [5, 9, 13, 19, 26, 38, 55, 77, 90] |  | A[59] |  | Synovial fluid |  | Mononuclear cells/Leukocytes in Synovial fluid |
| 3235 | sy-l/yksit |  |  | 360 | 313 | 35% | name | 96.94 |  |  | N[23] |  | Synovial fluid |  | Mononuclear cells/Leukocytes in Synovial fluid |
| 3236 | sy-liuskat | % | % | 74 | 62 | 55% | name+unit+values | 0 | [9, 27, 65, 76, 82, 86, 90, 93, 96] |  | A[50] |  | Synovial fluid |  | Neutrophils.segmented/Leukocytes in Synovial fluid |
| 3237 | sy-liuskat |  |  | 60 | 53 | 45% | name | 48.33 |  |  | A[17] |  | Synovial fluid |  | Neutrophils.segmented/Leukocytes in Synovial fluid |
| 3238 | sy-yksit | % | % | 69 | 50 | 100% | name+unit | 0 |  |  |  |  | Synovial fluid |  | Mononuclear cells/Leukocytes in Synovial fluid |

