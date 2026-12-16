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
Here is group 77.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3020047 | Haemophilus influenzae B Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 1.000 | 6,590 |
| 3016650 | Hepatitis A virus Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 637,090 |
| 3006631 | Hepatitis A virus IgG Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 505,620 |
| 3013327 | Hepatitis A virus IgM Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 847,290 |
| 3006922 | Hepatitis E virus Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 0 |
| 3003867 | Hepatitis E virus IgG Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 3,790 |
| 3002222 | Hepatitis E virus IgM Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 5,580 |
| 3017797 | Hepatitis B virus surface Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 2,521,900 |
| 3023421 | Hepatitis B virus surface Ab [Units/volume] in Serum | LOINC | TRUE | [iU]/L | 1.000 | 2,037,210 |
| 3017143 | Hepatitis C virus Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 11,539,260 |
| 3004347 | Hepatitis D virus Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 7,440 |
| 3028679 | Herpes simplex virus Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 3,430 |
| 3020134 | Herpes simplex virus IgG Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 1,490 |
| 3010761 | Herpes simplex virus IgM Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 12,620 |
| 3028734 | HIV 1 p24 Ag [Presence] in Serum | LOINC | TRUE |  | 1.000 | 648,660 |
| 3011325 | HIV 1+2 Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 6,461,530 |
| 3045164 | Herpes simplex virus 1 IgM Ab [Presence] in Serum | LOINC | TRUE |  | 0.980 | 107,160 |
| 3034979 | HIV 1+2 IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.975 | 0 |
| 3009088 | Herpes simplex virus 1 IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.972 | 663,150 |
| 1091714 | HIV 1+2 Ab+HIV1 p24 Ag [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.966 | 0 |
| 3013281 | Haemophilus influenzae B IgG Ab [Mass/volume] in Serum | LOINC | TRUE | ug/L | 0.964 | 12,880 |
| 3041145 | Herpes simplex virus IgM Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.963 | 33,500 |
| 3045705 | Herpes simplex virus 2 IgM Ab [Presence] in Serum | LOINC | TRUE |  | 0.963 | 105,290 |
| 3030579 | Hepatitis D virus IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.962 | 0 |
| 3028807 | Herpes simplex virus 1 Ab [Presence] in Serum | LOINC | TRUE |  | 0.962 | 10,360 |
| 3015864 | Herpes simplex virus 2 IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.960 | 724,250 |
| 3017979 | Hepatitis C virus IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.959 | 254,950 |
| 3013906 | HIV 1 Ab [Presence] in Serum | LOINC | TRUE |  | 0.958 | 676,320 |
| 3028382 | Haemophilus influenzae Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.958 | 0 |
| 3038371 | Herpes simplex virus IgG Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.957 | 11,390 |
| 3039319 | Hepatitis A virus IgG+IgM Ab [Presence] in Serum | LOINC | TRUE |  | 0.957 | 256,030 |
| 3049865 | Hepatitis B virus surface IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.956 | 0 |
| 40761553 | Hepatitis B virus surface Ag [Units/volume] in Serum | LOINC | TRUE | [iU]/L | 0.956 | 5,706,750 |
| 3040363 | Hepatitis A virus IgG Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.955 | 35,720 |
| 3050357 | Herpes simplex virus glycoprotein G IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.955 | 0 |
| 3038726 | Hepatitis D virus Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.954 | 1,480 |
| 3029023 | Hepatitis E virus IgG Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.954 | 1,850 |
| 3019284 | Hepatitis B virus surface Ag [Presence] in Serum | LOINC | TRUE |  | 0.952 | 13,563,770 |
| 3007921 | HIV 1 Ag [Presence] in Serum | LOINC | TRUE |  | 0.951 | 0 |
| 3038964 | Herpes simplex virus 1+2 IgM Ab [Presence] in Serum | LOINC | TRUE |  | 0.950 | 182,470 |
| 3037519 | Herpes simplex virus 2 Ab [Presence] in Serum | LOINC | TRUE |  | 0.950 | 24,740 |
| 3006453 | Hepatitis B virus surface Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.949 | 1,970,780 |
| 3035456 | Hepatitis A virus Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.948 | 1,345,810 |
| 3021879 | Hepatitis B virus core Ab [Presence] in Serum | LOINC | TRUE |  | 0.947 | 2,588,590 |
| 40762029 | Hepatitis E virus Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.947 | 0 |
| 3036748 | Herpes simplex virus 1+2 IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.947 | 44,570 |
| 3017121 | Hepatitis B virus core Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.946 | 6,600 |
| 3046112 | Herpes simplex virus IgM Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.945 | 0 |
| 3020647 | HIV 1 p24 Ag [Presence] in Serum or Plasma by Immunoassay | LOINC | TRUE |  | 0.945 | 110,020 |
| 3013731 | Hepatitis B virus surface Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | [iU]/L | 0.945 | 1,163,960 |
| 3033106 | HIV 1 p24 Ab [Presence] in Serum | LOINC | TRUE |  | 0.944 | 0 |
| 3003974 | HIV 1 IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.942 | 133,950 |
| 3019830 | Haemophilus influenzae B Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.941 | 0 |
| 3032886 | Hepatitis D virus IgM Ab [Presence] in Serum | LOINC | TRUE |  | 0.939 | 0 |
| 3015891 | Herpes simplex virus Ag [Presence] in Serum | LOINC | TRUE |  | 0.939 | 0 |
| 3028867 | Hepatitis D virus Ag [Presence] in Serum | LOINC | TRUE |  | 0.939 | 1,720 |
| 1469755 | Hepatitis D virus Ab [Presence] in Serum or Plasma by Immunoassay | LOINC | TRUE |  | 0.934 | 0 |
| 3011003 | Haemophilus influenzae B IgG Ab [Mass/volume] in Serum by Immunoassay | LOINC | TRUE | mg/L | 0.932 | 16,950 |
| 36304328 | Hepatitis E virus IgM Ab [Presence] in Serum or Plasma by Immunoassay | LOINC | TRUE |  | 0.932 | 0 |
| 3041612 | Herpes simplex virus 1 IgM Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.932 | 82,540 |
| 3020316 | Hepatitis A virus IgM Ab [Presence] in Serum or Plasma by Immunoassay | LOINC | TRUE |  | 0.931 | 1,533,400 |
| 3035962 | HIV 1+2 Ab [Presence] in Serum or Plasma by Immunoassay | LOINC | TRUE |  | 0.931 | 1,444,800 |
| 40760007 | HIV 1+2 Ab+HIV1 p24 Ag [Presence] in Serum or Plasma by Immunoassay | LOINC | TRUE |  | 0.930 | 6,811,540 |
| 3032287 | HIV 1+2 Ab [Presence] in Specimen | LOINC | TRUE |  | 0.929 | 69,100 |
| 3022844 | Hepatitis B virus surface Ab [Units/volume] in Serum by Radioimmunoassay (RIA) | LOINC | TRUE | 1 | 0.928 | 261,400 |
| 3045003 | Herpes simplex virus 1+2 Ab [Presence] in Serum | LOINC | TRUE |  | 0.927 | 0 |
| 3018223 | Hepatitis B virus core IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.925 | 0 |
| 3045115 | Hepatitis B virus core IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.924 | 146,190 |
| 3031786 | Hepatitis D virus IgG Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.923 | 0 |
| 3039949 | Hepatitis D virus Ab [Presence] in Body fluid | LOINC | TRUE |  | 0.923 | 0 |
| 3018883 | Hepatitis C virus 100-3 Ab [Presence] in Serum | LOINC | TRUE |  | 0.921 | 0 |
| 3053246 | HIV 1+O+2 Ab [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.921 | 1,447,250 |
| 3013801 | Hepatitis C virus Ab [Presence] in Serum or Plasma by Immunoassay | LOINC | TRUE |  | 0.918 | 5,576,950 |
| 3039234 | HIV 1+2 IgG Ab [Presence] in Serum or Plasma by Immunoassay | LOINC | TRUE |  | 0.917 | 0 |
| 3014801 | Hepatitis C virus 22-3 Ab [Presence] in Serum | LOINC | TRUE |  | 0.915 | 0 |
| 3023634 | Haemophilus influenzae B IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.915 | 0 |
| 3018647 | Hepatitis B virus surface Ab [Units/volume] in Serum from Donor | LOINC | TRUE | 10*3.[arb'U]/L | 0.914 | 20,200 |
| 3022659 | Hepatitis C virus c33c Ab [Presence] in Serum | LOINC | TRUE |  | 0.914 | 0 |
| 3052372 | Hepatitis B virus surface IgG Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.914 | 0 |
| 3026172 | Hepatitis B virus surface Ab [Units/volume] in Serum from Donor by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.913 | 0 |
| 3041520 | Hepatitis E virus Ab [Presence] in Body fluid | LOINC | TRUE |  | 0.911 | 0 |
| 40766283 | Hepatitis B virus surface Ag [Units/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | [iU]/L | 0.911 | 138,100 |
| 3042075 | Hepatitis A virus IgM Ab [Presence] in Body fluid | LOINC | TRUE |  | 0.911 | 14,180 |
| 3040257 | Hepatitis A virus Ab [Presence] in Body fluid | LOINC | TRUE |  | 0.910 | 0 |
| 3038841 | Hepatitis B virus surface Ab [Presence] in Serum by Radioimmunoassay (RIA) | LOINC | TRUE |  | 0.910 | 0 |
| 3016557 | Hepatitis B virus core Ab [Units/volume] in Serum by Immunoassay | LOINC | FALSE |  | 0.909 | 60,150 |
| 3014389 | HTLV I+II Ab [Presence] in Serum | LOINC | TRUE |  | 0.909 | 25,420 |
| 646719 | Hepatitis D virus Ab [Measurement] in Serum | LOINC | FALSE |  | 0.909 | 0 |
| 3045824 | Hepatitis D virus IgM Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.906 | 0 |
| 646215 | Hepatitis A virus Ab [Measurement] in Serum | LOINC | FALSE |  | 0.905 | 0 |
| 1259865 | Hepatitis A virus IgM Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.905 | 0 |
| 3013527 | Hepatitis B virus core IgM Ab [Presence] in Serum | LOINC | TRUE |  | 0.905 | 3,411,940 |
| 3018561 | Haemophilus influenzae Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.901 | 0 |
| 646648 | Hepatitis E virus Ab [Measurement] in Serum | LOINC | FALSE |  | 0.901 | 0 |
| 3002302 | Hepatitis C virus Ab [Presence] in Serum by Immunoblot | LOINC | TRUE |  | 0.900 | 261,620 |
| 648017 | Hepatitis A virus IgG Ab [Measurement] in Serum | LOINC | FALSE |  | 0.900 | 0 |
| 3033479 | HIV 1 Ag [Presence] in Serum or Plasma by Immunoassay | LOINC | TRUE |  | 0.900 | 43,800 |
| 3039218 | Hepatitis A virus Ab [Interpretation] in Serum | LOINC | TRUE |  | 0.897 | 67,970 |
| 3003980 | Hepatitis C virus 5-1-1 Ab [Presence] in Serum | LOINC | TRUE |  | 0.897 | 0 |
| 3965717 | Hepatitis E virus IgM Ab [Presence] in Serum or Plasma by Line blot | LOINC | TRUE |  | 0.894 | 0 |
| 3966021 | Hepatitis E virus IgG Ab [Presence] in Serum or Plasma by Line blot | LOINC | TRUE |  | 0.893 | 0 |
| 3041870 | Hepatitis C virus IgG Ab [Presence] in Serum or Plasma by Immunoassay | LOINC | TRUE |  | 0.892 | 332,110 |
| 3042118 | Hepatitis B virus core IgG+IgM Ab [Presence] in Serum | LOINC | TRUE |  | 0.892 | 86,640 |
| 3044442 | Hepatitis C virus c100p+5-1-1 Ab [Presence] in Serum | LOINC | TRUE |  | 0.892 | 0 |
| 645458 | Haemophilus influenzae B IgG Ab [Measurement] in Serum | LOINC | FALSE |  | 0.891 | 0 |
| 3015830 | HTLV II Ab [Presence] in Serum | LOINC | TRUE |  | 0.891 | 0 |
| 648393 | HIV 1+2 Ab+HIV1 p24 Ag [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.890 | 0 |
| 3005546 | HTLV I Ab [Presence] in Serum | LOINC | TRUE |  | 0.890 | 3,580 |
| 3035846 | HTLV I+II IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.889 | 0 |
| 3040890 | HIV 1 p24 Ab [Presence] in Serum or Plasma by Immunoassay | LOINC | TRUE |  | 0.888 | 1,020 |
| 645932 | Haemophilus influenzae Ab [Measurement] in Serum | LOINC | FALSE |  | 0.887 | 0 |
| 3017848 | HTLV I+II Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.886 | 36,020 |
| 3046636 | HIV 1 p24 Ag [Presence] in Serum or Plasma from Donor by Immunoassay | LOINC | TRUE |  | 0.886 | 0 |
| 3026601 | HIV 1 p24 Ag [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.881 | 46,850 |
| 3046329 | HIV 1 p24 Ag [Presence] in Serum or Plasma by Neutralization test | LOINC | TRUE |  | 0.881 | 0 |
| 37172225 | Haemophilus influenzae B IgG antibody mass concentration in serum | SNOMED | TRUE |  | 0.880 | 0 |
| 3043197 | HTLV I+II p26 Ab [Presence] in Serum | LOINC | TRUE |  | 0.879 | 0 |
| 3012981 | HTLV I IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.877 | 0 |
| 3008200 | HTLV I+II Ab [Presence] in Serum by Immunoblot | LOINC | TRUE |  | 0.877 | 8,310 |
| 36660435 | Hepatitis E virus Ab [Interpretation] in Serum or Plasma | LOINC | TRUE |  | 0.876 | 0 |
| 3046923 | HTLV I+II gp46 Ab [Presence] in Serum | LOINC | TRUE |  | 0.872 | 0 |
| 3045875 | HTLV II IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.872 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2128 | s-havab |  |  | 9755 | 8800 | 100% | name | 100 |  |  | N[1694];A[377] | S -Hepatiitti A -virus, vasta-aineet | Serum |  | Hepatitis A virus Ab [Presence] in Serum |
| 2129 | s-havabg |  |  | 4273 | 3976 | 100% | name | 100 |  |  | N[198];A[879] | S -Hepatiitti A -virus, IgG-vasta-aineet | Serum |  | Hepatitis A virus IgG Ab [Presence] in Serum |
| 2130 | s-havabm |  |  | 9690 | 8775 | 100% | name | 100 |  |  | N[1827] | S -Hepatiitti A -virus, IgM-vasta-aineet | Serum |  | Hepatitis A virus IgM Ab [Presence] in Serum |
| 2131 | s-hcvab |  |  | 106060 | 62407 | 100% | name | 100 |  |  | N[23477];A[1239] | S -Hepatiitti C -virus, vasta-aineet | Serum |  | Hepatitis C virus Ab [Presence] in Serum |
| 2132 | s-hdvab |  |  | 156 | 151 | 100% | name | 100 |  |  | N[35] | S -Hepatiitti D -virus, vasta-aineet | Serum |  | Hepatitis D virus Ab [Presence] in Serum |
| 2133 | s-hevab |  |  | 4652 | 4222 | 100% | name | 100 |  |  | N[898];A[8] | S -Hepatiitti E -virus, vasta-aineet | Serum |  | Hepatitis E virus Ab [Presence] in Serum |
| 2134 | s-hevabg |  |  | 3728 | 3469 | 99% | name | 99.28 |  |  | N[834];A[33] |  | Serum |  | Hepatitis E virus IgG Ab [Presence] in Serum |
| 2135 | s-hevabm |  |  | 3741 | 3482 | 100% | name | 99.79 |  |  | N[822];A[27] |  | Serum |  | Hepatitis E virus IgM Ab [Presence] in Serum |
| 2136 | s-hibab | mg/l | mg/l | 46 | 38 | 49% | name+unit | 10.87 |  |  | N[8] | S -Haemophilus influenzae (b), vasta-aineet | Serum |  | Haemophilus influenzae b Ab [Mass/volume] in Serum |
| 2137 | s-hibab |  |  | 48 | 41 | 51% | name | 100 |  |  |  | S -Haemophilus influenzae (b), vasta-aineet | Serum |  | Haemophilus influenzae b Ab [Mass/volume] in Serum |
| 2138 | s-hivab |  |  | 231 | 220 | 100% | name+values | 28.57 | [0.067, 0.072, 0.075, 0.078, 0.081, 0.082, 0.084, 0.088, 0.091] |  | N[9] | S -HI-virus, vasta-aineet | Serum |  | HIV 1+2 Ab [Presence] in Serum |
| 2139 | s-hivag |  |  | 188 | 183 | 100% | name+values | 12.23 | [0.174, 0.182, 0.188, 0.193, 0.197, 0.201, 0.207, 0.21, 0.221] |  |  | S -HI-virus, antigeeni | Serum |  | HIV 1 p24 Ag [Presence] in Serum |
| 2140 | s-hivagab |  |  | 225882 | 105688 | 100% | name | 100 |  |  | N[44084];A[202] | S -HI-virus, antigeeni ja vasta-aineet, yhdistelmätutkimus | Serum |  | HIV 1+2 Ab and HIV 1 p24 Ag [Presence] in Serum |
| 2141 | s-hsvab |  |  | 3704 | 3135 | 100% | name | 100 |  |  | N[535] | S -Herpes simplex -virus, vasta-aineet | Serum |  | Herpes simplex virus Ab [Presence] in Serum |
| 2142 | s-hsvabg |  |  | 808 | 742 | 61% | name | 96.04 |  |  | N[33] | S -Herpes simplex -virus, IgG-vasta-aineet | Serum |  | Herpes simplex virus IgG Ab [Presence] in Serum |
| 2143 | s-hsvabm |  |  | 4002 | 3477 | 98% | name+values | 97.78 | [0.585, 0.671, 0.765, 0.84, 1.02, 1.17, 1.32, 1.58, 2.15] |  | N[514];A[48];H[50] | S -Herpes simplex -virus, IgM-vasta-aineet | Serum |  | Herpes simplex virus IgM Ab [Presence] in Serum |
| 2144 | s-htlvab |  |  | 1300 | 987 | 100% | name | 100 |  |  | N[245] | S -Human T-cell leukemiavirus, vasta-aineet | Serum |  | Human T-cell lymphotropic virus I+II Ab [Presence] in Serum |
| 2145 | vt-hbsab | iu/l | iu/l | 136 | 115 | 60% | name+unit+values | 0 | [18, 31, 48, 82, 123, 160, 266, 375, 610] |  | N[78] |  | Point-of-care test |  | Hepatitis B virus surface Ab [Units/volume] in Serum |
| 2146 | vt-hbsab |  |  | 89 | 76 | 40% | name | 93.26 |  |  | N[41] |  | Point-of-care test |  | Hepatitis B virus surface Ab [Presence] in Serum |
| 2147 | vt-hcvab |  |  | 764 | 690 | 100% | name | 100 |  |  | N[108];A[14] |  | Point-of-care test |  | Hepatitis C virus Ab [Presence] in Serum |
| 2148 | vt-hivagab |  |  | 802 | 716 | 100% | name | 100 |  |  | N[142] |  | Point-of-care test |  | HIV 1+2 Ab and HIV 1 p24 Ag [Presence] in Serum |

