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
Here is group 42.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3020891 | Body temperature | LOINC | TRUE |  | 1.000 | 1,936,061,220 |
| 40761511 | CBC panel - Blood by Automated count | LOINC | TRUE |  | 1.000 | 5,911,060 |
| 3011412 | CD3 cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 1.000 | 521,710 |
| 3018572 | Chloride [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 1.000 | 6,720,790 |
| 3025577 | Chromium [Mass/volume] in Blood | LOINC | TRUE | ug/L | 1.000 | 8,720 |
| 3026470 | Cobalt [Mass/volume] in Blood | LOINC | TRUE | ug/L | 1.000 | 7,880 |
| 3010375 | cycloSPORINE [Mass/volume] in Blood | LOINC | TRUE | ug/L | 1.000 | 293,940 |
| 3032080 | INR in Blood by Coagulation assay | LOINC | TRUE | 1 | 1.000 | 116,475,150 |
| 40762814 | Titanium [Mass/volume] in Blood | LOINC | TRUE | ug/L | 1.000 | 0 |
| 3018950 | cycloSPORINE [Mass/volume] in Plasma | LOINC | TRUE | ug/L | 0.954 | 31,440 |
| 3042505 | cycloSPORINE [Mass/volume] in Blood --trough | LOINC | TRUE | ug/L | 0.946 | 157,500 |
| 3010612 | cycloSPORINE [Mass/volume] in Serum | LOINC | TRUE |  | 0.944 | 7,920 |
| 3020219 | cycloSPORINE+Metabolites [Mass/volume] in Blood | LOINC | TRUE | ug/L | 0.942 | 8,390 |
| 36303864 | CD3+CD45+ cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.935 | 0 |
| 3025848 | Cobalt [Moles/volume] in Blood | LOINC | TRUE | umol/L | 0.932 | 0 |
| 3040003 | cycloSPORINE [Mass/volume] in Blood --post dose | LOINC | TRUE | ug/L | 0.932 | 0 |
| 3019462 | cycloSPORINE [Mass/volume] in Body fluid | LOINC | TRUE | ug/L | 0.932 | 0 |
| 46235783 | Chloride [Moles/volume] in Serum, Plasma or Blood | LOINC | TRUE | mmol/L | 0.931 | 1,125,480 |
| 46234780 | Titanium [Moles/volume] in Blood | LOINC | TRUE | nmol/L | 0.930 | 0 |
| 3002385 | Erythrocyte [DistWidth] in Red Blood Cells | LOINC | TRUE | % | 0.928 | 361,155,380 |
| 36305673 | CD3-CD45+ cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.927 | 0 |
| 3013480 | cycloSPORINE [Mass/volume] in Blood by Immunoassay | LOINC | TRUE | ug/L | 0.924 | 57,870 |
| 40758926 | cycloSPORINE [Mass/volume] in Blood by LC/MS/MS | LOINC | TRUE | ug/L | 0.923 | 18,700 |
| 3031030 | Titanium [Mass/volume] in Body fluid | LOINC | TRUE | ug/L | 0.920 | 0 |
| 3032382 | CD3+TCR alpha beta+ cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.918 | 24,740 |
| 46237011 | cycloSPORINE [Mass/volume] in Blood --1 hour post dose | LOINC | TRUE | ug/L | 0.917 | 0 |
| 3005962 | Chromium [Moles/volume] in Blood | LOINC | TRUE | nmol/L | 0.914 | 0 |
| 3052708 | Transferrin.carbohydrate deficient/Transferrin.total in Serum or Plasma | LOINC | TRUE | % | 0.913 | 5,860 |
| 3044942 | Collagen crosslinked N-telopeptide [Mass/volume] in Urine | LOINC | TRUE | ug/L | 0.913 | 4,680 |
| 3028167 | CD3+CD4+ (T4 helper) cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.911 | 1,335,590 |
| 3010993 | CD3 cells [#/volume] in Specimen | LOINC | TRUE | 10*6/L | 0.910 | 5,610 |
| 40763125 | Cobalt [Mass/volume] in Red Blood Cells | LOINC | TRUE | ug/L | 0.910 | 0 |
| 3019424 | CD4+CD45+ cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.908 | 0 |
| 3031248 | Chloride [Moles/volume] in Arterial blood | LOINC | TRUE | mmol/L | 0.905 | 534,400 |
| 3965484 | CD3 cells [#/volume] in Blood from Donor | LOINC | TRUE | 10*6/L | 0.905 | 0 |
| 3013936 | CD3+HLA-DR+ cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.905 | 14,500 |
| 40762816 | Titanium [Mass/volume] in Red Blood Cells | LOINC | TRUE | ug/L | 0.904 | 0 |
| 3035285 | Chloride [Moles/volume] in Venous blood | LOINC | TRUE | mmol/L | 0.903 | 4,788,950 |
| 40765008 | Erythrocyte [DistWidth] in Red Blood Cells from Fetus by Automated count | LOINC | TRUE | % | 0.902 | 0 |
| 3031021 | Cobalt [Mass/volume] in Body fluid | LOINC | TRUE | ug/L | 0.897 | 0 |
| 3028447 | Cobalt [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.896 | 8,780 |
| 3016642 | Titanium [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.896 | 0 |
| 3025059 | Transferrin.carbohydrate deficient [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.896 | 39,050 |
| 3026471 | CD8+CD11b+ cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.896 | 0 |
| 3018500 | CD3-CD16+ cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.894 | 0 |
| 3008269 | Chromium [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.893 | 13,290 |
| 3033517 | Chromium [Mass/volume] in Body fluid | LOINC | TRUE | ug/L | 0.892 | 0 |
| 3039964 | Chloride [Moles/volume] in Capillary blood | LOINC | TRUE | mmol/L | 0.891 | 78,560 |
| 3013191 | CD2 cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.890 | 15,270 |
| 3003031 | Transferrin.carbohydrate deficient.disialo/Transferrin.total in Serum or Plasma | LOINC | TRUE | % | 0.889 | 10,830 |
| 3013194 | Chloride [Moles/volume] in Body fluid | LOINC | TRUE | mmol/L | 0.889 | 350,670 |
| 3000713 | CD3+IL2R1+ cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.888 | 0 |
| 3014576 | Chloride [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.888 | 394,272,380 |
| 3049183 | Collagen crosslinked C-telopeptide [Mass/volume] in Urine | LOINC | TRUE | ug/L | 0.887 | 0 |
| 3034154 | Transferrin.carbohydrate deficient.trisialo/Transferrin.total in Serum or Plasma | LOINC | TRUE | % | 0.886 | 0 |
| 3035479 | CD8+CD95+ cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.882 | 0 |
| 3017295 | CD8+CD38+ cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.880 | 9,240 |
| 40763883 | CD8-CD57+ cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.878 | 29,500 |
| 3016306 | Chromium [Mass/volume] in Red Blood Cells | LOINC | TRUE | ug/L | 0.878 | 0 |
| 3038215 | Transferrin.carbohydrate deficient.tetrasialo/Transferrin.total in Serum or Plasma | LOINC | TRUE | % | 0.877 | 0 |
| 3006178 | CD8+CD25+ cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.876 | 0 |
| 3002234 | CD8+HLA-DR+ cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.876 | 3,720 |
| 3024085 | Cobalt [Mass/volume] in Urine | LOINC | TRUE | ug/L | 0.876 | 2,320 |
| 3049383 | Erythrocyte [DistWidth] in Red Blood Cells from Cord blood | LOINC | TRUE | % | 0.875 | 1,963,280 |
| 3007171 | Chromium [Mass/volume] in Urine | LOINC | TRUE | ug/L | 0.872 | 0 |
| 3016761 | CD8+CD57+ cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.872 | 2,960 |
| 3026022 | CD4+HLA-DR+ cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.872 | 0 |
| 3014038 | Collagen crosslinked N-telopeptide [Moles/volume] in Urine | LOINC | TRUE | umol/L | 0.869 | 37,410 |
| 3007300 | CD1 cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.868 | 0 |
| 3003410 | CD8+CD28+ cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.868 | 0 |
| 3005268 | Transferrin.carbohydrate deficient [Units/volume] in Serum or Plasma | LOINC | TRUE | [arb'U]/L | 0.866 | 17,440 |
| 4004235 | Carbohydrate deficient transferrin measurement | SNOMED | TRUE |  | 0.865 | 16,300 |
| 3018086 | Chloride [Moles/volume] in Red Blood Cells | LOINC | TRUE | mmol/L | 0.865 | 28,740 |
| 3014412 | Titanium [Mass/volume] in Urine | LOINC | TRUE | ug/L | 0.865 | 0 |
| 3045776 | CD4+CD45RO+ cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.864 | 1,500 |
| 3015182 | Erythrocyte distribution width [Entitic volume] by Automated count | LOINC | FALSE |  | 0.864 | 39,847,170 |
| 40761054 | Collagen crosslinked C-telopeptide [Mass/volume] in 24 hour Urine | LOINC | TRUE | ng/L | 0.860 | 0 |
| 3037024 | Collagen crosslinked N-telopeptide [Moles/volume] in 24 hour Urine | LOINC | TRUE | umol/L | 0.858 | 0 |
| 3019273 | Chromium [Mass/volume] in Specimen | LOINC | TRUE | mg/L | 0.858 | 0 |
| 37020917 | Transferrin.carbohydrate deficient.disialo/Transferrin.total standardized per IFCC-RMP for CDT in Serum or Plasma | LOINC | TRUE | % | 0.857 | 0 |
| 3019205 | Cobalt [Mass/volume] in Specimen | LOINC | TRUE | mg/L | 0.856 | 0 |
| 3037781 | Chromium [Mass/volume] in Water | LOINC | TRUE | /10*6 | 0.856 | 0 |
| 3025271 | CD3-CD16+CD56+ (Natural killer) cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.853 | 105,780 |
| 3001919 | Transferrin.carbohydrate deficient.monosialo/Transferrin.total in Serum or Plasma | LOINC | TRUE | % | 0.853 | 0 |
| 3051593 | INR in Capillary blood by Coagulation assay | LOINC | TRUE |  | 0.853 | 220,360 |
| 3035166 | CD4+CD95+ cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.853 | 0 |
| 3040026 | Transferrin.carbohydrate deficient panel - Serum or Plasma | LOINC | TRUE |  | 0.852 | 0 |
| 21490586 | Blood temperature | LOINC | TRUE |  | 0.851 | 0 |
| 36203592 | CD3+CD4+CD45RO+ cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.850 | 0 |
| 648230 | Collagen crosslinked N-telopeptide [Measurement] in Urine | LOINC | FALSE |  | 0.849 | 0 |
| 40762817 | Titanium [Mass/mass] in Tissue | LOINC | TRUE | /10*6 | 0.849 | 0 |
| 40763512 | CD4+ CD26- Cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.849 | 0 |
| 3041078 | Clot formation [Time] in Blood by Thromboelastography | LOINC | TRUE | s | 0.849 | 69,820 |
| 3025183 | CD4+CD25+ cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.848 | 6,570 |
| 3039094 | Chromium [Mass/volume] in Air | LOINC | TRUE | ng/L | 0.847 | 0 |
| 3000587 | Transferrin.carbohydrate deficient.pentasialo/Transferrin.total in Serum or Plasma | LOINC | TRUE | % | 0.846 | 0 |
| 3030929 | Transferrin.carbohydrate deficient.XXX/Transferrin.total in Serum or Plasma | LOINC | TRUE | % | 0.846 | 0 |
| 3009024 | Chloride [Moles/volume] in Specimen | LOINC | TRUE | mmol/L | 0.845 | 34,820 |
| 37170975 | Carbohydrate deficient transferrin arbitrary concentration in plasma | SNOMED | TRUE |  | 0.845 | 0 |
| 3029886 | Cobalt [Moles/volume] in Red Blood Cells | LOINC | TRUE | nmol/L | 0.844 | 0 |
| 3007733 | Chloride [Moles/volume] in Urine | LOINC | TRUE | mmol/L | 0.844 | 1,267,800 |
| 3021311 | Cobalt [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.844 | 0 |
| 3030960 | Fetal nuchal translucency measured by US | LOINC | TRUE |  | 0.842 | 0 |
| 46235808 | Reticulocyte distribution width [Ratio] in Blood by calculation | LOINC | TRUE | % | 0.842 | 0 |
| 37021413 | CD3+CD4+ (T4 helper) cells [#/volume] in Blood by Rapid immunoassay | LOINC | TRUE | 10*6/L | 0.842 | 0 |
| 3006619 | Chromium [Mass/volume] in Saliva (oral fluid) | LOINC | TRUE | ug/L | 0.839 | 0 |
| 3008440 | Collagen crosslinked N-telopeptide [Moles/volume] in Serum | LOINC | TRUE | umol/L | 0.838 | 35,490 |
| 40761050 | Cobalt [Mass/volume] in Cerebral spinal fluid | LOINC | TRUE | ug/L | 0.838 | 0 |
| 3049240 | Titanium [Mass/volume] in Specimen | LOINC | TRUE | ug/L | 0.836 | 0 |
| 3030259 | Titanium [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.832 | 0 |
| 3040811 | Titanium [Moles/volume] in Red Blood Cells | LOINC | TRUE | nmol/L | 0.831 | 0 |
| 3010391 | Collagen crosslinked N-telopeptide/Creatinine [Molar ratio] in Urine | LOINC | TRUE | /10*6 | 0.831 | 61,200 |
| 648631 | Collagen crosslinked N-telopeptide/Creatinine [Measurement] in Urine | LOINC | FALSE |  | 0.829 | 0 |
| 3039628 | Collagen crosslinked C-telopeptide [Mass/time] in 24 hour Urine | LOINC | TRUE | mg/(24.h) | 0.828 | 0 |
| 3041952 | Clot initiation [Time] in Blood by Thromboelastography | LOINC | TRUE | s | 0.823 | 71,040 |
| 3034238 | Transferrin.carbohydrate deficient.disialo/Transferrin.carbohydrate deficient.tetrasialo [Mass Ratio] in Serum or Plasma | LOINC | TRUE |  | 0.822 | 5,460 |
| 3026757 | CD56 cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.818 | 29,340 |
| 1175635 | Transferrin.carbohydrate deficient.trisialo/Transferrin.carbohydrate deficient.tetrasialo [Mass Ratio] in Serum or Plasma | LOINC | TRUE | 1 | 0.817 | 0 |
| 3020358 | CD16+CD56+ cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.816 | 206,390 |
| 3005033 | Fetal Nuchal fold Thickness US | LOINC | TRUE |  | 0.815 | 160,580 |
| 3048559 | Fetal Nuchal fold [Multiple of the median] Thickness US | LOINC | TRUE |  | 0.811 | 145,370 |
| 3039417 | Platelet distribution width [Ratio] in Blood | LOINC | TRUE | % | 0.811 | 18,125,380 |
| 3036413 | Transferrin.carbohydrate deficient.asialo/Transferrin.carbohydrate deficient.tetrasialo [Mass Ratio] in Serum or Plasma | LOINC | TRUE |  | 0.809 | 1,040 |
| 3039219 | CD3-CD56+ cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.809 | 1,330 |
| 3045467 | Natural killer cell function [Units/volume] in Blood | LOINC | TRUE | [arb'U] | 0.808 | 1,890 |
| 3042605 | INR in Platelet poor plasma or blood by Coagulation assay | LOINC | TRUE | 1 | 0.808 | 1,518,890 |
| 3043266 | Transferrin.carbohydrate deficient.asialo/Transferrin.carbohydrate deficient.disialo [Mass Ratio] in Serum or Plasma | LOINC | TRUE |  | 0.807 | 0 |
| 3019082 | CD3+CD56+ cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.806 | 0 |
| 36203618 | Clot formation+Clotting time of Blood by Thromboelastography | LOINC | TRUE | min | 0.803 | 26,640 |
| 3012302 | CD16C+CD56+ cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.802 | 1,380 |
| 40760140 | CBC W Auto Differential panel - Blood | LOINC | TRUE |  | 0.801 | 613,875,770 |
| 3032842 | CD3+CD16+CD56+ cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.800 | 13,460 |
| 3025926 | Body temperature - Core | LOINC | TRUE |  | 0.792 | 0 |
| 3036099 | CD158 cells [#/volume] in Blood | LOINC | TRUE | 10*6/L | 0.790 | 0 |
| 3002888 | Erythrocyte distribution width [Entitic volume] | LOINC | FALSE |  | 0.790 | 11,134,140 |
| 3040555 | Clot formation.extrinsic coagulation system activated [Time] in Blood by Rotational TEG | LOINC | TRUE | s | 0.790 | 18,480 |
| 4035541 | Blood cell count, automated | SNOMED | TRUE |  | 0.788 | 79,057,890 |
| 40760892 | CBC W Ordered Manual Differential panel - Blood | LOINC | TRUE |  | 0.785 | 237,200 |
| 3010083 | CD3-CD16+CD56+ (Natural killer) cells [#/volume] in Specimen | LOINC | TRUE | 10*6/L | 0.784 | 29,130 |
| 37397924 | Red blood cell distribution width | SNOMED | TRUE |  | 0.783 | 5,390,340 |
| 3039622 | Clot formation.intrinsic coagulation system activated [Time] in Blood by Rotational TEG | LOINC | TRUE | s | 0.782 | 9,820 |
| 3002736 | Platelet distribution width [Entitic volume] in Blood by Automated count | LOINC | TRUE | fL | 0.780 | 15,706,740 |
| 37019573 | Body temperature - Brain | LOINC | TRUE |  | 0.779 | 0 |
| 3041070 | Clot formation.extrinsic coagulation system activated.fibrinolysis suppressed [Time] in Blood by Rotational TEG | LOINC | TRUE | s | 0.775 | 1,960 |
| 1616646 | Clot formation kaolin+tissue factor induced [Time] in Blood | LOINC | TRUE | min | 0.773 | 0 |
| 3019897 | Erythrocyte [DistWidth] in Red Blood Cells by Automated count | LOINC | TRUE | % | 0.773 | 187,023,820 |
| 1617473 | Clot initiation.kaolin+tissue factor induced [Time] in Blood | LOINC | TRUE | min | 0.772 | 0 |
| 3022217 | INR in Platelet poor plasma by Coagulation assay | LOINC | TRUE | 1 | 0.771 | 72,776,170 |
| 3002030 | Lymphocytes/Leukocytes in Blood | LOINC | TRUE | % | 0.769 | 280,827,340 |
| 1761896 | Clot formation.extrinsic coagulation system activated.platelets inhibited [Time] in Blood by Rotational TEG | LOINC | TRUE | s | 0.769 | 0 |
| 3013466 | aPTT in Blood by Coagulation assay | LOINC | TRUE | s | 0.768 | 41,598,930 |
| 40769420 | Coagulation index in Blood by Thromboelastography | LOINC | TRUE | 10*3.[arb'U]/L | 0.767 | 70,930 |
| 40760141 | CBC W Reflex Manual Differential panel - Blood | LOINC | TRUE |  | 0.764 | 0 |
| 37174454 | NK (natural killer) T lymphocyte percent count in blood | SNOMED | TRUE |  | 0.759 | 0 |
| 42870592 | CBC W Differential panel, method unspecified - Blood | LOINC | TRUE |  | 0.756 | 15,180,960 |
| 3002417 | Prothrombin time (PT) in Blood by Coagulation assay | LOINC | TRUE | s | 0.754 | 7,019,740 |
| 3034226 | Lambda lymphocytes/Lymphocytes in Blood | LOINC | TRUE | % | 0.754 | 11,540 |
| 3027831 | CD3-CD16+CD56+ (Natural killer) cells/cells in Blood | LOINC | TRUE | % | 0.752 | 115,280 |
| 3007672 | Kappa lymphocytes/Lymphocytes in Blood | LOINC | TRUE | % | 0.750 | 13,510 |
| 44787055 | CBC W Differential panel - Cord blood | LOINC | TRUE |  | 0.749 | 1,890 |
| 21490688 | Body surface temperature | LOINC | TRUE |  | 0.747 | 0 |
| 2212652 | Blood count; red blood cell (RBC), automated | CPT4 | TRUE |  | 0.745 | 3,202,710 |
| 3005460 | CD56 cells/cells in Blood | LOINC | TRUE | % | 0.743 | 73,510 |
| 3030157 | CD56+CD57+ cells/cells in Blood | LOINC | TRUE | % | 0.742 | 0 |
| 3015455 | CD16+CD56+ cells/cells in Blood | LOINC | TRUE | % | 0.741 | 206,110 |
| 4174894 | Core body temperature | SNOMED | TRUE |  | 0.738 | 1,367,330 |
| 3004750 | Body temperature 10 hour | LOINC | TRUE |  | 0.735 | 0 |
| 3015370 | Fetal Nuchal fold Study observation US | LOINC | TRUE |  | 0.733 | 0 |
| 3050583 | Platelets panel - Blood by Automated count | LOINC | TRUE |  | 0.732 | 0 |
| 3003466 | CD3+CD56+ cells/cells in Blood | LOINC | TRUE | % | 0.732 | 18,590 |
| 1988377 | Body temperature - Hand surface | LOINC | TRUE |  | 0.731 | 0 |
| 40763531 | Fetal Nuchal fold [Multiple of the median] Thickness adjusted for maternal weight | LOINC | TRUE |  | 0.730 | 0 |
| 3050687 | CBC WO Differential panel - Cord blood | LOINC | TRUE |  | 0.728 | 2,670 |
| 4082632 | Body temperature medium | SNOMED | TRUE |  | 0.727 | 0 |
| 3016290 | aPTT in Control Blood by Coagulation assay | LOINC | TRUE | s | 0.720 | 48,490 |
| 44809207 | Target body temperature | SNOMED | TRUE |  | 0.720 | 0 |
| 44807138 | Nuchal translucency multiple of median | SNOMED | TRUE |  | 0.712 | 0 |
| 40758476 | Ecarin clotting time (ECT) in Blood by Coagulation assay | LOINC | TRUE | s | 0.712 | 0 |
| 40763950 | INR in Platelet poor plasma from Fetus by Coagulation assay | LOINC | TRUE | 1 | 0.697 | 0 |
| 3053181 | Prothrombin time (PT) in Capillary blood by Coagulation assay | LOINC | TRUE | s | 0.695 | 192,170 |
| 3008803 | Fetal Nuchal fold Narrative Study observation US | LOINC | TRUE |  | 0.692 | 0 |
| 3003390 | Fetal Placenta Thickness US | LOINC | TRUE |  | 0.685 | 0 |
| 3001951 | Fetal Crown Rump length US | LOINC | TRUE |  | 0.671 | 160,500 |
| 3019016 | Fetal Femur length/Head circumference derived by US | LOINC | TRUE |  | 0.670 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1070 | -cdt |  | mg/l | 292 | 278 | 63% | name+unit+values | 1.37 | [30.8, 33.8, 36.7, 38.9, 40.5, 42.8, 44.9, 48, 58.9] |  | N[66] |  |  |  | Carbohydrate deficient transferrin [Mass/volume] in Serum or Plasma |
| 1071 | -cdt | mg/l | mg/l | 173 | 112 | 37% | name+unit+values | 1.73 | [31.3, 35, 38.7, 42.1, 45, 48.1, 52.8, 59.8, 77] |  | N[16] |  |  |  | Carbohydrate deficient transferrin [Mass/volume] in Serum or Plasma |
| 1072 | -nt | mm | mm | 16998 | 11640 | 95% | name+unit+values | 0 | [0.8, 1, 1.03, 1.1, 1.2, 1.3, 1.4, 1.6, 1.8] |  | N[4071] |  |  |  | Nuchal translucency thickness [Length] by US |
| 1073 | -nt |  |  | 988 | 945 | 5% | name | 100 |  |  | N[180] |  |  |  | Nuchal translucency thickness [Length] by US |
| 1074 | b-cd3 | e6/l | e6/l | 3908 | 1264 | 55% | name+unit+values | 0.03 | [325, 521, 700, 895, 1104, 1348, 1599, 1885, 2337] | AF[690,2540] AM[690,2540] | A[1500] |  | Blood |  | CD3 cells [#/volume] in Blood |
| 1075 | b-cd3 | e9/l | e9/l | 3032 | 1465 | 42% | name+unit+values | 0.56 | [0.33, 0.46, 0.58, 0.7, 0.85, 1.04, 1.29, 1.56, 1.96] | AF[0.86,2.29] AM[0.86,2.27] MF[0.86,2.3] MM[0.86,2.28] | N[65];A[1617];L[47] |  | Blood |  | CD3 cells [#/volume] in Blood |
| 1076 | b-cd3 |  |  | 220 | 182 | 3% | name | 76.36 |  | AF[322.12,1176] AM[230.57,848.18] | A[29] |  | Blood |  | CD3 cells [#/volume] in Blood |
| 1077 | b-cd4 | e6/l | e6/l | 3909 | 1264 | 55% | name+unit+values | 0 | [134, 214, 283, 383, 505, 648, 821, 1042, 1332] | AF[410,1590] AM[410,1590] | A[1909] |  | Blood |  | CD4 cells [#/volume] in Blood |
| 1078 | b-cd4 |  |  | 188 | 158 | 3% | name | 72.34 |  | AF[191.07,737.41] AM[137.01,530.99] | A[30] |  | Blood |  | CD4 cells [#/volume] in Blood |
| 1079 | b-cd8 | e6/l | e6/l | 3908 | 1264 | 55% | name+unit+values | 0 | [118, 200, 277, 352, 433, 544, 672, 850, 1213] | AF[190,1140] AM[190,1140] | A[1139] |  | Blood |  | CD8 cells [#/volume] in Blood |
| 1080 | b-cd8 |  |  | 188 | 158 | 3% | name | 72.34 |  | AF[87.27,525.38] AM[63.47,380.62] | A[24] |  | Blood |  | CD8 cells [#/volume] in Blood |
| 1081 | b-cl | mmol/l | mmol/l | 51876 | 8127 | 87% | name+unit+values | 0 | [99, 102, 104, 105, 106, 107, 108, 110, 112] | AF[99,109] AM[99,109] MF[99,109] MM[99,109] | A[15283] |  | Blood | Clearance | Chloride [Moles/volume] in Blood |
| 1082 | b-cl |  |  | 8069 | 1488 | 13% | name | 100 |  | AF[99,109] AM[99,109] | A[2840] |  | Blood | Clearance | Chloride [Moles/volume] in Blood |
| 1083 | b-co | ug/l | ug/l | 4409 | 2035 | 89% | name+unit+values | 0.02 | [0.6, 0.8, 1.1, 1.4, 1.9, 2.8, 4.2, 6.6, 11] | AF[0.49,3.81] AM[0.49,3.82] | N[300];A[2032];H[312] | B -Koboltti | Blood |  | Cobalt [Mass/volume] in Blood |
| 1084 | b-co |  |  | 540 | 439 | 11% | name+values | 83.7 | [0.9, 1, 1, 1.1, 1.6, 2, 3.1, 4.1, 6] | AF[0.5,3.9] AM[0.49,3.85] | N[120];A[142];H[21] | B -Koboltti | Blood |  | Cobalt [Mass/volume] in Blood |
| 1085 | b-cr | ug/l | ug/l | 3879 | 1887 | 79% | name+unit+values | 0.03 | [0.7, 1, 1.2, 1.4, 1.7, 2.1, 2.8, 3.7, 5.6] | AF[0,2.21] AM[0,2.15] | N[274];A[1806];H[248] | B -Kromi | Blood |  | Chromium [Mass/volume] in Blood |
| 1086 | b-cr |  |  | 1047 | 746 | 21% | name+values | 91.69 | [1, 1, 1, 1.1, 1.5, 2, 2.1, 2.9, 3.6] | AF[0,2.94] AM[0,2.82] | N[182];A[57];H[24] | B -Kromi | Blood |  | Chromium [Mass/volume] in Blood |
| 1087 | b-cya | ug/l | ug/l | 26833 | 1238 | 95% | name+unit+values | 0.15 | [61, 72, 82, 90, 99, 111, 129, 162, 223] |  | N[241] | B -Syklosporiini A | Blood |  | Cyclosporine [Mass/volume] in Blood |
| 1088 | b-cya |  |  | 1532 | 509 | 5% | name+values | 78.59 | [62, 73, 79, 87, 95, 105, 118, 152, 199] |  |  | B -Syklosporiini A | Blood |  | Cyclosporine [Mass/volume] in Blood |
| 1089 | b-inr | inr | inr | 41 | 39 | 76% | name+unit | 0 |  |  |  |  | Blood |  | INR in Blood by Coagulation assay |
| 1090 | b-inr |  |  | 13 | 11 | 24% | name | 100 |  |  |  |  | Blood |  | INR in Blood by Coagulation assay |
| 1091 | b-intem |  |  | 671 | 463 | 100% | name | 100 |  |  | N[131] |  | Blood |  | INTEM clotting time [Time] in Blood by Thromboelastography |
| 1092 | b-nk | e6/l | e6/l | 6324 | 2178 | 67% | name+unit+values | 0 | [59, 99, 134, 167, 202, 243, 293, 363, 504] | AF[88.2,630.19] AM[88.46,624.44] MM[84,724] | N[737];A[1475];L[26] | B -NK-solut | Blood |  | NK cells [#/volume] in Blood |
| 1093 | b-nk | e9/l | e9/l | 2764 | 1217 | 29% | name+unit+values | 0 | [0.05, 0.08, 0.11, 0.14, 0.18, 0.22, 0.27, 0.34, 0.46] |  | N[806];A[216];L[99];H[12] | B -NK-solut | Blood |  | NK cells [#/volume] in Blood |
| 1094 | b-nk |  |  | 376 | 293 | 4% | name+values | 73.4 | [0.06, 0.15, 0.21, 0.31, 0.47, 0.73, 87, 153, 233] | AF[81.42,662.54] AM[84.05,701.22] | N[12];A[71] | B -NK-solut | Blood |  | NK cells [#/volume] in Blood |
| 1095 | b-rdw | % | % | 848 | 735 | 100% | name+unit+values | 0 | [12, 12, 13, 13, 13, 13, 13, 14, 14] | AF[0,15] AM[0,14] | N[788];A[22] |  | Blood |  | Erythrocyte distribution width [Ratio] in Blood by Automated count |
| 1096 | b-temp | °c | °c | 5254 | 1663 | 95% | name+unit+values | 3.1 | [36.7, 37, 37, 37, 37, 37, 37, 37.2, 37.7] |  |  |  | Blood |  | Body temperature |
| 1097 | b-temp |  |  | 291 | 230 | 5% | name | 76.98 |  |  |  |  | Blood |  | Body temperature |
| 1098 | b-ti | ug/l | ug/l | 605 | 312 | 39% | name+unit+values | 0 | [2.2, 2.3, 2.5, 2.7, 2.9, 3.2, 3.6, 4.2, 6] |  | A[432] | B -Titaani | Blood |  | Titanium [Mass/volume] in Blood |
| 1099 | b-ti |  |  | 959 | 447 | 61% | name | 97.91 |  |  | N[151];A[11] | B -Titaani | Blood |  | Titanium [Mass/volume] in Blood |
| 1100 | b-tvk |  |  | 495921 | 104983 | 100% | name | 100 |  |  | N[26764];A[23] | B -Täydellinen verenkuva | Blood |  | CBC panel - Blood by Automated count |
| 1101 | e-rdv | % | % | 3960 | 1415 | 99% | name+unit+values | 0 | [12.7, 13, 13, 13.8, 14, 14, 15, 15, 17] | AF[0,15] AM[0,14] | N[960];A[1012];H[30] |  | Erythrocyte |  | Erythrocyte distribution width [Ratio] in Red Blood Cells by Automated count |
| 1102 | e-rdw | % | % | 6598517 | 357832 | 99% | name+unit+values | 0.05 | [12.6, 13, 13, 13.6, 14, 14, 15, 16, 17] | AF[0,15] AM[0,14] MF[0,15] MM[0,14.28] | N[1507634];A[1136173];H[893620] | E -Punasolujen kokojakauma | Erythrocyte |  | Erythrocyte distribution width [Ratio] in Red Blood Cells by Automated count |
| 1103 | e-rdw |  |  | 85296 | 32476 | 1% | name | 100 |  | AF[0,15] AM[0,14] MF[0,15] MM[0,14.29] | N[3231];A[20673];H[61] | E -Punasolujen kokojakauma | Erythrocyte |  | Erythrocyte distribution width [Ratio] in Red Blood Cells by Automated count |
| 1104 | ly-nk | % | % | 4021 | 1860 | 94% | name+unit+values | 0 | [4, 6, 8, 9, 11, 14, 17, 21, 29] | AF[5,26] AM[5,26] MM[5,26] | N[779];A[603];L[88];H[52] |  | Lymphocyte |  | NK cells/Lymphocytes in Blood |
| 1105 | ly-nk |  |  | 252 | 190 | 6% | name | 97.22 |  | AF[5.09,26.24] AM[5.02,26.05] | N[10];A[48] |  | Lymphocyte |  | NK cells/Lymphocytes in Blood |
| 1106 | s-cdt | % | % | 104813 | 59642 | 97% | name+unit+values | 0.03 | [0.8, 1.1, 1.3, 1.4, 1.5, 1.6, 1.7, 1.9, 2.3] | AF[0,2.24] AM[0,2.22] MF[0,2.49] MM[0,2.46] | N[21738];A[6025];H[4601];HH[10] | S -Desialotransferriini | Serum |  | Carbohydrate deficient transferrin/Transferrin.total in Serum or Plasma |
| 1107 | s-cdt |  |  | 3140 | 2549 | 3% | name | 100 |  | AF[0,2.1] AM[0,2.14] | N[332];A[16] | S -Desialotransferriini | Serum |  | Carbohydrate deficient transferrin/Transferrin.total in Serum or Plasma |
| 1108 | u-intp |  |  | 1086 | 611 | 33% | name | 95.03 |  |  | N[670];A[17];L[54];H[218] | U -Kollageeni I:n aminoterminaalinen telopeptidi | Urine |  | Collagen type I N-telopeptide [Mass/volume] in Urine |

