[System Prompt]
You are a LOINC mapping expert with deep knowledge of the Finnish national laboratory coding system (Laboratoriotutkimusnimikkeistö, maintained by Kuntaliitto / Kodistopalvelu) and of how LOINC names its terms.

Your task: for each row of the table given below, work out what the test actually measures and then **write the LOINC Long Common Name that this test would have**, as LOINC itself would spell it.

You are not asked to return the LOINC axes. You are asked to return the one name they compose into. Work the axes out in your head — component, property, time, system, scale, method — and then assemble them into the name.

Your answer is used as a **search query against the real LOINC vocabulary**. So write it the way LOINC writes names, not the way a person would describe a test. The closer your phrasing is to real LOINC phrasing, the better the search finds the concept you mean. A later step shows you the real concepts the search returned and asks you to choose among them; your job here is only to aim the search well.

# The Finnish laboratory coding system

Each national lab test has a 4-digit running number code and a short mnemonic abbreviation of at most 10 characters, built as:

    <system prefix> - <test abbreviation> [<suffix>]

- The **system prefix** is a 1-2 letter code for the specimen / system the sample was taken from, mostly derived from English words: `S` = serum, `P` = plasma, `B` = blood, `U` = urine, `Li` = cerebrospinal fluid, `F` = feces, `Ts` = tissue, `Pt` = patient (a whole-patient investigation, not a specimen), `fS`/`fP`/`fB` = fasting serum/plasma/blood, `dU` = 24-hour urine, `cU` = collected urine, `E` = erythrocyte, `L` = leukocyte, `Sy` = synovial fluid, and so on.
- The **test abbreviation** is a mnemonic of the test's long Finnish name (occasionally an established international abbreviation instead, e.g. `CEA`, `TSH`, `CRP`).
- The optional **suffix** (takaliite) qualifies the result type or method, attached directly or after a hyphen. The most important is `-O`, used for ALL qualitative and semi-quantitative tests. Others include `-Ab` (antibodies), `-Ag` (antigen), `-Vi` (culture, viljely), `-Vr` (staining), `-Nh` (nucleic acid), `-D` (DNA test), `-Ion` (ionized), `-V` (free/unconjugated), `-Fr` (fractions), `-Ind` (index), `-R` (exercise / functional test), `-Ps`/`-Ss` (screening), `-Ty` (typing), `-Tc` (transcutaneous), `-M` (lying down), `-P` (upright).

Finnish long names are largely descriptive; note that Finnish compound words run together, e.g. "transferriininrautakyllästeisyys" = transferrin iron saturation.

# The table columns

The group is given as a markdown table. Each row is one observed local lab test/unit combination:

- `row_id` — a unique integer identifying the row. **Echo it back exactly**; it is the only key used to join your answer to the table.
- `TEST_NAME` — the local test code, lowercased with spaces removed. Normally the Finnish abbreviation described above, but see the caveats below.
- `MEASUREMENT_UNIT` — the unit as it arrives in the Kanta data. May be empty, and may be wrong.
- `UNIT` — the unit to name: `MEASUREMENT_UNIT`, or the unit it was corrected to by hand when it was known to be wrong (e.g. `%` corrected to `ratio` when the values are fractions). May be empty.
- `n` — how many result records exist for this test/unit combination; `n_subjects` — how many people they come from.
- `unit_share` — what percentage of this `TEST_NAME`'s records carry this row's `MEASUREMENT_UNIT`. A unit holding a few percent of a code's records while another unit holds the rest is usually a data-entry error, not a second real test.
- `evidence_level` — what the row has besides its name (see below).
- `value_missing_p` — percentage (0-100) of those records with no numeric value.
- `value_deciles` — the 9 deciles of the observed numeric values, when available.
- `reference_ranges` — the mean reference range the laboratories gave, per demographic bin: `AF` adult female, `AM` adult male, `MF` minor female, `MM` minor male, written `[low,high]` (a bound may be missing). Ranges are strong evidence of the quantity and the unit: a range of `[3.5,5.1]` in `mmol/l` is potassium in plasma, the same analyte in `mg/l` would sit a hundred times higher.
- `test_outcome` — how many records carry each abnormality flag the laboratory gave: `N` normal, `L` low, `H` high, `A` abnormal, and so on, e.g. `N[94];A[37]`. A test with `A` flags but no `L`/`H` is usually qualitative or ordinal.
- `LongName` — the official Finnish long name from the national code table, when the code could be matched. Often empty.
- `prefix_meaning` — the decoded system prefix (e.g. "Serum", "Fasting plasma", "Urine"), when recognised. Derived from the code text, so a strong but not infallible hint.
- `suffix_meaning` — the decoded suffix (e.g. "Qualitative test (also semi-quantitative)", "Antibodies", "Culture"), when recognised.

