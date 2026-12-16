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
Here is group 165.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 40768446 | Kidney Pathology biopsy report | LOINC | TRUE |  | 0.848 | 7,260 |
| 3045142 | Bone marrow Pathology biopsy report | LOINC | TRUE |  | 0.847 | 10,470 |
| 40768795 | Lymph node Pathology biopsy report | LOINC | TRUE |  | 0.823 | 0 |
| 40768800 | Prostate Pathology biopsy report | LOINC | TRUE |  | 0.815 | 0 |
| 40768804 | Tissue Pathology biopsy report | LOINC | TRUE |  | 0.809 | 17,650 |
| 40768802 | Bone marrow Pathology biopsy report Narrative | LOINC | TRUE |  | 0.803 | 0 |
| 40768441 | Liver Pathology biopsy report | LOINC | TRUE |  | 0.798 | 0 |
| 40768793 | Breast Pathology biopsy report | LOINC | TRUE |  | 0.777 | 0 |
| 40758358 | Immune stain study | LOINC | TRUE |  | 0.767 | 0 |
| 3048474 | Fungus identified in Tissue by Immune stain | LOINC | TRUE |  | 0.752 | 0 |
| 36768184 | Sentinel Lymph Nodes | Cancer Modifier | TRUE |  | 0.738 | 0 |
| 4043761 | Bone marrow examination | SNOMED | TRUE |  | 0.723 | 803,960 |
| 4192429 | Bone marrow trephine examination | SNOMED | TRUE |  | 0.722 | 0 |
| 40768791 | Bone Pathology biopsy report | LOINC | TRUE |  | 0.722 | 0 |
| 3048879 | Bone marrow aspiration report | LOINC | TRUE |  | 0.715 | 6,490 |
| 3030611 | SmIg Ag [Presence] in Tissue by Immune stain | LOINC | TRUE |  | 0.712 | 0 |
| 3036678 | IgG Ag [Presence] in Tissue by Immune stain | LOINC | TRUE |  | 0.711 | 0 |
| 3964745 | Pathology report microscopic observation in Specimen | LOINC | TRUE |  | 0.708 | 0 |
| 3037736 | IgM Ag [Presence] in Tissue by Immune stain | LOINC | TRUE |  | 0.708 | 0 |
| 3020956 | IgE Ag [Presence] in Tissue by Immune stain | LOINC | TRUE |  | 0.708 | 0 |
| 3020294 | IgA Ag [Presence] in Tissue by Immune stain | LOINC | TRUE |  | 0.701 | 0 |
| 43530791 | Microscopic cytologic examination of specimen from prostate | SNOMED | TRUE |  | 0.699 | 0 |
| 1617658 | Protocol used for examination of sentinel lymph nodes | LOINC | TRUE |  | 0.696 | 0 |
| 42529483 | Pathology report intraoperative observation in Specimen Document | LOINC | TRUE |  | 0.695 | 0 |
| 3030904 | Mycoplasma sp Ag [Presence] in Tissue by Immune stain | LOINC | TRUE |  | 0.695 | 0 |
| 4107184 | Cytopathology interpretation | SNOMED | TRUE |  | 0.692 | 0 |
| 3030150 | Neu-N Ag [Presence] in Tissue by Immune stain | LOINC | TRUE |  | 0.692 | 0 |
| 3053144 | CD4 Ag [Presence] in Tissue by Immune stain | LOINC | TRUE |  | 0.691 | 0 |
| 4094377 | Bone marrow laboratory procedure | SNOMED | TRUE |  | 0.687 | 0 |
| 40768797 | Stomach Pathology biopsy report | LOINC | TRUE |  | 0.685 | 0 |
| 4243800 | Bone marrow staining and interpretation | SNOMED | TRUE |  | 0.684 | 634,320 |
| 40768790 | Lung Pathology biopsy report | LOINC | TRUE |  | 0.684 | 0 |
| 36203178 | Sentinel lymph nodes examined [#] in Cancer specimen by Light microscopy | LOINC | TRUE | 1 | 0.683 | 0 |
| 40768801 | Spleen Pathology biopsy report | LOINC | TRUE |  | 0.681 | 0 |
| 3002256 | Pathology report gross observation | LOINC | TRUE |  | 0.679 | 57,870 |
| 40768443 | Skin Pathology biopsy report | LOINC | TRUE |  | 0.678 | 0 |
| 43531208 | Microscopic examination of bacterial smear of specimen from lymph node | SNOMED | TRUE |  | 0.678 | 0 |
| 37399605 | Cytology laboratory test | SNOMED | TRUE |  | 0.678 | 0 |
| 37019862 | Sentinel lymph nodes with metastasis [#] in Cancer specimen | LOINC | TRUE | 1 | 0.676 | 0 |
| 3046637 | Additional pathological findings in Tumor | LOINC | TRUE |  | 0.676 | 0 |
| 3964908 | in Blood or Tissue by FISH | LOINC | TRUE |  | 0.675 | 0 |
| 4212803 | Bone marrow aspirate examination | SNOMED | TRUE |  | 0.674 | 0 |
| 43531402 | Microscopic examination of cell block of specimen from lymph node | SNOMED | TRUE |  | 0.673 | 0 |
| 40768444 | Rectum Pathology biopsy report | LOINC | TRUE |  | 0.673 | 0 |
| 37167459 | Number of sentinel lymph nodes containing metastatic neoplasm in excised specimen | SNOMED | TRUE |  | 0.672 | 0 |
| 40768792 | Brain Pathology biopsy report | LOINC | TRUE |  | 0.671 | 0 |
| 3028257 | Colonoscopy study | LOINC | TRUE |  | 0.668 | 219,480 |
| 4098214 | Histopathology test | SNOMED | TRUE |  | 0.668 | 2,719,960 |
| 1075774 | Number of sentinel lymph nodes containing isolated metastatic neoplastic cells in excised specimen | SNOMED | TRUE |  | 0.668 | 0 |
| 646837 | Histopathological diagnosis Colon Endoscopy | LOINC | FALSE |  | 0.666 | 0 |
| 4154953 | Histopathology interpretation | SNOMED | TRUE |  | 0.665 | 0 |
| 3045178 | Pathology report final diagnosis | LOINC | TRUE |  | 0.663 | 247,690 |
| 40479389 | Number of sentinel lymph nodes examined by microscopy in excised tissue specimen | SNOMED | TRUE |  | 0.663 | 0 |
| 46236490 | Tumor morphology panel Cancer | LOINC | TRUE |  | 0.662 | 0 |
| 40768805 | Adrenal gland Pathology biopsy report | LOINC | TRUE |  | 0.661 | 0 |
| 1075773 | Number of sentinel lymph nodes containing micrometastases in excised specimen | SNOMED | TRUE |  | 0.660 | 0 |
| 2213257 | Tissue culture for neoplastic disorders; solid tumor | CPT4 | TRUE |  | 0.660 | 26,830 |
| 40768440 | Muscle Pathology biopsy report | LOINC | TRUE |  | 0.659 | 0 |
| 40768803 | Thyroid Pathology biopsy report | LOINC | TRUE |  | 0.659 | 0 |
| 37470991 | Length of largest metastatic neoplasm in sentinel lymph node in excised specimen | SNOMED | FALSE |  | 0.657 | 0 |
| 40768798 | Pancreas Pathology biopsy report | LOINC | TRUE |  | 0.657 | 0 |
| 3043090 | Cervical AndOr vaginal cytology study | LOINC | TRUE |  | 0.656 | 140,080 |
| 2213254 | Tissue culture for non-neoplastic disorders; skin or other solid tissue biopsy | CPT4 | TRUE |  | 0.653 | 122,870 |
| 3007597 | Pathology report gross observation Narrative | LOINC | TRUE |  | 0.652 | 2,926,940 |
| 3046336 | Histology type in Cancer specimen Narrative | LOINC | TRUE |  | 0.651 | 0 |
| 42869893 | Pathology report.section heading | LOINC | TRUE |  | 0.650 | 0 |
| 46257430 | Liver disease, ten biochemical assays (ALT, A2-macroglobulin, apolipoprotein A-1, total bilirubin, GGT, haptoglobin, AST, glucose, total cholesterol and triglycerides) utilizing serum, prognostic algorithm reported as quantitative scores for fibrosis,... | CPT4 | TRUE |  | 0.650 | 0 |
| 37398966 | Histology laboratory test | SNOMED | TRUE |  | 0.649 | 65,290 |
| 40768808 | Urinary bladder Pathology biopsy report | LOINC | TRUE |  | 0.648 | 0 |
| 40768796 | Uterus Pathology biopsy report | LOINC | TRUE |  | 0.648 | 0 |
| 3043109 | Cytology report of Tissue fine needle aspirate Cyto stain | LOINC | TRUE |  | 0.647 | 4,460 |
| 3028879 | Pathologic findings | LOINC | TRUE |  | 0.645 | 0 |
| 4294063 | Percentage of prostatic tissue, obtained by needle biopsy, involved by carcinoma | SNOMED | TRUE |  | 0.644 | 0 |
| 3000716 | Bacteria identified in Tissue by Biopsy culture | LOINC | TRUE |  | 0.644 | 25,100 |
| 3001180 | Physical findings of Lymph node | LOINC | TRUE |  | 0.643 | 0 |
| 43531397 | Microscopic examination of cell block of specimen from liver | SNOMED | TRUE |  | 0.642 | 0 |
| 4300151 | Linear extent of involvement of carcinoma in specimen obtained by needle biopsy | SNOMED | TRUE |  | 0.641 | 0 |
| 43531400 | Microscopic examination of cell block of specimen from kidney | SNOMED | TRUE |  | 0.641 | 0 |
| 759467 | Liver disease, 10 biochemical assays (2-macroglobulin, haptoglobin, apolipoprotein A1, bilirubin, GGT, ALT, AST, triglycerides, cholesterol, fasting glucose) and biometric and demographic data, utilizing serum, algorithm reported as scores for fibrosi... | CPT4 | TRUE |  | 0.639 | 0 |
| 647384 | Histopathological diagnosis Small bowel Endoscopy | LOINC | FALSE |  | 0.638 | 0 |
| 40768442 | Cervix Pathology biopsy report | LOINC | TRUE |  | 0.637 | 2,180 |
| 3022145 | Colonoscopy Study observation | LOINC | TRUE |  | 0.637 | 0 |
| 759437 | Liver disease, analysis of 3 biomarkers (hyaluronic acid [HA], procollagen III amino terminal peptide [PIIINP], tissue inhibitor of metalloproteinase 1 [TIMP-1]), using immunoassays, utilizing serum, prognostic algorithm reported as a risk... (Deprecated) | CPT4 | TRUE |  | 0.636 | 1,660 |
| 43531214 | Microscopic examination of bacterial smear of specimen from prostate | SNOMED | TRUE |  | 0.636 | 0 |
| 42527794 | Cancer pathology panel - Prostate cancer | LOINC | TRUE |  | 0.634 | 0 |
| 648335 | Histopathological diagnosis Stomach Endoscopy | LOINC | FALSE |  | 0.632 | 0 |
| 40768807 | Testis Pathology biopsy report | LOINC | TRUE |  | 0.631 | 0 |
| 3025763 | Microscopic exam [Interpretation] of Tissue fine needle aspirate by Cytology | LOINC | TRUE |  | 0.628 | 2,660 |
| 3019701 | Microscopic observation [Identifier] in Lymph node fine needle aspirate by Cyto stain | LOINC | TRUE |  | 0.627 | 0 |
| 3039150 | Biopsy [Interpretation] in Specimen Narrative | LOINC | TRUE |  | 0.626 | 76,070 |
| 43531321 | Microscopic cytologic examination of smear of specimen from lymph node prepared using Papanicolaou technique | SNOMED | TRUE |  | 0.626 | 0 |
| 43531206 | Microscopic examination of bacterial smear of specimen from liver | SNOMED | TRUE |  | 0.625 | 0 |
| 646375 | Histopathological diagnosis Esophagus Endoscopy | LOINC | FALSE |  | 0.625 | 0 |
| 1001580 | SS18 gene rearrangements in Tissue by FISH | LOINC | TRUE |  | 0.624 | 0 |
| 649534 | Histopathological diagnosis Duodenum Endoscopy | LOINC | FALSE |  | 0.622 | 0 |
| 40484595 | Number of lymph nodes examined by microscopy in excised specimen | SNOMED | TRUE |  | 0.621 | 0 |
| 40768799 | Ovary Pathology biopsy report | LOINC | TRUE |  | 0.620 | 0 |
| 3966320 | B-cell lymphoma chromosome analysis in Tissue by FISH | LOINC | TRUE |  | 0.618 | 0 |
| 37020068 | Lymph nodes examined [#] in Cancer specimen by Light microscopy | LOINC | TRUE | 1 | 0.615 | 0 |
| 44787054 | Consistency of Lymph node | LOINC | TRUE |  | 0.608 | 0 |
| 36303775 | Microsporidia DNA [Presence] in Tissue by NAA with probe detection | LOINC | TRUE |  | 0.608 | 0 |
| 1260080 | Fibroblast growth factor 23 [Presence] in Tissue by FISH | LOINC | TRUE |  | 0.604 | 0 |
| 3965730 | MYC gene amplification in Tissue by FISH | LOINC | TRUE |  | 0.600 | 0 |
| 36031977 | TFE3 gene rearrangements in Tissue by FISH | LOINC | TRUE |  | 0.597 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 4666 | bm-pad |  |  | 6783 | 5012 | 100% | name | 100 |  |  | N[953];A[63];AA[801] | Bm-Luuytimen histologinen tutkimus | Bone marrow |  | Bone marrow pathology biopsy study |
| 4667 | ki-pad |  |  | 3598 | 2044 | 100% | name | 100 |  |  | N[1143] | Ki-Munuaisen histologinen tutkimus | Kidney |  | Kidney pathology biopsy study |
| 4668 | ln-pad |  |  | 4329 | 3219 | 100% | name | 100 |  |  | N[460];A[76];AA[838] | Ln-Imusolmukkeen histologinen tutkimus | Lymph node |  | Lymph node pathology biopsy study |
| 4669 | ln-padsenf |  |  | 1320 | 1273 | 100% | name | 100 |  |  |  |  | Lymph node |  | Lymph node pathology frozen section study |
| 4670 | ln-padsent |  |  | 3157 | 2991 | 100% | name | 100 |  |  | N[151];A[61];AA[75] | Ln-Vartijaimusolmuketutkimus (sentinel node) | Lymph node |  | Sentinel lymph node pathology biopsy study |
| 4671 | lr-pad |  |  | 5026 | 3491 | 100% | name | 100 |  |  | N[994];A[57];AA[379] | Lr-Maksan histologinen tutkimus | Liver |  | Liver pathology biopsy study |
| 4672 | ts-pad |  |  | 7322 | 3974 | 100% | name | 100 |  |  |  |  | Tissue |  | Tissue pathology biopsy study |
| 4673 | ts-pad-1 |  |  | 274076 | 151330 | 100% | name | 100 |  |  | N[26649];A[2125];AA[8620] | Ts-Kudosnäytteen histologinen tutkimus, 1-3 eriteltyä pientä näytettä, samaan kokonaisuuteen kuuluvia | Tissue |  | Tissue pathology biopsy study |
| 4674 | ts-pad-2 |  |  | 10499 | 9053 | 100% | name | 100 |  |  | N[381];A[14];AA[208] | Ts-Kudosnäytteen histologinen tutkimus, 4 tai useampia eriteltyjä pieniä näytteitä | Tissue |  | Tissue pathology biopsy study |
| 4675 | ts-pad-3 |  |  | 82572 | 62136 | 100% | name | 100 |  |  | N[13101];A[790];AA[5441] | Ts-Kudosnäytteen histologinen tutkimus, suppea leikkauspreparaatti | Tissue |  | Tissue pathology surgical specimen study |
| 4676 | ts-pad-4 |  |  | 36176 | 29691 | 100% | name | 100 |  |  | N[6197];A[613];AA[4289] | Ts-Kudosnäytteen histologinen tutkimus, laaja leikkauspreparaatti | Tissue |  | Tissue pathology surgical specimen study |
| 4677 | ts-pad-5tu |  |  | 11308 | 10089 | 100% | name | 100 |  |  | N[890];A[35];AA[2669] |  | Tissue |  | Tumor tissue pathology study |
| 4678 | ts-pad-ev |  |  | 9104 | 7233 | 100% | name | 100 |  |  | N[524];AA[99] |  | Tissue |  | Tissue pathology study |
| 4679 | ts-pad-ih |  |  | 55374 | 38080 | 100% | name | 100 |  |  | N[3111];A[672];AA[2933] | Ts-Kudosnäyte, immunohistokemiallinen tutkimus | Tissue | Immunohistochemical | Tissue pathology study by Immune stain |
| 4680 | ts-pad-ish |  |  | 3756 | 3047 | 100% | name | 100 |  |  | N[195];A[17];AA[258] | Ts-Kudosnäyte, in situ-hybridisaatiotutkimus | Tissue | In situ hybridization | Tissue pathology study by In situ hybridization |
| 4681 | ts-pad-tk |  |  | 20920 | 15674 | 100% | name | 100 |  |  | N[660];A[533];AA[132] |  | Tissue |  | Tissue pathology cytology study |
| 4682 | ts-pad-y |  |  | 16029 | 10519 | 100% | name | 100 |  |  |  |  | Tissue |  | Tissue pathology study |
| 4683 | ts-padbrea |  |  | 13445 | 10610 | 100% | name | 100 |  |  | N[1561];A[126];AA[1272] | Ts-Rinnan paksuneulabiopsian histologinen tutkimus | Tissue |  | Breast core needle biopsy pathology study |
| 4684 | ts-padcolo |  |  | 77083 | 54443 | 100% | name | 100 |  |  | N[11731];A[249];AA[1827] | Ts-Kolonoskopianäytteiden histologinen tutkimus | Tissue |  | Colon biopsy pathology study |
| 4685 | ts-padpros |  |  | 9866 | 8041 | 100% | name | 100 |  |  | N[340];A[362];AA[1839] | Ts-Prostatabiopsian histologinen tutkimus | Tissue |  | Prostate biopsy pathology study |

