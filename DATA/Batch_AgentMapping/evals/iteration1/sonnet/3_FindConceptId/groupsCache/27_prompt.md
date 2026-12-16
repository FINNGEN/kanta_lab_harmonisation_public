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
Here is group 27.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3006923 | Alanine aminotransferase [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 1.000 | 246,945,240 |
| 3013721 | Aspartate aminotransferase [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 1.000 | 244,847,400 |
| 3012516 | Albumin [Mass/volume] in Urine | LOINC | TRUE | g/L | 1.000 | 18,841,060 |
| 3034485 | Albumin/Creatinine [Mass Ratio] in Urine | LOINC | TRUE | /10*3 | 1.000 | 18,042,310 |
| 3027923 | C peptide [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 1.000 | 25,620 |
| 3032836 | C peptide [Moles/volume] in Serum or Plasma --fasting | LOINC | TRUE | nmol/L | 1.000 | 0 |
| 40759040 | C peptide [Moles/volume] in Serum or Plasma --post meal | LOINC | TRUE | nmol/L | 1.000 | 0 |
| 3026910 | Gamma glutamyl transferase [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 1.000 | 38,093,470 |
| 40771025 | 25-Hydroxyvitamin D3+25-Hydroxyvitamin D2 [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.980 | 340,880 |
| 46236949 | Alanine aminotransferase [Enzymatic activity/volume] in Serum, Plasma or Blood | LOINC | TRUE | U/L | 0.975 | 12,980 |
| 36659861 | C peptide [Mass/volume] in Serum or Plasma --1 hour post meal | LOINC | TRUE | ug/L | 0.967 | 0 |
| 40759039 | C peptide [Mass/volume] in Serum or Plasma --post meal | LOINC | TRUE | ug/L | 0.962 | 0 |
| 3048845 | C peptide [Moles/volume] in Serum or Plasma --1 hour post dose glucose | LOINC | TRUE | nmol/L | 0.960 | 0 |
| 3000819 | Albumin/Creatinine [Mass Ratio] in 24 hour Urine | LOINC | TRUE | /10*3 | 0.958 | 137,720 |
| 3020682 | Albumin/Creatinine [Ratio] in Urine | LOINC | TRUE | g/mol | 0.957 | 547,330 |
| 3035364 | C peptide [Mass/volume] in Serum or Plasma --fasting | LOINC | TRUE | ug/L | 0.956 | 15,970 |
| 3051659 | 25-hydroxyvitamin D2 [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.950 | 0 |
| 3002812 | Albumin/Creatinine [Molar ratio] in Urine | LOINC | TRUE | /10*3 | 0.948 | 77,890 |
| 3010084 | C peptide [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.944 | 510,920 |
| 3051746 | C peptide [Moles/volume] in Serum or Plasma --1.5 hours post dose glucose | LOINC | TRUE | nmol/L | 0.942 | 0 |
| 36660331 | C peptide [Mass/volume] in Serum or Plasma --1.5 hours post meal | LOINC | TRUE | ug/L | 0.941 | 0 |
| 37173201 | Albumin/creatinine mass concentration ratio in urine | SNOMED | TRUE |  | 0.940 | 0 |
| 3047586 | C peptide [Moles/volume] in Serum or Plasma --1 hour post XXX challenge | LOINC | TRUE | nmol/L | 0.940 | 0 |
| 3049810 | C peptide [Moles/volume] in Serum or Plasma --1 minute post dose glucose | LOINC | TRUE | nmol/L | 0.938 | 0 |
| 36660342 | C peptide [Mass/volume] in Serum or Plasma --2 hours post meal | LOINC | TRUE | ug/L | 0.935 | 0 |
| 3049479 | C peptide [Moles/volume] in Serum or Plasma --2 hours post dose glucose | LOINC | TRUE | nmol/L | 0.935 | 0 |
| 46235106 | Alanine aminotransferase [Enzymatic activity/volume] in Blood | LOINC | TRUE | U/L | 0.933 | 3,050,320 |
| 3052723 | C peptide [Moles/volume] in Serum or Plasma --1.5 hours post XXX challenge | LOINC | TRUE | nmol/L | 0.930 | 0 |
| 40765040 | 25-Hydroxyvitamin D3+25-Hydroxyvitamin D2 [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.928 | 12,297,920 |
| 3024390 | 25-hydroxyvitamin D3 [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.928 | 14,300 |
| 3008960 | Albumin [Mass/volume] in 24 hour Urine | LOINC | TRUE | mg/L | 0.923 | 25,290 |
| 649500 | Albumin/Creatinine [Measurement] in Urine | LOINC | FALSE |  | 0.923 | 0 |
| 3053233 | C peptide [Moles/volume] in Serum or Plasma --10 minutes post dose glucose | LOINC | TRUE | nmol/L | 0.921 | 0 |
| 36660548 | C peptide [Mass/volume] in Serum or Plasma --5 hours post meal | LOINC | TRUE | ug/L | 0.921 | 0 |
| 1469740 | 24,25-dihydroxyvitamin D3+24,25-dihydroxyvitamin D2 [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.921 | 0 |
| 36659733 | C peptide [Mass/volume] in Serum or Plasma --3 hours post meal | LOINC | TRUE | ug/L | 0.921 | 0 |
| 43054903 | Holo-transcobalamin II [Moles/volume] in Serum | LOINC | TRUE | pmol/L | 0.920 | 0 |
| 46235897 | Albumin/Creatinine [Ratio] in 24 hour Urine | LOINC | TRUE | g/mol | 0.919 | 0 |
| 42529188 | 25-Hydroxyvitamin D3+25-Hydroxyvitamin D2 [Moles/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | nmol/L | 0.914 | 0 |
| 3050769 | C peptide [Moles/volume] in Serum or Plasma --pre dose glucose | LOINC | TRUE | nmol/L | 0.913 | 0 |
| 3052577 | Aspartate aminotransferase.macromolecular [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.912 | 0 |
| 37173623 | Albumin mass concentration in urine | SNOMED | TRUE |  | 0.909 | 0 |
| 3052018 | Alanine aminotransferase.macromolecular [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.908 | 0 |
| 3030808 | C peptide [Moles/volume] in Serum or Plasma --6th specimen | LOINC | TRUE | nmol/L | 0.907 | 0 |
| 3005755 | Alanine aminotransferase [Enzymatic activity/volume] in Serum or Plasma by With P-5'-P | LOINC | TRUE | U/L | 0.907 | 5,494,120 |
| 3030298 | C peptide [Moles/volume] in Serum or Plasma --1st specimen | LOINC | TRUE | nmol/L | 0.905 | 0 |
| 3029605 | C peptide [Moles/volume] in Serum or Plasma --5th specimen | LOINC | TRUE | nmol/L | 0.904 | 0 |
| 3001802 | Microalbumin/Creatinine [Mass Ratio] in Urine | LOINC | TRUE | /10*3 | 0.903 | 17,752,190 |
| 3030208 | C peptide [Moles/volume] in Serum or Plasma --7th specimen | LOINC | TRUE | nmol/L | 0.902 | 0 |
| 3029593 | C peptide [Moles/volume] in Serum or Plasma --3rd specimen | LOINC | TRUE | nmol/L | 0.902 | 0 |
| 3049536 | 25-hydroxyvitamin D2 [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.900 | 446,260 |
| 645998 | Albumin [Measurement] in Urine | LOINC | FALSE |  | 0.898 | 0 |
| 3037081 | Aspartate aminotransferase [Enzymatic activity/volume] in Serum or Plasma by With P-5'-P | LOINC | TRUE | U/L | 0.896 | 5,489,070 |
| 646074 | 25-Hydroxyvitamin D3+25-Hydroxyvitamin D2 [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.892 | 0 |
| 3000837 | Albumin/Creatinine [Presence] in Urine by Test strip | LOINC | TRUE |  | 0.891 | 19,700 |
| 3019056 | Alanine aminotransferase/Aspartate aminotransferase [Enzymatic activity ratio] in Serum or Plasma | LOINC | TRUE | 1 | 0.890 | 20,710 |
| 3003792 | Aspartate aminotransferase [Enzymatic activity/volume] in Body fluid | LOINC | TRUE | U/L | 0.888 | 38,093,470 |
| 3028465 | Gamma glutamyl transferase [Enzymatic activity/volume] in Body fluid | LOINC | TRUE | U/L | 0.888 | 12,653,490 |
| 3052060 | C peptide [Moles/volume] in Serum or Plasma --5 minutes pre dose glucose | LOINC | TRUE | nmol/L | 0.887 | 0 |
| 649315 | Aspartate aminotransferase [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.886 | 0 |
| 3042781 | Aspartate aminotransferase [Enzymatic activity/volume] (Maximum value during study) in Serum or Plasma | LOINC | TRUE | U/L | 0.885 | 0 |
| 3000784 | Alanine aminotransferase [Enzymatic activity/volume] in Body fluid | LOINC | TRUE | U/L | 0.884 | 6,111,260 |
| 645672 | Alanine aminotransferase [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.883 | 0 |
| 3028515 | Gamma glutamyl transferase [Enzymatic activity/volume] in Urine | LOINC | TRUE | U/L | 0.879 | 0 |
| 3027035 | Albumin [Mass/time] in 24 hour Urine | LOINC | TRUE | mg/(24.h) | 0.879 | 136,390 |
| 3027388 | Alanine aminotransferase [Enzymatic activity/volume] in Serum or Plasma by No addition of P-5'-P | LOINC | TRUE | U/L | 0.878 | 3,425,910 |
| 40763957 | Albumin [Mass/volume] in Urine from Fetus | LOINC | TRUE | mg/L | 0.876 | 0 |
| 36659751 | 24,25-dihydroxyvitamin D3+24,25-dihydroxyvitamin D2 [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.875 | 0 |
| 3020149 | 25-hydroxyvitamin D3 [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.873 | 36,451,450 |
| 36305398 | Aspartate aminotransferase [Enzymatic activity/volume] in Serum or Plasma by No addition of P-5'-P | LOINC | TRUE | U/L | 0.869 | 750,960 |
| 3022893 | Aspartate aminotransferase/Alanine aminotransferase [Enzymatic activity ratio] in Serum or Plasma | LOINC | TRUE | 1 | 0.868 | 4,675,240 |
| 3008512 | Albumin [Mass/volume] in Urine by Electrophoresis | LOINC | TRUE | g/L | 0.864 | 111,620 |
| 3010307 | Gamma glutamyl transferase/Aspartate aminotransferase [Enzymatic activity ratio] in Serum or Plasma | LOINC | TRUE |  | 0.864 | 0 |
| 3027515 | Transcobalamin II [Moles/volume] in Serum | LOINC | TRUE | pmol/L | 0.863 | 0 |
| 3002000 | Albumin [Mass/volume] in Specimen | LOINC | TRUE | g/L | 0.863 | 20,960 |
| 3022826 | Microalbumin/Creatinine [Ratio] in Urine | LOINC | TRUE | g/mol | 0.863 | 527,850 |
| 3025987 | Albumin [Presence] in Urine | LOINC | TRUE |  | 0.851 | 1,355,120 |
| 37172388 | Albumin mass concentration in 24 hr urine | SNOMED | TRUE |  | 0.850 | 0 |
| 37208636 | Gamma-glutamyl transferase enzyme activity in plasma | SNOMED | TRUE |  | 0.834 | 0 |
| 3022979 | Gamma glutamyl cysteine synthetase [Enzymatic activity/volume] in Serum | LOINC | TRUE | U/L | 0.833 | 0 |
| 37208637 | Gamma-glutamyl transferase enzyme activity in serum | SNOMED | TRUE |  | 0.828 | 0 |
| 3026365 | Gamma glutamyl transferase [Enzymatic activity/volume] in Semen | LOINC | TRUE | U/L | 0.821 | 0 |
| 36032012 | Gamma glutamyl transferase [Enzymatic activity/volume] in DBS | LOINC | TRUE | U/L | 0.821 | 0 |
| 40762302 | Transcobalamin I+Transcobalamin III [Moles/volume] in Serum | LOINC | TRUE | pmol/L | 0.807 | 0 |
| 3017647 | Transcobalamin [Mass/volume] in Serum | LOINC | TRUE |  | 0.807 | 0 |
| 43054900 | Apo-transcobalamin II [Moles/volume] in Serum | LOINC | TRUE | pmol/L | 0.805 | 0 |
| 43054901 | Apo-transcobalamin I [Moles/volume] in Serum | LOINC | TRUE | pmol/L | 0.803 | 0 |
| 3006844 | Transcobalamin I [Mass/volume] in Serum | LOINC | TRUE |  | 0.793 | 0 |
| 3016724 | Homocysteine [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.786 | 1,050,440 |
| 3009035 | Cobalamin (Vitamin B12) [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 0.785 | 175,910 |
| 40759002 | Hydroxocobalamin [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.768 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 570 | alaniiniaminotransferaasi | u/l | u/l | 31547 | 15318 | 94% | name+unit+values | 0 | [13, 16, 18, 21, 23, 26, 30, 36, 48] | AF[0.02,35] AM[0,50] | N[26954];A[93];H[4500] |  |  |  | Alanine aminotransferase [Enzymatic activity/volume] in Serum or Plasma |
| 571 | alaniiniaminotransferaasi |  |  | 2016 | 827 | 6% | name | 100 |  | AF[,35] AM[,50] | N[600] |  |  |  | Alanine aminotransferase [Enzymatic activity/volume] in Serum or Plasma |
| 572 | alaniiniaminotransferaasi(alat) | u/l | u/l | 6 | 6 | 100% | name+unit | 0 |  |  |  |  |  |  | Alanine aminotransferase [Enzymatic activity/volume] in Serum or Plasma |
| 573 | albumiininjakreatiininsuhde(virtsa) | mg/mmol | mg/mmol | 693 | 440 | 60% | name+unit+values | 0 | [0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 1, 1.6, 4.1] | AF[0,2.3] AM[0,2.3] | N[591];A[102] |  |  |  | Albumin/Creatinine [Mass Ratio] in Urine |
| 574 | albumiininjakreatiininsuhde(virtsa) |  |  | 458 | 323 | 40% | name | 100 |  | AF[0,2.3] AM[0,2.3] | N[458] |  |  |  | Albumin/Creatinine [Mass Ratio] in Urine |
| 575 | albumiininjakreatiniininsuhde | mg/mmol | mg/mmol | 389 | 337 | 33% | name+unit+values | 0 | [0.3, 0.4, 0.6, 0.9, 1.3, 2.1, 3.2, 7.1, 34] | AF[0,2.3] AM[0,2.3] | N[209];A[123] |  |  |  | Albumin/Creatinine [Mass Ratio] in Urine |
| 576 | albumiininjakreatiniininsuhde |  |  | 797 | 533 | 67% | name | 100 |  | AF[0,2.3] AM[0,2.3] | N[483] |  |  |  | Albumin/Creatinine [Mass Ratio] in Urine |
| 577 | aspartaattiaminotransferaasi | u/l | u/l | 620 | 442 | 85% | name+unit+values | 0 | [20, 22, 25, 27, 29, 32, 37, 42, 65] | AF[15,35] AM[15,45] | N[466];H[142] |  |  |  | Aspartate aminotransferase [Enzymatic activity/volume] in Serum or Plasma |
| 578 | aspartaattiaminotransferaasi |  |  | 112 | 21 | 15% | name | 100 |  |  | N[11] |  |  |  | Aspartate aminotransferase [Enzymatic activity/volume] in Serum or Plasma |
| 579 | b12-vitamiini,transkobalamiiniii:eens | pmol/l | pmol/l | 51 | 49 | 70% | name+unit | 0 |  |  |  |  |  |  | Holotranscobalamin [Moles/volume] in Serum or Plasma |
| 580 | b12-vitamiini,transkobalamiiniii:eens |  |  | 22 | 22 | 30% | name | 100 |  |  | N[22] |  |  |  | Holotranscobalamin [Moles/volume] in Serum or Plasma |
| 581 | c-peptidi,proinsuliini | nmol/l | nmol/l | 8 | 6 | 100% | name+unit | 0 |  |  |  |  |  |  | C peptide [Moles/volume] in Serum or Plasma |
| 582 | c-peptidi,proinsuliinin,aterianjälkeinen | nmol/l | nmol/l | 100 | 96 | 100% | name+unit+values | 0 | [0.47, 0.59, 0.81, 1.02, 1.29, 1.41, 1.79, 2.05, 2.71] |  | A[58] |  |  |  | C peptide [Moles/volume] in Serum or Plasma --post meal |
| 583 | c-peptidi,proinsuliinin,paastoaikainen | nmol/l | nmol/l | 12 | 12 | 100% | name+unit | 0 |  |  |  |  |  |  | C peptide [Moles/volume] in Serum or Plasma --fasting |
| 584 | d-vitamiini-25-oh,d3-jad2-muodot | nmol/l | nmol/l | 219 | 200 | 100% | name+unit+values | 0 | [48, 56, 62, 69, 74, 79, 84, 90, 107] | AF[50,] | N[194];A[25] |  |  |  | 25-hydroxyvitamin D2+25-hydroxyvitamin D3 [Moles/volume] in Serum or Plasma |
| 585 | d-vitamiini-25-oh,hepariiniplasmasta | nmol/l | nmol/l | 22 | 21 | 100% | name+unit | 0 |  |  |  |  |  |  | 25-hydroxyvitamin D2+25-hydroxyvitamin D3 [Moles/volume] in Serum or Plasma |
| 586 | d-vitamiini-25-oh,plasmasta | nmol/l | nmol/l | 694 | 485 | 100% | name+unit+values | 0 | [45, 53, 59, 65, 70, 76, 82, 92, 105] |  | N[592];A[102] |  |  |  | 25-hydroxyvitamin D2+25-hydroxyvitamin D3 [Moles/volume] in Serum or Plasma |
| 587 | fs-alaniiniaminotransferaasi | u/l | u/l | 404 | 283 | 100% | name+unit+values | 0 | [11, 14, 16, 19, 21, 24, 28, 35, 48] |  | N[352];H[52] |  | Fasting serum |  | Alanine aminotransferase [Enzymatic activity/volume] in Serum or Plasma |
| 588 | fs-c-peptidi,proinsuliinin | nmol/l | nmol/l | 93 | 81 | 100% | name+unit+values | 1.08 | [0.35, 0.54, 0.57, 0.64, 0.76, 0.98, 1.25, 1.46, 1.83] | AF[0.33,1.45] AM[0.33,1.37] | N[27];A[7];H[11] |  | Fasting serum |  | C peptide [Moles/volume] in Serum or Plasma |
| 589 | glutamyylitransferaasi | u/l | u/l | 2092 | 1405 | 93% | name+unit+values | 0 | [15, 19, 23, 30, 38, 49, 66, 101, 188] | AF[0,40] | N[1258];A[59];H[775] |  |  |  | Gamma glutamyl transferase [Enzymatic activity/volume] in Serum or Plasma |
| 590 | glutamyylitransferaasi |  |  | 151 | 73 | 7% | name | 100 |  |  | N[39] |  |  |  | Gamma glutamyl transferase [Enzymatic activity/volume] in Serum or Plasma |
| 591 | glutamyylitransferaasi(gamma-gt) | u/l | u/l | 12 | 12 | 100% | name+unit | 0 |  |  |  |  |  |  | Gamma glutamyl transferase [Enzymatic activity/volume] in Serum or Plasma |
| 592 | p-alaniiniaminotransferaasi | u/l | u/l | 95658 | 29710 | 97% | name+unit+values | 0 | [13, 16, 18, 21, 23, 27, 31, 39, 55] | AF[0.22,35.07] AM[0.11,50.08] MF[,36] | N[4375];A[16679];H[314] |  | Plasma |  | Alanine aminotransferase [Enzymatic activity/volume] in Serum or Plasma |
| 593 | p-alaniiniaminotransferaasi |  |  | 3230 | 1827 | 3% | name+values | 82.94 | [37, 41, 46, 52, 56, 62, 69, 81, 117] | AF[0.08,35.01] AM[0,50] | N[92];A[533] |  | Plasma |  | Alanine aminotransferase [Enzymatic activity/volume] in Serum or Plasma |
| 594 | p-aspartaattiaminotransferaasi | u/l | u/l | 13617 | 8088 | 98% | name+unit+values | 0 | [15, 18, 20, 22, 25, 27, 31, 37, 54] | AF[15,35] AM[15,45] | N[828];A[3522];H[26] |  | Plasma |  | Aspartate aminotransferase [Enzymatic activity/volume] in Serum or Plasma |
| 595 | p-aspartaattiaminotransferaasi |  |  | 308 | 243 | 2% | name | 94.81 |  | AF[15,35] AM[15,45] | N[13];A[79] |  | Plasma |  | Aspartate aminotransferase [Enzymatic activity/volume] in Serum or Plasma |
| 596 | p-glutamyylitransferaasi | u/l | u/l | 9755 | 6046 | 99% | name+unit+values | 0 | [15, 19, 23, 28, 35, 47, 65, 99, 199] | AF[1.28,41.54] AM[1.05,61.78] | N[1204];A[3746];H[60] |  | Plasma |  | Gamma glutamyl transferase [Enzymatic activity/volume] in Serum or Plasma |
| 597 | p-glutamyylitransferaasi |  |  | 79 | 65 | 1% | name | 91.14 |  | AF[0,40] AM[0,60] |  |  | Plasma |  | Gamma glutamyl transferase [Enzymatic activity/volume] in Serum or Plasma |
| 598 | s-alaniiniaminotransferaasi | u/l | u/l | 1879 | 1427 | 97% | name+unit+values | 0 | [14, 17, 20, 23, 26, 30, 35, 42, 55] | AF[1.42,36.46] AM[2.92,55.84] | N[1583];A[296] |  | Serum |  | Alanine aminotransferase [Enzymatic activity/volume] in Serum or Plasma |
| 599 | s-alaniiniaminotransferaasi |  |  | 52 | 46 | 3% | name | 100 |  | AF[0,35] | N[52] |  | Serum |  | Alanine aminotransferase [Enzymatic activity/volume] in Serum or Plasma |
| 600 | s-aspartaattiaminotransferaasi | u/l | u/l | 557 | 478 | 99% | name+unit+values | 0 | [18, 20, 22, 23, 25, 27, 30, 33, 40] | AF[14.59,35] AM[14.3,45.01] | N[500];A[57] |  | Serum |  | Aspartate aminotransferase [Enzymatic activity/volume] in Serum or Plasma |
| 601 | s-aspartaattiaminotransferaasi |  |  | 8 | 8 | 1% | name | 100 |  |  |  |  | Serum |  | Aspartate aminotransferase [Enzymatic activity/volume] in Serum or Plasma |
| 602 | s-b12-vitamiini,transkobalamiiniii:eensitoutunut |  |  | 3039 | 2944 | 100% | name+values | 8.95 | [58, 72, 84, 96, 108, 122, 139, 156, 203] | AF[38,] AM[37.99,] | N[2990] |  | Serum |  | Holotranscobalamin [Moles/volume] in Serum or Plasma |
| 603 | s-c-peptidi,proinsuliinin,aterianjälkeen | nmol/l | nmol/l | 106 | 95 | 95% | name+unit+values | 0 | [0.32, 0.57, 0.73, 0.88, 1.07, 1.25, 1.52, 1.78, 2.44] |  | A[51] |  | Serum |  | C peptide [Moles/volume] in Serum or Plasma --post meal |
| 604 | s-c-peptidi,proinsuliinin,aterianjälkeen |  |  | 6 | 6 | 5% | name | 100 |  |  |  |  | Serum |  | C peptide [Moles/volume] in Serum or Plasma --post meal |
| 605 | s-c-peptidi1haterianjäkeen | nmol/l | nmol/l | 57 | 47 | 100% | name+unit | 0 |  |  | A[36] |  | Serum |  | C peptide [Moles/volume] in Serum or Plasma --1 hour post meal |
| 606 | s-c-peptidi1haterianjälkeen | nmol/l | nmol/l | 274 | 245 | 96% | name+unit+values | 0 | [0.5, 0.7, 1, 1.2, 1.4, 1.6, 1.9, 2.3, 3.1] | AF[0.7,1.6] AM[0.7,1.6] | N[22];A[23];L[35];H[98] |  | Serum |  | C peptide [Moles/volume] in Serum or Plasma --1 hour post meal |
| 607 | s-c-peptidi1haterianjälkeen |  |  | 10 | 9 | 4% | name | 100 |  |  |  |  | Serum |  | C peptide [Moles/volume] in Serum or Plasma --1 hour post meal |
| 608 | s-glutamyylitransferaasi | u/l | u/l | 866 | 742 | 100% | name+unit+values | 0 | [12, 15, 17, 20, 24, 29, 38, 51, 84] | AF[0.32,40.65] AM[1.2,63.78] | N[690];A[167] |  | Serum |  | Gamma glutamyl transferase [Enzymatic activity/volume] in Serum or Plasma |
| 609 | u-albumiini/kreatiniini-suhdemikroalbuminuria |  |  | 48 | 41 | 63% | name | 100 |  |  | N[48] |  | Urine |  | Albumin/Creatinine [Mass Ratio] in Urine |
| 610 | u-albumiinimikroalbuminuriamg/l(u-albkre) | mg/l | mg/l | 1114 | 762 | 68% | name+unit+values | 0 | [3.7, 4.7, 6.2, 8.3, 11.5, 18.5, 32.5, 72.3, 245.3] |  | N[20];A[412] |  | Urine |  | Albumin [Mass/volume] in Urine |
| 611 | u-albumiininjakreatiniininsuhde | mg/mmol | mg/mmol | 9337 | 6231 | 58% | name+unit+values | 0 | [0.4, 0.5, 0.7, 1, 1.4, 2.2, 3.7, 7.8, 24.5] | AF[0,3] AM[0,3] | N[285];A[3152];H[7] |  | Urine |  | Albumin/Creatinine [Mass Ratio] in Urine |
| 612 | u-albumiininjakreatiniininsuhde |  |  | 6865 | 5106 | 42% | name | 100 |  | AF[0,3] AM[0,3] | N[251];A[9] |  | Urine |  | Albumin/Creatinine [Mass Ratio] in Urine |

