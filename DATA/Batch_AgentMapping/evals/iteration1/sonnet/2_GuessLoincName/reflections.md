# Group 1

All rows are anti-SSA (Ro) / anti-SSB (La) antibodies. Most have no unit or values, so I chose [Presence] for the rows flagged N/A and without a reference range. Rows 12 and 13 have reference ranges of 0–7 but no unit, so I guessed [Units/volume]. Rows 2 and 7 have u/ml, so I used [Units/volume]. The Ro52 and Ro60 rows are separate LOINC components. The -O suffix is absent throughout, so qualitative vs. quantitative was inferred from the A/N flags alone.

# Group 2

All rows are tissue transglutaminase (celiac) antibodies. The main ambiguity is IgA vs IgG, and that is readable from the names. Most rows have no unit. I defaulted to [Units/volume], since the rows that do have a unit use U/ml. Some may be semi-quantitative or qualitative, and row 14 (a "keliakia" panel-like name) might be a presence result, so I wrote it as [Presence]. Row 24, "iggva", is read as IgG antibodies. Row 26, "igava:t", is read as IgA antibodies.

# Group 3

Most codes are autoantibody or allergen-IgE tests with no unit or with unit u/ml. Qualitative/quantitative was decided from unit presence: rows with u/ml get [Units/volume]; rows with no unit get [Presence] or the plain unit-less form. "tuma" is the Finnish abbreviation for ANA (antinuclear antibodies). "Titre" gives [Titer]. Ambiguity: the unitless rows may be quantitative with the unit missing, so I guessed [Presence] for them. The sentromeeri-P/B naming is ambiguous (CENP-B vs. the generic centromere antibody).

# Group 4

Group is two analytes: thyroglobulin antibodies (TgAb) and thyroid peroxidase antibodies (TPOAb). Names were clear. Most rows have no unit or values, so I defaulted to [Units/volume], which is the usual form for these assays. Typos such as "tyroideaperoksidaasi" and "tyroideaperoksidaasiva(tpoab)" were easy to read. Osatutkimus (partial test) rows were treated as plain tests. A reference range showing 0–40 in IU/ml supports the units property.

# Group 5

Group mixes hCG (total vs free beta) with anti-RNP antibodies. The anti-RNP rows have no unit or values, so the property is a guess; the next step should choose between Presence, Units/volume and Titer. Row 83 has an N flag but no numeric values, so I guessed Presence. The hCG rows 79 and 80 share a code but differ in unit and values, and the wide values (up to 35000 U/l) suggest pregnancy or tumour-marker use. Free beta hCG at 21–130 ug/l looks odd, since pregnancy-screening free beta is usually in ug/l or IU/l.

# Group 6

Rows are "osatutkimus" (sub-test) of a CBC/differential, so I named single tests, not panels. Units (e9/l vs %) decide absolute count vs fraction of leukocytes. The erythroblast row has all-zero values with a ≤0.02 range, so it is an absolute count. Rows 90 and 96 have no unit or values, so I copied the name from the same analyte. RDW as % could also be RDW-SD (fL), but the 12–14 % range fits RDW-CV. The code (p-ca) says plasma, but I used Serum or Plasma.

# Group 7

The group is hematocrit (tilavuusosuus), MCV (keskitilavuus) and RDW (kokojakauma). Units are mixed: `%` and ratio for hematocrit, which LOINC would map to different concepts. Row 107 has reference ranges of 1.47–1.87 and 0.77–0.98, which don't fit hematocrit, so it may be mislabelled. Row 129 has no unit and no values, so it is named as hematocrit from the code text alone. I gave every row the Automated count method, but the codes don't state a method. Dropping it might retrieve the plain terms better. Row 114 (kokojakaumaprosentti) could be RDW-CV; I wrote the same name as the other RDW rows.

# Group 8

