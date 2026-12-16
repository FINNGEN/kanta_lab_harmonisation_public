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
Here is group 140.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3009461 | 5-Hydroxyindoleacetate [Moles/time] in 24 hour Urine | LOINC | TRUE | umol/(24.h) | 1.000 | 0 |
| 3010801 | 5-Hydroxyindoleacetate [Moles/volume] in 24 hour Urine | LOINC | TRUE | umol/L | 1.000 | 0 |
| 3030136 | 5-Hydroxyindoleacetate [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 1.000 | 0 |
| 3020485 | Acetaminophen [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 1.000 | 6,340 |
| 3009508 | Creatinine [Moles/volume] in Urine | LOINC | TRUE | mmol/L | 1.000 | 880,220 |
| 3036048 | Francisella tularensis Ab [Titer] in Serum | LOINC | TRUE | 1 | 1.000 | 0 |
| 3035933 | Granulocytes/Leukocytes in Blood | LOINC | TRUE | % | 1.000 | 1,185,480 |
| 3006571 | Granulocytes/Leukocytes in Synovial fluid | LOINC | TRUE | % | 1.000 | 8,120 |
| 3042847 | Granulocytes/Leukocytes in Cerebral spinal fluid | LOINC | TRUE | % | 1.000 | 4,810 |
| 3026051 | Granulocytes/Leukocytes in Pleural fluid | LOINC | TRUE | % | 1.000 | 48,290 |
| 3008401 | Mugwort IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 184,260 |
| 3013742 | Prealbumin [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 1.000 | 2,829,810 |
| 3033827 | Mugwort IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.963 | 0 |
| 3015433 | Francisella tularensis Ab [Titer] in Serum by Agglutination | LOINC | TRUE | 1 | 0.962 | 3,230 |
| 3005148 | 5-Hydroxyindoleacetate [Mass/time] in 24 hour Urine | LOINC | TRUE | mg/(24.h) | 0.961 | 45,760 |
| 3016616 | Dehydroepiandrosterone sulfate (DHEA-S) [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.956 | 8,290 |
| 3023028 | 5-Hydroxyindoleacetate [Mass/volume] in 24 hour Urine | LOINC | TRUE | g/L | 0.954 | 19,900 |
| 646444 | Mugwort IgE Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.952 | 0 |
| 3036309 | 5-Hydroxyindoleacetate [Moles/volume] in Urine | LOINC | TRUE | umol/L | 0.952 | 6,910 |
| 3026493 | Urate [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.951 | 1,228,620 |
| 3021106 | 5-Hydroxyindoleacetate [Mass/volume] in Serum or Plasma | LOINC | TRUE | g/L | 0.951 | 2,670 |
| 3022070 | Francisella tularensis Ab [Titer] in Serum by Latex agglutination | LOINC | TRUE | 1 | 0.946 | 0 |
| 3030321 | Francisella tularensis Ab [Titer] in Serum by Tube agglutination | LOINC | TRUE | 1 | 0.940 | 0 |
| 3029737 | Francisella tularensis IgG Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.940 | 2,080 |
| 3042807 | Francisella tularensis IgA Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.930 | 0 |
| 3029765 | Francisella tularensis IgM Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.930 | 2,090 |
| 3030954 | Francisella tularensis Ab [Titer] in Serum by Microagglutination | LOINC | TRUE | 1 | 0.930 | 0 |
| 3013797 | California Mugwort IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.927 | 0 |
| 3002617 | Acetaminophen [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.926 | 3,430,940 |
| 3010614 | Francisella tularensis Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.924 | 0 |
| 3018562 | Neutrophils/Leukocytes in Cerebral spinal fluid | LOINC | TRUE | % | 0.923 | 68,730 |
| 3004183 | Francisella tularensis Ab [Titer] in Serum by Complement fixation | LOINC | TRUE | 1 | 0.922 | 0 |
| 40765940 | Mugwort IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.920 | 0 |
| 3040902 | Mugwort IgE Ab/IgE total in Serum | LOINC | TRUE | % | 0.919 | 0 |
| 3017925 | Prealbumin [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | mg/L | 0.918 | 57,440 |
| 3027880 | Dehydroepiandrosterone (DHEA) [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.916 | 1,830 |
| 3044974 | Prealbumin [Mass/volume] in Serum or Plasma by Nephelometry | LOINC | TRUE | mg/L | 0.916 | 6,780 |
| 40759446 | Mugwort IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.913 | 0 |
| 46237024 | Prealbumin [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.910 | 0 |
| 3021385 | 5-Hydroxyindoleacetate [Mass/volume] in Urine | LOINC | TRUE | g/L | 0.909 | 23,250 |
| 40768471 | Mugwort native (nArt v) 3 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.908 | 0 |
| 3013539 | Creatinine [Moles/volume] in 24 hour Urine | LOINC | TRUE | umol/L | 0.908 | 6,710 |
| 40762887 | Creatinine [Moles/volume] in Blood | LOINC | TRUE | umol/L | 0.907 | 192,550 |
| 3013166 | Neutrophils/Leukocytes in Synovial fluid | LOINC | TRUE | % | 0.904 | 20,710 |
| 3036168 | 5-Hydroxyindoleacetate [Presence] in 24 hour Urine | LOINC | TRUE |  | 0.904 | 2,130 |
| 3000919 | Neutrophils/Leukocytes in Pleural fluid | LOINC | TRUE | % | 0.900 | 79,580 |
| 647466 | Prealbumin [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.896 | 0 |
| 42868672 | Acetaminophen [Moles/volume] in Serum or Plasma by Screen method | LOINC | TRUE | umol/L | 0.896 | 0 |
| 3026726 | Creatinine [Moles/volume] in Specimen | LOINC | TRUE | umol/L | 0.893 | 17,660 |
| 3036468 | Granulocytes/Leukocytes in Pleural fluid by Manual count | LOINC | TRUE | % | 0.893 | 19,520 |
| 40766188 | Mugwort native (nArt v) 1 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.892 | 0 |
| 42868550 | Granulocytes/Leukocytes in Pleural fluid by Automated count | LOINC | TRUE | % | 0.892 | 0 |
| 3035848 | Granulocytes/Leukocytes in Cerebral spinal fluid by Manual count | LOINC | TRUE | % | 0.886 | 53,320 |
| 42868526 | Granulocytes/Leukocytes in Synovial fluid by Automated count | LOINC | TRUE | % | 0.886 | 0 |
| 3020846 | Acetaminophen [Moles/volume] in Specimen | LOINC | TRUE | umol/L | 0.886 | 0 |
| 3040006 | Creatinine [Moles/volume] in 12 hour Urine | LOINC | TRUE | umol/L | 0.885 | 0 |
| 3051403 | 5-Hydroxyindoleacetate [Moles/volume] in Cerebral spinal fluid | LOINC | TRUE | nmol/L | 0.885 | 0 |
| 3037459 | Creatinine [Moles/volume] in Body fluid | LOINC | TRUE | umol/L | 0.885 | 1,900 |
| 3017250 | Creatinine [Mass/volume] in Urine | LOINC | TRUE | mg/L | 0.884 | 35,760,710 |
| 3013509 | Granulocytes/Leukocytes in Synovial fluid by Manual count | LOINC | TRUE | % | 0.884 | 25,690 |
| 3030862 | Granulocytes [#/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*9/L | 0.884 | 0 |
| 3030872 | Granulocytes [#/volume] in Pleural fluid | LOINC | TRUE | 10*9/L | 0.884 | 2,800 |
| 3018010 | Neutrophils/Leukocytes in Blood | LOINC | TRUE | % | 0.882 | 282,512,310 |
| 3051057 | 5-Hydroxyindoleacetate/Creatinine [Molar ratio] in 24 hour Urine | LOINC | TRUE | /10*3 | 0.882 | 0 |
| 3002590 | Prealbumin [Mass/volume] in Serum or Plasma by Electrophoresis | LOINC | TRUE | mg/L | 0.880 | 8,740 |
| 3015884 | Dehydroepiandrosterone sulfate (DHEA-S) [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.880 | 1,153,640 |
| 3040510 | Creatinine [Moles/time] in 1 hour Urine | LOINC | TRUE | mmol/(24.h) | 0.879 | 0 |
| 3038830 | Creatinine [Moles/volume] in Urine --baseline | LOINC | TRUE | mmol/L | 0.878 | 0 |
| 3020829 | Basophils/Leukocytes in Cerebral spinal fluid | LOINC | TRUE | % | 0.878 | 88,090 |
| 3027874 | Urate [Moles/volume] in Urine | LOINC | TRUE | umol/L | 0.876 | 27,490 |
| 3020564 | Creatinine [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.876 | 6,797,280 |
| 646438 | 5-Hydroxyindoleacetate [Measurement] in Urine | LOINC | FALSE |  | 0.874 | 0 |
| 3011492 | Wormwood IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.870 | 26,820 |
| 3031142 | Granulocytes [#/volume] in Synovial fluid | LOINC | TRUE | 10*9/L | 0.870 | 6,450 |
| 44786800 | Granulocytes/Leukocytes in Body fluid | LOINC | TRUE | % | 0.869 | 186,000 |
| 3044096 | 5-Hydroxyindoleacetate panel - 24 hour Urine | LOINC | TRUE |  | 0.869 | 0 |
| 3028941 | Granulocytes/Leukocytes in Pericardial fluid | LOINC | TRUE | % | 0.868 | 3,280 |
| 44816667 | 5-Hydroxyindoleacetate [Moles/volume] in Platelet rich plasma | LOINC | TRUE | nmol/L | 0.866 | 0 |
| 648931 | Acetaminophen [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.866 | 0 |
| 3019580 | Neutrophils/Leukocytes in Cerebral spinal fluid by Microscopy | LOINC | TRUE | % | 0.866 | 0 |
| 3028955 | 5-Hydroxytryptophan [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.865 | 0 |
| 3037556 | Urate [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.864 | 38,093,470 |
| 3017900 | Segmented neutrophils/Leukocytes in Cerebral spinal fluid | LOINC | TRUE | % | 0.864 | 6,520 |
| 40758694 | Phenacetin [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.862 | 0 |
| 40771531 | Immature granulocytes/Leukocytes in Cerebral spinal fluid | LOINC | TRUE | % | 0.861 | 1,560 |
| 3014670 | 5-Hydroxyindoleacetate [Mass/volume] in Cerebral spinal fluid | LOINC | TRUE | g/L | 0.861 | 0 |
| 3039522 | Prealbumin [Mass/volume] in Urine | LOINC | TRUE | mg/L | 0.860 | 0 |
| 3015183 | Erythrocyte sedimentation rate [Velocity] in Red Blood Cells | LOINC | TRUE | mm/h | 0.860 | 20,843,310 |
| 3008520 | Urate [Moles/volume] in Body fluid | LOINC | TRUE | umol/L | 0.859 | 1,860 |
| 3028566 | Urate [Moles/volume] in Specimen | LOINC | TRUE | mmol/L | 0.858 | 0 |
| 3040624 | Acetaminophen [Moles/volume] in Urine | LOINC | TRUE | umol/L | 0.857 | 0 |
| 3037577 | Monocytes/Leukocytes in Cerebral spinal fluid | LOINC | TRUE | % | 0.854 | 68,730 |
| 3030924 | Segmented neutrophils/Leukocytes in Pleural fluid | LOINC | TRUE | % | 0.853 | 0 |
| 40771542 | Immature granulocytes/Leukocytes in Synovial fluid | LOINC | TRUE | % | 0.850 | 0 |
| 3035319 | Basophils/Leukocytes in Synovial fluid | LOINC | TRUE | % | 0.849 | 15,780 |
| 3024561 | Albumin [Mass/volume] in Serum or Plasma | LOINC | TRUE | g/L | 0.848 | 246,772,240 |
| 3030571 | Basophils/Leukocytes in Pleural fluid | LOINC | TRUE | % | 0.847 | 57,750 |
| 3030913 | Segmented neutrophils/Leukocytes in Synovial fluid | LOINC | TRUE | % | 0.845 | 14,850 |
| 3008838 | Granulocytes/Leukocytes in Peritoneal fluid | LOINC | TRUE | % | 0.844 | 88,370 |
| 3044334 | Dehydroepiandrosterone sulfate (DHEA-S) [Moles/volume] in Urine | LOINC | TRUE | umol/L | 0.843 | 0 |
| 3022000 | Dehydroepiandrosterone (DHEA) [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.842 | 155,610 |
| 21494219 | Acetaminophen free [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.841 | 0 |
| 40758603 | Dehydroepiandrosterone (DHEA) [Moles/volume] in Serum or Plasma --baseline | LOINC | TRUE | umol/L | 0.838 | 0 |
| 3029791 | Prealbumin [Mass/volume] in Cord blood | LOINC | TRUE | mg/L | 0.838 | 0 |
| 3003709 | Acetaminophen [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.838 | 10,750 |
| 3011185 | Granulocytes/Leukocytes in Blood by Automated count | LOINC | TRUE | % | 0.834 | 19,828,660 |
| 40758651 | Acetazolamide [Moles/volume] in Serum or Plasma | LOINC | TRUE | mol/L | 0.832 | 0 |
| 3012713 | Urate [Moles/volume] in 24 hour Urine | LOINC | TRUE | umol/L | 0.832 | 0 |
| 1989097 | Urate [Mass/volume] in Blood | LOINC | TRUE | mg/L | 0.824 | 0 |
| 3024557 | Granulocytes/Leukocytes in Blood by Manual count | LOINC | TRUE | % | 0.824 | 1,536,140 |
| 3042301 | Urate [Moles/volume] in Synovial fluid | LOINC | TRUE | umol/L | 0.819 | 0 |
| 3003683 | Granulocytes/Leukocytes in Urine | LOINC | TRUE | % | 0.817 | 0 |
| 40759672 | Dehydroepiandrosterone sulfate (DHEA-S) [Mass/volume] in Serum or Plasma --baseline | LOINC | TRUE | ug/L | 0.814 | 0 |
| 648351 | Dehydroepiandrosterone sulfate (DHEA-S) [Mass/volume] in Serum or Plasma by LC/MS/MS | LOINC | FALSE |  | 0.811 | 0 |
| 37170413 | Prealbumin molar concentration in serum | SNOMED | TRUE |  | 0.810 | 0 |
| 3044342 | Dehydroepiandrosterone sulfate (DHEA-S) [Moles/volume] in 24 hour Urine | LOINC | TRUE | umol/L | 0.810 | 0 |
| 3051263 | Dihydroxycholestanoate [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.810 | 0 |
| 3033526 | Urate [Mass/volume] in Urine | LOINC | TRUE | mg/L | 0.809 | 603,590 |
| 3035715 | Granulocytes [#/volume] in Blood | LOINC | TRUE | 10*9/L | 0.808 | 2,932,900 |
| 3022096 | Basophils/Leukocytes in Blood | LOINC | TRUE | % | 0.807 | 262,177,290 |
| 647936 | Urate [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.807 | 0 |
| 3013707 | Erythrocyte sedimentation rate [Velocity] in Red Blood Cells by Westergren method | LOINC | TRUE | mm/h | 0.799 | 9,827,300 |
| 1091562 | Acanthocytes [Presence] in Blood | LOINC | TRUE |  | 0.775 | 0 |
| 3013688 | Erythrocyte sedimentation rate [Velocity] in Red Blood Cells by 2H Westergren method | LOINC | TRUE |  | 0.775 | 21,710 |
| 3045168 | Nucleated erythrocytes [Presence] in Blood | LOINC | TRUE |  | 0.773 | 2,797,060 |
| 1091726 | Schistocytes [Presence] in Blood | LOINC | TRUE |  | 0.769 | 0 |
| 42528622 | Erythrocyte sedimentation rate [Velocity] in Red Blood Cells by Photometric method | LOINC | TRUE | mm/h | 0.764 | 74,820 |
| 1091352 | Poikilocytosis [Presence] in Blood | LOINC | TRUE |  | 0.763 | 0 |
| 3045567 | Erythrocyte sedimentation rate [Velocity] in Red Blood Cells by 15 minute reading | LOINC | TRUE |  | 0.763 | 47,550 |
| 1091551 | Spherocytes [Presence] in Blood | LOINC | TRUE |  | 0.762 | 0 |
| 3022521 | Erythrocyte sedimentation rate [Velocity] in Red Blood Cells by Wintrobe method | LOINC | TRUE | mm/h | 0.761 | 131,710 |
| 3019251 | Erythrocyte sedimentation rate [Relative Velocity] in Red Blood Cells by Zetafuge | LOINC | TRUE |  | 0.761 | 1,150 |
| 3028468 | Fragments [Presence] in Blood by Light microscopy | LOINC | TRUE |  | 0.755 | 34,460 |
| 3005707 | Macrocytes [Presence] in Blood | LOINC | TRUE |  | 0.748 | 4,228,100 |
| 3025639 | Microcytes [Presence] in Blood | LOINC | TRUE |  | 0.741 | 4,387,280 |
| 3041228 | Erythrocyte aggregates [Presence] in Blood by Light microscopy | LOINC | TRUE |  | 0.741 | 0 |
| 4212065 | Erythrocyte sedimentation rate measurement | SNOMED | TRUE |  | 0.741 | 9,435,020 |
| 1091741 | Ovalocytes [Presence] in Blood | LOINC | TRUE |  | 0.738 | 0 |
| 434481 | Erythrocyte sedimentation rate - finding | SNOMED | TRUE |  | 0.735 | 0 |
| 4213300 | Timothy grass specific IgE antibody measurement | SNOMED | TRUE |  | 0.630 | 0 |
| 21494938 | Weed Allergen Mix 3 (Mugwort+Goosefoot or Lambs quarters+English plantain+Goldenrod+Nettle) IgE Ab RAST class [Presence] in Serum by Multidisk | LOINC | TRUE |  | 0.606 | 0 |
| 4161279 | Timothy grass specific IgG antibody measurement | SNOMED | TRUE |  | 0.603 | 0 |
| 3007664 | Weed Allergen Mix 3 (Mugwort+Goosefoot or Lambs quarters+English plantain+Goldenrod+Nettle) IgE Ab [Presence] in Serum by Multidisk | LOINC | TRUE |  | 0.599 | 0 |
| 3025979 | Weed Allergen Mix 1 (Common ragweed+Mugwort+Goosefoot or Lambs quarters+English plantain+Saltwort) IgE Ab RAST class [Presence] in Serum by Multidisk | LOINC | TRUE |  | 0.594 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3967 | -frtuab | titre | titre | 77 | 55 | 6% | name+unit | 5.19 |  |  | A[62] | -Francisella tularensis, vasta-aineet |  |  | Francisella tularensis Ab [Titer] in Serum |
| 3968 | -frtuab |  |  | 1237 | 1101 | 94% | name | 99.51 |  | AF[0,20] | N[257];A[7] | -Francisella tularensis, vasta-aineet |  |  | Francisella tularensis Ab [Titer] in Serum |
| 3969 | du-5hiaa | umol/24h | umol/24h | 179 | 150 | 26% | name+unit+values | 0 | [12.55, 16.21, 19.09, 23, 25.16, 29.92, 36.14, 46, 67.26] | AF[6.82,46.18] | N[20];A[31];L[6];H[8] | dU-Hydroksi-indolyyliasetaatti (5-) | 24-hour urine |  | 5-Hydroxyindoleacetate [Moles/time] in 24 hour Urine |
| 3970 | du-5hiaa | umol/l | umol/l | 25 | 24 | 4% | name+unit | 0 |  |  |  | dU-Hydroksi-indolyyliasetaatti (5-) | 24-hour urine |  | 5-Hydroxyindoleacetate [Moles/volume] in 24 hour Urine |
| 3971 | e-fragm |  |  | 59 | 30 | 3% | name | 16.95 |  |  |  |  | Erythrocyte |  | Fragmented erythrocytes [Presence] in Blood |
| 3972 | e-vrtark |  |  | 285513 | 116230 | 100% | name | 100 |  |  | N[75863] |  | Erythrocyte |  | Erythrocyte sedimentation rate [Length/time] in Blood |
| 3973 | l-gran | % | % | 2190 | 1503 | 100% | name+unit+values | 0 | [49, 54, 57, 60, 62.8, 65, 68, 71, 76] | AF[40,75] AM[40,75] | N[24];A[31];L[32];H[89] |  | Leukocyte |  | Granulocytes/Leukocytes in Blood |
| 3974 | li-gran | % | % | 105 | 75 | 30% | name+unit+values | 0 | [0, 0, 1, 3, 4, 10, 24, 52, 78] |  |  |  | Cerebrospinal fluid |  | Granulocytes/Leukocytes in Cerebral spinal fluid |
| 3975 | li-gran |  |  | 245 | 230 | 70% | name | 100 |  |  |  |  | Cerebrospinal fluid |  | Granulocytes/Leukocytes in Cerebral spinal fluid |
| 3976 | p-prealb | g/l | g/l | 20603 | 11517 | 97% | name+unit+values | 0.22 | [0.09, 0.13, 0.16, 0.18, 0.2, 0.22, 0.24, 0.26, 0.3] | AF[0.24,0.42] AM[0.26,0.47] MF[0.19,0.4] | N[1057];A[8832];L[3182];LL[44];H[30] | P -Prealbumiini | Plasma |  | Prealbumin [Mass/volume] in Serum or Plasma |
| 3977 | p-prealb | mg/l | mg/l | 181 | 157 | 1% | name+unit+values | 0 | [76, 127, 170, 186, 200, 220, 231, 252, 284] | AF[162.28,334.11] AM[196,382.21] | A[29];L[34] | P -Prealbumiini | Plasma |  | Prealbumin [Mass/volume] in Serum or Plasma |
| 3978 | p-prealb |  |  | 456 | 381 | 2% | name | 100 |  | AF[2.96,6.01] AM[0.23,0.42] | A[86];L[25] | P -Prealbumiini | Plasma |  | Prealbumin [Mass/volume] in Serum or Plasma |
| 3979 | p-urarasb | umol/l | umol/l | 373 | 125 | 44% | name+unit+values | 0 | [31, 40, 54, 68, 91, 113, 148, 205, 293] |  | N[47];A[130];L[133] |  | Plasma |  | Urate [Moles/volume] in Plasma |
| 3980 | pf-gran | % | % | 443 | 347 | 75% | name+unit+values | 0.9 | [1, 2, 5, 7, 10, 18, 31, 55, 80] |  | A[69] |  | Pleural fluid |  | Granulocytes/Leukocytes in Pleural fluid |
| 3981 | pf-gran |  |  | 145 | 123 | 25% | name | 100 |  |  |  |  | Pleural fluid |  | Granulocytes/Leukocytes in Pleural fluid |
| 3982 | s-5hiaa | nmol/l | nmol/l | 11195 | 3181 | 99% | name+unit+values | 0.06 | [45, 54, 62, 72, 83, 99, 127, 204, 554] | AF[0,123] AM[0,123] | N[2085];A[2559];H[915] | S-Hydroksi-indolyyliasetaatti (5-) | Serum |  | 5-Hydroxyindoleacetate [Moles/volume] in Serum or Plasma |
| 3983 | s-5hiaa |  |  | 154 | 119 | 1% | name | 81.17 |  | AF[0,123] AM[0,123] | N[14];A[35] | S-Hydroksi-indolyyliasetaatti (5-) | Serum |  | 5-Hydroxyindoleacetate [Moles/volume] in Serum or Plasma |
| 3984 | s-dheas | umol/l | umol/l | 4087 | 3163 | 92% | name+unit+values | 0.02 | [1.1, 1.9, 2.8, 3.7, 4.5, 5.4, 6.6, 7.9, 10] | AF[1.55,9.1] AM[2.77,10.79] | N[1066];A[385];L[125];H[125] | S -Dehydroepiandrosteroni, sulfaatti | Serum |  | Dehydroepiandrosterone sulfate [Moles/volume] in Serum or Plasma |
| 3985 | s-dheas |  |  | 371 | 286 | 8% | name+values | 57.95 | [1.3, 2, 3, 3.9, 5, 5.7, 7, 7.8, 9.5] | AF[1.63,10] | N[23];A[97];L[27] | S -Dehydroepiandrosteroni, sulfaatti | Serum |  | Dehydroepiandrosterone sulfate [Moles/volume] in Serum or Plasma |
| 3986 | s-ohrae | u/ml | u/ml | 153 | 153 | 52% | name+unit+values | 7.19 | [0.01, 0.02, 0.02, 0.03, 0.05, 0.09, 0.14, 0.27, 0.72] |  | N[41];A[14];H[7] | S -Ohrajauho (f6), IgE-vasta-aineet | Serum |  | Timothy grass? Ragweed... Mugwort |
| 3987 | s-ohrae |  |  | 143 | 137 | 48% | name | 91.61 |  |  | N[34] | S -Ohrajauho (f6), IgE-vasta-aineet | Serum |  | Mugwort IgE Ab [Units/volume] in Serum |
| 3988 | s-paras | umol/l | umol/l | 2942 | 1337 | 52% | name+unit+values | 2.82 | [16, 28, 44, 66, 102, 159, 269, 485, 858] | AF[65,165] AM[65,165] | N[552];A[344];L[11];H[22] | S -Parasetamoli | Serum |  | Acetaminophen [Moles/volume] in Serum or Plasma |
| 3989 | s-paras |  |  | 2723 | 1786 | 48% | name | 99.3 |  |  | N[342];A[363];L[71] | S -Parasetamoli | Serum |  | Acetaminophen [Moles/volume] in Serum or Plasma |
| 3990 | s-prealb | g/l | g/l | 38178 | 14810 | 46% | name+unit+values | 0 | [0.09, 0.12, 0.16, 0.18, 0.2, 0.22, 0.24, 0.26, 0.29] | AF[0.2,0.4] AM[0.2,0.4] MF[0.22,0.38] MM[0.23,0.41] | N[3999];A[18369];L[356];H[6] | S -Prealbumiini | Serum |  | Prealbumin [Mass/volume] in Serum or Plasma |
| 3991 | s-prealb | mg/l | mg/l | 41223 | 17176 | 50% | name+unit+values | 0 | [120, 155, 182, 203, 222, 239, 258, 279, 310] | AF[169.96,349.92] AM[199.93,389.86] MF[169.91,349.91] MM[199.68,389.75] | N[11483];A[6615];L[5698];H[448] | S -Prealbumiini | Serum |  | Prealbumin [Mass/volume] in Serum or Plasma |
| 3992 | s-prealb |  |  | 3819 | 2209 | 5% | name | 100 |  | AF[139.33,286.83] AM[166.29,324.26] MF[56.82,116.91] | N[106];A[1196];L[2136] | S -Prealbumiini | Serum |  | Prealbumin [Mass/volume] in Serum or Plasma |
| 3993 | s-prealbl | mg/l | mg/l | 9 | 7 | 100% | name+unit | 0 |  |  |  |  | Serum |  | Prealbumin [Mass/volume] in Serum or Plasma |
| 3994 | sy-gran | % | % | 1467 | 1036 | 66% | name+unit+values | 0.89 | [6, 16, 35, 58, 71, 80, 86, 90, 94] |  | N[8];A[532];H[30] |  | Synovial fluid |  | Granulocytes/Leukocytes in Synovial fluid |
| 3995 | sy-gran |  |  | 760 | 661 | 34% | name+values | 67.5 | [7, 21, 40, 60, 71, 80, 85, 89, 93] | AF[,25] AM[,25] | N[14];A[82] |  | Synovial fluid |  | Granulocytes/Leukocytes in Synovial fluid |
| 3996 | u-krealb | mmol/l | mmol/l | 79 | 62 | 100% | name+unit+values | 0 | [3.8, 4.8, 5.4, 6.5, 7.7, 9.2, 10.5, 11.6, 13.9] |  |  |  | Urine |  | Creatinine [Moles/volume] in Urine |

