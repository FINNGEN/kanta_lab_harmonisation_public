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
Here is group 96 of the table. Write the LOINC Long Common Name for every row.

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2618 | b-peth | umol/l | mg/l | 22834 | 12098 | 53% | name+unit+values | 1.37 | [0.06, 0.1, 0.14, 0.21, 0.29, 0.41, 0.59, 0.88, 1.4] | AF[0,0.3] AM[0,0.3] | N[5013];A[4964];H[5655] |  | Blood |  |
| 2619 | b-peth |  |  | 20184 | 14029 | 47% | name | 100 |  | AF[0,0.3] AM[0,0.3] MF[,0.3] MM[0,0.3] | N[9912];A[90];H[111] |  | Blood |  |
| 2620 | b-retik | e9/l | e9/l | 104946 | 41861 | 92% | name+unit+values | 3.02 | [37, 46.8, 54, 61, 68, 76, 86.1, 101.7, 131.4] | AF[29.07,101.27] AM[28.99,100.93] MF[28.21,99] MM[28.02,103.41] | N[25791];A[14877];L[1501];H[7055] | B -Retikulosyytit | Blood |  |
| 2621 | b-retik |  |  | 8888 | 4453 | 8% | name | 100 |  | AF[28.89,105.6] AM[28.95,105.19] | N[316];A[97] | B -Retikulosyytit | Blood |  |
| 2622 | b-retind | osuus | % | 11249 | 5142 | 82% | name+unit+values | 0.61 | [0.4, 0.5, 0.7, 0.8, 0.9, 1, 1.2, 1.4, 1.9] |  | N[165] |  | Blood |  |
| 2623 | b-retind |  |  | 2429 | 1626 | 18% | name | 100 |  |  | N[18] |  | Blood |  |
| 2624 | c-pepta | nmol/l | nmol/l | 13 | 10 | 100% | name+unit | 0 |  |  |  |  |  |  |
| 2625 | e-fenoty |  |  | 5197 | 1528 | 100% | name | 100 |  |  | N[744] | E -Fenotyypitys | Erythrocyte |  |
| 2626 | e-rethe | pg | pg | 12794 | 6012 | 98% | name+unit+values | 0.53 | [28, 30, 32, 33, 34, 35, 35, 36, 38] | AF[32,39] AM[32,39] MF[32,39] MM[32,39] | N[1091];A[2490];L[1202];H[118] |  | Erythrocyte |  |
| 2627 | e-rethe |  |  | 275 | 199 | 2% | name | 90.55 |  | AF[32,39] AM[32,39] | A[29] |  | Erythrocyte |  |
| 2628 | e-retik | % | % | 146132 | 54575 | 99% | name+unit+values | 0.05 | [0.9, 1.1, 1.3, 1.5, 1.7, 1.9, 2.2, 2.6, 3.6] | AF[0.65,2.14] AM[0.65,2.14] MF[0.72,2.33] MM[0.73,2.41] | N[23731];A[31441];L[1282];LL[17];H[13613];HH[17] | E -Retikulosyytit | Erythrocyte |  |
| 2629 | e-retik |  |  | 1757 | 1111 | 1% | name | 100 |  | AF[0.64,2.11] AM[0.64,2.12] MF[0.74,2.4] MM[0.73,2.61] | N[196];A[266] | E -Retikulosyytit | Erythrocyte |  |
| 2630 | p-etoh | g/l | g/l | 50 | 37 | 0% | name+unit | 0 |  |  |  | P -Etanoli | Plasma |  |
| 2631 | p-etoh | mmol/l | mmol/l | 1073 | 821 | 10% | name+unit+values | 25.82 | [18.8, 31, 39.7, 47.3, 52, 58.4, 65, 74.8, 88.7] |  | A[153] | P -Etanoli | Plasma |  |
| 2632 | p-pegtsh | mu/l | mu/l | 19 | 15 | 100% | name+unit | 0 |  | AF[0.3,4.2] AM[0.3,4.2] | A[11] |  | Plasma |  |
| 2633 | s-beeta-1 | g/l | g/l | 274 | 235 | 98% | name+unit+values | 0 | [3.6, 3.8, 4, 4.2, 4.3, 4.4, 4.6, 4.7, 5.2] |  | N[15];L[7];H[9] |  | Serum |  |
| 2634 | s-beeta-2 | g/l | g/l | 273 | 234 | 98% | name+unit+values | 0 | [2.5, 2.7, 3, 3.2, 3.5, 3.6, 3.9, 4.1, 4.7] |  | N[13];H[13] |  | Serum |  |
| 2635 | s-beta-1 | g/l | g/l | 32472 | 14041 | 100% | name+unit+values | 0 | [3.3, 3.6, 3.7, 3.9, 4, 4.2, 4.4, 4.6, 5] | AF[3.37,5.78] AM[3.36,5.77] MF[3.3,5.7] | N[13502];A[1905];L[1652];H[558] |  | Serum |  |
| 2636 | s-beta-1 |  |  | 57 | 55 | 0% | name | 100 |  | AM[3.3,5.7] | N[14] |  | Serum |  |
| 2637 | s-beta-2 | g/l | g/l | 32421 | 14013 | 100% | name+unit+values | 0 | [2.2, 2.6, 2.8, 3.1, 3.3, 3.6, 4, 4.5, 5.4] | AF[2.01,5.07] AM[2.03,5.1] MF[2.1,5.2] | N[12785];A[2272];L[648];H[2408] |  | Serum |  |
| 2638 | s-beta-2 |  |  | 57 | 55 | 0% | name | 100 |  | AM[2.1,5.2] | N[14] |  | Serum |  |
| 2639 | s-beta1 | g/l | g/l | 1836 | 1021 | 95% | name+unit+values | 0 | [3.6, 3.8, 4.1, 4.2, 4.5, 4.6, 4.9, 5.1, 5.5] | AF[2.39,7.53] AM[2.25,7.7] | N[362];A[190] |  | Serum |  |
| 2640 | s-beta2 | g/l | g/l | 1843 | 1029 | 95% | name+unit+values | 0 | [2, 2.2, 2.5, 2.8, 3, 3.4, 3.8, 4.3, 5.3] | AF[1.86,7.01] AM[1.92,7.37] | N[347];A[219] |  | Serum |  |
| 2641 | s-ceakym | ug/l | ug/l | 141 | 118 | 93% | name+unit+values | 0 | [1.4, 1.8, 2.2, 2.6, 3, 3.9, 4.8, 6.7, 12.8] |  | A[39] |  | Serum |  |
| 2642 | s-etoh | g/l | g/l | 84 | 63 | 3% | name+unit+values | 0 | [0.23, 1.31, 1.71, 2.08, 2.31, 2.48, 2.67, 3.12, 3.63] |  |  | S -Etanoli | Serum |  |
| 2643 | s-etoh | mmol/l | mmol/l | 74 | 68 | 2% | name+unit+values | 0 | [16, 24, 37, 43, 47, 52, 55, 61.6, 83] |  | A[11] | S -Etanoli | Serum |  |
| 2644 | s-etosux | umol/l | umol/l | 64 | 16 | 100% | name+unit | 0 |  |  | N[29] | S -Etosuksimidi | Serum |  |
| 2645 | s-fenob | umol/l | umol/l | 232 | 27 | 90% | name+unit | 0 |  |  | A[29] | S -Fenobarbitaali | Serum |  |
| 2646 | s-fenob |  |  | 25 | 17 | 10% | name | 100 |  |  | A[13] | S -Fenobarbitaali | Serum |  |
| 2647 | s-fenyt | umol/l | umol/l | 1456 | 452 | 82% | name+unit+values | 0.07 | [16, 26, 34, 39, 45, 50, 57, 65, 78] | AF[40,79.97] AM[40,80] | N[104];A[589];L[108];H[26] | S -Fenytoiini | Serum |  |
| 2648 | s-fenyt |  |  | 325 | 129 | 18% | name | 70.77 |  | AF[40,80] | A[161];L[23] | S -Fenytoiini | Serum |  |
| 2649 | s-meoh | mmol/l | mmol/l | 50 | 45 | 7% | name+unit | 74 |  |  |  | S -Metanoli | Serum |  |
| 2650 | s-meoh |  |  | 690 | 534 | 93% | name | 100 |  |  | N[153] | S -Metanoli | Serum |  |
| 2651 | s-sentab | u/ml | u/ml | 449 | 289 | 14% | name+unit+values | 0 | [0.5, 0.6, 1, 1.6, 17, 46, 90, 130, 181] | AF[0,7] | A[226];H[26] | S -Sentromeeri, vasta-aineet | Serum |  |
| 2652 | s-sentab |  |  | 2691 | 1899 | 86% | name+values | 91.97 | [0.4, 0.5, 0.6, 0.8, 1, 1.2, 1.6, 3.9, 33] | AF[0,7] AM[0,7] | N[196];A[158];H[18] | S -Sentromeeri, vasta-aineet | Serum |  |
| 2653 | s-sentbab | u/ml | u/ml | 106 | 81 | 2% | name+unit+values | 0 | [10, 17, 23, 33, 49, 66, 94, 120, 160] | AF[0,7] AM[,7] | H[69] | S -Sentromeeri (CENP-B), vasta-aineet | Serum |  |
| 2654 | s-sentbab |  |  | 5643 | 4988 | 98% | name | 100 |  | AF[0,7] AM[0,7] | N[2686];A[50];H[55] | S -Sentromeeri (CENP-B), vasta-aineet | Serum |  |
| 2655 | s-serto | mg/l | mg/l | 115 | 97 | 91% | name+unit+values | 0 | [9.5, 18, 23, 26, 28, 30, 35, 38, 53] |  | N[24] | S -Sertolitsumabipegoli | Serum |  |
| 2656 | s-serto |  |  | 11 | 10 | 9% | name | 100 |  |  |  | S -Sertolitsumabipegoli | Serum |  |
| 2657 | s-sertoab | au/ml | au/ml | 19 | 16 | 26% | name+unit | 5.26 |  |  |  | S -Sertolitsumabipegoli, vasta-aineet | Serum |  |
| 2658 | s-sertoab |  |  | 55 | 48 | 74% | name | 81.82 |  |  | H[9] | S -Sertolitsumabipegoli, vasta-aineet | Serum |  |
| 2659 | s-sertral | nmol/l | nmol/l | 96 | 73 | 75% | name+unit+values | 0 | [33, 63, 82, 101, 114, 150, 215.8, 236.7, 312] | AM[70,552.86] | N[34];A[18];L[7] | S -Sertraliini | Serum |  |
| 2660 | s-sertral |  |  | 32 | 25 | 25% | name | 50 |  | AF[60.62,538.12] | A[9];L[6] | S -Sertraliini | Serum |  |
| 2661 | s-teofy | mg/l | mg/l | 10 | 9 | 1% | name+unit | 0 |  |  |  | S -Teofylliini | Serum |  |
| 2662 | s-teofy | umol/l | umol/l | 621 | 346 | 77% | name+unit+values | 0 | [20, 28, 34, 40, 45, 52, 58, 69, 84] | AF[29.09,100.23] AM[33,102.67] | N[96];A[200];L[30];H[6] | S -Teofylliini | Serum |  |
| 2663 | s-vedol | mg/l | mg/l | 1630 | 571 | 88% | name+unit+values | 0 | [11, 14, 18, 21, 24, 28, 32, 37, 44] |  | N[552] | S -Vedolitsumabi | Serum |  |
| 2664 | s-vedol |  |  | 223 | 122 | 12% | name+values | 13 | [5.8, 9.1, 13, 17, 21, 26, 29, 33, 39] |  | N[172] | S -Vedolitsumabi | Serum |  |
| 2665 | s-vedolpa |  |  | 1670 | 541 | 100% | name | 100 |  |  | N[677] |  | Serum |  |

