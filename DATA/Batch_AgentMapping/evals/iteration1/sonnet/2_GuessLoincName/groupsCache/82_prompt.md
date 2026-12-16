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
Here is group 82 of the table. Write the LOINC Long Common Name for every row.

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2259 | ab-hbo2 | % | % | 323634 | 30441 | 100% | name+unit+values | 0 | [90.7, 93, 94, 95, 95.5, 96, 97, 97, 98] | AF[94,98] AM[94,98] MF[94,98] MM[94,98] | N[163379];A[6366];L[78133];H[25017] | aB-Oksihemoglobiini | Arterial blood |  |
| 2260 | ab-hbo2 |  |  | 331 | 276 | 0% | name | 94.56 |  | AF[94,98] | N[83] | aB-Oksihemoglobiini | Arterial blood |  |
| 2261 | ab-o2hb | % | % | 1876 | 624 | 96% | name+unit+values | 3.36 | [88.5, 90.9, 92.3, 93.3, 94, 94.7, 95.5, 96.1, 96.8] | AM[95,100] | A[1151] |  | Arterial blood |  |
| 2262 | ab-o2hb |  |  | 76 | 66 | 4% | name | 100 |  | AM[95,100] |  |  | Arterial blood |  |
| 2263 | ab-pco2 | kpa | kpa | 429283 | 52761 | 98% | name+unit+values | 0 | [4.1, 4.5, 4.7, 5, 5.2, 5.4, 5.6, 5.9, 6.5] | AF[4.5,6] AM[4.5,6] MF[4.59,6] MM[4.59,6] | N[181931];A[51222];L[57712];LL[190];H[49515];HH[1490] | aB-Hiilidioksidiosapaine | Arterial blood |  |
| 2264 | ab-pco2 |  |  | 10305 | 2806 | 2% | name | 100 |  | AF[4.5,6] AM[4.5,6] MM[4.5,6] | N[50];A[3180] | aB-Hiilidioksidiosapaine | Arterial blood |  |
| 2265 | ab-pco2(t) | kpa | kpa | 5147 | 1547 | 98% | name+unit+values | 0 | [3.8, 4.2, 4.53, 4.8, 5, 5.3, 5.6, 6.1, 7.1] | AF[4.53,6] AM[4.54,6] | A[2480] |  | Arterial blood |  |
| 2266 | ab-ph(t) |  |  | 5275 | 1584 | 100% | name+values | 1.73 | [7.31, 7.37, 7.4, 7.42, 7.43, 7.45, 7.46, 7.48, 7.5] | AF[7.35,7.45] AM[7.35,7.45] | A[2407] |  | Arterial blood |  |
| 2267 | ab-po2 | kpa | kpa | 428650 | 52730 | 98% | name+unit+values | 0 | [8.1, 9.1, 9.9, 10.6, 11.4, 12.5, 13.8, 16.2, 21.6] | AF[9.75,12.8] AM[9.68,12.74] MF[11.95,13.98] MM[11.98,14] | N[105565];A[91960];L[63015];LL[1531];H[121832];HH[387] | aB-Happiosapaine | Arterial blood |  |
| 2268 | ab-po2 |  |  | 10304 | 2816 | 2% | name | 100 |  | AF[10.91,12.98] AM[10.93,12.98] MM[10.98,13] | N[56];A[7019] | aB-Happiosapaine | Arterial blood |  |
| 2269 | ab-po2(t) | kpa | kpa | 5149 | 1547 | 98% | name+unit+values | 0 | [7.6, 8.6, 9.3, 9.9, 10.5, 11.2, 12, 13.1, 15.1] | AF[11.05,14.21] AM[11.06,14.16] | A[3499] |  | Arterial blood |  |
| 2270 | ab-to2c | ml/dl | ml/dl | 1861 | 616 | 96% | name+unit+values | 3.39 | [11.3, 11.8, 12.3, 12.9, 13.4, 14.1, 14.9, 16, 17.4] | AM[15.8,25] | A[1414] |  | Arterial blood |  |
| 2271 | ab-to2c |  |  | 76 | 66 | 4% | name | 100 |  | AM[15.8,25] |  |  | Arterial blood |  |
| 2272 | b-pco2 | kpa | kpa | 35552 | 9169 | 97% | name+unit+values | 1.79 | [4.2, 4.5, 4.7, 4.9, 5.1, 5.3, 5.6, 5.9, 6.6] | AF[4.5,6] AM[4.5,6] MF[4.5,6] | A[12569] |  | Blood |  |
| 2273 | b-pco2 |  |  | 1250 | 797 | 3% | name+values | 53.44 | [4.2, 4.5, 4.7, 4.9, 5.1, 5.4, 5.7, 6.2, 6.9] | AF[4.5,6] AM[4.5,6] MM[4.5,6] | A[251] |  | Blood |  |
| 2274 | b-po2 | kpa | kpa | 35845 | 9220 | 97% | name+unit+values | 1.78 | [6.2, 7, 7.6, 8, 8.5, 8.9, 9.5, 10.2, 11.3] | AF[10,14.7] AM[10,14.7] MF[10,14.7] MM[10,14.7] | A[27367] |  | Blood |  |
| 2275 | b-po2 |  |  | 1253 | 797 | 3% | name+values | 53.63 | [6.2, 6.8, 7.2, 7.6, 8, 8.4, 8.9, 9.5, 10.3] | AF[10,14.7] AM[10,14.7] MM[10,14.7] | A[526] |  | Blood |  |
| 2276 | cb-o2hb | % | % | 8903 | 4951 | 99% | name+unit+values | 2.22 | [82.6, 86.5, 88.6, 90.1, 91.1, 92.1, 93.1, 94, 95.1] |  |  |  | Capillary blood |  |
| 2277 | cb-o2hb |  |  | 79 | 72 | 1% | name | 100 |  |  |  |  | Capillary blood |  |
| 2278 | cb-pco2 | kpa | kpa | 124716 | 31008 | 99% | name+unit+values | 0 | [4.2, 4.5, 4.8, 4.93, 5.1, 5.3, 5.6, 5.9, 6.6] | AF[4.51,6.01] AM[4.51,6] MF[4.59,6] MM[4.59,6.01] | N[16884];A[39372];L[3064];H[2640] | cB-Hiilidioksidiosapaine | Capillary blood |  |
| 2279 | cb-pco2 |  |  | 1672 | 1330 | 1% | name | 100 |  | AF[4.5,6] AM[4.5,6] MF[4.5,6] MM[4.51,6.01] | N[68];A[87] | cB-Hiilidioksidiosapaine | Capillary blood |  |
| 2280 | cb-po2 | kpa | kpa | 51879 | 12604 | 98% | name+unit+values | 0 | [6.3, 7, 7.6, 8.2, 8.7, 9.3, 9.9, 10.7, 11.9] | AF[9.58,13.76] AM[9.7,13.74] MF[11.08,13.37] MM[10.96,13.4] | N[5757];A[5097];L[89];LL[93];H[10] | cB-Happiosapaine | Capillary blood |  |
| 2281 | cb-po2 |  |  | 1063 | 892 | 2% | name | 100 |  | AF[9.12,13.96] AM[9.27,13.92] | N[12];A[57] | cB-Happiosapaine | Capillary blood |  |
| 2282 | cb-to2c | % | % | 7533 | 2851 | 45% | name+unit+values | 0 | [11.8, 13.2, 14.2, 15.1, 15.9, 16.8, 17.7, 18.6, 20] |  |  |  | Capillary blood |  |
| 2283 | cb-to2c | ml/dl | ml/dl | 8900 | 4949 | 53% | name+unit+values | 2.22 | [12, 13.5, 14.7, 15.6, 16.5, 17.4, 18.1, 19, 20.2] |  |  |  | Capillary blood |  |
| 2284 | cb-to2c |  |  | 391 | 346 | 2% | name | 100 |  |  |  |  | Capillary blood |  |
| 2285 | mb-pco2 | kpa | kpa | 3447 | 316 | 96% | name+unit+values | 0 | [4.7, 5, 5.2, 5.4, 5.6, 5.88, 6.2, 6.5, 6.74] |  | N[268];A[63];L[12];H[310] |  |  |  |
| 2286 | mb-po2 | kpa | kpa | 3444 | 314 | 96% | name+unit+values | 0 | [4.4, 4.8, 5.3, 6, 9.1, 10.5, 11.5, 12.5, 13.8] |  | A[237];L[591] |  |  |  |
| 2287 | pb-hbo2 | % | % | 50 | 22 | 100% | name+unit | 0 |  |  |  |  |  |  |
| 2288 | ua-pco2 | kpa | kpa | 396 | 383 | 87% | name+unit+values | 0.25 | [5, 5.9, 6.4, 6.8, 7.1, 7.6, 8, 8.4, 9.5] |  | N[62] |  | Umbilical artery blood |  |
| 2289 | ua-pco2 |  |  | 57 | 57 | 13% | name | 17.54 |  |  |  |  | Umbilical artery blood |  |
| 2290 | ua-po2 | kpa | kpa | 385 | 372 | 87% | name+unit+values | 0.26 | [1.9, 2.2, 2.5, 2.8, 3.1, 3.4, 3.7, 4.2, 5] |  | N[61] |  | Umbilical artery blood |  |
| 2291 | ua-po2 |  |  | 60 | 60 | 13% | name | 21.67 |  |  |  |  | Umbilical artery blood |  |
| 2292 | vb-hbo2 | % | % | 36606 | 10881 | 100% | name+unit+values | 0 | [41, 54, 61, 66, 70, 74, 79, 86, 94] | AF[64,80] AM[64,80] MF[64,80] MM[64,80] | N[12702];A[429];L[12820];H[9891] | vB-Oksihemoglobiini | Venous blood |  |
| 2293 | vb-hbo2 |  |  | 46 | 46 | 0% | name | 100 |  |  | N[16] | vB-Oksihemoglobiini | Venous blood |  |
| 2294 | vb-o2hb | % | % | 802 | 114 | 97% | name+unit+values | 2.99 | [54.6, 58.8, 61.4, 64.4, 67.3, 69.6, 71.5, 74.9, 79.4] |  | A[395] |  | Venous blood |  |
| 2295 | vb-o2hb |  |  | 26 | 15 | 3% | name | 100 |  |  |  |  | Venous blood |  |
| 2296 | vb-pco2 | kpa | kpa | 208104 | 49733 | 99% | name+unit+values | 0 | [4.7, 5.1, 5.3, 5.6, 5.8, 6, 6.3, 6.6, 7.1] | AF[5.37,7.28] AM[5.36,7.27] MF[5.32,7.29] MM[5.31,7.29] | N[53439];A[45267];L[24878];LL[10];H[6062];HH[312] | vB-Hiilidioksidiosapaine | Venous blood |  |
| 2297 | vb-pco2 |  |  | 2660 | 1801 | 1% | name | 100 |  | AF[5.32,7.29] AM[5.31,7.28] MF[5.3,7.3] MM[5.31,7.3] | N[148];A[26] | vB-Hiilidioksidiosapaine | Venous blood |  |
| 2298 | vb-po2 | kpa | kpa | 151068 | 41887 | 99% | name+unit+values | 0 | [2.8, 3.4, 3.8, 4.3, 4.7, 5.1, 5.7, 6.5, 8.2] | AF[4,6.64] AM[4,6.64] MF[4,6.69] MM[4,6.69] | N[28928];A[45794];L[17651];LL[376];H[12199];HH[78] | vB-Happiosapaine | Venous blood |  |
| 2299 | vb-po2 |  |  | 1543 | 1290 | 1% | name | 100 |  | AF[4,6.68] AM[4,6.68] MF[4,6.7] MM[4,6.69] | N[67];A[41] | vB-Happiosapaine | Venous blood |  |
| 2300 | vb-to2c | ml/dl | ml/dl | 801 | 113 | 97% | name+unit+values | 3 | [8.1, 9.4, 10.1, 10.9, 12, 13.1, 14.2, 14.9, 16.4] |  | A[343] |  | Venous blood |  |
| 2301 | vb-to2c |  |  | 26 | 15 | 3% | name | 100 |  |  |  |  | Venous blood |  |
| 2302 | zb-pco2 | kpa | kpa | 4840 | 734 | 82% | name+unit+values | 0 | [5.1, 5.5, 5.7, 5.9, 6.1, 6.3, 6.5, 6.8, 7.1] | AF[5,6.7] AM[5,6.7] | N[125];A[1152];H[32] | zB-Hiilidioksidiosapaine | Central blood |  |
| 2303 | zb-pco2 |  |  | 1066 | 143 | 18% | name | 100 |  |  |  | zB-Hiilidioksidiosapaine | Central blood |  |
| 2304 | zb-po2 | kpa | kpa | 4857 | 734 | 82% | name+unit+values | 0 | [3.8, 4.2, 4.4, 4.7, 4.9, 5.2, 5.4, 5.8, 6.4] | AF[4,6.1] AM[4,6.1] | N[72];A[1147];H[87] | zB-Happiosapaine | Central blood |  |