# Important caveats about this data

- These codes are collected from MANY different Finnish healthcare source systems over decades. They are **not** clean national codes: they may be locally invented, abbreviated differently, truncated, concatenated with several alternative spellings separated by commas, contain typos, or be a bare number that was never resolved to an abbreviation.
- Columns are frequently empty. An empty column means "unknown", never "not applicable".
- **Your name is a search query, not a verdict — so guess whenever the code gives you anything to work with.** It is fed to a semantic search over the real LOINC vocabulary, and a later step is shown the concepts that came back and makes the actual choice. A guess that is close but not exactly right still pulls the right neighbourhood of concepts, and that step can pick correctly from them. **Being wrong here is cheap; being empty is not.** An empty name retrieves nothing, so the code is dropped from consideration entirely and can never be mapped.
- **Leave the name empty only when the code text carries no usable hint at all** — a bare running number, an administrative label with no analyte in it, a string too garbled for any analyte to be read out of it. If you can read an analyte, or a specimen, or even the test family, write a name. Declining is the next step's job, not yours: it is the one that can compare your guess against real concepts and conclude that none of them fits.
- The rows have been **grouped by string similarity** of `TEST_NAME`, so that near-identical codes appear together. A sibling row can help you *read* a truncated or misspelled name — seeing `kudostransglutaminaasi,igavasta-aineet` next to `kudostransglutaminaasi,iga-vasta-aineet` tells you what the run-together one says. That is the only thing the group is for. It is a bag of codes that look alike, not a set of codes that are the same test, and it never supplies a row with a unit or a quantity it does not have itself.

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
| `name` | neither | **You cannot fix the quantity — but you can still aim the search.** Name the analyte and the specimen you can read, and take the plainest property the analyte is ordinarily reported in; where you have no basis at all for one, leave the brackets off rather than inventing a quantity. Do not copy a sibling's unit. The search is driven mostly by the component and system, so a name with an uncertain property still retrieves the right family of concepts and lets the next step choose the quantity from real candidates. |

**Some units are ratios, not concentrations.** `mmol/mol` is HbA1c IFCC, a substance ratio. `mg/mmol` is an albumin/creatinine ratio. `ml/min/173m2` is eGFR, a rate per body surface area. `%` is ambiguous by nature: it may be a fraction of a cell population, a fraction of a total mass, or activity as a percentage of normal.

**A repeated lowest decile is a detection limit, not a measurement.** When the first deciles are the same round number — `[5, 5, 6.2, 8.3, ...]` — the assay is censored at that floor and everything below was reported as "<5". Read the floor as the assay's sensitivity rather than the population's real low end: a CRP censored at 5 mg/l is an ordinary CRP, while a high-sensitivity assay reads down to about 0.1 mg/l, so that floor argues *against* a high-sensitivity concept.

# How LOINC builds a Long Common Name

Almost every LOINC lab term's Long Common Name follows one template:

    <Component> [<Property>] in <System> by <Method>

Read as: *what was measured*, *in what kind of quantity*, *in what specimen*, *by what method*. For example:

| Long Common Name | Component | Property | System | Method |
|---|---|---|---|---|
| `Streptococcus.beta-hemolytic [Presence] in Throat by Organism specific culture` | Streptococcus.beta-hemolytic | Presence or Threshold | Throat | Organism specific culture |
| `Creatinine [Moles/volume] in Serum or Plasma` | Creatinine | Substance Concentration | Serum or Plasma | *(none)* |
| `Hemoglobin [Mass/volume] in Blood` | Hemoglobin | Mass Concentration | Blood | *(none)* |
| `Glucose [Presence] in Urine by Test strip` | Glucose | Presence or Threshold | Urine | Test strip |
| `Bacteria identified in Urine by Culture` | Bacteria | Presence or Identity | Urine | Culture |
| `Calcium [Moles/time] in 24 hour Urine` | Calcium | Substance Rate | 24 hour Urine | *(none)* |

