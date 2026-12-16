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
Here is group 109.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3022756 | Ceruloplasmin [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 1.000 | 426,670 |
| 3020132 | Chylomicrons [Presence] in Serum or Plasma | LOINC | TRUE |  | 1.000 | 128,170 |
| 3053209 | Kappa light chains.free/Lambda light chains.free [Mass Ratio] in Serum | LOINC | TRUE | 1 | 1.000 | 651,890 |
| 3016072 | Theophylline [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 1.000 | 396,380 |
| 3037467 | Urinalysis macro (dipstick) panel - Urine | LOINC | TRUE |  | 1.000 | 282,360 |
| 1091281 | Kappa light chains.free/Lambda light chains.free [Mass Ratio] in Serum or Plasma | LOINC | TRUE | 1 | 0.986 | 0 |
| 3001686 | Cold agglutinin [Titer] in Serum or Plasma | LOINC | TRUE | 1 | 0.968 | 14,620 |
| 21493215 | Kappa light chains.free/Lambda light chains.free [Mass Ratio] in Serum by Nephelometry | LOINC | TRUE | 1 | 0.968 | 6,660 |
| 3007778 | Kappa light chains/Lambda light chains [Mass Ratio] in Serum | LOINC | TRUE | 1 | 0.940 | 325,930 |
| 3050238 | Crystals [Presence] in Synovial fluid by Light microscopy | LOINC | TRUE |  | 0.938 | 29,520 |
| 3026531 | Cold agglutinin [Titer] in Serum or Plasma by Agglutination | LOINC | TRUE | 1 | 0.936 | 12,240 |
| 3031501 | Kappa light chains.free/Lambda light chains.free [Mass Ratio] in Urine | LOINC | TRUE |  | 0.932 | 32,790 |
| 3037556 | Urate [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.926 | 38,093,470 |
| 3015615 | Complement alternate pathway AH50 [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[arb'U]/L | 0.924 | 0 |
| 3018851 | Theophylline [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.921 | 0 |
| 3032461 | Kappa light chains.free/Lambda light chains.free [Mass Ratio] in 24 hour Urine | LOINC | TRUE |  | 0.920 | 3,390 |
| 21494222 | Theophylline free [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.919 | 0 |
| 3034860 | Kappa light chains.free [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.915 | 705,000 |
| 43055507 | Theophylline [Mass/volume] in Serum or Plasma --trough | LOINC | TRUE | mg/L | 0.915 | 0 |
| 3048227 | Kappa light chains.free/Lambda light chains.free [Mass Ratio] in Cerebral spinal fluid | LOINC | TRUE |  | 0.915 | 0 |
| 3036450 | Triglyceride in Chylomicrons [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.913 | 1,310 |
| 3009072 | Theophylline [Mass/volume] in Blood | LOINC | TRUE | mg/L | 0.912 | 23,770 |
| 3052662 | Ceruloplasmin [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.910 | 0 |
| 3015504 | Ceruloplasmin [Mass/volume] in Body fluid | LOINC | TRUE | mg/L | 0.906 | 0 |
| 3011089 | Cold agglutinin [Titer] in Serum or Plasma by Cord RBC agglutination | LOINC | TRUE | 1 | 0.903 | 0 |
| 4017913 | Cold agglutinin titer | SNOMED | TRUE |  | 0.901 | 93,670 |
| 1091621 | Kappa light chains.free [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.901 | 0 |
| 3010554 | Cold agglutinin [Titer] in Serum or Plasma by Adult RBC Agglutination | LOINC | TRUE | 1 | 0.900 | 0 |
| 3017855 | Kappa light chains/Lambda light chains [Mass Ratio] in Serum by Immunoassay | LOINC | TRUE | 1 | 0.900 | 111,330 |
| 1617337 | Theophylline [Mass/volume] in Serum or Plasma --peak | LOINC | TRUE | mg/L | 0.896 | 0 |
| 21492226 | Cold agglutinin [Titer] in Serum by 4 deg C incubation --1 hour post incubation | LOINC | TRUE | 1 | 0.895 | 0 |
| 3033954 | Theophylline [Mass/volume] in Serum or Plasma by Screen method | LOINC | TRUE | mg/L | 0.893 | 0 |
| 646220 | Cold agglutinin [Measurement] in Serum | LOINC | FALSE |  | 0.890 | 0 |
| 3035806 | Cholesterol.in chylomicrons [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.887 | 0 |
| 21492225 | Cold agglutinin [Titer] in Serum by 22 degree C incubation --1 hour post incubation | LOINC | TRUE | 1 | 0.887 | 0 |
| 645358 | Chylomicrons [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.884 | 0 |
| 3013845 | Theophylline [Mass/volume] in Body fluid | LOINC | TRUE | mg/L | 0.880 | 0 |
| 648453 | Theophylline [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.880 | 0 |
| 21492227 | Cold agglutinin [Titer] in Serum by 4 deg C incubation --24 hour post incubation | LOINC | TRUE | 1 | 0.880 | 0 |
| 21492224 | Cold agglutinin [Titer] in Serum by 37 degree C incubation --1 hour post incubation | LOINC | TRUE | 1 | 0.879 | 0 |
| 37169694 | Theophylline mass concentration in serum | SNOMED | TRUE |  | 0.873 | 0 |
| 3029782 | Chylomicrons [Presence] in Body fluid | LOINC | TRUE |  | 0.872 | 1,030 |
| 3051427 | Turbidity [Presence] of Synovial fluid Qualitative | LOINC | TRUE |  | 0.869 | 8,130 |
| 3020154 | Chylomicrons [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.857 | 0 |
| 36031376 | Chylomicrons [Presence] in Urine | LOINC | TRUE |  | 0.856 | 0 |
| 3020432 | Chylomicrons [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.852 | 2,290 |
| 3001122 | Ferritin [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.851 | 17,170,840 |
| 3965241 | Ceruloplasmin [Mass/volume] in 24 hour Urine | LOINC | TRUE | g/L | 0.850 | 0 |
| 3026493 | Urate [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.849 | 1,228,620 |
| 3022683 | Crystals [type] in Synovial fluid by Light microscopy | LOINC | TRUE |  | 0.846 | 158,900 |
| 3004789 | Transferrin [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.842 | 7,008,090 |
| 3051957 | Ceruloplasmin [Mass/volume] in DBS | LOINC | TRUE | ng/L | 0.840 | 0 |
| 3017119 | Lipoproteins [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.838 | 0 |
| 3027126 | Copper [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.838 | 302,810 |
| 44817194 | Complement alternate pathway AH50 actual/normal in Serum by Immunoassay | LOINC | TRUE | % | 0.838 | 4,230 |
| 3048890 | Chylomicrons/total Lipoprotein in Serum or Plasma | LOINC | TRUE | % | 0.836 | 2,310 |
| 3040880 | Ceruloplasmin actual/normal in Serum or Plasma | LOINC | TRUE | % | 0.835 | 0 |
| 1989097 | Urate [Mass/volume] in Blood | LOINC | TRUE | mg/L | 0.834 | 0 |
| 3002400 | Iron [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.831 | 16,730,830 |
| 3034204 | Urea [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.825 | 2,687,660 |
| 3033526 | Urate [Mass/volume] in Urine | LOINC | TRUE | mg/L | 0.822 | 603,590 |
| 3028461 | Complement total hemolytic CH50 [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[arb'U]/L | 0.819 | 151,190 |
| 36031712 | Uracil [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.815 | 0 |
| 36303858 | Crystals [Presence] in Urine | LOINC | TRUE |  | 0.809 | 1,940 |
| 3050920 | Urate [Mass/volume] in Body fluid | LOINC | TRUE | mg/L | 0.809 | 9,811,630 |
| 37174451 | Alternative (AP100) complement pathway haemolytic activity percent in serum | SNOMED | TRUE |  | 0.807 | 0 |
| 647936 | Urate [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.806 | 0 |
| 3029318 | Maternal screen for fetal abnormalities such as Open Neural Tube Defects, Trisomy 21 or Trisomy 18 panel - Serum or Plasma | LOINC | TRUE |  | 0.802 | 44,370 |
| 3005020 | Calcium carbonate crystals [Presence] in Synovial fluid by Light microscopy | LOINC | TRUE |  | 0.800 | 0 |
| 3029361 | Urinalysis dipstick panel - Urine by Automated test strip | LOINC | TRUE |  | 0.800 | 2,371,690 |
| 3024258 | Complement total hemolytic CH50 [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.794 | 7,420 |
| 3036941 | Urinalysis complete panel - Urine | LOINC | TRUE |  | 0.792 | 1,136,100 |
| 3036363 | Urate crystals [Presence] in Synovial fluid by Light microscopy | LOINC | TRUE |  | 0.792 | 24,490 |
| 3019881 | Uroporphyrin [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.790 | 2,340 |
| 3000430 | Pyrophosphate crystals [Presence] in Synovial fluid by Light microscopy | LOINC | TRUE |  | 0.788 | 11,990 |
| 3023059 | Complement total hemolytic C50 [Units/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.787 | 1,290 |
| 4326400 | Crystal identification of synovial fluid | SNOMED | TRUE |  | 0.787 | 10,540 |
| 4078134 | Serum chemistry test | SNOMED | TRUE |  | 0.786 | 0 |
| 3013682 | Urea nitrogen [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.786 | 237,270,300 |
| 3018993 | Complement total hemolytic CH100 [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[arb'U]/L | 0.781 | 1,260 |
| 40760139 | Urinalysis dipstick W Reflex Microscopic panel - Urine | LOINC | TRUE |  | 0.780 | 267,200 |
| 3050129 | First trimester maternal screen panel - Serum or Plasma | LOINC | TRUE |  | 0.775 | 7,160 |
| 646381 | Complement total hemolytic CH50 [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.773 | 0 |
| 3013761 | Complement Activity Cell Surface Induced [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[arb'U]/L | 0.772 | 0 |
| 3031587 | Crystals [Presence] in Urine sediment by Light microscopy | LOINC | TRUE |  | 0.772 | 76,000 |
| 3028164 | Complement total hemolytic [Units/volume] in Blood | LOINC | TRUE | [arb'U]/L | 0.770 | 3,070 |
| 3022113 | Urinalysis microscopic panel - Urine sediment | LOINC | TRUE |  | 0.766 | 3,119,440 |
| 3050402 | First trimester maternal screen with nuchal translucency panel | LOINC | TRUE |  | 0.766 | 0 |
| 3039353 | Urinalysis microscopic panel - Urine Qualitative by Automated | LOINC | TRUE |  | 0.758 | 225,450 |
| 3030688 | Urinalysis panel - Urine by Automated | LOINC | TRUE |  | 0.755 | 989,750 |
| 3019347 | Crystals [type] in Body fluid by Light microscopy | LOINC | TRUE |  | 0.749 | 58,630 |
| 3032628 | Second trimester triple maternal screen panel - Serum or Plasma | LOINC | TRUE |  | 0.745 | 4,420 |
| 37169023 | Serum clinical chemistry | SNOMED | TRUE |  | 0.740 | 0 |
| 3051445 | Crystals [type] in Peritoneal fluid by Light microscopy | LOINC | TRUE |  | 0.738 | 0 |
| 3048886 | First and Second trimester integrated maternal screen panel | LOINC | TRUE |  | 0.736 | 0 |
| 3025856 | Turbidity [Presence] of Body fluid Qualitative | LOINC | TRUE |  | 0.734 | 152,200 |
| 40760138 | Urinalysis dipstick W Reflex Culture panel - Urine | LOINC | TRUE |  | 0.734 | 13,740 |
| 3026433 | Viscosity of Synovial fluid Qualitative | LOINC | TRUE |  | 0.733 | 15,870 |
| 4097751 | Turbidity of fluid | SNOMED | TRUE |  | 0.727 | 0 |
| 3032802 | Second trimester triple maternal screen [Interpretation] in Serum or Plasma Narrative | LOINC | TRUE |  | 0.726 | 9,020 |
| 709875 | Fetal congenital abnormalities, biochemical assays of 3 analytes (free beta-hCG, PAPP-A, AFP), time-resolved fluorescence immunoassay, maternal dried-blood spot, algorithm reported as risk scores for fetal trisomies 13/18 and 21 (Deprecated) | CPT4 | TRUE |  | 0.725 | 0 |
| 3024263 | Appearance of Synovial fluid | LOINC | TRUE |  | 0.722 | 114,780 |
| 3049518 | Second trimester penta maternal screen panel - Serum or Plasma | LOINC | TRUE |  | 0.717 | 1,300 |
| 3049557 | Second trimester penta maternal screen [Interpretation] in Serum or Plasma | LOINC | TRUE |  | 0.716 | 7,280 |
| 3034352 | Tube number of Synovial fluid | LOINC | TRUE |  | 0.704 | 0 |
| 3005920 | Turbidity [Presence] of Cerebral spinal fluid Qualitative | LOINC | TRUE |  | 0.702 | 156,630 |
| 3029467 | Turbidity [Presence] of Amniotic fluid Qualitative | LOINC | TRUE |  | 0.698 | 0 |
| 3661627 | Serum metabolic panel | SNOMED | TRUE |  | 0.690 | 0 |
| 3040771 | Viscosity of Synovial fluid | LOINC | TRUE | cP | 0.690 | 4,400 |
| 3026023 | Comprehensive metabolic 2000 panel - Serum or Plasma | LOINC | TRUE |  | 0.688 | 2,101,220 |
| 3017324 | Toxicology panel - Blood | LOINC | TRUE |  | 0.686 | 4,180 |
| 43055528 | Cholinesterase activity panel - Serum or Plasma | LOINC | TRUE |  | 0.686 | 0 |
| 3039047 | Heavy metals panel - Serum or Plasma | LOINC | TRUE |  | 0.686 | 0 |
| 3043821 | Protein and Glucose panel - Urine by Test strip | LOINC | TRUE |  | 0.684 | 0 |
| 4056982 | Synovial fluid appearance | SNOMED | TRUE |  | 0.682 | 0 |
| 3006343 | Basic metabolic 1998 panel - Serum or Plasma | LOINC | TRUE |  | 0.677 | 20,170 |
| 3022035 | Basic metabolic 2000 panel - Serum or Plasma | LOINC | TRUE |  | 0.673 | 4,632,130 |
| 36304850 | Basic metabolic and albumin panel - Serum or Plasma | LOINC | TRUE |  | 0.670 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2983 | fs-kylom-o |  |  | 13 | 6 | 100% | name | 100 |  |  |  | fS-Kylomikronit (kval) | Fasting serum | Qualitative test (also semi-quantitative) | Chylomicrons [Presence] in Serum or Plasma |
| 2984 | s-aurpulg | mg/l | mg/l | 75 | 73 | 55% | name+unit+values | 4 | [2.2, 2.5, 3.1, 3.5, 4.3, 5.4, 7.4, 16.1, 22.9] |  | N[7] |  | Serum |  | Uric acid [Mass/volume] in Serum or Plasma |
| 2985 | s-aurpulg |  |  | 62 | 60 | 45% | name | 33.87 |  |  |  |  | Serum |  | Uric acid [Mass/volume] in Serum or Plasma |
| 2986 | s-ch100al | % | % | 1598 | 1248 | 98% | name+unit+values | 0 | [46, 71, 82, 90, 98, 103, 109, 116, 129] | AF[39.14,] | N[469];A[65];L[43] | S -Komplementti, kokonaishemolyyttinen, vaihtoehtonen tie | Serum |  | Complement alternative pathway hemolytic activity (AH50) [Units/volume] in Serum |
| 2987 | s-ch100al |  |  | 39 | 32 | 2% | name | 84.62 |  |  |  | S -Komplementti, kokonaishemolyyttinen, vaihtoehtonen tie | Serum |  | Complement alternative pathway hemolytic activity (AH50) [Units/volume] in Serum |
| 2988 | s-k/l-s-v | ratio | ratio | 42563 | 13253 | 98% | name+unit+values | 0 | [0.18, 0.77, 1.01, 1.2, 1.39, 1.62, 2.01, 3.55, 14.9] | AF[0.48,1.44] AM[0.48,1.44] | N[4614];A[17001];L[1950];H[6733] |  | Serum | Free or unconjugated | Kappa light chains.free/Lambda light chains.free [Mass Ratio] in Serum |
| 2989 | s-k/l-s-v |  |  | 889 | 279 | 2% | name | 100 |  | AF[0.47,1.45] AM[0.42,1.5] | N[72];A[219] |  | Serum | Free or unconjugated | Kappa light chains.free/Lambda light chains.free [Mass Ratio] in Serum |
| 2990 | s-keliseu |  |  | 30985 | 26396 | 100% | name | 100 |  |  | N[9044] |  | Serum |  | Chemistry screening panel - Serum |
| 2991 | s-keliseul |  |  | 10249 | 8340 | 100% | name | 100 |  |  | N[770] |  | Serum |  | Chemistry screening panel - Serum |
| 2992 | s-kerulo | g/l | g/l | 1618 | 1533 | 37% | name+unit+values | 0.31 | [0.2, 0.23, 0.24, 0.26, 0.27, 0.29, 0.3, 0.32, 0.35] | AF[7.89,23.57] AM[0.19,0.4] | N[239];A[418] | S -Keruloplasmiini | Serum |  | Ceruloplasmin [Mass/volume] in Serum or Plasma |
| 2993 | s-kerulo | mg/l | mg/l | 2336 | 2202 | 54% | name+unit+values | 0.17 | [205, 235, 253, 272, 292, 310, 329, 354, 392] | AF[198.08,585.01] AM[197.79,580.63] MF[200,600] MM[200,600] | N[862];A[100];L[38];H[9] | S -Keruloplasmiini | Serum |  | Ceruloplasmin [Mass/volume] in Serum or Plasma |
| 2994 | s-kerulo |  |  | 383 | 350 | 9% | name+values | 15.4 | [0.21, 0.23, 0.24, 0.26, 0.28, 0.31, 0.37, 216, 267] | AF[11.9,35.52] AM[25.54,76.47] | A[132] | S -Keruloplasmiini | Serum |  | Ceruloplasmin [Mass/volume] in Serum or Plasma |
| 2995 | s-kyhemag | titre | titre | 184 | 105 | 17% | name+unit+values | 1.63 | [8, 16, 16, 32, 32, 64, 128, 500, 1024] |  | N[14];A[64];H[38] | S -Kylmähemagglutiniinit | Serum |  | Cold agglutinin [Titer] in Serum |
| 2996 | s-kyhemag |  |  | 877 | 724 | 83% | name | 100 |  | AF[,16] | N[160];A[71];H[68] | S -Kylmähemagglutiniinit | Serum |  | Cold agglutinin [Titer] in Serum |
| 2997 | s-thevulg |  |  | 42 | 40 | 40% | name | 47.62 |  |  |  |  | Serum |  | Theophylline [Mass/volume] in Serum or Plasma |
| 2998 | s-tr1seul |  |  | 27216 | 18496 | 100% | name | 100 |  |  | N[553] | S -Sikiön kehityshäiriöiden seulonta, ensimmäinen trimesteri | Serum |  | First trimester fetal developmental disorders screen panel - Serum |
| 2999 | sy-kide-o |  |  | 18233 | 12428 | 97% | name | 100 |  |  | N[2193];A[521] | Sy-Kiteet (kval) | Synovial fluid | Qualitative test (also semi-quantitative) | Crystals [Presence] in Synovial fluid |
| 3000 | sy-sameus |  |  | 508 | 309 | 100% | name+values | 28.74 | [1, 1, 1, 2, 2, 2, 3, 3, 3] |  | N[9];A[331] |  | Synovial fluid |  | Turbidity of Synovial fluid |
| 3001 | u-kemseu |  |  | 15299 | 4663 | 100% | name | 100 |  |  |  |  | Urine |  | Urinalysis macro (dipstick) panel - Urine |
| 3002 | u-kemseul | form | form | 1659 | 458 | 0% | name+unit+values | 0 | [0, 0, 1, 1.015, 1.02, 2, 5, 6, 6.5] |  | N[122];A[37];L[48];H[15] | U -Kemiallinen seulonta | Urine |  | Urinalysis macro (dipstick) panel - Urine |
| 3003 | u-kemseul | h | h | 100 | 96 | 0% | name+unit+values | 0 | [1, 2, 2, 2.5, 3, 3.5, 4, 4, 4] |  | N[9] | U -Kemiallinen seulonta | Urine |  | Urinalysis macro (dipstick) panel - Urine |
| 3004 | u-kemseul |  |  | 1411145 | 307918 | 100% | name | 100 |  |  | N[162994];A[9117];L[98];IND[23] | U -Kemiallinen seulonta | Urine |  | Urinalysis macro (dipstick) panel - Urine |

