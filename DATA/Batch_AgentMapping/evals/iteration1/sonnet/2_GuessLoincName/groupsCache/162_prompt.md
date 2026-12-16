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
Here is group 162 of the table. Write the LOINC Long Common Name for every row.

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 4558 | fb-b1-vit | nmol/l | nmol/l | 3260 | 2578 | 72% | name+unit+values | 0.06 | [94, 106, 115, 125, 132, 141, 150, 165, 186] | AF[60,230.04] AM[60,230] MF[60,230] MM[60,230] | N[764];A[118];L[9];H[26] | B1-vitamiini | Fasting blood; Foreign body / implant | Vitamin |
| 4559 | fb-b1-vit | ug/l | ug/l | 862 | 721 | 19% | name+unit+values | 0 | [44, 50, 54, 57, 59, 63, 67, 74, 82] | AF[29.43,91.49] AM[30.35,95.66] | N[221];A[52];H[10] | B1-vitamiini | Fasting blood; Foreign body / implant | Vitamin |
| 4560 | fp-b6-vit | nmol/l | nmol/l | 829 | 684 | 61% | name+unit+values | 0.72 | [28, 39, 50, 60, 77, 96, 130, 178, 347] | AF[21.58,122.7] AM[21.31,121.51] | N[223];A[135];L[13];H[117] | fP-B6-vitamiini | Fasting plasma | Vitamin |
| 4561 | fp-b6-vit |  |  | 539 | 416 | 39% | name+values | 16.51 | [53, 73, 89, 100, 111, 128, 149, 195, 342] | AF[20,120] | N[281];A[91];L[27];H[64] | fP-B6-vitamiini | Fasting plasma | Vitamin |
| 4562 | fs-a-vit | umol/l | umol/l | 4959 | 2424 | 96% | name+unit+values | 0.06 | [1, 1.2, 1.4, 1.6, 1.76, 1.9, 2.17, 2.4, 2.9] | AF[0.7,4.18] AM[0.71,4.17] | N[2142];A[342];L[49];H[112] | fS-A-vitamiini | Fasting serum | Vitamin |
| 4563 | fs-a-vit |  |  | 215 | 175 | 4% | name+values | 9.77 | [1, 1.3, 1.5, 1.6, 1.8, 2, 2, 2.3, 2.9] | AF[0.7,4.2] AM[0.7,4.2] | N[10];A[17] | fS-A-vitamiini | Fasting serum | Vitamin |
| 4564 | fs-b12-vit | pmol/l | pmol/l | 159 | 143 | 100% | name+unit+values | 0 | [219, 270, 317, 351, 378, 408, 477, 565, 684] |  | A[18] |  | Fasting serum | Vitamin |
| 4565 | fs-e-vit | umol/l | umol/l | 4694 | 2299 | 98% | name+unit+values | 0.06 | [15, 19, 22, 24, 26, 28.79, 31, 34, 40] | AF[11.98,37.52] AM[12.02,37.32] | N[1561];A[884];L[39];H[367] | fS-E-Vitamiini | Fasting serum | Vitamin |
| 4566 | fs-e-vit |  |  | 103 | 70 | 2% | name | 29.13 |  | AF[12,37.15] AM[12,37] | A[27] | fS-E-Vitamiini | Fasting serum | Vitamin |
| 4567 | p-b12-bc | pmol/l | pmol/l | 129 | 126 | 64% | name+unit+values | 0 | [48, 59, 64, 73, 83, 88, 97, 108, 119] |  |  |  | Plasma | Binding capacity |
| 4568 | p-b12-bc |  |  | 72 | 71 | 36% | name | 83.33 |  |  | A[13] |  | Plasma | Binding capacity |
| 4569 | p-b12-tc2 | pmol/l | pmol/l | 74 | 68 | 60% | name+unit+values | 6.76 | [37, 49, 59, 69, 75, 84, 93, 105, 111] | AF[35,] AM[35,] |  |  | Plasma |  |
| 4570 | p-b12-tc2 |  |  | 50 | 46 | 40% | name | 100 |  | AF[35,] AM[35,] |  |  | Plasma |  |
| 4571 | p-b12-vit | pmol/l | pmol/l | 46783 | 30755 | 98% | name+unit+values | 0 | [205, 256, 296, 337, 379, 428, 490, 577, 744] | AF[145.25,561.55] AM[145.14,561.19] MF[144.02,546.32] MM[143.21,541.43] | N[7319];A[8604];L[179];H[2197];HH[450] | P -B-12-Vitamiini | Plasma | Vitamin |
| 4572 | p-b12-vit |  |  | 1135 | 1012 | 2% | name | 100 |  | AF[145.84,568.67] AM[145.92,567.98] | N[23];A[619];L[8];H[12];HH[25] | P -B-12-Vitamiini | Plasma | Vitamin |
| 4573 | p-bil-kj | umol/l | umol/l | 137438 | 48001 | 91% | name+unit+values | 0.13 | [3, 3, 4, 4, 5, 6, 8, 11, 25] | AF[0.02,5.04] AM[0.02,5.04] MF[0.06,5.06] MM[0.01,5.03] | N[25541];A[38675];H[25057] | P -Bilirubiinikonjugaatit | Plasma | Conjugated |
| 4574 | p-bil-kj |  |  | 13749 | 7950 | 9% | name | 100 |  | AF[0.03,5.04] AM[0.01,5.03] MF[0.05,5.07] MM[0.04,5.01] | N[4772];A[468];H[65] | P -Bilirubiinikonjugaatit | Plasma | Conjugated |
| 4575 | p-bil-l | umol/l | umol/l | 11 | 8 | 100% | name+unit | 9.09 |  |  |  |  | Plasma |  |
| 4576 | p-bil-lap | umol/l | umol/l | 1420 | 378 | 36% | name+unit+values | 0 | [6, 13, 43, 67, 93, 127, 164, 200, 241] |  | N[857] |  | Plasma |  |
| 4577 | p-bil-lap |  |  | 2488 | 159 | 64% | name | 100 |  |  | N[2446] |  | Plasma |  |
| 4578 | p-bil-vt | umol/l | umol/l | 697 | 139 | 5% | name+unit+values | 0 | [21, 23, 26, 29, 34, 40, 50, 65, 103] | AM[,20] | N[41];H[656] |  | Plasma |  |
| 4579 | s-b12-akt | pmol/l | pmol/l | 3424 | 1989 | 91% | name+unit+values | 0 | [63, 78, 92, 104, 118, 133, 148, 171, 210] | AF[50,] AM[50,] | A[129] |  | Serum |  |
| 4580 | s-b12-akt |  |  | 325 | 238 | 9% | name | 100 |  | AF[50,] AM[50,] |  |  | Serum |  |
| 4581 | s-b12-tc2 | pmol/l | pmol/l | 246844 | 133495 | 54% | name+unit+values | 0.22 | [52.2, 66, 77, 86.8, 96, 105, 115, 125, 141] | AF[36.77,98911.94] AM[36.82,99055.61] MF[35.41,99999] MM[35.35,] | N[75383];A[5027];L[1929];H[769] | S -B12-vitamiini, transkobalamiini II:een sitoutunut | Serum |  |
| 4582 | s-b12-tc2 |  |  | 206153 | 117024 | 46% | name | 100 |  | AF[36.88,99431.78] AM[37.02,99305.7] MF[35.6,] MM[35.81,] | N[74617];A[176];L[8239];H[21] | S -B12-vitamiini, transkobalamiini II:een sitoutunut | Serum |  |
| 4583 | s-b12-vit | pmol/l | pmol/l | 101930 | 59920 | 97% | name+unit+values | 0.07 | [231, 281, 322, 362, 406, 456, 520, 611, 782] | AF[150.21,605.57] AM[150.22,602.83] MF[146.69,624.22] MM[142.51,635.8] | N[19733];A[16489];AA[30];L[353];H[6530] | S -B12-vitamiini | Serum | Vitamin |
| 4584 | s-b12-vit |  |  | 3375 | 2962 | 3% | name | 100 |  | AF[159.03,632.36] AM[158.31,631.38] | N[61];A[772];L[169];H[92] | S -B12-vitamiini | Serum | Vitamin |
| 4585 | s-b12t-c2 | pmol/l | pmol/l | 132 | 81 | 40% | name+unit+values | 0 | [56.6, 72.5, 83.2, 90.1, 100.9, 108.5, 116.7, 123.7, 134.5] |  | A[7] |  | Serum |  |
| 4586 | s-b12t-c2 |  |  | 200 | 129 | 60% | name | 100 |  |  |  |  | Serum |  |
| 4587 | s-b12vit | pmol/l | pmol/l | 147 | 127 | 100% | name+unit+values | 0 | [201, 244, 289, 330, 359, 427, 505, 594, 877] |  | A[27] |  | Serum |  |
| 4588 | s-b6-vit | nmol/l | nmol/l | 623 | 550 | 95% | name+unit+values | 0 | [39, 61, 76, 88, 102, 119, 148, 202, 338] | AF[49.24,178.28] AM[51,183] | N[86];A[190];H[39] | S -B6-vitamiini | Serum | Vitamin |
| 4589 | s-b6-vit |  |  | 35 | 34 | 5% | name | 100 |  |  | A[14] | S -B6-vitamiini | Serum | Vitamin |
| 4590 | s-bil-kj | umol/l | umol/l | 4825 | 3815 | 93% | name+unit+values | 0 | [2.2, 3, 3, 3.7, 4, 4.8, 5.4, 6.8, 9] | AF[0,5] AM[0.38,5.01] MF[,5] | N[1074];A[139];H[1390] | S -Bilirubiinikonjugaatit | Serum | Conjugated |
| 4591 | s-bil-kj |  |  | 340 | 325 | 7% | name | 100 |  | AF[0,5] AM[0,5] | N[46] | S -Bilirubiinikonjugaatit | Serum | Conjugated |
| 4592 | u-bil-o | estimate | estimate | 230 | 30 | 21% | name+unit | 3.04 |  |  |  | U -Bilirubiini (kval) | Urine | Qualitative test (also semi-quantitative) |
| 4593 | u-bil-o |  |  | 842 | 262 | 79% | name | 100 |  |  | N[126] | U -Bilirubiini (kval) | Urine | Qualitative test (also semi-quantitative) |

