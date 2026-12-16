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
Here is group 101.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3015665 | Acarus siro IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 55,050 |
| 3038205 | Alternaria alternata IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 576,050 |
| 3003531 | Amoxicillin IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 2,900 |
| 3018688 | Ampicillin IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 6,920 |
| 3026029 | Penicillin V IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 74,360 |
| 3037297 | Penicillin G IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 99,370 |
| 3022411 | Androstenedione [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 1.000 | 4,720 |
| 3041293 | ARIPiprazole [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 1.000 | 0 |
| 3036949 | Chick Pea IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 6,790 |
| 3007456 | Orange IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 59,940 |
| 43533860 | Galactose-alpha-1,3-galactose (Alpha-Gal) IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.979 | 24,840 |
| 3006062 | Alternaria sp IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.965 | 19,250 |
| 646662 | Acarus siro IgE Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.960 | 0 |
| 3027850 | Alternaria alternata IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.958 | 5,220 |
| 3040905 | Dermatophagoides sp IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.956 | 6,820 |
| 646846 | Alternaria alternata IgE Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.953 | 0 |
| 42528783 | Honey bee recombinant (rApi m) 10 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*6.[iU]/L | 0.951 | 0 |
| 1761707 | Chick Pea IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.951 | 0 |
| 21492311 | Honey bee recombinant (rApi m) 2 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.948 | 0 |
| 3044896 | Ampicillin IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.946 | 0 |
| 3000885 | Alternaria alternata IgG4 Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.944 | 0 |
| 3012002 | Dermatophagoides microceras IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.941 | 0 |
| 647323 | Orange IgE Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.941 | 0 |
| 648750 | Chick Pea IgE Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.938 | 0 |
| 40758972 | Androstenediol [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.933 | 0 |
| 40763476 | Honey bee phospholipase A2 recombinant (rApi m) 1 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.931 | 0 |
| 3024082 | Ampicillin IgM Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.930 | 0 |
| 44816822 | ARIPiprazole [Mass/volume] in Serum or Plasma --trough | LOINC | TRUE | ug/L | 0.929 | 0 |
| 3052944 | ARIPiprazole [Moles/volume] in Serum or Plasma | LOINC | TRUE |  | 0.927 | 0 |
| 36304353 | Dermatophagoides pteronyssinus recombinant (rDer p) 1 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.922 | 0 |
| 3002278 | Androstenedione [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.921 | 62,670 |
| 36031188 | Dermatophagoides pteronyssinus recombinant (rDer p) 23 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.920 | 0 |
| 3026472 | Alternaria sp IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.920 | 0 |
| 3011825 | Androstenedione [Moles/volume] in Serum or Plasma --baseline | LOINC | TRUE | nmol/L | 0.916 | 0 |
| 3035997 | Alternaria alternata IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.914 | 5,200 |
| 36660224 | Honey bee dipeptidyl peptidase recombinant (rApi m) 5 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.913 | 0 |
| 40761868 | Alternaria alternata recombinant (rAlt a) 1 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.913 | 0 |
| 21494265 | Dermatophagoides pteronyssinus native (nDer p) 2 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.913 | 0 |
| 21491453 | ARIPiprazole [Mass/volume] in Blood | LOINC | TRUE | ug/L | 0.913 | 0 |
| 648581 | Chickpea IgG Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.912 | 0 |
| 3039530 | Alternaria alternata IgE Ab/IgE total in Serum | LOINC | TRUE | % | 0.910 | 0 |
| 648658 | Chick Pea IgG Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.907 | 0 |
| 40765867 | Chick Pea IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.906 | 0 |
| 36660119 | Honey bee acid phosphatase recombinant (rApi m) 3 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.906 | 0 |
| 40764005 | Chick Pea IgE Ab/IgE total in Serum | LOINC | TRUE | % | 0.906 | 0 |
| 3001151 | Sole IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.905 | 2,350 |
| 40767677 | Alternaria alternata recombinant (rAlt a) 6 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.904 | 0 |
| 40759338 | Chick Pea IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.904 | 0 |
| 3010186 | Orange Tree IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.897 | 0 |
| 646343 | ARIPiprazole [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.896 | 0 |
| 3039829 | Penicillin V IgE Ab/IgE total in Serum | LOINC | TRUE | % | 0.895 | 0 |
| 3006938 | Orange IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.895 | 0 |
| 1616603 | Bacampicillin IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.894 | 0 |
| 3002670 | Multiple inhalant allergen IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.894 | 42,560 |
| 21492784 | Miscellaneous allergen IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.893 | 8,190 |
| 3023949 | Allscale IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.892 | 0 |
| 1988465 | Penicillin V IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.892 | 0 |
| 3030131 | Penicillin G IgG Ab [Mass/volume] in Serum | LOINC | TRUE |  | 0.892 | 0 |
| 1617577 | Oxacillin IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.891 | 0 |
| 3024218 | Fig IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.891 | 0 |
| 3023351 | European house dust mite IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.889 | 529,850 |
| 3031955 | Amoxicillin IgE Ab/IgE total in Serum | LOINC | TRUE | % | 0.889 | 0 |
| 3013765 | Hay IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.888 | 0 |
| 21492422 | ARIPiprazole [Mass/volume] in Body fluid | LOINC | TRUE | ug/L | 0.888 | 0 |
| 3019406 | Latex IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.888 | 42,290 |
| 3013101 | Penicillium notatum IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.887 | 463,240 |
| 3036030 | Mite dust IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.887 | 0 |
| 3017954 | Androsterone [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.886 | 0 |
| 1617340 | Honey bee recombinant (rApi m) 10 IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.884 | 0 |
| 3000279 | Paper IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.883 | 0 |
| 3020655 | Honey bee IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.883 | 38,330 |
| 1989144 | Penicillin V IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.882 | 0 |
| 3031836 | Ampicillin IgE Ab/IgE total in Serum | LOINC | TRUE | % | 0.882 | 0 |
| 648334 | Honey Bee venom IgE Ab [Units/volume] in Serum or Plasma by Immunoassay | LOINC | FALSE |  | 0.882 | 0 |
| 40764009 | Orange IgE Ab/IgE total in Serum | LOINC | TRUE | % | 0.881 | 0 |
| 1988575 | Penicillin G IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.879 | 0 |
| 3013708 | Smelt IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.879 | 0 |
| 40759866 | Azithromycin IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.878 | 0 |
| 3021147 | House dust IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.878 | 143,900 |
| 1617651 | Dermatophagoides pteronyssinus recombinant (rDer p) 1 IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.878 | 0 |
| 40762076 | Honey bee phospholipase A2 native (nApi m) 1 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.877 | 0 |
| 40759815 | Cloxacillin IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.876 | 0 |
| 1616521 | Androstenedione [Moles/volume] in Body fluid | LOINC | TRUE | nmol/L | 0.876 | 0 |
| 3005322 | IgE [Units/volume] in Serum or Plasma | LOINC | TRUE | [iU]/L | 0.876 | 6,386,470 |
| 3008464 | Androstenedione [Moles/volume] in Urine | LOINC | TRUE | umol/L | 0.875 | 0 |
| 3015719 | Androstanediol [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.875 | 0 |
| 3014599 | Egg white IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.875 | 414,710 |
| 37171679 | Chickpea IgE antibody arbitrary concentration in serum | SNOMED | TRUE |  | 0.875 | 0 |
| 3012326 | Beta galactosidase IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.873 | 0 |
| 1617527 | Honey bee phospholipase A2 recombinant (rApi m) 1 IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.871 | 0 |
| 3024588 | Androstanolone [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 0.870 | 0 |
| 3036780 | American house dust mite IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.870 | 554,860 |
| 3035329 | Mandarin IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.870 | 4,720 |
| 37170349 | Chickpea specific IgE antibody arbitrary concentration in serum | SNOMED | TRUE |  | 0.869 | 0 |
| 1617393 | Azlocillin IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.869 | 0 |
| 1988231 | Amoxicillin IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.867 | 0 |
| 1988570 | Amoxicillin IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.862 | 0 |
| 3966696 | Acarus siro IgE Ab [Presence] in Serum by Radioallergosorbent test (RAST) | LOINC | TRUE |  | 0.861 | 0 |
| 3015666 | Penicillium notatum IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.860 | 1,920 |
| 3026868 | Penicillium brevicompactum IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.860 | 0 |
| 648630 | Androstenedione [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.858 | 0 |
| 1761539 | Cariprazine [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.854 | 0 |
| 40758043 | Gentamicin IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.853 | 0 |
| 3019460 | Gelatin IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.845 | 2,260 |
| 40759998 | Lactose IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.839 | 0 |
| 3003576 | Lamb IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.837 | 20,830 |
| 3008227 | Lactalbumin alpha IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.834 | 29,340 |
| 3033893 | Apple IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.834 | 68,200 |
| 3028471 | Vanilla IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.833 | 6,330 |
| 1761365 | Brexpiprazole [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.833 | 0 |
| 3003195 | risperiDONE [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.823 | 4,360 |
| 36304010 | Dehydroaripiprazole [Mass/volume] in Serum or Plasma by Confirmatory method | LOINC | TRUE | ug/L | 0.822 | 0 |
| 3017414 | Tyrophagus putrescentiae IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.799 | 0 |
| 3026824 | Chortoglyphus arcuatus IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.798 | 0 |
| 3000510 | Lepidoglyphus destructor IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.797 | 67,640 |
| 3019966 | Sericin IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.791 | 0 |
| 3024119 | Wild Silk IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.785 | 0 |
| 40768443 | Skin Pathology biopsy report | LOINC | TRUE |  | 0.720 | 0 |
| 4215553 | Skin biopsy C3 level | SNOMED | TRUE |  | 0.709 | 0 |
| 37394083 | Skin biopsy fibrin level | SNOMED | TRUE |  | 0.682 | 0 |
| 4215556 | Skin biopsy IgM level | SNOMED | TRUE |  | 0.677 | 0 |
| 4215555 | Skin biopsy IgG level | SNOMED | TRUE |  | 0.666 | 0 |
| 4154953 | Histopathology interpretation | SNOMED | TRUE |  | 0.666 | 0 |
| 4098214 | Histopathology test | SNOMED | TRUE |  | 0.651 | 2,719,960 |
| 4215552 | Skin biopsy IgA level | SNOMED | TRUE |  | 0.640 | 0 |
| 37018329 | Histologic test | SNOMED | TRUE |  | 0.635 | 219,150 |
| 37398966 | Histology laboratory test | SNOMED | TRUE |  | 0.607 | 65,290 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2785 | s-adioni | nmol/l | nmol/l | 1321 | 857 | 93% | name+unit+values | 0.38 | [0.9, 1.9, 2.8, 3.7, 4.7, 5.7, 6.8, 8.3, 11] | AF[0.53,9.67] | N[240];A[138];L[9];H[91] | S -Androstendioni | Serum |  | Androstenedione [Moles/volume] in Serum or Plasma |
| 2786 | s-adioni |  |  | 92 | 61 | 7% | name | 66.3 |  |  | A[27] | S -Androstendioni | Serum |  | Androstenedione [Moles/volume] in Serum or Plasma |
| 2787 | s-alfgale | u/ml | u/ml | 583 | 557 | 68% | name+unit+values | 11.49 | [0, 0, 0, 0, 0, 0, 0.01, 0.01, 0.07] |  | N[249];A[14];H[16] |  | Serum |  | Galactose-alpha-1,3-galactose IgE Ab [Units/volume] in Serum |
| 2788 | s-alfgale |  |  | 269 | 253 | 32% | name+values | 59.48 | [0, 0, 0, 0, 0, 0, 0, 0, 0] |  |  |  | Serum |  | Galactose-alpha-1,3-galactose IgE Ab [Units/volume] in Serum |
| 2789 | s-allige | u/ml | u/ml | 1771 | 666 | 38% | name+unit+values | 0 | [0.12, 0.18, 0.31, 0.5, 0.83, 1.38, 2.4, 4.5, 12] | AF[,0.35] AM[0,0.35] MF[,0.35] MM[,0.35] | N[33];A[12];H[1055] | S -Allergeeni, IgE-vasta-aineet | Serum |  | Allergen specific IgE Ab [Units/volume] in Serum |
| 2790 | s-allige |  |  | 2885 | 2256 | 62% | name | 100 |  | AF[0,0.35] AM[0,0.35] MF[,0.35] MM[,0.35] | N[152] | S -Allergeeni, IgE-vasta-aineet | Serum |  | Allergen specific IgE Ab [Units/volume] in Serum |
| 2791 | s-altalte | u/ml | u/ml | 37 | 36 | 24% | name+unit | 2.7 |  |  |  | S -Alternaria alternata (m6), IgE-vasta-aineet | Serum |  | Alternaria alternata IgE Ab [Units/volume] in Serum |
| 2792 | s-altalte |  |  | 115 | 113 | 76% | name | 100 |  | AF[0,0.35] AM[0,0.35] | N[62] | S -Alternaria alternata (m6), IgE-vasta-aineet | Serum |  | Alternaria alternata IgE Ab [Units/volume] in Serum |
| 2793 | s-amokige | u/ml | u/ml | 55 | 54 | 47% | name+unit | 0 |  |  |  |  | Serum |  | Amoxicillin IgE Ab [Units/volume] in Serum |
| 2794 | s-ampise | u/ml | u/ml | 133 | 131 | 100% | name+unit+values | 0 | [0.02, 0.02, 0.03, 0.03, 0.03, 0.04, 0.05, 0.06, 0.09] |  | N[77] | S -Ampisilliini (c5), IgE-vasta-aineet | Serum |  | Ampicillin IgE Ab [Units/volume] in Serum |
| 2795 | s-apim10e | u/ml | u/ml | 86 | 83 | 80% | name+unit+values | 2.33 | [0, 0, 0, 0.01, 0.01, 0.01, 0.02, 0.03, 0.8] |  | N[8];A[9] |  | Serum |  | Honey bee venom recombinant rApi m 10 IgE Ab [Units/volume] in Serum |
| 2796 | s-appelse | u/ml | u/ml | 87 | 84 | 62% | name+unit+values | 1.15 | [0, 0, 0, 0.01, 0.01, 0.02, 0.03, 0.06, 0.15] |  | N[29] | S -Appelsiini (f33), IgE-vasta-aineet | Serum |  | Orange IgE Ab [Units/volume] in Serum |
| 2797 | s-appelse |  |  | 54 | 50 | 38% | name | 88.89 |  |  | N[10] | S -Appelsiini (f33), IgE-vasta-aineet | Serum |  | Orange IgE Ab [Units/volume] in Serum |
| 2798 | s-aripi | ug/l | ug/l | 131 | 95 | 12% | name+unit+values | 0 | [75.9, 115, 138, 176, 199, 221, 258, 317, 475] |  | N[47] | S -Aripipratsoli | Serum |  | Aripiprazole [Mass/volume] in Serum or Plasma |
| 2799 | s-aripipr | ug/l | ug/l | 156 | 91 | 32% | name+unit+values | 0 | [79.3, 121, 153, 180, 226, 261, 318, 444, 580] |  | N[92] |  | Serum |  | Aripiprazole [Mass/volume] in Serum or Plasma |
| 2800 | s-asiroe | u/ml | u/ml | 105 | 104 | 55% | name+unit+values | 9.52 | [0, 0, 0, 0.01, 0.01, 0.03, 0.12, 0.2, 0.75] |  | N[10];A[15] | S -Acarus siro (d70), IgE-vasta-aineet | Serum |  | Acarus siro IgE Ab [Units/volume] in Serum |
| 2801 | s-asiroe |  |  | 85 | 82 | 45% | name | 92.94 |  |  | N[10] | S -Acarus siro (d70), IgE-vasta-aineet | Serum |  | Acarus siro IgE Ab [Units/volume] in Serum |
| 2802 | s-chipipe | u/ml | u/ml | 69 | 68 | 70% | name+unit+values | 1.45 | [0, 0, 0, 0.01, 0.01, 0.01, 0.02, 0.03, 0.09] |  | N[26] |  | Serum |  | Chickpea IgE Ab [Units/volume] in Serum |
| 2803 | s-chipipe |  |  | 29 | 25 | 30% | name | 100 |  |  |  |  | Serum |  | Chickpea IgE Ab [Units/volume] in Serum |
| 2804 | s-dpteroe | u/ml | u/ml | 5946 | 5387 | 50% | name+unit+values | 1.65 | [0.03, 0.04, 0.05, 0.09, 0.13, 0.22, 0.41, 0.79, 2.36] | AF[0,0.35] AM[0,0.35] MF[0,0.35] MM[,0.35] | N[1954];A[807];H[981] | S -Dermatophagoides pteronyssinus (d1), IgE-vasta-aineet | Serum |  | Dermatophagoides pteronyssinus IgE Ab [Units/volume] in Serum |
| 2805 | s-dpteroe |  |  | 5888 | 5622 | 50% | name+values | 91.78 | [0.03, 0.06, 0.11, 0.16, 0.29, 0.44, 0.74, 1.18, 2.89] | AF[0,0.35] AM[0,0.35] MF[0,0.35] MM[0,0.35] | N[1162];A[112];H[105] | S -Dermatophagoides pteronyssinus (d1), IgE-vasta-aineet | Serum |  | Dermatophagoides pteronyssinus IgE Ab [Units/volume] in Serum |
| 2806 | s-gpenige | u/ml | u/ml | 61 | 60 | 29% | name+unit+values | 0 | [0, 0, 0, 0.01, 0.01, 0.01, 0.02, 0.03, 0.19] |  |  | S -Penisilliini G, IgE-vasta-aineet | Serum |  | Penicillin G IgE Ab [Units/volume] in Serum |
| 2807 | s-gpenige |  |  | 149 | 142 | 71% | name | 100 |  |  | N[28] | S -Penisilliini G, IgE-vasta-aineet | Serum |  | Penicillin G IgE Ab [Units/volume] in Serum |
| 2808 | s-rapim1e | u/ml | u/ml | 250 | 231 | 77% | name+unit+values | 0 | [0, 0, 0, 0, 0, 0.01, 0.01, 0.02, 0.18] |  | N[69];A[15];H[6] | S -Mehiläinen, rekombinantti (rApi m 1 Phospholipase A2, i208), IgE vasta-aineet | Serum |  | Honey bee venom recombinant rApi m 1 IgE Ab [Units/volume] in Serum |
| 2809 | s-vpenige | u/ml | u/ml | 78 | 77 | 34% | name+unit+values | 0 | [0, 0.01, 0.01, 0.01, 0.02, 0.03, 0.04, 0.1, 0.51] |  | A[7] | S -Penisilliini V, IgE-vasta-aineet | Serum |  | Penicillin V IgE Ab [Units/volume] in Serum |
| 2810 | s-vpenige |  |  | 152 | 146 | 66% | name | 100 |  |  | N[28] | S -Penisilliini V, IgE-vasta-aineet | Serum |  | Penicillin V IgE Ab [Units/volume] in Serum |
| 2811 | sk-padihot |  |  | 26373 | 21421 | 100% | name | 100 |  |  | N[2775];A[78];AA[242] | Sk-Ihottumanäytteen histologinen tutkimus | Skin |  | Skin biopsy histology study |

