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
Here is group 3.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3035544 | Cardiolipin IgG Ab [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[arb'U]/L | 1.000 | 754,590 |
| 3014825 | Centromere Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 96,340 |
| 3042239 | Centromere protein B Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 6,120 |
| 3038026 | Centromere Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 1.000 | 105,230 |
| 3005136 | Cladosporium herbarum IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 508,870 |
| 3041391 | Cyclic citrullinated peptide Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 11,260 |
| 3041942 | Cyclic citrullinated peptide Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 1.000 | 26,660 |
| 3014133 | Dog dander IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 483,290 |
| 3016278 | Endomysium IgA Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 434,680 |
| 3016921 | Smith extractable nuclear Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 1.000 | 559,850 |
| 40770973 | Glomerular basement membrane Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 2,950 |
| 3010726 | Horse dander IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 38,510 |
| 3004616 | Nuclear Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 7,356,980 |
| 3037522 | Nuclear Ab [Titer] in Serum | LOINC | TRUE | 1 | 1.000 | 280,910 |
| 3023428 | Smith extractable nuclear Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 117,310 |
| 42528824 | Thyrotropin receptor Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 0 |
| 3017044 | Thyrotropin receptor Ab [Units/volume] in Serum | LOINC | TRUE | [iU]/L | 1.000 | 268,030 |
| 3019832 | Treponema pallidum Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 2,043,280 |
| 3045792 | Smith extractable nuclear Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.977 | 192,760 |
| 3032018 | Cyclic citrullinated peptide IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.977 | 37,360 |
| 3016848 | Dog dander IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.971 | 0 |
| 3042164 | Endomysium IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.970 | 0 |
| 3001775 | Smith extractable nuclear Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.969 | 1,116,270 |
| 3028333 | Cardiolipin IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.965 | 13,040 |
| 40760528 | Thyrotropin receptor Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | [iU]/L | 0.964 | 42,380 |
| 3034717 | Cyclic citrullinated peptide Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.964 | 125,560 |
| 40759848 | Cladosporium cladosporioides IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.964 | 0 |
| 3042514 | Cladosporium sp IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.963 | 63,620 |
| 40759849 | Smith extractable nuclear Ab [Presence] in Serum by Immunoblot | LOINC | TRUE |  | 0.963 | 0 |
| 3037492 | Cardiolipin IgM Ab [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[arb'U]/L | 0.962 | 759,510 |
| 3006832 | Cladosporium herbarum IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.960 | 5,000 |
| 3030367 | Cyclic citrullinated peptide IgG Ab [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[arb'U]/L | 0.958 | 470,630 |
| 3023452 | Smith extractable nuclear Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.958 | 0 |
| 3000502 | Smith extractable nuclear Ab [Units/volume] in Serum by Immunofluorescence | LOINC | TRUE | 10*3.[arb'U]/L | 0.958 | 0 |
| 3016735 | Thyrotropin Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.957 | 2,990 |
| 3035633 | Horse hair+Horse dander IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.955 | 8,200 |
| 3046839 | Endomysium IgA Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.955 | 8,420 |
| 3019084 | Cladosporium sphaerospermum IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.955 | 13,560 |
| 3003196 | Cardiolipin IgA Ab [Units/volume] in Serum or Plasma | LOINC | TRUE | [APL'U] | 0.953 | 500,560 |
| 3003379 | Centromere Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.952 | 30,750 |
| 647567 | Cladosporium herbarum IgE Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.952 | 0 |
| 40760849 | Centromere Ab [Presence] in Serum by Immunoblot | LOINC | TRUE |  | 0.952 | 0 |
| 3032069 | Thyrotropin Ab [Presence] in Serum | LOINC | TRUE |  | 0.950 | 7,340 |
| 40766107 | Cyclic citrullinated peptide IgA+IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.950 | 3,980 |
| 40765994 | Glomerular basement membrane Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.949 | 1,540 |
| 40759832 | Dog dander+Dog epithelium IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.948 | 0 |
| 3040662 | Nuclear Ab [Titer] in Serum by Immunoassay | LOINC | TRUE | 1 | 0.947 | 3,200 |
| 3041655 | Glomerular basement membrane Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.947 | 1,600 |
| 3038057 | Cladosporium herbarum IgM Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.945 | 0 |
| 3023355 | Cladosporium herbarum IgG4 Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.942 | 0 |
| 3001190 | Centromere Ab [Units/volume] in Body fluid | LOINC | TRUE | 10*3.[arb'U]/L | 0.941 | 0 |
| 40759853 | Centromere protein B Ab [Presence] in Serum by Immunoblot | LOINC | TRUE |  | 0.941 | 0 |
| 3051565 | Smith extractable nuclear D Ab [Presence] in Serum | LOINC | TRUE |  | 0.940 | 0 |
| 3011520 | Treponema pallidum Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.940 | 261,010 |
| 3004786 | Treponema pallidum Ab [Presence] in Serum by Agglutination | LOINC | TRUE |  | 0.939 | 82,360 |
| 3050002 | Nuclear Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.939 | 242,680 |
| 3009041 | Cardiolipin IgG Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | [GPL'U] | 0.939 | 327,920 |
| 40759577 | Horse dander IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.938 | 0 |
| 3051553 | Smith extractable nuclear B Ab [Presence] in Serum | LOINC | TRUE |  | 0.937 | 0 |
| 3031774 | Centromere IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.935 | 1,860 |
| 42528754 | Cyclic citrullinated peptide IgA Ab [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[iU]/L | 0.934 | 0 |
| 646971 | Smith extractable nuclear Ab [Measurement] in Serum | LOINC | FALSE |  | 0.934 | 0 |
| 3003461 | Cardiolipin Ab [Units/volume] in Serum | LOINC | TRUE | [GPL'U] | 0.933 | 1,480 |
| 3001219 | Smith extractable nuclear Ab [Presence] in Serum by Immune diffusion (ID) | LOINC | TRUE |  | 0.932 | 3,270 |
| 3011981 | Treponema pallidum IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.932 | 1,142,110 |
| 3014854 | Endomysium Ab [Presence] in Serum | LOINC | TRUE |  | 0.932 | 5,780 |
| 36660500 | Cyclic citrullinated peptide IgG Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.932 | 9,480 |
| 40765809 | Dog dander IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.932 | 0 |
| 3040612 | Horse dander IgE Ab/IgE total in Serum | LOINC | TRUE | % | 0.931 | 0 |
| 3029103 | Nuclear Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.930 | 1,077,500 |
| 40766136 | Smith extractable nuclear Ab [Units/volume] in Body fluid by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.930 | 0 |
| 3022101 | Horse epithelium IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.930 | 8,380 |
| 3002971 | Nuclear Ab [Titer] in Serum by Immunofluorescence | LOINC | TRUE | 1 | 0.928 | 1,058,290 |
| 40766272 | Smith extractable nuclear Ab [Presence] in Body fluid | LOINC | TRUE |  | 0.928 | 0 |
| 3017071 | Smith extractable nuclear Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.928 | 7,790 |
| 3007766 | Cardiolipin IgG Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.927 | 10,590 |
| 646468 | Centromere Ab [Measurement] in Serum | LOINC | FALSE |  | 0.927 | 0 |
| 40766097 | Thyrotropin receptor Ab [Units/volume] in Body fluid | LOINC | TRUE | [iU]/L | 0.926 | 0 |
| 3024286 | Treponema pallidum Ab [Presence] in Serum by Immobilization | LOINC | TRUE |  | 0.925 | 0 |
| 1091389 | Endomysium IgG Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.925 | 0 |
| 40761890 | Glomerular basement membrane IgG Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.924 | 0 |
| 3021583 | Cardiolipin Ab [Presence] in Serum | LOINC | TRUE |  | 0.924 | 14,030 |
| 40759369 | Dog dander IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.923 | 0 |
| 3003568 | Cladosporium cladosporioides IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.923 | 0 |
| 40766252 | Centromere Ab [Presence] in Body fluid | LOINC | TRUE |  | 0.922 | 0 |
| 40764010 | Cladosporium herbarum IgE Ab/IgE total in Serum | LOINC | TRUE | % | 0.922 | 0 |
| 3003332 | Smith extractable nuclear Ab+Ribonucleoprotein extractable nuclear Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.921 | 73,490 |
| 3028061 | Treponema pallidum Ab [Presence] in Serum by Hemagglutination | LOINC | TRUE |  | 0.920 | 170,480 |
| 3000414 | Smith extractable nuclear Ab+Ribonucleoprotein extractable nuclear Ab [Presence] in Serum | LOINC | TRUE |  | 0.919 | 384,390 |
| 36303653 | Glomerular basement membrane Ab [Presence] in Serum by Line blot | LOINC | TRUE |  | 0.919 | 0 |
| 3015171 | Extractable nuclear Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.919 | 12,570 |
| 3017779 | Centromere IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.919 | 14,500 |
| 3028091 | Thyrotropin blocking Ab [Units/volume] in Serum | LOINC | TRUE | % | 0.919 | 0 |
| 3016587 | Treponema sp Ab [Presence] in Serum | LOINC | TRUE |  | 0.919 | 23,850 |
| 40760212 | Cyclic citrullinated peptide IgA+IgG Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.918 | 552,920 |
| 3023430 | Cat dander IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.917 | 487,440 |
| 40770974 | Glomerular basement membrane IgG Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.916 | 0 |
| 3001982 | Cardiolipin IgA Ab [Presence] in Serum | LOINC | TRUE |  | 0.916 | 8,320 |
| 3022930 | Smith extractable nuclear Ab [Titer] in Serum by Immunoassay | LOINC | TRUE | 1 | 0.916 | 1,090 |
| 40764094 | Dog dander IgE Ab/IgE total in Serum | LOINC | TRUE | % | 0.915 | 0 |
| 3004772 | Treponema pallidum Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.915 | 518,360 |
| 646053 | Cyclic citrullinated peptide Ab [Measurement] in Serum | LOINC | FALSE |  | 0.915 | 0 |
| 3035562 | Horse serum proteins IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.915 | 0 |
| 3018358 | Nuclear Ab [Titer] in Body fluid | LOINC | TRUE | 1 | 0.914 | 0 |
| 40760151 | Treponema pallidum Ab [Presence] in Serum by Immunoblot | LOINC | TRUE |  | 0.912 | 0 |
| 3015813 | Cardiolipin IgM Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | [MPL'U] | 0.911 | 326,350 |
| 3001263 | Smith extractable nuclear IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.911 | 71,910 |
| 3033099 | Centromere Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.910 | 3,300 |
| 3010055 | Treponema pallidum Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.908 | 0 |
| 649009 | Nuclear Ab [Measurement] in Serum | LOINC | FALSE |  | 0.907 | 0 |
| 3030077 | Nuclear Ab [Titer] in Serum by Hep2 substrate | LOINC | TRUE | 1 | 0.907 | 211,240 |
| 648694 | Thyrotropin receptor Ab [Measurement] in Serum | LOINC | FALSE |  | 0.906 | 0 |
| 3020961 | Endomysium IgA Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.906 | 14,650 |
| 648944 | Centromere protein B Ab [Measurement] in Serum | LOINC | FALSE |  | 0.905 | 0 |
| 3009118 | Cardiolipin IgA Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | [APL'U] | 0.904 | 223,440 |
| 646932 | Endomysium IgA Ab [Measurement] in Serum | LOINC | FALSE |  | 0.901 | 0 |
| 3006441 | Cardiolipin IgM Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.900 | 7,540 |
| 1988587 | Horse hair+Horse dander IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.899 | 0 |
| 3014431 | Cardiolipin Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.898 | 10,040 |
| 3033818 | Extractable nuclear Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.898 | 3,440 |
| 649456 | Horse IgE Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.898 | 0 |
| 3017317 | Gliadin IgA Ab [Presence] in Serum | LOINC | TRUE |  | 0.898 | 15,150 |
| 3003927 | Nuclear Ab [Titer] in Synovial fluid | LOINC | TRUE | 1 | 0.898 | 0 |
| 3011777 | Horse meat IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.897 | 0 |
| 42529048 | Centromere protein B IgG Ab [Presence] in Serum by Line blot | LOINC | TRUE |  | 0.897 | 2,660 |
| 3038347 | Centromere protein F Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.896 | 0 |
| 3027300 | Silver Birch IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.895 | 214,120 |
| 3014947 | Horse Fly IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.894 | 0 |
| 3017683 | Nuclear Ab [Presence] in Body fluid | LOINC | TRUE |  | 0.894 | 2,700 |
| 40766096 | Thyrotropin receptor Ab [Units/volume] in Cord blood | LOINC | TRUE | [iU]/L | 0.892 | 0 |
| 3039162 | Centromere protein B Ab [Units/volume] in Serum | LOINC | TRUE | [arb'U] | 0.892 | 340,150 |
| 647396 | Glomerular basement membrane Ab [Measurement] in Serum | LOINC | FALSE |  | 0.891 | 0 |
| 3046159 | Cardiolipin IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.890 | 4,430 |
| 3048403 | Gliadin peptide IgA Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.889 | 21,630 |
| 3013968 | Basement membrane Ab [Presence] in Serum | LOINC | TRUE |  | 0.887 | 0 |
| 21493991 | Centromere protein A Ab [Presence] in Serum by Line blot | LOINC | TRUE |  | 0.887 | 0 |
| 40762162 | Nuclear Ab [Presence] in Serum by Hep2 substrate | LOINC | TRUE |  | 0.887 | 76,260 |
| 3018680 | Endomysium Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.887 | 0 |
| 3018469 | Dog Fennel IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.886 | 38,270 |
| 649237 | Dog IgE Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.886 | 0 |
| 3008136 | Dog epithelium IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.886 | 97,180 |
| 3024857 | Thyroglobulin Ab [Presence] in Serum | LOINC | TRUE |  | 0.885 | 38,740 |
| 3018904 | Nuclear Ab [Titer] in Pleural fluid | LOINC | TRUE | 1 | 0.883 | 0 |
| 40766254 | Centromere Ab [Presence] in Body fluid by Immunofluorescence | LOINC | TRUE |  | 0.882 | 0 |
| 40766253 | Centromere Ab [Presence] in Body fluid by Immunoassay | LOINC | TRUE |  | 0.882 | 0 |
| 3040173 | Glomerular basement membrane Ab [Mass/volume] in Serum | LOINC | TRUE | ng/L | 0.881 | 1,260 |
| 3050371 | Gliadin peptide IgG Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.880 | 92,610 |
| 3008834 | Endomysium IgA Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.880 | 16,090 |
| 40766095 | Thyrotropin receptor Ab [Units/volume] in Blood from Fetus | LOINC | TRUE | [iU]/L | 0.880 | 0 |
| 3017830 | Gliadin IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.879 | 14,400 |
| 3043792 | Cardiolipin Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.879 | 2,320 |
| 43055283 | Centromere protein A IgG Ab [Presence] in Serum or Plasma by Immunoassay | LOINC | TRUE |  | 0.879 | 0 |
| 3013293 | Extractable nuclear Ab [Presence] in Serum | LOINC | TRUE |  | 0.877 | 76,040 |
| 3032773 | Endomysium IgG Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.876 | 1,640 |
| 3017843 | Thyroxine (T4) Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.874 | 0 |
| 645568 | Cardiolipin IgG Ab [Measurement] in Serum | LOINC | FALSE |  | 0.874 | 0 |
| 3034683 | White Birch IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.873 | 33,280 |
| 3051822 | Thyroxine (T4) Ab [Presence] in Serum | LOINC | TRUE |  | 0.873 | 1,520 |
| 40765949 | Cyclic citrullinated peptide IgG Ab [Units/volume] in Body fluid by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.872 | 0 |
| 40766258 | Centromere protein B Ab [Presence] in Body fluid by Immunoassay | LOINC | TRUE |  | 0.871 | 0 |
| 3035294 | Centromere Ab [Titer] in Body fluid | LOINC | TRUE | 1 | 0.870 | 0 |
| 3018499 | Cardiolipin IgG Ab [Interpretation] in Serum | LOINC | TRUE |  | 0.868 | 13,350 |
| 3032700 | Glomerular basement membrane Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.868 | 12,880 |
| 3011339 | Nuclear IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.866 | 7,730 |
| 3006999 | Ribonucleoprotein extractable nuclear Ab [Units/volume] in Serum | LOINC | TRUE | [arb'U] | 0.865 | 548,880 |
| 648928 | Centromere Ab [Measurement] in Body fluid | LOINC | FALSE |  | 0.865 | 0 |
| 3006499 | Thyrotropin binding inhibitory immunoglobulins [Presence] in Serum | LOINC | TRUE |  | 0.863 | 1,090 |
| 40766098 | Thyrotropin receptor Ab [Units/volume] in Cerebral spinal fluid | LOINC | TRUE | [iU]/L | 0.863 | 0 |
| 3041069 | Gliadin Ab [Presence] in Serum | LOINC | TRUE |  | 0.862 | 0 |
| 3025419 | Thyroid stimulating immunoglobulins [Presence] in Serum | LOINC | TRUE |  | 0.862 | 9,160 |
| 42529527 | Centromere protein A Ab [Units/volume] in Serum by Line blot | LOINC | TRUE | 10*3.[arb'U]/L | 0.860 | 3,020 |
| 40766151 | Gliadin peptide+tissue transglutaminase IgA+IgG Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.858 | 19,090 |
| 40766119 | Extractable nuclear Ab [Units/volume] in Body fluid by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.857 | 0 |
| 3013960 | Nuclear Ab [Presence] in Synovial fluid | LOINC | TRUE |  | 0.857 | 0 |
| 3035728 | Oat pollen IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.854 | 10,160 |
| 3027908 | Berry IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.853 | 0 |
| 3038792 | Ribonucleoprotein extractable nuclear Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | [arb'U] | 0.853 | 12,900 |
| 648276 | Silver Birch IgE Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.852 | 0 |
| 3030555 | Tissue transglutaminase IgA Ab [Presence] in Serum | LOINC | TRUE |  | 0.851 | 72,570 |
| 3020259 | Cardiolipin IgG Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.849 | 2,080 |
| 3042934 | Triiodothyronine (T3) Ab [Presence] in Serum | LOINC | TRUE |  | 0.849 | 3,390 |
| 3045355 | Beta 2 glycoprotein 1 IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.848 | 395,920 |
| 3028612 | Thyroperoxidase Ab [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.848 | 26,510 |
| 3027113 | Smith extractable nuclear Ab+Ribonucleoprotein extractable nuclear Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.848 | 197,170 |
| 3015305 | Plum Pollen IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.847 | 0 |
| 3006420 | Alfalfa Pollen IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.846 | 0 |
| 3038120 | Barley Pollen IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.846 | 0 |
| 37171051 | Silver birch pollen specific IgE antibody arbitrary concentration in serum | SNOMED | TRUE |  | 0.846 | 0 |
| 3021944 | Rape Pollen IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.844 | 0 |
| 646451 | Extractable nuclear Ab [Measurement] in Serum | LOINC | FALSE |  | 0.844 | 0 |
| 21493397 | A IgG Ab [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.843 | 0 |
| 3005199 | Silver Birch recombinant (rBet v) 1 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.843 | 0 |
| 3005193 | Mango Pollen IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.843 | 19,670 |
| 3003524 | Yew IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.842 | 0 |
| 3017651 | SCL-70 extractable nuclear IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.841 | 8,090 |
| 3005562 | Chestnut Pollen IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.841 | 0 |
| 3014568 | SCL-70 extractable nuclear Ab [Presence] in Serum | LOINC | TRUE |  | 0.838 | 109,190 |
| 3008662 | Pear Pollen IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.836 | 0 |
| 646096 | Gliadin peptide IgA Ab [Measurement] in Serum | LOINC | FALSE |  | 0.835 | 0 |
| 3041421 | Tissue transglutaminase IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.834 | 20,350 |
| 3022434 | Sunflower Pollen IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.833 | 0 |
| 3014480 | Olive Pollen IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.832 | 91,530 |
| 3010645 | SCL-70 extractable nuclear Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.828 | 372,910 |
| 40761803 | Gliadin peptide IgA Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.822 | 250,340 |
| 36032395 | Sugar cane pollen IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.821 | 0 |
| 3025726 | SCL-70 extractable nuclear IgG Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.818 | 0 |
| 3052524 | SCL-70 extractable nuclear IgG Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.815 | 69,650 |
| 3000049 | SCL-70 extractable nuclear Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.811 | 27,120 |
| 3025245 | SCL-70 extractable nuclear Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.809 | 175,860 |
| 3010350 | SCL-70 extractable nuclear Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.795 | 29,030 |
| 40759812 | SCL-70 extractable nuclear Ab [Presence] in Serum by Immunoblot | LOINC | TRUE |  | 0.793 | 0 |
| 3002842 | SCL-70 extractable nuclear Ab [Presence] in Serum by Immune diffusion (ID) | LOINC | TRUE |  | 0.787 | 1,190 |
| 37170032 | Scl-70 antibody arbitrary concentration in serum | SNOMED | TRUE |  | 0.783 | 0 |
| 40766268 | SCL-70 extractable nuclear Ab [Presence] in Body fluid | LOINC | TRUE |  | 0.778 | 0 |
| 3040499 | Sjogrens syndrome-A extractable nuclear 60kD Ab [Presence] in Serum | LOINC | TRUE |  | 0.778 | 9,190 |
| 646600 | SCL-70 extractable nuclear IgG Ab [Measurement] in Serum | LOINC | FALSE |  | 0.778 | 0 |
| 36303263 | SCL-70 extractable nuclear Ab [Units/volume] in Serum by Line blot | LOINC | TRUE | 10*3.[arb'U]/L | 0.769 | 1,950 |
| 645131 | SCL-70 extractable nuclear Ab [Measurement] in Serum | LOINC | FALSE |  | 0.769 | 0 |
| 40766070 | SCL-70 extractable nuclear Ab [Titer] in Serum by Immunoassay | LOINC | TRUE | 1 | 0.768 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 27 | glomerulustyvikalvo,vasta-aineet |  |  | 44 | 33 | 100% | name | 100 |  |  |  |  |  |  | Glomerular basement membrane Ab [Presence] in Serum |
| 28 | p-kardiolipiini,iggvasta-aineet | u/ml | u/ml | 223 | 186 | 62% | name+unit+values | 0 | [1, 1, 2, 2, 2, 3, 4, 6, 21] |  | N[84];A[29] |  | Plasma |  | Cardiolipin IgG Ab [Units/volume] in Serum or Plasma |
| 29 | p-kardiolipiini,iggvasta-aineet |  |  | 134 | 120 | 38% | name | 100 |  |  | N[51] |  | Plasma |  | Cardiolipin IgG Ab [Presence] in Serum or Plasma |
| 30 | s-cladosporiumherbarum,igevasta-aineet | u/ml | u/ml | 167 | 165 | 26% | name+unit+values | 0 | [0, 0, 0.01, 0.01, 0.01, 0.01, 0.02, 0.06, 0.37] | AF[,0.35] | N[101];A[16] |  | Serum |  | Cladosporium herbarum IgE Ab [Units/volume] in Serum |
| 31 | s-endomysium,igavasta-aineet |  |  | 1285 | 1263 | 97% | name | 100 |  | AF[0,9.94] AM[0,9.96] | N[606] |  | Serum |  | Endomysium IgA Ab [Presence] in Serum |
| 32 | s-gliadiinipeptidit,deamidoidut,iga-vasta-aineet |  |  | 6 | 6 | 2% | name | 100 |  |  | N[6] |  | Serum |  | Deamidated gliadin peptide IgA Ab [Presence] in Serum |
| 33 | s-glomerulustyvikalvo,vasta-aineet |  |  | 266 | 238 | 100% | name | 100 |  |  | N[8] |  | Serum |  | Glomerular basement membrane Ab [Presence] in Serum |
| 34 | s-hevosenhilse,igevasta-aineet | u/ml | u/ml | 178 | 174 | 31% | name+unit+values | 0 | [0, 0.01, 0.01, 0.02, 0.04, 0.19, 0.76, 2.1, 4.55] | AF[0,0.35] | N[79];A[58];H[8] |  | Serum |  | Horse dander IgE Ab [Units/volume] in Serum |
| 35 | s-koiranhilse,igevasta-aineet | u/ml | u/ml | 232 | 224 | 41% | name+unit+values | 0 | [0.01, 0.03, 0.08, 0.19, 0.48, 0.82, 1.48, 3.14, 9.01] | AF[0,0.35] | N[79];A[116];H[10] |  | Serum |  | Dog dander IgE Ab [Units/volume] in Serum |
| 36 | s-koivunsiitepöly,igevasta-aineet | u/ml | u/ml | 377 | 368 | 53% | name+unit+values | 0 | [0.01, 0.03, 0.08, 0.56, 1.16, 2.2, 3.91, 9.21, 21.3] | AF[0,0.35] AM[0,0.35] | N[62];A[211];H[30] |  | Serum |  | Birch pollen IgE Ab [Units/volume] in Serum |
| 37 | s-pölyerittely,igevasta-aineet | u/ml | u/ml | 789 | 773 | 76% | name+unit+values | 0 | [0.02, 0.03, 0.04, 0.07, 0.13, 0.3, 0.88, 2.66, 8.84] | AF[,0.35] | N[62];A[164] |  | Serum |  | Pollen mix IgE Ab [Units/volume] in Serum |
| 38 | s-sentromeeri(cenp-b),vasta-aineet |  |  | 460 | 398 | 100% | name | 100 |  |  |  |  | Serum |  | Centromere protein B Ab [Presence] in Serum |
| 39 | s-sentromeeri,vasta-aineet | u/ml | u/ml | 72 | 51 | 15% | name+unit | 0 |  |  | A[45] |  | Serum |  | Centromere Ab [Units/volume] in Serum |
| 40 | s-sentromeeri,vasta-aineet |  |  | 395 | 303 | 85% | name | 100 |  | AF[0,7] | N[30];A[26] |  | Serum |  | Centromere Ab [Presence] in Serum |
| 41 | s-sentromeeri-b,vasta-aineet |  |  | 23 | 23 | 100% | name | 100 |  |  |  |  | Serum |  | Centromere protein B Ab [Presence] in Serum |
| 42 | s-sentromeerip,vasta-aineet | u/ml | u/ml | 63 | 50 | 4% | name+unit | 0 |  |  | N[30];A[33] |  | Serum |  | Centromere Ab [Units/volume] in Serum |
| 43 | s-sentromeerip,vasta-aineet |  |  | 1478 | 1351 | 96% | name | 100 |  |  | N[620];A[15] |  | Serum |  | Centromere Ab [Presence] in Serum |
| 44 | s-sitrulliinipeptidi,vasta-aineet | u/ml | u/ml | 2385 | 2215 | 51% | name+unit+values | 0.04 | [0.7, 0.8, 1, 1.1, 1.2, 1.3, 1.5, 2, 19] | AF[0,7] AM[0,7] | N[161];A[295];H[13] |  | Serum |  | Cyclic citrullinated peptide Ab [Units/volume] in Serum |
| 45 | s-sitrulliinipeptidi,vasta-aineet |  |  | 2289 | 2149 | 49% | name | 100 |  | AF[0,7] AM[0,7] | N[169];A[51] |  | Serum |  | Cyclic citrullinated peptide Ab [Presence] in Serum |
| 46 | s-sitrulliinivasta-aineet |  |  | 115 | 103 | 100% | name | 100 |  | AF[,7] | N[28] |  | Serum |  | Cyclic citrullinated peptide Ab [Presence] in Serum |
| 47 | s-skleroderma70,vasta-aineet | u/ml | u/ml | 36 | 33 | 4% | name+unit | 0 |  |  | N[7] |  | Serum |  | Scleroderma 70 Ab [Units/volume] in Serum |
| 48 | s-skleroderma70,vasta-aineet |  |  | 986 | 846 | 96% | name | 100 |  | AF[0,7] | N[63] |  | Serum |  | Scleroderma 70 Ab [Presence] in Serum |
| 49 | s-sm(smith),vasta-aineet | u/ml | u/ml | 56 | 44 | 6% | name+unit | 0 |  |  | N[10];A[6] |  | Serum |  | Smith extractable nuclear Ab [Units/volume] in Serum |
| 50 | s-sm(smith),vasta-aineet |  |  | 926 | 796 | 94% | name | 100 |  |  | N[111] |  | Serum |  | Smith extractable nuclear Ab [Presence] in Serum |
| 51 | s-syklinensitrullinoitupeptidi,vasta-aineet |  |  | 599 | 585 | 96% | name | 100 |  | AF[,7] AM[,7] | N[158] |  | Serum |  | Cyclic citrullinated peptide Ab [Presence] in Serum |
| 52 | s-treponemapallidum,vasta-aineet |  |  | 7185 | 5733 | 100% | name | 100 |  |  | N[160];A[39] |  | Serum |  | Treponema pallidum Ab [Presence] in Serum |
| 53 | s-tsh-reseptori,vasta-aineet | iu/l | iu/l | 681 | 437 | 48% | name+unit+values | 0 | [1.8, 2, 2.3, 2.6, 3.1, 3.4, 4.1, 5.9, 11] | AF[0,2.9] | A[320];H[31] |  | Serum |  | Thyrotropin receptor Ab [Units/volume] in Serum |
| 54 | s-tsh-reseptori,vasta-aineet |  |  | 744 | 640 | 52% | name | 100 |  | AF[,2.9] AM[,2.9] | N[75] |  | Serum |  | Thyrotropin receptor Ab [Presence] in Serum |
| 55 | s-tuma,vasta-aineet | titre | titre | 437 | 388 | 18% | name+unit+values | 1.37 | [80, 160, 200, 320, 320, 320, 320, 640, 1280] | AF[0,352.73] AM[0,351.11] | N[111];A[133];H[24] |  | Serum |  | Nuclear Ab [Titer] in Serum |
| 56 | s-tuma,vasta-aineet |  |  | 2000 | 1848 | 82% | name | 100 |  | AF[0,340.29] AM[0,328.89] | N[610];A[36] |  | Serum |  | Nuclear Ab [Presence] in Serum |
| 57 | sentromeeri(cnpb),vasta-aineet |  |  | 17 | 16 | 100% | name | 100 |  |  | N[17] |  |  |  | Centromere protein B Ab [Presence] in Serum |
| 58 | sentromeeri,vasta-aineet |  |  | 61 | 54 | 73% | name | 100 |  |  | N[44] |  |  |  | Centromere Ab [Presence] in Serum |
| 59 | sitrulliinipeptidi,vasta-aineet | u/ml | u/ml | 593 | 557 | 71% | name+unit+values | 0 | [0.7, 0.8, 0.9, 1, 1.1, 1.3, 1.4, 1.6, 2.1] | AF[0.4,] AM[0.4,] | N[69];A[31] |  |  |  | Cyclic citrullinated peptide Ab [Units/volume] in Serum |
| 60 | sitrulliinipeptidi,vasta-aineet |  |  | 237 | 214 | 29% | name | 100 |  |  | A[31] |  |  |  | Cyclic citrullinated peptide Ab [Presence] in Serum |
| 61 | sitrulliinipeptidi,vasta-aineet,seerumista | u/ml | u/ml | 800 | 713 | 97% | name+unit+values | 0 | [0.6, 0.8, 0.9, 1, 1.2, 1.3, 1.4, 1.7, 2.3] |  | A[36] |  |  |  | Cyclic citrullinated peptide Ab [Units/volume] in Serum |
| 62 | treponemapallidum,vasta-aineet |  |  | 1599 | 1284 | 100% | name | 100 |  |  | N[203] |  |  |  | Treponema pallidum Ab [Presence] in Serum |
| 63 | tsh-reseptori,vasta-aineet | iu/l | iu/l | 161 | 130 | 67% | name+unit+values | 0 | [1.6, 1.8, 2, 2.1, 2.3, 2.7, 3.2, 3.7, 4.7] |  | A[50] |  |  |  | Thyrotropin receptor Ab [Units/volume] in Serum |
| 64 | tsh-reseptori,vasta-aineet |  |  | 81 | 75 | 33% | name | 100 |  |  |  |  |  |  | Thyrotropin receptor Ab [Presence] in Serum |
| 65 | tuma,liukoisetantigeenit(ena),vasta-aineet | u/ml | u/ml | 27 | 27 | 100% | name+unit | 0 |  |  |  |  |  |  | Extractable nuclear antigen Ab [Units/volume] in Serum |

