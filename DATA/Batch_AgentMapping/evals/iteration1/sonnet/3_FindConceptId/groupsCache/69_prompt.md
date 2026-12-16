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
Here is group 69.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3013803 | Aspergillus fumigatus IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 1.000 | 5,170 |
| 3011951 | Aspergillus fumigatus IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 510,120 |
| 40762473 | Aspergillus versicolor IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 1.000 | 0 |
| 40759303 | Aspergillus versicolor IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.986 | 0 |
| 3003145 | Aspergillus sp IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.985 | 2,990 |
| 3005411 | Squamous cell carcinoma Ag [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.977 | 62,000 |
| 40759301 | Aspergillus fumigatus IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.977 | 1,970 |
| 3019805 | Aspergillus fumigatus IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.966 | 6,010 |
| 3002102 | Aspergillus sp IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.960 | 8,020 |
| 1617600 | Aspergillus repens IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.959 | 0 |
| 3017986 | Aspergillus versicolor IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.959 | 0 |
| 40760042 | Fasciola hepatica Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.958 | 0 |
| 3013481 | Aspergillus sp IgA Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.956 | 0 |
| 3031544 | Aspergillus fumigatus IgM Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.954 | 0 |
| 646619 | Aspergillus fumigatus IgE Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.953 | 0 |
| 40766173 | Fasciola hepatica Ab [Presence] in Serum by Hemagglutination | LOINC | TRUE |  | 0.953 | 0 |
| 3018689 | Aspergillus sp IgM Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.951 | 0 |
| 36031294 | Aspergillus glaucus IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.948 | 0 |
| 3008536 | Aspergillus sp Ab [Presence] in Serum | LOINC | TRUE |  | 0.942 | 0 |
| 3004312 | Aspergillus nidulans IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.942 | 3,340 |
| 3002425 | Aspergillus fumigatus IgG4 Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.942 | 0 |
| 3027790 | Aspergillus fumigatus+Aspergillus niger IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.940 | 0 |
| 3019622 | Aspergillus fumigatus Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.939 | 1,490 |
| 3017140 | Aspergillus terreus IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.937 | 0 |
| 3042410 | Aspergillus versicolor IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.927 | 0 |
| 3047468 | Aspergillus fumigatus IgE Ab/IgE total in Serum | LOINC | TRUE | % | 0.927 | 0 |
| 3051094 | Squamous cell carcinoma Ag [Mass/volume] in Body fluid | LOINC | TRUE | ug/L | 0.925 | 0 |
| 647450 | Aspergillus fumigatus IgG Ab [Measurement] in Serum | LOINC | FALSE |  | 0.923 | 0 |
| 40765901 | Aspergillus nidulans IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.922 | 0 |
| 40765898 | Aspergillus terreus IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.922 | 0 |
| 3037948 | Fasciola hepatica Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.922 | 0 |
| 3014762 | Squamous cell carcinoma Ag [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.919 | 0 |
| 3004593 | Baker's yeast IgA Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.915 | 43,300 |
| 3036278 | Aspergillus fumigatus Ab [Presence] in Serum | LOINC | TRUE |  | 0.915 | 13,870 |
| 3009488 | Squamous cell carcinoma Ag [Units/volume] in Serum or Plasma | LOINC | TRUE | [arb'U]/L | 0.915 | 0 |
| 3042897 | Aspergillus sp IgM Ab [Presence] in Serum | LOINC | TRUE |  | 0.914 | 0 |
| 3042952 | Aspergillus sp IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.913 | 0 |
| 3008092 | Baker's yeast IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.912 | 47,520 |
| 646192 | Fasciola hepatica Ab [Measurement] in Serum | LOINC | FALSE |  | 0.909 | 0 |
| 3037245 | Aspergillus versicolor Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.909 | 0 |
| 3025610 | Aspergillus clavatus Ab [Presence] in Serum | LOINC | TRUE |  | 0.903 | 0 |
| 3045871 | Aspergillus sp IgA Ab [Presence] in Serum | LOINC | TRUE |  | 0.902 | 0 |
| 648118 | Squamous cell carcinoma Ag [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.900 | 0 |
| 3043163 | Aspergillus glaucus Ab [Presence] in Serum | LOINC | TRUE |  | 0.899 | 0 |
| 40762313 | Squamous cell carcinoma Ag [Mass/volume] in Pleural fluid | LOINC | TRUE | ug/L | 0.899 | 0 |
| 1988863 | Fasciola sp IgG Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.897 | 0 |
| 3046463 | Aspergillus versicolor Ab [Presence] in Serum | LOINC | TRUE |  | 0.892 | 0 |
| 40762008 | Aspergillus niger IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.891 | 1,300 |
| 3019410 | Aspergillus fumigatus IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.888 | 4,650 |
| 3007919 | Fasciola sp Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.887 | 0 |
| 3018268 | Fasciola hepatica Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.887 | 0 |
| 3044756 | Aspergillus fumigatus O Ab [Presence] in Serum | LOINC | TRUE |  | 0.886 | 0 |
| 3052881 | Baker's yeast IgA Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.886 | 22,490 |
| 3049738 | Baker's yeast IgG Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.884 | 33,730 |
| 3012626 | Fasciola hepatica Ab [Titer] in Serum by Immunoassay | LOINC | TRUE | 1 | 0.881 | 0 |
| 3015458 | Brewer's yeast IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.880 | 0 |
| 40760043 | Fasciola hepatica Ab [Titer] in Serum by Hemagglutination | LOINC | TRUE | 1 | 0.879 | 0 |
| 40762316 | Squamous cell carcinoma Ag [Mass/volume] in Peritoneal fluid | LOINC | TRUE | ug/L | 0.874 | 0 |
| 647743 | Baker's yeast IgG Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.871 | 0 |
| 1989016 | Fasciola sp 60kD IgG Ab [Presence] in Serum by Immunoblot | LOINC | TRUE |  | 0.870 | 0 |
| 3017722 | Streptococcus pyogenes enzyme Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.867 | 0 |
| 40759272 | Candida albicans IgA Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.866 | 0 |
| 3037035 | Baker's yeast IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.859 | 4,680 |
| 3011407 | Baker's yeast IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.858 | 63,790 |
| 3009134 | Squamous cell carcinoma Ag [Units/volume] in Pleural fluid | LOINC | TRUE | [arb'U]/L | 0.857 | 0 |
| 3037758 | Squamous cell carcinoma Ag [Moles/volume] in Pleural fluid | LOINC | TRUE | umol/L | 0.853 | 0 |
| 40759570 | Baker's yeast IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.852 | 0 |
| 40762319 | Squamous cell carcinoma Ag [Mass/volume] in Cerebral spinal fluid | LOINC | TRUE | ug/L | 0.851 | 0 |
| 646463 | Baker's yeast IgA Ab [Measurement] in Serum | LOINC | FALSE |  | 0.849 | 0 |
| 40759904 | Baker's yeast Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.848 | 0 |
| 37172344 | Saccharomyces cerevisiae IgA antibody in serum qualitative result | SNOMED | TRUE |  | 0.848 | 0 |
| 3006212 | Brewer's yeast IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.844 | 3,920 |
| 3002621 | Streptococcal DNAse B [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.836 | 20,970 |
| 3027814 | Streptococcus pyogenes enzyme Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.834 | 1,260 |
| 3049189 | Streptococcus sp exoenzyme Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.825 | 0 |
| 3045274 | Streptococcus pneumoniae IgG Ab [Mass/volume] in Serum | LOINC | TRUE | ug/L | 0.817 | 0 |
| 645564 | Streptococcus pyogenes enzyme Ab [Measurement] in Serum | LOINC | FALSE |  | 0.811 | 0 |
| 3026971 | Streptococcus pyogenes enzyme Ab [Presence] in Serum | LOINC | TRUE |  | 0.804 | 8,760 |
| 3016604 | IgE [Mass/volume] in Serum | LOINC | TRUE | ug/L | 0.802 | 334,980 |
| 3000124 | Streptococcus pneumoniae Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.800 | 0 |
| 3019418 | Deoxyribonuclease Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.799 | 5,020 |
| 3001475 | Streptococcal DNAse B [Titer] in Serum | LOINC | TRUE | 1 | 0.794 | 6,240 |
| 37170113 | Streptococcal deoxyribonuclease B organism antibody titre in serum | SNOMED | TRUE |  | 0.791 | 0 |
| 3033770 | Staphylococcus aureus IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.790 | 0 |
| 3022654 | Streptococcus pyogenes enzyme Ab [Titer] in Serum by Latex agglutination | LOINC | TRUE | 1 | 0.787 | 0 |
| 3006639 | Erythromycin IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.786 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1873 | s-asca-aba | u/ml | u/ml | 9 | 7 | 38% | name+unit | 0 |  |  | A[9] |  | Serum | IgA antibodies | Saccharomyces cerevisiae IgA Ab [Units/volume] in Serum |
| 1874 | s-asca-aba |  |  | 15 | 15 | 62% | name | 100 |  |  |  |  | Serum | IgA antibodies | Saccharomyces cerevisiae IgA Ab [Units/volume] in Serum |
| 1875 | s-asca-abg | u/ml | u/ml | 8 | 7 | 33% | name+unit | 0 |  |  |  |  | Serum | IgG antibodies | Saccharomyces cerevisiae IgG Ab [Units/volume] in Serum |
| 1876 | s-asca-abg |  |  | 16 | 16 | 67% | name | 100 |  |  |  |  | Serum | IgG antibodies | Saccharomyces cerevisiae IgG Ab [Units/volume] in Serum |
| 1877 | s-ascaaba |  |  | 6 | 6 | 100% | name | 100 |  |  |  |  | Serum |  | Saccharomyces cerevisiae IgA Ab [Units/volume] in Serum |
| 1878 | s-ascaabg |  |  | 8 | 8 | 100% | name | 100 |  |  |  |  | Serum |  | Saccharomyces cerevisiae IgG Ab [Units/volume] in Serum |
| 1879 | s-ascaba | u/ml | u/ml | 81 | 76 | 22% | name+unit+values | 0 | [8, 8.9, 11, 13, 17, 20, 26, 38, 78] |  | A[40] |  | Serum |  | Saccharomyces cerevisiae IgA Ab [Units/volume] in Serum |
| 1880 | s-ascaba |  |  | 285 | 260 | 78% | name | 96.49 |  |  | N[79];A[10] |  | Serum |  | Saccharomyces cerevisiae IgA Ab [Units/volume] in Serum |
| 1881 | s-ascabg | u/ml | u/ml | 64 | 59 | 17% | name+unit | 0 |  |  | A[30] |  | Serum |  | Saccharomyces cerevisiae IgG Ab [Units/volume] in Serum |
| 1882 | s-ascabg |  |  | 302 | 281 | 83% | name | 97.68 |  |  | N[90];A[8] |  | Serum |  | Saccharomyces cerevisiae IgG Ab [Units/volume] in Serum |
| 1883 | s-asfuabe |  |  | 82 | 79 | 93% | name+values | 26.83 | [0, 0.01, 0.01, 0.01, 0.01, 0.02, 0.02, 0.03, 0.05] |  |  |  | Serum |  | Aspergillus fumigatus IgE Ab [Mass/volume] in Serum |
| 1884 | s-asfuabg | mg/l | mg/l | 6 | 6 | 100% | name+unit | 0 |  |  |  |  | Serum |  | Aspergillus fumigatus IgG Ab [Mass/volume] in Serum |
| 1885 | s-aspeag |  |  | 1992 | 955 | 97% | name | 100 |  |  | N[414] | S -Aspergillus, antigeeni | Serum |  | Aspergillus Ag [Presence] in Serum |
| 1886 | s-aspfume | u/ml | u/ml | 2990 | 2107 | 66% | name+unit+values | 13.11 | [0, 0.01, 0.02, 0.03, 0.05, 0.16, 0.53, 1.69, 7.03] | AF[,0.35] AM[,0.35] | N[552];A[630];H[204] | S -Aspergillus fumigatus (m3), IgE-vasta-aineet | Serum |  | Aspergillus fumigatus IgE Ab [Units/volume] in Serum |
| 1887 | s-aspfume |  |  | 1514 | 1380 | 34% | name+values | 89.83 | [0, 0, 0, 0.02, 0.04, 0.18, 0.54, 1.46, 13.9] | AF[0,0.35] AM[0,0.35] | N[258];A[56];H[17] | S -Aspergillus fumigatus (m3), IgE-vasta-aineet | Serum |  | Aspergillus fumigatus IgE Ab [Units/volume] in Serum |
| 1888 | s-aspfumg | mg/l | mg/l | 745 | 580 | 89% | name+unit+values | 0 | [8, 12.7, 18.1, 24.7, 32.6, 43.2, 56.7, 78.8, 120] |  | N[151] |  | Serum |  | Aspergillus fumigatus IgG Ab [Mass/volume] in Serum |
| 1889 | s-aspfumg |  |  | 93 | 83 | 11% | name | 44.09 |  |  | N[8] |  | Serum |  | Aspergillus fumigatus IgG Ab [Mass/volume] in Serum |
| 1890 | s-aspvere | u/ml | u/ml | 106 | 106 | 52% | name+unit+values | 0 | [0, 0, 0, 0, 0.01, 0.01, 0.01, 0.01, 0.03] |  | N[9] |  | Serum |  | Aspergillus IgE Ab [Units/volume] in Serum |
| 1891 | s-asveabe |  |  | 83 | 78 | 92% | name+values | 27.71 | [0, 0, 0, 0, 0, 0.01, 0.01, 0.01, 0.02] |  |  |  | Serum |  | Aspergillus versicolor IgE Ab [Mass/volume] in Serum |
| 1892 | s-asveabg | mg/l | mg/l | 6 | 6 | 100% | name+unit | 0 |  |  |  |  | Serum |  | Aspergillus versicolor IgG Ab [Mass/volume] in Serum |
| 1893 | s-fascab |  |  | 23 | 23 | 10% | name | 30.43 |  |  |  | S -Fasciola, vasta-aineet | Serum |  | Fasciola hepatica Ab [Presence] in Serum |
| 1894 | s-scc-ag | ug/l | ug/l | 1002 | 514 | 67% | name+unit+values | 0 | [0.9, 1, 1.2, 1.4, 1.6, 2, 2.5, 3.6, 6.4] |  | N[242];A[239];H[36] | S -Squamous cell carsinoma, antigeeni | Serum | Antigen | Squamous cell carcinoma Ag [Mass/volume] in Serum |
| 1895 | s-scc-ag |  |  | 497 | 350 | 33% | name | 95.98 |  |  | N[51];A[14] | S -Squamous cell carsinoma, antigeeni | Serum | Antigen | Squamous cell carcinoma Ag [Mass/volume] in Serum |
| 1896 | s-statabg |  |  | 7 | 7 | 100% | name | 100 |  |  |  |  | Serum |  | Streptococcus pyogenes antideoxyribonuclease B Ab [Units/volume] in Serum |
| 1897 | s-stchabe |  |  | 16 | 15 | 100% | name | 100 |  |  |  |  | Serum |  | Streptococcus pyogenes IgE Ab [Mass/volume] in Serum |

