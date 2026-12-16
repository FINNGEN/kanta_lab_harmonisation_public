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
Here is group 164.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3024390 | 25-hydroxyvitamin D3 [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 1.000 | 14,300 |
| 3051659 | 25-hydroxyvitamin D2 [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 1.000 | 0 |
| 3029790 | Creatine kinase.MB [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 1.000 | 756,270 |
| 3005785 | Creatine kinase.MB [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 1.000 | 8,158,990 |
| 3048863 | Creatine kinase.MB/Creatine kinase.total [Ratio] in Serum or Plasma | LOINC | TRUE | % | 1.000 | 91,670 |
| 40771025 | 25-Hydroxyvitamin D3+25-Hydroxyvitamin D2 [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.989 | 340,880 |
| 3007220 | Creatine kinase [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.964 | 25,107,120 |
| 42529209 | Creatine kinase.MB [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | ug/L | 0.947 | 957,450 |
| 649335 | Creatine kinase.MB [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.940 | 0 |
| 3033236 | Creatine kinase.MB [Mass/volume] in Blood | LOINC | TRUE | ug/L | 0.940 | 12,645,080 |
| 40765040 | 25-Hydroxyvitamin D3+25-Hydroxyvitamin D2 [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.935 | 12,297,920 |
| 3020059 | Calcium [Moles/volume] corrected for albumin in Serum or Plasma | LOINC | TRUE | mmol/L | 0.934 | 2,606,180 |
| 3006044 | Creatine kinase.total/Creatine kinase.MB [Enzymatic activity ratio] in Serum or Plasma | LOINC | TRUE | 1 | 0.934 | 268,020 |
| 3016070 | Creatine kinase.MB [Enzymatic activity/volume] in Serum or Plasma by Electrophoresis | LOINC | TRUE | U/L | 0.934 | 42,220 |
| 3008994 | Creatine kinase.BB [Enzymatic activity/volume] in Serum or Plasma by Electrophoresis | LOINC | TRUE | U/L | 0.932 | 10,080 |
| 40765038 | 1,25-Dihydroxyvitamin D [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.928 | 523,770 |
| 3049536 | 25-hydroxyvitamin D2 [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.927 | 446,260 |
| 1469740 | 24,25-dihydroxyvitamin D3+24,25-dihydroxyvitamin D2 [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.925 | 0 |
| 3020149 | 25-hydroxyvitamin D3 [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.924 | 36,451,450 |
| 3016913 | Creatine kinase.MM [Enzymatic activity/volume] in Serum or Plasma by Electrophoresis | LOINC | TRUE | U/L | 0.923 | 10,080 |
| 3016311 | Creatine kinase.MB/Creatine kinase.total in Serum or Plasma | LOINC | TRUE | % | 0.921 | 829,190 |
| 3048150 | Creatine kinase.MB [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.920 | 2,250 |
| 42529188 | 25-Hydroxyvitamin D3+25-Hydroxyvitamin D2 [Moles/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | nmol/L | 0.920 | 0 |
| 3015531 | Creatine kinase.macromolecular [Enzymatic activity/volume] in Serum or Plasma | LOINC | TRUE | U/L | 0.909 | 0 |
| 40765039 | 1,25-Dihydroxyvitamin D2 [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.905 | 448,160 |
| 3965683 | Creatine kinase.MB [Moles/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | mmol/L | 0.902 | 0 |
| 40760678 | 25-hydroxyvitamin D3 [Moles/volume] in Serum or Plasma --pre dose calcium | LOINC | TRUE | nmol/L | 0.900 | 0 |
| 646074 | 25-Hydroxyvitamin D3+25-Hydroxyvitamin D2 [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.899 | 0 |
| 3030282 | Creatine kinase.total/Creatine kinase.MB [Enzymatic activity ratio] in Blood | LOINC | TRUE | 1 | 0.893 | 0 |
| 3046609 | Cholecalciferol (Vit D3) [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.893 | 0 |
| 3011391 | Calcitriol [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 0.890 | 423,790 |
| 649454 | 25-hydroxyvitamin D3 [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.890 | 0 |
| 3004064 | Calcium [Moles/volume] corrected for total protein in Serum or Plasma | LOINC | TRUE | mmol/L | 0.886 | 439,500 |
| 3051595 | Calciferol (Vit D2) [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 0.886 | 1,960 |
| 3008558 | Creatine kinase.MM/Creatine kinase.total in Serum or Plasma | LOINC | TRUE | % | 0.885 | 5,890 |
| 3047107 | Calcium [Mass/volume] corrected for albumin in Serum or Plasma | LOINC | TRUE | mg/L | 0.884 | 734,480 |
| 3015040 | Creatine kinase.BB/Creatine kinase.total in Serum or Plasma | LOINC | TRUE | % | 0.883 | 8,830 |
| 40760679 | 25-hydroxyvitamin D3 [Moles/volume] in Serum or Plasma --2 hours post dose calcium | LOINC | TRUE | nmol/L | 0.881 | 0 |
| 648986 | Creatine kinase.MM [Enzymatic activity/volume] in DBS | LOINC | FALSE |  | 0.878 | 0 |
| 36659751 | 24,25-dihydroxyvitamin D3+24,25-dihydroxyvitamin D2 [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.877 | 0 |
| 3025909 | Creatine kinase.MB/Creatine kinase.total in Serum or Plasma by calculation | LOINC | TRUE | % | 0.875 | 2,001,260 |
| 3023980 | Creatine kinase [Enzymatic activity/volume] in Body fluid | LOINC | TRUE | U/L | 0.871 | 85,240 |
| 40760681 | 25-hydroxyvitamin D3 [Moles/volume] in Serum or Plasma --1 hour post dose calcium | LOINC | TRUE | nmol/L | 0.863 | 0 |
| 3007150 | Creatine kinase.MB/Creatine kinase.total in Serum or Plasma by Electrophoresis | LOINC | TRUE | % | 0.856 | 82,850 |
| 40762242 | Creatine kinase.macromolecular [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.850 | 0 |
| 37208555 | Creatine kinase enzyme activity in serum | SNOMED | TRUE |  | 0.848 | 0 |
| 3044881 | Creatine kinase [Presence] in Body fluid | LOINC | TRUE |  | 0.843 | 0 |
| 3032782 | Calcium.ionized/Calcium.total corrected for albumin in Serum or Plasma | LOINC | TRUE | % | 0.839 | 0 |
| 3015377 | Calcium [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.839 | 6,801,420 |
| 3027227 | Creatine kinase.BB/Creatine kinase.total in Serum or Plasma by Electrophoresis | LOINC | TRUE | % | 0.837 | 81,190 |
| 3049461 | Calcium [Moles/volume] corrected for total protein in Blood | LOINC | TRUE | mmol/L | 0.832 | 0 |
| 3030597 | Calcium [Mass/volume] corrected for total protein in Serum or Plasma | LOINC | TRUE | mg/L | 0.831 | 0 |
| 43055399 | Creatine kinase.BB/Creatine kinase.total [Pure catalytic fraction] in Serum or Plasma by Electrophoresis | LOINC | TRUE |  | 0.826 | 0 |
| 3017761 | Creatine kinase isoenzymes [Interpretation] in Serum or Plasma | LOINC | TRUE |  | 0.814 | 152,760 |
| 3007393 | Calcium/Albumin [Mass Ratio] in Serum or Plasma | LOINC | TRUE |  | 0.807 | 26,150 |
| 3021347 | Calcium.ionized [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.794 | 1,440,160 |
| 3032710 | Calcium.ionized/Calcium.total corrected for albumin in Blood | LOINC | TRUE | % | 0.792 | 28,980 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 4632 | fp-ca-albk |  |  | 38 | 35 | 63% | name | 0 |  |  |  |  | Fasting plasma |  | Calcium.albumin corrected [Moles/volume] in Serum or Plasma |
| 4633 | p-ca-albk | mmol/l | mmol/l | 184971 | 69034 | 84% | name+unit+values | 0 | [2.33, 2.38, 2.41, 2.44, 2.47, 2.5, 2.53, 2.57, 2.63] | AF[2.15,2.52] AM[2.15,2.52] MF[2.17,2.61] MM[2.15,2.62] | N[32412];A[26508];L[389];H[34840];HH[195] | P -Kalsium, albumiinikorjattu | Plasma |  | Calcium.albumin corrected [Moles/volume] in Serum or Plasma |
| 4634 | p-ca-albk |  |  | 36341 | 21592 | 16% | name | 100 |  | AF[2.15,2.52] AM[2.16,2.52] | N[364];A[17];H[6] | P -Kalsium, albumiinikorjattu | Plasma |  | Calcium.albumin corrected [Moles/volume] in Serum or Plasma |
| 4635 | p-ck-mb | u/l | u/l | 109 | 100 | 41% | name+unit+values | 0 | [8, 10, 11, 12, 13, 14, 16, 18, 28] | AF[0,21.36] AM[0,19.62] | N[38];A[11] | P -Kreatiinikinaasi, MB-alayksikkö | Plasma |  | Creatine kinase.MB [Enzymatic activity/volume] in Serum or Plasma |
| 4636 | p-ck-mb | ug/l | ug/l | 27 | 27 | 10% | name+unit | 0 |  | AF[0,5] |  | P -Kreatiinikinaasi, MB-alayksikkö | Plasma |  | Creatine kinase.MB [Mass/volume] in Serum or Plasma |
| 4637 | p-ck-mbm | ug/l | ug/l | 78709 | 33519 | 97% | name+unit+values | 0.02 | [1.1, 1.5, 1.9, 2.2, 2.8, 3.4, 4.4, 7, 17] | AF[0,6.57] AM[0,6.51] MF[0,6.98] MM[0,6.9] | N[3712];A[13638];H[2733];HH[15] | P -Kreatiinikinaasi, MB-alayksikkö, massa | Plasma |  | Creatine kinase.MB [Mass/volume] in Serum or Plasma |
| 4638 | p-ck-mbm |  |  | 2434 | 2050 | 3% | name | 100 |  | AF[0,6.7] AM[0,6.74] MF[0,6.92] MM[0,7] | N[605];A[57] | P -Kreatiinikinaasi, MB-alayksikkö, massa | Plasma |  | Creatine kinase.MB [Mass/volume] in Serum or Plasma |
| 4639 | p-ckmbm | ug/l | ug/l | 372 | 292 | 98% | name+unit+values | 0 | [1, 2, 2, 3, 3, 4, 5, 6, 9] |  | A[94] |  | Plasma |  | Creatine kinase.MB [Mass/volume] in Serum or Plasma |
| 4640 | p-ckmbm |  |  | 9 | 9 | 2% | name | 33.33 |  |  |  |  | Plasma |  | Creatine kinase.MB [Mass/volume] in Serum or Plasma |
| 4641 | p-d-25 | nmol/l | nmol/l | 110291 | 59484 | 99% | name+unit+values | 0 | [48, 58, 65, 72, 79, 86, 94, 105, 122] | AF[49.98,142.44] AM[49.99,74] MF[49.93,] MM[50,] | N[18855];A[9963];L[1018];H[1889] | P -D-vitamiini-25-OH | Plasma |  | 25-Hydroxyvitamin D [Moles/volume] in Serum or Plasma |
| 4642 | p-d-25 |  |  | 1219 | 1140 | 1% | name | 100 |  | AF[49.44,21.33] AM[48.99,36.89] | N[24];A[85];H[8] | P -D-vitamiini-25-OH | Plasma |  | 25-Hydroxyvitamin D [Moles/volume] in Serum or Plasma |
| 4643 | s-ca-albk | mmol/l | mmol/l | 11291 | 8750 | 91% | name+unit+values | 0 | [2.24, 2.28, 2.31, 2.34, 2.37, 2.39, 2.42, 2.45, 2.51] | AF[2.15,2.51] AM[2.15,2.51] | N[5992];A[377];L[69];H[637] | S -Kalsium, albumiinikorjattu | Serum |  | Calcium.albumin corrected [Moles/volume] in Serum or Plasma |
| 4644 | s-ca-albk |  |  | 1063 | 827 | 9% | name | 98.31 |  | AF[2.15,2.51] | N[399];A[15];L[15] | S -Kalsium, albumiinikorjattu | Serum |  | Calcium.albumin corrected [Moles/volume] in Serum or Plasma |
| 4645 | s-ck-b | u/l | u/l | 17 | 17 | 100% | name+unit | 0 |  | AF[0,15] AM[0,15] |  | S -Kreatiinikinaasi, B-alayksikkö | Serum |  | Creatine kinase.B [Enzymatic activity/volume] in Serum or Plasma |
| 4646 | s-ck-bb | u/l | u/l | 62 | 60 | 18% | name+unit+values | 0 | [0, 0, 0, 0, 0, 0, 0, 0, 0] |  |  |  | Serum |  | Creatine kinase.BB [Enzymatic activity/volume] in Serum or Plasma |
| 4647 | s-ck-bb |  |  | 266 | 148 | 78% | name | 94.36 |  |  | N[76] |  | Serum |  | Creatine kinase.BB [Presence] in Serum or Plasma |
| 4648 | s-ck-mb | % | % | 101 | 93 | 25% | name+unit+values | 0 | [1, 1, 1, 2, 2, 2, 3, 4, 6] |  | N[31] | S -Kreatiinikinaasi, MB-alayksikkö | Serum |  | Creatine kinase.MB/Creatine kinase.total [Ratio] in Serum or Plasma |
| 4649 | s-ck-mb | u/l | u/l | 232 | 218 | 58% | name+unit+values | 0 | [0, 0, 2, 3, 4, 5, 6, 8, 12] | AF[0,17.71] | N[47] | S -Kreatiinikinaasi, MB-alayksikkö | Serum |  | Creatine kinase.MB [Enzymatic activity/volume] in Serum or Plasma |
| 4650 | s-ck-mbm | ug/l | ug/l | 44 | 35 | 58% | name+unit | 6.82 |  | AM[0,5.57] | N[11] | S -Kreatiinikinaasi, MB-alayksikkö, massa | Serum |  | Creatine kinase.MB [Mass/volume] in Serum or Plasma |
| 4651 | s-ck-mbm |  |  | 32 | 32 | 42% | name | 37.5 |  |  |  | S -Kreatiinikinaasi, MB-alayksikkö, massa | Serum |  | Creatine kinase.MB [Mass/volume] in Serum or Plasma |
| 4652 | s-ck-mm | u/l | u/l | 172 | 163 | 51% | name+unit+values | 0 | [56, 76, 108, 140, 201, 277, 361, 446, 641] |  | N[33];A[10] |  | Serum |  | Creatine kinase.MM [Enzymatic activity/volume] in Serum or Plasma |
| 4653 | s-ck-mm |  |  | 50 | 38 | 15% | name | 26 |  |  | N[11];A[6] |  | Serum |  | Creatine kinase.MM [Enzymatic activity/volume] in Serum or Plasma |
| 4654 | s-d-1,25 |  |  | 846 | 751 | 13% | name+values | 14.3 | [54, 70, 82, 94, 103, 114, 125, 142, 168] | AF[48.31,190.8] AM[48.13,190.77] | N[46];A[106];L[15] | S -D-vitamiini-1,25-OH | Serum |  | 1,25-Dihydroxyvitamin D [Moles/volume] in Serum or Plasma |
| 4655 | s-d-25 | nmol/l | nmol/l | 441144 | 183517 | 99% | name+unit+values | 0.01 | [47, 56, 63, 70, 76, 83, 90, 101, 117] | AF[50.88,339.15] AM[50.5,346.23] MF[50.07,375] MM[50.01,375] | N[156653];A[27932];L[32700];H[906] | S -D-vitamiini-25-OH | Serum |  | 25-Hydroxyvitamin D [Moles/volume] in Serum or Plasma |
| 4656 | s-d-25 |  |  | 5601 | 4920 | 1% | name | 100 |  | AF[50.09,375] AM[49.94,] MF[50,] MM[50,] | N[98];A[408];L[105] | S -D-vitamiini-25-OH | Serum |  | 25-Hydroxyvitamin D [Moles/volume] in Serum or Plasma |
| 4657 | s-d-25-32 | nmol/l | nmol/l | 1987 | 1223 | 95% | name+unit+values | 0 | [43, 53, 60, 66, 72, 79, 85, 94, 108] | AF[49.98,] AM[50,] MF[50,] MM[50,] | N[246];A[241];L[24];H[14] |  | Serum |  | 25-Hydroxyvitamin D [Moles/volume] in Serum or Plasma |
| 4658 | s-d-25-32 |  |  | 110 | 106 | 5% | name+values | 31.82 | [39, 42, 47, 52, 63, 66, 76, 85, 101] | AF[48.33,] | A[16];H[10] |  | Serum |  | 25-Hydroxyvitamin D [Moles/volume] in Serum or Plasma |
| 4659 | s-d2+d3-25 | nmol/l | nmol/l | 29 | 27 | 66% | name+unit | 0 |  | AF[50,] |  |  | Serum |  | 25-Hydroxyvitamin D2+25-Hydroxyvitamin D3 [Moles/volume] in Serum or Plasma |
| 4660 | s-d2+d3-25 |  |  | 15 | 13 | 34% | name | 100 |  |  |  |  | Serum |  | 25-Hydroxyvitamin D2+25-Hydroxyvitamin D3 [Moles/volume] in Serum or Plasma |
| 4661 | s-d2-25 | nmol/l | nmol/l | 143 | 104 | 23% | name+unit+values | 0 | [10, 11, 12, 14, 16, 18, 21, 26, 34] |  | N[34] | S -D2-vitamiini-25-OH | Serum |  | 25-Hydroxyvitamin D2 [Moles/volume] in Serum or Plasma |
| 4662 | s-d2-25 |  |  | 478 | 342 | 77% | name | 100 |  |  | N[136] | S -D2-vitamiini-25-OH | Serum |  | 25-Hydroxyvitamin D2 [Moles/volume] in Serum or Plasma |
| 4663 | s-d2d3-25 | nmol/l | nmol/l | 30 | 28 | 100% | name+unit | 0 |  |  |  |  | Serum |  | 25-Hydroxyvitamin D2+25-Hydroxyvitamin D3 [Moles/volume] in Serum or Plasma |
| 4664 | s-d3-25 | nmol/l | nmol/l | 2314 | 1510 | 93% | name+unit+values | 0 | [41, 52, 59, 66, 72, 78, 85, 93, 108] |  | N[494] | S -D3-vitamiini-25-OH | Serum |  | 25-Hydroxyvitamin D3 [Moles/volume] in Serum or Plasma |
| 4665 | s-d3-25 |  |  | 184 | 167 | 7% | name+values | 53.26 | [44, 51, 58, 64, 70, 76, 85, 91, 101] | AF[20,100] AM[20,100] |  | S -D3-vitamiini-25-OH | Serum |  | 25-Hydroxyvitamin D3 [Moles/volume] in Serum or Plasma |

