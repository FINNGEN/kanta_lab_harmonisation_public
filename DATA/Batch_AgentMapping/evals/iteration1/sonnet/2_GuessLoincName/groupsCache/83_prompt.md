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
Here is group 83 of the table. Write the LOINC Long Common Name for every row.

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2305 | ab-ahco3 | mmol/l | mmol/l | 102790 | 19657 | 91% | name+unit+values | 0 | [20, 22, 23.2, 24.2, 25, 26, 27.2, 29, 31.9] | AF[21.11,27.84] AM[21.11,27.84] MF[21.29,27.42] MM[21.02,27.98] | A[26374] |  | Arterial blood |  |
| 2306 | ab-ahco3 |  |  | 9743 | 2320 | 9% | name | 99.83 |  | AF[21.98,26.08] AM[21.99,26.06] | A[5438] |  | Arterial blood |  |
| 2307 | ab-ahco3vt | mmol/l | mmol/l | 90 | 70 | 36% | name+unit+values | 0 | [18.9, 20.9, 21.8, 22.6, 23.5, 24.5, 25.6, 26.7, 28.3] |  | A[28] |  | Arterial blood |  |
| 2308 | ab-ahco3vt |  |  | 160 | 109 | 64% | name+values | 1.25 | [18.8, 20.9, 21.9, 23.1, 23.8, 24.6, 25.4, 26.8, 29.2] |  | A[49] |  | Arterial blood |  |
| 2309 | ab-chco3 | mmol/l | mmol/l | 10 | 10 | 100% | name+unit | 0 |  |  |  |  | Arterial blood |  |
| 2310 | ab-hco3 | mmol/l | mmol/l | 5989 | 2456 | 97% | name+unit+values | 0 | [20.6, 22.3, 23.5, 24.5, 25.2, 26, 27.1, 28.9, 31.8] | AF[22,26.5] AM[22,26.37] MF[22,26.47] MM[22,26] | A[3195] |  | Arterial blood |  |
| 2311 | ab-hco3 |  |  | 207 | 153 | 3% | name+values | 33.33 | [19.1, 23.5, 24.6, 25.8, 26.5, 27, 27.8, 29.9, 31.9] | AF[22,26.12] AM[22,26.08] | A[98] |  | Arterial blood |  |
| 2312 | ab-hco3-st | mmol/l | mmol/l | 287123 | 25032 | 100% | name+unit+values | 0 | [20.6, 22, 23, 24, 25, 25, 26, 27, 29] | AF[22,26] AM[22,26] MF[22,26] MM[22,26] | N[132881];A[9404];L[49790];H[86779] |  | Arterial blood | Stability |
| 2313 | ab-hco3-st |  |  | 295 | 255 | 0% | name | 100 |  |  | N[100] |  | Arterial blood | Stability |
| 2314 | ab-shco3 | mmol/l | mmol/l | 51290 | 11084 | 99% | name+unit+values | 0 | [21.5, 23, 24, 24.8, 25.4, 26.1, 26.9, 27.9, 29.6] | AF[22,26] AM[22,26] MF[22,26] MM[22,26] | A[20974];L[1513];H[4798] |  | Arterial blood |  |
| 2315 | ab-shco3 |  |  | 260 | 197 | 1% | name+values | 69.23 | [19.4, 22.2, 23.5, 24.6, 25.3, 26, 27, 28.8, 31.6] | AF[22,26] AM[22,26] | A[9];L[13];H[31] |  | Arterial blood |  |
| 2316 | b-hco3 | mmol/l | mmol/l | 3017 | 650 | 96% | name+unit+values | 0 | [18.9, 20.7, 22, 23, 23.9, 25, 26.1, 27.5, 30.2] | AF[22,27] AM[22,27] MF[22,27] MM[22,27] | A[1583] |  | Blood |  |
| 2317 | b-hco3 |  |  | 124 | 83 | 4% | name | 100 |  | AM[22,27] |  |  | Blood |  |
| 2318 | cb-ahco3 | mmol/l | mmol/l | 17652 | 6079 | 94% | name+unit+values | 0 | [19.1, 21.1, 22.7, 24, 25, 26.2, 27.5, 29.2, 32.2] | AF[21.93,27.07] AM[21.92,27.08] MF[21.96,27.04] MM[21.58,27.42] | A[7706];L[981];H[1249] |  | Capillary blood |  |
| 2319 | cb-ahco3 |  |  | 1082 | 776 | 6% | name+values | 79.39 | [19.3, 22, 23.8, 25.1, 26, 27, 28.2, 29.8, 32.8] | AF[21.99,27.01] AM[22,27] MF[22,27] MM[21.9,27.1] | N[57];A[168];L[29];H[56] |  | Capillary blood |  |
| 2320 | cb-hco3 | mmol/l | mmol/l | 6213 | 2023 | 99% | name+unit+values | 0 | [18.4, 20.3, 21.9, 23, 24, 25, 26.5, 28, 32] | AF[22,26] AM[22,26] MF[22,26] MM[22,26] | A[3953] |  | Capillary blood |  |
| 2321 | cb-hco3 |  |  | 84 | 71 | 1% | name | 100 |  | AF[22,26] AM[22,26] |  |  | Capillary blood |  |
| 2322 | cb-hco3-mi | mmol/l | mmol/l | 18 | 12 | 100% | name+unit | 0 |  |  |  |  | Capillary blood | Micro |
| 2323 | cb-hco3-st | mmol/l | mmol/l | 72302 | 16520 | 99% | name+unit+values | 0 | [21, 22.4, 23.3, 24, 25, 25.7, 26.5, 27.7, 29.7] | AF[22,26] AM[22,26] MF[22,26] MM[22,26] | N[3424];A[33734];L[687];H[1685] |  | Capillary blood | Stability |
| 2324 | cb-hco3-st |  |  | 402 | 352 | 1% | name | 100 |  | AF[22,26] | N[22];A[7] |  | Capillary blood | Stability |
| 2325 | cb-shco3 | mmol/l | mmol/l | 2960 | 823 | 99% | name+unit+values | 0 | [20, 22, 23, 24, 25, 26, 27, 28.2, 31] | AF[22,26] AM[22,26] MF[22,26] MM[22,26] | A[1713];L[12];H[62] |  | Capillary blood |  |
| 2326 | cb-shco3 |  |  | 44 | 33 | 1% | name | 70.45 |  | AF[22,26] AM[22,26] | A[13] |  | Capillary blood |  |
| 2327 | mb-ahco3 | mmol/l | mmol/l | 2772 | 161 | 96% | name+unit+values | 0 | [20.5, 22.1, 23, 23.7, 24.5, 25.1, 25.8, 26.5, 27.7] | AF[22,27] AM[22,27] | A[388] |  |  |  |
| 2328 | mb-hco3-st | mmol/l | mmol/l | 973 | 265 | 100% | name+unit+values | 0 | [19, 21, 22, 23, 23, 24, 25, 25, 27] |  | N[473] |  |  | Stability |
| 2329 | p-hco3 | mmol/l | mmol/l | 303605 | 33439 | 100% | name+unit+values | 0.22 | [20, 22, 23, 24, 25, 26, 27, 28, 30] | AF[22,27] AM[22,27] MF[22,27] MM[22,27] | N[154018];A[16929] |  | Plasma |  |
| 2330 | p-hco3 |  |  | 1402 | 949 | 0% | name+values | 57.7 | [20.2, 21.9, 23.4, 25, 25.8, 27, 28.4, 30.7, 34.2] | AF[22,27] AM[22,27] | N[38];A[355] |  | Plasma |  |
| 2331 | pb-shco3 | mmol/l | mmol/l | 45 | 17 | 100% | name+unit | 0 |  |  |  |  |  |  |
| 2332 | ua-hco3-st | mmol/l | mmol/l | 360 | 353 | 100% | name+unit+values | 0 | [16, 17, 18, 19, 20, 20, 21, 22, 23] |  | N[62] |  | Umbilical artery blood | Stability |
| 2333 | ua-shco3 | mmol/l | mmol/l | 73 | 68 | 100% | name+unit+values | 0 | [17.3, 18.4, 19.4, 20, 20.5, 21.2, 22.2, 22.6, 23] |  |  |  | Umbilical artery blood |  |
| 2334 | uv-hco3-st | mmol/l | mmol/l | 71 | 71 | 100% | name+unit+values | 0 | [15, 17, 18, 19, 20, 21, 21, 22, 22] |  | N[21] |  | Umbilical venous blood | Stability |
| 2335 | uv-shco3 | mmol/l | mmol/l | 83 | 75 | 100% | name+unit+values | 0 | [17.8, 19.5, 20.4, 20.9, 21.6, 22.2, 22.7, 23.1, 23.7] |  |  |  | Umbilical venous blood |  |
| 2336 | vb-ahco3 | mmol/l | mmol/l | 37306 | 10128 | 95% | name+unit+values | 0 | [20.9, 22.8, 24, 25, 25.8, 26.5, 27.3, 28.5, 30.1] | AF[22.69,28.66] AM[22.67,28.66] MF[22.38,28.81] MM[22.52,28.74] | N[12];A[13738] |  | Venous blood |  |
| 2337 | vb-ahco3 |  |  | 1866 | 1118 | 5% | name | 97.48 |  | AF[22,29] AM[22.06,28.97] MM[22.15,28.92] |  |  | Venous blood |  |
| 2338 | vb-ahco3vt | mmol/l | mmol/l | 354 | 236 | 46% | name+unit+values | 0 | [21.2, 22.5, 23.5, 24.3, 25, 25.7, 26.6, 27.8, 29.4] |  | N[36];A[94] |  | Venous blood |  |
| 2339 | vb-ahco3vt |  |  | 409 | 302 | 54% | name+values | 0.73 | [21.5, 23.1, 23.8, 24.7, 25.3, 26, 26.7, 27.8, 29.1] |  | A[77] |  | Venous blood |  |
| 2340 | vb-hco3 | mmol/l | mmol/l | 1209 | 334 | 89% | name+unit+values | 0 | [20.5, 22, 23, 24, 24.9, 25.6, 26.8, 28, 30] | AF[24,28] AM[23.35,28] | N[56];A[223];L[16];H[7] |  | Venous blood |  |
| 2341 | vb-hco3 |  |  | 144 | 120 | 11% | name+values | 25.69 | [20.7, 22.6, 23.4, 24.6, 25.4, 25.9, 27, 27.8, 29.2] |  | A[49] |  | Venous blood |  |
| 2342 | vb-hco3-st | mmol/l | mmol/l | 113481 | 23569 | 100% | name+unit+values | 0 | [20, 21, 22, 23, 24, 25, 25, 26, 28] | AF[24,28] AM[24,28] MF[22.05,26.05] MM[22.08,26.08] | N[31054];A[20874];L[32479];LL[32];H[7405];HH[82] |  | Venous blood | Stability |
| 2343 | vb-hco3-st |  |  | 363 | 327 | 0% | name | 100 |  | AF[24,28] AM[24,28] | N[135];A[16] |  | Venous blood | Stability |
| 2344 | vb-shco3 | mmol/l | mmol/l | 21009 | 6901 | 99% | name+unit+values | 0 | [20.3, 22.1, 23.2, 24.1, 24.8, 25.5, 26.3, 27.4, 29.1] | AF[24,28] AM[24,28] MF[24,28] MM[24,28] | A[7243];L[2626];H[1158];HH[140] |  | Venous blood |  |
| 2345 | vb-shco3 |  |  | 193 | 142 | 1% | name+values | 38.86 | [19, 21.3, 22.7, 23.8, 24.8, 25.4, 26.8, 29.8, 31.5] | AF[24,28] AM[24,28] | A[58];L[22] |  | Venous blood |  |
| 2346 | zb-ahco3 | mmol/l | mmol/l | 4383 | 605 | 80% | name+unit+values | 0 | [22, 23.2, 24, 25, 26, 27, 28, 29, 31] | AF[22,29] AM[22,29] | A[1177] |  | Central blood |  |
| 2347 | zb-ahco3 |  |  | 1065 | 142 | 20% | name | 100 |  |  |  |  | Central blood |  |

