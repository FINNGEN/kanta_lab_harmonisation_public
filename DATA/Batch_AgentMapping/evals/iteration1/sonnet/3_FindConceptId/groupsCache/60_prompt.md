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
Here is group 60.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3046682 | IgA [Presence] in Skin by Immunofluorescence | LOINC | TRUE |  | 1.000 | 0 |
| 3042299 | inFLIXimab [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 1.000 | 14,130 |
| 3027774 | Influenza virus A Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 1.000 | 48,980 |
| 3015147 | Influenza virus A IgG Ab [Units/volume] in Serum | LOINC | TRUE | 1 | 1.000 | 1,120 |
| 3018940 | Influenza virus B Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 1.000 | 0 |
| 3046524 | Influenza virus A Ag [Presence] in Nasopharynx by Immunoassay | LOINC | TRUE |  | 1.000 | 59,320 |
| 3043362 | Influenza virus B Ag [Presence] in Nasopharynx by Immunoassay | LOINC | TRUE |  | 1.000 | 41,290 |
| 3045781 | Inhibin B [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 1.000 | 14,490 |
| 3000219 | Insulin receptor Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 0 |
| 43055457 | inFLIXimab Ab [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.978 | 8,210 |
| 3011115 | Influenza virus A+B Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.967 | 1,100 |
| 3052509 | Influenza virus A IgG Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 1 | 0.961 | 0 |
| 3033959 | Influenza virus A Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.959 | 0 |
| 36305253 | inFLIXimab [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | mg/L | 0.956 | 0 |
| 3016413 | Influenza virus B IgG Ab [Units/volume] in Serum | LOINC | TRUE | 1 | 0.953 | 1,320 |
| 3046253 | Influenza virus B Ag [Presence] in Nose by Immunoassay | LOINC | TRUE |  | 0.952 | 10,920 |
| 3047225 | Influenza virus A Ag [Presence] in Nose by Immunoassay | LOINC | TRUE |  | 0.951 | 10,200 |
| 3008907 | Influenza virus A IgM Ab [Units/volume] in Serum | LOINC | TRUE | 1 | 0.951 | 1,300 |
| 3045494 | Influenza virus B Ab [Units/volume] in Specimen | LOINC | TRUE | 10*3.[arb'U]/L | 0.950 | 18,940 |
| 3045487 | Influenza virus A Ab [Units/volume] in Specimen | LOINC | TRUE | 10*3.[arb'U]/L | 0.950 | 32,960 |
| 3009325 | Inhibin B [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[iU]/L | 0.947 | 4,230 |
| 3046769 | Influenza virus B Ag [Presence] in Nasopharynx by Immunofluorescence | LOINC | TRUE |  | 0.947 | 7,740 |
| 3045936 | Influenza virus A Ag [Presence] in Nasopharynx by Immunofluorescence | LOINC | TRUE |  | 0.947 | 17,360 |
| 3016636 | Influenza virus B IgM Ab [Units/volume] in Serum | LOINC | TRUE | 1 | 0.946 | 1,280 |
| 40760059 | Inhibin B [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | ng/L | 0.944 | 1,380 |
| 3024940 | Influenza virus B Ag [Presence] in Throat by Immunoassay | LOINC | TRUE |  | 0.943 | 12,680 |
| 3045831 | Influenza virus B Ag [Presence] in Nasopharynx | LOINC | TRUE |  | 0.943 | 572,120 |
| 3044141 | Influenza virus A Ag [Presence] in Nasopharynx | LOINC | TRUE |  | 0.942 | 403,980 |
| 3026784 | Influenza virus A Ag [Presence] in Throat by Immunoassay | LOINC | TRUE |  | 0.937 | 14,930 |
| 3018595 | Inhibin A [Mass/volume] in Serum or Plasma | LOINC | TRUE | pg/L | 0.934 | 219,340 |
| 36304486 | inFLIXimab Ab [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | ug/L | 0.931 | 0 |
| 3051600 | Influenza virus B IgG Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 1 | 0.928 | 0 |
| 3012620 | Inhibin [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.926 | 2,850 |
| 43055231 | Influenza virus A IgA Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 1 | 0.924 | 0 |
| 43055230 | Influenza virus B IgA Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 1 | 0.922 | 0 |
| 3026560 | Insulin Ab [Presence] in Serum | LOINC | TRUE |  | 0.922 | 5,990 |
| 3050350 | Influenza virus A IgM Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 1 | 0.921 | 0 |
| 645346 | Influenza virus A Ab [Measurement] in Serum | LOINC | FALSE |  | 0.920 | 0 |
| 647586 | Influenza virus B Ab [Measurement] in Serum | LOINC | FALSE |  | 0.918 | 0 |
| 3040740 | Influenza virus B Ab [Units/volume] in Serum by Hemagglutination inhibition | LOINC | TRUE | 10*3.[arb'U]/L | 0.918 | 0 |
| 3052846 | Influenza virus B IgM Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 1 | 0.917 | 0 |
| 3011688 | Influenza virus B Ag [Presence] in Specimen by Immunoassay | LOINC | TRUE |  | 0.917 | 34,030 |
| 3023613 | Influenza virus A IgG Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.916 | 0 |
| 3009115 | Influenza virus A+B Ab [Units/volume] in Serum by Immunofluorescence | LOINC | TRUE | 10*3.[arb'U]/L | 0.916 | 0 |
| 3028459 | Influenza virus A Ag [Presence] in Specimen by Immunoassay | LOINC | TRUE |  | 0.916 | 19,620 |
| 3011852 | Influenza virus A+B Ag [Presence] in Throat by Immunoassay | LOINC | TRUE |  | 0.913 | 0 |
| 21492989 | Influenza virus B Ag [Presence] in Upper respiratory specimen by Rapid immunoassay | LOINC | TRUE |  | 0.912 | 84,980 |
| 646225 | Influenza virus A IgG Ab [Measurement] in Serum | LOINC | FALSE |  | 0.912 | 0 |
| 21492987 | Influenza virus A and B Ag panel - Upper respiratory specimen by Rapid immunoassay | LOINC | TRUE |  | 0.910 | 1,550 |
| 3046445 | Influenza virus B Ag [Presence] in Nose by Immunofluorescence | LOINC | TRUE |  | 0.909 | 7,920 |
| 3029458 | Influenza virus A+B Ag [Presence] in Nasopharynx | LOINC | TRUE |  | 0.909 | 76,800 |
| 647122 | Inhibin B [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.908 | 0 |
| 1175556 | inFLIXimab Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.906 | 2,490 |
| 43054998 | Influenza virus A+B Ag [Presence] in Nose by Rapid immunoassay | LOINC | TRUE |  | 0.905 | 4,370 |
| 3010845 | Influenza virus B Ag [Presence] in Throat by Immunofluorescence | LOINC | TRUE |  | 0.900 | 2,020 |
| 3025484 | Inhibin [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[iU]/L | 0.890 | 0 |
| 3005282 | Insulin receptor Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.887 | 0 |
| 3047086 | Insulin human Ab [Presence] in Serum | LOINC | TRUE |  | 0.887 | 3,030 |
| 647994 | Insulin receptor Ab [Measurement] in Serum | LOINC | FALSE |  | 0.886 | 0 |
| 37169618 | Inhibin B mass concentration in serum | SNOMED | TRUE |  | 0.885 | 0 |
| 3043502 | IgG Ag [Presence] in Skin by Immunofluorescence | LOINC | TRUE |  | 0.882 | 0 |
| 37173038 | Inhibin B mass concentration in plasma | SNOMED | TRUE |  | 0.879 | 0 |
| 3038854 | Inhibin B [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.877 | 0 |
| 3043255 | IgM Ag [Presence] in Skin by Immunofluorescence | LOINC | TRUE |  | 0.867 | 0 |
| 36304052 | Adalimumab Ab [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[arb'U]/L | 0.863 | 0 |
| 37020181 | Influenza virus types A and B panel - Upper respiratory specimen by NAA with probe detection | LOINC | TRUE |  | 0.863 | 0 |
| 3029265 | IgA Ag [Presence] in Tissue by Immunofluorescence | LOINC | TRUE |  | 0.862 | 0 |
| 1175657 | Influenza virus types A and B panel - Tissue by NAA with probe detection | LOINC | TRUE |  | 0.854 | 0 |
| 3047083 | Insulin bovine Ab [Presence] in Serum | LOINC | TRUE |  | 0.844 | 0 |
| 36304096 | Influenza virus types A and B panel - Lower respiratory specimen by NAA with probe detection | LOINC | TRUE |  | 0.834 | 0 |
| 36304315 | Certolizumab Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.833 | 0 |
| 3012646 | Influenza virus A+B Ag [Presence] in Specimen by Immunoassay | LOINC | TRUE |  | 0.832 | 3,750 |
| 36306063 | Golimumab Ab [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | ug/L | 0.830 | 0 |
| 44786774 | Adalimumab [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.829 | 10,020 |
| 3007560 | Insulin receptor Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.828 | 0 |
| 43054997 | Influenza virus A and B Ag [Identifier] in Nose by Rapid immunoassay | LOINC | TRUE |  | 0.827 | 43,980 |
| 1175645 | Adalimumab Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.827 | 2,360 |
| 3043531 | Insulin porcine Ab [Presence] in Serum | LOINC | TRUE |  | 0.825 | 0 |
| 36305036 | Ustekinumab Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.820 | 0 |
| 3005928 | Insulin Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.818 | 1,070 |
| 36304617 | Golimumab [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | mg/L | 0.818 | 0 |
| 37474103 | Insulin receptor antibody in serum qualitative result | SNOMED | FALSE |  | 0.818 | 0 |
| 37160342 | Infliximab mass concentration in serum | SNOMED | TRUE |  | 0.817 | 0 |
| 3010202 | Epidermis IgA Ab [Presence] in Tissue | LOINC | TRUE |  | 0.809 | 0 |
| 3020294 | IgA Ag [Presence] in Tissue by Immune stain | LOINC | TRUE |  | 0.799 | 0 |
| 44786773 | Adalimumab Ab [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.798 | 7,420 |
| 3031692 | Intercellular substance IgA Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.779 | 0 |
| 3010497 | Epidermis IgM Ab [Presence] in Tissue | LOINC | TRUE |  | 0.765 | 0 |
| 648470 | Glycoprotein 2 IgA Ab [Presence] in Serum by Immunofluorescence | LOINC | FALSE |  | 0.761 | 0 |
| 3045975 | IgA [Presence] in Serum | LOINC | TRUE |  | 0.753 | 4,580 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1670 | -infaag |  |  | 12118 | 10799 | 100% | name | 100 |  |  | N[58];A[219] | -Influenssa A -virus, antigeeni |  |  | Influenza virus A Ag [Presence] in Nasopharynx by Immunoassay |
| 1671 | -infabag |  |  | 16150 | 14119 | 100% | name | 100 |  |  | N[200];A[14] | -Influenssa A ja B -virus, antigeeni |  |  | Influenza virus A and B Ag panel - Nasopharynx by Immunoassay |
| 1672 | -infbag |  |  | 12106 | 10792 | 100% | name | 100 |  |  | N[64];A[14] | -Influenssa B -virus, antigeeni |  |  | Influenza virus B Ag [Presence] in Nasopharynx by Immunoassay |
| 1673 | ps-infaag |  |  | 11884 | 9057 | 100% | name | 100 |  |  | N[1067];A[255] |  | Pharyngeal secretion |  | Influenza virus A Ag [Presence] in Nasopharynx by Immunoassay |
| 1674 | ps-infbag |  |  | 11880 | 9055 | 100% | name | 100 |  |  | N[1080];A[115] |  | Pharyngeal secretion |  | Influenza virus B Ag [Presence] in Nasopharynx by Immunoassay |
| 1675 | s-infaab |  |  | 9 | 9 | 100% | name | 100 |  |  |  |  | Serum |  | Influenza virus A Ab [Units/volume] in Serum |
| 1676 | s-infaabg | u/ml | u/ml | 31 | 27 | 8% | name+unit | 0 |  |  | N[22] | S -Influenssa A -virus, IgG-vasta-aineet | Serum |  | Influenza virus A IgG Ab [Units/volume] in Serum |
| 1677 | s-infaabg |  |  | 47 | 45 | 13% | name | 72.34 |  |  |  | S -Influenssa A -virus, IgG-vasta-aineet | Serum |  | Influenza virus A IgG Ab [Units/volume] in Serum |
| 1678 | s-infbab |  |  | 20 | 20 | 16% | name | 100 |  |  |  | S -Influenssa B -virus, vasta-aineet | Serum |  | Influenza virus B Ab [Units/volume] in Serum |
| 1679 | s-infli | mg/l | mg/l | 4753 | 1454 | 74% | name+unit+values | 0.08 | [2.4, 4.3, 5.88, 7.39, 9, 10.92, 12.84, 15.48, 20.6] |  | N[1365] | S -Infliksimabi | Serum |  | Infliximab [Mass/volume] in Serum or Plasma |
| 1680 | s-infli |  |  | 1532 | 694 | 24% | name+values | 34.79 | [2, 3.6, 5.04, 6.2, 7.68, 8.88, 10.92, 13.92, 18] |  | N[113] | S -Infliksimabi | Serum |  | Infliximab [Mass/volume] in Serum or Plasma |
| 1681 | s-infliab | au/ml | au/ml | 450 | 294 | 9% | name+unit+values | 0.67 | [7.4, 15, 23, 35, 55, 77, 123.1, 192.5, 366] | AF[,12] AM[,12] | A[225];H[87] | S -Infliksimabi, vasta-aineet | Serum |  | Infliximab Ab [Units/volume] in Serum or Plasma |
| 1682 | s-infliab |  |  | 4601 | 1664 | 91% | name | 100 |  | AF[,12] AM[,12] MF[,12] MM[,12] | N[792];A[58];H[11] | S -Infliksimabi, vasta-aineet | Serum |  | Infliximab Ab [Units/volume] in Serum or Plasma |
| 1683 | s-infliks | mg/l | mg/l | 951 | 352 | 75% | name+unit+values | 0 | [1.8, 2.9, 4.4, 5.5, 6.6, 8, 10, 13, 19] |  |  |  | Serum |  | Infliximab [Mass/volume] in Serum or Plasma |
| 1684 | s-infliks |  |  | 310 | 178 | 25% | name+values | 30.97 | [1.3, 2.3, 3.1, 4.3, 5.2, 6.3, 7.1, 7.9, 9.1] |  |  |  | Serum |  | Infliximab [Mass/volume] in Serum or Plasma |
| 1685 | s-inhibb | ng/l | ng/l | 1710 | 716 | 53% | name+unit+values | 4.74 | [18, 26.5, 39, 54, 72, 94, 123, 168, 237] |  | N[377];A[67];L[44];H[102] | S -Inhibiini B | Serum |  | Inhibin B [Mass/volume] in Serum or Plasma |
| 1686 | s-inhibb |  |  | 1528 | 592 | 47% | name | 100 |  |  | N[441];A[31] | S -Inhibiini B | Serum |  | Inhibin B [Mass/volume] in Serum or Plasma |
| 1687 | s-insurab |  |  | 13 | 13 | 100% | name | 100 |  |  |  | S -Insuliini, reseptori, vasta-aineet | Serum |  | Insulin receptor Ab [Presence] in Serum |
| 1688 | sk-if-iga |  |  | 71 | 69 | 100% | name | 100 |  |  |  | Sk-Iho, immunofluoresenssitutkimus, IgA | Skin |  | IgA [Presence] in Skin by Immunofluorescence |

