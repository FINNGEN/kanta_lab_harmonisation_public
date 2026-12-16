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
Here is group 45.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3052649 | Adenosine deaminase [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 1.000 | 9,710 |
| 3036152 | Amikacin [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 1.000 | 28,680 |
| 3034780 | Angiotensin converting enzyme [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 1.000 | 208,090 |
| 3028531 | Enolase.neuron specific [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 1.000 | 29,420 |
| 3021387 | Prolactin [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*-3.[iU]/L | 1.000 | 79,800 |
| 3009471 | Fatty acids.nonesterified [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 1.000 | 125,160 |
| 3015616 | Isopropanol [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 1.000 | 0 |
| 3036203 | Isopropanol [Presence] in Serum or Plasma | LOINC | TRUE |  | 1.000 | 6,080 |
| 3004616 | Nuclear Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 7,356,980 |
| 3037522 | Nuclear Ab [Titer] in Serum | LOINC | TRUE | 1 | 1.000 | 280,910 |
| 3013603 | Prostate specific Ag [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 1.000 | 64,853,740 |
| 3035947 | Staphylolysin Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 1.000 | 0 |
| 3028050 | Streptolysin O Ab [Titer] in Serum | LOINC | TRUE | 1 | 1.000 | 164,160 |
| 3028061 | Treponema pallidum Ab [Presence] in Serum by Hemagglutination | LOINC | TRUE |  | 1.000 | 170,480 |
| 3019539 | Treponema pallidum Ab [Titer] in Serum by Hemagglutination | LOINC | TRUE | 1 | 1.000 | 90,860 |
| 3024172 | Erythropoietin (EPO) [Units/volume] in Serum or Plasma | LOINC | TRUE | [iU]/L | 0.980 | 359,580 |
| 3021236 | Streptolysin O Ab [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[iU]/L | 0.978 | 227,730 |
| 3005013 | Prostate Specific Ag Free [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.960 | 1,397,470 |
| 3004786 | Treponema pallidum Ab [Presence] in Serum by Agglutination | LOINC | TRUE |  | 0.959 | 82,360 |
| 3040662 | Nuclear Ab [Titer] in Serum by Immunoassay | LOINC | TRUE | 1 | 0.947 | 3,200 |
| 40760485 | Enolase.neuron specific [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | ug/L | 0.944 | 16,960 |
| 3002924 | Fatty acids.nonesterified [Mass/volume] in Serum or Plasma | LOINC | TRUE |  | 0.942 | 14,880 |
| 3050002 | Nuclear Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.939 | 242,680 |
| 3004338 | Enolase.neuron specific [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[arb'U]/L | 0.938 | 0 |
| 42869548 | Treponema pallidum Ab [Titer] in Serum or Plasma by Agglutination | LOINC | TRUE | 1 | 0.938 | 0 |
| 3007061 | Streptolysin O Ab [Units/volume] in Serum by Latex agglutination | LOINC | TRUE | 10*3.[iU]/L | 0.938 | 5,000 |
| 3007932 | Treponema pallidum Ab [Titer] in Serum by Latex agglutination | LOINC | TRUE | 1 | 0.937 | 0 |
| 3015834 | Enolase.neuron specific [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.936 | 1,530 |
| 42529229 | Prostate specific Ag [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | ug/L | 0.934 | 470,000 |
| 21491979 | Prolactin monomeric [Units/volume] in Serum or Plasma | LOINC | TRUE | [arb'U]/L | 0.933 | 0 |
| 3002131 | Prostate specific Ag [Units/volume] in Serum or Plasma | LOINC | TRUE | [iU]/L | 0.933 | 73,930 |
| 3015128 | Streptolysin O Ab [Units/volume] in Body fluid | LOINC | TRUE | 10*3.[iU]/L | 0.931 | 7,480 |
| 3004722 | Prolactin [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.930 | 1,509,540 |
| 3029103 | Nuclear Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.930 | 1,077,500 |
| 3036065 | Streptolysin O Ab [Titer] in Serum by Latex agglutination | LOINC | TRUE | 1 | 0.929 | 0 |
| 3002971 | Nuclear Ab [Titer] in Serum by Immunofluorescence | LOINC | TRUE | 1 | 0.928 | 1,058,290 |
| 3009960 | Adenosine deaminase [Enzymatic activity/volume] in Blood | LOINC | TRUE | U/L | 0.928 | 1,650 |
| 3009710 | Isopropanol [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.928 | 22,650 |
| 3016103 | Fatty acids [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.927 | 3,620 |
| 3037249 | Prostate specific Ag [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.925 | 0 |
| 3046268 | Streptolysin O Ab [Mass/volume] in Serum | LOINC | TRUE | ug/L | 0.924 | 106,530 |
| 3037123 | Amikacin [Mass/volume] in Serum or Plasma --trough | LOINC | TRUE | mg/L | 0.923 | 249,460 |
| 3010055 | Treponema pallidum Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.923 | 0 |
| 42529228 | Prolactin [Units/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | 10*-3.[iU]/L | 0.922 | 0 |
| 3048833 | Staphylolysin Ab [Units/volume] in Body fluid | LOINC | TRUE | 10*3.[arb'U]/L | 0.921 | 0 |
| 3019832 | Treponema pallidum Ab [Presence] in Serum | LOINC | TRUE |  | 0.920 | 2,043,280 |
| 3000051 | Isopropanol [Presence] in Serum or Plasma by Screen method | LOINC | TRUE |  | 0.920 | 3,360 |
| 40759747 | Amikacin [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.920 | 0 |
| 3029555 | Fatty acids.nonesterified [Moles/volume] in Serum or Plasma --1st specimen fasting | LOINC | TRUE | mmol/L | 0.919 | 0 |
| 3029054 | Fatty acids.nonesterified [Moles/volume] in Serum or Plasma --5th specimen fasting | LOINC | TRUE | mmol/L | 0.919 | 0 |
| 3032218 | Fatty acids.nonesterified [Moles/volume] in Serum or Plasma --3rd specimen fasting | LOINC | TRUE | mmol/L | 0.918 | 0 |
| 3036335 | Angiotensin converting enzyme [Enzymatic activity/volume] in Blood | LOINC | TRUE | U/L | 0.916 | 8,170 |
| 3049111 | Enolase.neuron specific [Mass/volume] in Body fluid | LOINC | TRUE | ug/L | 0.916 | 0 |
| 3004593 | Baker's yeast IgA Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.915 | 43,300 |
| 40761580 | Fatty acids.nonesterified [Moles/volume] in Serum or Plasma --6th specimen fasting | LOINC | TRUE | mmol/L | 0.915 | 0 |
| 3024286 | Treponema pallidum Ab [Presence] in Serum by Immobilization | LOINC | TRUE |  | 0.914 | 0 |
| 3018358 | Nuclear Ab [Titer] in Body fluid | LOINC | TRUE | 1 | 0.914 | 0 |
| 3049473 | Enolase.neuron specific [Mass/volume] in Serum or Plasma by Radioimmunoassay (RIA) | LOINC | TRUE | ug/L | 0.914 | 0 |
| 40765159 | Fatty acids.nonesterified [Moles/volume] in Serum or Plasma --10th specimen fasting | LOINC | TRUE | mmol/L | 0.914 | 0 |
| 3001138 | Prostate Specific Ag Free [Units/volume] in Serum or Plasma | LOINC | TRUE | [iU]/L | 0.910 | 109,040 |
| 3011520 | Treponema pallidum Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.909 | 261,010 |
| 42529562 | Prostate Specific Ag Free [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | ug/L | 0.909 | 33,990 |
| 649009 | Nuclear Ab [Measurement] in Serum | LOINC | FALSE |  | 0.907 | 0 |
| 3030077 | Nuclear Ab [Titer] in Serum by Hep2 substrate | LOINC | TRUE | 1 | 0.907 | 211,240 |
| 3032697 | Fatty acids.nonesterified [Moles/volume] in Serum or Plasma --4th specimen fasting | LOINC | TRUE | mmol/L | 0.907 | 0 |
| 21491864 | Prolactin.dimeric [Units/volume] in Serum or Plasma | LOINC | TRUE | [arb'U]/L | 0.906 | 0 |
| 40761579 | Fatty acids.nonesterified [Moles/volume] in Serum or Plasma --7th specimen fasting | LOINC | TRUE | mmol/L | 0.906 | 0 |
| 647790 | Streptolysin O Ab [Measurement] in Serum | LOINC | FALSE |  | 0.906 | 0 |
| 3045488 | Treponema pallidum Ab [Titer] in Serum by Immunofluorescence | LOINC | TRUE | 1 | 0.906 | 0 |
| 3031591 | Treponema pallidum Ab [Titer] in Cerebral spinal fluid by Hemagglutination | LOINC | TRUE | 1 | 0.905 | 0 |
| 3042793 | Prostate specific Ag.protein bound [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.903 | 35,240 |
| 3004772 | Treponema pallidum Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.902 | 518,360 |
| 3005831 | Streptolysin O Ab [Units/volume] in Synovial fluid | LOINC | TRUE | 10*3.[iU]/L | 0.900 | 0 |
| 44816844 | Macroprolactin [Units/volume] in Serum or Plasma | LOINC | TRUE | [arb'U]/L | 0.899 | 0 |
| 3008977 | Amikacin [Mass/volume] in Serum or Plasma --peak | LOINC | TRUE | mg/L | 0.899 | 12,650 |
| 3042779 | Enolase.neuron specific [Mass/volume] in Cerebral spinal fluid | LOINC | TRUE | ug/L | 0.899 | 1,850 |
| 21494227 | Amikacin free [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.898 | 0 |
| 3003927 | Nuclear Ab [Titer] in Synovial fluid | LOINC | TRUE | 1 | 0.898 | 0 |
| 3018337 | Streptolysin O Ab [Presence] in Serum | LOINC | TRUE |  | 0.897 | 4,380 |
| 40762330 | Prostate Specific Ag Free [Mass/volume] in Body fluid | LOINC | TRUE | ug/L | 0.896 | 817,280 |
| 3036349 | Prostate Specific Ag Free [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.894 | 7,430 |
| 646862 | Prostate specific Ag [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.894 | 0 |
| 649172 | Prostate Specific Ag Free [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.894 | 0 |
| 3017683 | Nuclear Ab [Presence] in Body fluid | LOINC | TRUE |  | 0.894 | 2,700 |
| 647727 | Enolase.neuron specific [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.893 | 0 |
| 645164 | Isopropanol [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.893 | 0 |
| 3032915 | Prostate specific Ag [Mass/volume] in Urine | LOINC | TRUE | ug/L | 0.892 | 0 |
| 3029998 | Treponema pallidum Ab [Presence] in Cerebral spinal fluid by Hemagglutination | LOINC | TRUE |  | 0.890 | 0 |
| 37208851 | Streptolysin O antibody titre in serum | SNOMED | TRUE |  | 0.888 | 0 |
| 3051055 | Staphylolysin Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.887 | 0 |
| 3008092 | Baker's yeast IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.887 | 47,520 |
| 40762162 | Nuclear Ab [Presence] in Serum by Hep2 substrate | LOINC | TRUE |  | 0.887 | 76,260 |
| 3052881 | Baker's yeast IgA Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.886 | 22,490 |
| 3038011 | Prostate specific Ag [Mass/volume] in Semen | LOINC | TRUE | ug/L | 0.884 | 0 |
| 3003099 | Streptolysin O Ab [Units/volume] in Serum --1st specimen | LOINC | TRUE | 10*3.[iU]/L | 0.884 | 0 |
| 1616626 | Enolase.neuron specific [Mass/volume] in Aspirate | LOINC | TRUE | ug/L | 0.884 | 0 |
| 3052038 | Prostate specific Ag [Mass/volume] in Body fluid | LOINC | TRUE | ug/L | 0.884 | 385,950 |
| 3041631 | Isopropanol [Presence] in Blood | LOINC | TRUE |  | 0.884 | 0 |
| 3018904 | Nuclear Ab [Titer] in Pleural fluid | LOINC | TRUE | 1 | 0.883 | 0 |
| 37175304 | Anti-Müllerian hormone mass concentration in serum | SNOMED | TRUE |  | 0.883 | 0 |
| 3037437 | Adenosine deaminase [Enzymatic activity/volume] in Body fluid | LOINC | TRUE | U/L | 0.883 | 4,130 |
| 3022976 | Prolactin [Units/volume] in Serum or Plasma by 3rd IS | LOINC | TRUE |  | 0.882 | 0 |
| 3010487 | Treponema pallidum Ab [Units/volume] in Serum by Latex agglutination | LOINC | TRUE | 10*3.[arb'U]/L | 0.882 | 0 |
| 3037098 | Prostate Specific Ag Free [Mass/volume] in Semen | LOINC | TRUE | ug/L | 0.882 | 0 |
| 3048400 | Enolase.neuron specific [Mass/volume] in Cerebral spinal fluid by Immunoassay | LOINC | TRUE | ug/L | 0.880 | 8,770 |
| 646651 | Prolactin [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.880 | 0 |
| 3005574 | Amikacin [Mass/volume] in Serum or Plasma --trough post extended interval dosing | LOINC | TRUE | mg/L | 0.879 | 0 |
| 3013293 | Extractable nuclear Ab [Presence] in Serum | LOINC | TRUE |  | 0.877 | 76,040 |
| 3008080 | Adenosine monophosphate deaminase [Enzymatic activity/volume] in Serum | LOINC | TRUE | U/L | 0.877 | 0 |
| 3019258 | Amikacin [Mass/volume] in Body fluid | LOINC | TRUE | mg/L | 0.877 | 0 |
| 3035510 | Gentamicin [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.876 | 148,440 |
| 3034933 | Prolactin monomeric [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.875 | 9,380 |
| 3015481 | Prolactin [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | ug/L | 0.874 | 97,750 |
| 3052507 | Netilmicin [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.874 | 0 |
| 3015881 | Streptolysin O Ab [Units/volume] in Serum --2nd specimen | LOINC | TRUE | 10*3.[iU]/L | 0.873 | 0 |
| 40762469 | Amikacin [Mass/volume] in Serum or Plasma --post dialysis | LOINC | TRUE | mg/L | 0.873 | 0 |
| 3015458 | Brewer's yeast IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.869 | 0 |
| 3001006 | Isopropanol [Presence] in Urine | LOINC | TRUE |  | 0.867 | 92,890 |
| 40759272 | Candida albicans IgA Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.866 | 0 |
| 3011339 | Nuclear IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.866 | 7,730 |
| 647414 | Erythropoietin (EPO) [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.862 | 0 |
| 645324 | Treponema pallidum Ab [Measurement] in Serum | LOINC | FALSE |  | 0.862 | 0 |
| 3030011 | Isopropanol [Moles/volume] in Body fluid | LOINC | TRUE | mmol/L | 0.861 | 0 |
| 3031296 | Isopropyl ether [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.861 | 0 |
| 3041244 | Adenosine deaminase [Enzymatic activity/volume] in Synovial fluid | LOINC | TRUE | U/L | 0.861 | 0 |
| 3017500 | Isopropanol [Moles/volume] in Specimen | LOINC | TRUE | mmol/L | 0.860 | 0 |
| 3049738 | Baker's yeast IgG Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.858 | 33,730 |
| 37473903 | Anti-Mullerian hormone molar concentration in serum | SNOMED | FALSE |  | 0.858 | 0 |
| 3013960 | Nuclear Ab [Presence] in Synovial fluid | LOINC | TRUE |  | 0.857 | 0 |
| 3036428 | Adenosine deaminase [Enzymatic activity/volume] in Pleural fluid | LOINC | TRUE | U/L | 0.851 | 19,740 |
| 3011407 | Baker's yeast IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.851 | 63,790 |
| 646463 | Baker's yeast IgA Ab [Measurement] in Serum | LOINC | FALSE |  | 0.849 | 0 |
| 37172344 | Saccharomyces cerevisiae IgA antibody in serum qualitative result | SNOMED | TRUE |  | 0.848 | 0 |
| 3018349 | Isopropanol [Moles/volume] in Urine | LOINC | TRUE | mmol/L | 0.848 | 0 |
| 3020710 | Acetone [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.844 | 7,400 |
| 3006212 | Brewer's yeast IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.844 | 3,920 |
| 3034552 | Adenosine deaminase [Enzymatic activity/volume] in Cerebral spinal fluid | LOINC | TRUE | U/L | 0.843 | 12,680 |
| 3008402 | Methanol [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.836 | 0 |
| 44816943 | Adenosine deaminase [Enzymatic activity/volume] in DBS | LOINC | TRUE | umol/h/L | 0.835 | 0 |
| 3047826 | Mullerian inhibiting substance [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.834 | 221,180 |
| 3022859 | Acetone [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.834 | 169,680 |
| 3037275 | Staphylococcus aureus Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.834 | 0 |
| 3001740 | Acetylcholinesterase [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.833 | 0 |
| 3029213 | Adenosine deaminase [Enzymatic activity/volume] in Pericardial fluid | LOINC | TRUE | U/L | 0.833 | 22,240 |
| 3033252 | Adenosine deaminase [Enzymatic activity/volume] in Peritoneal fluid | LOINC | TRUE | U/L | 0.832 | 7,600 |
| 3052052 | Ethanol+Methanol+Isopropyl alcohol+Acetone [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.829 | 0 |
| 3040491 | Angiotensin converting enzyme [Enzymatic activity/volume] in Pleural fluid | LOINC | TRUE | U/L | 0.829 | 0 |
| 3026400 | Ethanol [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.824 | 50,870 |
| 3010866 | Cholinesterase [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.817 | 33,080 |
| 37165351 | ACE (angiotensin converting enzyme) enzyme activity in serum | SNOMED | TRUE |  | 0.817 | 0 |
| 3049189 | Streptococcus sp exoenzyme Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.815 | 0 |
| 3009991 | Angiotensin converting enzyme [Enzymatic activity/volume] in Cerebral spinal fluid | LOINC | TRUE | U/L | 0.810 | 12,630 |
| 3039179 | Angiotensin converting enzyme [Enzymatic activity/volume] in Peritoneal fluid | LOINC | TRUE | U/L | 0.809 | 0 |
| 3018595 | Inhibin A [Mass/volume] in Serum or Plasma | LOINC | TRUE | pg/L | 0.806 | 219,340 |
| 37169081 | Erythropoietin mass concentration in plasma | SNOMED | TRUE |  | 0.806 | 0 |
| 42529221 | Mullerian inhibiting substance [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | ug/L | 0.800 | 12,120 |
| 3008019 | Hyaluronidase Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.799 | 0 |
| 3007808 | Renin [Enzymatic activity/volume] in Plasma | LOINC | TRUE | ng/mL/h | 0.798 | 267,720 |
| 37168460 | Erythropoietin mass concentration in serum | SNOMED | TRUE |  | 0.797 | 0 |
| 3035485 | Oxytocin [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[arb'U]/L | 0.797 | 0 |
| 3049799 | Mullerian inhibiting substance [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 0.796 | 0 |
| 3013495 | Streptokinase Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.788 | 0 |
| 3012620 | Inhibin [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.786 | 2,850 |
| 3045781 | Inhibin B [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.782 | 14,490 |
| 3031441 | Tripeptide aminopeptidase [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.781 | 0 |
| 3036969 | Erythropoietin (EPO) given [Units/volume] of Dose | LOINC | TRUE | [iU]/L | 0.779 | 0 |
| 645118 | Mullerian inhibiting substance [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.775 | 0 |
| 3018171 | Choriogonadotropin [Units/volume] in Serum or Plasma | LOINC | TRUE | [iU]/L | 0.773 | 8,059,370 |
| 42529222 | Mullerian inhibiting substance [Moles/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | pmol/L | 0.771 | 0 |
| 3016244 | Insulin [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*-3.[iU]/L | 0.765 | 993,040 |
| 3009201 | Thyrotropin [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*-3.[iU]/L | 0.755 | 78,070,970 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1172 | fs-ace | u/l | u/l | 35702 | 17530 | 91% | name+unit+values | 0.04 | [20, 27, 32, 37, 42, 47, 54, 63, 77] | AF[13.3,65.28] AM[13.43,65.15] MF[12.67,69] MM[9,67.5] | N[8078];A[5704];L[53];H[1602] | fS-Angiotensiini-1-konvertaasi | Fasting serum |  | Angiotensin converting enzyme [Enzymatic activity/volume] in Serum or Plasma |
| 1173 | fs-ace |  |  | 3563 | 2171 | 9% | name+values | 90.18 | [12, 22, 29, 34, 39, 45, 50, 61, 75] | AF[11.79,65.81] AM[13.1,65.82] | N[1136];A[705];L[39];H[31] | fS-Angiotensiini-1-konvertaasi | Fasting serum |  | Angiotensin converting enzyme [Enzymatic activity/volume] in Serum or Plasma |
| 1174 | p-prl | mu/l | mu/l | 10969 | 6514 | 98% | name+unit+values | 0 | [139, 185, 223, 260, 305, 361, 435, 568, 902] | AF[102,498.47] AM[85.96,325.64] MF[102,496.09] | N[872];A[3035];L[63];H[441];HH[29] | P -Prolaktiini | Plasma |  | Prolactin [Units/volume] in Serum or Plasma |
| 1175 | p-prl |  |  | 173 | 132 | 2% | name | 100 |  | AF[102,496] | A[52] | P -Prolaktiini | Plasma |  | Prolactin [Units/volume] in Serum or Plasma |
| 1176 | p-psa | ug/l | ug/l | 469764 | 94516 | 88% | name+unit+values | 0.19 | [0.26, 0.53, 0.82, 1.2, 1.7, 2.47, 3.6, 5.6, 9.64] | AM[0,5.79] | N[101761];A[59291];H[27798];HH[27] | P -Prostataspesifinen antigeeni | Plasma |  | Prostate specific Ag [Mass/volume] in Serum or Plasma |
| 1177 | p-psa |  |  | 66771 | 18537 | 12% | name | 100 |  | AM[0,5.92] | N[18461];A[68] | P -Prostataspesifinen antigeeni | Plasma |  | Prostate specific Ag [Mass/volume] in Serum or Plasma |
| 1178 | s-ace | u/l | u/l | 2203 | 1402 | 74% | name+unit+values | 0.18 | [20, 28, 34, 38, 43, 48, 54, 61, 75] | AF[14.37,56.27] AM[14.4,56.27] | N[27];A[721] |  | Serum |  | Angiotensin converting enzyme [Enzymatic activity/volume] in Serum or Plasma |
| 1179 | s-ace |  |  | 782 | 684 | 26% | name+values | 20.46 | [22, 31, 35, 39, 43, 47, 52, 58, 66] | AF[19.69,60.91] AM[19.27,60.77] | N[9];A[287] |  | Serum |  | Angiotensin converting enzyme [Enzymatic activity/volume] in Serum or Plasma |
| 1180 | s-ada | u/l | u/l | 4425 | 3204 | 94% | name+unit+values | 1.24 | [7, 8, 9, 10, 12, 13, 15, 17, 21] | AF[0,15] AM[0.17,15.01] | N[564];A[1019];H[171] | S -Adenosiinideaminaasi | Serum |  | Adenosine deaminase [Enzymatic activity/volume] in Serum or Plasma |
| 1181 | s-ada |  |  | 269 | 234 | 6% | name | 85.13 |  | AF[,15] AM[0,15] | A[17] | S -Adenosiinideaminaasi | Serum |  | Adenosine deaminase [Enzymatic activity/volume] in Serum or Plasma |
| 1182 | s-amh | ug/l | ug/l | 10355 | 7851 | 87% | name+unit+values | 0.4 | [0.42, 0.86, 1.3, 1.75, 2.23, 2.86, 3.62, 4.73, 7.06] | AF[0.36,7.77] | N[3443];A[424];L[224];H[251] | S -Anti-Muller hormoni | Serum |  | Anti-Mullerian hormone [Mass/volume] in Serum or Plasma |
| 1183 | s-amh |  |  | 1490 | 893 | 13% | name+values | 93.56 | [0.71, 1.1, 1.6, 2.1, 2.7, 3.46, 4.28, 5.21, 6.65] | AF[0.35,7.57] | N[320];A[108];L[95] | S -Anti-Muller hormoni | Serum |  | Anti-Mullerian hormone [Mass/volume] in Serum or Plasma |
| 1184 | s-ami | mg/l | mg/l | 323 | 87 | 50% | name+unit+values | 0 | [1.3, 1.5, 1.7, 2.3, 2.9, 3.7, 5.6, 8, 14.8] |  | N[50] | S -Amikasiini | Serum |  | Amikacin [Mass/volume] in Serum or Plasma |
| 1185 | s-ami |  |  | 326 | 56 | 50% | name | 100 |  |  | N[49] | S -Amikasiini | Serum |  | Amikacin [Mass/volume] in Serum or Plasma |
| 1186 | s-ana | titre | titre | 23310 | 17027 | 26% | name+unit+values | 1.56 | [80, 160, 160, 320, 320, 320, 400, 1280, 1280] | AF[0.13,318.63] AM[0,318.06] MF[0,318.49] MM[0,311.9] | N[4373];A[4463];H[2121] | S -Tuma, vasta-aineet | Serum |  | Nuclear Ab [Titer] in Serum |
| 1187 | s-ana |  |  | 67305 | 52544 | 74% | name | 100 |  | AF[0.04,315.34] AM[0,315.04] MF[0,314.31] MM[0,318.7] | N[19249];A[704];H[139] | S -Tuma, vasta-aineet | Serum |  | Nuclear Ab [Presence] in Serum |
| 1188 | s-asca |  |  | 331 | 307 | 79% | name | 100 |  |  | N[89] | S -Saccharomyces cerevisiae, vasta-aineet | Serum |  | Saccharomyces cerevisiae IgA Ab [Units/volume] in Serum |
| 1189 | s-ast | iu/ml | iu/ml | 2545 | 2308 | 45% | name+unit+values | 0 | [53, 67.2, 79, 94, 113, 141, 179, 244, 415] | AF[0,236.21] AM[0,258.91] | N[576];A[239];H[252];HH[11] | S -Antistreptolysiini | Serum |  | Streptolysin O Ab [Units/volume] in Serum |
| 1190 | s-ast | titre | titre | 7 | 7 | 0% | name+unit | 0 |  |  |  | S -Antistreptolysiini | Serum |  | Streptolysin O Ab [Titer] in Serum |
| 1191 | s-ast | u/ml | u/ml | 438 | 394 | 8% | name+unit+values | 3.88 | [31, 41, 53, 71, 94, 136, 200, 409, 904] | AF[0,199] AM[0,199] | N[40];A[76];H[50] | S -Antistreptolysiini | Serum |  | Streptolysin O Ab [Units/volume] in Serum |
| 1192 | s-asta | iu/ml | iu/ml | 256 | 227 | 10% | name+unit+values | 16.41 | [2, 2, 2, 2, 3, 4, 4, 6, 8] | AF[,2] AM[,2] | N[18];A[94];H[24] | S -Antistafylolysiini | Serum |  | Staphylolysin Ab [Units/volume] in Serum |
| 1193 | s-asta | u/ml | u/ml | 11 | 11 | 0% | name+unit | 0 |  |  |  | S -Antistafylolysiini | Serum |  | Staphylolysin Ab [Units/volume] in Serum |
| 1194 | s-asta |  |  | 2348 | 2117 | 90% | name | 99.36 |  | AF[0,2] AM[0,2] | N[642];A[18];H[11] | S -Antistafylolysiini | Serum |  | Staphylolysin Ab [Units/volume] in Serum |
| 1195 | s-epo | iu/l | iu/l | 2562 | 2029 | 26% | name+unit+values | 0.43 | [4.9, 6.9, 8.8, 10.7, 13, 15.4, 19.6, 28.8, 50.1] | AF[4.3,29] AM[4.3,28.99] | N[356];A[662];L[24];H[24] | S -Erytropoietiini | Serum |  | Erythropoietin [Units/volume] in Serum or Plasma |
| 1196 | s-epo | u/l | u/l | 6837 | 5459 | 70% | name+unit+values | 0 | [4.4, 6.4, 8, 9.8, 11.8, 14.3, 18.3, 27.3, 55.9] | AF[5.08,23.96] AM[5.03,24.24] | N[1292];A[1398];L[427];H[604] | S -Erytropoietiini | Serum |  | Erythropoietin [Units/volume] in Serum or Plasma |
| 1197 | s-epo |  |  | 271 | 250 | 3% | name | 100 |  | AF[4.86,25.36] AM[4.82,25.62] | A[145];L[58] | S -Erytropoietiini | Serum |  | Erythropoietin [Units/volume] in Serum or Plasma |
| 1198 | s-ffa | mmol/l | mmol/l | 518 | 96 | 100% | name+unit+values | 0 | [0.03, 0.04, 0.08, 0.13, 0.19, 0.28, 0.44, 0.58, 0.75] |  |  |  | Serum |  | Fatty acids.nonesterified [Moles/volume] in Serum or Plasma |
| 1199 | s-fpsa | ug/l | ug/l | 29 | 28 | 100% | name+unit | 0 |  |  |  |  | Serum |  | Prostate specific Ag.free [Mass/volume] in Serum or Plasma |
| 1200 | s-ipro | mmol/l | mmol/l | 51 | 46 | 7% | name+unit | 68.63 |  |  |  | S -Isopropanoli | Serum |  | Isopropanol [Moles/volume] in Serum or Plasma |
| 1201 | s-ipro |  |  | 686 | 530 | 93% | name | 100 |  |  | N[156] | S -Isopropanoli | Serum |  | Isopropanol [Presence] in Serum or Plasma |
| 1202 | s-nse | ug/l | ug/l | 10781 | 5433 | 98% | name+unit+values | 0.04 | [9.3, 11, 12, 13, 14.34, 16, 19, 24, 44.4] | AF[0,16.9] AM[0,17.06] MF[0,17.96] MM[0,17.95] | N[1667];A[2848];H[994];HH[9] | S -Neuronispesifinen enolaasi | Serum |  | Enolase.neuron specific [Mass/volume] in Serum or Plasma |
| 1203 | s-nse |  |  | 228 | 202 | 2% | name+values | 50 | [8.6, 10, 10.8, 12, 14, 17, 20.3, 23.6, 29.1] | AF[0,16.52] AM[0,16.4] | A[67] | S -Neuronispesifinen enolaasi | Serum |  | Enolase.neuron specific [Mass/volume] in Serum or Plasma |
| 1204 | s-prl | miu/l | miu/l | 1647 | 1529 | 5% | name+unit+values | 0 | [99, 123, 142, 161, 182, 206, 242, 295, 454] | AF[96,770] AM[54.33,363.13] | N[169];A[21];L[90];H[74] | S -Prolaktiini | Serum |  | Prolactin [Units/volume] in Serum or Plasma |
| 1205 | s-prl | mu/l | mu/l | 33340 | 19561 | 93% | name+unit+values | 0.12 | [116, 154, 188, 223, 266, 318, 394, 527, 841] | AF[92.89,503.24] AM[83.62,331.92] MF[72.92,489.09] MM[84.55,325.15] | N[7521];A[5394];L[647];H[3647] | S -Prolaktiini | Serum |  | Prolactin [Units/volume] in Serum or Plasma |
| 1206 | s-prl |  |  | 816 | 561 | 2% | name | 100 |  | AF[93.92,496.62] AM[86,324] | N[13];A[165];L[130] | S -Prolaktiini | Serum |  | Prolactin [Units/volume] in Serum or Plasma |
| 1207 | s-psa | mg/l | mg/l | 7 | 7 | 0% | name+unit | 0 |  | AM[,6.21] |  | S -Prostataspesifinen antigeeni | Serum |  | Prostate specific Ag [Mass/volume] in Serum or Plasma |
| 1208 | s-psa | ug/l | ug/l | 103374 | 44515 | 95% | name+unit+values | 0 | [0.39, 0.57, 0.75, 0.96, 1.24, 1.63, 2.26, 3.3, 5.4] | AM[0,4.5] | N[30083];A[3829];AA[13];H[7924];HH[24] | S -Prostataspesifinen antigeeni | Serum |  | Prostate specific Ag [Mass/volume] in Serum or Plasma |
| 1209 | s-psa |  |  | 5115 | 2118 | 5% | name | 100 |  | AM[0,5.7] | N[752];A[17];AA[16];L[6] | S -Prostataspesifinen antigeeni | Serum |  | Prostate specific Ag [Mass/volume] in Serum or Plasma |
| 1210 | s-tpha | titre | titre | 1797 | 333 | 15% | name+unit+values | 0 | [160, 160, 320, 640, 640, 1280, 3200, 3200, 6400] | AF[,80] AM[,80] | N[89];A[785];H[840] | S -Treponema pallidum, hemagglutinaatio | Serum |  | Treponema pallidum Ab [Titer] in Serum by Hemagglutination |
| 1211 | s-tpha |  |  | 10349 | 6232 | 85% | name | 99.68 |  | AF[0,80] AM[,80] | N[1572];A[73];H[13] | S -Treponema pallidum, hemagglutinaatio | Serum |  | Treponema pallidum Ab [Presence] in Serum by Hemagglutination |

