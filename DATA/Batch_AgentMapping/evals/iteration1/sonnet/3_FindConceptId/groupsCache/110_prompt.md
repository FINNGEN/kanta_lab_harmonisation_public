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
Here is group 110.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3019920 | Amitriptyline [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 1.000 | 0 |
| 3026926 | Nortriptyline [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 1.000 | 0 |
| 3023419 | Bacteria identified in Sputum by Culture | LOINC | TRUE |  | 1.000 | 992,120 |
| 3014345 | clomiPRAMINE [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 1.000 | 0 |
| 3005067 | clonazePAM [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 1.000 | 0 |
| 3000081 | cloZAPine [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 1.000 | 0 |
| 3008832 | Norclozapine [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 1.000 | 0 |
| 3026470 | Cobalt [Mass/volume] in Blood | LOINC | TRUE | ug/L | 1.000 | 7,880 |
| 3020564 | Creatinine [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 1.000 | 6,797,280 |
| 3011335 | Digoxin [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 1.000 | 2,379,080 |
| 3027456 | Digoxin [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 1.000 | 0 |
| 3003455 | Glomerular basement membrane IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 1.000 | 11,560 |
| 40758672 | Hydroxychloroquine [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 1.000 | 0 |
| 3037826 | lamoTRIgine [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 1.000 | 0 |
| 3003888 | Timothy IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 340,140 |
| 3025481 | Topiramate [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 1.000 | 27,170 |
| 46235076 | Creatinine [Moles/volume] in Serum, Plasma or Blood | LOINC | TRUE | umol/L | 0.967 | 40,030 |
| 3008751 | Glomerular basement membrane IgG Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.964 | 6,150 |
| 3032700 | Glomerular basement membrane Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.960 | 12,880 |
| 3023261 | lamoTRIgine [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.957 | 96,420 |
| 36304617 | Golimumab [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | mg/L | 0.956 | 0 |
| 645764 | Timothy IgE Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.949 | 0 |
| 3025099 | Bacteria identified in Sputum by Respiratory culture | LOINC | TRUE |  | 0.945 | 835,070 |
| 3020765 | clomiPRAMINE+Norclomipramine [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.944 | 0 |
| 3022165 | Nortrimipramine [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.943 | 0 |
| 3013965 | Amitriptyline+Nortriptyline [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.940 | 0 |
| 36306063 | Golimumab Ab [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | ug/L | 0.938 | 0 |
| 3007857 | Nortriptyline [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.935 | 63,310 |
| 3032958 | Topiramate [Mass/volume] in Serum or Plasma --trough | LOINC | TRUE | mg/L | 0.934 | 0 |
| 3013751 | cloZAPine [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.933 | 44,920 |
| 40762485 | Glomerular basement membrane Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.932 | 7,280 |
| 3017597 | Amitriptyline [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.932 | 40,440 |
| 3025848 | Cobalt [Moles/volume] in Blood | LOINC | TRUE | umol/L | 0.932 | 0 |
| 3002960 | cloZAPine+Norclozapine [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.932 | 0 |
| 3017249 | clomiPRAMINE [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.926 | 2,700 |
| 3019378 | Topiramate [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.925 | 0 |
| 3007288 | Digitoxin [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.925 | 5,150 |
| 3002170 | Hydroxychloroquine [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.924 | 15,350 |
| 649579 | Glomerular basement membrane IgG Ab [Measurement] in Serum | LOINC | FALSE |  | 0.924 | 0 |
| 3012530 | Timothy IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.924 | 4,910 |
| 3012563 | Digitoxin [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.921 | 0 |
| 3012984 | Norclozapine [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.921 | 35,440 |
| 3025233 | Bacteria identified in Sputum by Aerobe culture | LOINC | TRUE |  | 0.921 | 29,730 |
| 3005769 | clonazePAM [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.921 | 29,700 |
| 3030098 | Topiramate [Mass/volume] in Serum or Plasma --peak | LOINC | TRUE | mg/L | 0.916 | 0 |
| 42868679 | clonazePAM [Moles/volume] in Serum or Plasma by Screen method | LOINC | TRUE | nmol/L | 0.915 | 0 |
| 648081 | lamoTRIgine [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.915 | 0 |
| 40763251 | Topiramate [Mass/volume] in Blood | LOINC | TRUE | mg/L | 0.914 | 0 |
| 40763367 | lamoTRIgine [Moles/volume] in Specimen | LOINC | TRUE | umol/L | 0.914 | 0 |
| 21494220 | Topiramate free [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.914 | 0 |
| 40763352 | clomiPRAMINE [Moles/volume] in Specimen | LOINC | TRUE | nmol/L | 0.912 | 0 |
| 40763353 | cloZAPine [Moles/volume] in Specimen | LOINC | TRUE | nmol/L | 0.912 | 0 |
| 40763379 | Nortriptyline [Moles/volume] in Specimen | LOINC | TRUE | nmol/L | 0.910 | 0 |
| 40763125 | Cobalt [Mass/volume] in Red Blood Cells | LOINC | TRUE | ug/L | 0.910 | 0 |
| 3016723 | Creatinine [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.908 | 409,586,930 |
| 42529211 | Digoxin [Moles/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | nmol/L | 0.907 | 0 |
| 1260102 | Creatinine [Moles/volume] in Serum or Plasma by LC/MS/MS | LOINC | TRUE | umol/L | 0.906 | 0 |
| 40763338 | Amitriptyline [Moles/volume] in Specimen | LOINC | TRUE | nmol/L | 0.906 | 0 |
| 3030802 | Norclozapine [Moles/volume] in Urine | LOINC | TRUE | nmol/L | 0.905 | 0 |
| 42529210 | Digoxin [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | ug/L | 0.905 | 11,150 |
| 44816835 | lamoTRIgine [Mass/volume] in Serum or Plasma --trough | LOINC | TRUE | mg/L | 0.903 | 0 |
| 3012418 | Timothy IgG4 Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.903 | 0 |
| 3019815 | Chloroquine [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.902 | 0 |
| 3040173 | Glomerular basement membrane Ab [Mass/volume] in Serum | LOINC | TRUE | ng/L | 0.902 | 1,260 |
| 3037525 | Digoxin Free [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.901 | 0 |
| 3020789 | clomiPRAMINE [Moles/volume] in Urine | LOINC | TRUE | nmol/L | 0.900 | 0 |
| 40764057 | Timothy IgE Ab/IgE total in Serum | LOINC | TRUE | % | 0.899 | 0 |
| 3031021 | Cobalt [Mass/volume] in Body fluid | LOINC | TRUE | ug/L | 0.897 | 0 |
| 3005912 | Basement membrane IgG Ab [Units/volume] in Serum | LOINC | TRUE | [arb'U] | 0.897 | 1,100 |
| 3028447 | Cobalt [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.896 | 8,780 |
| 3044151 | Nortriptyline [Moles/volume] in Urine | LOINC | TRUE | umol/L | 0.894 | 0 |
| 3041735 | Creatinine [Moles/volume] in Serum or Plasma --baseline | LOINC | TRUE | umol/L | 0.894 | 0 |
| 40762887 | Creatinine [Moles/volume] in Blood | LOINC | TRUE | umol/L | 0.894 | 192,550 |
| 3017019 | Digoxin Free [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.893 | 11,620 |
| 37155455 | Copeptin molar concentration in serum | SNOMED | TRUE |  | 0.892 | 0 |
| 40770974 | Glomerular basement membrane IgG Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.891 | 0 |
| 648951 | Digoxin [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.890 | 0 |
| 3030699 | Amitriptyline [Moles/volume] in Urine | LOINC | TRUE | umol/L | 0.889 | 0 |
| 37161076 | Golimumab mass concentration in serum | SNOMED | TRUE |  | 0.889 | 0 |
| 3029389 | cloZAPine [Moles/volume] in Urine | LOINC | TRUE | nmol/L | 0.888 | 0 |
| 40762979 | lamoTRIgine [Moles/volume] in Urine | LOINC | TRUE | umol/L | 0.887 | 0 |
| 40763252 | Topiramate [Mass/volume] in Urine | LOINC | TRUE | mg/L | 0.887 | 25,980 |
| 647396 | Glomerular basement membrane Ab [Measurement] in Serum | LOINC | FALSE |  | 0.886 | 0 |
| 3029138 | lamoTRIgine [Mass/volume] in Serum or Plasma by Screen method | LOINC | TRUE | mg/L | 0.884 | 0 |
| 3006442 | Creatine [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.884 | 3,020 |
| 3026726 | Creatinine [Moles/volume] in Specimen | LOINC | TRUE | umol/L | 0.884 | 17,660 |
| 3029957 | clonazePAM [Moles/volume] in Urine | LOINC | TRUE | nmol/L | 0.884 | 0 |
| 3014626 | cloZAPine [Mass/volume] in Serum or Plasma --trough | LOINC | TRUE | ug/L | 0.883 | 1,050 |
| 44816815 | Nortriptyline [Mass/volume] in Serum or Plasma --trough | LOINC | TRUE | ug/L | 0.882 | 0 |
| 37169889 | Topiramate mass concentration in serum | SNOMED | TRUE |  | 0.882 | 0 |
| 3008225 | Digoxin [Mass/volume] in Body fluid | LOINC | TRUE | ug/L | 0.882 | 0 |
| 37208602 | Digoxin mass concentration in serum | SNOMED | TRUE |  | 0.882 | 0 |
| 37169095 | Copeptin molar concentration in plasma | SNOMED | TRUE |  | 0.881 | 0 |
| 3000310 | cloZAPine+Norclozapine [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.881 | 9,400 |
| 3017821 | Norclomipramine [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.880 | 0 |
| 1246791 | Identification of bacteria in sputum by culture | SNOMED | TRUE |  | 0.879 | 0 |
| 40761889 | Glomerular basement membrane IgG Ab [Titer] in Serum by Immunofluorescence | LOINC | TRUE | 1 | 0.879 | 0 |
| 645421 | cloZAPine [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.878 | 0 |
| 3013664 | Amitriptyline [Mass/volume] in Serum or Plasma --trough | LOINC | TRUE | ug/L | 0.878 | 0 |
| 1092049 | Bacteria identified in Bronchial specimen by Culture | LOINC | TRUE |  | 0.877 | 0 |
| 3009508 | Creatinine [Moles/volume] in Urine | LOINC | TRUE | mmol/L | 0.876 | 880,220 |
| 3024085 | Cobalt [Mass/volume] in Urine | LOINC | TRUE | ug/L | 0.876 | 2,320 |
| 3040138 | Bacteria identified in Sputum tracheal aspirate by Culture | LOINC | TRUE |  | 0.875 | 0 |
| 3006872 | clomiPRAMINE+Norclomipramine [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.874 | 10,180 |
| 1091348 | clonazePAM [Mass/volume] in Serum by LC/MS/MS | LOINC | TRUE | mg/L | 0.874 | 0 |
| 44816849 | clomiPRAMINE [Mass/volume] in Serum or Plasma --trough | LOINC | TRUE | ug/L | 0.874 | 0 |
| 3040495 | Creatinine [Moles/volume] in Serum or Plasma --pre dialysis | LOINC | TRUE | mmol/L | 0.873 | 0 |
| 3008915 | Nortrimipramine [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.873 | 0 |
| 3004739 | Amitriptyline+Nortriptyline [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.871 | 32,020 |
| 40762949 | clomiPRAMINE [Moles/volume] in Gastric fluid | LOINC | TRUE | nmol/L | 0.870 | 0 |
| 37175295 | Topiramate mass concentration in plasma | SNOMED | TRUE |  | 0.870 | 0 |
| 3044591 | Timothy recombinant (rPhl p) 12 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.870 | 0 |
| 44816877 | Hydroxychloroquine [Mass/volume] in Serum or Plasma --trough | LOINC | TRUE | ug/L | 0.869 | 0 |
| 647513 | Nortriptyline [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.868 | 0 |
| 21493135 | Timothy IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.868 | 0 |
| 3039052 | lamoTRIgine [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.867 | 1,580 |
| 646836 | clomiPRAMINE [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.867 | 0 |
| 37208601 | Digoxin mass concentration in plasma | SNOMED | TRUE |  | 0.866 | 0 |
| 3001389 | Timothy recombinant (rPhl p) 1 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.866 | 0 |
| 3020208 | cloZAPine [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.865 | 1,790 |
| 3036995 | clomiPRAMINE [Mass/volume] in Serum or Plasma by Screen method | LOINC | TRUE | mg/L | 0.865 | 0 |
| 3007438 | Timothy recombinant (rPhl p) 11 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.863 | 0 |
| 3035897 | Timothy recombinant (rPhl p) 6 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.863 | 0 |
| 44786774 | Adalimumab [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.863 | 10,020 |
| 646244 | Amitriptyline [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.862 | 0 |
| 46236032 | Amitriptyline+Nortriptyline [Moles/volume] in Specimen | LOINC | TRUE | nmol/L | 0.862 | 0 |
| 44786740 | Norolanzapine [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.861 | 0 |
| 3000448 | Bacteria # 2 identified in Sputum by Aerobe culture | LOINC | TRUE |  | 0.858 | 0 |
| 42529065 | clonazePAM [Mass/volume] in Serum or Plasma --trough | LOINC | TRUE | ug/L | 0.857 | 0 |
| 3019205 | Cobalt [Mass/volume] in Specimen | LOINC | TRUE | mg/L | 0.856 | 0 |
| 646159 | Norclozapine [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.856 | 0 |
| 40758658 | Clopenthixol [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.855 | 0 |
| 649503 | clonazePAM [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.855 | 0 |
| 645787 | Guselkumab [Mass/volume] in Serum or Plasma | LOINC | FALSE |  | 0.853 | 0 |
| 3017550 | Digoxin>12 hours post dose [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.852 | 3,690 |
| 3023764 | Bacteria identified in Specimen by Respiratory culture | LOINC | TRUE |  | 0.852 | 1,460,670 |
| 3002611 | Bacteria # 4 identified in Sputum by Aerobe culture | LOINC | TRUE |  | 0.851 | 0 |
| 3002111 | Clorazepate [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.851 | 0 |
| 3020072 | Bacteria # 6 identified in Sputum by Aerobe culture | LOINC | TRUE |  | 0.850 | 0 |
| 3036695 | clonazePAM [Mass/volume] in Serum or Plasma by Screen method | LOINC | TRUE | mg/L | 0.848 | 0 |
| 3042299 | inFLIXimab [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.847 | 14,130 |
| 40762980 | lamoTRIgine [Moles/volume] in Gastric fluid | LOINC | TRUE | umol/L | 0.846 | 0 |
| 40762698 | clonazePAM [Mass/volume] in Blood | LOINC | TRUE | mg/L | 0.845 | 4,740 |
| 3029886 | Cobalt [Moles/volume] in Red Blood Cells | LOINC | TRUE | nmol/L | 0.844 | 0 |
| 3021311 | Cobalt [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.844 | 0 |
| 3010912 | Zonisamide [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.842 | 13,540 |
| 44786773 | Adalimumab Ab [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.839 | 7,420 |
| 40761050 | Cobalt [Mass/volume] in Cerebral spinal fluid | LOINC | TRUE | ug/L | 0.838 | 0 |
| 3036255 | Didesmethylcitalopram [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.836 | 0 |
| 3033367 | Chloroquine [Mass/volume] in Serum or Plasma | LOINC | TRUE |  | 0.836 | 0 |
| 36031836 | Tocilizumab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.835 | 0 |
| 3025696 | Lithium [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.833 | 60,640 |
| 36031303 | Hydroxychloroquine [Mass/volume] in Blood | LOINC | TRUE | mg/L | 0.832 | 2,160 |
| 37172558 | Desmethylclozapine mass concentration in serum | SNOMED | TRUE |  | 0.831 | 0 |
| 36303722 | Certolizumab [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | mg/L | 0.825 | 0 |
| 1091897 | Risankizumab [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.823 | 0 |
| 37172742 | Desmethylclozapine mass concentration in plasma | SNOMED | TRUE |  | 0.817 | 0 |
| 3048480 | O-desmethylvenlafaxine [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.817 | 0 |
| 3015383 | N-desalkylflurazepam [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.812 | 0 |
| 40758673 | hydrOXYzine [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.803 | 0 |
| 3024666 | Lithium [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.794 | 1,203,420 |
| 40758670 | hydroCHLOROthiazide [Moles/volume] in Serum or Plasma | LOINC | TRUE |  | 0.791 | 0 |
| 3022652 | Lithium [Mass/volume] in Serum or Plasma --trough | LOINC | TRUE | mg/L | 0.789 | 0 |
| 40759002 | Hydroxocobalamin [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.786 | 0 |
| 3007392 | Haloperidol [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.786 | 0 |
| 3027923 | C peptide [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 0.784 | 25,620 |
| 3036936 | Toluene [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.781 | 0 |
| 1617205 | lamoTRIgine [Mass/volume] in Urine by Confirmatory method | LOINC | TRUE | ug/L | 0.771 | 0 |
| 3012861 | TOLAZamide [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.771 | 2,240 |
| 649422 | Adalimumab Ab [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.770 | 0 |
| 649484 | Lithium [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.765 | 0 |
| 1988947 | Procalcitonin [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.765 | 0 |
| 40761116 | Natalizumab Ab [Presence] in Serum | LOINC | TRUE |  | 0.764 | 0 |
| 3017383 | Tocainide [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.763 | 0 |
| 3011453 | Tolmetin [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.760 | 0 |
| 43055457 | inFLIXimab Ab [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.759 | 8,210 |
| 3035641 | Thiothixene [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.759 | 0 |
| 44816698 | Lithium [Moles/volume] in Serum or Plasma --trough | LOINC | TRUE | mmol/L | 0.755 | 0 |
| 36304805 | Adalimumab Ab [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | ug/L | 0.755 | 0 |
| 36304052 | Adalimumab Ab [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[arb'U]/L | 0.754 | 0 |
| 36305882 | Vedolizumab Ab [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | ug/L | 0.750 | 2,510 |
| 3020080 | Proinsulin [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 0.746 | 14,800 |
| 3034858 | Corticotropin releasing hormone [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 0.745 | 0 |
| 3016724 | Homocysteine [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.737 | 1,050,440 |
| 3036481 | Cortisol [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.735 | 59,840 |
| 3009340 | Metanephrine [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.733 | 11,300 |
| 3024303 | Vasopressin [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.732 | 14,800 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3005 | b-koboltti | ug/l | ug/l | 173 | 128 | 96% | name+unit+values | 0 | [0.5, 0.7, 0.9, 1.2, 1.7, 2.2, 3.9, 6.2, 10] |  | A[102] |  | Blood |  | Cobalt [Mass/volume] in Blood |
| 3006 | ex-kolonvi |  |  | 2250 | 997 | 100% | name | 100 |  |  |  |  | Expectorate (sputum) |  | Bacteria identified in Sputum by Culture |
| 3007 | s-amitrip | nmol/l | nmol/l | 133 | 95 | 60% | name+unit+values | 0 | [47, 65, 76, 108, 133, 173, 220, 292, 497] |  | N[21] | S -Amitriptyliini | Serum |  | Amitriptyline [Moles/volume] in Serum or Plasma |
| 3008 | s-amitrip |  |  | 87 | 63 | 40% | name | 85.06 |  | AF[154.55,509.09] |  | S -Amitriptyliini | Serum |  | Amitriptyline [Moles/volume] in Serum or Plasma |
| 3009 | s-digoks | nmol/l | nmol/l | 24082 | 7304 | 87% | name+unit+values | 0.11 | [0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1, 1.1, 1.4] | AF[0.6,1.12] AM[0.6,1.12] | N[3214];A[6328];L[2435];H[1379];HH[27] | S -Digoksiini | Serum |  | Digoxin [Moles/volume] in Serum or Plasma |
| 3010 | s-digoks | ug/l | ug/l | 652 | 284 | 2% | name+unit+values | 0 | [0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.1, 1.3] | AF[0.74,1.89] AM[0.76,1.91] | A[358] | S -Digoksiini | Serum |  | Digoxin [Mass/volume] in Serum or Plasma |
| 3011 | s-digoks |  |  | 2846 | 2025 | 10% | name | 100 |  | AF[0.61,1.17] AM[0.61,1.16] | N[24];A[1571];L[755] | S -Digoksiini | Serum |  | Digoxin [Moles/volume] in Serum or Plasma |
| 3012 | s-dmklots | nmol/l | nmol/l | 15797 | 1572 | 59% | name+unit+values | 0.18 | [356, 495, 612, 727, 850, 986, 1141, 1337, 1634] |  | N[661] | S -Desmetyyliklotsapiini | Serum |  | Desmethylclozapine [Moles/volume] in Serum or Plasma |
| 3013 | s-dmklots | umol/l | umol/l | 9715 | 1092 | 36% | name+unit+values | 0 | [0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 1, 1.2, 1.5] |  | N[704] | S -Desmetyyliklotsapiini | Serum |  | Desmethylclozapine [Moles/volume] in Serum or Plasma |
| 3014 | s-dmklots |  |  | 1173 | 543 | 4% | name | 100 |  |  | N[27] | S -Desmetyyliklotsapiini | Serum |  | Desmethylclozapine [Moles/volume] in Serum or Plasma |
| 3015 | s-golim | mg/l | mg/l | 821 | 466 | 84% | name+unit+values | 0.12 | [0.5, 0.9, 1.1, 1.4, 1.7, 2, 2.4, 3, 4.2] |  | N[121];A[54] | S -Golimumabi | Serum |  | Golimumab [Mass/volume] in Serum or Plasma |
| 3016 | s-golim |  |  | 156 | 119 | 16% | name+values | 27.56 | [0.5, 0.8, 0.9, 1.1, 1.4, 1.6, 2.3, 2.8, 3.8] |  | A[22] | S -Golimumabi | Serum |  | Golimumab [Mass/volume] in Serum or Plasma |
| 3017 | s-golimab |  |  | 723 | 439 | 95% | name | 100 |  |  | N[98];A[14] | S -Golimumabi, vasta-aineet | Serum |  | Golimumab Ab [Presence] in Serum or Plasma |
| 3018 | s-goodpk | u/ml | u/ml | 175 | 28 | 23% | name+unit | 0 |  |  | A[118] |  | Serum |  | Glomerular basement membrane IgG Ab [Units/volume] in Serum |
| 3019 | s-goodpk |  |  | 570 | 493 | 77% | name | 94.91 |  | AF[,7] | N[114] |  | Serum |  | Glomerular basement membrane IgG Ab [Units/volume] in Serum |
| 3020 | s-klona | nmol/l | nmol/l | 75 | 32 | 68% | name+unit | 0 |  |  | A[27] | S -Klonatsepaami | Serum |  | Clonazepam [Moles/volume] in Serum or Plasma |
| 3021 | s-klona |  |  | 36 | 18 | 32% | name | 100 |  |  | A[12] | S -Klonatsepaami | Serum |  | Clonazepam [Moles/volume] in Serum or Plasma |
| 3022 | s-klopi | nmol/l | nmol/l | 168 | 66 | 68% | name+unit+values | 0 | [115, 172, 248, 308, 343, 374, 430, 553, 766] |  | N[44] | S -Klomipramiini | Serum |  | Clomipramine [Moles/volume] in Serum or Plasma |
| 3023 | s-klopi |  |  | 78 | 27 | 32% | name | 100 |  |  |  | S -Klomipramiini | Serum |  | Clomipramine [Moles/volume] in Serum or Plasma |
| 3024 | s-klotsa | nmol/l | nmol/l | 44279 | 2760 | 66% | name+unit+values | 0.07 | [582, 865, 1092, 1310, 1517, 1734, 1981, 2300, 2780] | AF[1081.5,1781.34] AM[1099.68,1818.49] | N[9759];A[5066];L[1480];H[1742] | S -Klotsapiini | Serum |  | Clozapine [Moles/volume] in Serum or Plasma |
| 3025 | s-klotsa | umol/l | umol/l | 10936 | 1193 | 16% | name+unit+values | 0 | [0.5, 0.7, 0.9, 1.1, 1.3, 1.5, 1.8, 2, 2.5] | AF[2.07,4.91] AM[2.55,5.2] | N[587];A[5554];L[186];H[81];HH[6] | S -Klotsapiini | Serum |  | Clozapine [Moles/volume] in Serum or Plasma |
| 3026 | s-klotsa |  |  | 11944 | 1582 | 18% | name | 100 |  | AF[257.58,421.85] AM[178.59,292.71] | N[140];A[292];L[28] | S -Klotsapiini | Serum |  | Clozapine [Moles/volume] in Serum or Plasma |
| 3027 | s-kopept | pmol/l | pmol/l | 431 | 328 | 78% | name+unit+values | 0.46 | [1.9, 2.4, 3.1, 3.7, 4.8, 6.3, 9.2, 14.8, 34.8] |  | N[16] | S -Kopeptiini | Serum |  | Copeptin [Moles/volume] in Serum or Plasma |
| 3028 | s-kopept |  |  | 125 | 99 | 22% | name | 76.8 |  |  | N[18] | S -Kopeptiini | Serum |  | Copeptin [Moles/volume] in Serum or Plasma |
| 3029 | s-krtiin | umol/l | umol/l | 337 | 253 | 100% | name+unit+values | 0.59 | [53, 58, 63, 66, 70, 74, 79, 86, 91] | AF[38.43,74.14] | N[18];A[15];L[9];H[11] | S -Kreatiini | Serum |  | Creatinine [Moles/volume] in Serum or Plasma |
| 3030 | s-lamotri | umol/l | umol/l | 2753 | 1293 | 87% | name+unit+values | 0.07 | [5.1, 7.8, 10, 12.8, 15.2, 18, 22, 26.8, 34] | AF[11.03,58.8] AM[11.11,56.41] | N[560];A[323];L[22] | S -Lamotrigiini | Serum |  | Lamotrigine [Moles/volume] in Serum or Plasma |
| 3031 | s-norklot | nmol/l | nmol/l | 27127 | 1140 | 98% | name+unit+values | 0 | [345, 488, 609, 731, 858, 997, 1160, 1380, 1709] |  | N[8927] |  | Serum |  | Norclozapine [Moles/volume] in Serum or Plasma |
| 3032 | s-nortrip | nmol/l | nmol/l | 176 | 115 | 68% | name+unit+values | 0.57 | [49, 72, 91, 114, 143, 171, 213, 338, 444] | AF[270,650] | A[75];L[38] | S -Nortriptyliini | Serum |  | Nortriptyline [Moles/volume] in Serum or Plasma |
| 3033 | s-nortrip |  |  | 81 | 63 | 32% | name | 70.37 |  | AF[262.78,641.67] | A[47];L[10] | S -Nortriptyliini | Serum |  | Nortriptyline [Moles/volume] in Serum or Plasma |
| 3034 | s-ohkloro | umol/l | umol/l | 136 | 83 | 91% | name+unit+values | 0 | [0.32, 0.4, 0.53, 0.64, 0.79, 0.89, 1.01, 1.21, 1.42] |  | N[30];A[13] | S -Hydroksiklorokiini | Serum |  | Hydroxychloroquine [Moles/volume] in Serum or Plasma |
| 3035 | s-timotee | u/ml | u/ml | 6591 | 5968 | 58% | name+unit+values | 0.03 | [0.01, 0.04, 0.16, 0.38, 0.73, 1.5, 3.02, 6.02, 15] | AF[0,0.35] AM[0,0.35] MF[0,0.35] MM[0,0.35] | N[1257];A[1506];H[2442] | S -Timotein siitepöly (g6), IgE-vasta-aineet | Serum |  | Timothy IgE Ab [Units/volume] in Serum |
| 3036 | s-timotee |  |  | 4815 | 4624 | 42% | name+values | 86.79 | [0.02, 0.13, 0.38, 0.74, 1.15, 1.95, 3.47, 6.65, 16.5] | AF[0,0.35] AM[0,0.35] MF[0,0.35] MM[0,0.35] | N[896];A[286];H[233] | S -Timotein siitepöly (g6), IgE-vasta-aineet | Serum |  | Timothy IgE Ab [Units/volume] in Serum |
| 3037 | s-topira | mg/l | mg/l | 35 | 18 | 61% | name+unit | 0 |  |  | A[16] | S -Topiramaatti | Serum |  | Topiramate [Mass/volume] in Serum or Plasma |
| 3038 | s-topira |  |  | 22 | 11 | 39% | name | 54.55 |  |  | A[13] | S -Topiramaatti | Serum |  | Topiramate [Mass/volume] in Serum or Plasma |
| 3039 | s-tosilit | mg/l | mg/l | 20 | 15 | 100% | name+unit | 0 |  |  | N[8] |  | Serum |  | Tosyl-lithium [Mass/volume] in Serum or Plasma |
| 3040 | timotei | u/ml | u/ml | 221 | 213 | 28% | name+unit+values | 0 | [0.46, 0.78, 1.2, 2.2, 3.3, 4.7, 7.5, 12, 30] |  | A[212] |  |  |  | Timothy IgE Ab [Units/volume] in Serum |
| 3041 | timotei |  |  | 541 | 521 | 67% | name+values | 61.74 | [0.46, 0.72, 1.1, 1.8, 3.2, 5.3, 8, 15, 30] | AF[0,0.35] AM[,0.35] | N[12];A[204] |  |  |  | Timothy IgE Ab [Units/volume] in Serum |

