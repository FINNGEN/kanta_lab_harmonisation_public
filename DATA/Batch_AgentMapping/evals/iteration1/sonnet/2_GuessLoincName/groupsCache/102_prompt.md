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
Here is group 102 of the table. Write the LOINC Long Common Name for every row.

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2812 | s-aukusie | u/ml | u/ml | 25 | 25 | 100% | name+unit | 0 |  |  | N[8] |  | Serum |  |
| 2813 | s-formale | u/ml | u/ml | 8 | 8 | 14% | name+unit | 25 |  |  |  | S -Formaldehydi (k80), IgE-vasta-aineet | Serum |  |
| 2814 | s-formale |  |  | 50 | 49 | 86% | name | 100 |  |  |  | S -Formaldehydi (k80), IgE-vasta-aineet | Serum |  |
| 2815 | s-hirssie | u/ml | u/ml | 13 | 13 | 100% | name+unit | 7.69 |  |  |  | S -Hirssi (f55), IgE-vasta-aineet | Serum |  |
| 2816 | s-kanalie | u/ml | u/ml | 28 | 27 | 78% | name+unit | 0 |  |  | N[13] |  | Serum |  |
| 2817 | s-kanalie |  |  | 8 | 8 | 22% | name | 100 |  |  |  |  | Serum |  |
| 2818 | s-karmpue | u/ml | u/ml | 9 | 9 | 47% | name+unit | 11.11 |  |  |  |  | Serum |  |
| 2819 | s-karmpue |  |  | 10 | 8 | 53% | name | 100 |  |  |  |  | Serum |  |
| 2820 | s-kaseiie | u/ml | u/ml | 251 | 199 | 93% | name+unit+values | 0.8 | [0.01, 0.01, 0.02, 0.05, 0.14, 0.52, 1.2, 3.62, 23.4] |  | N[14];A[94];H[17] |  | Serum |  |
| 2821 | s-kaseiie |  |  | 20 | 19 | 7% | name | 60 |  |  |  |  | Serum |  |
| 2822 | s-kaurae | u/ml | u/ml | 166 | 166 | 50% | name+unit+values | 7.83 | [0.01, 0.02, 0.03, 0.03, 0.06, 0.11, 0.18, 0.3, 0.7] |  | N[40];A[12];H[12] | S -Kaurajauho (f7), IgE-vasta-aineet | Serum |  |
| 2823 | s-kaurae |  |  | 169 | 160 | 50% | name | 94.67 |  |  | N[37] | S -Kaurajauho (f7), IgE-vasta-aineet | Serum |  |
| 2824 | s-kaurjae | u/ml | u/ml | 84 | 82 | 63% | name+unit+values | 0 | [0.01, 0.02, 0.02, 0.03, 0.04, 0.05, 0.09, 0.27, 1.32] | AF[,0.35] | A[13] |  | Serum |  |
| 2825 | s-kiivie | u/ml | u/ml | 107 | 106 | 74% | name+unit+values | 1.87 | [0, 0, 0.01, 0.02, 0.04, 0.08, 0.18, 0.45, 1] |  | N[39];A[13];H[12] | S -Kiivi (f84), IgE-vasta-aineet | Serum |  |
| 2826 | s-kiivie |  |  | 38 | 36 | 26% | name | 100 |  |  |  | S -Kiivi (f84), IgE-vasta-aineet | Serum |  |
| 2827 | s-kisshie | u/ml | u/ml | 4568 | 4215 | 51% | name+unit+values | 1.6 | [0, 0.02, 0.1, 0.24, 0.55, 1.19, 2.39, 5, 13.3] | AF[0,0.35] AM[0,0.35] MF[,0.35] MM[,0.35] | N[1305];A[779];H[1534] | S -Kissan hilse (e1), IgE-vasta-aineet | Serum |  |
| 2828 | s-kisshie |  |  | 4310 | 4149 | 48% | name+values | 91.9 | [0, 0.09, 0.24, 0.48, 0.87, 1.75, 3.72, 6.87, 16.9] | AF[0,0.35] AM[0,0.35] MF[,0.35] MM[,0.35] | N[869];A[147];H[89] | S -Kissan hilse (e1), IgE-vasta-aineet | Serum |  |
| 2829 | s-koirhie | u/ml | u/ml | 4550 | 4202 | 52% | name+unit+values | 1.56 | [0.02, 0.06, 0.12, 0.21, 0.37, 0.75, 1.54, 3.45, 8.9] | AF[0,0.35] AM[0,0.35] MF[,0.35] MM[,0.35] | N[1345];A[680];H[1452] | S- Koiran hilse (e5), IgE-vasta-aineet | Serum |  |
| 2830 | s-koirhie |  |  | 4176 | 4026 | 48% | name+values | 91.38 | [0.02, 0.11, 0.21, 0.35, 0.57, 1.09, 1.95, 3.7, 8.42] | AF[0,0.35] AM[0,0.35] MF[,0.35] MM[,0.35] | N[791];A[143];H[75] | S- Koiran hilse (e5), IgE-vasta-aineet | Serum |  |
| 2831 | s-munavae | u/ml | u/ml | 1217 | 985 | 32% | name+unit+values | 0.49 | [0.04, 0.12, 0.19, 0.29, 0.39, 0.57, 0.95, 2.19, 12.5] | AF[0,0.35] AM[0,0.35] MF[0,0.35] MM[,0.35] | N[206];A[281];H[328] | S -Munanvalkuainen (f1), IgE-vasta-aineet | Serum |  |
| 2832 | s-munavae |  |  | 2620 | 2551 | 68% | name+values | 96.34 | [0.09, 0.15, 0.25, 0.35, 0.42, 0.51, 0.7, 1.55, 3.14] | AF[0,0.35] AM[0,0.35] MF[0,0.35] MM[,0.35] | N[510];A[28];H[26] | S -Munanvalkuainen (f1), IgE-vasta-aineet | Serum |  |
| 2833 | s-naudlie | u/ml | u/ml | 24 | 22 | 100% | name+unit | 4.17 |  |  | N[11] | S -Naudanliha (f27), IgE-vasta-aineet | Serum |  |
| 2834 | s-nkaseie | u/ml | u/ml | 206 | 157 | 64% | name+unit+values | 0.49 | [0.01, 0.02, 0.05, 0.15, 0.23, 0.49, 0.78, 3.92, 21] |  | N[103];A[8];H[80] | S -Kaseiini, natiivi (f78, nBos d 8), IgE vasta-aineet | Serum |  |
| 2835 | s-nurnate | u/ml | u/ml | 85 | 83 | 78% | name+unit+values | 0 | [0.06, 0.4, 0.7, 1.71, 2.53, 5.04, 10.1, 16.1, 30] | AF[,0.35] | A[36];H[33] | S -Nurminatan siitepöly (g4), IgE-vasta-aineet | Serum |  |
| 2836 | s-nurnate |  |  | 24 | 24 | 22% | name | 66.67 |  |  | A[6] | S -Nurminatan siitepöly (g4), IgE-vasta-aineet | Serum |  |
| 2837 | s-ovomuke | u/ml | u/ml | 467 | 309 | 86% | name+unit+values | 0.21 | [0, 0.01, 0.05, 0.18, 0.48, 1.41, 3.39, 8.4, 34.5] |  | N[70];A[128];H[116] |  | Serum |  |
| 2838 | s-ovomuke |  |  | 73 | 68 | 14% | name | 82.19 |  |  |  |  | Serum |  |
| 2839 | s-paprike | u/ml | u/ml | 115 | 112 | 76% | name+unit+values | 1.74 | [0, 0, 0, 0.01, 0.01, 0.01, 0.01, 0.04, 0.15] |  | N[40] | S -Paprika (f218), IgE-vasta-aineet | Serum |  |
| 2840 | s-paprike |  |  | 36 | 32 | 24% | name | 100 |  |  | N[8] | S -Paprika (f218), IgE-vasta-aineet | Serum |  |
| 2841 | s-persike | u/ml | u/ml | 45 | 44 | 73% | name+unit | 2.22 |  |  | N[6];A[17] | S -Persikka (f95), IgE-vasta-aineet | Serum |  |
| 2842 | s-persike |  |  | 17 | 16 | 27% | name | 100 |  |  |  | S -Persikka (f95), IgE-vasta-aineet | Serum |  |
| 2843 | s-perunae | u/ml | u/ml | 51 | 49 | 69% | name+unit | 3.92 |  |  | N[13];A[7] | S -Peruna (f35), IgE-vasta-aineet | Serum |  |
| 2844 | s-perunae |  |  | 23 | 23 | 31% | name | 100 |  |  |  | S -Peruna (f35), IgE-vasta-aineet | Serum |  |
| 2845 | s-pinsiee | u/ml | u/ml | 31 | 29 | 74% | name+unit | 3.23 |  |  | N[18] |  | Serum |  |
| 2846 | s-pinsiee |  |  | 11 | 9 | 26% | name | 100 |  |  |  |  | Serum |  |
| 2847 | s-porkkae | u/ml | u/ml | 76 | 76 | 63% | name+unit+values | 5.26 | [0, 0, 0.01, 0.02, 0.03, 0.05, 0.14, 0.41, 1.48] | AF[0,0.35] | N[27];A[7];H[9] | S -Porkkana (f31), IgE-vasta-aineet | Serum |  |
| 2848 | s-porkkae |  |  | 45 | 43 | 37% | name | 100 |  |  |  | S -Porkkana (f31), IgE-vasta-aineet | Serum |  |
| 2849 | s-pääryne | u/ml | u/ml | 29 | 29 | 100% | name+unit | 0 |  |  | N[9] |  | Serum |  |
| 2850 | s-seessie | u/ml | u/ml | 47 | 46 | 53% | name+unit | 4.26 |  |  | N[25];H[10] | S -Seesaminsiemen (f10), IgE-vasta-aineet | Serum |  |
| 2851 | s-seessie |  |  | 41 | 41 | 47% | name | 100 |  |  | N[12] | S -Seesaminsiemen (f10), IgE-vasta-aineet | Serum |  |
| 2852 | s-sinappe | u/ml | u/ml | 31 | 29 | 100% | name+unit | 6.45 |  |  | N[10];H[6] |  | Serum |  |
| 2853 | s-sitruue |  |  | 32 | 28 | 36% | name | 71.88 |  |  |  |  | Serum |  |
| 2854 | s-soijae | u/ml | u/ml | 320 | 296 | 50% | name+unit+values | 0 | [0.01, 0.01, 0.03, 0.05, 0.11, 0.18, 0.39, 0.86, 2.77] | AF[0,0.35] AM[,0.35] MF[0,0.35] MM[,0.35] | N[24];A[68];H[31] |  | Serum |  |
| 2855 | s-soijape | u/ml | u/ml | 596 | 555 | 20% | name+unit+values | 2.52 | [0.01, 0.04, 0.08, 0.12, 0.17, 0.26, 0.37, 0.65, 1.39] | AF[,0.35] AM[,0.35] MF[,0.35] MM[,0.35] | N[209];A[42];H[126] | S -Soijapapu (f14), IgE-vasta-aineet | Serum |  |
| 2856 | s-soijape |  |  | 2459 | 2386 | 80% | name | 98.33 |  | AF[0,0.35] AM[0,0.35] MF[,0.35] MM[,0.35] | N[491] | S -Soijapapu (f14), IgE-vasta-aineet | Serum |  |
| 2857 | s-valksie | u/ml | u/ml | 48 | 48 | 68% | name+unit | 2.08 |  |  | N[20] |  | Serum |  |
| 2858 | s-valksie |  |  | 23 | 19 | 32% | name | 100 |  |  |  |  | Serum |  |