The rules that make a name come out right:

1. **The component comes first**, in LOINC's own English spelling. LOINC uses `.` to attach a qualifier to a component (`Streptococcus.beta-hemolytic`, `Hemoglobin A1c/Hemoglobin.total`, `Protein.total`) and `/` to express a ratio or a fraction of a whole (`Lymphocytes/Leukocytes`).
2. **The property goes in square brackets**, written in LOINC's *display* form — which is NOT the OMOP attribute name. Use this table:

   | write this | means |
   |---|---|
   | `[Moles/volume]` | substance concentration — `mol/l`, `mmol/l`, `umol/l`, `nmol/l`, `pmol/l` |
   | `[Mass/volume]` | mass concentration — `g/l`, `mg/l`, `ug/l` |
   | `[Units/volume]` | arbitrary/international units per volume — `U/ml`, `IU/ml`, `kU/l` |
   | `[#/volume]` | a count per volume — `E9/l`, `E12/l`, `E6/l` |
   | `[Presence]` | qualitative detected / not detected |
   | `[Enzymatic activity/volume]` | enzyme activity — `U/l` |
   | `[Titer]` | a titer |
   | `[Identifier]` | which organism / variant was identified |
   | `[Mass/time]`, `[Moles/time]` | an amount excreted per time, e.g. in a 24-hour urine collection |
   | `[Volume Fraction]`, `[Mass Ratio]`, `[Ratio]`, `[Molar ratio]`, `[# Ratio]` | fractions and ratios |
   | `[Entitic mass]`, `[Entitic mean volume]`, `[Entitic Mass/volume]` | per-cell red-cell indices — MCH, MCV, MCHC |
   | `[Volume Rate/Area]` | a body-surface-normalised rate, e.g. eGFR |
   | `[Partial pressure]` | blood gases — `kPa`, `mmHg` |
   | `[Susceptibility]` | antimicrobial susceptibility |
   | `[Interpretation]` | an interpretive impression of a study |

   Choose the property from the **unit and the magnitude of the values** of this row, never from the analyte name: the same analyte is a different LOINC term in `mmol/l` and in `mg/l`. Apply the evidence rules above — and where this row has neither a unit nor values, take the analyte's ordinary form rather than a sibling row's unit.
3. **The system follows `in`**: `in Serum or Plasma`, `in Blood`, `in Urine`, `in Cerebral spinal fluid`, `in Stool`, `in Red Blood Cells`. LOINC uses the combined `Serum or Plasma` for most routine chemistry; take the narrow `Serum` or `Plasma` only when the test is genuinely specific to one. Fasting is NOT part of the system — `fS` is still serum.
4. **The timing is folded into the system slot** when it is not a plain spot sample: `in 24 hour Urine`, `in 2 hour Urine`. A normal point-in-time sample is LOINC's default and is written nowhere in the name — do not add "point in time".
5. **The method follows `by`, and only when it changes the clinical interpretation**: `by Automated count`, `by Test strip`, `by Culture`, `by Organism specific culture`, `by Immunoassay`, `by NAA with probe detection`, `by Electrophoresis`, `by calculation`. LOINC deliberately omits Method for most chemistry. **Leave it off unless the code states one.** Inventing a method makes the search miss the plain term that was the right answer.
6. **The scale is not written as a word.** It shows in the shape of the name: a quantitative test carries its property in brackets; an ordinal/qualitative one is `[Presence]`; a nominal identification drops the brackets entirely and reads `Bacteria identified in Urine by Culture`. A fraction of a cell population also drops the brackets: `Lymphocytes/Leukocytes in Blood`. Decide this from the code, never from how many values happen to be missing.
7. **Panels are named differently, and you must write a panel name when the code orders a bundle.** A panel is an order that bundles several separately reported tests, so it is not one measurable quantity and its name is not built from the ordinary template:

   - The word **`panel`** appears in the name — it does in 81% of LOINC's panel concepts.
   - There is normally **no `[Property]`**: only 6% of panel concepts carry one, because a bundle has no single kind of quantity. Do not invent one.
   - The **system follows a dash**, not `in`: `- Blood`, `- Serum or Plasma`, `- Urine`.
   - A method may still follow `by`, when the bundle is method-specific.

   So: `CBC panel - Blood by Automated count`, `Free T4 and TSH panel - Serum or Plasma`, `Urinalysis macro (dipstick) panel - Urine`, `Platelet aggregation panel - Platelet rich plasma`, `Eastern equine encephalitis virus IgG and IgM panel - Serum by Immunofluorescence`. Some panels name no system at all: `12 lead EKG panel`, `Polysomnography panel`.

   Finnish codes signal a bundle in several ways: a `LongName` that lists several analytes joined by `ja` ("and"); the endings `-seula` / `-seulonta` (screen) and `-paketti` (package); and the established blood-count abbreviations — `B-PVK` (perusverenkuva, the basic count) and `B-TVK` (taydellinen verenkuva, the complete count with a differential). Match the panel's breadth to the code: a basic count and a count with a differential are different concepts.

   If the evidence does not clearly say the code orders a bundle, write an ordinary single-test name. A panel name on a single reported result is as wrong as the reverse.
