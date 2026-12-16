# Group 1

Most rows map to Sjogren SSA/SSB serum concepts. Rows without units rely on the name and flags, so presence is inferred, not proven. Rows 12 and 13 have no unit or values, so I left them empty. Ro52 and Ro60 fit the 52kD and 60kD concepts well.

# Group 2

Candidates covered tTG IgA/IgG well. Rows with no unit, values or range were left empty because quantitative vs presence can't be settled. Rows with only a reference range (upper limit 7) were mapped to Units/volume at low/medium certainty. I chose plain Serum concepts, not the "by Immunoassay" variants, as the code states no method. I could not tell whether the Serum or Plasma form was right for rows 15/16, since the Serum or Plasma IgA concept was not offered.

# Group 3

Most rows are autoantibody or allergen IgE tests that map cleanly to Presence or Units/volume concepts. The unit (u/ml or none) chose the property. I left two rows unmapped. Row 32 (deamidated gliadin peptide IgA) had only a method-qualified candidate. Row 37 (pollen mix IgE) had no pollen mix concept. Rows with no stated specimen are low certainty, because I assumed serum. Row 36 (birch pollen) maps to the Silver Birch concept, which is an assumption.

# Group 4

Mapped the rows with a unit (66, 67, 75, 77) confidently to the plain Units/volume Serum or Plasma concepts. I also mapped three rows that have only a numeric reference range (68, 72, 76), with low certainty. I left five name-only rows unmapped (69, 70, 71, 73, 74) because nothing in them fixes the quantity. The candidate list had the right concepts. The guesses were reasonable, and I chose the plain concepts over the method-specific ones because no code names a method.

# Group 5

I mapped the three hCG rows that have a unit (78, 79, 81) and one free-beta row (84). Row 79 shows a wide range of values in U/l, so it fits the Units/volume concept. I left the seven rows with no unit and no values empty (80, 82, 83, 85–88). That includes the RNP antibody rows, where the quantity (presence, units or titer) can't be told from the name alone. The candidate list has no 70kD-specific concept in a clearly matching form. Row 81's guess said "pregnancy test", but the code is only total hCG, so I chose the plain concept.

# Group 6

Differential and calcium rows mapped cleanly. Erythroblast rows (89, 90) left empty: the candidates held no erythroblast concept, only nucleated erythrocytes, which I did not want to assume. Row 96 has no unit or values, so I left it empty. Automated count was assumed for the differentials because it is the dominant concept, though the codes do not state a method. The RDW % rows went to the plain Red Blood Cells concept, since the code names no method.

# Group 7

All 26 rows were mapped to hematocrit, MCV or RDW concepts. I set the name-only rows to low certainty. The candidate list held the right concepts. For RDW I chose the "in Red Blood Cells by Automated count" concept, 3019897, over the plainer 3002385 (no method). The code doesn't state a method, so the plainer concept may be the better choice; I took the automated-count one because it is the usual form for an analyser result. Rows 107, 112, 116, 118, 120, 122 and 129 have no unit or values. I mapped them from the name and the reference ranges anyway, since each test has one dominant LOINC form.

# Group 8

All 14 rows are automated white-cell differentials, and the candidate list had the right concept for each. Rows 134-144 don't state the specimen. I assumed blood, which is the usual specimen for these codes, so I rated them medium. Row 137 has the prefix L (leukocyte), but I mapped it to the blood-based percentage concept, because "L" here most likely marks a blood count. Names like "konediffi" and "diffi" say the differential was machine-run, so I chose the automated-count concepts. I didn't choose the "Pure number fraction" concepts because their record counts are tiny, and the % unit fits the standard concepts.

# Group 9

Nearly all rows mapped to the plain differential-count concepts. "Automaatio" in a name was taken as stating an automated count. Absolute-count names with no method got the plain concepts. Rows 158/159/162/165/166 are named "absoluuttiset" but carry a % unit, so I used the percent concepts. Row 146 (erythroblasts) has no exact candidate, so I mapped it to nucleated erythrocytes by automated count with medium certainty. Rows with no unit or values were mapped from the name only, because "absoluuttiset" or "absol.arvot" fixes the quantity as a count.

# Group 10

