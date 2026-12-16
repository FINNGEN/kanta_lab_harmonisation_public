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
Here is group 65.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3007798 | IgG/Albumin [Mass Ratio] in Cerebral spinal fluid | LOINC | TRUE | 1 | 1.000 | 28,440 |
| 3011166 | Borrelia burgdorferi Ab [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 1.000 | 1,690 |
| 3010380 | Borrelia burgdorferi IgG Ab [Units/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*3.[arb'U]/L | 1.000 | 0 |
| 3014973 | Borrelia burgdorferi IgM Ab [Units/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*3.[arb'U]/L | 1.000 | 0 |
| 3027475 | Erythrocytes [#/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*9/L | 1.000 | 91,870 |
| 3027260 | Neuronal nuclear Ab [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 1.000 | 0 |
| 3012952 | Borrelia burgdorferi IgG Ab [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 0.975 | 0 |
| 3031540 | Cytomegalovirus IgG Ab [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 0.970 | 0 |
| 3012304 | Borrelia burgdorferi Ab [Units/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*3.[arb'U]/L | 0.969 | 1,770 |
| 44816808 | CXCL13 Ag [Mass/volume] in Cerebral spinal fluid | LOINC | TRUE | ng/L | 0.968 | 0 |
| 3015547 | Borrelia burgdorferi IgM Ab [Units/volume] in Cerebral spinal fluid by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.962 | 0 |
| 3009011 | Borrelia burgdorferi IgG Ab [Units/volume] in Cerebral spinal fluid by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.960 | 0 |
| 3033996 | Cytomegalovirus IgM Ab [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 0.958 | 0 |
| 3011050 | Borrelia burgdorferi IgM Ab [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 0.955 | 0 |
| 3045857 | Borrelia burgdorferi IgM Ab [Units/volume] in Cerebral spinal fluid by Immunoblot | LOINC | TRUE | 10*3.[arb'U]/L | 0.953 | 0 |
| 42868499 | Enterovirus IgG Ab [Presence] in Cerebral spinal fluid by Immunoassay | LOINC | TRUE |  | 0.952 | 0 |
| 3014356 | Borrelia burgdorferi Ab [Presence] in Cerebral spinal fluid by Immunoassay | LOINC | TRUE |  | 0.952 | 3,690 |
| 3026305 | Neuronal nuclear Ab [Presence] in Cerebral spinal fluid by Immunofluorescence | LOINC | TRUE |  | 0.952 | 0 |
| 3017397 | Borrelia burgdorferi IgM Ab [Units/volume] in Cerebral spinal fluid by Immunofluorescence | LOINC | TRUE | 10*3.[arb'U]/L | 0.951 | 0 |
| 42868497 | Enterovirus IgM Ab [Presence] in Cerebral spinal fluid by Immunoassay | LOINC | TRUE |  | 0.950 | 0 |
| 3008452 | Borrelia burgdorferi IgG Ab [Units/volume] in Cerebral spinal fluid by Immunofluorescence | LOINC | TRUE | 10*3.[arb'U]/L | 0.946 | 0 |
| 3043807 | Borrelia burgdorferi Ab [Presence] in Cerebral spinal fluid by Immunofluorescence | LOINC | TRUE |  | 0.944 | 0 |
| 3012459 | Borrelia burgdorferi IgA Ab [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 0.943 | 0 |
| 43055225 | Phosphorylated tau 181 [Mass/volume] in Cerebral spinal fluid by Immunoassay | LOINC | TRUE | ng/L | 0.943 | 0 |
| 3964621 | Neuronal nuclear Ab [Presence] in Cerebral spinal fluid by Immunoblot | LOINC | TRUE |  | 0.938 | 0 |
| 3021526 | Borrelia burgdorferi Ab [Units/volume] in Cerebral spinal fluid by Immunoassay | LOINC | TRUE | 10*3.[arb'U]/L | 0.937 | 2,530 |
| 3034367 | Borrelia burgdorferi C6 Ab [Units/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*3.[arb'U]/L | 0.936 | 0 |
| 3006804 | Neuronal Ab [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 0.936 | 0 |
| 42529197 | Borrelia burgdorferi IgG Ab [Presence] in Cerebral spinal fluid by Immunoassay | LOINC | TRUE |  | 0.932 | 0 |
| 3012986 | Erythrocytes [#/volume] in Cerebral spinal fluid by Automated count | LOINC | TRUE | 10*9/L | 0.927 | 21,630 |
| 21491429 | Borrelia burgdorferi IgG Ab [Presence] in Cerebral spinal fluid by Immunofluorescence | LOINC | TRUE |  | 0.927 | 0 |
| 3012749 | Borrelia burgdorferi IgG Ab [Presence] in Cerebral spinal fluid by Immunoblot | LOINC | TRUE |  | 0.924 | 1,980 |
| 21494110 | Neuronal nuclear Ab [Presence] in Cerebral spinal fluid by Line blot | LOINC | TRUE |  | 0.924 | 0 |
| 3013435 | Neuronal nuclear type 2 Ab [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 0.923 | 0 |
| 1616427 | Borrelia burgdorferi IgM Ab [Presence] in Cerebral spinal fluid by Immunoassay | LOINC | TRUE |  | 0.923 | 0 |
| 3010409 | Erythrocytes [#/volume] in Cerebral spinal fluid by Manual count | LOINC | TRUE | 10*9/L | 0.920 | 14,509,840 |
| 3034099 | Cytomegalovirus Ab [Titer] in Cerebral spinal fluid | LOINC | TRUE | 1 | 0.918 | 0 |
| 648756 | Neuronal nuclear Ab [Measurement] in Cerebral spinal fluid | LOINC | FALSE |  | 0.915 | 0 |
| 3032314 | Cytomegalovirus IgM Ab [Presence] in Cerebral spinal fluid by Immunofluorescence | LOINC | TRUE |  | 0.913 | 0 |
| 649041 | Cytomegalovirus Ab [Measurement] in Cerebral spinal fluid | LOINC | FALSE |  | 0.912 | 0 |
| 37174509 | IgG antibody/albumin mass concentration ratio in CSF | SNOMED | TRUE |  | 0.909 | 0 |
| 3007692 | Neuronal nuclear Ab [Titer] in Cerebral spinal fluid | LOINC | TRUE | 1 | 0.908 | 1,020 |
| 3017372 | Cytomegalovirus IgG Ab [Titer] in Cerebral spinal fluid | LOINC | TRUE | 1 | 0.906 | 0 |
| 3025879 | Neuronal nuclear Ab [Presence] in Serum | LOINC | TRUE |  | 0.903 | 9,620 |
| 3015637 | Nucleated erythrocytes [#/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*6/L | 0.901 | 0 |
| 3046662 | Neuronal nuclear type 1 Ab [Presence] in Cerebral spinal fluid by Immunofluorescence | LOINC | TRUE |  | 0.900 | 0 |
| 36303723 | Cytomegalovirus Ag [Presence] in Cerebral spinal fluid by Immunofluorescence | LOINC | TRUE |  | 0.898 | 0 |
| 3031659 | Enterovirus Ab [Titer] in Cerebral spinal fluid | LOINC | TRUE | 1 | 0.893 | 0 |
| 3004882 | Cytomegalovirus IgM Ab [Titer] in Cerebral spinal fluid | LOINC | TRUE | 1 | 0.891 | 0 |
| 3000911 | Albumin/Globulin [Mass Ratio] in Cerebral spinal fluid | LOINC | TRUE | 1 | 0.888 | 0 |
| 646822 | Cytomegalovirus IgG Ab [Measurement] in Cerebral spinal fluid | LOINC | FALSE |  | 0.887 | 0 |
| 648672 | Cytomegalovirus IgM Ab [Measurement] in Cerebral spinal fluid | LOINC | FALSE |  | 0.886 | 0 |
| 3024474 | Albumin [Mass/volume] in Cerebral spinal fluid | LOINC | TRUE | mg/L | 0.883 | 109,580 |
| 3030878 | Echovirus 4 Ab [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 0.880 | 0 |
| 3030887 | Echovirus 7 Ab [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 0.880 | 0 |
| 3007368 | IgG [Mass/volume] in Cerebral spinal fluid | LOINC | TRUE | mg/L | 0.878 | 25,880 |
| 3032654 | Enterovirus IgM Ab [Units/volume] in Cerebral spinal fluid | LOINC | TRUE | 10*3.[arb'U]/L | 0.871 | 0 |
| 645606 | Chemokine (C-X3-C motif) ligand 1 [Mass/volume] in Cerebral spinal fluid | LOINC | FALSE |  | 0.870 | 0 |
| 42528892 | AMPAR1 IgG Ab [Presence] in Cerebral spinal fluid by Immunofluorescence | LOINC | TRUE |  | 0.868 | 0 |
| 3021492 | IgG/Albumin [Mass Ratio] in Serum | LOINC | TRUE | 1 | 0.861 | 7,700 |
| 40771459 | Voltage-gated potassium channel Ab [Moles/volume] in Cerebral spinal fluid | LOINC | TRUE | pmol/L | 0.861 | 0 |
| 3014083 | Enterovirus RNA [Presence] in Cerebral spinal fluid by Probe | LOINC | TRUE |  | 0.860 | 0 |
| 3047130 | Erythrocytes [#/volume] in Cerebral spinal fluid by Manual count --3rd tube | LOINC | TRUE | 10*6/L | 0.859 | 0 |
| 42528889 | AMPAR1+AMPAR2 IgG Ab [Presence] in Cerebral spinal fluid by Immunofluorescence | LOINC | TRUE |  | 0.858 | 0 |
| 3010144 | Erythrocytes [#/volume] in Synovial fluid | LOINC | TRUE | 10*9/L | 0.857 | 24,580 |
| 42529118 | AMPAR2 IgG Ab [Presence] in Cerebral spinal fluid by Immunofluorescence | LOINC | TRUE |  | 0.857 | 0 |
| 3043031 | Erythrocytes [#/volume] in Cerebral spinal fluid by Manual count --4th tube | LOINC | TRUE | 10*6/L | 0.855 | 0 |
| 3013247 | Albumin in CSF/Albumin in Serum or Plasma | LOINC | TRUE | 1 | 0.854 | 13,310 |
| 46235775 | Erythrocytes [#/volume] in Cerebral spinal fluid by Manual count --1st tube | LOINC | TRUE | 10*6/L | 0.853 | 0 |
| 3964616 | Tau protein/Tau protein.phosphorilated 181 [Mass Ratio] in Cerebral spinal fluid | LOINC | TRUE | % | 0.853 | 0 |
| 40765174 | Nucleated erythrocytes [#/volume] in Cerebral spinal fluid by Automated count | LOINC | TRUE | 10*6/L | 0.850 | 0 |
| 3046467 | Erythrocytes [#/volume] in Cerebral spinal fluid by Manual count --2nd tube | LOINC | TRUE | 10*6/L | 0.849 | 0 |
| 1259491 | Phosphorylated tau 181 [Mass/volume] in Plasma by Immunoassay | LOINC | TRUE | ng/L | 0.848 | 0 |
| 3042175 | Mumps virus IgM Ab [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 0.847 | 0 |
| 37172310 | Enterovirus IgM antibody in CSF qualitative result | SNOMED | TRUE |  | 0.846 | 0 |
| 645626 | AMPAR2 IgG Ab [Measurement] in Cerebral spinal fluid | LOINC | FALSE |  | 0.846 | 0 |
| 3047318 | Adenovirus Ab [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 0.845 | 0 |
| 1175415 | AMPAR2 Ab [Presence] in Cerebral spinal fluid by Cell binding immunofluorescent assay | LOINC | TRUE |  | 0.843 | 0 |
| 1617650 | Phosphorylated tau 181/Amyloid beta 42 peptide [Ratio] in Cerebral spinal fluid | LOINC | TRUE | 1 | 0.842 | 0 |
| 1002193 | AMPAR2 IgG Ab [Presence] in Cerebral spinal fluid by Cell binding immunofluorescent assay | LOINC | TRUE |  | 0.840 | 0 |
| 3017219 | Rubella virus IgM Ab [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 0.839 | 0 |
| 1176116 | AMPAR1 Ab [Presence] in Cerebral spinal fluid by Cell binding immunofluorescent assay | LOINC | TRUE |  | 0.839 | 0 |
| 42868572 | Interleukin 13 [Mass/volume] in Cerebral spinal fluid | LOINC | TRUE | ng/L | 0.838 | 0 |
| 3022141 | Coxsackievirus B2 Ab [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 0.838 | 0 |
| 648650 | CXCL13 Ag [Mass/volume] in Serum | LOINC | FALSE |  | 0.838 | 0 |
| 40771471 | Albumin/Globulin [Mass Ratio] in Cerebral spinal fluid by Electrophoresis | LOINC | TRUE | % | 0.838 | 0 |
| 3017961 | Coxsackievirus B1 Ab [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 0.837 | 0 |
| 3040085 | Rubella virus IgG Ab [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 0.836 | 0 |
| 3029272 | Interleukin 6 [Mass/volume] in Cerebral spinal fluid | LOINC | TRUE | ng/L | 0.829 | 0 |
| 3010279 | Albumin [Mass/volume] in Cerebral spinal fluid by Electrophoresis | LOINC | TRUE | mg/L | 0.827 | 17,700 |
| 3020222 | IgG clearance/Albumin clearance [Ratio] in Serum and CSF | LOINC | TRUE |  | 0.826 | 15,800 |
| 3006371 | Coxsackievirus B4 Ab [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 0.826 | 0 |
| 1988559 | Interleukin 8 [Mass/volume] in Cerebral spinal fluid | LOINC | TRUE | ng/L | 0.823 | 0 |
| 3043499 | Albumin/Creatinine [Mass Ratio] in Cerebral spinal fluid | LOINC | TRUE | 1 | 0.820 | 0 |
| 36032315 | IgLON5 IgG Ab [Presence] in Cerebral spinal fluid by Immunofluorescence | LOINC | TRUE |  | 0.818 | 0 |
| 648938 | Albumin [Measurement] in Cerebral spinal fluid | LOINC | FALSE |  | 0.816 | 0 |
| 3041582 | Gamma globulin/Beta globulin [Mass Ratio] in Cerebral spinal fluid by Electrophoresis | LOINC | TRUE |  | 0.816 | 0 |
| 1988550 | Interleukin 12 [Mass/volume] in Cerebral spinal fluid | LOINC | TRUE | ng/L | 0.815 | 0 |
| 42868570 | Interleukin 7 [Mass/volume] in Cerebral spinal fluid | LOINC | TRUE | ng/L | 0.814 | 0 |
| 46234765 | Albumin [Moles/volume] in Cerebral spinal fluid | LOINC | TRUE | umol/L | 0.812 | 0 |
| 3022852 | IgG/Protein.total in Cerebral spinal fluid | LOINC | TRUE | % | 0.812 | 0 |
| 42529116 | Leucine-rich glioma-inactivated protein 1 IgG Ab [Presence] in Cerebral spinal fluid by Immunofluorescence | LOINC | TRUE |  | 0.810 | 0 |
| 42868567 | Interleukin 5 [Mass/volume] in Cerebral spinal fluid | LOINC | TRUE | ng/L | 0.809 | 0 |
| 36659771 | Metabotropic glutamate receptor 1 IgG Ab [Presence] in Cerebral spinal fluid by Immunofluorescence | LOINC | TRUE |  | 0.806 | 0 |
| 1989352 | Interleukin 17 [Mass/volume] in Cerebral spinal fluid | LOINC | TRUE | ng/L | 0.806 | 0 |
| 36031342 | IgLON5 IgG Ab [Presence] in Cerebral spinal fluid by Cell binding immunofluorescent assay | LOINC | TRUE |  | 0.803 | 0 |
| 36660239 | Leucine-rich glioma-inactivated protein 1 IgG Ab [Presence] in Cerebral spinal fluid by Cell binding immunofluorescent assay | LOINC | TRUE |  | 0.803 | 0 |
| 1002318 | AMPAR2 IgG Ab [Titer] in Cerebral spinal fluid by Immunofluorescence | LOINC | TRUE | 1 | 0.803 | 0 |
| 37169128 | Albumin mass concentration in CSF | SNOMED | TRUE |  | 0.799 | 0 |
| 42529119 | NMDAR IgG Ab [Presence] in Cerebral spinal fluid by Immunofluorescence | LOINC | TRUE |  | 0.797 | 0 |
| 1002058 | Metabotropic glutamate receptor 1 IgG Ab [Presence] in Cerebral spinal fluid by Cell binding immunofluorescent assay | LOINC | TRUE |  | 0.795 | 0 |
| 3009580 | Ganglioside GQ1b IgG Ab [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 0.790 | 0 |
| 1175969 | NMDAR subunit 1 Ab [Presence] in Cerebral spinal fluid by Cell binding immunofluorescent assay | LOINC | TRUE |  | 0.790 | 0 |
| 647833 | IgLON5 IgG Ab [Measurement] in Cerebral spinal fluid | LOINC | FALSE |  | 0.782 | 0 |
| 1176058 | AMPAR2 Ab [Titer] in Cerebral spinal fluid by Cell binding immunofluorescent assay | LOINC | TRUE | 1 | 0.778 | 0 |
| 42870506 | Voltage-gated potassium channel Ab [Units/volume] in Serum | LOINC | TRUE | 1 | 0.769 | 0 |
| 3021115 | Voltage-gated calcium channel Ab [Presence] in Serum | LOINC | TRUE |  | 0.768 | 1,770 |
| 3000242 | Tau protein [Mass/volume] in Cerebral spinal fluid | LOINC | TRUE | ng/L | 0.757 | 0 |
| 3031103 | Voltage-gated potassium channel Ab [Moles/volume] in Serum | LOINC | TRUE | pmol/L | 0.751 | 18,340 |
| 3024347 | Phosphoserine [Mass/volume] in Cerebral spinal fluid | LOINC | TRUE | mg/L | 0.737 | 0 |
| 3965947 | Tau protein [Mass/volume] in Cerebral spinal fluid by Immunoassay | LOINC | TRUE | ng/L | 0.736 | 0 |
| 4215239 | Voltage gated potassium channel antibody level | SNOMED | TRUE |  | 0.735 | 0 |
| 3049741 | Aquaporin 4 water channel IgG Ab [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 0.724 | 4,900 |
| 3042810 | Amyloid beta 42 peptide [Mass/volume] in Cerebral spinal fluid | LOINC | TRUE | ng/L | 0.717 | 0 |
| 1988259 | Voltage-gated calcium channel Ab [Moles/volume] in Cerebral spinal fluid by Immunoassay | LOINC | TRUE | pmol/L | 0.717 | 0 |
| 1617124 | Voltage-gated potassium channel IgG+IgM Ab [Moles/volume] in Serum by Immunoassay | LOINC | TRUE | nmol/L | 0.716 | 0 |
| 3006117 | Myelin associated glycoprotein Ab [Presence] in Cerebral spinal fluid | LOINC | TRUE |  | 0.715 | 0 |
| 3011142 | Phosphate [Mass/volume] in Cerebral spinal fluid | LOINC | TRUE | mg/L | 0.714 | 0 |
| 36660518 | Voltage-gated potassium channel Ab [Moles/volume] in Serum by Immunoassay | LOINC | TRUE | pmol/L | 0.713 | 0 |
| 42868555 | Amyloid beta 40 peptide [Mass/volume] in Cerebral spinal fluid | LOINC | TRUE | ng/L | 0.712 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1788 | li-/s-alb | mg/g | mg/g | 1163 | 1082 | 95% | name+unit+values | 0 | [2.91, 3.56, 4.04, 4.49, 4.99, 5.66, 6.58, 8.29, 11.29] |  | N[435];A[136];H[76] |  | Cerebrospinal fluid |  | Albumin [Mass/volume] in Cerebral spinal fluid/Albumin [Mass/volume] in Serum |
| 1789 | li-/s-alb |  |  | 56 | 55 | 5% | name | 16.07 |  |  |  |  | Cerebrospinal fluid |  | Albumin [Mass/volume] in Cerebral spinal fluid/Albumin [Mass/volume] in Serum |
| 1790 | li-ampa1ab |  |  | 7 | 7 | 100% | name | 100 |  |  |  |  | Cerebrospinal fluid |  | AMPA receptor 1 Ab [Presence] in Cerebral spinal fluid |
| 1791 | li-ampa2ab |  |  | 7 | 7 | 100% | name | 100 |  |  |  |  | Cerebrospinal fluid |  | AMPA receptor 2 Ab [Presence] in Cerebral spinal fluid |
| 1792 | li-borrab |  |  | 5126 | 4812 | 100% | name | 100 |  |  | N[703];A[9] | Li-Borrelia, vasta-aineet | Cerebrospinal fluid |  | Borrelia burgdorferi Ab [Presence] in Cerebral spinal fluid |
| 1793 | li-borrabg | au/ml | au/ml | 46 | 39 | 1% | name+unit | 0 |  |  |  | Li-Borrelia, IgG-vasta-aineet | Cerebrospinal fluid |  | Borrelia burgdorferi IgG Ab [Units/volume] in Cerebral spinal fluid |
| 1794 | li-borrabg |  |  | 5488 | 5083 | 92% | name | 99.87 |  | AF[,3] AM[,3] MF[,3] MM[,3] | N[935];A[28] | Li-Borrelia, IgG-vasta-aineet | Cerebrospinal fluid |  | Borrelia burgdorferi IgG Ab [Units/volume] in Cerebral spinal fluid |
| 1795 | li-borrabm | au/ml | au/ml | 24 | 20 | 0% | name+unit | 0 |  |  |  | Li-Borrelia, IgM-vasta-aineet | Cerebrospinal fluid |  | Borrelia burgdorferi IgM Ab [Units/volume] in Cerebral spinal fluid |
| 1796 | li-borrabm |  |  | 5689 | 5290 | 96% | name | 99.81 |  | AF[,3] AM[,3] MF[,3] MM[,3] | N[1086];A[17] | Li-Borrelia, IgM-vasta-aineet | Cerebrospinal fluid |  | Borrelia burgdorferi IgM Ab [Units/volume] in Cerebral spinal fluid |
| 1797 | li-cmvab |  |  | 83 | 78 | 100% | name | 100 |  |  | N[6] | Li-Cytomegalovirus, vasta-aineet likvorista | Cerebrospinal fluid |  | Cytomegalovirus Ab [Presence] in Cerebral spinal fluid |
| 1798 | li-cnab |  |  | 277 | 269 | 100% | name | 100 |  |  |  | Li-Neuronaaliset vasta-aineet | Cerebrospinal fluid |  | Neuronal nuclear Ab [Presence] in Cerebral spinal fluid |
| 1799 | li-cxcl13 | ng/l | ng/l | 642 | 594 | 28% | name+unit+values | 4.05 | [0, 0, 8, 16, 25, 41, 72, 143, 470] |  | N[106];A[242];H[13] | Li-CXCL13 -kemokiinipitoisuus | Cerebrospinal fluid |  | CXCL13 [Mass/volume] in Cerebral spinal fluid |
| 1800 | li-cxcl13 |  |  | 1632 | 1524 | 72% | name | 98.59 |  | AF[,7.8] AM[,8.07] | N[215];A[34] | Li-CXCL13 -kemokiinipitoisuus | Cerebrospinal fluid |  | CXCL13 [Mass/volume] in Cerebral spinal fluid |
| 1801 | li-eryt-1 | e6/l | e6/l | 27 | 27 | 11% | name+unit | 0 |  |  |  |  | Cerebrospinal fluid |  | Erythrocytes [#/volume] in Cerebral spinal fluid |
| 1802 | li-eryt-1 |  |  | 221 | 207 | 89% | name | 100 |  |  |  |  | Cerebrospinal fluid |  | Erythrocytes [#/volume] in Cerebral spinal fluid |
| 1803 | li-eryt-3 | e6/l | e6/l | 240 | 224 | 96% | name+unit+values | 0 | [0, 0, 0, 1, 1, 3, 8, 24, 131] |  | A[148] |  | Cerebrospinal fluid |  | Erythrocytes [#/volume] in Cerebral spinal fluid |
| 1804 | li-eryt-3 |  |  | 11 | 10 | 4% | name | 45.45 |  |  |  |  | Cerebrospinal fluid |  | Erythrocytes [#/volume] in Cerebral spinal fluid |
| 1805 | li-evirab |  |  | 140 | 130 | 100% | name | 100 |  |  |  |  | Cerebrospinal fluid |  | Enterovirus Ab [Presence] in Cerebral spinal fluid |
| 1806 | li-evirabg |  |  | 494 | 451 | 99% | name | 100 |  |  | N[6] | Li-Enterovirus, IgG-vasta-aineet | Cerebrospinal fluid |  | Enterovirus IgG Ab [Presence] in Cerebral spinal fluid |
| 1807 | li-evirabm |  |  | 313 | 283 | 100% | name | 100 |  |  |  |  | Cerebrospinal fluid |  | Enterovirus IgM Ab [Presence] in Cerebral spinal fluid |
| 1808 | li-fosftau | ng/l | ng/l | 13 | 13 | 100% | name+unit | 0 |  |  |  |  | Cerebrospinal fluid |  | Phosphorylated tau 181 [Mass/volume] in Cerebral spinal fluid |
| 1809 | li-fostau | ng/l | ng/l | 2142 | 2093 | 73% | name+unit+values | 0.33 | [12, 16, 20, 24, 30, 36, 45, 57, 79.8] | AF[,54.88] AM[,64.56] | N[435];A[369];H[221] | Li-Fosfo-tau proteiini | Cerebrospinal fluid |  | Phosphorylated tau 181 [Mass/volume] in Cerebral spinal fluid |
| 1810 | li-fostau |  |  | 802 | 786 | 27% | name+values | 75.69 | [30, 38.5, 46.4, 54, 62, 78.8, 88.2, 98, 124] | AF[0,58.24] AM[0,60.55] | N[20];A[95];H[10] | Li-Fosfo-tau proteiini | Cerebrospinal fluid |  | Phosphorylated tau 181 [Mass/volume] in Cerebral spinal fluid |
| 1811 | li-igg/alb |  |  | 40 | 38 | 2% | name | 100 |  |  | N[16] | Li-Immunoglobuliini G:n ja albumiinin suhde | Cerebrospinal fluid |  | IgG/Albumin [Mass Ratio] in Cerebral spinal fluid |
| 1812 | li-lgi1ab |  |  | 120 | 116 | 100% | name | 100 |  |  |  | Li-LGI1, vasta-aineet | Cerebrospinal fluid |  | LGI1 Ab [Presence] in Cerebral spinal fluid |
| 1813 | li-vgkcab |  |  | 6 | 6 | 100% | name | 100 |  |  |  |  | Cerebrospinal fluid |  | Voltage-gated potassium channel Ab [Presence] in Cerebral spinal fluid |

