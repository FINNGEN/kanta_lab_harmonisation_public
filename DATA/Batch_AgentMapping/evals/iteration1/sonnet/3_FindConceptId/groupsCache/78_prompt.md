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
Here is group 78.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 40770973 | Glomerular basement membrane Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 2,950 |
| 3032700 | Glomerular basement membrane Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 1.000 | 12,880 |
| 3041082 | Glomerular basement membrane Ab [Titer] in Serum by Immunofluorescence | LOINC | TRUE | 1 | 1.000 | 1,490 |
| 3021879 | Hepatitis B virus core Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 2,588,590 |
| 3013527 | Hepatitis B virus core IgM Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 3,411,940 |
| 3017797 | Hepatitis B virus surface Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 2,521,900 |
| 3019284 | Hepatitis B virus surface Ag [Presence] in Serum | LOINC | TRUE |  | 1.000 | 13,563,770 |
| 3013945 | Hepatitis B virus e Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 184,960 |
| 3027974 | Hepatitis B virus e Ag [Presence] in Serum | LOINC | TRUE |  | 1.000 | 238,660 |
| 3023421 | Hepatitis B virus surface Ab [Units/volume] in Serum | LOINC | TRUE | [iU]/L | 1.000 | 2,037,210 |
| 3013750 | Rubella virus IgG Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 283,380 |
| 40761889 | Glomerular basement membrane IgG Ab [Titer] in Serum by Immunofluorescence | LOINC | TRUE | 1 | 0.975 | 0 |
| 3045115 | Hepatitis B virus core IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.971 | 146,190 |
| 3010937 | Rubella virus Ab [Presence] in Serum | LOINC | TRUE |  | 0.966 | 169,320 |
| 40762485 | Glomerular basement membrane Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.965 | 7,280 |
| 3003455 | Glomerular basement membrane IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.960 | 11,560 |
| 3009308 | Rubella virus IgM Ab [Presence] in Serum | LOINC | TRUE |  | 0.960 | 6,520 |
| 3049865 | Hepatitis B virus surface IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.956 | 0 |
| 40761553 | Hepatitis B virus surface Ag [Units/volume] in Serum | LOINC | TRUE | [iU]/L | 0.956 | 5,706,750 |
| 3042118 | Hepatitis B virus core IgG+IgM Ab [Presence] in Serum | LOINC | TRUE |  | 0.951 | 86,640 |
| 3038575 | Hepatitis B virus e Ag [Presence] in Specimen | LOINC | TRUE |  | 0.950 | 11,740 |
| 3006453 | Hepatitis B virus surface Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.949 | 1,970,780 |
| 40765994 | Glomerular basement membrane Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.949 | 1,540 |
| 1091524 | Rubella virus IgG Ab [Presence] in Specimen | LOINC | TRUE |  | 0.948 | 0 |
| 3023378 | Hepatitis B virus e Ag [Presence] in Serum or Plasma by Immunoassay | LOINC | TRUE |  | 0.947 | 249,570 |
| 3041655 | Glomerular basement membrane Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.947 | 1,600 |
| 3017121 | Hepatitis B virus core Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.946 | 6,600 |
| 3040173 | Glomerular basement membrane Ab [Mass/volume] in Serum | LOINC | TRUE | ng/L | 0.946 | 1,260 |
| 3013731 | Hepatitis B virus surface Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | [iU]/L | 0.945 | 1,163,960 |
| 3022560 | Hepatitis B virus core IgM Ab [Presence] in Serum or Plasma by Immunoassay | LOINC | TRUE |  | 0.939 | 1,650,260 |
| 3040941 | Hepatitis B virus e IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.939 | 0 |
| 3036806 | Hepatitis B virus e Ab [Presence] in Serum or Plasma by Immunoassay | LOINC | TRUE |  | 0.939 | 201,370 |
| 3043953 | Rubella virus IgG Ab [Presence] in Serum or Plasma by Immunoassay | LOINC | TRUE |  | 0.937 | 121,050 |
| 36031171 | Tick-borne encephalitis virus IgG Ab [Presence] in Specimen by Immunoassay | LOINC | TRUE |  | 0.934 | 0 |
| 36031875 | Tick-borne encephalitis virus IgM Ab [Presence] in Specimen by Immunoassay | LOINC | TRUE |  | 0.934 | 0 |
| 3043974 | Hepatitis B virus core IgG Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.932 | 0 |
| 3038398 | Hepatitis B virus e Ab [Presence] in Body fluid | LOINC | TRUE |  | 0.930 | 0 |
| 3036282 | Hepatitis B virus core Ab [Presence] in Serum or Plasma by Immunoassay | LOINC | TRUE |  | 0.929 | 2,115,360 |
| 3008751 | Glomerular basement membrane IgG Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.928 | 6,150 |
| 3022844 | Hepatitis B virus surface Ab [Units/volume] in Serum by Radioimmunoassay (RIA) | LOINC | TRUE | 1 | 0.928 | 261,400 |
| 46234928 | Hepatitis B virus e Ab [Presence] in Serum, Plasma or Blood by Rapid immunoassay | LOINC | TRUE |  | 0.926 | 0 |
| 3018223 | Hepatitis B virus core IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.925 | 0 |
| 42868418 | European tick borne encephalitis virus IgG Ab [Presence] in Cerebral spinal fluid by Immunoassay | LOINC | TRUE |  | 0.924 | 0 |
| 40761890 | Glomerular basement membrane IgG Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.924 | 0 |
| 42868414 | European tick borne encephalitis virus IgM Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.924 | 0 |
| 42868415 | European tick borne encephalitis virus IgM Ab [Presence] in Cerebral spinal fluid by Immunoassay | LOINC | TRUE |  | 0.924 | 0 |
| 46234929 | Hepatitis B virus e Ag [Presence] in Serum, Plasma or Blood by Rapid immunoassay | LOINC | TRUE |  | 0.924 | 0 |
| 40766192 | Rubella virus IgG Ab [Presence] in Serum by Latex agglutination | LOINC | TRUE |  | 0.923 | 0 |
| 647396 | Glomerular basement membrane Ab [Measurement] in Serum | LOINC | FALSE |  | 0.923 | 0 |
| 3019510 | Hepatitis B virus surface Ag [Presence] in Serum or Plasma by Immunoassay | LOINC | TRUE |  | 0.922 | 5,099,370 |
| 3011724 | Hepatitis B virus e Ag [Presence] in Serum by Radioimmunoassay (RIA) | LOINC | TRUE |  | 0.921 | 109,990 |
| 42868417 | European tick borne encephalitis virus IgG Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.920 | 0 |
| 3038787 | Hepatitis B virus core IgM Ab [Presence] in Body fluid | LOINC | TRUE |  | 0.919 | 9,990 |
| 36303653 | Glomerular basement membrane Ab [Presence] in Serum by Line blot | LOINC | TRUE |  | 0.919 | 0 |
| 40770974 | Glomerular basement membrane IgG Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.916 | 0 |
| 3033214 | Hepatitis B virus e IgG Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.916 | 0 |
| 3018647 | Hepatitis B virus surface Ab [Units/volume] in Serum from Donor | LOINC | TRUE | 10*3.[arb'U]/L | 0.914 | 20,200 |
| 3052372 | Hepatitis B virus surface IgG Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.914 | 0 |
| 3046451 | Rubella virus Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.913 | 1,060 |
| 3026172 | Hepatitis B virus surface Ab [Units/volume] in Serum from Donor by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.913 | 0 |
| 646410 | Hepatitis B virus e Ag [Measurement] in Serum | LOINC | FALSE |  | 0.913 | 0 |
| 645945 | Hepatitis B virus e Ab [Measurement] in Serum | LOINC | FALSE |  | 0.912 | 0 |
| 36303650 | Rubella virus Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.912 | 0 |
| 40766283 | Hepatitis B virus surface Ag [Units/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | [iU]/L | 0.911 | 138,100 |
| 3042397 | Hepatitis B virus surface Ag [Presence] in Body fluid | LOINC | TRUE |  | 0.910 | 24,450 |
| 3038841 | Hepatitis B virus surface Ab [Presence] in Serum by Radioimmunoassay (RIA) | LOINC | TRUE |  | 0.910 | 0 |
| 3016557 | Hepatitis B virus core Ab [Units/volume] in Serum by Immunoassay | LOINC | FALSE |  | 0.909 | 60,150 |
| 3005044 | Rubella virus IgG Ab [Interpretation] in Serum | LOINC | TRUE |  | 0.909 | 70,090 |
| 3013327 | Hepatitis A virus IgM Ab [Presence] in Serum | LOINC | TRUE |  | 0.905 | 847,290 |
| 37208994 | Hepatitis B virus surface antigen presence in serum | SNOMED | TRUE |  | 0.904 | 0 |
| 3028755 | Hepatitis B virus e Ag [Titer] in Serum | LOINC | TRUE | 1 | 0.903 | 2,810 |
| 3024197 | Rubella virus Ab [Presence] in Serum by Latex agglutination | LOINC | TRUE |  | 0.901 | 7,800 |
| 3004563 | Hepatitis B virus surface Ag [Presence] in Serum by Radioimmunoassay (RIA) | LOINC | TRUE |  | 0.898 | 496,700 |
| 649579 | Glomerular basement membrane IgG Ab [Measurement] in Serum | LOINC | FALSE |  | 0.893 | 0 |
| 3013968 | Basement membrane Ab [Presence] in Serum | LOINC | TRUE |  | 0.887 | 0 |
| 40760847 | Basement membrane Ab [Titer] in Serum by Immunofluorescence | LOINC | TRUE | 1 | 0.881 | 0 |
| 40759667 | Tubular basement membrane IgG Ab [Titer] in Serum by Immunofluorescence | LOINC | TRUE | 1 | 0.881 | 0 |
| 1091464 | Basement membrane IgG Ab [Titer] in Serum by Immunofluorescence | LOINC | TRUE | 1 | 0.876 | 0 |
| 649055 | European tick borne encephalitis virus IgM Ab [Measurement] in Serum | LOINC | FALSE |  | 0.874 | 0 |
| 40760772 | Tubular basement membrane Ab [Titer] in Serum by Immunofluorescence | LOINC | TRUE | 1 | 0.873 | 0 |
| 3021865 | Basement membrane Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.869 | 6,220 |
| 645110 | European tick borne encephalitis virus IgG Ab [Measurement] in Serum | LOINC | FALSE |  | 0.867 | 0 |
| 3034000 | Eastern equine encephalitis virus IgM Ab [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 0.862 | 0 |
| 1469824 | Tick borne encephalitis virus Ab [Interpretation] in Serum or Plasma | LOINC | TRUE |  | 0.860 | 0 |
| 1259614 | European tick borne encephalitis virus IgM Ab [Titer] in Cerebral spinal fluid by Immunoassay | LOINC | TRUE | 1 | 0.858 | 0 |
| 3025331 | Eastern equine encephalitis virus IgG Ab [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 0.857 | 0 |
| 3017588 | European tick borne encephalitis virus Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.855 | 0 |
| 3012773 | Powassan virus IgM Ab [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 0.850 | 0 |
| 3017889 | European tick borne encephalitis virus IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.849 | 0 |
| 3026246 | Powassan virus IgG Ab [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 0.848 | 0 |
| 3004721 | European tick borne encephalitis virus IgM Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.847 | 0 |
| 3012952 | Borrelia burgdorferi IgG Ab [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 0.841 | 0 |
| 3011050 | Borrelia burgdorferi IgM Ab [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 0.838 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2149 | li-tbeabg |  |  | 654 | 613 | 100% | name | 100 |  |  | N[52] | Li-Puutiaisaivokuumevirus, IgG-vasta-aineet | Cerebrospinal fluid |  | Tick-borne encephalitis virus IgG Ab [Presence] in Cerebral spinal fluid |
| 2150 | li-tbeabm |  |  | 1361 | 1259 | 100% | name | 100 |  |  | N[162];A[53] | Li-Puutiaisaivokuumevirus, IgM-vasta-aineet | Cerebrospinal fluid |  | Tick-borne encephalitis virus IgM Ab [Presence] in Cerebral spinal fluid |
| 2151 | s-gbm-ab |  |  | 7 | 6 | 100% | name | 100 |  |  |  |  | Serum | Antibodies | Glomerular basement membrane Ab [Presence] in Serum |
| 2152 | s-gbmab | u/ml | u/ml | 167 | 44 | 3% | name+unit | 19.16 |  | AM[0,7] | A[109];H[20] | S -Glomerulustyvikalvo, vasta-aineet | Serum |  | Glomerular basement membrane Ab [Units/volume] in Serum |
| 2153 | s-gbmab |  |  | 5647 | 4534 | 97% | name | 100 |  | AF[,7] AM[0,7] | N[1634] | S -Glomerulustyvikalvo, vasta-aineet | Serum |  | Glomerular basement membrane Ab [Units/volume] in Serum |
| 2154 | s-gbmif | titre | titre | 14 | 7 | 5% | name+unit | 0 |  |  |  |  | Serum |  | Glomerular basement membrane Ab [Titer] in Serum by Immunofluorescence |
| 2155 | s-gbmif |  |  | 286 | 247 | 95% | name | 100 |  | AM[,10] | N[31] |  | Serum |  | Glomerular basement membrane Ab [Titer] in Serum by Immunofluorescence |
| 2156 | s-hbcab |  |  | 64114 | 42338 | 100% | name | 100 |  |  | N[17429];A[201] | S -Hepatiitti B -virus, c-antigeeni, vasta-aineet | Serum |  | Hepatitis B virus core Ab [Presence] in Serum |
| 2157 | s-hbcabm |  |  | 19199 | 14571 | 100% | name | 100 |  |  | N[10604];A[11] | S -Hepatiitti B -virus, c-antigeeni, IgM-vasta-aineet | Serum |  | Hepatitis B virus core IgM Ab [Presence] in Serum |
| 2158 | s-hbeab |  |  | 493 | 311 | 100% | name | 100 |  |  | N[88];A[26] | S -Hepatiitti B -virus, e-antigeeni, vasta-aineet | Serum |  | Hepatitis B virus e Ab [Presence] in Serum |
| 2159 | s-hbeag |  |  | 523 | 325 | 100% | name | 100 |  |  | N[72];A[35] | S -Hepatiitti B -virus, e-antigeeni | Serum |  | Hepatitis B virus e Ag [Presence] in Serum |
| 2160 | s-hbsab | iu/l | iu/l | 1741 | 1624 | 7% | name+unit+values | 0 | [19, 32, 55, 86, 125, 178, 260, 397, 594] | AF[10,1000] | N[1327];A[15] | S -Hepatiitti B -virus, s-antigeeni, vasta-aineet | Serum |  | Hepatitis B virus surface Ab [Units/volume] in Serum |
| 2161 | s-hbsab | miu/ml | miu/ml | 7817 | 6146 | 32% | name+unit+values | 0 | [19, 32, 49, 77, 120, 183, 278, 413, 633] | AF[0,10] AM[0,10] | N[3752];A[591];H[1138] | S -Hepatiitti B -virus, s-antigeeni, vasta-aineet | Serum |  | Hepatitis B virus surface Ab [Units/volume] in Serum |
| 2162 | s-hbsab | u/l | u/l | 1364 | 1251 | 6% | name+unit+values | 6.09 | [10, 21, 40, 73, 117, 183, 283, 448, 652] |  | N[969] | S -Hepatiitti B -virus, s-antigeeni, vasta-aineet | Serum |  | Hepatitis B virus surface Ab [Units/volume] in Serum |
| 2163 | s-hbsab |  |  | 13434 | 10677 | 55% | name+values | 95.41 | [12.78, 23, 41, 68, 98, 158, 232, 344, 595] | AF[0.24,13.65] AM[0.67,19.34] | N[5804];A[472];H[107] | S -Hepatiitti B -virus, s-antigeeni, vasta-aineet | Serum |  | Hepatitis B virus surface Ab [Units/volume] in Serum |
| 2164 | s-hbsag |  |  | 153750 | 86844 | 100% | name | 100 |  |  | N[26942];A[266] | S -Hepatiitti B -virus, s-antigeeni | Serum |  | Hepatitis B virus surface Ag [Presence] in Serum |
| 2165 | s-hbvpak |  |  | 26061 | 18466 | 100% | name | 100 |  |  | N[10662] |  | Serum |  | Hepatitis B virus surface Ab [Presence] in Serum |
| 2166 | s-rubeab |  |  | 400 | 367 | 100% | name | 100 |  |  | N[112] | S -Vihurirokkovirus, vasta-aineet | Serum |  | Rubella virus IgG Ab [Presence] in Serum |
| 2167 | s-tbeabg |  |  | 1722 | 1550 | 89% | name | 99.3 |  | AF[,16] AM[,16] | N[483];A[50] | S -Puutiaisaivokuumevirus, IgG-vasta-aineet | Serum |  | Tick-borne encephalitis virus IgG Ab [Presence] in Serum |
| 2168 | s-tbeabm |  |  | 2649 | 2353 | 99% | name | 98.23 |  |  | N[414];A[114] | S -Puutiaisaivokuumevirus, IgM-vasta-aineet | Serum |  | Tick-borne encephalitis virus IgM Ab [Presence] in Serum |

