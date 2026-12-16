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
Here is group 32.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3044889 | 12 lead EKG panel | LOINC | TRUE |  | 1.000 | 349,550 |
| 3036428 | Adenosine deaminase [Enzymatic activity/volume] in Pleural fluid | LOINC | TRUE | U/L | 1.000 | 19,740 |
| 3015377 | Calcium [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 1.000 | 6,801,420 |
| 3009804 | Carcinoembryonic Ag [Mass/volume] in Pleural fluid | LOINC | TRUE | ug/L | 1.000 | 33,930 |
| 3003785 | Carcinoembryonic Ag [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 1.000 | 2,311,620 |
| 3015054 | Lactate dehydrogenase [Enzymatic activity/volume] in Pleural fluid | LOINC | TRUE |  | 1.000 | 31,940 |
| 3005532 | Lymphocytes/Leukocytes in Pleural fluid | LOINC | TRUE | % | 1.000 | 80,160 |
| 3034459 | Mononuclear cells/Leukocytes in Pleural fluid | LOINC | TRUE | % | 1.000 | 36,910 |
| 3028029 | Mesothelial cells/Leukocytes in Pleural fluid | LOINC | TRUE | % | 1.000 | 18,630 |
| 3040491 | Angiotensin converting enzyme [Enzymatic activity/volume] in Pleural fluid | LOINC | TRUE | U/L | 0.989 | 0 |
| 42529202 | Carcinoembryonic Ag [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | ug/L | 0.945 | 516,400 |
| 3038258 | Carcinoembryonic Ag [Mass/volume] in Pericardial fluid | LOINC | TRUE | ug/L | 0.936 | 0 |
| 40763082 | Lactate dehydrogenase [Enzymatic activity/volume] in Pleural fluid by Lactate to pyruvate reaction | LOINC | TRUE | U/L | 0.934 | 41,890 |
| 3042038 | Carcinoembryonic Ag [Mass/volume] in Peritoneal fluid | LOINC | TRUE | ug/L | 0.934 | 6,280 |
| 3013735 | Carcinoembryonic Ag [Mass/volume] in Body fluid | LOINC | TRUE | ug/L | 0.933 | 88,120 |
| 3011363 | Streptococcus pneumoniae Ag [Presence] in Urine | LOINC | TRUE |  | 0.932 | 153,240 |
| 3026979 | Carcinoembryonic Ag [Moles/volume] in Pleural fluid | LOINC | TRUE | umol/L | 0.927 | 0 |
| 3036353 | Mesothelial cells/Leukocytes in Body fluid | LOINC | TRUE | % | 0.924 | 41,940 |
| 3027665 | Carcinoembryonic Ag [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.915 | 0 |
| 3009274 | Carcinoembryonic Ag [Units/volume] in Pleural fluid | LOINC | TRUE | [iU]/L | 0.914 | 0 |
| 3040757 | Calcium [Moles/volume] in Serum or Plasma --baseline | LOINC | TRUE | mmol/L | 0.912 | 0 |
| 3031199 | Monocytes+Macrophages/Leukocytes in Pleural fluid | LOINC | TRUE | % | 0.911 | 0 |
| 40763081 | Lactate dehydrogenase [Enzymatic activity/volume] in Pleural fluid by Pyruvate to lactate reaction | LOINC | TRUE | U/L | 0.911 | 105,650 |
| 645157 | Carcinoembryonic Ag [Measurement] in Pleural fluid | LOINC | FALSE |  | 0.909 | 0 |
| 3029213 | Adenosine deaminase [Enzymatic activity/volume] in Pericardial fluid | LOINC | TRUE | U/L | 0.908 | 22,240 |
| 3013444 | Carcinoembryonic Ag [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[iU]/L | 0.907 | 37,600 |
| 3006906 | Calcium [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.904 | 385,861,400 |
| 3021347 | Calcium.ionized [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.904 | 1,440,160 |
| 3043694 | Mesothelial cells/Leukocytes in Synovial fluid | LOINC | TRUE | % | 0.903 | 11,650 |
| 646689 | Lactate dehydrogenase [Measurement] in Pleural fluid | LOINC | FALSE |  | 0.903 | 0 |
| 1616377 | Carcinoembryonic Ag [Mass/volume] in Aspirate | LOINC | TRUE | ug/L | 0.902 | 0 |
| 3043712 | Lactate dehydrogenase [Enzymatic activity/volume] in Pericardial fluid | LOINC | TRUE |  | 0.901 | 1,980 |
| 3046289 | Variant lymphocytes/Leukocytes in Pleural fluid | LOINC | TRUE | % | 0.900 | 18,630 |
| 3024271 | Mesothelial cells/Leukocytes in Peritoneal fluid | LOINC | TRUE | % | 0.900 | 21,010 |
| 3033252 | Adenosine deaminase [Enzymatic activity/volume] in Peritoneal fluid | LOINC | TRUE | U/L | 0.899 | 7,600 |
| 647668 | Carcinoembryonic Ag [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.897 | 0 |
| 3037429 | Mononuclear cells/Leukocytes in Pleural fluid by Manual count | LOINC | TRUE | % | 0.897 | 26,140 |
| 3006700 | Mesothelial cells/Leukocytes in Pericardial fluid | LOINC | TRUE | % | 0.890 | 0 |
| 3043387 | Monocytes/Leukocytes in Pleural fluid | LOINC | TRUE | % | 0.889 | 78,870 |
| 3041244 | Adenosine deaminase [Enzymatic activity/volume] in Synovial fluid | LOINC | TRUE | U/L | 0.888 | 0 |
| 3023729 | Carcinoembryonic Ag [Mass/volume] in Cerebral spinal fluid | LOINC | TRUE | ug/L | 0.887 | 0 |
| 3000919 | Neutrophils/Leukocytes in Pleural fluid | LOINC | TRUE | % | 0.887 | 79,580 |
| 3039179 | Angiotensin converting enzyme [Enzymatic activity/volume] in Peritoneal fluid | LOINC | TRUE | U/L | 0.886 | 0 |
| 42868549 | Mononuclear cells/Leukocytes in Pleural fluid by Automated count | LOINC | TRUE | % | 0.886 | 0 |
| 3005162 | Calcium [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.885 | 5,232,020 |
| 3037437 | Adenosine deaminase [Enzymatic activity/volume] in Body fluid | LOINC | TRUE | U/L | 0.879 | 4,130 |
| 3008581 | Lactate dehydrogenase [Enzymatic activity/volume] in Peritoneal fluid | LOINC | TRUE |  | 0.879 | 14,500 |
| 3030872 | Granulocytes [#/volume] in Pleural fluid | LOINC | TRUE | 10*9/L | 0.877 | 2,800 |
| 3002328 | Lymphocytes/Leukocytes in Pleural fluid by Manual count | LOINC | TRUE | % | 0.876 | 95,650 |
| 3000531 | Carcinoembryonic Ag [Mass/volume] in Semen | LOINC | TRUE | ug/L | 0.871 | 0 |
| 3046505 | Aldolase [Enzymatic activity/volume] in Pleural fluid | LOINC | TRUE | U/L | 0.870 | 0 |
| 3013806 | Calcium [Moles/volume] in Specimen | LOINC | TRUE | mmol/L | 0.870 | 30,270 |
| 3033043 | Mononuclear cells/Leukocytes in Pericardial fluid | LOINC | TRUE | % | 0.869 | 2,680 |
| 3039528 | Macrophages/Leukocytes in Pleural fluid by Manual count | LOINC | TRUE | % | 0.868 | 4,900 |
| 3030845 | Lymphocytes [#/volume] in Pleural fluid | LOINC | TRUE | 10*9/L | 0.867 | 3,820 |
| 3016675 | Lactate dehydrogenase [Enzymatic activity/volume] in Synovial fluid | LOINC | TRUE |  | 0.866 | 0 |
| 3043948 | Calcium [Moles/volume] in Serum or Plasma --pre XXX challenge | LOINC | TRUE | mmol/L | 0.866 | 0 |
| 3026051 | Granulocytes/Leukocytes in Pleural fluid | LOINC | TRUE | % | 0.866 | 48,290 |
| 3012215 | Mononuclear cells/Leukocytes in Synovial fluid | LOINC | TRUE | % | 0.862 | 8,420 |
| 3032893 | Mononuclear cells [#/volume] in Pleural fluid | LOINC | TRUE | 10*9/L | 0.862 | 172,770 |
| 3009159 | Mesothelial cells/Leukocytes in Pleural fluid by Manual count | LOINC | TRUE | % | 0.859 | 57,850 |
| 3009960 | Adenosine deaminase [Enzymatic activity/volume] in Blood | LOINC | TRUE | U/L | 0.858 | 1,650 |
| 3032543 | Calcium [Moles/volume] in Venous blood | LOINC | TRUE | mmol/L | 0.857 | 0 |
| 3004064 | Calcium [Moles/volume] corrected for total protein in Serum or Plasma | LOINC | TRUE | mmol/L | 0.857 | 439,500 |
| 3008338 | Lactate dehydrogenase [Enzymatic activity/volume] in Body fluid | LOINC | TRUE |  | 0.855 | 166,890 |
| 3022764 | Mononuclear cells/Leukocytes in Peritoneal fluid | LOINC | TRUE | % | 0.855 | 58,800 |
| 3020059 | Calcium [Moles/volume] corrected for albumin in Serum or Plasma | LOINC | TRUE | mmol/L | 0.855 | 2,606,180 |
| 3034552 | Adenosine deaminase [Enzymatic activity/volume] in Cerebral spinal fluid | LOINC | TRUE | U/L | 0.852 | 12,680 |
| 3052649 | Adenosine deaminase [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.851 | 9,710 |
| 46236341 | Streptococcus pneumoniae Ag [Presence] in Urine by Rapid immunoassay | LOINC | TRUE |  | 0.850 | 4,040 |
| 3048752 | Lipase [Enzymatic activity/volume] in Pleural fluid | LOINC | TRUE | U/L | 0.849 | 1,500 |
| 3011732 | Aspartate aminotransferase [Enzymatic activity/volume] in Pleural fluid | LOINC | TRUE | U/L | 0.848 | 0 |
| 40762116 | Adenosine deaminase [Enzymatic activity/volume] in Peritoneal dialysis fluid | LOINC | TRUE | U/L | 0.848 | 0 |
| 3020392 | Lymphocytes/Leukocytes in Pericardial fluid | LOINC | TRUE | % | 0.846 | 1,400 |
| 3011271 | Mesothelial cells/Leukocytes in Cerebral spinal fluid | LOINC | TRUE | % | 0.841 | 68,730 |
| 3004484 | Streptococcus pneumoniae Ag [Presence] in Sputum | LOINC | TRUE |  | 0.840 | 0 |
| 3004437 | Lymphocytes/Leukocytes in Peritoneal fluid | LOINC | TRUE | % | 0.837 | 61,580 |
| 3030924 | Segmented neutrophils/Leukocytes in Pleural fluid | LOINC | TRUE | % | 0.836 | 0 |
| 3007625 | Streptococcus pneumoniae Ag [Presence] in Specimen | LOINC | TRUE |  | 0.835 | 7,690 |
| 3003329 | Lymphocytes/Leukocytes in Synovial fluid | LOINC | TRUE | % | 0.834 | 50,660 |
| 43055301 | Granulocytes/Leukocytes [Pure number fraction] in Pleural fluid by Manual count | LOINC | TRUE |  | 0.834 | 0 |
| 3024126 | Macrophages/Leukocytes in Body fluid | LOINC | TRUE | % | 0.833 | 11,380 |
| 3000598 | Mesothelial cells/Leukocytes in Body fluid by Manual count | LOINC | TRUE | % | 0.831 | 100,000 |
| 46235443 | Granulocytes [#] in Pleural fluid by Manual count | LOINC | TRUE | 1 | 0.828 | 0 |
| 3013877 | Granulocytes [Presence] in Pleural fluid by Wright stain | LOINC | TRUE |  | 0.827 | 0 |
| 3029170 | Macrophages/Leukocytes in Synovial fluid | LOINC | TRUE | % | 0.826 | 39,950 |
| 3009991 | Angiotensin converting enzyme [Enzymatic activity/volume] in Cerebral spinal fluid | LOINC | TRUE | U/L | 0.824 | 12,630 |
| 3036468 | Granulocytes/Leukocytes in Pleural fluid by Manual count | LOINC | TRUE | % | 0.824 | 19,520 |
| 3032894 | Unidentified cells/Leukocytes in Pleural fluid | LOINC | TRUE | % | 0.824 | 0 |
| 3007023 | Streptococcus pneumoniae Ag [Presence] in Serum | LOINC | TRUE |  | 0.820 | 17,890 |
| 3034780 | Angiotensin converting enzyme [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.815 | 208,090 |
| 3036335 | Angiotensin converting enzyme [Enzymatic activity/volume] in Blood | LOINC | TRUE | U/L | 0.814 | 8,170 |
| 40757623 | Alanine aminotransferase [Enzymatic activity/volume] in Pleural fluid | LOINC | TRUE | U/L | 0.801 | 0 |
| 37172468 | Pneumococcal antigen in urine qualitative result | SNOMED | TRUE |  | 0.797 | 0 |
| 3004319 | Pneumocystis jirovecii Ag [Presence] in Urine | LOINC | TRUE |  | 0.795 | 0 |
| 3014286 | Streptococcus pneumoniae Ag [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 0.791 | 5,680 |
| 3022380 | Streptococcus agalactiae Ag [Presence] in Urine | LOINC | TRUE |  | 0.787 | 0 |
| 3015401 | Amylase [Enzymatic activity/volume] in Pleural fluid | LOINC | TRUE | U/L | 0.784 | 49,570 |
| 3043216 | Cardiovascular physiologic and EKG assessment panel | LOINC | TRUE |  | 0.695 | 0 |
| 3023075 | Type of EKG leads | LOINC | TRUE |  | 0.684 | 0 |
| 1988764 | Electromyography panel | LOINC | TRUE |  | 0.654 | 0 |
| 1259654 | Diagnostic multisection transesophageal and cardioversion panel Heart | LOINC | TRUE |  | 0.652 | 0 |
| 1988411 | Permanent pacemaker panel | LOINC | TRUE |  | 0.642 | 0 |
| 3044933 | Cardiac 2D echo panel | LOINC | TRUE |  | 0.641 | 2,810 |
| 3013512 | EKG study | LOINC | TRUE |  | 0.638 | 19,566,170 |
| 1988318 | Temporary pacemaker panel | LOINC | TRUE |  | 0.628 | 0 |
| 3044671 | QRS duration {Electrocardiograph lead} | LOINC | TRUE |  | 0.625 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 752 | p-ca | mmol/l | mmol/l | 460902 | 120058 | 99% | name+unit+values | 0.01 | [2.21, 2.27, 2.31, 2.34, 2.37, 2.4, 2.43, 2.47, 2.53] | AF[2.15,2.51] AM[2.15,2.51] MF[2.15,2.54] MM[2.15,2.55] | N[133833];A[38470];L[7631];LL[44];H[33484];HH[188] | P -Kalsium | Plasma |  | Calcium [Moles/volume] in Serum or Plasma |
| 753 | p-ca |  |  | 5915 | 3438 | 1% | name | 100 |  | AF[2.15,2.51] AM[2.15,2.51] | N[27];A[796] | P -Kalsium | Plasma |  | Calcium [Moles/volume] in Serum or Plasma |
| 754 | p-cea | ug/l | ug/l | 57328 | 13972 | 84% | name+unit+values | 2.65 | [1.6, 2, 2.4, 2.8, 3.4, 4.2, 5.7, 9.3, 30.7] | AF[0,4.61] AM[0,4.62] | N[5605];A[18357];H[2288] | P -Karsinoembryonaalinen antigeeni | Plasma |  | Carcinoembryonic Ag [Mass/volume] in Serum or Plasma |
| 755 | p-cea |  |  | 10954 | 4044 | 16% | name | 100 |  | AF[0,4.73] AM[0,4.74] | N[1403] | P -Karsinoembryonaalinen antigeeni | Plasma |  | Carcinoembryonic Ag [Mass/volume] in Serum or Plasma |
| 756 | pf-ace | u/l | u/l | 324 | 298 | 66% | name+unit+values | 3.4 | [6.4, 10, 13, 16, 18, 20, 24, 29, 37] |  | N[43] | Pf-Angiotensiini-1-konvertaasi | Pleural fluid |  | Angiotensin I converting enzyme [Enzymatic activity/volume] in Pleural fluid |
| 757 | pf-ace |  |  | 169 | 160 | 34% | name | 100 |  |  | N[29] | Pf-Angiotensiini-1-konvertaasi | Pleural fluid |  | Angiotensin I converting enzyme [Enzymatic activity/volume] in Pleural fluid |
| 758 | pf-ada | u/l | u/l | 3896 | 3102 | 90% | name+unit+values | 0.13 | [4, 5, 7, 8, 9, 11, 14, 17, 25] |  | N[904] | Pf-Adenosiinideaminaasi | Pleural fluid |  | Adenosine deaminase [Enzymatic activity/volume] in Pleural fluid |
| 759 | pf-ada |  |  | 447 | 394 | 10% | name | 92.62 |  |  | N[11] | Pf-Adenosiinideaminaasi | Pleural fluid |  | Adenosine deaminase [Enzymatic activity/volume] in Pleural fluid |
| 760 | pf-cea | ug/l | ug/l | 816 | 682 | 52% | name+unit+values | 4.66 | [0.7, 1.1, 1.3, 1.5, 2, 2.5, 4.5, 25, 280] |  | N[43] | Pf-Karsinoembryonaalinen antigeeni | Pleural fluid |  | Carcinoembryonic Ag [Mass/volume] in Pleural fluid |
| 761 | pf-cea |  |  | 749 | 594 | 48% | name | 97.06 |  |  | N[43] | Pf-Karsinoembryonaalinen antigeeni | Pleural fluid |  | Carcinoembryonic Ag [Mass/volume] in Pleural fluid |
| 762 | pf-ld | u/l | u/l | 5239 | 4019 | 93% | name+unit+values | 0.15 | [73, 95, 121, 153, 194, 250, 337, 496, 885.5] |  | N[880];A[21] | Pf-Laktaattidehydrogenaasi | Pleural fluid |  | Lactate dehydrogenase [Enzymatic activity/volume] in Pleural fluid |
| 763 | pf-ld |  |  | 419 | 376 | 7% | name | 93.32 |  |  | N[20] | Pf-Laktaattidehydrogenaasi | Pleural fluid |  | Lactate dehydrogenase [Enzymatic activity/volume] in Pleural fluid |
| 764 | pf-ly | % | % | 490 | 394 | 97% | name+unit+values | 0 | [8, 19, 33, 47, 58, 70, 78, 87, 93] |  |  |  | Pleural fluid |  | Lymphocytes/Leukocytes in Pleural fluid |
| 765 | pf-ly |  |  | 14 | 13 | 3% | name | 100 |  |  |  |  | Pleural fluid |  | Lymphocytes/Leukocytes in Pleural fluid |
| 766 | pf-makro | % | % | 29 | 16 | 67% | name+unit | 0 |  |  |  |  | Pleural fluid |  | Macrophages/Leukocytes in Pleural fluid |
| 767 | pf-makro |  |  | 14 | 10 | 33% | name | 100 |  |  |  |  | Pleural fluid |  | Macrophages/Leukocytes in Pleural fluid |
| 768 | pf-meso | % | % | 29 | 16 | 67% | name+unit | 0 |  |  |  |  | Pleural fluid |  | Mesothelial cells/Leukocytes in Pleural fluid |
| 769 | pf-meso |  |  | 14 | 10 | 33% | name | 100 |  |  |  |  | Pleural fluid |  | Mesothelial cells/Leukocytes in Pleural fluid |
| 770 | pf-mn |  |  | 21 | 18 | 100% | name | 23.81 |  |  |  |  | Pleural fluid |  | Mononuclear cells/Leukocytes in Pleural fluid |
| 771 | pf-pmn | % | % | 562 | 398 | 92% | name+unit+values | 0 | [2, 3, 5, 8, 11, 16, 25, 39, 64] |  |  |  | Pleural fluid |  | Polymorphonuclear cells/Leukocytes in Pleural fluid |
| 772 | pf-pmn |  |  | 46 | 39 | 8% | name | 67.39 |  |  |  |  | Pleural fluid |  | Polymorphonuclear cells/Leukocytes in Pleural fluid |
| 773 | pneag |  |  | 244 | 174 | 100% | name | 100 |  |  |  |  |  |  | Pneumococcus Ag [Presence] in Urine |
| 774 | pt-ekg |  |  | 14773 | 6114 | 100% | name | 100 |  |  |  |  | Patient |  | 12 lead EKG panel |

