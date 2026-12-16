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
Here is group 162.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3000208 | Alpha tocopherol [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 1.000 | 1,000 |
| 3013005 | Retinol [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 1.000 | 13,370 |
| 3005772 | Bilirubin.conjugated [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 1.000 | 14,420 |
| 3009035 | Cobalamin (Vitamin B12) [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 1.000 | 175,910 |
| 40764997 | Pyridoxal phosphate [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 1.000 | 28,890 |
| 3028717 | Thiamine [Mass/volume] in Blood | LOINC | TRUE | ug/L | 1.000 | 107,930 |
| 3006653 | Thiamine [Moles/volume] in Blood | LOINC | TRUE | nmol/L | 1.000 | 261,650 |
| 44816932 | Pyridoxal [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.968 | 0 |
| 3006140 | Bilirubin.total [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.956 | 4,943,730 |
| 44787085 | Pyridoxal phosphate [Moles/volume] in Blood | LOINC | TRUE | nmol/L | 0.943 | 0 |
| 46235782 | Bilirubin.total [Moles/volume] in Serum, Plasma or Blood | LOINC | TRUE | umol/L | 0.942 | 0 |
| 3022338 | Retinol [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.940 | 154,780 |
| 3006398 | Tocopherols [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.936 | 11,050 |
| 3033504 | Pyridoxal phosphate [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.934 | 27,790 |
| 40757494 | Bilirubin.total [Moles/volume] in Blood | LOINC | TRUE | umol/L | 0.930 | 494,300 |
| 3049118 | Thiamine.free [Mass/volume] in Blood | LOINC | TRUE | ug/L | 0.930 | 12,430 |
| 3024865 | Alpha tocopherol [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.930 | 107,400 |
| 3011258 | Bilirubin.total [Presence] in Urine | LOINC | TRUE |  | 0.927 | 12,079,710 |
| 44787087 | Thiamine pyrophosphate [Moles/volume] in Blood | LOINC | TRUE | nmol/L | 0.926 | 21,500 |
| 3000593 | Cobalamin (Vitamin B12) [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.921 | 25,971,160 |
| 43054903 | Holo-transcobalamin II [Moles/volume] in Serum | LOINC | TRUE | pmol/L | 0.920 | 0 |
| 40762296 | Gamma tocopherol [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.913 | 1,520 |
| 3019676 | Bilirubin.conjugated [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.909 | 2,341,830 |
| 3032467 | Bilirubin+Urobilinogen [Presence] in Urine | LOINC | TRUE |  | 0.909 | 6,010 |
| 3043995 | Bilirubin.conjugated+indirect [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.909 | 0 |
| 3008819 | Pyridoxal [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.906 | 2,330 |
| 3042585 | Pyridoxine [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.905 | 2,970 |
| 3024120 | Thiamine [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.899 | 103,840 |
| 3023669 | Thiamine [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.897 | 92,560 |
| 647520 | Thiamine [Measurement] in Blood | LOINC | FALSE |  | 0.891 | 0 |
| 1616780 | Bilirubin.total [Moles/volume] in Capillary blood | LOINC | TRUE | umol/L | 0.887 | 0 |
| 3036768 | Bilirubin.total [Moles/volume] in Specimen | LOINC | TRUE | mmol/L | 0.887 | 381,120 |
| 1175191 | Bilirubin.total [Moles/volume] in Venous blood | LOINC | TRUE | umol/L | 0.885 | 0 |
| 40757507 | Cobalamin (Vitamin B12) [Moles/volume] in Body fluid | LOINC | TRUE | umol/L | 0.884 | 0 |
| 3038245 | Bilirubin.conjugated [Moles/volume] in Body fluid | LOINC | TRUE | umol/L | 0.878 | 0 |
| 1175183 | Bilirubin.total [Moles/volume] in Arterial blood | LOINC | TRUE | umol/L | 0.878 | 0 |
| 37473909 | Pyridoxal 5 phosphate molar concentration in plasma | SNOMED | FALSE |  | 0.877 | 0 |
| 3049793 | Tocopherols [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.871 | 3,200 |
| 40761551 | Bilirubin [Presence] in Urine by Confirmatory method | LOINC | TRUE |  | 0.865 | 381,440 |
| 3012310 | Bilirubin.total [Moles/volume] in Body fluid | LOINC | TRUE | mmol/L | 0.865 | 0 |
| 3024128 | Bilirubin.total [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.864 | 239,247,560 |
| 3027515 | Transcobalamin II [Moles/volume] in Serum | LOINC | TRUE | pmol/L | 0.863 | 0 |
| 3022781 | Retinol Free [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.862 | 11,220 |
| 3016773 | Delta tocopherol [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.861 | 0 |
| 3002080 | Retinol [Mass/volume] in Serum or Plasma --pre 5000 units | LOINC | TRUE | mg/L | 0.858 | 0 |
| 3017396 | Urobilin [Presence] in Urine | LOINC | TRUE |  | 0.857 | 0 |
| 44816947 | Pyridoxal phosphate [Moles/volume] in Cerebral spinal fluid | LOINC | TRUE | umol/L | 0.856 | 0 |
| 40759002 | Hydroxocobalamin [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.854 | 0 |
| 3005213 | Thiamine pyrophosphate [Mass/volume] in Serum | LOINC | TRUE | ug/L | 0.852 | 1,270 |
| 40757509 | Cobalamin (Vitamin B12) [Moles/volume] in Urine | LOINC | TRUE | umol/L | 0.851 | 0 |
| 3028638 | Bilirubin.direct [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.851 | 334,670 |
| 3006352 | Retinol [Mass/volume] in Blood | LOINC | TRUE | mg/L | 0.846 | 10,560 |
| 3051447 | Retinyl palmitate [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.846 | 62,880 |
| 40766102 | Gamma tocopherol [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.845 | 26,490 |
| 3020768 | Bilirubin.delta [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.844 | 0 |
| 3034711 | Retinyl esters [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.844 | 0 |
| 3018834 | Bilirubin.total [Presence] in Urine by Test strip | LOINC | TRUE |  | 0.844 | 59,610,140 |
| 3007242 | Bilirubin.indirect [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.844 | 200,610 |
| 3011152 | Cobalamin (Vitamin B12) [Mass/volume] in Blood | LOINC | TRUE | ng/L | 0.841 | 96,780 |
| 3037701 | Pyridoxine [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.840 | 217,850 |
| 3015850 | Thiamine [Presence] in Blood | LOINC | TRUE |  | 0.840 | 16,370 |
| 3013348 | Retinol [Mass/volume] in Serum or Plasma --3 hours post dose | LOINC | TRUE | mg/L | 0.835 | 0 |
| 4077510 | Bilirubin in urine - finding | SNOMED | TRUE |  | 0.834 | 0 |
| 1247087 | Thiamine in whole blood | SNOMED | TRUE |  | 0.833 | 0 |
| 3005244 | Beta+gamma tocopherol [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.833 | 51,260 |
| 3012235 | Retinol [Mass/volume] in Serum or Plasma --6 hours post dose | LOINC | TRUE | mg/L | 0.830 | 0 |
| 3030477 | Bilirubin.total [Presence] in Urine by Automated test strip | LOINC | TRUE |  | 0.827 | 3,677,780 |
| 44816933 | Pyridoxal [Moles/volume] in Cerebral spinal fluid | LOINC | TRUE | umol/L | 0.826 | 0 |
| 37473920 | Pyridoxal 5'-phosphate/pyridoxic acid molar concentration ratio in plasma | SNOMED | FALSE |  | 0.826 | 0 |
| 3043744 | Bilirubin.conjugated+indirect [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.824 | 802,490 |
| 3006096 | Cobalamin (Vitamin B12).unsaturated Binding Capacity [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 0.823 | 2,550 |
| 3046897 | Bilirubin.total [Presence] in Specimen | LOINC | TRUE |  | 0.820 | 7,550 |
| 3021311 | Cobalt [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.820 | 0 |
| 3008002 | Retinoate [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.819 | 0 |
| 3044963 | Bilirubin.total [Presence] in 24 hour Urine by Test strip | LOINC | TRUE |  | 0.818 | 7,100 |
| 3022648 | Aquacobalamin [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.816 | 0 |
| 40757508 | Cobalamin (Vitamin B12) [Mass/volume] in Body fluid | LOINC | TRUE | mg/L | 0.810 | 376,120 |
| 3016360 | Urobilinogen [Presence] in Urine | LOINC | TRUE |  | 0.810 | 7,868,940 |
| 3016724 | Homocysteine [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.809 | 1,050,440 |
| 3009577 | Iron binding capacity [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.808 | 308,110 |
| 40762302 | Transcobalamin I+Transcobalamin III [Moles/volume] in Serum | LOINC | TRUE | pmol/L | 0.807 | 0 |
| 3017647 | Transcobalamin [Mass/volume] in Serum | LOINC | TRUE |  | 0.807 | 0 |
| 4148855 | Vitamin B12 binding capacity measurement | SNOMED | TRUE |  | 0.806 | 39,320 |
| 43054900 | Apo-transcobalamin II [Moles/volume] in Serum | LOINC | TRUE | pmol/L | 0.805 | 0 |
| 43054901 | Apo-transcobalamin I [Moles/volume] in Serum | LOINC | TRUE | pmol/L | 0.803 | 0 |
| 3006844 | Transcobalamin I [Mass/volume] in Serum | LOINC | TRUE |  | 0.793 | 0 |
| 40762341 | Tocopherols/Cholesterol [Molar ratio] in Serum or Plasma | LOINC | TRUE | /10*3 | 0.781 | 0 |
| 3025222 | Cobalamin (Vitamin B12).unsaturated Binding Capacity [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.773 | 15,250 |
| 3002532 | Iron binding capacity.unsaturated [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.758 | 36,850 |
| 4208606 | Measurement of holotranscobalamin concentration | SNOMED | TRUE |  | 0.757 | 0 |
| 37173114 | Unsaturated vitamin B12 binding capacity mass concentration in serum | SNOMED | TRUE |  | 0.751 | 0 |
| 3021044 | Iron binding capacity [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.738 | 14,666,370 |
| 37208929 | Vitamin B12 mass concentration in plasma | SNOMED | TRUE |  | 0.733 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 4558 | fb-b1-vit | nmol/l | nmol/l | 3260 | 2578 | 72% | name+unit+values | 0.06 | [94, 106, 115, 125, 132, 141, 150, 165, 186] | AF[60,230.04] AM[60,230] MF[60,230] MM[60,230] | N[764];A[118];L[9];H[26] | B1-vitamiini | Fasting blood; Foreign body / implant | Vitamin | Thiamine [Moles/volume] in Blood |
| 4559 | fb-b1-vit | ug/l | ug/l | 862 | 721 | 19% | name+unit+values | 0 | [44, 50, 54, 57, 59, 63, 67, 74, 82] | AF[29.43,91.49] AM[30.35,95.66] | N[221];A[52];H[10] | B1-vitamiini | Fasting blood; Foreign body / implant | Vitamin | Thiamine [Mass/volume] in Blood |
| 4560 | fp-b6-vit | nmol/l | nmol/l | 829 | 684 | 61% | name+unit+values | 0.72 | [28, 39, 50, 60, 77, 96, 130, 178, 347] | AF[21.58,122.7] AM[21.31,121.51] | N[223];A[135];L[13];H[117] | fP-B6-vitamiini | Fasting plasma | Vitamin | Pyridoxal phosphate [Moles/volume] in Plasma |
| 4561 | fp-b6-vit |  |  | 539 | 416 | 39% | name+values | 16.51 | [53, 73, 89, 100, 111, 128, 149, 195, 342] | AF[20,120] | N[281];A[91];L[27];H[64] | fP-B6-vitamiini | Fasting plasma | Vitamin | Pyridoxal phosphate [Moles/volume] in Plasma |
| 4562 | fs-a-vit | umol/l | umol/l | 4959 | 2424 | 96% | name+unit+values | 0.06 | [1, 1.2, 1.4, 1.6, 1.76, 1.9, 2.17, 2.4, 2.9] | AF[0.7,4.18] AM[0.71,4.17] | N[2142];A[342];L[49];H[112] | fS-A-vitamiini | Fasting serum | Vitamin | Retinol [Moles/volume] in Serum or Plasma |
| 4563 | fs-a-vit |  |  | 215 | 175 | 4% | name+values | 9.77 | [1, 1.3, 1.5, 1.6, 1.8, 2, 2, 2.3, 2.9] | AF[0.7,4.2] AM[0.7,4.2] | N[10];A[17] | fS-A-vitamiini | Fasting serum | Vitamin | Retinol [Moles/volume] in Serum or Plasma |
| 4564 | fs-b12-vit | pmol/l | pmol/l | 159 | 143 | 100% | name+unit+values | 0 | [219, 270, 317, 351, 378, 408, 477, 565, 684] |  | A[18] |  | Fasting serum | Vitamin | Cobalamin (Vitamin B12) [Moles/volume] in Serum or Plasma |
| 4565 | fs-e-vit | umol/l | umol/l | 4694 | 2299 | 98% | name+unit+values | 0.06 | [15, 19, 22, 24, 26, 28.79, 31, 34, 40] | AF[11.98,37.52] AM[12.02,37.32] | N[1561];A[884];L[39];H[367] | fS-E-Vitamiini | Fasting serum | Vitamin | Alpha tocopherol [Moles/volume] in Serum or Plasma |
| 4566 | fs-e-vit |  |  | 103 | 70 | 2% | name | 29.13 |  | AF[12,37.15] AM[12,37] | A[27] | fS-E-Vitamiini | Fasting serum | Vitamin | Alpha tocopherol [Moles/volume] in Serum or Plasma |
| 4567 | p-b12-bc | pmol/l | pmol/l | 129 | 126 | 64% | name+unit+values | 0 | [48, 59, 64, 73, 83, 88, 97, 108, 119] |  |  |  | Plasma | Binding capacity | Vitamin B12 binding capacity [Moles/volume] in Plasma |
| 4568 | p-b12-bc |  |  | 72 | 71 | 36% | name | 83.33 |  |  | A[13] |  | Plasma | Binding capacity | Vitamin B12 binding capacity [Moles/volume] in Plasma |
| 4569 | p-b12-tc2 | pmol/l | pmol/l | 74 | 68 | 60% | name+unit+values | 6.76 | [37, 49, 59, 69, 75, 84, 93, 105, 111] | AF[35,] AM[35,] |  |  | Plasma |  | Holotranscobalamin [Moles/volume] in Plasma |
| 4570 | p-b12-tc2 |  |  | 50 | 46 | 40% | name | 100 |  | AF[35,] AM[35,] |  |  | Plasma |  | Holotranscobalamin [Moles/volume] in Plasma |
| 4571 | p-b12-vit | pmol/l | pmol/l | 46783 | 30755 | 98% | name+unit+values | 0 | [205, 256, 296, 337, 379, 428, 490, 577, 744] | AF[145.25,561.55] AM[145.14,561.19] MF[144.02,546.32] MM[143.21,541.43] | N[7319];A[8604];L[179];H[2197];HH[450] | P -B-12-Vitamiini | Plasma | Vitamin | Cobalamin (Vitamin B12) [Moles/volume] in Plasma |
| 4572 | p-b12-vit |  |  | 1135 | 1012 | 2% | name | 100 |  | AF[145.84,568.67] AM[145.92,567.98] | N[23];A[619];L[8];H[12];HH[25] | P -B-12-Vitamiini | Plasma | Vitamin | Cobalamin (Vitamin B12) [Moles/volume] in Plasma |
| 4573 | p-bil-kj | umol/l | umol/l | 137438 | 48001 | 91% | name+unit+values | 0.13 | [3, 3, 4, 4, 5, 6, 8, 11, 25] | AF[0.02,5.04] AM[0.02,5.04] MF[0.06,5.06] MM[0.01,5.03] | N[25541];A[38675];H[25057] | P -Bilirubiinikonjugaatit | Plasma | Conjugated | Bilirubin.conjugated [Moles/volume] in Serum or Plasma |
| 4574 | p-bil-kj |  |  | 13749 | 7950 | 9% | name | 100 |  | AF[0.03,5.04] AM[0.01,5.03] MF[0.05,5.07] MM[0.04,5.01] | N[4772];A[468];H[65] | P -Bilirubiinikonjugaatit | Plasma | Conjugated | Bilirubin.conjugated [Moles/volume] in Serum or Plasma |
| 4575 | p-bil-l | umol/l | umol/l | 11 | 8 | 100% | name+unit | 9.09 |  |  |  |  | Plasma |  | Bilirubin.total [Moles/volume] in Plasma |
| 4576 | p-bil-lap | umol/l | umol/l | 1420 | 378 | 36% | name+unit+values | 0 | [6, 13, 43, 67, 93, 127, 164, 200, 241] |  | N[857] |  | Plasma |  | Bilirubin.total [Moles/volume] in Plasma |
| 4577 | p-bil-lap |  |  | 2488 | 159 | 64% | name | 100 |  |  | N[2446] |  | Plasma |  | Bilirubin.total [Moles/volume] in Plasma |
| 4578 | p-bil-vt | umol/l | umol/l | 697 | 139 | 5% | name+unit+values | 0 | [21, 23, 26, 29, 34, 40, 50, 65, 103] | AM[,20] | N[41];H[656] |  | Plasma |  | Bilirubin.total [Moles/volume] in Plasma |
| 4579 | s-b12-akt | pmol/l | pmol/l | 3424 | 1989 | 91% | name+unit+values | 0 | [63, 78, 92, 104, 118, 133, 148, 171, 210] | AF[50,] AM[50,] | A[129] |  | Serum |  | Holotranscobalamin [Moles/volume] in Serum or Plasma |
| 4580 | s-b12-akt |  |  | 325 | 238 | 9% | name | 100 |  | AF[50,] AM[50,] |  |  | Serum |  | Holotranscobalamin [Moles/volume] in Serum or Plasma |
| 4581 | s-b12-tc2 | pmol/l | pmol/l | 246844 | 133495 | 54% | name+unit+values | 0.22 | [52.2, 66, 77, 86.8, 96, 105, 115, 125, 141] | AF[36.77,98911.94] AM[36.82,99055.61] MF[35.41,99999] MM[35.35,] | N[75383];A[5027];L[1929];H[769] | S -B12-vitamiini, transkobalamiini II:een sitoutunut | Serum |  | Holotranscobalamin [Moles/volume] in Serum or Plasma |
| 4582 | s-b12-tc2 |  |  | 206153 | 117024 | 46% | name | 100 |  | AF[36.88,99431.78] AM[37.02,99305.7] MF[35.6,] MM[35.81,] | N[74617];A[176];L[8239];H[21] | S -B12-vitamiini, transkobalamiini II:een sitoutunut | Serum |  | Holotranscobalamin [Moles/volume] in Serum or Plasma |
| 4583 | s-b12-vit | pmol/l | pmol/l | 101930 | 59920 | 97% | name+unit+values | 0.07 | [231, 281, 322, 362, 406, 456, 520, 611, 782] | AF[150.21,605.57] AM[150.22,602.83] MF[146.69,624.22] MM[142.51,635.8] | N[19733];A[16489];AA[30];L[353];H[6530] | S -B12-vitamiini | Serum | Vitamin | Cobalamin (Vitamin B12) [Moles/volume] in Serum or Plasma |
| 4584 | s-b12-vit |  |  | 3375 | 2962 | 3% | name | 100 |  | AF[159.03,632.36] AM[158.31,631.38] | N[61];A[772];L[169];H[92] | S -B12-vitamiini | Serum | Vitamin | Cobalamin (Vitamin B12) [Moles/volume] in Serum or Plasma |
| 4585 | s-b12t-c2 | pmol/l | pmol/l | 132 | 81 | 40% | name+unit+values | 0 | [56.6, 72.5, 83.2, 90.1, 100.9, 108.5, 116.7, 123.7, 134.5] |  | A[7] |  | Serum |  | Holotranscobalamin [Moles/volume] in Serum or Plasma |
| 4586 | s-b12t-c2 |  |  | 200 | 129 | 60% | name | 100 |  |  |  |  | Serum |  | Holotranscobalamin [Moles/volume] in Serum or Plasma |
| 4587 | s-b12vit | pmol/l | pmol/l | 147 | 127 | 100% | name+unit+values | 0 | [201, 244, 289, 330, 359, 427, 505, 594, 877] |  | A[27] |  | Serum |  | Cobalamin (Vitamin B12) [Moles/volume] in Serum or Plasma |
| 4588 | s-b6-vit | nmol/l | nmol/l | 623 | 550 | 95% | name+unit+values | 0 | [39, 61, 76, 88, 102, 119, 148, 202, 338] | AF[49.24,178.28] AM[51,183] | N[86];A[190];H[39] | S -B6-vitamiini | Serum | Vitamin | Pyridoxal phosphate [Moles/volume] in Serum or Plasma |
| 4589 | s-b6-vit |  |  | 35 | 34 | 5% | name | 100 |  |  | A[14] | S -B6-vitamiini | Serum | Vitamin | Pyridoxal phosphate [Moles/volume] in Serum or Plasma |
| 4590 | s-bil-kj | umol/l | umol/l | 4825 | 3815 | 93% | name+unit+values | 0 | [2.2, 3, 3, 3.7, 4, 4.8, 5.4, 6.8, 9] | AF[0,5] AM[0.38,5.01] MF[,5] | N[1074];A[139];H[1390] | S -Bilirubiinikonjugaatit | Serum | Conjugated | Bilirubin.conjugated [Moles/volume] in Serum or Plasma |
| 4591 | s-bil-kj |  |  | 340 | 325 | 7% | name | 100 |  | AF[0,5] AM[0,5] | N[46] | S -Bilirubiinikonjugaatit | Serum | Conjugated | Bilirubin.conjugated [Moles/volume] in Serum or Plasma |
| 4592 | u-bil-o | estimate | estimate | 230 | 30 | 21% | name+unit | 3.04 |  |  |  | U -Bilirubiini (kval) | Urine | Qualitative test (also semi-quantitative) | Bilirubin [Presence] in Urine |
| 4593 | u-bil-o |  |  | 842 | 262 | 79% | name | 100 |  |  | N[126] | U -Bilirubiini (kval) | Urine | Qualitative test (also semi-quantitative) | Bilirubin [Presence] in Urine |

