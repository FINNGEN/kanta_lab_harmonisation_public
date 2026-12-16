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
Here is group 45 of the table. Write the LOINC Long Common Name for every row.

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1172 | fs-ace | u/l | u/l | 35702 | 17530 | 91% | name+unit+values | 0.04 | [20, 27, 32, 37, 42, 47, 54, 63, 77] | AF[13.3,65.28] AM[13.43,65.15] MF[12.67,69] MM[9,67.5] | N[8078];A[5704];L[53];H[1602] | fS-Angiotensiini-1-konvertaasi | Fasting serum |  |
| 1173 | fs-ace |  |  | 3563 | 2171 | 9% | name+values | 90.18 | [12, 22, 29, 34, 39, 45, 50, 61, 75] | AF[11.79,65.81] AM[13.1,65.82] | N[1136];A[705];L[39];H[31] | fS-Angiotensiini-1-konvertaasi | Fasting serum |  |
| 1174 | p-prl | mu/l | mu/l | 10969 | 6514 | 98% | name+unit+values | 0 | [139, 185, 223, 260, 305, 361, 435, 568, 902] | AF[102,498.47] AM[85.96,325.64] MF[102,496.09] | N[872];A[3035];L[63];H[441];HH[29] | P -Prolaktiini | Plasma |  |
| 1175 | p-prl |  |  | 173 | 132 | 2% | name | 100 |  | AF[102,496] | A[52] | P -Prolaktiini | Plasma |  |
| 1176 | p-psa | ug/l | ug/l | 469764 | 94516 | 88% | name+unit+values | 0.19 | [0.26, 0.53, 0.82, 1.2, 1.7, 2.47, 3.6, 5.6, 9.64] | AM[0,5.79] | N[101761];A[59291];H[27798];HH[27] | P -Prostataspesifinen antigeeni | Plasma |  |
| 1177 | p-psa |  |  | 66771 | 18537 | 12% | name | 100 |  | AM[0,5.92] | N[18461];A[68] | P -Prostataspesifinen antigeeni | Plasma |  |
| 1178 | s-ace | u/l | u/l | 2203 | 1402 | 74% | name+unit+values | 0.18 | [20, 28, 34, 38, 43, 48, 54, 61, 75] | AF[14.37,56.27] AM[14.4,56.27] | N[27];A[721] |  | Serum |  |
| 1179 | s-ace |  |  | 782 | 684 | 26% | name+values | 20.46 | [22, 31, 35, 39, 43, 47, 52, 58, 66] | AF[19.69,60.91] AM[19.27,60.77] | N[9];A[287] |  | Serum |  |
| 1180 | s-ada | u/l | u/l | 4425 | 3204 | 94% | name+unit+values | 1.24 | [7, 8, 9, 10, 12, 13, 15, 17, 21] | AF[0,15] AM[0.17,15.01] | N[564];A[1019];H[171] | S -Adenosiinideaminaasi | Serum |  |
| 1181 | s-ada |  |  | 269 | 234 | 6% | name | 85.13 |  | AF[,15] AM[0,15] | A[17] | S -Adenosiinideaminaasi | Serum |  |
| 1182 | s-amh | ug/l | ug/l | 10355 | 7851 | 87% | name+unit+values | 0.4 | [0.42, 0.86, 1.3, 1.75, 2.23, 2.86, 3.62, 4.73, 7.06] | AF[0.36,7.77] | N[3443];A[424];L[224];H[251] | S -Anti-Muller hormoni | Serum |  |
| 1183 | s-amh |  |  | 1490 | 893 | 13% | name+values | 93.56 | [0.71, 1.1, 1.6, 2.1, 2.7, 3.46, 4.28, 5.21, 6.65] | AF[0.35,7.57] | N[320];A[108];L[95] | S -Anti-Muller hormoni | Serum |  |
| 1184 | s-ami | mg/l | mg/l | 323 | 87 | 50% | name+unit+values | 0 | [1.3, 1.5, 1.7, 2.3, 2.9, 3.7, 5.6, 8, 14.8] |  | N[50] | S -Amikasiini | Serum |  |
| 1185 | s-ami |  |  | 326 | 56 | 50% | name | 100 |  |  | N[49] | S -Amikasiini | Serum |  |
| 1186 | s-ana | titre | titre | 23310 | 17027 | 26% | name+unit+values | 1.56 | [80, 160, 160, 320, 320, 320, 400, 1280, 1280] | AF[0.13,318.63] AM[0,318.06] MF[0,318.49] MM[0,311.9] | N[4373];A[4463];H[2121] | S -Tuma, vasta-aineet | Serum |  |
| 1187 | s-ana |  |  | 67305 | 52544 | 74% | name | 100 |  | AF[0.04,315.34] AM[0,315.04] MF[0,314.31] MM[0,318.7] | N[19249];A[704];H[139] | S -Tuma, vasta-aineet | Serum |  |
| 1188 | s-asca |  |  | 331 | 307 | 79% | name | 100 |  |  | N[89] | S -Saccharomyces cerevisiae, vasta-aineet | Serum |  |
| 1189 | s-ast | iu/ml | iu/ml | 2545 | 2308 | 45% | name+unit+values | 0 | [53, 67.2, 79, 94, 113, 141, 179, 244, 415] | AF[0,236.21] AM[0,258.91] | N[576];A[239];H[252];HH[11] | S -Antistreptolysiini | Serum |  |
| 1190 | s-ast | titre | titre | 7 | 7 | 0% | name+unit | 0 |  |  |  | S -Antistreptolysiini | Serum |  |
| 1191 | s-ast | u/ml | u/ml | 438 | 394 | 8% | name+unit+values | 3.88 | [31, 41, 53, 71, 94, 136, 200, 409, 904] | AF[0,199] AM[0,199] | N[40];A[76];H[50] | S -Antistreptolysiini | Serum |  |
| 1192 | s-asta | iu/ml | iu/ml | 256 | 227 | 10% | name+unit+values | 16.41 | [2, 2, 2, 2, 3, 4, 4, 6, 8] | AF[,2] AM[,2] | N[18];A[94];H[24] | S -Antistafylolysiini | Serum |  |
| 1193 | s-asta | u/ml | u/ml | 11 | 11 | 0% | name+unit | 0 |  |  |  | S -Antistafylolysiini | Serum |  |
| 1194 | s-asta |  |  | 2348 | 2117 | 90% | name | 99.36 |  | AF[0,2] AM[0,2] | N[642];A[18];H[11] | S -Antistafylolysiini | Serum |  |
| 1195 | s-epo | iu/l | iu/l | 2562 | 2029 | 26% | name+unit+values | 0.43 | [4.9, 6.9, 8.8, 10.7, 13, 15.4, 19.6, 28.8, 50.1] | AF[4.3,29] AM[4.3,28.99] | N[356];A[662];L[24];H[24] | S -Erytropoietiini | Serum |  |
| 1196 | s-epo | u/l | u/l | 6837 | 5459 | 70% | name+unit+values | 0 | [4.4, 6.4, 8, 9.8, 11.8, 14.3, 18.3, 27.3, 55.9] | AF[5.08,23.96] AM[5.03,24.24] | N[1292];A[1398];L[427];H[604] | S -Erytropoietiini | Serum |  |
| 1197 | s-epo |  |  | 271 | 250 | 3% | name | 100 |  | AF[4.86,25.36] AM[4.82,25.62] | A[145];L[58] | S -Erytropoietiini | Serum |  |
| 1198 | s-ffa | mmol/l | mmol/l | 518 | 96 | 100% | name+unit+values | 0 | [0.03, 0.04, 0.08, 0.13, 0.19, 0.28, 0.44, 0.58, 0.75] |  |  |  | Serum |  |
| 1199 | s-fpsa | ug/l | ug/l | 29 | 28 | 100% | name+unit | 0 |  |  |  |  | Serum |  |
| 1200 | s-ipro | mmol/l | mmol/l | 51 | 46 | 7% | name+unit | 68.63 |  |  |  | S -Isopropanoli | Serum |  |
| 1201 | s-ipro |  |  | 686 | 530 | 93% | name | 100 |  |  | N[156] | S -Isopropanoli | Serum |  |
| 1202 | s-nse | ug/l | ug/l | 10781 | 5433 | 98% | name+unit+values | 0.04 | [9.3, 11, 12, 13, 14.34, 16, 19, 24, 44.4] | AF[0,16.9] AM[0,17.06] MF[0,17.96] MM[0,17.95] | N[1667];A[2848];H[994];HH[9] | S -Neuronispesifinen enolaasi | Serum |  |
| 1203 | s-nse |  |  | 228 | 202 | 2% | name+values | 50 | [8.6, 10, 10.8, 12, 14, 17, 20.3, 23.6, 29.1] | AF[0,16.52] AM[0,16.4] | A[67] | S -Neuronispesifinen enolaasi | Serum |  |
| 1204 | s-prl | miu/l | miu/l | 1647 | 1529 | 5% | name+unit+values | 0 | [99, 123, 142, 161, 182, 206, 242, 295, 454] | AF[96,770] AM[54.33,363.13] | N[169];A[21];L[90];H[74] | S -Prolaktiini | Serum |  |
| 1205 | s-prl | mu/l | mu/l | 33340 | 19561 | 93% | name+unit+values | 0.12 | [116, 154, 188, 223, 266, 318, 394, 527, 841] | AF[92.89,503.24] AM[83.62,331.92] MF[72.92,489.09] MM[84.55,325.15] | N[7521];A[5394];L[647];H[3647] | S -Prolaktiini | Serum |  |
| 1206 | s-prl |  |  | 816 | 561 | 2% | name | 100 |  | AF[93.92,496.62] AM[86,324] | N[13];A[165];L[130] | S -Prolaktiini | Serum |  |
| 1207 | s-psa | mg/l | mg/l | 7 | 7 | 0% | name+unit | 0 |  | AM[,6.21] |  | S -Prostataspesifinen antigeeni | Serum |  |
| 1208 | s-psa | ug/l | ug/l | 103374 | 44515 | 95% | name+unit+values | 0 | [0.39, 0.57, 0.75, 0.96, 1.24, 1.63, 2.26, 3.3, 5.4] | AM[0,4.5] | N[30083];A[3829];AA[13];H[7924];HH[24] | S -Prostataspesifinen antigeeni | Serum |  |
| 1209 | s-psa |  |  | 5115 | 2118 | 5% | name | 100 |  | AM[0,5.7] | N[752];A[17];AA[16];L[6] | S -Prostataspesifinen antigeeni | Serum |  |
| 1210 | s-tpha | titre | titre | 1797 | 333 | 15% | name+unit+values | 0 | [160, 160, 320, 640, 640, 1280, 3200, 3200, 6400] | AF[,80] AM[,80] | N[89];A[785];H[840] | S -Treponema pallidum, hemagglutinaatio | Serum |  |
| 1211 | s-tpha |  |  | 10349 | 6232 | 85% | name | 99.68 |  | AF[0,80] AM[,80] | N[1572];A[73];H[13] | S -Treponema pallidum, hemagglutinaatio | Serum |  |

