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
Here is group 84 of the table. Write the LOINC Long Common Name for every row.

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2348 | b-ehba1c | mmol/mol | mmol/mol | 7 | 6 | 100% | name+unit | 0 |  |  |  |  | Blood |  |
| 2349 | b-ghb-a1c | % | % | 87835 | 51513 | 86% | name+unit+values | 0 | [5.2, 5.4, 5.6, 5.7, 5.9, 6.1, 6.5, 7.1, 8.1] | AF[4.15,6.07] AM[4.16,6.1] MF[4.23,6.32] MM[4.03,6] | N[4553];A[25252];H[7752] |  | Blood |  |
| 2350 | b-ghb-a1c | mmol/mol | mmol/mol | 2333 | 1030 | 2% | name+unit+values | 0 | [37, 40, 42, 44, 46, 49, 52, 59, 68] | AF[20,42] AM[20,42] | A[1406] |  | Blood |  |
| 2351 | b-ghb-a1c |  |  | 11369 | 4261 | 11% | name | 100 |  | AF[4.02,6.04] AM[4.04,6.1] MF[4,6] | N[9] |  | Blood |  |
| 2352 | b-ghb-a1c,tk |  | % | 5305 | 2244 | 100% | name+unit+values | 0.17 | [5.4, 5.8, 6.2, 6.6, 7, 7.5, 7.9, 8.4, 9.3] |  |  |  | Blood |  |
| 2353 | b-ghb-a1cv | mmol/mol | mmol/mol | 344 | 138 | 98% | name+unit+values | 0 | [41, 44, 47, 50, 53, 56, 59, 65, 73] |  | A[288] |  | Blood |  |
| 2354 | b-ghb-a1cv |  |  | 6 | 6 | 2% | name | 100 |  |  |  |  | Blood |  |
| 2355 | b-ghba1c | % | % | 3604 | 2424 | 99% | name+unit+values | 0 | [5.4, 5.6, 5.7, 5.9, 6.1, 6.4, 6.8, 7.4, 8.3] | AF[4,6] AM[4,6] | N[82];A[1926] |  | Blood |  |
| 2356 | b-ghba1c |  |  | 36 | 33 | 1% | name | 77.78 |  | AF[4,6] AM[4,6] | A[8] |  | Blood |  |
| 2357 | b-ghba1c- | % | % | 123 | 47 | 100% | name+unit | 0 |  | AF[4,6] AM[4,6] | N[38];H[85] |  | Blood |  |
| 2358 | b-ghba1c-o |  |  | 62 | 25 | 100% | name | 50 |  | AF[4,6] AM[4,6] | H[27] |  | Blood | Qualitative test (also semi-quantitative) |
| 2359 | b-ghba1c-oma | % | % | 360 | 85 | 97% | name+unit+values | 0 | [5.7, 5.9, 6, 6.2, 6.4, 6.7, 6.9, 7.4, 8.2] | AF[4,6] AM[4,6] | N[122];H[238] |  | Blood |  |
| 2360 | b-ghba1c-oma |  |  | 13 | 12 | 3% | name | 100 |  | AF[4,6] AM[4,6] |  |  | Blood |  |
| 2361 | b-ghba1c/ | % | % | 566 | 179 | 98% | name+unit+values | 0.35 | [5.6, 5.8, 6, 6.2, 6.4, 6.6, 6.8, 7.2, 7.7] | AF[4,6] AM[4,6] | N[192];H[374] |  | Blood |  |
| 2362 | b-ghba1c/ |  |  | 11 | 10 | 2% | name | 9.09 |  |  |  |  | Blood |  |
| 2363 | b-ghba1c/p | % | % | 506 | 221 | 70% | name+unit+values | 0 | [5.9, 6.3, 6.6, 6.9, 7.1, 7.4, 7.9, 8.3, 9.4] | AF[4,6] AM[4,6] | N[69];H[437] |  | Blood |  |
| 2364 | b-ghba1c/p |  |  | 214 | 139 | 30% | name+values | 12.62 | [6, 6.3, 6.5, 6.7, 7, 7.3, 7.7, 8.3, 9] | AF[4,6] AM[4,6] |  |  | Blood |  |
| 2365 | b-ghba1cp | % | % | 4865 | 1186 | 100% | name+unit+values | 0 | [6, 6.3, 6.6, 6.9, 7.2, 7.4, 7.8, 8.2, 8.9] | AF[4,6] AM[4,6] | N[92];A[401] |  | Blood |  |
| 2366 | b-ghba1cp |  |  | 13 | 13 | 0% | name | 100 |  |  |  |  | Blood |  |
| 2367 | b-hb-a1c | % | % | 62555 | 36564 | 87% | name+unit+values | 0 | [5.3, 5.4, 5.6, 5.8, 5.9, 6.2, 6.5, 7, 7.8] | AF[4.02,6.03] AM[4.02,6.04] MF[4.01,6] MM[4,6] | N[5967];A[15680];H[12196] | B -Hemoglobiini-A1C, glykoitunut | Blood |  |
| 2368 | b-hb-a1c | mmol/mol | mmol/mol | 7687 | 3578 | 11% | name+unit+values | 0 | [34, 36, 38, 39, 41, 43, 47, 52, 62] | AF[20,42] AM[20,42] MF[20,42] | N[1675];A[3310];H[68] | B -Hemoglobiini-A1C, glykoitunut | Blood |  |
| 2369 | b-hb-a1c |  |  | 1238 | 1143 | 2% | name | 100 |  | AF[5.44,9.2] AM[5.42,9.18] | N[73];A[13];L[25] | B -Hemoglobiini-A1C, glykoitunut | Blood |  |
| 2370 | b-hba1c | % | % | 848 | 629 | 0% | name+unit+values | 0 | [5.3, 5.6, 5.8, 5.9, 6.1, 6.4, 6.8, 7.4, 8.5] | AF[10.06,19.64] AM[6.82,12.35] | N[21];A[320];H[57] | B -Hemoglobiini-A1c | Blood |  |
| 2371 | b-hba1c | mmol/mol | mmol/mol | 2160569 | 405478 | 94% | name+unit+values | 0 | [33, 35, 37, 38, 40, 42, 45, 50, 60] | AF[20,41.97] AM[20,41.97] MF[20,41.96] MM[20,41.96] | N[413656];A[502076];L[154];H[317096] | B -Hemoglobiini-A1c | Blood |  |
| 2372 | b-hba1c |  |  | 140698 | 68255 | 6% | name | 100 |  | AF[19.99,41.91] AM[20,41.92] MF[20,41.93] MM[20,41.82] | N[1291];A[1470];L[789];H[328] | B -Hemoglobiini-A1c | Blood |  |
| 2373 | b-hba1c,t |  |  | 10329 | 2049 | 100% | name+values | 49.2 | [33, 40, 43, 47, 52, 57, 62, 68, 78] |  |  |  | Blood |  |
| 2374 | b-hba1c,tk |  | mmol/mol | 7907 | 2703 | 100% | name+unit+values | 17.88 | [36, 39, 43, 48, 52, 57, 61, 67, 76] |  |  |  | Blood |  |
| 2375 | b-hba1c-e | mmol/mol | mmol/mol | 85 | 61 | 100% | name+unit+values | 0 | [31.5, 33.6, 35.5, 37.1, 39.2, 40.1, 41.5, 43.1, 52.9] |  | H[23] |  | Blood |  |
| 2376 | b-hba1c-p | % | % | 153 | 103 | 14% | name+unit+values | 3.27 | [6.4, 6.7, 7.1, 7.7, 7.9, 8.2, 8.6, 9, 9.9] | AF[4,6] AM[4,6] | A[62];H[68] |  | Blood | Upright (standing) |
| 2377 | b-hba1c-p | mmol/mol | mmol/mol | 867 | 332 | 81% | name+unit+values | 0.35 | [44, 50, 54, 58, 62, 66, 70, 75, 84] | AF[20,40.35] AM[20,40.25] | N[8];A[640];H[156] |  | Blood | Upright (standing) |
| 2378 | b-hba1c-p |  |  | 55 | 48 | 5% | name | 7.27 |  |  | A[25] |  | Blood | Upright (standing) |
| 2379 | b-hba1c/p | mmol/mol | mmol/mol | 568 | 179 | 35% | name+unit+values | 0.18 | [38, 40, 42, 44, 46, 49, 51, 55, 61] | AF[20,42] AM[20,42] | H[373] |  | Blood |  |
| 2380 | b-hba1c/p |  |  | 1078 | 392 | 65% | name | 99.07 |  | AM[20,42] | H[10] |  | Blood |  |
| 2381 | b-hba1chy | mmol/mol | mmol/mol | 261 | 73 | 100% | name+unit+values | 0 | [41, 47, 51, 54, 57, 61, 65, 72, 82] |  |  |  | Blood |  |
| 2382 | b-hba1cp | % | % | 1574 | 701 | 10% | name+unit+values | 0.19 | [5.8, 6, 6.2, 6.5, 6.7, 7, 7.3, 7.8, 8.4] | AM[4.07,6.16] | N[344];A[1223] |  | Blood |  |
| 2383 | b-hba1cp | mmol/mol | mmol/mol | 13765 | 2170 | 89% | name+unit+values | 0.02 | [41, 44, 47, 50, 53, 56, 60, 64, 72] | AF[20,42] AM[20,42] | N[996];A[7413];H[27] |  | Blood |  |
| 2384 | b-hba1cp |  |  | 60 | 54 | 0% | name | 65 |  | AF[18,37.5] AM[17.11,36] | N[17];A[12] |  | Blood |  |
| 2385 | b-hba1cpi | mmol/mol | mmol/mol | 1300 | 307 | 100% | name+unit+values | 0 | [38, 41, 43, 45, 48, 51, 55, 61, 70] |  | H[6] |  | Blood |  |
| 2386 | b-hba1cvt | % | % | 7633 | 1183 | 32% | name+unit+values | 0 | [5.8, 6.1, 6.4, 6.6, 6.9, 7.2, 7.6, 8, 8.7] | AF[4,6] AM[4,6] | N[930];A[5127] | B -Hemoglobiini-A1c, vieritutkimus | Blood |  |
| 2387 | b-hba1cvt | mmol/mol | mmol/mol | 15288 | 3739 | 65% | name+unit+values | 0.01 | [42, 46, 49, 52, 56, 59, 63, 68, 77] | AF[20,41.85] AM[20,41.79] MF[20,42] MM[20,42] | N[1660];A[7039];H[1213] | B -Hemoglobiini-A1c, vieritutkimus | Blood |  |
| 2388 | b-hba1cvt |  |  | 594 | 292 | 3% | name | 100 |  | AF[15.39,31.2] AM[16.57,33.73] | N[79];A[84] | B -Hemoglobiini-A1c, vieritutkimus | Blood |  |
| 2389 | b-vthba1c | mmol/mol | mmol/mol | 1184 | 346 | 99% | name+unit+values | 0.08 | [46, 51, 54, 56, 58, 61, 64, 69, 77] | AM[20,42] | A[1107] |  | Blood |  |
| 2390 | b-vthba1c |  |  | 8 | 8 | 1% | name | 100 |  |  |  |  | Blood |  |
| 2391 | cb-ghb-a1c | % | % | 21 | 7 | 100% | name+unit | 0 |  |  |  |  | Capillary blood |  |
| 2392 | cb-hba1c | mmol/mol | mmol/mol | 29 | 8 | 100% | name+unit | 0 |  |  |  |  | Capillary blood |  |
| 2393 | cb-hba1chy | mmol/mol | mmol/mol | 51 | 35 | 100% | name+unit | 0 |  |  | A[40] |  | Capillary blood |  |
| 2394 | cb-hba1cnla | mmol/mol | mmol/mol | 212 | 51 | 68% | name+unit | 0 |  |  | A[153] |  | Capillary blood |  |
| 2395 | cb-hba1cnla |  |  | 102 | 26 | 32% | name | 100 |  |  | A[86] |  | Capillary blood |  |

