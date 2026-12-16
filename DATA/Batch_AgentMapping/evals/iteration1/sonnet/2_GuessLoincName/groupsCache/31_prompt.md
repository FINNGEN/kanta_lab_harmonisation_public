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
Here is group 31 of the table. Write the LOINC Long Common Name for every row.

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 713 | ap-cl | mmol/l | mmol/l | 271 | 208 | 76% | name+unit+values | 0 | [96, 102, 104, 106, 107, 109, 110, 111, 114] |  | A[141] |  |  | Clearance |
| 714 | ap-cl |  |  | 84 | 81 | 24% | name | 100 |  |  |  |  |  | Clearance |
| 715 | p-c3 | g/l | g/l | 15252 | 8809 | 95% | name+unit+values | 0.05 | [0.75, 0.87, 0.95, 1.03, 1.1, 1.18, 1.26, 1.36, 1.5] | AF[0.73,1.46] AM[0.73,1.45] MF[0.71,1.41] MM[0.71,1.41] | N[1418];A[2814];L[327];H[357] | P -Komplementti C3 | Plasma |  |
| 716 | p-c3 |  |  | 757 | 655 | 5% | name+values | 9.51 | [0.8, 0.89, 0.96, 1.02, 1.1, 1.15, 1.23, 1.33, 1.48] | AF[0.7,1.39] AM[0.7,1.4] | N[6];A[121];L[7];H[16] | P -Komplementti C3 | Plasma |  |
| 717 | p-c3d |  |  | 15 | 13 | 100% | name | 13.33 |  |  | H[8] |  | Plasma |  |
| 718 | p-c4 | g/l | g/l | 14858 | 8584 | 94% | name+unit+values | 0.23 | [0.1, 0.13, 0.16, 0.18, 0.2, 0.22, 0.24, 0.27, 0.31] | AF[0.12,0.35] AM[0.12,0.35] MF[0.12,0.34] MM[0.12,0.34] | N[1626];A[2235];L[375];H[105] | P -Komplementti C4 | Plasma |  |
| 719 | p-c4 |  |  | 983 | 726 | 6% | name+values | 33.57 | [0.1, 0.14, 0.17, 0.19, 0.2, 0.23, 0.25, 0.28, 0.32] | AF[0.12,0.34] AM[0.12,0.34] | N[9];A[291];L[76];H[12] | P -Komplementti C4 | Plasma |  |
| 720 | p-c4d | mg/l | mg/l | 6 | 6 | 29% | name+unit | 0 |  |  |  |  | Plasma |  |
| 721 | p-c4d |  |  | 15 | 13 | 71% | name | 6.67 |  |  |  |  | Plasma |  |
| 722 | p-cl | mmol/l | mmol/l | 456928 | 58130 | 100% | name+unit+values | 0.01 | [98, 101, 103, 104, 105, 107, 108, 109, 111] | AF[98.17,110.98] AM[98.27,110.97] MF[93.88,112.47] MM[93.59,112.66] | N[228595];A[21642];L[31166];LL[402];H[31980];HH[16] | P -Kloridi | Plasma | Clearance |
| 723 | p-cl: | mmol/l | mmol/l | 616 | 280 | 100% | name+unit+values | 0 | [99, 102, 104, 105, 106, 107, 108, 109, 111] |  | A[100] |  | Plasma |  |
| 724 | p-fe | umol/l | umol/l | 2840 | 1754 | 79% | name+unit+values | 0 | [5.5, 7.7, 9.5, 11.2, 13.2, 14.9, 16.9, 19.4, 23.3] | AF[9,34] AM[9,34] MF[9,34] | A[211];L[584];H[45] |  | Plasma |  |
| 725 | p-fe |  |  | 760 | 564 | 21% | name+values | 35.66 | [5.1, 6.8, 8.6, 10, 12.2, 14, 16.4, 19.5, 23.5] |  | L[162];H[13] |  | Plasma |  |
| 726 | p-fv | % | % | 7244 | 3039 | 96% | name+unit+values | 0.04 | [44, 59, 70, 80, 90, 100, 111, 123, 140] | AF[66.34,139.89] AM[66.09,139.98] MF[65.67,140] MM[66.07,140] | N[1716];A[1556];L[886];H[275] | P -Hyytymistekijä V | Plasma |  |
| 727 | p-fv |  |  | 266 | 235 | 4% | name+values | 40.98 | [69, 81, 89, 96, 101, 105, 112, 120, 134] | AF[73.98,139.22] AM[72.89,139.56] | N[14];A[46];L[7] | P -Hyytymistekijä V | Plasma |  |
| 728 | p-fx | % | % | 932 | 789 | 48% | name+unit+values | 0.32 | [46, 65, 76, 83, 91, 98, 105, 112, 123] | AF[74.73,133.2] AM[75,134] | N[89];A[223];L[81] | P -Hyytymistekijä X | Plasma |  |
| 729 | p-fx |  |  | 997 | 924 | 52% | name+values | 88.06 | [66, 79, 83, 90, 95, 99, 106, 113, 121] | AF[73.19,128.56] AM[75,134] | N[228];A[20] | P -Hyytymistekijä X | Plasma |  |
| 730 | p-k. | mmol/l | mmol/l | 1513 | 743 | 100% | name+unit+values | 0 | [3.5, 3.7, 3.8, 3.9, 4, 4.1, 4.2, 4.4, 4.6] | AF[3.3,4.9] | A[87] |  | Plasma |  |
| 731 | p-k: | mmol/l | mmol/l | 625 | 280 | 100% | name+unit+values | 0 | [3.5, 3.7, 3.9, 4, 4.1, 4.3, 4.5, 4.6, 4.9] |  | A[85] |  | Plasma |  |
| 732 | p-kp | mmol/l | mmol/l | 346 | 110 | 100% | name+unit+values | 0 | [3.4, 3.6, 3.7, 3.8, 3.9, 4, 4.1, 4.3, 4.6] | AF[3.5,4.8] AM[3.5,4.8] | N[299];L[37];H[10] |  | Plasma |  |
| 733 | p-ld | u/l | u/l | 239597 | 53783 | 99% | name+unit+values | 0.04 | [166, 183, 197, 211, 226, 243, 267, 308, 410] | AF[111.81,234.06] AM[112.3,236.76] | N[47600];A[77170];L[287];H[31227] | P -Laktaattidehydrogenaasi | Plasma |  |
| 734 | p-ld |  |  | 3166 | 1810 | 1% | name | 100 |  | AF[110.58,232.52] AM[110.5,231.95] | N[120];A[727];H[30] | P -Laktaattidehydrogenaasi | Plasma |  |
| 735 | p-lh | u/l | u/l | 4926 | 3708 | 81% | name+unit+values | 0 | [2.7, 4, 5, 6, 7.2, 8.7, 11.1, 17, 31] | AF[7.3,55.52] AM[1.7,8.6] | N[418];A[734];L[15];H[54] | P -Luteinisoiva hormoni | Plasma |  |
| 736 | p-lh |  |  | 1128 | 918 | 19% | name+values | 19.15 | [2.8, 4, 5, 6, 7.1, 8.8, 11, 16, 27] | AF[7.7,59] AM[1.7,8.6] | N[25];A[315];L[10];H[8] | P -Luteinisoiva hormoni | Plasma |  |
| 737 | p-ph |  |  | 8494 | 5051 | 100% | name+values | 5.14 | [7.33, 7.35, 7.37, 7.38, 7.39, 7.4, 7.41, 7.43, 7.45] |  | N[1532];A[33] |  | Plasma |  |
| 738 | p-pi | mmol/l | mmol/l | 199521 | 29258 | 99% | name+unit+values | 0 | [0.74, 0.87, 0.96, 1.05, 1.13, 1.22, 1.34, 1.5, 1.78] | AF[0.76,1.41] AM[0.71,1.29] MF[1.18,1.85] MM[1.18,1.83] | N[53414];A[39531];L[10522];H[25642];HH[7] | P -Fosfaatti, epäorgaaninen | Plasma |  |
| 739 | p-pi |  |  | 2778 | 968 | 1% | name | 100 |  | AF[0.76,1.41] AM[0.71,1.31] MF[0.84,1.48] | N[19];A[1107];L[23] | P -Fosfaatti, epäorgaaninen | Plasma |  |
| 740 | p-pp | pmol/l | pmol/l | 96 | 41 | 86% | name+unit | 0 |  |  | N[30];A[19] | P -Haimaperäinen peptidi | Plasma |  |
| 741 | p-pp |  |  | 16 | 13 | 14% | name | 100 |  |  | N[6] | P -Haimaperäinen peptidi | Plasma |  |
| 742 | p-ps | % | % | 1650 | 1581 | 79% | name+unit+values | 0.06 | [65, 77, 83, 90, 96, 101, 109, 116, 130] | AF[57,103] AM[72,139] MF[57,103] | N[20];A[468];L[9];H[18] | P -Proteiini S | Plasma | Basic screening |
| 743 | p-ps |  |  | 443 | 425 | 21% | name+values | 28.67 | [68, 79, 88, 94, 100, 107, 113, 121, 132] | AF[57,103] AM[72,139] | A[119];L[30];H[16] | P -Proteiini S | Plasma | Basic screening |
| 744 | p-se | umol/l | umol/l | 1210 | 608 | 95% | name+unit+values | 0.08 | [0.92, 1.06, 1.16, 1.24, 1.31, 1.38, 1.46, 1.55, 1.7] | AF[0.66,1.52] AM[0.64,1.52] | N[293];A[198];H[219] | P -Seleeni | Plasma |  |
| 745 | p-se |  |  | 58 | 48 | 5% | name | 43.1 |  | AF[0.75,1.52] |  | P -Seleeni | Plasma |  |
| 746 | p-zn | umol/l | umol/l | 4140 | 2587 | 93% | name+unit+values | 0.19 | [8.6, 9.6, 10.3, 11, 11.7, 12.1, 13, 14, 15.8] | AF[9.27,20.71] AM[10.94,23.18] | N[1306];A[718];L[167];H[66] | P -Sinkki | Plasma |  |
| 747 | p-zn |  |  | 296 | 244 | 7% | name+values | 32.43 | [7.5, 9, 10, 11, 11.6, 12, 12.5, 13, 14.1] | AF[9.29,21.2] AM[11.06,23.46] | N[35];A[52];L[6] | P -Sinkki | Plasma |  |
| 748 | pf-c4 | g/l | g/l | 131 | 116 | 70% | name+unit+values | 2.29 | [0.02, 0.03, 0.04, 0.05, 0.06, 0.08, 0.08, 0.1, 0.12] |  |  | Pf-Komplementti C4 | Pleural fluid |  |
| 749 | pf-c4 |  |  | 55 | 51 | 30% | name | 87.27 |  |  |  | Pf-Komplementti C4 | Pleural fluid |  |
| 750 | pf-ph | ph | ph | 29 | 20 | 1% | name+unit | 0 |  |  |  |  | Pleural fluid |  |
| 751 | pf-ph |  |  | 2812 | 2212 | 99% | name+values | 9.07 | [7.2, 7.31, 7.39, 7.4, 7.44, 7.48, 7.5, 7.51, 7.57] |  | N[349];A[171];L[46];LL[6] |  | Pleural fluid |  |

