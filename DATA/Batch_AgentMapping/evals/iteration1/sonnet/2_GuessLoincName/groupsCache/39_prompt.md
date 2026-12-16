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
Here is group 39 of the table. Write the LOINC Long Common Name for every row.

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 973 | ab-chb | g/l | g/l | 1200 | 536 | 98% | name+unit+values | 0 | [109, 118, 121, 127, 130, 136, 140, 146, 152] |  |  |  | Arterial blood |  |
| 974 | ab-chb |  |  | 28 | 25 | 2% | name | 100 |  |  |  |  | Arterial blood |  |
| 975 | ab-hb | g/l | g/l | 329964 | 31049 | 97% | name+unit+values | 0 | [87, 94, 99, 104, 109, 116, 122, 130, 140] | AF[117,155] AM[134,167] MF[116.29,154.29] MM[118.69,155.94] | N[64637];A[6488];L[200019];H[1805] |  | Arterial blood |  |
| 976 | ab-hb |  |  | 9323 | 2128 | 3% | name | 99.84 |  | AF[117,155] AM[134,167] | N[75] |  | Arterial blood |  |
| 977 | ab-thb | g/l | g/l | 48639 | 10234 | 100% | name+unit+values | 0 | [87, 95, 101, 108, 114, 121, 127, 136, 147] | AF[117,155] AM[134,167] MF[117,155] MM[134,167] | A[25922];L[6534];H[343] |  | Arterial blood |  |
| 978 | b-hb | g/l | g/l | 11790216 | 477115 | 99% | name+unit+values | 0.02 | [99, 111, 119, 125, 131, 135, 140, 145, 152] | AF[117,155] AM[133.99,167] MF[115.97,151.48] MM[119.78,155.18] | N[2081934];A[2983161];AA[181];L[1425414];LL[25924];H[107624] | B -Hemoglobiini | Blood |  |
| 979 | b-hb |  |  | 95871 | 43925 | 1% | name | 100 |  | AF[117.19,155.12] AM[133.77,166.82] MF[117.41,155.48] MM[126.74,161.88] | N[2584];A[24002];AA[16];L[302];H[20] | B -Hemoglobiini | Blood |  |
| 980 | b-hb: | g/l | g/l | 625 | 280 | 100% | name+unit+values | 0 | [92, 100, 109, 115, 120, 125, 132, 139, 148] |  | A[385] |  | Blood |  |
| 981 | b-hbp | g/l | g/l | 6698 | 4247 | 100% | name+unit+values | 0 | [122, 129, 133, 136, 140, 143, 147, 151, 158] | AF[117,155] AM[134,167] MF[117,155] | N[928];L[703];H[277] |  | Blood |  |
| 982 | b-hbp |  |  | 11 | 10 | 0% | name | 100 |  |  |  |  | Blood |  |
| 983 | b-hg | nmol/l | nmol/l | 73 | 48 | 57% | name+unit | 4.11 |  |  | N[17];A[12];H[13] | B -Elohopea | Blood |  |
| 984 | b-hg |  |  | 56 | 30 | 43% | name | 100 |  |  |  | B -Elohopea | Blood |  |
| 985 | b-thb | g/l | g/l | 11963 | 5390 | 98% | name+unit+values | 2.4 | [93, 104, 112, 120, 127, 133, 140, 146, 156] | AF[117,155] AM[134,167] | A[5797] |  | Blood |  |
| 986 | b-thb |  |  | 192 | 157 | 2% | name | 93.23 |  | AM[134,167] | A[9] |  | Blood |  |
| 987 | cb-chb | g/l | g/l | 262 | 108 | 94% | name+unit+values | 0 | [109, 115, 124, 127, 133, 140, 143, 152, 161] |  |  |  | Capillary blood |  |
| 988 | cb-chb |  |  | 16 | 8 | 6% | name | 100 |  |  |  |  | Capillary blood |  |
| 989 | cb-hb | g/l | g/l | 16463 | 6313 | 87% | name+unit+values | 0 | [97, 107, 115, 121, 128, 134, 140, 147, 157] | AF[125,160] MF[115.61,147.21] | N[128];A[141];L[16] |  | Capillary blood |  |
| 990 | cb-hb |  |  | 2547 | 2040 | 13% | name | 100 |  |  | N[18] |  | Capillary blood |  |
| 991 | cb-thb | g/l | g/l | 22 | 19 | 100% | name+unit | 0 |  |  |  |  | Capillary blood |  |
| 992 | li-hb |  |  | 52 | 49 | 100% | name | 100 |  |  | N[10] | Li-Hemoglobiini | Cerebrospinal fluid |  |
| 993 | mb-hb | g/l | g/l | 3102 | 268 | 97% | name+unit+values | 0 | [90, 95, 100, 104, 107, 110, 114, 119, 127] |  | N[82];L[510] |  |  |  |
| 994 | mi-2b |  |  | 1433 | 1286 | 100% | name | 100 |  |  | N[26] |  |  |  |
| 995 | p-hb | g/l | g/l | 37 | 25 | 0% | name+unit | 0 |  |  |  | P -Hemoglobiini | Plasma |  |
| 996 | p-hb | mg/l | mg/l | 8610 | 1572 | 91% | name+unit+values | 0.12 | [31, 39, 46, 53, 60, 69, 80, 96, 133] | AF[6.09,49.96] AM[8.8,50] MF[,50] MM[0,50] | N[867];A[3808];H[1657] | P -Hemoglobiini | Plasma |  |
| 997 | p-hb |  |  | 857 | 678 | 9% | name+values | 53.91 | [58, 89, 111, 124, 133, 140, 148, 153, 159] | AF[10,48.22] AM[10,47.71] | N[82];A[63];H[16];HH[10] | P -Hemoglobiini | Plasma |  |
| 998 | p-hcg | iu/l | iu/l | 932 | 406 | 3% | name+unit+values | 0 | [3.6, 10.3, 26.6, 65.5, 184.8, 467.6, 1384, 5083, 14820] | AF[0,4.98] | N[21];A[652] | P -Koriongonadotropiini | Plasma |  |
| 999 | p-hcg | u/l | u/l | 13836 | 6252 | 44% | name+unit+values | 11.13 | [0, 1.8, 5.4, 25, 103, 348, 1115, 3737, 18600] | AF[0,3.06] AM[0,4.87] MF[0,2.89] | N[374];A[3640];H[2020] | P -Koriongonadotropiini | Plasma |  |
| 1000 | p-hcg |  |  | 16479 | 8931 | 53% | name+values | 94.95 | [2, 12, 34, 96, 269, 806, 2791, 7190, 31360] | AF[0,3.58] AM[0,4.7] MF[0,4.8] | N[2063];A[96];H[264] | P -Koriongonadotropiini | Plasma |  |
| 1001 | p-he4 | pmol/l | pmol/l | 2658 | 1988 | 100% | name+unit+values | 0.11 | [39, 43, 47, 51, 56, 63, 73, 93, 146] | AF[0,83.17] | N[184];A[201];H[94] | P -Epididymaalinen antigeeni 4 (HE4) | Plasma |  |
| 1002 | p-he4 |  |  | 7 | 7 | 0% | name | 100 |  |  |  | P -Epididymaalinen antigeeni 4 (HE4) | Plasma |  |
| 1003 | p-shbg | nmol/l | nmol/l | 791 | 465 | 51% | name+unit+values | 0 | [18, 23, 27, 30, 34, 38, 43, 51, 64] | AM[18.34,63.11] | N[17];A[160] |  | Plasma |  |
| 1004 | p-shbg |  |  | 771 | 423 | 49% | name+values | 4.15 | [17, 22, 26, 31, 35, 41, 47, 56, 71] | AF[31.27,127.18] AM[19.31,66.78] | A[245] |  | Plasma |  |
| 1005 | s-hcg | iu/l | iu/l | 2282 | 1179 | 9% | name+unit+values | 0 | [2, 4, 11.1, 40.8, 137, 385, 942, 3009, 13610] | AF[0,4.39] AM[0,1.03] | N[168];A[733];H[485] | S -Koriongonadotropiini | Serum |  |
| 1006 | s-hcg | u/l | u/l | 6048 | 2835 | 24% | name+unit+values | 0.08 | [6, 20.6, 67, 173, 360, 659, 1450, 4172, 16210] | AF[0,4.97] | N[72];A[305];H[967] | S -Koriongonadotropiini | Serum |  |
| 1007 | s-hcg |  |  | 17084 | 9468 | 67% | name+values | 96.34 | [8.2, 18.4, 41, 113, 308.3, 899, 3196, 10000, 38880] | AF[0,4.65] AM[0,1.04] MF[0,4.68] MM[0,1] | N[2809];A[204];H[11] | S -Koriongonadotropiini | Serum |  |
| 1008 | s-he4 | pmol/l | pmol/l | 11330 | 8065 | 96% | name+unit+values | 0 | [32, 37, 42, 47, 53, 61, 73, 98, 180] | AF[0,85.63] | N[1349];A[1193];H[586] | S -Epididymaalinen antigeeni 4 (HE4) | Serum |  |
| 1009 | s-he4 |  |  | 430 | 387 | 4% | name+values | 44.42 | [29, 32, 35, 40, 43, 46, 51, 61, 81] | AF[0,77.78] | N[6];A[21] | S -Epididymaalinen antigeeni 4 (HE4) | Serum |  |
| 1010 | s-shbg | nmol/l | nmol/l | 33706 | 18032 | 98% | name+unit+values | 0 | [17, 21, 25, 29, 33, 38, 44, 52, 65] | AF[24.72,139.5] AM[16.95,70.81] | N[10671];A[2163];L[1893];LL[16];H[1414] | S -Sukupuolihormoneja sitova globuliini | Serum |  |
| 1011 | shbg | nmol/l | nmol/l | 26 | 18 | 100% | name+unit | 0 |  |  |  |  |  |  |
| 1012 | u-hb |  |  | 104 | 89 | 100% | name | 92.31 |  |  | N[14] | U -Hemoglobiini | Urine |  |
| 1013 | u-hg | nmol/l | nmol/l | 110 | 43 | 79% | name+unit | 0.91 |  |  |  | U -Elohopea | Urine |  |
| 1014 | u-hg |  |  | 30 | 23 | 21% | name | 100 |  |  |  | U -Elohopea | Urine |  |
| 1015 | ua-hb | g/l | g/l | 181 | 180 | 100% | name+unit+values | 0 | [140, 147, 154, 161, 165, 169, 175, 180, 187] |  | N[51] |  | Umbilical artery blood |  |
| 1016 | uv-hb | g/l | g/l | 42 | 42 | 100% | name+unit | 0 |  |  | N[18] |  | Umbilical venous blood |  |
| 1017 | vb-hb | g/l | g/l | 65623 | 18443 | 96% | name+unit+values | 0 | [89, 96, 103, 109, 116, 124, 133, 141, 152] | AF[117,155] AM[134,167] MF[114.4,149.02] MM[118.05,152.07] | N[11704];A[10466];L[22081];H[1472] |  | Venous blood |  |
| 1018 | vb-hb |  |  | 2888 | 1181 | 4% | name+values | 96.05 | [113, 121, 129, 132, 135, 139, 143, 146, 154] | AF[117,155] AM[134,167] | N[19];A[30] |  | Venous blood |  |
| 1019 | vb-sbc | mmol/l | mmol/l | 86 | 79 | 100% | name+unit+values | 0 | [21.8, 23, 24, 24.8, 25.1, 25.7, 26.6, 27.2, 28.8] |  | A[42] |  | Venous blood |  |
| 1020 | vb-thb | g/l | g/l | 31094 | 11283 | 99% | name+unit+values | 0 | [96, 106, 114, 121, 128, 134, 141, 147, 156] | AF[117,155] AM[134,167] MF[117,155] MM[134,167] | A[7234];L[3267];H[369] |  | Venous blood |  |
| 1021 | vb-thb |  |  | 303 | 277 | 1% | name | 79.87 |  | AF[117,155] AM[134,167] | A[21];L[12] |  | Venous blood |  |

