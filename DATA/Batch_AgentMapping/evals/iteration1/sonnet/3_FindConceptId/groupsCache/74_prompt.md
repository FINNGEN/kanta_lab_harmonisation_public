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
Here is group 74.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3021367 | Citalopram [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 1.000 | 0 |
| 3000636 | Histone Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 20,000 |
| 3011436 | Histone Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 1.000 | 68,630 |
| 3007165 | Listeria monocytogenes Ab [Titer] in Serum | LOINC | TRUE | 1 | 1.000 | 0 |
| 3034770 | Mitochondria Ab [Titer] in Serum | LOINC | TRUE | 1 | 1.000 | 85,270 |
| 3026657 | Rickettsia conorii Ab [Titer] in Serum | LOINC | TRUE | 1 | 1.000 | 0 |
| 3027540 | Rickettsia typhi Ab [Titer] in Serum | LOINC | TRUE | 1 | 1.000 | 0 |
| 3014171 | Thiocyanate [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 1.000 | 0 |
| 3026857 | Rickettsia typhi IgG Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.964 | 1,710 |
| 3020445 | Rickettsia conorii IgG Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.962 | 0 |
| 3007699 | Rickettsia typhi IgM Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.954 | 0 |
| 3005520 | Rickettsia conorii IgM Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.953 | 0 |
| 3029612 | Listeria sp Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.951 | 0 |
| 3018574 | Rickettsia conorii Ab [Titer] in Serum by Immunofluorescence | LOINC | TRUE | 1 | 0.951 | 0 |
| 3046175 | Histone Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.951 | 25,180 |
| 3040418 | Listeria monocytogenes H Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.949 | 0 |
| 40759836 | Histone Ab [Presence] in Serum by Immunoblot | LOINC | TRUE |  | 0.946 | 0 |
| 40761859 | Histone Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.945 | 0 |
| 3003562 | Thiocyanate [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.944 | 1,670 |
| 3026652 | Mitochondria Ab [Titer] in Serum by Immunofluorescence | LOINC | TRUE | 1 | 0.939 | 93,950 |
| 3039255 | Listeria monocytogenes H1 Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.937 | 0 |
| 648568 | Histone Ab [Measurement] in Serum | LOINC | FALSE |  | 0.937 | 0 |
| 3021180 | Histone Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.936 | 2,920 |
| 3030552 | Citalopram [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.935 | 0 |
| 3020732 | Rickettsia conorii Ab [Presence] in Serum | LOINC | TRUE |  | 0.934 | 0 |
| 3030590 | Histone IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.934 | 0 |
| 3006521 | Rickettsia conorii Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.932 | 0 |
| 3019494 | Rickettsia typhi Ab [Titer] in Serum by Immunofluorescence | LOINC | TRUE | 1 | 0.931 | 0 |
| 3034208 | Histone IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.931 | 3,310 |
| 3018302 | Rickettsia conorii IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.931 | 0 |
| 3019508 | Histamine [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.930 | 13,920 |
| 3038680 | Listeria monocytogenes O1 Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.930 | 0 |
| 648325 | Rickettsia conorii Ab [Measurement] in Serum | LOINC | FALSE |  | 0.930 | 0 |
| 3022088 | Rickettsia typhi Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.928 | 0 |
| 645413 | Rickettsia typhi Ab [Measurement] in Serum | LOINC | FALSE |  | 0.925 | 0 |
| 3012052 | Histone H2a+H2b Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.924 | 10,710 |
| 3022677 | Rickettsia typhus group Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.924 | 0 |
| 3028439 | Rickettsia typhi Ab [Presence] in Serum | LOINC | TRUE |  | 0.924 | 0 |
| 3042152 | Listeria monocytogenes O4b Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.921 | 0 |
| 3033833 | Rickettsia conorii IgM Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.920 | 0 |
| 3002257 | Rickettsia conorii IgG Ab [Titer] in Serum by Immunofluorescence | LOINC | TRUE | 1 | 0.918 | 0 |
| 3015804 | Rickettsia typhi IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.918 | 0 |
| 646093 | Mitochondria Ab [Measurement] in Serum | LOINC | FALSE |  | 0.914 | 0 |
| 3034740 | Histone H2a+H2b Ab [Presence] in Serum | LOINC | TRUE |  | 0.912 | 0 |
| 3011617 | Mitochondria Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.911 | 11,440 |
| 3016105 | Rickettsia typhi IgM Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.908 | 0 |
| 648413 | Listeria monocytogenes Ab [Measurement] in Serum | LOINC | FALSE |  | 0.908 | 0 |
| 3019281 | Histamine [Mass/volume] in Blood | LOINC | TRUE | ug/L | 0.908 | 8,590 |
| 3014277 | Listeria monocytogenes Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.906 | 0 |
| 3018517 | Mitochondria Ab [Presence] in Serum | LOINC | TRUE |  | 0.905 | 190,160 |
| 40771484 | Listeria monocytogenes IgG Ab [Titer] in Serum by Agglutination | LOINC | TRUE | 1 | 0.903 | 0 |
| 40763350 | Citalopram [Moles/volume] in Specimen | LOINC | TRUE | nmol/L | 0.902 | 0 |
| 647025 | Thiocyanate [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.901 | 0 |
| 40763389 | Thiocyanate [Moles/volume] in Specimen | LOINC | TRUE | mmol/L | 0.894 | 0 |
| 3003525 | Listeria monocytogenes Ab [Titer] in Serum by Complement fixation | LOINC | TRUE | 1 | 0.894 | 18,610 |
| 3011742 | Histone IgG Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.893 | 24,460 |
| 3031798 | Histone IgG Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.892 | 0 |
| 3039425 | Mitochondria M2 Ab [Titer] in Serum by Immunofluorescence | LOINC | TRUE | 1 | 0.886 | 0 |
| 40766010 | Mitochondria Ab [Titer] in Body fluid by Immunofluorescence | LOINC | TRUE | 1 | 0.884 | 0 |
| 3037889 | Nuclear Ab.histone reactive [Presence] in Serum | LOINC | TRUE |  | 0.883 | 0 |
| 40766017 | Mitochondria M5 Ab [Titer] in Serum by Immunofluorescence | LOINC | TRUE | 1 | 0.879 | 0 |
| 3000908 | Mitochondria Ab [Units/volume] in Serum by Immunofluorescence | LOINC | TRUE | 10*3.[iU]/L | 0.876 | 0 |
| 40763033 | Thiocyanate [Moles/volume] in Urine | LOINC | TRUE | mmol/L | 0.876 | 0 |
| 3037623 | Mitochondria Ab [Titer] in Cerebral spinal fluid | LOINC | TRUE | 1 | 0.876 | 0 |
| 37174462 | Thiocyanate molar concentration in serum | SNOMED | TRUE |  | 0.876 | 0 |
| 3036255 | Didesmethylcitalopram [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.875 | 0 |
| 3002407 | Thiocyanate [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.872 | 0 |
| 40762946 | Citalopram [Moles/volume] in Urine | LOINC | TRUE | nmol/L | 0.871 | 0 |
| 3045759 | Histamine [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.867 | 0 |
| 649281 | Histone IgG Ab [Measurement] in Serum | LOINC | FALSE |  | 0.865 | 0 |
| 3044052 | Escitalopram [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.861 | 0 |
| 3000923 | Thiocyanate [Mass/volume] in Blood | LOINC | TRUE | mg/L | 0.861 | 0 |
| 3004945 | Histone H2a+H2b Ab [Units/volume] in Serum by Immunofluorescence | LOINC | TRUE | 10*3.[arb'U]/L | 0.854 | 1,340 |
| 3013676 | Sertraline [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.850 | 0 |
| 3020043 | Norcitalopram [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.846 | 0 |
| 40762947 | Citalopram [Moles/volume] in Gastric fluid | LOINC | TRUE | nmol/L | 0.842 | 0 |
| 44786752 | Didesmethylcitalopram [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.832 | 0 |
| 3001371 | Thiocyanate [Mass/volume] in Urine | LOINC | TRUE | mg/L | 0.831 | 0 |
| 3052273 | Histamine [Moles/volume] in Blood | LOINC | TRUE | nmol/L | 0.830 | 1,090 |
| 647646 | Histamine [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.829 | 0 |
| 40763034 | Thiocyanate [Moles/volume] in Gastric fluid | LOINC | TRUE | mmol/L | 0.825 | 0 |
| 3004573 | Histamine [Mass/volume] in Urine | LOINC | TRUE | ug/L | 0.815 | 1,040 |
| 3024025 | Serotonin [Mass/volume] in Plasma | LOINC | TRUE | ug/L | 0.774 | 7,510 |
| 3023623 | Histidine [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.765 | 0 |
| 3043395 | Histamine [Moles/volume] in Urine | LOINC | TRUE | nmol/L | 0.751 | 0 |
| 3008625 | EPINEPHrine [Mass/volume] in Plasma | LOINC | TRUE | ng/L | 0.744 | 36,510 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2046 | p-histam |  |  | 42 | 28 | 100% | name | 100 |  |  | N[42] | P -Histamiini | Plasma |  | Histamine [Mass/volume] in Plasma |
| 2047 | s-histab | u/ml | u/ml | 39 | 33 | 4% | name+unit | 38.46 |  |  |  | S -Histoni, vasta-aineet | Serum |  | Histone Ab [Units/volume] in Serum |
| 2048 | s-histab |  |  | 1023 | 943 | 96% | name | 100 |  |  | N[43];A[18] | S -Histoni, vasta-aineet | Serum |  | Histone Ab [Presence] in Serum |
| 2049 | s-listab |  |  | 128 | 94 | 100% | name | 100 |  |  |  | S -Listeria, vasta-aineet | Serum |  | Listeria monocytogenes Ab [Titer] in Serum |
| 2050 | s-mito-ab | titre | titre | 8 | 8 | 2% | name+unit | 0 |  |  | A[8] |  | Serum | Antibodies | Mitochondria Ab [Titer] in Serum |
| 2051 | s-mito-ab |  |  | 385 | 355 | 98% | name | 100 |  | AF[0,40] AM[0,41.67] | A[12] |  | Serum | Antibodies | Mitochondria Ab [Titer] in Serum |
| 2052 | s-mitoab | titre | titre | 619 | 431 | 4% | name+unit+values | 4.36 | [50, 160, 200, 200, 320, 640, 1280, 1280, 2560] | AF[0,44.36] AM[0,43.79] | N[26];A[380];H[141] | S -Mitokondria, vasta-aineet | Serum |  | Mitochondria Ab [Titer] in Serum |
| 2053 | s-mitoab |  |  | 16569 | 13337 | 96% | name+values | 99.51 | [160, 160, 320, 640, 1280, 1280, 1280, 2560, 2560] | AF[0,45.83] AM[0,46.38] MF[0,49.23] MM[0,48.81] | N[4487];A[93];H[24] | S -Mitokondria, vasta-aineet | Serum |  | Mitochondria Ab [Titer] in Serum |
| 2054 | s-ricoab | titre | titre | 7 | 7 | 7% | name+unit | 14.29 |  |  |  | S -Rickettsia conorii, vasta-aineet | Serum |  | Rickettsia conorii Ab [Titer] in Serum |
| 2055 | s-ricoab |  |  | 94 | 88 | 93% | name | 100 |  |  | N[20] | S -Rickettsia conorii, vasta-aineet | Serum |  | Rickettsia conorii Ab [Titer] in Serum |
| 2056 | s-rityab | titre | titre | 7 | 7 | 7% | name+unit | 100 |  |  |  | S -Rickettsia typhi, vasta-aineet | Serum |  | Rickettsia typhi Ab [Titer] in Serum |
| 2057 | s-rityab |  |  | 94 | 87 | 93% | name | 100 |  |  | N[19] | S -Rickettsia typhi, vasta-aineet | Serum |  | Rickettsia typhi Ab [Titer] in Serum |
| 2058 | s-sital | nmol/l | nmol/l | 117 | 94 | 68% | name+unit+values | 0 | [34, 54, 68, 78, 103, 131, 169, 225, 370] |  | N[17];A[11] | S -Sitalopraami | Serum |  | Citalopram [Moles/volume] in Serum or Plasma |
| 2059 | s-sital |  |  | 54 | 39 | 32% | name | 72.22 |  |  |  | S -Sitalopraami | Serum |  | Citalopram [Moles/volume] in Serum or Plasma |
| 2060 | s-tiosyan | umol/l | umol/l | 36 | 25 | 100% | name+unit | 0 |  |  | A[9] | S -Tiosyanaatti | Serum |  | Thiocyanate [Moles/volume] in Serum or Plasma |

