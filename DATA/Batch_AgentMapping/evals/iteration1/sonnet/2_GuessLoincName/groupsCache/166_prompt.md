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
Here is group 166 of the table. Write the LOINC Long Common Name for every row.

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 4686 | b-b-cd19 | e9/l | e9/l | 3236 | 1402 | 68% | name+unit+values | 0 | [0, 0, 0, 0.01, 0.06, 0.12, 0.2, 0.3, 0.47] |  | N[722];A[743];L[539];H[23] |  | Blood |  |
| 4687 | b-b-cd19 |  |  | 572 | 312 | 12% | name | 89.51 |  | AF[78.87,607.29] AM[80,616] | N[8];A[377] |  | Blood |  |
| 4688 | b-cd19 | e6/l | e6/l | 3907 | 1263 | 55% | name+unit+values | 0 | [0, 2, 17, 43, 73, 112, 164, 233, 363] | AF[90,660] AM[90,660] | A[2228] |  | Blood |  |
| 4689 | b-cd19 | e9/l | e9/l | 3034 | 1466 | 43% | name+unit+values | 0.56 | [0, 0, 0.01, 0.03, 0.06, 0.09, 0.14, 0.2, 0.31] | AF[0.09,0.51] AM[0.09,0.51] MF[0.09,0.52] MM[0.09,0.51] | N[87];A[1733];L[52] |  | Blood |  |
| 4690 | b-cd19 |  |  | 191 | 160 | 3% | name | 72.25 |  | AF[41.26,303.01] AM[30.06,220.34] | A[33] |  | Blood |  |
| 4691 | b-t-cd3 | e6/l | e6/l | 1195 | 616 | 28% | name+unit+values | 0 | [368, 548, 733, 932, 1096, 1271, 1486, 1753, 2255] | AF[742,2750] AM[742,2750] MM[742,2750] | A[422] |  | Blood |  |
| 4692 | b-t-cd3 | e9/l | e9/l | 2800 | 1226 | 65% | name+unit+values | 0.07 | [0.43, 0.68, 0.87, 1.06, 1.26, 1.47, 1.71, 2.04, 2.61] | AF[0.72,2.32] | N[750];A[377];L[122];H[63] |  | Blood |  |
| 4693 | b-t-cd3 |  |  | 304 | 232 | 7% | name | 82.24 |  | AF[742,2750] AM[742,2750] | N[8];A[50] |  | Blood |  |
| 4694 | b-t-cd4 | e9/l | e9/l | 6350 | 2605 | 75% | name+unit+values | 0 | [0.168, 0.26, 0.354, 0.45, 0.559, 0.679, 0.815, 0.991, 1.306] | AF[0.36,1.53] AM[0.38,1.56] | N[1506];A[1314];L[598];H[91] |  | Blood |  |
| 4695 | b-t-cd8 | e6/l | e6/l | 1195 | 616 | 27% | name+unit+values | 0 | [142, 210, 285, 364, 448, 526, 636, 792, 1174] | AF[220,1129] AM[220,1129] MM[220,1129] | A[378] |  | Blood |  |
| 4696 | b-t-cd8 | e9/l | e9/l | 2861 | 1249 | 65% | name+unit+values | 0 | [0.15, 0.23, 0.3, 0.37, 0.46, 0.56, 0.69, 0.87, 1.14] |  | N[759];A[332];L[102];H[86] |  | Blood |  |
| 4697 | b-t-cd8 |  |  | 312 | 240 | 7% | name | 79.49 |  | AF[207.22,1063.42] AM[217.91,1118.26] | N[9];A[54] |  | Blood |  |
| 4698 | ly-b-cd19 | % | % | 1523 | 756 | 60% | name+unit+values | 0 | [0, 0, 1, 3, 6, 8, 10, 13, 19] | AF[5,22] AM[5,22] MM[5,22] | A[799];L[23] |  | Lymphocyte |  |
| 4699 | ly-b-cd19 |  |  | 1000 | 508 | 40% | name | 99.3 |  | AF[5.02,21.95] AM[5,21.99] | N[190];A[399] |  | Lymphocyte |  |
| 4700 | ly-cd16/56 | % | % | 3462 | 1700 | 97% | name+unit+values | 0.49 | [5, 8, 10, 12, 15, 18, 22, 26, 33] | AF[4,27] AM[4,27] MM[4,27] | A[788] |  | Lymphocyte |  |
| 4701 | ly-cd19 | % | % | 3462 | 1701 | 97% | name+unit+values | 0.49 | [0, 0, 1, 3, 6, 8, 11, 14, 20] | AF[6,25] AM[6,25] MM[6,25] | A[1929] |  | Lymphocyte |  |
| 4702 | ly-cd19 |  |  | 107 | 94 | 3% | name | 91.59 |  | AF[6,24.96] AM[6,24.97] |  |  | Lymphocyte |  |
| 4703 | ly-cd19-b | % | % | 2656 | 1269 | 99% | name+unit+values | 0 | [0, 0, 1, 4, 7, 10, 13, 17, 25] |  | N[714];A[220];L[504];H[36] |  | Lymphocyte |  |
| 4704 | ly-cd19-b |  |  | 21 | 21 | 1% | name | 100 |  |  | N[8] |  | Lymphocyte |  |
| 4705 | ly-cd3 | % | % | 3890 | 1869 | 97% | name+unit+values | 0.44 | [52, 61, 67, 71, 75, 79, 82, 85, 90] | AF[58,83.91] AM[58,83.94] MF[58,83.88] MM[58,83.94] | N[102];A[1441];L[16];H[26] |  | Lymphocyte |  |
| 4706 | ly-cd3 |  |  | 138 | 118 | 3% | name | 93.48 |  | AF[58,83.97] AM[58,83.97] |  |  | Lymphocyte |  |
| 4707 | ly-cd4 | % | % | 3890 | 1869 | 97% | name+unit+values | 0.44 | [16, 23, 28, 33, 37, 42, 47, 52, 59] | AF[33.73,64.73] AM[33.82,64.82] MF[33.64,64.64] MM[33.82,64.82] | N[101];A[1700];L[29] |  | Lymphocyte |  |
| 4708 | ly-cd4-t | % | % | 4823 | 2126 | 97% | name+unit+values | 0.06 | [15.2, 21.9, 27.3, 31.5, 35.6, 39.3, 43.4, 48.4, 54.8] | AF[33,58] AM[33,58] | N[1251];A[1106];L[742];H[150] |  | Lymphocyte |  |
| 4709 | ly-cd8 | % | % | 3889 | 1869 | 97% | name+unit+values | 0.44 | [14, 19, 23, 26, 30, 35, 40, 47, 56] | AF[12.73,38] AM[12.82,38] MF[12.64,38] MM[12.82,38] | N[117];A[1436];H[30] |  | Lymphocyte |  |
| 4710 | ly-t-cd3 | % | % | 4056 | 1868 | 94% | name+unit+values | 0 | [56, 65, 70, 74, 78, 81, 84, 88, 92] | AF[55.99,85.98] AM[56,85.99] MM[56,86] | N[746];A[804];L[36];H[149] |  | Lymphocyte |  |
| 4711 | ly-t-cd3 |  |  | 264 | 199 | 6% | name | 100 |  | AF[56,86] AM[56,86] | N[9];A[72] |  | Lymphocyte |  |
| 4712 | ly-t-cd4 | % | % | 2121 | 976 | 34% | name+unit+values | 0.05 | [19, 25, 30, 34.6, 39, 43, 48, 52, 58] | AF[33,58.01] AM[33,58] MM[33,58] | N[93];A[887];L[32] | Ly-Lymfosyytit, T-auttajasolujen osuus | Lymphocyte |  |
| 4713 | ly-t-cd4 |  |  | 4093 | 1815 | 66% | name | 100 |  | AF[33,58] AM[33,58] | N[849];A[110] | Ly-Lymfosyytit, T-auttajasolujen osuus | Lymphocyte |  |
| 4714 | ly-t-cd4. | % | % | 1461 | 513 | 98% | name+unit+values | 0 | [19, 26, 33, 37, 41, 46, 51, 56, 63] | AF[28,57] AM[28,57] | A[537];L[42];H[8] |  | Lymphocyte |  |
| 4715 | ly-t-cd8 | % | % | 3097 | 1451 | 93% | name+unit+values | 0 | [15, 19, 23, 27, 30, 34, 38, 44, 53] | AF[13,39] AM[13,39] MM[13,39] | N[877];A[552];L[36];H[210] | Ly-Lymfosyytit, T-estäjäsolujen osuus | Lymphocyte |  |
| 4716 | ly-t-cd8 |  |  | 249 | 186 | 7% | name | 100 |  | AF[13,39] AM[13,39] | N[10];A[75] | Ly-Lymfosyytit, T-estäjäsolujen osuus | Lymphocyte |  |
| 4717 | ly-tt-cd8 | % | % | 1219 | 630 | 100% | name+unit+values | 0 | [13, 18, 21, 24, 28, 31, 36, 43, 53] |  | A[218] |  | Lymphocyte |  |
| 4718 | ly-ttcd4/8 |  |  | 77 | 35 | 100% | name | 88.31 |  |  | N[10] |  | Lymphocyte |  |
| 4719 | s-gt-cdt | % | % | 13 | 6 | 0% | name+unit | 0 |  |  |  |  | Serum |  |
| 4720 | s-gt-cdt |  |  | 2806 | 1288 | 100% | name+values | 3.31 | [2.6, 2.9, 3, 3.2, 3.4, 3.7, 4, 4.3, 4.8] |  | A[649] |  | Serum |  |
| 4721 | s-t3-vdi | pmol/l | pmol/l | 576 | 492 | 80% | name+unit+values | 0 | [4.1, 4.5, 4.8, 5, 5.3, 5.5, 5.8, 6.2, 6.9] | AF[3.5,7.5] AM[3.5,7.5] | N[162];A[37];L[7];H[19] | S -Trijodityroniini, vapaa, dialyysimenetelmä | Serum |  |
| 4722 | s-t3-vdi |  |  | 143 | 109 | 20% | name+values | 15.38 | [4, 4.5, 4.8, 5, 5.2, 5.3, 5.6, 6, 6.4] | AF[3.5,7.5] AM[3.5,7.5] | N[11];A[12] | S -Trijodityroniini, vapaa, dialyysimenetelmä | Serum |  |
| 4723 | s-t4-vdi | pmol/l | pmol/l | 1969 | 1406 | 82% | name+unit+values | 0.2 | [9.7, 11, 12, 14, 15, 16, 17, 18, 21] | AF[8.03,21.03] AM[8,21] | N[231];A[134];L[8];H[38] | S -Tyroksiini, vapaa, dialyysimenetelmä | Serum |  |
| 4724 | s-t4-vdi |  |  | 421 | 316 | 18% | name+values | 19.71 | [9.5, 11, 12, 14, 15, 16, 17, 18, 21] | AF[8.95,21.95] AM[8.65,21.65] | N[10];A[56] | S -Tyroksiini, vapaa, dialyysimenetelmä | Serum |  |
| 4725 | s-tymidk | u/l | u/l | 1895 | 1027 | 90% | name+unit+values | 0.11 | [4, 5.6, 6.7, 7.9, 9.2, 11, 14.3, 21.2, 43.7] | AF[,8] AM[0,8] | N[102];A[928];H[165] | S -Tymidiinikinaasi | Serum |  |
| 4726 | s-tymidk |  |  | 218 | 173 | 10% | name | 77.98 |  | AF[,8] AM[,8] | N[6];A[24] | S -Tymidiinikinaasi | Serum |  |

