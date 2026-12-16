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
Here is group 50.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 21491868 | Cryoglobulin [Mass/volume] in Serum | LOINC | TRUE | g/L | 1.000 | 10,370 |
| 3021322 | Cryoglobulin [Presence] in Serum | LOINC | TRUE |  | 1.000 | 96,950 |
| 3030366 | Cystatin C [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 1.000 | 680,530 |
| 3023323 | Follitropin [Units/volume] in Serum or Plasma | LOINC | TRUE | [iU]/L | 1.000 | 2,568,390 |
| 3016724 | Homocysteine [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 1.000 | 1,050,440 |
| 3019420 | Tryptase [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 1.000 | 267,340 |
| 3027653 | Mycophenolate [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 1.000 | 102,300 |
| 3009201 | Thyrotropin [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*-3.[iU]/L | 1.000 | 78,070,970 |
| 3025035 | Cryoglobulin [Mass/volume] in Serum or Plasma | LOINC | TRUE |  | 0.976 | 0 |
| 3024193 | Cryoglobulin [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.974 | 0 |
| 3045209 | Lutropin/Follitropin [Ratio] in Serum or Plasma | LOINC | TRUE |  | 0.967 | 0 |
| 3028490 | Cryoglobulin [Mass/volume] in Blood | LOINC | TRUE |  | 0.965 | 0 |
| 40758969 | Cryoglobulin.IgG [Presence] in Serum | LOINC | TRUE |  | 0.961 | 0 |
| 42529215 | Follitropin [Units/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | [iU]/L | 0.953 | 58,900 |
| 3042829 | Cryoglobulin.IgG [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.950 | 1,200 |
| 40763593 | Tryptase.beta [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.945 | 0 |
| 40758927 | Mycophenolate [Mass/volume] in Serum or Plasma by LC/MS/MS | LOINC | TRUE | mg/L | 0.942 | 7,560 |
| 3037884 | Follitropin/Lutropin [Molar ratio] in Serum or Plasma | LOINC | TRUE |  | 0.939 | 0 |
| 21492876 | Cryoglobulin.IgM [Presence] in Serum | LOINC | TRUE |  | 0.939 | 0 |
| 3016728 | Homocystine [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.939 | 37,650 |
| 3023103 | Potassium [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.937 | 421,865,550 |
| 3042084 | Tryptase [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.933 | 0 |
| 3023399 | Thyrotropin [Units/volume] in Blood | LOINC | TRUE | 10*-3.[iU]/L | 0.933 | 103,253,800 |
| 42868685 | Mycophenolate [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.930 | 0 |
| 43055501 | Mycophenolate [Mass/volume] in Serum or Plasma --trough | LOINC | TRUE | mg/L | 0.929 | 0 |
| 3045710 | Cryoglobulin.IgM [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.928 | 1,170 |
| 37208995 | Cryoglobulin presence in serum | SNOMED | TRUE |  | 0.927 | 0 |
| 3005456 | Potassium [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 0.927 | 7,525,580 |
| 21492875 | Cryoglobulin.IgA [Presence] in Serum | LOINC | TRUE |  | 0.926 | 0 |
| 3027502 | Tryptase [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.922 | 0 |
| 3037585 | Homocysteine [Mass/volume] in Serum or Plasma | LOINC | TRUE |  | 0.921 | 101,550 |
| 3004198 | Follitropin [Units/volume] in Serum or Plasma --baseline | LOINC | TRUE | [iU]/L | 0.917 | 33,880 |
| 42869914 | Cryoglobulin [Presence] in Serum by Hypotonic dilution | LOINC | TRUE |  | 0.912 | 0 |
| 46235078 | Potassium [Moles/volume] in Serum, Plasma or Blood | LOINC | TRUE | mmol/L | 0.911 | 3,040,140 |
| 647169 | Follitropin [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.911 | 0 |
| 3013870 | Mycophenolate glucuronide [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.911 | 27,280 |
| 3045685 | Cryoglobulin.IgA [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.911 | 1,170 |
| 3006361 | Follitropin [Units/volume] in Serum or Plasma by 2nd IRP | LOINC | TRUE | [iU]/L | 0.909 | 106,020 |
| 37173526 | Cryoglobulin mass concentration in serum | SNOMED | TRUE |  | 0.904 | 0 |
| 43055127 | Homocyst(e)ine [Moles/volume] in Serum or Plasma --fasting | LOINC | TRUE | umol/L | 0.902 | 0 |
| 43533705 | Mycophenolate [Mass/volume] in Serum or Plasma --peak | LOINC | TRUE | mg/L | 0.902 | 0 |
| 3042655 | Tryptase [Mass/volume] in Body fluid | LOINC | TRUE | ug/L | 0.900 | 0 |
| 3045127 | Homocystine Free [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.899 | 0 |
| 3016735 | Thyrotropin Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.898 | 2,990 |
| 3031028 | Follitropin [Units/volume] in Serum or Plasma --1st specimen | LOINC | TRUE | [iU]/L | 0.896 | 0 |
| 21493666 | Mycophenolate acyl-glucuronide [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.893 | 4,260 |
| 3027700 | Thyrotropin [Units/volume] in Serum or Plasma --baseline | LOINC | TRUE | 10*-3.[iU]/L | 0.893 | 0 |
| 3044002 | Follitropin and Lutropin panel [Units/volume] - Serum or Plasma | LOINC | TRUE |  | 0.892 | 1,700 |
| 3029896 | Follitropin [Units/volume] in Serum or Plasma --5th specimen | LOINC | TRUE | [iU]/L | 0.892 | 0 |
| 40758968 | Cryoglobulin.IgG.monoclonal [Presence] in Serum | LOINC | TRUE |  | 0.890 | 0 |
| 37208814 | Mycophenolate mass concentration in serum | SNOMED | TRUE |  | 0.888 | 0 |
| 648623 | Mycophenolate [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.888 | 0 |
| 40758970 | Cryoglobulin.IgM.monoclonal [Presence] in Serum | LOINC | TRUE |  | 0.887 | 0 |
| 3051083 | Cystatin C [Mass/volume] in Urine | LOINC | TRUE | mg/L | 0.886 | 1,190 |
| 3036328 | Cryoglobulin.IgG [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.886 | 0 |
| 3045688 | Homocysteine cysteine disulfide [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.885 | 1,680 |
| 646532 | Cryoglobulin [Measurement] in Serum | LOINC | FALSE |  | 0.885 | 0 |
| 3036188 | Follitropin.beta subunit [Mass/volume] in Serum or Plasma | LOINC | TRUE |  | 0.885 | 104,110 |
| 40758998 | Homocysteine [Moles/volume] in Body fluid | LOINC | TRUE | umol/L | 0.885 | 8,990 |
| 647250 | Thyrotropin [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.884 | 0 |
| 3030705 | Follitropin [Units/volume] in Serum or Plasma --3rd specimen | LOINC | TRUE | [iU]/L | 0.884 | 0 |
| 3019025 | Thyrotropin.long acting [Units/volume] in Serum or Plasma | LOINC | TRUE | mol/L | 0.884 | 0 |
| 646602 | Tryptase [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.883 | 0 |
| 3041354 | Potassium [Moles/volume] in Venous blood | LOINC | TRUE | mmol/L | 0.881 | 4,832,210 |
| 3043409 | Potassium [Moles/volume] in Arterial blood | LOINC | TRUE | mmol/L | 0.879 | 4,817,960 |
| 3031086 | Tryptase.mature [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.878 | 0 |
| 3006031 | Cryoglobulin [Presence] in Serum by 4 hour cold incubation | LOINC | TRUE |  | 0.878 | 0 |
| 37208813 | Mycophenolate mass concentration in plasma | SNOMED | TRUE |  | 0.873 | 0 |
| 3029985 | Thyrotropin [Units/volume] in Serum or Plasma --1st specimen | LOINC | TRUE | 10*-3.[iU]/L | 0.872 | 0 |
| 3017622 | Homocysteine [Moles/volume] in Urine | LOINC | TRUE | umol/L | 0.872 | 1,160 |
| 46235718 | Delta aPTT [Time] in Platelet poor plasma by Coagulation assay | LOINC | TRUE | s | 0.871 | 0 |
| 3041192 | Cryoglobulin.IgG [Mass/volume] in Serum by Cold incubation | LOINC | TRUE | g/L | 0.869 | 0 |
| 3030198 | Thyrotropin [Units/volume] in Serum or Plasma --5th specimen | LOINC | TRUE | 10*-3.[iU]/L | 0.869 | 0 |
| 647726 | Homocysteine [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.867 | 0 |
| 3021066 | Homocystine [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[arb'U]/L | 0.867 | 18,380 |
| 3047203 | Thyrotropin [Units/volume] in Serum or Plasma --1 hour post dose TRH | LOINC | TRUE | 10*-3.[iU]/L | 0.866 | 0 |
| 3030538 | Thyrotropin [Units/volume] in Serum or Plasma --4th specimen | LOINC | TRUE | 10*-3.[iU]/L | 0.866 | 0 |
| 3040893 | Potassium [Moles/volume] in Capillary blood | LOINC | TRUE | mmol/L | 0.864 | 544,310 |
| 3037666 | Prothrombin time (PT) in Platelet poor plasma by Coagulation 1:1 saline | LOINC | TRUE | s | 0.862 | 3,020 |
| 3036243 | Potassium [Moles/volume] in Body fluid | LOINC | TRUE | mmol/L | 0.859 | 9,793,470 |
| 3009214 | Lutropin [Units/volume] in Serum or Plasma | LOINC | TRUE | [iU]/L | 0.857 | 2,042,340 |
| 37208599 | Cystatin C mass concentration in plasma | SNOMED | TRUE |  | 0.857 | 0 |
| 3012965 | Cystine [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.853 | 1,120 |
| 37208600 | Cystatin C mass concentration in serum | SNOMED | TRUE |  | 0.850 | 0 |
| 647582 | Lutropin [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.850 | 0 |
| 37168939 | Homocysteine molar concentration in plasma | SNOMED | TRUE |  | 0.849 | 0 |
| 3006587 | Lutropin.beta subunit [Mass/volume] in Serum or Plasma | LOINC | TRUE |  | 0.848 | 0 |
| 3010582 | Lutropin [Mass/volume] in Serum or Plasma --baseline | LOINC | TRUE |  | 0.847 | 0 |
| 3035969 | Recalcification time in Platelet poor plasma by Coagulation assay | LOINC | TRUE | s | 0.845 | 1,840 |
| 3018677 | aPTT in Platelet poor plasma by Coagulation assay | LOINC | TRUE | s | 0.843 | 30,113,660 |
| 3016723 | Creatinine [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.843 | 409,586,930 |
| 3021715 | Lutropin [Mass/volume] in Serum or Plasma --pre dose gonadotropin releasing hormone | LOINC | TRUE |  | 0.842 | 0 |
| 3023055 | Clot Lysis [Time] in Platelet poor plasma by Coagulation assay | LOINC | TRUE | min | 0.842 | 25,530 |
| 3013098 | Potassium [Moles/volume] in Specimen | LOINC | TRUE | mmol/L | 0.841 | 33,200 |
| 3033891 | Prothrombin time (PT) in Control Platelet poor plasma by Coagulation assay | LOINC | TRUE | s | 0.841 | 795,060 |
| 3036078 | Lutropin [Moles/volume] in Serum or Plasma | LOINC | TRUE |  | 0.841 | 150,640 |
| 3026837 | Homocystine [Moles/volume] in Specimen | LOINC | TRUE | umol/L | 0.840 | 0 |
| 40757511 | Cystatin C [Mass/volume] in 24 hour Urine | LOINC | TRUE | mg/L | 0.837 | 0 |
| 3013823 | Potassium [Moles/volume] in Red Blood Cells | LOINC | TRUE | mmol/L | 0.832 | 2,130 |
| 3007071 | Lutropin [Mass/volume] in Serum or Plasma --1 hour post dose gonadotropin releasing hormone | LOINC | TRUE |  | 0.831 | 0 |
| 3016038 | Potassium [Moles/volume] in Urine | LOINC | TRUE | mmol/L | 0.831 | 589,080 |
| 3001133 | Recalcification time in Control Platelet poor plasma by Coagulation assay | LOINC | TRUE | s | 0.830 | 0 |
| 3026603 | Cystine+Cysteine [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.830 | 0 |
| 3043725 | Clot Lysis [Time] in Control Platelet poor plasma by Coagulation assay | LOINC | TRUE | h | 0.826 | 0 |
| 3045783 | Sodium and Potassium panel [Moles/volume] - Serum or Plasma | LOINC | TRUE |  | 0.826 | 0 |
| 3005080 | Thrombin time in Control Platelet poor plasma by Coagulation assay | LOINC | TRUE | s | 0.826 | 1,570 |
| 3030073 | Trypsin [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.821 | 3,520 |
| 3027408 | Cryofibrinogen [Mass/volume] in Blood | LOINC | TRUE |  | 0.813 | 2,690 |
| 3005335 | Cystine [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.812 | 30,050 |
| 3038102 | aPTT in Control Platelet poor plasma by Coagulation assay | LOINC | TRUE | s | 0.811 | 702,620 |
| 3020900 | Cysteine [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.809 | 0 |
| 37172644 | Tryptase enzyme activity in serum | SNOMED | TRUE |  | 0.799 | 0 |
| 3023763 | Trypsinogen [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.796 | 0 |
| 3016708 | Kallikrein [Enzymatic activity/volume] in Plasma | LOINC | TRUE | U/L | 0.781 | 0 |
| 1616983 | Plasma cell proliferation analysis in Bone marrow by FISH | LOINC | TRUE |  | 0.780 | 0 |
| 44786996 | Sodium and Potassium panel [Moles/volume] - Blood | LOINC | TRUE |  | 0.780 | 0 |
| 3014369 | Cryoprecipitate given [Volume] | LOINC | TRUE | mL | 0.777 | 3,400 |
| 21493621 | Subtelomere analysis in Bone marrow by FISH | LOINC | TRUE |  | 0.776 | 0 |
| 3964908 | in Blood or Tissue by FISH | LOINC | TRUE |  | 0.775 | 0 |
| 3012264 | Transfuse cryoprecipitate [Volume] | LOINC | TRUE | mL | 0.773 | 0 |
| 40758954 | Cathepsin L [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.770 | 0 |
| 40758955 | Cathepsin S [Mass/volume] in Serum or Plasma | LOINC | TRUE | g/L | 0.767 | 0 |
| 3017239 | Kallikrein Tissue type [Units/volume] in Plasma | LOINC | TRUE | 10*3.[arb'U]/L | 0.759 | 0 |
| 3002776 | Chymotrypsin [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.756 | 0 |
| 40758953 | Cathepsin K [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 0.753 | 0 |
| 40758360 | Electrolytes panel - Blood | LOINC | TRUE |  | 0.753 | 0 |
| 42528767 | Chromosome painting analysis in Blood or Tissue by FISH | LOINC | TRUE |  | 0.750 | 0 |
| 3004923 | Protein C [Mass/volume] in Plasma | LOINC | TRUE |  | 0.743 | 58,160 |
| 40765156 | Galectin 3 [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.742 | 3,530 |
| 3029715 | Chromosome analysis.interphase [Interpretation] in Bone marrow by FISH Narrative | LOINC | TRUE |  | 0.740 | 9,850 |
| 3022756 | Ceruloplasmin [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.737 | 426,670 |
| 42868562 | Interleukin 3 [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.736 | 0 |
| 3005719 | IgG [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.735 | 2,866,830 |
| 1259666 | TCL-1A gene rearrangements in Bone marrow by FISH | LOINC | TRUE |  | 0.724 | 0 |
| 36660048 | Chromosome region 14q32 rearrangements in Bone marrow by FISH | LOINC | TRUE |  | 0.719 | 0 |
| 3000288 | Sodium/Potassium [Molar ratio] in Serum or Plasma | LOINC | TRUE |  | 0.717 | 0 |
| 3965213 | Electrolytes panel - Venous blood | LOINC | TRUE |  | 0.717 | 0 |
| 1259729 | D13S319 deletion in Bone marrow by FISH | LOINC | TRUE |  | 0.716 | 0 |
| 21494131 | Chromosome region 13q14 deletion in Bone marrow by FISH | LOINC | TRUE |  | 0.711 | 0 |
| 3965372 | Myeloid sarcoma analysis in Blood or Tissue by FISH | LOINC | TRUE |  | 0.709 | 0 |
| 3966274 | FUS gene rearrangements in Blood or Tissue by FISH | LOINC | TRUE |  | 0.705 | 0 |
| 1260094 | TRCA+TCRD gene rearrangements in Bone marrow by FISH | LOINC | TRUE |  | 0.698 | 0 |
| 40765086 | Chromosome analysis.interphase panel - Blood by FISH | LOINC | TRUE |  | 0.696 | 0 |
| 3030728 | Chromosome analysis.interphase [Interpretation] in Blood by FISH Narrative | LOINC | TRUE |  | 0.695 | 1,440 |
| 36659643 | Aldosterone and sodium panel - 24 hour Urine | LOINC | TRUE |  | 0.693 | 0 |
| 1260080 | Fibroblast growth factor 23 [Presence] in Tissue by FISH | LOINC | TRUE |  | 0.692 | 0 |
| 3966320 | B-cell lymphoma chromosome analysis in Tissue by FISH | LOINC | TRUE |  | 0.692 | 0 |
| 3027995 | Electrolytes 1998 panel - Serum or Plasma | LOINC | TRUE |  | 0.691 | 23,910 |
| 21491705 | Aldosterone and renin concentration panel - Plasma | LOINC | TRUE |  | 0.689 | 0 |
| 40765085 | Chromosome analysis.metaphase panel - Blood by FISH | LOINC | TRUE |  | 0.687 | 0 |
| 40762358 | Karyotype [Identifier] in Blood or Tissue by FISH Narrative | LOINC | TRUE |  | 0.687 | 0 |
| 646557 | Potassium [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.680 | 0 |
| 1988420 | Gas and electrolytes panel - Arterial blood | LOINC | TRUE |  | 0.679 | 0 |
| 40760911 | Chromosome analysis.interphase [Interpretation] in Blood or Marrow by FISH Narrative | LOINC | TRUE |  | 0.677 | 4,080 |
| 37019889 | MET gene copy number/nucleus in Blood or Tissue by FISH | LOINC | TRUE | 1 | 0.676 | 0 |
| 46257497 | In situ hybridization (eg, FISH), per specimen; each multiplex probe stain procedure | CPT4 | TRUE |  | 0.649 | 27,410 |
| 36031977 | TFE3 gene rearrangements in Tissue by FISH | LOINC | TRUE |  | 0.646 | 0 |
| 3965730 | MYC gene amplification in Tissue by FISH | LOINC | TRUE |  | 0.641 | 0 |
| 1469886 | 1p and 19q chromosome deletion in Tissue by FISH | LOINC | TRUE |  | 0.639 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1335 | b-kllfish |  |  | 245 | 196 | 100% | name | 100 |  |  | N[84] |  | Blood |  | Fluorescence in situ hybridization (FISH) study in Blood |
| 1336 | bm-fish |  |  | 986 | 736 | 95% | name | 100 |  |  | N[241] |  | Bone marrow |  | Fluorescence in situ hybridization (FISH) study in Bone marrow |
| 1337 | fp-hcyst | umol/l | umol/l | 105 | 101 | 83% | name+unit+values | 0 | [6.3, 7.2, 8.4, 9.6, 10, 11, 12, 14, 20] | AF[5,15] AM[5,15] | N[10];A[20] |  | Fasting plasma |  | Homocysteine [Moles/volume] in Plasma |
| 1338 | fp-hcyst |  |  | 22 | 22 | 17% | name | 13.64 |  | AM[5,15] |  |  | Fasting plasma |  | Homocysteine [Moles/volume] in Plasma |
| 1339 | p-fsh | u/l | u/l | 10687 | 7906 | 98% | name+unit+values | 0 | [3.4, 4.8, 5.9, 7.1, 9.1, 14.3, 28.7, 50, 73] | AF[26,135] AM[1.5,12.4] | N[912];A[878] | P -Follikkelia stimuloiva hormoni | Plasma |  | Follitropin [Units/volume] in Serum or Plasma |
| 1340 | p-fsh |  |  | 194 | 179 | 2% | name | 100 |  |  | N[6];A[37] | P -Follikkelia stimuloiva hormoni | Plasma |  | Follitropin [Units/volume] in Serum or Plasma |
| 1341 | p-fsl | s | s | 1808 | 1477 | 95% | name+unit+values | 0 | [24, 25, 26, 26, 27, 28, 29, 31, 34] |  | N[9] |  | Plasma |  | Coagulation time [Time] in Platelet poor plasma by Coagulation assay |
| 1342 | p-hcyst | umol/l | umol/l | 4597 | 3282 | 96% | name+unit+values | 0.02 | [6.6, 7.8, 8.9, 10, 11, 12, 14, 17, 22] | AF[1.6,14.64] AM[1.08,14.98] MF[0,15] MM[0,15] | N[1575];A[675];L[11];H[634] | P -Homokysteiini | Plasma |  | Homocysteine [Moles/volume] in Plasma |
| 1343 | p-hcyst |  |  | 202 | 185 | 4% | name+values | 32.18 | [7, 8, 9.7, 11.7, 14, 16, 18, 19.8, 26] |  | N[17];A[52];H[22] | P -Homokysteiini | Plasma |  | Homocysteine [Moles/volume] in Plasma |
| 1344 | p-k+na |  |  | 69170 | 16951 | 100% | name | 100 |  |  |  |  | Plasma |  | Potassium and Sodium panel - Plasma |
| 1345 | p-k-vt | mmol/l | mmol/l | 2213 | 1106 | 60% | name+unit+values | 0.05 | [3.4, 3.6, 3.8, 3.9, 4, 4, 4.2, 4.3, 4.5] | AF[3.5,4.8] AM[3.5,4.8] | N[157];A[256] |  | Plasma |  | Potassium [Moles/volume] in Plasma |
| 1346 | p-k-vt |  |  | 12 | 12 | 0% | name | 100 |  |  |  |  | Plasma |  | Potassium [Moles/volume] in Plasma |
| 1347 | p-kysc | mg/l | mg/l | 61163 | 13671 | 100% | name+unit+values | 0.03 | [0.85, 0.97, 1.09, 1.23, 1.41, 1.63, 1.92, 2.33, 3.11] | AF[0.02,1.17] AM[0.02,1.2] MF[0,1.04] MM[0,1.04] | N[6631];A[21864];H[20279] | P -Kystatiini C | Plasma |  | Cystatin C [Mass/volume] in Serum or Plasma |
| 1348 | p-kysc |  |  | 233 | 201 | 0% | name | 100 |  | AF[0,1.28] AM[0,1.36] MF[0,1.26] MM[0,1.11] | N[8];A[10];L[6] | P -Kystatiini C | Plasma |  | Cystatin C [Mass/volume] in Serum or Plasma |
| 1349 | p-lh/fsh |  |  | 906 | 761 | 100% | name+values | 0.55 | [0.5, 0.7, 0.9, 1, 1.2, 1.4, 1.7, 2.1, 2.8] |  | N[51] |  | Plasma |  | Lutropin/Follitropin [Mass Ratio] in Serum or Plasma |
| 1350 | p-mypa | mg/l | mg/l | 1749 | 385 | 88% | name+unit+values | 0.06 | [0.63, 1, 1.34, 1.71, 2.14, 2.67, 3.41, 4.42, 6.29] |  | N[402];A[12] | P -Mykofenolihappo | Plasma |  | Mycophenolate [Mass/volume] in Serum or Plasma |
| 1351 | p-mypa |  |  | 247 | 136 | 12% | name | 76.52 |  |  | N[26] | P -Mykofenolihappo | Plasma |  | Mycophenolate [Mass/volume] in Serum or Plasma |
| 1352 | p-tsh | miu/l | miu/l | 32583 | 9284 | 2% | name+unit+values | 0 | [0.71, 1.13, 1.46, 1.75, 2.07, 2.43, 2.87, 3.47, 4.56] | AF[0.3,4.2] AM[0.3,4.2] MM[0.5,3.94] | N[15259];A[5448] | P -Tyreotropiini | Plasma |  | Thyrotropin [Units/volume] in Serum or Plasma |
| 1353 | p-tsh | mlu/l | miu/l | 4706 | 1285 | 0% | name+unit+values | 0 | [0.58, 1.02, 1.39, 1.7, 2.08, 2.5, 3, 3.67, 4.91] | AF[0.33,4.4] | N[3762];A[944] | P -Tyreotropiini | Plasma |  | Thyrotropin [Units/volume] in Serum or Plasma |
| 1354 | p-tsh | mu/l | mu/l | 1802992 | 354755 | 95% | name+unit+values | 0.06 | [0.52, 0.92, 1.21, 1.5, 1.8, 2.11, 2.53, 3.11, 4.23] | AF[0.4,4.47] AM[0.4,4.59] MF[0.45,4.46] MM[0.45,4.64] | N[438341];A[199756];L[53017];LL[24];H[58583];HH[85] | P -Tyreotropiini | Plasma |  | Thyrotropin [Units/volume] in Serum or Plasma |
| 1355 | p-tsh |  |  | 59520 | 29725 | 3% | name | 100 |  | AF[0.39,4.26] AM[0.4,4.43] MF[0.46,4.33] MM[0.44,4.62] | N[918];A[18199];L[7341];LL[69];H[6] | P -Tyreotropiini | Plasma |  | Thyrotropin [Units/volume] in Serum or Plasma |
| 1356 | s-fsh | iu/l | iu/l | 22329 | 16326 | 57% | name+unit+values | 0 | [3.2, 4.6, 5.9, 7.3, 9.5, 15, 29.1, 49, 71.2] | AF[7.37,39.38] AM[1.03,12.06] MF[0.21,7.97] | N[5419];A[513];L[54];H[608] | S -Follikkelia stimuloiva hormoni | Serum |  | Follitropin [Units/volume] in Serum or Plasma |
| 1357 | s-fsh | u/l | u/l | 15568 | 12032 | 40% | name+unit+values | 0.57 | [3.4, 4.9, 6.1, 7.3, 9.1, 13, 25, 46.9, 72.1] | AM[1.56,12.12] | N[1796];A[261];L[43];H[107] | S -Follikkelia stimuloiva hormoni | Serum |  | Follitropin [Units/volume] in Serum or Plasma |
| 1358 | s-fsh |  |  | 1279 | 1052 | 3% | name | 100 |  | AM[1.11,12.02] | N[84];A[53];L[201] | S -Follikkelia stimuloiva hormoni | Serum |  | Follitropin [Units/volume] in Serum or Plasma |
| 1359 | s-hcyst | umol/l | umol/l | 19 | 17 | 100% | name+unit | 5.26 |  |  | N[7] | S -Homokysteiini | Serum |  | Homocysteine [Moles/volume] in Serum or Plasma |
| 1360 | s-kipa |  |  | 39615 | 24193 | 100% | name | 100 |  |  | N[600] |  | Serum |  | Kallikrein-related peptidase 3 [Mass/volume] in Serum or Plasma |
| 1361 | s-kryog | g/l | g/l | 284 | 190 | 14% | name+unit+values | 38.03 | [0.03, 0.07, 0.1, 0.14, 0.25, 0.42, 0.75, 1.1, 2.9] |  | N[49] | S -Kryoglobuliini | Serum |  | Cryoglobulin [Mass/volume] in Serum |
| 1362 | s-kryog |  |  | 1797 | 1593 | 86% | name | 100 |  |  | N[438] | S -Kryoglobuliini | Serum |  | Cryoglobulin [Presence] in Serum |
| 1363 | s-kryopre | g/l | g/l | 9 | 9 | 18% | name+unit | 0 |  |  |  | S -Kryopresipitaatin analyysi | Serum |  | Cryoprecipitate [Mass/volume] in Serum |
| 1364 | s-kryopre |  |  | 42 | 31 | 82% | name | 100 |  |  |  | S -Kryopresipitaatin analyysi | Serum |  | Cryoprecipitate [Mass/volume] in Serum |
| 1365 | s-kysc | mg/l | mg/l | 6022 | 2783 | 87% | name+unit+values | 0 | [0.81, 0.89, 0.97, 1.06, 1.17, 1.31, 1.51, 1.8, 2.32] | AF[0.63,1.16] AM[0.64,1.21] | N[734];A[2059];H[477] | S -Kystatiini C | Serum |  | Cystatin C [Mass/volume] in Serum or Plasma |
| 1366 | s-kysc |  |  | 869 | 489 | 13% | name+values | 16 | [0.94, 1.12, 1.25, 1.37, 1.55, 1.78, 1.97, 2.31, 3] | AF[0.71,1.43] AM[0.7,1.41] | A[583] | S -Kystatiini C | Serum |  | Cystatin C [Mass/volume] in Serum or Plasma |
| 1367 | s-trypt | ug/l | ug/l | 3752 | 2416 | 91% | name+unit+values | 0.08 | [2.7, 3.5, 4.2, 4.9, 5.9, 7.6, 12, 18.5, 44.4] | AF[0,13.5] AM[0,13.5] MF[,13.5] MM[,13.5] | N[675];A[718];H[328] |  | Serum |  | Tryptase [Mass/volume] in Serum or Plasma |
| 1368 | s-trypt |  |  | 369 | 327 | 9% | name+values | 18.7 | [2.9, 3.4, 4, 4.6, 5.2, 6.1, 7.2, 9.7, 16.4] | AF[0,13.5] AM[,13.5] | A[48] |  | Serum |  | Tryptase [Mass/volume] in Serum or Plasma |
| 1369 | s-tsh | miu/l | miu/l | 95437 | 51397 | 23% | name+unit+values | 0 | [0.57, 0.91, 1.16, 1.38, 1.62, 1.89, 2.23, 2.71, 3.6] | AF[0.42,3.94] AM[0.42,3.94] | N[4431];A[1328];L[6343];H[6670] | S -Tyreotropiini | Serum |  | Thyrotropin [Units/volume] in Serum or Plasma |
| 1370 | s-tsh | mu/l | mu/l | 305661 | 151981 | 75% | name+unit+values | 0 | [0.61, 0.91, 1.13, 1.39, 1.6, 1.852, 2.2, 2.66, 3.5] | AF[0.44,4.05] AM[0.44,4.07] MF[0.43,4.38] MM[0.45,4.74] | N[114633];A[13834];L[15016];LL[36];H[12739];HH[22] | S -Tyreotropiini | Serum |  | Thyrotropin [Units/volume] in Serum or Plasma |
| 1371 | s-tsh | mlu/l | mu/l | 113 | 87 | 0% | name+unit+values | 0 | [0.33, 0.69, 1, 1.2, 1.4, 1.6, 2, 2.3, 2.9] | AF[0.42,4.3] AM[0.4,4] | N[51];A[14] | S -Tyreotropiini | Serum |  | Thyrotropin [Units/volume] in Serum or Plasma |
| 1372 | s-tsh | u/l | u/l | 142 | 86 | 0% | name+unit+values | 0 | [0.46, 0.88, 1.18, 1.48, 1.7, 2, 2.2, 2.58, 3.74] |  | N[57] | S -Tyreotropiini | Serum |  | Thyrotropin [Units/volume] in Serum or Plasma |
| 1373 | s-tsh |  |  | 5350 | 3571 | 1% | name | 100 |  | AF[0.43,4.03] AM[0.43,4.06] | N[122];A[842];L[2164];LL[85] | S -Tyreotropiini | Serum |  | Thyrotropin [Units/volume] in Serum or Plasma |
| 1374 | ts-fish |  |  | 339 | 319 | 98% | name | 100 |  |  | N[60] |  | Tissue |  | Fluorescence in situ hybridization (FISH) study in Tissue |
| 1375 | us-tsh | mu/l | mu/l | 417 | 417 | 84% | name+unit+values | 0.72 | [3.6, 4.7, 5.5, 6.3, 7.09, 7.9, 9.5, 12, 17] |  | N[66] | uS-Tyreotropiini | Umbilical (blood) serum |  | Thyrotropin [Units/volume] in Serum or Plasma |
| 1376 | us-tsh |  |  | 79 | 78 | 16% | name | 36.71 |  |  |  | uS-Tyreotropiini | Umbilical (blood) serum |  | Thyrotropin [Units/volume] in Serum or Plasma |

