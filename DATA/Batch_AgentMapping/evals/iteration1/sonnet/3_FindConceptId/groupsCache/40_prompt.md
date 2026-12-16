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
Here is group 40.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 1616780 | Bilirubin.total [Moles/volume] in Capillary blood | LOINC | TRUE | umol/L | 1.000 | 0 |
| 3006140 | Bilirubin.total [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 1.000 | 4,943,730 |
| 3042045 | Bilirubin.total [Moles/volume] in Peritoneal fluid | LOINC | TRUE | umol/L | 1.000 | 0 |
| 3011960 | Natriuretic peptide B [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 1.000 | 6,007,880 |
| 3029187 | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 1.000 | 2,860,760 |
| 46235782 | Bilirubin.total [Moles/volume] in Serum, Plasma or Blood | LOINC | TRUE | umol/L | 0.970 | 0 |
| 3029435 | Natriuretic peptide.B prohormone N-Terminal [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 0.961 | 1,930 |
| 648637 | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Serum, Plasma or Blood by Immunoassay | LOINC | FALSE |  | 0.957 | 0 |
| 42529224 | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | ng/L | 0.955 | 5,650 |
| 42870364 | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Blood by Immunoassay | LOINC | TRUE | ng/L | 0.944 | 4,964,660 |
| 1469712 | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Serum, Plasma or Blood by Rapid immunoassay | LOINC | TRUE | ng/L | 0.941 | 0 |
| 3052295 | Natriuretic peptide B [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 0.941 | 23,020 |
| 3011004 | Bilirubin.total [Mass/volume] in Peritoneal fluid | LOINC | TRUE | mg/L | 0.940 | 11,910 |
| 21492629 | Bilirubin.conjugated [Moles/volume] in Peritoneal fluid | LOINC | TRUE | umol/L | 0.938 | 0 |
| 649308 | Natriuretic peptide.B prohormone N-Terminal [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.935 | 0 |
| 42529225 | Natriuretic peptide.B prohormone N-Terminal [Moles/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | pmol/L | 0.932 | 0 |
| 3031569 | Natriuretic peptide B [Mass/volume] in Blood | LOINC | TRUE | ng/L | 0.929 | 11,995,540 |
| 649470 | Bilirubin.total [Measurement] in Peritoneal fluid | LOINC | FALSE |  | 0.922 | 0 |
| 21492708 | Bilirubin.indirect [Moles/volume] in Peritoneal fluid | LOINC | TRUE | umol/L | 0.921 | 0 |
| 1469767 | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Body fluid by Immunoassay | LOINC | TRUE | ng/L | 0.916 | 0 |
| 40757494 | Bilirubin.total [Moles/volume] in Blood | LOINC | TRUE | umol/L | 0.915 | 494,300 |
| 3024128 | Bilirubin.total [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.905 | 239,247,560 |
| 3036768 | Bilirubin.total [Moles/volume] in Specimen | LOINC | TRUE | mmol/L | 0.902 | 381,120 |
| 646953 | Natriuretic peptide B [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.902 | 0 |
| 3023001 | Base excess in Mixed venous blood by calculation | LOINC | TRUE | mmol/L | 0.900 | 275,340 |
| 1175183 | Bilirubin.total [Moles/volume] in Arterial blood | LOINC | TRUE | umol/L | 0.894 | 0 |
| 1469998 | Natriuretic peptide B [Mass/volume] adjusted for eGFR in Serum or Plasma | LOINC | TRUE | ng/L | 0.891 | 0 |
| 1175191 | Bilirubin.total [Moles/volume] in Venous blood | LOINC | TRUE | umol/L | 0.890 | 0 |
| 3002032 | Base excess in Venous blood by calculation | LOINC | TRUE | mmol/L | 0.882 | 1,178,870 |
| 3010329 | Base excess standard in Mixed venous blood by calculation | LOINC | TRUE | mmol/L | 0.881 | 0 |
| 3003129 | Base excess in Capillary blood by calculation | LOINC | TRUE | mmol/L | 0.880 | 420,320 |
| 1092449 | Base excess in Venous cord blood | LOINC | TRUE | mmol/L | 0.879 | 0 |
| 3005772 | Bilirubin.conjugated [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.879 | 14,420 |
| 3041682 | Base deficit in Mixed venous blood | LOINC | TRUE | mmol/L | 0.877 | 0 |
| 43055556 | Base excess.100% oxygenated [Moles/volume] standard in Mixed venous blood by calculation | LOINC | TRUE | mmol/L | 0.876 | 0 |
| 3020768 | Bilirubin.delta [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.873 | 0 |
| 3052927 | Bilirubin.total [Moles/volume] in Cord blood | LOINC | TRUE | umol/L | 0.873 | 0 |
| 40760025 | Bilirubin.direct [Mass/volume] in Peritoneal fluid | LOINC | TRUE | mg/L | 0.873 | 0 |
| 649466 | Bilirubin.total [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.872 | 0 |
| 3027215 | Base excess standard in Venous blood by calculation | LOINC | TRUE | mmol/L | 0.869 | 24,690 |
| 3028638 | Bilirubin.direct [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.868 | 334,670 |
| 3004959 | Base excess in Arterial cord blood by calculation | LOINC | TRUE | mmol/L | 0.867 | 378,200 |
| 3003396 | Base excess in Arterial blood by calculation | LOINC | TRUE | mmol/L | 0.866 | 25,185,360 |
| 43055554 | Base excess.100% oxygenated [Moles/volume] standard in Capillary blood by calculation | LOINC | TRUE | mmol/L | 0.866 | 0 |
| 43055555 | Base excess.100% oxygenated [Moles/volume] standard in Arterial blood by calculation | LOINC | TRUE | mmol/L | 0.865 | 0 |
| 43055557 | Base excess.100% oxygenated [Moles/volume] standard in Venous blood by calculation | LOINC | TRUE | mmol/L | 0.864 | 0 |
| 3026613 | Base excess standard in Capillary blood by calculation | LOINC | TRUE | mmol/L | 0.859 | 34,070 |
| 1616880 | Base excess standard in Arterial cord blood by calculation | LOINC | TRUE | mmol/L | 0.855 | 0 |
| 3012310 | Bilirubin.total [Moles/volume] in Body fluid | LOINC | TRUE | mmol/L | 0.854 | 0 |
| 3004559 | Base deficit in Venous blood | LOINC | TRUE | mmol/L | 0.853 | 232,970 |
| 3021421 | Base excess standard in Arterial blood by calculation | LOINC | TRUE | mmol/L | 0.851 | 142,410 |
| 3007435 | Base excess in Venous cord blood by calculation | LOINC | TRUE | mmol/L | 0.849 | 114,250 |
| 1616406 | Base excess standard in Central venous blood by calculation | LOINC | TRUE | mmol/L | 0.848 | 0 |
| 3020320 | Base excess in Cord blood by calculation | LOINC | TRUE | mmol/L | 0.847 | 86,050 |
| 1616418 | Base excess standard in Venous cord blood by calculation | LOINC | TRUE | mmol/L | 0.842 | 0 |
| 3012501 | Base excess in Blood by calculation | LOINC | TRUE | mmol/L | 0.840 | 2,510,070 |
| 46236152 | Bilirubin [Presence] in Peritoneal fluid | LOINC | TRUE |  | 0.835 | 0 |
| 3019199 | Base deficit in Capillary blood | LOINC | TRUE | mmol/L | 0.830 | 216,190 |
| 3028833 | Bilirubin.total [Mass/volume] in Blood | LOINC | TRUE | mg/L | 0.829 | 5,693,580 |
| 1616922 | Base excess in Central venous blood by calculation | LOINC | TRUE | mmol/L | 0.825 | 0 |
| 3023548 | Base deficit in Arterial blood | LOINC | TRUE | mmol/L | 0.825 | 3,191,980 |
| 3033811 | Base deficit in Arterial cord blood | LOINC | TRUE | mmol/L | 0.825 | 100,260 |
| 1617144 | Base excess standard in Cord blood by calculation | LOINC | TRUE | mmol/L | 0.823 | 0 |
| 4030916 | Base excess | SNOMED | TRUE |  | 0.808 | 0 |
| 3013272 | Bilirubin.total [Mass/volume] in Pleural fluid | LOINC | TRUE | mg/L | 0.806 | 0 |
| 3030537 | Base excess in Capillary blood from Fetus by calculation | LOINC | TRUE | mmol/L | 0.806 | 0 |
| 3018759 | Base deficit in Venous cord blood | LOINC | TRUE | mmol/L | 0.806 | 3,880 |
| 3031313 | Bilirubin.total [Mass/volume] in Pericardial fluid | LOINC | TRUE | mg/L | 0.797 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1022 | -bil | umol/l | umol/l | 453 | 284 | 82% | name+unit+values | 0 | [8, 11, 18, 25, 36, 52, 90, 156, 425] |  | N[149] | -Bilirubiini |  |  | Bilirubin.total [Moles/volume] in Serum or Plasma |
| 1023 | -bnp | ng/l | ng/l | 43 | 15 | 100% | name+unit | 0 |  |  | A[29] |  |  |  | Natriuretic peptide B [Mass/volume] in Serum or Plasma |
| 1024 | ab-be | mmol/l | mmol/l | 412646 | 49343 | 98% | name+unit+values | 0 | [-5.1, -2.9, -1.6, -0.6, 0.4, 1.3, 2.4, 3.7, 5.8] | AF[-2.48,2.48] AM[-2.48,2.48] MF[-2.94,2.05] MM[-2.93,2.07] | N[135778];A[76456];L[52005];LL[8];H[78847];HH[137] | aBE-emäsylimäärä | Arterial blood |  | Base excess [Moles/volume] in Arterial blood |
| 1025 | ab-be |  |  | 6985 | 2241 | 2% | name | 100 |  | AF[-2.53,2.53] AM[-2.52,2.53] | N[49];A[3389] | aBE-emäsylimäärä | Arterial blood |  | Base excess [Moles/volume] in Arterial blood |
| 1026 | as-bil | umol/l | umol/l | 27 | 25 | 79% | name+unit | 0 |  |  |  |  | Ascitic fluid |  | Bilirubin.total [Moles/volume] in Peritoneal fluid |
| 1027 | as-bil |  |  | 7 | 7 | 21% | name | 100 |  |  |  |  | Ascitic fluid |  | Bilirubin.total [Moles/volume] in Peritoneal fluid |
| 1028 | b-be | mmol/l | mmol/l | 36182 | 9297 | 98% | name+unit+values | 1.76 | [-5.1, -3, -1.5, -0.4, 0.6, 1.6, 2.8, 4.4, 7.1] | AF[-3,3] AM[-3,3] MF[-3,3] MM[-3,3] | A[16908] |  | Blood |  | Base excess [Moles/volume] in Blood |
| 1029 | b-be |  |  | 657 | 509 | 2% | name | 100 |  | AF[-3,3] AM[-3,3] MM[-3,3] |  |  | Blood |  | Base excess [Moles/volume] in Blood |
| 1030 | cb-be | mmol/l | mmol/l | 101016 | 25864 | 99% | name+unit+values | 0 | [-4.8, -2.7, -1.3, -0.3, 0.6, 1.5, 2.6, 4, 6.5] | AF[-2.61,2.61] AM[-2.6,2.6] MF[-2.94,2.09] MM[-2.93,2.09] | N[3342];A[45865];L[1783];H[2997] | cBE-emäsylimäärä | Capillary blood |  | Base excess [Moles/volume] in Capillary blood |
| 1031 | cb-be |  |  | 1262 | 1032 | 1% | name | 100 |  | AF[-2.93,2.93] AM[-2.94,2.94] MF[-2.59,2.59] MM[-2.62,2.6] | N[12];A[74] | cBE-emäsylimäärä | Capillary blood |  | Base excess [Moles/volume] in Capillary blood |
| 1032 | cb-bil | umol/l | umol/l | 331 | 151 | 7% | name+unit+values | 0 | [11, 20, 22, 26, 33, 45, 104, 156, 214] |  |  | cB-Bilirubiini | Capillary blood |  | Bilirubin.total [Moles/volume] in Capillary blood |
| 1033 | cb-bil |  |  | 4257 | 1921 | 93% | name | 100 |  |  | N[6] | cB-Bilirubiini | Capillary blood |  | Bilirubin.total [Moles/volume] in Capillary blood |
| 1034 | mb-be | mmol/l | mmol/l | 2349 | 150 | 75% | name+unit+values | 0 | [-4.6, -3.1, -1.9, -0.8, 0.2, 0.7, 1.3, 2.2, 3.6] |  | N[153] |  |  |  | Base excess [Moles/volume] in Mixed venous blood |
| 1035 | p-bil | umol/l | umol/l | 1529325 | 232829 | 97% | name+unit+values | 0.08 | [5, 6, 7, 8, 9, 11, 13, 17, 25] | AF[2.59,21.85] AM[2.58,21.79] MF[2.1,20.92] MM[1.74,20.66] | N[365773];A[158974];L[7781];H[69073];HH[556] | P -Bilirubiini | Plasma |  | Bilirubin.total [Moles/volume] in Serum or Plasma |
| 1036 | p-bil |  |  | 52876 | 22435 | 3% | name | 100 |  | AF[2.78,21.87] AM[2.66,22.04] MF[2.86,20.84] MM[2,21] | N[10122];A[4713];L[328] | P -Bilirubiini | Plasma |  | Bilirubin.total [Moles/volume] in Serum or Plasma |
| 1037 | p-bnp | ng/l | ng/l | 94632 | 31491 | 94% | name+unit+values | 0 | [20, 37, 59, 89.3, 133, 197, 292, 461, 888] | AF[0,76.51] AM[0,73.02] MF[,40.15] MM[,44.01] | N[1782];A[56636];AA[8];H[6037] | P -Natriureettinen peptidi, B-tyypin (32-) | Plasma |  | Natriuretic peptide B [Mass/volume] in Serum or Plasma |
| 1038 | p-bnp | ng/ml | ng/ml | 14 | 14 | 0% | name+unit | 21.43 |  | AF[,100] AM[,100] | A[7] | P -Natriureettinen peptidi, B-tyypin (32-) | Plasma |  | Natriuretic peptide B [Mass/volume] in Serum or Plasma |
| 1039 | p-bnp |  |  | 5670 | 3716 | 6% | name | 100 |  | AF[,79.32] AM[,79.35] MF[,48.22] MM[,57.22] | N[54];A[1802];AA[8] | P -Natriureettinen peptidi, B-tyypin (32-) | Plasma |  | Natriuretic peptide B [Mass/volume] in Serum or Plasma |
| 1040 | probnp | ng/l | ng/l | 25 | 9 | 100% | name+unit | 0 |  |  |  |  |  |  | Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Serum or Plasma |
| 1041 | s-bil | umol/l | umol/l | 17836 | 13504 | 99% | name+unit+values | 0 | [5.6, 7, 8, 9, 10, 11.5, 13.1, 16, 22.3] | AF[5,24.99] AM[5,25] MF[5,25] | N[6198];A[354];L[822];H[1077] | S -Bilirubiini | Serum |  | Bilirubin.total [Moles/volume] in Serum or Plasma |
| 1042 | s-bil |  |  | 195 | 179 | 1% | name | 83.59 |  | AF[5,24.91] AM[5,25] | A[12];L[89] | S -Bilirubiini | Serum |  | Bilirubin.total [Moles/volume] in Serum or Plasma |
| 1043 | ua-be |  | mmol/l | 329 | 319 | 73% | name+unit+values | 2.74 | [-8.1, -6.7, -5.7, -4.6, -3.7, -2.8, -2.2, -1.6, -0.9] |  |  |  | Umbilical artery blood |  | Base excess [Moles/volume] in Umbilical cord arterial blood |
| 1044 | ua-be | mmol/l | mmol/l | 120 | 119 | 27% | name+unit+values | 0 | [-8.5, -5.7, -4.3, -3, -1.6, -0.5, 0.2, 0.5, 1.5] |  | N[62] |  | Umbilical artery blood |  | Base excess [Moles/volume] in Umbilical cord arterial blood |
| 1045 | vb-be | mmol/l | mmol/l | 181353 | 41795 | 99% | name+unit+values | 0 | [-5.1, -2.9, -1.5, -0.4, 0.5, 1.4, 2.3, 3.4, 5.2] | AF[-2.56,2.56] AM[-2.56,2.56] MF[-2.95,2.06] MM[-2.95,2.07] | N[33676];A[48058];L[16113];LL[58];H[24022];HH[153] | vBE-emäsylimäärä | Venous blood |  | Base excess [Moles/volume] in Venous blood |
| 1046 | vb-be |  |  | 1969 | 1417 | 1% | name | 100 |  | AF[-2.94,2.94] AM[-2.93,2.93] MM[-2.94,2.71] | N[123];A[292] | vBE-emäsylimäärä | Venous blood |  | Base excess [Moles/volume] in Venous blood |

