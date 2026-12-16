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
Here is group 75.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3041942 | Cyclic citrullinated peptide Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 1.000 | 26,660 |
| 3011324 | Intrinsic factor Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 1.000 | 2,150 |
| 3029768 | Myelin associated glycoprotein Ab [Titer] in Serum | LOINC | TRUE | 1 | 1.000 | 0 |
| 3016184 | Myelin associated glycoprotein Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 1.000 | 0 |
| 3023150 | Myeloperoxidase Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 1.000 | 97,590 |
| 3025879 | Neuronal nuclear Ab [Presence] in Serum | LOINC | TRUE |  | 1.000 | 9,620 |
| 3008717 | Parietal cell Ab [Titer] in Serum | LOINC | TRUE | 1 | 1.000 | 28,580 |
| 3014178 | Parietal cell Ab [Units/volume] in Serum | LOINC | TRUE | 1 | 1.000 | 48,880 |
| 3016921 | Smith extractable nuclear Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 1.000 | 559,850 |
| 3027238 | Thyroperoxidase Ab [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 2,028,510 |
| 3045792 | Smith extractable nuclear Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.977 | 192,760 |
| 3034717 | Cyclic citrullinated peptide Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.964 | 125,560 |
| 3049645 | Basement membrane zone Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.963 | 0 |
| 3004861 | Intercellular substance Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.960 | 1,130 |
| 40763278 | Intrinsic factor IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.958 | 0 |
| 3028891 | Myelin associated glycoprotein IgG Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.958 | 0 |
| 3030313 | Adrenal Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.958 | 0 |
| 3030367 | Cyclic citrullinated peptide IgG Ab [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[arb'U]/L | 0.958 | 470,630 |
| 3000502 | Smith extractable nuclear Ab [Units/volume] in Serum by Immunofluorescence | LOINC | TRUE | 10*3.[arb'U]/L | 0.958 | 0 |
| 40759598 | Thyroperoxidase Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | 10*3.[iU]/L | 0.956 | 99,600 |
| 40759659 | Intrinsic factor Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.955 | 0 |
| 3011628 | Adrenal Ab [Presence] in Serum | LOINC | TRUE |  | 0.955 | 1,930 |
| 3035973 | Thyroperoxidase IgG Ab [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[arb'U]/L | 0.953 | 17,990 |
| 3049398 | Myeloperoxidase Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.953 | 249,390 |
| 3011319 | Myelin associated glycoprotein IgM Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.952 | 3,230 |
| 3048517 | Parietal cell IgG Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.951 | 0 |
| 40759268 | Parietal cell Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 1 | 0.950 | 0 |
| 3042621 | Parietal cell IgG Ab [Units/volume] in Serum | LOINC | TRUE | [arb'U]/L | 0.947 | 1,060 |
| 3032188 | Neuronal nuclear Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.947 | 8,290 |
| 3033161 | Myelin associated glycoprotein/Sulfated glucuronic paragloboside Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.947 | 0 |
| 3005593 | Pancreatic islet cell Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.946 | 18,100 |
| 3049792 | Myeloperoxidase [Units/volume] in Serum | LOINC | TRUE | [iU]/L | 0.946 | 5,640 |
| 3032065 | Neuronal nuclear Ab [Presence] in Serum by Immunoblot | LOINC | TRUE |  | 0.944 | 2,420 |
| 3049804 | Myeloperoxidase IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.943 | 23,810 |
| 3009188 | Myelin associated glycoprotein IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.940 | 0 |
| 3043763 | Adrenal cortex Ab [Presence] in Serum | LOINC | TRUE |  | 0.939 | 0 |
| 3020148 | Glutamate decarboxylase 65 Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.938 | 187,330 |
| 3024869 | Neuronal Ab [Presence] in Serum | LOINC | TRUE |  | 0.938 | 0 |
| 3015308 | Myelin associated glycoprotein IgM Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.937 | 1,660 |
| 3030628 | Neuronal nuclear type 1 Ab [Presence] in Serum | LOINC | TRUE |  | 0.936 | 5,380 |
| 3002386 | Liver kidney microsomal 1 Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.935 | 134,360 |
| 3002044 | Basement membrane Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.935 | 2,230 |
| 42528754 | Cyclic citrullinated peptide IgA Ab [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[iU]/L | 0.934 | 0 |
| 646971 | Smith extractable nuclear Ab [Measurement] in Serum | LOINC | FALSE |  | 0.934 | 0 |
| 3017005 | Myelin associated glycoprotein Ab [Presence] in Serum | LOINC | TRUE |  | 0.934 | 1,330 |
| 3015352 | Thyroperoxidase Ab [Units/volume] in Serum or Plasma by Radioimmunoassay (RIA) | LOINC | TRUE | 10*3.[iU]/L | 0.934 | 97,480 |
| 3019307 | Liver kidney microsomal Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.933 | 7,500 |
| 3043302 | Myelin associated glycoprotein Ab [Units/volume] in Serum by Immunofluorescence | LOINC | TRUE | 10*3.[arb'U]/L | 0.932 | 0 |
| 3046426 | Aquaporin 4 water channel IgG Ab [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.932 | 3,420 |
| 36660500 | Cyclic citrullinated peptide IgG Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.932 | 9,480 |
| 3032813 | Neuronal nuclear type 3 Ab [Presence] in Serum | LOINC | TRUE |  | 0.931 | 6,720 |
| 40766136 | Smith extractable nuclear Ab [Units/volume] in Body fluid by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.930 | 0 |
| 42868647 | JC virus Ab [Presence] in Serum or Plasma by Immunoassay | LOINC | TRUE |  | 0.929 | 39,110 |
| 3042599 | Myelin associated glycoprotein IgM Ab [Titer] in Serum by Immunoassay | LOINC | TRUE | 1 | 0.928 | 1,880 |
| 3017071 | Smith extractable nuclear Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.928 | 7,790 |
| 40760087 | Plasmodium sp Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.927 | 0 |
| 3008094 | Myelin associated glycoprotein Ab [Units/volume] in Serum by Immunoblot | LOINC | TRUE | 10*3.[arb'U]/L | 0.927 | 0 |
| 648291 | Parietal cell Ab [Measurement] in Serum | LOINC | FALSE |  | 0.926 | 0 |
| 3010683 | Neuronal nuclear type 2 Ab [Presence] in Serum | LOINC | TRUE |  | 0.924 | 4,390 |
| 3046293 | Islet cell 512 Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.924 | 1,490 |
| 3003332 | Smith extractable nuclear Ab+Ribonucleoprotein extractable nuclear Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.921 | 73,490 |
| 648215 | Thyroperoxidase Ab [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.921 | 0 |
| 648450 | Intrinsic factor IgG Ab [Units/volume] in Serum by Immunoassay | LOINC | FALSE |  | 0.921 | 0 |
| 3017008 | Myelin associated glycoprotein/Sulfated glucuronic paragloboside IgM Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.921 | 2,100 |
| 3043429 | Thyroperoxidase Ab [Titer] in Serum or Plasma | LOINC | TRUE | 1 | 0.920 | 73,150 |
| 3039086 | Intercellular substance Ab [Titer] in Serum by Immunofluorescence | LOINC | TRUE | 1 | 0.920 | 0 |
| 647963 | Intrinsic factor Ab [Measurement] in Serum | LOINC | FALSE |  | 0.919 | 0 |
| 3015171 | Extractable nuclear Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.919 | 12,570 |
| 646477 | Myelin associated glycoprotein Ab [Measurement] in Serum | LOINC | FALSE |  | 0.919 | 0 |
| 3010090 | Parietal cell Ab [Titer] in Serum by Immunofluorescence | LOINC | TRUE | 1 | 0.919 | 8,620 |
| 3020546 | Myelin associated glycoprotein IgA Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.918 | 0 |
| 40760212 | Cyclic citrullinated peptide IgA+IgG Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.918 | 552,920 |
| 3025760 | Thyroperoxidase IgM Ab [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[arb'U]/L | 0.918 | 0 |
| 42529566 | Thyroperoxidase IgG Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.918 | 2,990 |
| 3022930 | Smith extractable nuclear Ab [Titer] in Serum by Immunoassay | LOINC | TRUE | 1 | 0.916 | 1,090 |
| 646053 | Cyclic citrullinated peptide Ab [Measurement] in Serum | LOINC | FALSE |  | 0.915 | 0 |
| 647952 | Neuronal nuclear Ab [Measurement] in Serum | LOINC | FALSE |  | 0.912 | 0 |
| 40759660 | Glutamate decarboxylase 65 Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.912 | 62,960 |
| 40766264 | Myeloperoxidase Ab [Units/volume] in Body fluid | LOINC | TRUE | 10*3.[arb'U]/L | 0.911 | 0 |
| 3001263 | Smith extractable nuclear IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.911 | 71,910 |
| 3047253 | Myelin associated glycoprotein/Sulfated glucuronic paragloboside IgM Ab [Titer] in Serum by Immunoassay | LOINC | TRUE | 1 | 0.910 | 2,200 |
| 3009400 | Neuronal nuclear Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.909 | 9,760 |
| 40766021 | Myelin associated glycoprotein Ab [Units/volume] in Body fluid by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.907 | 0 |
| 40760086 | Plasmodium falciparum Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.906 | 0 |
| 3009066 | Myelin associated glycoprotein IgM Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.905 | 4,470 |
| 646428 | Myeloperoxidase Ab [Measurement] in Serum | LOINC | FALSE |  | 0.904 | 0 |
| 1091464 | Basement membrane IgG Ab [Titer] in Serum by Immunofluorescence | LOINC | TRUE | 1 | 0.904 | 0 |
| 37021531 | Myelin oligodendrocyte glycoprotein Ab [Presence] in Serum by Cell binding immunofluorescent assay | LOINC | TRUE |  | 0.904 | 5,990 |
| 3027260 | Neuronal nuclear Ab [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 0.903 | 0 |
| 1092433 | Intercellular substance IgG Ab [Titer] in Serum by Immunofluorescence | LOINC | TRUE | 1 | 0.903 | 0 |
| 1616672 | Myeloperoxidase IgG Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.903 | 0 |
| 40766022 | Myelin associated glycoprotein Ab [Units/volume] in Cerebral spinal fluid by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.903 | 0 |
| 40766170 | Aquaporin 4 water channel IgG Ab [Presence] in Serum or Plasma by Immunofluorescence | LOINC | TRUE |  | 0.900 | 1,390 |
| 3017536 | Myelin associated glycoprotein IgM Ab [Presence] in Serum | LOINC | TRUE |  | 0.899 | 0 |
| 1091452 | Basement membrane IgA Ab [Titer] in Serum by Immunofluorescence | LOINC | TRUE | 1 | 0.898 | 0 |
| 40760847 | Basement membrane Ab [Titer] in Serum by Immunofluorescence | LOINC | TRUE | 1 | 0.897 | 0 |
| 3008593 | Plasmodium sp Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.897 | 0 |
| 649563 | Glutamate decarboxylase 65 Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.896 | 0 |
| 3030190 | Liver kidney microsomal IgG Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.896 | 0 |
| 3018885 | Parietal cell Ab [Presence] in Serum | LOINC | TRUE |  | 0.895 | 28,180 |
| 3016059 | Intrinsic factor blocking Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.895 | 25,960 |
| 3043566 | Liver kidney microsomal 1 IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.894 | 0 |
| 40763878 | Aquaporin 4 water channel IgG Ab [Presence] in Serum or Plasma by Immune stain | LOINC | TRUE |  | 0.889 | 0 |
| 40761552 | Glutamate decarboxylase 65 Ab [Mass/volume] in Serum | LOINC | TRUE | ng/L | 0.889 | 0 |
| 3016735 | Thyrotropin Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.889 | 2,990 |
| 40766007 | Liver kidney microsomal 2 Ab [Titer] in Serum by Immunofluorescence | LOINC | TRUE | 1 | 0.888 | 0 |
| 40766093 | Thyroperoxidase Ab [Units/volume] in Body fluid by Immunoassay | LOINC | TRUE | 10*3.[iU]/L | 0.888 | 95,280 |
| 3019208 | Myelin associated glycoprotein Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.888 | 1,710 |
| 3014418 | Myelin associated glycoprotein Ab [Presence] in Serum by Immunoblot | LOINC | TRUE |  | 0.887 | 1,880 |
| 3026156 | Glutamate decarboxylase 65 Ab [Moles/volume] in Serum | LOINC | TRUE | nmol/L | 0.887 | 8,160 |
| 3014071 | Adrenal Ab [Titer] in Serum by Immunofluorescence | LOINC | TRUE | 1 | 0.886 | 5,120 |
| 3037408 | Myelin associated glycoprotein Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.886 | 1,260 |
| 1091744 | Intercellular substance IgA Ab [Titer] in Serum by Immunofluorescence | LOINC | TRUE | 1 | 0.886 | 0 |
| 648987 | Plasmodium sp Ab [Measurement] in Serum | LOINC | FALSE |  | 0.886 | 0 |
| 40760546 | Liver kidney microsomal 1 Ab [Titer] in Serum by Immunofluorescence | LOINC | TRUE | 1 | 0.886 | 0 |
| 3003265 | Liver kidney microsomal Ab [Titer] in Serum by Immunofluorescence | LOINC | TRUE | 1 | 0.884 | 8,970 |
| 3005912 | Basement membrane IgG Ab [Units/volume] in Serum | LOINC | TRUE | [arb'U] | 0.883 | 1,100 |
| 40760855 | Adrenal Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.882 | 0 |
| 1469489 | Myelin oligodendrocyte glycoprotein IgG Ab [Presence] in Serum or Plasma by Immunofluorescence | LOINC | TRUE |  | 0.881 | 0 |
| 3049001 | Basement membrane zone Ab [Presence] in Serum | LOINC | TRUE |  | 0.880 | 0 |
| 646615 | Basement membrane IgG Ab [Measurement] in Serum | LOINC | FALSE |  | 0.880 | 0 |
| 649324 | Intercellular substance Ab [Measurement] in Serum | LOINC | FALSE |  | 0.878 | 0 |
| 3041391 | Cyclic citrullinated peptide Ab [Presence] in Serum | LOINC | TRUE |  | 0.878 | 11,260 |
| 3022194 | Intrinsic factor Ab [Presence] in Serum | LOINC | TRUE |  | 0.877 | 18,940 |
| 648480 | Parietal cell IgG Ab [Measurement] in Serum | LOINC | FALSE |  | 0.876 | 0 |
| 3037225 | Intercellular substance Ab [Presence] in Serum | LOINC | TRUE |  | 0.876 | 13,030 |
| 40759806 | Pancreatic islet cell IgG Ab [Titer] in Serum by Immunofluorescence | LOINC | TRUE | 1 | 0.875 | 2,620 |
| 645430 | Glutamate decarboxylase 65 Ab [Measurement] in Serum | LOINC | FALSE |  | 0.875 | 0 |
| 3050010 | Liver kidney microsomal 1 IgG Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.875 | 28,770 |
| 3018870 | Pancreatic islet cell Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.874 | 35,930 |
| 3025547 | Thyroglobulin Ab [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[iU]/L | 0.874 | 1,417,220 |
| 3043901 | Basement membrane zone IgG Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.874 | 0 |
| 3015136 | Intrinsic factor Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.873 | 0 |
| 40765949 | Cyclic citrullinated peptide IgG Ab [Units/volume] in Body fluid by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.872 | 0 |
| 3002035 | Myeloperoxidase Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.872 | 14,060 |
| 3011219 | Adrenal cortex Ab [Titer] in Serum by Immunofluorescence | LOINC | TRUE | 1 | 0.871 | 0 |
| 36660332 | Glutamate decarboxylase 65 Ab [Moles/volume] in Serum by Immunoassay | LOINC | TRUE | nmol/L | 0.870 | 0 |
| 646425 | Liver kidney microsomal Ab [Measurement] in Serum | LOINC | FALSE |  | 0.870 | 0 |
| 3000651 | Plasmodium sp Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.870 | 0 |
| 3018702 | Myelin IgM Ab [Presence] in Serum | LOINC | TRUE |  | 0.868 | 0 |
| 649289 | Pancreatic islet cell Ab [Measurement] in Serum | LOINC | FALSE |  | 0.868 | 0 |
| 3016080 | Myeloperoxidase Ab [Presence] in Serum | LOINC | TRUE |  | 0.867 | 10,370 |
| 3030880 | Pancreatic islet cell Ab [Moles/volume] in Serum | LOINC | TRUE | nmol/L | 0.867 | 76,900 |
| 647277 | Liver kidney microsomal 1 Ab [Measurement] in Serum | LOINC | FALSE |  | 0.867 | 0 |
| 1616512 | Necrotizing myopathy autoimmune Ab panel - Serum | LOINC | TRUE |  | 0.865 | 0 |
| 645129 | Plasmodium malariae Ab [Measurement] in Serum | LOINC | FALSE |  | 0.865 | 0 |
| 40766036 | Parietal cell Ab [Titer] in Gastric fluid by Immunofluorescence | LOINC | TRUE | 1 | 0.865 | 1,220 |
| 40760794 | Plasmodium falciparum IgM Ab [Presence] in Serum by Immunoassay | LOINC | TRUE |  | 0.862 | 0 |
| 3000452 | Basement membrane IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.861 | 0 |
| 3013492 | Myelin IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.861 | 0 |
| 3008980 | Intercellular substance Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.860 | 0 |
| 3021691 | Plasmodium malariae Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.860 | 0 |
| 647641 | Aquaporin 4 water channel IgG Ab [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.859 | 0 |
| 648875 | Adrenal Ab [Measurement] in Serum | LOINC | FALSE |  | 0.857 | 0 |
| 40759635 | Plasmodium falciparum IgG Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.857 | 0 |
| 3008319 | Intrinsic factor blocking IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.857 | 0 |
| 36660431 | Aquaporin 4 water channel IgG Ab [Presence] in Serum by Cell binding immunofluorescent assay | LOINC | TRUE |  | 0.857 | 1,380 |
| 3016273 | Islet cell 512 Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.857 | 14,660 |
| 3031757 | Liver cytosol Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.856 | 0 |
| 3049741 | Aquaporin 4 water channel IgG Ab [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 0.856 | 4,900 |
| 3002708 | Liver kidney microsomal 1 Ab [Presence] in Serum | LOINC | TRUE |  | 0.855 | 7,800 |
| 3019363 | Plasmodium falciparum Ab [Titer] in Serum | LOINC | TRUE | 1 | 0.855 | 0 |
| 648416 | Islet cell 512 Ab [Measurement] in Serum | LOINC | FALSE |  | 0.854 | 0 |
| 21494711 | Islet cell 512 Ab [Moles/volume] in Serum | LOINC | TRUE | nmol/L | 0.854 | 2,420 |
| 3022204 | Myelin associated glycoprotein IgM Ab [Presence] in Serum by Immunoblot | LOINC | TRUE |  | 0.853 | 3,720 |
| 647494 | Adrenal cortex Ab [Measurement] in Serum | LOINC | FALSE |  | 0.853 | 0 |
| 3019628 | Pancreatic islet cell Ab [Presence] in Serum | LOINC | TRUE |  | 0.852 | 4,670 |
| 3032018 | Cyclic citrullinated peptide IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.852 | 37,360 |
| 3052186 | Liver kidney microsomal IgG Ab [Titer] in Serum by Immunofluorescence | LOINC | TRUE | 1 | 0.851 | 5,390 |
| 3016762 | Intercellular substance Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.850 | 0 |
| 1988928 | Myeloperoxidase [Mass/volume] in Serum by Immunoassay | LOINC | TRUE | ug/L | 0.850 | 0 |
| 3037941 | Glutamate decarboxylase 65 Ab [Units/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*3.[arb'U]/L | 0.848 | 0 |
| 3017308 | Intercellular substance Ab [Units/volume] in Serum by Immunofluorescence | LOINC | TRUE | 10*3.[arb'U]/L | 0.848 | 0 |
| 3044429 | Aquaporin 4 water channel IgG Ab [Titer] in Serum or Plasma by Immunofluorescence | LOINC | TRUE | 1 | 0.846 | 0 |
| 3017727 | Intrinsic factor Ab [Presence] in Serum by Radioimmunoassay (RIA) | LOINC | TRUE |  | 0.844 | 5,050 |
| 36660219 | Glutamate decarboxylase 65 IgG+IgM Ab [Moles/volume] in Serum by Immunoassay | LOINC | TRUE | nmol/L | 0.844 | 3,010 |
| 1175146 | Aquaporin 4 water channel Ab [Presence] in Cerebral spinal fluid by Immunofluorescence | LOINC | TRUE |  | 0.844 | 3,120 |
| 3020349 | Adrenal Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.839 | 0 |
| 40759837 | Islet cell 512 Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.838 | 11,800 |
| 649184 | Glutamate decarboxylase 65 Ab [Units/volume] in Cerebral spinal fluid by Immunoassay | LOINC | FALSE |  | 0.836 | 0 |
| 3000399 | Parietal cell IgG Ab [Presence] in Serum | LOINC | TRUE |  | 0.836 | 0 |
| 3045101 | Pancreatic islet cell IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.836 | 1,270 |
| 40764191 | Aquaporin 4 water channel Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.835 | 3,950 |
| 3046703 | Aquaporin 4 water channel IgG Ab [Units/volume] in Serum or Plasma by Immunofluorescence | LOINC | TRUE | 10*3.[arb'U]/L | 0.835 | 8,440 |
| 42868725 | Islet cell 512 IgG Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | 10*3.[iU]/L | 0.834 | 0 |
| 3019784 | Adrenal cortex Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.833 | 0 |
| 1001564 | Intercellular substance IgG Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.832 | 0 |
| 3043295 | Pancreatic islet cell Ab [Units/volume] in Serum by Immunofluorescence | LOINC | TRUE | 10*3.[arb'U]/L | 0.828 | 0 |
| 647280 | Myositis specific Ab panel - Serum or Plasma | LOINC | FALSE |  | 0.826 | 0 |
| 3028327 | Soluble liver Ab [Units/volume] in Serum | LOINC | TRUE | [arb'U] | 0.825 | 0 |
| 44816858 | Adrenal cortex IgG Ab [Presence] in Serum by Immunofluorescence | LOINC | TRUE |  | 0.822 | 0 |
| 3009731 | Liver kidney microsomal Ab [Presence] in Serum | LOINC | TRUE |  | 0.822 | 190,160 |
| 37172450 | JC virus total antibody in serum qualitative result | SNOMED | TRUE |  | 0.821 | 0 |
| 40759653 | Insulin IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.819 | 0 |
| 40759789 | Adrenal cortex IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.816 | 0 |
| 3035923 | BK virus Ab [Presence] in Serum | LOINC | TRUE |  | 0.808 | 0 |
| 3004270 | JC virus DNA [Presence] in Serum or Plasma by NAA with probe detection | LOINC | TRUE |  | 0.807 | 4,750 |
| 3965516 | JC virus Ab Index in Serum or Plasma by Immunoassay | LOINC | TRUE | 1 | 0.807 | 1,360 |
| 36203194 | 21-Hydroxylase Ab [Presence] in Serum | LOINC | TRUE |  | 0.805 | 0 |
| 1176416 | Thymoma and myasthenia gravis antibody panel - Serum | LOINC | TRUE |  | 0.800 | 0 |
| 40758526 | Short myasthenia gravis panel - Serum | LOINC | TRUE |  | 0.797 | 0 |
| 648040 | JC virus DNA [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.796 | 0 |
| 36660106 | Myelopathy autoimmune Ab panel - Serum | LOINC | TRUE |  | 0.787 | 0 |
| 649111 | JC virus DNA [Measurement] in Blood | LOINC | FALSE |  | 0.783 | 0 |
| 1616798 | Myasthenia gravis and Lambert-Eaton syndrome autoimmune Ab panel - Serum | LOINC | TRUE |  | 0.781 | 0 |
| 36204263 | JC virus DNA [Presence] in Blood by NAA with probe detection | LOINC | TRUE |  | 0.780 | 0 |
| 3966363 | PML Ab [Presence] in Serum | LOINC | TRUE |  | 0.779 | 0 |
| 3005546 | HTLV I Ab [Presence] in Serum | LOINC | TRUE |  | 0.769 | 3,580 |
| 4048586 | Fine needle aspirate with routine interpretation and report | SNOMED | TRUE |  | 0.747 | 1,971,370 |
| 36303714 | Connective tissue autoimmune Ab panel - Serum | LOINC | TRUE |  | 0.747 | 0 |
| 1617093 | Nuclear antibody panel - Serum | LOINC | TRUE |  | 0.745 | 0 |
| 40761827 | Mycoplasma pneumoniae IgG and IgM panel - Serum | LOINC | TRUE |  | 0.742 | 6,060 |
| 44787052 | MICA IgG panel - Serum | LOINC | TRUE |  | 0.739 | 0 |
| 3025763 | Microscopic exam [Interpretation] of Tissue fine needle aspirate by Cytology | LOINC | TRUE |  | 0.686 | 2,660 |
| 3043109 | Cytology report of Tissue fine needle aspirate Cyto stain | LOINC | TRUE |  | 0.667 | 4,460 |
| 3035975 | Microscopic observation [Identifier] in Neck mass fine needle aspirate by Cyto stain | LOINC | TRUE |  | 0.666 | 0 |
| 3004993 | Microscopic observation [Identifier] in Superficial tissue fine needle aspirate by Cyto stain | LOINC | TRUE |  | 0.659 | 0 |
| 3037444 | Microscopic observation [Identifier] in Abdomen fine needle aspirate by Cyto stain | LOINC | TRUE |  | 0.656 | 0 |
| 3008853 | Microscopic observation [Identifier] in Thyroid fine needle aspirate by Cyto stain | LOINC | TRUE |  | 0.654 | 0 |
| 3014500 | Microscopic observation [Identifier] in Deep tissue fine needle aspirate by Cyto stain | LOINC | TRUE |  | 0.653 | 0 |
| 3051017 | Cytology report of Thyroid fine needle aspirate Cyto stain | LOINC | TRUE |  | 0.653 | 3,740 |
| 3019701 | Microscopic observation [Identifier] in Lymph node fine needle aspirate by Cyto stain | LOINC | TRUE |  | 0.651 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2061 | p-tpoab | iu/ml | iu/ml | 66 | 63 | 1% | name+unit+values | 0 | [9, 11, 17, 27, 49, 78, 117, 190, 317] | AF[0,34] | N[14];A[27];H[16] | P -Tyreoideaperoksidaasi, vasta-aineet | Plasma |  | Thyroperoxidase Ab [Units/volume] in Serum or Plasma |
| 2062 | p-tpoab | u/ml | u/ml | 3226 | 2734 | 42% | name+unit+values | 15.16 | [11, 16, 20, 31, 57, 98, 152, 232, 340] | AF[0,33.52] AM[0,33.77] MF[0,34] | N[203];A[1209];H[392] | P -Tyreoideaperoksidaasi, vasta-aineet | Plasma |  | Thyroperoxidase Ab [Units/volume] in Serum or Plasma |
| 2063 | p-tpoab |  |  | 4413 | 3875 | 57% | name+values | 82.08 | [7, 8, 10, 11, 13, 16, 36, 91, 229] | AF[0,34] AM[0,34] MF[0,34] MM[0,34] | N[909];A[353];H[29] | P -Tyreoideaperoksidaasi, vasta-aineet | Plasma |  | Thyroperoxidase Ab [Units/volume] in Serum or Plasma |
| 2064 | s-adrab | titre | titre | 81 | 63 | 13% | name+unit | 8.64 |  |  | A[25];H[29] | S -Lisämunuainen, vasta-aineet | Serum |  | Adrenal gland Ab [Titer] in Serum |
| 2065 | s-adrab |  |  | 538 | 480 | 87% | name | 100 |  |  | N[137] | S -Lisämunuainen, vasta-aineet | Serum |  | Adrenal gland Ab [Presence] in Serum |
| 2066 | s-aqp4ab |  |  | 999 | 867 | 97% | name | 100 |  |  | N[337] | S -Akvaporiini 4, vasta-aineet (Neuromyelitis optica’n diagnostiikka) | Serum |  | Aquaporin 4 Ab [Presence] in Serum |
| 2067 | s-ccpab | eliau/ml | eliau/ml | 5660 | 5286 | 5% | name+unit+values | 0 | [0.6, 0.7, 0.9, 1, 1.1, 1.2, 1.4, 1.7, 2.3] | AF[,7] AM[,7] | N[31];H[200] | S -Sitrulliinipeptidi, vasta-aineet | Serum |  | Cyclic citrullinated peptide Ab [Units/volume] in Serum |
| 2068 | s-ccpab | u/ml | u/ml | 40167 | 31859 | 38% | name+unit+values | 0.05 | [0.6, 0.8, 0.9, 1, 1.2, 1.3, 1.6, 2.1, 16] | AF[0.24,7] AM[0.23,7] MF[0.34,7] MM[0.33,6.99] | N[9999];A[3366];H[1535] | S -Sitrulliinipeptidi, vasta-aineet | Serum |  | Cyclic citrullinated peptide Ab [Units/volume] in Serum |
| 2069 | s-ccpab |  |  | 58708 | 47264 | 56% | name | 100 |  | AF[0.2,7.01] AM[0.18,7.02] MF[0.2,7.12] MM[0,7] | N[19815];A[3708];H[522] | S -Sitrulliinipeptidi, vasta-aineet | Serum |  | Cyclic citrullinated peptide Ab [Units/volume] in Serum |
| 2070 | s-cnab |  |  | 872 | 800 | 100% | name | 100 |  |  | N[20] | S -Neuronaaliset vasta-aineet | Serum |  | Neuronal nuclear Ab [Presence] in Serum |
| 2071 | s-gadab | iu/ml | iu/ml | 1838 | 1679 | 20% | name+unit+values | 0.44 | [1, 1, 1, 1, 1, 3, 22.8, 71.4, 233] | AF[0,9.11] AM[0,9.63] MF[,10] MM[,10] | N[79];A[408];H[218] | S -Glutamaattidekarboksylaasi (GAD), vasta-aineet | Serum |  | Glutamate decarboxylase Ab [Units/volume] in Serum |
| 2072 | s-gadab | u/l | u/l | 8 | 7 | 0% | name+unit | 0 |  |  | A[8] | S -Glutamaattidekarboksylaasi (GAD), vasta-aineet | Serum |  | Glutamate decarboxylase Ab [Units/volume] in Serum |
| 2073 | s-gadab | u/ml | u/ml | 25 | 23 | 0% | name+unit | 0 |  | AM[0,2.99] | N[8];H[6] | S -Glutamaattidekarboksylaasi (GAD), vasta-aineet | Serum |  | Glutamate decarboxylase Ab [Units/volume] in Serum |
| 2074 | s-gadab |  |  | 7001 | 6361 | 75% | name+values | 86.83 | [0.1, 0.1, 0.23, 1, 1, 1, 1, 5, 55] | AF[0,9.17] AM[0,9.14] MF[,10] MM[,10] | N[2625];A[326];H[99] | S -Glutamaattidekarboksylaasi (GAD), vasta-aineet | Serum |  | Glutamate decarboxylase Ab [Units/volume] in Serum |
| 2075 | s-ia2ab |  |  | 440 | 419 | 85% | name | 96.36 |  | AM[,15] | N[143];A[28];H[10] | S -IA2-vasta-aineet | Serum |  | Islet antigen 2 Ab [Units/volume] in Serum |
| 2076 | s-if-ab | au/ml | au/ml | 20 | 20 | 100% | name+unit | 0 |  |  | N[11] |  | Serum | Antibodies | Intrinsic factor Ab [Units/volume] in Serum |
| 2077 | s-ihotab | titre | titre | 423 | 252 | 11% | name+unit+values | 0.24 | [10, 40, 50, 80, 200, 200, 200, 1280, 1280] | AF[,10] AM[,10] | N[8];A[237];H[132] | S -Ihon epiteelin tyvikalvon vasta-aineet | Serum |  | Basement membrane zone Ab.IgG [Titer] in Serum |
| 2078 | s-ihotab |  |  | 3383 | 2776 | 89% | name | 99.02 |  | AF[0,10] AM[0,10] | N[989];A[36];H[26] | S -Ihon epiteelin tyvikalvon vasta-aineet | Serum |  | Basement membrane zone Ab.IgG [Titer] in Serum |
| 2079 | s-ihovab | titre | titre | 326 | 249 | 9% | name+unit+values | 0 | [10, 10, 40, 40, 50, 50, 80, 200, 200] | AF[0,10] AM[,10] | N[10];A[174];H[69] | S -Ihon epiteelin väliaineen vasta-aineet | Serum |  | Intercellular substance Ab.IgG [Titer] in Serum |
| 2080 | s-ihovab |  |  | 3380 | 2701 | 91% | name | 99.32 |  | AF[0,10] AM[0,10] | N[1053];A[15] | S -Ihon epiteelin väliaineen vasta-aineet | Serum |  | Intercellular substance Ab.IgG [Titer] in Serum |
| 2081 | s-jcvab |  |  | 1753 | 649 | 100% | name | 100 |  |  | N[545];A[109] | S -JC-virus, vasta-aineet | Serum |  | JC virus Ab [Presence] in Serum |
| 2082 | s-lkmab | titre | titre | 13 | 13 | 0% | name+unit | 100 |  |  |  | S -Maksa- ja munuaismikrosomi, vasta-aineet | Serum |  | Liver+Kidney microsome Ab [Titer] in Serum |
| 2083 | s-lkmab |  |  | 6436 | 4911 | 100% | name | 100 |  | AF[0,10.22] AM[,10.05] MF[,10] MM[,10] | N[2468] | S -Maksa- ja munuaismikrosomi, vasta-aineet | Serum |  | Liver+Kidney microsome Ab [Units/volume] in Serum |
| 2084 | s-magab | u/ml | u/ml | 43 | 15 | 14% | name+unit | 0 |  |  |  | S -Myeliiniin assosioituva glykoproteiini, vasta-aineet | Serum |  | Myelin associated glycoprotein Ab [Units/volume] in Serum |
| 2085 | s-magab |  |  | 270 | 229 | 86% | name | 100 |  | AF[,1000] | N[71];A[11] | S -Myeliiniin assosioituva glykoproteiini, vasta-aineet | Serum |  | Myelin associated glycoprotein Ab [Titer] in Serum |
| 2086 | s-mogab |  |  | 591 | 518 | 97% | name | 100 |  |  | N[290] | S -Myeliinioligodendrosyyttiglykoproteiini, vasta-aineet | Serum |  | Myelin oligodendrocyte glycoprotein Ab [Presence] in Serum |
| 2087 | s-mpo-ab |  |  | 10 | 6 | 100% | name | 100 |  |  |  |  | Serum | Antibodies | Myeloperoxidase Ab [Units/volume] in Serum |
| 2088 | s-mpoab | iu/ml | iu/ml | 301 | 73 | 3% | name+unit+values | 0 | [1, 3.9, 5.5, 8, 12, 17, 22, 35, 66] | AF[,3.5] AM[,3.5] | A[225];H[25] | S -Myeloperoksidaasi, vasta-aineet | Serum |  | Myeloperoxidase Ab [Units/volume] in Serum |
| 2089 | s-mpoab | u/ml | u/ml | 585 | 113 | 5% | name+unit+values | 11.28 | [5, 6.8, 8.9, 11, 15, 21, 29, 40, 60] | AF[0,3.5] AM[0,3.5] | A[495];H[20] | S -Myeloperoksidaasi, vasta-aineet | Serum |  | Myeloperoxidase Ab [Units/volume] in Serum |
| 2090 | s-mpoab |  |  | 10154 | 7435 | 91% | name+values | 98.76 | [3.1, 3.9, 4.5, 5.4, 6.8, 8, 9.9, 14, 28] | AF[0,3.5] AM[0,3.5] MF[0,3.5] MM[0,3.5] | N[949];A[132] | S -Myeloperoksidaasi, vasta-aineet | Serum |  | Myeloperoxidase Ab [Units/volume] in Serum |
| 2091 | s-myosab |  |  | 2991 | 2687 | 100% | name | 100 |  |  | N[386];A[19] | S -Myosiittitutkimus, vasta-aineet | Serum |  | Myositis antibodies panel - Serum |
| 2092 | s-plasab |  |  | 57 | 56 | 100% | name | 100 |  |  | N[9] | S -Plasmodium, vasta-aineet | Serum |  | Plasmodium Ab [Presence] in Serum |
| 2093 | s-psolab | titre | titre | 58 | 56 | 10% | name+unit | 1.72 |  | AF[,20] | A[43] | S -Parietaalisolu, vasta-aineet | Serum |  | Parietal cell Ab [Titer] in Serum |
| 2094 | s-psolab | u/ml | u/ml | 46 | 43 | 8% | name+unit | 0 |  |  | A[20];H[26] | S -Parietaalisolu, vasta-aineet | Serum |  | Parietal cell Ab [Units/volume] in Serum |
| 2095 | s-sm-ab | u/ml | u/ml | 8 | 8 | 14% | name+unit | 0 |  |  |  |  | Serum | Antibodies | Smith extractable nuclear Ab [Units/volume] in Serum |
| 2096 | s-sm-ab |  |  | 49 | 49 | 86% | name | 100 |  |  |  |  | Serum | Antibodies | Smith extractable nuclear Ab [Units/volume] in Serum |
| 2097 | s-smab | u/ml | u/ml | 1694 | 1218 | 9% | name+unit+values | 0.12 | [1, 1, 1, 1.5, 2, 2, 2.2, 3, 11] | AF[0,7] AM[0,7] | N[178];A[176];H[37] | S -Sm (Smith), vasta-aineet | Serum |  | Smith extractable nuclear Ab [Units/volume] in Serum |
| 2098 | s-smab |  |  | 16315 | 13174 | 91% | name+values | 96.45 | [1, 1, 1.2, 1.4, 1.7, 2, 2, 2.8, 4] | AF[0,7] AM[0,7] MF[,7] MM[,7] | N[4079];A[43] | S -Sm (Smith), vasta-aineet | Serum |  | Smith extractable nuclear Ab [Units/volume] in Serum |
| 2099 | s-tpo-ab | iu/ml | iu/ml | 76 | 69 | 25% | name+unit+values | 0 | [6, 15, 35, 45, 96, 153, 276, 494, 946] | AF[,28.66] | A[50] |  | Serum | Antibodies | Thyroperoxidase Ab [Units/volume] in Serum |
| 2100 | s-tpo-ab | u/ml | u/ml | 12 | 11 | 4% | name+unit | 0 |  |  |  |  | Serum | Antibodies | Thyroperoxidase Ab [Units/volume] in Serum |
| 2101 | s-tpo-ab |  |  | 213 | 201 | 71% | name | 82.63 |  | AF[0,27.62] AM[0,28.95] | A[41] |  | Serum | Antibodies | Thyroperoxidase Ab [Units/volume] in Serum |
| 2102 | s-tpoab | iu/ml | iu/ml | 10905 | 9081 | 30% | name+unit+values | 0 | [4, 8.7, 17.6, 35, 52, 100, 190, 350, 630] | AF[0,33.1] AM[0,33.31] MF[,27.97] MM[,26.27] | N[809];A[3876];H[2314] | S -Tyreoideaperoksidaasi, vasta-aineet | Serum |  | Thyroperoxidase Ab [Units/volume] in Serum |
| 2103 | s-tpoab | u/ml | u/ml | 5290 | 4660 | 15% | name+unit+values | 0 | [2, 7.6, 20.4, 32, 37, 47, 90, 214, 478.2] | AF[0,44.91] AM[0,44.98] MF[,46.22] | N[831];A[626];H[1603] | S -Tyreoideaperoksidaasi, vasta-aineet | Serum |  | Thyroperoxidase Ab [Units/volume] in Serum |
| 2104 | s-tpoab |  |  | 19569 | 16959 | 55% | name | 100 |  | AF[0,34.93] AM[0,32.44] MF[0,27.54] MM[,26.71] | N[6258];A[737];H[99] | S -Tyreoideaperoksidaasi, vasta-aineet | Serum |  | Thyroperoxidase Ab [Units/volume] in Serum |
| 2105 | siliab |  |  | 7 | 7 | 100% | name | 100 |  |  |  |  |  |  | Islet cell Ab [Titer] in Serum |
| 2106 | ts-fnab |  |  | 14331 | 11252 | 100% | name | 100 |  |  | N[1461];A[65];AA[461] | Ts-Ohutneulabiopsiatutkimus | Tissue |  | Fine needle aspiration cytology study |

