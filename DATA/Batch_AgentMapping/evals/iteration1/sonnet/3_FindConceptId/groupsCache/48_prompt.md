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
Here is group 48.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3030408 | 3-Methoxytyramine [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 1.000 | 0 |
| 3009035 | Cobalamin (Vitamin B12) [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 1.000 | 175,910 |
| 3026725 | Estradiol (E2) [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 1.000 | 50,210 |
| 3026910 | Gamma glutamyl transferase [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 1.000 | 38,093,470 |
| 3016436 | Lactate dehydrogenase [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE |  | 1.000 | 11,396,950 |
| 3024666 | Lithium [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 1.000 | 1,203,420 |
| 3009214 | Lutropin [Units/volume] in Serum or Plasma | LOINC | TRUE | [iU]/L | 1.000 | 2,042,340 |
| 3003329 | Lymphocytes/Leukocytes in Synovial fluid | LOINC | TRUE | % | 1.000 | 50,660 |
| 3017115 | Methotrexate [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 1.000 | 34,460 |
| 3018418 | pH of Serum or Plasma | LOINC | TRUE | [pH] | 1.000 | 2,714,570 |
| 3003458 | Phosphate [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 1.000 | 2,606,590 |
| 3023709 | Somatotropin [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 1.000 | 815,480 |
| 3036535 | Thyroglobulin [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 1.000 | 473,520 |
| 3014620 | Thyroxine (T4) [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 1.000 | 16,320 |
| 3008304 | Triiodothyronine (T3) [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 1.000 | 8,360 |
| 3036566 | Thyroxine binding globulin [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 1.000 | 0 |
| 3035509 | Tobramycin [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 1.000 | 94,320 |
| 3021337 | Troponin I.cardiac [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 1.000 | 16,525,740 |
| 3019800 | Troponin T.cardiac [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 1.000 | 2,507,330 |
| 3025532 | Triiodothyronine (T3) Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.979 | 0 |
| 3014339 | Estrone (E1) [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 0.971 | 0 |
| 3004282 | Tumor necrosis factor.alpha [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.970 | 10,430 |
| 42529220 | Lutropin [Units/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | [iU]/L | 0.970 | 25,920 |
| 3005783 | Lactate dehydrogenase 1 [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.964 | 1,060 |
| 3017861 | Lactate dehydrogenase 2 [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.959 | 21,760 |
| 3033745 | Troponin I.cardiac [Mass/volume] in Blood | LOINC | TRUE | ug/L | 0.952 | 38,655,570 |
| 3006769 | Lactate dehydrogenase 3 [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.949 | 0 |
| 3008486 | Thyroxine (T4) free [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 0.948 | 1,747,240 |
| 3048529 | Troponin T.cardiac [Mass/volume] in Blood | LOINC | TRUE | ug/L | 0.948 | 11,465,700 |
| 3025124 | Lactate dehydrogenase 4 [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.945 | 0 |
| 3022250 | Lactate dehydrogenase [Enzymatic activity/volume] in Serum or Plasma by Lactate to pyruvate reaction | LOINC | TRUE | U/L | 0.944 | 16,976,410 |
| 46236077 | 3-Methoxytyramine.free [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.943 | 0 |
| 3027010 | Lactate dehydrogenase 5 [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.942 | 0 |
| 3020924 | Thyroxine binding globulin [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.942 | 29,680 |
| 42529254 | Triiodothyronine (T3) [Moles/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | nmol/L | 0.941 | 0 |
| 3016991 | Thyroxine (T4) [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.939 | 7,550,590 |
| 3010340 | Triiodothyronine (T3) [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.938 | 3,023,810 |
| 3026989 | Triiodothyronine (T3) Free [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 0.938 | 153,240 |
| 3025119 | Lutropin [Units/volume] in Serum or Plasma --baseline | LOINC | TRUE | [iU]/L | 0.935 | 0 |
| 36306105 | Troponin I.cardiac [Mass/volume] in Serum or Plasma by High sensitivity method | LOINC | TRUE | ng/L | 0.934 | 1,614,860 |
| 40769783 | Troponin T.cardiac [Mass/volume] in Serum or Plasma by High sensitivity method | LOINC | TRUE | ng/L | 0.933 | 1,516,890 |
| 3006638 | Tobramycin [Mass/volume] in Serum or Plasma --trough | LOINC | TRUE | mg/L | 0.933 | 42,180 |
| 3029979 | Tobramycin [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.932 | 3,310 |
| 3004187 | Methotrexate [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.931 | 4,050 |
| 3004675 | Lutropin [Units/volume] in Serum or Plasma by 1st IRP | LOINC | TRUE | [iU]/L | 0.931 | 0 |
| 3005225 | Lactate dehydrogenase [Enzymatic activity/volume] in Serum or Plasma by Pyruvate to lactate reaction | LOINC | TRUE | U/L | 0.929 | 404,010 |
| 3025696 | Lithium [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.929 | 60,640 |
| 42529231 | Thyroxine (T4) [Moles/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | nmol/L | 0.929 | 0 |
| 3025285 | Estradiol (E2) [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.928 | 2,822,510 |
| 3036078 | Lutropin [Moles/volume] in Serum or Plasma | LOINC | TRUE |  | 0.927 | 150,640 |
| 3007446 | Thyroglobulin [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 0.927 | 0 |
| 647582 | Lutropin [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.926 | 0 |
| 3014157 | Somatotropin [Mass/volume] in Serum or Plasma --baseline | LOINC | TRUE | ug/L | 0.926 | 3,820 |
| 1469828 | Troponin I.cardiac [Mass/volume] in Serum, Plasma or Blood by High sensitivity method | LOINC | TRUE | ng/L | 0.925 | 0 |
| 1469723 | Troponin I.cardiac [Mass/volume] in Serum, Plasma or Blood by Rapid immunoassay | LOINC | TRUE | ug/L | 0.925 | 0 |
| 3001796 | Lutropin [Units/volume] in Urine | LOINC | TRUE | 10*3.[iU]/L | 0.925 | 0 |
| 1469858 | Troponin T.cardiac [Mass/volume] in Serum, Plasma or Blood by Rapid immunoassay | LOINC | TRUE | ug/L | 0.924 | 0 |
| 42529214 | Estradiol (E2) [Moles/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | pmol/L | 0.923 | 0 |
| 42868681 | Estrogen [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.922 | 0 |
| 3000593 | Cobalamin (Vitamin B12) [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.921 | 25,971,160 |
| 3965306 | Troponin T.cardiac [Mass/volume] in 6 hour Serum or Plasma | LOINC | TRUE | ng/L | 0.921 | 0 |
| 3019572 | Troponin T.cardiac [Mass/volume] in Venous blood | LOINC | TRUE | ug/L | 0.918 | 562,590 |
| 3007869 | Lactate dehydrogenase [Enzymatic activity/volume] in Specimen | LOINC | TRUE | U/L | 0.917 | 150,490 |
| 40758605 | Estradiol (E2) [Moles/volume] in Serum or Plasma --baseline | LOINC | TRUE | pmol/L | 0.917 | 0 |
| 3023640 | Estrone (E1) [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.916 | 244,410 |
| 3029681 | Lutropin [Units/volume] in Serum or Plasma --1st specimen | LOINC | TRUE | [iU]/L | 0.916 | 0 |
| 44816698 | Lithium [Moles/volume] in Serum or Plasma --trough | LOINC | TRUE | mmol/L | 0.915 | 0 |
| 21494221 | Tobramycin free [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.914 | 0 |
| 3038737 | Methotrexate [Moles/volume] in Serum or Plasma --12 hours post dose | LOINC | TRUE | mmol/L | 0.913 | 0 |
| 3042373 | Methotrexate [Moles/volume] in Serum or Plasma --24 hours post dose | LOINC | TRUE | mmol/L | 0.913 | 0 |
| 43534046 | Estradiol (E2) [Moles/volume] in Serum or Plasma by High sensitivity method | LOINC | TRUE | pmol/L | 0.912 | 0 |
| 40761970 | Somatotropin [Mass/volume] in Serum or Plasma --31st specimen | LOINC | TRUE | ug/L | 0.911 | 0 |
| 3030754 | Lutropin [Units/volume] in Serum or Plasma --6th specimen | LOINC | TRUE | [iU]/L | 0.911 | 0 |
| 3004090 | Tobramycin [Mass/volume] in Serum or Plasma --peak | LOINC | TRUE | mg/L | 0.910 | 25,660 |
| 3011904 | Phosphate [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.909 | 54,640,470 |
| 3029641 | Lutropin [Units/volume] in Serum or Plasma --5th specimen | LOINC | TRUE | [iU]/L | 0.908 | 0 |
| 3027828 | Triiodothyronine (T3).reverse [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.907 | 1,580 |
| 3046904 | Somatotropin [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*-3.[iU]/L | 0.907 | 4,980 |
| 40762042 | Somatotropin [Mass/volume] in Serum or Plasma --12th specimen | LOINC | TRUE | ug/L | 0.907 | 0 |
| 1988128 | Methotrexate [Moles/volume] in Serum or Plasma --5 minutes post dose | LOINC | TRUE | umol/L | 0.907 | 0 |
| 1989560 | Methotrexate [Moles/volume] in Serum or Plasma --18 hour post dose | LOINC | TRUE | umol/L | 0.906 | 0 |
| 40761978 | Somatotropin [Mass/volume] in Serum or Plasma --21st specimen | LOINC | TRUE | ug/L | 0.906 | 0 |
| 42868589 | Methotrexate [Moles/volume] in Serum or Plasma --9th specimen | LOINC | TRUE | umol/L | 0.905 | 0 |
| 3039945 | Methotrexate [Moles/volume] in Serum or Plasma --48 hours post dose | LOINC | TRUE | mmol/L | 0.905 | 0 |
| 42868581 | Methotrexate [Moles/volume] in Serum or Plasma --10th specimen | LOINC | TRUE | umol/L | 0.905 | 0 |
| 1761631 | Thyroglobulin [Mass/volume] in Body fluid | LOINC | TRUE | ug/L | 0.905 | 0 |
| 3006566 | Thyroxine.thyroxine binding globulin bound [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.904 | 0 |
| 40761971 | Somatotropin [Mass/volume] in Serum or Plasma --30th specimen | LOINC | TRUE | ug/L | 0.903 | 0 |
| 40761939 | Somatotropin [Mass/volume] in Serum or Plasma --19th specimen | LOINC | TRUE | ug/L | 0.903 | 0 |
| 40761976 | Somatotropin [Mass/volume] in Serum or Plasma --23rd specimen | LOINC | TRUE | ug/L | 0.903 | 0 |
| 3040260 | Methotrexate [Moles/volume] in Serum or Plasma --4 hours post dose | LOINC | TRUE | mmol/L | 0.903 | 0 |
| 40761937 | Somatotropin [Mass/volume] in Serum or Plasma --24th specimen | LOINC | TRUE | ug/L | 0.903 | 0 |
| 3016213 | Lactate dehydrogenase 2 [Enzymatic activity/volume] in Serum or Plasma by Electrophoresis | LOINC | TRUE | U/L | 0.902 | 0 |
| 3046317 | Variant lymphocytes/Leukocytes in Synovial fluid | LOINC | TRUE | % | 0.901 | 3,660 |
| 3008598 | Thyroxine (T4) free [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.899 | 29,415,200 |
| 3016304 | Abnormal lymphocytes/Leukocytes in Synovial fluid | LOINC | TRUE | % | 0.897 | 0 |
| 42529232 | Thyroxine (T4) free [Moles/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | pmol/L | 0.896 | 0 |
| 3966498 | Troponin T. cardiac [Mass/volume] in 2 hour 5th generation Serum or Plasma | LOINC | TRUE | ng/L | 0.895 | 0 |
| 645947 | Thyroxine binding globulin [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.895 | 0 |
| 3030860 | Tumor necrosis factor.alpha [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 0.894 | 0 |
| 3026925 | Triiodothyronine (T3) Free [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.893 | 4,863,590 |
| 1988875 | Tumor necrosis factor.alpha [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[arb'U]/L | 0.891 | 0 |
| 3001823 | Lithium, [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.891 | 819,020 |
| 649311 | Thyroxine (T4) [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.890 | 0 |
| 42529255 | Triiodothyronine (T3) Free [Moles/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | pmol/L | 0.890 | 0 |
| 3028465 | Gamma glutamyl transferase [Enzymatic activity/volume] in Body fluid | LOINC | TRUE | U/L | 0.888 | 12,653,490 |
| 3027536 | Estrone sulfate [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.887 | 5,430 |
| 3018913 | Phosphate [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.887 | 0 |
| 40762471 | Tobramycin [Mass/volume] in Serum or Plasma --post dialysis | LOINC | TRUE | mg/L | 0.886 | 0 |
| 37169162 | Thyroglobulin mass concentration in plasma | SNOMED | TRUE |  | 0.884 | 0 |
| 21494225 | Lithium free [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.884 | 0 |
| 3004820 | Estradiol (E2) Free [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.884 | 22,650 |
| 3010661 | Tobramycin [Mass/volume] in Serum or Plasma --trough post extended interval dosing | LOINC | TRUE | mg/L | 0.883 | 0 |
| 37168109 | Thyroglobulin mass concentration in serum | SNOMED | TRUE |  | 0.883 | 0 |
| 3003045 | Thyroxine (T4) [Mass/volume] in Serum or Plasma --baseline | LOINC | TRUE | ug/L | 0.883 | 0 |
| 42529230 | Thyroxine (T4) [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | ug/L | 0.880 | 27,380 |
| 37208857 | Tobramycin mass concentration in serum | SNOMED | TRUE |  | 0.880 | 0 |
| 3037704 | Thyroxine binding globulin [Mass/volume] in Blood | LOINC | TRUE | mg/L | 0.879 | 0 |
| 649484 | Lithium [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.879 | 0 |
| 3028515 | Gamma glutamyl transferase [Enzymatic activity/volume] in Urine | LOINC | TRUE | U/L | 0.879 | 0 |
| 42529253 | Triiodothyronine (T3) [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | ng/L | 0.879 | 292,580 |
| 3012631 | Estriol (E3) [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.878 | 0 |
| 3044606 | Estradiol (E2) [Moles/volume] in Urine | LOINC | TRUE | pmol/L | 0.878 | 0 |
| 3017843 | Thyroxine (T4) Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.876 | 0 |
| 3013942 | Lymphocytes/Leukocytes in Synovial fluid by Automated count | LOINC | TRUE | % | 0.875 | 11,050 |
| 3003701 | Tobramycin [Moles/volume] in Serum or Plasma --trough | LOINC | TRUE | umol/L | 0.875 | 0 |
| 3028582 | Triiodothyronine (T3).true [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.874 | 14,450 |
| 40757507 | Cobalamin (Vitamin B12) [Moles/volume] in Body fluid | LOINC | TRUE | umol/L | 0.873 | 0 |
| 3013294 | Phosphate [Moles/volume] in Specimen | LOINC | TRUE | mmol/L | 0.871 | 3,840 |
| 3020927 | Lymphocytes/Leukocytes in Synovial fluid by Manual count | LOINC | TRUE | % | 0.870 | 113,720 |
| 3035510 | Gentamicin [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.869 | 148,440 |
| 3008692 | Estrone (E1) [Moles/volume] in Urine | LOINC | TRUE | pmol/L | 0.868 | 0 |
| 3032418 | 3-Methoxy-4-Hydroxyphenylglycol [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.867 | 0 |
| 46235360 | Tumor necrosis factor receptor superfamily member 1A [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.865 | 17,690 |
| 647897 | Tumor necrosis factor.alpha [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.865 | 0 |
| 3009623 | Estrone (E1).unconjugated [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.864 | 0 |
| 3010307 | Gamma glutamyl transferase/Aspartate aminotransferase [Enzymatic activity ratio] in Serum or Plasma | LOINC | TRUE |  | 0.864 | 0 |
| 3003972 | Lithium [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.863 | 0 |
| 21491283 | 2-Methyltyrosine [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.861 | 0 |
| 3022652 | Lithium [Mass/volume] in Serum or Plasma --trough | LOINC | TRUE | mg/L | 0.861 | 0 |
| 3025547 | Thyroglobulin Ab [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[iU]/L | 0.859 | 1,417,220 |
| 36031650 | Thyroglobulin [Mass/volume] in Serum or Plasma by Immunoassay --post thyroglobulin antibody neutralization | LOINC | TRUE | ug/L | 0.859 | 0 |
| 1761806 | Plasma cells/Leukocytes in Synovial fluid | LOINC | TRUE | % | 0.857 | 0 |
| 40759093 | Phosphate [Moles/volume] in Serum or Plasma --post dialysis | LOINC | TRUE | mmol/L | 0.856 | 0 |
| 649431 | Phosphate [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.855 | 0 |
| 3038195 | Lithium [Moles/volume] in Urine | LOINC | TRUE | mmol/L | 0.855 | 0 |
| 40759002 | Hydroxocobalamin [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.854 | 0 |
| 3032064 | Lymphocytes [#/volume] in Synovial fluid | LOINC | TRUE | 10*9/L | 0.854 | 4,660 |
| 3016735 | Thyrotropin Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.852 | 2,990 |
| 3003581 | Estrone (E1).bioavailable [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.851 | 0 |
| 40757509 | Cobalamin (Vitamin B12) [Moles/volume] in Urine | LOINC | TRUE | umol/L | 0.851 | 0 |
| 3038887 | Thyroglobulin [Mass/volume] in Tissue fine needle aspirate | LOINC | TRUE | ug/L | 0.851 | 1,720 |
| 3029170 | Macrophages/Leukocytes in Synovial fluid | LOINC | TRUE | % | 0.850 | 39,950 |
| 3033250 | 3-O-Methyldopa [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.848 | 0 |
| 37169471 | 3-Methoxytyramine molar concentration in plasma | SNOMED | TRUE |  | 0.846 | 0 |
| 3013166 | Neutrophils/Leukocytes in Synovial fluid | LOINC | TRUE | % | 0.844 | 20,710 |
| 3042934 | Triiodothyronine (T3) Ab [Presence] in Serum | LOINC | TRUE |  | 0.843 | 3,390 |
| 37170960 | Thyroxine binding globulin mass concentration in plasma | SNOMED | TRUE |  | 0.841 | 0 |
| 646173 | Estrone (E1) [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.840 | 0 |
| 3027515 | Transcobalamin II [Moles/volume] in Serum | LOINC | TRUE | pmol/L | 0.839 | 0 |
| 37174206 | Thyroxine binding globulin mass concentration in serum | SNOMED | TRUE |  | 0.839 | 0 |
| 3965684 | Tumor necrosis factor ligand superfamily member 10 [Mass/volume] in Serum, Plasma or Blood | LOINC | TRUE | ng/L | 0.836 | 0 |
| 40759008 | 3-Hydroxyanthranilate [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.836 | 0 |
| 37208636 | Gamma-glutamyl transferase enzyme activity in plasma | SNOMED | TRUE |  | 0.834 | 0 |
| 3011152 | Cobalamin (Vitamin B12) [Mass/volume] in Blood | LOINC | TRUE | ng/L | 0.833 | 96,780 |
| 3022979 | Gamma glutamyl cysteine synthetase [Enzymatic activity/volume] in Serum | LOINC | TRUE | U/L | 0.833 | 0 |
| 3000726 | Lithium [Moles/volume] in Red Blood Cells | LOINC | TRUE | mmol/L | 0.832 | 0 |
| 3028986 | 3-Methoxytyramine [Moles/volume] in Cerebral spinal fluid | LOINC | TRUE | nmol/L | 0.832 | 0 |
| 3026160 | Phosphate [Moles/volume] in Body fluid | LOINC | TRUE | mmol/L | 0.832 | 0 |
| 3013721 | Aspartate aminotransferase [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.829 | 244,847,400 |
| 37208637 | Gamma-glutamyl transferase enzyme activity in serum | SNOMED | TRUE |  | 0.828 | 0 |
| 3004706 | Phosphoserine [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.828 | 4,340 |
| 3965838 | 3-Methoxytyramine.free/Creatinine [Molar ratio] in Serum or Plasma | LOINC | TRUE | /10*6 | 0.827 | 0 |
| 3022229 | Phosphate [Moles/volume] in Urine | LOINC | TRUE | mmol/L | 0.825 | 16,340 |
| 3038551 | 3-Methylcrotonylglycine [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.824 | 0 |
| 3026365 | Gamma glutamyl transferase [Enzymatic activity/volume] in Semen | LOINC | TRUE | U/L | 0.821 | 0 |
| 36032012 | Gamma glutamyl transferase [Enzymatic activity/volume] in DBS | LOINC | TRUE | U/L | 0.821 | 0 |
| 3021311 | Cobalt [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.820 | 0 |
| 3022648 | Aquacobalamin [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.816 | 0 |
| 3015377 | Calcium [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.814 | 6,801,420 |
| 3043430 | Interleukin 1 alpha [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.813 | 0 |
| 1988486 | Tumor necrosis factor.alpha [Mass/volume] in Cerebral spinal fluid | LOINC | TRUE | ng/L | 0.809 | 0 |
| 3016724 | Homocysteine [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.809 | 1,050,440 |
| 40757296 | Tumor necrosis factor binding protein [Units/volume] in Serum | LOINC | TRUE |  | 0.799 | 0 |
| 3001804 | Interleukin 1 beta [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.786 | 11,060 |
| 3010421 | pH of Blood | LOINC | TRUE | [pH] | 0.754 | 3,403,090 |
| 40491344 | Measurement of pH of serum or plasma of fetal blood specimen | SNOMED | TRUE |  | 0.732 | 0 |
| 3038908 | pH of Blood product unit | LOINC | TRUE | [pH] | 0.730 | 0 |
| 3009343 | pH of Capillary blood | LOINC | TRUE | [pH] | 0.730 | 682,320 |
| 40485069 | Measurement of pH of plasma of arterial blood specimen at 37 degrees Celsius | SNOMED | TRUE |  | 0.728 | 0 |
| 3018672 | pH of Body fluid | LOINC | TRUE | [pH] | 0.720 | 3,876,790 |
| 3012544 | pH of Venous blood | LOINC | TRUE | [pH] | 0.720 | 1,537,530 |
| 3019225 | pH of Specimen | LOINC | TRUE | [pH] | 0.713 | 881,140 |
| 3030171 | Hydrogen ion [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.712 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1250 | s-b12 | pmol/l | pmol/l | 46 | 43 | 100% | name+unit | 0 |  | AF[145,570] AM[145,570] | N[35];A[11] |  | Serum |  | Cobalamin (Vitamin B12) [Moles/volume] in Serum or Plasma |
| 1251 | s-e1 | pmol/l | pmol/l | 125 | 111 | 80% | name+unit+values | 0 | [70, 112, 137, 181, 225, 281, 351, 433, 625] |  | N[17];A[14] | S -Estroni | Serum |  | Estrone [Moles/volume] in Serum or Plasma |
| 1252 | s-e1 |  |  | 31 | 24 | 20% | name | 77.42 |  |  |  | S -Estroni | Serum |  | Estrone [Moles/volume] in Serum or Plasma |
| 1253 | s-e2 | nmol/l | nmol/l | 11047 | 7538 | 80% | name+unit+values | 2.52 | [0.07, 0.1, 0.13, 0.155, 0.2, 0.26, 0.37, 0.54, 0.97] | AM[0.01,0.15] | N[2740];A[111];H[386] | S -Estradioli | Serum |  | Estradiol (E2) [Moles/volume] in Serum or Plasma |
| 1254 | s-e2 |  |  | 2738 | 2197 | 20% | name+values | 85.35 | [0.068, 0.095, 0.114, 0.14, 0.17, 0.2, 0.264, 0.37, 0.6] | AM[0.01,0.13] | N[362];A[32] | S -Estradioli | Serum |  | Estradiol (E2) [Moles/volume] in Serum or Plasma |
| 1255 | s-gh | ug/l | ug/l | 221 | 118 | 73% | name+unit+values | 1.36 | [0.12, 0.2, 0.4, 0.63, 0.96, 1.3, 1.9, 2.5, 3.3] |  |  |  | Serum |  | Somatotropin [Mass/volume] in Serum or Plasma |
| 1256 | s-gh |  |  | 80 | 59 | 27% | name | 70 |  |  |  |  | Serum |  | Somatotropin [Mass/volume] in Serum or Plasma |
| 1257 | s-gt | iu/l | iu/l | 216 | 174 | 0% | name+unit+values | 0 | [13, 16, 18, 20, 22, 27, 34, 45, 90] |  | N[216] | S -Glutamyylitransferaasi | Serum |  | Gamma glutamyl transferase [Enzymatic activity/volume] in Serum or Plasma |
| 1258 | s-gt | u/l | u/l | 195067 | 100360 | 99% | name+unit+values | 0 | [13, 16, 19, 22, 27, 33, 41, 55, 85] | AF[1.4,40.08] AM[1.32,60.01] MF[8.8,41.78] | N[48116];A[2967];L[36];H[40514] | S -Glutamyylitransferaasi | Serum |  | Gamma glutamyl transferase [Enzymatic activity/volume] in Serum or Plasma |
| 1259 | s-gt |  |  | 1284 | 1104 | 1% | name+values | 44.55 | [12, 16, 19, 22, 27, 32, 43, 58, 98] | AF[3.85,40.41] AM[6.67,60] | N[348];A[97];L[9];H[29] | S -Glutamyylitransferaasi | Serum |  | Gamma glutamyl transferase [Enzymatic activity/volume] in Serum or Plasma |
| 1260 | s-ld | u/l | u/l | 5496 | 2515 | 99% | name+unit+values | 0 | [144, 159, 170, 181, 193, 206, 223, 247, 307] | AF[101.67,221.21] AM[104.29,229.25] | N[527];A[1257];H[446] | S -Laktaattidehydrogenaasi | Serum |  | Lactate dehydrogenase [Enzymatic activity/volume] in Serum or Plasma |
| 1261 | s-ld |  |  | 46 | 44 | 1% | name | 86.96 |  | AF[111.36,236.82] AM[101.25,250.42] |  | S -Laktaattidehydrogenaasi | Serum |  | Lactate dehydrogenase [Enzymatic activity/volume] in Serum or Plasma |
| 1262 | s-lh | iu/l | iu/l | 9111 | 6481 | 47% | name+unit+values | 0 | [1.4, 2.23, 2.9, 3.65, 4.4, 5.4, 6.9, 10, 19.8] | AF[0.5,9] AM[0.62,12.02] | N[3103];A[388];L[295];H[341] | S -Luteinisoiva hormoni | Serum |  | Lutropin [Units/volume] in Serum or Plasma |
| 1263 | s-lh | u/l | u/l | 7843 | 5840 | 41% | name+unit+values | 1.71 | [2.1, 3.2, 4, 4.8, 5.7, 6.8, 8.3, 11.2, 20.4] | AM[1.34,9.4] | N[712];A[274];L[49];H[153] | S -Luteinisoiva hormoni | Serum |  | Lutropin [Units/volume] in Serum or Plasma |
| 1264 | s-lh |  |  | 2285 | 1717 | 12% | name+values | 68.49 | [1.9, 3, 3.9, 4.9, 6, 7.7, 9.8, 15.1, 24.1] | AM[1.13,10.45] | N[184];A[295];L[463];H[17] | S -Luteinisoiva hormoni | Serum |  | Lutropin [Units/volume] in Serum or Plasma |
| 1265 | s-li | mmol/l | mmol/l | 41410 | 3040 | 96% | name+unit+values | 0.03 | [0.4, 0.5, 0.55, 0.6, 0.69, 0.7, 0.8, 0.9, 1] | AF[0.5,1.2] AM[0.5,1.2] MF[0.49,1.2] | N[9477];A[7255];L[3374];H[624] | S -Litium | Serum |  | Lithium [Moles/volume] in Serum or Plasma |
| 1266 | s-li |  |  | 1773 | 1019 | 4% | name | 100 |  | AF[0.49,1.2] AM[0.49,1.2] | N[24];A[563];L[437] | S -Litium | Serum |  | Lithium [Moles/volume] in Serum or Plasma |
| 1267 | s-mta | nmol/l | nmol/l | 1086 | 796 | 12% | name+unit+values | 41.71 | [0.1, 0.1, 0.1, 0.1, 0.1, 0.2, 0.2, 0.3, 0.7] | AF[0,0.1] AM[0,0.1] | N[15];A[344];H[138] | S -Metoksityramiini (3-) seerumista | Serum |  | 3-Methoxytyramine [Moles/volume] in Serum or Plasma |
| 1268 | s-mta |  |  | 8252 | 6440 | 88% | name | 99.75 |  | AF[0,0.1] AM[0,0.1] MF[,0.1] MM[,0.1] | N[2093];A[32] | S -Metoksityramiini (3-) seerumista | Serum |  | 3-Methoxytyramine [Moles/volume] in Serum or Plasma |
| 1269 | s-mtx | umol/l | umol/l | 4974 | 528 | 88% | name+unit+values | 0.72 | [0.09, 0.12, 0.16, 0.24, 0.4, 0.72, 1.13, 2, 6.8] |  | N[846];A[26] | S -Metotreksaatti | Serum |  | Methotrexate [Moles/volume] in Serum or Plasma |
| 1270 | s-mtx |  |  | 684 | 241 | 12% | name | 82.46 |  |  | N[12] | S -Metotreksaatti | Serum |  | Methotrexate [Moles/volume] in Serum or Plasma |
| 1271 | s-ph | 1 | ph | 429834 | 96040 | 98% | name+unit+values | 0 | [7.34, 7.36, 7.37, 7.38, 7.39, 7.4, 7.42, 7.43, 7.45] | AF[7.34,7.44] AM[7.34,7.44] MF[7.32,7.42] MM[7.34,7.44] | N[121775];A[3975];L[419];H[996] |  | Serum |  | pH of Serum or Plasma |
| 1272 | s-ph | ph | ph | 28 | 20 | 0% | name+unit | 0 |  |  |  |  | Serum |  | pH of Serum or Plasma |
| 1273 | s-ph |  |  | 10713 | 4544 | 2% | name | 100 |  | AF[7.35,7.45] AM[7.35,7.45] | N[187];A[1044] |  | Serum |  | pH of Serum or Plasma |
| 1274 | s-pi | mmol/l | mmol/l | 80 | 58 | 92% | name+unit | 0 |  |  | A[17] |  | Serum |  | Phosphate [Moles/volume] in Serum or Plasma |
| 1275 | s-pi |  |  | 7 | 7 | 8% | name | 100 |  |  |  |  | Serum |  | Phosphate [Moles/volume] in Serum or Plasma |
| 1276 | s-t3 | nmol/l | nmol/l | 8 | 8 | 100% | name+unit | 0 |  | AF[3.02,6.49] | N[8] | S -Trijodityroniini | Serum |  | Triiodothyronine (T3) [Moles/volume] in Serum or Plasma |
| 1277 | s-t3ab |  |  | 72 | 67 | 100% | name | 100 |  | AF[0,15.71] | N[22] | S -T3, vasta-aineet | Serum |  | Triiodothyronine (T3) Ab [Units/volume] in Serum or Plasma |
| 1278 | s-t4 | nmol/l | nmol/l | 8 | 8 | 100% | name+unit | 0 |  |  |  | S -Tyroksiini | Serum |  | Thyroxine (T4) [Moles/volume] in Serum or Plasma |
| 1279 | s-tbg | nmol/l | nmol/l | 14 | 14 | 100% | name+unit | 0 |  |  |  | S -Tyroksiinia sitova globuliini | Serum |  | Thyroxine binding globulin [Moles/volume] in Serum or Plasma |
| 1280 | s-tnf | ng/l | ng/l | 105 | 74 | 67% | name+unit+values | 0 | [4.7, 5.4, 6.4, 7, 7.7, 8.7, 11, 13, 24] |  | N[21];A[21];H[27] | S -Tuumorinekroositekijä, alfa | Serum |  | Tumor necrosis factor alpha [Mass/volume] in Serum or Plasma |
| 1281 | s-tnf |  |  | 52 | 29 | 33% | name | 75 |  |  |  | S -Tuumorinekroositekijä, alfa | Serum |  | Tumor necrosis factor alpha [Mass/volume] in Serum or Plasma |
| 1282 | s-tni | ng/l | ng/l | 63 | 61 | 26% | name+unit+values | 0 | [2.98, 3.29, 4.36, 4.96, 6.38, 8.72, 14.54, 33, 54.53] |  | H[9] | S -Troponiini I | Serum |  | Troponin I.cardiac [Mass/volume] in Serum or Plasma |
| 1283 | s-tni | ug/l | ug/l | 11 | 11 | 4% | name+unit | 0 |  |  |  | S -Troponiini I | Serum |  | Troponin I.cardiac [Mass/volume] in Serum or Plasma |
| 1284 | s-tni |  |  | 171 | 164 | 70% | name | 100 |  |  | N[35] | S -Troponiini I | Serum |  | Troponin I.cardiac [Mass/volume] in Serum or Plasma |
| 1285 | s-tnt | ng/l | ng/l | 164 | 150 | 2% | name+unit+values | 0 | [40, 42, 46, 52, 67, 91, 131, 206, 383] | AF[0,38.89] AM[0,39.78] | N[6];H[148] | S -Troponiini T | Serum |  | Troponin T.cardiac [Mass/volume] in Serum or Plasma |
| 1286 | s-tnt |  |  | 8477 | 6963 | 98% | name | 99.46 |  | AF[0,39.99] AM[0,40] MF[0,40] | N[630];H[18] | S -Troponiini T | Serum |  | Troponin T.cardiac [Mass/volume] in Serum or Plasma |
| 1287 | s-tob | mg/l | mg/l | 845 | 330 | 60% | name+unit+values | 1.18 | [0.3, 0.5, 0.6, 0.8, 1, 1.3, 1.5, 1.9, 2.9] |  | N[141];A[75] | S -Tobramysiini | Serum |  | Tobramycin [Mass/volume] in Serum or Plasma |
| 1288 | s-tob |  |  | 571 | 251 | 40% | name | 82.14 |  |  | N[86] | S -Tobramysiini | Serum |  | Tobramycin [Mass/volume] in Serum or Plasma |
| 1289 | s-tygl | ug/l | ug/l | 9453 | 1812 | 48% | name+unit+values | 2.59 | [0.3, 0.4, 0.7, 1.1, 1.9, 3.4, 7.2, 18, 75.7] | AF[0.01,68.59] AM[0,69.17] MF[,83] | N[2373];A[793];L[82];H[348] | S -Tyreoglobuliini | Serum |  | Thyroglobulin [Mass/volume] in Serum or Plasma |
| 1290 | s-tygl |  |  | 10238 | 1923 | 52% | name+values | 97.53 | [0.2, 0.3, 0.4, 0.6, 1.4, 2.3, 4.6, 13.4, 45.4] | AF[0.02,66.74] AM[0,65.17] | N[3069];A[140];L[19];H[13] | S -Tyreoglobuliini | Serum |  | Thyroglobulin [Mass/volume] in Serum or Plasma |
| 1291 | sae1 |  |  | 1433 | 1286 | 100% | name | 100 |  |  | N[26] |  |  |  |  |
| 1292 | sy-ly | % | % | 1172 | 909 | 88% | name+unit+values | 0 | [2, 4, 7, 11, 17, 26, 38, 55, 75] |  | N[17] | Sy-Lymfosyytit | Synovial fluid |  | Lymphocytes/Leukocytes in Synovial fluid |
| 1293 | sy-ly |  |  | 167 | 156 | 12% | name+values | 39.52 | [2, 3, 6, 11, 17, 22, 31, 48, 76] |  | N[14] | Sy-Lymfosyytit | Synovial fluid |  | Lymphocytes/Leukocytes in Synovial fluid |

