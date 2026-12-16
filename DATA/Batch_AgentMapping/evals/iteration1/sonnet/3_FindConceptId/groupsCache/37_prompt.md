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
Here is group 37.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3003577 | Lead [Moles/volume] in Blood | LOINC | TRUE | umol/L | 1.000 | 23,430 |
| 3002480 | Lead [Moles/volume] in Urine | LOINC | TRUE | umol/L | 1.000 | 0 |
| 3019977 | pH of Arterial blood | LOINC | TRUE | [pH] | 1.000 | 28,990,570 |
| 3012544 | pH of Venous blood | LOINC | TRUE | [pH] | 1.000 | 1,537,530 |
| 3010421 | pH of Blood | LOINC | TRUE | [pH] | 1.000 | 3,403,090 |
| 3012388 | pH of Mixed venous blood | LOINC | TRUE | [pH] | 1.000 | 409,190 |
| 3009343 | pH of Capillary blood | LOINC | TRUE | [pH] | 1.000 | 682,320 |
| 3015736 | pH of Urine | LOINC | TRUE | [pH] | 1.000 | 15,315,560 |
| 3022621 | pH of Urine by Test strip | LOINC | TRUE | [pH] | 1.000 | 125,016,930 |
| 3010600 | Phosphate [Moles/time] in 24 hour Urine | LOINC | TRUE | mmol/(24.h) | 1.000 | 9,370 |
| 3022229 | Phosphate [Moles/volume] in Urine | LOINC | TRUE | mmol/L | 1.000 | 16,340 |
| 3021916 | Phosphate [Moles/volume] in 24 hour Urine | LOINC | TRUE | mmol/L | 0.955 | 1,320 |
| 3041509 | Phosphate [Moles/time] in 12 hour Urine | LOINC | TRUE | mmol/(24.h) | 0.940 | 0 |
| 3044018 | Lead [Moles/volume] in 24 hour Urine | LOINC | TRUE | umol/L | 0.940 | 0 |
| 3032333 | Phosphate [Mass or Moles] in 24 hour Urine | LOINC | TRUE |  | 0.931 | 0 |
| 3012636 | Phosphate [Mass/time] in 24 hour Urine | LOINC | TRUE | mg/(24.h) | 0.926 | 142,950 |
| 44806428 | pH of umbilical cord venous blood | SNOMED | TRUE |  | 0.920 | 0 |
| 44806434 | pH of umbilical cord arterial blood | SNOMED | TRUE |  | 0.912 | 0 |
| 3009200 | Lead [Mass/volume] in Urine | LOINC | TRUE | ug/L | 0.906 | 7,910 |
| 3026729 | Phosphate [Mass/volume] in Urine | LOINC | TRUE | mg/L | 0.903 | 36,670 |
| 3029305 | pH of Urine by Automated test strip | LOINC | TRUE | [pH] | 0.901 | 4,841,100 |
| 3031015 | pH of 24 hour Urine by Test strip | LOINC | TRUE | [pH] | 0.898 | 2,700 |
| 40762260 | Phosphate [Moles/time] in 24 hour Stool | LOINC | TRUE | mmol/(24.h) | 0.896 | 0 |
| 3025776 | Phosphate [Mass/volume] in 24 hour Urine | LOINC | TRUE | mg/L | 0.892 | 23,340 |
| 3001317 | Lead [Moles/time] in 24 hour Urine | LOINC | TRUE | umol/(24.h) | 0.889 | 0 |
| 1616438 | pH of Central venous blood | LOINC | TRUE | [pH] | 0.888 | 0 |
| 3020331 | Lead [Mass/volume] in Blood | LOINC | TRUE |  | 0.887 | 485,840 |
| 21493398 | Phosphate [Moles/volume] in Urine collected for unspecified duration | LOINC | TRUE | mmol/L | 0.882 | 0 |
| 3006776 | Lead [Moles/volume] in Red Blood Cells | LOINC | TRUE | umol/L | 0.871 | 0 |
| 3033815 | Lead [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.868 | 0 |
| 37172549 | Phosphate molar concentration in 24h urine | SNOMED | TRUE |  | 0.866 | 0 |
| 3019434 | Lead [Mass/volume] in 24 hour Urine | LOINC | TRUE | ug/L | 0.864 | 27,440 |
| 3006598 | pH of Arterial cord blood | LOINC | TRUE | [pH] | 0.855 | 1,096,240 |
| 3030830 | pH of Body fluid by Test strip | LOINC | TRUE | [pH] | 0.851 | 0 |
| 3013294 | Phosphate [Moles/volume] in Specimen | LOINC | TRUE | mmol/L | 0.850 | 3,840 |
| 648158 | Lead [Measurement] in Urine | LOINC | FALSE |  | 0.849 | 0 |
| 3030327 | pH of Capillary blood from Fetus | LOINC | TRUE | [pH] | 0.845 | 0 |
| 3022670 | pH of Venous cord blood | LOINC | TRUE | [pH] | 0.842 | 114,270 |
| 3018913 | Phosphate [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.841 | 0 |
| 40762254 | Phosphate [Moles/volume] in Stool | LOINC | TRUE | mmol/L | 0.840 | 0 |
| 43055234 | pH of Vaginal fluid by Test strip | LOINC | TRUE | [pH] | 0.836 | 0 |
| 3023398 | Lead [Presence] in Urine | LOINC | TRUE |  | 0.836 | 2,470 |
| 46236017 | Lead [Mass/volume] in Venous blood | LOINC | TRUE | ug/L | 0.821 | 142,170 |
| 3014421 | Lead [Mass/time] in 24 hour Urine | LOINC | TRUE | ug/(24.h) | 0.820 | 16,040 |
| 3011988 | pH of Cord blood | LOINC | TRUE | [pH] | 0.817 | 86,160 |
| 646616 | Lead [Measurement] in Blood | LOINC | FALSE |  | 0.817 | 0 |
| 1469687 | pH of Urine by pH-metry | LOINC | TRUE | [pH] | 0.817 | 0 |
| 3030238 | pH of Mixed venous blood adjusted to patient's actual temperature | LOINC | TRUE | [pH] | 0.806 | 84,960 |
| 3000330 | Specific gravity of Urine by Test strip | LOINC | TRUE | 1 | 0.805 | 125,271,600 |
| 3040135 | pH of Capillary blood adjusted to patient's actual temperature | LOINC | TRUE | [pH] | 0.804 | 0 |
| 3040042 | pH of 4 hour Urine | LOINC | TRUE | [pH] | 0.804 | 0 |
| 3016252 | Lead [Presence] in Blood | LOINC | TRUE |  | 0.801 | 52,990 |
| 3038908 | pH of Blood product unit | LOINC | TRUE | [pH] | 0.801 | 0 |
| 40771046 | pH of Peritoneal fluid by Test strip | LOINC | TRUE | [pH] | 0.800 | 0 |
| 3016846 | Oxygen content in Mixed venous blood | LOINC | TRUE | mol/L | 0.795 | 55,160 |
| 3036766 | Lead [Mass/volume] in Red Blood Cells | LOINC | TRUE | ug/L | 0.790 | 0 |
| 3018672 | pH of Body fluid | LOINC | TRUE | [pH] | 0.788 | 3,876,790 |
| 3015501 | pH of 24 hour Urine | LOINC | TRUE | [pH] | 0.786 | 81,270 |
| 40761501 | Specimen pH acceptable of Urine | LOINC | TRUE |  | 0.780 | 150,700 |
| 3040007 | pH of 2 hour Urine | LOINC | TRUE | [pH] | 0.775 | 0 |
| 40770969 | pH of Synovial fluid by Test strip | LOINC | TRUE | [pH] | 0.772 | 0 |
| 3018465 | Oxygen saturation in Mixed venous blood | LOINC | TRUE |  | 0.766 | 2,218,670 |
| 3029473 | pH of Arterial blood adjusted to patient's actual temperature | LOINC | TRUE | [pH] | 0.763 | 3,062,840 |
| 3038071 | Oxygen [Partial pressure] in Mixed venous blood | LOINC | TRUE | mm[Hg] | 0.757 | 416,130 |
| 606776 | Finding of venous blood pH | SNOMED | TRUE |  | 0.756 | 0 |
| 3018418 | pH of Serum or Plasma | LOINC | TRUE | [pH] | 0.754 | 2,714,570 |
| 1469660 | pH of Arterial cord blood by calculation adjusted to eucapnic level | LOINC | TRUE | [pH] | 0.753 | 0 |
| 3030091 | pH of Blood adjusted to patient's actual temperature | LOINC | TRUE | [pH] | 0.749 | 2,047,740 |
| 3038999 | pH of Venous blood adjusted to patient's actual temperature | LOINC | TRUE | [pH] | 0.743 | 404,160 |
| 4055298 | Urine pH test | SNOMED | TRUE |  | 0.742 | 6,066,250 |
| 3035080 | pH of Amniotic fluid | LOINC | TRUE | [pH] | 0.735 | 7,230 |
| 3030109 | pH of Arterial cord blood adjusted to patient's actual temperature | LOINC | TRUE | [pH] | 0.732 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 919 | ab-ph | ph | ph | 416966 | 50709 | 96% | name+unit+values | 0 | [7.33, 7.36, 7.39, 7.4, 7.42, 7.43, 7.45, 7.46, 7.49] | AF[7.35,7.45] AM[7.35,7.45] MF[7.35,7.43] MM[7.35,7.43] | N[163740];A[53250];L[47033];H[77470] | aB-Happamuusaste | Arterial blood |  | pH of Arterial blood |
| 920 | ab-ph |  |  | 18457 | 4496 | 4% | name | 100 |  | AF[7.35,7.44] AM[7.35,7.43] MM[7.35,7.42] | N[52];A[9442] | aB-Happamuusaste | Arterial blood |  | pH of Arterial blood |
| 921 | b-pb | umol/l | umol/l | 225 | 150 | 33% | name+unit+values | 1.33 | [0.06, 0.09, 0.11, 0.12, 0.15, 0.17, 0.25, 0.41, 0.91] | AF[,0.06] AM[0,0.09] | N[46];A[18];H[56] | B -Lyijy | Blood |  | Lead [Moles/volume] in Blood |
| 922 | b-pb |  |  | 415 | 314 | 61% | name | 100 |  | AM[0,0.09] | N[63];A[8] | B -Lyijy | Blood |  | Lead [Moles/volume] in Blood |
| 923 | b-ph | ph | ph | 39803 | 10091 | 98% | name+unit+values | 1.65 | [7.34, 7.37, 7.39, 7.41, 7.42, 7.43, 7.44, 7.46, 7.47] | AF[7.35,7.44] AM[7.35,7.44] MF[7.35,7.44] MM[7.35,7.44] | A[14542] |  | Blood |  | pH of Blood |
| 924 | b-ph |  |  | 699 | 547 | 2% | name | 100 |  | AF[7.35,7.44] AM[7.35,7.44] MM[7.35,7.44] |  |  | Blood |  | pH of Blood |
| 925 | cb-ph | ph | ph | 122099 | 30244 | 99% | name+unit+values | 0 | [7.35, 7.38, 7.39, 7.41, 7.42, 7.43, 7.44, 7.45, 7.47] | AF[7.35,7.44] AM[7.35,7.44] MF[7.35,7.43] MM[7.35,7.43] | N[16538];A[42200];L[1353];H[4055] | cB-Happamuusaste | Capillary blood |  | pH of Capillary blood |
| 926 | cb-ph |  |  | 1706 | 1340 | 1% | name | 100 |  | AF[7.35,7.45] AM[7.35,7.45] MF[7.35,7.45] MM[7.35,7.44] | N[66];A[128] | cB-Happamuusaste | Capillary blood |  | pH of Capillary blood |
| 927 | du-pi |  |  | 122 | 108 | 16% | name | 75.41 |  |  | A[11] | dU-Fosfaatti, epäorgaaninen | 24-hour urine |  | Phosphate [Moles/time] in 24 hour Urine |
| 928 | mb-ph | ph | ph | 3745 | 426 | 97% | name+unit+values | 0 | [7.29, 7.32, 7.34, 7.36, 7.375, 7.39, 7.402, 7.419, 7.437] |  | N[474] |  |  |  | pH of Mixed venous blood |
| 929 | u-pb |  |  | 12 | 11 | 100% | name | 100 |  |  |  | U -Lyijy | Urine |  | Lead [Moles/volume] in Urine |
| 930 | u-ph | form | ph | 688672 | 200736 | 97% | name+unit+values | 0 | [5, 5.5, 6, 6, 6.5, 6.5, 7, 7, 7.5] | AF[5,7.24] AM[5,7.26] MF[5,7.34] MM[5,7.33] | N[158652];A[46636];L[28];H[44888] | U -Happamuusaste | Urine |  | pH of Urine |
| 931 | u-ph | ph | ph | 229 | 128 | 0% | name+unit+values | 0 | [5, 5.5, 5.5, 5.5, 5.5, 6, 6, 6.5, 7] | AF[5,8.8] AM[5,8.68] |  | U -Happamuusaste | Urine |  | pH of Urine |
| 932 | u-ph |  |  | 21310 | 13674 | 3% | name | 100 |  | AF[5,8.85] AM[5,8.9] MF[5,8.96] | N[1538];A[177];L[70];H[98] | U -Happamuusaste | Urine |  | pH of Urine |
| 933 | u-ph. |  |  | 25786 | 11483 | 100% | name+values | 1.59 | [5, 5.5, 5.5, 6, 6, 6.5, 6.5, 7, 7] |  | N[6983] |  | Urine |  | pH of Urine |
| 934 | u-phv |  |  | 737 | 515 | 100% | name+values | 0.27 | [5, 5.5, 5.5, 5.5, 6, 6, 6.5, 7, 7] |  |  |  | Urine |  | pH of Urine by Test strip |
| 935 | u-pi | mmol/l | mmol/l | 828 | 356 | 90% | name+unit+values | 0.12 | [5.1, 7.8, 10.8, 13.4, 16.6, 20.4, 24.9, 31.4, 40] |  | N[198] | U -Fosfaatti, epäorgaaninen | Urine |  | Phosphate [Moles/volume] in Urine |
| 936 | u-pi |  |  | 87 | 79 | 10% | name | 55.17 |  |  | N[7] | U -Fosfaatti, epäorgaaninen | Urine |  | Phosphate [Moles/volume] in Urine |
| 937 | ua-ph |  |  | 454 | 440 | 100% | name+values | 2.42 | [7.14, 7.19, 7.22, 7.25, 7.27, 7.29, 7.31, 7.33, 7.37] |  | N[62] |  | Umbilical artery blood |  | pH of Umbilical artery blood |
| 938 | uv-ph |  |  | 165 | 157 | 100% | name+values | 3.64 | [7.17, 7.26, 7.3, 7.32, 7.34, 7.36, 7.37, 7.38, 7.41] |  | N[21] |  | Umbilical venous blood |  | pH of Umbilical vein blood |
| 939 | vb-ph | ph | ph | 189845 | 45113 | 98% | name+unit+values | 0 | [7.3, 7.33, 7.35, 7.37, 7.38, 7.39, 7.41, 7.42, 7.45] | AF[7.32,7.42] AM[7.32,7.42] MF[7.32,7.42] MM[7.32,7.42] | N[51798];A[35813];L[13713];LL[558];H[17840];HH[29] | vB-Happamuusaste | Venous blood |  | pH of Venous blood |
| 940 | vb-ph |  |  | 3758 | 2070 | 2% | name | 100 |  | AF[7.32,7.43] AM[7.32,7.43] MF[7.32,7.42] MM[7.32,7.42] | N[145];A[751] | vB-Happamuusaste | Venous blood |  | pH of Venous blood |
| 941 | zb-ph |  |  | 5880 | 850 | 100% | name+values | 23.72 | [7.29, 7.32, 7.34, 7.35, 7.37, 7.38, 7.39, 7.41, 7.44] | AF[7.32,7.42] AM[7.32,7.42] | N[115];A[1412];L[37];H[9] | zB-Happamuusaste | Central blood |  | pH of Blood |

