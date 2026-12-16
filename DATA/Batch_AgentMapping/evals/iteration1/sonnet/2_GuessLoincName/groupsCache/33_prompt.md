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
Here is group 33 of the table. Write the LOINC Long Common Name for every row.

| row_id | TEST_NAME | MEASUREMENT_UNIT | UNIT | n | n_subjects | unit_share | evidence_level | value_missing_p | value_deciles | reference_ranges | test_outcome | LongName | prefix_meaning | suffix_meaning |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 775 | ab-k | mmol/l | mmol/l | 1089 | 614 | 97% | name+unit+values | 0 | [3.4, 3.6, 3.8, 3.9, 4, 4.1, 4.2, 4.5, 4.8] | AM[3.3,4.8] | A[159] |  | Arterial blood |  |
| 776 | ap-na | mmol/l | mmol/l | 50288 | 10809 | 100% | name+unit+values | 0.07 | [131, 133, 135, 136, 137, 138, 139, 140, 142] | AF[137,144] AM[137,144] MF[137,144] MM[137,144] | N[16];A[18534];L[4460];LL[632];H[452] |  |  | Native preparation |
| 777 | ap-na |  |  | 240 | 225 | 0% | name | 92.92 |  | AM[137,144] | A[11];L[6] |  |  | Native preparation |
| 778 | cb-k | mmol/l | mmol/l | 61 | 11 | 100% | name+unit | 0 |  |  | A[37] |  | Capillary blood |  |
| 779 | cb-na | mmol/l | mmol/l | 57 | 9 | 100% | name+unit | 0 |  |  |  |  | Capillary blood | Native preparation |
| 780 | cp-na | mmol/l | mmol/l | 305 | 133 | 94% | name+unit+values | 0 | [132, 134, 136, 137, 138, 139, 140, 142, 143] |  | A[13] |  |  | Native preparation |
| 781 | cp-na |  |  | 18 | 10 | 6% | name | 100 |  |  |  |  |  | Native preparation |
| 782 | crp,tk |  | mg/l | 13305 | 4161 | 100% | name+unit+values | 33.01 | [2, 5, 7, 11, 15, 22, 30, 46, 73] | AF[0,10] AM[,10] MF[,10] MM[,10] | N[7830];H[5428] |  |  |  |
| 783 | crp-p | mg/l | mg/l | 1050 | 388 | 74% | name+unit+values | 0 | [7, 11, 15, 21, 28, 36, 49, 68, 105] | AF[0,10] AM[0,10] | N[205];A[845] |  |  | Upright (standing) |
| 784 | crp-p |  |  | 364 | 251 | 26% | name | 100 |  | AF[0,10] AM[0,10] | N[350];A[14] |  |  | Upright (standing) |
| 785 | du-k | mmol/24h | mmol/24h | 19 | 19 | 1% | name+unit | 0 |  |  |  | dU-Kalium | 24-hour urine |  |
| 786 | du-k |  |  | 840 | 658 | 28% | name+values | 74.64 | [41, 50, 57, 67, 78, 89, 103, 114, 132] | AF[60,90] AM[60,90] | N[14];A[120];L[14];H[27] | dU-Kalium | 24-hour urine |  |
| 787 | du-na | mmol | mmol/24h | 2947 | 2295 | 73% | name+unit+values | 0.24 | [77, 98, 115, 133, 152, 170, 194, 225, 274] | AF[127.24,240.11] AM[128.67,240.09] | N[448];A[1095];L[167];H[116] | dU-Natrium | 24-hour urine | Native preparation |
| 788 | du-na | mmol/24h | mmol/24h | 62 | 54 | 2% | name+unit | 0 |  |  | L[13] | dU-Natrium | 24-hour urine | Native preparation |
| 789 | fp-ck | u/l | u/l | 70 | 46 | 100% | name+unit | 0 |  |  | A[8] |  | Fasting plasma |  |
| 790 | fp-k | mmol/l | mmol/l | 4399 | 1405 | 100% | name+unit+values | 0 | [3.6, 3.8, 3.9, 3.9, 4, 4.1, 4.2, 4.3, 4.5] | AF[3.42,4.8] AM[3.45,4.8] | A[279] |  | Fasting plasma |  |
| 791 | fp-na | mmol/l | mmol/l | 6047 | 1562 | 100% | name+unit+values | 0 | [136, 138, 139, 140, 140, 141, 141, 142, 143] | AF[137,144] AM[137,144] | A[920] |  | Fasting plasma | Native preparation |
| 792 | fp-na |  |  | 18 | 18 | 0% | name | 11.11 |  |  |  |  | Fasting plasma | Native preparation |
| 793 | p-ck | u/l | u/l | 295984 | 131822 | 98% | name+unit+values | 0.04 | [43, 58, 71, 86, 104, 129, 169, 252, 539] | AF[34.91,210] AM[41.21,295.11] MF[34.46,206.91] MM[48.36,396.38] | N[50705];A[57995];L[5150];H[15697];HH[60] | P -Kreatiinikinaasi | Plasma |  |
| 794 | p-ck |  |  | 4617 | 3543 | 2% | name | 100 |  | AF[35,210] AM[41.95,303.36] | N[76];A[843];L[242] | P -Kreatiinikinaasi | Plasma |  |
| 795 | p-k | mmol/l | mmol/l | 8010147 | 428004 | 99% | name+unit+values | 0.03 | [3.5, 3.7, 3.8, 3.9, 4, 4.1, 4.2, 4.3, 4.6] | AF[3.35,4.83] AM[3.36,4.83] MF[3.31,5.12] MM[3.31,5.14] | N[2311816];A[472058];AA[250];L[122630];LL[8884];H[111947];HH[4717] | P -Kalium | Plasma |  |
| 796 | p-k |  |  | 106074 | 54980 | 1% | name | 100 |  | AF[3.44,4.81] AM[3.44,4.8] MF[3.42,4.86] MM[3.38,4.87] | N[3388];A[3962];AA[18];L[33];H[86] | P -Kalium | Plasma |  |
| 797 | p-na | mmol/l | mmol/l | 7876560 | 428034 | 99% | name+unit+values | 0.02 | [134, 136, 138, 139, 140, 140, 141, 142, 143] | AF[137,144.41] AM[137,144.42] MF[137,144.84] MM[137,144.87] | N[1836407];A[1192275];AA[19];L[634526];LL[8935];H[90631];HH[520] | P -Natrium | Plasma | Native preparation |
| 798 | p-na |  |  | 89310 | 45771 | 1% | name | 100 |  | AF[137,144.02] AM[137,144.02] MF[137,144.03] MM[137,144.12] | N[1334];A[6987];AA[12];L[64];H[12] | P -Natrium | Plasma | Native preparation |
| 799 | p-na. | mmol/l | mmol/l | 1467 | 727 | 100% | name+unit+values | 0 | [135, 137, 138, 140, 141, 141, 142, 143, 144] | AF[137,145] | A[295] |  | Plasma |  |
| 800 | p-na: | mmol/l | mmol/l | 621 | 280 | 100% | name+unit+values | 0 | [132, 134, 135, 136, 138, 139, 140, 141, 142] |  | A[266] |  | Plasma |  |
| 801 | p-nak |  |  | 261989 | 31393 | 100% | name | 100 |  |  |  |  | Plasma |  |
| 802 | p-nap | mmol/l | mmol/l | 342 | 109 | 100% | name+unit+values | 0.29 | [133, 135, 137, 139, 140, 141, 142, 143, 145] | AF[137,145] AM[137,145] | N[224];L[91];H[27] |  | Plasma |  |
| 803 | s-k | mmol/l | mmol/l | 158734 | 80052 | 99% | name+unit+values | 0 | [3.8, 4, 4.1, 4.2, 4.2, 4.3, 4.4, 4.5, 4.6] | AF[3.58,5.02] AM[3.59,5.02] MF[3.6,5.05] MM[3.57,5.02] | N[60650];A[255];L[2666];H[1676] | S -Kalium | Serum |  |
| 804 | s-k |  |  | 1609 | 1325 | 1% | name+values | 78.31 | [3.6, 4, 4.1, 4.2, 4.2, 4.3, 4.4, 4.6, 4.8] | AF[3.6,5.02] AM[3.61,5.07] | N[176];L[364] | S -Kalium | Serum |  |
| 805 | s-na | mmol/l | mmol/l | 141108 | 75514 | 99% | name+unit+values | 0 | [137, 139, 139, 140, 140, 141, 141, 142, 143] | AF[136.98,145.02] AM[136.97,145.03] MF[136.95,145.13] MM[137,145] | N[53253];A[559];L[7513];H[525] | S -Natrium | Serum | Native preparation |
| 806 | s-na |  |  | 1010 | 794 | 1% | name+values | 69.6 | [134, 137, 138, 139, 140, 140, 141, 141, 142] | AF[136.9,145.09] AM[136.81,145.19] | N[160];A[12];L[291] | S -Natrium | Serum | Native preparation |
| 807 | u-k | mmol/l | mmol/l | 3795 | 2826 | 89% | name+unit+values | 0.34 | [12, 17, 22, 27, 32, 38, 44, 53, 71] |  | N[546] | U -Kalium | Urine |  |
| 808 | u-k |  |  | 489 | 440 | 11% | name+values | 24.54 | [13, 17, 21, 24, 28, 33, 39, 47, 59] |  | N[42] | U -Kalium | Urine |  |
| 809 | u-na | mmol/l | mmol/l | 9746 | 6910 | 77% | name+unit+values | 1.22 | [24, 32, 40, 48, 57, 68, 81, 98, 128] |  | N[1269] | U -Natrium | Urine | Native preparation |
| 810 | u-na |  |  | 2974 | 2419 | 23% | name+values | 77.27 | [27, 36, 43, 52, 60, 68, 78, 92, 111] |  | N[189] | U -Natrium | Urine | Native preparation |
| 811 | vp-na | mmol/l | mmol/l | 10895 | 4607 | 98% | name+unit+values | 0 | [133, 135, 137, 138, 139, 140, 140, 141, 143] | AF[137,145] AM[137,145] MF[137,145] MM[137,145] | A[3165] |  |  | Native preparation |
| 812 | vp-na |  |  | 174 | 169 | 2% | name | 100 |  |  |  |  |  | Native preparation |

