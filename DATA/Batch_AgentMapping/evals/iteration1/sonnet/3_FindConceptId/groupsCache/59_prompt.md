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
Here is group 59.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3039000 | Anion gap in Blood by calculation | LOINC | TRUE | mmol/L | 1.000 | 68,480,970 |
| 3045716 | Anion gap in Serum or Plasma by calculation | LOINC | TRUE | mmol/L | 1.000 | 284,864,180 |
| 3009628 | Neutrophil cytoplasmic Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 121,560 |
| 3001334 | Neutrophil cytoplasmic Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 1.000 | 123,400 |
| 3037522 | Nuclear Ab [Titer] in Serum | LOINC | TRUE | 1 | 1.000 | 280,910 |
| 3000998 | Ovalbumin IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 21,300 |
| 3004383 | Neutrophil cytoplasmic Ab.classic [Titer] in Serum by Immunofluorescence | LOINC | TRUE | 1 | 0.959 | 189,950 |
| 3047304 | Neutrophil cytoplasmic Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.950 | 0 |
| 3046294 | Neutrophil cytoplasmic Ab.classic [Titer] in Serum | LOINC | TRUE | 1 | 0.948 | 2,610 |
| 3040662 | Nuclear Ab [Titer] in Serum by Immunoassay | LOINC | TRUE | 1 | 0.947 | 3,200 |
| 3003617 | Neutrophil Cytoplasmic Ab atypical [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.942 | 6,150 |
| 3032077 | Neutrophil cytoplasmic Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.941 | 21,080 |
| 3003284 | Neutrophil cytoplasmic Ab.perinuclear [Titer] in Serum by Immunofluorescence | LOINC | TRUE | 1 | 0.940 | 193,180 |
| 3022600 | Neutrophil cytoplasmic IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.939 | 186,780 |
| 3020005 | Neutrophil cytoplasmic IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.938 | 0 |
| 3017472 | Neutrophil cytoplasmic Ab.classic [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.936 | 23,780 |
| 3036588 | Neutrophil cytoplasmic Ab.perinuclear [Presence] in Serum | LOINC | TRUE |  | 0.935 | 15,340 |
| 3036073 | Neutrophil cytoplasmic Ab.classic [Presence] in Serum | LOINC | TRUE |  | 0.934 | 20,170 |
| 3043453 | Neutrophil cytoplasmic Ab.perinuclear [Titer] in Serum | LOINC | TRUE | 1 | 0.933 | 18,110 |
| 3011265 | Neutrophil cytoplasmic Ab [Units/volume] in Serum by Immunofluorescence | LOINC | TRUE | 10*3.[arb'U]/L | 0.930 | 0 |
| 3018030 | Neutrophil cytoplasmic Ab.perinuclear [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.929 | 5,380 |
| 3002971 | Nuclear Ab [Titer] in Serum by Immunofluorescence | LOINC | TRUE | 1 | 0.928 | 1,058,290 |
| 3005878 | Neutrophil cytoplasmic IgM Ab [Presence] in Serum | LOINC | TRUE |  | 0.920 | 0 |
| 3035451 | Neutrophil cytoplasmic IgM Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.920 | 0 |
| 3036699 | Neutrophil cytoplasmic Ab.classic [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.918 | 0 |
| 3028967 | Neutrophil cytoplasmic Ab.perinuclear.atypical [Titer] in Serum by Immunofluorescence | LOINC | TRUE | 1 | 0.915 | 188,700 |
| 3018358 | Nuclear Ab [Titer] in Body fluid | LOINC | TRUE | 1 | 0.914 | 0 |
| 3014599 | Egg white IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.913 | 414,710 |
| 3040147 | Neutrophil cytoplasmic Ab [Titer] in Serum by Immunofluorescence | LOINC | TRUE | 1 | 0.912 | 13,500 |
| 3021592 | Neutrophil cytoplasmic IgA Ab [Presence] in Serum | LOINC | TRUE |  | 0.912 | 0 |
| 3003633 | Ovomucoid IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.911 | 23,010 |
| 3021391 | Anion gap in Serum or Plasma by Calculated.3Ions | LOINC | TRUE | mmol/L | 0.911 | 27,381,980 |
| 3034270 | Neutrophil cytoplasmic Ab.perinuclear [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.910 | 6,940 |
| 3007670 | Neutrophil Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.910 | 0 |
| 649009 | Nuclear Ab [Measurement] in Serum | LOINC | FALSE |  | 0.907 | 0 |
| 3018352 | Whole Egg IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.907 | 112,440 |
| 3030077 | Nuclear Ab [Titer] in Serum by Hep2 substrate | LOINC | TRUE | 1 | 0.907 | 211,240 |
| 3037278 | Anion gap in Serum or Plasma by Calculated.4Ions | LOINC | TRUE | mmol/L | 0.905 | 8,222,180 |
| 3000423 | Neutrophil cytoplasmic Ab.perinuclear [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.903 | 63,960 |
| 3015123 | Egg yolk IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.903 | 46,600 |
| 1091466 | Neutrophil cytoplasmic Ab.perinuclear.atypical [Presence] in Serum | LOINC | TRUE |  | 0.901 | 0 |
| 3035654 | Conalbumin IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.900 | 0 |
| 3004616 | Nuclear Ab [Presence] in Serum | LOINC | TRUE |  | 0.899 | 7,356,980 |
| 3010463 | Neutrophil cytoplasmic Ab [Interpretation] in Serum | LOINC | TRUE |  | 0.899 | 0 |
| 3001307 | Neutrophil Ab [Presence] in Serum | LOINC | TRUE |  | 0.898 | 7,470 |
| 3003927 | Nuclear Ab [Titer] in Synovial fluid | LOINC | TRUE | 1 | 0.898 | 0 |
| 3002538 | Oyster IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.893 | 36,660 |
| 3026712 | Neutrophil cytoplasmic Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.892 | 28,420 |
| 647872 | Neutrophil cytoplasmic Ab.perinuclear.IgG [Presence] in Serum by Immunofluorescence | LOINC | FALSE |  | 0.889 | 0 |
| 3050002 | Nuclear Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.888 | 242,680 |
| 36032372 | Anion gap in Blood by Calculated.3Ions | LOINC | TRUE | mmol/L | 0.887 | 0 |
| 43533607 | Anion gap in Blood by Calculated.4Ions | LOINC | TRUE | mmol/L | 0.886 | 91,720 |
| 3016193 | Neutrophil cytoplasmic Ab.classic [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.885 | 54,260 |
| 1988210 | Ovalbumin IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.884 | 0 |
| 3018904 | Nuclear Ab [Titer] in Pleural fluid | LOINC | TRUE | 1 | 0.883 | 0 |
| 3041690 | Neutrophil cytoplasmic Ab.perinuclear.atypical [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.883 | 14,460 |
| 3018757 | Neutrophil cytoplasmic IgG Ab [Titer] in Serum by Immunofluorescence | LOINC | TRUE | 1 | 0.882 | 12,500 |
| 46236046 | Anion gap in Serum, Plasma or Blood by Calculated.4Ions | LOINC | TRUE | mmol/L | 0.878 | 2,650 |
| 3020874 | Milk IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.876 | 229,430 |
| 3018001 | Oat IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.876 | 64,180 |
| 3040548 | Neutrophil Cytoplasmic Ab atypical [Titer] in Serum by Immunofluorescence | LOINC | TRUE | 1 | 0.876 | 10,640 |
| 646231 | Neutrophil cytoplasmic Ab.perinuclear [Measurement] in Serum | LOINC | FALSE |  | 0.876 | 0 |
| 646007 | Neutrophil cytoplasmic Ab.perinuclear.IgA [Presence] in Serum by Immunofluorescence | LOINC | FALSE |  | 0.874 | 0 |
| 3052641 | Anion gap in Body fluid by calculation | LOINC | TRUE | mmol/L | 0.872 | 0 |
| 646883 | Neutrophil cytoplasmic Ab.classic [Measurement] in Serum | LOINC | FALSE |  | 0.870 | 0 |
| 40758300 | Cytoplasmic Ab [Titer] in Serum by Immunofluorescence | LOINC | TRUE | 1 | 0.863 | 30,750 |
| 3003131 | Neutrophil cytoplasmic Ab.classic.atypical [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.849 | 0 |
| 37172236 | Perinuclear neutrophil cytoplasmic antibody arbitrary concentration in serum | SNOMED | TRUE |  | 0.848 | 0 |
| 43533606 | Anion gap in Arterial blood by Calculated.4Ions | LOINC | TRUE | mmol/L | 0.843 | 4,090 |
| 43533605 | Anion gap in Capillary blood by Calculated.4Ions | LOINC | TRUE | mmol/L | 0.820 | 0 |
| 4153005 | Plasma anion gap measurement | SNOMED | TRUE |  | 0.820 | 0 |
| 4103762 | Anion gap measurement | SNOMED | TRUE |  | 0.817 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1632 | b-angap | mmol/l | mmol/l | 51727 | 8124 | 86% | name+unit+values | 0 | [7, 8, 9, 10, 11, 12, 13, 14, 16] | AF[8,16] AM[8,16] MF[8,16] MM[8,16] | A[11853] |  | Blood |  | Anion gap in Blood |
| 1633 | b-angap |  |  | 8184 | 1531 | 14% | name+values | 98.31 | [-4, -3, -3, -2, -2, -2, -1, -1, -1] | AF[8,16] AM[8,16] | A[122] |  | Blood |  | Anion gap in Blood |
| 1634 | c-anca | titre | titre | 6 | 6 | 3% | name+unit | 0 |  |  | A[6] |  |  |  | Cytoplasmic neutrophil Ab.classic [Titer] in Serum |
| 1635 | c-anca |  |  | 204 | 165 | 97% | name | 100 |  |  | A[17] |  |  |  | Cytoplasmic neutrophil Ab.classic [Titer] in Serum |
| 1636 | c-ancapika |  |  | 101 | 99 | 100% | name | 100 |  |  | A[7] |  |  |  | Cytoplasmic neutrophil Ab.classic [Units/volume] in Serum |
| 1637 | munanvalku | u/ml | u/ml | 13 | 12 | 35% | name+unit | 0 |  |  |  |  |  |  | Ovalbumin IgE Ab [Units/volume] in Serum |
| 1638 | munanvalku |  |  | 24 | 24 | 65% | name | 75 |  |  | A[6] |  |  |  | Ovalbumin IgE Ab [Units/volume] in Serum |
| 1639 | p-anca | titre | titre | 14 | 9 | 7% | name+unit | 0 |  |  |  |  | Plasma |  | Perinuclear neutrophil Ab [Titer] in Serum |
| 1640 | p-anca |  |  | 196 | 161 | 93% | name | 100 |  |  | A[24] |  | Plasma |  | Perinuclear neutrophil Ab [Titer] in Serum |
| 1641 | p-ancapika |  |  | 101 | 100 | 100% | name | 100 |  |  |  |  | Plasma |  | Perinuclear neutrophil Ab [Units/volume] in Serum |
| 1642 | p-angap | mmol/l | mmol/l | 5888 | 3222 | 96% | name+unit+values | 0 | [6, 7, 8, 8, 9, 9, 10, 11, 13] | AF[8,16] AM[8,16] MM[8,16] | A[1802] | P -Anionivaje | Plasma |  | Anion gap in Serum or Plasma |
| 1643 | p-angap |  |  | 270 | 223 | 4% | name | 100 |  | AF[8,16] AM[8,16] |  | P -Anionivaje | Plasma |  | Anion gap in Serum or Plasma |
| 1644 | s-anaab | titre | titre | 703 | 642 | 13% | name+unit+values | 0 | [80, 80, 80, 320, 320, 320, 320, 640, 1280] | AF[0,320] AM[,320] | N[7];A[65];H[79] |  | Serum |  | Nuclear Ab [Titer] in Serum |
| 1645 | s-anaab |  |  | 4512 | 4035 | 87% | name+values | 88.72 | [80, 80, 80, 80, 320, 320, 320, 1280, 1280] | AF[0,320] AM[0,320] MF[,320] | N[92];A[60];H[99] |  | Serum |  | Nuclear Ab [Titer] in Serum |
| 1646 | s-anca |  |  | 14769 | 11566 | 100% | name | 100 |  |  | N[2434] | S -Neutrofiilien sytoplasma-antigeeni, vasta-aineet | Serum |  | Neutrophil cytoplasmic Ab [Presence] in Serum |
| 1647 | s-anca-c |  |  | 86 | 51 | 100% | name | 100 |  |  |  |  | Serum |  | Cytoplasmic neutrophil Ab.classic [Titer] in Serum |
| 1648 | s-anca-p | titre | titre | 36 | 13 | 36% | name+unit | 0 |  |  |  |  | Serum | Upright (standing) | Perinuclear neutrophil Ab [Titer] in Serum |
| 1649 | s-anca-p |  |  | 63 | 43 | 64% | name | 100 |  |  |  |  | Serum | Upright (standing) | Perinuclear neutrophil Ab [Titer] in Serum |
| 1650 | s-anca-t |  |  | 5079 | 4224 | 100% | name | 100 |  |  | N[26] |  | Serum |  | Neutrophil cytoplasmic Ab [Presence] in Serum |
| 1651 | s-ancaab |  |  | 935 | 620 | 100% | name | 100 |  |  |  |  | Serum |  | Neutrophil cytoplasmic Ab [Presence] in Serum |
| 1652 | s-ancab |  |  | 11 | 11 | 100% | name | 100 |  |  |  |  | Serum |  | Neutrophil cytoplasmic Ab [Presence] in Serum |
| 1653 | s-ancabk |  |  | 422 | 394 | 100% | name | 100 |  |  | N[172] |  | Serum |  | Neutrophil cytoplasmic Ab [Presence] in Serum |
| 1654 | s-ancak |  |  | 258 | 246 | 100% | name | 100 |  |  |  |  | Serum |  | Neutrophil cytoplasmic Ab [Presence] in Serum |
| 1655 | s-ancapik |  |  | 24 | 22 | 100% | name | 100 |  |  |  |  | Serum |  | Neutrophil cytoplasmic Ab [Units/volume] in Serum |
| 1656 | s-ancapika |  |  | 100 | 99 | 100% | name | 100 |  |  | A[10] |  | Serum |  | Neutrophil cytoplasmic Ab [Units/volume] in Serum |
| 1657 | s-ancatut |  |  | 603 | 510 | 100% | name | 100 |  |  | N[6] |  | Serum |  | Neutrophil cytoplasmic Ab [Presence] in Serum |
| 1658 | s-c-anca | titre | titre | 307 | 143 | 3% | name+unit+values | 0 | [20, 20, 40, 40, 80, 160, 160, 160, 320] | AF[0,20] AM[0,20] | A[259] |  | Serum |  | Cytoplasmic neutrophil Ab.classic [Titer] in Serum |
| 1659 | s-c-anca |  |  | 9249 | 7627 | 97% | name | 99.68 |  | AF[0,20] AM[0,20] MF[0,20] | N[75];A[35] |  | Serum |  | Cytoplasmic neutrophil Ab.classic [Titer] in Serum |
| 1660 | s-c-ancab |  |  | 342 | 327 | 100% | name | 100 |  |  | N[13] |  | Serum |  | Cytoplasmic neutrophil Ab.classic [Presence] in Serum |
| 1661 | s-c-ancif | titre | titre | 186 | 139 | 4% | name+unit+values | 0 | [20, 50, 50, 50, 50, 200, 200, 200, 1280] | AF[,20] AM[,20] | A[124];H[25] |  | Serum |  | Cytoplasmic neutrophil Ab.classic [Titer] in Serum by Immunofluorescence |
| 1662 | s-c-ancif |  |  | 4710 | 3901 | 96% | name | 99.81 |  | AF[0,20] AM[0,20] MF[,20] MM[,20] | N[1608];A[13];H[7] |  | Serum |  | Cytoplasmic neutrophil Ab.classic [Titer] in Serum by Immunofluorescence |
| 1663 | s-p-anca | titre | titre | 894 | 558 | 9% | name+unit+values | 0 | [40, 40, 80, 80, 160, 160, 160, 320, 640] | AF[0,20] AM[0,20] | A[821];H[23] |  | Serum |  | Perinuclear neutrophil Ab [Titer] in Serum |
| 1664 | s-p-anca |  |  | 8663 | 7281 | 91% | name | 99.17 |  | AF[0,20] AM[0,20] | N[63];A[82];H[13] |  | Serum |  | Perinuclear neutrophil Ab [Titer] in Serum |
| 1665 | s-p-ancab | titre | titre | 32 | 30 | 12% | name+unit | 0 |  |  | A[13];H[6] |  | Serum |  | Perinuclear neutrophil Ab [Presence] in Serum |
| 1666 | s-p-ancab |  |  | 235 | 222 | 88% | name | 100 |  |  | N[12] |  | Serum |  | Perinuclear neutrophil Ab [Presence] in Serum |
| 1667 | s-p-ancif | titre | titre | 1256 | 955 | 26% | name+unit+values | 0 | [20, 20, 50, 50, 50, 80, 200, 200, 320] | AF[,20] AM[,20] MF[,20] MM[,20] | N[328];A[562];H[101] |  | Serum |  | Perinuclear neutrophil Ab [Titer] in Serum by Immunofluorescence |
| 1668 | s-p-ancif |  |  | 3652 | 3191 | 74% | name | 99.04 |  | AF[0,20] AM[0,20] MF[,20] MM[,20] | N[745];A[52];H[21] |  | Serum |  | Perinuclear neutrophil Ab [Titer] in Serum by Immunofluorescence |
| 1669 | s.anca-t |  |  | 6 | 6 | 100% | name | 100 |  |  |  |  |  |  | Neutrophil cytoplasmic Ab [Presence] in Serum |

