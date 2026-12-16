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
Here is group 85.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3010375 | cycloSPORINE [Mass/volume] in Blood | LOINC | TRUE | ug/L | 1.000 | 293,940 |
| 43054967 | JAK2 gene p.Val617Phe [Presence] in Bone marrow by Molecular genetics method | LOINC | TRUE |  | 0.955 | 1,260 |
| 3018950 | cycloSPORINE [Mass/volume] in Plasma | LOINC | TRUE | ug/L | 0.954 | 31,440 |
| 3042505 | cycloSPORINE [Mass/volume] in Blood --trough | LOINC | TRUE | ug/L | 0.946 | 157,500 |
| 3010612 | cycloSPORINE [Mass/volume] in Serum | LOINC | TRUE |  | 0.944 | 7,920 |
| 3020219 | cycloSPORINE+Metabolites [Mass/volume] in Blood | LOINC | TRUE | ug/L | 0.942 | 8,390 |
| 3046498 | JAK2 gene p.Val617Phe [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.940 | 57,540 |
| 3040003 | cycloSPORINE [Mass/volume] in Blood --post dose | LOINC | TRUE | ug/L | 0.932 | 0 |
| 3019462 | cycloSPORINE [Mass/volume] in Body fluid | LOINC | TRUE | ug/L | 0.932 | 0 |
| 3025788 | FMR1 gene CGG repeats [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.930 | 18,350 |
| 40760512 | CD34 cells/cells in Bone marrow | LOINC | TRUE | % | 0.928 | 20,210 |
| 3013480 | cycloSPORINE [Mass/volume] in Blood by Immunoassay | LOINC | TRUE | ug/L | 0.924 | 57,870 |
| 40758926 | cycloSPORINE [Mass/volume] in Blood by LC/MS/MS | LOINC | TRUE | ug/L | 0.923 | 18,700 |
| 3047340 | FMR1 gene allele 1 CGG repeats [Entitic number] in Blood or Tissue by Molecular genetics method | LOINC | TRUE | 1 | 0.917 | 0 |
| 46237011 | cycloSPORINE [Mass/volume] in Blood --1 hour post dose | LOINC | TRUE | ug/L | 0.917 | 0 |
| 3042168 | TPMT gene mutations found [Identifier] in Blood or Tissue by Molecular genetics method Nominal | LOINC | TRUE |  | 0.900 | 2,030 |
| 21494429 | FMR1 gene CGG repeat analysis in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.896 | 0 |
| 3026001 | HFE gene mutations found [Identifier] in Blood or Tissue by Molecular genetics method Nominal | LOINC | TRUE |  | 0.893 | 56,220 |
| 40763637 | TCRB gene rearrangements [Presence] in Bone marrow by Molecular genetics method | LOINC | TRUE |  | 0.893 | 0 |
| 36303968 | JAK2 gene.p.Val617Phe mutant/Normal in Bone marrow by Molecular genetics method | LOINC | TRUE | % | 0.891 | 0 |
| 3043025 | FMR1 gene allele 2 CGG repeats [Entitic number] in Blood or Tissue by Molecular genetics method | LOINC | TRUE | 1 | 0.891 | 0 |
| 40759999 | TCRB gene+TCRD gene+TCRG gene rearrangements [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.889 | 0 |
| 3038346 | JAK2 gene.p.Val617Phe mutant/Normal in Blood or Tissue by Molecular genetics method | LOINC | TRUE | % | 0.886 | 9,670 |
| 40763634 | TCRG gene rearrangements [Presence] in Bone marrow by Molecular genetics method | LOINC | TRUE |  | 0.885 | 2,390 |
| 3008423 | TCRB gene rearrangements [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.882 | 3,550 |
| 40757578 | FLT3 gene targeted mutation analysis in Bone marrow by Molecular genetics method | LOINC | TRUE |  | 0.880 | 1,840 |
| 3053306 | t(12;21)(p13;q22.3)(ETV6,RUNX1) fusion transcript [Presence] in Bone marrow by Molecular genetics method | LOINC | TRUE |  | 0.880 | 0 |
| 44816902 | t(15;17)(q24.1;q21.1)(PML,RARA) fusion transcript [Presence] in Bone marrow by Molecular genetics method | LOINC | TRUE |  | 0.878 | 0 |
| 3023256 | CD34 cells/cells in Blood | LOINC | TRUE | % | 0.875 | 25,530 |
| 40766184 | TPMT gene mutations tested for in Blood or Tissue by Molecular genetics method Nominal | LOINC | TRUE |  | 0.873 | 0 |
| 3017425 | TCRD gene rearrangements [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.872 | 0 |
| 3027955 | HFE gene mutations tested for in Blood or Tissue by Molecular genetics method Nominal | LOINC | TRUE |  | 0.870 | 77,230 |
| 3017962 | TCRG gene rearrangements [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.869 | 7,120 |
| 40758279 | BCR-ABL1 e1a2 fusion protein [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.866 | 1,210 |
| 3966328 | TCRB gene and TCRG gene rearrangements in Bone marrow by Molecular genetics method | LOINC | TRUE |  | 0.866 | 0 |
| 44816910 | t(9;22)(q34.1;q11)(ABL1,BCR) e1a2 fusion transcript [Presence] in Bone marrow by Molecular genetics method | LOINC | TRUE |  | 0.862 | 0 |
| 42529040 | t(9;22)(q34.1;q11)(ABL1,BCR) fusion transcript [Presence] in Bone marrow by Molecular genetics method | LOINC | TRUE |  | 0.861 | 0 |
| 40763629 | HC gene rearrangements [Presence] in Bone marrow by Molecular genetics method | LOINC | TRUE |  | 0.861 | 7,310 |
| 40760015 | CD33+CD34+ cells/cells in Bone marrow | LOINC | TRUE | % | 0.860 | 0 |
| 3031317 | BCR-ABL1 b2a2 fusion protein [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.858 | 0 |
| 3033006 | BCR-ABL1 e1a1 fusion protein [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.858 | 0 |
| 44816908 | t(9;22)(q34.1;q11)(ABL1,BCR) e19a2 fusion transcript [Presence] in Bone marrow by Molecular genetics method | LOINC | TRUE |  | 0.858 | 0 |
| 40760533 | CD34 cells/cells in Body fluid | LOINC | TRUE | % | 0.858 | 15,050 |
| 42870298 | TPMT gene c.238G>C+460G>A+719A>G [Identifier] in Blood or Tissue by Molecular genetics method Narrative | LOINC | TRUE |  | 0.856 | 0 |
| 3032498 | BCR-ABL1 b3a2 fusion protein [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.855 | 1,760 |
| 648345 | JAK2 gene.p.Val617Phe mutant/Normal in Specimen by Molecular genetics method | LOINC | FALSE |  | 0.854 | 0 |
| 44816907 | t(9;22)(q34.1;q11)(ABL1,BCR) b3a2 fusion transcript [Presence] in Bone marrow by Molecular genetics method | LOINC | TRUE |  | 0.852 | 0 |
| 3037060 | TPMT gene targeted mutation analysis in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.852 | 9,200 |
| 21493707 | TPMT gene mutations found [Identifier] in Blood or Tissue by Sequencing Nominal | LOINC | TRUE |  | 0.851 | 0 |
| 3032765 | t(9;22)(q34.1;q11)(ABL1,BCR) b2a2+b3a2 fusion transcript [Presence] in Bone marrow by Molecular genetics method | LOINC | TRUE |  | 0.850 | 0 |
| 3014186 | FRAXE gene CGG repeats [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.850 | 13,040 |
| 42527977 | FLT3 gene internal tandem duplication [Presence] in Bone marrow by Molecular genetics method | LOINC | TRUE |  | 0.849 | 0 |
| 44816905 | t(9;12)(q34.1;p13)(ABL1,ETV6) fusion transcript [Presence] in Bone marrow by Molecular genetics method | LOINC | TRUE |  | 0.848 | 0 |
| 3026696 | CD34 cells/cells in Specimen | LOINC | TRUE | % | 0.847 | 18,560 |
| 3048224 | HFE gene c.187G>C [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.846 | 0 |
| 3044643 | HFE gene targeted mutation analysis in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.845 | 54,790 |
| 44816904 | t(8;21)(q22;q22.3)(RUNX1T1,RUNX1) fusion transcript [Presence] in Bone marrow by Molecular genetics method | LOINC | TRUE |  | 0.844 | 0 |
| 3049135 | FLT3 gene targeted mutation analysis in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.844 | 1,200 |
| 40769530 | FMR1 gene premutation/premutation+full mutation in Blood by Molecular genetics method | LOINC | TRUE | % | 0.843 | 0 |
| 3036903 | t(12;21)(p13;q22.3)(ETV6,RUNX1) fusion transcript [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.843 | 0 |
| 3032512 | TPMT gene c.460G>A [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.842 | 0 |
| 3004674 | Lambda LC gene rearrangements [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.840 | 0 |
| 44816901 | inv(16)(p13.1;q22.1)(MYH11,CBFB) fusion transcript [Presence] in Bone marrow by Molecular genetics method | LOINC | TRUE |  | 0.839 | 0 |
| 44816903 | t(4;11)(q21.3;q23)(AFF1,MLL) fusion transcript [Presence] in Bone marrow by Molecular genetics method | LOINC | TRUE |  | 0.839 | 0 |
| 3013321 | t(9;22)(q34.1;q11)(ABL1,BCR) fusion transcript [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.839 | 59,550 |
| 3033015 | TPMT gene c.238G>C [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.839 | 0 |
| 3033239 | t(9;22)(q34.1;q11)(ABL1,BCR) e1a2 fusion transcript [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.838 | 19,440 |
| 36659738 | Gene fusion transcript details in Blood or Tissue by Molecular genetics method Narrative | LOINC | TRUE |  | 0.838 | 0 |
| 44816906 | t(9;22)(q34.1;q11)(ABL1,BCR) b2a2 fusion transcript [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.836 | 0 |
| 1761632 | TPMT gene c.460G>A and c.719A>G [Presence] in Blood by Molecular genetics method | LOINC | TRUE |  | 0.836 | 0 |
| 3030279 | CD34 blasts/Blasts in Bone marrow | LOINC | TRUE | % | 0.836 | 0 |
| 3966516 | TCRB gene and TCRG gene rearrangements in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.834 | 0 |
| 44816909 | t(9;22)(q34.1;q11)(ABL1,BCR) e19a2 fusion transcript [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.834 | 1,170 |
| 3026898 | HFE gene.p.Cys282Tyr [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.834 | 26,220 |
| 3017312 | HC gene rearrangements [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.834 | 2,600 |
| 3013421 | HFE gene p.His63Asp [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.833 | 26,090 |
| 1002341 | TPMT gene and NUDT15 gene targeted mutation analysis in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.832 | 0 |
| 3024414 | t(15;17)(q24.1;q21.1)(PML,RARA) fusion transcript [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.832 | 2,660 |
| 21494671 | JAK2 gene exon 14 targeted mutation analysis in Bone marrow by Molecular genetics method | LOINC | TRUE |  | 0.832 | 0 |
| 46236486 | CLRN1 gene c.144T>G [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.831 | 3,990 |
| 3034974 | t(9;22)(q34.1;q11)(ABL1,BCR) b2a2+b3a2 fusion transcript [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.831 | 44,060 |
| 40762031 | LCT gene mutations found [Type] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.831 | 0 |
| 3047764 | CD33+CD34+ cells/cells in Blood | LOINC | TRUE | % | 0.830 | 0 |
| 21494669 | JAK2 gene exon 12 targeted mutation analysis in Bone marrow by Molecular genetics method | LOINC | TRUE |  | 0.830 | 18,000 |
| 3030112 | TPMT gene c.719A>G [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.829 | 0 |
| 3049576 | HFE gene.p.Ser65Cys [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.829 | 24,330 |
| 40763635 | TCRB gene rearrangements [Presence] in Body fluid by Molecular genetics method | LOINC | TRUE |  | 0.828 | 0 |
| 3965517 | TCRB gene and TCRG gene rearrangements in Specimen by Molecular genetics method | LOINC | TRUE |  | 0.826 | 0 |
| 3048879 | Bone marrow aspiration report | LOINC | TRUE |  | 0.825 | 6,490 |
| 40766153 | t(9;22)(q34.1;q11)(ABL1,BCR) b2a2+b3a2+e1a2 fusion transcript [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.824 | 0 |
| 42742322 | JAK2 (Janus kinase 2) (eg, myeloproliferative disorder) gene analysis, p.Val617Phe (V617F) variant | CPT4 | TRUE |  | 0.824 | 663,480 |
| 3017829 | Kappa LC gene rearrangements [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.824 | 8,130 |
| 46235518 | HTR2C gene c.-759C>T [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.824 | 0 |
| 43055187 | t(12;21)(p13;q22.3)(ETV6,RUNX1) fusion transcript/control transcript [# Ratio] in Bone marrow by Molecular genetics method | LOINC | TRUE | % | 0.822 | 0 |
| 21492353 | FLT3 gene internal tandem duplication [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.820 | 1,290 |
| 37019932 | FLT3 gene p.Asp835 mutations [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.820 | 0 |
| 42868751 | t(5;17)(q25.1;q21.1)(NPM1,RARA) fusion transcript [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.819 | 0 |
| 40763400 | Viable CD34 cells/cells in Body fluid | LOINC | TRUE | % | 0.819 | 0 |
| 42529039 | t(15;17)(q24.1;q21.1)(PML,RARA) fusion transcript/control transcript [# Ratio] in Bone marrow by Molecular genetics method | LOINC | TRUE | % | 0.818 | 2,490 |
| 40762232 | CD19+CD34+ cells/cells in Bone marrow | LOINC | TRUE | % | 0.816 | 0 |
| 46236749 | t(12;21)(p13;q22.3)(ETV6,RUNX1) fusion transcript in Blood or Tissue by FISH | LOINC | TRUE |  | 0.815 | 0 |
| 40763643 | t(15;17)(q24.1;q21.1)(PML,RARA) bcr1 fusion transcript [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.814 | 0 |
| 43055147 | FLT3 gene.p.Asp835+Ile836 mutations [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.814 | 0 |
| 1259562 | CYP3A4 gene c.6C>T [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.813 | 0 |
| 4212803 | Bone marrow aspirate examination | SNOMED | TRUE |  | 0.812 | 0 |
| 40763632 | TCRG gene rearrangements [Presence] in Body fluid by Molecular genetics method | LOINC | TRUE |  | 0.810 | 0 |
| 3047496 | CFTR gene c.3849+10kbC>T [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.809 | 0 |
| 40763642 | t(15;17)(q24.1;q21.1)(PML,RARA) bcr2 fusion transcript [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.809 | 0 |
| 3038521 | CBS gene c.833T>C [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.808 | 0 |
| 40758430 | JAK2 gene exon 13 targeted mutation analysis in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.808 | 11,900 |
| 40758371 | HBB gene c.20A>T [Presence] in Blood by Molecular genetics method | LOINC | TRUE |  | 0.808 | 0 |
| 40769529 | FMR1 gene methylation/methylated+unmethylated in Blood by Molecular genetics method | LOINC | TRUE | % | 0.807 | 0 |
| 40769528 | FMR1 gene activation in Blood by Molecular genetics method | LOINC | TRUE | % | 0.807 | 0 |
| 21494670 | JAK2 gene exon 14 targeted mutation analysis in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.805 | 0 |
| 40763636 | TCRB gene rearrangements [Presence] in Cerebral spinal fluid by Molecular genetics method | LOINC | TRUE |  | 0.804 | 0 |
| 42868754 | t(9;12)(q34.1;p13)(ABL1,ETV6) fusion transcript [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.804 | 0 |
| 40758429 | JAK2 gene exon 12 targeted mutation analysis in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.804 | 21,690 |
| 3048870 | JAK2 gene targeted mutation analysis in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.804 | 82,490 |
| 3040600 | MT-TL1 gene m.3256C>T [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.802 | 0 |
| 46236741 | t(15;17)(q24.1;q21.1)(PML,RARA) fusion transcript in Blood or Tissue by FISH | LOINC | TRUE |  | 0.802 | 13,610 |
| 35976981 | ETV6::RUNX1 gene fusion measurement | OMOP Genomic | FALSE |  | 0.801 | 0 |
| 40758366 | HBA2 gene c.427T>C [Presence] in Blood by Molecular genetics method | LOINC | TRUE |  | 0.801 | 0 |
| 43054954 | t(15;17)(q24.1;q21.1)(PML,RARA) bcr2 fusion transcript/control transcript [# Ratio] in Bone marrow by Molecular genetics method | LOINC | TRUE | % | 0.800 | 0 |
| 42868758 | t(12;22)(p13;q12.1)(ETV6,MN1) fusion transcript [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.800 | 0 |
| 3017600 | t(8;21)(q22;q22.3)(RUNX1T1,RUNX1) fusion transcript [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.800 | 13,710 |
| 46235495 | CYP1A2 gene c.-729C>T [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.800 | 0 |
| 43054955 | t(15;17)(q24.1;q21.1)(PML,RARA) bcr1 fusion transcript/control transcript [# Ratio] in Bone marrow by Molecular genetics method | LOINC | TRUE | % | 0.798 | 0 |
| 42868762 | inv(16)(p13.1;q22.1)(MYH11,CBFB) fusion transcript [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.798 | 0 |
| 42527978 | BRAF gene p.Val600Glu [Presence] in Bone marrow by Molecular genetics method | LOINC | TRUE |  | 0.796 | 0 |
| 44816925 | NPM1 gene mutations found [Identifier] in Bone marrow by Molecular genetics method Nominal | LOINC | TRUE |  | 0.793 | 0 |
| 3026226 | HBB gene mutations found [Identifier] in Blood or Tissue by Molecular genetics method Nominal | LOINC | TRUE |  | 0.787 | 2,260 |
| 3035795 | FMR1 gene targeted mutation analysis in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.786 | 20,110 |
| 1617545 | FLT3 gene.p.Asp835+Ile836 mutations/Normal in Blood or Tissue by Molecular genetics method | LOINC | TRUE | % | 0.786 | 0 |
| 3007532 | FXN gene GAA repeats [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.785 | 0 |
| 4043761 | Bone marrow examination | SNOMED | TRUE |  | 0.783 | 803,960 |
| 1616360 | FLT3 gene internal tandem duplication length [#] in Blood or Tissue by Molecular genetics method | LOINC | TRUE | 1 | 0.774 | 0 |
| 3038980 | VWF gene.p.Thr791Met [Presence] in Blood by Molecular genetics method | LOINC | TRUE |  | 0.771 | 0 |
| 37020111 | FLT3 gene internal tandem duplication/Normal [Ratio] in Blood or Tissue by Molecular genetics method | LOINC | TRUE | 1 | 0.770 | 0 |
| 3036385 | t(12;16)(q13;p11.2)(DDIT3,FUS) fusion transcript [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.770 | 0 |
| 3024563 | HBA1 gene mutations found [Identifier] in Blood or Tissue by Molecular genetics method Nominal | LOINC | TRUE |  | 0.770 | 9,150 |
| 43055134 | VKORC1 gene c.1173C>T [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.768 | 0 |
| 3030784 | F13A1 gene p.Val34Leu [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.765 | 0 |
| 42868752 | t(6;11)(q27;q23)(MLLT4,MLL) fusion transcript [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.763 | 0 |
| 3012425 | t(4;11)(q21.3;q23)(AFF1,MLL) fusion transcript [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.760 | 0 |
| 3018260 | t(X;18)(q11.2;p11.23)(SS18,SSX1) fusion transcript [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.758 | 0 |
| 4094377 | Bone marrow laboratory procedure | SNOMED | TRUE |  | 0.757 | 0 |
| 3016780 | t(8;14)(q24;q32)(MYC,IGH) fusion transcript [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.756 | 0 |
| 40764964 | t(10;11)(p12;q23)(MLLT10,MLL) fusion transcript [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.755 | 0 |
| 3052926 | Gene mutations tested for [#] in Blood or Tissue by Molecular genetics method | LOINC | TRUE | 1 | 0.755 | 2,220 |
| 37020629 | N Ag inferred phenotype [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.754 | 0 |
| 3018795 | t(X;18)(q11.2;p11.22)(SS18,SSX2) fusion transcript [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.754 | 0 |
| 3040586 | VWF gene.p.Arg854Gln [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.753 | 0 |
| 42868760 | t(17;19)(q22;p13.3)(HLF,TCF3) fusion transcript [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.752 | 0 |
| 40758373 | HPFH-6 gene [Presence] in Blood by Molecular genetics method | LOINC | TRUE |  | 0.751 | 0 |
| 40762140 | F5 gene p.His1299Arg [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.750 | 0 |
| 4243800 | Bone marrow staining and interpretation | SNOMED | TRUE |  | 0.748 | 634,320 |
| 37019535 | Polyclonal plasma cells [#] in Bone marrow by Flow cytometry (FC) | LOINC | TRUE | 1 | 0.747 | 0 |
| 3015816 | F5 gene p.Arg506Gln [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.746 | 21,070 |
| 42742303 | F5 (coagulation factor V) (eg, hereditary hypercoagulability) gene analysis, Leiden variant | CPT4 | TRUE |  | 0.741 | 1,603,720 |
| 1761572 | NUDT15 gene c.52G>A [Presence] in Blood by Molecular genetics method | LOINC | TRUE |  | 0.734 | 0 |
| 3040425 | VWF gene p.Arg816Trp [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.729 | 0 |
| 4186729 | Bone marrow iron finding | SNOMED | TRUE |  | 0.724 | 0 |
| 37020063 | Plasma cells [#] in Bone marrow by Flow cytometry (FC) | LOINC | TRUE | 1 | 0.724 | 0 |
| 4192429 | Bone marrow trephine examination | SNOMED | TRUE |  | 0.722 | 0 |
| 1616983 | Plasma cell proliferation analysis in Bone marrow by FISH | LOINC | TRUE |  | 0.720 | 0 |
| 1002254 | Monotypic plasma cells in S phase/cells in Bone marrow by Flow cytometry (FC) | LOINC | TRUE | % | 0.714 | 0 |
| 37021317 | Polyclonal plasma cells/Total plasma cells in Bone marrow by Flow cytometry (FC) | LOINC | TRUE | % | 0.712 | 0 |
| 3018543 | Iron.microscopic observation [Identifier] in Bone marrow by Potassium ferrocyanide stain | LOINC | TRUE |  | 0.708 | 13,090 |
| 1002361 | Polyclonal plasma cells/Cells counted in Bone marrow by Flow cytometry (FC) | LOINC | TRUE | % | 0.707 | 0 |
| 3003879 | Plasma cells/cells in Bone marrow by Manual count | LOINC | TRUE | % | 0.697 | 13,720 |
| 4252860 | Bone marrow culture | SNOMED | TRUE |  | 0.696 | 0 |
| 43530771 | Microscopic examination of bacterial smear of specimen from bone marrow | SNOMED | TRUE |  | 0.690 | 0 |
| 37020002 | Multiple myeloma minimal residual disease panel - Bone marrow by Flow cytometry (FC) | LOINC | TRUE |  | 0.684 | 2,250 |
| 36303746 | Microscopic observation [Identifier] in Bone marrow by Giemsa stain | LOINC | TRUE |  | 0.684 | 0 |
| 1001761 | Monotypic plasma cell DNA index in Bone marrow by Flow cytometry (FC) | LOINC | TRUE | 1 | 0.680 | 0 |
| 3014837 | Microscopic observation [Identifier] in Bone marrow by Wright Giemsa stain | LOINC | TRUE |  | 0.678 | 46,710 |
| 2212720 | Iron stain, peripheral blood | CPT4 | TRUE |  | 0.671 | 43,840 |
| 44786880 | Cytochemical stains in Bone marrow Narrative | LOINC | TRUE |  | 0.667 | 0 |
| 3045142 | Bone marrow Pathology biopsy report | LOINC | TRUE |  | 0.665 | 10,470 |
| 44806784 | Bone marrow cellularity determination | SNOMED | TRUE |  | 0.655 | 0 |
| 40768802 | Bone marrow Pathology biopsy report Narrative | LOINC | TRUE |  | 0.642 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2396 | b-bcr-qr |  |  | 1649 | 298 | 91% | name | 100 |  |  | N[30];A[31] | B -BCR-ABL1 -geenien fuusio-RNA: t(9:22), (kvant) | Blood |  | BCR-ABL1 fusion transcript [Presence] in Blood by NAA with probe detection |
| 2397 | b-cya-ms | ug/l | ug/l | 34823 | 1175 | 97% | name+unit+values | 0.01 | [59, 73, 84, 96, 112, 137, 170, 212, 270] |  | N[10400] |  | Blood |  | Cyclosporine [Mass/volume] in Blood |
| 2398 | b-cya-ms |  |  | 992 | 545 | 3% | name | 94.66 |  |  | N[336] |  | Blood |  | Cyclosporine [Mass/volume] in Blood |
| 2399 | b-frax-d |  |  | 366 | 358 | 100% | name | 100 |  |  | N[67] | B -Fragiili-X,-FMR1-geenin DNA-tutkimus | Blood | DNA test | FMR1 gene CGG repeats [#] in Blood by Molecular genetics method |
| 2400 | b-fuus-mr |  |  | 188 | 177 | 88% | name | 100 |  |  | N[24] |  | Blood |  | Gene fusion transcript [Presence] in Blood by Molecular genetics method |
| 2401 | b-fv-d |  |  | 8543 | 7685 | 98% | name | 100 |  |  | N[1925];A[13] | B -Hyytymistekijä V geeni, DNA-tutkimus | Blood | DNA test | Coagulation factor V Leiden mutation [Presence] in Blood by Molecular genetics method |
| 2402 | b-hemok-d |  |  | 684 | 658 | 91% | name | 100 |  |  | N[31] | B -Hemokromatoosi, DNA-tutkimus | Blood | DNA test | HFE gene mutations tested for [Identifier] in Blood by Molecular genetics method |
| 2403 | b-jak2-d |  |  | 5978 | 5608 | 98% | name | 100 |  |  | N[809];A[7] | B -JAK2-geenin mutaatio, DNA-tutkimus | Blood | DNA test | JAK2 gene p.V617F [Presence] in Blood by Molecular genetics method |
| 2404 | b-kml-qr |  |  | 1947 | 206 | 100% | name | 100 |  |  | N[550] |  | Blood |  | BCR-ABL1 fusion transcript [Presence] in Blood by NAA with probe detection |
| 2405 | b-lakt-d |  |  | 29057 | 27273 | 100% | name | 100 |  |  | N[5072];A[106] | B -Laktoosi-intoleranssi, DNA-tutkimus | Blood | DNA test | LCT gene c.-13910C>T [Presence] in Blood by Molecular genetics method |
| 2406 | b-tcr-d |  |  | 187 | 158 | 100% | name | 100 |  |  | N[26] | B -T-solureseptorigeenit | Blood | DNA test | T cell receptor gene rearrangement [Presence] in Blood by Molecular genetics method |
| 2407 | b-tcrg-d |  |  | 158 | 120 | 100% | name | 100 |  |  | N[66] | B -T-solureseptorin gammaketjun geenin uudelleenjärjestymä | Blood | DNA test | T cell receptor gamma gene rearrangement [Presence] in Blood by Molecular genetics method |
| 2408 | b-tpmt-d |  |  | 616 | 588 | 95% | name | 100 |  |  | N[40] |  | Blood | DNA test | TPMT gene mutations tested for [Identifier] in Blood by Molecular genetics method |
| 2409 | bm-aspir |  |  | 2021 | 1112 | 100% | name | 98.66 |  |  |  |  | Bone marrow |  | Bone marrow aspiration study |
| 2410 | bm-bcr-qr |  |  | 156 | 39 | 100% | name | 100 |  |  | N[12] | Bm-BCR-ABL1 -geenien fuusio-RNA: t(9:22), (kvant) | Bone marrow |  | BCR-ABL1 fusion transcript [Presence] in Bone marrow by NAA with probe detection |
| 2411 | bm-cbfb-qr |  |  | 105 | 8 | 100% | name | 100 |  |  |  | Bm-CBFB/MYH11 -geenien fuusio-RNA inv(16) luuytimestä (kvant) | Bone marrow |  | CBFB-MYH11 fusion transcript [Presence] in Bone marrow by NAA with probe detection |
| 2412 | bm-cd34-ks |  |  | 52 | 34 | 100% | name | 100 |  |  | N[18] |  | Bone marrow |  | CD34 cells/100 cells in Bone marrow by Flow cytometry |
| 2413 | bm-flt3-d |  |  | 140 | 135 | 94% | name | 100 |  |  | N[18] |  | Bone marrow | DNA test | FLT3 gene mutations tested for [Identifier] in Bone marrow by Molecular genetics method |
| 2414 | bm-jak2-d |  |  | 40 | 37 | 100% | name | 100 |  |  |  | Bm -JAK2-geenin mutaatio, DNA-tutkimus | Bone marrow | DNA test | JAK2 gene p.V617F [Presence] in Bone marrow by Molecular genetics method |
| 2415 | bm-mggfe |  |  | 12278 | 7151 | 95% | name | 100 |  |  | N[2124];A[106] | Bm-Luuydintutkimus, MGG- ja rautavärjäys | Bone marrow |  | Bone marrow smear study with iron stain |
| 2416 | bm-mm-ift |  |  | 703 | 572 | 100% | name | 100 |  |  | N[247] |  | Bone marrow |  | Multiple myeloma plasma cells in Bone marrow by Immunofluorescence |
| 2417 | bm-pml-qr |  |  | 57 | 9 | 100% | name | 100 |  |  |  | Bm-PML/RARA geenien fuusio-RNA: t(15:17), (kvant) | Bone marrow |  | PML-RARA fusion transcript [Presence] in Bone marrow by NAA with probe detection |
| 2418 | bm-tcr-d |  |  | 68 | 64 | 100% | name | 100 |  |  | N[7] | Bm-T-solureseptorigeenit | Bone marrow | DNA test | T cell receptor gene rearrangement [Presence] in Bone marrow by Molecular genetics method |
| 2419 | bm-tcrg-d |  |  | 289 | 274 | 100% | name | 100 |  |  | N[251] | Bm -T-solureseptorin gammaketjun geenin uudelleenjärjestymä | Bone marrow | DNA test | T cell receptor gamma gene rearrangement [Presence] in Bone marrow by Molecular genetics method |
| 2420 | bm-tel-qr |  |  | 24 | 6 | 100% | name | 100 |  |  |  | Bm-ETV6-RUNX1 -geenien fuusio-RNA t(12,21) verestä (kvant) | Bone marrow |  | ETV6-RUNX1 fusion transcript [Presence] in Bone marrow by NAA with probe detection |
| 2421 | ts-tcr-d |  |  | 276 | 223 | 95% | name | 100 |  |  | N[25] | Ts-T-solureseptorigeenit | Tissue | DNA test | T cell receptor gene rearrangement [Presence] in Tissue by Molecular genetics method |
| 2422 | ts-tcrg-d |  |  | 175 | 144 | 100% | name | 100 |  |  | N[67] | T s -T-solureseptorin gammaketjun geenin uudelleenjärjestymä | Tissue | DNA test | T cell receptor gamma gene rearrangement [Presence] in Tissue by Molecular genetics method |

