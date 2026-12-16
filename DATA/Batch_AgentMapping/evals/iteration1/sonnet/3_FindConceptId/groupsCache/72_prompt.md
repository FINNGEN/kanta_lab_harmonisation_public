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
Here is group 72.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3028009 | Chlamydia trachomatis IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 1.000 | 0 |
| 3013924 | Clostridium tetani IgG Ab [Units/volume] in Serum | LOINC | TRUE |  | 1.000 | 0 |
| 3003966 | Gliadin IgG Ab [Units/volume] in Serum | LOINC | TRUE | [arb'U]/L | 1.000 | 72,770 |
| 3049804 | Myeloperoxidase IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 1.000 | 23,810 |
| 3009445 | Proteinase 3 Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 1.000 | 103,140 |
| 3052912 | Proteinase 3 IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 1.000 | 13,420 |
| 3006310 | Chlamydia trachomatis C IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.991 | 0 |
| 3014300 | Beta 2 glycoprotein 1 IgM Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.986 | 391,760 |
| 3018658 | Beta 2 glycoprotein 1 IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.984 | 195,350 |
| 3015635 | Cytomegalovirus IgM Ab [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[arb'U]/L | 0.980 | 367,900 |
| 3037820 | Gliadin IgA Ab [Units/volume] in Serum | LOINC | TRUE | [arb'U]/L | 0.977 | 78,960 |
| 3010130 | Cytomegalovirus IgG Ab [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[arb'U]/L | 0.975 | 43,880 |
| 3017839 | Chlamydia sp IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.971 | 13,580 |
| 3016472 | Cytomegalovirus Ab [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.970 | 19,510 |
| 3001660 | Gliadin IgM Ab [Units/volume] in Serum | LOINC | TRUE | [arb'U]/L | 0.969 | 0 |
| 3017726 | Gliadin Ab [Units/volume] in Serum | LOINC | TRUE | [arb'U]/L | 0.969 | 8,710 |
| 3016816 | Cytomegalovirus IgG Ab [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.969 | 495,280 |
| 36031415 | Gliadin IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.965 | 0 |
| 3017965 | Chlamydia trachomatis IgM Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.965 | 0 |
| 3035697 | Chlamydia trachomatis IgG Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.963 | 0 |
| 40761804 | Gliadin peptide IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.962 | 214,350 |
| 3051669 | Proteinase 3 Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.961 | 243,660 |
| 3007402 | Chlamydia trachomatis B IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.960 | 0 |
| 3014784 | Chlamydia trachomatis IgA Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.959 | 0 |
| 3015468 | Gliadin IgG Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | [arb'U]/L | 0.959 | 143,310 |
| 3039805 | Beta 2 glycoprotein 1 Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.957 | 0 |
| 3044355 | Beta 2 glycoprotein 1 IgG Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.956 | 31,050 |
| 3008817 | Chlamydia trachomatis C IgM Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.953 | 0 |
| 44786763 | Proteinase 3 IgG Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.950 | 23,720 |
| 3004220 | Chlamydia trachomatis Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.949 | 0 |
| 1616672 | Myeloperoxidase IgG Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.949 | 0 |
| 3046171 | Beta 2 glycoprotein 1 IgM Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.948 | 30,940 |
| 723473 | SARS-CoV-2 (COVID-19) IgA Ab [Presence] in Serum or Plasma by Immunoassay | LOINC | TRUE |  | 0.946 | 28,850 |
| 3042951 | Complement C1q Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.946 | 8,030 |
| 3003526 | Cytomegalovirus IgM Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | 1 | 0.945 | 167,190 |
| 3045439 | Clostridium tetani toxoid Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.945 | 22,900 |
| 3015174 | Gliadin IgA Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | [arb'U]/L | 0.945 | 138,440 |
| 40761803 | Gliadin peptide IgA Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.944 | 250,340 |
| 1091424 | SARS-CoV-2 (COVID-19) IgG Ab [Presence] in Specimen | LOINC | TRUE |  | 0.944 | 0 |
| 3023150 | Myeloperoxidase Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.943 | 97,590 |
| 723474 | SARS-CoV-2 (COVID-19) IgG Ab [Presence] in Serum or Plasma by Immunoassay | LOINC | TRUE |  | 0.943 | 820,670 |
| 3041375 | Cytomegalovirus IgG Ab avidity [Ratio] in Serum or Plasma by Immunoassay | LOINC | TRUE | % | 0.939 | 3,850 |
| 3022639 | Chlamydia trachomatis D+K IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.938 | 0 |
| 3009594 | Cytomegalovirus Ab [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[arb'U]/L | 0.937 | 0 |
| 1988545 | Gliadin IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.936 | 0 |
| 3005356 | Cytomegalovirus IgG Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.935 | 231,800 |
| 40759658 | Beta 2 glycoprotein 1 Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.933 | 0 |
| 3004688 | Chlamydia sp IgM Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.932 | 0 |
| 3018786 | Clostridium tetani toxoid IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.930 | 9,740 |
| 3030907 | Chlamydia sp IgG Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.930 | 91,700 |
| 647180 | Proteinase 3 Ab [Measurement] in Serum | LOINC | FALSE |  | 0.927 | 0 |
| 3003620 | Chlamydia sp IgA Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.927 | 0 |
| 3006454 | Hantavirus puumala IgM Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.926 | 0 |
| 3034959 | Clostridium tetani toxoid Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.925 | 4,640 |
| 40766265 | Proteinase 3 Ab [Units/volume] in Body fluid | LOINC | TRUE | 10*3.[arb'U]/L | 0.923 | 0 |
| 3039183 | Clostridium tetani toxoid IgG Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.923 | 39,120 |
| 1988317 | Clostridium tetani toxoid IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.922 | 0 |
| 3000194 | Beta 2 glycoprotein 1 IgA Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.922 | 208,680 |
| 3012887 | Cytomegalovirus IgG Ab [Presence] in Serum or Plasma by Immunoassay | LOINC | TRUE |  | 0.922 | 145,060 |
| 3007471 | Hantavirus puumala IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.922 | 0 |
| 646206 | Clostridium tetani IgG Ab [Measurement] in Serum | LOINC | FALSE |  | 0.921 | 0 |
| 723479 | SARS-CoV-2 (COVID-19) IgG+IgM Ab [Presence] in Serum or Plasma by Immunoassay | LOINC | TRUE |  | 0.920 | 44,210 |
| 645451 | Clostridium tetani Ab [Measurement] in Serum | LOINC | FALSE |  | 0.916 | 0 |
| 1988202 | SARS-CoV-2 (COVID-19) S protein IgG Ab [Presence] in Serum or Plasma by Immunoassay | LOINC | TRUE |  | 0.916 | 0 |
| 3013332 | Cytomegalovirus IgM Ab [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.916 | 30,930 |
| 3003185 | Cytomegalovirus IgG Ab [Units/volume] in Serum or Plasma by Immunofluorescence | LOINC | TRUE | 10*3.[arb'U]/L | 0.914 | 70,840 |
| 3038436 | Cytomegalovirus IgM Ab [Units/volume] in Body fluid | LOINC | TRUE | 10*3.[arb'U]/L | 0.913 | 30,100 |
| 3033147 | SARS coronavirus IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.913 | 0 |
| 586521 | SARS-CoV-2 (COVID-19) IgA Ab [Presence] in Serum, Plasma or Blood by Rapid immunoassay | LOINC | TRUE |  | 0.910 | 0 |
| 3049398 | Myeloperoxidase Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.910 | 249,390 |
| 40761864 | Clostridium tetani toxoid IgG Ab [Units/volume] in Serum by Immunofluorescence | LOINC | TRUE | 10*3.[iU]/L | 0.909 | 0 |
| 3045305 | Beta 2 glycoprotein 1 IgA Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.909 | 15,780 |
| 3021990 | Hantavirus puumala IgG+IgM Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.903 | 0 |
| 3020319 | Cytomegalovirus Ag [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.903 | 0 |
| 648849 | Myeloperoxidase IgG Ab [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.902 | 0 |
| 723475 | SARS-CoV-2 (COVID-19) IgM Ab [Presence] in Serum or Plasma by Immunoassay | LOINC | TRUE |  | 0.901 | 137,630 |
| 3020378 | Complement C1q Ag [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.900 | 0 |
| 3005596 | Cytomegalovirus Ab [Presence] in Serum by Latex agglutination | LOINC | TRUE |  | 0.899 | 0 |
| 42868446 | Proteinase 3 IgG Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.898 | 0 |
| 706181 | SARS-CoV-2 (COVID-19) IgG Ab [Presence] in Serum, Plasma or Blood by Rapid immunoassay | LOINC | TRUE |  | 0.897 | 39,930 |
| 40766183 | Gliadin peptide IgA Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.895 | 39,580 |
| 648299 | SARS-CoV-2 (COVID-19) IgA Ab [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.894 | 0 |
| 757686 | SARS-CoV-2 (COVID-19) IgA+IgM [Presence] in Serum or Plasma by Immunoassay | LOINC | TRUE |  | 0.894 | 0 |
| 3965091 | Gliadin peptide IgA+IgG Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.893 | 0 |
| 40766189 | Gliadin peptide IgG Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.893 | 32,790 |
| 645395 | Cytomegalovirus Ab [Measurement] in Serum | LOINC | FALSE |  | 0.892 | 0 |
| 586515 | SARS-CoV-2 (COVID-19) Ab [Presence] in Serum or Plasma by Immunoassay | LOINC | TRUE |  | 0.891 | 132,670 |
| 40766042 | Proteinase 3 Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.891 | 9,080 |
| 3007982 | Cytomegalovirus IgM Ab [Titer] in Serum or Plasma | LOINC | TRUE | 1 | 0.890 | 1,990 |
| 3034068 | SARS coronavirus IgG Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.890 | 0 |
| 3019331 | Cytomegalovirus Ab [Units/volume] in Serum or Plasma by Immunofluorescence | LOINC | TRUE | 10*3.[arb'U]/L | 0.890 | 0 |
| 37208998 | Cytomegalovirus antibody presence in serum | SNOMED | TRUE |  | 0.889 | 0 |
| 3001145 | Cytomegalovirus IgM Ab [Presence] in Serum or Plasma by Immunoassay | LOINC | TRUE |  | 0.887 | 65,240 |
| 3046276 | Cytomegalovirus IgM Ab [Units/volume] in Body fluid by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.886 | 0 |
| 3038184 | Cytomegalovirus IgG Ab [Interpretation] in Serum or Plasma | LOINC | TRUE |  | 0.886 | 34,310 |
| 649568 | Cytomegalovirus IgG Ab avidity [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.886 | 0 |
| 40762899 | Cytomegalovirus Ab [Presence] in Serum or Plasma by Latex agglutination | LOINC | TRUE |  | 0.884 | 0 |
| 3017918 | Cytomegalovirus IgG Ab [Titer] in Serum or Plasma | LOINC | TRUE | 1 | 0.882 | 5,060 |
| 646518 | Clostridium tetani toxoid Ab [Measurement] in Serum | LOINC | FALSE |  | 0.882 | 0 |
| 3049792 | Myeloperoxidase [Units/volume] in Serum | LOINC | TRUE | [iU]/L | 0.881 | 5,640 |
| 3016096 | Mushroom IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.880 | 0 |
| 649025 | Cytomegalovirus IgG Ab [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.880 | 0 |
| 3035544 | Cardiolipin IgG Ab [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[arb'U]/L | 0.878 | 754,590 |
| 3037492 | Cardiolipin IgM Ab [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[arb'U]/L | 0.877 | 759,510 |
| 3032981 | Cytomegalovirus IgM Ab [Presence] in Serum or Plasma by Immunofluorescence | LOINC | TRUE |  | 0.873 | 28,920 |
| 3030063 | Clostridium tetani IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.872 | 1,620 |
| 3011307 | Candida albicans IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.867 | 34,130 |
| 21494260 | Myeloperoxidase IgG Ab [Presence] in Serum or Plasma by Immunoassay | LOINC | TRUE |  | 0.862 | 0 |
| 40760109 | Toxoplasma gondii IgG Ab avidity [Ratio] in Serum by Immunoassay | LOINC | TRUE | % | 0.862 | 0 |
| 36661372 | SARS-CoV-2 (COVID-19) IgA Ab [Titer] in Serum or Plasma by Immunofluorescence | LOINC | TRUE | 1 | 0.861 | 0 |
| 3024278 | Neutrophil IgM Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.861 | 0 |
| 3016803 | Platelet IgM Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.860 | 0 |
| 40766264 | Myeloperoxidase Ab [Units/volume] in Body fluid | LOINC | TRUE | 10*3.[arb'U]/L | 0.860 | 0 |
| 3002140 | Complement C1q [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.860 | 31,520 |
| 3019805 | Aspergillus fumigatus IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.859 | 6,010 |
| 21492711 | Cytomegalovirus IgG Ab avidity [Presence] in Serum or Plasma by Immunoassay | LOINC | TRUE |  | 0.859 | 0 |
| 646428 | Myeloperoxidase Ab [Measurement] in Serum | LOINC | FALSE |  | 0.859 | 0 |
| 42868544 | Hantavirus puumala IgM Ab [Presence] in Serum or Plasma by Immunofluorescence | LOINC | TRUE |  | 0.857 | 0 |
| 649469 | Hantavirus puumala IgG Ab [Measurement] in Serum | LOINC | FALSE |  | 0.856 | 0 |
| 3039361 | Rubella virus IgG Ab avidity [Ratio] in Serum by Immunoassay | LOINC | TRUE | % | 0.852 | 4,730 |
| 3019646 | Candida sp IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.852 | 1,210 |
| 645971 | Hantavirus puumala IgM Ab [Measurement] in Serum | LOINC | FALSE |  | 0.852 | 0 |
| 42868545 | Hantavirus puumala IgG Ab [Presence] in Serum or Plasma by Immunofluorescence | LOINC | TRUE |  | 0.851 | 0 |
| 3020955 | Proteinase 3 [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.850 | 10,500 |
| 3022917 | Fusarium moniliforme IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.848 | 0 |
| 3020999 | Complement C1q Ag [Moles/volume] in Serum or Plasma | LOINC | TRUE |  | 0.848 | 13,080 |
| 645601 | Beta 2 glycoprotein 1 Ab [Measurement] in Serum | LOINC | FALSE |  | 0.847 | 0 |
| 36304336 | Complement C1q.functional [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[arb'U]/L | 0.847 | 0 |
| 3002102 | Aspergillus sp IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.847 | 8,020 |
| 3020002 | Candida albicans IgG4 Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.846 | 0 |
| 37173653 | Puumala virus IgG antibody in serum immunoassay qualitative result | SNOMED | TRUE |  | 0.844 | 0 |
| 3003679 | Fusarium solani IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.843 | 0 |
| 3004996 | Hantavirus hantaan IgM Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.842 | 0 |
| 3013766 | Candida albicans IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.841 | 55,470 |
| 44790027 | Cytomegalovirus IgG (immunoglobulin G) avidity test | SNOMED | TRUE |  | 0.841 | 0 |
| 40759271 | Candida albicans IgM Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.840 | 0 |
| 3014504 | Hantavirus hantaan IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.838 | 0 |
| 44805228 | Proteinase 3 IgG antibody measurement | SNOMED | TRUE |  | 0.838 | 0 |
| 3012447 | Hantavirus puumala IgG Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.836 | 0 |
| 1259794 | Measles virus IgG Ab avidity [Ratio] in Serum by Immunoassay | LOINC | TRUE |  | 0.836 | 0 |
| 3041700 | Complement C1q Ab [Presence] in Serum | LOINC | TRUE |  | 0.835 | 10,940 |
| 37208685 | Proteinase 3 antibody arbitrary concentration in serum | SNOMED | TRUE |  | 0.833 | 0 |
| 3016012 | Hantavirus puumala IgM Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.831 | 0 |
| 3022870 | Complement C1q Ag [Units/volume] in Serum or Plasma by Raji cell assay | LOINC | TRUE | 10*3.[arb'U]/L | 0.831 | 0 |
| 3037057 | Hantavirus IgM Ab [Units/volume] in Serum | LOINC | TRUE | 1 | 0.830 | 0 |
| 645653 | Toxoplasma gondii IgG Ab avidity [Measurement] in Serum | LOINC | FALSE |  | 0.824 | 0 |
| 3025552 | Complement C1 esterase inhibitor free IgG Ab [Mass/volume] in Serum or Plasma | LOINC | TRUE |  | 0.823 | 0 |
| 3006164 | Hantavirus hantaan Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.823 | 0 |
| 3964760 | Hantavirus puumala IgM Ab [Presence] in Serum or Plasma by Line blot | LOINC | TRUE |  | 0.820 | 0 |
| 3034557 | Hantavirus IgG Ab [Units/volume] in Serum | LOINC | TRUE | 1 | 0.819 | 0 |
| 3032256 | Immune complex.IgG [Units/volume] in Serum or Plasma by C1q binding assay | LOINC | TRUE | 10*3.[arb'U]/L | 0.817 | 0 |
| 3006448 | Complement C1 esterase inhibitor bound IgG Ab [Mass/volume] in Serum or Plasma | LOINC | TRUE |  | 0.813 | 0 |
| 3966530 | Hantavirus puumala IgG Ab [Presence] in Serum or Plasma by Line blot | LOINC | TRUE |  | 0.810 | 0 |
| 21494568 | Epstein Barr virus capsid IgG Ab avidity [Ratio] in Serum by Immunoassay | LOINC | TRUE | % | 0.809 | 0 |
| 3046902 | Cytomegalovirus IgG Ab [Ratio] in Serum or Plasma --1st specimen/2nd specimen | LOINC | TRUE |  | 0.797 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1958 | p-b2gpabg | u/ml | u/ml | 3972 | 3168 | 37% | name+unit+values | 3.37 | [1, 1, 1, 1, 1, 2, 2, 3, 11] | AF[0,10.01] AM[0,10] MF[,10] MM[,10] | N[1528];A[222];H[182] | P -Beeta-2-glykoproteiini, IgG-vasta-aineet | Plasma |  | Beta-2-glycoprotein 1 IgG Ab [Units/volume] in Serum or Plasma |
| 1959 | p-b2gpabg |  |  | 6623 | 5528 | 62% | name+values | 98.85 | [1, 1, 1, 2, 2, 2, 3, 4, 22] | AF[0,10.02] AM[0,10.04] MF[,10.48] MM[,10] | N[2286];A[43];H[42] | P -Beeta-2-glykoproteiini, IgG-vasta-aineet | Plasma |  | Beta-2-glycoprotein 1 IgG Ab [Units/volume] in Serum or Plasma |
| 1960 | p-c1qabg | u/ml | u/ml | 99 | 50 | 32% | name+unit | 3.03 |  |  | N[11];A[26];H[47] | P-Komplementti C1q, IgG-vasta-aineet | Plasma |  | Complement C1q IgG Ab [Units/volume] in Serum or Plasma |
| 1961 | p-c1qabg |  |  | 207 | 194 | 68% | name | 95.65 |  |  | N[40] | P-Komplementti C1q, IgG-vasta-aineet | Plasma |  | Complement C1q IgG Ab [Units/volume] in Serum or Plasma |
| 1962 | s-agaabg |  |  | 12 | 12 | 100% | name | 50 |  |  |  | S -Gliadiini, IgG-vasta-aineet | Serum |  | Gliadin IgG Ab [Units/volume] in Serum |
| 1963 | s-b2gpabg | u/ml | u/ml | 383 | 307 | 15% | name+unit+values | 17.23 | [1, 1, 1, 1, 2, 2, 4, 9, 26] |  | N[55];A[67] | S -Beeta-2-glykoproteiini, IgG-vasta-aineet | Serum |  | Beta-2-glycoprotein 1 IgG Ab [Units/volume] in Serum |
| 1964 | s-b2gpabg |  |  | 2112 | 1894 | 83% | name | 97.16 |  | AF[0,8.02] AM[0,8.05] | N[21];A[13] | S -Beeta-2-glykoproteiini, IgG-vasta-aineet | Serum |  | Beta-2-glycoprotein 1 IgG Ab [Units/volume] in Serum |
| 1965 | s-b2gpabm | u/ml | u/ml | 111 | 95 | 10% | name+unit | 57.66 |  |  | A[46] | S -Beeta-2-glykoproteiini, IgM-vasta-aineet | Serum |  | Beta-2-glycoprotein 1 IgM Ab [Units/volume] in Serum |
| 1966 | s-b2gpabm |  |  | 1017 | 893 | 90% | name | 98.92 |  | AF[0,7] AM[0,7] | N[18];A[11] | S -Beeta-2-glykoproteiini, IgM-vasta-aineet | Serum |  | Beta-2-glycoprotein 1 IgM Ab [Units/volume] in Serum |
| 1967 | s-chtrabg | u/ml | u/ml | 795 | 761 | 36% | name+unit+values | 0.13 | [0.1, 0.1, 0.1, 0.1, 0.1, 5.2, 7, 11.2, 24.6] | AF[,17.77] AM[,17.77] | N[170];H[110] | S -Chlamydia trachomatis, IgG-vasta-aineet | Serum |  | Chlamydia trachomatis IgG Ab [Units/volume] in Serum |
| 1968 | s-clclabg |  |  | 7 | 7 | 100% | name | 100 |  |  |  |  | Serum |  | Chlamydia IgG Ab [Units/volume] in Serum |
| 1969 | s-clteab | iu/ml | iu/ml | 520 | 443 | 69% | name+unit+values | 0 | [0.28, 0.6, 0.8, 0.98, 1.3, 1.6, 2, 2.7, 3.7] | AF[0.06,5] | N[205];A[12];L[11] | S -Clostridium tetani, vasta-aineet | Serum |  | Clostridium tetani Ab [Units/volume] in Serum |
| 1970 | s-clteab |  |  | 146 | 130 | 19% | name | 60.96 |  |  | N[28];A[15] | S -Clostridium tetani, vasta-aineet | Serum |  | Clostridium tetani Ab [Units/volume] in Serum |
| 1971 | s-clteabg |  |  | 45 | 43 | 26% | name | 40 |  |  | A[8] |  | Serum |  | Clostridium tetani IgG Ab [Units/volume] in Serum |
| 1972 | s-cmvab |  |  | 16285 | 10934 | 100% | name | 100 |  |  | N[3020];A[32] | S -Cytomegalovirus, vasta-aineet | Serum |  | Cytomegalovirus Ab [Presence] in Serum |
| 1973 | s-cmvabg | au/ml | au/ml | 3539 | 2763 | 21% | name+unit+values | 0 | [50, 84, 110, 130, 150, 170, 190, 210, 230] |  | N[1222] | S -Cytomegalovirus, IgG-vasta-aineet | Serum |  | Cytomegalovirus IgG Ab [Units/volume] in Serum |
| 1974 | s-cmvabg | u/ml | u/ml | 2900 | 2236 | 17% | name+unit+values | 0 | [58, 80, 93, 102, 112, 122, 132, 144, 160] | AF[0,12] AM[0,12] | N[26];A[896];H[203] | S -Cytomegalovirus, IgG-vasta-aineet | Serum |  | Cytomegalovirus IgG Ab [Units/volume] in Serum |
| 1975 | s-cmvabg |  |  | 8606 | 5765 | 51% | name+values | 96.6 | [25.9, 45.6, 65.7, 76.6, 85.4, 94, 100, 130, 180] | AF[0,11.85] AM[0,12] | N[1898];A[391];H[35] | S -Cytomegalovirus, IgG-vasta-aineet | Serum |  | Cytomegalovirus IgG Ab [Units/volume] in Serum |
| 1976 | s-cmvabgs |  |  | 39 | 37 | 100% | name | 100 |  |  |  |  | Serum |  | Cytomegalovirus IgG Ab [Presence] in Serum |
| 1977 | s-cmvabm | u/ml | u/ml | 237 | 192 | 1% | name+unit+values | 0 | [6.02, 7.72, 8.49, 10.4, 13.8, 19, 22, 28, 53] |  | N[6];A[89];H[12] | S -Cytomegalovirus, IgM-vasta-aineet | Serum |  | Cytomegalovirus IgM Ab [Units/volume] in Serum |
| 1978 | s-cmvabm |  |  | 15679 | 10703 | 99% | name+values | 99.04 | [5.28, 6.22, 7.2, 8.45, 9.58, 11.6, 14.4, 20.1, 29.5] | AF[0,18] | N[2826];A[532] | S -Cytomegalovirus, IgM-vasta-aineet | Serum |  | Cytomegalovirus IgM Ab [Units/volume] in Serum |
| 1979 | s-cmvavi |  |  | 5319 | 4058 | 98% | name+values | 85.34 | [0.584, 3, 65, 79.9, 84, 87, 89, 91, 94] |  | N[2713] | S -Cytomegalovirus, vasta-aineet, aviditeetti | Serum |  | Cytomegalovirus IgG Ab avidity [Ratio] in Serum |
| 1980 | s-cv19aba |  |  | 270 | 241 | 100% | name | 100 |  |  | N[231] | S -COVID-19 -koronavirustauti, IgA-vasta-aineet | Serum |  | SARS-CoV-2 (COVID-19) IgA Ab [Presence] in Serum |
| 1981 | s-cv19abg |  |  | 1278 | 1111 | 100% | name | 100 |  |  | N[311];A[34] | S -COVID-19 -koronavirustauti, IgG-vasta-aineet | Serum |  | SARS-CoV-2 (COVID-19) IgG Ab [Presence] in Serum |
| 1982 | s-dgpaba | eliau/ml | eliau/ml | 2482 | 2405 | 32% | name+unit+values | 0 | [0.4, 0.5, 0.7, 0.8, 1, 1.2, 1.5, 2, 3.2] | AF[,7] AM[,7] MF[,7] MM[,7] | H[87] | S -Gliadiinipeptidit, deamidoidut, IgA-vasta-aineet | Serum |  | Deamidated gliadin peptide IgA Ab [Units/volume] in Serum |
| 1983 | s-dgpaba | u/ml | u/ml | 1026 | 962 | 13% | name+unit+values | 0.1 | [0.4, 0.7, 0.8, 1.1, 1.3, 1.9, 3.7, 8, 15] | AF[0,7] AM[0,7] MF[,7] MM[0,7] | N[347];A[140];H[77] | S -Gliadiinipeptidit, deamidoidut, IgA-vasta-aineet | Serum |  | Deamidated gliadin peptide IgA Ab [Units/volume] in Serum |
| 1984 | s-dgpaba |  |  | 4046 | 3796 | 52% | name+values | 96.17 | [0.8, 1.5, 7, 9, 14, 22, 32, 61, 157] | AF[0,9.49] AM[0,8.1] MF[0,8.18] MM[,7] | N[664];A[61];H[15] | S -Gliadiinipeptidit, deamidoidut, IgA-vasta-aineet | Serum |  | Deamidated gliadin peptide IgA Ab [Units/volume] in Serum |
| 1985 | s-dgpabg | eliau/ml | eliau/ml | 1023 | 976 | 7% | name+unit+values | 0 | [0.4, 0.4, 0.5, 0.6, 0.7, 0.9, 1.3, 1.8, 4.4] | AF[,7] AM[,7] MF[,7] | H[67] | S -Gliadiinipeptidit, deamidoidut, IgG-vasta-aineet | Serum |  | Deamidated gliadin peptide IgG Ab [Units/volume] in Serum |
| 1986 | s-dgpabg | u/ml | u/ml | 513 | 443 | 4% | name+unit+values | 0.19 | [0.6, 0.9, 1.6, 6, 9, 11, 15, 27, 47] | AF[0,7] AM[0,7] MF[,7] | N[82];A[222];H[58] | S -Gliadiinipeptidit, deamidoidut, IgG-vasta-aineet | Serum |  | Deamidated gliadin peptide IgG Ab [Units/volume] in Serum |
| 1987 | s-dgpabg |  |  | 12350 | 11461 | 85% | name+values | 95.94 | [2, 3, 6, 9, 12, 17, 23, 33, 75] | AF[0,8.13] AM[0,8.2] MF[0,7.59] MM[0,8.31] | N[1371];A[94];H[7] | S -Gliadiinipeptidit, deamidoidut, IgG-vasta-aineet | Serum |  | Deamidated gliadin peptide IgG Ab [Units/volume] in Serum |
| 1988 | s-fumoabg |  |  | 6 | 6 | 100% | name | 100 |  |  |  |  | Serum |  | Fungus IgG Ab [Units/volume] in Serum |
| 1989 | s-mpoabg | iu/ml | iu/ml | 2211 | 372 | 11% | name+unit+values | 0 | [3.9, 5.1, 6.4, 8.1, 10, 14, 21, 33, 53] | AF[,3.5] AM[,3.5] | N[36];A[1311];H[754] | S -Myeloperoksidaasi, IgG-vasta-aineet | Serum |  | Myeloperoxidase IgG Ab [Units/volume] in Serum |
| 1990 | s-mpoabg | u/ml | u/ml | 16 | 16 | 0% | name+unit | 0 |  |  |  | S -Myeloperoksidaasi, IgG-vasta-aineet | Serum |  | Myeloperoxidase IgG Ab [Units/volume] in Serum |
| 1991 | s-mpoabg |  |  | 18247 | 13480 | 89% | name+values | 97.65 | [4.2, 5.7, 7.8, 10, 12, 15, 22, 32, 58] | AF[0,3.5] AM[0,3.5] MF[,3.5] MM[,3.5] | N[6886];A[467];H[47] | S -Myeloperoksidaasi, IgG-vasta-aineet | Serum |  | Myeloperoxidase IgG Ab [Units/volume] in Serum |
| 1992 | s-mpoabgk | iu/ml | iu/ml | 7 | 6 | 12% | name+unit | 14.29 |  |  |  |  | Serum |  | Myeloperoxidase IgG Ab [Units/volume] in Serum |
| 1993 | s-mpoabgk |  |  | 49 | 44 | 88% | name | 100 |  |  | N[13] |  | Serum |  | Myeloperoxidase IgG Ab [Units/volume] in Serum |
| 1994 | s-pr3ab | iu/ml | iu/ml | 3550 | 490 | 11% | name+unit+values | 0 | [2.5, 3.9, 5.8, 8.1, 12, 18, 27, 41, 71] | AF[,2] AM[,2] MF[,2] MM[,2] | N[36];A[2261];H[1119] | S -Proteinaasi 3, vasta-aineet | Serum |  | Proteinase 3 Ab [Units/volume] in Serum |
| 1995 | s-pr3ab | u/ml | u/ml | 809 | 147 | 3% | name+unit+values | 11.37 | [2.5, 3.9, 6, 8, 11, 17, 23, 33, 57] | AF[0,2] AM[0,2] | A[670];H[19] | S -Proteinaasi 3, vasta-aineet | Serum |  | Proteinase 3 Ab [Units/volume] in Serum |
| 1996 | s-pr3ab |  |  | 27909 | 20180 | 86% | name+values | 96.66 | [2.6, 3.6, 5.2, 7.1, 10, 16, 27, 44, 67] | AF[0,2] AM[0,2] MF[0,2] MM[0,2] | N[7964];A[1033];H[61] | S -Proteinaasi 3, vasta-aineet | Serum |  | Proteinase 3 Ab [Units/volume] in Serum |
| 1997 | s-pr3abg | iu/ml | iu/ml | 54 | 23 | 6% | name+unit | 0 |  | AF[,2] | A[35];H[12] |  | Serum |  | Proteinase 3 IgG Ab [Units/volume] in Serum |
| 1998 | s-pr3abg |  |  | 788 | 744 | 94% | name | 98.6 |  | AF[,2] AM[,2] | N[6];H[9] |  | Serum |  | Proteinase 3 IgG Ab [Units/volume] in Serum |
| 1999 | s-pr3abgk | iu/ml | iu/ml | 18 | 15 | 23% | name+unit | 0 |  |  |  |  | Serum |  | Proteinase 3 IgG Ab [Units/volume] in Serum |
| 2000 | s-pr3abgk |  |  | 59 | 58 | 77% | name | 100 |  |  | N[13] |  | Serum |  | Proteinase 3 IgG Ab [Units/volume] in Serum |
| 2001 | s-puumabg |  |  | 5672 | 5147 | 98% | name+values | 93.48 | [0.11, 0.16, 0.19, 0.24, 0.3, 0.37, 0.53, 1.15, 3.05] |  | N[875];A[203];H[61] | S -Puumala-virus, IgG-vasta-aineet | Serum |  | Puumala virus IgG Ab [Units/volume] in Serum |
| 2002 | s-puumabm |  |  | 6048 | 5450 | 100% | name+values | 94.26 | [0.22, 0.28, 0.32, 0.37, 0.4, 0.5, 0.64, 1.08, 3.65] |  | N[822];A[236];AA[9];H[74] | S -Puumala-virus, IgM-vasta-aineet | Serum |  | Puumala virus IgM Ab [Units/volume] in Serum |
| 2003 | s-puumabo |  |  | 3123 | 2713 | 100% | name | 100 |  |  | N[230];A[142] | S -Puumala-virus, IgM-vasta-aineet (kval) | Serum |  | Puumala virus IgM Ab [Presence] in Serum |
| 2004 | smpoabg |  |  | 11 | 11 | 100% | name | 100 |  |  |  |  |  |  | Myeloperoxidase IgG Ab [Units/volume] in Serum |

