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
Here is group 163.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3021119 | Calcium.ionized [Moles/volume] in Blood | LOINC | TRUE | mmol/L | 1.000 | 5,502,240 |
| 3021347 | Calcium.ionized [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 1.000 | 1,440,160 |
| 3037551 | Cancer Ag 125 [Units/volume] in Serum or Plasma | LOINC | TRUE | [arb'U] | 1.000 | 1,562,240 |
| 3006588 | Cancer Ag 15-3 [Units/volume] in Serum or Plasma | LOINC | TRUE | [arb'U] | 1.000 | 422,700 |
| 3022914 | Cancer Ag 19-9 [Units/volume] in Serum or Plasma | LOINC | TRUE | [arb'U] | 1.000 | 1,531,330 |
| 3028300 | Cannabinoids [Presence] in Urine | LOINC | TRUE |  | 1.000 | 647,870 |
| 3014310 | Cannabinoids [Presence] in Urine by Confirmatory method | LOINC | TRUE |  | 1.000 | 576,000 |
| 723477 | SARS-CoV-2 (COVID-19) Ag [Presence] in Respiratory system specimen by Rapid immunoassay | LOINC | TRUE |  | 0.972 | 3,649,880 |
| 706163 | SARS-CoV-2 (COVID-19) RNA [Presence] in Respiratory system specimen by NAA with probe detection | LOINC | TRUE |  | 0.968 | 16,821,960 |
| 42529200 | Cancer Ag 15-3 [Units/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | [arb'U] | 0.964 | 67,130 |
| 42529199 | Cancer Ag 125 [Units/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | [arb'U] | 0.963 | 177,910 |
| 706170 | SARS-CoV-2 (COVID-19) RNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.958 | 4,132,310 |
| 36033641 | SARS-CoV-2 (COVID-19) Ag [Presence] in Upper respiratory specimen by Rapid immunoassay | LOINC | TRUE |  | 0.956 | 2,410 |
| 40769760 | Cannabinoids synthetic [Presence] in Urine by Confirmatory method | LOINC | TRUE |  | 0.955 | 17,350 |
| 42529201 | Cancer Ag 19-9 [Units/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | [arb'U] | 0.953 | 415,740 |
| 3002368 | Cancer Ag 125 [Units/volume] in Serum or Plasma by Dilution | LOINC | TRUE | [arb'U] | 0.949 | 0 |
| 645470 | Cancer Ag 125 [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.945 | 0 |
| 757685 | SARS-CoV+SARS-CoV-2 (COVID-19) Ag [Presence] in Respiratory system specimen by Rapid immunoassay | LOINC | TRUE |  | 0.944 | 52,460 |
| 645908 | Cancer Ag 15-3 [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.940 | 0 |
| 36031238 | SARS-CoV-2 (COVID-19) RNA [Presence] in Respiratory system specimen by NAA with non-probe detection | LOINC | TRUE |  | 0.940 | 127,870 |
| 3027694 | Calcium.ionized [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.940 | 1,648,920 |
| 3027089 | Cancer Ag 15-3 [Units/volume] in Body fluid | LOINC | TRUE | 10*3.[arb'U]/L | 0.938 | 38,870 |
| 3044331 | Calcium.ionized [Moles/volume] in Arterial blood | LOINC | TRUE | mmol/L | 0.937 | 2,055,570 |
| 3048816 | Calcium.ionized [Moles/volume] adjusted to pH 7.4 in Blood | LOINC | TRUE | mmol/L | 0.937 | 10,440 |
| 3052961 | Cannabinoids [Presence] in Specimen by Confirmatory method | LOINC | TRUE |  | 0.935 | 25,500 |
| 3015774 | Calcium.ionized [Moles/volume] in Serum or Plasma by calculation | LOINC | TRUE | mmol/L | 0.934 | 71,120 |
| 3016431 | Calcium.ionized [Moles/volume] adjusted to pH 7.4 in Serum or Plasma | LOINC | TRUE | mmol/L | 0.932 | 288,870 |
| 3013784 | Calcium.ionized [Moles/volume] in Serum or Plasma by Ion-selective membrane electrode (ISE) | LOINC | TRUE | mmol/L | 0.930 | 42,760 |
| 36032419 | SARS-CoV-2 (COVID-19) Ag [Presence] in Upper respiratory specimen by Immunoassay | LOINC | TRUE |  | 0.928 | 17,080 |
| 3002384 | Cancer Ag 125 [Units/volume] in Body fluid | LOINC | TRUE | 10*3.[arb'U]/L | 0.927 | 144,830 |
| 3036426 | Calcium.ionized [Mass/volume] in Blood | LOINC | TRUE | mg/L | 0.927 | 24,992,550 |
| 647628 | Cannabinoids synthetic [Presence] in Urine | LOINC | FALSE |  | 0.926 | 0 |
| 3020472 | Cancer Ag 19-9 [Units/volume] in Body fluid | LOINC | TRUE | 10*3.[arb'U]/L | 0.924 | 39,160 |
| 3035279 | Calcium.ionized [Moles/volume] in Capillary blood | LOINC | TRUE | mmol/L | 0.922 | 544,330 |
| 647002 | Cancer Ag 19-9 [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.922 | 0 |
| 3033705 | Calcium.ionized [Moles/volume] in Venous blood | LOINC | TRUE | mmol/L | 0.921 | 349,580 |
| 649402 | SARS-CoV-2 (COVID-19) RNA [Presence] in Specimen by NAA with non-probe detection | LOINC | FALSE |  | 0.919 | 0 |
| 647174 | Calcium.ionized [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.913 | 0 |
| 3012131 | Cannabinoids [Mass/volume] in Urine by Confirmatory method | LOINC | TRUE | ug/L | 0.913 | 1,600,880 |
| 3029431 | Calcium.ionized [Moles/volume] in Body fluid | LOINC | TRUE | mmol/L | 0.911 | 0 |
| 586526 | SARS-CoV-2 (COVID-19) RNA [Presence] in Nasopharynx by NAA with probe detection | LOINC | TRUE |  | 0.910 | 134,970 |
| 3007835 | Cancer Ag 125 [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.909 | 19,940 |
| 3003245 | Complement C1 esterase inhibitor [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.906 | 28,390 |
| 3003071 | Tetrahydrocannabinol [Presence] in Urine by Confirmatory method | LOINC | TRUE |  | 0.905 | 18,060 |
| 3006932 | Cannabinoids [Presence] in Urine by Screen method | LOINC | TRUE |  | 0.905 | 20,704,000 |
| 3016361 | Cannabinoids [Presence] in Serum or Plasma by Confirmatory method | LOINC | TRUE |  | 0.904 | 0 |
| 3015377 | Calcium [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.904 | 6,801,420 |
| 3000337 | Cancer Ag 15-3 [Units/volume] in Pleural fluid | LOINC | TRUE | [arb'U]/L | 0.903 | 0 |
| 706160 | SARS-CoV-2 (COVID-19) RdRp gene [Presence] in Respiratory system specimen by NAA with probe detection | LOINC | TRUE |  | 0.903 | 220,570 |
| 706161 | SARS-CoV-2 (COVID-19) N gene [Presence] in Respiratory system specimen by NAA with probe detection | LOINC | TRUE |  | 0.903 | 11,070 |
| 1989343 | Cancer Ag 242 [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[iU]/L | 0.901 | 0 |
| 3031852 | SARS coronavirus RNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.901 | 109,410 |
| 3036477 | Cannabinoids positive [Identifier] in Urine by Confirmatory method | LOINC | TRUE |  | 0.900 | 0 |
| 3965594 | SARS-CoV-2 Ag [Presence] in Nasopharynx by Immunofluorescence | LOINC | TRUE |  | 0.898 | 0 |
| 1616400 | Cancer Ag 15-3 [Units/volume] in Aspirate | LOINC | TRUE | 10*3.[arb'U]/L | 0.897 | 0 |
| 3031327 | Cancer Ag 15-3 [Units/volume] in Peritoneal fluid | LOINC | TRUE | [arb'U]/L | 0.897 | 0 |
| 757677 | SARS-CoV-2 (COVID-19) RNA [Presence] in Nose by NAA with probe detection | LOINC | TRUE |  | 0.896 | 6,690 |
| 706158 | SARS-CoV-2 (COVID-19) RNA panel - Respiratory system specimen by NAA with probe detection | LOINC | TRUE |  | 0.895 | 40,630 |
| 3044042 | Cancer Ag 50 [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[arb'U]/L | 0.895 | 0 |
| 3032223 | Cannabinoids [Presence] in Meconium by Confirmatory method | LOINC | TRUE |  | 0.894 | 0 |
| 3027160 | Cancer Ag 125 [Units/volume] in Pleural fluid | LOINC | TRUE | [arb'U]/L | 0.893 | 0 |
| 3041671 | Calcium.ionized [Moles/volume] adjusted to pH 7.4 in Venous blood | LOINC | TRUE | mmol/L | 0.892 | 0 |
| 40757498 | Calcium.ionized [Moles/volume] in Cord blood | LOINC | TRUE | mmol/L | 0.891 | 0 |
| 3001090 | Cancer Ag 549 [Units/volume] in Serum or Plasma | LOINC | TRUE | [arb'U]/L | 0.889 | 0 |
| 646979 | Cannabinoids [Measurement] in Urine | LOINC | FALSE |  | 0.886 | 0 |
| 3015205 | Calcium.ionized [Moles/volume] in Serum or Plasma --5th specimen post XXX challenge | LOINC | TRUE | mmol/L | 0.884 | 0 |
| 3032226 | Cancer Ag 19-9 [Units/volume] in Peritoneal fluid | LOINC | TRUE | [arb'U]/L | 0.883 | 0 |
| 3028064 | Tetrahydrocannabinol [Presence] in Urine | LOINC | TRUE |  | 0.882 | 1,599,510 |
| 3006742 | Cancer Ag 15-3 [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.881 | 9,160 |
| 3024552 | Cancer Ag 19-9 [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.879 | 90,820 |
| 3031930 | Cancer Ag 15-3 [Units/volume] in Pericardial fluid | LOINC | TRUE | [arb'U]/L | 0.877 | 0 |
| 3037955 | Cannabinoids [Presence] in Blood | LOINC | TRUE |  | 0.875 | 4,140 |
| 3025483 | Cancer Ag 19-9 [Units/volume] in Pleural fluid | LOINC | TRUE | 10*3.[arb'U]/L | 0.874 | 0 |
| 3036758 | Complement C1 esterase inhibitor [Mass/volume] in Body fluid | LOINC | TRUE | mg/L | 0.872 | 0 |
| 3027772 | Cannabinoids [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.869 | 55,780 |
| 43533388 | Cannabinoids [Presence] in Urine by Screen method >50 ng/mL | LOINC | TRUE |  | 0.867 | 371,900 |
| 1617235 | Cancer Ag 19-9 [Units/volume] in Aspirate | LOINC | TRUE | 10*3.[arb'U]/L | 0.867 | 0 |
| 42868626 | Cannabinoids [Presence] in Urine by Screen method >20 ng/mL | LOINC | TRUE |  | 0.865 | 35,110 |
| 1091110 | SARS-CoV+SARS-CoV-2 (COVID-19) Ag [Presence] in Specimen | LOINC | TRUE |  | 0.855 | 0 |
| 37174072 | Complement C1 esterase inhibitor mass concentration in plasma | SNOMED | TRUE |  | 0.854 | 0 |
| 723476 | SARS-CoV-2 (COVID-19) RNA [Presence] in Nasopharynx by NAA with non-probe detection | LOINC | TRUE |  | 0.848 | 321,360 |
| 3004339 | Complement C1 esterase inhibitor.functional [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.836 | 13,380 |
| 36661369 | SARS-CoV-2 (COVID-19) Ab [Presence] in Serum, Plasma or Blood by Rapid immunoassay | LOINC | TRUE |  | 0.836 | 0 |
| 1617634 | SARS-CoV-2 (COVID-19) Ab [Presence] in Saliva (oral fluid) by Rapid immunoassay | LOINC | TRUE |  | 0.830 | 0 |
| 3039655 | Complement C1 esterase inhibitor bound Ab [Mass/volume] in Serum or Plasma | LOINC | TRUE |  | 0.828 | 0 |
| 715272 | SARS-CoV-2 (COVID-19) N gene [Presence] in Nasopharynx by NAA with probe detection | LOINC | TRUE |  | 0.825 | 38,660 |
| 3049801 | Complement C1 esterase inhibitor actual/normal in Serum or Plasma | LOINC | TRUE | % | 0.825 | 6,300 |
| 1259611 | SARS-CoV-2 (COVID-19) RNA [Presence] in Respiratory system specimen | LOINC | TRUE |  | 0.823 | 0 |
| 3000391 | Complement C1 esterase inhibitor.functional [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.804 | 1,780 |
| 3033186 | Complement C1 esterase inhibitor.functional [Mass/volume] in Body fluid | LOINC | TRUE | mg/L | 0.798 | 0 |
| 3002818 | Complement C1s [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.798 | 0 |
| 37174160 | Complement C1 esterase inhibitor, functional percent in plasma | SNOMED | TRUE |  | 0.794 | 0 |
| 3023286 | Complement C1 esterase inhibitor bound IgM Ab [Mass/volume] in Serum or Plasma | LOINC | TRUE |  | 0.794 | 0 |
| 3005628 | Complement C1r [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.791 | 0 |
| 3006448 | Complement C1 esterase inhibitor bound IgG Ab [Mass/volume] in Serum or Plasma | LOINC | TRUE |  | 0.789 | 0 |
| 3023659 | Complement C1 esterase inhibitor.functional/Complement C1 esterase inhibitor.total in Serum or Plasma | LOINC | TRUE | % | 0.788 | 19,650 |
| 3004923 | Protein C [Mass/volume] in Plasma | LOINC | TRUE |  | 0.777 | 58,160 |
| 3030970 | Complement C1s actual/normal in Serum or Plasma | LOINC | TRUE | % | 0.769 | 0 |
| 4133683 | Serum C1-esterase activity | SNOMED | TRUE |  | 0.754 | 0 |
| 4133773 | Serum C1 esterase inhibitor antigen level | SNOMED | TRUE |  | 0.753 | 4,670 |
| 3044000 | Complement C1r actual/normal in Serum or Plasma | LOINC | TRUE | % | 0.734 | 0 |
| 37398497 | C1 inhibitor function | SNOMED | TRUE |  | 0.731 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 4594 | -ca12-5 | u/ml | u/ml | 15 | 15 | 100% | name+unit | 0 |  |  |  |  |  |  | Cancer Ag 125 [Units/volume] in Serum or Plasma |
| 4595 | -ca15-3 | u/ml | u/ml | 21 | 20 | 100% | name+unit | 9.52 |  |  |  | -CA 15-3 antigeeni |  |  | Cancer Ag 15-3 [Units/volume] in Serum or Plasma |
| 4596 | -ca19-9 | u/ml | u/ml | 23 | 23 | 37% | name+unit | 13.04 |  |  |  | -CA 19-9 antigeeni |  |  | Cancer Ag 19-9 [Units/volume] in Serum or Plasma |
| 4597 | -ca19-9 |  |  | 39 | 39 | 63% | name | 100 |  |  |  | -CA 19-9 antigeeni |  |  | Cancer Ag 19-9 [Units/volume] in Serum or Plasma |
| 4598 | -caionac | mmol/l | mmol/l | 61 | 55 | 100% | name+unit | 0 |  |  | A[10] |  |  |  | Calcium.ionized [Moles/volume] in Blood |
| 4599 | -cv19ag |  |  | 12376 | 8088 | 99% | name | 99.12 |  | AF[44.22,78.51] AM[47.01,60.99] | N[104];A[459] | COVID-19-koronavirustauti, antigeeni |  |  | SARS-CoV-2 (COVID-19) Ag [Presence] in Respiratory specimen by Rapid immunoassay |
| 4600 | -cv19ag4 |  |  | 20911 | 11884 | 100% | name | 100 |  |  | N[65];A[14];POS[9];NEG[9] | STANDARD Q COVID-19 Ag, SD BIONSENSOR Inc |  |  | SARS-CoV-2 (COVID-19) Ag [Presence] in Nasopharynx by Rapid immunoassay |
| 4601 | -cv19ag5 |  |  | 15536 | 9267 | 100% | name | 100 |  |  | N[753];A[241] | SARS-CoV-2 Antigen Rapid Test, Roche (SD BIOSENSOR) |  |  | SARS-CoV-2 (COVID-19) Ag [Presence] in Nasopharynx by Rapid immunoassay |
| 4602 | -cv19nho |  |  | 900997 | 282535 | 100% | name | 100 |  |  | N[99921];A[36618];AA[9];POS[2245];NEG[4005] | -COVID-19-koronavirustauti, nukleiinihappo (kval) |  |  | SARS-CoV-2 (COVID-19) RNA [Presence] in Respiratory specimen by NAA with probe detection |
| 4603 | cv19nho |  |  | 71407 | 36178 | 100% | name | 100 |  |  | N[52];A[2542] |  |  |  | SARS-CoV-2 (COVID-19) RNA [Presence] in Respiratory specimen by NAA with probe detection |
| 4604 | p-c1inh | g/l | g/l | 188 | 171 | 84% | name+unit+values | 0 | [0.21, 0.23, 0.25, 0.26, 0.28, 0.3, 0.33, 0.34, 0.38] | AF[0.15,0.43] AM[0.15,0.45] | N[18];A[6] | P -C1-Esteraasin inhibiittori | Plasma |  | C1 esterase inhibitor [Mass/volume] in Plasma |
| 4605 | p-c1inh |  |  | 36 | 31 | 16% | name | 19.44 |  | AF[0.17,0.43] |  | P -C1-Esteraasin inhibiittori | Plasma |  | C1 esterase inhibitor [Mass/volume] in Plasma |
| 4606 | p-c1inhbk | % | % | 1496 | 1236 | 87% | name+unit+values | 0.07 | [78, 91, 99, 105, 111, 118, 125, 131, 144] | AF[69.72,130] AM[70,130] | N[123];A[85];H[23] | P -C1-Esteraasin inhibiittori, aktiivisuus | Plasma |  | C1 esterase inhibitor functional/Normal in Plasma |
| 4607 | p-c1inhbk |  |  | 213 | 196 | 12% | name+values | 61.03 | [73, 86, 95, 101, 110, 113, 118, 128, 139] | AF[69.86,130] AM[70,] | N[12];A[20] | P -C1-Esteraasin inhibiittori, aktiivisuus | Plasma |  | C1 esterase inhibitor functional/Normal in Plasma |
| 4608 | p-ca12-5 | u/ml | u/ml | 30971 | 10013 | 98% | name+unit+values | 0.02 | [8, 11, 13, 17, 22, 31, 52, 110, 319] | AF[0,35] AM[0,35] MF[0,35] | N[1619];A[9982];H[1376];HH[186] | P -CA 12-5 antigeeni | Plasma |  | Cancer Ag 125 [Units/volume] in Serum or Plasma |
| 4609 | p-ca12-5 |  |  | 614 | 429 | 2% | name+values | 40.72 | [7, 9, 10, 12, 13, 16, 20, 30, 52] | AF[0,35] | N[33];A[60] | P -CA 12-5 antigeeni | Plasma |  | Cancer Ag 125 [Units/volume] in Serum or Plasma |
| 4610 | p-ca15-3 | u/ml | u/ml | 17779 | 4082 | 99% | name+unit+values | 0.01 | [10, 13, 17, 20, 24.7, 30, 39, 63, 168] | AF[0,26.31] AM[0,25.91] | N[824];A[7756];H[546] | P -CA 15-3 antigeeni | Plasma |  | Cancer Ag 15-3 [Units/volume] in Serum or Plasma |
| 4611 | p-ca15-3 |  |  | 148 | 103 | 1% | name | 44.59 |  | AF[0,25.84] | A[65] | P -CA 15-3 antigeeni | Plasma |  | Cancer Ag 15-3 [Units/volume] in Serum or Plasma |
| 4612 | p-ca19-9 | u/ml | u/ml | 29661 | 8435 | 92% | name+unit+values | 1.17 | [5, 7, 9, 12, 18, 27, 46, 109, 488] | AF[0,27.48] AM[0,27.47] | N[2429];A[9353];H[2126];HH[27] | P -CA 19-9 antigeeni | Plasma |  | Cancer Ag 19-9 [Units/volume] in Serum or Plasma |
| 4613 | p-ca19-9 |  |  | 2472 | 1132 | 8% | name+values | 94.13 | [4, 7, 9, 11, 15, 20, 27, 39, 108] | AF[0,28.14] AM[0,28.22] | N[328];A[244] | P -CA 19-9 antigeeni | Plasma |  | Cancer Ag 19-9 [Units/volume] in Serum or Plasma |
| 4614 | s-c1inh | g/l | g/l | 1672 | 1394 | 79% | name+unit+values | 0.12 | [0.23, 0.25, 0.27, 0.28, 0.3, 0.31, 0.33, 0.35, 0.4] | AF[0.2,0.42] AM[0.19,0.45] | N[449];A[90];L[26];H[27] | S -C1-Esteraasin inhibiittori | Serum |  | C1 esterase inhibitor [Mass/volume] in Serum |
| 4615 | s-c1inh |  |  | 438 | 362 | 21% | name+values | 10.05 | [0.22, 0.25, 0.26, 0.28, 0.29, 0.31, 0.33, 0.35, 0.38] | AF[0.19,0.45] AM[0.18,0.45] | N[14];A[19] | S -C1-Esteraasin inhibiittori | Serum |  | C1 esterase inhibitor [Mass/volume] in Serum |
| 4616 | s-c1inhbk | % | % | 462 | 415 | 95% | name+unit+values | 0 | [88, 97, 100, 105, 107, 109, 114, 117, 123] | AF[68,130] | N[309];L[13] | S -C1-Esteraasin inhibiittori, aktiivisuus | Serum |  | C1 esterase inhibitor functional/Normal in Serum |
| 4617 | s-c1inhbk |  |  | 13 | 12 | 3% | name | 100 |  |  |  | S -C1-Esteraasin inhibiittori, aktiivisuus | Serum |  | C1 esterase inhibitor functional/Normal in Serum |
| 4618 | s-ca12-5 | u/ml | u/ml | 45637 | 13527 | 95% | name+unit+values | 0 | [7, 9.8, 12, 15, 19, 26, 41, 83, 238] | AF[0,35] AM[0,35] MF[,35] MM[,35] | N[13344];A[7853];H[7244] | S -CA 12-5 antigeeni | Serum |  | Cancer Ag 125 [Units/volume] in Serum or Plasma |
| 4619 | s-ca12-5 |  |  | 2289 | 1070 | 5% | name+values | 83.36 | [8, 10, 12, 14, 17, 21, 30, 61, 100] | AF[0,35] | N[1066];A[262];H[35] | S -CA 12-5 antigeeni | Serum |  | Cancer Ag 125 [Units/volume] in Serum or Plasma |
| 4620 | s-ca125kj | u/ml | u/ml | 12 | 11 | 100% | name+unit | 0 |  |  |  |  | Serum |  | Cancer Ag 125 [Units/volume] in Serum or Plasma |
| 4621 | s-ca15-3 | u/ml | u/ml | 24432 | 6347 | 97% | name+unit+values | 0 | [8, 11, 13, 16, 19, 23, 31, 51, 132] | AF[0,34.49] AM[,34.54] | N[6885];A[4259];H[2441] | S -CA 15-3 antigeeni | Serum |  | Cancer Ag 15-3 [Units/volume] in Serum or Plasma |
| 4622 | s-ca15-3 |  |  | 850 | 507 | 3% | name | 92.47 |  | AF[0,34.92] | N[269];A[82];H[34] | S -CA 15-3 antigeeni | Serum |  | Cancer Ag 15-3 [Units/volume] in Serum or Plasma |
| 4623 | s-ca153kym | u/ml | u/ml | 71 | 67 | 92% | name+unit+values | 0 | [9, 12, 16, 17, 18, 22, 28, 31, 36] |  | A[8] |  | Serum |  | Cancer Ag 15-3 [Units/volume] in Serum or Plasma |
| 4624 | s-ca153ver | u/ml | u/ml | 231 | 222 | 97% | name+unit+values | 0 | [8, 11, 13, 15, 18, 23, 29, 55, 146] |  | A[66] |  | Serum |  | Cancer Ag 15-3 [Units/volume] in Serum or Plasma |
| 4625 | s-ca19-9 | u/ml | u/ml | 47105 | 13156 | 85% | name+unit+values | 0 | [4, 6, 8, 10, 14, 20, 30, 60, 335] | AF[0,30.79] AM[0,30.48] MF[,29.78] MM[,28.75] | N[14723];A[7842];H[5991] | S -CA 19-9 antigeeni | Serum |  | Cancer Ag 19-9 [Units/volume] in Serum or Plasma |
| 4626 | s-ca19-9 |  |  | 8440 | 3819 | 15% | name+values | 96.03 | [3, 4, 5, 7, 9, 13, 18, 27, 53] | AF[0,29.83] AM[0,29.78] MF[,30.71] MM[,28.2] | N[3076];A[242];H[74] | S -CA 19-9 antigeeni | Serum |  | Cancer Ag 19-9 [Units/volume] in Serum or Plasma |
| 4627 | s-ca19-9v | u/ml | u/ml | 9 | 9 | 100% | name+unit | 0 |  |  |  |  | Serum |  | Cancer Ag 19-9 [Units/volume] in Serum or Plasma |
| 4628 | s-ca199ver | u/ml | u/ml | 427 | 408 | 88% | name+unit+values | 0 | [3, 4, 5, 6, 9, 14, 21, 42, 194] | AF[,37] | N[15];A[86] |  | Serum |  | Cancer Ag 19-9 [Units/volume] in Serum or Plasma |
| 4629 | s-caionac | mmol/l | mmol/l | 863 | 372 | 98% | name+unit+values | 0 | [1.17, 1.2, 1.22, 1.23, 1.24, 1.26, 1.28, 1.3, 1.34] |  | A[256] |  | Serum |  | Calcium.ionized [Moles/volume] in Serum or Plasma |
| 4630 | u-canna-o |  |  | 55784 | 26226 | 100% | name | 100 |  |  | N[8058];A[842] | U -Kannabis (kval) | Urine | Qualitative test (also semi-quantitative) | Cannabinoids [Presence] in Urine |
| 4631 | u-cannact |  |  | 674 | 268 | 99% | name | 100 |  |  | N[28];A[33] | U -Kannabis, varmistus | Urine |  | Cannabinoids [Presence] in Urine by Confirmatory method |

