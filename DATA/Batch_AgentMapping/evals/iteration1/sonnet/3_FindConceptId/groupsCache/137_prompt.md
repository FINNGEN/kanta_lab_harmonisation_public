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
Here is group 137.

## Candidate OMOP concepts for this group

| omop_concept_id | omop_concept_name | vocabulary_id | in_target | target_unit | score | record_count |
|---|---|---|---|---|---|---|
| 3011372 | Choriogonadotropin.beta subunit free [Multiple of the median] in Serum or Plasma | LOINC | TRUE | 1 | 1.000 | 0 |
| 3007461 | Platelets [#/volume] in Blood | LOINC | TRUE | 10*9/L | 1.000 | 67,064,170 |
| 3014064 | Pregnancy associated plasma protein A [Multiple of the median] in Serum or Plasma | LOINC | TRUE | 1 | 1.000 | 77,850 |
| 3026250 | Tacrolimus [Mass/volume] in Blood | LOINC | TRUE | ug/L | 1.000 | 1,049,950 |
| 46235831 | Pregnancy associated plasma protein A [Multiple of the median] adjusted in Serum or Plasma | LOINC | TRUE | 1 | 0.977 | 35,050 |
| 44786754 | Tacrolimus [Mass/volume] in Blood by LC/MS/MS | LOINC | TRUE | ug/L | 0.976 | 328,140 |
| 3040905 | Dermatophagoides sp IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.956 | 6,820 |
| 40758989 | Choriogonadotropin.beta subunit [Multiple of the median] in Serum or Plasma | LOINC | TRUE | 1 | 0.952 | 12,870 |
| 46236053 | Tacrolimus [Mass/volume] in Blood --trough | LOINC | TRUE | ug/L | 0.947 | 210,520 |
| 3005080 | Thrombin time in Control Platelet poor plasma by Coagulation assay | LOINC | TRUE | s | 0.941 | 1,570 |
| 3012002 | Dermatophagoides microceras IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.941 | 0 |
| 44786753 | Tacrolimus [Mass/volume] in Blood by Immunoassay | LOINC | TRUE | ug/L | 0.930 | 130,800 |
| 3046310 | Tacrolimus [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.929 | 245,740 |
| 44807245 | Pregnancy associated plasma protein A multiple of median measurement | SNOMED | TRUE |  | 0.925 | 0 |
| 3010164 | Choriogonadotropin.beta subunit [Multiple of the median] adjusted in Serum or Plasma | LOINC | TRUE | 1 | 0.925 | 60,790 |
| 3006297 | Platelets [#/volume] in Plasma | LOINC | TRUE | 10*9/L | 0.925 | 55,200 |
| 3043524 | Pregnancy associated plasma protein A multiple of the median [Percentile] | LOINC | TRUE |  | 0.923 | 0 |
| 36304353 | Dermatophagoides pteronyssinus recombinant (rDer p) 1 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.922 | 0 |
| 36031188 | Dermatophagoides pteronyssinus recombinant (rDer p) 23 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.920 | 0 |
| 37020504 | Tacrolimus [Mass/volume] in Blood --2 hours post dose | LOINC | TRUE | ug/L | 0.917 | 0 |
| 37020499 | Tacrolimus [Mass/volume] in Blood --1 hour post dose | LOINC | TRUE | ug/L | 0.917 | 0 |
| 40765089 | Chromosome analysis panel - Blood by G-banded | LOINC | TRUE |  | 0.916 | 9,650 |
| 37020008 | Tacrolimus [Mass/volume] in Blood --4 hours post dose | LOINC | TRUE | ug/L | 0.915 | 0 |
| 21494265 | Dermatophagoides pteronyssinus native (nDer p) 2 IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.913 | 0 |
| 44807246 | Plasma pregnancy associated plasma protein A multiple of median measurement | SNOMED | TRUE |  | 0.908 | 0 |
| 42868409 | Thrombin time.high dose in Platelet poor plasma by Coagulation assay | LOINC | TRUE | s | 0.905 | 0 |
| 40765091 | Chromosome analysis panel - Chorionic villus sample by G-banded | LOINC | TRUE |  | 0.899 | 0 |
| 3011465 | Choriogonadotropin.beta subunit free [Units/volume] in Serum or Plasma | LOINC | TRUE | [iU]/L | 0.899 | 17,610 |
| 44807247 | Serum pregnancy associated plasma protein A multiple of median measurement | SNOMED | TRUE |  | 0.898 | 0 |
| 3019145 | Choriogonadotropin.beta subunit free [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.894 | 53,260 |
| 3048559 | Fetal Nuchal fold [Multiple of the median] Thickness US | LOINC | TRUE |  | 0.890 | 145,370 |
| 3042983 | Choriogonadotropin.beta subunit free [Multiple of the median] in Amniotic fluid | LOINC | TRUE | 1 | 0.890 | 0 |
| 3037666 | Prothrombin time (PT) in Platelet poor plasma by Coagulation 1:1 saline | LOINC | TRUE | s | 0.890 | 3,020 |
| 647911 | Choriogonadotropin.beta subunit free [Measurement] in Serum or Plasma | LOINC | FALSE |  | 0.890 | 0 |
| 3046878 | Tacrolimus [Mass/volume] in Serum or Plasma --trough | LOINC | TRUE | ug/L | 0.890 | 293,630 |
| 3023351 | European house dust mite IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.889 | 529,850 |
| 3036030 | Mite dust IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.887 | 0 |
| 3019497 | Choriogonadotropin.beta subunit free [Moles/volume] in Serum or Plasma | LOINC | TRUE | mmol/L | 0.887 | 2,860 |
| 3024929 | Platelets [#/volume] in Blood by Automated count | LOINC | TRUE | 10*9/L | 0.886 | 220,887,590 |
| 37209008 | Tacrolimus mass concentration in whole blood | SNOMED | TRUE |  | 0.883 | 0 |
| 3021147 | House dust IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.878 | 143,900 |
| 1617651 | Dermatophagoides pteronyssinus recombinant (rDer p) 1 IgG4 Ab [Mass/volume] in Serum | LOINC | TRUE | mg/L | 0.878 | 0 |
| 40765085 | Chromosome analysis.metaphase panel - Blood by FISH | LOINC | TRUE |  | 0.874 | 0 |
| 3010834 | Platelets [#/volume] in Blood by Manual count | LOINC | TRUE | 10*9/L | 0.874 | 296,530 |
| 3004376 | Choriogonadotropin [Multiple of the median] in Serum or Plasma | LOINC | TRUE | 1 | 0.872 | 23,990 |
| 3036780 | American house dust mite IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.870 | 554,860 |
| 46236024 | Chromosome analysis basic associated observations panel - Blood or Tissue by Cytogenetics | LOINC | TRUE |  | 0.869 | 0 |
| 3043871 | Choriogonadotropin.intact [Multiple of the median] in Serum or Plasma | LOINC | TRUE | 1 | 0.867 | 0 |
| 645222 | Tacrolimus [Measurement] in Blood | LOINC | FALSE |  | 0.867 | 0 |
| 3031586 | Platelets [#/volume] in Blood by Estimate | LOINC | TRUE | 10*9/L | 0.863 | 9,187,420 |
| 40765130 | Chromosome analysis master panel | LOINC | TRUE |  | 0.861 | 4,300 |
| 3018677 | aPTT in Platelet poor plasma by Coagulation assay | LOINC | TRUE | s | 0.861 | 30,113,660 |
| 21494067 | Heparin unfractionated [Units/volume] in Blood by Heparin protamine titration | LOINC | TRUE | 10*3.[arb'U]/L | 0.860 | 204,200 |
| 3048415 | Thrombin time in Platelet poor plasma by Coagulation assay --after addition of heparinase | LOINC | TRUE | s | 0.857 | 1,250 |
| 44807138 | Nuchal translucency multiple of median | SNOMED | TRUE |  | 0.854 | 0 |
| 37173297 | Pregnancy associated plasma protein A molar concentration in serum | SNOMED | TRUE |  | 0.850 | 0 |
| 3033891 | Prothrombin time (PT) in Control Platelet poor plasma by Coagulation assay | LOINC | TRUE | s | 0.848 | 795,060 |
| 37172794 | PAPP-A (pregnancy-associated plasma protein A) multiple of median in plasma | SNOMED | TRUE |  | 0.845 | 0 |
| 46235718 | Delta aPTT [Time] in Platelet poor plasma by Coagulation assay | LOINC | TRUE | s | 0.844 | 0 |
| 40765086 | Chromosome analysis.interphase panel - Blood by FISH | LOINC | TRUE |  | 0.844 | 0 |
| 3021584 | Pregnancy associated plasma protein A [Units/volume] in Serum or Plasma | LOINC | TRUE | 10*3.[iU]/L | 0.844 | 14,170 |
| 40765108 | Chromosome analysis panel by FISH | LOINC | TRUE |  | 0.843 | 86,190 |
| 3051741 | Pregnancy associated plasma protein A [Mass/volume] in Serum or Plasma | LOINC | TRUE | ug/L | 0.843 | 77,660 |
| 40765090 | Chromosome analysis panel - Blood from Fetus by G-banded | LOINC | TRUE |  | 0.841 | 0 |
| 3016682 | Platelets [#/volume] in Plasma by Automated count | LOINC | TRUE | 10*9/L | 0.840 | 368,958,620 |
| 1616298 | Platelets [#/volume] in Blood by Automated count.optical | LOINC | TRUE | 10*9/L | 0.840 | 0 |
| 646144 | Platelets [Measurement] in Blood | LOINC | FALSE |  | 0.826 | 0 |
| 3039827 | Platelets [#/volume] in Body fluid by Automated count | LOINC | TRUE | 10*9/L | 0.826 | 11,552,610 |
| 3051319 | Platelets [#/volume] in Cord blood | LOINC | TRUE | 10*9/L | 0.823 | 0 |
| 40765094 | Chromosome analysis panel - Skin by G-banded | LOINC | TRUE |  | 0.818 | 0 |
| 3030960 | Fetal nuchal translucency measured by US | LOINC | TRUE |  | 0.817 | 0 |
| 40769146 | Heparin unfractionated [Units/volume] in Platelet poor plasma | LOINC | TRUE | 10*3.[arb'U]/L | 0.816 | 168,540 |
| 3041133 | Prothrombin time (PT) in Platelet poor plasma by Coagulation assay --baseline | LOINC | TRUE | s | 0.814 | 0 |
| 3030992 | aPTT in Pooled Platelet poor plasma by Coagulation assay | LOINC | TRUE | s | 0.813 | 0 |
| 3049710 | Thrombin time.factor substitution in Platelet poor plasma by Coagulation assay --immediately after addition of bovine thrombin | LOINC | TRUE | s | 0.811 | 2,030 |
| 3052047 | Heparin IgE Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[iU]/L | 0.811 | 0 |
| 1469682 | Chromosome analysis in Blood by Microarray | LOINC | TRUE |  | 0.810 | 0 |
| 3045452 | LMW Heparin [Units/volume] in Platelet poor plasma | LOINC | TRUE | 10*3.[arb'U]/L | 0.807 | 75,490 |
| 40765096 | Chromosome analysis panel by Banding | LOINC | TRUE |  | 0.806 | 72,720 |
| 40763531 | Fetal Nuchal fold [Multiple of the median] Thickness adjusted for maternal weight | LOINC | TRUE |  | 0.802 | 0 |
| 40765092 | Chromosome analysis panel - Amniotic fluid by G-banded | LOINC | TRUE |  | 0.798 | 0 |
| 3012343 | Heparin anti Xa [Units/volume] in Nonbiological fluid | LOINC | TRUE | 10*3.[arb'U]/L | 0.795 | 270,690 |
| 3024856 | Heparin unfractionated [Units/volume] in Platelet poor plasma by Coagulation assay | LOINC | TRUE | 10*3.[arb'U]/L | 0.791 | 149,080 |
| 40765093 | Chromosome analysis panel - Products of Conception by G-banded | LOINC | TRUE |  | 0.785 | 0 |
| 3005033 | Fetal Nuchal fold Thickness US | LOINC | TRUE |  | 0.783 | 160,580 |
| 4106876 | Coagulation panel for thrombosis | SNOMED | TRUE |  | 0.781 | 0 |
| 3043870 | Heparin induced platelet Ab [Units/volume] in Serum | LOINC | TRUE | 10*3.[arb'U]/L | 0.774 | 3,280 |
| 3007957 | LMW Heparin [Units/volume] in Platelet poor plasma by Coagulation assay | LOINC | TRUE | 10*3.[arb'U]/L | 0.774 | 39,720 |
| 3048571 | Activated protein C resistance panel - Platelet poor plasma | LOINC | TRUE |  | 0.773 | 0 |
| 3025684 | Heparin unfractionated [Units/volume] in Platelet poor plasma by Chromogenic method | LOINC | TRUE | 10*3.[arb'U]/L | 0.772 | 759,030 |
| 4195642 | Thrombophilia screening test | SNOMED | TRUE |  | 0.772 | 0 |
| 37172745 | Heparin, unfractionated arbitrary concentration in plasma | SNOMED | TRUE |  | 0.768 | 0 |
| 40765088 | Chromosome analysis.prenatal panel by FISH | LOINC | TRUE |  | 0.765 | 0 |
| 1616701 | Thrombin generation test panel - Platelet poor plasma | LOINC | TRUE |  | 0.758 | 0 |
| 4202372 | Blood coagulation panel, DIC | SNOMED | TRUE |  | 0.758 | 0 |
| 40765095 | Chromosome analysis.metaphase panel - Amniotic fluid by FISH | LOINC | TRUE |  | 0.757 | 0 |
| 40770392 | Thromboelastography panel - Blood | LOINC | TRUE |  | 0.755 | 82,760 |
| 3048268 | PT and aPTT and Fibrinogen panel - Platelet poor plasma by Coagulation assay | LOINC | TRUE |  | 0.740 | 0 |
| 4150222 | Blood coagulation panel | SNOMED | TRUE |  | 0.736 | 520,380 |
| 1617361 | Intravascular coagulation and fibrinolysis panel | LOINC | TRUE |  | 0.729 | 0 |
| 3049242 | von Willebrand panel - Platelet poor plasma | LOINC | TRUE |  | 0.721 | 2,800 |
| 3015370 | Fetal Nuchal fold Study observation US | LOINC | TRUE |  | 0.706 | 0 |
| 44807240 | Human chorionic gonadotrophin multiple of median measurement | SNOMED | TRUE |  | 0.665 | 0 |
| 3008803 | Fetal Nuchal fold Narrative Study observation US | LOINC | TRUE |  | 0.663 | 0 |
| 3007668 | Fetal Thorax Circumference US | LOINC | TRUE |  | 0.659 | 0 |
| 44807243 | Alpha fetoprotein multiple of median measurement | SNOMED | TRUE |  | 0.657 | 0 |

## The rows

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning | loinc_name_guess |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3882 | b-kromhem |  |  | 664 | 599 | 100% | name | 100 |  |  | N[35] | B -Kromosomitutkimus, hematologinen | Blood |  | Chromosome analysis panel - Blood |
| 3883 | b-kromos |  |  | 1994 | 1944 | 97% | name | 100 |  |  | N[398] | B -Kromosomitutkimus | Blood |  | Chromosome analysis panel - Blood |
| 3884 | b-tacro | ug/l | ug/l | 50082 | 1385 | 98% | name+unit+values | 0.1 | [4.5, 5.3, 5.9, 6.5, 7.2, 7.9, 8.7, 9.9, 11.6] | AF[5,15] AM[5,15] MF[5,15] MM[5,15] | N[2504];A[3396];L[296];H[40] | B -Tacrolimus | Blood |  | Tacrolimus [Mass/volume] in Blood |
| 3885 | b-tacro |  |  | 1167 | 454 | 2% | name | 100 |  | AF[5,15] AM[5,15] | N[15];A[282] | B -Tacrolimus | Blood |  | Tacrolimus [Mass/volume] in Blood |
| 3886 | b-tacroms | ug/l | ug/l | 54151 | 1760 | 98% | name+unit+values | 0 | [4.5, 5.4, 6.1, 6.8, 7.4, 8.2, 9, 10.2, 12] |  | N[27596] |  | Blood |  | Tacrolimus [Mass/volume] in Blood by Liquid chromatography/Tandem mass spectrometry |
| 3887 | b-tacroms |  |  | 1085 | 558 | 2% | name | 87.65 |  |  | N[486] |  | Blood |  | Tacrolimus [Mass/volume] in Blood by Liquid chromatography/Tandem mass spectrometry |
| 3888 | b-trom | e9/l | e9/l | 11114776 | 474121 | 99% | name+unit+values | 0.03 | [153, 186, 209, 228, 247, 267, 291, 322, 375] | AF[149.91,360.04] AM[149.93,360.03] MF[187.94,429.16] MM[191.75,435.67] | N[2660250];A[1545739];AA[135];L[327017];LL[18226];H[464858];HH[546] | B -Trombosyytit | Blood |  | Platelets [#/volume] in Blood |
| 3889 | b-trom |  |  | 95455 | 41460 | 1% | name | 100 |  | AF[150,360.01] AM[150,360.1] MF[184.57,423.31] MM[191.33,435.53] | N[2777];A[12845];AA[19];L[240];LL[21];H[41] | B -Trombosyytit | Blood |  | Platelets [#/volume] in Blood |
| 3890 | b-tromb | e9/l | e9/l | 398588 | 41214 | 99% | name+unit+values | 0 | [164, 191, 210, 228, 245, 263, 285, 313, 360] | AF[150,360.01] AM[150,360.02] MF[150,360] MM[150,360.19] | N[12788];A[14047];L[17685];LL[1718];H[31398];HH[290] |  | Blood |  | Platelets [#/volume] in Blood |
| 3891 | b-tromb |  |  | 3206 | 2623 | 1% | name | 100 |  | AF[150,360.38] AM[150,360] | N[254];H[12] |  | Blood |  | Platelets [#/volume] in Blood |
| 3892 | b-trombos | e9/l | e9/l | 2826 | 641 | 100% | name+unit+values | 0 | [169, 192, 212, 230, 246, 262, 283, 305, 345] | AF[150,360] AM[150,360] | N[1387];A[153];L[82];H[129] |  | Blood |  | Platelets [#/volume] in Blood |
| 3893 | b-tromp | e9/l | e9/l | 1290 | 194 | 99% | name+unit+values | 0 | [173, 196, 218, 237, 250, 267, 284, 306, 341] | AF[150,360] AM[150,360] | N[1133];L[58];H[99] |  | Blood |  | Platelets [#/volume] in Blood |
| 3894 | bm-kromhem |  |  | 388 | 356 | 100% | name | 100 |  |  |  |  | Bone marrow |  | Chromosome analysis panel - Bone marrow |
| 3895 | bm-kromos |  |  | 4235 | 3554 | 99% | name | 100 |  |  | N[839];A[34] | Bm-Kromosomitutkimus | Bone marrow |  | Chromosome analysis panel - Bone marrow |
| 3896 | cv-kromos |  |  | 202 | 190 | 97% | name | 100 |  |  | N[21] | Cv-Kromosomitutkimus | Chorionic villus |  | Chromosome analysis panel - Chorionic villus |
| 3897 | d.pteronys | u/ml | u/ml | 111 | 108 | 15% | name+unit+values | 0 | [0.39, 0.47, 0.56, 0.66, 0.91, 1.2, 1.7, 2.64, 5.69] |  | A[101] |  |  |  | Dermatophagoides pteronyssinus IgE Ab [Units/volume] in Serum |
| 3898 | d.pteronys |  |  | 603 | 574 | 82% | name+values | 80.43 | [0.35, 0.48, 0.54, 0.82, 1.2, 1.79, 2.77, 4.21, 11.1] | AF[0,0.35] AM[,0.35] | N[10];A[104] |  |  |  | Dermatophagoides pteronyssinus IgE Ab [Units/volume] in Serum |
| 3899 | hcgbvkmom |  | ratio | 22241 | 14861 | 100% | name+unit+values | 5.3 | [0.48, 0.62, 0.74, 0.87, 1.01, 1.18, 1.39, 1.68, 2.19] |  | N[4345] |  |  |  | Choriogonadotropin.beta subunit free [Multiple of the median] in Serum or Plasma |
| 3900 | heptem/ml | % | % | 24 | 9 | 100% | name+unit | 0 |  |  |  |  |  |  | Heparin [Units/volume] in Blood |
| 3901 | ntkmom |  | ratio | 22336 | 14900 | 100% | name+unit+values | 5.3 | [0.67, 0.75, 0.83, 0.89, 0.95, 1.02, 1.09, 1.19, 1.35] |  | N[4346] |  |  |  | Nuchal translucency thickness [Multiple of the median] by US |
| 3902 | p-trombai | s | s | 32404 | 13827 | 90% | name+unit+values | 0.01 | [17, 18, 19, 20, 21, 22, 23, 25, 28] | AF[16.78,23.68] AM[16.84,24.03] MF[16.88,24.31] MM[16.86,24.16] | N[12128];A[4232];L[471];H[3651] | P -Trombiiniaika | Plasma |  | Thrombin time in Platelet poor plasma by Coagulation assay |
| 3903 | p-trombai |  |  | 3542 | 2175 | 10% | name+values | 94.44 | [16, 17, 18, 18, 19, 20, 21, 21, 24] | AF[16.6,24.01] AM[16.84,24.26] MF[16.85,24.12] MM[16.85,24.13] | N[250];A[747];L[20];H[686] | P -Trombiiniaika | Plasma |  | Thrombin time in Platelet poor plasma by Coagulation assay |
| 3904 | p-trombot |  |  | 8368 | 7029 | 100% | name | 100 |  |  | N[1820];A[12] | P -Tromboositaipumuksen selvittely | Plasma |  | Thrombophilia panel - Plasma |
| 3905 | p.-trombai | s | s | 5497 | 4867 | 95% | name+unit+values | 0 | [17, 18, 19, 19, 20, 20, 21, 22, 23] | AF[17,24.97] AM[16.99,24.96] MF[17,25] MM[17,25] | N[1893];A[472];L[136];H[175] |  |  |  | Thrombin time in Platelet poor plasma by Coagulation assay |
| 3906 | p.-trombai |  |  | 302 | 284 | 5% | name+values | 34.44 | [16, 17, 17, 18, 18, 19, 20, 20, 21] | AF[17,25] AM[17,25] | N[16];A[30];L[27];H[19] |  |  |  | Thrombin time in Platelet poor plasma by Coagulation assay |
| 3907 | pappakmom |  | ratio | 22332 | 14901 | 100% | name+unit+values | 5.31 | [0.5, 0.65, 0.79, 0.92, 1.07, 1.24, 1.45, 1.74, 2.22] |  | N[4344] |  |  |  | Pregnancy associated plasma protein A [Multiple of the median] in Serum or Plasma |
| 3908 | ts-kromhem |  |  | 895 | 734 | 100% | name | 100 |  |  | N[17] | Ts-Kromosomitutkimus, hematologinen | Tissue |  | Chromosome analysis panel - Tissue |

