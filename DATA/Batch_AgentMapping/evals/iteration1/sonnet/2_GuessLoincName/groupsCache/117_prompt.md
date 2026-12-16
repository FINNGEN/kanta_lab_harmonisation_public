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
Here is group 117 of the table. Write the LOINC Long Common Name for every row.

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3239 | -tffesat | % | % | 61 | 54 | 100% | name+unit | 0 |  |  | A[8] |  |  |  |
| 3240 | -trfe-sa | % | % | 262 | 147 | 100% | name+unit+values | 0 | [7, 11, 14, 17, 19, 22, 27, 32, 41] | AF[15,50] AM[15,50] | N[32];A[93] |  |  |  |
| 3241 | -trfesat | % | % | 63344 | 27750 | 99% | name+unit+values | 0.04 | [9, 13.1, 17, 20, 23, 26, 30, 34, 42] | AF[14.89,50.74] AM[14.92,50.95] MF[14.95,49.85] MM[14.89,49.75] | N[12109];A[5306];L[4069];H[1099] | -Transferriinin rautakyllästeisyys |  |  |
| 3242 | -trfesat |  |  | 728 | 625 | 1% | name | 100 |  | AF[15,50] AM[14.98,50.15] | N[71];A[41] | -Transferriinin rautakyllästeisyys |  |  |
| 3243 | fb-folaat | nmol/l | nmol/l | 2987 | 2572 | 84% | name+unit+values | 0.03 | [138, 182, 234, 297, 359, 419, 481, 547, 647] | AF[204.17,] AM[218.1,] | N[156];A[10];L[13] | fB-Folaatti | Fasting blood; Foreign body / implant |  |
| 3244 | fb-folaat |  |  | 581 | 533 | 16% | name+values | 54.04 | [233, 280, 323, 359, 386, 419, 470, 544, 641] |  | N[255];A[9] | fB-Folaatti | Fasting blood; Foreign body / implant |  |
| 3245 | fb-folaatti | nmol/l | nmol/l | 43 | 42 | 100% | name+unit | 0 |  |  |  |  | Fasting blood; Foreign body / implant |  |
| 3246 | fb-folat | nmol/l | nmol/l | 247 | 218 | 96% | name+unit+values | 0 | [116, 141, 164, 203, 256, 338, 384, 444, 579] | AF[150,] AM[150,] | N[247] |  | Fasting blood; Foreign body / implant |  |
| 3247 | fb-folat |  |  | 11 | 11 | 4% | name | 100 |  |  | N[11] |  | Fasting blood; Foreign body / implant |  |
| 3248 | fe-folaat | nmol/l | nmol/l | 103929 | 69609 | 83% | name+unit+values | 0.17 | [342, 435, 540, 687.5, 910, 1220, 1518, 1799, 2234] | AF[590.87,1839.34] AM[591.38,1839.69] MF[550.13,1751.65] MM[712.6,1972] | N[4382];A[11569];AA[48];L[352];H[2593];HH[166] | fE-Folaatti | Fasting erythrocyte |  |
| 3249 | fe-folaat |  |  | 21403 | 15148 | 17% | name | 100 |  | AF[686.51,1993.85] AM[705.11,2018.13] | N[572];A[1646];L[43];H[121];HH[26] | fE-Folaatti | Fasting erythrocyte |  |
| 3250 | fe-folaatt | nmol/l | nmol/l | 173 | 154 | 100% | name+unit+values | 0 | [1045, 1127, 1208, 1331, 1453, 1567, 1823, 2041, 2545] |  | A[34] |  | Fasting erythrocyte |  |
| 3251 | fe-folaatti | nmol/l | nmol/l | 15 | 14 | 100% | name+unit | 0 |  | AF[208,972] |  |  | Fasting erythrocyte |  |
| 3252 | fe-folat | nmol/l | nmol/l | 71 | 56 | 100% | name+unit | 0 |  | AF[283.89,1390.42] AM[284,1388] | N[58];A[13] |  | Fasting erythrocyte |  |
| 3253 | fp-folaat | nmol/l | nmol/l | 855 | 701 | 97% | name+unit+values | 0 | [7.5, 10.4, 12.6, 14.9, 18.1, 22, 28.5, 36, 45.4] | AF[8.42,41] AM[8.13,40.8] | N[39];A[270] | fP-Folaatti | Fasting plasma |  |
| 3254 | fp-folaat |  |  | 25 | 24 | 3% | name | 100 |  |  |  | fP-Folaatti | Fasting plasma |  |
| 3255 | fp-tffesat | % | % | 1121 | 322 | 98% | name+unit+values | 0 | [11, 15, 20, 24, 27, 30, 33, 38, 45] |  |  |  | Fasting plasma |  |
| 3256 | fp-tffesat |  |  | 28 | 19 | 2% | name | 100 |  |  |  |  | Fasting plasma |  |
| 3257 | fp-trfe-sa | % | % | 1262 | 658 | 84% | name+unit+values | 0 | [11, 14, 17, 20, 22, 25, 28, 32, 38] | AF[17,50] AM[17,50] | A[396] |  | Fasting plasma |  |
| 3258 | fp-trfe-sa |  |  | 234 | 97 | 16% | name+values | 51.28 | [5, 8, 11, 12, 13, 15, 17, 21, 40] |  | A[88] |  | Fasting plasma |  |
| 3259 | fp-trfesat | % | % | 98266 | 35128 | 98% | name+unit+values | 0.03 | [9, 13, 16, 19, 22, 25, 28, 33, 40] | AF[16.86,51.9] AM[16.84,51.86] MF[16.9,51.86] MM[16.82,51.72] | N[31921];A[12114];L[17265];H[2123] |  | Fasting plasma |  |
| 3260 | fp-trfesat |  |  | 2401 | 1942 | 2% | name | 100 |  | AF[16.52,51.52] AM[16.04,51.04] | N[23] |  | Fasting plasma |  |
| 3261 | fs-folaat | nmol/l | nmol/l | 222038 | 131118 | 93% | name+unit+values | 0.05 | [7.4, 9.6, 11.7, 14, 16.9, 20.8, 26.1, 33.5, 43.6] | AF[7.24,138.42] AM[7.22,64.45] MF[7.16,40.68] MM[7.23,40.48] | N[82438];A[13733];L[8108];H[777];HH[10] | fS-Folaatti | Fasting serum |  |
| 3262 | fs-folaat |  |  | 16017 | 12769 | 7% | name | 100 |  | AF[7.59,413.62] AM[7.54,43.59] MF[7.64,41.68] MM[7.61,40] | N[5944];A[1519];L[981];H[171] | fS-Folaatti | Fasting serum |  |
| 3263 | fs-folaatti | nmol/l | nmol/l | 12083 | 10199 | 91% | name+unit+values | 0 | [6.9, 8.9, 11, 13.4, 16.6, 21, 27.7, 36.8, 48.5] | AF[7.24,43.29] AM[7.27,44.15] | N[5521];A[911];L[426] |  | Fasting serum |  |
| 3264 | fs-folaatti |  |  | 1244 | 1084 | 9% | name | 100 |  | AF[7.41,] AM[7.39,] | N[256];A[252] |  | Fasting serum |  |
| 3265 | fs-tffesat | % | % | 26 | 25 | 100% | name+unit | 0 |  |  | L[10] |  | Fasting serum |  |
| 3266 | fs-trfesat | % | % | 1915 | 1017 | 14% | name+unit+values | 0 | [7, 11, 14, 17, 20, 23, 27, 32, 39] | AF[16.8,51.94] AM[17,52] | A[7];L[67];H[11] |  | Fasting serum |  |
| 3267 | fs-trfesat | osuus | ratio | 11503 | 5198 | 81% | name+unit+values | 0 | [0.09, 0.13, 0.16, 0.19, 0.22, 0.25, 0.29, 0.34, 0.42] | AF[0.15,0.45] AM[0.15,0.45] MF[0.15,0.45] MM[0.15,0.45] | N[202];A[3842];L[46] |  | Fasting serum |  |
| 3268 | fs-trfesat |  |  | 692 | 439 | 5% | name | 100 |  | AF[0.15,0.45] AM[0.15,0.45] | A[143] |  | Fasting serum |  |
| 3269 | p-tffesat | % | % | 2969 | 1611 | 94% | name+unit+values | 0 | [9, 13, 16, 19, 22, 25, 29, 33, 40] | AF[12,61] AM[14,59] | A[216];L[395];H[41] |  | Plasma |  |
| 3270 | p-tffesat |  |  | 176 | 113 | 6% | name | 75 |  |  |  |  | Plasma |  |
| 3271 | tffesat | % | % | 3996 | 2697 | 87% | name+unit+values | 0 | [7.7, 10.9, 14, 17, 19.8, 22.9, 26.3, 30.6, 37.1] |  |  |  |  |  |
| 3272 | tffesat |  |  | 575 | 442 | 13% | name | 100 |  |  |  |  |  |  |
| 3273 | transf-sat | % | % | 1644 | 689 | 99% | name+unit+values | 0 | [9, 12, 15, 18, 21, 23, 26, 31, 37] | AF[15,50] AM[15,50] | A[504] |  |  |  |
| 3274 | transf-sat |  |  | 21 | 20 | 1% | name | 9.52 |  | AF[15,50] | A[12] |  |  |  |
| 3275 | trfesat | % | % | 140 | 103 | 100% | name+unit+values | 0 | [6.6, 12, 17, 21.5, 25, 29, 33, 39.7, 44.2] |  | N[52];L[21];H[7] |  |  |  |

