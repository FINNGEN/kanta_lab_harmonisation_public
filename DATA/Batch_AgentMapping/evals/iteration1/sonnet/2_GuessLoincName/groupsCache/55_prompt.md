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
Here is group 55 of the table. Write the LOINC Long Common Name for every row.

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1511 | 0mgluk-r1 | mmol/l | mmol/l | 93 | 84 | 93% | name+unit+values | 0 | [5.4, 5.7, 5.8, 5.9, 6.1, 6.3, 6.6, 6.8, 7] |  | N[56] |  |  |  |
| 1512 | cb-gluk-0 | mmol/l | mmol/l | 21 | 20 | 19% | name+unit | 0 |  |  |  |  | Capillary blood |  |
| 1513 | cb-gluk-0 |  |  | 89 | 69 | 81% | name | 35.96 |  |  |  |  | Capillary blood |  |
| 1514 | cb-gluk-vt | mmol/l | mmol/l | 147 | 65 | 37% | name+unit+values | 0 | [5.6, 6.1, 6.8, 7.3, 8.2, 9.9, 12.2, 16, 20.1] |  | A[115] |  | Capillary blood |  |
| 1515 | cb-gluk-vt |  |  | 249 | 35 | 63% | name | 1.2 |  |  | A[219] |  | Capillary blood |  |
| 1516 | fp-gluk-sn | mmol/l | mmol/l | 1398 | 180 | 98% | name+unit+values | 0 | [5, 5.7, 6.2, 6.7, 7.2, 7.7, 8.3, 9.1, 10.8] |  |  |  | Fasting plasma |  |
| 1517 | fp-gluk-sn |  |  | 28 | 22 | 2% | name | 100 |  |  | N[28] |  | Fasting plasma |  |
| 1518 | p-gluk-0 | mmol/l | mmol/l | 264 | 197 | 91% | name+unit+values | 0 | [4.6, 4.8, 5, 5.1, 5.3, 5.6, 5.9, 6.3, 7] | AF[0,5.3] | N[61] |  | Plasma |  |
| 1519 | p-gluk-0 |  |  | 26 | 26 | 9% | name | 100 |  |  |  |  | Plasma |  |
| 1520 | p-gluk-0h | mmol/l | mmol/l | 761 | 548 | 99% | name+unit+values | 0 | [4.5, 4.7, 5, 5.2, 5.4, 5.8, 6.1, 6.3, 6.7] |  | A[138] |  | Plasma |  |
| 1521 | p-gluk-0h |  |  | 10 | 10 | 1% | name | 20 |  |  |  |  | Plasma |  |
| 1522 | p-gluk-1 | mmol/l | mmol/l | 42 | 29 | 100% | name+unit | 0 |  | AF[4,10] | N[13] |  | Plasma |  |
| 1523 | p-gluk-1h | mmol/l | mmol/l | 404 | 263 | 71% | name+unit+values | 0 | [5.6, 6.2, 6.8, 7.2, 7.6, 8.1, 8.5, 9, 9.9] |  | A[114] |  | Plasma |  |
| 1524 | p-gluk-1h |  |  | 165 | 93 | 29% | name+values | 6.06 | [5.8, 6.5, 7, 7.5, 7.8, 8.1, 8.5, 9, 10.1] |  |  |  | Plasma |  |
| 1525 | p-gluk-1t | mmol/l | mmol/l | 167 | 104 | 91% | name+unit+values | 0 | [5.3, 5.9, 6.4, 6.7, 7.3, 7.7, 8.3, 8.9, 10.1] | AF[3.44,10.79] AM[4,11.1] | N[155];H[12] |  | Plasma |  |
| 1526 | p-gluk-1t |  |  | 17 | 16 | 9% | name | 100 |  |  |  |  | Plasma |  |
| 1527 | p-gluk-2 | mmol/l | mmol/l | 57 | 40 | 100% | name+unit | 0 |  | AF[4,8.6] | N[12] |  | Plasma |  |
| 1528 | p-gluk-2h | mmol/l | mmol/l | 888 | 652 | 77% | name+unit+values | 0 | [4.8, 5.3, 5.8, 6.2, 6.5, 7.1, 7.7, 8.5, 10] | AF[,7.8] AM[,7.8] | N[16];A[200];H[6] |  | Plasma |  |
| 1529 | p-gluk-2h |  |  | 259 | 159 | 23% | name+values | 13.13 | [4.8, 5.4, 5.8, 6.2, 6.5, 6.9, 7.2, 7.8, 8.9] |  |  |  | Plasma |  |
| 1530 | p-gluk-2t | mmol/l | mmol/l | 462 | 316 | 89% | name+unit+values | 0 | [4.6, 5.3, 5.8, 6.2, 6.6, 7.2, 7.9, 9, 11] | AF[3.79,7.8] AM[4,7.7] | N[306];L[15];H[141] |  | Plasma |  |
| 1531 | p-gluk-2t |  |  | 59 | 54 | 11% | name | 89.83 |  | AF[3.8,7.77] | H[6] |  | Plasma |  |
| 1532 | p-gluk-a2 | mmol/l | mmol/l | 1644 | 1311 | 85% | name+unit+values | 0.06 | [6.1, 7.4, 8.8, 10.1, 11.3, 12.7, 14.3, 16.7, 19.4] |  | N[711] |  | Plasma |  |
| 1533 | p-gluk-a2 |  |  | 284 | 226 | 15% | name+values | 5.99 | [6.4, 7.8, 9.3, 10.2, 11.3, 12.6, 13.7, 15.8, 18.4] |  | N[106] |  | Plasma |  |
| 1534 | p-gluk-o | mmol/l | mmol/l | 1307 | 486 | 88% | name+unit+values | 0.08 | [3.8, 4.3, 4.5, 4.7, 4.9, 5.2, 5.4, 5.9, 6.6] |  | N[188];H[8] |  | Plasma | Qualitative test (also semi-quantitative) |
| 1535 | p-gluk-o |  |  | 186 | 99 | 12% | name | 26.88 |  |  |  |  | Plasma | Qualitative test (also semi-quantitative) |
| 1536 | p-gluk-p | mmol/l | mmol/l | 31 | 25 | 100% | name+unit | 0 |  |  | A[10] |  | Plasma | Upright (standing) |
| 1537 | p-gluk-po | mmol/l | mmol/l | 820 | 282 | 75% | name+unit+values | 0 | [5.7, 6.4, 7.2, 7.8, 8.6, 9.4, 10.2, 11.5, 13.5] |  |  |  | Plasma |  |
| 1538 | p-gluk-po |  |  | 267 | 142 | 25% | name+values | 67.04 | [5.3, 6.1, 6.6, 7.1, 7.7, 8.4, 9.3, 11.4, 12.6] |  |  |  | Plasma |  |
| 1539 | p-gluk-sn | mmol/l | mmol/l | 1252 | 343 | 32% | name+unit+values | 0 | [5.6, 6.2, 6.9, 7.6, 8.7, 10.1, 11.5, 13.6, 16.4] |  | N[1252] |  | Plasma |  |
| 1540 | p-gluk-sn |  |  | 2688 | 413 | 68% | name | 100 |  |  | N[2688] |  | Plasma |  |
| 1541 | p-gluk-vt | mmol/l | mmol/l | 2049 | 1377 | 38% | name+unit+values | 0.05 | [4.5, 4.7, 4.9, 5.1, 5.4, 5.8, 6.5, 7.6, 9.7] | AF[3.87,6.13] | N[154];A[633] |  | Plasma |  |
| 1542 | p-gluk-vt |  | mmol/l | 37 | 37 | 1% | name+unit | 100 |  | AF[4.2,6.15] | N[6] |  | Plasma |  |
| 1543 | p-gluk-vt/0m | mmol/l | mmol/l | 27 | 20 | 100% | name+unit | 0 |  |  |  |  | Plasma |  |
| 1544 | pt-gluk-0h | mmol/l | mmol/l | 955 | 621 | 87% | name+unit+values | 0 | [4.4, 4.6, 4.8, 4.9, 5, 5.2, 5.5, 5.8, 6.5] |  | A[13] |  | Patient |  |
| 1545 | pt-gluk-0h |  |  | 138 | 129 | 13% | name+values | 2.9 | [5, 5.1, 5.2, 5.5, 5.6, 5.8, 6, 6.2, 6.6] |  |  |  | Patient |  |
| 1546 | pt-gluk-1h | mmol/l | mmol/l | 773 | 513 | 99% | name+unit+values | 0 | [5.2, 5.9, 6.4, 6.9, 7.4, 8, 8.6, 9.3, 10.4] |  |  |  | Patient |  |
| 1547 | pt-gluk-1h |  |  | 7 | 7 | 1% | name | 100 |  |  |  |  | Patient |  |
| 1548 | pt-gluk-r |  |  | 15093 | 8338 | 100% | name | 100 |  |  | N[357] |  | Patient | Exercise / functional test |
| 1549 | pt-gluk-r1 |  |  | 74325 | 44050 | 99% | name | 99.94 |  | AF[0.07,6.38] | N[5154];A[66] | Pt-Glukoosi-koe, oraalinen, lyhyt | Patient |  |
| 1550 | pt-gluk-r6 |  |  | 23944 | 12807 | 98% | name | 100 |  |  | N[871] | Pt-Glukoosi-koe, oraalinen, raskaudenaikainen | Patient |  |
| 1551 | u-gluk-0 |  |  | 9319 | 2064 | 100% | name+values | 46.82 | [0, 0, 0, 0, 0, 0, 0, 0, 3] |  | N[8271];A[111] |  | Urine |  |
| 1552 | u-gluk-o | estimate | estimate | 207251 | 58411 | 23% | name+unit+values | 1.09 | [0, 0, 0, 0, 0, 0, 0, 0, 1] |  | N[14378];A[9978] | U -Glukoosi (kval) | Urine | Qualitative test (also semi-quantitative) |
| 1553 | u-gluk-o |  |  | 694624 | 197427 | 77% | name | 100 |  | AF[0,0] AM[0,0] MM[0,0] | N[159570];A[21860] | U -Glukoosi (kval) | Urine | Qualitative test (also semi-quantitative) |
| 1554 | u-gluk-o. |  |  | 25748 | 11469 | 100% | name | 99.96 |  |  | N[6967] |  | Urine |  |

