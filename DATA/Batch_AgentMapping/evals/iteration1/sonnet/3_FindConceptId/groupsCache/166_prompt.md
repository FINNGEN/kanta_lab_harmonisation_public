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
Here is group 166.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3010503 | CD19 cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 1.000 | 208,520 |
| 1092118 | CD19 cells/Lymphocytes in Blood | LOINC | TRUE | % | 1.000 | 0 |
| 3011412 | CD3 cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 1.000 | 521,710 |
| 1175426 | CD3 cells/Lymphocytes in Blood | LOINC | TRUE | % | 1.000 | 0 |
| 42868691 | Thyroxine (T4) free [Moles/volume] in Serum or Plasma by Dialysis | LOINC | TRUE | pmol/L | 0.976 | 0 |
| 3045066 | Thymidine kinase [Enzymatic activity/volume] in Serum | LOINC | TRUE | U/L | 0.970 | 0 |
| 3015455 | CD16+CD56+ cells/cells in Blood | LOINC | TRUE | % | 0.956 | 206,110 |
| 3028167 | CD3+CD4+ (T4 helper) cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.954 | 1,335,590 |
| 3024675 | Thyroxine (T4) free [Mass/volume] in Serum or Plasma by Dialysis | LOINC | TRUE | ng/L | 0.947 | 186,110 |
| 36203590 | CD3+CD8+CD45RO+ cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.939 | 0 |
| 3009722 | CD16C+CD56+ cells/cells in Blood | LOINC | TRUE | % | 0.936 | 0 |
| 36303864 | CD3+CD45+ cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.935 | 0 |
| 36305673 | CD3-CD45+ cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.927 | 0 |
| 3010657 | Triiodothyronine (T3) Free [Mass/volume] in Serum or Plasma by Dialysis | LOINC | TRUE | ng/L | 0.926 | 43,110 |
| 36304682 | CD19+IgM+ cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.922 | 0 |
| 36304345 | CD19+21- cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.920 | 0 |
| 3016228 | CD19 cells/cells in Blood | LOINC | TRUE | % | 0.918 | 204,270 |
| 3032382 | CD3+TCR alpha beta+ cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.918 | 24,740 |
| 36304975 | CD3+CD8+CD27-CD45RO+CD62L- cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.913 | 0 |
| 40762240 | CD19+CD38+ cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.913 | 0 |
| 36306039 | CD3+CD8+CD28+HLA DR+ cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.913 | 0 |
| 40763489 | CD19+CD103+ cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.912 | 0 |
| 3019424 | CD4+CD45+ cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.912 | 0 |
| 36203592 | CD3+CD4+CD45RO+ cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.911 | 0 |
| 3010993 | CD3 cells [#/volume] in Specimen | LOINC | TRUE | 10*6/L | 0.910 | 5,610 |
| 36303696 | CD19+CD27+ cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.908 | 0 |
| 3025815 | CD19 cells [#/volume] in Specimen | LOINC | TRUE | 10*6/L | 0.907 | 187,610 |
| 3034793 | CD19 cells [#/volume] in Bone marrow | LOINC | TRUE | 10*6/L | 0.905 | 0 |
| 40757349 | CD3+CD4+ (T4 helper) cells/CD3+CD8+ (T8 suppressor cells) cells [# Ratio] in Blood | LOINC | TRUE | % | 0.905 | 1,059,540 |
| 3965484 | CD3 cells [#/volume] in Blood from Donor | LOINC | TRUE | 10*6/L | 0.905 | 0 |
| 3013936 | CD3+HLA-DR+ cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.905 | 14,500 |
| 36031176 | CD3+CD8+CD27+CD45RO+CD62L+ cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.904 | 0 |
| 3029057 | CD3+CD8+CD57+ cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.903 | 4,590 |
| 3001405 | CD3+CD8+ (T8 suppressor) cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.901 | 1,101,260 |
| 36304154 | CD3+CD8+CD27+CD62L+ cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.901 | 0 |
| 36305810 | CD19+CD27+IgD+IgM+ cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.901 | 0 |
| 36304225 | CD3+CD4+CD28+HLA DR+ cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.899 | 0 |
| 36303232 | CD19+CD38+IgM- cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.899 | 0 |
| 3018500 | CD3-CD16+ cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.894 | 0 |
| 3022533 | CD3 cells/cells in Blood | LOINC | TRUE | % | 0.894 | 793,800 |
| 3019203 | CD3+CD26+ cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.894 | 0 |
| 3008486 | Thyroxine (T4) free [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 0.892 | 1,747,240 |
| 3013191 | CD2 cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.890 | 15,270 |
| 3026989 | Triiodothyronine (T3) Free [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 0.890 | 153,240 |
| 3000713 | CD3+IL2R1+ cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.888 | 0 |
| 3011065 | CD19+Lambda+ cells/cells in Blood | LOINC | TRUE | % | 0.886 | 7,240 |
| 3010533 | CD16+CD57+ cells/cells in Blood | LOINC | TRUE | % | 0.883 | 0 |
| 3020358 | CD16+CD56+ cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.882 | 206,390 |
| 36203589 | CD3+CD8+CD45RO+ cells/Cells.CD3 in Blood | LOINC | TRUE | % | 0.880 | 1,210 |
| 3030157 | CD56+CD57+ cells/cells in Blood | LOINC | TRUE | % | 0.877 | 0 |
| 3031121 | CD3+CD16+CD56+ cells/cells in Blood | LOINC | TRUE | % | 0.876 | 13,480 |
| 3014037 | CD3+CD4+ (T4 helper) cells/cells in Blood | LOINC | TRUE | % | 0.875 | 1,379,560 |
| 3033194 | CD3+CD8+CD45RO+CD45RA- cells/cells in Blood | LOINC | TRUE | % | 0.875 | 0 |
| 3033205 | CD3+CD8+CD45RO+CD45RA+ cells/cells in Blood | LOINC | TRUE | % | 0.872 | 0 |
| 3014620 | Thyroxine (T4) [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.872 | 16,320 |
| 3000599 | CD19+CD23+ cells/cells in Blood | LOINC | TRUE | % | 0.870 | 0 |
| 37174054 | CD4/CD8 ratio in blood | SNOMED | TRUE |  | 0.869 | 0 |
| 3012302 | CD16C+CD56+ cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.869 | 1,380 |
| 3028595 | CD16-CD57+ cells/cells in Blood | LOINC | TRUE | % | 0.869 | 0 |
| 42529232 | Thyroxine (T4) free [Moles/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | pmol/L | 0.863 | 0 |
| 3030589 | CD3+CD8+CD45RO-CD45RA- cells/cells in Blood | LOINC | TRUE | % | 0.862 | 0 |
| 3030554 | CD3+CD8+CD45RO-CD45RA+ cells/cells in Blood | LOINC | TRUE | % | 0.862 | 0 |
| 3008304 | Triiodothyronine (T3) [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.860 | 8,360 |
| 42529255 | Triiodothyronine (T3) Free [Moles/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | pmol/L | 0.860 | 0 |
| 3026340 | CD5+CD8+ cells/cells in Blood | LOINC | TRUE | % | 0.859 | 0 |
| 40760026 | CD3+CD45+ cells/cells in Blood | LOINC | TRUE | % | 0.859 | 0 |
| 3034238 | Transferrin.carbohydrate deficient.disialo/Transferrin.carbohydrate deficient.tetrasialo [Mass Ratio] in Serum or Plasma | LOINC | TRUE |  | 0.858 | 5,460 |
| 3047173 | CD3+TCR cells/cells in Blood | LOINC | TRUE | % | 0.857 | 0 |
| 1175635 | Transferrin.carbohydrate deficient.trisialo/Transferrin.carbohydrate deficient.tetrasialo [Mass Ratio] in Serum or Plasma | LOINC | TRUE | 1 | 0.855 | 0 |
| 3008598 | Thyroxine (T4) free [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.854 | 29,415,200 |
| 40762014 | CD4+CD45RO+ cells/CD3+CD4+ (T4 helper) cells [# Ratio] in Blood | LOINC | TRUE | % | 0.854 | 0 |
| 3026925 | Triiodothyronine (T3) Free [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.853 | 4,863,590 |
| 40762236 | CD19+CD38+ cells/cells in Blood | LOINC | TRUE | % | 0.853 | 0 |
| 3029929 | CD19+CD43+ cells/cells in Blood | LOINC | TRUE | % | 0.852 | 0 |
| 3010226 | CD19+Kappa+ cells/cells in Blood | LOINC | TRUE | % | 0.851 | 7,310 |
| 36659906 | CD20 cells/Cells.CD19 in Blood | LOINC | TRUE | % | 0.851 | 0 |
| 3052708 | Transferrin.carbohydrate deficient/Transferrin.total in Serum or Plasma | LOINC | TRUE | % | 0.850 | 5,860 |
| 3014859 | CD3+CD4+ (T4 helper) cells/CD3+CD8+ (T8 suppressor cells) cells [# Ratio] in Body fluid | LOINC | TRUE |  | 0.849 | 0 |
| 36306113 | CD3-CD45+ cells/cells in Blood | LOINC | TRUE | % | 0.849 | 0 |
| 3034458 | CD4+CD45RA+ cells/CD8 Cells [# Ratio] in Blood | LOINC | TRUE |  | 0.846 | 0 |
| 3036413 | Transferrin.carbohydrate deficient.asialo/Transferrin.carbohydrate deficient.tetrasialo [Mass Ratio] in Serum or Plasma | LOINC | TRUE |  | 0.845 | 1,040 |
| 3027828 | Triiodothyronine (T3).reverse [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.845 | 1,580 |
| 3043266 | Transferrin.carbohydrate deficient.asialo/Transferrin.carbohydrate deficient.disialo [Mass Ratio] in Serum or Plasma | LOINC | TRUE |  | 0.841 | 0 |
| 4004235 | Carbohydrate deficient transferrin measurement | SNOMED | TRUE |  | 0.840 | 16,300 |
| 3046399 | Transferrin.carbohydrate deficient.monosialo/Transferrin.carbohydrate deficient.disialo [Mass Ratio] in Serum or Plasma | LOINC | TRUE |  | 0.839 | 0 |
| 3025059 | Transferrin.carbohydrate deficient [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.839 | 39,050 |
| 3032950 | CD3+CD4+CD45RO+CD45RA+ cells/cells in Blood | LOINC | TRUE | % | 0.838 | 0 |
| 42529231 | Thyroxine (T4) [Moles/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | nmol/L | 0.838 | 0 |
| 3041326 | CD3+CD4+ (T4 helper) cells/CD3+CD8+ (T8 suppressor cells) cells [# Ratio] in Tissue | LOINC | TRUE |  | 0.836 | 0 |
| 36203591 | CD3+CD4+CD45RO+ cells/Cells.CD3 in Blood | LOINC | TRUE | % | 0.835 | 1,210 |
| 1761320 | CD3+CD4+ (T4 helper) cells/cells in Blood mononuclear cells | LOINC | TRUE |  | 0.834 | 0 |
| 42529254 | Triiodothyronine (T3) [Moles/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | nmol/L | 0.833 | 0 |
| 3020073 | CD3+CD4+ (T4 helper) cells/CD3+CD8+ (T8 suppressor cells) cells [# Ratio] in Specimen | LOINC | TRUE |  | 0.831 | 71,700 |
| 42529233 | Thyroxine (T4) free [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | ng/L | 0.828 | 502,830 |
| 3003031 | Transferrin.carbohydrate deficient.disialo/Transferrin.total in Serum or Plasma | LOINC | TRUE | % | 0.828 | 10,830 |
| 3016991 | Thyroxine (T4) [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.822 | 7,550,590 |
| 3040680 | Triiodothyronine (T3) Free [Moles/volume] in Serum or Plasma --pre dose triple bolus | LOINC | TRUE | pmol/L | 0.821 | 0 |
| 3034154 | Transferrin.carbohydrate deficient.trisialo/Transferrin.total in Serum or Plasma | LOINC | TRUE | % | 0.819 | 0 |
| 3037816 | CD4+CD8+ cells/cells in Blood | LOINC | TRUE | % | 0.814 | 33,660 |
| 3015209 | CD3+CD4+ (T4 helper) cells/CD3+CD8+ (T8 suppressor cells) cells [# Ratio] in Bone marrow | LOINC | TRUE | % | 0.806 | 0 |
| 3018180 | Pyruvate kinase [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.780 | 0 |
| 3006729 | Transketolase [Enzymatic activity/volume] in Serum | LOINC | TRUE | U/L | 0.777 | 0 |
| 3013614 | 5'-Nucleotidase [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.774 | 13,820 |
| 3007220 | Creatine kinase [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.772 | 25,107,120 |
| 3013721 | Aspartate aminotransferase [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.770 | 244,847,400 |
| 3008966 | Adenylate kinase [Enzymatic activity/volume] in Serum | LOINC | TRUE | U/L | 0.769 | 0 |
| 3052601 | Thymidine [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.761 | 0 |
| 44816949 | Thymidine phosphorylase [Enzymatic activity/volume] in DBS | LOINC | TRUE | umol/h/L | 0.755 | 0 |
| 3015624 | Triokinase [Enzymatic activity/volume] in Plasma | LOINC | TRUE | U/L | 0.752 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 4686 | b-b-cd19 | e9/l | e9/l | 3236 | 1402 | 68% | name+unit+values | 0 | [0, 0, 0, 0.01, 0.06, 0.12, 0.2, 0.3, 0.47] |  | N[722];A[743];L[539];H[23] |  | Blood |  | CD19 cells [#/volume] in Blood |
| 4687 | b-b-cd19 |  |  | 572 | 312 | 12% | name | 89.51 |  | AF[78.87,607.29] AM[80,616] | N[8];A[377] |  | Blood |  | CD19 cells [#/volume] in Blood |
| 4688 | b-cd19 | e6/l | e6/l | 3907 | 1263 | 55% | name+unit+values | 0 | [0, 2, 17, 43, 73, 112, 164, 233, 363] | AF[90,660] AM[90,660] | A[2228] |  | Blood |  | CD19 cells [#/volume] in Blood |
| 4689 | b-cd19 | e9/l | e9/l | 3034 | 1466 | 43% | name+unit+values | 0.56 | [0, 0, 0.01, 0.03, 0.06, 0.09, 0.14, 0.2, 0.31] | AF[0.09,0.51] AM[0.09,0.51] MF[0.09,0.52] MM[0.09,0.51] | N[87];A[1733];L[52] |  | Blood |  | CD19 cells [#/volume] in Blood |
| 4690 | b-cd19 |  |  | 191 | 160 | 3% | name | 72.25 |  | AF[41.26,303.01] AM[30.06,220.34] | A[33] |  | Blood |  | CD19 cells [#/volume] in Blood |
| 4691 | b-t-cd3 | e6/l | e6/l | 1195 | 616 | 28% | name+unit+values | 0 | [368, 548, 733, 932, 1096, 1271, 1486, 1753, 2255] | AF[742,2750] AM[742,2750] MM[742,2750] | A[422] |  | Blood |  | CD3 cells [#/volume] in Blood |
| 4692 | b-t-cd3 | e9/l | e9/l | 2800 | 1226 | 65% | name+unit+values | 0.07 | [0.43, 0.68, 0.87, 1.06, 1.26, 1.47, 1.71, 2.04, 2.61] | AF[0.72,2.32] | N[750];A[377];L[122];H[63] |  | Blood |  | CD3 cells [#/volume] in Blood |
| 4693 | b-t-cd3 |  |  | 304 | 232 | 7% | name | 82.24 |  | AF[742,2750] AM[742,2750] | N[8];A[50] |  | Blood |  | CD3 cells [#/volume] in Blood |
| 4694 | b-t-cd4 | e9/l | e9/l | 6350 | 2605 | 75% | name+unit+values | 0 | [0.168, 0.26, 0.354, 0.45, 0.559, 0.679, 0.815, 0.991, 1.306] | AF[0.36,1.53] AM[0.38,1.56] | N[1506];A[1314];L[598];H[91] |  | Blood |  | CD3+CD4+ cells [#/volume] in Blood |
| 4695 | b-t-cd8 | e6/l | e6/l | 1195 | 616 | 27% | name+unit+values | 0 | [142, 210, 285, 364, 448, 526, 636, 792, 1174] | AF[220,1129] AM[220,1129] MM[220,1129] | A[378] |  | Blood |  | CD3+CD8+ cells [#/volume] in Blood |
| 4696 | b-t-cd8 | e9/l | e9/l | 2861 | 1249 | 65% | name+unit+values | 0 | [0.15, 0.23, 0.3, 0.37, 0.46, 0.56, 0.69, 0.87, 1.14] |  | N[759];A[332];L[102];H[86] |  | Blood |  | CD3+CD8+ cells [#/volume] in Blood |
| 4697 | b-t-cd8 |  |  | 312 | 240 | 7% | name | 79.49 |  | AF[207.22,1063.42] AM[217.91,1118.26] | N[9];A[54] |  | Blood |  | CD3+CD8+ cells [#/volume] in Blood |
| 4698 | ly-b-cd19 | % | % | 1523 | 756 | 60% | name+unit+values | 0 | [0, 0, 1, 3, 6, 8, 10, 13, 19] | AF[5,22] AM[5,22] MM[5,22] | A[799];L[23] |  | Lymphocyte |  | CD19 cells/Lymphocytes in Blood |
| 4699 | ly-b-cd19 |  |  | 1000 | 508 | 40% | name | 99.3 |  | AF[5.02,21.95] AM[5,21.99] | N[190];A[399] |  | Lymphocyte |  | CD19 cells/Lymphocytes in Blood |
| 4700 | ly-cd16/56 | % | % | 3462 | 1700 | 97% | name+unit+values | 0.49 | [5, 8, 10, 12, 15, 18, 22, 26, 33] | AF[4,27] AM[4,27] MM[4,27] | A[788] |  | Lymphocyte |  | CD16+CD56+ cells/Lymphocytes in Blood |
| 4701 | ly-cd19 | % | % | 3462 | 1701 | 97% | name+unit+values | 0.49 | [0, 0, 1, 3, 6, 8, 11, 14, 20] | AF[6,25] AM[6,25] MM[6,25] | A[1929] |  | Lymphocyte |  | CD19 cells/Lymphocytes in Blood |
| 4702 | ly-cd19 |  |  | 107 | 94 | 3% | name | 91.59 |  | AF[6,24.96] AM[6,24.97] |  |  | Lymphocyte |  | CD19 cells/Lymphocytes in Blood |
| 4703 | ly-cd19-b | % | % | 2656 | 1269 | 99% | name+unit+values | 0 | [0, 0, 1, 4, 7, 10, 13, 17, 25] |  | N[714];A[220];L[504];H[36] |  | Lymphocyte |  | CD19 cells/Lymphocytes in Blood |
| 4704 | ly-cd19-b |  |  | 21 | 21 | 1% | name | 100 |  |  | N[8] |  | Lymphocyte |  | CD19 cells/Lymphocytes in Blood |
| 4705 | ly-cd3 | % | % | 3890 | 1869 | 97% | name+unit+values | 0.44 | [52, 61, 67, 71, 75, 79, 82, 85, 90] | AF[58,83.91] AM[58,83.94] MF[58,83.88] MM[58,83.94] | N[102];A[1441];L[16];H[26] |  | Lymphocyte |  | CD3 cells/Lymphocytes in Blood |
| 4706 | ly-cd3 |  |  | 138 | 118 | 3% | name | 93.48 |  | AF[58,83.97] AM[58,83.97] |  |  | Lymphocyte |  | CD3 cells/Lymphocytes in Blood |
| 4707 | ly-cd4 | % | % | 3890 | 1869 | 97% | name+unit+values | 0.44 | [16, 23, 28, 33, 37, 42, 47, 52, 59] | AF[33.73,64.73] AM[33.82,64.82] MF[33.64,64.64] MM[33.82,64.82] | N[101];A[1700];L[29] |  | Lymphocyte |  | CD3+CD4+ cells/Lymphocytes in Blood |
| 4708 | ly-cd4-t | % | % | 4823 | 2126 | 97% | name+unit+values | 0.06 | [15.2, 21.9, 27.3, 31.5, 35.6, 39.3, 43.4, 48.4, 54.8] | AF[33,58] AM[33,58] | N[1251];A[1106];L[742];H[150] |  | Lymphocyte |  | CD3+CD4+ cells/Lymphocytes in Blood |
| 4709 | ly-cd8 | % | % | 3889 | 1869 | 97% | name+unit+values | 0.44 | [14, 19, 23, 26, 30, 35, 40, 47, 56] | AF[12.73,38] AM[12.82,38] MF[12.64,38] MM[12.82,38] | N[117];A[1436];H[30] |  | Lymphocyte |  | CD3+CD8+ cells/Lymphocytes in Blood |
| 4710 | ly-t-cd3 | % | % | 4056 | 1868 | 94% | name+unit+values | 0 | [56, 65, 70, 74, 78, 81, 84, 88, 92] | AF[55.99,85.98] AM[56,85.99] MM[56,86] | N[746];A[804];L[36];H[149] |  | Lymphocyte |  | CD3 cells/Lymphocytes in Blood |
| 4711 | ly-t-cd3 |  |  | 264 | 199 | 6% | name | 100 |  | AF[56,86] AM[56,86] | N[9];A[72] |  | Lymphocyte |  | CD3 cells/Lymphocytes in Blood |
| 4712 | ly-t-cd4 | % | % | 2121 | 976 | 34% | name+unit+values | 0.05 | [19, 25, 30, 34.6, 39, 43, 48, 52, 58] | AF[33,58.01] AM[33,58] MM[33,58] | N[93];A[887];L[32] | Ly-Lymfosyytit, T-auttajasolujen osuus | Lymphocyte |  | CD3+CD4+ cells/Lymphocytes in Blood |
| 4713 | ly-t-cd4 |  |  | 4093 | 1815 | 66% | name | 100 |  | AF[33,58] AM[33,58] | N[849];A[110] | Ly-Lymfosyytit, T-auttajasolujen osuus | Lymphocyte |  | CD3+CD4+ cells/Lymphocytes in Blood |
| 4714 | ly-t-cd4. | % | % | 1461 | 513 | 98% | name+unit+values | 0 | [19, 26, 33, 37, 41, 46, 51, 56, 63] | AF[28,57] AM[28,57] | A[537];L[42];H[8] |  | Lymphocyte |  | CD3+CD4+ cells/Lymphocytes in Blood |
| 4715 | ly-t-cd8 | % | % | 3097 | 1451 | 93% | name+unit+values | 0 | [15, 19, 23, 27, 30, 34, 38, 44, 53] | AF[13,39] AM[13,39] MM[13,39] | N[877];A[552];L[36];H[210] | Ly-Lymfosyytit, T-estäjäsolujen osuus | Lymphocyte |  | CD3+CD8+ cells/Lymphocytes in Blood |
| 4716 | ly-t-cd8 |  |  | 249 | 186 | 7% | name | 100 |  | AF[13,39] AM[13,39] | N[10];A[75] | Ly-Lymfosyytit, T-estäjäsolujen osuus | Lymphocyte |  | CD3+CD8+ cells/Lymphocytes in Blood |
| 4717 | ly-tt-cd8 | % | % | 1219 | 630 | 100% | name+unit+values | 0 | [13, 18, 21, 24, 28, 31, 36, 43, 53] |  | A[218] |  | Lymphocyte |  | CD3+CD8+ cells/Lymphocytes in Blood |
| 4718 | ly-ttcd4/8 |  |  | 77 | 35 | 100% | name | 88.31 |  |  | N[10] |  | Lymphocyte |  | CD3+CD4+ cells/CD3+CD8+ cells [Ratio] in Blood |
| 4719 | s-gt-cdt | % | % | 13 | 6 | 0% | name+unit | 0 |  |  |  |  | Serum |  | Carbohydrate deficient transferrin/Transferrin.total [Mass Ratio] in Serum |
| 4720 | s-gt-cdt |  |  | 2806 | 1288 | 100% | name+values | 3.31 | [2.6, 2.9, 3, 3.2, 3.4, 3.7, 4, 4.3, 4.8] |  | A[649] |  | Serum |  | Carbohydrate deficient transferrin/Transferrin.total [Mass Ratio] in Serum |
| 4721 | s-t3-vdi | pmol/l | pmol/l | 576 | 492 | 80% | name+unit+values | 0 | [4.1, 4.5, 4.8, 5, 5.3, 5.5, 5.8, 6.2, 6.9] | AF[3.5,7.5] AM[3.5,7.5] | N[162];A[37];L[7];H[19] | S -Trijodityroniini, vapaa, dialyysimenetelmä | Serum |  | Triiodothyronine (T3).free [Moles/volume] in Serum or Plasma by Dialysis |
| 4722 | s-t3-vdi |  |  | 143 | 109 | 20% | name+values | 15.38 | [4, 4.5, 4.8, 5, 5.2, 5.3, 5.6, 6, 6.4] | AF[3.5,7.5] AM[3.5,7.5] | N[11];A[12] | S -Trijodityroniini, vapaa, dialyysimenetelmä | Serum |  | Triiodothyronine (T3).free [Moles/volume] in Serum or Plasma by Dialysis |
| 4723 | s-t4-vdi | pmol/l | pmol/l | 1969 | 1406 | 82% | name+unit+values | 0.2 | [9.7, 11, 12, 14, 15, 16, 17, 18, 21] | AF[8.03,21.03] AM[8,21] | N[231];A[134];L[8];H[38] | S -Tyroksiini, vapaa, dialyysimenetelmä | Serum |  | Thyroxine (T4).free [Moles/volume] in Serum or Plasma by Dialysis |
| 4724 | s-t4-vdi |  |  | 421 | 316 | 18% | name+values | 19.71 | [9.5, 11, 12, 14, 15, 16, 17, 18, 21] | AF[8.95,21.95] AM[8.65,21.65] | N[10];A[56] | S -Tyroksiini, vapaa, dialyysimenetelmä | Serum |  | Thyroxine (T4).free [Moles/volume] in Serum or Plasma by Dialysis |
| 4725 | s-tymidk | u/l | u/l | 1895 | 1027 | 90% | name+unit+values | 0.11 | [4, 5.6, 6.7, 7.9, 9.2, 11, 14.3, 21.2, 43.7] | AF[,8] AM[0,8] | N[102];A[928];H[165] | S -Tymidiinikinaasi | Serum |  | Thymidine kinase [Enzymatic activity/volume] in Serum or Plasma |
| 4726 | s-tymidk |  |  | 218 | 173 | 10% | name | 77.98 |  | AF[,8] AM[,8] | N[6];A[24] | S -Tymidiinikinaasi | Serum |  | Thymidine kinase [Enzymatic activity/volume] in Serum or Plasma |

