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
Here is group 49.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3001308 | Cholesterol in LDL [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 1.000 | 3,110,520 |
| 3001729 | Color of Synovial fluid | LOINC | TRUE |  | 1.000 | 149,080 |
| 3013023 | Jo-1 extractable nuclear Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 100,380 |
| 40759850 | Jo-1 extractable nuclear Ab [Presence] in Serum by Immunoblot | LOINC | TRUE |  | 1.000 | 8,580 |
| 3015302 | Jo-1 extractable nuclear Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 1.000 | 296,730 |
| 3017950 | Salicylates [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 1.000 | 0 |
| 3022725 | Serotonin [Moles/volume] in Serum | LOINC | TRUE | nmol/L | 1.000 | 6,930 |
| 3008486 | Thyroxine (T4) free [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 1.000 | 1,747,240 |
| 3026989 | Triiodothyronine (T3) Free [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 1.000 | 153,240 |
| 42868691 | Thyroxine (T4) free [Moles/volume] in Serum or Plasma by Dialysis | LOINC | TRUE | pmol/L | 1.000 | 0 |
| 3051671 | S100 calcium binding protein B [Mass/volume] in Serum | LOINC | TRUE | ug/L | 0.976 | 7,010 |
| 3045238 | Jo-1 extractable nuclear IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.973 | 1,540 |
| 3024675 | Thyroxine (T4) free [Mass/volume] in Serum or Plasma by Dialysis | LOINC | TRUE | ng/L | 0.971 | 186,110 |
| 3047171 | Jo-1 extractable nuclear IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.969 | 68,440 |
| 3036086 | Jo-1 extractable nuclear Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.969 | 74,590 |
| 3008598 | Thyroxine (T4) free [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.949 | 29,415,200 |
| 3014620 | Thyroxine (T4) [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.948 | 16,320 |
| 3018576 | Jo-1 extractable nuclear Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.948 | 14,630 |
| 42529255 | Triiodothyronine (T3) Free [Moles/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | pmol/L | 0.941 | 0 |
| 3020013 | Alkaline phosphatase.intestinal [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.940 | 11,270 |
| 3026925 | Triiodothyronine (T3) Free [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.940 | 4,863,590 |
| 3021759 | Jo-1 extractable nuclear Ab [Units/volume] in Serum by Immunofluorescence | LOINC | TRUE | 10*3.[arb'U]/L | 0.939 | 3,690 |
| 3006250 | Jo-1 extractable nuclear Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.939 | 0 |
| 3017916 | Jo-1 extractable nuclear Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.938 | 27,120 |
| 3005551 | Serotonin [Moles/volume] in Blood | LOINC | TRUE | umol/L | 0.938 | 0 |
| 3008304 | Triiodothyronine (T3) [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.938 | 8,360 |
| 42529232 | Thyroxine (T4) free [Moles/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | pmol/L | 0.934 | 0 |
| 1175998 | Cholesterol in LDL 2 [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.934 | 0 |
| 3035085 | Serotonin [Moles/volume] in Plasma | LOINC | TRUE | umol/L | 0.932 | 0 |
| 1175889 | Cholesterol in LDL 1 [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.931 | 0 |
| 42529053 | Jo-1 extractable nuclear IgG Ab [Presence] in Serum by Line blot | LOINC | TRUE |  | 0.929 | 0 |
| 1989242 | Jo-1 extractable nuclear Ab [Units/volume] in Serum by Line blot | LOINC | TRUE | 10*3.[arb'U]/L | 0.928 | 1,600 |
| 1175571 | Cholesterol in LDL 3 [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.928 | 0 |
| 647285 | Jo-1 extractable nuclear Ab [Measurement] in Serum | LOINC | FALSE |  | 0.926 | 0 |
| 3000787 | Salicylates [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.925 | 1,017,310 |
| 1175617 | Cholesterol in LDL 5 [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.925 | 0 |
| 36031644 | S100 calcium binding protein B [Mass/volume] in Serum by Immunoassay | LOINC | TRUE | ug/L | 0.925 | 0 |
| 40766124 | Jo-1 extractable nuclear Ab [Units/volume] in Body fluid by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.920 | 23,240 |
| 3028437 | Cholesterol in LDL [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.919 | 124,476,490 |
| 1175794 | Cholesterol in LDL 7 [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.919 | 0 |
| 40766262 | Jo-1 extractable nuclear Ab [Presence] in Body fluid | LOINC | TRUE |  | 0.918 | 0 |
| 3022487 | Cholesterol in VLDL [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.916 | 28,650 |
| 3014505 | Jo-1 extractable nuclear Ab [Presence] in Serum by Immune diffusion (ID) | LOINC | TRUE |  | 0.914 | 1,220 |
| 42870305 | Alkaline phosphatase.intestinal 2 [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.911 | 0 |
| 42870306 | Alkaline phosphatase.intestinal 3 [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.911 | 0 |
| 1175225 | Cholesterol in LDL 6 [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.911 | 0 |
| 42870529 | Cholesterol in LDL [Moles/volume] in Serum or Plasma by Direct assay | LOINC | TRUE | mmol/L | 0.909 | 316,650 |
| 1761544 | S100 calcium binding protein B [Mass/volume] in Body fluid | LOINC | TRUE | ug/L | 0.906 | 0 |
| 648643 | Jo-1 extractable nuclear IgG Ab [Measurement] in Serum | LOINC | FALSE |  | 0.905 | 0 |
| 42868690 | Salicylates [Moles/volume] in Serum or Plasma by Screen method | LOINC | TRUE | mmol/L | 0.904 | 0 |
| 3017761 | Creatine kinase isoenzymes [Interpretation] in Serum or Plasma | LOINC | TRUE |  | 0.901 | 152,760 |
| 3033625 | Serotonin [Mass/volume] in Serum | LOINC | TRUE | ug/L | 0.900 | 31,650 |
| 3035995 | Alkaline phosphatase [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.897 | 233,686,740 |
| 646156 | Thyroxine (T4) free [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.895 | 0 |
| 3009347 | Lactate dehydrogenase isoenzymes [Interpretation] in Serum or Plasma | LOINC | TRUE |  | 0.895 | 8,190 |
| 3027320 | Salicylates [Moles/volume] in Specimen | LOINC | TRUE | mmol/L | 0.894 | 0 |
| 40758706 | Salicylamide [Moles/volume] in Serum or Plasma | LOINC | TRUE |  | 0.893 | 0 |
| 647113 | Triiodothyronine (T3) Free [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.893 | 0 |
| 42529254 | Triiodothyronine (T3) [Moles/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | nmol/L | 0.892 | 0 |
| 3048150 | Creatine kinase.MB [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.892 | 2,250 |
| 21492517 | Salicylurate [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.890 | 0 |
| 3044625 | Serotonin [Moles/volume] in Urine | LOINC | TRUE | umol/L | 0.888 | 0 |
| 40761932 | Thyroxine (T4) free [Mass/volume] in Serum or Plasma --baseline | LOINC | TRUE | ng/L | 0.882 | 0 |
| 3027828 | Triiodothyronine (T3).reverse [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.882 | 1,580 |
| 42529233 | Thyroxine (T4) free [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | ng/L | 0.881 | 502,830 |
| 42529231 | Thyroxine (T4) [Moles/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | nmol/L | 0.880 | 0 |
| 3010340 | Triiodothyronine (T3) [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.879 | 3,023,810 |
| 42529256 | Triiodothyronine (T3) Free [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | ng/L | 0.878 | 62,250 |
| 3010657 | Triiodothyronine (T3) Free [Mass/volume] in Serum or Plasma by Dialysis | LOINC | TRUE | ng/L | 0.877 | 43,110 |
| 3050659 | S100 calcium binding protein B [Mass/volume] in Cerebral spinal fluid | LOINC | TRUE | ug/L | 0.876 | 0 |
| 649070 | Salicylates [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.875 | 0 |
| 3024830 | Lactate dehydrogenase 4/Lactate dehydrogenase.total in Serum or Plasma by Electrophoresis | LOINC | TRUE | % | 0.870 | 26,420 |
| 3018419 | Salicylates [Moles/volume] in Urine | LOINC | TRUE | mmol/L | 0.869 | 0 |
| 43055511 | Salicylates [Mass/volume] in Serum or Plasma --trough | LOINC | TRUE | mg/L | 0.868 | 0 |
| 3005309 | Salicylates [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.867 | 1,490 |
| 3007858 | Lactate dehydrogenase 3/Lactate dehydrogenase.total in Serum or Plasma by Electrophoresis | LOINC | TRUE | % | 0.864 | 26,380 |
| 3023919 | Lactate dehydrogenase 2/Lactate dehydrogenase.total in Serum or Plasma by Electrophoresis | LOINC | TRUE | % | 0.859 | 26,350 |
| 46235077 | Alkaline phosphatase [Enzymatic activity/volume] in Serum, Plasma or Blood | LOINC | TRUE | U/L | 0.859 | 64,100 |
| 40762242 | Creatine kinase.macromolecular [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.853 | 0 |
| 3007970 | Alkaline phosphatase.bile [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.853 | 0 |
| 3016363 | Thyroxine (T4) free [Units/volume] in Serum or Plasma --baseline | LOINC | TRUE | 10*-3.[iU]/L | 0.846 | 0 |
| 1616488 | Thyroxine (T4) free [Moles/volume] in Cord blood | LOINC | TRUE | pmol/L | 0.844 | 0 |
| 3049867 | Creatine kinase isoenzymes [Interpretation] in Serum or Plasma Narrative | LOINC | TRUE |  | 0.843 | 0 |
| 3035400 | Alkaline phosphatase.liver [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.842 | 16,160 |
| 3020233 | Acid phosphatase [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.841 | 8,620 |
| 3036604 | Creatine kinase isoenzymes [Interpretation] in Serum or Plasma by Electrophoresis | LOINC | TRUE |  | 0.840 | 2,520 |
| 3028622 | Alkaline phosphatase.lung [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.838 | 0 |
| 3049516 | Lactate dehydrogenase isoenzymes [Interpretation] in Serum or Plasma Narrative | LOINC | TRUE |  | 0.837 | 0 |
| 3024025 | Serotonin [Mass/volume] in Plasma | LOINC | TRUE | ug/L | 0.836 | 7,510 |
| 3044881 | Creatine kinase [Presence] in Body fluid | LOINC | TRUE |  | 0.835 | 0 |
| 3019482 | Serotonin [Moles/volume] in 24 hour Urine | LOINC | TRUE | umol/L | 0.835 | 0 |
| 1761676 | Lactate dehydrogenase.macromolecular [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.834 | 0 |
| 3007220 | Creatine kinase [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.833 | 25,107,120 |
| 3003860 | Alkaline phosphatase.regan [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U | 0.831 | 0 |
| 3024263 | Appearance of Synovial fluid | LOINC | TRUE |  | 0.831 | 114,780 |
| 3025124 | Lactate dehydrogenase 4 [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.829 | 0 |
| 3022563 | Serotonin [Mass/volume] in Blood | LOINC | TRUE | ug/L | 0.827 | 30,790 |
| 3006769 | Lactate dehydrogenase 3 [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.817 | 0 |
| 3006762 | Serine [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.814 | 13,040 |
| 3017861 | Lactate dehydrogenase 2 [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.812 | 21,760 |
| 3006898 | Lactate dehydrogenase 1/Lactate dehydrogenase.total in Serum or Plasma by Electrophoresis | LOINC | TRUE | % | 0.810 | 39,460 |
| 3005662 | Lactate dehydrogenase 1/Lactate dehydrogenase 2 [Enzymatic activity ratio] in Serum or Plasma | LOINC | TRUE |  | 0.810 | 1,840 |
| 647812 | Lactate dehydrogenase [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.810 | 0 |
| 3028955 | 5-Hydroxytryptophan [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.809 | 0 |
| 3048917 | Creatine kinase isoenzymes [Interpretation] in Serum or Plasma by Electrophoresis Narrative | LOINC | TRUE |  | 0.805 | 0 |
| 3005785 | Creatine kinase.MB [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.804 | 8,158,990 |
| 3012481 | Lactate dehydrogenase 5/Lactate dehydrogenase.total in Serum or Plasma by Electrophoresis | LOINC | TRUE | % | 0.801 | 26,680 |
| 3015040 | Creatine kinase.BB/Creatine kinase.total in Serum or Plasma | LOINC | TRUE | % | 0.799 | 8,830 |
| 1091713 | Lactate dehydrogenase 1/Lactate dehydrogenase.total in Urine | LOINC | TRUE | % | 0.795 | 0 |
| 3027193 | Lactate dehydrogenase [Presence] in Urine | LOINC | TRUE |  | 0.793 | 0 |
| 3025240 | Lactate dehydrogenase 4 [Enzymatic activity/volume] in Serum or Plasma by Chemical separation | LOINC | TRUE | U/L | 0.791 | 0 |
| 3008270 | Lactate dehydrogenase 4/Lactate dehydrogenase.total in Urine by Electrophoresis | LOINC | TRUE | % | 0.790 | 0 |
| 3016436 | Lactate dehydrogenase [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE |  | 0.789 | 11,396,950 |
| 3004711 | Lactate dehydrogenase 3 [Enzymatic activity/volume] in Serum or Plasma by Chemical separation | LOINC | TRUE | U/L | 0.787 | 0 |
| 3016307 | Lactate dehydrogenase 3/Lactate dehydrogenase.total in Urine by Electrophoresis | LOINC | TRUE | % | 0.783 | 0 |
| 3005783 | Lactate dehydrogenase 1 [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.783 | 1,060 |
| 3027010 | Lactate dehydrogenase 5 [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.782 | 0 |
| 3015475 | Lactate dehydrogenase 2/Lactate dehydrogenase.total in Urine by Electrophoresis | LOINC | TRUE | % | 0.779 | 0 |
| 3000809 | Color of Pleural fluid | LOINC | TRUE |  | 0.774 | 120,830 |
| 37208807 | Lactate dehydrogenase 1 enzyme activity in serum | SNOMED | TRUE |  | 0.772 | 0 |
| 4056982 | Synovial fluid appearance | SNOMED | TRUE |  | 0.771 | 0 |
| 3965143 | Calprotectin [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.769 | 0 |
| 3021660 | Color of Peritoneal fluid | LOINC | TRUE |  | 0.766 | 170,480 |
| 3005332 | Color of Pericardial fluid | LOINC | TRUE |  | 0.765 | 3,100 |
| 1617175 | Brain-derived neurotrophic factor [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.757 | 0 |
| 3027370 | Insulin-like growth factor binding protein 3 [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.753 | 130,760 |
| 3006906 | Calcium [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.752 | 385,861,400 |
| 3012584 | Beta 2 glycoprotein 1 [Mass/volume] in Serum or Plasma | LOINC | TRUE | g/L | 0.750 | 0 |
| 40758955 | Cathepsin S [Mass/volume] in Serum or Plasma | LOINC | TRUE | g/L | 0.750 | 0 |
| 3038077 | Color of Cerebral spinal fluid | LOINC | TRUE |  | 0.743 | 162,900 |
| 4094913 | Color of fluid | SNOMED | TRUE |  | 0.741 | 0 |
| 3015579 | Color of Body fluid | LOINC | TRUE |  | 0.738 | 1,978,170 |
| 1259679 | Color of Spun Pericardial fluid | LOINC | TRUE |  | 0.715 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1294 | -jo-1 |  |  | 819 | 714 | 100% | name | 100 |  |  | A[17] |  |  |  | Jo-1 extractable nuclear Ab [Presence] in Serum |
| 1295 | jo-1 | u/ml | u/ml | 36 | 22 | 2% | name+unit | 0 |  |  |  |  |  |  | Jo-1 extractable nuclear Ab [Units/volume] in Serum |
| 1296 | jo-1 |  |  | 1509 | 1322 | 98% | name | 100 |  |  | N[26];A[7] |  |  |  | Jo-1 extractable nuclear Ab [Presence] in Serum |
| 1297 | jo-1-ib |  |  | 113 | 109 | 100% | name | 100 |  |  |  |  |  |  | Jo-1 extractable nuclear Ab [Presence] in Serum by Immunoblot |
| 1298 | p-sldl | mmol/l | mmol/l | 2970 | 947 | 91% | name+unit+values | 0 | [1.5, 1.8, 2.1, 2.3, 2.6, 2.9, 3.2, 3.5, 4.1] | AF[0,3] AM[0,3] | N[1877];A[68];H[968] |  | Plasma |  | Cholesterol in LDL [Moles/volume] in Serum or Plasma |
| 1299 | p-sldl |  |  | 282 | 234 | 9% | name | 86.52 |  | AF[0,3] AM[0,3] | H[37] |  | Plasma |  | Cholesterol in LDL [Moles/volume] in Serum or Plasma |
| 1300 | p-t3-v | pmol/l | pmol/l | 87185 | 23356 | 99% | name+unit+values | 0.04 | [3.5, 3.8, 4.1, 4.3, 4.6, 4.8, 5.1, 5.5, 6.2] | AF[2.92,6.49] AM[2.88,6.43] MF[2.64,5.83] MM[2.62,5.96] | N[21329];A[7221];L[575];H[2877] | P -Trijodityroniini, vapaa | Plasma | Free or unconjugated | Triiodothyronine (T3) Free [Moles/volume] in Serum or Plasma |
| 1301 | p-t3-v |  |  | 1023 | 798 | 1% | name | 100 |  | AF[2.82,6.17] AM[2.8,6.09] | A[198];L[70];H[45] | P -Trijodityroniini, vapaa | Plasma | Free or unconjugated | Triiodothyronine (T3) Free [Moles/volume] in Serum or Plasma |
| 1302 | p-t4-v | pmol/l | pmol/l | 1186699 | 282178 | 98% | name+unit+values | 0.01 | [12, 13, 14, 14.7, 15.3, 16, 17, 18, 19.6] | AF[10.81,21.8] AM[10.81,21.8] MF[10.55,20.27] MM[10.51,20.17] | N[343489];A[56460];AA[9];L[8558];LL[26];H[10561];HH[285] | P -Tyroksiini, vapaa | Plasma | Free or unconjugated | Thyroxine (T4) free [Moles/volume] in Serum or Plasma |
| 1303 | p-t4-v |  |  | 21077 | 13804 | 2% | name | 100 |  | AF[10.54,21.4] AM[10.53,21.4] MF[10.28,20.63] | N[733];A[714];L[120];LL[100];H[16] | P -Tyroksiini, vapaa | Plasma | Free or unconjugated | Thyroxine (T4) free [Moles/volume] in Serum or Plasma |
| 1304 | p-t4v | pmol/l | pmol/l | 110932 | 30444 | 95% | name+unit+values | 0 | [12.6, 13.7, 14.5, 15.2, 15.9, 16.6, 17.4, 18.4, 20] | AF[10.96,21.89] AM[10.97,21.91] MF[11.7,21.2] MM[11.57,21.26] | N[630];A[1939];L[1526];LL[14];H[2842] |  | Plasma |  | Thyroxine (T4) free [Moles/volume] in Serum or Plasma |
| 1305 | p-t4v |  |  | 5757 | 4154 | 5% | name | 100 |  | AF[10.94,21.81] AM[10.91,21.73] | A[19] |  | Plasma |  | Thyroxine (T4) free [Moles/volume] in Serum or Plasma |
| 1306 | s-5-ht | nmol/l | nmol/l | 231 | 172 | 87% | name+unit+values | 0 | [98, 210, 392, 489, 647, 823, 919, 1107, 1583] | AF[227.46,1135.77] AM[250.45,1080.45] | N[68];A[99];L[14];H[10] | S -Hydroksitryptamiini (5-) | Serum |  | Serotonin [Moles/volume] in Serum |
| 1307 | s-5-ht |  |  | 35 | 18 | 13% | name | 40 |  |  | A[18] | S -Hydroksitryptamiini (5-) | Serum |  | Serotonin [Moles/volume] in Serum |
| 1308 | s-ck-is |  |  | 331 | 293 | 100% | name | 100 |  |  | N[64] | S -Kreatiinikinaasi, isoentsyymit | Serum | Isoenzymes | Creatine kinase isoenzymes [Presence] in Serum or Plasma |
| 1309 | s-dt4v | pmol/l | pmol/l | 82 | 63 | 100% | name+unit+values | 0 | [9.9, 11, 12, 13, 14, 15, 16, 17, 18] | AF[8,21] |  |  | Serum |  | Thyroxine (T4) free [Moles/volume] in Serum or Plasma by Dialysis |
| 1310 | s-jo-1 |  |  | 42 | 41 | 100% | name | 100 |  |  |  |  | Serum |  | Jo-1 extractable nuclear Ab [Presence] in Serum |
| 1311 | s-ld-2 | % | % | 200 | 192 | 92% | name+unit+values | 1 | [31.2, 33, 34, 35.1, 36.5, 37.5, 38.6, 39.5, 41.4] | AF[29.21,41.83] AM[29,42] | N[33];A[18] |  | Serum |  | Lactate dehydrogenase 2/Lactate dehydrogenase.total [Mass Fraction] in Serum or Plasma |
| 1312 | s-ld-2 |  |  | 17 | 16 | 8% | name | 100 |  |  |  |  | Serum |  | Lactate dehydrogenase 2/Lactate dehydrogenase.total [Mass Fraction] in Serum or Plasma |
| 1313 | s-ld-3 | % | % | 198 | 190 | 91% | name+unit+values | 1.01 | [16.7, 18.6, 20, 20.8, 21.5, 22.4, 23.4, 24.4, 25.8] | AF[17,26.09] AM[17,26] | N[25];A[28];H[7] |  | Serum |  | Lactate dehydrogenase 3/Lactate dehydrogenase.total [Mass Fraction] in Serum or Plasma |
| 1314 | s-ld-3 |  |  | 19 | 18 | 9% | name | 68.42 |  |  |  |  | Serum |  | Lactate dehydrogenase 3/Lactate dehydrogenase.total [Mass Fraction] in Serum or Plasma |
| 1315 | s-ld-4 | % | % | 195 | 189 | 91% | name+unit+values | 1.03 | [5.6, 6.8, 7.4, 8.1, 8.5, 9.3, 10, 10.9, 12.2] | AF[5.96,12.13] AM[6,12] | N[29];A[33];H[6] |  | Serum |  | Lactate dehydrogenase 4/Lactate dehydrogenase.total [Mass Fraction] in Serum or Plasma |
| 1316 | s-ld-4 |  |  | 19 | 18 | 9% | name | 68.42 |  |  |  |  | Serum |  | Lactate dehydrogenase 4/Lactate dehydrogenase.total [Mass Fraction] in Serum or Plasma |
| 1317 | s-ld-is |  |  | 247 | 233 | 100% | name | 100 |  |  | N[32] | S -Laktaattidehydrogenaasi, isoentsyymit | Serum | Isoenzymes | Lactate dehydrogenase isoenzymes [Presence] in Serum or Plasma |
| 1318 | s-s100 | ug/l | ug/l | 277 | 118 | 94% | name+unit+values | 0.72 | [0.03, 0.04, 0.05, 0.06, 0.07, 0.08, 0.11, 0.16, 0.26] |  | N[28];A[67];H[11] | S -Proteiini S100 | Serum |  | S100 calcium binding protein B [Mass/volume] in Serum or Plasma |
| 1319 | s-s100 |  |  | 18 | 15 | 6% | name | 100 |  |  |  | S -Proteiini S100 | Serum |  | S100 calcium binding protein B [Mass/volume] in Serum or Plasma |
| 1320 | s-salis | mmol/l | mmol/l | 61 | 15 | 21% | name+unit | 0 |  |  | N[25] | S -Salisylaatit | Serum |  | Salicylates [Moles/volume] in Serum or Plasma |
| 1321 | s-salis | umol/l | umol/l | 97 | 20 | 34% | name+unit | 5.15 |  |  | A[23] | S -Salisylaatit | Serum |  | Salicylates [Moles/volume] in Serum or Plasma |
| 1322 | s-salis |  |  | 131 | 113 | 45% | name | 100 |  |  | A[40];L[26] | S -Salisylaatit | Serum |  | Salicylates [Moles/volume] in Serum or Plasma |
| 1323 | s-sldl | mmol/l | mmol/l | 2207 | 806 | 93% | name+unit+values | 0 | [1.7, 2.1, 2.4, 2.7, 3, 3.2, 3.5, 3.8, 4.2] | AF[1.7,4.7] | N[1958];L[156];H[93] |  | Serum |  | Cholesterol in LDL [Moles/volume] in Serum or Plasma |
| 1324 | s-sldl |  |  | 177 | 158 | 7% | name | 100 |  |  |  |  | Serum |  | Cholesterol in LDL [Moles/volume] in Serum or Plasma |
| 1325 | s-suoli | u/l | u/l | 116 | 105 | 92% | name+unit+values | 0 | [0, 0, 0, 0, 2.7, 5.3, 7.5, 12, 20.1] |  | H[21] |  | Serum |  | Intestinal alkaline phosphatase [Enzymatic activity/volume] in Serum or Plasma |
| 1326 | s-t3-v | pmol/l | pmol/l | 20430 | 8986 | 92% | name+unit+values | 0 | [3.7, 4, 4.3, 4.5, 4.7, 4.9, 5.1, 5.4, 6] | AF[3.31,6.44] AM[3.33,6.46] MF[3.26,6.48] | N[4448];A[1410];L[151];H[513] | S -Trijodityroniini, vapaa | Serum | Free or unconjugated | Triiodothyronine (T3) Free [Moles/volume] in Serum or Plasma |
| 1327 | s-t3-v |  |  | 1716 | 1016 | 8% | name+values | 53.9 | [3.5, 3.8, 4.1, 4.3, 4.5, 4.7, 4.9, 5.2, 6] | AF[3.22,6.5] AM[3.2,6.49] | N[24];A[199];L[28];H[39] | S -Trijodityroniini, vapaa | Serum | Free or unconjugated | Triiodothyronine (T3) Free [Moles/volume] in Serum or Plasma |
| 1328 | s-t4-v | pmol/l | pmol/l | 273104 | 125040 | 96% | name+unit+values | 0 | [11, 12, 12.8, 13, 14, 14.36, 15, 16, 17.4] | AF[9.85,20.21] AM[9.8,20.12] MF[10.33,20.58] MM[10.69,20.82] | N[84633];A[1728];L[2965];H[3362] | S -Tyroksiini, vapaa | Serum | Free or unconjugated | Thyroxine (T4) free [Moles/volume] in Serum or Plasma |
| 1329 | s-t4-v |  |  | 11016 | 8414 | 4% | name | 100 |  | AF[9.55,18.83] AM[9.58,18.89] | N[8208];A[23];L[79] | S -Tyroksiini, vapaa | Serum | Free or unconjugated | Thyroxine (T4) free [Moles/volume] in Serum or Plasma |
| 1330 | s-t4-vd | pmol/l | pmol/l | 46 | 38 | 87% | name+unit | 0 |  | AF[8,21] AM[8,21] | N[19] |  | Serum |  | Thyroxine (T4) free [Moles/volume] in Serum or Plasma by Dialysis |
| 1331 | s-t4-vd |  |  | 7 | 7 | 13% | name | 14.29 |  |  |  |  | Serum |  | Thyroxine (T4) free [Moles/volume] in Serum or Plasma by Dialysis |
| 1332 | s-t4v | pmol/l | pmol/l | 1087 | 647 | 100% | name+unit+values | 0 | [13, 13, 14, 14, 15, 16, 16, 17, 18] | AF[10.2,21] AM[10.2,21] MF[10.2,21] | A[37] |  | Serum |  | Thyroxine (T4) free [Moles/volume] in Serum or Plasma |
| 1333 | sy-väri |  |  | 507 | 309 | 100% | name | 100 |  |  | N[9] |  | Synovial fluid |  | Color of Synovial fluid |
| 1334 | us-t4-v |  |  | 12 | 12 | 100% | name | 100 |  |  |  | uS-Tyroksiini, vapaa | Umbilical (blood) serum | Free or unconjugated | Thyroxine (T4) free [Moles/volume] in Serum |

