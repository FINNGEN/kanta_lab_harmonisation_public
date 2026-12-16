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
Here is group 103.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3001122 | Ferritin [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 1.000 | 17,170,840 |
| 3017461 | Flecainide [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 1.000 | 0 |
| 3033888 | Pepsinogen I [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 1.000 | 22,490 |
| 3004768 | Phthalic anhydride IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 1.000 | 0 |
| 3028110 | Bile acid [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.981 | 231,370 |
| 3013364 | Pepsinogen [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.971 | 14,780 |
| 3022426 | Pepsinogen II [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.958 | 22,490 |
| 3017606 | Phthalic anhydride IgG Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.946 | 0 |
| 3035798 | Bile acid.dihydroxy [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.937 | 0 |
| 3018140 | Phthalic anhydride IgM Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.937 | 0 |
| 3006689 | Flecainide [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.927 | 3,030 |
| 40764058 | Phthalic anhydride IgE Ab/IgE total in Serum | LOINC | TRUE | % | 0.921 | 0 |
| 3034882 | Bile acid.trihydroxy [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.916 | 0 |
| 3011961 | Ferritin [Mass/volume] in Blood | LOINC | TRUE | ug/L | 0.915 | 188,280 |
| 40768793 | Breast Pathology biopsy report | LOINC | TRUE |  | 0.914 | 0 |
| 40768797 | Stomach Pathology biopsy report | LOINC | TRUE |  | 0.911 | 0 |
| 3034272 | Phthalic anhydride IgG Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.908 | 0 |
| 36031892 | Tetrachlorophthalic anhydride IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.907 | 0 |
| 3015242 | Ferritin [Mass/volume] in Serum or Plasma by Immunoassay | LOINC | TRUE | ug/L | 0.905 | 1,296,910 |
| 3004053 | ERBB2 gene duplication [Presence] in Tissue by FISH | LOINC | TRUE |  | 0.905 | 7,920 |
| 3010424 | Ferritin [Moles/volume] in Serum or Plasma | LOINC | TRUE | pmol/L | 0.903 | 132,980 |
| 3038198 | Pepsinogen [Mass/volume] in Blood | LOINC | TRUE | ug/L | 0.901 | 0 |
| 3034423 | Pepsinogen I [Mass/volume] in Urine | LOINC | TRUE | ug/L | 0.896 | 0 |
| 3034274 | Bile acid [Moles/volume] in Serum --fasting | LOINC | TRUE | umol/L | 0.893 | 2,110 |
| 37171141 | Phthalic anhydride specific IgE antibody arbitrary concentration in serum | SNOMED | TRUE |  | 0.892 | 0 |
| 645964 | Ferritin [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.890 | 0 |
| 3039156 | BRAF gene targeted mutation analysis in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.890 | 5,490 |
| 42870325 | Hepcidin 25 amino acid peptide [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.890 | 0 |
| 36305726 | Ferritin goal [Mass/volume] Serum or Plasma | LOINC | TRUE |  | 0.890 | 0 |
| 3014444 | EGFR gene mutations tested for in Blood or Tissue by Molecular genetics method Nominal | LOINC | TRUE |  | 0.885 | 25,540 |
| 1259735 | BRAF gene mutations tested for in Blood or Tissue by Molecular genetics method Nominal | LOINC | TRUE |  | 0.883 | 0 |
| 3017241 | Methyltetrahydrophthalic anhydride (MTHPA) IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.879 | 0 |
| 3041404 | Ferritin [Mass/volume] in Body fluid | LOINC | TRUE | ug/L | 0.879 | 1,065,490 |
| 3016175 | Maleic anhydride IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.877 | 0 |
| 3026217 | Bile acid [Mass/volume] in Serum | LOINC | TRUE | ug/L | 0.877 | 1,310 |
| 3030847 | Flecainide [Mass/volume] in Serum or Plasma --trough | LOINC | TRUE | mg/L | 0.876 | 0 |
| 3028276 | BCL2 gene rearrangements [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.873 | 1,400 |
| 3002400 | Iron [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.872 | 16,730,830 |
| 3052622 | Pro-hepcidin [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.871 | 0 |
| 37208752 | Ferritin mass concentration in plasma | SNOMED | TRUE |  | 0.869 | 0 |
| 645204 | Flecainide [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.868 | 0 |
| 37208753 | Ferritin mass concentration in serum | SNOMED | TRUE |  | 0.866 | 0 |
| 3024473 | Bile acid.dihydroxy [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.864 | 0 |
| 3020893 | t(14;18)(q32;q21.3)(IGH,BCL2) fusion transcript [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.860 | 0 |
| 1259807 | Pepsinogen I/Pepsinogen II [Mass Ratio] in Serum | LOINC | TRUE | % | 0.859 | 0 |
| 3020883 | Hexahydrophthalic anhydride (HHPA) IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.858 | 0 |
| 3029954 | Bile acid [Moles/volume] in Body fluid | LOINC | TRUE | umol/L | 0.858 | 0 |
| 3031879 | Bile acid fractions panel [Moles/volume] - Serum or Plasma | LOINC | TRUE |  | 0.852 | 0 |
| 3037869 | Flecainide [Presence] in Serum or Plasma | LOINC | TRUE |  | 0.852 | 0 |
| 3026138 | Bile acid.trihydroxy [Mass/volume] in Serum or Plasma | LOINC | TRUE | mg/L | 0.850 | 0 |
| 43533747 | Bile acid [Moles/volume] in Urine | LOINC | TRUE | umol/L | 0.849 | 0 |
| 40761516 | BRAF gene p.Val600Glu [Presence] in Tissue by Molecular genetics method | LOINC | TRUE |  | 0.839 | 9,250 |
| 3023763 | Trypsinogen [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.838 | 0 |
| 1176428 | BRAF gene p.Val600Lys [Presence] in Tissue by Molecular genetics method | LOINC | TRUE |  | 0.836 | 0 |
| 44816752 | ERBB2 gene copy number/nucleus in Tissue by FISH | LOINC | TRUE | 1 | 0.834 | 2,080 |
| 3030596 | Flecainide [Mass/volume] in Serum or Plasma --peak | LOINC | TRUE | mg/L | 0.833 | 0 |
| 1616707 | BRAF gene V600 mutations [Identifier] in Tissue by Molecular genetics method Nominal | LOINC | TRUE |  | 0.828 | 0 |
| 3011771 | t(14;18)(q32;q21.3)(IGH,BCL2) fusion transcript major break points [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.825 | 0 |
| 3010969 | Propafenone [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.824 | 0 |
| 37160139 | Flecainide mass concentration in plasma | SNOMED | TRUE |  | 0.823 | 0 |
| 3016769 | BCL6 gene rearrangements [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.823 | 0 |
| 1617486 | ERBB2 gene duplication in Tumor by FISH | LOINC | TRUE |  | 0.821 | 0 |
| 21492156 | BCL2 gene rearrangements [Presence] in Blood or Tissue by FISH | LOINC | TRUE |  | 0.821 | 0 |
| 3023652 | t(14;18)(q32;q21.3)(IGH,BCL2) fusion transcript minor break points [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.818 | 0 |
| 40758885 | EGFR gene exon 19 deletion [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.813 | 2,430 |
| 3036317 | Flecainide [Mass/volume] in Urine | LOINC | TRUE | mg/L | 0.811 | 0 |
| 3025883 | Mexiletine [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.810 | 0 |
| 3022948 | Iron [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.809 | 324,020 |
| 3000275 | Trypsinogen I Free [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.809 | 0 |
| 3014050 | t(14;18)(q32;q21.3)(IGH,BCL2) cells/Cells.total in Blood or Tissue by Molecular genetics method | LOINC | TRUE | % | 0.807 | 2,500 |
| 3031888 | t(14;18)(q32;q21.3)(IGH,BCL2) fusion transcript major break points [Presence] in Bone marrow by Molecular genetics method | LOINC | TRUE |  | 0.804 | 0 |
| 35976969 | EGFR gene amplification measurement | OMOP Genomic | FALSE |  | 0.803 | 0 |
| 40758891 | EGFR gene exon 20 insertion [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.803 | 2,430 |
| 40761583 | BRAF gene mutations found [Identifier] in Blood or Tissue by Molecular genetics method Nominal | LOINC | TRUE |  | 0.798 | 3,380 |
| 4017223 | Pepsinogen I measurement | SNOMED | TRUE |  | 0.796 | 0 |
| 35976975 | ERBB2 gene amplification measurement | OMOP Genomic | FALSE |  | 0.795 | 0 |
| 3009224 | EGFR gene mutations found [Identifier] in Blood or Tissue by Molecular genetics method Nominal | LOINC | TRUE |  | 0.795 | 7,700 |
| 3030128 | t(14;18)(q32;q21.3)(IGH,BCL2) fusion transcript minor break points [Presence] in Bone marrow by Molecular genetics method | LOINC | TRUE |  | 0.795 | 0 |
| 3032386 | ERBB2 gene copy number/Chromosome 17 copy number in Tissue by FISH | LOINC | TRUE |  | 0.794 | 5,900 |
| 40768804 | Tissue Pathology biopsy report | LOINC | TRUE |  | 0.791 | 17,650 |
| 3021925 | Trypsin+Trypsinogen [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.788 | 0 |
| 3052662 | Ceruloplasmin [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.788 | 0 |
| 45770651 | BRAF targeted genetic test | SNOMED | TRUE |  | 0.786 | 0 |
| 44816777 | ERBB2 gene (HER2) duplication associated observations panel - Tissue by FISH | LOINC | TRUE |  | 0.785 | 0 |
| 40758887 | EGFR gene c.2573T>G [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.785 | 2,430 |
| 3966100 | ESR1 gene mutation panel - Tissue by Molecular genetics method | LOINC | TRUE |  | 0.784 | 0 |
| 3965730 | MYC gene amplification in Tissue by FISH | LOINC | TRUE |  | 0.784 | 0 |
| 37160530 | Human epidermal growth factor receptor 2 gene amplification detected | SNOMED | TRUE |  | 0.781 | 0 |
| 21492141 | BCL6 gene rearrangements [Presence] in Blood or Tissue by FISH | LOINC | TRUE |  | 0.778 | 0 |
| 1259584 | ERBB2 gene mutations tested for in Blood or Tissue by Molecular genetics method Nominal | LOINC | TRUE |  | 0.778 | 0 |
| 40758886 | EGFR gene c.2156G>C+2155G>A+2155G>T [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.777 | 0 |
| 3002903 | Transferrin [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.776 | 35,660 |
| 40758890 | EGFR gene c.2369C>T [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.772 | 2,430 |
| 40758888 | EGFR gene c.2582T>A [Presence] in Blood or Tissue by Molecular genetics method | LOINC | TRUE |  | 0.771 | 2,430 |
| 3016115 | Histidine [Moles/volume] in Serum or Plasma | LOINC | TRUE | umol/L | 0.768 | 30,640 |
| 37477005 | Detection of BRAF serine/threonine kinase gene mutation | SNOMED | FALSE |  | 0.767 | 0 |
| 40765802 | TOP2A gene 17q21-22 deletion and duplication mutation analysis [Presence] in Tissue by FISH | LOINC | TRUE |  | 0.767 | 0 |
| 42527978 | BRAF gene p.Val600Glu [Presence] in Bone marrow by Molecular genetics method | LOINC | TRUE |  | 0.766 | 0 |
| 37477006 | BRAF serine threonine kinase gene mutation detected | SNOMED | FALSE |  | 0.765 | 0 |
| 1002311 | MDM2 gene amplification in Tissue by FISH | LOINC | TRUE |  | 0.764 | 0 |
| 46235396 | Heptacarboxylporphyrin [Moles/volume] in Serum or Plasma | LOINC | TRUE | nmol/L | 0.756 | 0 |
| 42868683 | Haptoglobin [Moles/volume] in Serum or Plasma | LOINC | TRUE | mol/L | 0.753 | 8,270 |
| 21491670 | FGFR1 gene rearrangements [Presence] in Blood or Tissue by FISH | LOINC | TRUE |  | 0.750 | 0 |
| 40768799 | Ovary Pathology biopsy report | LOINC | TRUE |  | 0.749 | 0 |
| 40768803 | Thyroid Pathology biopsy report | LOINC | TRUE |  | 0.744 | 0 |
| 40768798 | Pancreas Pathology biopsy report | LOINC | TRUE |  | 0.743 | 0 |
| 1175757 | MET gene amplification in Blood or Tissue by FISH | LOINC | TRUE |  | 0.737 | 0 |
| 648335 | Histopathological diagnosis Stomach Endoscopy | LOINC | FALSE |  | 0.728 | 0 |
| 40768790 | Lung Pathology biopsy report | LOINC | TRUE |  | 0.724 | 0 |
| 3005983 | Pathology report Cancer Narrative | LOINC | TRUE |  | 0.722 | 16,470 |
| 3045178 | Pathology report final diagnosis | LOINC | TRUE |  | 0.718 | 247,690 |
| 40768796 | Uterus Pathology biopsy report | LOINC | TRUE |  | 0.717 | 0 |
| 40768441 | Liver Pathology biopsy report | LOINC | TRUE |  | 0.715 | 0 |
| 40768443 | Skin Pathology biopsy report | LOINC | TRUE |  | 0.713 | 0 |
| 40768801 | Spleen Pathology biopsy report | LOINC | TRUE |  | 0.708 | 0 |
| 40768794 | Peritoneum Pathology biopsy report | LOINC | TRUE |  | 0.707 | 0 |
| 40768800 | Prostate Pathology biopsy report | LOINC | TRUE |  | 0.704 | 0 |
| 40768807 | Testis Pathology biopsy report | LOINC | TRUE |  | 0.703 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2859 | fs-pepsin1 | ug/l | ug/l | 628 | 609 | 86% | name+unit+values | 0 | [43.1, 52.2, 60, 67.3, 75.5, 84.9, 95.4, 112, 134.7] | AF[30,160.21] AM[29.55,157.73] | N[191];A[19];L[19];H[20] | fS-Pepsinogeeni I | Fasting serum |  | Pepsinogen I [Mass/volume] in Serum or Plasma |
| 2860 | fs-pepsin1 |  |  | 103 | 96 | 14% | name | 77.67 |  |  | A[48];L[13];H[12] | fS-Pepsinogeeni I | Fasting serum |  | Pepsinogen I [Mass/volume] in Serum or Plasma |
| 2861 | fs-sappih | umol/l | umol/l | 5440 | 3291 | 88% | name+unit+values | 0.04 | [1.7, 2, 2.6, 3, 4, 5, 6, 8, 13] | AF[0,6] AM[0,6] | N[320];A[1175];H[368] |  | Fasting serum |  | Bile acids [Moles/volume] in Serum or Plasma |
| 2862 | fs-sappih |  |  | 716 | 550 | 12% | name | 100 |  | AF[0,6.04] | N[9];A[53] |  | Fasting serum |  | Bile acids [Moles/volume] in Serum or Plasma |
| 2863 | p-ferrit | ug/l | ug/l | 540652 | 166097 | 99% | name+unit+values | 0.01 | [14, 23, 33, 47, 65, 92, 134, 210, 389] | AF[13.19,137.96] AM[24.74,312.01] MF[6.73,78.56] MM[6.86,317.33] | N[150042];A[101851];L[29528];H[46406] | P -Ferritiini | Plasma |  | Ferritin [Mass/volume] in Serum or Plasma |
| 2864 | p-ferrit |  |  | 6599 | 5533 | 1% | name | 100 |  | AF[13.91,128.21] AM[25.84,324.17] MF[6,70] MM[6,307.62] | N[158];A[470];L[857];H[54] | P -Ferritiini | Plasma |  | Ferritin [Mass/volume] in Serum or Plasma |
| 2865 | s-ferrit | ug/l | ug/l | 256560 | 105831 | 98% | name+unit+values | 0 | [14, 22, 30.9, 40, 51, 65, 85.3, 120, 194] | AF[12.18,174.64] AM[25.48,336.84] MF[9.98,170.95] MM[20.67,281.99] | N[81784];A[18883];AA[8];L[10953];H[14089] | S -Ferritiini | Serum |  | Ferritin [Mass/volume] in Serum or Plasma |
| 2866 | s-flekain | umol/l | umol/l | 342 | 197 | 76% | name+unit+values | 0.29 | [0.24, 0.31, 0.4, 0.5, 0.6, 0.7, 0.82, 1, 1.3] | AF[0.45,2.24] AM[0.42,2.15] | N[24];A[66];L[22] | S -Flekainidi | Serum |  | Flecainide [Moles/volume] in Serum or Plasma |
| 2867 | s-flekain |  |  | 106 | 75 | 24% | name | 30.19 |  |  | A[25];L[12] | S -Flekainidi | Serum |  | Flecainide [Moles/volume] in Serum or Plasma |
| 2868 | s-ftaaihe |  |  | 21 | 17 | 100% | name | 100 |  | AM[0,0.34] | N[15] | S -Ftaalihappoanhydridi (k79), IgE-vasta-aineet | Serum |  | Phthalic anhydride IgE Ab [Units/volume] in Serum |
| 2869 | s-hepsid | mmol/l | mmol/l | 17 | 14 | 1% | name+unit | 0 |  |  | N[10];A[7] | S -Hepsidiini | Serum |  | Hepcidin [Moles/volume] in Serum or Plasma |
| 2870 | s-hepsid | nmol/l | nmol/l | 946 | 562 | 83% | name+unit+values | 0.42 | [1, 2, 3.1, 4.2, 5.3, 6.8, 8.4, 11.2, 15.9] | AF[0.49,11.53] AM[1.1,15.6] | N[278];A[89];L[17];H[117] | S -Hepsidiini | Serum |  | Hepcidin [Moles/volume] in Serum or Plasma |
| 2871 | s-hepsid |  |  | 172 | 154 | 15% | name | 73.26 |  | AF[0.5,11.73] | A[68];L[46] | S -Hepsidiini | Serum |  | Hepcidin [Moles/volume] in Serum or Plasma |
| 2872 | s-sappih | umol/l | umol/l | 11054 | 4472 | 90% | name+unit+values | 0.3 | [2, 3, 3.3, 4.1, 5.6, 7, 10, 15.4, 30] | AF[0,6.01] AM[0,6.01] MF[0,6] MM[0,6] | N[2249];A[3131];H[1681] | S -Sappihapot | Serum |  | Bile acids [Moles/volume] in Serum or Plasma |
| 2873 | s-sappih |  |  | 1168 | 902 | 10% | name | 100 |  | AF[0,6.04] AM[0,6.13] MF[,6] MM[,6] | N[184] | S -Sappihapot | Serum |  | Bile acids [Moles/volume] in Serum or Plasma |
| 2874 | ts-bcl2-d |  |  | 30 | 30 | 100% | name | 100 |  |  |  | Ts-Kromosomien 14:18 translokaatio BCL2-geenin kohdalla, DNA-tutkimus | Tissue | DNA test | BCL2 gene t(14;18) [Presence] in Tissue by Molecular genetics method |
| 2875 | ts-braf-d |  |  | 230 | 221 | 100% | name | 100 |  |  |  | Ts-BRAF-geenin mutaatiotutkimus | Tissue | DNA test | BRAF gene mutations tested for in Tissue by Molecular genetics method |
| 2876 | ts-breast |  |  | 1475 | 1384 | 100% | name | 100 |  |  |  |  | Tissue |  | Breast tissue pathology report |
| 2877 | ts-egfr-d |  |  | 329 | 311 | 100% | name | 100 |  |  |  | Ts-EGFR-geenin mutaatiotutkimus | Tissue | DNA test | EGFR gene mutations tested for in Tissue by Molecular genetics method |
| 2878 | ts-egfrish |  |  | 178 | 163 | 100% | name | 100 |  |  | N[13] |  | Tissue |  | EGFR gene amplification [Presence] in Tissue by FISH |
| 2879 | ts-her2ish |  |  | 2114 | 1896 | 100% | name | 100 |  |  | N[419];A[34];AA[200] | Ts-HER-2, onkogeeni, ISH-tutkimus | Tissue |  | ERBB2 gene amplification [Presence] in Tissue by FISH |
| 2880 | ts-padgast |  |  | 80718 | 63769 | 100% | name | 100 |  |  | N[10308];A[89];AA[601] | Ts-Gastroskopianäytteiden histologinen tutkimus | Tissue |  | Stomach biopsy pathology report, histology |

