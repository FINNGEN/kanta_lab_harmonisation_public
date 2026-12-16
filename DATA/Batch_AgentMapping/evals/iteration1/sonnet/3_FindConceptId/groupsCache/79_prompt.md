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
Here is group 79.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3002173 | Hemoglobin [Mass/volume] in Arterial blood | LOINC | TRUE | g/L | 1.000 | 10,283,980 |
| 3000963 | Hemoglobin [Mass/volume] in Blood | LOINC | TRUE | g/L | 1.000 | 404,041,080 |
| 3006184 | Hemoglobin [Mass/volume] in Capillary blood | LOINC | TRUE | g/L | 1.000 | 545,330 |
| 3004119 | Hemoglobin [Mass/volume] in Venous blood | LOINC | TRUE | g/L | 1.000 | 622,250 |
| 3018738 | Hemoglobin F/Hemoglobin.total in Blood | LOINC | TRUE | % | 1.000 | 990,390 |
| 3012544 | pH of Venous blood | LOINC | TRUE | [pH] | 1.000 | 1,537,530 |
| 3000285 | Sodium [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 1.000 | 15,852,820 |
| 3020277 | Hemoglobin F1/Hemoglobin.total in Blood | LOINC | TRUE | % | 0.969 | 0 |
| 3010517 | Carboxyhemoglobin/Hemoglobin.total in Venous blood | LOINC | TRUE | % | 0.938 | 328,480 |
| 3019550 | Sodium [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.935 | 410,617,930 |
| 3024889 | Methemoglobin/Hemoglobin.total in Venous blood | LOINC | TRUE | % | 0.931 | 331,590 |
| 3006217 | Methemoglobin/Hemoglobin.total in Arterial blood | LOINC | TRUE | % | 0.926 | 4,375,210 |
| 3028653 | Carboxyhemoglobin/Hemoglobin.total in Arterial blood | LOINC | TRUE | % | 0.925 | 4,826,990 |
| 3029071 | Hemoglobin F/Hemoglobin.total in Blood by HPLC | LOINC | TRUE | % | 0.923 | 18,170 |
| 42869619 | Hemoglobin F/Hemoglobin.total [Pure mass fraction] in Blood by HPLC | LOINC | TRUE |  | 0.923 | 0 |
| 42869639 | Carboxyhemoglobin/Hemoglobin.total [Pure mass fraction] in Venous blood | LOINC | TRUE |  | 0.922 | 0 |
| 42869644 | Carboxyhemoglobin/Hemoglobin.total [Pure mass fraction] in Arterial blood | LOINC | TRUE |  | 0.921 | 0 |
| 46235784 | Sodium [Moles/volume] in Serum, Plasma or Blood | LOINC | TRUE | mmol/L | 0.920 | 35,200 |
| 3024867 | Hemoglobin F/Hemoglobin.total in Blood from Newborn | LOINC | TRUE | % | 0.919 | 0 |
| 42869634 | Methemoglobin/Hemoglobin.total [Pure mass fraction] in Venous blood | LOINC | TRUE | % | 0.918 | 0 |
| 3043706 | Sodium [Moles/volume] in Arterial blood | LOINC | TRUE | mmol/L | 0.914 | 2,453,870 |
| 42869637 | Methemoglobin/Hemoglobin.total [Pure mass fraction] in Arterial blood | LOINC | TRUE | % | 0.913 | 0 |
| 3023081 | Carboxyhemoglobin/Hemoglobin.total in Blood | LOINC | TRUE | % | 0.913 | 1,158,940 |
| 3041473 | Sodium [Moles/volume] in Venous blood | LOINC | TRUE | mmol/L | 0.911 | 118,510 |
| 3007930 | Methemoglobin/Hemoglobin.total in Blood | LOINC | TRUE | % | 0.909 | 785,300 |
| 42869620 | Hemoglobin F/Hemoglobin.total [Pure mass fraction] in Blood by Electrophoresis | LOINC | TRUE |  | 0.905 | 0 |
| 1616317 | Hemoglobin [Mass/volume] in Capillary blood by Oximetry | LOINC | TRUE | g/L | 0.903 | 0 |
| 1091321 | Hemoglobin [Mass/volume] in Venous blood by calculation | LOINC | TRUE | g/L | 0.903 | 0 |
| 3045405 | Hemoglobin F/Hemoglobin.total in Blood by Electrophoresis | LOINC | TRUE | % | 0.902 | 108,140 |
| 42869638 | Methemoglobin/Hemoglobin.total [Pure mass fraction] in Blood | LOINC | TRUE | % | 0.902 | 0 |
| 42869645 | Carboxyhemoglobin/Hemoglobin.total [Pure mass fraction] in Blood | LOINC | TRUE |  | 0.901 | 0 |
| 1002216 | Hemoglobin [Moles/volume] in Venous blood | LOINC | TRUE | mmol/L | 0.899 | 0 |
| 21490721 | Hemoglobin [Moles/volume] in Arterial blood | LOINC | TRUE | mmol/L | 0.896 | 0 |
| 3038702 | Sodium [Moles/volume] in Capillary blood | LOINC | TRUE | mmol/L | 0.895 | 544,340 |
| 3022810 | Sodium [Moles/volume] in Body fluid | LOINC | TRUE | mmol/L | 0.893 | 1,226,520 |
| 3006239 | Hemoglobin [Mass/volume] in Arterial blood by Oximetry | LOINC | TRUE | g/L | 0.890 | 934,310 |
| 46235392 | Hemoglobin [Mass/volume] in Venous blood by Oximetry | LOINC | TRUE | g/L | 0.889 | 97,550 |
| 3005147 | Methemoglobin [Mass/volume] in Blood | LOINC | TRUE | g/L | 0.888 | 34,820 |
| 3043688 | Hemoglobin [Mass/volume] in Body fluid | LOINC | TRUE | g/L | 0.888 | 10,571,510 |
| 1616438 | pH of Central venous blood | LOINC | TRUE | [pH] | 0.888 | 0 |
| 3027484 | Hemoglobin [Mass/volume] in Blood by calculation | LOINC | TRUE | g/L | 0.887 | 8,657,930 |
| 3018663 | Hemoglobin F/Hemoglobin.total in Amniotic fluid | LOINC | TRUE | % | 0.884 | 0 |
| 3007339 | Hemoglobin H/Hemoglobin.total in Blood | LOINC | TRUE | % | 0.883 | 0 |
| 3012388 | pH of Mixed venous blood | LOINC | TRUE | [pH] | 0.883 | 409,190 |
| 42869635 | Methemoglobin/Hemoglobin.total [Pure mass fraction] in Mixed venous blood | LOINC | TRUE | % | 0.882 | 0 |
| 3002032 | Base excess in Venous blood by calculation | LOINC | TRUE | mmol/L | 0.882 | 1,178,870 |
| 3007302 | Hemoglobin [Mass/volume] in Mixed venous blood | LOINC | TRUE | g/L | 0.881 | 156,950 |
| 42869640 | Carboxyhemoglobin/Hemoglobin.total [Pure mass fraction] in Mixed venous blood | LOINC | TRUE |  | 0.881 | 0 |
| 3020428 | Hemoglobin A/Hemoglobin.total in Blood | LOINC | TRUE | % | 0.879 | 765,260 |
| 3011550 | Carboxyhemoglobin [Mass/volume] in Blood | LOINC | TRUE | g/L | 0.879 | 260,670 |
| 42869636 | Methemoglobin/Hemoglobin.total [Pure mass fraction] in Capillary blood | LOINC | TRUE | % | 0.876 | 0 |
| 36305056 | Carboxyhemoglobin/Hemoglobin.total in Arterial blood by Pulse oximetry | LOINC | TRUE |  | 0.873 | 0 |
| 42869643 | Carboxyhemoglobin/Hemoglobin.total [Pure mass fraction] in Capillary blood | LOINC | TRUE |  | 0.872 | 0 |
| 645703 | Hemoglobin [Measurement] in Arterial blood | LOINC | FALSE |  | 0.871 | 0 |
| 3034030 | Carboxyhemoglobin/Hemoglobin.total in Mixed venous blood | LOINC | TRUE | % | 0.870 | 11,410 |
| 1616670 | Carboxyhemoglobin/Hemoglobin.total in Central venous blood | LOINC | TRUE | % | 0.869 | 0 |
| 42869642 | Carboxyhemoglobin/Hemoglobin.total [Pure mass fraction] in Arterial cord blood | LOINC | TRUE |  | 0.869 | 0 |
| 3027215 | Base excess standard in Venous blood by calculation | LOINC | TRUE | mmol/L | 0.869 | 24,690 |
| 649284 | Hemoglobin [Measurement] in Venous blood | LOINC | FALSE |  | 0.868 | 0 |
| 3040832 | Hemoglobin G/Hemoglobin.total in Blood | LOINC | TRUE | % | 0.867 | 0 |
| 3031282 | Methemoglobin/Hemoglobin.total in Mixed venous blood | LOINC | TRUE | % | 0.867 | 2,840 |
| 42869618 | Hemoglobin F/Hemoglobin.total [Pure mass fraction] in Blood by Kleihauer-Betke method | LOINC | TRUE |  | 0.866 | 0 |
| 3025412 | Methemoglobin/Hemoglobin.total in Red Blood Cells | LOINC | TRUE | % | 0.865 | 0 |
| 43055557 | Base excess.100% oxygenated [Moles/volume] standard in Venous blood by calculation | LOINC | TRUE | mmol/L | 0.864 | 0 |
| 3039784 | Hemoglobin F [Mass/volume] in Blood | LOINC | TRUE | g/L | 0.864 | 0 |
| 40758903 | Hemoglobin [Mass/volume] in Blood by Oximetry | LOINC | TRUE | g/L | 0.861 | 18,540 |
| 3022493 | Free Hemoglobin [Mass/volume] in Plasma | LOINC | TRUE | mg/L | 0.859 | 126,150 |
| 3038248 | Deoxyhemoglobin [Mass/volume] in Blood | LOINC | TRUE | g/L | 0.858 | 100,680 |
| 1616557 | Methemoglobin/Hemoglobin.total in Central venous blood | LOINC | TRUE | % | 0.855 | 0 |
| 42869631 | Hemoglobin A/Hemoglobin.total [Pure mass fraction] in Blood | LOINC | TRUE |  | 0.854 | 0 |
| 3001838 | Sodium [Moles/volume] in Red Blood Cells | LOINC | TRUE | mmol/L | 0.853 | 32,160 |
| 3004559 | Base deficit in Venous blood | LOINC | TRUE | mmol/L | 0.853 | 232,970 |
| 3027901 | Hemoglobin [Mass/volume] in Arterial cord blood | LOINC | TRUE | g/L | 0.852 | 0 |
| 3026820 | Hemoglobin [Mass/volume] in Venous cord blood | LOINC | TRUE | g/L | 0.852 | 0 |
| 40766251 | Carboxyhemoglobin/Hemoglobin.total in Venous cord blood | LOINC | TRUE | % | 0.852 | 0 |
| 3024317 | Carboxyhemoglobin/Hemoglobin.total in Capillary blood | LOINC | TRUE | % | 0.851 | 4,530 |
| 3003181 | Sodium [Moles/volume] in Urine | LOINC | TRUE | mmol/L | 0.851 | 2,477,530 |
| 42869641 | Carboxyhemoglobin/Hemoglobin.total [Pure mass fraction] in Venous cord blood | LOINC | TRUE |  | 0.850 | 0 |
| 1616406 | Base excess standard in Central venous blood by calculation | LOINC | TRUE | mmol/L | 0.848 | 0 |
| 40762351 | Hemoglobin [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.846 | 4,612,970 |
| 1092449 | Base excess in Venous cord blood | LOINC | TRUE | mmol/L | 0.844 | 0 |
| 3026681 | Sodium [Moles/volume] in Specimen | LOINC | TRUE | mmol/L | 0.843 | 34,440 |
| 3022670 | pH of Venous cord blood | LOINC | TRUE | [pH] | 0.841 | 114,270 |
| 42869627 | Hemoglobin A2/Hemoglobin.total [Pure mass fraction] in Blood | LOINC | TRUE |  | 0.832 | 0 |
| 3025543 | Methemoglobin/Hemoglobin.total in Capillary blood | LOINC | TRUE | % | 0.832 | 4,740 |
| 1616922 | Base excess in Central venous blood by calculation | LOINC | TRUE | mmol/L | 0.825 | 0 |
| 3029461 | Hemoglobin [Mass/volume] in Arterial cord blood by calculation | LOINC | TRUE | g/L | 0.818 | 5,240 |
| 3023001 | Base excess in Mixed venous blood by calculation | LOINC | TRUE | mmol/L | 0.814 | 275,340 |
| 44806428 | pH of umbilical cord venous blood | SNOMED | TRUE |  | 0.811 | 0 |
| 3007435 | Base excess in Venous cord blood by calculation | LOINC | TRUE | mmol/L | 0.811 | 114,250 |
| 3010421 | pH of Blood | LOINC | TRUE | [pH] | 0.806 | 3,403,090 |
| 3041041 | Hemoglobin [Mass/volume] in Cord blood | LOINC | TRUE | g/L | 0.802 | 2,080 |
| 3053000 | Hemoglobin pattern [Interpretation] in Blood by Electrophoresis | LOINC | TRUE |  | 0.793 | 11,110 |
| 3019977 | pH of Arterial blood | LOINC | TRUE | [pH] | 0.791 | 28,990,570 |
| 3001257 | Free Hemoglobin [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.790 | 1,036,190 |
| 3009343 | pH of Capillary blood | LOINC | TRUE | [pH] | 0.786 | 682,320 |
| 40757420 | Hemoglobin [Mass/volume] in Blood from Blood product unit | LOINC | TRUE | g/L | 0.784 | 0 |
| 21491353 | Hemoglobin pattern [Interpretation] in Blood by Capillary electrophoresis (CE) | LOINC | TRUE |  | 0.775 | 13,530 |
| 3049862 | Hemoglobin pattern [Interpretation] in Blood by HPLC | LOINC | TRUE |  | 0.772 | 5,330 |
| 3030512 | Hemoglobin pattern [Interpretation] in Blood by Electrophoresis acid (pH 6.0) | LOINC | TRUE |  | 0.758 | 0 |
| 606776 | Finding of venous blood pH | SNOMED | TRUE |  | 0.756 | 0 |
| 37170258 | Haemoglobin H percent fraction in whole blood | SNOMED | TRUE |  | 0.753 | 0 |
| 3015697 | Hemoglobin pattern [Interpretation] in Blood | LOINC | TRUE |  | 0.749 | 385,130 |
| 3014646 | Fractional oxyhemoglobin in Blood | LOINC | TRUE | % | 0.746 | 1,297,090 |
| 3038999 | pH of Venous blood adjusted to patient's actual temperature | LOINC | TRUE | [pH] | 0.743 | 404,160 |
| 3014482 | Hemoglobin pattern [Interpretation] in Blood by Electrophoresis Narrative | LOINC | TRUE |  | 0.742 | 122,430 |
| 3049192 | Hemoglobin pattern [Interpretation] in Blood by Electrophesis citrate agar | LOINC | TRUE |  | 0.734 | 1,750 |
| 3032260 | Hemoglobin pattern [Interpretation] in Blood by HPLC Narrative | LOINC | TRUE |  | 0.726 | 8,860 |
| 42869633 | Hemoglobin A/Hemoglobin.total [Pure mass fraction] in Blood by Electrophoresis | LOINC | TRUE |  | 0.724 | 0 |
| 37170796 | Haemoglobin D percent fraction in whole blood | SNOMED | TRUE |  | 0.718 | 0 |
| 37171013 | Haemoglobin S percent fraction in whole blood | SNOMED | TRUE |  | 0.714 | 0 |
| 42869632 | Hemoglobin A/Hemoglobin.total [Pure mass fraction] in Blood by HPLC | LOINC | TRUE |  | 0.713 | 0 |
| 3006988 | Hemoglobin I [Presence] in Blood by Electrophoresis alkaline (pH 8.9) | LOINC | TRUE |  | 0.712 | 0 |
| 3053287 | Hemoglobin pattern [Interpretation] in Blood Narrative | LOINC | TRUE |  | 0.708 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2169 | ab-hb-co | % | % | 316133 | 29488 | 100% | name+unit+values | 0 | [0.4, 0.7, 0.9, 1, 1.1, 1.3, 1.5, 1.7, 2.1] | AF[0.4,2] AM[0.4,2] MF[0.4,2] MM[0.4,2] | N[222782];A[286];L[25804];H[17556] |  | Arterial blood |  | Carboxyhemoglobin/Hemoglobin.total [Volume Fraction] in Arterial blood |
| 2170 | ab-hb-co |  |  | 639 | 461 | 0% | name | 86.07 |  | AF[0.4,2] AM[0.4,2] | N[78];A[76] |  | Arterial blood |  | Carboxyhemoglobin/Hemoglobin.total [Volume Fraction] in Arterial blood |
| 2171 | ab-hb-met | % | % | 319219 | 29708 | 100% | name+unit+values | 0 | [0.1, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.1] | AF[0,2] AM[0,2] MF[0,2] MM[0,2] | N[261576];A[41];L[6542];H[1085] |  | Arterial blood |  | Methemoglobin/Hemoglobin.total [Volume Fraction] in Arterial blood |
| 2172 | ab-hb-met |  |  | 561 | 431 | 0% | name+values | 82.71 | [-1, -0.6, -0.3, -0.1, 0.1, 0.2, 0.3, 0.4, 0.9] | AF[0,1.61] AM[0,1.86] | N[41];A[26] |  | Arterial blood |  | Methemoglobin/Hemoglobin.total [Volume Fraction] in Arterial blood |
| 2173 | ab-hb-vt | g/l | g/l | 225 | 144 | 100% | name+unit+values | 0 | [112, 121, 131, 136, 140, 145, 151, 157, 167] |  | A[80] |  | Arterial blood |  | Hemoglobin [Mass/volume] in Arterial blood |
| 2174 | b-hb-co | % | % | 85107 | 17740 | 90% | name+unit+values | 0 | [0.9, 1.2, 1.4, 1.6, 1.7, 1.9, 2, 2.3, 2.6] | AF[0,2.82] AM[0,2.84] MF[,2.43] MM[,2.5] | N[3389];A[5208];H[117] | B -Hemoglobiini, hiilimonoksidi | Blood |  | Carboxyhemoglobin/Hemoglobin.total [Volume Fraction] in Blood |
| 2175 | b-hb-co |  |  | 9351 | 2377 | 10% | name+values | 97.66 | [-0.4, -0.2, -0.2, -0.1, 0, 1, 1, 1, 2] | AF[,2.95] AM[,2.96] MF[,2.95] MM[,2.92] | A[273] | B -Hemoglobiini, hiilimonoksidi | Blood |  | Carboxyhemoglobin/Hemoglobin.total [Volume Fraction] in Blood |
| 2176 | b-hb-co. | % | % | 1009 | 238 | 99% | name+unit+values | 0 | [1, 1.4, 1.6, 1.8, 1.9, 2.1, 2.3, 2.5, 2.9] |  | A[74] |  | Blood |  | Carboxyhemoglobin/Hemoglobin.total [Volume Fraction] in Blood |
| 2177 | b-hb-co. |  |  | 9 | 7 | 1% | name | 100 |  |  |  |  | Blood |  | Carboxyhemoglobin/Hemoglobin.total [Volume Fraction] in Blood |
| 2178 | b-hb-f | % | % | 645 | 135 | 53% | name+unit+values | 1.09 | [0, 0.8, 2, 5.5, 12.4, 22, 25, 27, 30] |  | N[206];A[88];H[322] | B -Hemoglobiini, fetaali | Blood |  | Hemoglobin F/Hemoglobin.total [Mass Fraction] in Blood |
| 2179 | b-hb-f |  |  | 575 | 271 | 47% | name | 100 |  |  | N[433] | B -Hemoglobiini, fetaali | Blood |  | Hemoglobin F/Hemoglobin.total in Blood |
| 2180 | b-hb-fr |  |  | 413 | 380 | 100% | name | 100 |  |  | N[82] | B -Hemoglobiini, fraktiot | Blood | Fractions | Hemoglobin fractions in Blood |
| 2181 | b-hb-ief |  |  | 298 | 287 | 97% | name | 100 |  |  | N[45] | B -Hemoglobiini, isoelektrinen fokusointi | Blood | Isoelectric focusing | Hemoglobin pattern in Blood by Isoelectric focusing |
| 2182 | b-hb-met | % | % | 83981 | 17246 | 90% | name+unit+values | 0 | [0.4, 0.6, 0.8, 0.9, 1, 1.1, 1.2, 1.3, 1.5] | AF[0,2.74] AM[,2.77] MF[,2.46] MM[,2.37] | N[3490];A[706];H[24] | B -Methemoglobiini | Blood |  | Methemoglobin/Hemoglobin.total [Volume Fraction] in Blood |
| 2183 | b-hb-met |  |  | 9025 | 2256 | 10% | name+values | 98.98 | [-0.9, -0.4, -0.3, -0.2, -0.1, -0.1, -0.1, 0.5, 0.8] | AF[,2.93] AM[,2.95] MM[,2.94] | A[22] | B -Methemoglobiini | Blood |  | Methemoglobin/Hemoglobin.total [Volume Fraction] in Blood |
| 2184 | b-hb-met. | % | % | 1016 | 242 | 99% | name+unit+values | 0 | [0.6, 0.8, 0.9, 1.1, 1.1, 1.2, 1.3, 1.4, 1.6] |  | A[111] |  | Blood |  | Methemoglobin/Hemoglobin.total [Volume Fraction] in Blood |
| 2185 | b-hb-met. |  |  | 10 | 8 | 1% | name | 100 |  |  |  |  | Blood |  | Methemoglobin/Hemoglobin.total [Volume Fraction] in Blood |
| 2186 | b-hb-p | g/l | g/l | 19 | 17 | 32% | name+unit | 0 |  |  | A[12] |  | Blood | Upright (standing) | Hemoglobin [Mass/volume] in Blood --upright |
| 2187 | b-hb-p |  |  | 40 | 34 | 68% | name | 2.5 |  |  |  |  | Blood | Upright (standing) | Hemoglobin [Mass/volume] in Blood --upright |
| 2188 | b-hb-poc | g/l | g/l | 26 | 17 | 20% | name+unit | 3.85 |  |  |  |  | Blood |  | Hemoglobin [Mass/volume] in Blood by Point of care |
| 2189 | b-hb-poc |  |  | 106 | 68 | 80% | name+values | 0.94 | [109, 115, 121, 126, 128, 131, 135, 137, 145] |  |  |  | Blood |  | Hemoglobin [Mass/volume] in Blood by Point of care |
| 2190 | b-hb-pt | g/l | g/l | 651 | 540 | 80% | name+unit+values | 0 | [100, 115, 122, 129, 134, 139, 144, 149, 155] | AF[117,155] AM[134,167] | N[274];A[228] |  | Blood |  | Hemoglobin [Mass/volume] in Blood |
| 2191 | b-hb-pt |  |  | 166 | 136 | 20% | name+values | 5.42 | [102, 109, 120, 127, 134, 138, 144, 152, 161] | AF[117,155] AM[134,167] | N[86];A[60] |  | Blood |  | Hemoglobin [Mass/volume] in Blood |
| 2192 | b-hb-th | g/l | g/l | 90 | 60 | 100% | name+unit+values | 0 | [108, 114, 120, 124, 127, 129, 133, 138, 144] | AF[117,153] | N[68] |  | Blood |  | Hemoglobin [Mass/volume] in Blood |
| 2193 | b-hb-vt | g/l | g/l | 6685 | 3535 | 100% | name+unit+values | 0 | [103, 113, 120, 126, 130, 135, 140, 146, 154] | AF[117,155.11] AM[134.04,167] | N[396];A[182];L[164];H[29] | B -Hemoglobiini, vieritutkimus | Blood |  | Hemoglobin [Mass/volume] in Blood by Point of care |
| 2194 | b-hb-vt |  |  | 7 | 7 | 0% | name | 100 |  |  |  | B -Hemoglobiini, vieritutkimus | Blood |  | Hemoglobin [Mass/volume] in Blood by Point of care |
| 2195 | b-hbpoc | g/l | g/l | 639 | 342 | 100% | name+unit+values | 0 | [98, 107, 113, 118, 123, 127, 132, 139, 147] |  |  |  | Blood |  | Hemoglobin [Mass/volume] in Blood by Point of care |
| 2196 | b-hbpvk | g/l | g/l | 79 | 43 | 100% | name+unit | 0 |  |  | A[35] |  | Blood |  | Hemoglobin [Mass/volume] in Blood |
| 2197 | b-na-pt | mmol/l | mmol/l | 514 | 415 | 82% | name+unit+values | 0 | [133, 135, 137, 138, 139, 140, 140, 141, 142] | AF[137,144] AM[137,144] | N[354];A[128] |  | Blood |  | Sodium [Moles/volume] in Blood |
| 2198 | cb-hb-hy | g/l | g/l | 1578 | 939 | 100% | name+unit+values | 0.19 | [99, 112, 119, 124, 129, 133, 138, 144, 153] |  | A[649] |  | Capillary blood |  | Hemoglobin [Mass/volume] in Capillary blood |
| 2199 | p-na-vt | mmol/l | mmol/l | 2863 | 1393 | 78% | name+unit+values | 0.03 | [134, 137, 138, 139, 140, 141, 142, 143, 144] | AF[137,144] AM[137,144] | N[130];A[698] |  | Plasma |  | Sodium [Moles/volume] in Plasma |
| 2200 | p-na-vt |  |  | 767 | 323 | 21% | name+values | 1.56 | [132, 135, 136, 138, 139, 140, 141, 142, 144] | AF[137,144] AM[137,144] | N[262];A[189] |  | Plasma |  | Sodium [Moles/volume] in Plasma |
| 2201 | vb-be-vt | mmol/l | mmol/l | 399 | 300 | 38% | name+unit+values | 0 | [-2, -1, 0, 0.6, 1.1, 1.8, 2.5, 3.5, 5] |  | N[30];A[67] |  | Venous blood |  | Base excess [Moles/volume] in Venous blood |
| 2202 | vb-hb-co | % | % | 66974 | 21473 | 99% | name+unit+values | 0 | [0.3, 0.6, 0.8, 0.9, 1.1, 1.2, 1.4, 1.7, 2.2] | AF[0.4,2] AM[0.4,2] MF[0.4,2] MM[0.4,2] | N[26299];A[198];L[6813];H[2469] |  | Venous blood |  | Carboxyhemoglobin/Hemoglobin.total [Volume Fraction] in Venous blood |
| 2203 | vb-hb-co |  |  | 433 | 392 | 1% | name+values | 65.36 | [-0.6, -0.4, -0.2, -0.1, 0.3, 0.9, 1.2, 1.5, 2.3] | AF[0.4,2] AM[0.4,2] | N[18];A[13] |  | Venous blood |  | Carboxyhemoglobin/Hemoglobin.total [Volume Fraction] in Venous blood |
| 2204 | vb-hb-met | % | % | 66702 | 21355 | 99% | name+unit+values | 0 | [0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.1] | AF[0,2] AM[0,2] MF[0,2] MM[0,2] | N[35134];A[36];L[357];H[91] |  | Venous blood |  | Methemoglobin/Hemoglobin.total [Volume Fraction] in Venous blood |
| 2205 | vb-hb-met |  |  | 341 | 318 | 1% | name | 78.59 |  | AM[0,2] | N[15] |  | Venous blood |  | Methemoglobin/Hemoglobin.total [Volume Fraction] in Venous blood |
| 2206 | vb-hb-vt | g/l | g/l | 789 | 483 | 62% | name+unit+values | 0 | [111, 125, 132, 138, 143, 147, 152, 159, 166] |  | A[289] |  | Venous blood |  | Hemoglobin [Mass/volume] in Venous blood |
| 2207 | vb-hb-vt |  |  | 417 | 334 | 33% | name+values | 0.24 | [109, 122, 129, 133, 136, 139, 144, 150, 156] |  |  |  | Venous blood |  | Hemoglobin [Mass/volume] in Venous blood |
| 2208 | vb-ph-vt |  |  | 1058 | 647 | 98% | name+values | 0.38 | [7.345, 7.368, 7.379, 7.39, 7.4, 7.413, 7.422, 7.438, 7.457] |  | N[30];A[219] |  | Venous blood |  | pH of Venous blood |