All rows mapped. The guesses were mostly sound. For rows 187, 192 and 193 the guess added "by Automated count", and I took the plain concept because the code doesn't state a method. The `name`-only rows (188, 190, 202, 205) are low certainty because the quantity isn't fixed by a unit. Even so, each analyte has an obvious usual form.

# Group 11

Most rows mapped to plain or manual-count differential concepts. Rows with no unit were mapped only where the reference range makes the % quantity clear; those are marked low. Row 227 (polymorphonuclear cells in synovial fluid) had no matching candidate. Rows 229 and 231 have no unit or values, so I left them unmapped.

# Group 12

All rows with mmol/l mapped to plain HDL or LDL [Moles/volume] in Serum or Plasma. These are the high-use, in-target concepts, and they carry no method qualifier. I left the unitless, valueless rows (233, 235, 237, 240, 242, 246, 247, 250, 252) empty. Mass and moles forms both exist, so the name alone doesn't fix the property. Row 246 names plasma, but the candidates had no Plasma-only HDL concept. The typo spellings (kolestroli) were easy to read.

# Group 13

All rows map to the albumin-corrected calcium concept in Serum or Plasma (mmol/L). The candidate list had no plasma-only concept, so plasma rows use the Serum or Plasma concept. Rows without a unit rely on the reference range of 2.15-2.51, which indicates mmol/l, so I gave them medium certainty.

# Group 14

Most rows map to ionized calcium [Moles/volume] in Serum or Plasma. Four name-only rows (268, 270, 273, 282) have no unit or values, so I left them empty. Row 274 "(7.4)" maps to the pH-adjusted concept, and row 267 "cb-" maps to the capillary blood concept. Row 280 (patient prefix) is low certainty because the code gives no specimen. The candidate list had every concept I needed.

# Group 15

Every row in this group is ionized calcium, so the work was choosing the specimen and whether the pH 7.4 adjustment applies. The candidate list had every concept I needed. I mapped rows with a unit or values. I left the eight name-only rows empty (287, 289, 291, 293, 302, 306, 309, 312), because the name alone doesn't fix the property: mass and molar forms both exist. Their sibling rows with units are all mmol/l, and I didn't borrow that. The capillary pH-adjusted concept (3039602) has 0 records but is the exact match for row 288. Specimen is often missing from the code. In those rows I used the generic Serum or Plasma concept, and I rated them medium.

# Group 16

All 24 rows mapped to three concepts: total PSA, free PSA and the free/total ratio, all in Serum or Plasma. The candidate list covered all three. I chose the plain Serum or Plasma concepts, because no row's name states a method such as immunoassay. Rows with no unit or values (315, 319, 323, 327, 335) are medium certainty. For those I relied on the analyte name and, where present, a reference range of about 0–6 for total PSA or about 26–100 for the ratio.

# Group 17

Nearly all rows are CRP mass/volume in serum/plasma; the herkkä rows (345, 364) map to the high-sensitivity concept. Row 347 (blood, rapid) is the only uncertain one: the rapid immunoassay concept 1469985 has zero records, and no plain blood concept exists in the list. The 'pika' rows in serum or plasma have no rapid concept, so I used the plain one. Rows with no unit were mapped from reference ranges, which fit mg/l.

# Group 18

All rows mapped to two concepts: iron saturation (mass fraction, %) and soluble transferrin receptor (mass/volume). The guesses for the receptor rows said "Transferrin receptor" without "soluble", but the candidate list had the soluble concept and the code names liukoinen, so I used that. Rows with no unit or values (368, 378, 382) are low certainty. The molar-fraction iron saturation concept (3009814) was not chosen, since % with these values fits the mass-fraction concept, which has far more records.

# Group 19

Mapped the electrophoresis fractions, LD isoenzymes and NT-proBNP/BNP well. D-dimer (mg/l) was mapped to the FEU concept from the unit only, so certainty is low. eGFR names state no formula, so the CKD-EPI 2021 choice is a guess. Rows with no unit or values were left empty where the property is unsettled. The celiac screening panel had no matching panel candidate.

# Group 20

Most rows are name-only immunoblot antibody codes, mapped to Presence concepts by immunoblot. The two scleroderma panel rows (420, 436) have no panel candidate, so they are left empty. Row 421 (Borrelia confirmatory test) is left empty because the code does not say whether it is IgG or IgM. All other rows are mapped from the name alone, so most are medium or low certainty.

