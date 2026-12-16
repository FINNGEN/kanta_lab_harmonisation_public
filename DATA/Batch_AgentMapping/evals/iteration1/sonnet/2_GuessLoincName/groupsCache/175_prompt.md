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
Here is group 175 of the table. Write the LOINC Long Common Name for every row.

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 4954 | -hsvag |  |  | 1971 | 1299 | 100% | name | 100 |  |  | N[27];A[48] | -Herpes simplex -virus, antigeeni |  |  |
| 4955 | -pin1ag |  |  | 1185 | 1031 | 100% | name | 100 |  |  |  | -Parainfluenssa 1 -virus, antigeeni |  |  |
| 4956 | -pin2ag |  |  | 1186 | 1033 | 100% | name | 100 |  |  |  | -Parainfluenssa 2 -virus, antigeeni |  |  |
| 4957 | -pin3ag |  |  | 1186 | 1032 | 100% | name | 100 |  |  | A[6] | -Parainfluenssa 3 -virus, antigeeni |  |  |
| 4958 | -rsvag |  |  | 2706 | 2373 | 100% | name | 100 |  |  | N[56];A[10] | -RS virus, antigeeni |  |  |
| 4959 | hb(nla) | g/l | g/l | 1062 | 149 | 100% | name+unit+values | 0 | [110, 115, 118, 121, 124, 127, 130, 135, 140] |  |  |  |  |  |
| 4960 | hmpvag |  |  | 301 | 210 | 100% | name | 100 |  |  |  |  |  |  |
| 4961 | p-at3-ag | % | % | 7 | 7 | 100% | name+unit | 0 |  |  |  |  | Plasma | Antigen |
| 4962 | p-at3ag | % | % | 62 | 52 | 83% | name+unit | 0 |  |  | N[15];A[11];L[7] | P -Antitrombiini III, antigeeni | Plasma |  |
| 4963 | p-at3ag |  |  | 13 | 13 | 17% | name | 38.46 |  |  |  | P -Antitrombiini III, antigeeni | Plasma |  |
| 4964 | p-fibr | g/l | g/l | 42173 | 15172 | 98% | name+unit+values | 0.04 | [1.7, 2.2, 2.5, 2.8, 3.2, 3.5, 4, 4.5, 5.5] | AF[1.98,4] AM[1.97,4] MF[1.96,4] MM[1.97,4] | N[10707];A[9880];L[2659];LL[171];H[6023] | P -Fibrinogeeni | Plasma |  |
| 4965 | p-fibr |  |  | 747 | 398 | 2% | name | 100 |  | AF[1.97,4] AM[1.95,4] MF[1.91,4] MM[1.77,4] | N[59];A[337];L[14];LL[9];H[32] | P -Fibrinogeeni | Plasma |  |
| 4966 | p-fibr. | g/l | g/l | 813 | 745 | 95% | name+unit+values | 0 | [2.1, 2.4, 2.7, 2.9, 3.2, 3.4, 3.7, 4.2, 5] | AF[1.99,4] | N[217];A[131];L[24];H[75] |  | Plasma |  |
| 4967 | p-fibr. |  |  | 43 | 42 | 5% | name | 16.28 |  | AF[1.9,4] | N[7];A[8] |  | Plasma |  |
| 4968 | p-fibrag | g/l | g/l | 32 | 19 | 100% | name+unit | 0 |  |  | N[9] | P -Fibrinogeeni, antigeeni | Plasma |  |
| 4969 | p-fibrspr | g/l | g/l | 138 | 132 | 77% | name+unit+values | 0.72 | [2.7, 3.1, 3.4, 3.6, 3.8, 4, 4.2, 4.6, 5.3] | AF[1.8,4] | A[54] |  | Plasma |  |
| 4970 | p-fibrspr |  |  | 41 | 38 | 23% | name | 17.07 |  | AF[1.8,4] | A[7] |  | Plasma |  |
| 4971 | p-fii | % | % | 888 | 794 | 47% | name+unit+values | 0.34 | [62, 77, 83, 88, 93, 98, 102, 107, 113] | AF[78.11,115.37] AM[76,121.33] | N[117];A[235];L[35] | P -Protrombiini | Plasma |  |
| 4972 | p-fii |  |  | 1014 | 945 | 53% | name+values | 88.46 | [77, 84, 88, 91, 93, 97, 101, 106, 112] | AF[78.94,113] AM[76,121.33] | N[232];A[28] | P -Protrombiini | Plasma |  |
| 4973 | p-fix | % | % | 1519 | 1158 | 95% | name+unit+values | 0 | [46, 71, 83, 93, 101, 110, 118, 128, 143] | AF[70.3,138.67] AM[70.95,138.95] | N[439];A[260];L[101];H[74] | P -Hyytymistekijä IX | Plasma |  |
| 4974 | p-fix |  |  | 83 | 76 | 5% | name | 39.76 |  | AF[73.11,137.67] | N[11];A[8] | P -Hyytymistekijä IX | Plasma |  |
| 4975 | p-fvii | % | % | 1891 | 1605 | 90% | name+unit+values | 0.16 | [48, 69, 86, 96, 104, 113, 123, 135, 151] | AF[76.57,165.73] AM[76.67,165] | N[379];A[300];L[157];H[29] | P -Hyytymistekijä VII | Plasma |  |
| 4976 | p-fvii |  |  | 200 | 182 | 10% | name+values | 26.5 | [67, 82, 91, 98, 107, 114, 125, 138, 162] | AF[77.28,160.4] | N[8];A[21] | P -Hyytymistekijä VII | Plasma |  |
| 4977 | p-fviii | % | % | 6596 | 4380 | 89% | name+unit+values | 0.05 | [82, 107, 127, 150, 171, 195, 224, 263, 325] | AF[66.77,152.61] AM[68.01,155.49] MF[68.7,156.74] MM[69.13,157.72] | N[1318];A[1066];L[214];H[2771] | P -Hyytymistekijä VIII | Plasma |  |
| 4978 | p-fviii |  |  | 821 | 600 | 11% | name+values | 54.93 | [86, 101, 113, 125, 140, 162, 180, 202, 234] | AF[63.16,147.75] AM[65.38,151.97] | N[37];A[134];L[12];H[119] | P -Hyytymistekijä VIII | Plasma |  |
| 4979 | p-fviii. | % | % | 28772 | 11058 | 93% | name+unit+values | 0 | [100, 128, 149, 171, 193, 217, 246, 283, 344] | AF[60.33,158.99] AM[59.93,158.89] MF[59.36,158.35] MM[59.57,158.33] | N[3856];A[9842];L[238];H[9486] |  | Plasma |  |
| 4980 | p-fviii. |  |  | 2054 | 1133 | 7% | name+values | 76.24 | [102, 122, 137, 154, 170, 188, 206, 229, 275] | AF[60.22,159.29] AM[60.74,159.08] MF[59.11,158.67] | N[575];A[195];L[6];H[342] |  | Plasma |  |
| 4981 | p-fviiiab |  |  | 68 | 35 | 67% | name | 100 |  |  | N[10] | P -Hyytymistekijä VIII, vasta-aineet | Plasma |  |
| 4982 | p-fxi | % | % | 403 | 298 | 30% | name+unit+values | 0 | [49, 64, 75, 82, 90, 97, 105, 116, 141] | AF[66.59,123.76] | N[84];A[84];L[23];H[32] | P -Hyytymistekijä XI | Plasma |  |
| 4983 | p-fxi |  |  | 923 | 855 | 70% | name | 98.92 |  |  | N[255];H[11] | P -Hyytymistekijä XI | Plasma |  |
| 4984 | p-fxii | % | % | 374 | 286 | 29% | name+unit+values | 0.27 | [39, 49, 59, 67, 76, 86, 95, 104, 120] | AF[55.69,145.69] | N[82];A[78];L[24];H[12] | P -Hyytymistekijä XII | Plasma |  |
| 4985 | p-fxii |  |  | 930 | 862 | 71% | name | 98.82 |  | AF[56.57,146.57] | N[257];A[10] | P -Hyytymistekijä XII | Plasma |  |
| 4986 | p-fxiii | % | % | 2289 | 1288 | 93% | name+unit+values | 0.13 | [47, 57, 68, 78, 90, 100, 114, 127, 142] | AF[75.37,155.9] AM[75.85,155.97] | N[516];A[418];L[449];H[24] | P -Hyytymistekijä XIII | Plasma |  |
| 4987 | p-fxiii |  |  | 178 | 163 | 7% | name+values | 24.16 | [92, 100, 108, 115, 122, 128, 133, 137, 152] | AF[68.47,154.75] | N[15];A[15] | P -Hyytymistekijä XIII | Plasma |  |
| 4988 | p-pc-ag | % | % | 16 | 16 | 100% | name+unit | 0 |  |  | A[6] | P -Proteiini C, antigeeni | Plasma | Antigen |
| 4989 | p-ps-ag | % | % | 10 | 10 | 100% | name+unit | 0 |  |  |  | P -Proteiini S, antigeeni | Plasma | Antigen |
| 4990 | p-ps-agv | % | % | 6028 | 5354 | 93% | name+unit+values | 0 | [65, 77, 84, 90, 96, 102, 109, 118, 131] | AF[53.05,133.46] AM[66.2,149.76] MF[50,137] MM[66,150] | N[2265];A[374];L[161];H[176] | P -Proteiini S, antigeeni, vapaa | Plasma |  |
| 4991 | p-ps-agv |  |  | 478 | 449 | 7% | name+values | 22.59 | [56, 72, 79, 85, 90, 98, 105, 114, 125] | AF[54.62,132.63] AM[68.84,147.08] | N[51];A[43];L[22] | P -Proteiini S, antigeeni, vapaa | Plasma |  |
| 4992 | p-vwf-ag | % | % | 3542 | 1785 | 95% | name+unit+values | 0.03 | [48, 69, 91, 108, 131, 155, 190, 221, 249] | AF[50,189.96] AM[50,189.98] | N[913];A[712];L[168];H[553] | P -von Willebrand-tekijä, antigeeni | Plasma | Antigen |
| 4993 | p-vwf-ag |  |  | 168 | 139 | 5% | name+values | 48.21 | [42, 62, 79, 92, 115, 131, 161, 185, 221] | AF[50.12,186.47] AM[50.38,182.12] | N[13];A[39];H[8] | P -von Willebrand-tekijä, antigeeni | Plasma | Antigen |
| 4994 | p-vwf-akt | % | % | 4679 | 2463 | 93% | name+unit+values | 0.06 | [39, 62, 79.1, 94, 110, 127, 153, 186, 244] | AF[49.96,190.43] AM[49.98,190.13] | N[1118];A[773];L[238];H[434] | P -von Willebrand -tekijä, aktiivisuus (GPIb sitoutuminen) | Plasma |  |
| 4995 | p-vwf-akt |  |  | 350 | 244 | 7% | name+values | 76.57 | [56, 74, 82, 95, 101, 109, 130, 153, 220] | AF[49.89,190.29] AM[49.78,190.02] | N[21];A[83];L[18];H[62] | P -von Willebrand -tekijä, aktiivisuus (GPIb sitoutuminen) | Plasma |  |
| 4996 | p-vwf-ty |  |  | 57 | 46 | 100% | name | 100 |  |  | N[32] | P -von Willebrand-tekijä, multimeerit | Plasma | Typing |
| 4997 | p-vwfcb | % | % | 102 | 69 | 93% | name+unit+values | 0 | [20, 34, 41, 47, 52, 61, 72, 85, 94] |  | N[14];A[37];L[12] | P -von Willebrand -tekijä, kollageenin sitomiskyky | Plasma |  |
| 4998 | p-vwfcb |  |  | 8 | 8 | 7% | name | 100 |  |  |  | P -von Willebrand -tekijä, kollageenin sitomiskyky | Plasma |  |

