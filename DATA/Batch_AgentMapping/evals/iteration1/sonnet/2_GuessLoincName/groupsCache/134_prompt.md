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
Here is group 134 of the table. Write the LOINC Long Common Name for every row.

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3775 | as-prot | g/l | g/l | 1040 | 799 | 72% | name+unit+values | 0.1 | [7.1, 11.9, 16.6, 23.6, 28, 32.6, 36.5, 39.3, 44] | AF[0,30] AM[0,30] | N[262];A[179] | As-Proteiini | Ascitic fluid |  |
| 3776 | as-prot |  |  | 409 | 302 | 28% | name | 83.62 |  | AF[,30] AM[0,30] | N[148];A[9] | As-Proteiini | Ascitic fluid |  |
| 3777 | cu-prot | g | g | 34 | 29 | 36% | name+unit | 0 |  |  |  | cU-Proteiini | Collected urine |  |
| 3778 | cu-prot |  |  | 42 | 30 | 45% | name | 100 |  |  |  | cU-Proteiini | Collected urine |  |
| 3779 | du-prot | g | g/24h | 6031 | 2567 | 27% | name+unit+values | 0.96 | [0.12, 0.2, 0.34, 0.5, 0.8, 1.19, 1.7, 2.52, 4.11] | AF[0.01,0.1] AM[0.02,0.1] | N[55];A[5251];H[131] | dU-Proteiini | 24-hour urine |  |
| 3780 | du-prot | g/24h | g/24h | 147 | 98 | 1% | name+unit+values | 0 | [0.09, 0.14, 0.19, 0.25, 0.47, 0.78, 1.02, 1.66, 2.9] |  | A[48];H[63] | dU-Proteiini | 24-hour urine |  |
| 3781 | du-prot | mg | mg | 11113 | 4279 | 49% | name+unit+values | 0 | [99, 153, 252, 412, 652, 1007, 1580, 2523, 4354] | AF[0,126.09] AM[0,124.97] | N[217];A[7283];H[2015];HH[29] | dU-Proteiini | 24-hour urine |  |
| 3782 | du-prot | mg/24h | mg/24h | 204 | 97 | 1% | name+unit+values | 0 | [78, 113, 237, 384, 598, 968, 1308, 1719, 3427] | AF[0,103.33] AM[0,125] | N[13];A[132];H[22] | dU-Proteiini | 24-hour urine |  |
| 3783 | du-prot |  |  | 4980 | 2574 | 22% | name | 100 |  | AF[0,90.28] AM[0,85.96] | N[314];A[735];H[53] | dU-Proteiini | 24-hour urine |  |
| 3784 | du-prot-fr |  |  | 9283 | 4484 | 100% | name | 100 |  |  | N[1345];A[132] | dU-Proteiini, fraktiot | 24-hour urine | Fractions |
| 3785 | du-prot. | mg | mg/24h | 1702 | 1075 | 83% | name+unit+values | 0 | [130, 172, 216, 289, 419, 600, 954, 1630, 3350] | AF[0,148.35] AM[0,149.05] | N[199];A[111];H[1366] |  | 24-hour urine |  |
| 3786 | l-prom | % | % | 11801 | 3690 | 100% | name+unit+values | 0 | [0, 0, 0, 0, 0, 0, 0, 0, 1] | AF[0,0] AM[0,0] MF[,0] | N[118];A[1147];H[150] |  | Leukocyte |  |
| 3787 | l-prom |  |  | 45 | 42 | 0% | name | 100 |  |  | N[13] |  | Leukocyte |  |
| 3788 | li-prot | g/l | g/l | 233 | 206 | 1% | name+unit+values | 0 | [0.25, 0.29, 0.33, 0.36, 0.4, 0.48, 0.54, 0.64, 1.03] |  | A[100] | Li-Proteiini | Cerebrospinal fluid |  |
| 3789 | li-prot | mg/l | mg/l | 16561 | 12108 | 94% | name+unit+values | 0.1 | [215, 270, 315, 357, 400, 453, 526, 637, 920] | AF[203.88,535.59] AM[214.77,550.81] MF[157.64,461.72] MM[155.38,458.5] | N[2823];A[4241];L[272];H[991] | Li-Proteiini | Cerebrospinal fluid |  |
| 3790 | li-prot |  |  | 769 | 675 | 4% | name+values | 56.44 | [242, 288, 330, 371, 408, 435, 507, 593, 790] | AF[173.03,516.85] AM[179.23,533.82] | N[9];A[136];L[9];H[23] | Li-Proteiini | Cerebrospinal fluid |  |
| 3791 | li-prot-fr |  |  | 83 | 74 | 100% | name | 100 |  |  | N[10];A[50] | Li-Proteiini, fraktiot | Cerebrospinal fluid | Fractions |
| 3792 | pd-prot | g/l | g/l | 718 | 137 | 87% | name+unit+values | 0.56 | [0.38, 0.5, 0.65, 0.82, 1.12, 1.57, 2.5, 2.9, 3.8] |  | A[198] | Pd-Proteiini | Peritoneal dialysis fluid |  |
| 3793 | pd-prot |  |  | 103 | 42 | 13% | name | 100 |  |  | N[16] | Pd-Proteiini | Peritoneal dialysis fluid |  |
| 3794 | pf-prot | g/l | g/l | 7977 | 5585 | 89% | name+unit+values | 0.13 | [17, 22.3, 27, 31, 35, 38, 41, 44.3, 48] | AF[0,30] AM[0,30] | N[1531];A[2014];H[145] | Pf-Proteiini | Pleural fluid |  |
| 3795 | pf-prot |  |  | 988 | 843 | 11% | name+values | 79.66 | [15.9, 19, 22.9, 27.3, 32, 37, 40.7, 44, 47.7] | AF[0,30] AM[0,30] | N[309];A[15] | Pf-Proteiini | Pleural fluid |  |
| 3796 | s-prog | nmol/l | nmol/l | 4601 | 3131 | 91% | name+unit+values | 0 | [1.4, 8.1, 20.3, 27.7, 35, 41.3, 49.7, 61.4, 82.8] |  | N[861];A[35] | S -Progesteroni | Serum |  |
| 3797 | s-prog |  |  | 431 | 378 | 9% | name+values | 65.43 | [0.5, 1.6, 4.1, 12.9, 23.9, 29.6, 35.9, 45, 52.9] |  | N[18];A[7] | S -Progesteroni | Serum |  |
| 3798 | s-prot | g/l | g/l | 100543 | 37983 | 99% | name+unit+values | 0.01 | [57, 61, 63, 65, 67, 69, 70.8, 73, 76.3] | AF[62,78.12] AM[62,78.15] MF[62.12,78.33] | N[19652];A[21929];L[6656];LL[9];H[1901] | S -Proteiini | Serum |  |
| 3799 | s-prot |  |  | 1113 | 681 | 1% | name | 100 |  | AF[62,78] AM[62,78] | N[14];A[174] | S -Proteiini | Serum |  |
| 3800 | s-prot-fr |  |  | 73748 | 29952 | 100% | name | 99.99 |  |  | N[11366];A[935] | S -Proteiini, fraktiot | Serum | Fractions |
| 3801 | sy-prot | g/l | g/l | 809 | 687 | 49% | name+unit+values | 1.36 | [28, 33, 36, 39, 41, 44, 47, 50, 54] | AF[11.49,27.97] AM[11.48,27.38] | N[12];A[659];H[25] | Sy-Proteiini | Synovial fluid |  |
| 3802 | sy-prot |  |  | 830 | 700 | 51% | name+values | 87.95 | [26, 31, 32, 34.7, 36.5, 38.5, 41, 45, 47] | AF[12.36,27.27] AM[10.08,29.58] | N[156];A[77];H[11] | Sy-Proteiini | Synovial fluid |  |
| 3803 | u-prot | g/l | g/l | 13346 | 3457 | 24% | name+unit+values | 2.44 | [0.06, 0.09, 0.1, 0.12, 0.2, 0.23, 0.4, 0.6, 1.1] | AF[0,0.1] AM[0,0.12] MF[0,0.1] MM[0,0.1] | N[336];A[8488];H[154] | U -Proteiini | Urine |  |
| 3804 | u-prot | mg/l | mg/l | 18972 | 5770 | 34% | name+unit+values | 0 | [1, 57, 79, 99, 123, 155, 205, 310, 743] | AF[0,171.62] AM[0,165.92] MF[0,170.38] MM[0,175.17] | N[4583];A[3933];H[3093];HH[36] | U -Proteiini | Urine |  |
| 3805 | u-prot |  |  | 22982 | 9501 | 42% | name | 100 |  | AF[0,43.37] AM[0,43.19] MF[0,133.9] MM[0,163.82] | N[4245];A[85] | U -Proteiini | Urine |  |
| 3806 | u-prot-fr |  |  | 4807 | 4031 | 100% | name | 100 |  |  | N[283];A[27] | U -Proteiini, fraktiot | Urine | Fractions |
| 3807 | u-prot-o |  |  | 409494 | 139744 | 100% | name+values | 91.69 | [0, 0, 1, 1, 1, 1, 1, 2, 2] |  | N[147130];A[21776] | U -Proteiini (kval) | Urine | Qualitative test (also semi-quantitative) |
| 3808 | u-prot-o. |  |  | 25728 | 11456 | 100% | name | 99.96 |  |  | N[6955] |  | Urine |  |

