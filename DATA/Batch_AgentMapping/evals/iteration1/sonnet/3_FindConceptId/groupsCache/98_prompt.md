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
Here is group 98.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3020321 | Streptococcus agalactiae [Presence] in Vaginal fluid by Organism specific culture | LOINC | TRUE |  | 1.000 | 216,800 |
| 1175573 | Streptococcus agalactiae DNA [Presence] in Vaginal fluid by NAA with probe detection | LOINC | TRUE |  | 1.000 | 0 |
| 3007625 | Streptococcus pneumoniae Ag [Presence] in Specimen | LOINC | TRUE |  | 1.000 | 7,690 |
| 3033319 | Streptococcus pyogenes Ag [Presence] in Throat | LOINC | TRUE |  | 1.000 | 993,040 |
| 3024135 | Streptococcus.beta-hemolytic [Presence] in Throat by Organism specific culture | LOINC | TRUE |  | 1.000 | 60,470 |
| 3045274 | Streptococcus pneumoniae IgG Ab [Mass/volume] in Serum | LOINC | TRUE | ug/L | 0.973 | 0 |
| 3053028 | Streptococcus sp identified in Specimen by Organism specific culture | LOINC | TRUE |  | 0.941 | 5,980 |
| 3043253 | Streptococcus pneumoniae IgG Ab [Mass/volume] in Serum by Immunoassay | LOINC | TRUE | mg/L | 0.936 | 0 |
| 37019817 | Streptococcus agalactiae DNA [Presence] in Vag+Rectum by NAA with probe detection | LOINC | TRUE |  | 0.930 | 8,060 |
| 36204005 | Streptococcus pneumoniae Danish serotype 19F IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.930 | 65,180 |
| 37020939 | Streptococcus agalactiae DNA [Presence] in Genital specimen by NAA with probe detection | LOINC | TRUE |  | 0.925 | 0 |
| 3030009 | Streptococcus pneumoniae capsular polysaccharide IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.925 | 0 |
| 36204094 | Streptococcus pneumoniae Danish serotype 23F IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.925 | 64,960 |
| 3005260 | Streptococcus pneumoniae Danish serotype 9V IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.924 | 63,340 |
| 3048882 | Streptococcus agalactiae DNA [Presence] in Specimen by NAA with probe detection | LOINC | TRUE |  | 0.922 | 313,510 |
| 3000124 | Streptococcus pneumoniae Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.922 | 0 |
| 3004484 | Streptococcus pneumoniae Ag [Presence] in Sputum | LOINC | TRUE |  | 0.920 | 0 |
| 3000899 | Streptococcus pneumoniae Danish serotype 7F IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.917 | 63,760 |
| 3009873 | Streptococcus pneumoniae Ag [Presence] in Specimen by Latex agglutination | LOINC | TRUE |  | 0.917 | 4,590 |
| 3006665 | Streptococcus pneumoniae Danish serotype 18C IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.917 | 65,290 |
| 3022344 | Streptococcus pneumoniae IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.917 | 0 |
| 3007023 | Streptococcus pneumoniae Ag [Presence] in Serum | LOINC | TRUE |  | 0.915 | 17,890 |
| 36203922 | Streptococcus pneumoniae Danish serotype 14 IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.914 | 64,750 |
| 36204002 | Streptococcus pneumoniae Danish serotype 19F IgG Ab [Mass/volume] in Serum by Immunoassay | LOINC | TRUE | mg/L | 0.909 | 22,450 |
| 3005665 | Streptococcus pneumoniae Danish serotype 6B IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.908 | 64,670 |
| 3011363 | Streptococcus pneumoniae Ag [Presence] in Urine | LOINC | TRUE |  | 0.907 | 153,240 |
| 1988536 | Streptococcus agalactiae DNA [Presence] in Urine by NAA with probe detection | LOINC | TRUE |  | 0.907 | 0 |
| 3041754 | Streptococcus pneumoniae Danish serotype 9V IgG Ab [Mass/volume] in Serum by Immunoassay | LOINC | TRUE | mg/L | 0.906 | 22,090 |
| 36204091 | Streptococcus pneumoniae Danish serotype 23F IgG Ab [Mass/volume] in Serum by Immunoassay | LOINC | TRUE | mg/L | 0.906 | 23,040 |
| 21491660 | Streptococcus pyogenes Ag [Presence] in Throat by Rapid immunoassay | LOINC | TRUE |  | 0.904 | 174,950 |
| 3024740 | Streptococcus.beta-hemolytic [Presence] in Specimen by Organism specific culture | LOINC | TRUE |  | 0.903 | 1,086,600 |
| 3003736 | Streptococcus agalactiae [Presence] in Cervix by Organism specific culture | LOINC | TRUE |  | 0.902 | 0 |
| 3015683 | Streptococcus pneumoniae Ag [Presence] in Specimen by Immunofluorescence | LOINC | TRUE |  | 0.901 | 0 |
| 3029357 | Streptococcus pneumoniae capsular polysaccharide IgG Ab [Mass/volume] in Serum by Immunoassay | LOINC | TRUE | mg/L | 0.900 | 0 |
| 3039571 | Streptococcus pneumoniae Danish serotype 18C IgG Ab [Mass/volume] in Serum by Immunoassay | LOINC | TRUE | mg/L | 0.899 | 22,520 |
| 36204187 | Streptococcus pneumoniae Danish serotype 4 IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.898 | 65,120 |
| 36204029 | Streptococcus pneumoniae Danish serotype 22F IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.898 | 17,890 |
| 36203821 | Streptococcus pneumoniae Danish serotype 1 IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.898 | 63,060 |
| 3036000 | Streptococcus agalactiae [Presence] in Specimen by Organism specific culture | LOINC | TRUE |  | 0.898 | 196,250 |
| 36204373 | Streptococcus pneumoniae Danish serotype 9N IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.897 | 62,030 |
| 3002638 | Streptococcus agalactiae [Presence] in Genital specimen by Organism specific culture | LOINC | TRUE |  | 0.896 | 182,970 |
| 36204286 | Streptococcus pneumoniae Danish serotype 5 IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.896 | 34,490 |
| 3029920 | Streptococcus pneumoniae capsular polysaccharide IgG2 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.895 | 0 |
| 36203923 | Streptococcus pneumoniae Danish serotype 14 IgG Ab [Mass/volume] in Serum by Immunoassay | LOINC | TRUE | mg/L | 0.894 | 23,340 |
| 648685 | Streptococcus pneumoniae IgG Ab [Measurement] in Serum | LOINC | FALSE |  | 0.894 | 0 |
| 1469780 | Streptococcus agalactiae DNA [Presence] in Body fluid by NAA with non-probe detection | LOINC | TRUE |  | 0.894 | 0 |
| 3025151 | Streptococcus pneumoniae IgM Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.893 | 0 |
| 3012475 | Bacteria identified in Throat by Culture | LOINC | TRUE |  | 0.893 | 765,930 |
| 36204003 | Streptococcus pneumoniae Danish serotype 19F IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.892 | 0 |
| 36203997 | Streptococcus pneumoniae Danish serotype 18F IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.892 | 0 |
| 3008051 | Streptococcus pyogenes Ag [Presence] in Specimen | LOINC | TRUE |  | 0.890 | 33,370 |
| 3014536 | Streptococcus agalactiae Ag [Presence] in Throat | LOINC | TRUE |  | 0.890 | 4,300 |
| 3041896 | Streptococcus pneumoniae Danish serotype 7F IgG Ab [Mass/volume] in Serum by Immunoassay | LOINC | TRUE | mg/L | 0.890 | 22,420 |
| 3000712 | Streptococcus pneumoniae Danish serotype 9V IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.889 | 0 |
| 37021509 | Streptococcus agalactiae DNA [Presence] by NAA with probe detection in Positive blood culture | LOINC | TRUE |  | 0.888 | 2,410 |
| 1988894 | Streptococcus agalactiae DNA [Presence] in Cerebral spinal fluid by NAA with probe detection | LOINC | TRUE |  | 0.887 | 0 |
| 36204001 | Streptococcus pneumoniae Danish serotype 19F Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.887 | 13,400 |
| 36203231 | Streptococcus pneumoniae Danish serotype 12F IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.886 | 62,290 |
| 43055441 | Streptococcus agalactiae [Presence] in Vag+Rectum by Organism specific culture | LOINC | TRUE |  | 0.886 | 195,930 |
| 3017364 | Streptococcus pyogenes Ag [Presence] in Throat by Immunofluorescence | LOINC | TRUE |  | 0.886 | 4,280 |
| 646031 | Streptococcus pneumoniae Danish serotype 19F IgG Ab [Measurement] in Serum | LOINC | FALSE |  | 0.885 | 0 |
| 3031967 | Streptococcus pneumoniae 4 serotypes IgG panel [Mass/volume] - Serum | LOINC | TRUE |  | 0.885 | 0 |
| 3038550 | Streptococcus pneumoniae Danish serotype 6B IgG Ab [Mass/volume] in Serum by Immunoassay | LOINC | TRUE | mg/L | 0.883 | 22,320 |
| 3024832 | Streptococcus pneumoniae Danish serotype 18C IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.883 | 0 |
| 3032017 | Streptococcus pneumoniae Danish serotype 19B IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.881 | 0 |
| 36204292 | Streptococcus pneumoniae Danish serotype 6A IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.881 | 1,460 |
| 36204285 | Streptococcus pneumoniae Danish serotype 5 IgG Ab [Mass/volume] in Serum by Immunoassay | LOINC | TRUE | mg/L | 0.881 | 11,430 |
| 36204370 | Streptococcus pneumoniae Danish serotype 9N IgG Ab [Mass/volume] in Serum by Immunoassay | LOINC | TRUE | mg/L | 0.880 | 21,990 |
| 648075 | Streptococcus pneumoniae Danish serotype 9V IgG Ab [Measurement] in Serum | LOINC | FALSE |  | 0.880 | 0 |
| 1469798 | Fungus identified in Vaginal fluid by Culture | LOINC | TRUE |  | 0.879 | 0 |
| 36204188 | Streptococcus pneumoniae Danish serotype 4 IgG Ab [Mass/volume] in Serum by Immunoassay | LOINC | TRUE | mg/L | 0.879 | 22,230 |
| 1469941 | Gardnerella vaginalis DNA [Presence] in Vaginal fluid by NAA with probe detection | LOINC | TRUE |  | 0.879 | 0 |
| 3018048 | Streptococcus pneumoniae Danish serotype 7F IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.879 | 0 |
| 1616546 | Streptococcus agalactiae DNA [Presence] in Synovial fluid by NAA with non-probe detection | LOINC | TRUE |  | 0.879 | 0 |
| 647010 | Streptococcus pyogenes Ag [Measurement] in Throat | LOINC | FALSE |  | 0.878 | 0 |
| 646760 | Streptococcus pneumoniae Danish serotype 7F IgG Ab [Measurement] in Serum | LOINC | FALSE |  | 0.873 | 0 |
| 3026606 | Streptococcus pneumoniae Danish serotype 7F Ab [Mass/volume] in Serum | LOINC | TRUE | ug/L | 0.873 | 7,690 |
| 3042206 | Streptococcus agalactiae Ag [Presence] in Vaginal fluid | LOINC | TRUE |  | 0.871 | 0 |
| 3002619 | Bacteria identified in Specimen by Culture | LOINC | TRUE |  | 0.868 | 12,736,890 |
| 3025722 | Staphylococcus sp identified in Specimen by Organism specific culture | LOINC | TRUE |  | 0.867 | 5,200 |
| 3005264 | Streptococcus pneumoniae Danish serotype 6B IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.865 | 0 |
| 3014286 | Streptococcus pneumoniae Ag [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 0.864 | 5,680 |
| 3000924 | Streptococcus pyogenes [Presence] in Throat by Organism specific culture | LOINC | TRUE |  | 0.861 | 3,361,380 |
| 3007861 | Streptococcus pneumoniae Danish serotype 7F IgG Ab [Mass/volume] in Serum --1st specimen | LOINC | TRUE | mg/L | 0.858 | 0 |
| 3018121 | Streptococcus pyogenes Ag [Presence] in Serum | LOINC | TRUE |  | 0.858 | 0 |
| 3025980 | Streptococcus pneumoniae Danish serotype 7F IgG Ab [Units/volume] in Serum by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.858 | 0 |
| 3012734 | Streptococcus pneumoniae Ag [Presence] in Sputum by Immunofluorescence | LOINC | TRUE |  | 0.854 | 0 |
| 3040544 | Streptococcus agalactiae [Presence] in Anal by Organism specific culture | LOINC | TRUE |  | 0.853 | 0 |
| 3042975 | Streptococcus sp identified in Isolate by Organism specific culture | LOINC | TRUE |  | 0.852 | 3,100 |
| 1176136 | Gardnerella vaginalis [Presence] in Vaginal fluid by Organism specific culture | LOINC | TRUE |  | 0.852 | 0 |
| 43533710 | Streptococcus pneumoniae Ag [Presence] in Isolate by Latex agglutination | LOINC | TRUE |  | 0.851 | 0 |
| 1091745 | Staphylococcus sp identified in Specimen | LOINC | TRUE |  | 0.849 | 0 |
| 3001546 | Streptococcus agalactiae [Presence] in Genital lochia by Organism specific culture | LOINC | TRUE |  | 0.847 | 0 |
| 3028269 | Bacteria identified in Vaginal fluid by Aerobe culture | LOINC | TRUE |  | 0.841 | 115,580 |
| 3024461 | Microorganism identified in Specimen by Culture | LOINC | TRUE |  | 0.839 | 3,642,490 |
| 3020915 | Virus identified in Vaginal fluid by Culture | LOINC | TRUE |  | 0.839 | 0 |
| 3036007 | Streptococcus agalactiae [Presence] in Throat by Organism specific culture | LOINC | TRUE |  | 0.837 | 41,320 |
| 4056388 | Organism isolated in vaginal swab by culture | SNOMED | TRUE |  | 0.831 | 1,950 |
| 3044790 | Chlamydia sp identified in Vaginal fluid by Organism specific culture | LOINC | TRUE |  | 0.830 | 0 |
| 3002949 | Streptococcus pyogenes Ag [Presence] in Serum by Agglutination | LOINC | TRUE |  | 0.829 | 0 |
| 3047233 | Neisseria sp identified in Throat by Organism specific culture | LOINC | TRUE |  | 0.828 | 0 |
| 3005214 | Streptococcus.beta-hemolytic [Presence] in Genital specimen by Organism specific culture | LOINC | TRUE |  | 0.827 | 5,460 |
| 3038101 | Streptococcus agalactiae Ag [Presence] in Throat by Immunofluorescence | LOINC | TRUE |  | 0.823 | 1,560 |
| 3035740 | Bacteria identified in Throat by Aerobe culture | LOINC | TRUE |  | 0.822 | 316,740 |
| 3000686 | Virus identified in Throat by Culture | LOINC | TRUE |  | 0.819 | 0 |
| 3045330 | Bacteria identified in Cervix by Culture | LOINC | TRUE |  | 0.817 | 77,980 |
| 3017611 | Mycoplasma sp identified in Specimen by Organism specific culture | LOINC | TRUE |  | 0.815 | 4,240 |
| 3045560 | Bacteria # 2 identified in Specimen by Culture | LOINC | TRUE |  | 0.814 | 191,810 |
| 3028371 | Actinomyces sp identified in Specimen by Organism specific culture | LOINC | TRUE |  | 0.810 | 13,720 |
| 3015969 | Actinobacillus sp identified in Specimen by Organism specific culture | LOINC | TRUE |  | 0.809 | 0 |
| 3010629 | Chlamydia sp identified in Throat by Organism specific culture | LOINC | TRUE |  | 0.806 | 0 |
| 37020272 | Bordetella sp identified in Throat by Organism specific culture | LOINC | TRUE |  | 0.799 | 0 |
| 1091594 | Streptococcus.beta-hemolytic [Presence] in Specimen | LOINC | TRUE |  | 0.799 | 0 |
| 3042263 | Yeast identified in Genital specimen by Organism specific culture | LOINC | TRUE |  | 0.798 | 0 |
| 3010936 | Mycoplasma sp and Ureaplasma sp [Identifier] in Vaginal fluid by Organism specific culture | LOINC | TRUE |  | 0.788 | 0 |
| 4056285 | Organism isolated in high vaginal swab by culture | SNOMED | TRUE |  | 0.787 | 0 |
| 1091932 | Fungus identified in Throat by Culture | LOINC | TRUE |  | 0.787 | 0 |
| 3036266 | Bacteria # 2 identified in Throat by Aerobe culture | LOINC | TRUE |  | 0.786 | 0 |
| 3022562 | Streptococcus pyogenes [Presence] in Specimen by Organism specific culture | LOINC | TRUE |  | 0.780 | 96,860 |
| 3011263 | Bordetella pertussis [Presence] in Throat by Organism specific culture | LOINC | TRUE |  | 0.776 | 0 |
| 36305005 | Neisseria meningitidis [Presence] in Throat by Organism specific culture | LOINC | TRUE |  | 0.766 | 0 |
| 3026966 | Neisseria gonorrhoeae [Presence] in Throat by Organism specific culture | LOINC | TRUE |  | 0.764 | 4,500 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2698 | -stpnag |  |  | 4316 | 3720 | 100% | name | 100 |  |  | N[116];A[124] | -Streptococcus pneumoniae, antigeeni |  |  | Streptococcus pneumoniae Ag [Presence] in Specimen |
| 2699 | -strjvi |  |  | 4358 | 3639 | 100% | name | 100 |  |  | N[1091];A[1346] | -Streptococcus, jatkoviljely (seulottu näyte) |  |  | Streptococcus sp identified in Specimen by Culture |
| 2700 | fl-gyn-hoi |  |  | 722 | 625 | 100% | name | 100 |  |  | N[54] |  | Vaginal discharge |  | Microorganism identified in Vaginal fluid by Culture |
| 2701 | fl-strbnho |  |  | 11655 | 9101 | 100% | name | 100 |  |  | N[5609];A[776] | Fl-Streptococcus agalactiae (B), nukleiinihappo (kval) | Vaginal discharge |  | Streptococcus agalactiae DNA [Presence] in Vaginal fluid by NAA with probe detection |
| 2702 | fl-strbvi |  |  | 23255 | 14058 | 100% | name | 100 |  |  | N[184];A[543] | Fl-Streptococcus agalactiae (B), viljely | Vaginal discharge |  | Streptococcus agalactiae [Presence] in Vaginal fluid by Organism specific culture |
| 2703 | ps-stra-ag |  |  | 621 | 413 | 100% | name | 100 |  |  | A[36] |  | Pharyngeal secretion | Antigen | Streptococcus pyogenes Ag [Presence] in Throat |
| 2704 | ps-straag |  |  | 92279 | 60227 | 100% | name | 99.96 |  |  | N[5167];A[1814];POS[11];NEG[30] | Ps-Streptococcus pyogenes (A), antigeeni | Pharyngeal secretion |  | Streptococcus pyogenes Ag [Presence] in Throat |
| 2705 | ps-strcult |  |  | 3207 | 2416 | 100% | name | 100 |  |  |  |  | Pharyngeal secretion |  | Streptococcus sp identified in Throat by Culture |
| 2706 | ps-strjvi |  |  | 8075 | 6309 | 100% | name | 100 |  |  | N[80];A[3297] |  | Pharyngeal secretion |  | Streptococcus sp identified in Throat by Culture |
| 2707 | ps-strvi |  |  | 165979 | 98863 | 100% | name | 100 |  |  | N[28358];A[3551] | Ps-Streptococcus, viljely (hemolyyttiset streptokokit) | Pharyngeal secretion |  | Streptococcus.beta-hemolytic [Presence] in Throat by Organism specific culture |
| 2708 | s-stpn1 | mg/l | mg/l | 468 | 332 | 59% | name+unit+values | 0 | [0.056, 0.098, 0.18, 0.33, 0.47, 0.74, 1.2, 2.4, 6.1] |  | N[127] |  | Serum |  | Streptococcus pneumoniae 1 IgG Ab [Mass/volume] in Serum |
| 2709 | s-stpn1 |  |  | 321 | 226 | 41% | name+values | 69.78 | [0.039, 0.075, 0.17, 0.26, 0.42, 0.82, 1.2, 2.3, 6.2] |  | N[36] |  | Serum |  | Streptococcus pneumoniae 1 IgG Ab [Mass/volume] in Serum |
| 2710 | s-stpn14 | mg/l | mg/l | 447 | 313 | 58% | name+unit+values | 0 | [0.18, 0.32, 0.65, 1.1, 1.7, 2.7, 3.9, 5.8, 12] |  | N[112] |  | Serum |  | Streptococcus pneumoniae 14 IgG Ab [Mass/volume] in Serum |
| 2711 | s-stpn14 |  |  | 323 | 223 | 42% | name | 74.92 |  |  | N[51] |  | Serum |  | Streptococcus pneumoniae 14 IgG Ab [Mass/volume] in Serum |
| 2712 | s-stpn18c | mg/l | mg/l | 547 | 363 | 71% | name+unit+values | 0 | [0.054, 0.11, 0.22, 0.37, 0.6, 0.86, 1.5, 3, 7] |  | N[148] |  | Serum |  | Streptococcus pneumoniae 18C IgG Ab [Mass/volume] in Serum |
| 2713 | s-stpn18c |  |  | 223 | 148 | 29% | name+values | 50.22 | [0.038, 0.078, 0.14, 0.22, 0.5, 0.67, 1.3, 2.4, 4.6] |  | N[15] |  | Serum |  | Streptococcus pneumoniae 18C IgG Ab [Mass/volume] in Serum |
| 2714 | s-stpn19f | mg/l | mg/l | 506 | 340 | 66% | name+unit+values | 0 | [0.1, 0.17, 0.27, 0.52, 0.85, 1.3, 2.6, 4.5, 9.5] |  | N[128] |  | Serum |  | Streptococcus pneumoniae 19F IgG Ab [Mass/volume] in Serum |
| 2715 | s-stpn19f |  |  | 264 | 180 | 34% | name+values | 63.64 | [0.078, 0.13, 0.19, 0.33, 0.7, 1.3, 2.6, 4, 5.8] |  | N[35] |  | Serum |  | Streptococcus pneumoniae 19F IgG Ab [Mass/volume] in Serum |
| 2716 | s-stpn23f | mg/l | mg/l | 526 | 348 | 68% | name+unit+values | 0 | [0.046, 0.1, 0.19, 0.36, 0.53, 0.91, 1.6, 2.9, 8.7] |  | N[140] |  | Serum |  | Streptococcus pneumoniae 23F IgG Ab [Mass/volume] in Serum |
| 2717 | s-stpn23f |  |  | 244 | 165 | 32% | name+values | 59.43 | [0.037, 0.086, 0.17, 0.33, 0.57, 0.84, 1.3, 2.1, 4.4] |  | N[23] |  | Serum |  | Streptococcus pneumoniae 23F IgG Ab [Mass/volume] in Serum |
| 2718 | s-stpn4 | mg/l | mg/l | 440 | 307 | 57% | name+unit+values | 0 | [0.055, 0.087, 0.14, 0.21, 0.3, 0.52, 0.83, 1.6, 3.2] |  | N[123] |  | Serum |  | Streptococcus pneumoniae 4 IgG Ab [Mass/volume] in Serum |
| 2719 | s-stpn4 |  |  | 330 | 233 | 43% | name+values | 72.73 | [0.05, 0.088, 0.13, 0.18, 0.26, 0.4, 0.52, 1.4, 2.2] |  | N[40] |  | Serum |  | Streptococcus pneumoniae 4 IgG Ab [Mass/volume] in Serum |
| 2720 | s-stpn5 | mg/l | mg/l | 404 | 297 | 52% | name+unit+values | 0 | [0.077, 0.13, 0.22, 0.34, 0.49, 0.81, 1.3, 2.4, 5] |  | N[117] |  | Serum |  | Streptococcus pneumoniae 5 IgG Ab [Mass/volume] in Serum |
| 2721 | s-stpn5 |  |  | 368 | 255 | 48% | name | 81.52 |  |  | N[46] |  | Serum |  | Streptococcus pneumoniae 5 IgG Ab [Mass/volume] in Serum |
| 2722 | s-stpn6b | mg/l | mg/l | 480 | 328 | 62% | name+unit+values | 0 | [0.04, 0.068, 0.12, 0.22, 0.4, 0.69, 1.3, 2.4, 5.6] |  | N[125] |  | Serum |  | Streptococcus pneumoniae 6B IgG Ab [Mass/volume] in Serum |
| 2723 | s-stpn6b |  |  | 290 | 198 | 38% | name+values | 66.21 | [0.038, 0.048, 0.083, 0.2, 0.33, 0.49, 0.87, 1.7, 3.5] |  | N[38] |  | Serum |  | Streptococcus pneumoniae 6B IgG Ab [Mass/volume] in Serum |
| 2724 | s-stpn7f | mg/l | mg/l | 542 | 355 | 70% | name+unit+values | 0 | [0.071, 0.15, 0.26, 0.48, 0.7, 1.2, 1.9, 2.8, 5.1] |  | N[140] |  | Serum |  | Streptococcus pneumoniae 7F IgG Ab [Mass/volume] in Serum |
| 2725 | s-stpn7f |  |  | 230 | 148 | 30% | name+values | 49.13 | [0.069, 0.15, 0.22, 0.32, 0.62, 1, 1.8, 3.6, 5.5] |  | N[23] |  | Serum |  | Streptococcus pneumoniae 7F IgG Ab [Mass/volume] in Serum |
| 2726 | s-stpn9v | mg/l | mg/l | 485 | 331 | 63% | name+unit+values | 0 | [0.038, 0.072, 0.11, 0.18, 0.26, 0.41, 0.65, 1.4, 3.4] |  | N[133] |  | Serum |  | Streptococcus pneumoniae 9V IgG Ab [Mass/volume] in Serum |
| 2727 | s-stpn9v |  |  | 285 | 193 | 37% | name+values | 63.51 | [0.035, 0.064, 0.12, 0.2, 0.35, 0.62, 1.1, 2.6, 4.2] |  | N[30] |  | Serum |  | Streptococcus pneumoniae 9V IgG Ab [Mass/volume] in Serum |

