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
Here is group 43 of the table. Write the LOINC Long Common Name for every row.

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1109 | fp-insu | mu/l | mu/l | 1965 | 1261 | 93% | name+unit+values | 0.46 | [4, 5, 7, 9, 12, 14.4, 19, 24, 36] | AF[2.76,24.96] AM[2.84,24.97] | N[247];A[362];H[11] | fP-Insuliini | Fasting plasma |  |
| 1110 | fp-insu |  |  | 157 | 118 | 7% | name+values | 37.58 | [7, 8, 12, 14, 17, 20, 23, 27, 34] | AF[2.71,25] AM[2.64,25] | A[35] | fP-Insuliini | Fasting plasma |  |
| 1111 | p-iga | g/l | g/l | 66484 | 43229 | 97% | name+unit+values | 0.09 | [0.8, 1.2, 1.5, 1.76, 2.04, 2.37, 2.77, 3.33, 4.48] | AF[0.52,4.02] AM[0.88,4.84] MF[0.5,3.93] MM[0.84,4.71] | N[13055];A[7438];L[2212];H[2437] | P -Immunoglobuliini A | Plasma |  |
| 1112 | p-iga |  |  | 1973 | 897 | 3% | name | 100 |  | AF[0.52,4.02] AM[0.88,4.84] MM[0.88,4.84] | N[18];A[758];L[818] | P -Immunoglobuliini A | Plasma |  |
| 1113 | p-ige | u/ml | u/ml | 6133 | 4642 | 94% | name+unit+values | 0.34 | [6.2, 12.1, 21, 34, 51, 82, 136, 241, 618] | AF[0,100.1] AM[0,100.05] MF[0,118.18] MM[0,103.08] | N[740];A[1337];H[838] | P -Immunoglobuliini E | Plasma |  |
| 1114 | p-ige |  |  | 404 | 367 | 6% | name+values | 34.65 | [6, 12.8, 23, 31, 40.3, 70, 112, 182, 303] | AF[0,100.09] AM[0,100.12] | N[185];A[32];H[57] | P -Immunoglobuliini E | Plasma |  |
| 1115 | p-igg | g/l | g/l | 84759 | 28258 | 100% | name+unit+values | 0 | [5.1, 6.6, 7.8, 8.8, 9.7, 10.7, 11.8, 13.4, 16.6] | AF[6.79,15] AM[6.79,15] MF[6.78,14.98] MM[6.79,14.99] | N[17307];A[18306];L[6657];H[4000] | P -Immunoglobuliini G | Plasma |  |
| 1116 | p-igg |  |  | 396 | 298 | 0% | name | 100 |  | AF[6.79,15] AM[6.8,15] | A[97];L[28] | P -Immunoglobuliini G | Plasma |  |
| 1117 | p-igm | g/l | g/l | 44276 | 23073 | 97% | name+unit+values | 0.01 | [0.27, 0.41, 0.57, 0.71, 0.9, 1.1, 1.38, 1.86, 3.62] | AF[0.47,2.83] AM[0.36,2.59] MF[0.47,2.81] MM[0.36,2.57] | N[9143];A[8082];L[4067];H[2242] | P -Immunoglobuliini M | Plasma |  |
| 1118 | p-igm |  |  | 1396 | 592 | 3% | name | 100 |  | AF[0.47,2.84] AM[0.36,2.59] | A[878];L[396] | P -Immunoglobuliini M | Plasma |  |
| 1119 | p-il2r | u/ml | u/ml | 8100 | 3122 | 99% | name+unit+values | 0.04 | [233, 280, 328, 383, 452, 545, 692, 965, 1808] | AF[160,620] AM[160,620] MF[160,620] MM[160,620] | N[2967];A[1531];L[52];H[1329] | P -Interleukiini-2:n reseptori, liukoinen | Plasma |  |
| 1120 | p-il2r |  |  | 99 | 90 | 1% | name | 75.76 |  | AF[160,620] AM[160,620] | A[15];H[8] | P -Interleukiini-2:n reseptori, liukoinen | Plasma |  |
| 1121 | p-il6 | ng/l | ng/l | 652 | 467 | 65% | name+unit+values | 0.31 | [3.1, 4.9, 7.9, 13, 19.8, 28.6, 48.6, 84.5, 197] |  | N[31];A[131];H[69] | P -Interleukiini 6 | Plasma |  |
| 1122 | p-il6 |  |  | 354 | 322 | 35% | name+values | 67.51 | [6.83, 9.64, 13.6, 18.8, 22.9, 28.9, 38, 51, 70.9] |  | N[32] | P -Interleukiini 6 | Plasma |  |
| 1123 | p-il8 | ng/l | ng/l | 36 | 29 | 62% | name+unit | 0 |  |  | N[22] | P -Interleukiini 8 | Plasma |  |
| 1124 | p-il8 |  |  | 22 | 15 | 38% | name | 100 |  |  | N[9] | P -Interleukiini 8 | Plasma |  |
| 1125 | s-iga | g/l | g/l | 40973 | 33665 | 98% | name+unit+values | 0.05 | [1.05, 1.35, 1.56, 1.77, 1.99, 2.23, 2.53, 2.94, 3.68] | AF[0.55,4.01] AM[0.83,4.62] MF[0.49,3.77] MM[0.54,3.7] | N[11510];A[2514];L[257];H[1011] | S -Immunoglobuliini A | Serum |  |
| 1126 | s-iga |  |  | 860 | 655 | 2% | name | 100 |  | AF[0.56,4.02] AM[0.83,4.65] | N[32];A[243];L[115] | S -Immunoglobuliini A | Serum |  |
| 1127 | s-igd | g/l | g/l | 33 | 20 | 5% | name+unit | 6.06 |  |  |  | S -Immunoglobuliini D | Serum |  |
| 1128 | s-igd | mg/l | mg/l | 197 | 111 | 33% | name+unit+values | 3.05 | [13, 17.9, 21, 27, 38, 54, 79, 164, 391] |  | N[22];A[31] | S -Immunoglobuliini D | Serum |  |
| 1129 | s-ige | u/l | u/l | 9 | 9 | 0% | name+unit | 0 |  | AF[,110] |  | S -Immunoglobuliini E | Serum |  |
| 1130 | s-ige | u/ml | u/ml | 38087 | 28989 | 96% | name+unit+values | 0.01 | [8, 15, 23.2, 36, 54, 84, 137, 247, 599] | AF[0,106.96] AM[0,106.94] MF[0,144.22] MM[0,146.42] | N[8047];A[9136];H[3935];HH[33] | S -Immunoglobuliini E | Serum |  |
| 1131 | s-ige |  |  | 1461 | 1186 | 4% | name | 100 |  | AF[0,108.16] AM[0,107.61] | N[319];A[141] | S -Immunoglobuliini E | Serum |  |
| 1132 | s-igf1 | nmol/l | nmol/l | 10402 | 4140 | 97% | name+unit+values | 0.03 | [9, 12, 15, 17, 20, 22.1, 26, 31, 41] | AF[7.24,31.98] AM[7.39,32.94] | N[2359];A[914];L[158];H[326] | S -Insuliinin kaltainen kasvutekijä 1 | Serum |  |
| 1133 | s-igf1 |  |  | 370 | 311 | 3% | name+values | 45.41 | [11, 14, 16, 18, 21, 23, 25, 28, 32] | AF[6.96,34.21] AM[8.61,36.4] | N[12];A[46];L[13] | S -Insuliinin kaltainen kasvutekijä 1 | Serum |  |
| 1134 | s-igg | g/l | g/l | 23733 | 12806 | 96% | name+unit+values | 0.01 | [5.6, 7.2, 8.22, 9.1, 9.96, 10.8, 11.8, 13.2, 16] | AF[6.84,15.19] AM[6.85,15.2] MF[6.87,15.22] MM[7.02,15.64] | N[2777];A[5930];L[494];H[340] | S -Immunoglobuliini G | Serum |  |
| 1135 | s-igg |  |  | 887 | 588 | 4% | name | 100 |  | AF[6.77,15] AM[6.77,15] | N[6];A[237] | S -Immunoglobuliini G | Serum |  |
| 1136 | s-igg1 | g/l | g/l | 7183 | 5173 | 99% | name+unit+values | 0 | [3.84, 4.65, 5.2, 5.72, 6.26, 6.81, 7.45, 8.33, 9.88] | AF[4.85,11.39] AM[4.91,11.59] | N[1011];A[1466];L[265];H[116] | S -Immunoglobuliini G, alaluokka 1 | Serum |  |
| 1137 | s-igg1 |  |  | 57 | 50 | 1% | name | 100 |  |  | A[12] | S -Immunoglobuliini G, alaluokka 1 | Serum |  |
| 1138 | s-igg2 | g/l | g/l | 7169 | 5167 | 99% | name+unit+values | 0 | [1.3, 1.77, 2.1, 2.39, 2.69, 3.05, 3.41, 3.97, 4.8] | AF[1.49,6.37] AM[1.48,6.24] | N[1123];A[868];L[234];H[41] | S -Immunoglobuliini G, alaluokka 2 | Serum |  |
| 1139 | s-igg2 |  |  | 61 | 51 | 1% | name | 100 |  |  | A[21] | S -Immunoglobuliini G, alaluokka 2 | Serum |  |
| 1140 | s-igg3 | g/l | g/l | 7138 | 5141 | 99% | name+unit+values | 0 | [0.13, 0.17, 0.21, 0.25, 0.29, 0.34, 0.42, 0.52, 0.69] | AF[0.19,1.07] AM[0.18,1.05] | N[968];A[1054];L[410];H[33] | S -Immunoglobuliini G, alaluokka 3 | Serum |  |
| 1141 | s-igg3 |  |  | 90 | 83 | 1% | name | 100 |  | AF[0.2,1.1] AM[0.2,1.1] | A[34];L[20] | S -Immunoglobuliini G, alaluokka 3 | Serum |  |
| 1142 | s-igg4 | g/l | g/l | 13137 | 8248 | 98% | name+unit+values | 0 | [0.11, 0.21, 0.317, 0.44, 0.583, 0.786, 1.07, 1.58, 2.72] | AF[0.08,1.42] AM[0.08,1.42] | N[3168];A[2248];L[277];H[966] | S -Immunoglobuliini G, alaluokka 4 | Serum |  |
| 1143 | s-igg4 |  |  | 319 | 256 | 2% | name | 100 |  | AF[0.08,1.4] AM[0.08,1.41] | A[153];L[77] | S -Immunoglobuliini G, alaluokka 4 | Serum |  |
| 1144 | s-igm | g/l | g/l | 11497 | 7764 | 89% | name+unit+values | 0.03 | [0.31, 0.48, 0.63, 0.78, 0.94, 1.12, 1.36, 1.72, 2.54] | AF[0.48,2.82] AM[0.4,2.6] MF[0.52,2.79] MM[0.5,2.55] | N[1648];A[2492];L[397];H[186] | S -Immunoglobuliini M | Serum |  |
| 1145 | s-igm |  |  | 1415 | 923 | 11% | name+values | 45.51 | [0.31, 0.48, 0.65, 0.82, 0.99, 1.2, 1.51, 2.33, 5.5] | AF[0.47,2.84] AM[0.36,2.59] | A[624];L[10] | S -Immunoglobuliini M | Serum |  |
| 1146 | s-insu | mu/l | mu/l | 8592 | 2370 | 97% | name+unit+values | 0 | [4, 7, 10.1, 14.2, 20.6, 31, 52, 79, 131] | AF[2.03,20.21] AM[2.01,20.11] MF[2.01,20.11] MM[2,20.03] | N[977];A[1418];L[112];H[471] | S -Insuliini | Serum |  |
| 1147 | s-insu |  |  | 240 | 176 | 3% | name+values | 53.75 | [3.6, 4.9, 7.1, 10.7, 14.5, 17.7, 26, 33.9, 44.8] | AF[2,20] AM[2,20] MF[2,20] MM[2,20] | A[45];L[20];H[21] | S -Insuliini | Serum |  |
| 1148 | u-igg | mg/l | mg/l | 7 | 7 | 7% | name+unit | 0 |  |  |  | U -Immunoglobuliini G | Urine |  |
| 1149 | u-igg |  |  | 93 | 88 | 93% | name | 41.94 |  |  |  | U -Immunoglobuliini G | Urine |  |

