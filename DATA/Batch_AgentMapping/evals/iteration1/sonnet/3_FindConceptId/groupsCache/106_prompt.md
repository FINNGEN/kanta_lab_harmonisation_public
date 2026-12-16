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
Here is group 106.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3023530 | 17-Hydroxyprogesterone [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 1.000 | 3,310 |
| 3014791 | Apolipoprotein B [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 1.000 | 559,670 |
| 3048689 | Calprotectin [Mass/mass] in Stool | LOINC | TRUE | /10*6 | 1.000 | 327,940 |
| 3007015 | Cashew nut IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 189,160 |
| 3010370 | Gastrin [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 1.000 | 0 |
| 3012336 | Haptoglobin [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 1.000 | 605,260 |
| 3012932 | Hazelnut IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 174,410 |
| 3022948 | Iron [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 1.000 | 324,020 |
| 3020874 | Milk IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 229,430 |
| 3012494 | Peanut IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 541,180 |
| 3014064 | Pregnancy associated plasma protein A [Multiple of the median] in Serum or Plasma | LOINC | TRUE | 1 | 1.000 | 77,850 |
| 3021584 | Pregnancy associated plasma protein A [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 14,170 |
| 3009466 | Valproate [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 1.000 | 22,610 |
| 3008364 | Apolipoprotein A-I [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.977 | 472,610 |
| 46235831 | Pregnancy associated plasma protein A [Multiple of the median] adjusted in Serum or Plasma | LOINC | TRUE | 1 | 0.977 | 35,050 |
| 3034387 | Apolipoprotein B-100 [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.965 | 78,440 |
| 3001488 | Cow milk IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.963 | 280,480 |
| 1091526 | Gamma globulin [Mass/volume] in Serum or Plasma | LOINC | TRUE | g/L | 0.963 | 0 |
| 3018876 | Apolipoprotein A [Mass/volume] in Serum or Plasma | LOINC | TRUE | g/L | 0.962 | 1,910 |
| 3000978 | Cashew nut IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.954 | 0 |
| 3010054 | Hazelnut Pollen IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.954 | 18,760 |
| 647643 | Cashew nut IgE Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.954 | 0 |
| 3025355 | Hazelnut IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.952 | 0 |
| 645361 | Hazelnut IgE Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.950 | 0 |
| 42529010 | Calprotectin [Mass/volume] in Stool | LOINC | TRUE | mg/L | 0.949 | 11,860 |
| 3027716 | Peanut IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.948 | 0 |
| 3051741 | Pregnancy associated plasma protein A [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.947 | 77,660 |
| 648099 | Peanut IgE Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.945 | 0 |
| 3000656 | Milk powder IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.944 | 0 |
| 3016201 | Valproate [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.938 | 2,305,500 |
| 3013320 | Apolipoprotein B-48 [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.935 | 0 |
| 3002400 | Iron [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.934 | 16,730,830 |
| 3037534 | Parathyrin related protein [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.929 | 32,160 |
| 3009927 | Gastrin [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.926 | 54,120 |
| 44807245 | Pregnancy associated plasma protein A multiple of median measurement | SNOMED | TRUE |  | 0.925 | 0 |
| 3052099 | Cashew nut IgE Ab/IgE total in Serum | LOINC | TRUE | % | 0.923 | 0 |
| 3022452 | Apolipoprotein B-150 [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.923 | 0 |
| 3022915 | Valproate Free [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.923 | 0 |
| 3043524 | Pregnancy associated plasma protein A multiple of the median [Percentile] | LOINC | TRUE |  | 0.923 | 0 |
| 3028718 | 17-Hydroxyprogesterone [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.922 | 174,990 |
| 3043000 | Haptoglobin [Mass/volume] in Serum or Plasma by Nephelometry | LOINC | TRUE | g/L | 0.921 | 33,980 |
| 46234767 | Apolipoprotein B [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.919 | 0 |
| 40765841 | Cashew nut IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.918 | 1,260 |
| 3001693 | Parathyrin.N-terminal [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.918 | 5,420 |
| 3000067 | Parathyrin.intact [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.918 | 4,824,320 |
| 3004394 | Goat milk IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.918 | 4,660 |
| 647626 | Cashew nut IgG Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.917 | 0 |
| 3002863 | Parathyrin.mid molecule [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.917 | 0 |
| 647057 | Hazelnut Pollen IgE Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.916 | 0 |
| 3011897 | Casein IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.914 | 41,530 |
| 3001679 | Cow milk boiled IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.914 | 2,370 |
| 3001503 | Milk evaporated IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.914 | 0 |
| 3005063 | Parathyrin.C-terminal [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.913 | 16,820 |
| 3041451 | Hazelnut IgE Ab/IgE total in Serum | LOINC | TRUE | % | 0.912 | 0 |
| 40759329 | Cashew nut IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.912 | 0 |
| 3025365 | Pea IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.912 | 27,550 |
| 3021886 | Globulin [Mass/volume] in Serum | LOINC | TRUE | g/L | 0.912 | 12,450,240 |
| 40765812 | Hazelnut IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.910 | 0 |
| 3020337 | 17-Hydroxyprogesterone [Moles/volume] in Serum or Plasma --baseline | LOINC | TRUE | nmol/L | 0.909 | 0 |
| 3023465 | Gamma globulin [Mass/volume] in Serum or Plasma by Electrophoresis | LOINC | TRUE | g/L | 0.909 | 2,355,980 |
| 3009695 | 17-Hydroxypregnenolone [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.909 | 0 |
| 44807246 | Plasma pregnancy associated plasma protein A multiple of median measurement | SNOMED | TRUE |  | 0.908 | 0 |
| 40759998 | Lactose IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.907 | 0 |
| 42868683 | Haptoglobin [Moles/volume] in Serum or Plasma | LOINC | TRUE | mol/L | 0.906 | 8,270 |
| 648629 | Hazelnut IgG Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.905 | 0 |
| 3011525 | 17-Hydroxyprogesterone [Moles/volume] in Urine | LOINC | TRUE | nmol/L | 0.905 | 0 |
| 645685 | Peanut IgG Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.904 | 0 |
| 46234768 | Apolipoprotein A-I [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.903 | 0 |
| 3016568 | Apolipoprotein C-I [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.902 | 0 |
| 3010308 | Lactoglobulin IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.902 | 11,450 |
| 3033670 | Parathyrin related protein [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 0.900 | 75,230 |
| 3009759 | Haptoglobin [Mass/volume] in Serum or Plasma by Electrophoresis | LOINC | TRUE | g/L | 0.899 | 3,400 |
| 3007838 | Sheep milk IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.898 | 0 |
| 44807247 | Serum pregnancy associated plasma protein A multiple of median measurement | SNOMED | TRUE |  | 0.898 | 0 |
| 40768453 | Hazelnut native (nCor a) 9 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.898 | 13,850 |
| 40759404 | Hazelnut IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.896 | 0 |
| 37170763 | Cashew nut specific IgE antibody arbitrary concentration in serum | SNOMED | TRUE |  | 0.894 | 0 |
| 40768458 | Peanut native (nAra h) 2 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.893 | 7,710 |
| 40763980 | Peanut IgE Ab/IgE total in Serum | LOINC | TRUE | % | 0.893 | 0 |
| 3018796 | Apolipoprotein A-III [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.893 | 0 |
| 3016703 | Haptoglobin [Mass/volume] in Body fluid | LOINC | TRUE | mg/L | 0.892 | 0 |
| 3033561 | Apolipoprotein A-II [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.891 | 0 |
| 40768459 | Peanut native (nAra h) 3 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.891 | 0 |
| 3003969 | Apolipoprotein C [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.890 | 0 |
| 3035513 | Peanut IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.888 | 7,240 |
| 646803 | Haptoglobin [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.888 | 0 |
| 40759472 | Peanut IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.887 | 1,090 |
| 40767662 | Cashew nut recombinant (rAna o) 2 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.886 | 0 |
| 3034504 | Parathyrin.C-terminal [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 0.885 | 0 |
| 645187 | Iron [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.884 | 0 |
| 42528717 | Cashew nut recombinant (rAna o) 3 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*6.[iU]/L | 0.884 | 9,050 |
| 3000149 | Gastrin [Moles/volume] in Serum or Plasma --post meal | LOINC | TRUE | pmol/L | 0.884 | 0 |
| 3022620 | Valproate [Mass/volume] in Serum or Plasma --trough | LOINC | TRUE | mg/L | 0.883 | 0 |
| 3007675 | Apolipoprotein E [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.878 | 0 |
| 3024182 | Parathyrin.mid molecule [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 0.878 | 0 |
| 37208505 | Apolipoprotein B mass concentration in serum | SNOMED | TRUE |  | 0.876 | 0 |
| 40759157 | Apolipoprotein B/Cholesterol in LDL [Mass Ratio] in Serum or Plasma | LOINC | TRUE | 1 | 0.876 | 0 |
| 3009482 | Gastrin [Mass/volume] in Serum or Plasma --fasting | LOINC | TRUE | ng/L | 0.872 | 0 |
| 1175563 | Parathyrin.1-84 [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | ng/L | 0.872 | 0 |
| 3021600 | Valproate Free [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.870 | 38,110 |
| 21492571 | Gastrin [Moles/volume] in Serum or Plasma --pre XXX challenge | LOINC | TRUE | pmol/L | 0.870 | 0 |
| 44786993 | 17-Hydroxyprogesterone [Moles/volume] in Serum or Plasma --20M post dose corticotropin | LOINC | TRUE | nmol/L | 0.868 | 0 |
| 40760658 | 17-Hydroxyprogesterone [Moles/volume] in Serum or Plasma --pre dose dexamethasone | LOINC | TRUE | nmol/L | 0.868 | 0 |
| 40758599 | 17-Hydroxyprogesterone [Moles/volume] in Serum or Plasma --1 hour post dose corticotropin | LOINC | TRUE | nmol/L | 0.868 | 0 |
| 3033973 | Parathyrin.intact [Mass/volume] in Serum or Plasma --baseline | LOINC | TRUE | ng/L | 0.868 | 2,330 |
| 3966740 | Gastrin 34 [Moles/volume] in Serum or Plasma by LC/MS/MS | LOINC | TRUE | pmol/L | 0.867 | 0 |
| 1091804 | Beta globulin [Mass/volume] in Serum or Plasma | LOINC | TRUE | g/L | 0.867 | 0 |
| 646177 | 17-Hydroxyprogesterone [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.865 | 0 |
| 40762892 | Gastrin [Mass/volume] in Serum or Plasma --baseline | LOINC | TRUE | ng/L | 0.864 | 0 |
| 3006944 | 17-Hydroxyprogesterone [Mass/volume] in Serum or Plasma --baseline | LOINC | TRUE | ng/L | 0.864 | 7,000 |
| 37173256 | Pregnancy associated plasma protein A mass concentration in plasma | SNOMED | TRUE |  | 0.863 | 0 |
| 37173297 | Pregnancy associated plasma protein A molar concentration in serum | SNOMED | TRUE |  | 0.862 | 0 |
| 1988791 | Gamma globulin [Mass/volume] in Serum or Plasma by Immunofixation | LOINC | TRUE | g/L | 0.862 | 0 |
| 3020192 | Gamma globulin [Mass/volume] in Body fluid by Electrophoresis | LOINC | TRUE | g/L | 0.862 | 163,820 |
| 3017661 | Apolipoprotein C-II [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.861 | 2,430 |
| 37163394 | Haptoglobin mass concentration in serum | SNOMED | TRUE |  | 0.861 | 0 |
| 3046728 | Iron [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.861 | 2,930 |
| 37169096 | Haptoglobin mass concentration in plasma | SNOMED | TRUE |  | 0.860 | 0 |
| 3010424 | Ferritin [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 0.859 | 132,980 |
| 3010568 | Globulin [Mass/volume] in Plasma | LOINC | TRUE | g/L | 0.858 | 5,787,200 |
| 37169939 | Calprotectin mass content in faeces | SNOMED | TRUE |  | 0.858 | 0 |
| 3048248 | Gamma 2 globulin [Mass/volume] in Serum or Plasma by Electrophoresis | LOINC | TRUE | g/L | 0.856 | 0 |
| 43533702 | Valproate [Mass/volume] in Serum or Plasma --peak | LOINC | TRUE | mg/L | 0.853 | 0 |
| 3002602 | Gastrin [Moles/volume] in Serum or Plasma --pre 0.2 U/kg secretin | LOINC | TRUE | pmol/L | 0.851 | 0 |
| 3005719 | IgG [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.850 | 2,866,830 |
| 3000516 | Gamma globulin [Mass/volume] in Synovial fluid by Electrophoresis | LOINC | TRUE | g/L | 0.850 | 0 |
| 3026864 | Gastrin [Moles/volume] in Serum or Plasma --1st specimen post XXX challenge | LOINC | TRUE | pmol/L | 0.848 | 0 |
| 37172794 | PAPP-A (pregnancy-associated plasma protein A) multiple of median in plasma | SNOMED | TRUE |  | 0.845 | 0 |
| 3021862 | Iron [Interpretation] in Serum or Plasma | LOINC | TRUE |  | 0.845 | 78,030 |
| 3040752 | Haptoglobin [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.845 | 8,010 |
| 3011016 | Gastrin [Moles/volume] in Serum or Plasma --5th specimen post XXX challenge | LOINC | TRUE | pmol/L | 0.844 | 0 |
| 3032491 | Iron [Mass/volume] in Serum or Plasma --1st specimen | LOINC | TRUE | ug/L | 0.842 | 0 |
| 3002903 | Transferrin [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.840 | 35,660 |
| 3052662 | Ceruloplasmin [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.839 | 0 |
| 3031053 | Iron [Mass/volume] in Serum or Plasma --5th specimen | LOINC | TRUE | ug/L | 0.833 | 0 |
| 37172550 | Valproate mass concentration in serum | SNOMED | TRUE |  | 0.824 | 0 |
| 3965143 | Calprotectin [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.819 | 0 |
| 3018279 | Valproate.protein bound [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.817 | 63,240 |
| 3019923 | Valproate [Mass/volume] in Urine | LOINC | TRUE | mg/L | 0.816 | 0 |
| 46284961 | Serum pregnancy associated plasma protein A concentration measurement | SNOMED | TRUE |  | 0.812 | 0 |
| 3011531 | Valproate [Mass/volume] in Body fluid | LOINC | TRUE | mg/L | 0.811 | 3,750 |
| 3014714 | Pregnancy specific protein 1 [Mass/volume] in Serum | LOINC | TRUE | ug/L | 0.801 | 0 |
| 4232703 | Measurement of pregnancy associated plasma protein A concentration | SNOMED | TRUE |  | 0.801 | 0 |
| 3034356 | Lactoferrin [Mass/volume] in Stool | LOINC | TRUE | kg/L | 0.780 | 29,140 |
| 3028671 | Hemopexin [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.776 | 0 |
| 1001530 | Calprotectin [Mass/volume] in Synovial fluid | LOINC | TRUE | mg/L | 0.759 | 0 |
| 3042044 | Coproporphyrin [Mass/mass] in Stool | LOINC | TRUE |  | 0.751 | 0 |
| 40759632 | Porphyrins [Mass/mass] in Stool | LOINC | TRUE | /10*6 | 0.750 | 0 |
| 40484574 | Quantitative measurement of calprotectin in stool specimen | SNOMED | TRUE |  | 0.749 | 15,820 |
| 3051707 | Protein [Mass/volume] in Stool | LOINC | TRUE | g/L | 0.747 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2928 | f-calpro | ug/g | ug/g | 160560 | 60844 | 89% | name+unit+values | 0.43 | [14, 24, 36, 55, 84, 130, 214, 391, 887] | AF[0,96.91] AM[0,97.27] MF[0,98.7] MM[0,99.38] | N[27368];A[48060];H[26205] | F -Kalprotektiini; F -Calprotectin | Feces |  | Calprotectin [Mass/mass] in Stool |
| 2929 | f-calpro |  |  | 19830 | 14572 | 11% | name | 100 |  | AF[0,97.85] AM[0,97.99] MF[0,98.31] MM[0,98.94] | N[3304];A[1322];H[405] | F -Kalprotektiini; F -Calprotectin | Feces |  | Calprotectin [Mass/mass] in Stool |
| 2930 | f-calpro2 | ug/g | ug/g | 395 | 228 | 80% | name+unit+values | 0 | [29, 40, 55, 85, 128, 220, 333, 587, 1258] |  | A[219] |  | Feces |  | Calprotectin [Mass/mass] in Stool |
| 2931 | fp-rauta | umol/l | umol/l | 6749 | 3757 | 93% | name+unit+values | 0.03 | [5, 7.1, 9, 10.6, 12.3, 14.2, 16, 18.6, 22.5] | AF[9,34] AM[9,34] | N[404];A[2057];L[84] |  | Fasting plasma |  | Iron [Moles/volume] in Serum or Plasma |
| 2932 | fs-gastr | pmol/l | pmol/l | 1226 | 667 | 84% | name+unit+values | 0.08 | [7, 9, 11, 13, 17, 25, 39, 70.5, 144.4] | AF[6.18,54.67] | N[199];A[270];H[40] | fS-Gastriini | Fasting serum |  | Gastrin [Moles/volume] in Serum or Plasma |
| 2933 | fs-gastr |  |  | 235 | 169 | 16% | name | 86.38 |  |  | N[30];A[100];H[9] | fS-Gastriini | Fasting serum |  | Gastrin [Moles/volume] in Serum or Plasma |
| 2934 | fs-rauta | umol/l | umol/l | 156 | 123 | 90% | name+unit+values | 0 | [6, 8, 10, 12, 14, 16, 18, 21, 26] | AF[9,34] AM[9,34] | N[113] |  | Fasting serum |  | Iron [Moles/volume] in Serum or Plasma |
| 2935 | maito | u/ml | u/ml | 14 | 14 | 13% | name+unit | 0 |  |  |  |  |  |  | Milk IgE Ab [Units/volume] in Serum |
| 2936 | maito |  |  | 91 | 90 | 87% | name | 93.41 |  | AF[,0.35] | A[6] |  |  |  | Milk IgE Ab [Units/volume] in Serum |
| 2937 | p-haptog | g/l | g/l | 21792 | 13387 | 87% | name+unit+values | 0 | [0.43, 0.71, 0.93, 1.13, 1.34, 1.56, 1.81, 2.15, 2.67] | AF[0.29,2] AM[0.29,2] MF[0.29,2] MM[0.29,2] | N[7607];A[2586];L[940];H[3042] |  | Plasma |  | Haptoglobin [Mass/volume] in Serum or Plasma |
| 2938 | p-haptog |  |  | 3246 | 1323 | 13% | name | 100 |  | AF[0.29,2] AM[0.29,2] MM[0.29,2] | A[1271];L[1611];H[286] |  | Plasma |  | Haptoglobin [Mass/volume] in Serum or Plasma |
| 2939 | s-17hprog | nmol/l | nmol/l | 681 | 344 | 92% | name+unit+values | 0 | [0.6, 1, 1.4, 1.9, 2.6, 3.8, 5.4, 13.3, 81] |  | N[87];A[148];H[71] | S -Hydroksiprogesteroni (17-) | Serum |  | 17-Hydroxyprogesterone [Moles/volume] in Serum or Plasma |
| 2940 | s-17hprog |  |  | 62 | 49 | 8% | name | 72.58 |  |  | N[17] | S -Hydroksiprogesteroni (17-) | Serum |  | 17-Hydroxyprogesterone [Moles/volume] in Serum or Plasma |
| 2941 | s-caspähe | u/ml | u/ml | 972 | 892 | 90% | name+unit+values | 0 | [0, 0, 0, 0, 0.01, 0.01, 0.04, 0.12, 1.29] |  | N[590];A[60];H[85] |  | Serum |  | Cashew nut IgE Ab [Units/volume] in Serum |
| 2942 | s-gamma | g/l | g/l | 33588 | 14956 | 100% | name+unit+values | 0 | [4.6, 6.3, 7.5, 8.5, 9.5, 10.4, 11.7, 13.5, 17.2] | AF[7.34,14.98] AM[7.39,15.04] MF[7.5,15.1] | N[8817];A[6595];L[5147];H[2586] |  | Serum |  | Gamma globulin [Mass/volume] in Serum |
| 2943 | s-gamma |  |  | 82 | 78 | 0% | name | 100 |  | AM[7.5,15.1] | N[14] |  | Serum |  | Gamma globulin [Mass/volume] in Serum |
| 2944 | s-haptog | g/l | g/l | 12218 | 7873 | 87% | name+unit+values | 0.67 | [0.48, 0.71, 0.93, 1.12, 1.32, 1.55, 1.8, 2.16, 2.7] | AF[0.3,2] AM[0.29,2] MF[0.3,2] | N[590];A[3282];L[46];H[188] | S -Haptoglobiini | Serum |  | Haptoglobin [Mass/volume] in Serum or Plasma |
| 2945 | s-haptog |  |  | 1766 | 838 | 13% | name | 100 |  | AF[0.29,2] AM[0.29,2] | A[1446];L[114] | S -Haptoglobiini | Serum |  | Haptoglobin [Mass/volume] in Serum or Plasma |
| 2946 | s-haspähe | u/ml | u/ml | 789 | 751 | 82% | name+unit+values | 0.13 | [0, 0.01, 0.01, 0.06, 0.3, 1.21, 2.95, 7.16, 18] | AF[0,0.35] | N[360];A[95];H[290] | S -Hasselpähkinä (f17), IgE-vasta-aineet | Serum |  | Hazelnut IgE Ab [Units/volume] in Serum |
| 2947 | s-haspähe |  |  | 179 | 175 | 18% | name | 74.3 |  | AF[0,0.35] | N[32];A[38];H[16] | S -Hasselpähkinä (f17), IgE-vasta-aineet | Serum |  | Hazelnut IgE Ab [Units/volume] in Serum |
| 2948 | s-maapähe | u/ml | u/ml | 2112 | 1781 | 44% | name+unit+values | 0.76 | [0.01, 0.02, 0.04, 0.09, 0.17, 0.33, 0.62, 1.45, 4.6] | AF[0,0.35] AM[0,0.35] MF[0,0.35] MM[,0.35] | N[682];A[349];H[435] | S -Maapähkinä (f13), IgE-vasta-aineet | Serum |  | Peanut IgE Ab [Units/volume] in Serum |
| 2949 | s-maapähe |  |  | 2673 | 2584 | 56% | name+values | 94.01 | [0.03, 0.09, 0.13, 0.22, 0.3, 0.48, 0.8, 1.59, 3.53] | AF[0,0.35] AM[0,0.35] MF[0,0.35] MM[,0.35] | N[548];A[49];H[45] | S -Maapähkinä (f13), IgE-vasta-aineet | Serum |  | Peanut IgE Ab [Units/volume] in Serum |
| 2950 | s-maitoe | u/ml | u/ml | 1378 | 1163 | 35% | name+unit+values | 0.73 | [0.02, 0.08, 0.14, 0.24, 0.35, 0.49, 0.77, 1.37, 5.65] | AF[0,0.35] AM[0,0.35] MF[0,0.35] MM[,0.35] | N[232];A[316];H[338] | S -Maito (f2), IgE-vasta-aineet | Serum |  | Milk IgE Ab [Units/volume] in Serum |
| 2951 | s-maitoe |  |  | 2515 | 2455 | 65% | name+values | 95.11 | [0.02, 0.06, 0.12, 0.21, 0.35, 0.49, 0.6, 0.93, 1.63] | AF[0,0.35] AM[0,0.35] MF[0,0.35] MM[0,0.35] | N[545];A[29];H[38] | S -Maito (f2), IgE-vasta-aineet | Serum |  | Milk IgE Ab [Units/volume] in Serum |
| 2952 | s-ngapoa1 | g/l | g/l | 10 | 7 | 100% | name+unit | 0 |  |  |  |  | Serum |  | Apolipoprotein A1 [Mass/volume] in Serum or Plasma |
| 2953 | s-ngapob | g/l | g/l | 10 | 7 | 100% | name+unit | 0 |  |  |  |  | Serum |  | Apolipoprotein B [Mass/volume] in Serum or Plasma |
| 2954 | s-pappa | mu/l | mu/l | 42828 | 27473 | 99% | name+unit+values | 0 | [269.5, 420, 555.7, 698.4, 853, 1035, 1270, 1608, 2215] |  | N[4984] | S -Plasmaproteiini A, raskauteen liittyvä | Serum |  | Pregnancy associated plasma protein A [Units/volume] in Serum or Plasma |
| 2955 | s-pappa |  |  | 367 | 353 | 1% | name | 100 |  |  | N[26] | S -Plasmaproteiini A, raskauteen liittyvä | Serum |  | Pregnancy associated plasma protein A [Units/volume] in Serum or Plasma |
| 2956 | s-pappmom | mom | mom | 461 | 439 | 100% | name+unit+values | 0 | [0.48, 0.63, 0.76, 0.89, 1.03, 1.22, 1.42, 1.66, 2.13] |  |  |  | Serum |  | Pregnancy associated plasma protein A [Multiple of the median] in Serum or Plasma |
| 2957 | s-parprot |  |  | 1578 | 288 | 100% | name | 100 |  |  |  |  | Serum |  | Parathyrin [Mass/volume] in Serum or Plasma |
| 2958 | s-valpr | umol/l | umol/l | 38022 | 6715 | 96% | name+unit+values | 0.07 | [217, 280, 328, 368, 405, 443, 484, 530, 598] | AF[325.24,659.83] AM[326.14,662.77] MF[315.29,634.71] MM[312,628.03] | N[5830];A[8111];L[4056];H[894] | S -Valproaatti | Serum |  | Valproate [Moles/volume] in Serum or Plasma |
| 2959 | s-valpr |  |  | 1685 | 1223 | 4% | name | 100 |  | AF[320.97,652.63] AM[322.22,665.98] MM[311.11,622.22] | N[10];A[562];L[320] | S -Valproaatti | Serum |  | Valproate [Moles/volume] in Serum or Plasma |

