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
Here is group 62.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 44786774 | Adalimumab [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 1.000 | 10,020 |
| 36304052 | Adalimumab Ab [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[arb'U]/L | 1.000 | 0 |
| 3007916 | DNA double strand Ab [Titer] in Serum | LOINC | TRUE | 1 | 1.000 | 99,720 |
| 3023420 | DNA double strand Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 1,651,460 |
| 3016284 | Epstein Barr virus nuclear Ab [Units/volume] in Serum | LOINC | TRUE | 1 | 1.000 | 3,180 |
| 3004616 | Nuclear Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 7,356,980 |
| 3037522 | Nuclear Ab [Titer] in Serum | LOINC | TRUE | 1 | 1.000 | 280,910 |
| 3021661 | Pineapple IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 28,880 |
| 3007080 | Epstein Barr virus nuclear IgG Ab [Units/volume] in Serum | LOINC | TRUE | 1 | 0.971 | 78,420 |
| 44786773 | Adalimumab Ab [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.962 | 7,420 |
| 3022222 | Epstein Barr virus Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.961 | 8,020 |
| 40769153 | Epstein Barr virus nuclear 1 IgG Ab [Units/volume] in Serum | LOINC | TRUE | 1 | 0.957 | 2,210 |
| 3029483 | DNA double strand Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[iU]/L | 0.956 | 72,970 |
| 3006033 | Epstein Barr virus nuclear IgM Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.953 | 1,250 |
| 3038026 | Centromere Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.951 | 105,230 |
| 3040662 | Nuclear Ab [Titer] in Serum by Immunoassay | LOINC | TRUE | 1 | 0.947 | 3,200 |
| 36303365 | Adalimumab [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | mg/L | 0.944 | 0 |
| 3003538 | Epstein Barr virus nuclear IgG Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[iU]/L | 0.941 | 250,540 |
| 3026331 | Pineapple IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.941 | 0 |
| 1175645 | Adalimumab Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.939 | 2,360 |
| 3050002 | Nuclear Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.939 | 242,680 |
| 40765953 | DNA double strand Ab [Presence] in Pleural fluid by Immunofluorescence | LOINC | TRUE |  | 0.937 | 0 |
| 40758040 | DNA double strand Ab [Units/volume] in Serum by Immunofluorescence | LOINC | TRUE | 10*3.[iU]/L | 0.933 | 0 |
| 3029103 | Nuclear Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.930 | 1,077,500 |
| 40766112 | DNA double strand IgG Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.929 | 3,160 |
| 3002971 | Nuclear Ab [Titer] in Serum by Immunofluorescence | LOINC | TRUE | 1 | 0.928 | 1,058,290 |
| 645823 | DNA double strand Ab [Measurement] in Serum | LOINC | FALSE |  | 0.926 | 0 |
| 36304805 | Adalimumab Ab [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | ug/L | 0.924 | 0 |
| 3027319 | Pine IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.924 | 0 |
| 3032250 | DNA double strand Ab [Units/volume] in Serum by Radioimmunoassay (RIA) | LOINC | TRUE | 10*3.[iU]/L | 0.922 | 59,620 |
| 3039162 | Centromere protein B Ab [Units/volume] in Serum | LOINC | TRUE | [arb'U] | 0.921 | 340,150 |
| 645398 | Epstein Barr virus nuclear Ab [Measurement] in Serum | LOINC | FALSE |  | 0.920 | 0 |
| 3013293 | Extractable nuclear Ab [Presence] in Serum | LOINC | TRUE |  | 0.920 | 76,040 |
| 3047184 | DNA double strand IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.919 | 114,160 |
| 645483 | DNA double strand Ab [Measurement] in Pleural fluid | LOINC | FALSE |  | 0.919 | 0 |
| 3015681 | Epstein Barr virus capsid IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.917 | 116,540 |
| 3014734 | DNA double strand Ab [Units/volume] in Body fluid | LOINC | TRUE | 10*3.[iU]/L | 0.916 | 0 |
| 3040368 | Epstein Barr virus nuclear IgG Ab [Units/volume] in Serum by Immunofluorescence | LOINC | TRUE | 10*3.[arb'U]/L | 0.916 | 0 |
| 3000723 | Epstein Barr virus nuclear Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.914 | 19,340 |
| 3018358 | Nuclear Ab [Titer] in Body fluid | LOINC | TRUE | 1 | 0.914 | 0 |
| 3015171 | Extractable nuclear Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.913 | 12,570 |
| 3024536 | Nuclear Ab pattern [Interpretation] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.909 | 986,800 |
| 40763977 | Pineapple IgE Ab/IgE total in Serum | LOINC | TRUE | % | 0.909 | 0 |
| 649009 | Nuclear Ab [Measurement] in Serum | LOINC | FALSE |  | 0.907 | 0 |
| 3030077 | Nuclear Ab [Titer] in Serum by Hep2 substrate | LOINC | TRUE | 1 | 0.907 | 211,240 |
| 649422 | Adalimumab Ab [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.903 | 0 |
| 1617227 | Adalimumab [Mass/volume] in Serum or Plasma --trough | LOINC | TRUE | mg/L | 0.903 | 0 |
| 3017779 | Centromere IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.902 | 14,500 |
| 3051935 | DNA double strand Ab [Units/volume] in Serum by Farr method | LOINC | TRUE | 10*3.[iU]/L | 0.900 | 20,430 |
| 40760543 | Extractable nuclear Ab [Presence] in Serum by Immunoblot | LOINC | TRUE |  | 0.900 | 0 |
| 3033818 | Extractable nuclear Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.898 | 3,440 |
| 3003927 | Nuclear Ab [Titer] in Synovial fluid | LOINC | TRUE | 1 | 0.898 | 0 |
| 645935 | Pineapple IgG Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.897 | 0 |
| 40766122 | Extractable nuclear Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.897 | 47,090 |
| 3003717 | DNA single strand Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.896 | 33,100 |
| 3017683 | Nuclear Ab [Presence] in Body fluid | LOINC | TRUE |  | 0.894 | 2,700 |
| 40763449 | Pineapple IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.893 | 1,040 |
| 3012718 | DNA double strand Ab [Presence] in Serum | LOINC | TRUE |  | 0.889 | 106,310 |
| 3001190 | Centromere Ab [Units/volume] in Body fluid | LOINC | TRUE | 10*3.[arb'U]/L | 0.888 | 0 |
| 37208984 | Extractable nuclear antibody presence in serum | SNOMED | TRUE |  | 0.887 | 0 |
| 40762162 | Nuclear Ab [Presence] in Serum by Hep2 substrate | LOINC | TRUE |  | 0.887 | 76,260 |
| 3041080 | DNA double strand Ab [Presence] in Body fluid | LOINC | TRUE |  | 0.887 | 0 |
| 3050143 | Nuclear Ab pattern [Interpretation] in Serum by Immunofluorescence Narrative | LOINC | TRUE |  | 0.886 | 29,540 |
| 40759479 | Pineapple IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.886 | 0 |
| 3018904 | Nuclear Ab [Titer] in Pleural fluid | LOINC | TRUE | 1 | 0.883 | 0 |
| 646468 | Centromere Ab [Measurement] in Serum | LOINC | FALSE |  | 0.882 | 0 |
| 3017497 | Pine Nut IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.881 | 20,430 |
| 3016921 | Smith extractable nuclear Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.876 | 559,850 |
| 3033099 | Centromere Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.876 | 3,300 |
| 37170563 | Pineapple specific IgE antibody arbitrary concentration in serum | SNOMED | TRUE |  | 0.874 | 0 |
| 3018050 | Australian pine IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.873 | 64,450 |
| 42529528 | Centromere protein B Ab [Units/volume] in Serum by Line blot | LOINC | TRUE | [arb'U] | 0.870 | 0 |
| 3008025 | Ribonucleoprotein extractable nuclear Ab [Presence] in Serum | LOINC | TRUE |  | 0.870 | 103,210 |
| 3023428 | Smith extractable nuclear Ab [Presence] in Serum | LOINC | TRUE |  | 0.870 | 117,310 |
| 37166968 | Adalimumab mass concentration in serum | SNOMED | TRUE |  | 0.869 | 0 |
| 40765955 | DNA double strand Ab [Titer] in Pleural fluid by Immunofluorescence | LOINC | TRUE | 1 | 0.867 | 0 |
| 3011339 | Nuclear IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.866 | 7,730 |
| 3044946 | DNA double strand Ab [Titer] in Serum by Immunofluorescence (IF) Crithidia luciliae | LOINC | TRUE | 1 | 0.865 | 18,580 |
| 3045792 | Smith extractable nuclear Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.865 | 192,760 |
| 3006999 | Ribonucleoprotein extractable nuclear Ab [Units/volume] in Serum | LOINC | TRUE | [arb'U] | 0.865 | 548,880 |
| 3003332 | Smith extractable nuclear Ab+Ribonucleoprotein extractable nuclear Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.864 | 73,490 |
| 3001775 | Smith extractable nuclear Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.863 | 1,116,270 |
| 3011874 | Unidentified extractable nuclear Ab [Presence] in Serum | LOINC | TRUE |  | 0.863 | 0 |
| 40766119 | Extractable nuclear Ab [Units/volume] in Body fluid by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.857 | 0 |
| 3012537 | Nuclear Ab pattern [Interpretation] in Serum | LOINC | TRUE |  | 0.857 | 781,830 |
| 3013960 | Nuclear Ab [Presence] in Synovial fluid | LOINC | TRUE |  | 0.857 | 0 |
| 3002118 | Nuclear IgG Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.856 | 20,650 |
| 3019942 | Ribonucleoprotein extractable nuclear Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.855 | 996,760 |
| 3008914 | Sjogrens syndrome-B extractable nuclear Ab [Presence] in Serum | LOINC | TRUE |  | 0.855 | 138,580 |
| 3038792 | Ribonucleoprotein extractable nuclear Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | [arb'U] | 0.853 | 12,900 |
| 3032065 | Neuronal nuclear Ab [Presence] in Serum by Immunoblot | LOINC | TRUE |  | 0.852 | 2,420 |
| 3042547 | Nuclear matrix Ab pattern [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.851 | 0 |
| 40765954 | DNA double strand Ab [Units/volume] in Pleural fluid by Immunoassay | LOINC | TRUE | 10*3.[iU]/L | 0.851 | 0 |
| 3000458 | DNA double strand Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.849 | 71,410 |
| 3027113 | Smith extractable nuclear Ab+Ribonucleoprotein extractable nuclear Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.848 | 197,170 |
| 3038614 | Chromosomal nuclear Ab pattern [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.846 | 0 |
| 646451 | Extractable nuclear Ab [Measurement] in Serum | LOINC | FALSE |  | 0.844 | 0 |
| 3014825 | Centromere Ab [Presence] in Serum | LOINC | TRUE |  | 0.841 | 96,340 |
| 648944 | Centromere protein B Ab [Measurement] in Serum | LOINC | FALSE |  | 0.841 | 0 |
| 645874 | Centromere IgG Ab [Measurement] in Serum | LOINC | FALSE |  | 0.840 | 0 |
| 3050604 | Nuclear dots nuclear Ab pattern [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.838 | 0 |
| 3038338 | Multiple nuclear dots nuclear Ab pattern [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.836 | 0 |
| 3039163 | Nuclear membrane pores nuclear Ab pattern [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.834 | 7,140 |
| 3042299 | inFLIXimab [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.832 | 14,130 |
| 3028045 | Nuclear Ab pattern [Interpretation] in Body fluid by Immunofluorescence | LOINC | TRUE |  | 0.831 | 82,710 |
| 36304315 | Certolizumab Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.810 | 0 |
| 40765963 | DNA double strand IgG Ab [Units/volume] in Pleural fluid by Immunoassay | LOINC | TRUE | 10*3.[iU]/L | 0.809 | 0 |
| 646903 | DNA double strand Ab [Measurement] in Body fluid | LOINC | FALSE |  | 0.803 | 0 |
| 3018233 | Nuclear Ab [Presence] in Pleural fluid | LOINC | TRUE |  | 0.802 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1711 | pf-dnan-ab |  |  | 37 | 31 | 100% | name | 100 |  |  |  |  | Pleural fluid | Antibodies | DNA double strand Ab [Presence] in Pleural fluid |
| 1712 | s-adali | mg/l | mg/l | 1299 | 800 | 68% | name+unit+values | 0.31 | [4.32, 6.32, 8, 9.28, 10.6, 12, 13.4, 15, 17.9] |  | N[40];A[108];H[10] | S -Adalimumabi | Serum |  | Adalimumab [Mass/volume] in Serum or Plasma |
| 1713 | s-adali |  |  | 615 | 360 | 32% | name+values | 18.54 | [3.3, 5.12, 6.9, 8.24, 9.36, 11.04, 13.2, 15.04, 17.84] |  |  | S -Adalimumabi | Serum |  | Adalimumab [Mass/volume] in Serum or Plasma |
| 1714 | s-adaliab | au/ml | au/ml | 268 | 210 | 11% | name+unit+values | 1.12 | [4.7, 14, 21, 36.4, 44, 61.8, 110, 180, 366.8] |  | A[86];H[57] | S -Adalimumabi, vasta-aineet | Serum |  | Adalimumab Ab [Units/volume] in Serum or Plasma |
| 1715 | s-adaliab |  |  | 2255 | 1311 | 89% | name | 99.42 |  | AM[,11.75] | N[283];A[46];H[21] | S -Adalimumabi, vasta-aineet | Serum |  | Adalimumab Ab [Units/volume] in Serum or Plasma |
| 1716 | s-adalimu | mg/l | mg/l | 2062 | 983 | 88% | name+unit+values | 0 | [3.5, 5.36, 6.88, 8.1, 9.3, 10.64, 12.08, 14, 16.96] |  | N[474];A[316] |  | Serum |  | Adalimumab [Mass/volume] in Serum or Plasma |
| 1717 | s-adalimu |  |  | 272 | 214 | 12% | name+values | 52.21 | [2.1, 3.5, 4.8, 6, 6.8, 7.7, 8.4, 9, 10] | AF[5,8] AM[5,8] | N[30];A[126] |  | Serum |  | Adalimumab [Mass/volume] in Serum or Plasma |
| 1718 | s-ana(ait) | titre | titre | 114 | 105 | 44% | name+unit+values | 0 | [200, 200, 200, 200, 400, 400, 400, 1600, 6400] |  | A[25] |  | Serum |  | Nuclear Ab [Titer] in Serum |
| 1719 | s-ana(ait) |  |  | 148 | 140 | 56% | name | 100 |  |  |  |  | Serum |  | Nuclear Ab [Presence] in Serum |
| 1720 | s-ana,s-anaab |  |  | 18 | 15 | 100% | name | 100 |  |  |  |  | Serum |  | Nuclear Ab [Presence] in Serum |
| 1721 | s-ana-ab | titre | titre | 35 | 35 | 12% | name+unit | 0 |  | AF[,320] | A[9] |  | Serum | Antibodies | Nuclear Ab [Titer] in Serum |
| 1722 | s-ana-ab |  |  | 264 | 246 | 88% | name | 88.26 |  | AF[0,276.92] AM[0,282.67] | N[115];A[16] |  | Serum | Antibodies | Nuclear Ab [Presence] in Serum |
| 1723 | s-ana-ib |  |  | 333 | 303 | 100% | name | 100 |  |  |  |  | Serum |  | Nuclear Ab [Presence] in Serum by Immunoblot |
| 1724 | s-ana-ty |  |  | 8293 | 6160 | 100% | name | 100 |  | AF[0,7] | N[733];A[819] | S -Tuma, vasta-aineet, tyypitys | Serum | Typing | Nuclear Ab pattern [Identifier] in Serum by Immunofluorescence |
| 1725 | s-anaab-a |  |  | 1886 | 1743 | 100% | name | 100 |  |  | N[869] |  | Serum |  | Nuclear Ab [Presence] in Serum |
| 1726 | s-anaabbi |  |  | 15 | 13 | 100% | name | 100 |  |  |  |  | Serum |  | Nuclear Ab [Presence] in Serum |
| 1727 | s-anaabbl |  |  | 2609 | 2218 | 100% | name | 100 |  |  | N[967] |  | Serum |  | Nuclear Ab [Presence] in Serum |
| 1728 | s-ananase | u/ml | u/ml | 50 | 49 | 54% | name+unit | 0 |  |  | N[26] | S -Ananas (f210), IgE-vasta-aineet | Serum |  | Pineapple IgE Ab [Units/volume] in Serum |
| 1729 | s-ananase |  |  | 42 | 37 | 46% | name | 100 |  |  |  | S -Ananas (f210), IgE-vasta-aineet | Serum |  | Pineapple IgE Ab [Units/volume] in Serum |
| 1730 | s-anaty-jt |  |  | 273 | 245 | 100% | name | 100 |  |  | A[14] |  | Serum | Follow-up test | Nuclear Ab [Presence] in Serum |
| 1731 | s-cenp-ab | u/ml | u/ml | 185 | 143 | 5% | name+unit+values | 0 | [1, 1, 1.2, 2, 6, 28, 51, 95, 152] |  | A[86] |  | Serum | Antibodies | Centromere B Ab [Units/volume] in Serum |
| 1732 | s-cenp-ab |  |  | 3703 | 3075 | 95% | name | 100 |  | AF[0,7] | A[78] |  | Serum | Antibodies | Centromere B Ab [Units/volume] in Serum |
| 1733 | s-dnaab | iu/ml | iu/ml | 1338 | 347 | 17% | name+unit+values | 0 | [11, 14, 18, 23, 29, 38, 50, 66, 93] | AF[,10] AM[,10] | N[21];A[674];H[589] |  | Serum |  | DNA double strand Ab [Units/volume] in Serum |
| 1734 | s-dnaab |  |  | 6421 | 4632 | 83% | name | 100 |  | AF[,10] AM[,10] MF[,10] MM[,10] | N[3216];H[11] |  | Serum |  | DNA double strand Ab [Units/volume] in Serum |
| 1735 | s-dnan-ab | iu/ml | iu/ml | 120 | 96 | 15% | name+unit+values | 0 | [1, 2, 2, 3, 4, 6, 8, 10, 20] |  | A[23] |  | Serum | Antibodies | DNA double strand Ab [Units/volume] in Serum |
| 1736 | s-dnan-ab | titre | titre | 55 | 14 | 7% | name+unit | 0 |  |  |  |  | Serum | Antibodies | DNA double strand Ab [Titer] in Serum |
| 1737 | s-dnan-ab |  |  | 612 | 489 | 78% | name | 100 |  |  | A[9] |  | Serum | Antibodies | DNA double strand Ab [Units/volume] in Serum |
| 1738 | s-dnanab | iu/ml | iu/ml | 3586 | 1648 | 13% | name+unit+values | 0 | [1, 2, 3, 6, 11, 16, 22, 34, 62] | AF[0,10] AM[0,10] | N[139];A[1535];H[319] | S -DNA, natiivi, vasta-aineet | Serum |  | DNA double strand Ab [Units/volume] in Serum |
| 1739 | s-dnanab | kiu/l | kiu/l | 1415 | 858 | 5% | name+unit+values | 0 | [0.7, 0.9, 1.1, 1.4, 1.8, 2.9, 4.7, 12, 31] | AF[0,10] AM[0,10] MF[0,10] | N[340];A[230];H[76] | S -DNA, natiivi, vasta-aineet | Serum |  | DNA double strand Ab [Units/volume] in Serum |
| 1740 | s-dnanab | titre | titre | 89 | 61 | 0% | name+unit+values | 0 | [10, 10, 20, 50, 50, 50, 160, 200, 320] | AF[0,10] AM[,10] | N[13];A[26];H[37] | S -DNA, natiivi, vasta-aineet | Serum |  | DNA double strand Ab [Titer] in Serum |
| 1741 | s-dnanab | u/ml | u/ml | 2081 | 1456 | 8% | name+unit+values | 0 | [1, 1, 1, 1, 2, 2, 3, 7, 17] | AF[,10] AM[,10] | N[28];A[265];H[57] | S -DNA, natiivi, vasta-aineet | Serum |  | DNA double strand Ab [Units/volume] in Serum |
| 1742 | s-dnanab |  |  | 19993 | 14426 | 74% | name+values | 97.56 | [1, 1.9, 3, 6, 13, 19, 29, 43, 63] | AF[0,10.01] AM[0,10] MF[0,10] MM[0,10] | N[4504];A[285];H[20] | S -DNA, natiivi, vasta-aineet | Serum |  | DNA double strand Ab [Units/volume] in Serum |
| 1743 | s-dnanab. | kiu/l | kiu/l | 3598 | 2057 | 89% | name+unit+values | 0 | [0.6, 0.8, 1, 1.3, 1.8, 2.6, 4.5, 11, 32] | AF[0,10] AM[0,10] | A[754] |  | Serum |  | DNA double strand Ab [Units/volume] in Serum |
| 1744 | s-dnanab. |  |  | 450 | 369 | 11% | name | 100 |  | AF[0,10] AM[0,10] |  |  | Serum |  | DNA double strand Ab [Units/volume] in Serum |
| 1745 | s-dnanabjt |  |  | 7 | 6 | 100% | name | 100 |  |  |  |  | Serum |  | DNA double strand Ab [Units/volume] in Serum |
| 1746 | s-ebnaab | u/ml | u/ml | 141 | 124 | 18% | name+unit+values | 0 | [53, 110, 163, 210, 268, 308, 364, 438, 514] |  | A[56];H[41] | S -Epstein-Barrin virus, tuma-antigeeni, vasta-aineet | Serum |  | Epstein Barr virus nuclear Ab [Units/volume] in Serum |
| 1747 | s-ena-ab |  |  | 20 | 19 | 100% | name | 100 |  |  |  |  | Serum | Antibodies | Extractable nuclear antigen Ab [Presence] in Serum |
| 1748 | s-ena-ab2 |  |  | 7 | 7 | 100% | name | 100 |  |  |  |  | Serum |  | Extractable nuclear antigen Ab [Presence] in Serum |
| 1749 | s-enaab | u/ml | u/ml | 3667 | 3151 | 15% | name+unit+values | 0 | [0.1, 0.1, 0.17, 0.2, 0.2, 0.2, 0.3, 0.4, 0.9] | AF[,0.7] AM[,0.7] | N[39];A[247];H[167] | S -Tuma, liukoiset antigeenit, vasta-aineet | Serum |  | Extractable nuclear antigen Ab [Units/volume] in Serum |
| 1750 | s-enaab |  |  | 20345 | 16357 | 84% | name | 100 |  | AF[,0.7] AM[,0.7] | N[1879];A[410];H[11] | S -Tuma, liukoiset antigeenit, vasta-aineet | Serum |  | Extractable nuclear antigen Ab [Units/volume] in Serum |
| 1751 | s-enaab. |  |  | 55 | 41 | 100% | name | 100 |  |  |  |  | Serum |  | Extractable nuclear antigen Ab [Units/volume] in Serum |
| 1752 | s-enaab2 |  |  | 6 | 6 | 100% | name | 100 |  |  |  |  | Serum |  | Extractable nuclear antigen Ab [Presence] in Serum |
| 1753 | s-enaabj |  |  | 1078 | 652 | 100% | name | 100 |  |  | N[12] |  | Serum |  | Extractable nuclear antigen Ab [Presence] in Serum |
| 1754 | s-enaabl |  |  | 40 | 39 | 100% | name | 67.5 |  |  | N[6] |  | Serum |  | Extractable nuclear antigen Ab [Presence] in Serum |
| 1755 | s-enaabla |  |  | 3357 | 3031 | 100% | name | 99.79 |  |  | N[1634] |  | Serum |  | Extractable nuclear antigen Ab [Presence] in Serum |
| 1756 | s-enaabse |  |  | 627 | 566 | 100% | name | 100 |  |  | N[27] |  | Serum |  | Extractable nuclear antigen Ab [Presence] in Serum |

