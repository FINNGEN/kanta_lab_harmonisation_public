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
Here is group 72 of the table. Write the LOINC Long Common Name for every row.

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1958 | p-b2gpabg | u/ml | u/ml | 3972 | 3168 | 37% | name+unit+values | 3.37 | [1, 1, 1, 1, 1, 2, 2, 3, 11] | AF[0,10.01] AM[0,10] MF[,10] MM[,10] | N[1528];A[222];H[182] | P -Beeta-2-glykoproteiini, IgG-vasta-aineet | Plasma |  |
| 1959 | p-b2gpabg |  |  | 6623 | 5528 | 62% | name+values | 98.85 | [1, 1, 1, 2, 2, 2, 3, 4, 22] | AF[0,10.02] AM[0,10.04] MF[,10.48] MM[,10] | N[2286];A[43];H[42] | P -Beeta-2-glykoproteiini, IgG-vasta-aineet | Plasma |  |
| 1960 | p-c1qabg | u/ml | u/ml | 99 | 50 | 32% | name+unit | 3.03 |  |  | N[11];A[26];H[47] | P-Komplementti C1q, IgG-vasta-aineet | Plasma |  |
| 1961 | p-c1qabg |  |  | 207 | 194 | 68% | name | 95.65 |  |  | N[40] | P-Komplementti C1q, IgG-vasta-aineet | Plasma |  |
| 1962 | s-agaabg |  |  | 12 | 12 | 100% | name | 50 |  |  |  | S -Gliadiini, IgG-vasta-aineet | Serum |  |
| 1963 | s-b2gpabg | u/ml | u/ml | 383 | 307 | 15% | name+unit+values | 17.23 | [1, 1, 1, 1, 2, 2, 4, 9, 26] |  | N[55];A[67] | S -Beeta-2-glykoproteiini, IgG-vasta-aineet | Serum |  |
| 1964 | s-b2gpabg |  |  | 2112 | 1894 | 83% | name | 97.16 |  | AF[0,8.02] AM[0,8.05] | N[21];A[13] | S -Beeta-2-glykoproteiini, IgG-vasta-aineet | Serum |  |
| 1965 | s-b2gpabm | u/ml | u/ml | 111 | 95 | 10% | name+unit | 57.66 |  |  | A[46] | S -Beeta-2-glykoproteiini, IgM-vasta-aineet | Serum |  |
| 1966 | s-b2gpabm |  |  | 1017 | 893 | 90% | name | 98.92 |  | AF[0,7] AM[0,7] | N[18];A[11] | S -Beeta-2-glykoproteiini, IgM-vasta-aineet | Serum |  |
| 1967 | s-chtrabg | u/ml | u/ml | 795 | 761 | 36% | name+unit+values | 0.13 | [0.1, 0.1, 0.1, 0.1, 0.1, 5.2, 7, 11.2, 24.6] | AF[,17.77] AM[,17.77] | N[170];H[110] | S -Chlamydia trachomatis, IgG-vasta-aineet | Serum |  |
| 1968 | s-clclabg |  |  | 7 | 7 | 100% | name | 100 |  |  |  |  | Serum |  |
| 1969 | s-clteab | iu/ml | iu/ml | 520 | 443 | 69% | name+unit+values | 0 | [0.28, 0.6, 0.8, 0.98, 1.3, 1.6, 2, 2.7, 3.7] | AF[0.06,5] | N[205];A[12];L[11] | S -Clostridium tetani, vasta-aineet | Serum |  |
| 1970 | s-clteab |  |  | 146 | 130 | 19% | name | 60.96 |  |  | N[28];A[15] | S -Clostridium tetani, vasta-aineet | Serum |  |
| 1971 | s-clteabg |  |  | 45 | 43 | 26% | name | 40 |  |  | A[8] |  | Serum |  |
| 1972 | s-cmvab |  |  | 16285 | 10934 | 100% | name | 100 |  |  | N[3020];A[32] | S -Cytomegalovirus, vasta-aineet | Serum |  |
| 1973 | s-cmvabg | au/ml | au/ml | 3539 | 2763 | 21% | name+unit+values | 0 | [50, 84, 110, 130, 150, 170, 190, 210, 230] |  | N[1222] | S -Cytomegalovirus, IgG-vasta-aineet | Serum |  |
| 1974 | s-cmvabg | u/ml | u/ml | 2900 | 2236 | 17% | name+unit+values | 0 | [58, 80, 93, 102, 112, 122, 132, 144, 160] | AF[0,12] AM[0,12] | N[26];A[896];H[203] | S -Cytomegalovirus, IgG-vasta-aineet | Serum |  |
| 1975 | s-cmvabg |  |  | 8606 | 5765 | 51% | name+values | 96.6 | [25.9, 45.6, 65.7, 76.6, 85.4, 94, 100, 130, 180] | AF[0,11.85] AM[0,12] | N[1898];A[391];H[35] | S -Cytomegalovirus, IgG-vasta-aineet | Serum |  |
| 1976 | s-cmvabgs |  |  | 39 | 37 | 100% | name | 100 |  |  |  |  | Serum |  |
| 1977 | s-cmvabm | u/ml | u/ml | 237 | 192 | 1% | name+unit+values | 0 | [6.02, 7.72, 8.49, 10.4, 13.8, 19, 22, 28, 53] |  | N[6];A[89];H[12] | S -Cytomegalovirus, IgM-vasta-aineet | Serum |  |
| 1978 | s-cmvabm |  |  | 15679 | 10703 | 99% | name+values | 99.04 | [5.28, 6.22, 7.2, 8.45, 9.58, 11.6, 14.4, 20.1, 29.5] | AF[0,18] | N[2826];A[532] | S -Cytomegalovirus, IgM-vasta-aineet | Serum |  |
| 1979 | s-cmvavi |  |  | 5319 | 4058 | 98% | name+values | 85.34 | [0.584, 3, 65, 79.9, 84, 87, 89, 91, 94] |  | N[2713] | S -Cytomegalovirus, vasta-aineet, aviditeetti | Serum |  |
| 1980 | s-cv19aba |  |  | 270 | 241 | 100% | name | 100 |  |  | N[231] | S -COVID-19 -koronavirustauti, IgA-vasta-aineet | Serum |  |
| 1981 | s-cv19abg |  |  | 1278 | 1111 | 100% | name | 100 |  |  | N[311];A[34] | S -COVID-19 -koronavirustauti, IgG-vasta-aineet | Serum |  |
| 1982 | s-dgpaba | eliau/ml | eliau/ml | 2482 | 2405 | 32% | name+unit+values | 0 | [0.4, 0.5, 0.7, 0.8, 1, 1.2, 1.5, 2, 3.2] | AF[,7] AM[,7] MF[,7] MM[,7] | H[87] | S -Gliadiinipeptidit, deamidoidut, IgA-vasta-aineet | Serum |  |
| 1983 | s-dgpaba | u/ml | u/ml | 1026 | 962 | 13% | name+unit+values | 0.1 | [0.4, 0.7, 0.8, 1.1, 1.3, 1.9, 3.7, 8, 15] | AF[0,7] AM[0,7] MF[,7] MM[0,7] | N[347];A[140];H[77] | S -Gliadiinipeptidit, deamidoidut, IgA-vasta-aineet | Serum |  |
| 1984 | s-dgpaba |  |  | 4046 | 3796 | 52% | name+values | 96.17 | [0.8, 1.5, 7, 9, 14, 22, 32, 61, 157] | AF[0,9.49] AM[0,8.1] MF[0,8.18] MM[,7] | N[664];A[61];H[15] | S -Gliadiinipeptidit, deamidoidut, IgA-vasta-aineet | Serum |  |
| 1985 | s-dgpabg | eliau/ml | eliau/ml | 1023 | 976 | 7% | name+unit+values | 0 | [0.4, 0.4, 0.5, 0.6, 0.7, 0.9, 1.3, 1.8, 4.4] | AF[,7] AM[,7] MF[,7] | H[67] | S -Gliadiinipeptidit, deamidoidut, IgG-vasta-aineet | Serum |  |
| 1986 | s-dgpabg | u/ml | u/ml | 513 | 443 | 4% | name+unit+values | 0.19 | [0.6, 0.9, 1.6, 6, 9, 11, 15, 27, 47] | AF[0,7] AM[0,7] MF[,7] | N[82];A[222];H[58] | S -Gliadiinipeptidit, deamidoidut, IgG-vasta-aineet | Serum |  |
| 1987 | s-dgpabg |  |  | 12350 | 11461 | 85% | name+values | 95.94 | [2, 3, 6, 9, 12, 17, 23, 33, 75] | AF[0,8.13] AM[0,8.2] MF[0,7.59] MM[0,8.31] | N[1371];A[94];H[7] | S -Gliadiinipeptidit, deamidoidut, IgG-vasta-aineet | Serum |  |
| 1988 | s-fumoabg |  |  | 6 | 6 | 100% | name | 100 |  |  |  |  | Serum |  |
| 1989 | s-mpoabg | iu/ml | iu/ml | 2211 | 372 | 11% | name+unit+values | 0 | [3.9, 5.1, 6.4, 8.1, 10, 14, 21, 33, 53] | AF[,3.5] AM[,3.5] | N[36];A[1311];H[754] | S -Myeloperoksidaasi, IgG-vasta-aineet | Serum |  |
| 1990 | s-mpoabg | u/ml | u/ml | 16 | 16 | 0% | name+unit | 0 |  |  |  | S -Myeloperoksidaasi, IgG-vasta-aineet | Serum |  |
| 1991 | s-mpoabg |  |  | 18247 | 13480 | 89% | name+values | 97.65 | [4.2, 5.7, 7.8, 10, 12, 15, 22, 32, 58] | AF[0,3.5] AM[0,3.5] MF[,3.5] MM[,3.5] | N[6886];A[467];H[47] | S -Myeloperoksidaasi, IgG-vasta-aineet | Serum |  |
| 1992 | s-mpoabgk | iu/ml | iu/ml | 7 | 6 | 12% | name+unit | 14.29 |  |  |  |  | Serum |  |
| 1993 | s-mpoabgk |  |  | 49 | 44 | 88% | name | 100 |  |  | N[13] |  | Serum |  |
| 1994 | s-pr3ab | iu/ml | iu/ml | 3550 | 490 | 11% | name+unit+values | 0 | [2.5, 3.9, 5.8, 8.1, 12, 18, 27, 41, 71] | AF[,2] AM[,2] MF[,2] MM[,2] | N[36];A[2261];H[1119] | S -Proteinaasi 3, vasta-aineet | Serum |  |
| 1995 | s-pr3ab | u/ml | u/ml | 809 | 147 | 3% | name+unit+values | 11.37 | [2.5, 3.9, 6, 8, 11, 17, 23, 33, 57] | AF[0,2] AM[0,2] | A[670];H[19] | S -Proteinaasi 3, vasta-aineet | Serum |  |
| 1996 | s-pr3ab |  |  | 27909 | 20180 | 86% | name+values | 96.66 | [2.6, 3.6, 5.2, 7.1, 10, 16, 27, 44, 67] | AF[0,2] AM[0,2] MF[0,2] MM[0,2] | N[7964];A[1033];H[61] | S -Proteinaasi 3, vasta-aineet | Serum |  |
| 1997 | s-pr3abg | iu/ml | iu/ml | 54 | 23 | 6% | name+unit | 0 |  | AF[,2] | A[35];H[12] |  | Serum |  |
| 1998 | s-pr3abg |  |  | 788 | 744 | 94% | name | 98.6 |  | AF[,2] AM[,2] | N[6];H[9] |  | Serum |  |
| 1999 | s-pr3abgk | iu/ml | iu/ml | 18 | 15 | 23% | name+unit | 0 |  |  |  |  | Serum |  |
| 2000 | s-pr3abgk |  |  | 59 | 58 | 77% | name | 100 |  |  | N[13] |  | Serum |  |
| 2001 | s-puumabg |  |  | 5672 | 5147 | 98% | name+values | 93.48 | [0.11, 0.16, 0.19, 0.24, 0.3, 0.37, 0.53, 1.15, 3.05] |  | N[875];A[203];H[61] | S -Puumala-virus, IgG-vasta-aineet | Serum |  |
| 2002 | s-puumabm |  |  | 6048 | 5450 | 100% | name+values | 94.26 | [0.22, 0.28, 0.32, 0.37, 0.4, 0.5, 0.64, 1.08, 3.65] |  | N[822];A[236];AA[9];H[74] | S -Puumala-virus, IgM-vasta-aineet | Serum |  |
| 2003 | s-puumabo |  |  | 3123 | 2713 | 100% | name | 100 |  |  | N[230];A[142] | S -Puumala-virus, IgM-vasta-aineet (kval) | Serum |  |
| 2004 | smpoabg |  |  | 11 | 11 | 100% | name | 100 |  |  |  |  |  |  |