# Group 21

All rows mapped to calculated free testosterone (pmol/l) or the free/total ratio for the % rows. Rows with no unit (445, 453, 457) rely on convention, so they are medium or low. The % rows use the in-target free/total concept, which carries no mass-ratio wording, so it is only a reasonable fit. The candidate list was adequate.

# Group 22

Mapped the perusterveyspaketti (basic health package) rows to common serum/plasma chemistry concepts. Left blood count panels, the thyroid antibody panel, the unit-less CRP row and the erythroblast rows unmapped: no exact panel candidate, or no quantity evidence. Erythroblasts could arguably map to Nucleated erythrocytes in Blood (3001490) but I judged it uncertain.

# Group 23

All seven rows are FSH and map to the plain, high-use Serum or Plasma concept 3023323. No plasma-only concept was among the candidates, so the p- rows use the Serum or Plasma term. The suffixes (pi) and (ko) are unexplained and were not treated as qualifiers. Row 478 has no unit or values, so its quantity rests on FSH's usual reporting form.

# Group 24

Most rows mapped. Row 484 (HE4, no unit or values) was left empty because the quantity can't be fixed. Row 486 has no specimen, so I assumed serum or plasma, with low certainty. The osmolality rows with no unit were mapped to the plain concept. Their osmolality values fit it, and osmolality has only one common form. Ustekinumab only had an immunoassay-method candidate, so I used it. The guess "Epididymal secretory protein E4" was a different name for HE4, but the search still found the right concept.

# Group 25

Most rows mapped from the name and unit. Rows 534 and 535 (time in therapeutic range) had no matching candidate. Row 505 is a billing code, so I left it unmapped. The specimen and property are uncertain for the unit-less rows (511, 516, 521, 522, 537). The phospho-tau, ANCA pattern and EKG rows are approximate matches. The guess-based search missed some concepts, for example TTR and a phospho-tau concept without a site number.

# Group 26

Most rows mapped cleanly (blood gas, INR, triglyceride, lactate). Gaps: no Hb-in-RBC concept, so row 540/541 left empty (values look like MCHC but name says hemoglobin concentration). HbA1c mmol/mol (IFCC) has no mmol/mol candidate, only % concepts, so rows 551/552 were left empty. The candidate list has no plasma-only sodium or PTH concept; I used Serum or Plasma. Rows with no unit and no values were mapped only where the name or reference range fixed the quantity.

# Group 27

Most rows are ALT, AST, GGT, urine albumin/creatinine, C-peptide, 25-OH vitamin D and holo-transcobalamin, and the candidate list covered them. I picked the `[Ratio]` urine albumin/creatinine concept (3020682, g/mol) over the `[Mass Ratio]` one, because mg/mmol is the same unit as g/mol. The candidates have no molar "1 hour post meal" C-peptide, so rows 605-607 went to the generic post-meal concept with low certainty. I mapped the name-only rows (no unit, no values) for enzymes and ratios because each analyte has one usual LOINC form. For the fS-C-peptide row I chose plain serum/plasma, not the fasting concept, since fasting is not part of the specimen.

# Group 28

Most routine analytes (CRP, Hb, platelets, lymphocytes, Ca++, immunoglobulins) mapped well. The ANA rows with a titre unit went to a generic SNOMED titer concept because no clearly right LOINC titer was in the list. Rows with no unit and no values (ANA, ca++, cd4, rf) were left empty. The tb1 and tb2 codes are cryptic, and I mapped them to TRAb on a weak basis, so they are low certainty. I mapped hct, whose values are fractions despite the % unit, to the calculated hematocrit concept.

# Group 29

Most blood-count codes mapped cleanly using unit (% vs e9/l). Rows with no unit and no values (647, 658), the ambiguous hbov (648) and mda5 (654) were left empty. Row 644 (no unit, values 1-7) is a weak count guess. The MCV and MCH choices rely on plain/automated-count candidates since the code states no method.

# Group 30

