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
Here is group 51 of the table. Write the LOINC Long Common Name for every row.

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1377 | -eos | % | ratio | 1176 | 341 | 100% | name+unit+values | 0 | [0.006, 0.013, 0.019, 0.023, 0.027, 0.033, 0.04, 0.051, 0.067] |  | A[309] |  |  |  |
| 1378 | -rf | iu/ml | iu/ml | 7 | 7 | 21% | name+unit | 100 |  |  |  |  |  |  |
| 1379 | -rf |  |  | 26 | 26 | 79% | name | 100 |  |  |  |  |  |  |
| 1380 | as-eos | % | % | 98 | 71 | 84% | name+unit+values | 0 | [0, 0, 0, 0, 0, 0, 1, 1, 2] |  |  |  | Ascitic fluid |  |
| 1381 | as-eos |  |  | 18 | 16 | 16% | name | 100 |  |  |  |  | Ascitic fluid |  |
| 1382 | b-eos | % | % | 25788 | 14018 | 2% | name+unit+values | 0 | [1, 1.4, 2, 2.2, 2.9, 3.1, 4, 4.9, 6.2] | AF[0.99,5.24] AM[0.98,5.27] MF[1,5] | N[762];A[1369];L[1527];H[2393] | B -Eosinofiilit | Blood |  |
| 1383 | b-eos | e6/l | e6/l | 172 | 132 | 0% | name+unit+values | 2.33 | [40, 90, 140, 170, 200, 240, 300, 370, 500] | AF[26.75,362.83] AM[24.5,340.07] | N[50];A[28] | B -Eosinofiilit | Blood |  |
| 1384 | b-eos | e9/l | e9/l | 1568651 | 234181 | 97% | name+unit+values | 0.02 | [0.02, 0.06, 0.1, 0.12, 0.15, 0.19, 0.23, 0.3, 0.4] | AF[0.03,0.43] AM[0.03,0.44] MF[0.04,0.41] MM[0.03,0.4] | N[398145];A[167816];L[72071];H[48041] | B -Eosinofiilit | Blood |  |
| 1385 | b-eos |  |  | 22413 | 8789 | 1% | name | 100 |  | AF[0.01,0.44] AM[0.02,0.48] MF[0,0.33] MM[0.01,0.35] | N[1586];A[1426];L[92] | B -Eosinofiilit | Blood |  |
| 1386 | b-morfo |  |  | 5181 | 4507 | 97% | name | 100 |  |  | N[677];A[30] | B -Solujen morfologinen tarkastelu | Blood |  |
| 1387 | b-pyruv | umol/l | umol/l | 407 | 305 | 90% | name+unit+values | 1.23 | [44, 58, 69, 76, 84, 91, 99, 108, 128] |  | A[229];H[25] | B -Pyruvaatti | Blood |  |
| 1388 | b-pyruv |  |  | 46 | 38 | 10% | name | 100 |  |  | A[9] | B -Pyruvaatti | Blood |  |
| 1389 | du-porf |  |  | 12 | 10 | 100% | name | 100 |  |  |  | dU-Porfyriinit | 24-hour urine |  |
| 1390 | f-porf |  |  | 53 | 48 | 100% | name | 100 |  |  |  | F -Porfyriinit | Feces |  |
| 1391 | fp-kol | mmol/l | mmol/l | 1462861 | 357125 | 99% | name+unit+values | 0 | [3.2, 3.6, 4, 4.3, 4.6, 4.9, 5.2, 5.6, 6.2] | AF[0.84,5.02] AM[0.76,5.02] MF[0.38,5] MM[0.25,5] | N[225549];A[233357];H[134569] | fP-Kolesteroli | Fasting plasma |  |
| 1392 | fp-kol |  |  | 20106 | 16439 | 1% | name | 100 |  | AF[0.87,5.01] AM[0.9,5.01] MF[,5] MM[,5] | N[505];A[1017];H[24] | fP-Kolesteroli | Fasting plasma |  |
| 1393 | fp-rf | iu/ml | iu/ml | 35 | 32 | 21% | name+unit | 0 |  |  | A[23] |  | Fasting plasma |  |
| 1394 | fp-rf |  |  | 130 | 119 | 79% | name | 95.38 |  |  | A[6] |  | Fasting plasma |  |
| 1395 | fp-rf-o |  |  | 80 | 73 | 100% | name | 100 |  |  | A[7] |  | Fasting plasma | Qualitative test (also semi-quantitative) |
| 1396 | fs-kol | mmol/l | mmol/l | 278474 | 116055 | 100% | name+unit+values | 0 | [3.7, 4.1, 4.4, 4.7, 5, 5.3, 5.6, 5.9, 6.4] | AF[0.03,5] AM[0.03,5] MF[,5] MM[,5] | N[42866];A[7988];H[125302] | fS-Kolesteroli | Fasting serum |  |
| 1397 | fs-kol |  |  | 542 | 477 | 0% | name | 100 |  | AF[1.3,5.01] AM[0,5] | N[62];H[27] | fS-Kolesteroli | Fasting serum |  |
| 1398 | fs-rf | iu/ml | iu/ml | 1088 | 966 | 21% | name+unit+values | 0 | [7, 9, 10, 12, 15, 18, 25.2, 41, 107.9] | AF[0,14.18] AM[0,14.11] | A[527];H[41] |  | Fasting serum |  |
| 1399 | fs-rf | kiu/l | kiu/l | 98 | 90 | 2% | name+unit+values | 0 | [5, 5, 6, 8, 9, 10, 11, 14, 29] |  | A[19] |  | Fasting serum |  |
| 1400 | fs-rf |  |  | 3875 | 3364 | 77% | name+values | 91.02 | [6, 7, 8, 9, 9, 10, 12, 17, 29] | AF[0,14.06] AM[0,14.03] MF[0,14.07] MM[,14.11] | A[88] |  | Fasting serum |  |
| 1401 | l-eos | % | % | 1021444 | 151654 | 99% | name+unit+values | 0.03 | [0, 1, 1, 2, 2, 3, 4, 4, 6] | AF[0.97,6] AM[0.97,6] MF[0.1,5.33] MM[0.09,5.3] | N[262591];A[152991];L[69650];H[39149];HH[9] | L -Eosinofiilit | Leukocyte |  |
| 1402 | l-eos | e9/l | e9/l | 4141 | 1351 | 0% | name+unit+values | 0 | [0, 0.02, 0.08, 0.11, 0.15, 0.19, 0.23, 0.29, 0.38] | AF[0.01,0.41] AM[0.01,0.4] MF[0.01,0.4] | N[192];A[1044] | L -Eosinofiilit | Leukocyte |  |
| 1403 | l-eos |  |  | 9608 | 4581 | 1% | name | 100 |  | AF[0.98,6] AM[0.98,5.99] MF[0.44,4.37] MM[0.2,4.95] | N[1414];A[1340];L[13] | L -Eosinofiilit | Leukocyte |  |
| 1404 | li-eos | % | % | 231 | 154 | 75% | name+unit+values | 0 | [0, 0, 0, 0, 0, 1, 1, 2, 7] |  |  |  | Cerebrospinal fluid |  |
| 1405 | li-eos |  |  | 79 | 78 | 25% | name | 100 |  |  |  |  | Cerebrospinal fluid |  |
| 1406 | p-kol | mmol/l | mmol/l | 370108 | 165336 | 99% | name+unit+values | 0 | [3, 3.4, 3.7, 4, 4.3, 4.6, 4.9, 5.3, 5.9] | AF[0.06,5] AM[0.07,5] MF[,5] MM[2.7,5] | N[142256];A[42110];H[47337] | P -Kolesteroli | Plasma |  |
| 1407 | p-kol |  |  | 3648 | 3213 | 1% | name | 100 |  | AF[0,5] AM[0,5] | N[199];A[6] | P -Kolesteroli | Plasma |  |
| 1408 | p-porf-o |  |  | 298 | 271 | 100% | name | 100 |  |  | N[36] |  | Plasma | Qualitative test (also semi-quantitative) |
| 1409 | p-rf | iu/ml | iu/ml | 18603 | 15479 | 31% | name+unit+values | 4.26 | [6, 8, 10, 11.2, 13.4, 17, 24, 43, 99] | AF[0,14.25] AM[0,14.3] MF[0,14.15] MM[0,14] | N[3500];A[5095];H[3276] | P -Reumafaktori, määritys | Plasma |  |
| 1410 | p-rf | u/ml | u/ml | 823 | 727 | 1% | name+unit+values | 0 | [10, 11, 13, 15, 20, 27, 42, 75, 145] | AF[0,14.02] AM[0,14.03] | N[42];A[513] | P -Reumafaktori, määritys | Plasma |  |
| 1411 | p-rf |  |  | 40266 | 33643 | 67% | name | 100 |  | AF[0,14.28] AM[0,14.27] MF[0,14.09] MM[0,14.05] | N[9928];A[46];H[22] | P -Reumafaktori, määritys | Plasma |  |
| 1412 | pd-eos | % | % | 126 | 23 | 100% | name+unit | 0 |  |  |  |  | Peritoneal dialysis fluid |  |
| 1413 | pf-eos | % | % | 1318 | 992 | 82% | name+unit+values | 3.57 | [0, 0, 0, 0, 1, 1, 2, 3, 7] |  |  |  | Pleural fluid |  |
| 1414 | pf-eos |  |  | 299 | 243 | 18% | name | 100 |  |  |  |  | Pleural fluid |  |
| 1415 | pf-kol | mmol/l | mmol/l | 674 | 545 | 63% | name+unit+values | 0 | [0.67, 0.95, 1.1, 1.3, 1.5, 1.8, 2, 2.3, 2.8] |  | H[22] | Pf-Kolesteroli | Pleural fluid |  |
| 1416 | pf-kol |  |  | 390 | 349 | 37% | name | 98.46 |  |  |  | Pf-Kolesteroli | Pleural fluid |  |
| 1417 | pf-rf | iu/ml | iu/ml | 127 | 117 | 37% | name+unit+values | 19.69 | [0, 0, 3, 5, 7, 9, 16, 27, 57] |  | A[18] |  | Pleural fluid |  |
| 1418 | pf-rf |  |  | 218 | 210 | 63% | name | 100 |  |  |  |  | Pleural fluid |  |
| 1419 | pujo | u/ml | u/ml | 120 | 117 | 15% | name+unit+values | 0 | [0.05, 0.35, 0.45, 0.56, 0.82, 1.2, 1.7, 4.6, 7.4] |  | A[96] |  |  |  |
| 1420 | pujo |  |  | 649 | 625 | 80% | name+values | 81.51 | [0, 0.4, 0.49, 0.63, 0.81, 1, 1.4, 2.3, 4] | AF[0,0.35] AM[,0.35] | N[14];A[104] |  |  |  |
| 1421 | s-kol | mg/ml | mg/ml | 9 | 9 | 0% | name+unit | 0 |  |  |  | S -Kolesteroli | Serum |  |
| 1422 | s-kol | mmol/l | mmol/l | 54860 | 42194 | 99% | name+unit+values | 0 | [3.5, 3.9, 4.2, 4.5, 4.8, 5, 5.3, 5.7, 6.1] | AF[0,5] AM[0,5] | N[31049];A[341];H[22247] | S -Kolesteroli | Serum |  |
| 1423 | s-pujoe | u/ml | u/ml | 5346 | 4852 | 47% | name+unit+values | 0.02 | [0.01, 0.02, 0.03, 0.06, 0.12, 0.21, 0.37, 0.76, 1.91] | AF[0,0.35] AM[0,0.35] MF[0,0.35] MM[0,0.35] | N[1925];A[582];H[1024] | S -Pujon siitepöly (w6), IgE-vasta-aineet | Serum |  |
| 1424 | s-pujoe |  |  | 5505 | 5285 | 48% | name+values | 91.28 | [0, 0.02, 0.06, 0.13, 0.25, 0.39, 0.65, 1.1, 2.87] | AF[0,0.35] AM[0,0.35] MF[0,0.35] MM[0,0.35] | N[1142];A[118];H[94] | S -Pujon siitepöly (w6), IgE-vasta-aineet | Serum |  |
| 1425 | s-rf | iu/l | iu/l | 9 | 9 | 0% | name+unit | 0 |  |  |  | S -Reumafaktori, määritys | Serum |  |
| 1426 | s-rf | iu/ml | iu/ml | 12892 | 11581 | 28% | name+unit+values | 0 | [7, 8.8, 9.6, 10.3, 11, 12, 14, 21, 52.8] | AF[0,15.18] AM[0,15.33] MF[0,14.39] MM[0,14.3] | N[2060];A[1259];H[2112] | S -Reumafaktori, määritys | Serum |  |
| 1427 | s-rf | kiu/l | kiu/l | 6015 | 5299 | 13% | name+unit+values | 0 | [5, 6, 7, 8, 9, 10, 12, 16, 34] | AF[0,14.05] AM[0,14.06] MF[0,14.07] | N[724];A[1076];H[243] | S -Reumafaktori, määritys | Serum |  |
| 1428 | s-rf | u/ml | u/ml | 275 | 261 | 1% | name+unit+values | 0 | [5, 6, 7, 8, 9, 10, 11, 15.8, 36] | AF[0,14.89] | N[26];A[47] | S -Reumafaktori, määritys | Serum |  |
| 1429 | s-rf |  |  | 26737 | 23619 | 58% | name | 100 |  | AF[0,16.68] AM[0,16.08] MF[0,14.69] MM[0,14.26] | N[8175];A[61] | S -Reumafaktori, määritys | Serum |  |
| 1430 | sy-eos | % | % | 361 | 204 | 80% | name+unit+values | 0 | [0, 0, 0, 0.1, 0.1, 0.3, 0.4, 0.7, 1.9] |  | N[6] |  | Synovial fluid |  |
| 1431 | sy-eos |  |  | 92 | 79 | 20% | name | 100 |  |  |  |  | Synovial fluid |  |
| 1432 | sy-rf |  |  | 29 | 29 | 100% | name | 100 |  |  |  |  | Synovial fluid |  |
| 1433 | u-porf |  |  | 22 | 20 | 100% | name | 100 |  |  |  | U -Porfyriinit | Urine |  |
| 1434 | xxeos | % | % | 199 | 161 | 100% | name+unit+values | 0 | [1, 2, 2, 2, 3, 3, 3, 4, 6] | AF[1,5] AM[1,5] | N[170];A[29] |  |  |  |

