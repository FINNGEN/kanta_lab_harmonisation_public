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
Here is group 120.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3001467 | Alkaline phosphatase.bone [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 1.000 | 17,390 |
| 3035400 | Alkaline phosphatase.liver [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 1.000 | 16,160 |
| 3020013 | Alkaline phosphatase.intestinal [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 1.000 | 11,270 |
| 3000475 | Leukocytes [#/volume] in Synovial fluid | LOINC | TRUE | 10*6/L | 1.000 | 33,280 |
| 3018910 | Alkaline phosphatase.bone [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.966 | 55,160 |
| 42870305 | Alkaline phosphatase.intestinal 2 [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.956 | 0 |
| 42870306 | Alkaline phosphatase.intestinal 3 [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.951 | 0 |
| 3036185 | Alkaline phosphatase.liver 2 [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.946 | 44,200 |
| 3035062 | Alkaline phosphatase.liver 1 [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.940 | 2,690 |
| 3033195 | Leukocytes other [#/volume] in Synovial fluid | LOINC | TRUE | 10*9/L | 0.931 | 0 |
| 3035995 | Alkaline phosphatase [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.930 | 233,686,740 |
| 3003985 | Beta hydroxybutyrate [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.927 | 208,010 |
| 42868350 | 3-Hydroxyisobutyrate [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.926 | 0 |
| 3033878 | Leukocytes [#/volume] in Synovial fluid by Manual count | LOINC | TRUE | 10*6/L | 0.924 | 137,020 |
| 3038189 | Leukocytes [#/volume] in Synovial fluid by Automated count | LOINC | TRUE | 10*6/L | 0.923 | 13,300 |
| 46234831 | Other cells/Leukocytes in Synovial fluid by Manual count | LOINC | TRUE | % | 0.918 | 2,190 |
| 3008109 | Cells [#/volume] in Peritoneal fluid by Manual count | LOINC | TRUE | 10*9/L | 0.914 | 0 |
| 3015187 | Cells [#/volume] in Synovial fluid by Manual count | LOINC | TRUE | 10*9/L | 0.914 | 12,520 |
| 3036391 | Cells Counted Total [#] in Synovial fluid | LOINC | TRUE | 1 | 0.914 | 15,210 |
| 46234832 | Other cells/Leukocytes in Pleural fluid by Manual count | LOINC | TRUE | % | 0.911 | 0 |
| 3018425 | Cells [#/volume] in Pleural fluid by Manual count | LOINC | TRUE | 10*9/L | 0.911 | 0 |
| 3004206 | Cells Counted Total [#] in Cerebral spinal fluid | LOINC | TRUE | 1 | 0.910 | 215,500 |
| 3007970 | Alkaline phosphatase.bile [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.909 | 0 |
| 3035211 | Cells Counted Total [#] in Peritoneal fluid | LOINC | TRUE | 1 | 0.908 | 11,100 |
| 46234826 | Other cells/Leukocytes in Peritoneal fluid by Manual count | LOINC | TRUE | % | 0.907 | 88,370 |
| 46235077 | Alkaline phosphatase [Enzymatic activity/volume] in Serum, Plasma or Blood | LOINC | TRUE | U/L | 0.903 | 64,100 |
| 3035191 | Cells Counted Total [#] in Pleural fluid | LOINC | TRUE | 1 | 0.903 | 8,540 |
| 3028622 | Alkaline phosphatase.lung [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.897 | 0 |
| 3008359 | Neutrophils [#/volume] in Synovial fluid | LOINC | TRUE | 10*9/L | 0.896 | 9,840 |
| 40761570 | Nucleated cells [#/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*9/L | 0.894 | 40,800 |
| 21491052 | 3,4-Dihydroxybutyrate [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.893 | 0 |
| 645900 | Alkaline phosphatase.bone [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.888 | 0 |
| 3031142 | Granulocytes [#/volume] in Synovial fluid | LOINC | TRUE | 10*9/L | 0.886 | 6,450 |
| 3003279 | Alkaline phosphatase.liver [Enzymatic activity/volume] in Serum or Plasma by Heat stability | LOINC | TRUE | U/L | 0.885 | 0 |
| 46235531 | Other cells [#/volume] in Peritoneal fluid by Manual count | LOINC | TRUE | 10*9/L | 0.884 | 0 |
| 40771018 | Leukocytes other [#/volume] in Synovial fluid by Manual count | LOINC | TRUE | 10*9/L | 0.883 | 0 |
| 3032064 | Lymphocytes [#/volume] in Synovial fluid | LOINC | TRUE | 10*9/L | 0.881 | 4,660 |
| 3002214 | Alkaline phosphatase.renal [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.881 | 0 |
| 46234827 | Other cells [#/volume] in Synovial fluid by Manual count | LOINC | TRUE | 10*9/L | 0.880 | 0 |
| 3023199 | Leukocytes [#/volume] in Pleural fluid | LOINC | TRUE | 10*9/L | 0.880 | 73,380 |
| 46234830 | Other cells [#/volume] in Pleural fluid by Manual count | LOINC | TRUE | 10*9/L | 0.878 | 0 |
| 42868348 | 3-Hydroxyglutarate [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.876 | 0 |
| 3032916 | Mesothelial cells [#/volume] in Peritoneal fluid | LOINC | TRUE | 10*9/L | 0.875 | 1,700 |
| 42868344 | 2-Hydroxyisobutyrate [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.874 | 0 |
| 37171117 | 3-Hydroxybutyrate molar concentration in plasma | SNOMED | TRUE |  | 0.874 | 0 |
| 3023487 | Leukocytes [#/volume] in Peritoneal fluid | LOINC | TRUE | 10*9/L | 0.873 | 32,990 |
| 3000850 | Epithelial cells [#/volume] in Urine | LOINC | TRUE | 10*6/L | 0.873 | 667,050 |
| 3012720 | Neutrophils [#/volume] in Peritoneal fluid | LOINC | TRUE | 10*9/L | 0.873 | 0 |
| 1092084 | Beta hydroxybutyrate [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.873 | 0 |
| 4263865 | Cell count of synovial fluid | SNOMED | TRUE |  | 0.872 | 0 |
| 3965153 | 2-Ketobutyrate [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.871 | 0 |
| 3001110 | Alkaline phosphatase [Enzymatic activity/volume] in Blood | LOINC | TRUE | U/L | 0.871 | 1,880,530 |
| 3040145 | Nucleated cells [#/volume] in Peritoneal fluid by Manual count | LOINC | TRUE | 10*9/L | 0.870 | 28,940 |
| 42868340 | Alpha hydroxybutyrate [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.869 | 0 |
| 3031154 | Granulocytes [#/volume] in Peritoneal fluid | LOINC | TRUE | 10*9/L | 0.867 | 40,790 |
| 3032928 | Mesothelial cells [#/volume] in Pleural fluid | LOINC | TRUE | 10*9/L | 0.866 | 2,590 |
| 3042324 | Beta hydroxybutyrate + Gamma aminobutyrate [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.866 | 0 |
| 3016543 | Leukocytes [#/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*6/L | 0.866 | 149,180 |
| 40762000 | Nucleated cells [#/volume] in Cerebral spinal fluid by Manual count | LOINC | TRUE | 10*9/L | 0.864 | 4,430 |
| 3029856 | Leukocytes [#/volume] in Peritoneal dialysis fluid | LOINC | TRUE | 10*9/L | 0.863 | 6,270 |
| 40761998 | Nucleated cells [#/volume] in Pleural fluid by Manual count | LOINC | TRUE | 10*9/L | 0.862 | 22,960 |
| 3042923 | Malignant cells/cells in Pleural fluid | LOINC | TRUE | % | 0.862 | 10,320 |
| 3029037 | Other cells/Leukocytes [Identifier] in Synovial fluid | LOINC | TRUE |  | 0.861 | 0 |
| 3041372 | Nucleated cells [#/volume] in Cerebral spinal fluid by Automated count | LOINC | TRUE | 10*9/L | 0.861 | 108,960 |
| 3018747 | Beta hydroxybutyrate [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.860 | 132,520 |
| 4016233 | Cell count, peritoneal fluid | SNOMED | TRUE |  | 0.860 | 0 |
| 3039497 | Nucleated cells [#/volume] in Synovial fluid by Manual count | LOINC | TRUE | 10*9/L | 0.859 | 6,030 |
| 3041408 | Nucleated cells [#/volume] in Peritoneal fluid by Automated count | LOINC | TRUE | 10*9/L | 0.857 | 5,360 |
| 42868331 | 3-Hydroxy,3-Methylglutarate [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.857 | 0 |
| 3033463 | Neutrophils [#/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*9/L | 0.856 | 59,040 |
| 3051091 | 3-Hydroxyvalerate [Moles/volume] in Plasma | LOINC | TRUE | umol/L | 0.855 | 0 |
| 3040562 | Leukocytes [#/volume] in Peritoneal dialysis fluid by Manual count | LOINC | TRUE | 10*9/L | 0.855 | 0 |
| 40771003 | Mesothelial cells [#/volume] in Pleural fluid by Manual count | LOINC | TRUE | 10*9/L | 0.854 | 0 |
| 4016234 | Cell count, pleural fluid | SNOMED | TRUE |  | 0.854 | 0 |
| 1761382 | Granulocytes [#/volume] in Peritoneal dialysis fluid by Automated count | LOINC | TRUE | 10*9/L | 0.853 | 0 |
| 3034891 | Synovial lining cells/cells in Synovial fluid | LOINC | TRUE | % | 0.853 | 28,280 |
| 3002125 | Leukocytes [#/volume] in Cerebral spinal fluid by Automated count | LOINC | TRUE | 10*6/L | 0.851 | 17,720 |
| 3042713 | Malignant cells/cells in Peritoneal fluid | LOINC | TRUE | % | 0.851 | 15,010 |
| 1988100 | Leukocytes [#/volume] in Peritoneal dialysis fluid by Automated count | LOINC | TRUE | 10*9/L | 0.851 | 0 |
| 3041079 | Nucleated cells [#/volume] in Pleural fluid by Automated count | LOINC | TRUE | 10*9/L | 0.850 | 73,890 |
| 3023694 | Leukocytes [#/volume] in Cerebral spinal fluid by Manual count | LOINC | TRUE | 10*6/L | 0.849 | 132,110 |
| 3024271 | Mesothelial cells/Leukocytes in Peritoneal fluid | LOINC | TRUE | % | 0.849 | 21,010 |
| 3028029 | Mesothelial cells/Leukocytes in Pleural fluid | LOINC | TRUE | % | 0.847 | 18,630 |
| 44786796 | Mononuclear cells [#/volume] in Peritoneal dialysis fluid | LOINC | TRUE | 10*9/L | 0.847 | 0 |
| 3022764 | Mononuclear cells/Leukocytes in Peritoneal fluid | LOINC | TRUE | % | 0.846 | 58,800 |
| 3031178 | Nonhematic cells [#/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*9/L | 0.846 | 0 |
| 1988206 | Nucleated cells [#/volume] in Synovial fluid by Automated count | LOINC | TRUE | 10*9/L | 0.846 | 0 |
| 3005090 | Alkaline phosphatase [Enzymatic activity/volume] in Body fluid | LOINC | TRUE | U/L | 0.846 | 2,542,480 |
| 3004560 | Lymphocytes [#/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*9/L | 0.844 | 108,590 |
| 1091304 | Synovial lining cells [#/volume] in Synovial fluid by Manual count | LOINC | TRUE | 10*9/L | 0.844 | 0 |
| 3049121 | 3-Hydroxypropionate (3-OH-C3) [Moles/volume] in Plasma | LOINC | TRUE | umol/L | 0.841 | 0 |
| 4133662 | Peritoneal dialysis fluid cell count | SNOMED | TRUE |  | 0.841 | 0 |
| 3043606 | Malignant cells/cells in Pleural fluid by Manual count | LOINC | TRUE | % | 0.841 | 0 |
| 3032882 | Unidentified cells/Leukocytes in Peritoneal fluid | LOINC | TRUE | % | 0.840 | 0 |
| 3008838 | Granulocytes/Leukocytes in Peritoneal fluid | LOINC | TRUE | % | 0.840 | 88,370 |
| 3021538 | Neutrophils [#/volume] in Pleural fluid | LOINC | TRUE | 10*9/L | 0.839 | 4,140 |
| 3045971 | Malignant cells/cells in Synovial fluid | LOINC | TRUE | % | 0.838 | 0 |
| 44786797 | Granulocytes [#/volume] in Peritoneal dialysis fluid | LOINC | TRUE | 10*9/L | 0.835 | 0 |
| 3042699 | Malignant cells/cells in Peritoneal fluid by Manual count | LOINC | TRUE | % | 0.835 | 0 |
| 3038078 | Mesothelial cells/Leukocytes in Peritoneal fluid by Manual count | LOINC | TRUE | % | 0.834 | 81,850 |
| 3032894 | Unidentified cells/Leukocytes in Pleural fluid | LOINC | TRUE | % | 0.833 | 0 |
| 3032908 | Unidentified cells/Leukocytes in Synovial fluid | LOINC | TRUE | % | 0.832 | 13,430 |
| 3009159 | Mesothelial cells/Leukocytes in Pleural fluid by Manual count | LOINC | TRUE | % | 0.832 | 57,850 |
| 3040573 | Erythrocytes [#/volume] in Peritoneal dialysis fluid by Manual count | LOINC | TRUE | 10*6/L | 0.830 | 22,960 |
| 3042862 | CD235a cells/cells in Peritoneal fluid | LOINC | TRUE | % | 0.830 | 0 |
| 3045251 | Malignant cells/cells in Synovial fluid by Manual count | LOINC | TRUE | % | 0.828 | 0 |
| 3004391 | Epithelial cells [#/volume] in Urine by Manual count | LOINC | TRUE | 10*6/L | 0.827 | 139,050 |
| 36303442 | Epithelial cells [#/volume] in Urine by Automated | LOINC | TRUE | 10*6/L | 0.826 | 211,150 |
| 46234828 | Other cells/Leukocytes in Pericardial fluid by Manual count | LOINC | TRUE | % | 0.826 | 0 |
| 43054874 | Cells [#/volume] in Body fluid | LOINC | TRUE | 10*9/L | 0.824 | 17,590 |
| 3042479 | Alkaline phosphatase.bone [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.824 | 2,200 |
| 3043408 | CD235a cells/cells in Pleural fluid | LOINC | TRUE | % | 0.819 | 0 |
| 3036353 | Mesothelial cells/Leukocytes in Body fluid | LOINC | TRUE | % | 0.819 | 41,940 |
| 1469591 | Tubular cells [#/volume] in Urine sediment | LOINC | TRUE | /uL | 0.817 | 0 |
| 3002582 | Erythrocytes [#/volume] in Urine | LOINC | TRUE | 10*6/L | 0.816 | 2,559,630 |
| 3003650 | Alkaline phosphatase [Mass/volume] in Body fluid | LOINC | TRUE | ug/L | 0.815 | 2,830 |
| 3002069 | Alkaline phosphatase.bone/Alkaline phosphatase.total in Serum or Plasma | LOINC | TRUE | % | 0.809 | 107,140 |
| 44816887 | Alkaline phosphatase.bone [Z-score] in Serum or Plasma | LOINC | TRUE | 1 | 0.807 | 0 |
| 3002555 | Alkaline phosphatase [Mass/volume] in Urine | LOINC | TRUE | ug/L | 0.802 | 0 |
| 3022036 | Colony count [#/volume] in Urine | LOINC | TRUE | 10*6/L | 0.798 | 131,340 |
| 1091200 | Bacteria [#/volume] in Urine | LOINC | TRUE | 10*6/L | 0.790 | 0 |
| 3001695 | Erythrocytes [#/volume] in Urine by Manual count | LOINC | TRUE | 10*6/L | 0.783 | 221,540 |
| 1092301 | Erythrocytes [#/volume] in Urine sediment | LOINC | TRUE | 10*12/L | 0.782 | 0 |
| 3047120 | Alkaline phosphatase.liver+bone [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.761 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3321 | afosluu | u/l | u/l | 90 | 76 | 100% | name+unit+values | 0 | [31, 34, 40, 44, 52, 58, 69, 87, 133] |  |  |  |  |  | Alkaline phosphatase.bone [Enzymatic activity/volume] in Serum or Plasma |
| 3322 | afosluusto | u/l | u/l | 630 | 555 | 74% | name+unit+values | 0 | [25, 33, 39, 47, 56, 63, 73, 83, 115] | AF[0,66] | N[28] |  |  |  | Alkaline phosphatase.bone [Enzymatic activity/volume] in Serum or Plasma |
| 3323 | afosluusto |  |  | 217 | 203 | 26% | name+values | 4.15 | [24, 33, 38, 43, 51, 58, 62, 77, 102] | AF[0,66] AM[0,77] | N[18];H[9] |  |  |  | Alkaline phosphatase.bone [Enzymatic activity/volume] in Serum or Plasma |
| 3324 | afosmaks2 | u/l | u/l | 68 | 56 | 100% | name+unit | 0 |  |  |  |  |  |  | Alkaline phosphatase.liver [Enzymatic activity/volume] in Serum or Plasma |
| 3325 | afosmaksa1 | u/l | u/l | 673 | 589 | 75% | name+unit+values | 0 | [31, 42, 53, 61, 69, 78, 93, 112, 156] | AF[0,68] | N[27] |  |  |  | Alkaline phosphatase.liver [Enzymatic activity/volume] in Serum or Plasma |
| 3326 | afosmaksa1 |  |  | 221 | 207 | 25% | name+values | 5.43 | [32, 44, 54, 62, 70, 77, 87, 98, 123] | AF[0,68] AM[0,67] | N[14];H[13] |  |  |  | Alkaline phosphatase.liver [Enzymatic activity/volume] in Serum or Plasma |
| 3327 | afosmaksa2 | u/l | u/l | 604 | 532 | 74% | name+unit+values | 0.17 | [4, 5, 7, 8, 10, 13, 21, 32, 65] | AF[0,12] | N[28] |  |  |  | Alkaline phosphatase.liver [Enzymatic activity/volume] in Serum or Plasma |
| 3328 | afosmaksa2 |  |  | 216 | 202 | 26% | name+values | 4.17 | [4, 5, 6, 7, 9, 11, 14, 24, 43] | AF[0,12] AM[0,12] | N[16];H[10] |  |  |  | Alkaline phosphatase.liver [Enzymatic activity/volume] in Serum or Plasma |
| 3329 | afossuoli | u/l | u/l | 478 | 420 | 53% | name+unit+values | 18.2 | [2, 3, 5, 6, 8, 11, 14, 20, 30] | AF[0,12] | N[20] |  |  |  | Alkaline phosphatase.intestinal [Enzymatic activity/volume] in Serum or Plasma |
| 3330 | afossuoli |  |  | 428 | 392 | 47% | name+values | 69.16 | [2, 3, 4, 6, 8, 10, 14, 17, 25] | AF[0,12] AM[0,12] | N[16];H[11] |  |  |  | Alkaline phosphatase.intestinal [Enzymatic activity/volume] in Serum or Plasma |
| 3331 | as-muutsol | % | % | 258 | 160 | 41% | name+unit+values | 17.83 | [0, 2, 3, 6, 8, 12, 16, 25, 42] |  |  |  | Ascitic fluid |  | Other cells/100 cells counted in Peritoneal fluid |
| 3332 | as-muutsol |  |  | 366 | 159 | 59% | name | 97.54 |  |  |  |  | Ascitic fluid |  | Other cells/100 cells counted in Peritoneal fluid |
| 3333 | as-solut |  |  | 2711 | 1406 | 77% | name | 99.19 |  |  | N[649] | As-Solut | Ascitic fluid |  | Cells counted [#/volume] in Peritoneal fluid |
| 3334 | fp-ohbutyr | mmol/l | mmol/l | 47 | 41 | 78% | name+unit | 0 |  |  | A[25] |  | Fasting plasma |  | 3-Hydroxybutyrate [Moles/volume] in Plasma |
| 3335 | fp-ohbutyr |  |  | 13 | 13 | 22% | name | 100 |  |  |  |  | Fasting plasma |  | 3-Hydroxybutyrate [Moles/volume] in Plasma |
| 3336 | fs-ohbutyr | mmol/l | mmol/l | 22 | 8 | 100% | name+unit | 0 |  |  | A[12] | fS-Beeta-hydroksibutyraatti | Fasting serum |  | 3-Hydroxybutyrate [Moles/volume] in Serum or Plasma |
| 3337 | li-solut |  |  | 15348 | 10662 | 100% | name | 100 |  |  | N[2442] | Li-Solut | Cerebrospinal fluid |  | Cells counted [#/volume] in Cerebral spinal fluid |
| 3338 | p-ohbut | mmol/l | mmol/l | 61 | 43 | 50% | name+unit | 0 |  |  | N[9];A[26] | P -Hydroksivoihappo | Plasma |  | 3-Hydroxybutyrate [Moles/volume] in Plasma |
| 3339 | p-ohbut |  |  | 61 | 55 | 50% | name | 78.69 |  | AF[,0.3] AM[,0.3] | N[7] | P -Hydroksivoihappo | Plasma |  | 3-Hydroxybutyrate [Moles/volume] in Plasma |
| 3340 | p-ohbutyr | mmol/l | mmol/l | 1116 | 413 | 74% | name+unit+values | 2.78 | [0.13, 0.2, 0.33, 0.5, 0.79, 1.15, 1.81, 2.6, 3.8] | AF[0,0.32] AM[0,0.33] | N[50];A[537];H[248];HH[21] | P -Beeta-hydroksibutyraatti | Plasma |  | 3-Hydroxybutyrate [Moles/volume] in Plasma |
| 3341 | p-ohbutyr |  |  | 384 | 256 | 26% | name | 94.79 |  | AF[0,0.27] AM[0,0.31] | N[103];A[11] | P -Beeta-hydroksibutyraatti | Plasma |  | 3-Hydroxybutyrate [Moles/volume] in Plasma |
| 3342 | pd-solut |  |  | 514 | 105 | 34% | name | 100 |  |  | N[14] | Pd-Solut | Peritoneal dialysis fluid |  | Cells counted [#/volume] in Peritoneal dialysis fluid |
| 3343 | pf-muutsol | % | % | 380 | 307 | 48% | name+unit+values | 12.63 | [0, 1, 2, 3, 5, 8, 15, 23, 40] |  |  |  | Pleural fluid |  | Other cells/100 cells counted in Pleural fluid |
| 3344 | pf-muutsol |  |  | 405 | 309 | 52% | name | 100 |  |  |  |  | Pleural fluid |  | Other cells/100 cells counted in Pleural fluid |
| 3345 | pf-solut |  |  | 6567 | 4482 | 84% | name | 99.86 |  |  | N[1736] | Pf-Solut | Pleural fluid |  | Cells counted [#/volume] in Pleural fluid |
| 3346 | s-afosluu | u/l | u/l | 106 | 97 | 62% | name+unit+values | 0 | [26, 31, 36, 40, 42, 51, 60, 70, 98] |  | A[21] | S -Alkalinen fosfataasi, luuspesifinen | Serum |  | Alkaline phosphatase.bone [Enzymatic activity/volume] in Serum |
| 3347 | s-afosluu | ug/l | ug/l | 31 | 27 | 18% | name+unit | 0 |  | AF[6,22.7] | N[6];A[7];H[7] | S -Alkalinen fosfataasi, luuspesifinen | Serum |  | Alkaline phosphatase.bone [Mass/volume] in Serum |
| 3348 | sy-muutsol | % | % | 994 | 701 | 31% | name+unit+values | 33.4 | [0, 0, 0, 1, 2, 3, 4, 7, 12] |  |  |  | Synovial fluid |  | Other cells/100 cells counted in Synovial fluid |
| 3349 | sy-muutsol |  |  | 2247 | 1629 | 69% | name+values | 94.26 | [0, 0, 1, 1, 2, 3, 4, 7, 11] |  | N[10] |  | Synovial fluid |  | Other cells/100 cells counted in Synovial fluid |
| 3350 | sy-solut |  |  | 12462 | 8582 | 74% | name+values | 96.31 | [90, 155, 276, 459, 1280, 2920, 5260, 9184, 18340] | AF[0,200] AM[0,198.48] | N[3039];A[114];H[45] | Sy-Solut | Synovial fluid |  | Cells counted [#/volume] in Synovial fluid |
| 3351 | sy-solut,sy-leuk |  |  | 8 | 8 | 100% | name | 0 |  |  |  |  | Synovial fluid |  | Leukocytes [#/volume] in Synovial fluid |
| 3352 | u-solu |  |  | 2077 | 1198 | 100% | name | 100 |  |  | N[753] |  | Urine |  | Cells [#/volume] in Urine |
| 3353 | u-solu. |  |  | 88090 | 24030 | 100% | name | 99.97 |  |  | N[127] |  | Urine |  | Cells [#/volume] in Urine |
| 3354 | u-solut | e6/l | e6/l | 233 | 138 | 0% | name+unit+values | 0 | [0.2, 1, 1.2, 1.5, 1.8, 2.2, 2.8, 4.2, 7.8] | AF[0,9.37] AM[0,9.2] | N[180];H[23] | U -Solut | Urine |  | Cells [#/volume] in Urine |
| 3355 | u-solut |  |  | 603516 | 167215 | 100% | name | 99.98 |  | AM[0,15.1] | N[119353];A[355] | U -Solut | Urine |  | Cells [#/volume] in Urine |
| 3356 | u-solutla |  |  | 7471 | 2878 | 100% | name | 100 |  |  |  |  | Urine |  | Cells [#/volume] in Urine |