All rows are white-cell differential components. Percent units map to the fraction-of-leukocytes form with no brackets. e9/l maps to [#/volume]. "act5diff" refers to the Beckman Coulter ACT5 analyzer, so I gave it an automated count method. The prefix is missing on many codes, and I assumed blood. Row 137 has prefix L (leukocyte) even though the analyte is a blood differential, so I treated it as blood. The "konediffi" rows have no values, so the unit was the only evidence.

# Group 9

Main gotcha: codes with "l-" prefix and "absoluuttiset" in the name carry % units and percent-range values, so I named them as fractions of leukocytes (not absolute counts). The unit and values decided the property, not the name. Rows with no unit but a sibling-like name were named by the analyte alone, with the plain count property. Row 146 (erythroblasts) has all-zero values with no unit, so I left the property as a count. The prefix is missing on many rows, so I assumed Blood.

# Group 10

Most codes here are "analyte, ordering context" (osatutkimus = partial test within a panel; erillistutkimuksena = separate order; diffiosatutkimus = part of a differential). I treated them all as single tests, not panels. Row 197 (fb-leukosyytitpvk) was decoded as fasting blood/foreign body, but the name is blood leukocytes within a basic count, so I used plain Blood. Rows with no unit or values got the plain count property by assumption. The units e6/l for urine cells are consistent with [#/volume]. The method "Automated count" was only added for the differential-context rows, which is a guess.

# Group 11

Mostly differential counts. The % rows are named as fractions of leukocytes. Rows with `mikroskopointi` in the name got "by Manual count". Rows with no unit or values were named from the analyte alone. The urine screening rows (e6/l) look like flow cytometry counts, so I used [#/volume]. Without a unit, the `basofiilisetleukosyytit` row without a prefix could be either % or absolute, so the unit was the deciding evidence there.

# Group 12

All rows are HDL or LDL cholesterol, with misspellings (kolestroli) and Serum/Plasma variants. I used the combined Serum or Plasma system throughout, except row 246, which names plasma explicitly. Rows without a unit were given the usual mmol/l form. LDL may be calculated or direct, but the code doesn't say, so I left the method off. Reference ranges such as 97221 in row 239 are junk upper bounds.

# Group 13

All rows are albumin-corrected calcium. Rows without a unit are assumed mmol/l, matching the other rows of the same code, which the ranges support. The specimen is ambiguous: some codes say plasma, one says serum, and some say neither. I used Serum or Plasma where the code names no specimen.

# Group 14

All rows in this group are ionized calcium, and the only thing that varies is the specimen. I gave every row a mmol/l property, including the rows with no unit. Their sibling codes are the same analyte, but I wasn't allowed to borrow units from siblings. Ionized calcium is almost always reported in mmol/l, so I used that as the plain default.

- **Specimen:** `pt-` (patient) and the bare `kalsium,ionisoitunut(...)` codes have no clear specimen, so I used Serum or Plasma. `(7.4)` and `(akt)` are pH-corrected or actual values. LOINC has separate terms for ionized calcium at pH 7.4, but I left that out of the name because the code doesn't say it clearly.
- **Fasting prefixes:** `fS`, `fP` and `fB` are still serum, plasma and blood.
- **Capillary blood:** I wrote plain Blood for `cb-`. LOINC has a capillary-specific system, but the plain term seemed the safer search target.

# Group 15

All rows in this group are ionized calcium in mmol/l. The only real differences are the specimen and whether the code says the value is pH-corrected to 7.4 or measured at the actual pH (aktuaali). I added "adjusted to pH 7.4" as a method on the corrected variants, which could hurt the search if LOINC has no such method. Some codes use a hyphen-leading name with no prefix, and some are "pt-" (patient). I treated those as Serum or Plasma. Rows 287, 289 and the other no-unit rows are the same test as their unit-bearing siblings, but I named each row from its own code. Row 289 is probably the same assay as row 288.

# Group 16

All rows are PSA variants: total, free, and free/total ratio. I used Serum or Plasma throughout, since LOINC's PSA terms mostly use it. Rows with no unit were named from the code and any values. Two things could trip up the next step. The ratio rows have values in % and are LOINC "Free/Total" terms, not [Mass/volume]. The unsuffixed "prostataspesifinenantigeeni" is assumed to be total PSA. Rows 316 to 329 carry no clear specimen, and I assumed serum or plasma for them. The "(pi)" suffix in row 316 is unclear; it may mean a local lab, so I ignored it.

# Group 17

All rows are CRP. Most are mg/l, so Mass/volume. The "herkkä" rows are sensitive CRP, but their value ranges (0.25–6) are only mildly low. Rows with no unit and no values (name only) were given the same plain CRP name. The point-of-care variants (pika, vieritutkimus) were left as the plain term, since LOINC usually does not separate them by method.

# Group 18

Two analytes in this group: transferrin iron saturation (%) and soluble transferrin receptor (mg/l). Parenthesised suffixes such as (pi), (ko), (fp-trfesat) and (4606-trfesat) are local aliases and do not change the analyte. I used Serum or Plasma throughout. The LOINC property for iron saturation is probably [Mass Fraction] or [Pure number fraction], so the next step should check candidates. Rows with no unit were named from the analyte alone.

# Group 19

Group covers D-dimer, eGFR, NT-proBNP/BNP, celiac screen, protein fractions and LDH isoenzymes. D-dimer unit mg/l could be FEU or DDU, which is unknowable here. Rows 403-405 say "b-tyypin" (BNP), but the "(32-)" tag suggests the BNP 32-amino-acid form, so I named it BNP. Row 406 is the N-terminal propeptide. The celiac screen was named as a panel because of the "sis." (includes) wording.

# Group 20

Most rows have only a name, with no unit or values. I treated the blotting tests as qualitative [Presence] and named the specific antibody from the Finnish text. Row 421 is "IgM confirmatory" for Borrelia. I guessed the method from the AU/ml unit, which may be wrong. The "sklerodermatutkimus" rows (420 and 436) look like a panel, so I named them as panels. Some codes (439–442) have no prefix, but the name says "s-ana", so I used Serum. The identical n values across rows 423, 425 and 429–431 suggest they belong to one ordered panel.

# Group 21

All 15 rows in this group are calculated free testosterone, apart from the two "prosentti" rows (447 and 455). I read those two as the free fraction as a percent of total testosterone. I mapped them to a mass ratio, but a plain `[Ratio]` or `[Fraction]` term might fit better.

Some rows have no unit and no values (445, 453, 457). I gave them the same name as their sibling rows because the code text says the same thing. Row 453 adds "herkkämenetelmä" (sensitive method). I did not add a method for it, to keep the query plain.

Rows 444 and 456 have values around 100–450 pmol/l. That fits free testosterone in pmol/l, although the reference range for men looks too high for free T.

# Group 22

Perusterveyspaketti* codes are a health-check package prefix followed by an abbreviated analyte (alat = ALT, gt = GGT, krea = creatinine). Units made the property clear. The "perusverenkuvajatrombosyytit" codes are a CBC with platelets (panel), with no unit or values. The CRP "vo:n yhteydessä otettu" row is a CRP drawn with another test. Specimen was guessed as serum or plasma.

# Group 23

All rows are FSH (follitropin). Units u/l and iu/l are both arbitrary units per volume. The suffixes (PI), (KO) are probably local qualifiers, so I ignored them. Row 473 has no prefix, so I used Serum or Plasma.

# Group 24

Row 485 "klotsapiini" is read as clozapine (Finnish spelling; nmol/l values of 1000-2000 fit clozapine). HE4 is mapped to "Epididymal secretory protein E4". Row 493 has no unit but values of 2-6 with ranges of ~1.5-3.9 suggest a different unit or assay than row 492 (mg/l, ~1). The property is kept the same because the unit is unknown. Row 491 uses direct LDL, which a method term could also capture.

# Group 25

Row 505 is an administrative billing label (lisävastauslaskutus), so I left it empty. The PAPP-A units (mU/l) and the TTR row are guesses. TNT point-of-care rows are unclear, since the qualitative and quantitative forms share one code. The "pikatesti" rows have a blank-unit twin, and it is unclear whether that twin differs from the unit row. Reference ranges and units were mostly absent, so I picked the plainest property.

# Group 26

Most codes here are readable from the Finnish words. Rows 540–541 (e-hemoglobiini massakonsentraatio) have values around 330 g/l, so they are MCHC, not hemoglobin. I still named them as hemoglobin in red cells, going by the code text. They would be better named as MCHC. Rows 549–550 (hemoglobiini, pikatesti) have no unit-share ambiguity, but row 550 has no unit and its values are in g/l. The system for the verikaasulaite (blood gas) codes is a guess: capillary, venous or arterial blood follows the Finnish word. Hemoglobin A1c in mmol/mol is the IFCC form. INR is a plain ratio with no unit in the name. A table of canonical LOINC names for the common Finnish analytes would help, as would checking values against the named analyte.

# Group 27

Most rows were clear enzyme or ratio names. Rows with no unit (e.g. 571, 574) are the same analyte as their sibling, so I gave them the plain form. The C-peptide codes mention "proinsuliinin" (probably "proinsulin-stimulated", or a truncated phrase), so I treated them as plain C-peptide with a meal-timing qualifier. The 593 values (37–117) look like a different unit or scale from the other ALAT rows, which sit around 13–55. Even so, I kept the activity property. The B12 "transkobalamiini II:eensitoutunut" is holotranscobalamin. The pmol/l unit and the 58–203 range fit that reading.

# Group 28

Many codes here lack a specimen prefix (ana, ph, crp, hgb), so I had to infer the specimen from typical use. The tb1/tb2 codes are ambiguous. I read them as TSH-receptor antibodies from the IU/ml unit and a reference range of about 0.35, but they could be something else, such as thyroglobulin antibodies. The same goes for "-ana", which I read as ANA from its Finnish long name ("-Tuma, vasta-aineet"). The pH row could be blood or urine. Its values of 7.33–7.44 point to blood, but the reference range of 5–7 suggests urine. The %-unit hematocrit has values in fractions (0.34–0.46), so the unit is probably wrong and the real unit is a ratio. Specimen prefixes and Finnish long names would help more than the unit column.

# Group 29

Codes here are bare hematology abbreviations with no prefix (eo, eos, mono, mch...). I assumed blood. The unit ('%' versus e9/l) decides between a fraction and a count. The 'eos' rows with no unit or values default to a count. The 'mchc' values of about 330 g/l point to a mass concentration. 'hbov' is read as human bocavirus, which is a guess. 'mda5' is read as an anti-MDA5 antibody.

# Group 30

Ambiguities: p-tt (% unit) is likely the Owren-type thrombin-time/PT-like "Tromboplastiiniaika" in % — it could be PT INR-related (Quick), but the long name says tromboplastin time, so I guessed thrombin time; a search for prothrombin time activity may be better. p-tnl/p-tni/p-tnt/p-tnih are troponin I/T variants with mixed ng/l and ug/l units; high-sensitivity status is unclear. p-ttr is probably transthyretin (prealbumin), but % is odd. Dotted/dashed suffix variants (p-aptt., p-tt-) are legacy local codes. Rows without units were given the plain analyte property.

# Group 31

Ambiguities in this group:
- `ap-cl` was decoded as "Clearance", but the values (96–114 mmol/l) show it is chloride. The prefix `aP` probably means arterial plasma, so I named it as arterial blood.
- The codes `p-k.`, `p-k:` and `p-cl:` have stray punctuation. I read them as potassium and chloride.
- `p-ps` was decoded as "Basic screening", but it is protein S. Values in % point to an activity assay.
- `p-pi` is inorganic phosphate, and `p-pp` is pancreatic polypeptide (I assumed this from the Finnish long name).
- The same code often appears with and without a unit, with similar values. A row with no unit still gets the name implied by the code.
- Suffix decoding is unreliable. A hint such as "the suffix decode conflicts with analyte values" would help.

# Group 32

Most rows were pairs of the same code with and without a unit. I named the unitless rows the same way as their unit-carrying partners, because the analyte and specimen are explicit in the code. Two codes were ambiguous:
- `pneag` has no prefix. I guessed pneumococcal antigen in urine, but the specimen could instead be a respiratory sample.
- `pt-ekg` is an ECG study. I named it as a panel, but a LOINC EKG impression term might fit better.

The pleural differential codes (`pf-makro`, `pf-meso`, `pf-mn`, `pf-pmn`) have `%` units but no LongName. I assumed they are fractions of leukocytes, so I wrote them as ratios with the brackets left off. A LongName or a list of the code's source systems would have helped most.

# Group 33

Mostly Na/K electrolytes across specimens. Ambiguities: `ab-`, `cb-`, `vp-` prefixes (arterial blood, capillary blood, venous plasma) were guessed; `ap-` was read as arterial plasma and named as arterial blood, which is uncertain. `crp,tk` was assumed to be a plain CRP. `crp-p` carries an "upright" suffix that is clearly a mis-decode of the `-P` plasma suffix. `p-nak` is a Na+K bundle, so it was named as a panel. `fp-ck` and `cp-` could not be resolved with certainty. The `Native preparation` suffix is also a mis-decode from `-na`, so it was ignored.

# Group 34

Most rows are leukocyte differentials and CSF markers. The `-lymph` and `lymf` rows have no prefix, so I assumed blood. The `%` rows are read as fractions of leukocytes and the `e9/l` rows as counts. The CSF rows with no unit appear to mix units: li-alb and li-igg have values in both mg/l and g/l ranges, so I named them mass concentration. `lämpöt.` is a temperature with no specimen, so it is a guess. The same code often appears with and without a unit, and the no-unit rows only carry the name.

# Group 35

Many codes are bare abbreviations with no unit or values (enaab, reuma, kissa, tif1y), so guesses are based on the Finnish mnemonic. The ascitic-fluid prefix `as-` maps to peritoneal fluid, which is a guess. Albumin in nu-alb was read as a rate in µg/min. Rows for cu-alb have no unit, so I used mass concentration. `kissa` is read as cat dander, which fits the allergen-IgE style values in U/ml. `trpaab` is read as Treponema pallidum antibodies, which is a guess.

# Group 36

Most codes here are easy to read: fP-/fS- followed by an analyte. Several were ambiguous.

- **fp-ctx / fs-ctx:** I read it as CTX, the collagen C-telopeptide bone marker, and the µg/l values fit that. There was no LongName to confirm it.
- **fp-ph / fs-ph:** The values (7.3–7.4) are blood-pH-like, which is odd for serum or plasma. I used the plain "pH of …" form.
- **fs-ct:** The suffix decoding says "confirmation", but it is really calcitonin. The "CT" was misread as a suffix.
- **fs-pp:** I read it as C-peptide ("haimaperäinen peptidi", pancreatic peptide), not pancreatic polypeptide.
- **fs-gh:** It has two units, mU/l and µg/l, so I gave it two properties.
- **fs-cga ug/l (row 907):** This row has only 11 records, so it may be a unit error. I named it with a mass property because the unit says so.
- **fp-pth:** The ng/l and pmol/l rows are the same analyte under different properties.

Rows without a unit repeat the analyte's usual property.

# Group 37

Most codes here are pH in different blood specimens, with the specimen set by the prefix (ab = arterial, cb = capillary, vb = venous, mb = mixed venous, ua/uv = umbilical artery/vein). Some calls were guesses:
- `zb-ph` is "central blood". I used plain Blood, but Venous blood may fit better.
- `mb-ph` was read as mixed venous.
- `u-phv` was read as a urine pH test-strip variant.
- `b-pb` values are around 0.1 µmol/l, so I treated it as lead in µmol/l. The rows with no unit are an assumption.
- `pi` is inorganic phosphate. `du-pi` has no unit or values, so its quantity (mass per time) is a guess.
Sibling rows with different units and low unit_share are probably data-entry noise.

# Group 38

Several codes here (cu-vm, du-vm, du-vmml) aren't analytes. I read "vm" as virtsan määrä (urine volume). The values are 300–1100 ml for cu-vm and 1000–3000 ml for du-vm, which look like volumes. cu-vm may not be 24-hour, so I guessed its name. Rows with no unit take the analyte's usual unit. du-moma is MOMA, which LOINC calls vanillylmandelate (VMA). "Kloridi" has a Clearance suffix in the decoding, but that is probably a mis-decoding of "-cl", so I treated it as chloride. P-Mg and S-Mg both map to Serum or Plasma.

# Group 39

Most rows are hemoglobin variants differing by specimen prefix (ab/cb/vb/ua/uv). Ambiguities: ab-chb/mb-hb (chb = cHb, mb unclear), p-hb in mg/l is free hemoglobin (values 30-130 mg/l), but p-hb with no unit has values around 140 (g/l-like), which suggests mixed units. hCG in U/l vs IU/l are treated the same. mi-2b is unreadable (probably anti-Mi-2 antibody, but I left it empty). Units for HCG are hard to tell between total and beta subunit.

# Group 40

Group mixes bilirubin, base excess (BE) and BNP across specimens. The `-bil` and `-bnp` rows have no prefix, so I assumed serum/plasma. `probnp` is read as NT-proBNP. `mb-be` is read as mixed venous blood, though it could be something else. For `p-bnp` in ng/ml, the unit is likely mislabelled. I kept it as Mass/volume. Rows without a unit were named from the analyte alone.

# Group 41

Main ambiguity: b-la / b-lap are "Lasko" (ESR), not lymphocytes, so the "la" prefix-like readings are misleading. For ESR I omitted the bracketed property and system; a better guess would be "Erythrocyte sedimentation rate [Length/time]..." but I'm unsure of the exact LOINC form. b-ly rows without a unit are ambiguous between count and percent; I guessed count for the unit-less rows. Lymphocyte codes like b-lym, b-lyp are variants of the same analyte. The l- (leukocyte) prefix is probably blood too.

# Group 42

Several codes are ambiguous. `-cdt` has no prefix but is a mg/l CDT, which I read as serum. `-nt` is probably nuchal translucency in mm. `b-cl` is decoded as "Clearance", but the Finnish name is chloride and the values are about 105 mmol/l. `b-intem` is a ROTEM assay and I guessed clotting time. Rows with no unit or values got the plain property of their sibling analyte. That was a guess, because the data doesn't confirm it.

# Group 43

Group is clean: immunoglobulins, insulin, IL-x, IGF-1. Unit-less rows were named the same as their sibling-unit counterpart, which is only reasonable because the analyte's usual unit is well known (and the reference ranges match). Ambiguities: s-igd has g/l and mg/l rows (both mass/volume); s-ige u/l vs u/ml are both Units/volume; IL-6/IL-8 in ng/l is mass/volume. Insulin mU/l is treated as Units/volume (LOINC has 'Insulin [Units/volume]').

# Group 44

Most rows were readable from the Finnish LongName. Some points were uncertain:
- `s-igf1sds` is labelled nmol/l, but its values run from -2 to 2 and the reference range is [-2,2]. So it is an SDS score and the unit is wrong. I wrote it as a standard deviation score.
- `du-iglck` and `du-iglcl` carry no unit. Their values look like g/l or g/24h, so I used [Mass/volume] for those two.
- `du-iglc` has no unit and no values, so I used [Mass/time] as a guess.
- `s-igg-sc` could be a panel or a single subclass result. I wrote it as a panel.
- The IGH gene rearrangement rows have no property evidence, so I used [Presence].
- The prefix `Bm` means bone marrow.
- It would help to know the unit for the 24-hour urine tests, and whether the volume was recorded.

# Group 45

Many rows lack units; named the analyte and used the ordinary property. Ambiguities: s-ana titre vs. qualitative (no unit rows -> Presence guess), s-ast is antistreptolysin (not AST enzyme), s-asta antistaphylolysin, s-ace unit U/l, s-ipro unit mmol/l. s-ffa assumed free fatty acids; s-fpsa free PSA.

# Group 46

Most rows in this group were easy to read: the analyte is clear from the code, and the unit and values back it up. The main ambiguities:

- `l-mon` is a leukocyte-prefixed monocyte count. It appears with both % and e9/l, so I named the fraction and the absolute count as separate concepts.
- `b-mn` is manganese in blood, not mononuclear cells. The umol/l values around 0.1–0.2 fit manganese.
- `sy-mn` and `sy-pmn` are mononuclear and polymorphonuclear cell percentages in synovial fluid. The code doesn't say what the denominator is. I assumed leukocytes (nucleated cells).
- `s-gen` and `s-van` rows with no unit are most likely the same analytes. I gave them the plain mass concentration anyway.

# Group 47

Most codes here were clear. s-c3h and s-c4h are guesses (likely nephritic factor or a C3/C4 variant), and s-cenp is probably CENP-B antibody. The s-ca g/l row is probably a unit error, so I named it as a mass concentration. s-cl has a "Clearance" suffix that comes from a wrong decode, because it is really chloride. s-hcrp and s-ucrp are high-sensitivity CRP, and their values of 0.4–10 mg/l fit that. I added the high-sensitivity method to those names even though the code doesn't spell it out.

# Group 48

Most codes here are readable from the `s-` prefix and the analyte abbreviation. Ambiguous ones:
- `s-pi` is probably phosphate (S-Pi, in mmol/l), but I'm not certain.
- `s-lh` appears with both IU/L and U/L, so I gave both `[Units/volume]`.
- `s-ph` is a blood-gas style pH.
- `s-tni` has mixed units (ng/L and ug/L), so the mass property is a guess.
- `s-t3ab` has no unit, so I used Units/volume as the guess.
- `sae1` has no readable analyte, so I left it empty.
The unit-less duplicate rows add nothing, and the same name is the best guess for them.

# Group 49

Mostly straightforward. Ambiguities: s-suoli (intestinal ALP guessed from "suoli" = intestine), s-ld-N fractions (% unit → mass fraction), s-salis with mixed mmol/l and umol/l units, and the -d suffix in s-t4-vd (guessed dialysis). Jo-1 is untyped: unit u/ml in one row, otherwise unknown, so the property is a guess.

# Group 50

Several codes are guesses: p-fsl (seconds, ~26 s, probably a clotting time such as APTT, but "fsl" is unclear), s-kipa (probably PSA-related, since "kipa" is unclear), and s-kryopre (cryoprecipitate analysis, unit g/l). The FISH rows have no unit or values, so I named them as generic FISH studies. TSH appears with several unit spellings (mIU/l, mU/l, U/l), all of which I treated as Units/volume. A longName or a unit-corrected hint for the unclear codes would help.

# Group 51

Most rows were readable. Ambiguities: `mugwort` is my reading of `pujo`, which means "Pujo" in Finnish allergy naming (w6 = mugwort). Eosinophil `%` rows could be blood or body fluid, and I took the system from the prefix. `l-eos` (leukocyte prefix) was mapped to blood. `-eos` with a ratio unit has no prefix, so I assumed blood. For `-rf` rows I guessed rheumatoid factor in serum or plasma. The porphyrin rows have no unit, so I guessed the property.

# Group 52

All rows are OGTT glucose time points (0, 1h, 2h). Specimen is unknown (no prefix), so I defaulted to Serum or Plasma. `glukr`/`glukras` probably mean glucose load or "rasitus" (stress test). I assumed 75 g load, but the dose is not stated. The `gluk0` 93% unit share is fine. The 120-min rows have no unit, so I read mmol/l from the magnitudes.

# Group 53

Group is all glucose variants. The main ambiguity is the timed OGTT codes (120m, 1h, 2h, 60m): I guessed post-dose glucose challenge, with specimen uncertain. oma-gluk and pika-gluk mean self-measured and point-of-care glucose, so I used capillary blood. u-gluk with no unit has values 0–4, which looks like semi-quantitative dipstick results, so I used a Presence name. Reference ranges and fasting prefixes helped. The Foreign body prefix decode for fb is wrong, since fb means fasting blood.

# Group 54

All rows are fasting plasma glucose variants. The suffixes 0, 0h, 1 and 2 probably mean time points in a glucose tolerance test. I named 1h and 2h as post-dose challenges and left 0h plain. The nmol/l row looks like a unit typo for mmol/l, since its values are about 5. The "-o" suffix on fp-gluk-o carries numeric values, so I kept it quantitative. The "-p" suffix (upright) is probably not meaningful for glucose, so I ignored it. fb-gluk-o is read as qualitative blood glucose.

# Group 55

Most codes are glucose OGTT time points (0h/1h/2h) or glucose in plasma, capillary blood, or urine. Suffixes such as -vt, -sn, -po and -a2 are ambiguous, so I used plain glucose names for them. The `pt-gluk-r*` rows have no unit or values, so I named them as tolerance-test panels. Reference ranges and test_outcome helped little here. Codes where the unit is empty look like the same test as their sibling rows, but I judged each row on its own evidence.

# Group 56

Most codes are plasma glucose variants (p-gluk, p-gluc, timed OGTT points /0, /30m, 60). `pf-gluk` decoded as pleural fluid, but the values (median about 5.7 mmol/l) and the reference ranges look like fasting plasma glucose. In Finnish, `Pf` may instead mean fasting plasma. I kept pleural fluid because the prefix decoding says so, but this is uncertain. `p-glkg` is glucagon, not glucose. `p-glukp` may be post-prandial, which is a guess.

# Group 57

Group is all glucose variants. Timed codes (1h/2h/120/0h) were mapped to OGTT challenge names; other variants (pik = capillary, poc, hoi = care/treatment, tk) were mapped to plain glucose. Row 1606 (pt-glukr2h) has no unit or values, so the property was guessed. Row 1574 (b-gluk/pik) is capillary blood but was named as plain Blood. Some codes such as glukgr2, glukoma and glukhoi are ambiguous.

# Group 58

Group is glucose variants. Main ambiguity is the sampling time (fasting, 0 h, 2 h OGTT) and whether the fasting qualifier belongs in the name. I used "--fasting", "--pre dose glucose" and "--2 hours post dose glucose" challenge forms. The `nmol/l` row is almost certainly a typo for mmol/l. `u-glukoosi(kval)` with the unit `estimate` and with no unit are the same qualitative or semi-quantitative test, so I gave both the urine `[Presence]` name. Prefix `fp` (fasting plasma) maps to Serum or Plasma. Knowing which rows come from OGTT panels would help.

# Group 59

The group is mostly ANCA variants (c-/p-ANCA, PIK/PIKA, -T, -AB). Prefix `c-` is part of "c-ANCA", not a specimen code, so rows 1634–1635 and 1636 are not "C" for another specimen. `munanvalku` is Finnish for egg white (ovalbumin); I guessed IgE from the U/ml unit, which is an assumption. `b-angap` and `p-angap` are anion gap, and the negative deciles in row 1633 look like bad values. `-pik`/`-pika` probably means PIK/PIKA (a local lab abbreviation, unclear), so I guessed a units/volume property. Without LongNames for most ANCA codes, the titer vs. presence choice is a guess. LongNames or specimen-specific method notes would help.

# Group 60

Most rows had no unit or values, so properties are guesses from the analyte. The first three codes have no specimen prefix, because the leading '-' is empty. I assumed nasopharynx for the influenza antigen tests; the ps- rows (pharyngeal secretion) back this up. Row 1671 (A and B) is written as a panel. The s-infliab and s-infli rows have both unit and unitless variants. I treated these as the same analyte.

# Group 61

Names are autoantibody abbreviations (RNP, RNP70, RNA pol III, ribosomal P). The suffixes bbl/bi probably mean immunoblot, which is a guess. Most rows have no unit or values, so I chose properties from the unit when one was present and otherwise from the plainest form. Reference ranges like [0,7] suggest quantitative U/ml results, even though the rows with no unit are mostly flagged as missing.

# Group 62

Many codes are local variants (suffixes like -a, -bbi, -jt, -se) that are impossible to decode; I guessed the family (ANA or ENA antibodies). The "dnan" codes were read as dsDNA Ab, from the LongName "DNA, natiivi". Rows with no unit and no values were given the plainest property. Where ENA or ANA has a numeric unit, I used [Units/volume].

# Group 63

Group is Scl-70 and CENP-A/B antibodies. "(ib)" and "bl" were read as immunoblot, which is a guess. Rows with no unit or values default to [Presence]. s-scl70ab without a unit has values around 1 and 97% missing, so it is probably a quantitative assay in U/ml, and I named it that way. Specimen was assumed to be serum for rows without a prefix.

# Group 64

Most rows have no unit or values, so I used [Presence] for the antibody tests, which is the usual form for CSF antibody screens. The Li-HSV1/HSV2 rows could map to either "Human herpesvirus 1/2" or "Herpes simplex virus 1/2", so the search may need both. The s-vzvabg row has four different units (IU/l, mIU/ml, titre, U/l). The values suggest the IU/l and mIU/ml rows are quantitative. The IgM row (s-vzvabm) has values around 0.1–0.5 with a reference range up to 0.89, so it is probably an index rather than units/volume. I kept [Units/volume] for it, but an index/ratio property could fit better.

# Group 65

Most rows are CSF (Li) tests. The main ambiguity was li-/s-alb, which is the CSF/serum albumin ratio; the unit mg/g and values 3–11 fit a ratio. Blank-unit rows with ~100% missing values are probably qualitative or titre-style results, so I guessed [Presence] for those, but some may be quantitative (for example Borrelia IgG/IgM, where the reference range <3 hints at an index or units). The li-eryt-1 and li-eryt-3 codes are the cell counts in tubes 1 and 3. The li-fostau name was read as phospho-tau 181, which is a guess.

# Group 66

These `y.` codes have no unit, values or long name. I read `ent` as Enterobacterales and `pse` as Pseudomonas. I guessed the trailing letters (`aba`, `abg`, `abm`) are antibiotic-group or panel codes, but I couldn't decode them. The names are therefore generic susceptibility guesses, and the MIC method is a guess too. A code table for the local `y.` prefix would help.

# Group 67

Names are readable from the abbreviations (chpn = Chlamydia pneumoniae, mypn = Mycoplasma pneumoniae). Units are often missing; I used [Units/volume] where reference ranges or values point to a quantitative assay. Rows without a suffix and without a unit (e.g. s-chpnab, li-*) were guessed as [Presence]. Rows with a unit but no values (au/ml) are likely the same assay as the u/ml rows.

# Group 68

Most codes here are serology (Borrelia, Toxoplasma, pertussis, measles). Borrelia IgG/IgM codes borabgv/borabmv are read as Borrelia burgdorferi IgG/IgM, but I'm not certain of that. The `jt` codes (s-borabgjt, s-borabmjt) are likely immunoblot (jatkotutkimus, a confirmatory test). Rows with no unit and mostly missing values are probably qualitative or semi-quantitative, so I guessed [Presence] or [Units/volume] from the values and flags. Toxoplasma avidity values near 0.4 to 84 look like a % or index, so that guess is uncertain.

# Group 69

Many codes are cryptic (asfuabe, asveabg, statabg, stchabe). I guessed: asfu = A. fumigatus, asve = A. versicolor, stat = anti-streptolysin/ASTA, stch = unclear. Trailing 'e'/'g' probably = IgE/IgG. Context such as units for sibling rows was not borrowed.

# Group 70

Many codes here are local suffix variants (bl, bi, anbi) that probably denote lab-specific panel or result flavours (e.g. "bl" for a blot assay). I treated them as qualitative presence tests. straag-o has no prefix, so I guessed it is a Strep A antigen test, and the specimen is uncertain. The units on s-jo1ab and s-ssaab were u/ml on only a small share of records. The rest had no unit, but their values and ranges were similar, so I gave both the same name.

# Group 71

Several codes are cryptic. I guessed s-chglabe and s-rhglabe as Chlamydia and Rubella IgG, and I'm unsure of both. I read the s-hcg-b* family as free beta-hCG. Values in ug/l at 20–130 look odd for free beta-hCG; they may be a different assay or unit. I treated s-tygl-va as thyroglobulin, not its antibody, because of the "va" (vapaa) ending. Its values of 6–548 are plausible for thyroglobulin in ug/l, but the unit is u/ml. The a1–b2 globulin values (g/l) look more like total protein fractions than the real fractions. They may be mislabelled, but I named them as globulin fractions.

# Group 72

Most codes in this group are antibody tests whose names can be read from the Finnish LongName. The unit column was often blank, so I defaulted to `[Units/volume]` for quantitative antibodies. Several rows show more than one unit for the same code, such as `u/ml`, `iu/ml`, `au/ml` and `eliau/ml`. LOINC may not separate these units, so they probably map to the same term. I made some guesses:
- `s-fumoabg` could be a fungus or mould antibody; I guessed Fungus.
- `s-clclabg` is probably Chlamydia, but I'm not sure.
- Codes ending in `k` (`mpoabgk`, `pr3abgk`) are unclear. They may be a control, a confirmation or a quantitative variant.
- `s-cmvab` has only N and A flags and no values, so I treated it as qualitative.
- `s-cv19ab*` is probably qualitative.

# Group 73

Most codes here are serology (Finnish "vasta-aineet" = antibodies). Several rows have no unit and no values, so property was guessed from the analyte's usual form. Some codes are ambiguous: s-pespabg could be pneumococcal polysaccharide Ab, s-evirab could be rabies or another virus, and s-pavaabe and s-pebrabe are my best readings. The same code appears with units (u/ml, titre) and without, so a titre/units split was guessed. The unit "titre" on EBV and H. pylori is probably a data-entry issue.

# Group 74

Most rows here are antibody tests with no unit, so I guessed titer as the usual form. s-histab with u/ml looks like a quantitative histone antibody test. The groups pair a unit row with a unitless row for the same code. I read s-sital as citalopram, because "sitalopraami" is the Finnish spelling. A LongName was missing for the mito-ab codes, so the abbreviation alone had to carry the reading.

# Group 75

Most rows in this group are autoantibody tests, and the abbreviations are readable (TPO, CCP, GAD, MPO, Sm). The ambiguous ones are the following:
- **`siliab` (row 2105):** I guessed islet cell Ab. It could be something else.
- **Qualitative, titre and unit rows:** The same code appears with a titre unit, a U/ml unit and no unit. Titre units seem the least certain. I gave `[Titer]` to the titre rows, `[Units/volume]` to the U/ml and IU/ml rows, and `[Presence]` to rows that have no unit and no values.
- **`s-myosab` (row 2091):** I treated it as a myositis antibody panel, but it may be a single test.
- **`ts-fnab` (row 2106):** The code is a tissue fine-needle biopsy. I named a cytology study instead of an analyte.
- **`p-tpoab` (rows 2061–2063):** The prefix says plasma. I used `Serum or Plasma`, which is the usual LOINC system for this test.

A decoded `LongName` or a method note would help on the no-unit rows.

# Group 76

Many codes here are truncated (s-keliab, s-trciabe, s-trviabg) and I guessed them: keliab as celiac antibodies, trciabe as T. cruzi, and trviabg as a guess based on trichinella. These three are low confidence. s-achr-ab in nmol/l gave a mass-style value range (0.25 cutoff), so I used Moles/volume. The unitless rows have mostly missing values, so I took the property to be Presence, or Titer for smooth muscle Ab. The IgG/IgM class is not stated for most antibody codes.

# Group 77

Mostly infectious-serology codes, easy to read. Ambiguities: the vt- prefix means point-of-care, and the specimen is unknown (serum or whole blood), so I guessed Serum. Most rows have no unit, so I assumed qualitative [Presence]. The s-hibab row with mg/l was named as a mass concentration. Rows with `A` flags and no numeric values support the qualitative reading.

# Group 78

Most rows have no unit or values, so I defaulted to [Presence] for serology antibodies. s-hbsab has several units (IU/L, mIU/mL, U/L) that all map to Units/volume. s-hbvpak is ambiguous; I guessed anti-HBs. s-rubeab doesn't say IgG, so I assumed it. s-gbmab with no unit could be Presence or Units/volume; I chose Units/volume.

# Group 79

Most codes here are hemoglobin variants (CO, Met, F) and Hb/Na by specimen. Ambiguities: the suffixes `-vt` (vieritutkimus, point of care), `-pt`, `-th` and `-hy` are unclear. I treated `-vt` as point of care only where the LongName said so. I read `-pt` and `-th` as plain Hb. `b-hb-p` is "upright" per the decoded suffix, but it may really be something else. Negative values in the unitless rows (methemoglobin, CO) suggest those are deltas or calibration values. `ab-hb-vt` is probably also point of care, though it is not stated. Whether the LOINC term is a Volume Fraction or a Mass Fraction for HbF, CO and Met is a guess.

# Group 80

All rows are oxygen saturation; the only differences are the specimen, read from the prefix. I left the property off and used the LOINC form "Oxygen saturation in X", which is how LOINC names it (no bracketed property).

- `ab-hb02sat` uses a zero in place of the letter O. I treated it as `hbo2sat`.
- `pb-hbo2sat` and `abhbo2satp` have unclear prefixes. `pb` could be peripheral or pulse-oximetry blood, so I guessed Blood for `pb` and Arterial blood for `abhbo2satp`.
- `ab-hbo2svt` is probably a typo for `sat`, so I treated it as saturation.
- `zb` is probably central venous blood. That is a guess.

# Group 81

Most codes here are blood-gas parameters whose specimen comes from the prefix (ab/cb/vb/zb). Several ambiguities remain:
- `o2-sis` (content) and `o2-vol` (volume fraction) both look like O2 content in vol%, so I used similar names for them.
- `zb` (central blood) was guessed as mixed venous.
- `hblask` was read as calculated hemoglobin.
- `vekaas` and `vekaasl` were treated as blood gas panels.
Knowing which analyte the lab reports (for example `tase` as base excess) would help.

# Group 82

Blood-gas group. The main ambiguity is the sample type: the `zb-` prefix (central blood) and `mb-` prefix (mixed venous) are guesses. The `to2c` rows (total oxygen content) have mixed units (% and ml/dl). I used Volume/volume for ml/dl. LOINC may have a dedicated oxygen content property, so the later step should check. `hbo2` and `o2hb` are both oxyhemoglobin fraction. `(t)` suffix means temperature corrected, which I put in the method slot.

# Group 83

The group is all bicarbonate, split by specimen prefix (ab, cb, vb, ua, uv, zb, mb, pb). Several variants are ambiguous. `ahco3` is probably actual HCO3. `shco3` is probably standard HCO3. `-st` is read as the Finnish "Stability" suffix, but it may be a calculated value. `vt` may mean "viitearvo" or "laskettu". I guessed `by calculation` for the `-st` and `vt` codes, which is uncertain. The `mb`, `pb` and `zb` prefixes are unclear, so I used plain Blood. Units were all mmol/l, so the property is clear. A lookup table of the blood-gas prefixes would help.

# Group 84

All rows are HbA1c variants. I used the % unit for the NGSP form and mmol/mol for the IFCC form. Rows with no unit and no values are a guess. Where the reference range was about 4–6 I assumed %, and where it was about 20–42 I assumed mmol/mol. Some empty-unit rows have odd ranges (for example 5.4–9.2, 15–31), which suggests mixed or wrong units. I couldn't decode the suffixes (/p, -p, vt, hy, nla, oma), which look like local or point-of-care variants. The -p suffix was decoded as "upright", but it probably means "pitkä" or "plasma". I treated the -O row as an ordinary quantitative HbA1c because its flags were H only. Capillary blood is in the system only for the cb- prefix.

# Group 85

Most rows in this group are molecular genetics tests (DNA or fusion-RNA) with no unit or values. The names therefore rest on the decoded LongName and the prefix. For these I guessed `[Presence]` or `[Identifier]` and a molecular-genetics method, so the search lands in the right family.

Some guesses are shaky:
- `b-cya-ms` (the unit is ug/l, so it is almost certainly cyclosporine by mass spectrometry) could have a `by Mass spectrometry` method in LOINC. I left the method off.
- `bm-cd34-ks` and `bm-mm-ift` are readings of abbreviations I'm not sure of.
- `b-fuus-mr` and `b-kml-qr` are generic fusion/BCR-ABL guesses.
- `bm-aspir` and `bm-mggfe` are procedure or morphology studies, not analytes.

The `qr` suffix looks like quantitative RT-PCR. The LongName column was very helpful. Reference ranges and `value_deciles` were empty for the genetics rows.

# Group 86

All rows are HLA typing codes with no unit or values, so names rest on the code text. The DNA-tutkimus ("DNA study") suffix points to a molecular method. "tarkennettu" (refined/high-resolution) is not encoded in the names. ly-hlab27 is HLA-B27 antigen. It is flagged only N or A, so I treated it as qualitative. The prefix says lymphocyte, but I used Blood, which is the usual LOINC system for this test. LOINC has no plain "[Type]" property, so some of these queries may need loosening in the next step.

# Group 87

All rows are INR (prothrombin time ratio), venous blood or capillary point-of-care. INR is unitless, so no property is bracketed. The "-pik" and "-hoi" suffixes are quick or point-of-care and anticoagulation-treatment hints. I kept the method as a generic coagulation assay. Units added no information here.

# Group 88

Several codes were ambiguous. Examples are b-sikiörh, which I read as ESR, b-sop.koe and b-xkoe, which I read as crossmatch, and s-igakeli, which I read as IgA anti-tTG. The unit and value columns were empty for many of these, so I guessed from the names alone. The b-hkr unit variants, such as % versus ratio, would help if the property were chosen per row. I mapped them all to Volume Fraction.

# Group 89

Nearly all rows are qualitative nucleic acid tests (the `nho` suffix means nukleiinihappo). The prefix is often missing or empty, so the specimen had to be guessed. Several pathogen mnemonics were read from truncated names: boppnho as B. parapertussis, kv229e/nl63/oc43 as coronavirus strains, and sh/eiec as Shigella/EIEC. `ab-vkteho` is unclear; I guessed base excess in arterial blood. The 100% missing values and absent units gave no help. A clear LongName would have helped most.

# Group 90

Most codes are respiratory virus nucleic acid tests, with Finnish LongNames that decode them. Rows without a LongName (inanho, infanho, and the pin*nho codes) were read from siblings' spellings. The system is not given, so I assumed a respiratory specimen. `vibrnho` is ambiguous. It could be Vibrio, but it may be a local code for another respiratory pathogen, and the 'N' flags suggest a panel member. The `pinfnho` row probably means parainfluenza virus, unspecified type. Specimen type and method are guesses, and a later step should check them against the real candidates.

# Group 91

All rows are qualitative nucleic-acid tests (NHO = nukleiinihappo), with no unit or values. The prefix is missing or empty, so I guessed the specimen. I used Stool for the enteric pathogens (Campylobacter, Salmonella, Yersinia, Plesiomonas, C. difficile) and Specimen for the respiratory and other tests. `-hinnho` is probably H. influenzae, and `-stinho` and `-cldinho` are guesses. The NAA method is an assumption. The specimen type is the main gap, and a source-system or specimen column would help.

# Group 92

Codes are Finnish allergen names (hevonen = horse; hevonee/hevonhie truncated or typo forms of epithelium/dander "hilse"). I mapped all to horse dander (e3) IgE in kU/L-type units (u/ml). Rows without a unit are guessed as Units/volume. Some of the "hevonen" rows may lack an IgE marker, which is unconfirmed.

# Group 93

Names were clear from LongName. Units were mostly missing, so quantity (copies vs IU) was guessed. Row 2558 has u/ml, so I used Units/volume. The first row has no prefix, so blood is a guess.

# Group 94

Viral nucleic-acid tests (-nh = quantitative, -nho = qualitative). Rows with no unit are guessed as copies/volume [#/volume]; the real unit is probably IU/ml or copies/ml. The `-` prefix rows have no specimen, so I used "Specimen". `povnh` is probably polyomavirus (PoV) but this is a guess. A unit field that mixes u/ml and iu/ml for the same code suggests data-entry noise. The long names say "DNA" for all the viruses except HCV and RSV, which I read as RNA viruses.

# Group 95

Most rows were readable from the Finnish abbreviations. The `l-met*` codes are all spelling variants of metamyelocytes (% of leukocytes). `ts-mgmtmet` is a guess: I read it as MGMT promoter methylation. `s-metnor` is probably a metanephrine/normetanephrine panel, but the LongName suggests it could also report each analyte separately. `du-metnef` has a unit of umol/24h, so I used Moles/time. The 24 h urine rows without a unit are probably the same test. Showing the full LongName for the `l-` codes would have helped.

# Group 96

Several codes were non-obvious. `b-peth` is phosphatidylethanol (PEth). Its unit is labelled umol/l but the values and the 0.3 limit suggest mg/l or umol/l, so I used Mass/volume. The `s-sertoab` and `s-vedolpa` codes are drug antibody tests. Their names are guesses. The `s-ceakym` code was read as CEA, but the "kym" part is unclear. I assumed `s-beta-1` and `s-beta-2` are beta-1 and beta-2 globulin fractions from electrophoresis. They could instead be complement C3 and C4, since values near 3.5 g/l and 3.2 g/l are plausible for those. The `b-retind` row may be the immature reticulocyte fraction, which is an assumption. `p-pegtsh` is probably TSH measured after PEG precipitation, which looks like a macro-TSH check. The `e-retik` row is in % and `b-retik` is in E9/l, but the `b-retik` deciles (37–131) look like reticulocyte counts. A no-unit sibling row could mean the unit was dropped.

# Group 97

Many local abbreviations are truncated (testovl = free testosterone calculated, testoms = mass spectrometry, hstesto = high-sensitivity testosterone). Some guesses are uncertain: s-tesmsvl (bioavailable?), s-testov in % (free fraction), s-psatot+v (treated as a total and free PSA panel). Units with a tiny unit_share were treated as the same analyte.

# Group 98

Most rows are streptococcal tests. The s-stpnN rows are serotype-specific pneumococcal IgG antibodies in mg/l. I inferred this from the code and the values, and the LongName is empty. The "-stpnag" and "-strjvi" codes have no system prefix, so I used a generic Specimen. I guessed the "fl-" prefix is vaginal fluid, which the decoded prefix confirms. The ps-straag unit is missing, but it is qualitative, so I used Presence. Prefix-less codes and empty LongNames limited what I could confirm.

# Group 99

Group mostly allergen-specific IgE (kU/l written as u/ml) and a few drug levels. s-anaspes is ambiguous (possibly anesthetic-related/antispecific); guessed loosely. Risperidone: the unit split nmol/l vs ug/l gives different properties. Missing-unit rows were named from the LongName alone.

# Group 100

Allergen-specific IgE codes. Some are truncated or misspelled, e.g. `cladhee`, `s-cefacie`, `s-lehmäe`, where the umlaut was dropped. I read `s-lehmäe` as cow milk (lehmänmaito) and `s-lehmhie` as cow dander (from its LongName). `s-cefacie` and `s-cefacle` are probably cefaclor, a drug allergen. Values in kU/l equal U/ml, so I used [Units/volume]. Rows without a unit still show IgE concentration magnitudes.

# Group 101

Most rows in this group are allergen-specific IgE tests whose allergen is only readable from truncated codes (alfgale = alpha-gal, amokige = amoxicillin, chipipe = chickpea, apim10e = rApi m 10). I guessed the allergen from the code, with no LongName to check it. The unit-less rows can't confirm the quantity, so I assumed U/ml in the same way as their sibling rows. The two aripiprazole codes were mapped on the unit alone (ug/l). sk-padihot is a histology study with no analyte, so the name is a generic one.

# Group 102

All rows are allergen-specific IgE tests (kU/l-like, reported as u/ml). Codes are truncated allergen names (e.g. s-aukusie = mugwort/"Artemisia"? guessed; s-kaurae = oat, s-kaurjae likely oat too; s-pääryne = pear; s-pinsiee = pine nut guess; s-valksie = garlic). Several are uncertain guesses (aukusie, kanalie, karmpue, nkaseie, sinappe). Missing-unit rows were named the same as unit rows.

# Group 103

Most rows are readable. Ambiguities: `sappih` is bile acids, which I took as total bile acids in µmol/l. `ts-breast` and `ts-padgast` look like pathology reports, so I named them as reports. The `ish` tests could be FISH or CISH, and I guessed FISH. Rows with the same code but different units, such as the empty-unit rows, got the same name because the code gives no reason to split them. The `s-hepsid` rows with mmol/l at 1% are probably a unit error.

# Group 104

Ambiguous codes: `m-komp-1` and `s-mkomp-N` are monoclonal component (M-komponentti) bands. `s-maksa-1`/`s-maksa-2` and `s-maksa1`/`s-maksa2` look like liver panel result slots. I guessed ALT or ALP for 1 and GGT for 2, but this is uncertain. The `s-maksa-1` values of 30–100 U/l fit ALP or ALT, and `s-maksa1` has a similar range. `s-maksa2` has values of 4–46, which fits GGT or ALT. `s-mansike` is strawberry IgE. `s-mantele` is almond IgE. `s-marsepe` is guinea pig epithelium IgE. Unit-less rows were given the same name as their unit-bearing siblings.

# Group 105

Most codes here were readable from the abbreviations (kardab = cardiolipin antibodies, karba = carbamazepine, ohkarba = hydroxycarbazepine, parv = parvovirus). For the same code, rows with and without a unit are ambiguous between titre and U/ml, so I used the unit and value shape to choose. IgM rows with no unit or values are a guess: I used [Presence] for parvovirus IgM, but the reference ranges on the cardiolipin IgM rows suggest a numeric result. Some p-kardab rows are labelled Plasma, but I used Serum or Plasma. s-kardab has no isotype in the code, so I left it generic.

# Group 106

Guesses: s-caspähe read as cashew nut (cashew = cashewpähkinä) IgE; s-parprot read as PTH (parathyroid protein), uncertain. f-calpro units ug/g give Mass/mass. The maito rows have no prefix, so I assumed serum IgE. Rows with identical codes but empty units were named the same as their unit-bearing siblings, because the code alone carries the analyte.

# Group 107

Ambiguous: the "pöly" codes are Finnish pollen/allergen IgE (pölyt could be dust or pollen). I guessed pollen for pölyryh, pölyryhmä and pölyt. I guessed dust mite for s-pöly-s, and a generic allergen mix for pölyer and pölyerittely. prlrec is prolactin recovery (%) after PEG precipitation, which is the macroprolactin screen. sy-polymor is probably the polymorphonuclear cell fraction in synovial fluid.

# Group 108

Group is all cortisol (korsol/kortisoli). np-pkorsi is ambiguous (no unit, A flags only); I guessed a urine qualitative cortisol, but it could be something else (e.g. a "P-korsi" panel). Rows without a unit were named by analyte and specimen only.

# Group 109

Several codes are cryptic: s-aurpulg (guessed uric acid, "urea/uric"?), s-thevulg (guessed theophylline, uncertain), s-keliseu(l) (celiac screen? guessed chemistry panel but could be coeliac antibody screening). Pure-name rows lack units, so properties are guesses. u-kemseul has junk units (form, h), likely data errors.

# Group 110

Most rows are drug-level abbreviations that read easily from the LongName. Ambiguous ones:
- s-goodpk is probably Goodpasture (anti-GBM) antibody.
- s-tosilit is unclear. I guessed a tosyl compound, but it may be something else, e.g. tosylate.
- ex-kolonvi is likely a sputum colony culture, but that is a guess.
- s-krtiin is creatinine, despite the odd abbreviation.
- s-digoks, s-klotsa and s-dmklots each have mixed units (nmol/l and ug/l or umol/l). For these I assigned the property from the unit.
- Rows with no unit and no values got the analyte's usual property.

# Group 111

Nearly all rows are bacterial culture or stain codes with no unit or values, so the names rest on the Finnish long names and prefixes. The u-bakt family is ambiguous. It could be a urine flow-cytometry bacteria count (e6/l) or a qualitative or semi-quantitative result. I used [#/volume] where a unit or values were present, and [Presence] otherwise. Some codes have a blank or odd prefix (-baktvi, -baktvr), so I used a generic Specimen system. u-partik is a guess at urine particles, and u-baktseu is a guess at a bacteria screen. Reading the system for the pu- (pus) codes as Wound is also a guess.

# Group 112

All rows are lactate; the system prefix distinguishes specimens. Suffixes like -teh, -evt, -lakteh are local variants (probably 'tehohoito', i.e. intensive care, or similar) and were treated as plain lactate. Rows without a unit got mmol/l based on the analyte's ordinary form. 'as-' was read as ascitic fluid, rendered as Peritoneal fluid.

# Group 113

The group was easy: it is all electrolytes. The prefix `ap-` is probably "arterial plasma" (blood-gas analyser). I mapped it to Serum or Plasma anyway, though a "Blood arterial" system could also fit. `du-kalsium` has no unit, but the 24-hour urine prefix and the reference range of 1.3–6.5 point to mmol/24h, so I used [Moles/time]. Rows with no unit or values got the ordinary mmol/l form. The `(ko)` and `(pi)` suffixes are local lab labels and I ignored them.

# Group 114

Most rows were readable. Ambiguities: "niskaturvotus" (nape/neck edema, mm) is likely nuchal translucency, so my "Edema by US" guess is weak. "ruokafx5" is the fx5 food allergen mix. "epiteelit" has no prefix, so I assumed urine from the sibling "u-epiteelit"; its E6/l unit is consistent with that. Rows that differ only by unit (empty vs. present) got the same name. A decoded prefix or long name would help for the unprefixed codes.

# Group 115

Group is all lymphocyte differentials. The unit (% vs e9/l) decides fraction vs. count. The specimen came from the prefix, and `l-` (leukocyte) was treated as Blood because it is really a blood differential. Ambiguous cases: `ly+mono` means lymphocytes plus monocytes (mononuclear cells); `-m` means supine; `u-lymf` in u/field is a urine microscopy count; `xxlymf` has no specimen, so I assumed Blood. Rows with no unit and no values are guesses at the property (a fraction for `l-` and body-fluid codes, a count for `b-` codes). Reference ranges did help here (20-45 means %, 1.3-3.6 means count).

# Group 116

The group mixes two unrelated families: "liusk-" (neutrophil segmented, "liuskatumaiset") and "lipi-/lipo-" (lipids, lipase, apolipoproteins). "yksit" (yksitumaiset) is mononuclear cells. The "-liik.im" and "-liik.np" rows have no prefix, so I guessed immature cells and band neutrophils from the names and the values. In "b-liuskat" the values (1.9–7.6 E9/l) point to an absolute count, not a percentage. Fluid prefixes (as, pf, sy, li) were read from the prefix column. Lipid panels (-lipidit) have no values, so I named them as panels. The row 3215 "l/yksit" guess (lymphocytes plus monocytes) is uncertain.

# Group 117

Two analytes in this group: transferrin iron saturation (tffesat, trfesat, trfe-sa, transf-sat) and folate (folaat, folat, folaatti). The prefix fb (fasting blood) is decoded ambiguously as "foreign body", and the unit levels suggest whole-blood folate. Row 3267 has unit "osuus"/ratio with values 0.09–0.42, so it is a fraction. I still used the same iron saturation name as the % rows, since the next step can choose the property. Rows 3239–3240 have a bare leading "-" with no prefix, so I assumed serum or plasma. Rows with no unit and no values were named from the analyte and specimen alone.

# Group 118

Group is HDL/LDL cholesterol. Rows without a unit are probably the same analyte in mmol/l, so I used [Moles/volume]. `fp-kol-ind` is read as non-HDL cholesterol (values 2-5 mmol/l, upper limit 4) — an assumption. `hdl-kol/kol-suhde` is the HDL/total cholesterol ratio, and I guessed the LOINC phrasing. `fs-kolldls` is a garbled LDL code. Some reference ranges show corrupt upper bounds (e.g. 3127, 89883).

# Group 119

Most codes decoded easily from Finnish abbreviations. Ambiguities: koirae/koivue/soijae likely mean recombinant or "e" allergen variants (guessed). Risk-score rows (down-risuh, ikäriski, tri18risuh) have no unit or values, so the guess is vague. Unit-less duplicates of hdl/kol are likely the same test with missing units.

# Group 120

Many codes here are body-fluid cell counts (-solut = cells, -muutsol = other cells) with no unit, so the property is a guess. The ALP isoenzyme codes (luu = bone, maksa = liver, suoli = intestine) were readable from the abbreviations. Row 3347's ug/l unit is a different property from U/l for the same code, so I named it Mass/volume. The U-solut codes could be urine sediment cell counts, such as erythrocytes or leukocytes. I could not tell which, so I used a generic "Cells" component.

# Group 121

Mostly amylase variants (total, pancreatic, salivary) across specimens. Ambiguities: `ab-artkaas` read as arterial blood gas (guessed CO2 partial pressure; could be another gas). `s-aridhas` guessed as arylsulfatase A, which is uncertain. `se-amyl` secretion mapped to generic body fluid. Rows without a unit were named from the analyte's usual unit, U/l.

# Group 122

Several codes were ambiguous. `s-valdos` has values around 10^4 pmol/l, so I guessed an aldosterone variant, perhaps from a vein sample. `s-aaldos` could be an adrenal vein sample or a different test. `album` at 23% mg/l is probably urine, but that is a guess. `s-alb/li` might be an albumin ratio to CSF, and I named plain albumin. `s-albimm` is probably immunoassay albumin. `du-aldos` appears with both nmol/24h and nmol/l. I treated the nmol/l row as a concentration. Neighbouring rows can't settle these cases, so the unit and the reference ranges decide.

# Group 123

Several codes are ambiguous. `afluu`, `afluust` and `luust` were read as liver ALP, which is a guess. `b-muut` was read as other cells in a differential count. `e-akantos` was read as acanthocytes. The `ph(akt)` rows have no clear specimen: the blood and serum prefixes are probably gas-analyser pH, so they may really be whole blood. Rows with `u/ml` AFP values in the thousands are amniotic fluid. Rows with the same code and no unit were named like their sibling that has a unit. That is the same test, but it is a weak basis.

# Group 124

Many codes here are local abbreviations (afmakro, afsuol1, afmaks1) for alkaline phosphatase isoenzymes/fractions, and I inferred them from context and sibling codes. The interpretations are uncertain. The anti-Xa codes (p-afxa*) are drug-specific calibrated anti-Xa assays, so I guessed chromogenic methods. `p-antifxa` is heparin anti-Xa. `pancardp` is unclear, and I guessed a cardiolipin panel. A LongName was missing for most of the alkaline phosphatase fraction codes, which made the fraction numbering a guess.

# Group 125

Most rows are basophil counts: % maps to Basophils/Leukocytes, and e9/l maps to Basophils [#/volume]. Prefix L- (leukocyte) is really blood, so I wrote Blood. The `-baso` row had unit % corrected to ratio, but I still used the fraction name. Rows without a unit (`b-baso` with no unit) default to the absolute count. Rows with a -m suffix (for example `l-baso-m`) were decoded as "supine", but the suffix more likely means manual count. Several codes (`b-lasko`, `f-elast1`, `blasti`) were guessed from the Finnish abbreviation. A few have no prefix, so the system is uncertain.

# Group 126

Mostly white-cell differential codes. I read `l-sauva` and its variants as band neutrophils (sauvat = rods), though they could be segmented neutrophils. `i-statna` is an i-STAT sodium, so I named it blood sodium. `l-eos-hy` and `l-eos-kd` are my guesses at manual or hand-counted eosinophils. `l-eos-m` carries a supine-position suffix, which is probably a decoding error, so I ignored it. Rows without units share the unit of the code's main row, but I did not borrow from siblings.

# Group 127

Group is mostly red-cell indices (MCV, MCH, MCHC) with the same code under several units, plus blood group and Coombs tests. The `e-` prefix means erythrocyte, but LOINC places these indices in Blood or Red Blood Cells, so system was a guess. `e-abo-rh` was decoded as "releasing hormone" in the suffix, which is wrong. The `-p` codes are probably point-of-care or a parallel analyser. The `ue-` rows are probably urine erythrocyte analyser output, so the urine system is uncertain, and I used the Red Blood Cells system anyway. The Coombs variants (`coomp`, `coomc3d`, `coomigg`) were read as polyspecific, complement and IgG reagents.

# Group 128

The codes are clear: mononuk means mononuclear cells and polynuk means polymorphonuclear cells. The prefix gives the fluid. Rows without a unit or values are probably also differential percentages. The sy-mononuk row with no unit has values up to 66, so it is probably also a percentage. Li-mononuk has a 94–100 reference range, which looks odd for mononuclear cells. It may really be a combined value, or the range may be wrong. The ascitic fluid system was mapped to Peritoneal fluid, which is my best guess for LOINC's wording.

# Group 129

Group mixes adenovirus tests (antigen/NAA) with amino acid tests. No units or values, so properties are guesses. The bare "-" prefix rows (3612, 3613) have no specimen; I assumed stool for the antigen and a generic specimen for the NAA. Amino acid rows may be panels of several amino acids, so the single-analyte name is only an approximation.

# Group 130

Most rows are monocyte differentials. The share unit (%) is a fraction, so I used the no-bracket "X/Leukocytes" form. E9/l rows are absolute counts. Prefixes like l- and b- both mean the blood differential, so I used Blood for both. Rows with no unit or values were guessed from the analyte's usual form. The -mono and xxmono codes have no specimen, so I assumed Blood. The "-m" suffix means supine, which LOINC doesn't model, so I ignored it. For -myconho and -mycoty I relied on the LongName.

# Group 131

Almost all rows are neutrophil counts; the main decision is % (fraction of leukocytes) versus e9/l (absolute count), taken from the unit. Rows with no unit and no values (e.g. b-neut with no unit) were guessed from reference ranges: 1.5–6.7 means an absolute count, 40–80 means a percentage. Several rows are uncertain: `l-neut` and `b-neut` are labelled Leukocyte or Blood by prefix, but both are almost certainly whole-blood differential counts, so I named them Blood. `b-pseutro` is probably a mislabel, with values of 53–263 that fit neither a neutrophil count nor a percentage. `l-neut-m` is a lying-down variant, but LOINC probably has no separate term for it. Unit-less codes with no reference range, such as `neutrof`, are only a guess at percent.

# Group 132

Rows were mostly clear from the prefix: as = ascitic fluid, pd = peritoneal dialysis fluid, pf = pleural fluid, sy = synovial fluid, li = CSF. I used "Peritoneal fluid" for ascitic fluid, which is the closest LOINC system. I read `se-` as secretion and guessed "Body fluid", which is uncertain. `fb-leuk` has the prefix meaning "Fasting blood / foreign body", but its values and ranges look like blood WBC, so I treated it as blood. `leuk` and `uleuk` in u/field are urine sediment leukocytes per high-power field. The `leuk` row in e6/l is probably urine as well, but I couldn't confirm that. Odd units such as e9/l on `pf-leuk` and `sy-leuk` are likely entry errors. I kept the count property for them anyway.

# Group 133

Most codes are leukocyte variants. Suffixes such as -pt, -vt, -pä, -hy, -bv and -la are local and ambiguous. I read -vt as point-of-care (vieritutkimus, per the LongName), but I still named it as an ordinary automated count. I read -bv as a automated urine count and guessed -la. Several u-leuk-o rows have `estimate` units or small integer values, so they are probably semi-quantitative strip grades. I named those as [Presence] by test strip. `s-leu-eo` is unclear. I guessed serum eosinophils, but it may be a different analyte. For `li-leukmuu` and `sy-leukmuu` I guessed a differential of other cells. The `-muu` suffix probably means "other cells", and the `%` unit supports a fraction.

# Group 134

Most codes are `<prefix>-prot`, so the specimen is the main variable. `as-` is ascitic fluid, which I mapped to LOINC's Peritoneal fluid. `l-prom` is probably promyelocytes in the leukocyte differential, but that is a guess. `cu-prot` has unit `g` with no time, so I treated it as an amount per collection. The `du-prot` units `mg` and `g` are really per 24 h, so I used `[Mass/time]`. Fraction codes (`-fr`) were named as electrophoresis panels. `u-prot-o` values are semi-quantitative 0–2, so I used `[Presence]` by test strip. Some rows have no unit, and a sibling row's unit does not tell you theirs.

# Group 135

Group is mostly erythrocyte counts across body fluids. The `-syto` rows (irtosolututkimus, free-cell study) are ambiguous between a panel and a cytology finding. Several have no unit or values, so the property was guessed. `u-erytla` is probably a different quantity (perhaps erythrocytes by flow cytometry); I mapped it to the plain count. `-notto` codes (probably "finding/note") are guessed vaguely.

# Group 136

Most rows are transferrin or triglyceride, so they were straightforward. The unclear ones are the p-traihus, p-traika and p-traispr rows. I read them as thrombin time variants (trombiiniaika), but they could be other coagulation tests, such as TT with different reagents. I guessed the same name for all three. pt-ttr+inr is a Thrombotest (TT-%) plus INR. I mapped it to INR, but the % unit points to Thrombotest or Quick percent, so the real concept may differ. An empty unit with no values gave no property evidence, so I used the plain property for each analyte.

# Group 137

Chromosome codes (kromos/kromhem) carry no unit or values; I named them as chromosome analysis panels by specimen. MoM codes (hcgbvkmom, ntkmom, pappakmom) are ratios; I guessed the analytes from the abbreviations (free beta-hCG, nuchal translucency, PAPP-A). heptem/ml is a guess: it could be a heparin-related test, and the % unit contradicts that. b-tacroms is probably the LC-MS/MS method, which the code implies but doesn't state. The b-trom* variants are all platelet counts.

# Group 138

All rows are uric acid (uraatti), so the main task was choosing the specimen and property. Several p-uraat rows are labelled mmol/l, but their values (244–503) and reference ranges (155–480) are µmol/l. That is a unit typo, and I named them as µmol/l, which is still [Moles/volume]. The bare `uraatti` row has no specimen, so I assumed serum or plasma from its values and ranges. `du-uraat` has no unit, so I guessed a 24-hour urine amount ([Moles/time]). Its unit may really be a concentration. The `u-uraat` rows in mmol/l have values of 0.6–3.5, which fit a urine concentration. Adding a corrected-unit flag to the table would help.

# Group 139

Most rows are plain creatinine or urea tests, so the system prefix decides the mapping. Some calls were judgment calls:
- `as-` is ascitic fluid, which I mapped to peritoneal fluid.
- `se-` is "secretion", which I mapped to the generic body fluid.
- `p-krea` in ml/min/173m2 is an eGFR, not creatinine, so I named an eGFR concept.
- `du-krea` has no unit on most rows. The values (about 5–15) and the 24 h prefix suggest mmol/24h, so I used `[Moles/time]`.
- `du-urea` has no values, so its property is a guess. I used `[Moles/time]`.
- `u-urea` is labelled mmol/l, but its values (64–356) look like mmol per day. I kept `[Moles/volume]` and did not change it.
- `p-krea` with mmol/l is probably a unit typo for umol/l.
It would help to have the specimen volume or collection duration for the urine rows.

# Group 140

Row 3986 got a garbled guess, which was my error. The code s-ohrae (f6) is rock/ear-related allergen "Ohrajauho" = barley (f6), so the correct name is "Barley IgE Ab [Units/volume] in Serum". Row 3987 is also barley, not mugwort. Ohrajauho means barley, and f6 is the barley allergen code. u-krealb is ambiguous: mmol/l with values of 4-14 could be creatinine, but the code may be a creatinine/albumin variant, so it is a weak guess. The l-gran and similar codes in other fluids are differential percentages. Reference ranges are inconsistent across units for the same code (prealbumin).

# Group 141

Many codes are local, truncated variants (p-krea-vt, u-kreahuu, p-urea-dj). Guesses were based on the analyte and the unit. p-urea-de has values of 13–26 mmol/l, which suggests dialysis pre-dialysis samples. Renin in mU/l is an active-renin concentration, but LOINC may hold it as mass or catalytic units. p-areninm, p-oreninm and p-vreninm are probably typo variants of renin. For pt-krea-cl I guessed a clearance name; the unit ml/s/173m2 suggests a body-surface-normalised rate.

# Group 142

Most rows are albumin/creatinine ratio variants, with mg/mmol and g/mol units. Both are mass ratios, so I gave them the same name. Several codes are ambiguous: u-pikre could be a "pikre" (picrate) test or phosphate, u-sakkaa could be sucrose or a sugar test, and u-nakre and u-cakre are guesses. Reference ranges and units helped for the albumin and protein rows. The blank-unit rows with no values give no quantity evidence.

# Group 143

Urine sediment group: many local abbreviations (levyep = squamous epithelial, pienep = small round epithelial, välimep = transitional/intermediate epithelial, jyvlier = waxy?? uncertain, "jyvä" means granule so jyvlier may actually be granular casts). Unit e6/l vs u/field distinguishes automated count from microscopy per field. Guesses for epit/epitla/epipien are uncertain; a LongName would have helped.

# Group 144

Several codes carry no unit or values (hCG, CK, f-hhb-o), so I used the plainest property. The hCG codes are ambiguous between quantitative and qualitative. `p-hcg-tot` has a reference range up to 5 and no unit, so I guessed [Moles/volume]; it could be [Units/volume] instead. The `u-ph-*` variants (0, huu, hy) look like local suffix variants of urine pH, and I mapped them all to plain urine pH. Hand-corrected units such as `ph` or `form` would help if they were given consistently.

# Group 145

u-ominp-h is likely urine specific gravity (values 1.005–1.026, "omin.paino"), which I inferred from the values and not from the code text. u-veri-o is urine blood, and I mapped it to hemoglobin by test strip. The confirmatory (-ct) codes are guesses at method wording. u-huumlct is a broad drug panel. The "estimate" and "form" units are placeholders, not real units.

# Group 146

Most codes here are readable (keto = ketones, suhti = specific gravity). Ambiguous codes: u-syto-1 (probably urine cytology or a sediment test), u-tutk-1 and u-tutkesi (urine examination or pre-test), cu-kesto (collection duration in minutes), and u-keto-de (the values look like clock times). The unit "l" and "estimate" on u-keto-o are noise. Panel guesses for u-tutk-1 and u-tutkesi are uncertain.

# Group 147

Most rows were easy: osmolality, immunofixation, normetanephrine, and the 24-hour urine volume and timing codes. The `cu-` prefix (collected urine) is ambiguous, and I treated it as plain Urine. `cu-aika(s)` is a collection time in seconds, around 30000 s, or about 8 hours. I guessed `Collection duration` for it. `f-noroag` is read as norovirus antigen, which is a guess. `u-osmest`, `u-osmoest`, `u-osmoie` and `u-osmole` are variant spellings, probably for estimated or specific timed samples, and I mapped them all to plain urine osmolality. Some units are wrong. `du-kors-v` is in `nmol/l` in one row, and `u-osmoest` is in `mosm/l` in another. I guessed the property from the code's usual unit instead. LOINC may also use `[Osmolality]` or `[Moles/mass]` for osmolality, and I wasn't sure which.

# Group 148

The *-diffi rows have no unit or values, and the names don't say whether the result is a panel or a single text result. I named them as differential panels. The b-tbifng rows have mixed units (iu/l is likely a typo for iu/ml). The b-lydiff rows could instead be a single lymphocyte fraction, so those two are guesses.

# Group 149

The group is "vieri" (Finnish for "foreign/other"?) variants. I read it as a suffix on routine tests. The prefix is unclear, so I used the usual system for each analyte. Row 4230 (crpvieri, no unit) has values of 1.3–9, which suggests a different CRP assay, and 4234 and 4236 have almost no values. A unit-less INR is a ratio, so I added no property. Names without a unit or values are guesses at the analyte's usual property.

# Group 150

Most codes here are culture tests with the specimen prefix missing, so I used the generic "Specimen" system. Codes like -tbvrvi (stain plus culture) and vrevi (VRE) were read from sibling rows. gfr-e-epi is an eGFR (CKD-EPI) and is the only row with a unit. A decoded system for the bare "-" codes would help.

# Group 151

The codes are nurse-performed (hoitaja) point-of-care variants. The suffix in parentheses is a source-system label and not part of the analyte. Rows with no unit and 100% missing values (e.g. 4278, 4280, 4288) are named from the analyte alone. I assumed the default property for each. TnT without a unit is probably ng/l, which gives Mass/volume. Some CRP or Hb rows may really be whole-blood point-of-care tests, so the system could be Blood instead of Serum or Plasma.

# Group 152

"pika" = point-of-care (pikatesti) suffix. Rows without a unit give only the name. The CRP values (up to 125) are consistent with the standard mg/l unit. The "cv19pika" row has no unit, so I guessed a rapid antigen test, though it could be PCR. The mpoab and pr3ab rows have no unit, so the property is a guess. Because the n_subjects counts are lower than n, the same test was repeated per patient.

# Group 153

The "pika" suffix means point-of-care (rapid test), which LOINC mostly doesn't encode, so I assumed Blood as the system. fiddpika is probably D-dimer (fibrin D-dimer), but that is a guess. tnipika and tnlpika are probably troponin I and troponin T, but tnl may be a typo. The INR rows have a unit of "inr" or none. Some INR values are therapeutic and others are normal. Sample type (capillary or whole blood) is unknown. A POC flag in the prompt would help.

# Group 154

"pika" means point-of-care (quick test) here. It is a suffix, not part of the analyte. Prefixes like `cb`, `vb` and `ab` carry the system. `ts-padpika` is a quick frozen-section pathology test, and `ts-ihpika` is probably immunohistochemistry; both are guesses. Rows 4344 and 4359 have no clear prefix, so I inferred arterial for `ab` and capillary for `cb`. HbA1c in `%` and in `mmol/mol` are different units, so they map to different LOINC properties.

# Group 155

Most codes here are ionized calcium (ca-ion, ca-iona, with stray punctuation) in various specimens. `het-ion` is ambiguous: LongName says "Happoemäste ja elektrolyytit" (acid-base and electrolytes) for cB/vB, so I named those as panels. For `ab-het-ion` there is no LongName, so I guessed hematocrit from "het", which may be wrong, since the same pattern probably means a blood-gas panel. `nh4-ion` is ammonium/ammonia in µmol/l. Rows with no unit and no values were named from the code alone.

# Group 156

All rows are ionized calcium, pH-corrected to 7.4. The specimen is taken from the prefix: S, P, fS, cb (capillary blood), or none (default Serum or Plasma). Values of about 1.2 mmol/l make the property [Moles/volume]. Rows with no unit still carry that analyte, so I used the same property. LOINC has a pH-adjusted concept, "Calcium.ionized [Moles/volume] adjusted to pH 7.4 in ...", so I wrote the names in that form. Capillary blood is mapped to Blood.

# Group 157

Globulin fractions (alfa1-glob etc.) have no prefix. I assumed serum protein electrophoresis in g/l. The cU-a1miglo rows are in ug/min, so I used [Mass/time], though the "collected urine" label might mean a timed collection. Rows with no unit were given the analyte's usual property. The unit-less u-b2miglo rows take the mg/l property as a guess. Reference ranges and a unit on every row would help.

# Group 158

Beta-1/beta-2 are serum protein electrophoresis fractions (g/l). The vertca* codes are probably CA tumour markers (vert = verenkierto?), assumed serum. virtsamäärä is assumed to be a 24-hour volume because the values are 1100–3160 ml. It could also be a different collection period.

# Group 159

Many codes are local (oma- = own-lab prefixes, isoenzyme ALP fractions). Guesses for "oma-b-fidd" (ferritin, mg/l magnitude odd; could be another analyte) and "maksa-1/2" (ALP liver fractions) are uncertain. The ekg row is an administrative count flag, so a study name was guessed.

# Group 160

All rows are C-peptide in nmol/l. The Finnish suffix "a" or "aj" (aterianjälkeinen, post-meal) was read as a post-meal challenge, which is a guess. "fp"/"fs" fasting prefixes were not carried into the system. "jc-pept" was read as a typo for C-peptide. The LongName "proinsuliinin" is probably a mislabel.

# Group 161

Most of this group is CRP with varied local suffixes (hoi, hy, vt, oma, poc, p). These are site tags, not methods, so I gave them all plain CRP in Serum or Plasma. The -O codes have mg/l values, so I treated them as quantitative. tth-screen is ambiguous (possibly TSH screening); I guessed thyrotropin. du-6c-porf is a guess at 6-carboxyl porphyrin, and I named urine porphyrins. For the vehnä (wheat) rows, I assumed IgE from the u/ml unit. Items that would have helped: a LongName for the local codes, and values for the rows that have none.

# Group 162

Many codes are ambiguous. `b12-akt` (active B12) and `b12-tc2` (TC2-bound) were both mapped to holotranscobalamin. `p-bil-l`, `p-bil-lap` and `p-bil-vt` were read as total bilirubin. They might instead be bilirubin in other forms (such as "lapsi", child), so those guesses are uncertain. `fb-b1-vit` is thiamine in blood. The `fb` prefix was wrongly decoded as "foreign body" in the table. For `fp-b6-vit` I assumed pyridoxal phosphate, though LOINC may use plain pyridoxine. Rows with a blank unit got the same name as their sibling with a unit. Their reference ranges and values suggest the same unit, but the table gives no direct unit for them.

# Group 163

Most codes are readable tumour markers (CA 12-5, 15-3, 19-9), C1 inhibitor (antigen in g/l, functional activity in %) and COVID tests. Ambiguities: the specimen for the COVID codes isn't stated, so I guessed a respiratory specimen or nasopharynx. The ionized calcium rows with the "-" prefix have no specimen, so I guessed blood. The same code appears with and without a unit, and the rows with no unit are most likely the same test. The ca153kym and ca153ver codes may mean "kymmen" and "veri" (specimen variants), which I couldn't confirm.

# Group 164

Most rows were easy: the `LongName` column and the prefix decoded the analyte. Two things were ambiguous. `s-d-25-32` has a trailing "32" that may be a local assay or lab variant, so I treated it as total 25-OH vitamin D. `s-ck-bb` reads 0 at every decile, so it may be semi-quantitative. I guessed activity for the rows with a unit and Presence for the row with no unit, but that is a guess. The rows with no unit are the same code as their sibling rows with a unit, so I gave them the same property. I used "Serum or Plasma" throughout, including for `fp-ca-albk`.

# Group 165

All rows are pathology (PAD) reports with no units or values, so I named them as generic pathology study terms by specimen. Suffixes such as -ev, -tk, -y, -5tu are ambiguous and were guessed. Separating the ts-pad-1 to -4 size categories isn't possible in LOINC naming.

# Group 166

Lymphocyte subset codes are mostly clear. The ly- prefix means percent of lymphocytes. The b- prefix with e6/l or e9/l means an absolute count. Rows with no unit were assigned by analogy to the same code's name and reference ranges. For example, ref ranges around 80-600 point to an absolute count. The s-gt-cdt unit and values (about 3) suggest a % of total transferrin, but I'm not sure. The ly-ttcd4/8 row is probably the CD4/CD8 ratio. Better evidence on whether a count is in e6/l or e9/l would help. Both units belong to the same LOINC concept, since LOINC doesn't distinguish them.

# Group 167

All rows are NT-proBNP variants. Many are local variants (vt, pika, ksks, lb, -o, -p) that I mapped to the plain NT-proBNP term. `-o` rows have ng/l units, so I treated them as quantitative. The `-p` suffix probably means upright, but I kept the plain name. `ps-probnp` (pharyngeal secretion) is probably a prefix error, so I used serum or plasma. Rows with no unit all share the ng/l analyte, so I gave them the same Mass/volume property.

# Group 168

Most codes are PSA variants: total (-t), free (-v), free/total ratio (-v/t, -suh). Rows with ug/l under ratio codes (e.g. p-psa-suh in ug/l) are probably entries of total PSA, so I named them as total PSA mass concentration. The odd variants (psagen, psaleik, psamob, psasäde) are PSA density/velocity/age-specific or similar local codes. I guessed plain total PSA for them; this is uncertain. Rows with no unit or values rely on the code only.

# Group 169

Nearly all rows are estimated GFR variants (MDRD, CKD-EPI, Cockcroft-Gault, cystatin C). Suffixes like -3, -o1, -tje, -arv were ambiguous, so I used generic eGFR names. pt-klr-tje is guessed as creatinine clearance (klr = kreatiniinipuhdistuma?) and may be wrong. pt-dxm-r1 without a unit is a dexamethasone suppression test; the row with nmol/l is probably cortisol rather than dexamethasone, so that guess is uncertain. Missing units are common, and the rows with no unit and no values rely on the name alone.

# Group 170

Most codes in this group are Pt- procedures (EKG, spirometry, Pap smear, polygraphy), not specimen tests. They carry no unit, and the values are mostly 0/1 flags. I named them as panels or studies. Some guesses are loose: pt-potot, pt-paino and pt-ekg-15 are unclear. pt-fvspi* was read as FVS/spirometry (FVS probably stands for forced vital capacity). The LongName column was missing for most rows, so a fuller code table would help.

# Group 171

Groups are "ulkonäkö" (appearance) tests on CSF, pleural and synovial fluid, plus patient temperature. There were no units or values for the appearance rows, so I used the plain "Appearance of <fluid>" form. The `-n` suffix is unclear. It may be a nominal or numeric variant, so I treated it like `-o`. The temperature rows are in °C and all sit around 37, so I used "Body temperature".

# Group 172

All rows are P-FiDD (fibrin D-dimer) variants. The suffixes (-hoi, -hy, -lb, -vt, -pik, -os) are likely local site or sample-type codes and don't change the analyte. The -o rows have a "qualitative" suffix, but their mg/l values and ranges show a quantitative result, so I kept [Mass/volume]. Unit-less rows were given the same name, since the analyte is the same. The assay is DDU/FEU ambiguous. I used "Platelet poor plasma" for D-dimer because that is the usual LOINC system. The search may also need the plain "Plasma" variant. p-fimo-o is fibrin monomer, which I treated as qualitative.

# Group 173

Many codes here are local variants: ver = veri (blood), ong = ongelma, peg = pegylated/precipitation, refl = reflex, abr = antibody receptor, and /0, /20, /60 are TRH-stimulation timepoints. I guessed these. The s-tshrab unit rows (iu/l, u/l, iu/ml) are all TSH-receptor antibody, and the value deciles differ between them. The p-t4-vver code could be free or total T4, and I assumed free. Short LongName hints were missing for most rows.

# Group 174

Many codes use suffixes like -hoi (nursing/ward?), -ses, -spr, -spa, -hy, -lb, -vt that are local lab/site qualifiers, not methods. I read p-tt-sp* as Thrombotest/PT % activity (Quick) and p-at3-spr as antithrombin % activity. The troponin T rows are mostly unitless with missing values; I guessed Mass/volume (ng/l). p-tnt-o carries a qualitative suffix but values are numeric, so I treated it as quantitative. pt-nkäsp was too unclear and I left it empty.

# Group 175

Many codes here are coagulation factors reported in % of normal, so I used LOINC's "actual/normal" form. I chose Platelet poor plasma as the system, but plain Plasma could be the better match. The viral antigen rows (-hsvag, -pin1ag and similar) have no specimen prefix, so I guessed "Specimen". The real specimen is probably a nasopharyngeal swab or aspirate. The row `hb(nla)` is in g/l, which I read as a hemoglobin value from a point-of-care or external source. Rows with a blank unit duplicate the code's main unit, so I named them the same way. Specimen prefixes and units would help on the antigen codes.

# Group 176

The "pika" prefix means point-of-care quick test. I read it as a hint about the setting, not as a method, so I left it out of the names. Rows without a unit or values (5000, 5012) were named as plain CRP. Row 5010's "Native preparation" suffix is a false decode of "-na", which is sodium. For HbA1c I assumed the IFCC mmol/mol form for the unit-less rows too. Their values of 38–77 fit mmol/mol.

# Group 177

Many codes are local, with no LongName. I guessed from the abbreviations. Examples: `veka` is probably "verikaasu" (blood gas), `pocabrc` and `poccv19` are POC COVID/ABRC-type tests, and `vekapak1` is a package. All of these are uncertain. The `p-posturea` and `p-preurea` codes are post- and pre-dialysis urea, and I guessed that from the prefixes. Rows with no unit and no values forced me to guess the property. The `-pocabrc` and `vekapak1` guesses are weak.

# Group 178

Group is simple: transferrin (g/l) and desialotransferrin (carbohydrate-deficient transferrin, % of total). Ambiguity: a bare "-transferriini" has no specimen prefix, so I assumed Serum or Plasma. Desialotransferrin with no unit is assumed to be % like its sibling row (the reference ranges 0-2.4 support this).

# Group 179

Mostly creatinine, PTH and CK. Row 5059 has no prefix, but its values (3–18) and mmol/l unit point to urine creatinine, so I named it that. Row 5067 (parathormoni, pmol/l) has no specimen, so I assumed serum or plasma. I treated all PTH as intact PTH. Rows without a unit or values got the usual property for the analyte. The name also fits the 'p-kreatiniini,pika' point-of-care row, which I left without a method.

# Group 180

All rows are TSH (tyreotropiini). Units mU/l and mIU/l are both [Units/volume], so I gave every row the same name. The (ko) and (pi) suffixes are probably local lab or site markers, so I ignored them. Row 5075 has no unit, but its values and reference ranges point to TSH in mU/l. It also carries many A and L flags, which may mean mixed or low-value results. I used "Serum or Plasma" for the p- and s- prefixes alike, because LOINC's standard TSH term uses that combined system.

# Group 181

Mostly straightforward. Ambiguities: p-troponiinit is assumed to be troponin T (the Finnish default; troponin I is possible). Stool calprotectin in ug/g is a mass ratio. Unitless rows were named like their unit-bearing siblings by analyte only. Erythropoietin u/l and iu/l were both treated as Units/volume. Plain "albumiini" with no prefix and g/l was assumed to be serum or plasma; the mg/l row was assumed to be urine.

# Group 182

Most codes here are readable Finnish long names. Two guesses are uncertain. Neither has a LongName to confirm it.

- **"maksa-1/2-isoentsyymi"**: I read these as alkaline phosphatase isoenzymes, liver for 1 and bone for 2. The values (U/l, with 2 roughly 4–76) fit ALP isoenzymes. They could be another enzyme, such as a GGT isoenzyme.
- **"s-d3-vitamiini-25-oh"**: I mapped this to 25-OH vitamin D3 alone. The lab may report total 25-OH D instead.

I treated the albumin and globulin fractions as electrophoresis results. Rows with no unit and no values got the plainest property for the analyte.

# Group 183

All rows in this group are white-cell differential components. I read the % rows as fractions of leukocytes and the e9/l rows as counts per volume. Codes with "konedif" or "konediffi" mean machine differential, so I added "by Automated count" to those. I left the method off the other rows. "l-" in "l-bas", "l-eos" and so on is probably "laskennallinen" (calculated), but I didn't add a method for it. Rows with no unit and no values (for example 5170) were named after the analyte, using the property of the sibling-code spelling. That is a guess. "neuttot" is total neutrophils, which I took as an absolute count in e9/l. Some manual-differential codes ("b-diffi") might map to "by Manual count". The codes don't say so, so I left that out.

# Group 184

Group is a CBC with differential, one code per analyte, split by unit (% vs e9/l). Rows with no unit or values were named like their sibling analyte, as the code makes the analyte clear. Ambiguities: the "pvk+tkd" code is a combined count and differential, but each row is a single analyte, so I named single tests, not panels. For MCV, MCH, MCHC and RDW I wrote the LOINC property forms from memory. MCV is probably "[Entitic volume]" and MCHC probably "[Mass/volume]". Immature granulocytes (ig) is ambiguous between % and absolute count, but the unit here is %.

# Group 185

Group mixes pH, bicarbonate, complement and testosterone codes. Urine pH and qualitative strip tests assumed test strip method. Free testosterone in pmol/l assumed. Fasting pH codes (paastoplasma/seerumin pH) are odd, probably blood gas pH. Missing values on the u-kemseul glucose/nitrite/protein rows made the semi-quantitative nature ambiguous.

# Group 186

Cell-count group; mostly straightforward. Ambiguities: unprefixed codes (erytrosyytit, leukosyytit, lymfosyytit) assumed blood. Units "%" vs e9/l decide ratio vs count. Row 5260 has mixed deciles (fractions and percents) but still a % differential. "u/field" rows mapped to per-area microscopy (high-power field) in urine sediment, though unprefixed ones might be other specimens. Row 5279 (e6/l, unprefixed leukocytes) guessed as body fluid.

# Group 187

Many "(kval)" rows lack a prefix but are clearly urine dipstick (acetone, nitrite) given the sibling u- codes; I inferred urine for the unprefixed ones, which is a guess. Rows 5307/5312 (erythrocytes/leukocytes kval) are also assumed urine. Unit "estimate" with all-zero deciles indicates ordinal results. Base excess in 5305 has "valtimoveri" (arterial blood) in the name but reference ranges are odd (0.7–3); this might be a different quantity, but I kept it as base excess.

# Group 188

Group is mostly total cholesterol in mmol/l. Ratio rows (kolesteroli/hdl-suhde) were treated as total cholesterol/HDL ratio. 'kolesteroli/lipidit' looked like total cholesterol from the lipid panel, given values and range. Rows without a unit got the same name as their sibling because the analyte is unambiguous.

# Group 189

Group is differential count components. The unit (% vs e9/l) decides between the fraction form and the [#/volume] form. Rows with no unit or values (5365, 5369, 5376, 5382, 5385, 5390) were guessed from the reference ranges. A range around 40-78 means a percentage, and a range around 0.03-0.45 means an absolute count. Some are ambiguous. The `l-` prefix (leukocyte) is really the blood differential, so I used Blood. Rows 5379 and 5383 (`basobasofiilit`, `eoseosinofiilit`) look like a prefix typo.

# Group 190

Many codes are truncated Finnish words. "immunoglobuliinia/e/g/m" is the Ig class letter fused to the word, so I read it as IgA, IgE, IgG or IgM. "tyreoglobuliiniva" most likely means thyroglobulin antibodies (-vasta-aineet), but it could be thyroglobulin itself. Row 5420 (celiac, IgA) is ambiguous: it could be total IgA or tTG-IgA, and I guessed total IgA from the g/l unit. I could only guess the "pvk:nosana" rows as plain hemoglobin and platelets in blood. Hemoglobin A1c in mmol/mol is the IFCC ratio.

# Group 191

All rows are free T3 or free T4. Units are pmol/l, so I used [Moles/volume] throughout. I named rows without a unit the same way, since the analyte and its usual form are clear. The suffixes (ko), (pi), (t3v) and (t4v) look like local lab or instrument variants, so I ignored them. Serum and plasma were both mapped to "Serum or Plasma".

# Group 192

Most rows were simple analyte/specimen reads. Point-of-care codes ("pikatesti", "pikahoitoyksiköt") could map to blood-specific LOINC terms, but I used Serum or Plasma. Renin in mU/l is ambiguous between mass and activity, so I used [Units/volume]. Troponin T rows with no unit are ambiguous: the "-O" row is qualitative, and the others I guessed as ng/l mass concentration. The creatinine rows with no unit were named the same as their sibling units, because the name itself is clear.

# Group 193

All rows are rheumatoid factor. The only real ambiguity is quantity versus qualitative. Unit-less rows are almost all missing values, with N flags only, so they could be qualitative. I named them by the quantitative form unless the name signals qualitative. Row 5491 (fp-, no unit) got a [Presence] guess, which is weak. Sibling rows with the same name carry iu/ml, so the unit-less rows are probably the same quantitative test with values not recorded. Rows 5493 and 5491 are the least certain. The kiu/l and u/ml units are equivalent to IU/ml, so I used [Units/volume] for all of them.

# Group 194

Group is Viitasaari-site lipid/renal codes and point-of-care HbA1c. Rows with no unit/values were named like their sibling unit-bearing rows only because the same code text states the analyte. The GFR formula (CKD-EPI vs MDRD) is guessed from "-md" suffix; ambiguous. Concatenated codes (p-krea+gfr,pt-gfre) needed splitting to read the part that applies to each row.

# Group 195

All 13 rows are triglycerides. I gave them all the plain `Triglyceride [Moles/volume] in Serum or Plasma`. The rows with a mmol/l unit have values of about 0.5–2.5, which fits that property. I used the same name for the rows with no unit, because the name is the only evidence there.

Fasting (fP, fS) isn't part of the LOINC system, so I dropped it. I also used the combined Serum or Plasma for the plasma-only and serum-only codes, because LOINC's standard triglyceride term uses it. Narrowing to Serum or Plasma alone would only help if the search came back empty.

# Group 196

Qualitative albumin rows (kval/osoitus) have unit "estimate" and values 0/1/2, which I read as semi-quantitative dipstick. Troponin type (T vs I) is not stated in the code, so I guessed T, and the next step should check it. Rows with no unit and no values were named from the analyte alone.

# Group 197

Many rows are the same analyte, differing only by unit presence. Casts (lieriöt) are guessed as hyaline casts, but the code doesn't say so, so that may be wrong. Rows 5583/5584 are point-of-care ("neste-pika") codes. 5587 (pölyerittely) is a pollen panel but reports a single unit, so a panel name is a guess. The name field is empty for no rows.

# Group 198

Most codes were readable. Ambiguities: `e-kokojakauma` is RDW-CV (% ratio), not RDW-SD. `fb-folaatti(k-pks:n)(ko)` has an unclear specimen, so I guessed blood. `folaatti(fe-folaat)` is erythrocyte folate, judging by values around 2000 nmol/l. Standard bicarbonate is named with a "standard" challenge, which may not match LOINC phrasing exactly. The `!` prefix on the PSA ratio code is noise. Rows with no unit or values were named from the analyte alone.

