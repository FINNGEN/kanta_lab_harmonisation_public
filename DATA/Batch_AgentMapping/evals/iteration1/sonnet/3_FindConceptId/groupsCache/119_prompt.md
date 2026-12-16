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
Here is group 119.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 42868678 | Cholesterol non HDL [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 1.000 | 483,670 |
| 3014133 | Dog dander IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 483,290 |
| 3008136 | Dog epithelium IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 97,180 |
| 3015076 | Soybean IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 493,640 |
| 3016848 | Dog dander IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.971 | 0 |
| 3017693 | Dog epithelium IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.953 | 0 |
| 3027939 | Cholesterol in HDL/Cholesterol in LDL [Mass Ratio] in Serum or Plasma | LOINC | TRUE |  | 0.953 | 142,360 |
| 3007579 | Soybean dust IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.948 | 0 |
| 40759832 | Dog dander+Dog epithelium IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.948 | 0 |
| 649179 | Soybean IgE Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.944 | 0 |
| 3023884 | Cholesterol in HDL/Cholesterol.total [Mass Ratio] in Serum or Plasma | LOINC | TRUE | 1 | 0.944 | 5,105,590 |
| 40765809 | Dog dander IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.932 | 0 |
| 3025327 | Soybean IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.930 | 1,000 |
| 40764095 | Dog epithelium IgE Ab/IgE total in Serum | LOINC | TRUE | % | 0.925 | 0 |
| 40759369 | Dog dander IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.923 | 0 |
| 3047111 | Triglyceride/Cholesterol in HDL [Mass Ratio] in Serum or Plasma | LOINC | TRUE |  | 0.923 | 27,670 |
| 3002109 | Cholesterol in LDL/Cholesterol in HDL [Mass Ratio] in Serum or Plasma | LOINC | TRUE | 1 | 0.918 | 11,690,630 |
| 3023430 | Cat dander IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.917 | 487,440 |
| 40764094 | Dog dander IgE Ab/IgE total in Serum | LOINC | TRUE | % | 0.915 | 0 |
| 3011163 | Cholesterol.total/Cholesterol in HDL [Mass Ratio] in Serum or Plasma | LOINC | TRUE | 1 | 0.912 | 75,064,970 |
| 3044491 | Cholesterol non HDL [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.912 | 60,248,620 |
| 3007070 | Cholesterol in HDL [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.911 | 120,196,300 |
| 40757349 | CD3+CD4+ (T4 helper) cells/CD3+CD8+ (T8 suppressor cells) cells [# Ratio] in Blood | LOINC | TRUE | % | 0.908 | 1,059,540 |
| 3009578 | Black Bean IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.907 | 0 |
| 40757504 | Cholesterol.non-esterified [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.900 | 0 |
| 40764032 | Soybean IgE Ab/IgE total in Serum | LOINC | TRUE | % | 0.899 | 0 |
| 3049783 | Cholesterol in HDL/Cholesterol in HDL+VLDL [Molar ratio] in Serum or Plasma | LOINC | TRUE |  | 0.898 | 0 |
| 40768460 | Soybean native (nGly m) 6 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.895 | 0 |
| 3027300 | Silver Birch IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.895 | 214,120 |
| 3024723 | Cholesterol/Triglyceride [Mass Ratio] in Serum or Plasma | LOINC | TRUE |  | 0.893 | 401,380 |
| 3005199 | Silver Birch recombinant (rBet v) 1 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.892 | 0 |
| 43533744 | Soybean native (nGly m) 5 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.892 | 0 |
| 3021889 | Green Bean IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.891 | 14,090 |
| 40759368 | Dog epithelium IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.890 | 0 |
| 42868674 | Cholesterol in HDL/Cholesterol.total [Molar ratio] in Serum or Plasma | LOINC | TRUE | /10*3 | 0.890 | 0 |
| 3000214 | Silver Birch recombinant (rBet v) 2 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.887 | 2,700 |
| 3019900 | Cholesterol [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.887 | 3,139,390 |
| 3018411 | Mung Bean IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.886 | 0 |
| 3018469 | Dog Fennel IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.886 | 38,270 |
| 649237 | Dog IgE Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.886 | 0 |
| 42528750 | Silver Birch recombinant (rBet v) 6 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*6.[iU]/L | 0.884 | 0 |
| 3044340 | Silver Birch recombinant (rBet v) 1 + 2 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.880 | 0 |
| 3014145 | Dog serum albumin IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.879 | 1,760 |
| 40759156 | Apolipoprotein A-I/Cholesterol in HDL [Mass Ratio] in Serum or Plasma | LOINC | TRUE | 1 | 0.878 | 0 |
| 3044924 | Silver Birch recombinant (rBet v) 4 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.875 | 0 |
| 3041845 | Silver Birch recombinant (rBet v) 2 + 4 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.873 | 0 |
| 3034683 | White Birch IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.873 | 33,280 |
| 3045001 | Cholesterol in LDL/Cholesterol in HDL [Molar ratio] in Serum or Plasma | LOINC | TRUE |  | 0.870 | 71,410 |
| 3001308 | Cholesterol in LDL [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.866 | 3,110,520 |
| 3023602 | Cholesterol in HDL [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.866 | 3,073,020 |
| 3034458 | CD4+CD45RA+ cells/CD8 Cells [# Ratio] in Blood | LOINC | TRUE |  | 0.866 | 0 |
| 40762014 | CD4+CD45RO+ cells/CD3+CD4+ (T4 helper) cells [# Ratio] in Blood | LOINC | TRUE | % | 0.861 | 0 |
| 40767673 | Dog recombinant 5 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.860 | 1,760 |
| 37174054 | CD4/CD8 ratio in blood | SNOMED | TRUE |  | 0.858 | 0 |
| 3022487 | Cholesterol in VLDL [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.855 | 28,650 |
| 3027908 | Berry IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.853 | 0 |
| 3035728 | Oat pollen IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.853 | 10,160 |
| 46236729 | Fetal Trisomy 18 risk [Interpretation] based on Plasma cell-free DNA by Sequencing Qualitative | LOINC | TRUE |  | 0.852 | 0 |
| 648276 | Silver Birch IgE Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.852 | 0 |
| 3038120 | Barley Pollen IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.846 | 0 |
| 37171051 | Silver birch pollen specific IgE antibody arbitrary concentration in serum | SNOMED | TRUE |  | 0.846 | 0 |
| 3003524 | Yew IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.842 | 0 |
| 3005562 | Chestnut Pollen IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.841 | 0 |
| 43533848 | Fetal Trisomy 18 risk [Interpretation] based on Plasma cell-free DNA by Dosage of chromosome-specific cfDNA Qualitative | LOINC | TRUE |  | 0.839 | 8,490 |
| 3005561 | Cholesterol in HDL 3 [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.836 | 0 |
| 3014859 | CD3+CD4+ (T4 helper) cells/CD3+CD8+ (T8 suppressor cells) cells [# Ratio] in Body fluid | LOINC | TRUE |  | 0.835 | 0 |
| 40758961 | Cholesterol esters [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.832 | 0 |
| 3041326 | CD3+CD4+ (T4 helper) cells/CD3+CD8+ (T8 suppressor cells) cells [# Ratio] in Tissue | LOINC | TRUE |  | 0.829 | 0 |
| 3020189 | Cholesterol in HDL 2 [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.827 | 9,530 |
| 46235242 | Fetal Trisomy 18 risk [Interpretation] based on Plasma cell-free+WBC DNA by Dosage of chromosome-specific cfDNA Qualitative | LOINC | TRUE |  | 0.822 | 49,890 |
| 3020073 | CD3+CD4+ (T4 helper) cells/CD3+CD8+ (T8 suppressor cells) cells [# Ratio] in Specimen | LOINC | TRUE |  | 0.814 | 71,700 |
| 46236728 | Fetal Trisomy 21 risk [Interpretation] based on Plasma cell-free DNA by Sequencing Qualitative | LOINC | TRUE |  | 0.805 | 0 |
| 1617201 | Trisomy 13, trisomy 18 or triploidy risk [Interpretation] in Plasma cell-free+WBC DNA Qualitative by calculation | LOINC | TRUE |  | 0.804 | 0 |
| 3043219 | CD3 cells/CD4 cells [# Ratio] in Specimen | LOINC | TRUE |  | 0.800 | 0 |
| 3015209 | CD3+CD4+ (T4 helper) cells/CD3+CD8+ (T8 suppressor cells) cells [# Ratio] in Bone marrow | LOINC | TRUE | % | 0.796 | 0 |
| 43533988 | Fetal Trisomy 21 risk [Interpretation] based on Plasma cell-free DNA by Dosage of chromosome-specific cfDNA Qualitative | LOINC | TRUE |  | 0.794 | 4,850 |
| 3037816 | CD4+CD8+ cells/cells in Blood | LOINC | TRUE | % | 0.792 | 33,660 |
| 43533847 | Fetal Trisomy 13 risk [Interpretation] based on Plasma cell-free DNA by Dosage of chromosome-specific cfDNA Qualitative | LOINC | TRUE |  | 0.788 | 58,390 |
| 46235248 | Fetal Trisomy 21 risk [Interpretation] based on Plasma cell-free+WBC DNA by Dosage of chromosome-specific cfDNA Qualitative | LOINC | TRUE |  | 0.782 | 0 |
| 46235241 | Fetal Trisomy 18 risk [Likelihood] based on Plasma cell-free+WBC DNA by Dosage of chromosome-specific cfDNA Narrative | LOINC | TRUE |  | 0.781 | 1,920 |
| 46235165 | Fetal Trisomy 13 risk [Interpretation] based on Plasma cell-free+WBC DNA by Dosage of chromosome-specific cfDNA Qualitative | LOINC | TRUE |  | 0.780 | 0 |
| 46235535 | Fetal Prader-Willi syndrome risk [Interpretation] based on Plasma cell-free+WBC DNA by Dosage of chromosome-specific cfDNA Qualitative | LOINC | TRUE |  | 0.729 | 1,290 |
| 36305144 | Age score for risk calculation | LOINC | TRUE |  | 0.640 | 0 |
| 44786676 | Probability of developing disease assessed [Likelihood] | LOINC | TRUE |  | 0.577 | 0 |
| 4194399 | Elderly at risk rating scale | SNOMED | TRUE |  | 0.575 | 0 |
| 1091995 | Prostate cancer risk [Likelihood] | LOINC | TRUE | 1 | 0.565 | 0 |
| 46235246 | Fetal Trisomy 21 prior risk [Likelihood] Based on maternal age Narrative | LOINC | TRUE |  | 0.562 | 1,960 |
| 1988260 | Cardiovascular disease 10Y risk [Likelihood] | LOINC | TRUE |  | 0.551 | 0 |
| 4214014 | Risk factor | SNOMED | TRUE |  | 0.547 | 80,830 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3299 | cd4/cd8 |  | ratio | 3956 | 1288 | 100% | name+unit+values | 0.23 | [0.3, 0.49, 0.72, 0.95, 1.25, 1.61, 1.97, 2.47, 3.29] |  |  |  |  |  | CD4 cells/CD8 cells [# Ratio] in Blood |
| 3300 | down-risuh |  |  | 19824 | 12474 | 100% | name | 100 |  |  | N[4496] |  |  |  | Down syndrome risk [Interpretation] in Serum or Plasma |
| 3301 | hdl/kol | % | % | 229219 | 49629 | 99% | name+unit+values | 0 | [21, 25, 28, 30, 33, 35, 38, 42, 47] |  | N[23298] |  |  |  | Cholesterol in HDL/Cholesterol [Mass Ratio] in Serum or Plasma |
| 3302 | hdl/kol |  |  | 2193 | 2047 | 1% | name | 100 |  |  | N[7] |  |  |  | Cholesterol in HDL/Cholesterol [Mass Ratio] in Serum or Plasma |
| 3303 | hdl/kol. | % | % | 20997 | 15359 | 99% | name+unit+values | 0 | [23, 27, 30, 33, 36, 39, 42, 45, 50] |  |  |  |  |  | Cholesterol in HDL/Cholesterol [Mass Ratio] in Serum or Plasma |
| 3304 | hdl/kol. |  |  | 175 | 174 | 1% | name | 100 |  |  |  |  |  |  | Cholesterol in HDL/Cholesterol [Mass Ratio] in Serum or Plasma |
| 3305 | igekoira | u/ml | u/ml | 238 | 224 | 88% | name+unit+values | 0 | [0.16, 0.23, 0.34, 0.56, 0.8, 1.3, 2.2, 4.24, 8.59] |  | H[136] |  |  |  | Dog dander IgE Ab [Units/volume] in Serum |
| 3306 | igekoivu | u/ml | u/ml | 241 | 236 | 84% | name+unit+values | 0 | [0.28, 0.74, 1.97, 3.4, 5.67, 7.2, 12, 20, 43.9] |  | H[169] |  |  |  | Dog epithelium IgE Ab [Units/volume] in Serum |
| 3307 | ikäriski |  |  | 21402 | 14476 | 100% | name | 100 |  |  | N[4335] |  |  |  | Age-related risk [Interpretation] |
| 3308 | koira,hils | u/ml | u/ml | 165 | 163 | 22% | name+unit+values | 0 | [0.37, 0.48, 0.61, 0.88, 1.8, 2.4, 3.8, 9.5, 29] | AF[,0.35] | A[151] |  |  |  | Dog dander IgE Ab [Units/volume] in Serum |
| 3309 | koira,hils |  |  | 596 | 565 | 78% | name+values | 78.86 | [0.39, 0.55, 0.82, 1.2, 2.2, 3, 4.5, 7.5, 16] | AF[0,0.35] AM[,0.35] | A[120] |  |  |  | Dog dander IgE Ab [Units/volume] in Serum |
| 3310 | koirae | u/ml | u/ml | 219 | 197 | 70% | name+unit+values | 0 | [0, 0.03, 0.06, 0.14, 0.27, 0.61, 1.26, 3.4, 13] | AF[,0.35] | A[100] |  |  |  | Dog epithelium IgE Ab [Units/volume] in Serum |
| 3311 | koivu | u/ml | u/ml | 204 | 197 | 23% | name+unit+values | 0 | [0.44, 0.8, 1.3, 2.4, 3.65, 6.5, 11, 18, 29] |  | A[196] |  |  |  | Birch pollen IgE Ab [Units/volume] in Serum |
| 3312 | koivu |  |  | 647 | 619 | 73% | name+values | 67.7 | [0.4, 0.76, 1.4, 2.6, 3.9, 6, 9.4, 20, 37] | AF[0,0.35] AM[,0.35] MF[,0.35] | N[12];A[216] |  |  |  | Birch pollen IgE Ab [Units/volume] in Serum |
| 3313 | koivue | u/ml | u/ml | 223 | 205 | 70% | name+unit+values | 0 | [0, 0.01, 0.09, 0.34, 0.76, 1.8, 5, 9.8, 31] | AF[0,0.35] AM[0,0.35] | N[10];A[133] |  |  |  | Birch pollen recombinant IgE Ab [Units/volume] in Serum |
| 3314 | kol/hdl |  | ratio | 397 | 276 | 100% | name+unit+values | 0 | [2.3, 2.7, 2.9, 3.2, 3.4, 3.7, 4, 4.5, 5] |  | N[207];A[71];H[36] |  |  |  | Cholesterol/Cholesterol in HDL [Mass Ratio] in Serum or Plasma |
| 3315 | kol/hdl-su |  | ratio | 980 | 739 | 100% | name+unit+values | 0.1 | [2.5, 2.7, 2.9, 3.1, 3.4, 3.6, 3.8, 4.3, 4.9] |  | H[249] |  |  |  | Cholesterol/Cholesterol in HDL [Mass Ratio] in Serum or Plasma |
| 3316 | kol/hdlsuh |  | ratio | 67038 | 40389 | 100% | name+unit+values | 0.06 | [2.3, 2.6, 2.9, 3.1, 3.4, 3.7, 4, 4.5, 5.3] |  | N[12];A[10] |  |  |  | Cholesterol/Cholesterol in HDL [Mass Ratio] in Serum or Plasma |
| 3317 | non-hdl |  | mmol/l | 80866 | 46653 | 100% | name+unit+values | 0.04 | [2.2, 2.6, 2.9, 3.2, 3.5, 3.7, 4, 4.4, 4.9] | AF[,3.8] AM[,3.8] | N[15287];A[139];H[21870] |  |  |  | Cholesterol non HDL [Moles/volume] in Serum or Plasma |
| 3318 | non-hdl | mmol/l | mmol/l | 9 | 9 | 0% | name+unit | 0 |  |  |  |  |  |  | Cholesterol non HDL [Moles/volume] in Serum or Plasma |
| 3319 | soijae | u/ml | u/ml | 69 | 67 | 64% | name+unit+values | 0 | [0, 0.01, 0.02, 0.04, 0.09, 0.13, 0.19, 0.29, 0.65] |  | A[11] |  |  |  | Soybean IgE Ab [Units/volume] in Serum |
| 3320 | tri18risuh |  |  | 18779 | 12300 | 100% | name | 100 |  |  | N[4258] |  |  |  | Trisomy 18 risk [Interpretation] in Serum or Plasma |

