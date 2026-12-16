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
Here is group 116 of the table. Write the LOINC Long Common Name for every row.

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3196 | -liik.im | % | % | 4159 | 1283 | 100% | name+unit+values | 0.05 | [2, 7, 18, 29, 38, 46, 54, 62, 74] |  | N[2232] |  |  |  |
| 3197 | -liik.np | % | % | 4158 | 1282 | 100% | name+unit+values | 0 | [1, 2, 4, 5, 6, 8, 9, 12, 15] |  | N[2231] |  |  |  |
| 3198 | as-liuskat | % | % | 16 | 9 | 40% | name+unit | 0 |  |  |  |  | Ascitic fluid |  |
| 3199 | as-liuskat |  |  | 24 | 12 | 60% | name | 100 |  |  |  |  | Ascitic fluid |  |
| 3200 | b-liuskat | e9/l | e9/l | 28127 | 8520 | 99% | name+unit+values | 0 | [1.93, 2.47, 2.91, 3.34, 3.79, 4.31, 4.97, 5.87, 7.59] | AF[1.6,6.2] AM[1.6,6.2] MF[1.6,6.2] MM[1.6,6.2] | A[6390] |  | Blood |  |
| 3201 | b-liuskat |  |  | 282 | 233 | 1% | name+values | 74.82 | [2.05, 2.48, 2.81, 3.25, 3.58, 4.05, 5.55, 6.05, 8.22] | AF[1.6,6.2] AM[1.6,6.2] | A[16] |  | Blood |  |
| 3202 | fp-lipaas | u/l | u/l | 2257 | 508 | 96% | name+unit+values | 0 | [20, 26, 31, 34, 37, 41, 46, 54, 71] | AF[,50] AM[0,50] MM[,50] | N[697];A[420];H[48] |  | Fasting plasma |  |
| 3203 | fp-lipidit |  |  | 364650 | 127247 | 100% | name | 100 |  |  | N[65522] | fP-Lipidit | Fasting plasma |  |
| 3204 | fs-lipaas | u/l | u/l | 2067 | 381 | 99% | name+unit+values | 0 | [17, 22, 26, 30, 35, 41, 48, 61, 95] | AF[10.76,58.24] AM[12.3,59.46] | N[386];A[402];H[56] | fS-Lipaasi | Fasting serum |  |
| 3205 | fs-lipaas |  |  | 22 | 22 | 1% | name | 27.27 |  | AF[10.5,58.62] | A[6] | fS-Lipaasi | Fasting serum |  |
| 3206 | fs-lipidit |  |  | 147640 | 72060 | 99% | name | 99.95 |  |  | N[28807];A[70] | fS-Lipidit | Fasting serum |  |
| 3207 | fs-lipoa1 | g/l | g/l | 4188 | 3136 | 99% | name+unit+values | 0 | [1.24, 1.32, 1.39, 1.45, 1.51, 1.58, 1.65, 1.75, 1.9] | AF[1.4,2.11] AM[1.2,2.1] | N[854];A[37];L[585];H[10] | fS-Lipoproteiini, apo A1 | Fasting serum |  |
| 3208 | fs-lipob | g/l | g/l | 5635 | 3738 | 98% | name+unit+values | 0 | [0.62, 0.71, 0.78, 0.85, 0.91, 0.98, 1.06, 1.16, 1.31] | AF[0.58,0.91] AM[0.57,0.91] | N[683];A[746];L[11];H[1969] | fS-Lipoproteiini, apo B | Fasting serum |  |
| 3209 | fs-lipob |  |  | 92 | 87 | 2% | name+values | 29.35 | [0.68, 0.82, 0.92, 0.97, 1.02, 1.09, 1.16, 1.23, 1.31] | AF[,0.9] AM[0.6,0.92] | A[41] | fS-Lipoproteiini, apo B | Fasting serum |  |
| 3210 | l-liusk | % | % | 2756 | 855 | 95% | name+unit+values | 0 | [13, 27, 36, 44, 50, 56, 62, 69, 77] | AF[40,75] AM[40,75] | A[1272] |  | Leukocyte |  |
| 3211 | l-liuska | % | % | 4519 | 1275 | 98% | name+unit+values | 0 | [10, 22.5, 35, 44, 51, 58, 64, 71, 79] | AF[38.79,72.98] AM[39.15,73.58] | N[63];A[2126] |  | Leukocyte |  |
| 3212 | l-liuska |  |  | 112 | 78 | 2% | name | 24.11 |  | AF[40,75] AM[39.75,74.58] | N[34];A[42] |  | Leukocyte |  |
| 3213 | l-liuskat | % | % | 31510 | 8828 | 99% | name+unit+values | 0 | [40, 47, 52, 55, 59, 62, 66, 71, 78] | AF[37,75] AM[37,75] MF[37,75] MM[37,75] | A[5983] |  | Leukocyte |  |
| 3214 | l-liuskat |  |  | 208 | 167 | 1% | name | 100 |  | AF[37,75] AM[37,75] |  |  | Leukocyte |  |
| 3215 | li-l/yksit | % | % | 148 | 94 | 11% | name+unit+values | 0 | [11, 24, 32, 45, 54, 70, 90, 96, 100] |  |  |  | Cerebrospinal fluid |  |
| 3216 | li-l/yksit |  |  | 1176 | 935 | 89% | name | 100 |  |  |  |  | Cerebrospinal fluid |  |
| 3217 | p-lipidit |  |  | 77378 | 33956 | 100% | name | 100 |  |  | N[6370] | P -Lipidit | Plasma |  |
| 3218 | p-lipoa1 | g/l | g/l | 446 | 439 | 100% | name+unit+values | 0.22 | [1.23, 1.34, 1.44, 1.52, 1.6, 1.68, 1.76, 1.87, 2.05] | AF[1.4,] AM[1.2,] | N[301];A[32];L[27] | P -Lipoproteiini, apo A1 | Plasma |  |
| 3219 | p-lipob | g/l | g/l | 2556 | 2507 | 99% | name+unit+values | 0.04 | [0.6, 0.67, 0.73, 0.8, 0.85, 0.9, 0.96, 1.04, 1.16] | AF[0,0.9] AM[,0.9] | N[1442];A[21];H[994] | P -Lipoproteiini, apo B | Plasma |  |
| 3220 | p-lipob |  |  | 33 | 31 | 1% | name | 24.24 |  | AF[0,0.9] AM[0,0.9] | N[19];H[6] | P -Lipoproteiini, apo B | Plasma |  |
| 3221 | pf-l/liusk | % | % | 332 | 252 | 75% | name+unit+values | 0 | [2, 4, 6, 11, 17, 26, 40, 58, 77] |  | A[53] |  | Pleural fluid |  |
| 3222 | pf-l/liusk |  |  | 108 | 88 | 25% | name | 100 |  |  |  |  | Pleural fluid |  |
| 3223 | pf-l/yksit | % | % | 332 | 252 | 75% | name+unit+values | 0 | [23, 42, 60, 74, 83, 89, 94, 96, 98] |  | A[53] |  | Pleural fluid |  |
| 3224 | pf-l/yksit |  |  | 108 | 88 | 25% | name | 100 |  |  |  |  | Pleural fluid |  |
| 3225 | pf-liuskat | % | % | 71 | 59 | 46% | name+unit | 0 |  |  | A[28] |  | Pleural fluid |  |
| 3226 | pf-liuskat |  |  | 83 | 68 | 54% | name | 80.72 |  |  |  |  | Pleural fluid |  |
| 3227 | pf-yksit | % | % | 34 | 27 | 100% | name+unit | 0 |  |  |  |  | Pleural fluid |  |
| 3228 | s-lipoa1 | g/l | g/l | 23142 | 20971 | 99% | name+unit+values | 0 | [1.2, 1.3, 1.4, 1.4, 1.5, 1.5, 1.6, 1.7, 1.8] | AF[1.3,2.1] AM[1.1,2.1] | N[21576];L[1060];H[360] | S -Lipoproteiini, apo A1 | Serum |  |
| 3229 | s-lipoa1 |  |  | 137 | 128 | 1% | name | 100 |  |  |  | S -Lipoproteiini, apo A1 | Serum |  |
| 3230 | s-lipob | g/l | g/l | 23143 | 20972 | 99% | name+unit+values | 0 | [0.6, 0.7, 0.7, 0.8, 0.8, 0.9, 1, 1, 1.2] | AF[0.6,1.3] AM[0.6,1.4] | N[21552];L[1065];H[380] | S -Lipoproteiini, apo B | Serum |  |
| 3231 | s-lipob |  |  | 137 | 128 | 1% | name | 100 |  |  |  | S -Lipoproteiini, apo B | Serum |  |
| 3232 | sy-l/liusk | % | % | 683 | 518 | 65% | name+unit+values | 0 | [10, 23, 45, 62, 74, 81, 87, 91, 95] |  | A[59] |  | Synovial fluid |  |
| 3233 | sy-l/liusk |  |  | 360 | 313 | 35% | name | 96.94 |  |  | N[23] |  | Synovial fluid |  |
| 3234 | sy-l/yksit | % | % | 683 | 518 | 65% | name+unit+values | 0 | [5, 9, 13, 19, 26, 38, 55, 77, 90] |  | A[59] |  | Synovial fluid |  |
| 3235 | sy-l/yksit |  |  | 360 | 313 | 35% | name | 96.94 |  |  | N[23] |  | Synovial fluid |  |
| 3236 | sy-liuskat | % | % | 74 | 62 | 55% | name+unit+values | 0 | [9, 27, 65, 76, 82, 86, 90, 93, 96] |  | A[50] |  | Synovial fluid |  |
| 3237 | sy-liuskat |  |  | 60 | 53 | 45% | name | 48.33 |  |  | A[17] |  | Synovial fluid |  |
| 3238 | sy-yksit | % | % | 69 | 50 | 100% | name+unit | 0 |  |  |  |  | Synovial fluid |  |

