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
Here is group 123 of the table. Write the LOINC Long Common Name for every row.

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3433 | alfa-1 | g/l | g/l | 1630 | 744 | 100% | name+unit+values | 0 | [1.5, 2, 2.3, 2.5, 2.7, 2.8, 3, 3.3, 3.8] |  | A[59] |  |  |  |
| 3434 | alfa-2 | g/l | g/l | 1634 | 745 | 100% | name+unit+values | 0 | [5.2, 5.8, 6.2, 6.5, 6.8, 7.1, 7.5, 8, 8.8] |  | A[177] |  |  |  |
| 3435 | am-afp | u/ml | u/ml | 79 | 75 | 100% | name+unit+values | 1.27 | [3424, 5376, 7839, 9860, 10490, 11800, 13960, 16480, 18820] |  |  | Am-Alfa-1-fetoproteiini | Amniotic fluid |  |
| 3436 | b-muut | e9/l | e9/l | 3089 | 2107 | 100% | name+unit+values | 0 | [0.3, 0.3, 0.4, 0.4, 0.5, 0.5, 0.6, 0.7, 0.8] |  | N[3089] |  | Blood |  |
| 3437 | e-akantos | % | % | 65 | 57 | 84% | name+unit | 0 |  |  | N[15] |  | Erythrocyte |  |
| 3438 | fp-afos | u/l | u/l | 595 | 339 | 100% | name+unit+values | 0 | [48, 55, 60, 64, 68, 74, 82, 90, 106] |  | A[71] |  | Fasting plasma |  |
| 3439 | fp-alat | u/l | u/l | 1830 | 732 | 100% | name+unit+values | 0 | [15, 17, 20, 22, 25, 29, 35, 42, 58] |  | A[363] |  | Fasting plasma |  |
| 3440 | p-afos | u/l | u/l | 2824237 | 327096 | 99% | name+unit+values | 0.01 | [49, 57, 64, 70, 77, 85, 95, 111, 150] | AF[35,105.01] AM[35.01,105.09] MF[39.52,138.06] MM[59.94,336.21] | N[587189];A[455675];L[10753];H[205274] | P -Alkalinen fosfataasi | Plasma |  |
| 3441 | p-afos |  |  | 30127 | 16070 | 1% | name | 100 |  | AF[35,105] AM[35,105] | N[374];A[3636];L[16];H[29] | P -Alkalinen fosfataasi | Plasma |  |
| 3442 | p-alat | u/l | u/l | 5213295 | 428778 | 97% | name+unit+values | 0.01 | [13, 16, 19, 21, 24, 28, 33, 41, 60] | AF[2.18,35.47] AM[2.22,50.93] MF[3.97,39.33] MM[2.82,41.95] | N[1194494];A[658430];AA[345];L[1125];H[368870];HH[192] | P -Alaniiniaminotransferaasi | Plasma |  |
| 3443 | p-alat |  |  | 149071 | 64729 | 3% | name | 100 |  | AF[2.93,35.16] AM[2.51,50.33] MF[2,39.49] MM[2.8,41.01] | N[31679];A[5797];H[46] | P -Alaniiniaminotransferaasi | Plasma |  |
| 3444 | p-alat. | u/l | u/l | 896 | 626 | 99% | name+unit+values | 0 | [12, 15, 18, 20, 22, 25, 29, 36, 47] |  | A[125] |  | Plasma |  |
| 3445 | p-alat. |  |  | 10 | 8 | 1% | name | 100 |  |  |  |  | Plasma |  |
| 3446 | p-asat | u/l | u/l | 493773 | 147005 | 97% | name+unit+values | 0.01 | [17, 20, 22, 24, 27, 30, 35, 45, 70] | AF[14.88,35] AM[14.88,44.99] MF[14.87,47.95] MM[15,49.21] | N[98292];A[95902];L[8753];H[32318] | P -Aspartaattiaminotransferaasi | Plasma |  |
| 3447 | p-asat |  |  | 15407 | 7872 | 3% | name | 100 |  | AF[14.86,35] AM[14.91,45] MF[,42.5] MM[15,47.06] | N[477];A[1963];L[603];H[55] | P -Aspartaattiaminotransferaasi | Plasma |  |
| 3448 | ph(akt) | ph | ph | 16095 | 6589 | 98% | name+unit+values | 0 | [7.34, 7.36, 7.37, 7.38, 7.39, 7.4, 7.41, 7.42, 7.44] |  | N[776] |  |  |  |
| 3449 | s-afluu | % | % | 94 | 86 | 51% | name+unit+values | 0 | [10.6, 14.1, 19.7, 22.6, 25.3, 32.8, 35.7, 42.1, 46.1] | AF[20,72.86] | A[17];L[17] |  | Serum |  |
| 3450 | s-afluust | u/l | u/l | 3154 | 2531 | 85% | name+unit+values | 0 | [24, 31, 37, 43, 50, 57, 66, 81, 110] | AF[0,69] AM[0,69] | N[905];A[407];H[445] |  | Serum |  |
| 3451 | s-afluust |  |  | 553 | 520 | 15% | name+values | 67.81 | [23, 29, 36, 42, 49, 58, 65, 77, 92] | AF[,69] AM[,69] | N[139];A[17];H[31] |  | Serum |  |
| 3452 | s-afos | iu/l | iu/l | 240 | 188 | 0% | name+unit+values | 0 | [47, 54, 59, 65, 70, 76, 84, 97, 129] |  | N[240] | S -Alkalinen fosfataasi | Serum |  |
| 3453 | s-afos | u/l | u/l | 72425 | 47232 | 98% | name+unit+values | 0 | [49, 57, 63, 69, 75, 81, 90, 103, 128] | AF[35,105] AM[35,105.01] MF[68.33,212.33] | N[26003];A[3763];L[664];H[9192] | S -Alkalinen fosfataasi | Serum |  |
| 3454 | s-afos |  |  | 1161 | 1028 | 2% | name+values | 43.41 | [69, 105, 115, 124, 134, 142, 154, 180, 245] | AF[35.22,106.48] AM[35,105] | N[70];A[244];L[104];H[150] | S -Alkalinen fosfataasi | Serum |  |
| 3455 | s-afp | u/ml | u/ml | 19371 | 6352 | 74% | name+unit+values | 1.2 | [1.8, 2.1, 2.6, 3, 3.6, 4.3, 5.6, 7.8, 22.2] | AF[0,7.38] AM[0,7.67] MF[0,7.99] MM[0,8.49] | N[5339];A[2053];H[1600] | S -Alfa-1-fetoproteiini | Serum |  |
| 3456 | s-afp | ug/l | ug/l | 2638 | 984 | 10% | name+unit+values | 0.19 | [2, 2, 3, 4, 4, 5, 7, 10, 20] | AF[0,8] AM[0,8] | N[92];A[617];H[32] | S -Alfa-1-fetoproteiini | Serum |  |
| 3457 | s-afp/d | u/ml | u/ml | 236 | 232 | 83% | name+unit+values | 0 | [15.1, 17.2, 19.4, 21.7, 23.7, 26.2, 29.3, 33.2, 39.4] |  | N[76] |  | Serum |  |
| 3458 | s-alat | iu/l | iu/l | 251 | 195 | 0% | name+unit+values | 0 | [13, 16, 17, 20, 22, 24, 28, 34, 56] |  | N[251] | S -Alaniiniaminotransferaasi | Serum |  |
| 3459 | s-alat | u/l | u/l | 367414 | 137876 | 99% | name+unit+values | 0 | [14, 17, 20, 23, 26, 30, 35, 43, 57] | AF[4.39,35.11] AM[3.02,50] MF[7.39,35.77] MM[,49.39] | N[114134];A[3924];L[211];H[69154] | S -Alaniiniaminotransferaasi | Serum |  |
| 3460 | s-alat |  |  | 4778 | 3825 | 1% | name+values | 83.76 | [14, 17, 21, 24, 27, 33, 40, 48, 67] | AF[3.33,35.1] AM[4.88,50] MF[,35] | N[590];A[125];L[40];H[34] | S -Alaniiniaminotransferaasi | Serum |  |
| 3461 | s-alfa-1 | g/l | g/l | 32809 | 14291 | 100% | name+unit+values | 0 | [2.1, 2.4, 2.6, 2.7, 2.9, 3, 3.2, 3.5, 4.1] | AF[2,4.77] AM[2.02,4.83] MF[2.1,5] | N[14715];A[1297];L[404];H[629] |  | Serum |  |
| 3462 | s-alfa-1 |  |  | 57 | 55 | 0% | name | 100 |  | AM[2.1,5] | N[14] |  | Serum |  |
| 3463 | s-alfa-2 | g/l | g/l | 32747 | 14235 | 100% | name+unit+values | 0 | [5.5, 6, 6.3, 6.7, 7, 7.4, 7.8, 8.4, 9.3] | AF[4.73,10.22] AM[4.72,10.27] MF[4.7,10.5] | N[14567];A[1348];L[381];H[730] |  | Serum |  |
| 3464 | s-alfa-2 |  |  | 57 | 55 | 0% | name | 100 |  | AM[4.7,10.5] | N[14] |  | Serum |  |
| 3465 | s-alfa2 | g/l | g/l | 1839 | 1023 | 95% | name+unit+values | 0 | [5.7, 6.3, 6.7, 7, 7.3, 7.6, 8.1, 8.6, 9.4] | AF[2.64,7.87] AM[2.41,7.92] | N[216];A[644] |  | Serum |  |
| 3466 | s-asat | iu/l | iu/l | 247 | 190 | 1% | name+unit+values | 0 | [18, 20, 22, 24, 25, 27, 30, 34, 42] |  | N[247] | S -Aspartaattiaminotransferaasi | Serum |  |
| 3467 | s-asat | u/l | u/l | 24809 | 16379 | 98% | name+unit+values | 0 | [18, 21, 23, 25, 27, 29, 33, 38, 50] | AF[14.99,35] AM[14.97,44.99] MF[15,36.58] | N[5802];A[573];L[358];H[3771] | S -Aspartaattiaminotransferaasi | Serum |  |
| 3468 | s-asat |  |  | 206 | 190 | 1% | name+values | 66.02 | [18, 19, 22, 24, 24, 26, 29, 35, 47] | AF[15,35] | N[52];L[13] | S -Aspartaattiaminotransferaasi | Serum |  |
| 3469 | s-ca(akt) | mmol/l | mmol/l | 98737 | 23109 | 99% | name+unit+values | 0.52 | [1.11, 1.16, 1.18, 1.2, 1.22, 1.24, 1.25, 1.27, 1.31] | AF[1.19,1.34] AM[1.19,1.34] MF[1.19,1.34] MM[1.19,1.34] | N[621];A[37144] |  | Serum |  |
| 3470 | s-ca(akt) |  |  | 1035 | 762 | 1% | name | 100 |  | AF[1.18,1.33] AM[1.18,1.33] | A[22] |  | Serum |  |
| 3471 | s-ca-akt | mmol/l | mmol/l | 5289 | 2755 | 100% | name+unit+values | 0 | [1.17, 1.2, 1.21, 1.23, 1.24, 1.25, 1.26, 1.28, 1.32] | AF[1,1.5] AM[1,1.5] | A[54] |  | Serum |  |
| 3472 | s-ca-akt |  |  | 15 | 14 | 0% | name | 100 |  | AM[1,1.5] |  |  | Serum |  |
| 3473 | s-luust | u/l | u/l | 101 | 92 | 100% | name+unit+values | 0 | [20, 24, 26.8, 32.9, 38.4, 41.8, 48.2, 52.9, 63.7] |  | H[8] |  | Serum |  |
| 3474 | s-olants | nmol/l | nmol/l | 4375 | 1714 | 87% | name+unit+values | 0.07 | [53, 75, 97, 119, 142, 166, 195, 235, 289] | AF[63.12,253.68] AM[59.05,240.92] | N[815];A[776];L[206];H[239] | S -Olantsapiini | Serum |  |
| 3475 | s-olants |  |  | 647 | 391 | 13% | name+values | 34.47 | [61, 87, 114, 135, 159, 188, 219, 262, 324] | AF[63.79,255.95] AM[64.74,258.95] | N[27];A[184];L[21];H[40] | S -Olantsapiini | Serum |  |
| 3476 | s-ph(akt) | ph | ph | 116414 | 29619 | 99% | name+unit+values | 0.44 | [7.34, 7.36, 7.38, 7.39, 7.4, 7.41, 7.42, 7.43, 7.45] |  | N[1883] |  | Serum |  |
| 3477 | s-ph(akt) |  |  | 1357 | 1036 | 1% | name | 100 |  |  | N[10] |  | Serum |  |