Most rows mapped well (GGT, ACTH, aPTT, PCT, sTfR, troponins, antithrombin). Unmapped: p-pct-o (no Presence concept offered) and p-ttr (no transthyretin concept in the candidates, which had only a 'Mass in Blood' one). I read p-tt and p-tt. as PT activity in % (Quick) because the % unit and the 70-130 range fit, not thrombin time as the guess said. That is a low-certainty call. p-pc's method is an assumption: the code doesn't say chromogenic. Troponin rows without 'h' went to the plain concept. No-unit rows were mapped only where the analyte has one usual form or the reference ranges fix the unit.

# Group 31

Nearly all rows mapped to common serum or plasma concepts. Rows with no unit and no values (714, 717, 721, 741, 745) were mapped with low or medium certainty on analyte-typical property. Row 713/714 'ap-cl' is arterial plasma chloride; the decoded 'Clearance' suffix is a spurious decode and was ignored. The candidate list covered every analyte.

# Group 32

Most rows mapped cleanly: p-ca, p-cea and the pleural-fluid ACE, ADA, CEA, LD and differential counts. The no-unit twin rows were mapped to the same concept as their unit-bearing sibling, because the analyte and specimen are fixed by the code and by its reference ranges, not because I copied the sibling. Weak spots: pf-pmn has no polymorphonuclear concept in the list, so I used neutrophils. pf-makro was mapped to the "by Manual count" concept because it was the only pleural macrophage option. pneag has no specimen in its code, so urine is an inference. pt-ekg could be "EKG study" (3013512) rather than the 12-lead panel; I chose the panel, which the guess pointed to.

# Group 33

Most rows mapped easily (Na, K, CK, CRP). Weak spots: ap-/vp- prefixes (arterial/venous plasma) map to blood concepts since no arterial/venous plasma concepts are offered. p-nak mapped to the Na+K panel. crp,tk has an unclear specimen suffix. Rows without unit rely on the analyte having one usual form.

# Group 34

Most CSF and lymphocyte rows mapped well. Rows with no unit and no values (815, 817, 819, 841, 843, 846, 848) were left empty, even though some have reference ranges that suggest a unit. Rows 821 and 823 had no unit but were mapped, because the CSF ACE and ADA concepts only come in an enzymatic-activity form. Row 813 has fractional values (0.17–0.42) under a % unit, so its quantity is doubtful. The HLA row (837) and the temperature row (849) had no suitable candidate. For tau I chose the plain concept, since the code states no method.

# Group 35

Most albumin, prealbumin, iron and factor B rows mapped well. Unit-less antibody rows (ENA, SSA, SSB, Sm, RNP, TPO, RF, treponema) were mapped on the usual LOINC form and are low certainty. I left cU-alb, TIF1-gamma and the mg/g serum albumin row unmapped. The candidate list had no sound match for them, and their quantity can't be fixed from the evidence.

# Group 36

Most rows mapped cleanly to Serum or Plasma concepts. Unit-less rows were mapped only when reference ranges fixed the quantity (calcium, iron, phosphate, PTH, CTX, CgA, C-peptide). Rows 904 (VIP) and 909 (calcitonin) were left empty because nothing fixes mass vs molar. Row 897 (fP-pH) uses the Serum or Plasma pH concept, since no plasma-only pH concept was offered.

# Group 37

Most pH rows mapped cleanly from the prefix and the values. I left rows 922, 927, 929 and 936 empty: they have no unit or values, so molar vs mass quantity can't be fixed. The urine pH rows use the plain urine concept because the codes don't state a test strip. The cord blood and central blood rows (937, 938, 941) rest on inferred prefixes, so I rated them medium.

# Group 38

Most rows mapped easily. Unitless rows rely on typical Finnish units and reference ranges. cu-vm is ambiguous about collection duration (I chose 24h for the ml row and unspecified duration for the unitless row, which is inconsistent). du-hva has no quantity evidence, so I left it unmapped. MOMA was mapped to VMA, which is a guess because the names are close but not identical.

# Group 39

Most rows mapped cleanly (Hb by specimen, hCG, SHBG, HE4, Hg). Name-only rows with no unit, values or ranges were left empty. Plasma Hb in g/l (995) and the mixed-scale row 997 were left unmapped. The "mb-" prefix was uncertain, so I used generic Blood at low certainty. Umbilical rows map to the cord-blood concepts.

# Group 40

