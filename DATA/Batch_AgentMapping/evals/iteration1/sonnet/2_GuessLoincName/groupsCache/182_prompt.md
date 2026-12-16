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
Here is group 182 of the table. Write the LOINC Long Common Name for every row.

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5121 | b12-vitamiini | pmol/l | pmol/l | 245 | 231 | 97% | name+unit+values | 0 | [278, 327, 385, 422, 460, 501, 574, 655, 812] | AF[145,570] AM[145,570] | N[169];A[76] |  |  |  |
| 5122 | b12-vitamiini |  |  | 7 | 7 | 3% | name | 100 |  |  |  |  |  |  |
| 5123 | ca12-5antigeeni | u/ml | u/ml | 560 | 296 | 98% | name+unit+values | 0 | [6.5, 9, 11, 12.2, 15.2, 19.9, 26, 36.9, 118.2] | AF[0,35] | N[26];A[56];H[61] |  |  |  |
| 5124 | ca12-5antigeeni |  |  | 11 | 10 | 2% | name | 100 |  |  |  |  |  |  |
| 5125 | ca15-3antigeeni | u/ml | u/ml | 201 | 117 | 100% | name+unit+values | 0 | [11, 15, 22, 24, 29, 33, 43, 122, 345] |  | A[105];H[11] |  |  |  |
| 5126 | ca19-9antigeeni | u/ml | u/ml | 509 | 298 | 88% | name+unit+values | 0 | [6, 8, 11, 15.7, 24, 39, 84, 216, 1140] |  | A[139];H[94] |  |  |  |
| 5127 | ca19-9antigeeni |  |  | 71 | 38 | 12% | name | 100 |  |  |  |  |  |  |
| 5128 | d-vitamiini-25-oh | nmol/l | nmol/l | 3477 | 2710 | 98% | name+unit+values | 0 | [49, 58, 65, 72, 79, 85, 93, 103, 119] | AF[50,375] AM[50,] | N[467];A[394] |  |  |  |
| 5129 | d-vitamiini-25-oh |  |  | 68 | 57 | 2% | name | 100 |  | AF[50,] AM[50,] | N[6];A[8] |  |  |  |
| 5130 | maksa-1-isoentsyymi | u/l | u/l | 136 | 130 | 94% | name+unit+values | 0 | [33, 45, 51, 60, 66, 81, 92, 110, 172] | AF[0,68] AM[0,67] | N[62];A[27];H[28] |  |  |  |
| 5131 | maksa-1-isoentsyymi |  |  | 9 | 9 | 6% | name | 100 |  |  |  |  |  |  |
| 5132 | maksa-2-isoentsyymi | u/l | u/l | 119 | 113 | 94% | name+unit+values | 0 | [4, 6, 7, 9, 10, 17, 24, 50, 76] | AF[0,12] AM[0,12] | N[58];A[27];H[23] |  |  |  |
| 5133 | maksa-2-isoentsyymi |  |  | 7 | 7 | 6% | name | 100 |  |  |  |  |  |  |
| 5134 | p-b12-vitamiini(pi) | pmol/l | pmol/l | 27 | 23 | 100% | name+unit | 0 |  |  | N[19];A[8] |  | Plasma |  |
| 5135 | p-ca12-5antigeeni | u/ml | u/ml | 953 | 403 | 99% | name+unit+values | 0 | [7.7, 9.2, 10.7, 13.1, 16, 21.3, 33, 54, 109] | AF[0,35] | N[562];A[266] |  | Plasma |  |
| 5136 | p-ca12-5antigeeni |  |  | 6 | 6 | 1% | name | 0 |  | AF[,35] |  |  | Plasma |  |
| 5137 | p-ca19-9antigeeni | u/ml | u/ml | 958 | 435 | 89% | name+unit+values | 0 | [5.5, 7.4, 10.4, 14.5, 22.5, 46.1, 112, 313, 1148] |  | N[458];A[444] |  | Plasma |  |
| 5138 | p-ca19-9antigeeni |  |  | 117 | 57 | 11% | name | 100 |  |  | N[91] |  | Plasma |  |
| 5139 | p-d-vitamiini-25-oh | nmol/l | nmol/l | 1647 | 1524 | 100% | name+unit+values | 0.06 | [51, 59, 66, 71, 77, 84, 91, 100, 114] | AF[50,] AM[50,] | N[1177];A[150] |  | Plasma |  |
| 5140 | p-d-vitamiini-25-oh |  |  | 7 | 7 | 0% | name | 0 |  |  | A[7] |  | Plasma |  |
| 5141 | p-dvitamiini-25-oh | nmol/l | nmol/l | 28 | 25 | 100% | name+unit | 0 |  |  |  |  | Plasma |  |
| 5142 | s-albumiini-fraktio | g/l | g/l | 3544 | 1631 | 98% | name+unit+values | 0 | [33.3, 37.1, 38.9, 40.3, 41.6, 42.8, 44.1, 45.4, 47.1] | AF[41.76,53.42] AM[41.83,53.46] | N[1952];A[1541] |  | Serum |  |
| 5143 | s-albumiinifraktio | g/l | g/l | 1063 | 459 | 100% | name+unit+values | 0 | [31.8, 34.5, 36.5, 38, 39.5, 40.8, 41.9, 43.1, 44.4] | AF[31,46.5] | N[7];A[120] |  | Serum |  |
| 5144 | s-alfa-1-fraktio | g/l | g/l | 4594 | 2077 | 98% | name+unit+values | 0 | [1.4, 1.6, 1.7, 1.9, 2.1, 2.4, 2.6, 2.9, 3.3] | AF[1.28,2.84] AM[1.3,2.89] | N[2686];A[827] |  | Serum |  |
| 5145 | s-alfa-2-fraktio | g/l | g/l | 4589 | 2075 | 98% | name+unit+values | 0 | [5.5, 6, 6.4, 6.7, 7, 7.3, 7.6, 8.1, 8.9] | AF[5,8.71] AM[4.99,8.75] | N[2702];A[813] |  | Serum |  |
| 5146 | s-alfa-2-fraktio |  |  | 91 | 88 | 2% | name+values | 3.3 | [5.8, 6.1, 6.5, 6.9, 7.3, 7.6, 8.2, 8.6, 9.7] | AF[5.03,9.57] | N[74] |  | Serum |  |
| 5147 | s-b12-vitamiini | pmol/l | pmol/l | 1030 | 946 | 96% | name+unit+values | 0.39 | [231, 289, 329, 371, 424, 490, 565, 681, 862] | AF[167.82,654.82] AM[158.05,621.41] | N[115];A[291];H[20] |  | Serum |  |
| 5148 | s-b12-vitamiini |  |  | 46 | 42 | 4% | name | 73.91 |  |  | N[10];A[18] |  | Serum |  |
| 5149 | s-b12-vitamiini(ko) | pmol/l | pmol/l | 51 | 47 | 100% | name+unit | 5.88 |  | AF[151.32,667.22] AM[146.4,661.6] |  |  | Serum |  |
| 5150 | s-b12-vitamiini(pi) | pmol/l | pmol/l | 39 | 34 | 100% | name+unit | 0 |  |  |  |  | Serum |  |
| 5151 | s-beta-1-fraktio | g/l | g/l | 4579 | 2066 | 98% | name+unit+values | 0 | [3.5, 3.7, 3.9, 4.1, 4.2, 4.4, 4.6, 4.8, 5.2] | AF[3.67,5.77] AM[3.66,5.77] | N[2823];A[782] |  | Serum |  |
| 5152 | s-beta-2-fraktio | g/l | g/l | 4550 | 2046 | 98% | name+unit+values | 0 | [1.9, 2.2, 2.4, 2.6, 2.8, 3.1, 3.4, 4, 4.9] | AF[1.21,3.86] AM[1.23,3.89] | N[2749];A[891] |  | Serum |  |
| 5153 | s-ca12-5antigeeni | u/ml | u/ml | 570 | 224 | 96% | name+unit+values | 0 | [7, 9, 11, 14, 19, 27, 52, 95, 281] |  | A[205] |  | Serum |  |
| 5154 | s-ca12-5antigeeni |  |  | 23 | 20 | 4% | name | 100 |  |  |  |  | Serum |  |
| 5155 | s-d-vitamiini-25-oh | nmol/l | nmol/l | 10069 | 6741 | 99% | name+unit+values | 0.02 | [49, 59, 67, 73, 79, 85, 93, 103, 120] | AF[50,350] AM[50,375] MF[50,] MM[50,] | N[2204];A[897];L[159] |  | Serum |  |
| 5156 | s-d-vitamiini-25-oh |  |  | 53 | 43 | 1% | name | 83.02 |  |  |  |  | Serum |  |
| 5157 | s-d3-vitamiini-25-oh | nmol/l | nmol/l | 53 | 51 | 100% | name+unit | 0 |  |  |  |  | Serum |  |
| 5158 | s-maksa-1-isoentsyymi | u/l | u/l | 303 | 279 | 92% | name+unit+values | 0.33 | [30, 42, 51, 58, 67, 75, 90, 110, 174] |  | N[21];A[102];H[30] |  | Serum |  |
| 5159 | s-maksa-1-isoentsyymi |  |  | 27 | 24 | 8% | name | 100 |  |  |  |  | Serum |  |
| 5160 | s-maksa-2-isoentsyymi | u/l | u/l | 301 | 277 | 92% | name+unit+values | 0 | [4, 5, 6, 8, 10, 13, 19, 29, 53] |  | N[27];A[97];H[24] |  | Serum |  |
| 5161 | s-maksa-2-isoentsyymi |  |  | 27 | 24 | 8% | name | 100 |  |  |  |  | Serum |  |

