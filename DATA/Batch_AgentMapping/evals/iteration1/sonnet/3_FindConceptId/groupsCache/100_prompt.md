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
Here is group 100.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3035457 | Cefaclor IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 4,550 |
| 3009754 | Celery IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 29,200 |
| 3005136 | Cladosporium herbarum IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 508,870 |
| 3001448 | Cow dander IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 12,220 |
| 3001488 | Cow milk IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 280,480 |
| 3000510 | Lepidoglyphus destructor IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 67,640 |
| 3036312 | Salmon IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 127,730 |
| 3027231 | Wheat IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 500,840 |
| 40759848 | Cladosporium cladosporioides IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.964 | 0 |
| 3020874 | Milk IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.963 | 229,430 |
| 3042514 | Cladosporium sp IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.963 | 63,620 |
| 3006832 | Cladosporium herbarum IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.960 | 5,000 |
| 3015137 | Wheat dust IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.960 | 0 |
| 646692 | Lepidoglyphus destructor IgE Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.956 | 0 |
| 3019084 | Cladosporium sphaerospermum IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.955 | 13,560 |
| 3026097 | Wheat IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.954 | 2,330 |
| 648526 | Celery IgE Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.953 | 0 |
| 647567 | Cladosporium herbarum IgE Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.952 | 0 |
| 3020553 | Celery IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.951 | 0 |
| 3001679 | Cow milk boiled IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.949 | 2,370 |
| 3035118 | Cow hair+Cow dander IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.949 | 8,100 |
| 3044763 | Cow epithelium+Cow dander IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.949 | 0 |
| 3038057 | Cladosporium herbarum IgM Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.945 | 0 |
| 648440 | Wheat IgE Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.945 | 0 |
| 3006714 | Salmon roe IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.943 | 0 |
| 645188 | Salmon IgE Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.942 | 0 |
| 3023355 | Cladosporium herbarum IgG4 Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.942 | 0 |
| 3002329 | Wheat smut IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.940 | 3,060 |
| 40759574 | Cow dander IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.936 | 0 |
| 3023813 | Salmon IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.934 | 0 |
| 1761446 | Lepidoglyphus destructor IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.934 | 0 |
| 3044297 | Cefaclor IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.933 | 0 |
| 3016377 | Wheat Bran IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.933 | 6,220 |
| 3042321 | Cow dander IgE Ab/IgE total in Serum | LOINC | TRUE | % | 0.931 | 0 |
| 40761098 | Lepidoglyphus destructor IgE Ab/IgE total in Serum | LOINC | TRUE | % | 0.929 | 0 |
| 40759421 | Lepidoglyphus destructor IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.928 | 0 |
| 3024423 | Cow milk IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.928 | 0 |
| 3027827 | Cultivated Wheat IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.927 | 57,540 |
| 3028136 | Grey Alder IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.923 | 68,390 |
| 3004394 | Goat milk IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.923 | 4,660 |
| 3003568 | Cladosporium cladosporioides IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.923 | 0 |
| 3010737 | Cow whey IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.922 | 9,680 |
| 40764010 | Cladosporium herbarum IgE Ab/IgE total in Serum | LOINC | TRUE | % | 0.922 | 0 |
| 3015103 | White Alder IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.921 | 0 |
| 40767681 | Lepidoglyphus destructor recombinant (rLep d) 2 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.917 | 0 |
| 646294 | Celery IgG Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.915 | 0 |
| 40763979 | Celery IgE Ab/IgE total in Serum | LOINC | TRUE | % | 0.911 | 0 |
| 3000656 | Milk powder IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.910 | 0 |
| 647451 | Wheat IgG Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.908 | 0 |
| 3002580 | Cow epithelium IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.907 | 2,630 |
| 3039291 | Wheat IgE Ab/IgE total in Serum | LOINC | TRUE | % | 0.907 | 0 |
| 3011897 | Casein IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.905 | 41,530 |
| 3007838 | Sheep milk IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.905 | 0 |
| 40763418 | Celery IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.904 | 0 |
| 40764093 | Cow milk IgE Ab/IgE total in Serum | LOINC | TRUE | % | 0.904 | 0 |
| 3008517 | Red Alder IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.901 | 0 |
| 3015440 | Wheat Stem Rust IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.900 | 0 |
| 3039263 | Salmon IgE Ab/IgE total in Serum | LOINC | TRUE | % | 0.899 | 0 |
| 40759334 | Celery IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.896 | 0 |
| 40759814 | Cephalexin IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.895 | 0 |
| 37170895 | Cow dander specific IgE antibody arbitrary concentration in serum | SNOMED | TRUE |  | 0.894 | 0 |
| 3030402 | Cephalosporin IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.894 | 1,180 |
| 3006420 | Alfalfa Pollen IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.893 | 0 |
| 3035741 | Cefuroxime IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.888 | 0 |
| 3010726 | Horse dander IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.884 | 38,510 |
| 646100 | Domestic cow IgE Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.883 | 0 |
| 3014591 | Smooth Alder IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.882 | 1,400 |
| 647468 | Salmon IgG Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.881 | 0 |
| 3035728 | Oat pollen IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.880 | 10,160 |
| 40763455 | Salmon IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.879 | 1,220 |
| 1617385 | Cephalothin IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.873 | 0 |
| 40759504 | Salmon IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.868 | 0 |
| 40767660 | Celery recombinant (rApi g) 1 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.868 | 0 |
| 37170747 | Salmon specific IgE antibody arbitrary concentration in serum | SNOMED | TRUE |  | 0.867 | 0 |
| 42528769 | Chum salmon roe IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*6.[iU]/L | 0.866 | 0 |
| 40759829 | Clarithromycin IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.866 | 0 |
| 3966094 | Lepidoglyphus destructor IgE Ab [Presence] in Serum by Radioallergosorbent test (RAST) | LOINC | TRUE |  | 0.862 | 0 |
| 37170679 | Celery specific IgE antibody arbitrary concentration in serum | SNOMED | TRUE |  | 0.861 | 0 |
| 3040905 | Dermatophagoides sp IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.859 | 6,820 |
| 40759815 | Cloxacillin IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.858 | 0 |
| 3032127 | Clindamycin IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.857 | 0 |
| 37170979 | Cefaclor specific IgE antibody arbitrary concentration in serum | SNOMED | TRUE |  | 0.857 | 0 |
| 3014480 | Olive Pollen IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.855 | 91,530 |
| 646513 | Black Alder (Alnus glutinosa) IgE Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.854 | 0 |
| 3017414 | Tyrophagus putrescentiae IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.853 | 0 |
| 3024159 | Glycyphagus domesticus IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.853 | 1,140 |
| 3020752 | Cabbage IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.851 | 9,740 |
| 3015305 | Plum Pollen IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.850 | 0 |
| 40767667 | Black Alder recombinant (rAln g) 1 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.849 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2766 | cladhee | u/ml | u/ml | 177 | 166 | 57% | name+unit+values | 0 | [0, 0, 0, 0, 0.01, 0.01, 0.02, 0.1, 0.33] | AF[,0.35] | N[6];A[14] |  |  |  | Cladosporium herbarum IgE Ab [Units/volume] in Serum |
| 2767 | s-cefacie | u/ml | u/ml | 177 | 174 | 94% | name+unit+values | 0 | [0.01, 0.01, 0.01, 0.02, 0.02, 0.02, 0.03, 0.04, 0.06] |  |  |  | Serum |  | Cefaclor IgE Ab [Units/volume] in Serum |
| 2768 | s-cefacle | u/ml | u/ml | 65 | 64 | 77% | name+unit+values | 1.54 | [0.01, 0.01, 0.01, 0.02, 0.02, 0.02, 0.03, 0.03, 0.09] |  |  |  | Serum |  | Cefaclor IgE Ab [Units/volume] in Serum |
| 2769 | s-clahere | u/ml | u/ml | 2501 | 2337 | 33% | name+unit+values | 0.16 | [0, 0, 0.01, 0.01, 0.01, 0.02, 0.04, 0.12, 0.42] | AF[0,0.35] AM[,0.35] MF[,0.35] MM[,0.35] | N[1828];A[57];H[202] | S -Cladosporium herbarum (m2), IgE-vasta-aineet | Serum |  | Cladosporium herbarum IgE Ab [Units/volume] in Serum |
| 2770 | s-clahere |  |  | 5022 | 4841 | 67% | name+values | 97.11 | [0, 0.01, 0.01, 0.02, 0.03, 0.08, 0.14, 0.31, 0.92] | AF[0,0.35] AM[0,0.35] MF[,0.35] MM[,0.35] | N[1172];A[16];H[12] | S -Cladosporium herbarum (m2), IgE-vasta-aineet | Serum |  | Cladosporium herbarum IgE Ab [Units/volume] in Serum |
| 2771 | s-kefakle | u/ml | u/ml | 261 | 253 | 86% | name+unit+values | 0.38 | [0.01, 0.01, 0.01, 0.01, 0.02, 0.02, 0.03, 0.04, 0.07] |  | N[112];A[6] | S -Kefaklori (c7), IgE-vasta-aineet | Serum |  | Cefaclor IgE Ab [Units/volume] in Serum |
| 2772 | s-ldestre | u/ml | u/ml | 95 | 92 | 51% | name+unit+values | 8.42 | [0, 0, 0, 0.01, 0.02, 0.05, 0.15, 0.31, 0.91] |  | N[10];A[10] | S -Lepidoglyphus destructor (d71), IgE-vasta-aineet | Serum |  | Lepidoglyphus destructor IgE Ab [Units/volume] in Serum |
| 2773 | s-ldestre |  |  | 91 | 87 | 49% | name | 100 |  |  | N[12] | S -Lepidoglyphus destructor (d71), IgE-vasta-aineet | Serum |  | Lepidoglyphus destructor IgE Ab [Units/volume] in Serum |
| 2774 | s-lehmhie | u/ml | u/ml | 102 | 94 | 57% | name+unit+values | 0 | [0, 0.01, 0.02, 0.03, 0.05, 0.13, 0.33, 0.49, 1.5] | AF[,0.35] | N[21];A[19];H[7] | S -Lehmän hilse (e4), IgE-vasta-aineet | Serum |  | Cow dander IgE Ab [Units/volume] in Serum |
| 2775 | s-lehmäe | u/ml | u/ml | 57 | 57 | 35% | name+unit | 0 |  | AF[0,0.35] AM[,0.35] | A[11];H[8] |  | Serum |  | Cow milk IgE Ab [Units/volume] in Serum |
| 2776 | s-leppäe | u/ml | u/ml | 204 | 202 | 54% | name+unit+values | 0.49 | [0, 0.01, 0.02, 0.09, 0.32, 1, 2.95, 6.22, 14.9] | AF[0,0.35] AM[0,0.35] | N[24];A[46];H[55] | S -Lepän siitepöly (t2), IgE-vasta-aineet | Serum |  | Alder pollen IgE Ab [Units/volume] in Serum |
| 2777 | s-lohie | u/ml | u/ml | 289 | 267 | 72% | name+unit+values | 3.11 | [0, 0, 0, 0, 0, 0.01, 0.05, 0.54, 3.99] | AF[,0.35] | N[82];A[36];H[23] | S -Lohi (f41), IgE-vasta-aineet | Serum |  | Salmon IgE Ab [Units/volume] in Serum |
| 2778 | s-lohie |  |  | 112 | 100 | 28% | name | 84.82 |  |  | N[16] | S -Lohi (f41), IgE-vasta-aineet | Serum |  | Salmon IgE Ab [Units/volume] in Serum |
| 2779 | s-sellere | u/ml | u/ml | 58 | 58 | 88% | name+unit | 1.72 |  |  | N[25];A[7] | S -Selleri (f85), IgE-vasta-aineet | Serum |  | Celery IgE Ab [Units/volume] in Serum |
| 2780 | s-sellere |  |  | 8 | 7 | 12% | name | 100 |  |  |  | S -Selleri (f85), IgE-vasta-aineet | Serum |  | Celery IgE Ab [Units/volume] in Serum |
| 2781 | s-vehnjae | u/ml | u/ml | 480 | 439 | 56% | name+unit+values | 0 | [0.02, 0.03, 0.05, 0.09, 0.14, 0.28, 0.61, 1.2, 3.13] | AF[0,0.35] AM[0,0.35] MF[0,0.35] MM[0,0.35] | N[28];A[133];H[43] |  | Serum |  | Wheat IgE Ab [Units/volume] in Serum |
| 2782 | s-vehnäe | u/ml | u/ml | 889 | 836 | 28% | name+unit+values | 2.47 | [0.02, 0.06, 0.11, 0.15, 0.21, 0.3, 0.48, 0.83, 1.8] | AF[0,0.35] AM[0,0.35] MF[,0.35] MM[,0.35] | N[249];A[97];H[191] | S -Vehnäjauho (f4), IgE-vasta-aineet | Serum |  | Wheat IgE Ab [Units/volume] in Serum |
| 2783 | s-vehnäe |  |  | 2324 | 2251 | 72% | name+values | 97.2 | [0.04, 0.11, 0.14, 0.18, 0.21, 0.32, 0.47, 0.73, 2.25] | AF[0,0.35] AM[0,0.35] MF[,0.35] MM[,0.35] | N[507];A[12];H[9] | S -Vehnäjauho (f4), IgE-vasta-aineet | Serum |  | Wheat IgE Ab [Units/volume] in Serum |
| 2784 | vehnjae | u/ml | u/ml | 76 | 74 | 70% | name+unit+values | 0 | [0.05, 0.1, 0.12, 0.17, 0.22, 0.32, 0.48, 1.14, 1.64] |  | A[29] |  |  |  | Wheat IgE Ab [Units/volume] in Serum |