Most rows mapped from prefix and unit. Unitless bilirubin rows (as-bil, cb-bil) were left empty because the quantity can't be fixed. Where reference ranges gave the scale, I mapped the row. The candidate list has no non-"by calculation" base excess concepts, so the "by calculation" ones were used. Rows -bil and -bnp have no specimen prefix, so serum or plasma is an assumption.

# Group 41

Mapped rows with a unit. Rows with no unit and no values (name-only) were left empty because the quantity (count vs percent, or mass vs other) can't be fixed. B-La and B-Lap were mapped to Westergren ESR, though the code doesn't state the method. The candidate list covered all the analytes.

# Group 42

Mapped most analytes. Unmapped: rows without unit/values (chloride, titanium, NT), CD4/CD8 (no exact candidates), INTEM, urine NTx (quantity unsettled). Some name-only rows (b-inr, b-temp, CD3 without unit) were mapped because the analyte has a single form. CD4/CD8 were left empty conservatively.

# Group 43

All rows mapped to plausible concepts. The candidate list had every needed concept. For rows with no unit, I relied on reference ranges and values, and graded those medium or low. The fasting insulin row maps to the plain insulin concept, since fasting is not part of the specimen. The soluble IL-2 receptor and urine IgG rows are less certain on property.

# Group 44

Mapped gene rearrangements, kappa/lambda light chains, IGF-1 SDS, IgG and the IgG subclass panel. I left name-only rows unmapped (total and unspecified free light chains, CSF IgG index, the unit-less IgG and urine rows). I mapped the two unit-less serum free kappa/lambda rows only because their reference ranges fix the scale. The candidate list had no CSF IgG index concept, only ratio concepts. The oligoclonal band choice is uncertain because the code gives no method. The IGF1 SDS unit (nmol/l) was wrong, but the values and reference ranges settled it.

# Group 45

Mapped most rows that carry a unit or values. Rows with evidence_level 'name' (no unit, no values) were left empty where the property could be titer/presence/mass/units, e.g. p-prl, p-psa, s-ana, s-asta, s-epo, s-tpha. AMH mapped to the Mullerian inhibiting substance concept, since no concept literally named AMH was in the candidates. ASCA had no suitable candidate. The s-psa mg/l row was treated as a mistyped ug/l.

# Group 46

Mapped manganese, monocytes, vancomycin, gentamicin with units and mononuclear synovial rows. Left s-gen without a unit or values unmapped, since the quantity can't be fixed. Left sy-pmn unmapped: the candidate list had no polymorphonuclear concept; granulocytes or neutrophils are only near matches. The search missed the PMN concept.

# Group 47

Most rows mapped cleanly to common serum concepts (C3, C4, Ca, CEA, CK, Cl, CRP, Cu, ECP). I left s-c3h and s-c4h unmapped: the codes are ambiguous, they have no values, and the nephritic-factor reading is a guess. s-cenp without a unit was also left unmapped because its quantity is unknown. The hs-CRP rows rely on the h and u prefixes, plus ref <3 mg/l and low values. I took the unit at face value for the 13 s-ca g/l records and the 11 s-ecp mg/l records, with low or medium certainty. Both are probably typos.

# Group 48

Most rows with a unit or values mapped cleanly. Rows with name-only evidence were left empty when the analyte has several LOINC property forms (estrone, GH, methotrexate, phosphate, TNF, troponin, tobramycin). The exceptions were s-ph, s-ld, s-li and s-mta, where the reference ranges or a single dominant form settled the quantity, so I mapped them with low or medium certainty. s-t3ab is the weakest mapping: it rests on a numeric reference range and could instead be a presence concept. Troponin rows have no high-sensitivity marker in the code, so I took the plain serum/plasma concept. The candidate list covered every identifiable analyte; sae1 is unidentifiable.

# Group 49

Most thyroid, LDL, salicylate and Jo-1 rows mapped easily. Unitless rows were mapped only when the reference ranges fixed the quantity. LD isoenzyme fractions have candidates only for LD2 and LD3 in serum, so LD4 was left unmapped. The unitless salicylate row and the umbilical free T4 row were left empty because nothing fixes the quantity. The dialysis qualifier for dt4v and t4-vd is inferred from the 'd' in the code, so those rows are medium or low certainty.

# Group 50