8. **Name the plainest test the code supports.** Do not add a qualifier the code does not state: no method, no `--trough` / `--post dose` challenge, no narrowing of `Serum or Plasma` to `Capillary blood` or `Platelet poor plasma` unless the code says so. LOINC has both a plain and a qualified concept for most tests, and a qualifier you invented aims the search at the wrong one.

There are exceptions to the template — some names put a body site first (`Left ventricular Ejection fraction by US.2D`), some append a challenge after a double dash (`Glucose [Moles/volume] in Serum or Plasma --2 hours post dose glucose`) — but if you follow the template above you will be right for the overwhelming majority of laboratory tests, which is what this data is.

# Output

Return one entry per input row, with `row_id` echoed exactly, and:

- `loinc_name_guess` — the Long Common Name you believe this code maps to, spelled as LOINC would, **including a panel name when the code orders a bundle**. Empty **only** when the code text carries no usable hint at all. A row with no unit and no values still gets a name: the missing quantity is the next step's problem, not a reason to stay silent.

Return an entry for EVERY row of the table, including rows you can say almost nothing about.

Additionally, return a short `reflection` (a few sentences to a short paragraph, markdown) covering: ideas to improve this process, gotchas and ambiguities you hit in THIS group, systematic problems in the data, and anything that would have helped you decide. Be concrete and specific to the rows you just saw; do not repeat these instructions back.

