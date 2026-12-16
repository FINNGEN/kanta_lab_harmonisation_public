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
Here is group 190.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3000963 | Hemoglobin [Mass/volume] in Blood | LOINC | TRUE | g/L | 1.000 | 404,041,080 |
| 3002173 | Hemoglobin [Mass/volume] in Arterial blood | LOINC | TRUE | g/L | 1.000 | 10,283,980 |
| 3007164 | IgA [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 1.000 | 4,188,400 |
| 3005322 | IgE [Units/volume] in Serum or Plasma | LOINC | TRUE | [iU]/L | 1.000 | 6,386,470 |
| 3005719 | IgG [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 1.000 | 2,866,830 |
| 3028026 | IgM [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 1.000 | 2,325,670 |
| 3024889 | Methemoglobin/Hemoglobin.total in Venous blood | LOINC | TRUE | % | 1.000 | 331,590 |
| 3007461 | Platelets [#/volume] in Blood | LOINC | TRUE | 10*9/L | 1.000 | 67,064,170 |
| 3025547 | Thyroglobulin Ab [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 1,417,220 |
| 40759656 | Thyroglobulin Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | 10*3.[iU]/L | 0.954 | 85,080 |
| 40759754 | Thyroglobulin IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.948 | 7,580 |
| 42529219 | IgE [Units/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | [iU]/L | 0.944 | 158,440 |
| 42529565 | Thyroglobulin IgG Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.943 | 2,700 |
| 3017626 | IgA.secretory [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.936 | 0 |
| 3007930 | Methemoglobin/Hemoglobin.total in Blood | LOINC | TRUE | % | 0.928 | 785,300 |
| 46234776 | IgM [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.927 | 0 |
| 3006297 | Platelets [#/volume] in Plasma | LOINC | TRUE | 10*9/L | 0.925 | 55,200 |
| 44816758 | IgM.kappa [Mass/volume] in Serum or Plasma | LOINC | TRUE | g/L | 0.923 | 1,930 |
| 46234772 | IgA [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.922 | 0 |
| 3021200 | Thyroglobulin Ab [Units/volume] in Serum by Radioimmunoassay (RIA) | LOINC | TRUE | 10*3.[iU]/L | 0.921 | 234,560 |
| 44816756 | IgA.kappa [Mass/volume] in Serum or Plasma | LOINC | TRUE | g/L | 0.918 | 2,270 |
| 3006219 | Thyroglobulin IgM Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.914 | 0 |
| 3046340 | Immune complex IgE [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[arb'U]/L | 0.911 | 28,190 |
| 3031282 | Methemoglobin/Hemoglobin.total in Mixed venous blood | LOINC | TRUE | % | 0.908 | 2,840 |
| 1616557 | Methemoglobin/Hemoglobin.total in Central venous blood | LOINC | TRUE | % | 0.908 | 0 |
| 3006217 | Methemoglobin/Hemoglobin.total in Arterial blood | LOINC | TRUE | % | 0.908 | 4,375,210 |
| 46235426 | IgG [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.903 | 0 |
| 44816757 | IgA.lambda [Mass/volume] in Serum or Plasma | LOINC | TRUE | g/L | 0.901 | 2,270 |
| 44816759 | IgM.lambda [Mass/volume] in Serum or Plasma | LOINC | TRUE | g/L | 0.900 | 1,940 |
| 3035973 | Thyroperoxidase IgG Ab [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[arb'U]/L | 0.900 | 17,990 |
| 3013765 | Hay IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.897 | 0 |
| 21490721 | Hemoglobin [Moles/volume] in Arterial blood | LOINC | TRUE | mmol/L | 0.896 | 0 |
| 645702 | IgE [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.895 | 0 |
| 3024218 | Fig IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.894 | 0 |
| 46234773 | IgE [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | ug/L | 0.892 | 0 |
| 42869634 | Methemoglobin/Hemoglobin.total [Pure mass fraction] in Venous blood | LOINC | TRUE | % | 0.892 | 0 |
| 3025543 | Methemoglobin/Hemoglobin.total in Capillary blood | LOINC | TRUE | % | 0.891 | 4,740 |
| 43054992 | Methemoglobin/Hemoglobin.total in Venous cord blood | LOINC | TRUE | % | 0.891 | 0 |
| 3016604 | IgE [Mass/volume] in Serum | LOINC | TRUE | ug/L | 0.891 | 334,980 |
| 3006239 | Hemoglobin [Mass/volume] in Arterial blood by Oximetry | LOINC | TRUE | g/L | 0.890 | 934,310 |
| 3045741 | Immune complex IgA [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.890 | 0 |
| 3043688 | Hemoglobin [Mass/volume] in Body fluid | LOINC | TRUE | g/L | 0.888 | 10,571,510 |
| 1091526 | Gamma globulin [Mass/volume] in Serum or Plasma | LOINC | TRUE | g/L | 0.888 | 0 |
| 3027484 | Hemoglobin [Mass/volume] in Blood by calculation | LOINC | TRUE | g/L | 0.887 | 8,657,930 |
| 3025412 | Methemoglobin/Hemoglobin.total in Red Blood Cells | LOINC | TRUE | % | 0.887 | 0 |
| 44816755 | IgG.lambda [Mass/volume] in Serum or Plasma | LOINC | TRUE | g/L | 0.886 | 2,280 |
| 3024929 | Platelets [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 0.886 | 220,887,590 |
| 648243 | Thyroglobulin Ab [Measurement] in Serum | LOINC | FALSE |  | 0.885 | 0 |
| 3001151 | Sole IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.883 | 2,350 |
| 646158 | Fig IgE Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.882 | 0 |
| 3016735 | Thyrotropin Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.881 | 2,990 |
| 3047712 | IgA [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.881 | 9,720 |
| 40759510 | Sole IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.880 | 0 |
| 40766091 | Thyroglobulin Ab [Units/volume] in Body fluid by Immunoassay | LOINC | TRUE | 10*3.[iU]/L | 0.879 | 0 |
| 3010834 | Platelets [#/volume] in Blood by Manual count | LOINC | TRUE | 10*9/L | 0.874 | 296,530 |
| 44816754 | IgG.kappa [Mass/volume] in Serum or Plasma | LOINC | TRUE | g/L | 0.873 | 2,450 |
| 3025467 | IgA.secretory [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[arb'U]/L | 0.872 | 0 |
| 40759365 | Dates IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.872 | 0 |
| 645703 | Hemoglobin [Measurement] in Arterial blood | LOINC | FALSE |  | 0.871 | 0 |
| 3024139 | IgG subclass 3 [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.869 | 119,340 |
| 3021479 | IgA [Mass/volume] in Body fluid | LOINC | TRUE | mg/L | 0.869 | 14,020 |
| 40759242 | IgA [Mass/volume] in Urine | LOINC | TRUE | mg/L | 0.867 | 0 |
| 3024980 | IgG subclass 4 [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.865 | 133,420 |
| 37208788 | IgM (immunoglobulin M) mass concentration in serum | SNOMED | TRUE |  | 0.865 | 0 |
| 3045714 | Immune complex.IgM [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.864 | 0 |
| 3031586 | Platelets [#/volume] in Blood by Estimate | LOINC | TRUE | 10*9/L | 0.863 | 9,187,420 |
| 3016475 | IgM [Mass/volume] in Body fluid | LOINC | TRUE | mg/L | 0.862 | 149,740 |
| 40758903 | Hemoglobin [Mass/volume] in Blood by Oximetry | LOINC | TRUE | g/L | 0.861 | 18,540 |
| 3024516 | IgM.monoclonal [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.860 | 0 |
| 3022493 | Free Hemoglobin [Mass/volume] in Plasma | LOINC | TRUE | mg/L | 0.859 | 126,150 |
| 3006184 | Hemoglobin [Mass/volume] in Capillary blood | LOINC | TRUE | g/L | 0.858 | 545,330 |
| 3038248 | Deoxyhemoglobin [Mass/volume] in Blood | LOINC | TRUE | g/L | 0.858 | 100,680 |
| 3028192 | IgG subclass 2 [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.857 | 119,360 |
| 40759046 | IgM [Mass/volume] in Serum by Electrophoresis | LOINC | TRUE | mg/L | 0.857 | 0 |
| 3027135 | IgG subclass 1 [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.857 | 120,460 |
| 3015390 | IgG [Mass/volume] in Body fluid | LOINC | TRUE | mg/L | 0.855 | 10,800 |
| 40759531 | Vanilla IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.854 | 0 |
| 3047387 | IgG [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.854 | 485,610 |
| 3027901 | Hemoglobin [Mass/volume] in Arterial cord blood | LOINC | TRUE | g/L | 0.852 | 0 |
| 42869635 | Methemoglobin/Hemoglobin.total [Pure mass fraction] in Mixed venous blood | LOINC | TRUE | % | 0.852 | 0 |
| 3004119 | Hemoglobin [Mass/volume] in Venous blood | LOINC | TRUE | g/L | 0.852 | 622,250 |
| 3029080 | Hemoglobin [Entitic mass] in Reticulocytes | LOINC | TRUE | pg | 0.849 | 265,960 |
| 40762351 | Hemoglobin [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.846 | 4,612,970 |
| 3018810 | IgG.monoclonal [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.846 | 0 |
| 3045431 | Immune complex.IgG [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.845 | 0 |
| 40759459 | Orange IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.844 | 0 |
| 3016682 | Platelets [#/volume] in Plasma by Automated count | LOINC | TRUE | 10*9/L | 0.840 | 368,958,620 |
| 1616298 | Platelets [#/volume] in Blood by Automated count.optical | LOINC | TRUE | 10*9/L | 0.840 | 0 |
| 646144 | Platelets [Measurement] in Blood | LOINC | FALSE |  | 0.826 | 0 |
| 3039827 | Platelets [#/volume] in Body fluid by Automated count | LOINC | TRUE | 10*9/L | 0.826 | 11,552,610 |
| 3034639 | Hemoglobin A1c [Mass/volume] in Blood | LOINC | TRUE | g/L | 0.826 | 212,050 |
| 3051319 | Platelets [#/volume] in Cord blood | LOINC | TRUE | 10*9/L | 0.823 | 0 |
| 3029461 | Hemoglobin [Mass/volume] in Arterial cord blood by calculation | LOINC | TRUE | g/L | 0.818 | 5,240 |
| 3051365 | Ferritin [Entitic mass] in Red Blood Cells | LOINC | TRUE | 1 | 0.785 | 0 |
| 648732 | Reticulocyte - RBC Hemoglobin [Entitic mass difference] in Blood | LOINC | FALSE |  | 0.770 | 0 |
| 42869630 | Hemoglobin A1c/Hemoglobin.total [Pure mass fraction] in Blood | LOINC | TRUE |  | 0.759 | 0 |
| 3003338 | MCHC [Entitic Mass/volume] in Red Blood Cells | LOINC | TRUE | g/L | 0.759 | 412,003,450 |
| 42869451 | Hemoglobin [Entitic mass] in Reticulocytes by Automated count | LOINC | TRUE | pg | 0.756 | 182,920 |
| 46235168 | Fasting glucose [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.746 | 0 |
| 3020491 | Glucose [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.745 | 3,902,940 |
| 3039720 | Glucose mean value [Moles/volume] in Blood Estimated from glycated hemoglobin | LOINC | TRUE | mmol/L | 0.734 | 1,185,430 |
| 3004410 | Hemoglobin A1c/Hemoglobin.total in Blood | LOINC | TRUE | % | 0.718 | 107,300,520 |
| 36303940 | Free Hemoglobin [Mass/volume] in Body fluid | LOINC | TRUE | mg/L | 0.714 | 0 |
| 43533918 | Hemoglobin [Entitic substance] in Reticulocytes by Automated count | LOINC | TRUE | fmol | 0.711 | 81,850 |
| 3014354 | Hemoglobin A2 [Moles/volume] in Blood by Chromatography column | LOINC | TRUE | mmol/L | 0.704 | 5,080 |
| 46236950 | Fasting glucose [Moles/volume] in Serum, Plasma or Blood | LOINC | TRUE | mmol/L | 0.684 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5396 | -tyreoglobuliiniva |  |  | 76 | 54 | 84% | name | 100 |  |  | N[76] |  |  |  | Thyroglobulin Ab [Units/volume] in Serum or Plasma |
| 5397 | ab-hemoglobiini | g/l | g/l | 13076 | 3504 | 100% | name+unit+values | 0 | [88, 95, 102, 108, 114, 121, 127, 134, 144] | AF[117,155] AM[134,167] | N[1306];A[4113];L[2575];H[77] |  | Arterial blood |  | Hemoglobin [Mass/volume] in Arterial blood |
| 5398 | b-hemoglobiini | g/l | g/l | 298093 | 74632 | 100% | name+unit+values | 0 | [103, 114, 122, 128, 132, 137, 141, 146, 153] | AF[117,155] AM[134,167] MF[116.5,154.16] MM[131.8,165.29] | N[89287];A[82782];L[18249];LL[31];H[2278] |  | Blood |  | Hemoglobin [Mass/volume] in Blood |
| 5399 | b-hemoglobiini |  |  | 829 | 693 | 0% | name | 100 |  | AF[117,155] AM[134,167] | N[100];A[16] |  | Blood |  | Hemoglobin [Mass/volume] in Blood |
| 5400 | b-hemoglobiini-a1c | mmol/mol | mmol/mol | 112723 | 69273 | 100% | name+unit+values | 0 | [33, 35, 37, 38, 39, 41, 44, 48, 57] | AF[20,42] AM[20,42] MF[20,42] MM[20,42] | N[44084];A[24562];H[14561] |  | Blood |  | Hemoglobin A1c [Moles/mole] in Blood |
| 5401 | b-hemoglobiini-a1c |  |  | 473 | 369 | 0% | name | 90.7 |  | AF[20,42] AM[20,42] | N[34];A[14];H[6] |  | Blood |  | Hemoglobin A1c [Moles/mole] in Blood |
| 5402 | b-hemoglobiinipvk:nosana | g/l | g/l | 336 | 236 | 100% | name+unit+values | 0 | [128, 132, 135, 137, 139, 143, 145, 149, 155] | AF[117,155] AM[134,167] | N[325];A[11] |  | Blood |  | Hemoglobin [Mass/volume] in Blood |
| 5403 | b-trombosyytit-pvk:nosana | e9/l | e9/l | 337 | 236 | 100% | name+unit+values | 0 | [200, 224, 241, 254, 265, 283, 298, 322, 343] | AF[150,360] AM[150,360] | N[315];A[22] |  | Blood |  | Platelets [#/volume] in Blood |
| 5404 | e-hemoglobiini(massa) | pg | pg | 115376 | 16506 | 100% | name+unit+values | 0 | [28, 29, 30, 30, 31, 31, 31, 32, 33] | AF[27,33] AM[27,33] MF[27,33] | N[4064];A[17259] |  | Erythrocyte |  | Hemoglobin [Entitic mass] in Red Blood Cells |
| 5405 | e-hemoglobiini(massa) |  |  | 49 | 44 | 0% | name | 100 |  |  |  |  | Erythrocyte |  | Hemoglobin [Entitic mass] in Red Blood Cells |
| 5406 | e-hemoglobiini,keskimassa | pg | pg | 108774 | 45272 | 100% | name+unit+values | 0 | [28, 29, 29, 30, 30, 31, 31, 32, 33] | AF[27,33] AM[27,33] MF[25.82,32.71] MM[25.53,33.6] | N[98106];A[3635];L[3433];H[3303] |  | Erythrocyte |  | Hemoglobin [Entitic mass] in Red Blood Cells |
| 5407 | e-hemoglobiini,keskimassa |  |  | 294 | 259 | 0% | name | 100 |  | AF[27,33] AM[27,33] | N[119] |  | Erythrocyte |  | Hemoglobin [Entitic mass] in Red Blood Cells |
| 5408 | e-hemoglobiinikeskimassa | pg | pg | 173 | 142 | 100% | name+unit+values | 2.89 | [28, 29, 29, 30, 30, 30, 31, 31, 32] | AF[27,33] |  |  | Erythrocyte |  | Hemoglobin [Entitic mass] in Red Blood Cells |
| 5409 | hemoglobiini(b-hb) | g/l | g/l | 61 | 53 | 100% | name+unit | 0 |  | AF[117,155] AM[134,167] |  |  |  |  | Hemoglobin [Mass/volume] in Blood |
| 5410 | hemoglobiini,keskimassa | pg | pg | 1360 | 1054 | 100% | name+unit+values | 0 | [28, 29, 30, 30, 30, 31, 31, 32, 32] | AF[27,33] | N[1278];A[82] |  |  |  | Hemoglobin [Entitic mass] in Red Blood Cells |
| 5411 | immunoglobuliinia | g/l | g/l | 358 | 354 | 98% | name+unit+values | 0 | [1.08, 1.36, 1.67, 1.87, 2.16, 2.4, 2.83, 3.26, 3.98] | AF[0.52,4.02] AM[0.88,4.84] | N[331] |  |  |  | IgA [Mass/volume] in Serum or Plasma |
| 5412 | immunoglobuliinia |  |  | 6 | 6 | 2% | name | 100 |  |  |  |  |  |  | IgA [Mass/volume] in Serum or Plasma |
| 5413 | immunoglobuliinie | u/ml | u/ml | 18 | 14 | 100% | name+unit | 0 |  |  |  |  |  |  | IgE [Units/volume] in Serum or Plasma |
| 5414 | immunoglobuliinig | g/l | g/l | 244 | 211 | 97% | name+unit+values | 0 | [6.42, 7.93, 8.71, 9.44, 10.3, 11.1, 11.96, 13.1, 15.76] | AF[6.77,15] AM[6.77,15] | N[52];L[7];H[9] |  |  |  | IgG [Mass/volume] in Serum or Plasma |
| 5415 | immunoglobuliinig |  |  | 7 | 7 | 3% | name | 100 |  |  |  |  |  |  | IgG [Mass/volume] in Serum or Plasma |
| 5416 | immunoglobuliinig1 | g/l | g/l | 51 | 41 | 100% | name+unit | 0 |  |  | A[12] |  |  |  | IgG1 [Mass/volume] in Serum or Plasma |
| 5417 | immunoglobuliinig2 | g/l | g/l | 52 | 41 | 100% | name+unit | 0 |  |  | A[18] |  |  |  | IgG2 [Mass/volume] in Serum or Plasma |
| 5418 | immunoglobuliinig3 | g/l | g/l | 52 | 41 | 100% | name+unit | 0 |  |  |  |  |  |  | IgG3 [Mass/volume] in Serum or Plasma |
| 5419 | immunoglobuliinig4 | g/l | g/l | 51 | 40 | 100% | name+unit | 0 |  |  | A[8] |  |  |  | IgG4 [Mass/volume] in Serum or Plasma |
| 5420 | keliakia,immunoglobuliinia | g/l | g/l | 8 | 8 | 100% | name+unit | 0 |  |  | N[8] |  |  |  | IgA [Mass/volume] in Serum or Plasma |
| 5421 | s-immunoglobuliinia | g/l | g/l | 454 | 444 | 100% | name+unit+values | 0 | [1.14, 1.36, 1.6, 1.79, 1.96, 2.19, 2.42, 2.7, 3.33] | AF[0.53,4.01] AM[0.86,4.75] | N[414];A[16] |  | Serum |  | IgA [Mass/volume] in Serum or Plasma |
| 5422 | s-immunoglobuliinia(paketti) | g/l | g/l | 8 | 7 | 100% | name+unit | 0 |  |  | N[8] |  | Serum |  | IgA [Mass/volume] in Serum or Plasma |
| 5423 | s-immunoglobuliinie | u/ml | u/ml | 504 | 463 | 94% | name+unit+values | 0 | [7, 13.1, 20, 29, 41, 60, 102, 198, 429] | AF[0,104.8] AM[0,101.67] | N[133];A[123];H[17] |  | Serum |  | IgE [Units/volume] in Serum or Plasma |
| 5424 | s-immunoglobuliinie |  |  | 34 | 33 | 6% | name | 44.12 |  | AF[0,109.38] | N[21];A[6] |  | Serum |  | IgE [Units/volume] in Serum or Plasma |
| 5425 | s-immunoglobuliinig | g/l | g/l | 44 | 44 | 100% | name+unit | 0 |  | AF[6.79,15.12] | N[8];A[7] |  | Serum |  | IgG [Mass/volume] in Serum or Plasma |
| 5426 | s-immunoglobuliinig,alaluokka1 | g/l | g/l | 255 | 196 | 100% | name+unit+values | 0 | [4.02, 4.6, 5.4, 5.98, 6.5, 7.14, 7.6, 8.64, 10.1] |  | A[70] |  | Serum |  | IgG1 [Mass/volume] in Serum or Plasma |
| 5427 | s-immunoglobuliinig,alaluokka2 | g/l | g/l | 253 | 194 | 100% | name+unit+values | 0 | [1.46, 1.86, 2.2, 2.5, 2.74, 2.99, 3.48, 4.21, 5.17] |  | A[43] |  | Serum |  | IgG2 [Mass/volume] in Serum or Plasma |
| 5428 | s-immunoglobuliinig,alaluokka3 | g/l | g/l | 252 | 195 | 100% | name+unit+values | 0 | [0.16, 0.19, 0.23, 0.27, 0.33, 0.38, 0.46, 0.57, 0.79] |  | A[40] |  | Serum |  | IgG3 [Mass/volume] in Serum or Plasma |
| 5429 | s-immunoglobuliinig,alaluokka4 | g/l | g/l | 380 | 301 | 98% | name+unit+values | 0 | [0.1, 0.216, 0.34, 0.46, 0.61, 0.79, 1.1, 1.73, 2.71] |  | A[98] |  | Serum |  | IgG4 [Mass/volume] in Serum or Plasma |
| 5430 | s-immunoglobuliinig,alaluokka4 |  |  | 6 | 6 | 2% | name | 100 |  |  |  |  | Serum |  | IgG4 [Mass/volume] in Serum or Plasma |
| 5431 | s-immunoglobuliinim | g/l | g/l | 31 | 31 | 100% | name+unit | 0 |  |  | A[10] |  | Serum |  | IgM [Mass/volume] in Serum or Plasma |
| 5432 | tyreoglobuliiniva |  |  | 9 | 6 | 100% | name | 100 |  |  |  |  |  |  | Thyroglobulin Ab [Units/volume] in Serum or Plasma |
| 5433 | vb-methemoglobiini | % | % | 17874 | 6409 | 99% | name+unit+values | 0.01 | [0.3, 0.4, 0.5, 0.6, 0.6, 0.7, 0.8, 0.9, 1] | AF[0,1] AM[0,1] MF[0,1] MM[0,1] | N[9942];A[877] |  | Venous blood |  | Methemoglobin/Hemoglobin.total in Venous blood |

