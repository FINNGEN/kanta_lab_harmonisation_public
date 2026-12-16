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
Here is group 97.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3028772 | Osteocalcin [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 1.000 | 99,740 |
| 3013603 | Prostate specific Ag [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 1.000 | 64,853,740 |
| 3017446 | Testosterone [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 1.000 | 67,010 |
| 3018301 | Testosterone Free [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 1.000 | 32,580 |
| 36032269 | Testosterone Free [Moles/volume] in Serum or Plasma by calculation | LOINC | TRUE | pmol/L | 1.000 | 3,660 |
| 3027401 | Testosterone Free/Testosterone.total in Serum or Plasma | LOINC | TRUE | % | 1.000 | 373,910 |
| 3026725 | Estradiol (E2) [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 0.958 | 50,210 |
| 36305790 | Ustekinumab [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | mg/L | 0.954 | 2,400 |
| 42868681 | Estrogen [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.946 | 0 |
| 3966536 | Testosterone Free [Mass/volume] in Serum or Plasma by Calculation | LOINC | TRUE | ng/L | 0.938 | 0 |
| 42529229 | Prostate specific Ag [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | ug/L | 0.934 | 470,000 |
| 3002131 | Prostate specific Ag [Units/volume] in Serum or Plasma | LOINC | TRUE | [iU]/L | 0.933 | 73,930 |
| 3003084 | Osteocalcin [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 0.929 | 0 |
| 3020571 | Osteocalcin.bovine [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.926 | 0 |
| 3037249 | Prostate specific Ag [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.925 | 0 |
| 3016049 | Testosterone Free [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.920 | 3,283,860 |
| 36305389 | Ustekinumab Ab [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | ug/L | 0.918 | 2,010 |
| 42529563 | Testosterone [Moles/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | nmol/L | 0.910 | 0 |
| 40758648 | Testosterone [Moles/volume] in Serum or Plasma --baseline | LOINC | TRUE | nmol/L | 0.909 | 0 |
| 3042793 | Prostate specific Ag.protein bound [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.903 | 35,240 |
| 3008893 | Testosterone [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.901 | 6,572,560 |
| 649554 | Osteocalcin [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.898 | 0 |
| 1092223 | Testosterone [Mass/volume] in Serum or Plasma by LC/MS/MS | LOINC | TRUE | ng/L | 0.898 | 0 |
| 3014339 | Estrone (E1) [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 0.898 | 0 |
| 648106 | Testosterone Free [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.897 | 0 |
| 3965878 | Ustekinumab [Mass/volume] in Serum or Plasma by Immunoassay --trough | LOINC | TRUE | mg/L | 0.896 | 0 |
| 646862 | Prostate specific Ag [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.894 | 0 |
| 3005013 | Prostate Specific Ag Free [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.894 | 1,397,470 |
| 3036664 | Testosterone Free [Moles/volume] in Serum or Plasma by Radioimmunoassay (RIA) | LOINC | TRUE | pmol/L | 0.892 | 7,350 |
| 3032915 | Prostate specific Ag [Mass/volume] in Urine | LOINC | TRUE | ug/L | 0.892 | 0 |
| 3039443 | Prostate specific Ag panel - Serum or Plasma | LOINC | TRUE |  | 0.888 | 219,780 |
| 42529214 | Estradiol (E2) [Moles/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | pmol/L | 0.887 | 0 |
| 3038011 | Prostate specific Ag [Mass/volume] in Semen | LOINC | TRUE | ug/L | 0.884 | 0 |
| 3023837 | Testosterone.free+weakly bound/Testosterone.total in Serum or Plasma | LOINC | TRUE | % | 0.884 | 97,670 |
| 3052038 | Prostate specific Ag [Mass/volume] in Body fluid | LOINC | TRUE | ug/L | 0.884 | 385,950 |
| 42868714 | Testosterone Free [Moles/volume] in Serum or Plasma by Detection limit <= 3.47 pmol/L | LOINC | TRUE | pmol/L | 0.884 | 0 |
| 3025285 | Estradiol (E2) [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.881 | 2,822,510 |
| 40758605 | Estradiol (E2) [Moles/volume] in Serum or Plasma --baseline | LOINC | TRUE | pmol/L | 0.880 | 0 |
| 3001784 | Prostate Specific Ag Free/Prostate specific Ag.total in Serum or Plasma | LOINC | TRUE | % | 0.878 | 2,174,130 |
| 43534046 | Estradiol (E2) [Moles/volume] in Serum or Plasma by High sensitivity method | LOINC | TRUE | pmol/L | 0.875 | 0 |
| 37175297 | Osteocalcin mass concentration in plasma | SNOMED | TRUE |  | 0.875 | 0 |
| 1091897 | Risankizumab [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.875 | 0 |
| 3012631 | Estriol (E3) [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.872 | 0 |
| 37473899 | Testosterone molar concentration in serum by mass spectrometry | SNOMED | FALSE |  | 0.866 | 0 |
| 645787 | Guselkumab [Mass/volume] in Serum or Plasma | LOINC | FALSE |  | 0.866 | 0 |
| 3048593 | Testosterone Free/Testosterone.total in Serum or Plasma by Detection limit <= 1.0 ng/dL | LOINC | TRUE | % | 0.865 | 11,810 |
| 36305036 | Ustekinumab Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.863 | 0 |
| 3038571 | Testosterone.free+weakly bound [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.860 | 0 |
| 3027646 | Estrogen [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.860 | 323,000 |
| 645536 | Testosterone [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.858 | 0 |
| 3035161 | Testosterone [Moles/volume] in Urine | LOINC | TRUE | umol/L | 0.855 | 0 |
| 40762331 | Testosterone [Moles/volume] in Body fluid | LOINC | TRUE | nmol/L | 0.855 | 0 |
| 40762045 | Testosterone free and total panel [Mass/volume] - Serum or Plasma | LOINC | TRUE |  | 0.849 | 84,720 |
| 40761929 | Testosterone [Mass/volume] in Serum or Plasma --baseline | LOINC | TRUE | ug/L | 0.846 | 0 |
| 44786774 | Adalimumab [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.843 | 10,020 |
| 42529564 | Testosterone [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | ng/L | 0.843 | 16,310 |
| 3005687 | Testosterone.bound [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.839 | 0 |
| 647620 | Estrogen [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.838 | 0 |
| 44816886 | Osteocalcin [Z-score] in Serum or Plasma | LOINC | TRUE | 1 | 0.830 | 0 |
| 40761810 | Testosterone.free+weakly bound and total panel - Serum or Plasma | LOINC | TRUE |  | 0.826 | 2,100 |
| 36304617 | Golimumab [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | mg/L | 0.822 | 0 |
| 36031836 | Tocilizumab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.822 | 0 |
| 3042299 | inFLIXimab [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.821 | 14,130 |
| 42868713 | Testosterone [Moles/volume] in Serum or Plasma by Detection limit <= 3.47 pmol/L | LOINC | TRUE | pmol/L | 0.813 | 0 |
| 37170198 | Calculated free testosterone molar concentration in serum | SNOMED | TRUE |  | 0.812 | 0 |
| 1259833 | 11-Hydroxytestosterone [Moles/volume] in Serum or Plasma by LC/MS/MS | LOINC | TRUE | nmol/L | 0.809 | 0 |
| 3024396 | Osteonectin [Mass/volume] in Plasma | LOINC | TRUE | mg/L | 0.803 | 0 |
| 3021152 | Estradiol (E2) Free/Estradiol (E2).total in Serum or Plasma | LOINC | TRUE | % | 0.800 | 12,380 |
| 649172 | Prostate Specific Ag Free [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.798 | 0 |
| 43055410 | Prostate Specific Ag Free/Prostate specific Ag.total [Pure mass fraction] in Serum or Plasma | LOINC | TRUE |  | 0.798 | 0 |
| 3010989 | Calcitonin [Mass/volume] in Serum or Plasma | LOINC | TRUE | ng/L | 0.783 | 111,180 |
| 3006906 | Calcium [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.783 | 385,861,400 |
| 3001138 | Prostate Specific Ag Free [Units/volume] in Serum or Plasma | LOINC | TRUE | [iU]/L | 0.782 | 109,040 |
| 42529562 | Prostate Specific Ag Free [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | ug/L | 0.774 | 33,990 |
| 40762329 | Prostate Specific Ag Free/Prostate specific Ag.total in Body fluid | LOINC | TRUE | % | 0.773 | 3,770 |
| 3014691 | Somatomedins [Mass/volume] in Serum or Plasma | LOINC | TRUE |  | 0.767 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2666 | s-estdio | nmol/l | nmol/l | 344 | 302 | 70% | name+unit+values | 0 | [0.08, 0.09, 0.12, 0.15, 0.18, 0.21, 0.3, 0.44, 0.63] | AM[,0.13] | N[15];A[16];H[22] |  | Serum |  | Estradiol [Moles/volume] in Serum or Plasma |
| 2667 | s-estdio |  |  | 146 | 143 | 30% | name+values | 43.84 | [0.1, 0.11, 0.13, 0.15, 0.17, 0.19, 0.24, 0.31, 0.5] |  |  |  | Serum |  | Estradiol [Moles/volume] in Serum or Plasma |
| 2668 | s-estdiol | nmol/l | nmol/l | 720 | 375 | 71% | name+unit+values | 0.97 | [0.013, 0.021, 0.04, 0.07, 0.09, 0.116, 0.15, 0.2, 0.37] |  | N[358] |  | Serum |  | Estradiol [Moles/volume] in Serum or Plasma |
| 2669 | s-estdiol |  |  | 297 | 193 | 29% | name | 87.21 |  |  | N[156] |  | Serum |  | Estradiol [Moles/volume] in Serum or Plasma |
| 2670 | s-estradioli | nmol/l | nmol/l | 84 | 75 | 64% | name+unit+values | 0 | [0.07, 0.09, 0.11, 0.13, 0.15, 0.22, 0.26, 0.33, 0.48] |  | N[8];A[12] |  | Serum |  | Estradiol [Moles/volume] in Serum or Plasma |
| 2671 | s-estradioli |  |  | 47 | 33 | 36% | name | 85.11 |  | AM[,0.13] |  |  | Serum |  | Estradiol [Moles/volume] in Serum or Plasma |
| 2672 | s-hstesto | nmol/l | nmol/l | 613 | 418 | 96% | name+unit+values | 0 | [0.4, 1.5, 6.1, 8.2, 10.6, 12.2, 14.6, 16.8, 22.7] |  | A[96];L[115];H[13] |  | Serum |  | Testosterone [Moles/volume] in Serum or Plasma |
| 2673 | s-hstesto |  |  | 25 | 22 | 4% | name | 76 |  |  | A[10] |  | Serum |  | Testosterone [Moles/volume] in Serum or Plasma |
| 2674 | s-hstesvl | pmol/l | pmol/l | 86 | 73 | 100% | name+unit+values | 0 | [97, 140, 161, 200, 212, 237, 280, 332, 469] |  | L[31] |  | Serum |  | Testosterone Free [Moles/volume] in Serum or Plasma |
| 2675 | s-osteoca | ug/l | ug/l | 53 | 44 | 100% | name+unit | 0 |  |  |  | S -Osteokalsiini | Serum |  | Osteocalcin [Mass/volume] in Serum or Plasma |
| 2676 | s-psa/oma | ug/l | ug/l | 183 | 100 | 100% | name+unit+values | 0 | [0.2, 0.5, 0.7, 1.2, 1.6, 2.1, 2.8, 4.7, 8.5] | AM[0,5.37] | N[148];H[35] |  | Serum |  | Prostate specific Ag [Mass/volume] in Serum or Plasma |
| 2677 | s-psatot+v |  |  | 11471 | 7144 | 100% | name | 99.93 |  |  |  |  | Serum |  | Prostate specific Ag.total and free panel - Serum or Plasma |
| 2678 | s-tes-vlik | pmol/l | pmol/l | 3054 | 2284 | 98% | name+unit+values | 0 | [132, 163, 184, 200, 217, 234, 255, 280, 327] | AM[220,800] | L[1402];H[13] |  | Serum |  | Testosterone Free [Moles/volume] in Serum or Plasma |
| 2679 | s-tesmsvl | pmol/l | pmol/l | 151 | 137 | 100% | name+unit+values | 0.66 | [8, 9, 12, 14, 16, 22, 28, 47, 140] |  | N[77];A[8];L[39];H[17] |  | Serum |  | Testosterone.bioavailable [Moles/volume] in Serum or Plasma |
| 2680 | s-testo | nmol/l | nmol/l | 96487 | 41948 | 93% | name+unit+values | 0.02 | [1.8, 6.8, 9.1, 11, 13, 14.9, 17, 20, 24.7] | AF[0.4,2.03] AM[9.65,36.83] MF[0.37,1.87] MM[10,38] | N[26050];A[16355];L[11107];H[1829] | S -Testosteroni | Serum |  | Testosterone [Moles/volume] in Serum or Plasma |
| 2681 | s-testo | pmol/l | pmol/l | 40 | 32 | 0% | name+unit | 0 |  |  | N[34];A[6] | S -Testosteroni | Serum |  | Testosterone [Moles/volume] in Serum or Plasma |
| 2682 | s-testo |  |  | 6963 | 4275 | 7% | name | 100 |  | AF[0.4,2.01] AM[9.98,37.94] | N[326];A[1916];L[2091];H[102] | S -Testosteroni | Serum |  | Testosterone [Moles/volume] in Serum or Plasma |
| 2683 | s-testo,p | % | % | 8 | 8 | 100% | name+unit | 0 |  |  |  |  | Serum |  | Testosterone Free/Testosterone.total in Serum or Plasma |
| 2684 | s-testo-v | % | % | 15 | 15 | 1% | name+unit | 0 |  |  |  | S -Testosteroni, vapaa | Serum | Free or unconjugated | Testosterone Free/Testosterone.total in Serum or Plasma |
| 2685 | s-testo-v | pmol/l | pmol/l | 1396 | 1083 | 75% | name+unit+values | 0 | [12, 20.1, 25.3, 29.5, 34.3, 41.8, 56.2, 121, 214] | AF[3.02,12.38] AM[102.64,288.05] | N[93];A[253];L[91];H[74] | S -Testosteroni, vapaa | Serum | Free or unconjugated | Testosterone Free [Moles/volume] in Serum or Plasma |
| 2686 | s-testo-vl | pmol/l | pmol/l | 1580 | 911 | 81% | name+unit+values | 0 | [89, 124, 145, 163, 183, 203, 230, 266, 334] | AM[190.24,561.9] | N[12];A[815] |  | Serum |  | Testosterone Free [Moles/volume] in Serum or Plasma |
| 2687 | s-testo-vl |  |  | 381 | 223 | 19% | name+values | 49.08 | [69, 109, 118, 129, 142, 148, 157, 174, 243] |  | A[172] |  | Serum |  | Testosterone Free [Moles/volume] in Serum or Plasma |
| 2688 | s-testoms | nmol/l | nmol/l | 869 | 572 | 90% | name+unit+values | 0 | [0.4, 0.6, 0.9, 1.2, 1.8, 3.5, 7.3, 11.3, 15.5] | AF[0.4,2] | N[409];A[84];L[118];H[101] |  | Serum |  | Testosterone [Moles/volume] in Serum or Plasma by Mass spectrometry |
| 2689 | s-testov | % | % | 149 | 118 | 69% | name+unit+values | 0 | [1, 1.2, 1.3, 1.4, 1.5, 1.5, 1.6, 1.7, 1.8] | AM[0.99,2.25] |  |  | Serum |  | Testosterone Free/Testosterone.total in Serum or Plasma |
| 2690 | s-testovi | pmol/l | pmol/l | 85 | 62 | 71% | name+unit+values | 0 | [101, 125, 141, 156, 173, 199, 243, 277, 351] | AM[155,800] | A[25] |  | Serum |  | Testosterone Free [Moles/volume] in Serum or Plasma |
| 2691 | s-testovl | pmol/l | pmol/l | 16124 | 9269 | 87% | name+unit+values | 0.09 | [81, 128, 153, 174, 196, 219, 246, 284, 364] | AF[8.82,29.7] AM[158.51,795.29] | N[2537];A[2255];L[3081];H[164] | S -Testosteroni, vapaa, laskettu | Serum |  | Testosterone Free [Moles/volume] in Serum or Plasma by calculation |
| 2692 | s-testovl |  |  | 2320 | 1476 | 13% | name+values | 66.47 | [80, 126, 152, 175, 193, 215, 239, 278, 354] | AF[8.11,29.39] AM[167.62,718.5] | N[529];A[191];L[149];H[32] | S -Testosteroni, vapaa, laskettu | Serum |  | Testosterone Free [Moles/volume] in Serum or Plasma by calculation |
| 2693 | s-ustek | mg/l | mg/l | 192 | 94 | 95% | name+unit+values | 0 | [0.9, 1.4, 1.7, 2.4, 3, 3.7, 4.5, 5.5, 7.3] |  | N[42] | S -Ustekinumabi | Serum |  | Ustekinumab [Mass/volume] in Serum or Plasma |
| 2694 | s-ustek |  |  | 10 | 9 | 5% | name | 100 |  |  |  | S -Ustekinumabi | Serum |  | Ustekinumab [Mass/volume] in Serum or Plasma |
| 2695 | s-usteki | mg/l | mg/l | 820 | 349 | 90% | name+unit+values | 0.12 | [1, 1.6, 2.1, 2.7, 3.3, 4.1, 4.7, 6, 8.5] |  | N[236] |  | Serum |  | Ustekinumab [Mass/volume] in Serum or Plasma |
| 2696 | s-usteki |  |  | 94 | 66 | 10% | name | 10.64 |  |  | N[51] |  | Serum |  | Ustekinumab [Mass/volume] in Serum or Plasma |
| 2697 | s-ustekin | mg/l | mg/l | 49 | 32 | 100% | name+unit | 2.04 |  |  |  |  | Serum |  | Ustekinumab [Mass/volume] in Serum or Plasma |

