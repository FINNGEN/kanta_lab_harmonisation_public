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
Here is group 44.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3005719 | IgG [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 1.000 | 2,866,830 |
| 3042702 | Immunoglobulin light chains [Mass/time] in 24 hour Urine | LOINC | TRUE | g/(24.h) | 1.000 | 0 |
| 3002182 | Oligoclonal bands [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 0.967 | 9,520 |
| 3029302 | Immunoglobulin light chains.free [Mass/time] in 24 hour Urine | LOINC | TRUE | g/(24.h) | 0.958 | 0 |
| 3024472 | Immunoglobulin light chains [Mass/volume] in 24 hour Urine | LOINC | TRUE | g/L | 0.952 | 6,030 |
| 3036677 | Immunoglobulin light chains [Mass/volume] in Urine | LOINC | TRUE | g/L | 0.950 | 4,270 |
| 40759883 | Oligoclonal Bands IgG [Presence] in Cerebral spinal fluid by Isoelectric focusing | LOINC | TRUE |  | 0.927 | 138,810 |
| 43533584 | Insulin-like growth factor-I [Z-score] in Serum or Plasma | LOINC | TRUE | 1 | 0.917 | 156,640 |
| 1091621 | Kappa light chains.free [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.908 | 0 |
| 3017831 | Lambda light chains [Mass/volume] in 24 hour Urine | LOINC | TRUE | mg/L | 0.906 | 12,920 |
| 3034292 | Oligoclonal bands [#] in Cerebral spinal fluid by Electrophoresis | LOINC | TRUE | 1 | 0.905 | 9,640 |
| 3004677 | Kappa light chains [Mass/volume] in 24 hour Urine | LOINC | TRUE | mg/L | 0.904 | 13,080 |
| 46235426 | IgG [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.903 | 0 |
| 3005812 | Immunoglobulin light chains [Presence] in 24 hour Urine | LOINC | TRUE |  | 0.902 | 0 |
| 40759884 | Oligoclonal Bands IgM [Presence] in Cerebral spinal fluid by Isoelectric focusing | LOINC | TRUE |  | 0.898 | 0 |
| 3047169 | Lambda light chains.free [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.898 | 745,680 |
| 3006969 | Lambda light chains [Mass/volume] in Urine | LOINC | TRUE | mg/L | 0.898 | 27,060 |
| 3034860 | Kappa light chains.free [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.896 | 705,000 |
| 3035082 | Kappa light chains [Mass/volume] in Urine | LOINC | TRUE | mg/L | 0.896 | 170,960 |
| 3050039 | IgG subclass panel [Mass/volume] - Serum | LOINC | TRUE |  | 0.893 | 2,760 |
| 3002067 | Lambda light chains [Mass/time] in 24 hour Urine | LOINC | TRUE | mg/(24.h) | 0.891 | 3,060 |
| 3012901 | Oligoclonal bands [Interpretation] in Cerebral spinal fluid by Electrophoresis | LOINC | TRUE |  | 0.891 | 17,480 |
| 3004640 | Lambda light chains [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.888 | 184,340 |
| 1091526 | Gamma globulin [Mass/volume] in Serum or Plasma | LOINC | TRUE | g/L | 0.888 | 0 |
| 646047 | Immunoglobulin light chains [Measurement] in Urine | LOINC | FALSE |  | 0.886 | 0 |
| 44816755 | IgG.lambda [Mass/volume] in Serum or Plasma | LOINC | TRUE | g/L | 0.886 | 2,280 |
| 3019812 | Kappa light chains [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.883 | 189,920 |
| 3046475 | Kappa light chains.free [Mass/volume] in 24 hour Urine | LOINC | TRUE | mg/L | 0.882 | 1,000 |
| 648598 | Immunoglobulin light chains.free [Measurement] in Serum | LOINC | FALSE |  | 0.880 | 0 |
| 21493214 | Lambda light chains.free [Mass/volume] in Serum by Nephelometry | LOINC | TRUE | mg/L | 0.879 | 37,830 |
| 3028026 | IgM [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.878 | 2,325,670 |
| 3966747 | Immunoglobulin light chains.free/Protein.total in 24 hour Urine | LOINC | TRUE | % | 0.878 | 0 |
| 3048484 | Oligoclonal bands [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.877 | 1,720 |
| 21493213 | Kappa light chains.free [Mass/volume] in Serum by Nephelometry | LOINC | TRUE | mg/L | 0.876 | 3,420 |
| 3050996 | IgG and IgG subclass panel [Mass/volume] - Serum | LOINC | TRUE |  | 0.875 | 0 |
| 44816754 | IgG.kappa [Mass/volume] in Serum or Plasma | LOINC | TRUE | g/L | 0.873 | 2,450 |
| 3040323 | Lambda light chains.free [Mass/volume] in 24 hour Urine | LOINC | TRUE | mg/L | 0.871 | 0 |
| 3020952 | Immunoglobulin light chains [Presence] in Urine | LOINC | TRUE |  | 0.869 | 28,660 |
| 3004269 | Kappa light chains [Mass/time] in 24 hour Urine | LOINC | TRUE | g/(24.h) | 0.866 | 3,360 |
| 1091281 | Kappa light chains.free/Lambda light chains.free [Mass Ratio] in Serum or Plasma | LOINC | TRUE | 1 | 0.866 | 0 |
| 44816759 | IgM.lambda [Mass/volume] in Serum or Plasma | LOINC | TRUE | g/L | 0.866 | 1,940 |
| 3034597 | Kappa light chains.free [Mass/volume] in Urine | LOINC | TRUE | mg/L | 0.866 | 53,540 |
| 3046795 | Immunoglobulin light chains panel [Mass/volume] - Serum | LOINC | TRUE |  | 0.860 | 0 |
| 3030396 | Oligoclonal bands [#] in Cerebral spinal fluid by Isoelectric focusing | LOINC | TRUE | 1 | 0.859 | 10,660 |
| 4027681 | Cerebrospinal fluid IgG ratio and IgG index | SNOMED | TRUE |  | 0.859 | 0 |
| 40763629 | HC gene rearrangements [Presence] in Bone marrow by Molecular genetics method | LOINC | TRUE |  | 0.858 | 7,310 |
| 40759246 | Immunoglobulin light chains.free [Presence] in Serum | LOINC | TRUE |  | 0.858 | 0 |
| 647024 | Immunoglobulin light chains.free [Measurement] in Urine | LOINC | FALSE |  | 0.857 | 0 |
| 3007164 | IgA [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.856 | 4,188,400 |
| 3015390 | IgG [Mass/volume] in Body fluid | LOINC | TRUE | mg/L | 0.855 | 10,800 |
| 3010795 | Immunoglobulin light chains [Interpretation] in Urine | LOINC | TRUE |  | 0.855 | 3,360 |
| 1761852 | Oligoclonal bands [Interpretation] in Cerebral spinal fluid by Isoelectric focusing | LOINC | TRUE |  | 0.854 | 0 |
| 3047387 | IgG [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.854 | 485,610 |
| 3053209 | Kappa light chains.free/Lambda light chains.free [Mass Ratio] in Serum | LOINC | TRUE | 1 | 0.852 | 651,890 |
| 3007368 | IgG [Mass/volume] in Cerebral spinal fluid | LOINC | TRUE | mg/L | 0.851 | 25,880 |
| 40759881 | Oligoclonal Bands IgG [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.850 | 0 |
| 3045431 | Immune complex.IgG [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.845 | 0 |
| 40760776 | Oligoclonal Bands IgG [Presence] in Serum or Plasma by Isoelectric focusing | LOINC | TRUE |  | 0.844 | 0 |
| 21493215 | Kappa light chains.free/Lambda light chains.free [Mass Ratio] in Serum by Nephelometry | LOINC | TRUE | 1 | 0.841 | 6,660 |
| 3052427 | Insulin-like growth factor-I [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[iU]/L | 0.836 | 4,600 |
| 40763874 | Immunoglobulin gene rearrangements in Blood or Tissue by Molecular genetics method Narrative | LOINC | TRUE |  | 0.833 | 0 |
| 3022852 | IgG/Protein.total in Cerebral spinal fluid | LOINC | TRUE | % | 0.832 | 0 |
| 647581 | Insulin-like growth factor-I [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.830 | 0 |
| 40763637 | TCRB gene rearrangements [Presence] in Bone marrow by Molecular genetics method | LOINC | TRUE |  | 0.824 | 0 |
| 40763634 | TCRG gene rearrangements [Presence] in Bone marrow by Molecular genetics method | LOINC | TRUE |  | 0.823 | 2,390 |
| 3025433 | IgG lymphocytes/Lymphocytes in Cerebral spinal fluid | LOINC | TRUE | % | 0.821 | 0 |
| 3016769 | BCL6 gene rearrangements [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.819 | 0 |
| 3013273 | Insulin-like growth factor-I [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.819 | 397,450 |
| 46234774 | IgG [Moles/volume] in Cerebral spinal fluid | LOINC | TRUE | umol/L | 0.815 | 0 |
| 3017312 | HC gene rearrangements [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.814 | 2,600 |
| 3033284 | Insulin-like growth factor-I [Mass/volume] in Serum or Plasma --baseline | LOINC | TRUE | ug/L | 0.814 | 0 |
| 3004674 | Lambda LC gene rearrangements [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.812 | 0 |
| 3014326 | Insulin-like growth factor-I [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.809 | 17,620 |
| 3017829 | Kappa LC gene rearrangements [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.807 | 8,130 |
| 3028276 | BCL2 gene rearrangements [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.804 | 1,400 |
| 647298 | Immunoglobulin gene rearrangement [Identifier] in Specimen by Molecular genetics method Nominal | LOINC | FALSE |  | 0.804 | 0 |
| 4209264 | Cerebrospinal fluid IgG measurement | SNOMED | TRUE |  | 0.802 | 0 |
| 37473904 | Insulin-like growth factor 1 mass concentration in serum | SNOMED | FALSE |  | 0.800 | 0 |
| 37169927 | IgG mass concentration in CSF | SNOMED | TRUE |  | 0.795 | 0 |
| 43054999 | t(11;14)(q13;q32)(CCND1,IGH) fusion transcript [Presence] in Bone marrow by Molecular genetics method | LOINC | TRUE |  | 0.795 | 0 |
| 44787052 | MICA IgG panel - Serum | LOINC | TRUE |  | 0.794 | 0 |
| 3007798 | IgG/Albumin [Mass Ratio] in Cerebral spinal fluid | LOINC | TRUE | 1 | 0.791 | 28,440 |
| 40759999 | TCRB gene+TCRD gene+TCRG gene rearrangements [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.790 | 0 |
| 3017962 | TCRG gene rearrangements [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.787 | 7,120 |
| 3031888 | t(14;18)(q32;q21.3)(IGH,BCL2) fusion transcript major break points [Presence] in Bone marrow by Molecular genetics method | LOINC | TRUE |  | 0.787 | 0 |
| 3033455 | IgG in CSF/IgG in serum | LOINC | TRUE | 1 | 0.785 | 1,500 |
| 3007361 | Insulin-like growth factor-I [Units/volume] in Blood | LOINC | TRUE | 10*3.[iU]/L | 0.784 | 0 |
| 4098560 | Immunoglobulin G subclass measurement | SNOMED | TRUE |  | 0.782 | 5,090 |
| 3011007 | Insulin-like growth factor-II [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.778 | 42,820 |
| 3019083 | Insulin-like growth factor [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 0.778 | 3,940 |
| 40758424 | Protein electrophoresis and Immunoglobulins panel - Serum | LOINC | TRUE |  | 0.775 | 0 |
| 3016782 | Immunoelectrophoresis panel - Serum | LOINC | TRUE |  | 0.765 | 76,720 |
| 3012487 | Cardiolipin IgG and IgM panel - Serum | LOINC | TRUE |  | 0.765 | 11,570 |
| 3046513 | Cardiolipin IgA and IgG and IgM panel - Serum | LOINC | TRUE |  | 0.761 | 26,040 |
| 4060130 | Immunoglobulin G subclass, G4 measurement | SNOMED | TRUE |  | 0.759 | 19,350 |
| 4209157 | Immunoglobulin G subclass, G2 measurement | SNOMED | TRUE |  | 0.752 | 9,790 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1150 | b-igh-d |  |  | 18 | 18 | 100% | name | 100 |  |  |  | B -Immunoglobuliinigeenit; B- Immunoglobuliinin raskaan ketjun geenin uudelleenjärjestymä | Blood | DNA test | Immunoglobulin heavy chain gene rearrangement [Presence] in Blood by Molecular genetics method |
| 1151 | bm-igh-d |  |  | 28 | 25 | 100% | name | 100 |  |  |  | Bm-Immunoglobuliinigeenit; Bm -Immunoglobuliinin raskaan ketjun geenin uudelleenjärjestymä | Bone marrow | DNA test | Immunoglobulin heavy chain gene rearrangement [Presence] in Bone marrow by Molecular genetics method |
| 1152 | du-iglc |  |  | 752 | 295 | 100% | name | 100 |  |  |  | dU-Immunoglobuliini, kevyet ketjut | 24-hour urine |  | Immunoglobulin light chains [Mass/time] in 24 hour Urine |
| 1153 | du-iglck |  |  | 1773 | 565 | 73% | name+values | 83.47 | [0.017, 0.025, 0.03, 0.04, 0.053, 0.079, 0.132, 0.258, 0.989] |  | N[16];A[617] | dU-Immunoglobuliini, kevyet ketjut, Kappa | 24-hour urine |  | Immunoglobulin light chains.kappa [Mass/volume] in 24 hour Urine |
| 1154 | du-iglcl |  |  | 1921 | 649 | 80% | name+values | 90.63 | [0.009, 0.014, 0.021, 0.028, 0.036, 0.051, 0.067, 0.107, 0.484] |  | N[28];A[645] | dU-Immunoglobuliini, kevyet ketjut, Lambda | 24-hour urine |  | Immunoglobulin light chains.lambda [Mass/volume] in 24 hour Urine |
| 1155 | li-igg-ind |  |  | 866 | 759 | 18% | name | 100 |  |  | N[15];A[18] | Li-Immunoglobuliini G, indeksi | Cerebrospinal fluid | Index | IgG index in Cerebral spinal fluid |
| 1156 | li-igg-oc |  |  | 4077 | 3757 | 100% | name | 100 |  |  | N[463] | Li-Immunoglobuliini G, oligoklonaalinen | Cerebrospinal fluid | Oligoclonal | Oligoclonal bands [Presence] in Cerebral spinal fluid by Electrophoresis |
| 1157 | s-igf1sds | nmol/l | nmol/l | 1410 | 857 | 100% | name+unit+values | 0 | [-2.3, -1.4, -0.9, -0.4, 0, 0.4, 0.9, 1.4, 2.3] | AF[-2,2] AM[-2,2] MF[-2,2] MM[-2,2] | A[351] |  | Serum |  | Insulin-like growth factor 1 [Standard deviation score] in Serum or Plasma |
| 1158 | s-igg-sc |  |  | 7377 | 5248 | 100% | name | 100 |  |  | N[540];A[18] | S -Immunoglobuliini G, alaluokat | Serum | Classification, subclasses | IgG subclasses panel - Serum |
| 1159 | s-igg-sum | g/l | g/l | 1912 | 1318 | 99% | name+unit+values | 0 | [7.06, 8.28, 9.14, 9.9, 10.77, 11.67, 12.78, 14.31, 17.39] |  |  |  | Serum |  | IgG [Mass/volume] in Serum or Plasma |
| 1160 | s-igg-sum |  |  | 22 | 21 | 1% | name | 100 |  |  |  |  | Serum |  | IgG [Mass/volume] in Serum or Plasma |
| 1161 | s-iglc-v |  |  | 33523 | 9790 | 100% | name | 99.9 |  |  | N[111] | S -Immunoglobuliini, kevytketjut, vapaat | Serum | Free or unconjugated | Immunoglobulin light chains.free [Mass/volume] in Serum or Plasma |
| 1162 | s-iglc-v-2 |  |  | 10 | 9 | 100% | name | 100 |  |  |  |  | Serum |  | Immunoglobulin light chains.free [Mass/volume] in Serum or Plasma |
| 1163 | s-iglck-v | mg/l | mg/l | 52345 | 15736 | 98% | name+unit+values | 0 | [8, 12.3, 16.6, 21.4, 27.5, 36.1, 50.7, 80.3, 172] | AF[6.45,24.31] AM[6.48,24.47] | N[6745];A[22591];L[1128];H[9072] | S -Immunoglobuliini, kevytketjut, Kappa, vapaat | Serum | Free or unconjugated | Immunoglobulin light chains.free.kappa [Mass/volume] in Serum or Plasma |
| 1164 | s-iglck-v |  |  | 1011 | 294 | 2% | name | 100 |  | AF[5.26,22.07] AM[6.49,24.56] | N[10];A[633];L[126] | S -Immunoglobuliini, kevytketjut, Kappa, vapaat | Serum | Free or unconjugated | Immunoglobulin light chains.free.kappa [Mass/volume] in Serum or Plasma |
| 1165 | s-iglcl-v | mg/l | mg/l | 51893 | 15708 | 97% | name+unit+values | 0 | [6.1, 9.3, 12.3, 15.5, 19.3, 24.4, 32.4, 48.9, 117] | AF[8.22,26.58] AM[8.26,26.56] | N[8183];A[18379];L[2349];H[6233] | S -Immunoglobuliini, kevytketjut, Lambda, vapaat | Serum | Free or unconjugated | Immunoglobulin light chains.free.lambda [Mass/volume] in Serum or Plasma |
| 1166 | s-iglcl-v |  |  | 1332 | 351 | 3% | name | 100 |  | AF[7.82,26.54] AM[7.53,26.45] | N[7];A[846];L[180] | S -Immunoglobuliini, kevytketjut, Lambda, vapaat | Serum | Free or unconjugated | Immunoglobulin light chains.free.lambda [Mass/volume] in Serum or Plasma |
| 1167 | ts-igh-d |  |  | 238 | 214 | 100% | name | 100 |  |  | N[43] | Ts-Immunoglobuliinigeenit; Ts -Immunoglobuliinin raskaan ketjun geenin uudelleenjärjestymä | Tissue | DNA test | Immunoglobulin heavy chain gene rearrangement [Presence] in Tissue by Molecular genetics method |
| 1168 | u-iglck | g/l | g/l | 79 | 69 | 38% | name+unit+values | 3.8 | [0.009, 0.012, 0.014, 0.017, 0.026, 0.036, 0.059, 0.086, 0.376] |  |  | U-Immunoglobuliini, kevyet ketjut, Kappa | Urine |  | Immunoglobulin light chains.kappa [Mass/volume] in Urine |
| 1169 | u-iglck |  |  | 130 | 107 | 62% | name | 80 |  |  |  | U-Immunoglobuliini, kevyet ketjut, Kappa | Urine |  | Immunoglobulin light chains.kappa [Mass/volume] in Urine |
| 1170 | u-iglcl | g/l | g/l | 94 | 83 | 47% | name+unit+values | 11.7 | [0.005, 0.005, 0.008, 0.012, 0.015, 0.02, 0.032, 0.062, 0.083] |  |  | U-Immunoglobuliini, kevyet ketjut, Lambda | Urine |  | Immunoglobulin light chains.lambda [Mass/volume] in Urine |
| 1171 | u-iglcl |  |  | 106 | 85 | 53% | name | 100 |  |  |  | U-Immunoglobuliini, kevyet ketjut, Lambda | Urine |  | Immunoglobulin light chains.lambda [Mass/volume] in Urine |