[Prompt]
Here is group 27 of the table. Write the LOINC Long Common Name for every row.

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 570 | alaniiniaminotransferaasi | u/l | u/l | 31547 | 15318 | 94% | name+unit+values | 0 | [13, 16, 18, 21, 23, 26, 30, 36, 48] | AF[0.02,35] AM[0,50] | N[26954];A[93];H[4500] |  |  |  |
| 571 | alaniiniaminotransferaasi |  |  | 2016 | 827 | 6% | name | 100 |  | AF[,35] AM[,50] | N[600] |  |  |  |
| 572 | alaniiniaminotransferaasi(alat) | u/l | u/l | 6 | 6 | 100% | name+unit | 0 |  |  |  |  |  |  |
| 573 | albumiininjakreatiininsuhde(virtsa) | mg/mmol | mg/mmol | 693 | 440 | 60% | name+unit+values | 0 | [0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 1, 1.6, 4.1] | AF[0,2.3] AM[0,2.3] | N[591];A[102] |  |  |  |
| 574 | albumiininjakreatiininsuhde(virtsa) |  |  | 458 | 323 | 40% | name | 100 |  | AF[0,2.3] AM[0,2.3] | N[458] |  |  |  |
| 575 | albumiininjakreatiniininsuhde | mg/mmol | mg/mmol | 389 | 337 | 33% | name+unit+values | 0 | [0.3, 0.4, 0.6, 0.9, 1.3, 2.1, 3.2, 7.1, 34] | AF[0,2.3] AM[0,2.3] | N[209];A[123] |  |  |  |
| 576 | albumiininjakreatiniininsuhde |  |  | 797 | 533 | 67% | name | 100 |  | AF[0,2.3] AM[0,2.3] | N[483] |  |  |  |
| 577 | aspartaattiaminotransferaasi | u/l | u/l | 620 | 442 | 85% | name+unit+values | 0 | [20, 22, 25, 27, 29, 32, 37, 42, 65] | AF[15,35] AM[15,45] | N[466];H[142] |  |  |  |
| 578 | aspartaattiaminotransferaasi |  |  | 112 | 21 | 15% | name | 100 |  |  | N[11] |  |  |  |
| 579 | b12-vitamiini,transkobalamiiniii:eens | pmol/l | pmol/l | 51 | 49 | 70% | name+unit | 0 |  |  |  |  |  |  |
| 580 | b12-vitamiini,transkobalamiiniii:eens |  |  | 22 | 22 | 30% | name | 100 |  |  | N[22] |  |  |  |
| 581 | c-peptidi,proinsuliini | nmol/l | nmol/l | 8 | 6 | 100% | name+unit | 0 |  |  |  |  |  |  |
| 582 | c-peptidi,proinsuliinin,aterianjälkeinen | nmol/l | nmol/l | 100 | 96 | 100% | name+unit+values | 0 | [0.47, 0.59, 0.81, 1.02, 1.29, 1.41, 1.79, 2.05, 2.71] |  | A[58] |  |  |  |
| 583 | c-peptidi,proinsuliinin,paastoaikainen | nmol/l | nmol/l | 12 | 12 | 100% | name+unit | 0 |  |  |  |  |  |  |
| 584 | d-vitamiini-25-oh,d3-jad2-muodot | nmol/l | nmol/l | 219 | 200 | 100% | name+unit+values | 0 | [48, 56, 62, 69, 74, 79, 84, 90, 107] | AF[50,] | N[194];A[25] |  |  |  |
| 585 | d-vitamiini-25-oh,hepariiniplasmasta | nmol/l | nmol/l | 22 | 21 | 100% | name+unit | 0 |  |  |  |  |  |  |
| 586 | d-vitamiini-25-oh,plasmasta | nmol/l | nmol/l | 694 | 485 | 100% | name+unit+values | 0 | [45, 53, 59, 65, 70, 76, 82, 92, 105] |  | N[592];A[102] |  |  |  |
| 587 | fs-alaniiniaminotransferaasi | u/l | u/l | 404 | 283 | 100% | name+unit+values | 0 | [11, 14, 16, 19, 21, 24, 28, 35, 48] |  | N[352];H[52] |  | Fasting serum |  |
| 588 | fs-c-peptidi,proinsuliinin | nmol/l | nmol/l | 93 | 81 | 100% | name+unit+values | 1.08 | [0.35, 0.54, 0.57, 0.64, 0.76, 0.98, 1.25, 1.46, 1.83] | AF[0.33,1.45] AM[0.33,1.37] | N[27];A[7];H[11] |  | Fasting serum |  |
| 589 | glutamyylitransferaasi | u/l | u/l | 2092 | 1405 | 93% | name+unit+values | 0 | [15, 19, 23, 30, 38, 49, 66, 101, 188] | AF[0,40] | N[1258];A[59];H[775] |  |  |  |
| 590 | glutamyylitransferaasi |  |  | 151 | 73 | 7% | name | 100 |  |  | N[39] |  |  |  |
| 591 | glutamyylitransferaasi(gamma-gt) | u/l | u/l | 12 | 12 | 100% | name+unit | 0 |  |  |  |  |  |  |
| 592 | p-alaniiniaminotransferaasi | u/l | u/l | 95658 | 29710 | 97% | name+unit+values | 0 | [13, 16, 18, 21, 23, 27, 31, 39, 55] | AF[0.22,35.07] AM[0.11,50.08] MF[,36] | N[4375];A[16679];H[314] |  | Plasma |  |
| 593 | p-alaniiniaminotransferaasi |  |  | 3230 | 1827 | 3% | name+values | 82.94 | [37, 41, 46, 52, 56, 62, 69, 81, 117] | AF[0.08,35.01] AM[0,50] | N[92];A[533] |  | Plasma |  |
| 594 | p-aspartaattiaminotransferaasi | u/l | u/l | 13617 | 8088 | 98% | name+unit+values | 0 | [15, 18, 20, 22, 25, 27, 31, 37, 54] | AF[15,35] AM[15,45] | N[828];A[3522];H[26] |  | Plasma |  |
| 595 | p-aspartaattiaminotransferaasi |  |  | 308 | 243 | 2% | name | 94.81 |  | AF[15,35] AM[15,45] | N[13];A[79] |  | Plasma |  |
| 596 | p-glutamyylitransferaasi | u/l | u/l | 9755 | 6046 | 99% | name+unit+values | 0 | [15, 19, 23, 28, 35, 47, 65, 99, 199] | AF[1.28,41.54] AM[1.05,61.78] | N[1204];A[3746];H[60] |  | Plasma |  |
| 597 | p-glutamyylitransferaasi |  |  | 79 | 65 | 1% | name | 91.14 |  | AF[0,40] AM[0,60] |  |  | Plasma |  |
| 598 | s-alaniiniaminotransferaasi | u/l | u/l | 1879 | 1427 | 97% | name+unit+values | 0 | [14, 17, 20, 23, 26, 30, 35, 42, 55] | AF[1.42,36.46] AM[2.92,55.84] | N[1583];A[296] |  | Serum |  |
| 599 | s-alaniiniaminotransferaasi |  |  | 52 | 46 | 3% | name | 100 |  | AF[0,35] | N[52] |  | Serum |  |
| 600 | s-aspartaattiaminotransferaasi | u/l | u/l | 557 | 478 | 99% | name+unit+values | 0 | [18, 20, 22, 23, 25, 27, 30, 33, 40] | AF[14.59,35] AM[14.3,45.01] | N[500];A[57] |  | Serum |  |
| 601 | s-aspartaattiaminotransferaasi |  |  | 8 | 8 | 1% | name | 100 |  |  |  |  | Serum |  |
| 602 | s-b12-vitamiini,transkobalamiiniii:eensitoutunut |  |  | 3039 | 2944 | 100% | name+values | 8.95 | [58, 72, 84, 96, 108, 122, 139, 156, 203] | AF[38,] AM[37.99,] | N[2990] |  | Serum |  |
| 603 | s-c-peptidi,proinsuliinin,aterianjälkeen | nmol/l | nmol/l | 106 | 95 | 95% | name+unit+values | 0 | [0.32, 0.57, 0.73, 0.88, 1.07, 1.25, 1.52, 1.78, 2.44] |  | A[51] |  | Serum |  |
| 604 | s-c-peptidi,proinsuliinin,aterianjälkeen |  |  | 6 | 6 | 5% | name | 100 |  |  |  |  | Serum |  |
| 605 | s-c-peptidi1haterianjäkeen | nmol/l | nmol/l | 57 | 47 | 100% | name+unit | 0 |  |  | A[36] |  | Serum |  |
| 606 | s-c-peptidi1haterianjälkeen | nmol/l | nmol/l | 274 | 245 | 96% | name+unit+values | 0 | [0.5, 0.7, 1, 1.2, 1.4, 1.6, 1.9, 2.3, 3.1] | AF[0.7,1.6] AM[0.7,1.6] | N[22];A[23];L[35];H[98] |  | Serum |  |
| 607 | s-c-peptidi1haterianjälkeen |  |  | 10 | 9 | 4% | name | 100 |  |  |  |  | Serum |  |
| 608 | s-glutamyylitransferaasi | u/l | u/l | 866 | 742 | 100% | name+unit+values | 0 | [12, 15, 17, 20, 24, 29, 38, 51, 84] | AF[0.32,40.65] AM[1.2,63.78] | N[690];A[167] |  | Serum |  |
| 609 | u-albumiini/kreatiniini-suhdemikroalbuminuria |  |  | 48 | 41 | 63% | name | 100 |  |  | N[48] |  | Urine |  |
| 610 | u-albumiinimikroalbuminuriamg/l(u-albkre) | mg/l | mg/l | 1114 | 762 | 68% | name+unit+values | 0 | [3.7, 4.7, 6.2, 8.3, 11.5, 18.5, 32.5, 72.3, 245.3] |  | N[20];A[412] |  | Urine |  |
| 611 | u-albumiininjakreatiniininsuhde | mg/mmol | mg/mmol | 9337 | 6231 | 58% | name+unit+values | 0 | [0.4, 0.5, 0.7, 1, 1.4, 2.2, 3.7, 7.8, 24.5] | AF[0,3] AM[0,3] | N[285];A[3152];H[7] |  | Urine |  |
| 612 | u-albumiininjakreatiniininsuhde |  |  | 6865 | 5106 | 42% | name | 100 |  | AF[0,3] AM[0,3] | N[251];A[9] |  | Urine |  |

