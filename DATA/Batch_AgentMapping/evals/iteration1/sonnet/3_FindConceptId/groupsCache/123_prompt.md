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
Here is group 123.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3006923 | Alanine aminotransferase [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 1.000 | 246,945,240 |
| 3013721 | Aspartate aminotransferase [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 1.000 | 244,847,400 |
| 3035995 | Alkaline phosphatase [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 1.000 | 233,686,740 |
| 3035400 | Alkaline phosphatase.liver [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 1.000 | 16,160 |
| 3036955 | Alkaline phosphatase.liver/Alkaline phosphatase.total in Serum or Plasma | LOINC | TRUE | % | 1.000 | 100,890 |
| 3015322 | Alpha 1 globulin [Mass/volume] in Serum or Plasma by Electrophoresis | LOINC | TRUE | g/L | 1.000 | 2,246,980 |
| 3005229 | Alpha 2 globulin [Mass/volume] in Serum or Plasma by Electrophoresis | LOINC | TRUE | g/L | 1.000 | 2,244,770 |
| 3009306 | Alpha-1-Fetoprotein [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 1.000 | 2,558,300 |
| 3015916 | Alpha-1-Fetoprotein [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 103,590 |
| 3027505 | Alpha-1-Fetoprotein [Units/volume] in Amniotic fluid | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 0 |
| 3021347 | Calcium.ionized [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 1.000 | 1,440,160 |
| 3040370 | OLANZapine [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 1.000 | 0 |
| 1092400 | Other cells [#/volume] in Blood | LOINC | TRUE | 10*9/L | 1.000 | 0 |
| 3010421 | pH of Blood | LOINC | TRUE | [pH] | 1.000 | 3,403,090 |
| 3018418 | pH of Serum or Plasma | LOINC | TRUE | [pH] | 1.000 | 2,714,570 |
| 46236949 | Alanine aminotransferase [Enzymatic activity/volume] in Serum, Plasma or Blood | LOINC | TRUE | U/L | 0.975 | 12,980 |
| 46235077 | Alkaline phosphatase [Enzymatic activity/volume] in Serum, Plasma or Blood | LOINC | TRUE | U/L | 0.960 | 64,100 |
| 42529191 | Alpha-1-Fetoprotein [Units/volume] in Amniotic fluid by Immunoassay | LOINC | TRUE | 10*3.[iU]/L | 0.954 | 0 |
| 42529189 | Alpha-1-Fetoprotein [Units/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | 10*3.[iU]/L | 0.953 | 0 |
| 3036185 | Alkaline phosphatase.liver 2 [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.946 | 44,200 |
| 3026942 | Alkaline phosphatase.liver 2/Alkaline phosphatase.total in Serum or Plasma | LOINC | TRUE | % | 0.944 | 2,620 |
| 3035062 | Alkaline phosphatase.liver 1 [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.940 | 2,690 |
| 3027694 | Calcium.ionized [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.940 | 1,648,920 |
| 3038911 | Alpha-1-fetoprotein.tumor marker [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[iU]/L | 0.939 | 61,060 |
| 3021434 | Alkaline phosphatase.liver 1/Alkaline phosphatase.total in Serum or Plasma | LOINC | TRUE | % | 0.938 | 2,710 |
| 42529190 | Alpha-1-Fetoprotein [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | ug/L | 0.936 | 445,050 |
| 3021494 | OLANZapine [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.935 | 7,660 |
| 3015774 | Calcium.ionized [Moles/volume] in Serum or Plasma by calculation | LOINC | TRUE | mmol/L | 0.934 | 71,120 |
| 46235106 | Alanine aminotransferase [Enzymatic activity/volume] in Blood | LOINC | TRUE | U/L | 0.933 | 3,050,320 |
| 3016431 | Calcium.ionized [Moles/volume] adjusted to pH 7.4 in Serum or Plasma | LOINC | TRUE | mmol/L | 0.932 | 288,870 |
| 3013784 | Calcium.ionized [Moles/volume] in Serum or Plasma by Ion-selective membrane electrode (ISE) | LOINC | TRUE | mmol/L | 0.930 | 42,760 |
| 3021607 | Alpha-1-Fetoprotein [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.929 | 0 |
| 3045958 | Alpha-1-Fetoprotein [Units/volume] in Body fluid | LOINC | TRUE | 10*3.[iU]/L | 0.928 | 0 |
| 1175777 | Alpha-1-Fetoprotein Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.927 | 0 |
| 3039783 | Alpha-1-fetoprotein.tumor marker [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.925 | 561,320 |
| 3010296 | Alpha-1-Fetoprotein [Mass/volume] in Amniotic fluid | LOINC | TRUE | ug/L | 0.925 | 11,400 |
| 1091762 | Alpha 1 globulin [Mass/volume] in Serum or Plasma | LOINC | TRUE | g/L | 0.922 | 0 |
| 1092292 | Alpha 2 globulin [Mass/volume] in Serum or Plasma | LOINC | TRUE | g/L | 0.919 | 0 |
| 3020013 | Alkaline phosphatase.intestinal [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.918 | 11,270 |
| 3001110 | Alkaline phosphatase [Enzymatic activity/volume] in Blood | LOINC | TRUE | U/L | 0.918 | 1,880,530 |
| 3034165 | Alpha-1-Fetoprotein [Mass/volume] in Body fluid | LOINC | TRUE | ug/L | 0.917 | 31,510 |
| 3012116 | Alpha-1-Fetoprotein [Moles/volume] in Amniotic fluid | LOINC | TRUE | nmol/L | 0.916 | 0 |
| 648067 | Alpha-1-Fetoprotein [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.916 | 0 |
| 1617524 | Alpha-1-Fetoprotein [Units/volume] in Aspirate | LOINC | TRUE | 10*3.[iU]/L | 0.916 | 0 |
| 3028331 | Alpha-1-Fetoprotein [Units/volume] in Pleural fluid | LOINC | TRUE | 10*3.[iU]/L | 0.916 | 0 |
| 40762626 | Alpha-1-Fetoprotein [Units/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*3.[iU]/L | 0.914 | 0 |
| 3007970 | Alkaline phosphatase.bile [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.913 | 0 |
| 647174 | Calcium.ionized [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.913 | 0 |
| 3020233 | Acid phosphatase [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.913 | 8,620 |
| 3052577 | Aspartate aminotransferase.macromolecular [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.912 | 0 |
| 3021119 | Calcium.ionized [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.911 | 5,502,240 |
| 3001467 | Alkaline phosphatase.bone [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.911 | 17,390 |
| 3052018 | Alanine aminotransferase.macromolecular [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.908 | 0 |
| 3005755 | Alanine aminotransferase [Enzymatic activity/volume] in Serum or Plasma by With P-5'-P | LOINC | TRUE | U/L | 0.907 | 5,494,120 |
| 3002214 | Alkaline phosphatase.renal [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.905 | 0 |
| 3002069 | Alkaline phosphatase.bone/Alkaline phosphatase.total in Serum or Plasma | LOINC | TRUE | % | 0.905 | 107,140 |
| 3042545 | Alkaline phosphatase.bile/Alkaline phosphatase.total in Serum or Plasma | LOINC | TRUE | % | 0.904 | 0 |
| 3015377 | Calcium [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.904 | 6,801,420 |
| 3003860 | Alkaline phosphatase.regan [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U | 0.903 | 0 |
| 3012633 | Alpha 1 globulin [Mass/volume] in Body fluid by Electrophoresis | LOINC | TRUE | g/L | 0.903 | 270,020 |
| 3022361 | Alpha 1 globulin [Mass/volume] in Urine by Electrophoresis | LOINC | TRUE | g/L | 0.903 | 21,130 |
| 3028622 | Alkaline phosphatase.lung [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.897 | 0 |
| 40763380 | OLANZapine [Moles/volume] in Specimen | LOINC | TRUE | nmol/L | 0.897 | 0 |
| 42529192 | Alpha-1-Fetoprotein [Mass/volume] in Amniotic fluid by Immunoassay | LOINC | TRUE | ug/L | 0.896 | 0 |
| 3037081 | Aspartate aminotransferase [Enzymatic activity/volume] in Serum or Plasma by With P-5'-P | LOINC | TRUE | U/L | 0.896 | 5,489,070 |
| 3037039 | Alpha 2 globulin [Mass/volume] in Urine by Electrophoresis | LOINC | TRUE | mg/L | 0.895 | 15,160 |
| 3035279 | Calcium.ionized [Moles/volume] in Capillary blood | LOINC | TRUE | mmol/L | 0.894 | 544,330 |
| 43055428 | Alpha 1 globulin/Protein.total [Pure mass fraction] in Serum or Plasma by Electrophoresis | LOINC | TRUE |  | 0.894 | 49,490 |
| 40761544 | Other cells [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 0.893 | 8,500 |
| 3010043 | Alpha 2 globulin [Mass/volume] in Body fluid by Electrophoresis | LOINC | TRUE | g/L | 0.893 | 146,640 |
| 3020990 | Alkaline phosphatase.intestinal/Alkaline phosphatase.total in Serum or Plasma | LOINC | TRUE | % | 0.892 | 103,530 |
| 3041806 | Other cells [#/volume] in Blood by Manual count | LOINC | TRUE | 10*9/L | 0.892 | 13,490 |
| 3021222 | Alkaline phosphatase.renal/Alkaline phosphatase.total in Serum or Plasma | LOINC | TRUE | % | 0.891 | 0 |
| 40757479 | Alpha-1-Fetoprotein [Mass/volume] in Cord blood | LOINC | TRUE | ug/L | 0.890 | 0 |
| 3019056 | Alanine aminotransferase/Aspartate aminotransferase [Enzymatic activity ratio] in Serum or Plasma | LOINC | TRUE | 1 | 0.890 | 20,710 |
| 1988171 | Alpha 1 antitrypsin [Mass/volume] in Serum or Plasma by Electrophoresis | LOINC | TRUE | mg/L | 0.889 | 0 |
| 3028993 | Alkaline phosphatase.macro/Alkaline phosphatase.total in Serum or Plasma | LOINC | TRUE | % | 0.889 | 0 |
| 3039114 | Acanthocytes/1000 erythrocytes in Blood by Light microscopy | LOINC | TRUE | % | 0.888 | 4,310 |
| 3003792 | Aspartate aminotransferase [Enzymatic activity/volume] in Body fluid | LOINC | TRUE | U/L | 0.888 | 38,093,470 |
| 43055424 | Alpha 2 globulin/Protein.total [Pure mass fraction] in Serum or Plasma by Electrophoresis | LOINC | TRUE |  | 0.886 | 49,490 |
| 3018997 | Alpha 1 globulin [Mass/volume] in Synovial fluid by Electrophoresis | LOINC | TRUE | g/L | 0.886 | 0 |
| 649315 | Aspartate aminotransferase [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.886 | 0 |
| 3003279 | Alkaline phosphatase.liver [Enzymatic activity/volume] in Serum or Plasma by Heat stability | LOINC | TRUE | U/L | 0.885 | 0 |
| 3024800 | Alpha 1 globulin/Protein.total in Serum or Plasma by Electrophoresis | LOINC | TRUE | % | 0.885 | 455,340 |
| 3042781 | Aspartate aminotransferase [Enzymatic activity/volume] (Maximum value during study) in Serum or Plasma | LOINC | TRUE | U/L | 0.885 | 0 |
| 3015205 | Calcium.ionized [Moles/volume] in Serum or Plasma --5th specimen post XXX challenge | LOINC | TRUE | mmol/L | 0.884 | 0 |
| 3000784 | Alanine aminotransferase [Enzymatic activity/volume] in Body fluid | LOINC | TRUE | U/L | 0.884 | 6,111,260 |
| 645672 | Alanine aminotransferase [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.883 | 0 |
| 3006330 | Alpha 2 globulin/Protein.total in Serum or Plasma by Electrophoresis | LOINC | TRUE | % | 0.881 | 433,330 |
| 3043723 | Beta 1 globulin [Mass/volume] in Serum or Plasma by Electrophoresis | LOINC | TRUE | g/L | 0.880 | 486,640 |
| 3034550 | Alkaline phosphatase.macrohepatic/Alkaline phosphatase.total in Serum or Plasma | LOINC | TRUE | % | 0.880 | 23,920 |
| 3027388 | Alanine aminotransferase [Enzymatic activity/volume] in Serum or Plasma by No addition of P-5'-P | LOINC | TRUE | U/L | 0.878 | 3,425,910 |
| 3000939 | Alpha 2 globulin [Mass/volume] in Synovial fluid by Electrophoresis | LOINC | TRUE | g/L | 0.876 | 0 |
| 645478 | OLANZapine [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.874 | 0 |
| 3029321 | OLANZapine [Moles/volume] in Urine | LOINC | TRUE | nmol/L | 0.873 | 0 |
| 3037466 | Alkaline phosphatase.placental/Alkaline phosphatase.total in Serum or Plasma | LOINC | TRUE | % | 0.873 | 36,740 |
| 3043747 | Beta 2 globulin [Mass/volume] in Serum or Plasma by Electrophoresis | LOINC | TRUE | g/L | 0.873 | 489,520 |
| 36305398 | Aspartate aminotransferase [Enzymatic activity/volume] in Serum or Plasma by No addition of P-5'-P | LOINC | TRUE | U/L | 0.869 | 750,960 |
| 3022893 | Aspartate aminotransferase/Alanine aminotransferase [Enzymatic activity ratio] in Serum or Plasma | LOINC | TRUE | 1 | 0.868 | 4,675,240 |
| 44786740 | Norolanzapine [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.866 | 0 |
| 44787093 | Other cells [#/volume] in Cord blood | LOINC | TRUE | 10*9/L | 0.848 | 0 |
| 40763164 | OLANZapine [Mass/volume] in Blood | LOINC | TRUE | ug/L | 0.840 | 0 |
| 40763006 | OLANZapine [Moles/volume] in Gastric fluid | LOINC | TRUE | nmol/L | 0.836 | 0 |
| 43054874 | Cells [#/volume] in Body fluid | LOINC | TRUE | 10*9/L | 0.828 | 17,590 |
| 3000081 | cloZAPine [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.821 | 0 |
| 3031042 | Nucleated cells [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.820 | 43,730 |
| 3027159 | OXcarbazepine [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.818 | 0 |
| 3049828 | Unidentified cells [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.811 | 0 |
| 3007300 | CD1 cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.809 | 0 |
| 3012544 | pH of Venous blood | LOINC | TRUE | [pH] | 0.806 | 1,537,530 |
| 3031188 | Nonhematic cells [#/volume] in Body fluid | LOINC | TRUE | 10*9/L | 0.803 | 0 |
| 3038908 | pH of Blood product unit | LOINC | TRUE | [pH] | 0.801 | 0 |
| 3026361 | Erythrocytes [#/volume] in Blood | LOINC | TRUE | 10*12/L | 0.800 | 362,010,460 |
| 3009343 | pH of Capillary blood | LOINC | TRUE | [pH] | 0.799 | 682,320 |
| 3018672 | pH of Body fluid | LOINC | TRUE | [pH] | 0.788 | 3,876,790 |
| 1988779 | Acanthocytes/Erythrocytes in Urine sediment by Computer assisted method | LOINC | TRUE | % | 0.782 | 0 |
| 3019977 | pH of Arterial blood | LOINC | TRUE | [pH] | 0.779 | 28,990,570 |
| 1091562 | Acanthocytes [Presence] in Blood | LOINC | TRUE |  | 0.760 | 0 |
| 1616438 | pH of Central venous blood | LOINC | TRUE | [pH] | 0.759 | 0 |
| 3012388 | pH of Mixed venous blood | LOINC | TRUE | [pH] | 0.754 | 409,190 |
| 3030091 | pH of Blood adjusted to patient's actual temperature | LOINC | TRUE | [pH] | 0.749 | 2,047,740 |
| 44816659 | Microcytes/Erythrocytes in Blood | LOINC | TRUE | % | 0.742 | 0 |
| 3041857 | Heinz bodies/Erythrocytes in Blood | LOINC | TRUE | % | 0.738 | 0 |
| 40491344 | Measurement of pH of serum or plasma of fetal blood specimen | SNOMED | TRUE |  | 0.732 | 0 |
| 40485069 | Measurement of pH of plasma of arterial blood specimen at 37 degrees Celsius | SNOMED | TRUE |  | 0.728 | 0 |
| 3019416 | Acanthocytes [Presence] in Blood by Light microscopy | LOINC | TRUE |  | 0.724 | 1,386,300 |
| 3027945 | Reticulocytes/Erythrocytes in Blood | LOINC | TRUE | % | 0.715 | 3,837,440 |
| 3019225 | pH of Specimen | LOINC | TRUE | [pH] | 0.713 | 881,140 |
| 3030171 | Hydrogen ion [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.712 | 0 |
| 3046296 | Heinz bodies/Erythrocytes in Blood by Light microscopy | LOINC | TRUE | % | 0.704 | 0 |
| 42528903 | Erythrocytes.Babesia sp infected/Erythrocytes in Blood | LOINC | TRUE | % | 0.701 | 0 |
| 46235795 | Erythrocytes.hyperchromic/Erythrocytes in Blood by Automated count | LOINC | TRUE | % | 0.700 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3433 | alfa-1 | g/l | g/l | 1630 | 744 | 100% | name+unit+values | 0 | [1.5, 2, 2.3, 2.5, 2.7, 2.8, 3, 3.3, 3.8] |  | A[59] |  |  |  | Alpha 1 globulin [Mass/volume] in Serum or Plasma by Electrophoresis |
| 3434 | alfa-2 | g/l | g/l | 1634 | 745 | 100% | name+unit+values | 0 | [5.2, 5.8, 6.2, 6.5, 6.8, 7.1, 7.5, 8, 8.8] |  | A[177] |  |  |  | Alpha 2 globulin [Mass/volume] in Serum or Plasma by Electrophoresis |
| 3435 | am-afp | u/ml | u/ml | 79 | 75 | 100% | name+unit+values | 1.27 | [3424, 5376, 7839, 9860, 10490, 11800, 13960, 16480, 18820] |  |  | Am-Alfa-1-fetoproteiini | Amniotic fluid |  | Alpha-1-Fetoprotein [Units/volume] in Amniotic fluid |
| 3436 | b-muut | e9/l | e9/l | 3089 | 2107 | 100% | name+unit+values | 0 | [0.3, 0.3, 0.4, 0.4, 0.5, 0.5, 0.6, 0.7, 0.8] |  | N[3089] |  | Blood |  | Other cells [#/volume] in Blood |
| 3437 | e-akantos | % | % | 65 | 57 | 84% | name+unit | 0 |  |  | N[15] |  | Erythrocyte |  | Acanthocytes/100 erythrocytes in Blood |
| 3438 | fp-afos | u/l | u/l | 595 | 339 | 100% | name+unit+values | 0 | [48, 55, 60, 64, 68, 74, 82, 90, 106] |  | A[71] |  | Fasting plasma |  | Alkaline phosphatase [Enzymatic activity/volume] in Serum or Plasma |
| 3439 | fp-alat | u/l | u/l | 1830 | 732 | 100% | name+unit+values | 0 | [15, 17, 20, 22, 25, 29, 35, 42, 58] |  | A[363] |  | Fasting plasma |  | Alanine aminotransferase [Enzymatic activity/volume] in Serum or Plasma |
| 3440 | p-afos | u/l | u/l | 2824237 | 327096 | 99% | name+unit+values | 0.01 | [49, 57, 64, 70, 77, 85, 95, 111, 150] | AF[35,105.01] AM[35.01,105.09] MF[39.52,138.06] MM[59.94,336.21] | N[587189];A[455675];L[10753];H[205274] | P -Alkalinen fosfataasi | Plasma |  | Alkaline phosphatase [Enzymatic activity/volume] in Serum or Plasma |
| 3441 | p-afos |  |  | 30127 | 16070 | 1% | name | 100 |  | AF[35,105] AM[35,105] | N[374];A[3636];L[16];H[29] | P -Alkalinen fosfataasi | Plasma |  | Alkaline phosphatase [Enzymatic activity/volume] in Serum or Plasma |
| 3442 | p-alat | u/l | u/l | 5213295 | 428778 | 97% | name+unit+values | 0.01 | [13, 16, 19, 21, 24, 28, 33, 41, 60] | AF[2.18,35.47] AM[2.22,50.93] MF[3.97,39.33] MM[2.82,41.95] | N[1194494];A[658430];AA[345];L[1125];H[368870];HH[192] | P -Alaniiniaminotransferaasi | Plasma |  | Alanine aminotransferase [Enzymatic activity/volume] in Serum or Plasma |
| 3443 | p-alat |  |  | 149071 | 64729 | 3% | name | 100 |  | AF[2.93,35.16] AM[2.51,50.33] MF[2,39.49] MM[2.8,41.01] | N[31679];A[5797];H[46] | P -Alaniiniaminotransferaasi | Plasma |  | Alanine aminotransferase [Enzymatic activity/volume] in Serum or Plasma |
| 3444 | p-alat. | u/l | u/l | 896 | 626 | 99% | name+unit+values | 0 | [12, 15, 18, 20, 22, 25, 29, 36, 47] |  | A[125] |  | Plasma |  | Alanine aminotransferase [Enzymatic activity/volume] in Serum or Plasma |
| 3445 | p-alat. |  |  | 10 | 8 | 1% | name | 100 |  |  |  |  | Plasma |  | Alanine aminotransferase [Enzymatic activity/volume] in Serum or Plasma |
| 3446 | p-asat | u/l | u/l | 493773 | 147005 | 97% | name+unit+values | 0.01 | [17, 20, 22, 24, 27, 30, 35, 45, 70] | AF[14.88,35] AM[14.88,44.99] MF[14.87,47.95] MM[15,49.21] | N[98292];A[95902];L[8753];H[32318] | P -Aspartaattiaminotransferaasi | Plasma |  | Aspartate aminotransferase [Enzymatic activity/volume] in Serum or Plasma |
| 3447 | p-asat |  |  | 15407 | 7872 | 3% | name | 100 |  | AF[14.86,35] AM[14.91,45] MF[,42.5] MM[15,47.06] | N[477];A[1963];L[603];H[55] | P -Aspartaattiaminotransferaasi | Plasma |  | Aspartate aminotransferase [Enzymatic activity/volume] in Serum or Plasma |
| 3448 | ph(akt) | ph | ph | 16095 | 6589 | 98% | name+unit+values | 0 | [7.34, 7.36, 7.37, 7.38, 7.39, 7.4, 7.41, 7.42, 7.44] |  | N[776] |  |  |  | pH of Blood |
| 3449 | s-afluu | % | % | 94 | 86 | 51% | name+unit+values | 0 | [10.6, 14.1, 19.7, 22.6, 25.3, 32.8, 35.7, 42.1, 46.1] | AF[20,72.86] | A[17];L[17] |  | Serum |  | Alkaline phosphatase.liver/Alkaline phosphatase.total in Serum or Plasma |
| 3450 | s-afluust | u/l | u/l | 3154 | 2531 | 85% | name+unit+values | 0 | [24, 31, 37, 43, 50, 57, 66, 81, 110] | AF[0,69] AM[0,69] | N[905];A[407];H[445] |  | Serum |  | Alkaline phosphatase.liver [Enzymatic activity/volume] in Serum or Plasma |
| 3451 | s-afluust |  |  | 553 | 520 | 15% | name+values | 67.81 | [23, 29, 36, 42, 49, 58, 65, 77, 92] | AF[,69] AM[,69] | N[139];A[17];H[31] |  | Serum |  | Alkaline phosphatase.liver [Enzymatic activity/volume] in Serum or Plasma |
| 3452 | s-afos | iu/l | iu/l | 240 | 188 | 0% | name+unit+values | 0 | [47, 54, 59, 65, 70, 76, 84, 97, 129] |  | N[240] | S -Alkalinen fosfataasi | Serum |  | Alkaline phosphatase [Enzymatic activity/volume] in Serum or Plasma |
| 3453 | s-afos | u/l | u/l | 72425 | 47232 | 98% | name+unit+values | 0 | [49, 57, 63, 69, 75, 81, 90, 103, 128] | AF[35,105] AM[35,105.01] MF[68.33,212.33] | N[26003];A[3763];L[664];H[9192] | S -Alkalinen fosfataasi | Serum |  | Alkaline phosphatase [Enzymatic activity/volume] in Serum or Plasma |
| 3454 | s-afos |  |  | 1161 | 1028 | 2% | name+values | 43.41 | [69, 105, 115, 124, 134, 142, 154, 180, 245] | AF[35.22,106.48] AM[35,105] | N[70];A[244];L[104];H[150] | S -Alkalinen fosfataasi | Serum |  | Alkaline phosphatase [Enzymatic activity/volume] in Serum or Plasma |
| 3455 | s-afp | u/ml | u/ml | 19371 | 6352 | 74% | name+unit+values | 1.2 | [1.8, 2.1, 2.6, 3, 3.6, 4.3, 5.6, 7.8, 22.2] | AF[0,7.38] AM[0,7.67] MF[0,7.99] MM[0,8.49] | N[5339];A[2053];H[1600] | S -Alfa-1-fetoproteiini | Serum |  | Alpha-1-Fetoprotein [Units/volume] in Serum or Plasma |
| 3456 | s-afp | ug/l | ug/l | 2638 | 984 | 10% | name+unit+values | 0.19 | [2, 2, 3, 4, 4, 5, 7, 10, 20] | AF[0,8] AM[0,8] | N[92];A[617];H[32] | S -Alfa-1-fetoproteiini | Serum |  | Alpha-1-Fetoprotein [Mass/volume] in Serum or Plasma |
| 3457 | s-afp/d | u/ml | u/ml | 236 | 232 | 83% | name+unit+values | 0 | [15.1, 17.2, 19.4, 21.7, 23.7, 26.2, 29.3, 33.2, 39.4] |  | N[76] |  | Serum |  | Alpha-1-Fetoprotein [Units/volume] in Serum or Plasma |
| 3458 | s-alat | iu/l | iu/l | 251 | 195 | 0% | name+unit+values | 0 | [13, 16, 17, 20, 22, 24, 28, 34, 56] |  | N[251] | S -Alaniiniaminotransferaasi | Serum |  | Alanine aminotransferase [Enzymatic activity/volume] in Serum or Plasma |
| 3459 | s-alat | u/l | u/l | 367414 | 137876 | 99% | name+unit+values | 0 | [14, 17, 20, 23, 26, 30, 35, 43, 57] | AF[4.39,35.11] AM[3.02,50] MF[7.39,35.77] MM[,49.39] | N[114134];A[3924];L[211];H[69154] | S -Alaniiniaminotransferaasi | Serum |  | Alanine aminotransferase [Enzymatic activity/volume] in Serum or Plasma |
| 3460 | s-alat |  |  | 4778 | 3825 | 1% | name+values | 83.76 | [14, 17, 21, 24, 27, 33, 40, 48, 67] | AF[3.33,35.1] AM[4.88,50] MF[,35] | N[590];A[125];L[40];H[34] | S -Alaniiniaminotransferaasi | Serum |  | Alanine aminotransferase [Enzymatic activity/volume] in Serum or Plasma |
| 3461 | s-alfa-1 | g/l | g/l | 32809 | 14291 | 100% | name+unit+values | 0 | [2.1, 2.4, 2.6, 2.7, 2.9, 3, 3.2, 3.5, 4.1] | AF[2,4.77] AM[2.02,4.83] MF[2.1,5] | N[14715];A[1297];L[404];H[629] |  | Serum |  | Alpha 1 globulin [Mass/volume] in Serum or Plasma by Electrophoresis |
| 3462 | s-alfa-1 |  |  | 57 | 55 | 0% | name | 100 |  | AM[2.1,5] | N[14] |  | Serum |  | Alpha 1 globulin [Mass/volume] in Serum or Plasma by Electrophoresis |
| 3463 | s-alfa-2 | g/l | g/l | 32747 | 14235 | 100% | name+unit+values | 0 | [5.5, 6, 6.3, 6.7, 7, 7.4, 7.8, 8.4, 9.3] | AF[4.73,10.22] AM[4.72,10.27] MF[4.7,10.5] | N[14567];A[1348];L[381];H[730] |  | Serum |  | Alpha 2 globulin [Mass/volume] in Serum or Plasma by Electrophoresis |
| 3464 | s-alfa-2 |  |  | 57 | 55 | 0% | name | 100 |  | AM[4.7,10.5] | N[14] |  | Serum |  | Alpha 2 globulin [Mass/volume] in Serum or Plasma by Electrophoresis |
| 3465 | s-alfa2 | g/l | g/l | 1839 | 1023 | 95% | name+unit+values | 0 | [5.7, 6.3, 6.7, 7, 7.3, 7.6, 8.1, 8.6, 9.4] | AF[2.64,7.87] AM[2.41,7.92] | N[216];A[644] |  | Serum |  | Alpha 2 globulin [Mass/volume] in Serum or Plasma by Electrophoresis |
| 3466 | s-asat | iu/l | iu/l | 247 | 190 | 1% | name+unit+values | 0 | [18, 20, 22, 24, 25, 27, 30, 34, 42] |  | N[247] | S -Aspartaattiaminotransferaasi | Serum |  | Aspartate aminotransferase [Enzymatic activity/volume] in Serum or Plasma |
| 3467 | s-asat | u/l | u/l | 24809 | 16379 | 98% | name+unit+values | 0 | [18, 21, 23, 25, 27, 29, 33, 38, 50] | AF[14.99,35] AM[14.97,44.99] MF[15,36.58] | N[5802];A[573];L[358];H[3771] | S -Aspartaattiaminotransferaasi | Serum |  | Aspartate aminotransferase [Enzymatic activity/volume] in Serum or Plasma |
| 3468 | s-asat |  |  | 206 | 190 | 1% | name+values | 66.02 | [18, 19, 22, 24, 24, 26, 29, 35, 47] | AF[15,35] | N[52];L[13] | S -Aspartaattiaminotransferaasi | Serum |  | Aspartate aminotransferase [Enzymatic activity/volume] in Serum or Plasma |
| 3469 | s-ca(akt) | mmol/l | mmol/l | 98737 | 23109 | 99% | name+unit+values | 0.52 | [1.11, 1.16, 1.18, 1.2, 1.22, 1.24, 1.25, 1.27, 1.31] | AF[1.19,1.34] AM[1.19,1.34] MF[1.19,1.34] MM[1.19,1.34] | N[621];A[37144] |  | Serum |  | Calcium.ionized [Moles/volume] in Serum or Plasma |
| 3470 | s-ca(akt) |  |  | 1035 | 762 | 1% | name | 100 |  | AF[1.18,1.33] AM[1.18,1.33] | A[22] |  | Serum |  | Calcium.ionized [Moles/volume] in Serum or Plasma |
| 3471 | s-ca-akt | mmol/l | mmol/l | 5289 | 2755 | 100% | name+unit+values | 0 | [1.17, 1.2, 1.21, 1.23, 1.24, 1.25, 1.26, 1.28, 1.32] | AF[1,1.5] AM[1,1.5] | A[54] |  | Serum |  | Calcium.ionized [Moles/volume] in Serum or Plasma |
| 3472 | s-ca-akt |  |  | 15 | 14 | 0% | name | 100 |  | AM[1,1.5] |  |  | Serum |  | Calcium.ionized [Moles/volume] in Serum or Plasma |
| 3473 | s-luust | u/l | u/l | 101 | 92 | 100% | name+unit+values | 0 | [20, 24, 26.8, 32.9, 38.4, 41.8, 48.2, 52.9, 63.7] |  | H[8] |  | Serum |  | Alkaline phosphatase.liver [Enzymatic activity/volume] in Serum or Plasma |
| 3474 | s-olants | nmol/l | nmol/l | 4375 | 1714 | 87% | name+unit+values | 0.07 | [53, 75, 97, 119, 142, 166, 195, 235, 289] | AF[63.12,253.68] AM[59.05,240.92] | N[815];A[776];L[206];H[239] | S -Olantsapiini | Serum |  | Olanzapine [Moles/volume] in Serum or Plasma |
| 3475 | s-olants |  |  | 647 | 391 | 13% | name+values | 34.47 | [61, 87, 114, 135, 159, 188, 219, 262, 324] | AF[63.79,255.95] AM[64.74,258.95] | N[27];A[184];L[21];H[40] | S -Olantsapiini | Serum |  | Olanzapine [Moles/volume] in Serum or Plasma |
| 3476 | s-ph(akt) | ph | ph | 116414 | 29619 | 99% | name+unit+values | 0.44 | [7.34, 7.36, 7.38, 7.39, 7.4, 7.41, 7.42, 7.43, 7.45] |  | N[1883] |  | Serum |  | pH of Serum or Plasma |
| 3477 | s-ph(akt) |  |  | 1357 | 1036 | 1% | name | 100 |  |  | N[10] |  | Serum |  | pH of Serum or Plasma |

