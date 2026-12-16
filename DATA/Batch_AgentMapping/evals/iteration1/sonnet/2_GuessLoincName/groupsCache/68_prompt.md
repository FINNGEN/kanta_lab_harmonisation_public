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
Here is group 68 of the table. Write the LOINC Long Common Name for every row.

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1841 | li-borabgv | au/ml | au/ml | 17 | 17 | 33% | name+unit | 0 |  |  |  |  | Cerebrospinal fluid |  |
| 1842 | li-borabgv |  |  | 34 | 32 | 67% | name | 64.71 |  |  | A[9] |  | Cerebrospinal fluid |  |
| 1843 | li-borabmv | au/ml | au/ml | 14 | 13 | 27% | name+unit | 0 |  |  |  |  | Cerebrospinal fluid |  |
| 1844 | li-borabmv |  |  | 37 | 35 | 73% | name | 72.97 |  |  | A[6] |  | Cerebrospinal fluid |  |
| 1845 | li-toxoabg |  |  | 20 | 19 | 100% | name | 100 |  |  |  | Li-Toxoplasma, IgG-vasta-aineet | Cerebrospinal fluid |  |
| 1846 | li-toxoabm |  |  | 21 | 20 | 100% | name | 100 |  |  |  | Li-Toxoplasma, IgM-vasta-aineet | Cerebrospinal fluid |  |
| 1847 | s-bopeab |  |  | 4312 | 3658 | 100% | name | 100 |  |  | N[619] | S -Bordetella pertussis, vasta-aineet | Serum |  |
| 1848 | s-bopeaba | iu/ml | iu/ml | 1117 | 1037 | 27% | name+unit+values | 0 | [1.3, 1.8, 2.1, 2.8, 3.5, 4.7, 7.2, 13.3, 23] | AF[0,11.23] AM[0,11.51] | N[263];A[87];H[155] | S -Bordetella pertussis, IgA-vasta-aineet | Serum |  |
| 1849 | s-bopeaba |  |  | 3015 | 2845 | 73% | name+values | 95.72 | [3, 5, 7, 11, 15, 20, 25, 29, 44] | AF[0,12.19] AM[0,11.97] MF[,13.86] MM[0,12] | N[678];A[80];H[39] | S -Bordetella pertussis, IgA-vasta-aineet | Serum |  |
| 1850 | s-bopeabg | iu/ml | iu/ml | 1233 | 1145 | 35% | name+unit+values | 0 | [1.3, 3.6, 6.1, 8.4, 11.3, 16, 27, 51, 91] | AF[0,40] AM[0,40] MF[,40] | N[269];A[101];H[193] | S -Bordetella pertussis, IgG-vasta-aineet | Serum |  |
| 1851 | s-bopeabg | titre | titre | 64 | 58 | 2% | name+unit | 0 |  | AF[0,12862.86] AM[0,12862.86] |  | S -Bordetella pertussis, IgG-vasta-aineet | Serum |  |
| 1852 | s-borabgjt |  |  | 752 | 635 | 100% | name | 100 |  |  | N[7];A[10] |  | Serum |  |
| 1853 | s-borabgv | au/ml | au/ml | 321 | 261 | 30% | name+unit+values | 0 | [8, 12, 22, 32, 48, 66, 91, 121, 155] |  | A[180];H[65] |  | Serum |  |
| 1854 | s-borabmjt |  |  | 768 | 647 | 100% | name | 100 |  |  | N[7];A[8] |  | Serum |  |
| 1855 | s-borabmv | au/ml | au/ml | 622 | 514 | 58% | name+unit+values | 0 | [3, 5, 7, 9, 12, 15, 18, 29, 50] |  | A[116];H[52] |  | Serum |  |
| 1856 | s-borrab | au/ml | au/ml | 18 | 12 | 0% | name+unit | 0 |  |  |  | S -Borrelia, vasta-aineet | Serum |  |
| 1857 | s-borrab |  |  | 43907 | 32560 | 100% | name | 99.92 |  | AF[0,172.25] AM[0,250.91] | N[6536];A[80] | S -Borrelia, vasta-aineet | Serum |  |
| 1858 | s-borrabg | au/ml | au/ml | 2248 | 1780 | 5% | name+unit+values | 0 | [8.4, 12, 15.6, 20.1, 28, 38.4, 58, 89, 140] | AF[0,10] AM[0,10] | N[239];A[126];H[1128] | S -Borrelia, IgG-vasta-aineet | Serum |  |
| 1859 | s-borrabg | u/ml | u/ml | 27 | 21 | 0% | name+unit | 0 |  | AF[0,4] | A[18] | S -Borrelia, IgG-vasta-aineet | Serum |  |
| 1860 | s-borrabg |  |  | 36893 | 29791 | 88% | name+values | 98.94 | [10, 11, 12, 15, 18, 23, 31, 39, 47] | AF[0,9.81] AM[0,9.69] MF[0,9.22] MM[0,12.67] | N[6936];A[523];H[363] | S -Borrelia, IgG-vasta-aineet | Serum |  |
| 1861 | s-borrabm | au/ml | au/ml | 3953 | 3309 | 9% | name+unit+values | 0 | [3.2, 4.6, 6.3, 8.3, 12, 19, 24.6, 36, 57.2] | AF[0,17.99] AM[0,18] MF[0,18] MM[0,18] | N[1308];A[117];H[1310] | S -Borrelia, IgM-vasta-aineet | Serum |  |
| 1862 | s-borrabm |  |  | 31812 | 26011 | 76% | name+values | 97.95 | [10, 11, 12, 13, 14, 16, 19, 23, 31] | AF[0,14.81] AM[0,13.33] MF[0,11.09] MM[0,34.52] | N[5461];A[321];H[423] | S -Borrelia, IgM-vasta-aineet | Serum |  |
| 1863 | s-borrigg | u/ml | u/ml | 58 | 52 | 72% | name+unit | 0 |  |  | A[8] |  | Serum |  |
| 1864 | s-morbab |  |  | 1165 | 1099 | 100% | name | 100 |  |  | N[357] | S -Tuhkarokkovirus, vasta-aineet | Serum |  |
| 1865 | s-morbabg | titre | titre | 300 | 299 | 14% | name+unit+values | 0 | [320, 640, 1280, 1280, 2560, 2560, 5120, 5120, 10240] |  | N[43] | S -Tuhkarokkovirus, IgG-vasta-aineet | Serum |  |
| 1866 | s-morbabg |  |  | 1695 | 1602 | 81% | name | 98.53 |  |  | N[662];A[63] | S -Tuhkarokkovirus, IgG-vasta-aineet | Serum |  |
| 1867 | s-toxoab |  |  | 7714 | 6022 | 100% | name | 100 |  |  | N[1537] | S -Toxoplasma, vasta-aineet | Serum |  |
| 1868 | s-toxoaba |  |  | 2120 | 1815 | 100% | name | 100 |  |  | N[1331] | S -Toxoplasma, IgA-vasta-aineet | Serum |  |
| 1869 | s-toxoabg | iu/ml | iu/ml | 895 | 791 | 12% | name+unit+values | 0 | [3.6, 5.2, 7.4, 10, 13, 17, 25, 34, 56] |  | N[205];A[115] | S -Toxoplasma, IgG-vasta-aineet | Serum |  |
| 1870 | s-toxoabg |  |  | 6512 | 5170 | 88% | name+values | 98.71 | [3.1, 4.2, 6, 9.1, 10.5, 13.9, 23, 35.7, 69] | AF[0,1.6] | N[1477];A[53] | S -Toxoplasma, IgG-vasta-aineet | Serum |  |
| 1871 | s-toxoabm |  |  | 7096 | 5733 | 100% | name | 100 |  |  | N[1523];A[22] | S -Toxoplasma, IgM-vasta-aineet | Serum |  |
| 1872 | s-toxoavi |  |  | 2879 | 2448 | 98% | name+values | 96.98 | [0.4, 0.46, 0.53, 0.56, 0.64, 7, 51, 76, 84] |  | N[1385] | S -Toxoplasma, vasta-aineet, aviditeetti | Serum |  |

