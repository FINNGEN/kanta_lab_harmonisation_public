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
Here is group 155.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3011958 | Ammonia [Moles/volume] in Plasma | LOINC | TRUE | umol/L | 1.000 | 2,536,340 |
| 3044331 | Calcium.ionized [Moles/volume] in Arterial blood | LOINC | TRUE | mmol/L | 1.000 | 2,055,570 |
| 3035279 | Calcium.ionized [Moles/volume] in Capillary blood | LOINC | TRUE | mmol/L | 1.000 | 544,330 |
| 3021347 | Calcium.ionized [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 1.000 | 1,440,160 |
| 3023230 | Hematocrit [Volume Fraction] of Arterial blood by calculation | LOINC | TRUE | % | 1.000 | 3,170,000 |
| 42869587 | Hematocrit [Pure volume fraction] of Arterial blood by calculation | LOINC | TRUE |  | 0.945 | 0 |
| 3021197 | Magnesium Ionized [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.942 | 249,540 |
| 3027694 | Calcium.ionized [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.940 | 1,648,920 |
| 3021119 | Calcium.ionized [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.938 | 5,502,240 |
| 3039602 | Calcium.ionized [Moles/volume] adjusted to pH 7.4 in Capillary blood | LOINC | TRUE | mmol/L | 0.936 | 0 |
| 3015774 | Calcium.ionized [Moles/volume] in Serum or Plasma by calculation | LOINC | TRUE | mmol/L | 0.934 | 71,120 |
| 40762532 | Calcium.ionized [Mass/volume] in Arterial blood | LOINC | TRUE | mg/L | 0.932 | 1,625,070 |
| 3016431 | Calcium.ionized [Moles/volume] adjusted to pH 7.4 in Serum or Plasma | LOINC | TRUE | mmol/L | 0.932 | 288,870 |
| 3041706 | Calcium.ionized [Moles/volume] adjusted to pH 7.4 in Arterial blood | LOINC | TRUE | mmol/L | 0.931 | 0 |
| 3013784 | Calcium.ionized [Moles/volume] in Serum or Plasma by Ion-selective membrane electrode (ISE) | LOINC | TRUE | mmol/L | 0.930 | 42,760 |
| 3033705 | Calcium.ionized [Moles/volume] in Venous blood | LOINC | TRUE | mmol/L | 0.915 | 349,580 |
| 647174 | Calcium.ionized [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.913 | 0 |
| 1092214 | Calcium [Moles/volume] in Arterial blood | LOINC | TRUE | mmol/L | 0.909 | 0 |
| 3005347 | Ammonia [Moles/volume] in Blood | LOINC | TRUE | umol/L | 0.908 | 483,680 |
| 3034988 | Calcium [Moles/volume] in Capillary blood | LOINC | TRUE | mmol/L | 0.905 | 1,230 |
| 3015377 | Calcium [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.904 | 6,801,420 |
| 3036887 | Ammonia [Mass/volume] in Plasma | LOINC | TRUE | ug/L | 0.899 | 733,350 |
| 3023183 | Ammonium ion [Moles/volume] in Plasma | LOINC | TRUE | umol/L | 0.899 | 0 |
| 3029431 | Calcium.ionized [Moles/volume] in Body fluid | LOINC | TRUE | mmol/L | 0.894 | 0 |
| 3009542 | Hematocrit [Volume Fraction] of Blood by calculation | LOINC | TRUE | % | 0.892 | 394,980,000 |
| 3041671 | Calcium.ionized [Moles/volume] adjusted to pH 7.4 in Venous blood | LOINC | TRUE | mmol/L | 0.890 | 0 |
| 3048816 | Calcium.ionized [Moles/volume] adjusted to pH 7.4 in Blood | LOINC | TRUE | mmol/L | 0.886 | 10,440 |
| 3015205 | Calcium.ionized [Moles/volume] in Serum or Plasma --5th specimen post XXX challenge | LOINC | TRUE | mmol/L | 0.884 | 0 |
| 40757498 | Calcium.ionized [Moles/volume] in Cord blood | LOINC | TRUE | mmol/L | 0.883 | 0 |
| 3032271 | Calcium.ionized [Moles/volume] in Mixed venous blood | LOINC | TRUE | mmol/L | 0.882 | 68,400 |
| 3042811 | Magnesium Ionized [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.881 | 2,808,100 |
| 1002144 | Ammonia [Moles/volume] in Arterial blood | LOINC | TRUE | umol/L | 0.876 | 0 |
| 37151757 | Ammonia molar concentration in plasma | SNOMED | TRUE |  | 0.872 | 0 |
| 3012095 | Magnesium [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.868 | 4,765,280 |
| 3000092 | Ammonia [Moles/volume] in Body fluid | LOINC | TRUE | umol/L | 0.866 | 0 |
| 649292 | Ammonia [Measurement] in Plasma | LOINC | FALSE |  | 0.854 | 0 |
| 3965213 | Electrolytes panel - Venous blood | LOINC | TRUE |  | 0.846 | 0 |
| 3028813 | Hematocrit [Volume Fraction] of Capillary blood by calculation | LOINC | TRUE | % | 0.845 | 544,310 |
| 3034976 | Hematocrit [Volume Fraction] of Venous blood by calculation | LOINC | TRUE | % | 0.841 | 232,970 |
| 3016238 | Ammonia [Moles/volume] in Urine | LOINC | TRUE | umol/L | 0.840 | 6,240 |
| 3966454 | Gas and electrolytes panel - Venous blood | LOINC | TRUE |  | 0.838 | 0 |
| 43533595 | Magnesium Ionized [Moles/volume] in Blood by Ion-selective membrane electrode (ISE) | LOINC | TRUE | mmol/L | 0.836 | 91,290 |
| 3008108 | Hematocrit [Volume Fraction] of Body fluid by calculation | LOINC | TRUE | % | 0.831 | 9,094,230 |
| 3034037 | Hematocrit [Volume Fraction] of Mixed venous blood by calculation | LOINC | TRUE | % | 0.827 | 2,510 |
| 42869584 | Hematocrit [Pure volume fraction] of Venous blood by calculation | LOINC | TRUE |  | 0.824 | 5,970 |
| 3040315 | Ammonia [Moles/volume] in Water | LOINC | TRUE | umol/L | 0.823 | 0 |
| 3033836 | Magnesium [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.820 | 312,000 |
| 43533596 | Magnesium Ionized [Moles/volume] adjusted to pH 7.4 in Blood by Ion-selective membrane electrode (ISE) | LOINC | TRUE | mmol/L | 0.815 | 0 |
| 3964699 | Gas and electrolytes point of care panel - Venous blood | LOINC | TRUE |  | 0.814 | 0 |
| 3001420 | Magnesium [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.796 | 79,472,720 |
| 3015711 | Magnesium [Moles/volume] in Body fluid | LOINC | TRUE | mmol/L | 0.783 | 18,910 |
| 3025665 | Magnesium [Moles/volume] in Specimen | LOINC | TRUE | mmol/L | 0.777 | 7,170 |
| 3044023 | Electrolytes 1998 and Venous pH panel - Serum or Plasma + Blood venous | LOINC | TRUE |  | 0.776 | 0 |
| 1988420 | Gas and electrolytes panel - Arterial blood | LOINC | TRUE |  | 0.772 | 0 |
| 1259993 | Gas and Lactate panel - Venous blood | LOINC | TRUE |  | 0.753 | 0 |
| 40758360 | Electrolytes panel - Blood | LOINC | TRUE |  | 0.727 | 0 |
| 1001509 | Gas and Carbon monoxide and Electrolytes panel - Arterial blood | LOINC | TRUE |  | 0.709 | 0 |
| 3013885 | Electrolytes 3 panel - Body fluid | LOINC | TRUE |  | 0.691 | 0 |
| 3000991 | Gas panel - Venous blood | LOINC | TRUE |  | 0.675 | 207,270 |
| 3015002 | Electrolytes 3 panel - Urine | LOINC | TRUE |  | 0.672 | 237,680 |
| 1259511 | Gas and Lactate panel - Arterial blood | LOINC | TRUE |  | 0.671 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 4369 | ab-het-ion |  |  | 4940 | 2728 | 100% | name | 100 |  |  | N[1064];A[8] |  | Arterial blood | Ionized | Hematocrit [Volume Fraction] of Arterial blood |
| 4370 | ap-ca-ion | mmol/l | mmol/l | 1484 | 747 | 94% | name+unit+values | 0 | [1.08, 1.11, 1.13, 1.14, 1.16, 1.17, 1.19, 1.2, 1.23] | AF[1.18,1.3] AM[1.18,1.3] | A[908] |  |  | Ionized | Calcium.ionized [Moles/volume] in Arterial blood |
| 4371 | ap-ca-ion |  |  | 102 | 98 | 6% | name | 100 |  |  |  |  |  | Ionized | Calcium.ionized [Moles/volume] in Arterial blood |
| 4372 | ca-ion | mmol/l | mmol/l | 126947 | 31397 | 100% | name+unit+values | 0 | [1.15, 1.19, 1.21, 1.23, 1.24, 1.26, 1.27, 1.29, 1.33] |  | N[2976] |  |  | Ionized | Calcium.ionized [Moles/volume] in Serum or Plasma |
| 4373 | ca-ion |  |  | 550 | 506 | 0% | name | 100 |  |  | N[6] |  |  | Ionized | Calcium.ionized [Moles/volume] in Serum or Plasma |
| 4374 | cb-ca-ion | mmol/l | mmol/l | 1892 | 749 | 88% | name+unit+values | 0 | [1.11, 1.15, 1.17, 1.19, 1.2, 1.22, 1.24, 1.26, 1.3] |  | A[38] |  | Capillary blood | Ionized | Calcium.ionized [Moles/volume] in Capillary blood |
| 4375 | cb-ca-ion |  |  | 252 | 124 | 12% | name | 100 |  |  | N[6] |  | Capillary blood | Ionized | Calcium.ionized [Moles/volume] in Capillary blood |
| 4376 | cb-ca-iona | mmol/l | mmol/l | 27 | 25 | 82% | name+unit | 0 |  |  |  |  | Capillary blood |  | Calcium.ionized [Moles/volume] in Capillary blood |
| 4377 | cb-ca-iona |  |  | 6 | 6 | 18% | name | 100 |  |  |  |  | Capillary blood |  | Calcium.ionized [Moles/volume] in Capillary blood |
| 4378 | cb-het-ion |  |  | 18714 | 1915 | 100% | name | 100 |  |  | N[4152] | cB-Happoemästase ja elektrolyytit | Capillary blood | Ionized | Acid base panel with electrolytes - Capillary blood |
| 4379 | cp-ca-ion | mmol/l | mmol/l | 307 | 140 | 92% | name+unit+values | 0 | [1.04, 1.1, 1.13, 1.15, 1.16, 1.18, 1.2, 1.22, 1.25] |  | A[179] |  |  | Ionized | Calcium.ionized [Moles/volume] in Plasma |
| 4380 | cp-ca-ion |  |  | 28 | 19 | 8% | name | 100 |  |  |  |  |  | Ionized | Calcium.ionized [Moles/volume] in Plasma |
| 4381 | fp-ca-ion | mmol/l | mmol/l | 1040 | 557 | 99% | name+unit+values | 0 | [1.12, 1.15, 1.17, 1.19, 1.2, 1.21, 1.23, 1.25, 1.28] |  | A[257] |  | Fasting plasma | Ionized | Calcium.ionized [Moles/volume] in Plasma |
| 4382 | fp-ca-ion |  |  | 8 | 7 | 1% | name | 100 |  |  |  |  | Fasting plasma | Ionized | Calcium.ionized [Moles/volume] in Plasma |
| 4383 | fp-ca-ion. | mmol/l | mmol/l | 24113 | 4344 | 99% | name+unit+values | 0.12 | [1.05, 1.09, 1.11, 1.13, 1.15, 1.16, 1.18, 1.2, 1.23] | AF[1.16,1.3] AM[1.16,1.3] MF[1.16,1.3] MM[1.16,1.3] | L[12620];LL[635];H[581] |  | Fasting plasma |  | Calcium.ionized [Moles/volume] in Plasma |
| 4384 | fp-ca-ion. |  |  | 240 | 154 | 1% | name | 72.5 |  | AF[1.16,1.3] AM[1.16,1.3] | L[26] |  | Fasting plasma |  | Calcium.ionized [Moles/volume] in Plasma |
| 4385 | fp-ca-iona | mmol/l | mmol/l | 383 | 279 | 97% | name+unit+values | 0 | [1.16, 1.19, 1.2, 1.21, 1.22, 1.23, 1.25, 1.26, 1.29] |  | N[16] |  | Fasting plasma |  | Calcium.ionized [Moles/volume] in Plasma |
| 4386 | fp-ca-iona |  |  | 13 | 13 | 3% | name | 100 |  |  |  |  | Fasting plasma |  | Calcium.ionized [Moles/volume] in Plasma |
| 4387 | fp-nh4-ion | umol/l | umol/l | 24289 | 8931 | 90% | name+unit+values | 0.13 | [17, 22, 27, 32, 38, 45, 55, 69, 93] | AF[0,50] AM[0,50] MF[0,50] MM[0,50] | N[4036];A[5943];H[2323] | fP-Ammonium-ioni | Fasting plasma | Ionized | Ammonia [Moles/volume] in Plasma |
| 4388 | fp-nh4-ion |  |  | 2639 | 1871 | 10% | name+values | 69.65 | [18, 24, 30, 37, 46, 56, 65, 79, 103] | AF[0,50] AM[0,49.99] MF[,50] MM[,50] | N[761];A[285];H[134] | fP-Ammonium-ioni | Fasting plasma | Ionized | Ammonia [Moles/volume] in Plasma |
| 4389 | fs-ca-ion | mmol/l | mmol/l | 21962 | 10714 | 39% | name+unit+values | 0 | [1.18, 1.2, 1.22, 1.24, 1.25, 1.26, 1.28, 1.3, 1.34] | AF[1.16,1.3] AM[1.16,1.3] | N[138];A[341];L[11];H[37] |  | Fasting serum | Ionized | Calcium.ionized [Moles/volume] in Serum |
| 4390 | fs-ca-ion |  |  | 33897 | 16425 | 61% | name | 100 |  | AF[1.16,1.3] AM[1.16,1.3] | N[278] |  | Fasting serum | Ionized | Calcium.ionized [Moles/volume] in Serum |
| 4391 | fs-ca-iona | mmol/l | mmol/l | 1060 | 408 | 87% | name+unit+values | 0 | [1.14, 1.17, 1.19, 1.2, 1.22, 1.23, 1.26, 1.28, 1.35] |  |  |  | Fasting serum |  | Calcium.ionized [Moles/volume] in Serum |
| 4392 | fs-ca-iona |  |  | 162 | 149 | 13% | name+values | 2.47 | [1.15, 1.16, 1.18, 1.19, 1.2, 1.21, 1.22, 1.24, 1.3] |  |  |  | Fasting serum |  | Calcium.ionized [Moles/volume] in Serum |
| 4393 | p-ca-ion | mmol/l | mmol/l | 40367 | 17244 | 30% | name+unit+values | 0.13 | [1.09, 1.13, 1.15, 1.17, 1.18, 1.2, 1.21, 1.23, 1.27] | AF[1.15,1.3] AM[1.15,1.3] MF[1.15,1.3] MM[1.15,1.3] | N[2637];A[11600];L[1413];LL[8];H[233];HH[20] | P -Kalsium, ionisoitunut | Plasma | Ionized | Calcium.ionized [Moles/volume] in Plasma |
| 4394 | p-ca-ion |  |  | 93498 | 24402 | 70% | name+values | 99.74 | [1.1, 1.13, 1.16, 1.18, 1.2, 1.21, 1.25, 1.29, 1.33] | AF[1.15,1.3] AM[1.15,1.3] MF[1.15,1.3] | N[588];A[57];L[14];H[15] | P -Kalsium, ionisoitunut | Plasma | Ionized | Calcium.ionized [Moles/volume] in Plasma |
| 4395 | p-ca-ion. | mmol/l | mmol/l | 393534 | 42639 | 100% | name+unit+values | 0 | [1.03, 1.08, 1.11, 1.13, 1.16, 1.18, 1.2, 1.22, 1.25] | AF[1.16,1.3] AM[1.16,1.3] MF[1.16,1.32] MM[1.16,1.32] | N[140195];A[40789];L[156471];H[8134] |  | Plasma |  | Calcium.ionized [Moles/volume] in Plasma |
| 4396 | p-ca-ion. |  |  | 809 | 624 | 0% | name | 100 |  | AF[1.16,1.3] AM[1.16,1.3] MM[1.16,1.31] | N[161];A[23] |  | Plasma |  | Calcium.ionized [Moles/volume] in Plasma |
| 4397 | p-ca-ion: | mmol/l | mmol/l | 626 | 281 | 100% | name+unit+values | 0 | [1.1, 1.14, 1.15, 1.17, 1.18, 1.19, 1.2, 1.22, 1.24] |  | A[207] |  | Plasma |  | Calcium.ionized [Moles/volume] in Plasma |
| 4398 | p-ca-iona | mmol/l | mmol/l | 442718 | 48820 | 100% | name+unit+values | 0.01 | [1.04, 1.08, 1.11, 1.13, 1.15, 1.17, 1.19, 1.21, 1.25] |  | N[234167] |  | Plasma |  | Calcium.ionized [Moles/volume] in Plasma |
| 4399 | p-ca-iona |  |  | 995 | 861 | 0% | name | 100 |  |  | N[167] |  | Plasma |  | Calcium.ionized [Moles/volume] in Plasma |
| 4400 | p-nh4-ion | umol/l | umol/l | 1298 | 450 | 86% | name+unit+values | 0.62 | [24, 30, 35, 41, 47, 55, 66, 83, 111] | AF[0,50] AM[0,50] | A[581] |  | Plasma | Ionized | Ammonia [Moles/volume] in Plasma |
| 4401 | s-ca-ion | mmol/l | mmol/l | 548003 | 136849 | 73% | name+unit+values | 4.03 | [1.14, 1.18, 1.2, 1.21, 1.23, 1.24, 1.26, 1.28, 1.32] | AF[1.16,1.3] AM[1.16,1.3] MF[1.16,1.3] MM[1.16,1.3] | N[157144];A[71283];L[26449];LL[117];H[27856];HH[734] | S -Kalsium, ionisoitunut | Serum | Ionized | Calcium.ionized [Moles/volume] in Serum |
| 4402 | s-ca-ion |  |  | 204269 | 57359 | 27% | name | 100 |  | AF[1.15,1.3] AM[1.15,1.3] | N[5521];A[20];L[59] | S -Kalsium, ionisoitunut | Serum | Ionized | Calcium.ionized [Moles/volume] in Serum |
| 4403 | s-ca-iona | mmol/l | mmol/l | 416822 | 95675 | 99% | name+unit+values | 0 | [1.14, 1.18, 1.2, 1.22, 1.23, 1.25, 1.27, 1.29, 1.32] |  | N[116346] |  | Serum |  | Calcium.ionized [Moles/volume] in Serum |
| 4404 | s-ca-iona |  |  | 3056 | 1883 | 1% | name | 100 |  |  | N[187] |  | Serum |  | Calcium.ionized [Moles/volume] in Serum |
| 4405 | s-mg-ion | mmol/l | mmol/l | 4664 | 1644 | 95% | name+unit+values | 0 | [0.5, 0.54, 0.56, 0.58, 0.6, 0.62, 0.64, 0.67, 0.71] | AF[0.57,0.7] AM[0.57,0.7] | N[247];A[1747];L[103];H[57] |  | Serum | Ionized | Magnesium.ionized [Moles/volume] in Serum |
| 4406 | vb-het-ion |  |  | 16881 | 3596 | 100% | name | 100 |  |  | N[4225] | vB-Happoemästase ja elektrolyytit | Venous blood | Ionized | Acid base panel with electrolytes - Venous blood |

