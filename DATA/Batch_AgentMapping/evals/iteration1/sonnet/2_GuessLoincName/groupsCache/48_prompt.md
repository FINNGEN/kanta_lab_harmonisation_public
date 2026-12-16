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
Here is group 48 of the table. Write the LOINC Long Common Name for every row.

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1250 | s-b12 | pmol/l | pmol/l | 46 | 43 | 100% | name+unit | 0 |  | AF[145,570] AM[145,570] | N[35];A[11] |  | Serum |  |
| 1251 | s-e1 | pmol/l | pmol/l | 125 | 111 | 80% | name+unit+values | 0 | [70, 112, 137, 181, 225, 281, 351, 433, 625] |  | N[17];A[14] | S -Estroni | Serum |  |
| 1252 | s-e1 |  |  | 31 | 24 | 20% | name | 77.42 |  |  |  | S -Estroni | Serum |  |
| 1253 | s-e2 | nmol/l | nmol/l | 11047 | 7538 | 80% | name+unit+values | 2.52 | [0.07, 0.1, 0.13, 0.155, 0.2, 0.26, 0.37, 0.54, 0.97] | AM[0.01,0.15] | N[2740];A[111];H[386] | S -Estradioli | Serum |  |
| 1254 | s-e2 |  |  | 2738 | 2197 | 20% | name+values | 85.35 | [0.068, 0.095, 0.114, 0.14, 0.17, 0.2, 0.264, 0.37, 0.6] | AM[0.01,0.13] | N[362];A[32] | S -Estradioli | Serum |  |
| 1255 | s-gh | ug/l | ug/l | 221 | 118 | 73% | name+unit+values | 1.36 | [0.12, 0.2, 0.4, 0.63, 0.96, 1.3, 1.9, 2.5, 3.3] |  |  |  | Serum |  |
| 1256 | s-gh |  |  | 80 | 59 | 27% | name | 70 |  |  |  |  | Serum |  |
| 1257 | s-gt | iu/l | iu/l | 216 | 174 | 0% | name+unit+values | 0 | [13, 16, 18, 20, 22, 27, 34, 45, 90] |  | N[216] | S -Glutamyylitransferaasi | Serum |  |
| 1258 | s-gt | u/l | u/l | 195067 | 100360 | 99% | name+unit+values | 0 | [13, 16, 19, 22, 27, 33, 41, 55, 85] | AF[1.4,40.08] AM[1.32,60.01] MF[8.8,41.78] | N[48116];A[2967];L[36];H[40514] | S -Glutamyylitransferaasi | Serum |  |
| 1259 | s-gt |  |  | 1284 | 1104 | 1% | name+values | 44.55 | [12, 16, 19, 22, 27, 32, 43, 58, 98] | AF[3.85,40.41] AM[6.67,60] | N[348];A[97];L[9];H[29] | S -Glutamyylitransferaasi | Serum |  |
| 1260 | s-ld | u/l | u/l | 5496 | 2515 | 99% | name+unit+values | 0 | [144, 159, 170, 181, 193, 206, 223, 247, 307] | AF[101.67,221.21] AM[104.29,229.25] | N[527];A[1257];H[446] | S -Laktaattidehydrogenaasi | Serum |  |
| 1261 | s-ld |  |  | 46 | 44 | 1% | name | 86.96 |  | AF[111.36,236.82] AM[101.25,250.42] |  | S -Laktaattidehydrogenaasi | Serum |  |
| 1262 | s-lh | iu/l | iu/l | 9111 | 6481 | 47% | name+unit+values | 0 | [1.4, 2.23, 2.9, 3.65, 4.4, 5.4, 6.9, 10, 19.8] | AF[0.5,9] AM[0.62,12.02] | N[3103];A[388];L[295];H[341] | S -Luteinisoiva hormoni | Serum |  |
| 1263 | s-lh | u/l | u/l | 7843 | 5840 | 41% | name+unit+values | 1.71 | [2.1, 3.2, 4, 4.8, 5.7, 6.8, 8.3, 11.2, 20.4] | AM[1.34,9.4] | N[712];A[274];L[49];H[153] | S -Luteinisoiva hormoni | Serum |  |
| 1264 | s-lh |  |  | 2285 | 1717 | 12% | name+values | 68.49 | [1.9, 3, 3.9, 4.9, 6, 7.7, 9.8, 15.1, 24.1] | AM[1.13,10.45] | N[184];A[295];L[463];H[17] | S -Luteinisoiva hormoni | Serum |  |
| 1265 | s-li | mmol/l | mmol/l | 41410 | 3040 | 96% | name+unit+values | 0.03 | [0.4, 0.5, 0.55, 0.6, 0.69, 0.7, 0.8, 0.9, 1] | AF[0.5,1.2] AM[0.5,1.2] MF[0.49,1.2] | N[9477];A[7255];L[3374];H[624] | S -Litium | Serum |  |
| 1266 | s-li |  |  | 1773 | 1019 | 4% | name | 100 |  | AF[0.49,1.2] AM[0.49,1.2] | N[24];A[563];L[437] | S -Litium | Serum |  |
| 1267 | s-mta | nmol/l | nmol/l | 1086 | 796 | 12% | name+unit+values | 41.71 | [0.1, 0.1, 0.1, 0.1, 0.1, 0.2, 0.2, 0.3, 0.7] | AF[0,0.1] AM[0,0.1] | N[15];A[344];H[138] | S -Metoksityramiini (3-) seerumista | Serum |  |
| 1268 | s-mta |  |  | 8252 | 6440 | 88% | name | 99.75 |  | AF[0,0.1] AM[0,0.1] MF[,0.1] MM[,0.1] | N[2093];A[32] | S -Metoksityramiini (3-) seerumista | Serum |  |
| 1269 | s-mtx | umol/l | umol/l | 4974 | 528 | 88% | name+unit+values | 0.72 | [0.09, 0.12, 0.16, 0.24, 0.4, 0.72, 1.13, 2, 6.8] |  | N[846];A[26] | S -Metotreksaatti | Serum |  |
| 1270 | s-mtx |  |  | 684 | 241 | 12% | name | 82.46 |  |  | N[12] | S -Metotreksaatti | Serum |  |
| 1271 | s-ph | 1 | ph | 429834 | 96040 | 98% | name+unit+values | 0 | [7.34, 7.36, 7.37, 7.38, 7.39, 7.4, 7.42, 7.43, 7.45] | AF[7.34,7.44] AM[7.34,7.44] MF[7.32,7.42] MM[7.34,7.44] | N[121775];A[3975];L[419];H[996] |  | Serum |  |
| 1272 | s-ph | ph | ph | 28 | 20 | 0% | name+unit | 0 |  |  |  |  | Serum |  |
| 1273 | s-ph |  |  | 10713 | 4544 | 2% | name | 100 |  | AF[7.35,7.45] AM[7.35,7.45] | N[187];A[1044] |  | Serum |  |
| 1274 | s-pi | mmol/l | mmol/l | 80 | 58 | 92% | name+unit | 0 |  |  | A[17] |  | Serum |  |
| 1275 | s-pi |  |  | 7 | 7 | 8% | name | 100 |  |  |  |  | Serum |  |
| 1276 | s-t3 | nmol/l | nmol/l | 8 | 8 | 100% | name+unit | 0 |  | AF[3.02,6.49] | N[8] | S -Trijodityroniini | Serum |  |
| 1277 | s-t3ab |  |  | 72 | 67 | 100% | name | 100 |  | AF[0,15.71] | N[22] | S -T3, vasta-aineet | Serum |  |
| 1278 | s-t4 | nmol/l | nmol/l | 8 | 8 | 100% | name+unit | 0 |  |  |  | S -Tyroksiini | Serum |  |
| 1279 | s-tbg | nmol/l | nmol/l | 14 | 14 | 100% | name+unit | 0 |  |  |  | S -Tyroksiinia sitova globuliini | Serum |  |
| 1280 | s-tnf | ng/l | ng/l | 105 | 74 | 67% | name+unit+values | 0 | [4.7, 5.4, 6.4, 7, 7.7, 8.7, 11, 13, 24] |  | N[21];A[21];H[27] | S -Tuumorinekroositekijä, alfa | Serum |  |
| 1281 | s-tnf |  |  | 52 | 29 | 33% | name | 75 |  |  |  | S -Tuumorinekroositekijä, alfa | Serum |  |
| 1282 | s-tni | ng/l | ng/l | 63 | 61 | 26% | name+unit+values | 0 | [2.98, 3.29, 4.36, 4.96, 6.38, 8.72, 14.54, 33, 54.53] |  | H[9] | S -Troponiini I | Serum |  |
| 1283 | s-tni | ug/l | ug/l | 11 | 11 | 4% | name+unit | 0 |  |  |  | S -Troponiini I | Serum |  |
| 1284 | s-tni |  |  | 171 | 164 | 70% | name | 100 |  |  | N[35] | S -Troponiini I | Serum |  |
| 1285 | s-tnt | ng/l | ng/l | 164 | 150 | 2% | name+unit+values | 0 | [40, 42, 46, 52, 67, 91, 131, 206, 383] | AF[0,38.89] AM[0,39.78] | N[6];H[148] | S -Troponiini T | Serum |  |
| 1286 | s-tnt |  |  | 8477 | 6963 | 98% | name | 99.46 |  | AF[0,39.99] AM[0,40] MF[0,40] | N[630];H[18] | S -Troponiini T | Serum |  |
| 1287 | s-tob | mg/l | mg/l | 845 | 330 | 60% | name+unit+values | 1.18 | [0.3, 0.5, 0.6, 0.8, 1, 1.3, 1.5, 1.9, 2.9] |  | N[141];A[75] | S -Tobramysiini | Serum |  |
| 1288 | s-tob |  |  | 571 | 251 | 40% | name | 82.14 |  |  | N[86] | S -Tobramysiini | Serum |  |
| 1289 | s-tygl | ug/l | ug/l | 9453 | 1812 | 48% | name+unit+values | 2.59 | [0.3, 0.4, 0.7, 1.1, 1.9, 3.4, 7.2, 18, 75.7] | AF[0.01,68.59] AM[0,69.17] MF[,83] | N[2373];A[793];L[82];H[348] | S -Tyreoglobuliini | Serum |  |
| 1290 | s-tygl |  |  | 10238 | 1923 | 52% | name+values | 97.53 | [0.2, 0.3, 0.4, 0.6, 1.4, 2.3, 4.6, 13.4, 45.4] | AF[0.02,66.74] AM[0,65.17] | N[3069];A[140];L[19];H[13] | S -Tyreoglobuliini | Serum |  |
| 1291 | sae1 |  |  | 1433 | 1286 | 100% | name | 100 |  |  | N[26] |  |  |  |
| 1292 | sy-ly | % | % | 1172 | 909 | 88% | name+unit+values | 0 | [2, 4, 7, 11, 17, 26, 38, 55, 75] |  | N[17] | Sy-Lymfosyytit | Synovial fluid |  |
| 1293 | sy-ly |  |  | 167 | 156 | 12% | name+values | 39.52 | [2, 3, 6, 11, 17, 22, 31, 48, 76] |  | N[14] | Sy-Lymfosyytit | Synovial fluid |  |