Most hormone/cystatin/TSH rows mapped cleanly. FISH rows (no target) and kryopre, kipa, fsl left unmapped. p-k+na panel left empty; a serum/plasma Na+K panel existed (3045783) but plasma panel breadth was uncertain.

# Group 51

Most unit-bearing rows mapped cleanly (cholesterol, RF, eosinophils, mugwort IgE, pyruvate). I left name-only rows blank when the property or specimen was undecidable (porphyrins, pyruvate, pleural/synovial name-only rows, and codes without a specimen prefix such as -eos, -rf, xxeos). Gaps in the candidates: no generic blood cell morphology concept, no plasma porphyrin presence concept, and no plain peritoneal dialysis fluid eosinophil concept. I mapped the ascitic fluid rows to peritoneal fluid.

# Group 52

All 14 rows are OGTT glucose timepoints (0, 1h, 2h) and mapped to the matching post-dose or pre-dose glucose concepts in mmol/L. The specimen is not stated in the codes, so I assumed Serum or Plasma. Row 1436 has no unit, but its values (4-13) fit mmol/l. The pre-dose concept 3048522 has zero records, but it is the only fit for time 0.

# Group 53

Most rows mapped from the specimen prefix plus mmol/l. Rows with no unit and no values (1470, 1471, 1473, 1475, 1477) were left empty because nothing fixes the quantity. The fasting-blood and capillary concepts that match exactly have few records, but I chose them because the name states the specimen. The "ap-" prefix is ambiguous (arterial vs plasma), so I rated row 1456 low. There is no plasma-specific OGTT concept, so Serum or Plasma was used for the timed glucose rows. For the unit-less u-gluk row (1480), I chose the test-strip presence concept because its values are 0–4 grades.

# Group 54

Most rows are fasting plasma glucose in mmol/l and map to 3018251. Rows with only a name and no values or ranges (1483, 1495, 1497, 1501, 1508, 1510) were left empty. fp-gluk-1 and fp-gluk-2 were read as OGTT 1 h and 2 h results. The candidate list had no qualitative fasting blood glucose concept, so row 1483 stays unmapped. Rows 1485 (nmol/l) and 1486 (no unit) were mapped from values and reference ranges.

# Group 55

Most plasma glucose rows mapped to serum/plasma mmol/l concepts with timing qualifiers read from the suffix (0h, 1h, 2h, po). Name-only rows with no unit were left empty. The three OGTT panel rows (pt-gluk-r, r1, r6) were left empty because the candidates had no generic or short-test panel. Urine rows were mapped to Presence by test strip, which is partly assumed.

# Group 56

Rows with no unit and no values (1556, 1558, 1561, 1563, 1565, 1569) were left empty because glucose and glucagon have both mass and molar forms. Timed glucose rows (/30m, gluk0, gluk60) were mapped to the matching load-test concepts. There was no plasma-only glucagon concept, so I used Serum or Plasma. The Pf prefix was taken as pleural fluid, but the values look like plasma glucose, so that mapping is uncertain.

# Group 57

I mapped rows that have a unit or values. I left rows with neither empty, because their quantity can't be fixed. The candidates covered the timing variants well. There is no rapid or POC concept, so the pik and poc rows got the plain serum/plasma concept. Some truncated codes ('(2', 'gr2') are low-confidence readings of 2h.

# Group 58

Most rows mapped. Fasting codes went to the fasting-glucose concept. Load-test samples went to the pre-dose and 2-hour post-dose concepts. Rows 1619 and 1620 state no specimen in the code, so I mapped them as serum or plasma on low to medium certainty. Row 1616 (fasting serum, no unit, values or range) was left empty. Row 1609 has a nmol/l unit that I treated as a typo for mmol/l. The urine qualitative rows went to the plain "Presence in Urine" concept because the code states no test-strip method.

# Group 59

Anion gap and ANA rows mapped well. ANCA rows are mostly no-unit, no-value, so property (titer, presence, units) is assumed from naming conventions and rated low. Prefix p- on p-anca was decoded as plasma but means perinuclear. Row 1633 has negative values with no unit, which suggests bad data, but I mapped it to anion gap in blood anyway. Row 1637/1638 (munanvalku) were assumed to be IgE, which the code doesn't state.

