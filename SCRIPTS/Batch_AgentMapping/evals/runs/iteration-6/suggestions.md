# Suggestions of the models, iteration-6

The reflections each run wrote per group in steps 2 and 3. A point that comes back in many groups weighs more.

## group-size-01

### 2_GuessLoincName

#### Group 1

This single-row group (`sjögreninsyndroma,b(la)vasta-aineet,seerumista`) is a free-text Finnish test name without a standard prefix-abbreviation code, `LongName`, units, values, or `test_outcome` flags (`evidence_level` is `name`, with 97% unit share empty and 100% missing numeric values). While the analyte (Sjögren's syndrome B / La antibody) and specimen (serum, from `seerumista`) are unambiguous, the scale/property cannot be determined—SS-B/La antibodies in Finnish laboratories may be reported quantitatively in `U/ml` (`[Units/volume]`), as a `[Titer]`, or qualitatively as `[Presence]`, and the lack of numeric values here could reflect either a qualitative report or missing value extraction. Including sample text results or qualitative result strings (e.g. `pos`/`neg`, `<7`, titer strings) when `value_missing_p` is 100 would resolve the property and scale ambiguity in the next step.

#### Group 2

Both rows share the non-standard, spelled-out local code `s-sjögreninsyndroma,b(la)-vasta-aineet` (without a national `LongName` or `analyte_meaning` match, and with `ss-b`/`la` written in full Finnish), which maps to SS-B (La) autoantibodies in serum. The main ambiguity is in row 3 (`evidence_level=name`, `n=644`, `value_missing_p=100`): autoantibodies can be reported either quantitatively (`[Units/volume]`) or qualitatively (`[Presence]`), and without text values (e.g., `pos`/`neg`) or a `-O` suffix, it is impossible to tell whether the 97% of records lacking a unit and numeric value were qualitative text results or unextracted quantitative results. Including qualitative text value counts or example non-numeric strings (when `value_missing_p` is high) would resolve this ambiguity.

#### Group 3

The single row `s-sjögreninsyndroma,a(ro60)-vasta-aineet` clearly specifies serum (`s-`) and anti-SS-A/Ro60 antibodies (`vasta-aineet`). However, `evidence_level` is `name` with `value_missing_p` at 100 and no unit, while `test_outcome` contains only `N` and `A` flags (`N[531];A[49]`). Because missing values and `N`/`A` flags do not distinguish a quantitative `[Units/volume]` assay from a qualitative `[Presence]` assay in the absence of a `-O` suffix or unit, the property brackets were omitted so semantic search can retrieve both quantitative and qualitative Ro60 antibody candidates in serum.

#### Group 4

Both rows share the Finnish free-text code `s-sjögreninsyndroma,a(ro)-vasta-aineet` (Sjögren's syndrome A / Ro antibodies in serum), which lacks a standard Kuntaliitto abbreviation or `-O` qualitative suffix. Row 5 has `u/ml` (only 5% `unit_share`, 0% missing values) supporting `[Units/volume]`, whereas row 6 holds 95% of records with no unit and 100% missing numeric values alongside `N[66];A[24]` flags. In practice, autoantibody tests without numeric values in Kanta are often reported qualitatively (e.g., negative/positive) even when the local code omits `-O`, so leaving the property bracket off on row 6 avoids assuming `[Units/volume]` or `[Presence]` prematurely and lets candidate selection pick between the quantitative and qualitative LOINC terms.

#### Group 5

Row 7 is a locally named Finnish test (`s-sjögreninsyndroma,a(ro52)-vasta-aineet`) rather than a standard national mnemonic, lacking `LongName`, `analyte_meaning`, `UNIT`, and numeric values (`value_missing_p` 100%). Without a unit, value distribution, or `-O` qualitative suffix, it is ambiguous whether the laboratory reports quantitative units (`[Units/volume]`) or qualitative presence (`[Presence]`, e.g., via immunoblot), especially given `N`/`A` outcome flags without `L`/`H`. Leaving the property brackets off lets candidate retrieval pull both quantitative and qualitative `Sjogrens syndrome-A 52kD Ab` serum concepts; capturing the raw text values or assay method (e.g., ELISA vs. line blot) would resolve this ambiguity.

#### Group 6

Both rows represent the same Finnish code s-ranao3e (recombinant cashew nut allergen rAna o 3, f443, IgE antibodies in serum). Row 8 explicitly has unit u/ml and quantitative deciles up to 9.48, supporting [Units/volume] in Serum. Row 9 lacks a unit and has 48% missing values with 90th percentile at 0.01, which likely reflects negative/low quantitative results reported without an explicit unit string (as value_missing_p <= 80% and numeric values are present, it remains quantitative [Units/volume] rather than [Presence]). A minor ambiguity for LOINC search is whether LOINC spells the component as 'Cashew nut recombinant (rAna o 3) IgE Ab', 'Cashew nut rAna o 3 IgE Ab', or uses the Latin species name 'Anacardium occidentale', and whether the system is 'Serum' vs 'Serum or Plasma'.

#### Group 7

Both rows share the Finnish code `s-ihotab` (`S -Ihon epiteelin tyvikalvon vasta-aineet`), which translates to skin epithelial basement membrane antibodies (commonly tested by indirect immunofluorescence). Row 10 explicitly has `UNIT = titre` and titer-like deciles (`10` to `1280`), clearly supporting `Skin basement membrane Ab [Titer] in Serum`. Row 11 is labeled `evidence_level = name` with no `UNIT` and `value_missing_p = 99.02`, yet it still carries a `reference_ranges` upper bound of `10` (`AF[0,10] AM[0,10]`) and `H[26]` flags alongside `A[36]`, suggesting many results were likely entered as non-numeric strings such as `<10` or `neg`. Because the row itself has no unit and lacks numeric deciles, leaving the property bracket off (`Skin basement membrane Ab in Serum`) avoids guessing between `[Titer]` and `[Presence]` while still targeting the exact LOINC concept family. Including examples of text/categorical values (e.g., top frequent strings when `value_missing_p` is high) would make it much easier to tell whether row 11 is qualitative presence or censored titer strings.

#### Group 8

Both rows represent the same allergen-specific IgE test (f44, strawberry) in serum. Row 12 has u/ml with values and an upper reference limit of 0.35 (typical kU/l or U/ml threshold for allergen-specific IgE), directly supporting [Units/volume] in Serum. Row 13 has evidence_level=name with 100% missing values, which could reflect either unrecorded numeric results or qualitative reporting in some source systems, though the LongName lacks the -O suffix so [Units/volume] is the plainest standard property; candidate selection should still verify against any [Presence] or RAST class terms if present.

#### Group 9

Both rows represent the same national code (`S -Paprika (f218), IgE-vasta-aineet`), where the main ambiguity is LOINC allergen naming: Phadia allergen f218 is known both as paprika and as sweet/bell pepper (`Capsicum annuum`), so semantic search may need to match synonyms if LOINC uses `Sweet pepper` or `Capsicum annuum` rather than `Paprika`. In row 14, the values are very low (up to 0.15 U/ml, well below the standard 0.35 kU/l allergy cutoff), confirming `u/ml` is a quantitative allergen IgE concentration (`[Units/volume]`, numerically equivalent to kU/l). Row 15 has `evidence_level` `name` with 100% missing numeric values and `N[8]` flags, likely reflecting missing quantitative records or text/threshold reporting in that source system; since the code has no `-O` suffix and allergen IgE is ordinarily quantitative in `[Units/volume]`, using `[Units/volume]` aims at the standard term while still allowing `[Presence]` or RAST class concepts to be evaluated in the candidate selection step.

#### Group 10

Both rows represent `s-hevohie` (horse dander e3 IgE antibodies in serum). Row 17 has no unit and `value_missing_p` of 95.41%, which could mislead a naive heuristic into treating it as qualitative; however, the code and `LongName` indicate a standard quantitative specific IgE assay, and the observed numeric deciles (`0` to `9.53`), `[0,0.35]` reference ranges, and `H` abnormality flags confirm `[Units/volume]`. A common data-extraction issue here is that allergen IgE results below a reporting threshold (e.g. `<0.35`) or without unit strings often lose their numeric values or units in Kanta extracts.

#### Group 11

This single-row group (`s-leppäe`) is unambiguous thanks to the official `LongName` explicitly providing the Phadia/ImmunoCAP allergen code `(t2)` alongside the `0.35` reference threshold and `u/ml` unit, which cleanly identify quantitative specific IgE (`[Units/volume]`) in Serum. The main translation gotcha is that LOINC Long Common Names typically use the Latin species name (`Alnus incana`) without the word pollen rather than the English common name (`Alder pollen`). Note also that `unit_share` is 54%, indicating the same code likely appears elsewhere with another unit representation (such as `kU/l`), though here `u/ml` and the `0.35` cutoff are fully consistent.

#### Group 12

Both rows represent `s-psolab` (`S -Parietaalisolu, vasta-aineet`, parietal cell antibodies) with low `unit_share` (10% and 8%), meaning the majority unit for this code is not present in this group. Row 19 (`titre`, reference range `AF[,20]`) maps naturally to `[Titer]`, while row 20 (`u/ml`) maps to `[Units/volume]`. An ambiguity is that neither `TEST_NAME` nor `LongName` states the immunoglobulin class (e.g., IgG vs total Ab) or the method (e.g., `by Immunofluorescence` for titers vs `by Immunoassay` for U/mL), so plain methodless LOINC names were used to retrieve the broader concept family. Also note that `evidence_level` is `name+unit` even though `value_missing_p` is 1.72% and 0%, meaning numeric values existed in the source extract but `value_deciles` were omitted; including those deciles and the remaining unit rows for `s-psolab` would help disambiguate the assay types.

#### Group 13

In this group, `li-borrabm` and `s-borrabm` specify `Borrelia` only at the genus level, whereas standard LOINC serology terms usually name `Borrelia burgdorferi` (occasionally `Borrelia sp`), creating minor ambiguity at the species level. Rows 22 and 24 lack units and have very high `value_missing_p` (99.81% and 97.95%), yet neither code carries a `-O` qualitative suffix and both have numeric reference ranges (`[,3]` for CSF in row 22; `[0,14.81]` and `H` flags in row 24), suggesting quantitative/unit-based assays whose numeric values are frequently suppressed or reported as text/flags. For row 22 specifically, the `[,3]` cutoff without a unit leaves slight ambiguity between `[Units/volume]`, an index/ratio, or a threshold `[Presence]` concept, so knowing the underlying CSF index vs. unit convention would help distinguish those candidates.

#### Group 14

Row 25 (`s-legiabm`, LongName `S -Legionella, IgM-vasta-aineet`) has `evidence_level` `name` with no unit, reference ranges, or numeric deciles, and 96.11% missing numeric values. Because the code lacks `-O` or an explicit method, it is ambiguous whether laboratories report this as qualitative `[Presence]`, a `[Titer]`, or EIA `[Units/volume]`, and whether it targets `Legionella sp` broadly or `Legionella pneumophila`. Including the qualitative text values (e.g. negative/positive vs. titer dilutions) or assay method in the extract would resolve both the property and method ambiguity.

#### Group 15

All three rows belong to the same Finnish code `s-ttgaba` (`S -Kudostransglutaminaasi, IgA-vasta-aineet`). Row 26 uses the assay-specific unit `eliau/ml` (Phadia EliA fluoroenzyme immunoassay), while row 27 uses `u/ml`, and both share the same cutoff reference range of `<7` (and `0-7`), indicating they represent the same quantitative `[Units/volume]` concept rather than distinct methods that need separate LOINC method qualifiers. Row 28 is labeled `evidence_level` = `name` with `value_missing_p` = 100 and no unit, even though it still carries the quantitative `reference_ranges` (`[0,7]`) and `H` abnormality flags; surfacing reference ranges in `evidence_level` or flagging when quantitative ranges exist alongside missing values would prevent misinterpreting such rows as qualitative.

#### Group 16

Both rows belong to `s-munavae` (`S -Munanvalkuainen (f1), IgE-vasta-aineet`), where the `[0,0.35]` reference range and deciles indicate a standard quantitative allergen-specific IgE assay in `[Units/volume]` (`U/ml` or `kU/L`). The main potential pitfall in this group is row 30 having `value_missing_p` of 96.34% and a missing `UNIT`, which could tempt a naive mapping to `[Presence]`, whereas the absence of a qualitative suffix (`-O`) combined with the `[0,0.35]` reference range and quantitative deciles confirms it is quantitative (likely missing numeric values because results were stored as censored strings like `<0.35` or RAST classes). Providing sample non-numeric result strings or frequency of `<` censored values alongside `value_missing_p` would make such high-missingness rows much easier to verify.

#### Group 17

Both rows share the exact code `p-c1qabg` (`P-Komplementti C1q, IgG-vasta-aineet`), but row 32 lacks a unit and has `95.65%` missing numeric values with only `N[40]` outcomes, whereas row 31 has `u/ml` and only `3.03%` missing values. Without `-O` in the code, row 32 cannot be assumed qualitative from missing values alone, though in Kanta data unitless high-missingness rows on autoantibody codes often reflect censored text results (e.g., below-cutoff strings) or labs reporting qualitative text under a quantitative code; exposing sample non-numeric result strings would resolve this ambiguity. Additionally, while the Finnish prefix is `P-` (`Plasma`), LOINC autoantibody terms are frequently indexed under `Serum` or `Serum or Plasma`, so `Serum or Plasma` is used here to keep the search aligned with standard LOINC serology naming.

#### Group 18

In this group, `s-chpnabg` shows a clear split by unit and methodology: `titre` (row 35) has classic two-fold dilution deciles (32 to 256) mapping to `[Titer]`, whereas `au/ml` (row 34) and `u/ml` (row 36) both represent `[Units/volume]` enzyme immunoassay measurements. Notably, row 36's deciles show a mix of continuous EIA values (6.4, 9.7, 12.9, 160.9) and powers of two (32, 48, 64) alongside an EIA-like reference range (<16), suggesting that some laboratories may have mislabeled titer results under `u/ml`. For row 33 (`li-chpnabg`), `value_missing_p` is 100% with no unit, so the property brackets were omitted; knowing whether CSF *Chlamydia pneumoniae* IgG in Finnish practice is reported as a titer, units, or CSF/serum antibody index would disambiguate it. Finally, LOINC uses the taxonomic spelling *Chlamydophila pneumoniae* rather than *Chlamydia pneumoniae* as written in the Finnish `LongName`.

#### Group 19

Single-row group with clear metadata: LongName ('S -Ampisilliini (c5), IgE-vasta-aineet'), unit ('u/ml'), and low quantitative values (0.02-0.09) all align with allergen-specific IgE measurement. The main ambiguity in LOINC is whether the allergen code c5 maps to 'Ampicillin' or 'Ampicilloyl' as the component name, and whether 'in Serum' or 'in Serum or Plasma' is preferred.

#### Group 20

Both p-kardabm and s-kardabm lack units and have very high value_missing_p (90.58% and 96.53%), with unit_share values (41% and 82%) indicating that other unit variants of these same codes exist outside this group. Despite the high missingness of numeric values, the numeric reference ranges (0 to ~11 and 0 to ~29, consistent with MPL-U/mL) and the deciles in row 38 show these are quantitative antibody measurements rather than qualitative tests. A notable gotcha is that Finnish coding distinguishes plasma (P-) and serum (S-) specimens, whereas LOINC frequently defines autoantibody terms primarily in Serum (or Serum or Plasma) and sometimes distinguishes Immunoassay methods or specific MPL unit variants. Including sample non-numeric result strings (such as censored '<10' vs 'neg' text) when value_missing_p is high would help confirm whether missing numeric values reflect censoring or qualitative reporting.

#### Group 21

Row 40 (`li-hsv2abg`) has `evidence_level` = `name` with 100% missing values (`value_missing_p` = 100), no unit, and no `-O` qualitative suffix, though the Finnish `LongName` clearly identifies the analyte and specimen (HSV-2 IgG antibodies in cerebrospinal fluid). The main ambiguity is scale and property: HSV-2 IgG in CSF could be reported qualitatively (`[Presence]`), as enzyme immunoassay units (`[Units/volume]`), or as a `[Titer]`, and `N[12]` in `test_outcome` alone does not distinguish these. Having units or sample values (or information on whether an index/EIU vs. qualitative result is used locally) would disambiguate the property, so brackets were omitted to keep the search open across all properties.

#### Group 22

Both `li-hsvab` and `s-hsvab` have `evidence_level` = `name` with 100% missing numeric values, no unit, and no `-O` qualitative suffix. In LOINC, `Herpes simplex virus Ab` exists with multiple properties (`[Presence]`, `[Titer]`, `[Units/volume]`, and `[Interpretation]`), and the code name alone does not distinguish between them or indicate whether the local laboratory reports an overall interpretation, a titer, or EIA units—or whether `S-HSVAb` / `Li-HSVAb` was ordered as a bundle (e.g., IgG/IgM or HSV-1/HSV-2). Leaving the property brackets out keeps the query focused on the component and specimen so the downstream selection step can choose among the real candidate properties; text/categorical result strings (e.g., positive/negative vs. titer strings) would disambiguate this immediately.

#### Group 23

Row 43 (`s-infbab`, `S -Influenssa B -virus, vasta-aineet`) has `evidence_level` `name` with 100% missing values and no unit, even though `unit_share` is 16%, meaning other rows for this code likely carry units or numeric/titer values not visible in this single-row group. Without a unit, values, or `-O` qualitative suffix, it is ambiguous whether this represents a titer (e.g. complement fixation), quantitative EIA units, or a qualitative screen, or even a panel if IgG/IgM are reported separately; omitting the property brackets (`Influenza virus B Ab in Serum`) avoids biasing the search toward the wrong scale.

#### Group 24

Row 44 (`s-dengab`, `S -Denguevirus, vasta-aineet`) has `evidence_level` = `name` with 100% missing values, no unit, and no `-O` qualitative suffix, so the property (`[Presence]`, `[Titer]`, or `[Units/volume]`) cannot be determined from the record and the brackets were omitted. In Finnish national coding, generic `-Ab` viral serology codes without an immunoglobulin class (`IgG`/`IgM`) can also map either to total `Dengue virus Ab` or to an unexpanded IgG/IgM panel in downstream selection; including text-result counts or non-numeric result strings (e.g. positive/negative vs. titer dilutions vs. separate IgG/IgM text) would resolve both the scale/property and panel ambiguity.

#### Group 25

Row 45 (s-hivab) has no unit and no reference range, but 71.43% of records carry low decimal numeric values (deciles 0.067 to 0.091) with N[9] flags. These magnitudes strongly suggest an automated immunoassay signal-to-cutoff (S/CO) index or arbitrary unit rather than a purely qualitative result, though without a unit it is ambiguous between an arbitrary unit concentration ([Units/volume]), a cutoff ratio ([Ratio]), and a thresholded qualitative assay ([Presence]). Furthermore, the Finnish code s-hivab does not explicitly specify whether it covers HIV-1 alone or HIV-1+2 combined (standard for modern screening) or whether antigen is excluded (unlike the newer s-hivagab). Including the assay cutoff value or raw non-numeric result strings (e.g. neg/pos alongside the index) would resolve whether laboratories treat the numeric index as the primary reported quantity or an internal instrument value.

#### Group 26

In group 26, row 46 (`li-toxoabg`) has no unit or numeric values (`evidence_level` = `name`), making it ambiguous whether CSF Toxoplasma IgG is reported as `[Units/volume]`, `[Presence]`, `[Titer]`, or an intrathecal antibody index, so leaving the property brackets off keeps the search open across CSF Toxoplasma IgG concepts. Row 48 (`s-toxoabg`, no unit) illustrates a common data-extraction ambiguity: `value_missing_p` is 98.71% and `test_outcome` shows only `N` and `A` flags, yet the code has no `-O` qualitative suffix and the few numeric values (`[3.1..69]`, `AF[0,1.6]`) match quantitative IU/mL assay cutoffs. Knowing whether the 98.71% non-numeric results in row 48 are censored strings like `<1.6` or text results like `Negatiivinen` would help distinguish between a quantitative test with censored/unparsed values and a qualitative reporting practice.

#### Group 27

Row 49 (`s-toxoab`, `S -Toxoplasma, vasta-aineet`) has `evidence_level = name` with `100%` missing numeric values, no unit, and no reference ranges, leaving the property ambiguous between `[Presence]`, `[Titer]`, and `[Units/volume]`. In addition, Finnish codes for unspecified antibodies (`-Ab` without `G` or `M` or `-O`) can represent either a qualitative total-antibody screen or a combined IgG/IgM panel in practice. Having example text results (e.g., `Neg`/`Pos` vs. interpretive comments) or knowing whether sub-results are reported under separate codes would resolve both the property and whether a panel concept is needed.

#### Group 28

Both rows represent `s-tuma,vasta-aineet` (Finnish for serum nuclear antibodies, corresponding to national code `S-TumaAb`). A key data issue in row 51 is `value_missing_p = 100` despite `reference_ranges` showing `AF[0,340.29] AM[0,328.89]` (consistent with a 1:320 titer cutoff). This strongly suggests that results in row 51 were recorded as unparsed titer strings (e.g., `1:160`, `1:320`) or text (`neg`, `pos`) rather than bare numbers, causing the extract to lose the unit and values. Extracting numeric denominators from `1:N` strings during preprocessing would resolve this ambiguity. Also, while ANA titers in Finland are typically performed by indirect immunofluorescence, `by Immunofluorescence` was omitted per instructions since the code text does not explicitly state a method.

#### Group 29

Group 29 contains a single row (s-chlaab, LongName 'S -Chlamydia, vasta-aineet') with evidence_level 'name' and 100% missing numeric values. The code clearly identifies genus-level Chlamydia antibodies in serum, but without units, values, or a qualitative suffix (-O) it is ambiguous whether the local assay reports a titer (e.g., complement fixation), arbitrary/EIA units, or presence/absence, and whether it targets genus Chlamydia sp or a specific species like Chlamydia pneumoniae or Chlamydia trachomatis. Having sample text results or assay method metadata would disambiguate the property and target organism.

#### Group 30

Row 53 (`s-schiab`, `S -Schistosoma, vasta-aineet`) has only `name` evidence (`value_missing_p` is 100% and both `UNIT` and `test_outcome` are empty). Without numeric values, units, or a `-O` qualitative suffix, it is ambiguous whether the local assay reports Schistosoma antibodies as an enzyme immunoassay unit concentration, a titer, or a qualitative presence/interpretation, and whether it targets genus-level `Schistosoma sp` or a specific species. Leaving out the property brackets (`Schistosoma sp Ab in Serum`) avoids guessing a property unsupported by the evidence while keeping the search focused on the right analyte and specimen.

#### Group 31

Row 54 (sentromeeri(cnpb),vasta-aineet) has evidence_level 'name' with 100% missing numeric values, no unit, no reference ranges, and only N[17] in test_outcome. The code specifies centromere protein B (CENP-B, written as 'cnpb') antibodies without an explicit specimen prefix, so Serum was inferred as the standard specimen for autoantibodies, and [Units/volume] was chosen as the ordinary quantitative property though a qualitative [Presence] assay cannot be ruled out without units or numeric values.

#### Group 32

Both rows represent Treponema pallidum antibody testing (`treponemapallidum,vasta-aineet`), differing only in whether the `s-` serum prefix is present. Because `evidence_level` is `name` with 100% missing numeric values (`value_missing_p=100`) and no unit, neither row provides direct evidence to distinguish qualitative `[Presence]` from a numeric index (`[Units/volume]`) or `[Titer]`, though `[Presence]` is the most common routine screening form. Additionally, row 56 lacks a specimen prefix altogether, so no specimen could be assigned without borrowing from row 55. Including the original national test code or sample-type metadata from the source system would disambiguate the specimen for unprefixed descriptive names and clarify whether these assays are reported qualitatively or as index values.

#### Group 33

All four rows represent locally formatted Finnish names for thyroglobulin antibodies (`tyreoglobuliini,vasta-aineet`), lacking national `LongName` or `analyte_meaning` entries because of the comma-separated descriptive spelling rather than the standard code (`S-TyglAb`). Rows 57 and 58 split between `iu/ml` and `u/ml` (both mapping to `[Units/volume]`, though in LOINC IU/mL and U/mL can sometimes distinguish standardized vs arbitrary assays or different method terms). Row 59 has `value_missing_p` at 100 and no unit, but its numeric reference ranges (`AF[0,28.17]`, `AM[0,22.25]`) confirm it is quantitative rather than qualitative. Row 60 lacks both a unit and a specimen prefix, requiring assumption of the standard `Serum or Plasma` specimen and `[Units/volume]` property to aim the search.

#### Group 34

Group 34 contains a single code, 0mgluk-r1, with no LongName or decoded prefix/suffix metadata. The analyte (gluk = glucose), challenge indicator (-r1 = tolerance/provocation test), and 0-minute time point (0m = baseline) are clear, and the mmol/l unit and deciles (5.4 to 7.0) match baseline glucose. The main ambiguity is the missing specimen prefix (serum/plasma vs blood) and whether the source system models the 0-minute OGTT sample as baseline or fasting glucose in LOINC.

#### Group 35

This single-row group (`120mgluk`) is an abbreviated local code with no Finnish national code match, prefix, or suffix decoded, and no reference ranges. The `120m` prefix clearly denotes a 120-minute (2-hour) time point in an oral glucose tolerance test (`gluk` = glucose), which is confirmed by the `mmol/l` unit and the observed deciles (4.8 to 8.8 mmol/l). The main ambiguity is the specimen: without a `P-`, `S-`, or `B-` prefix, `120mgluk` could theoretically be venous plasma/serum or capillary/whole blood, so `Serum or Plasma` was chosen as the standard routine chemistry system, though having sample-type metadata or sibling 0m/60m rows in the same group would confirm whether it came from a venous plasma or point-of-care blood OGTT.

#### Group 36

The local code `2hgluk` has no specimen prefix and no `LongName` or `analyte_meaning`, so the specimen (`Serum or Plasma` vs `Blood`) is inferred from standard OGTT practice and LOINC convention rather than explicitly stated; also, the oral glucose dose amount (commonly 75 g in OGTT) is unspecified in the code, though LOINC includes both generic `--2 hours post dose glucose` and dose-specific concepts (e.g., `--2 hours post 75 g glucose PO`).

#### Group 37

In row 64 (`p-gluk-vt/0m`), `p-` indicates plasma (`Serum or Plasma` in LOINC), `gluk` indicates glucose, `mmol/l` fixes the property to `[Moles/volume]`, and `/0m` indicates a 0-minute baseline time point (`--baseline`). The `-vt` infix is ambiguous without a LongName or national code match (it could be a local abbreviation such as `vieritesti` for point-of-care or a specific tolerance/provocation protocol), and `value_deciles` and `reference_ranges` are absent despite `value_missing_p` being 0.

#### Group 38

Row 65 (`glukras-0`) is a locally abbreviated Finnish code for the baseline (0-minute) sample of a glucose tolerance test (glukoosirasitus), lacking a specimen prefix and official lookup metadata (`LongName`, `analyte_meaning`). The unit `mmol/l` and deciles (4.6 to 6.3) confirm a substance concentration in the normal fasting blood/plasma range, though without a prefix the exact specimen (plasma vs. serum vs. capillary/venous whole blood) remains slightly ambiguous and defaults to `Serum or Plasma`.

#### Group 39

All five rows represent the 0-minute baseline glucose measurement of an oral glucose tolerance test (OGTT), with consistent mmol/l magnitudes (deciles around 4.6-7.2) and adult reference ranges of 4-6 mmol/l even when UNIT is missing (rows 67 and 70). Two minor ambiguities exist in this group: first, fp-gluk0 combines both a fasting prefix (fP) and the 0-minute challenge time point (0), making it ambiguous in LOINC between a general fasting glucose concept and a challenge baseline (--baseline) concept, and knowing whether these records belong to an OGTT order (Pt-Gluk-R) would resolve that cleanly. Second, gluk0 (row 68) lacks a specimen prefix; Serum or Plasma was assumed based on Finnish OGTT practice and the decile range, though whole blood capillary sampling cannot be ruled out from the code string alone.

#### Group 40

Both rows use `p-gluk60`, where the challenge time `60` is concatenated directly onto the analyte mnemonic `gluk` without a delimiter, which likely caused the empty `LongName` and `analyte_meaning` lookups; stripping trailing numeric challenge times before dictionary matching would improve recall. Clinically, `p-gluk60` indicates a 1-hour post-load glucose (typically from a 75 g oral glucose tolerance test in Finland, though 50 g or 100 g gestational challenges also exist), and because the dose is not stated in the code, the plain `--1 hour post dose glucose` challenge qualifier is the safest target before choosing among dose-specific LOINC concepts. Row 72 has `evidence_level` = `name` with no unit or deciles (despite `value_missing_p` of only 13.95%), so omitting the property brackets avoids borrowing row 71's `mmol/l` unit while still retrieving the 1-hour post-dose plasma glucose family.

#### Group 41

Group 41 contains a single row, `p-gluk120`, which is unambiguous from the Finnish abbreviation (`gluk` + `120` minutes), the `mmol/l` unit, and the decile range (`4.8` to `10` mmol/l) corresponding to a 2-hour oral glucose tolerance test. The main minor ambiguity is whether the local code corresponds to the generic `--2 hours post dose glucose` LOINC challenge modifier or a dose-specific variant such as `--2 hours post 75 g glucose PO`, since the dose is not stated in `TEST_NAME` and `LongName` is missing.

#### Group 42

Row 74 (`fp-glukgr0`) uses a non-standard local code combining fasting plasma (`fp`), glucose (`gluk`), likely glucose tolerance test (`gr` for glukoosirasitus or possibly pregnancy-related `gr`), and timepoint `0`. The main ambiguity is whether this maps to a standard fasting glucose (`--fasting`) or an explicit challenge baseline (`--baseline` or `--pre dose glucose`). In addition, `LongName` and `analyte_meaning` are empty, and `value_deciles` and `reference_ranges` are missing despite `value_missing_p` being 0.

#### Group 43

The code p-gluk,tk clearly identifies plasma glucose in mmol/l (supporting [Moles/volume] and matching the deciles 5.6 to 14.5 mmol/l), with the trailing ,tk likely representing a local facility or workflow qualifier such as terveyskeskus (health center) rather than a distinct analytical method or specimen. The main ambiguity is whether ,tk denotes a point-of-care capillary/glucometer measurement or a fasting state (suggested by the 6.1 mmol/l upper reference limit), so resolving legacy comma-delimited suffixes from source EHRs like Effica or Pegasos would help disambiguate local variants.

#### Group 44

In group 44, row 76 (`p-gluk:`) has a trailing colon punctuation artifact that prevented exact matching to the national code table (`P-Gluk`), leaving `LongName` and `analyte_meaning` empty. Stripping trailing punctuation during preprocessing would allow automatic lookup of the official Finnish name. The unit (`mmol/l`) and value deciles (5.4 to 11.8) clearly indicate routine plasma glucose concentration, and the absence of a fasting prefix (`fP-`) supports mapping to the plain `Glucose [Moles/volume] in Serum or Plasma` concept.

#### Group 45

Row 77 (`cb-glukr`) clearly indicates capillary blood (`cB`) glucose (`Gluk`) in `mmol/l` (`[Moles/volume]`), with observed deciles (4.4 to 6.7 mmol/l) consistent with normal capillary blood glucose. The main ambiguity is the trailing `r`, which is not matched in `LongName`, `analyte_meaning`, or `suffix_meaning`—it could denote an analyzer/method (e.g., Reflotron/rapid POCT), a local suffix, or a single time point from a glucose tolerance test (`rasitus`), though the 107 results across 96 subjects and normal fasting/random distribution favor a routine single measurement. Providing the national or local long name for `cb-glukr` would resolve whether a specific method or challenge qualifier belongs in the LOINC name.

#### Group 46

A notable gotcha in this group is the `-p` suffix on `fp-gluk-p` and `p-gluk-p`: the automated suffix decoder maps `-P` to `Upright (standing)` from the national endocrine convention (e.g., renin/aldosterone), whereas on Finnish glucose codes `-P` is commonly a local suffix for *pikatesti*/*pikamääritys* (point-of-care / glucometer calibrated to plasma glucose). Because glucose has no upright-posture test, following `suffix_meaning` blindly would produce a bogus qualifier, while adding `by Glucometer` or `by Test strip` onto `Serum or Plasma` is also risky because LOINC usually places glucometer/test-strip methods on `Blood` or `Capillary blood` rather than `Serum or Plasma`; mapping to plain `Serum or Plasma` (with `--fasting` for `fp-`) avoids both pitfalls, though knowing whether the downstream matcher prefers plasma-calibrated POC codes under `Serum or Plasma` or `Blood`/`Capillary blood` by glucometer would help. Additionally, row 79 has `evidence_level` = `name` and no unit, yet carries `reference_ranges` `AF[4,6.1] AM[4,6.1]`, which independently confirms `mmol/l` (`[Moles/volume]`); surfacing reference ranges as part of the evidence classification or decoding `-P` in context of `gluk` as POCT would improve future batches.

#### Group 47

Row 81 (`p-gluk(2`) is an 8-character truncated legacy code, most likely `P-Gluk(2h)` for the 2-hour plasma glucose in an oral glucose tolerance test (`--2 hours post dose glucose`), with `mmol/l` clearly fixing `[Moles/volume]`. A slight ambiguity remains because truncation hides the closing character (e.g. `2h` vs `2` hours post-meal or a sequential sample number) and `value_deciles` and `reference_ranges` are empty despite `value_missing_p` being 0; including untruncated local names or order-context (such as whether it was paired with a fasting `0h` draw) would confirm the challenge type.

#### Group 48

In this group, `fp-gluk-2` combines the `fp-` (fasting plasma) prefix with the `-2` suffix, which is superficially contradictory since a 2-hour challenge measurement is not fasting. However, the adult reference ranges (`[0,7.8]` and `[3,7.8]` mmol/l for `fp-gluk-2`, and `[4,8.6]` mmol/l for `p-gluk-2`) correspond directly to the 2-hour oral glucose tolerance test (OGTT) cutoffs (7.8 mmol/l standard WHO threshold and 8.6 mmol/l Finnish gestational diabetes threshold), confirming that `-2` denotes 2 hours post-glucose dose and that `fp-` was simply carried over from the fasting baseline code in local naming. Without `LongName` or `analyte_meaning` populated, the reference ranges were essential to distinguish a 2-hour OGTT sample from a generic repeat test or 2-hour postprandial test. For row 83 (`evidence_level: name`), `[Moles/volume]` was chosen based on glucose's ordinary SI reporting property rather than the sibling row's unit.

#### Group 49

The `vt` infix in `b-vthba1c` stands for Finnish *vieritutkimus* (point-of-care test), which is not part of standard national prefixes/suffixes so `analyte_meaning` was empty. For row 85, the unit `mmol/mol` and reference range `[20,42]` unambiguously point to the IFCC-standardized HbA1c term (`by IFCC protocol`), whereas row 86 has `evidence_level` `name` only and therefore gets the plain `Hemoglobin A1c/Hemoglobin.total in Blood` query without assuming `mmol/mol` from the sibling row. Recognizing *vt* (vieritutkimus / POCT) and *pk* (pikatesti) infixes in analyte normalization would help populate `analyte_meaning` for point-of-care variants.

#### Group 50

Both rows share the local code `b-ghba1c/p` with values in the 5.9-9.4 range and reference ranges of 4-6, which unambiguously correspond to DCCT/NGSP percentage HbA1c rather than IFCC mmol/mol (even in row 88 where the unit is missing). The `/p` suffix is ambiguous in Finnish local codes—it commonly stands for *prosentti* (percent, used during the transition from % to mmol/mol), though it can occasionally denote *pikatesti* (point-of-care)—so omitting an unconfirmed method and mapping to the plain LOINC term `Hemoglobin A1c/Hemoglobin.total in Blood` avoids steering the search onto a method-specific concept without clear evidence.

#### Group 51

Row 89 (b-hba1c,tk) has mmol/mol as UNIT (with MEASUREMENT_UNIT empty) and deciles 36-76, which unambiguously identifies IFCC HbA1c in Blood rather than NGSP percentage values. The main ambiguity is the local comma-suffix ',tk' (likely terveyskeskus / health center, possibly point-of-care), which is unresolved in LongName, analyte_meaning, and suffix_meaning and does not clearly indicate a specific LOINC method or capillary specimen. Adding a lookup for common local suffixes like ',tk' would clarify whether a POC method or capillary system is intended.

#### Group 52

In this group, `b-hb-p` is flagged by the suffix decoder as `Upright (standing)`, which comes from the national `-P` (*pystyssä*) posture suffix used for tests like renin or aldosterone. For blood hemoglobin, a posture qualifier is clinically implausible; in local Finnish EHRs, a `-P` suffix on `B-Hb` typically reflects a local convention such as *pikatesti* (point-of-care) or *päivystys* (emergency). Suppressing the spurious posture qualifier avoids aiming the search at nonexistent LOINC terms. Additionally, row 91 shows `value_missing_p` = 2.5 (meaning almost all of the 40 records carry numeric values) yet `value_deciles` is empty and `evidence_level` is `name`, likely due to minimum-count suppression; having those deciles would confirm `g/l` directly rather than relying on Hemoglobin's ordinary `[Mass/volume]` property.

#### Group 53

Both rows represent the local code b-hb-pt, where b is blood, hb is hemoglobin, and the non-standard suffix -pt likely denotes pikatesti (point-of-care/rapid test, e.g., HemoCue). Although row 93 lacks a unit, its deciles (102-161) and adult reference ranges (AF 117-155, AM 134-167) match g/l mass concentration identical to row 92. The main ambiguity is whether the local -pt suffix implies Capillary blood or a specific point-of-care LOINC concept rather than plain Blood, which is best resolved during candidate selection since the national LongName and suffix_meaning are empty here.

#### Group 54

Row 94 (`b-hbpoc`) cleanly parses as Blood (`b-`) Hemoglobin (`hb`) Point-of-Care (`poc`), strongly supported by the `g/l` unit and value deciles (98-147 g/l). The main ambiguity is that `poc` describes the testing setting rather than the analytical method or exact sample site (e.g., venous vs. capillary blood or oximetry vs. photometry), so I used the plainest matching LOINC name (`Hemoglobin [Mass/volume] in Blood`). Including device or sample-site metadata from the source system would clarify whether a method- or capillary-specific term is warranted.

#### Group 55

Group 55 contains only a single row (`p-tnt-poc`) with `evidence_level` = `name` and 100% missing values, no units, no reference ranges, and no `LongName`. From `p-` (Plasma) and `tnt` (cardiac troponin T), the core analyte and specimen are clear, and the absence of `-O` points to a quantitative `[Mass/volume]` measurement rather than a qualitative `[Presence]` strip test. The main ambiguity is the `-poc` suffix (point-of-care): without values, units, or a method suffix in LOINC style, it is unclear whether the local test is a standard quantitative POC assay (e.g., ng/L or ug/L), a high-sensitivity assay, or a mislabeled qualitative rapid test, so the plainest LOINC name was chosen to retrieve the `Troponin T.cardiac` family.

#### Group 56

The single row `alfa-2-glo` (`g/l`, values 5.7-8.8) is a truncated Finnish local name for alpha-2-globulins (`alfa-2-globuliinit`) without a specimen prefix or reference range. The quantitative range (5.7-8.8 g/L) confirms serum/plasma alpha-2 globulin mass concentration rather than a fraction (`%`). The main ambiguity is whether the local assay is specifically tied to `by Electrophoresis` and `Serum` vs `Serum or Plasma`, since the truncated code omits both specimen and method; omitting the unstated method keeps the query broad enough for candidate selection.

#### Group 57

This single-row group (`alfa1-glob`) has strong quantitative evidence (`g/l`, deciles 1.3-3.1, reference range 1-2 g/l) confirming serum/plasma alpha-1 globulin mass concentration, but lacks both a specimen prefix and a LongName/analyte_meaning match. Because serum protein fractions are routinely measured by electrophoresis (often as part of a `S-Prot-Fr` panel), the main ambiguity is whether the local code represents the methodless LOINC concept (`Alpha 1 globulin [Mass/volume] in Serum or Plasma`) or the electrophoresis-specific term (`by Electrophoresis`), and whether `Serum` alone is used instead of `Serum or Plasma`. Having the associated order/panel context or specimen metadata from the source system would resolve the method and specimen ambiguity directly.

#### Group 58

This group contains two related flow-cytometry CD19+ B-cell tests: `b-b-cd19` (absolute count in blood) and `ly-b-cd19` (percentage of lymphocytes). A notable data issue in `b-b-cd19` is that row 98 uses `e9/l` (deciles 0–0.47), while row 99 has no unit and `value_missing_p` of 89.51% but shows reference ranges of `80–616` (indicating cells/uL or 10^6/L, a 1000-fold scale difference that still maps to the same `[#/volume]` LOINC property). Similarly, rows 99 and 101 have high `value_missing_p` (89.51% and 99.3%) and mostly `A` outcome flags without `L`/`H`, which could falsely suggest a qualitative test if one ignored the numeric `reference_ranges` (`[80,616]` and `[5,22]`). Finally, `ly-b-cd19` illustrates a structural mismatch between Finnish coding and LOINC: the Finnish `Ly-` prefix encodes the denominator as a specimen (`Lymphocyte`), whereas LOINC models it in `Blood` as a cell fraction (`CD19 cells/100 cells in Blood`), where distinguishing gated lymphocyte denominators (`/100 cells`) from total leukocyte denominators (`/100 leukocytes`) relies on the reference range (5–22%) rather than the code alone.

#### Group 59

Both rows share the non-standard code `p-b12-bc` with no `LongName` or `analyte_meaning`. While the `-bc` suffix decodes to `Binding capacity` (pointing to `Vitamin B12 binding capacity`), the observed `pmol/l` deciles in row 102 (48 to 119 pmol/l) are substantially lower than typical serum B12 binding capacity (~400-1200 pmol/l) and closely match active B12 / holotranscobalamin (`P-B12-TC2`), suggesting `-bc` might locally abbreviate bound cobalamin rather than binding capacity. Row 103 has `evidence_level` `name` with `value_missing_p` at 83.33% and `A[13]` flags, so without a unit or quantitative values (and without borrowing from row 102), the property brackets were omitted to aim the search broadly at the component and system.

#### Group 60

The main ambiguity in this group is the trailing `mv` in `li-borabmv` and `s-borabmv`, as neither `LongName` nor `analyte_meaning` nor `suffix_meaning` is populated. `bor` and `ab` clearly indicate Borrelia burgdorferi antibodies and `m` points to IgM, while `v` is opaque (potentially a redundant Finnish `vasta-aineet`, a confirmation/method marker, or a specific antigen such as VlsE). Having `LongName` or `analyte_meaning` for `borabmv` would resolve whether this is strictly IgM or a combined/modified assay. Additionally, row 105 (`li-borabmv`) has no unit, 72.97% missing numeric values, and `A[6]` flags without `L`/`H`, creating ambiguity between a quantitative assay missing its unit and a semi-quantitative or qualitative reporting format; omitting the property brackets avoids guessing a quantity from the sibling row.

#### Group 61

Row 107 (`vb-be-vt`) has no `LongName` or `analyte_meaning`, and its `-vt` suffix is unrecognised by the prefix/suffix decoder (likely a local abbreviation for *vieritesti* / point-of-care testing). However, `vb` (venous blood), `be` (base excess), `mmol/l`, and deciles from `-2` to `5` unambiguously identify venous blood base excess. Two minor ambiguities remain: LOINC omits `[Moles/volume]` in most `Base excess` Long Common Names and often includes `by calculation` (which cannot be confirmed from the code alone), and `unit_share` is only 38% with `test_outcome` showing `N[30];A[67]` rather than `L`/`H` flags despite continuous numeric values.

#### Group 62

This single-row group (`p-prbnp-vt`) lacks `LongName`, `analyte_meaning`, `suffix_meaning`, and `value_deciles` / `reference_ranges`. Here `prbnp` clearly points to NT-proBNP (often written `P-ProBNP`), and `ng/l` confirms `[Mass/volume]`. The main ambiguity is the non-standard `-vt` suffix, which in Finnish local codes commonly stands for *vieritutkimus* / *vieritesti* (point-of-care test); expanding local suffixes like `-vt` in `suffix_meaning` or including observed values/reference ranges would clarify whether a specific method or whole-blood specimen is needed.

#### Group 63

This single-row group (`s-hstesvl`) is a local truncated/compressed abbreviation not matched to `LongName` or `analyte_meaning`. Decoding `tes` as testosterone (`Testosteroni`), `hs` as high-sensitivity (`herkkä`/LC-MS/MS), and `vl` as calculated free (`vapaa, laskettu`, analogous to the national code `S-TestoVL`) is strongly corroborated by the `pmol/l` unit, the deciles (`97–469 pmol/l`), and the 36% low-flag rate (`L[31]`), which align with adult male calculated free testosterone levels. The main ambiguity for LOINC mapping is whether the target term carries `by calculation` (or omits method) and whether the `hs` qualifier maps to a specific method or detection-limit qualifier, which is best resolved in the candidate-selection step.

#### Group 64

Both rows carry the Finnish code `s-testo-vl`, where `LongName`, `analyte_meaning`, and `suffix_meaning` are all empty; recognizing `-vl` as the Finnish compound suffix *vapaa, laskettu* (free, calculated) is essential to distinguish calculated free testosterone (`Testosterone.free ... by calculation`) from total or equilibrium-dialysis free testosterone. Row 111 has no unit (`name+values`), but its deciles (69-243) align with molar concentration in pmol/l (`[Moles/volume]`), matching the physiological range of calculated free testosterone rather than total testosterone. Notably, `test_outcome` reports almost exclusively `A` (abnormal) flags (`N[12];A[815]` in row 110 and `A[172]` in row 111) despite many values falling inside the adult male reference range (`190.24-561.9`), illustrating that abnormality flag distributions in this extract can be misleading and should not override numeric evidence. Decoding compound suffixes like `-vl` in `suffix_meaning` would reduce ambiguity when `LongName` is missing.

#### Group 65

In row 112 (`hb(vo.hoitaja)`), `hb` clearly stands for hemoglobin and the parenthetical `vo.hoitaja` (vastaanottohoitaja, clinic nurse) indicates the role performing a point-of-care measurement rather than a distinct specimen or analytical method. The unit `g/l` confirms `[Mass/volume]` in Blood, though having `value_deciles` or `reference_ranges` (even with `n=9`) would help verify that values fall in the expected whole-blood range rather than a plasma/free hemoglobin range.

#### Group 66

This single-row group contains `ab-ph(t)` with missing units and no `LongName` or `analyte_meaning` lookup match, likely because of the parenthesized `(t)` temperature-correction suffix. The numeric deciles (7.31–7.50) and reference range (7.35–7.45) confirm arterial blood pH, and in Finnish blood-gas nomenclature `(T)`/`(t)` denotes temperature-corrected pH (at the patient's actual body temperature rather than standard 37 C). Having parenthetical modifiers preserved or stripped when matching against the national `LongName` table would help surface the Finnish name automatically, and note that `test_outcome` reports only `A[2407]` without `L`/`H` flags despite clear quantitative numeric values.

#### Group 67

Group 67 contains a single row, `s-hevabg`, which lacks `LongName`, `analyte_meaning`, `UNIT`, and numeric deciles (`evidence_level` is `name`, with 99.28% missing numeric values and `N[834];A[33]` outcome flags). Parsing the Finnish mnemonic as `S-` (serum), `HEV` (Hepatitis E virus), and `AbG` (IgG antibodies) clearly identifies the analyte and specimen, while the absent units, near-complete lack of numeric results, and purely `N`/`A` flags point toward a qualitative `[Presence]` assay rather than a quantitative titer or `Units/volume` measurement. Having the national `LongName` or text-result examples (e.g. pos/neg vs numerical titer) would remove the remaining ambiguity between qualitative `[Presence]` and semi-quantitative/quantitative IgG serology.

#### Group 68

Group 68 contains only a single opaque code (`y.pse3aba`) with `evidence_level = name`, 100% missing values, and no unit, reference ranges, `LongName`, or decoded analyte/prefix/suffix hints. Unlike standard Kuntaliitto `<system>-<analyte>` mnemonics, `y.pse3aba` appears to be a local or vendor-specific identifier (possibly using a `y.` local prefix and an internal alphanumeric suffix) from which no analyte, specimen, or test family can be reliably read without external source-system documentation.

#### Group 69

Both rows (`beeta-2` and `s-beeta-2`) represent the Beta-2 globulin fraction from serum protein electrophoresis rather than Beta-2 microglobulin: the Finnish naming without `mik`/`M`, the high `unit_share` (98-100%) for `g/l`, and the observed distribution (2.0-5.5 g/l with `N`/`H` flags around 4 g/l) match capillary electrophoresis Beta-2 globulin reference intervals rather than Beta-2 microglobulin (which runs around 1-3 mg/l). Two minor ambiguities exist: first, `beeta-2` lacks an explicit specimen prefix, though serum or plasma is the only plausible specimen for Beta-2 globulin at these concentrations; second, LOINC includes both `by Electrophoresis` and methodless terms for protein fractions, so including `by Electrophoresis` best targets the specific subfractionation. Having `LongName` or `reference_ranges` populated would have confirmed the electrophoresis panel origin directly.

#### Group 70

In row 118 (`vb-he-tase,vb-ph`), two Finnish codes are concatenated: the venous blood acid-base balance panel (`vB-HE-tase`) and the specific pH component (`vB-pH`). Without the numeric deciles (7.34-7.48) and reference ranges (7.32-7.42), it would be ambiguous whether to map this to an acid-base panel or a single pH measurement; the values confirm it is specifically venous blood pH (which is also why the unit is empty, as pH is unitless). Splitting or flagging comma-concatenated `panel,component` test names earlier in preprocessing would help distinguish panel headers from individual analytes.

#### Group 71

Row 119 (`s-anaabbl`) has no `LongName`, `analyte_meaning`, or `suffix_meaning`, so the guess relies entirely on decomposing `s-` (Serum), `ana` (antinuclear antibodies), `ab` (antibodies), and `bl` (immunoblot), along with `value_missing_p` = 100 and `N[967]` pointing to a qualitative `[Presence]` result. The main ambiguity is whether `s-anaabbl` represents a single qualitative ANA blot result (`Nuclear Ab [Presence] in Serum by Immunoblot`) or an orderable multi-antigen line-blot panel, which cannot be resolved without `LongName` or linked sub-results. Recognizing `bl` as an immunoblot suffix in `suffix_meaning` would make this pattern easier to decode automatically.

#### Group 72

The single row `s-enaabse` lacks `LongName`, `analyte_meaning`, and `suffix_meaning` because `se` (for *seulonta*, screening) is attached without a hyphen or recognised as a standard suffix. Recognizing `ena` (extractable nuclear antigen), `ab` (antibodies), and `se` (screen) with 100% missing numeric values points to `Extractable nuclear Ab [Presence] in Serum`, though some labs report ENA screening assays with an arbitrary index or ratio rather than strictly qualitative presence.

#### Group 73

Group 73 has only a single row (`s-enaab2`) at `evidence_level` = `name` with `value_missing_p` = 100 and no unit, reference range, or `LongName`. `s-` clearly indicates Serum and `enaab` indicates antibodies to extractable nuclear antigens (ENA), while the trailing `2` is ambiguous (likely a local lab code variant, second method, or sub-panel rather than a specific LOINC qualifier). Without a unit, values, or `-O` suffix, the property (e.g., `[Presence]` vs `[Units/volume]` vs a panel) cannot be determined, so leaving the property brackets out keeps the query open to the relevant ENA antibody concepts in Serum. Having the source lab's `LongName` or `test_outcome` / result text would resolve whether `s-enaab2` is a qualitative screen, quantitative assay, or multi-antigen panel.

#### Group 74

Row 122 (`s-enaabl`) has `evidence_level` `name` with no `UNIT`, `LongName`, `analyte_meaning`, `value_deciles`, or `reference_ranges`, leaving both the exact assay scope and quantity ambiguous. The trailing `l` most likely reflects the Finnish extended ENA antibody code `S-ENAAbL` (*ENA-vasta-aineet, laaja*, often an extended panel of specific ENA antibodies), though `bl` (immunoblot) is another reading; meanwhile `value_missing_p` at 67.5% shows that roughly a third of records carry numeric values alongside text/normal (`N[6]`) outcomes. Omitting the property brackets (`Extractable nuclear Ab in Serum`) avoids guessing prematurely between `[Presence]`, `[Units/volume]`, `[Titer]`, or a `panel` concept so the candidate-selection step can inspect the full ENA family.

#### Group 75

This single-row group (`b-sop.koe`) appears to be a truncated local abbreviation for the Finnish blood bank term *sopivuuskoe* (transfusion compatibility test / crossmatch), which explains `value_missing_p = 100` (qualitative/interpretive text results rather than numeric values) and the `Blood` prefix. Because `LongName`, `analyte_meaning`, and qualitative text results (`test_outcome` or result strings) are all absent, mapping relies entirely on recognizing the Finnish abbreviation `sop.koe`; including observed text result values (e.g., *Sopiva*) or national code aliases would remove ambiguity here.

#### Group 76

Both rows carry the unmapped local code `s-stpn1` with empty `LongName` and `analyte_meaning`. The analyte had to be inferred from the Finnish mnemonic (`StPn` for *Streptococcus pneumoniae*, `1` for serotype 1) combined with the `mg/l` unit and value deciles (`0.04` to `6.2`, median around `0.45`, matching the `0.35 mg/l` WHO protective threshold for pneumococcal serotype-specific IgG). Row 125 lacks a unit (`value_missing_p` 69.78%) but its identical numeric distribution confirms `[Mass/volume]`. Ambiguities: the code omits `-Ab` or `G` so total vs. IgG antibody is inferred from clinical practice (serotype-specific assays are IgG), and LOINC splits between `Danish serotype 1` vs. `serotype 1` and `Serum` vs. `Serum or Plasma`. Having `LongName` or `analyte_meaning` populated for local serotype sub-codes of pneumococcal antibody panels would remove the guesswork.

#### Group 77

Both rows represent `s-stpn23f`, a truncated or suffix-less local code for *Streptococcus pneumoniae* serotype 23F antibodies in serum (standard Finnish national code style typically includes `-Ab` or `IgGAb`, e.g., `S-StPn23FAb`). The main ambiguity is whether the assay measures IgG specifically or total antibodies; however, the `mg/l` unit in row 126 and the matching sub-1 to single-digit deciles (~0.04–8.7) in both rows strongly align with serotype-specific IgG concentration (where the clinical protective threshold is ~0.35 mg/l). Missing `LongName` and `analyte_meaning` meant relying on the mnemonic abbreviation and value distribution.

#### Group 78

The code p-tsh/60 uses a non-standard slash-time notation (/60) rather than the national -60 suffix, and lacks LongName, values, and reference ranges. Because TSH stimulation testing uses TRH, /60 was interpreted as 1 hour post dose TRH, though without LongName or paired baseline/20-minute rows (e.g., p-tsh/0, p-tsh/20) it is impossible to rule out another local convention such as a 1:60 dilution. Including linked challenge-series codes or official test names would resolve this ambiguity.

#### Group 79

Group 79 contains only a single sparse row (s-statabg, n=7, 100% missing values, no units or reference ranges). The main ambiguity is the conflict between the decoded prefix s- (Serum) and the analyte string statabg, which reads as an English clinical abbreviation for an urgent arterial blood gas (STAT ABG) order panel. Having any linked child component rows or free-text result values would confirm whether s-statabg is indeed an arterial blood gas panel with an erroneous or dummy s- prefix rather than an unusual serum assay.

#### Group 80

Group 80 contains only a single row (`s-stchabe`) with `evidence_level` `name`, 100% missing values, no unit, and empty `LongName` and `analyte_meaning` fields. The main ambiguity is decoding the compact analyte mnemonic `stch` alongside the `abe` suffix: `AbE` is the standard Finnish suffix for IgE-class antibodies (which `suffix_meaning` failed to recognize because `Ab` and `E` are combined), and `stch` corresponds to *Stachybotrys chartarum* in Finnish mold-antibody panels. Because `value_missing_p` is 100 and no unit is available, the property `[Units/volume]` is inferred from standard specific-IgE reporting rather than observed data, and LOINC may also index this mold under its synonym *Stachybotrys atra*. Expanding `suffix_meaning` rules to recognize immunoglobulin class suffixes like `AbE`, `AbG`, `AbA`, and `AbM` would help disambiguate similar antibody codes.

#### Group 81

Row 131 (`fe-folaatt`) is a 10-character truncation of the Finnish code `fE-Folaat` (fasting erythrocyte folate). Both the `nmol/l` unit and the observed deciles (1045–2545 nmol/l) strongly confirm intracellular/RBC folate rather than serum folate (which sits roughly two orders of magnitude lower). The main ambiguity is whether LOINC models a `--fasting` challenge qualifier on `Red Blood Cells` folate or only the plain `Folate [Moles/volume] in Red Blood Cells`, as red blood cell folate reflects long-term stores and is unaffected by acute fasting; including `--fasting` follows the `f` prefix rule while still keeping the search centered on RBC folate.

#### Group 82

This group is very uniform, covering urate across five specimens (24-hour urine, fasting plasma, plasma, serum, and synovial fluid, plus spot urine). Two notable data quality issues appear: (1) rows 134 (`p-uraat`) and 137 (`s-uraat`) report `mmol/l` as the unit, yet their value deciles (244-503) and reference ranges (155-480) are clearly in `umol/l` (a classic 1000x unit-entry error); fortunately both map to `[Moles/volume]` in LOINC anyway; (2) row 132 (`du-uraat`) has `unit_share` 22% with no unit or values recorded (`value_missing_p` 85.11%), leaving minor ambiguity between `[Moles/time]` (24-hour excretion rate, standard for `dU-` codes) and `[Moles/volume]` (concentration in 24h urine).

#### Group 83

This group contains only `s-mtx` (`S -Metotreksaatti`, methotrexate in serum). Row 145 has `umol/l` and numeric deciles consistent with therapeutic drug monitoring (`0.09` to `6.8` umol/l), mapping cleanly to `Methotrexate [Moles/volume] in Serum or Plasma` without adding an unstated method or challenge time. Row 146 has no unit and 82.46% missing values (`evidence_level` = `name`), so the property bracket was omitted (`Methotrexate in Serum or Plasma`) to avoid borrowing row 145's unit while still targeting the serum/plasma methotrexate family; notably, its high missing-value rate likely reflects unrecorded numeric results or text comments rather than a qualitative screen, as the national code `S -Metotreksaatti` lacks a `-O` suffix.

#### Group 84

Row 147 (s-tiosyan, LongName S -Tiosyanaatti) has a clear analyte (thiocyanate) and unit (umol/l -> [Moles/volume]), making the LOINC target straightforward. Minor data quirk: value_missing_p is 0 with n=36, yet value_deciles and reference_ranges are blank and evidence_level is marked name+unit; additionally, the S- prefix strictly denotes Serum, whereas LOINC typically generalizes routine chemistry terms to Serum or Plasma.

#### Group 85

The sole code in this group, xxbaso, uses a non-standard xx prefix rather than a recognised Finnish specimen prefix like B- or L-, and lacks LongName or analyte_meaning metadata. However, the % unit, adult reference ranges of 0-1%, and integer-valued deciles of 0-1 strongly identify it as peripheral blood basophil percentage of leukocytes. The main ambiguity is method (automated vs manual differential), which cannot be determined from the code and is left unspecified; mapping xx-prefixed local codes to their standard specimen in preprocessing would reduce guesswork.

#### Group 86

Both rows represent the same local test code (`afosmaksa2`) without a specimen prefix, `LongName`, or `analyte_meaning`. Decoding relies on recognizing the Finnish abbreviation `afos` (alkaline phosphatase) and `maksa2` (liver isoenzyme 2, often the fast-liver/biliary fraction), which in Finnish laboratories is typically separated from serum (`S-AFOS-Is`). Row 150 lacks a unit (`name+values`), but its value deciles (`4` to `43`) and reference range (`[0,12]`) match row 149 (`u/l`), supporting `[Enzymatic activity/volume]` rather than a percentage fraction. Ambiguities: LOINC may name the second liver/biliary fraction `.fast liver`, `.biliary`, or `.high molecular weight` rather than `.liver 2`, and may specify `by Electrophoresis` as the method; having the parent panel or sibling isoenzyme codes (e.g., `afosmaksa1`, `afosluusto`) would also confirm the exact isoenzyme nomenclature.

#### Group 87

This single-row group (`ab-artkaas`) has `evidence_level` = `name` with no units, numeric values (`value_missing_p` = 100), reference ranges, or `LongName`. The name decodes cleanly to arterial blood (`aB-`) and arterial gases (`artkaas`, Finnish *arteria* + *kaasut*), which points to a blood gas panel rather than a single gas measurement. Because no sub-analytes are specified in the local code, it is ambiguous whether the panel includes only blood gases/pH (`Gas panel - Arterial blood`) or also electrolytes/lactate/oximetry (`Blood gas and electrolyte panel` etc.), which the candidate-selection step will need to resolve if local sub-component data exists elsewhere.

#### Group 88

For `b-hlabdt` (`B -HLA-B, DNA-tutkimus, tarkennettu`), the `LongName` clearly identifies high-resolution HLA-B DNA typing in blood, though `value_missing_p` is 100 and no units or text values are available to confirm whether the output is reported as specific allele identifiers or as a free-text interpretation. In LOINC, HLA typing terms sometimes use `Blood or Tissue` or omit the system entirely (e.g. `HLA-B [Type] by High resolution`), so candidate retrieval should tolerate variations in the system axis and method phrasing (`High resolution` vs `Molecular genetics method`).

#### Group 89

Both rows use a concatenated local label (`e-rdw,osatutkimus(e-rdw)`), where `osatutkimus` indicates a sub-test reported from a blood count panel, and neither `LongName` nor `analyte_meaning` was populated despite `E-RDW` being a standard code. Row 153 confirms RDW-CV (`%`, values 12-14) corresponding to `[Ratio]`, whereas row 154 has `evidence_level` = `name` with no unit or values, leaving minor ambiguity between RDW-CV (`[Ratio]`) and RDW-SD (`[Entitic volume]`, fL), though `E-RDW` ordinarily refers to RDW-CV. In LOINC, RDW concepts often carry `by Automated count` and sometimes omit `in Red Blood Cells` from the Long Common Name display, so retrieval should tolerate method and system phrasing differences.

#### Group 90

Both rows carry a concatenated local code (`s-psa-suh,s-psa-v/t`) combining two Finnish synonyms for the free-to-total PSA ratio (`S-PSA-Suh` and `S-PSA-V/T`). Because the string joins two codes with a comma, the lookup failed to populate `LongName` and `analyte_meaning`; splitting comma-separated synonyms prior to national code matching would recover the official Finnish name automatically. Row 155 has `%` and an adult male reference range lower bound of 15 (`AM[15,]`), confirming the percentage free/total PSA ratio (`MFr` in LOINC, whose Long Common Name omits brackets). Row 156 has neither unit nor numeric values, so whether it was recorded as `%` or a unitless decimal fraction (`[Ratio]`) is ambiguous, though leaving brackets off still retrieves the right LOINC concept family.

#### Group 91

This two-row group for `u-sakka,leuk` (urine sediment leukocytes) is straightforward: `sakka` means sediment, and `u/field` in row 157 with deciles 0-10 and reference range 0-4 clearly points to counts per high-power field (`[#/area]`). Row 158 has no unit or numeric values (`value_missing_p` = 100), but its own reference range `AF[0,4] AM[0,4]` still confirms a numeric per-field count rather than a concentration (`[#/volume]`) or qualitative test. A minor data quirk is the local unit spelling `u/field` instead of `/HPF`, and the absence of `LongName` / `analyte_meaning` entries for `sakka,leuk` despite its clear Finnish meaning.

#### Group 92

Both rows carry the local Finnish code l-sauvat, where the L- prefix indicates a leukocyte differential fraction and sauvat refers to band neutrophils (sauvasolut). Neither LongName nor analyte_meaning was populated, so resolving sauvat required domain knowledge of Finnish hematology mnemonics. In row 160, although UNIT and values are missing, the reference range AF[1,6] AM[1,6] together with the L- prefix supports the percentage/fraction form rather than an absolute count. No method (such as manual vs. automated count) is specified in the code, so the plain methodless LOINC name is used.

#### Group 93

This single-row group (`-caio7.4`) clearly represents ionized calcium adjusted to pH 7.4 in `mmol/l`, but the leading hyphen indicates a missing or stripped specimen prefix, making it ambiguous between `Serum or Plasma` (where pH 7.4 correction is standard after centrifugation/transport) and `Blood` (blood gas analyzer). Having `value_deciles` or `reference_ranges` would not resolve the specimen ambiguity here, since ionized calcium ranges (~1.15–1.30 mmol/l) are essentially identical across whole blood, serum, and plasma; recovering the original unstripped source prefix or laboratory panel context (e.g., chemistry vs. blood gas) would help disambiguate the system.

#### Group 94

All four rows represent pH 7.4-adjusted ionized calcium in plasma (`p-caion7.4`) or serum (`s-caion7.4`), which LOINC groups under `Serum or Plasma`. Because `7.4` is concatenated directly onto `caion` without a separator, both `LongName` and `analyte_meaning` failed to match the national code table; normalizing embedded numeric qualifiers like `7.4` during analyte lookup would improve coverage. Additionally, `evidence_level` is marked `name` for row 163 despite `value_missing_p` being only 10.2 (no `value_deciles` were populated, likely due to n=49 being just below a display threshold) and for row 165 despite `reference_ranges` (`AF[1.16,1.3]`) clearly establishing the mmol/l scale.

#### Group 95

Both rows represent `p-ca(7.4)`, the Finnish local code for pH-adjusted ionized calcium (standardized to pH 7.4), confirmed by the `[1.15, 1.3]` reference range. A minor ambiguity is whether LOINC places `adjusted to pH 7.4` before `in Serum or Plasma` or as a qualifier within the component (`Calcium.ionized`), and whether the system is strictly `Plasma` or `Serum or Plasma` (standard LOINC chemistry uses `Serum or Plasma`, though blood gas analyzers also measure this in `Blood`). Having `LongName` populated in the national table for parenthesized variants like `p-ca(7.4)` (corresponding to `P-Ca-Ion`) would reduce guesswork on non-standard local formatting.

#### Group 96

In this group, `ca++/7.40` lacks both a Finnish specimen prefix and a national `LongName`/`analyte_meaning` match because `ca++` and `/7.40` do not follow the standard `-Ion` suffix pattern (`Ca-Ion`). Reference ranges (`1.16-1.3 mmol/l`) and the sibling `fs-ca++/7.40` confirm ionized calcium corrected to pH 7.4 in serum/plasma, though blood gas analyzers can also report pH-7.4-adjusted ionized calcium in whole blood (`in Blood`), which cannot be ruled out when the prefix is missing. Additionally, `row_id` 169 has `evidence_level` `name` despite carrying `reference_ranges` (`AF[1.16,1.3] AM[1.16,1.3]`) that already point to `mmol/l`; incorporating non-empty reference ranges into `evidence_level` and normalizing `ca++` / `/7.40` in the analyte lookup dictionary would help.

#### Group 97

The single row `p-amyl.` has a trailing period likely from truncation or local punctuation, which prevented automatic `LongName` and `analyte_meaning` lookup. Normalizing trailing punctuation before dictionary matching would resolve `P-Amyl` directly. Because `value_deciles` and `reference_ranges` are missing despite `value_missing_p` being 0, we cannot distinguish total amylase from pancreatic amylase by magnitude or reference interval, so total amylase in Serum or Plasma is the safest plain choice given the `u/l` unit.

#### Group 98

Both rows carry the local code `p-at3.` with a trailing period, which appears to be a punctuation artifact that prevented matching to the national code `P-AT3` and left `LongName` and `analyte_meaning` empty; normalizing trailing punctuation before lookup would recover the official Finnish name. The main ambiguity is LOINC's property and system naming for coagulation activity tests reported as `%` (85-125%): `%` of normal activity maps to `[Units/volume]` (arbitrary concentration) in LOINC rather than a fraction/ratio, and routine Finnish `P-` codes do not specify `Platelet poor plasma` or chromogenic/clotting method even though many LOINC antithrombin terms include `Platelet poor plasma` and a method.

#### Group 99

This group is straightforward because official Finnish LongNames (B -Elohopea and U -Elohopea) unambiguously identify mercury in blood and urine. For the unitless rows (175 and 177), omitting the property brackets avoids borrowing the sibling rows' nmol/l unit while still retrieving both molar and mass concentration LOINC candidates. A minor data anomaly is that rows 174 and 176 have very low value_missing_p (4.11% and 0.91%) yet lack value_deciles and are labeled name+unit rather than name+unit+values, preventing a sanity check of the numeric magnitudes against nmol/l.

#### Group 100

The code `igehevonen` has no decoded prefix, suffix, or LongName, so mapping relies on parsing the Finnish compound (`ige` + `hevonen` = horse-specific IgE). Routine allergy testing for horse targets horse dander (`Horse dander IgE Ab [Units/volume] in Serum`) rather than less common horse serum proteins, though the local code does not distinguish them explicitly. The specimen (`Serum`) is inferred from standard allergen-specific IgE testing rather than stated in the code. Although `u/ml` holds only 20% `unit_share`, the numeric deciles (0.14 to 6.7) with 72 high flags match specific IgE concentrations (typically reported in kU/l or U/ml, both `[Units/volume]`).

#### Group 101

Row 179 (`bm-tel-qr`) has an internal specimen conflict: the `Bm-` prefix indicates bone marrow (matching `prefix_meaning`), whereas the official Finnish `LongName` states `verestä` (from blood). Because this row has `evidence_level` `name` with 100% missing values and no unit, it is impossible to tell whether the quantitative RT-PCR result is reported as a fusion-to-control transcript ratio, normalized copy number, or mass/volume concentration, so the property brackets were omitted and `Blood or Marrow` was chosen as the LOINC system. Providing the assay units or example non-numeric/numeric formatting from the source laboratory would resolve both the property and the exact specimen.

#### Group 102

This group consists of a single well-known Finnish panel code, `b-tvk` (`B -Täydellinen verenkuva`), which represents a complete blood count with leukocyte differential and has 100% missing numeric values as expected for a panel header. Because the code itself does not specify whether the differential is automated or manual, the main ambiguity for the next step will be choosing between the method-unspecified `CBC W Differential panel - Blood` and `CBC W Auto Differential panel - Blood`.

#### Group 103

Group 103 contains a single high-volume row (`ts-pad-ev`, n=9104) with `evidence_level` = `name`, 100% missing numeric values, `N[524];AA[99]` abnormality flags, and no `LongName` or `analyte_meaning`. In Finnish laboratory coding, `Ts-PAD` denotes a pathological-anatomical diagnosis of a tissue specimen (`kudoksen patologisanatominen tutkimus`), but the local `-ev` suffix is unrecognised by the decoder and ambiguous without source-system metadata (for example, it could denote a special stain such as *erikoisvärjäys* or a site/workflow subcode). Guessing `Microscopic observation [Identifier] in Tissue` targets the tissue histopathology family while avoiding an unsupported method qualifier, though knowing whether `-ev` specifies a special stain or a general surgical pathology report (`Surgical pathology study`) would make the query sharper.

#### Group 104

Both rows share the unexpanded local code s-prlrec with empty LongName and analyte_meaning fields, requiring mnemonic decoding of prl (prolactin) and rec (recovery after PEG precipitation for macroprolactin screening), which is corroborated by the AF[60,] reference threshold and deciles in the 59-86 range. Row 183 (4% share) is missing MEASUREMENT_UNIT/UNIT, but its value deciles clearly reflect the same percentage recovery scale as row 182. The main ambiguity is how LOINC models this ratio (e.g., Prolactin recovery vs. Prolactin.monomeric/Prolactin.total vs. Prolactin.post PEG/Prolactin.total, and Ratio vs. Mass Fraction for percentage recovery); having the Finnish LongName or method/PEG mention in metadata would sharpen the search query.

#### Group 105

The single code `p-gfr-kre` combines a plasma prefix with an estimated GFR abbreviation and `-kre` (creatinine), and the deciles (46 to 109) fit `ml/min/1.73m2`. The main ambiguity is that the code does not specify which creatinine-based equation is used (e.g. CKD-EPI vs MDRD vs Schwartz), and no unit or reference range is recorded for this row. Having the missing unit (likely `ml/min/1.73m2`) or the local calculation formula name would distinguish between generic and equation-specific LOINC terms.

#### Group 106

Both rows share the concatenated Finnish code p-krea+gfr,pt-gfre-md, which combines the panel order (P-Krea+GFR) with the specific reported subtest (Pt-GFRe-MD, estimated GFR by the MDRD formula). Because the string begins with p-, prefix_meaning extracts Plasma even though the reported observation is the Pt- (patient) eGFR component. Row 186 lacks a unit and deciles (value_missing_p 97.14%, likely because MDRD results above the reporting threshold such as >60 or >90 ml/min/1.73m2 were stored as text rather than numbers), but its reference range AF[60,] and N/L outcome flags confirm it is the same quantitative eGFR-MDRD measure rather than a bundle or qualitative test. Having text-value summaries (e.g., top non-numeric strings like >60) for rows with high value_missing_p would make distinguishing censored quantitative results from truly missing or qualitative ones much easier.

#### Group 107

The single row `kalium,kokoveren` translates directly to whole blood potassium (`kokoveri` = whole blood, `kalium` = potassium) in `mmol/l`. Notably, the observed deciles (39.2–49.8 mmol/l, all marked normal `N[310]`) reflect total/lysed whole blood potassium (intracellular erythrocyte plus plasma potassium) rather than plasma-phase potassium measured on a blood gas analyzer (~3.5–5.0 mmol/l). Because LOINC uses `Blood` as the system for whole blood and does not typically distinguish lysed vs. unlysed whole blood in the basic `Potassium [Moles/volume] in Blood` Long Common Name, this phrasing aims directly at the standard term, though downstream selection should check whether any method-specific or intracellular-adjusted term exists.

#### Group 108

In this single-row group (`s-aspvere`), `LongName` and `analyte_meaning` were empty, so the analyte had to be decoded directly from the concatenated Finnish mnemonic (`S-AspVerE`: `S-` = serum, `AspVer` = *Aspergillus versicolor*, `E` = IgE). The `u/ml` unit (equivalent to `kU/l`) and near-zero `value_deciles` (`0` to `0.03`) strongly corroborate allergen-specific IgE testing. A minor ambiguity is whether `s-aspvere` could represent another *Aspergillus* species or antibody class, and `unit_share` of 52% suggests another unit (likely `kU/l`) is used on the remaining records in another group; including allergen suffix decoding (`-E` for IgE) or cross-referencing local allergy panel catalogs would reduce reliance on manual mnemonic parsing.

#### Group 109

Row 189 (`mrsaperin`) lacks any `LongName`, `analyte_meaning`, unit, or numeric values (`evidence_level` is `name`, `value_missing_p` is 100), leaving only the concatenated Finnish local code to interpret. `mrsa` clearly indicates methicillin-resistant *Staphylococcus aureus* screening, and `perin` is most plausibly an abbreviation for perineum (`perineum`), a standard MRSA surveillance swab site alongside nose, throat, and groin. Because the code omits a method suffix such as `-Vi` (culture) or `-Nh` (nucleic acid), the plain `[Presence] in Perineum` query was chosen; knowing the source laboratory's specimen or method metadata would confirm whether it is specifically culture-based or PCR.

#### Group 110

The main ambiguity in this group is the non-standard suffix `intp` in `u-kreintp`, which lacks both `LongName` and `analyte_meaning`. For row 190, the `Urine` prefix combined with `mmol/l`, deciles from 2.4 to 13.5 mmol/l, and the `AF[3,16.86]` reference range strongly point to spot urine creatinine (likely ordered as a specimen integrity or dilution check alongside drug screening, given the high count of low flags `L[138]`), rather than urine creatine or a creatinine ratio. For row 191 (`evidence_level` = `name`), the ordinary SI substance-concentration property for urine creatinine was chosen, though it cannot be verified from the row itself. Populating local LIS descriptions or mapping the `intp` suffix in `analyte_meaning`/`suffix_meaning` would clarify whether a specific method or specimen-validity context is intended.

#### Group 111

This group cleanly covers Urea across multiple specimens, with two main ambiguities. First, row 192 (du-urea) lacks a unit and has a low adult female reference range of [34.24, 55.16], which looks closer to g/24h (or an unconverted/mismatched concentration range) than typical 24-hour urine urea in mmol/24h (250-600); knowing whether dU-Urea is traditionally reported in mmol/d or g/d across these sources would resolve [Moles/time] vs [Mass/time]. Second, rows 202-203 (se-urea, 'Secretion') map to 'Body fluid' in LOINC terminology, though some laboratories may use Se-Urea for drain/peritoneal fluid or wound exudate interchangeably with Pd-Urea. Also note that many 'name'-only rows (e.g., 194, 198) still carry mmol/l-scale reference ranges, which confirms the substance concentration property even without a recorded unit.

#### Group 112

Both rows represent rapid/point-of-care creatinine (`kreapika` = kreatiniini pikatesti) in `umol/l`, corresponding to `[Moles/volume]`. The main ambiguity in row 206 (`kreapika`) is the unspecified specimen: Finnish POC creatinine assays often measure capillary or venous whole blood while calibrating and reporting against plasma reference ranges (`AF[,90]`, `AM[,100]`), so either `in Blood` or `in Serum or Plasma` could be the intended target; `in Serum or Plasma` was chosen as the plainest standard chemistry term matching the reference intervals and sibling prefix `p-` in row 207. Neither row encodes a LOINC-recognized analytical method (`pika` indicates POC/rapid turnaround rather than a LOINC method axis value).

#### Group 113

The code `p-traika` is a local abbreviation for Finnish *trombiiniaika* (thrombin time; national code `P-Trombai`), so `LongName` and `analyte_meaning` were both empty. In row 208, the unit `s` and deciles `19–26` confirm thrombin time rather than prothrombin time (which is typically reported in `%` or INR in Finnish labs). Row 209 lacks a unit and summary deciles despite having numeric values in ~20% of records (`value_missing_p` 80.1); mapping `p-traika` as a local synonym for `P-Trombai` in a preprocessing table would give both rows an official `LongName`.

#### Group 114

This single-row group (`row_id` 210, `p-larvvva`) has `evidence_level` = `name` with 100% missing values and empty `LongName`, `analyte_meaning`, `MEASUREMENT_UNIT`, `reference_ranges`, and `test_outcome`, leaving only the code text and the decoded `Plasma` prefix. The string `larvvva` is highly ambiguous: it was interpreted as `larv` (larva migrans / *Toxocara*) + `vva` (a typoed or compound abbreviation for *vasta-aineet* / *virusvasta-aineet*, antibodies), mapped to `Toxocara sp Ab [Presence] in Serum or Plasma` as a search query, though it could also be a garbled local code (for example, a typoed `p-parvvva` for parvovirus antibodies) or a quantitative titer/unit assay rather than qualitative `[Presence]`. Any source-system `LongName`, unit, reference range, or abnormality flag distribution would be needed to confirm the intended analyte and property.

#### Group 115

Both rows represent the Finnish national code B -Lasko (`b-la`), which is erythrocyte sedimentation rate (ESR) in blood. Row 211 has `mm/h` units and realistic numeric deciles and reference ranges, while row 212 is missing the unit and all numeric values (`value_missing_p` = 100) yet retains matching ESR reference ranges. In LOINC, ESR (`Vel` property in `Bld`) uses the plain Long Common Name `Erythrocyte sedimentation rate` without a bracketed property or `in Blood` suffix, and the Finnish code does not specify Westergren or another method.

#### Group 116

In this group, `l-liuska` (Finnish *liuskatumaiset neutrofiilit*, segmented neutrophils) illustrates two common gotchas in Finnish hematology codes: first, the `L-` prefix (`Leukocyte`) names the cell-population denominator rather than the physical specimen, so in LOINC it becomes `/100 leukocytes in Blood`; second, `LongName` and `analyte_meaning` were empty because the standard national abbreviation is `L-Liusk` rather than `L-Liuska`. For row 214 (`evidence_level = name`), the `UNIT` was missing, though its own `reference_ranges` (`AF[40,75] AM[39.75,74.58]`) independently indicate a percentage rather than an absolute count. A minor ambiguity is whether `l-liuska` implies `by Manual count` (since segmented vs. band neutrophils are traditionally distinguished microscopically), which was omitted here to match the plain LOINC concept.

#### Group 117

Both rows use the unmapped Finnish abbreviation `u-levyepi` (urinary squamous epithelial cells, `levyepiteelisolut`), with empty `LongName` and `analyte_meaning` fields requiring domain knowledge to resolve. The group illustrates two distinct analytical conventions under one code: row 216 (`u/field`, 90% share, deciles `[0, 0, 0, 0, 0, 1, 1, 1, 2]`) points to microscopic examination of urine sediment (`[#/area]`), though `u/field` does not distinguish low-power field (`LPF`) from high-power field (`HPF`) in LOINC, so `by Microscopy.light` is the safest query target. Row 215 (`e6/l`, 1% share, no values) indicates a volumetric concentration (`[#/volume]`, typically automated flow cytometry in unspun urine), though without numeric values or reference ranges it is impossible to rule out a unit entry mistake on a minor `unit_share`.

#### Group 118

This group contains only `b-leuc`, an English/Latin spelling variant of the standard Finnish code `B-Leuk`, which explains why `LongName` and `analyte_meaning` were empty despite it being a routine blood leukocyte count. Row 217 has clear unit (`e9/l`) and reference range (`[3.4,8.2]`) evidence for `[#/volume]`, while row 218 has no unit or values (`evidence_level` = `name`), though leukocytes in blood are ordinarily reported as `[#/volume]`. Normalizing common spelling variants like `leuc` to `leuk` before looking up `LongName` and `analyte_meaning` would help populate metadata for such codes.

#### Group 119

Group 119 contains only a single row (`reuma`, n=264) with `evidence_level` = `name`, no specimen prefix, no unit, and 100% missing values. In Finnish lab usage `reuma` maps to rheumatoid factor (historically `S-Reuma` / `S-Reuma-O` / Waaler-Rose or modern `S-RF` / `P-RF`), which could be quantitative (`[Units/volume]` in IU/ml), a `[Titer]`, or qualitative (`[Presence]`). Because there is no unit, value distribution, or `-O` suffix to distinguish among those properties, omitting the property brackets avoids biasing the search toward the wrong scale while still retrieving the rheumatoid factor Serum/Plasma LOINC family. Having raw text values (e.g. positive/negative strings or titer strings when numeric values are missing) or the local source system name would immediately disambiguate whether this legacy code represents qualitative screening or quantitative RF.

#### Group 120

This group consists of a single row (`p-cl:`), where a trailing colon prevented exact matching to the national code table (`P-Cl`, Chloride in plasma), leaving `LongName` and `analyte_meaning` empty. Stripping trailing punctuation such as colons or periods during preprocessing would improve national-table lookups. Otherwise, the `mmol/l` unit and deciles (99–111) unambiguously confirm plasma chloride (`Chloride [Moles/volume] in Serum or Plasma`), despite `test_outcome` reporting only `A` abnormality flags rather than `L`/`H`.

#### Group 121

Row 221 (`cldinho`) lacks a specimen prefix, metadata (`LongName`, `analyte_meaning`, `prefix_meaning`, `suffix_meaning`), units, and numeric values (`value_missing_p` = 100). It parses cleanly as the unprefixed Finnish code `CldiNhO` (*Clostridioides/Clostridium difficile*, `Nh` = nucleic acid, `O` = qualitative), which corresponds to the national code `F-CldiNhO`. Because the specimen prefix (`F-`) was dropped locally, `in Stool` was inferred from clinical context, and `[Presence]` plus `by NAA with probe detection` reflect the `-NhO` suffix and 100% missing numeric values. Ambiguity remains between organism-level detection vs. specific toxin gene targets (e.g., toxin B gene `tcdB`), which the candidate-selection step will need to resolve.

#### Group 122

Single row `f-calpro2` clearly represents fecal calprotectin (`f-` = Stool, `calpro` = Calprotectin) with `ug/g` (`[Mass/Mass]`) and typical numeric deciles (29 to 1258). The trailing `2` likely indicates a local assay version or second laboratory code rather than a distinct component or method, though without `LongName` or method metadata it is impossible to know whether it corresponds to a specific immunoassay.

#### Group 123

Row 223 (`u-kemseul,prot`) is a sub-component of the Finnish urine chemical screen (`U-KemSeul`), specifically urine protein measured by dipstick/test strip. Although `evidence_level` is `name+values` with deciles `[1, 1, 1, 1, 1, 2, 2, 2, 2]`, the high missingness of numeric values (89.56%) combined with integer-only values (1 and 2) reflects semi-quantitative dipstick grades (`+`, `++`) rather than a true concentration, which aligns with LOINC `[Presence]` by `Test strip`. Having `test_outcome` or the top non-numeric string values (e.g., `neg`, `+`) would immediately confirm semi-quantitative coding without having to infer it from integer deciles.

#### Group 124

The single row `e-mchp` (unit `pg`, deciles 27.5–32.1, reference range 27–33) clearly corresponds to erythrocyte mean corpuscular hemoglobin (`E-MCH`), even though the trailing `p` is non-standard (likely a local point-of-care/pika suffix or variant of `E-MCH`) and `LongName`/`analyte_meaning` were empty. The main ambiguity is whether the local system's `p` indicates a specific method/POCT or whether LOINC's plain `MCH [Entitic mass]` vs. `MCH [Entitic mass] by Automated count` is preferred; omitting the unstated method follows the plainest-term rule and keeps the search anchored on MCH.

#### Group 125

This group contains a trailing-period variant (`p-crp.`) of the standard plasma CRP test (`P-CRP`), which prevented exact lookup against the national `LongName` table. Stripping trailing punctuation when matching `TEST_NAME` to the national code table would immediately resolve `LongName` and `analyte_meaning` here. Note also that row 226 has `evidence_level` labeled `name` despite carrying reference ranges (`AF[,10] AM[,10]`), which strongly corroborate the standard mg/L `[Mass/volume]` CRP assay.

#### Group 126

This single-row group has `fs-jc-pept` in `nmol/l` with values ranging from 0.37 to 1.80 (median 0.85), which matches fasting serum C-peptide (`fS-C-Pept`). The main ambiguity is the extra `j` before `c-pept` (possibly a local hospital/system marker or Finnish `jälkeen` for a post-stimulus sample, though that would conflict with the `fs-` fasting prefix and the typical fasting concentration range). Having the source laboratory's long name or an explanation of single-letter sub-prefixes like `j` would confirm whether any challenge qualifier belongs in the name.

#### Group 127

In group 127 (`vp-na`), the automated suffix parser misread `-na` (Natrium/Sodium) as the `-Na` suffix for Native preparation, and the prefix parser failed to recognize the two-letter `vP` prefix (venous plasma, `laskimoplasma`), leaving `prefix_meaning` empty. An improvement would be prioritizing analyte lookup before suffix matching on short codes and adding compound specimen prefixes such as `vP`, `aP`, and `cP` (venous/arterial/capillary plasma) to the prefix dictionary. A minor ambiguity is whether LOINC models Finnish `vP-Na` (often measured on a blood-gas analyzer and reported as plasma-equivalent) under `Venous plasma`, `Venous blood`, or `Serum or Plasma`.

#### Group 128

Two systematic issues appear in this group (`ap-na`): (1) `prefix_meaning` is empty because lowercase `ap` (`aP-`, Finnish *valtimoplasma* / arterial plasma) was not recognized, and (2) `suffix_meaning` falsely decoded the analyte `-na` (Natrium / Sodium) as the Finnish suffix `-Na` (*Native preparation*). Additionally, LOINC does not normally distinguish `Arterial plasma` as a separate system from `Arterial blood` (`BldA`) or `Serum or Plasma` (`Ser/Plas`), so `in Arterial blood` is used as the closest standard LOINC phrasing while the next step can also consider `Serum or Plasma` candidates if `aP-` represents plasma-calibrated blood gas values.

#### Group 129

In this group, `cp-na` represents capillary plasma sodium (Finnish `cP-Na`, kapillaariplasma-natrium). Two systematic parsing issues appeared in the metadata: first, `prefix_meaning` is missing for `cp-` (`cP` = capillary plasma, a standard Finnish pediatric/microsample specimen prefix alongside `cB`); second, `suffix_meaning` misclassified the analyte `-na` (Natrium/Sodium) as the suffix for 'Native preparation'. Adding `cP` to the prefix lookup table and suppressing suffix decoding when the token is the entire analyte part would prevent this false positive. For LOINC mapping, `Capillary plasma` may map to `Capillary blood` or `Serum or Plasma` depending on available LOINC terms, so keeping `Capillary plasma` in the search query helps retrieve the closest capillary and plasma sodium candidates.

#### Group 130

The single row `ca-ionpika` lacks a specimen prefix (`B-`, `P-`, or `S-`), making it ambiguous whether the point-of-care (`pika`) assay is performed on whole blood or serum/plasma; whole blood was chosen because POC ionized calcium is typically run on blood-gas or whole-blood analyzers. Additionally, Finnish ionized calcium tests sometimes distinguish pH-corrected (to pH 7.4) from actual-pH measurements, which cannot be inferred from the local abbreviation or the reference range alone.

#### Group 131

Row 235 (`p-na-pika`) appends the local `-pika` (rapid/point-of-care test) suffix to `P-Na` (plasma sodium), which is not recognized in `suffix_meaning`. Although `value_missing_p` is 0, `value_deciles` and `reference_ranges` are empty, so it cannot be verified whether the POC analyzer actually measured whole blood rather than plasma; `Sodium [Moles/volume] in Serum or Plasma` targets the standard LOINC concept since LOINC rarely encodes point-of-care as a method for electrolytes.

#### Group 132

In group 132, both rows share the local code `fiddpika`, which combines `FiDD` (fibrin D-dimer) and `pika` (rapid/point-of-care test) without a specimen prefix (`P-` or `B-`) or `LongName`/`analyte_meaning` metadata. Two main ambiguities arise: (1) **Specimen**: POC D-dimer assays in Finland may use whole blood (e.g., heparinized venous or capillary blood) or plasma, so LOINC candidates in `Blood` as well as `Platelet poor plasma` should be considered in the next step alongside `Serum or Plasma`. (2) **DDU vs. FEU**: `mg/l` (row 236) is typically reported in fibrinogen equivalent units (FEU) in Finland, though D-dimer unit (DDU) assays also exist, and `reference_ranges` and `value_deciles` are missing here to confirm the calibration or cutoff (commonly 0.5 mg/l FEU). For row 237 (`evidence_level` = `name`), `value_missing_p` of 1.96% confirms a quantitative numeric test rather than a qualitative `[Presence]` strip, supporting `[Mass/volume]` as the ordinary property.

#### Group 133

Both rows share the local mnemonic `p-pctpika` (plasma procalcitonin rapid test, *pikatesti*). Row 238 provides strong numeric evidence in `ug/l` (0.06 to 2.1), confirming a quantitative mass concentration assay rather than a qualitative strip/card test, so `[Mass/volume]` is clearly appropriate; the main ambiguity is whether the next step should select the methodless term or a method-qualified immunoassay/rapid immunoassay concept, since `pika` indicates a point-of-care/rapid assay. Row 239 has 100% missing values and no unit (`evidence_level` = `name`), which could reflect either unrecorded quantitative results or a qualitative rapid test reported as text (`-O` is absent, though local codes often omit `-O` on rapid tests). Having the text result categories or method metadata (e.g., whether `pika` was an automated POC analyzer vs. a visual semi-quantitative card) would resolve whether `[Presence] by Rapid immunoassay` is needed for row 239.

#### Group 134

Row 240 (`scl-70-ab`) has `evidence_level` = `name` with 100% missing values, no unit, no reference ranges, and no specimen prefix, leaving ambiguity between quantitative (`[Units/volume]`), qualitative (`[Presence]`), and `[Titer]` LOINC concepts as well as between `Serum` and `Serum or Plasma`. The brackets were omitted per the guidance for `name`-only rows so semantic search can retrieve all candidate scales; any laboratory unit, reference range, or `test_outcome` flags (e.g., `N`/`A` vs `L`/`H`) would resolve whether this local code is reported quantitatively or qualitatively.

#### Group 135

In this group, `dnan-ab` corresponds to native (double-stranded) DNA antibodies (`DNA double stranded Ab`), though both `LongName` and `analyte_meaning` are empty. `s-dnan-ab` illustrates how the same Finnish code spans multiple LOINC properties depending on assay/reporting format (`iu/ml` for `[Units/volume]` vs `titre` for `[Titer]`), while the majority row (row 244, 78% of records) has no unit and 100% missing numeric values—likely reflecting text-based results such as titers or qualitative interpretations (consistent with `A[9]` abnormality flags). For `pf-dnan-ab` (row 241), `Pleural fluid` is unambiguous from `pf-`, though LOINC may generalize rare pleural fluid autoantibody tests to `Body fluid`, which the downstream selector should keep in mind.

#### Group 136

The single row `s-rnpo2ab` has `evidence_level` = `name` with 100% missing values, no units, no `LongName`, and no `analyte_meaning`. While `s-` clearly indicates Serum and `ab` indicates antibodies, the middle `rnpo2` is ambiguous: it most likely represents a local variant/typo for U1-RNP antibodies (`S-RNPAb`, e.g., `02` -> `o2` or an internal method/version suffix) rather than RNA polymerase II antibodies (which are uncommon clinically compared to RNA polymerase III or U1-RNP). Without units or a qualitative `-O` suffix, the property (e.g., `[Units/volume]` vs `[Presence]` vs `[Titer]`) cannot be determined, so brackets were omitted to retrieve the full RNP antibody concept family in Serum.

#### Group 137

Both rows carry the local abbreviation `transf-sat` without a specimen prefix, LongName, or decoded metadata, requiring recognition of `transf-sat` as transferrin (iron) saturation in serum or plasma (`Iron saturation [Mass Fraction] in Serum or Plasma`). Row 247 is marked `evidence_level` = `name` and lacks `value_deciles` despite `value_missing_p` being 9.52 (with n=21), though its reference range `AF[15,50]` matches percentage saturation; exposing sample size thresholds for `value_deciles` suppression or resolving common unprefixed local mnemonics like `transf-sat` in `analyte_meaning` would reduce ambiguity.

#### Group 138

Row 248 (`-transferriini`) appears to have lost its specimen prefix before the hyphen, leaving `prefix_meaning` and `LongName` empty. Based on the analyte (`Transferrin`) and the `g/l` unit (`[Mass/volume]`), routine `Serum or Plasma` is inferred rather than urine or CSF, though without `value_deciles` or `reference_ranges` (despite `value_missing_p` being 0) the expected ~2.0-3.6 g/l serum magnitude cannot be verified. Fixing prefix-stripping or retaining empty `value_deciles` explanations when `value_missing_p` is 0 would help confirm the specimen.

#### Group 139

Both rows carry the local mnemonic s-c-ancif, which is not in the national LongName table and lacks a decoded analyte_meaning, so the mapping relies on recognizing Finnish laboratory shorthand where c-ANC stands for cytoplasmic ANCA (c-ANCA) and IF stands for immunofluorescence. Row 249 explicitly has the unit titre and classic dilution deciles (20, 50, 200, 1280). Row 250 has 99.81% missing numeric values and no unit, likely because negative or qualitative titer results (such as <20 or 1:20) are stored as text strings in Kanta; however, its own reference ranges [0,20] and H flags point to a titer assay (though a [Presence] term could also match depending on how laboratories report the text results). Retaining or summarizing common text values (e.g., <20, neg, pos, 1:20) when numeric values are missing would make it much easier to distinguish [Titer] from [Presence] for immunofluorescence tests.

#### Group 140

In Finnish laboratory nomenclature, `p-psa-i` is an older or local variant of the PSA index (free PSA to total PSA ratio, `P-PSA-V/PSA` or `P-PSA-Ind`), where the `-i` suffix was not recognised by `suffix_meaning` and `LongName`/`analyte_meaning` were empty. For row 251, the `%` unit, deciles (8.7-28.4), and adult male reference range `[10,100]` clearly confirm the free/total PSA mass fraction. Row 252 has no unit or numeric values (`evidence_level` = `name`), though the `-i` suffix in `p-psa-i` itself still points to the same free/total ratio concept. Recognising `-i` / `-ind` as index/ratio in `suffix_meaning` and populating `analyte_meaning` for `psa` would help disambiguate similar abbreviations.

#### Group 141

Both rows in group 141 represent `b-inr` (whole blood International Normalized Ratio), differing only in whether the `inr` unit was recorded (`row_id` 253) or omitted (`row_id` 254). Because INR is inherently a single standardized ratio, the missing unit and `100%` missing values in `row_id` 254 do not create quantity ambiguity. The main mapping ambiguity is specimen and method granularity (`Blood` vs. `Capillary blood`, and whether a point-of-care coagulation method applies), since `B-INR` in Finnish practice is often a point-of-care capillary/whole-blood assay while central-lab testing uses plasma (`P-INR`); having `LongName` or instrument/method metadata populated would clarify whether a capillary-specific concept is intended.

#### Group 142

In group 142, `b-inr-pt` lacks both a `LongName` and a `suffix_meaning`, making the `-pt` suffix ambiguous between Finnish *pikatesti* (point-of-care test, which could point toward capillary blood) and *prothrombin time*; adding local suffix resolution for `-pt` would help distinguish whole blood from capillary blood INR concepts. Row 256 has no unit and 87.23% missing values (11% of the code's records), illustrating unrecorded units/values on an inherently quantitative test rather than a qualitative assay. Additionally, INR is a slight template exception in LOINC because the Long Common Name omits `[Relative time]` and includes `by Coagulation assay`.

#### Group 143

In row 257 (`oma-na+epoc`), `oma-` is a local non-standard prefix (Finnish for 'own', commonly used for locally defined clinic/POC codes rather than a national specimen prefix), `na+` denotes sodium, and `epoc` refers to the Siemens epoc point-of-care whole-blood analyzer. The deciles (133–144) confirm `mmol/l` (`[Moles/volume]`). The main ambiguity is whether this local POC code is mapped to `Sodium [Moles/volume] in Blood` or a specific blood sub-specimen (`Arterial blood`, `Venous blood`, `Capillary blood`), since the code omits the collection site; specimen metadata from the source system would clarify this.

#### Group 144

For row 258 (`u-ominp-h`), `ominp` clearly abbreviates Finnish 'ominaispaino' (specific gravity) and the deciles (1.005 to 1.026) confirm urine specific gravity. The `-h` suffix is not decoded in `suffix_meaning` and could denote a specific method (such as hydrometry or reflectance/test strip), so omitting an unconfirmed method and aiming at the plain LOINC Long Common Name `Specific gravity of Urine` avoids missing the correct method-specific or methodless term in search. Having `suffix_meaning` include older/local Finnish method suffixes like `-H` would clarify whether a method qualifier belongs in the name.

#### Group 145

All rows in this group represent mononuclear leukocyte fractions (`-mononuk`) across five body fluids (`as-`, `li-`, `pd-`, `pf-`, `sy-`). Two data quirks stood out: first, `LongName` and `analyte_meaning` were empty across all 10 rows even though these are standard Finnish body-fluid differential codes; second, row 268 (`sy-mononuk` without a unit) shows deciles starting at `0.18, 0.38, 0.75` before jumping to `4, 11, ..., 66`, suggesting either occasional decimal-fraction reporting (0–1) mixed with percentages (0–100) or very low percentages when the unit was omitted. For `as-mononuk`, LOINC standardizes ascitic fluid under `Peritoneal fluid` rather than `Ascitic fluid`, which is an important vocabulary normalization to keep in mind during retrieval.

#### Group 146

The code `p-probnp(k` appears to be truncated at 10 characters from a locally qualified name such as `P-ProBNP(kiireellinen)` (stat/urgent), which broke the exact match to the national `LongName` table for `P-ProBNP` and left `analyte_meaning` empty. There is also a naming ambiguity between intact proBNP and N-terminal proBNP (`NT-proBNP`): the Finnish abbreviation `P-ProBNP` conventionally refers to NT-proBNP, which is supported in row 269 by the `ng/l` unit and upper reference limits of 351-461 ng/L. Row 270 has `evidence_level` `name` with no unit or numeric values, so `[Mass/volume]` is chosen only as the standard reporting property while `[Moles/volume]` remains a possible alternative in LOINC. Stripping trailing parenthetical qualifiers like `(k` or matching prefixes against the national table would improve automatic `LongName` lookup.

#### Group 147

Row 271 (`campnho`) lacks a specimen prefix, so `prefix_meaning` is empty and the specimen (`Stool`, as in the standard Finnish `F-CampNhO`) is not explicitly stated in `TEST_NAME`. In addition, `analyte_meaning` (`Campylobacter, nukleiinihappo (kval)`) confirms a qualitative nucleic acid test (`[Presence]` by NAA) but does not specify whether the target is genus-level `Campylobacter sp` or specific species (e.g., `C. jejuni`/`C. coli`), nor DNA vs. rRNA. Including source specimen fields when prefixes are omitted would remove ambiguity around the LOINC System axis.

#### Group 148

Row 272 (`-chtrnho`, `-Chlamydia trachomatis, nukleiinihappo (kval)`) has a leading hyphen with empty `prefix_meaning` and `suffix_meaning` because the national code uses `-` as a placeholder when the specimen varies or is recorded separately, and the parser did not split `-nho` into nucleic acid plus qualitative suffix. Two ambiguities arise for LOINC mapping: first, `nukleiinihappo` does not distinguish DNA from rRNA assays (e.g., PCR vs. TMA), so `Chlamydia trachomatis DNA` is chosen as the primary query while the candidate selection step may also see rRNA terms; second, `-` maps to LOINC's `Specimen` system, though local implementations sometimes collect urine or genital swabs under this code. Having the specimen text field if recorded alongside the order would help resolve whether a specimen-specific LOINC term is needed.

#### Group 149

This group has a single row (`infbnho`, row 273) corresponding to the Finnish national code `-InfBNhO` (Influenza B virus nucleic acid, qualitative). Because the leading specimen prefix was omitted in `TEST_NAME` (which `analyte_meaning` reflects with a leading hyphen), the exact anatomical site (e.g., nasopharynx vs. respiratory specimen vs. generic `Specimen`) cannot be narrowed from this table alone, though `in Specimen` matches the unspecified-specimen Finnish code.

#### Group 150

The code `pin3nho` maps cleanly via `analyte_meaning` to qualitative Parainfluenza 3 virus nucleic acid (`-NhO`), indicating `[Presence]` and `by NAA with probe detection`. The main ambiguity is the specimen system: `pin3nho` lacks a specimen prefix (and `prefix_meaning` is empty), so `Specimen` was used as the generic LOINC system, even though respiratory swabs or nasopharyngeal specimens are clinically typical for parainfluenza testing. Including sample type metadata or common Finnish specimen prefixes from the source system would help resolve whether this maps to `Specimen`, `Respiratory`, or `Nasopharynx`.

#### Group 151

Group 151 contains a single qualitative fecal bacterial nucleic acid test (`f-baktnho`, n=19535) with no unit or numeric values (`value_missing_p=100`, abnormality flags `N`/`A` only). The main ambiguity is that in Finnish practice `F-BaktNhO` is frequently implemented as a multiplex enteric pathogen PCR panel (testing Salmonella, Campylobacter, Shigella, Yersinia, etc.) rather than a single universal bacterial DNA assay, whereas the analyte name alone (`Bakteeri, nukleiinihappo (kval)`) points to a single qualitative bacterial NAA test (`Bacteria [Presence] in Stool by NAA with probe detection`). Knowing whether sub-results are reported separately under this code or whether it represents a broad enteric pathogen panel would resolve panel vs. single-test mapping.

#### Group 152

This single-row group (`-bokanho`) has a leading hyphen with no specimen prefix, matching the Finnish convention where the sample type is specified separately rather than in the test code, which maps best to `in Specimen`. Note that `suffix_meaning` was empty even though `nho` combines `-Nh` (nucleic acid) and `-O` (qualitative), confirmed by `(kval)` in `LongName` and 100% missing numeric values; including actual specimen source metadata from the order/sample table would disambiguate whether this is primarily respiratory, stool, or unspecified specimen.

#### Group 153

This single-row group (`s-hbvnho`) is unambiguous thanks to the official `LongName` (`S -Hepatiitti B -virus, nukleiinihappo (kval)`) and `N`/`A` outcome flags with 100% missing numeric values. The only minor ambiguity is whether the local assay specifically uses `Serum` vs `Serum or Plasma` and `NAA with probe detection` vs a non-amplified probe method, though in LOINC `Hepatitis B virus DNA [Presence] in Serum or Plasma by NAA with probe detection` is the standard target for `NhO` qualitative nucleic acid amplification tests. Notably, `suffix_meaning` was empty even though `nho` clearly combines the `-Nh` (nucleic acid) and `-O` (qualitative) suffixes.

#### Group 154

All three rows represent the same quantitative test, `p-cmvnh` (`P -Cytomegalovirus, nukleiinihappo (kvant)`), i.e. CMV DNA viral load by PCR. In row 279, `u/ml` (2% share) has a value distribution matching `iu/ml` in row 278 (16% share) and represents a minor unit-entry variant that maps to the same `[Units/volume]` property. The main gotcha is row 280 (`evidence_level` `name`, 81% share, `value_missing_p` 99.91%): despite having almost no numeric values and no unit, the `LongName` explicitly specifies `(kvant)` and the reference ranges (`AF[,20.08] AM[,20.02]`) match the `<20` detection limit of row 278, indicating that undetectable/censored quantitative results (`<20`) were stripped when numeric parsing failed rather than being a qualitative `[Presence]` test. Surfacing the top non-numeric result strings (such as `<20`) alongside `value_missing_p` would make censored quantitative rows immediately distinguishable from truly qualitative assays.

#### Group 155

Both rows share the Finnish code `-ebvnh` (`-Epstein-Barrin virus, nukleiinihappo (kvant)`), where the leading hyphen with no prefix denotes an unspecified or variable specimen (`Specimen` in LOINC). Row 281 has `u/ml` and numeric deciles, indicating `[Units/volume]` by NAA with probe detection. Row 282 has `evidence_level` `name` with 100% missing values and only `N`/`A` flags; even though `LongName` explicitly specifies `(kvant)`, quantitative EBV DNA assays vary between `IU/ml` (`[Units/volume]`) and `copies/ml` (`[#/volume]`), so the property brackets were left off rather than borrowing row 281's unit. A recurring ambiguity with hyphen-prefixed codes like `-ebvnh` is that the actual specimen (e.g., whole blood, plasma, CSF, or tissue) is recorded in a separate specimen field rather than in `TEST_NAME`, making `Specimen` the safest target unless specimen metadata is also provided.

#### Group 156

Two Finnish coding pitfalls appear in this group. First, the suffix `-m` was automatically decoded as `Supine (lying down)`, which applies to endocrinology tests (e.g., renin/aldosterone) but in hematology differential counts (`l-lymf-m`, `b-lymf-m`) means microscopic/manual count (`by Manual count`). Second, `b-lymf-m` in row 283 uses `B-` (Blood) as prefix even though its `%` unit and deciles (13-68) show it is a leukocyte fraction (`Lymphocytes/100 leukocytes`), matching `l-lymf-m` (rows 285-286, reference range 18-52). Because row 284 (`b-lymf-m`) has no unit or values (`evidence_level` = `name`), it cannot borrow `%` from row 283 and defaults to the standard `B-Lymf` absolute count (`[#/volume]`), highlighting how prefix collisions between `B-` and `L-` create ambiguity when units are missing. Improving the suffix/prefix decoder to condition `-m` on analyte class (hematology vs. endocrinology) would prevent misleading `Supine` hints.

#### Group 157

This single-row group (`lymfosyytit-osuus(diffi)`) is unambiguous in analyte and unit (`%`, reference range 20-45%, deciles 22.4-49.2%), clearly representing lymphocyte percentage in a white blood cell differential in blood (`Lymphocytes/100 leukocytes in Blood`). Two minor ambiguities exist in the local naming: first, the specimen is not explicitly stated as a prefix or word (unlike `B-Lymf`), though blood is overwhelmingly standard for a WBC differential with this reference range; second, `diffi` indicates a differential count without specifying automated vs. manual counting, so omitting the method keeps the query aimed at the methodless LOINC concept.

#### Group 158

Row 288 (`fb-leukosyytit/ima`) clearly represents a fasting blood leukocyte count based on the `fb-` prefix, Finnish analyte name `leukosyytit`, `e9/l` unit, and adult female reference range `[3.4,8.2]`. Ambiguities in this single-row group are the `/ima` suffix (likely a local lab, site such as Imatra, or instrument qualifier that has no standard meaning in `suffix_meaning`), the ambiguous `prefix_meaning` listing both `Fasting blood` and `Foreign body / implant` for `fb-`, and whether LOINC distinguishes a `--fasting` variant for blood leukocytes rather than mapping to plain `Leukocytes [#/volume] in Blood`.

#### Group 159

This group contains blood lymphocyte counts (`b-lymfosyytit`, `l-lymfosyytit`, `lymfosyytit`) split across absolute counts (`e9/l`) and leukocyte differential percentages (`%`). A notable data issue appears in row 289 (`b-lymfosyytit`, `%`, 1% unit_share): the lower five deciles (`0.276` to `0.433`) are clearly decimal fractions (`0-1` scale) mixed with percentage values (`11.1` to `40`, matching the `AF[20,45]` reference range), which indicates inconsistent scaling under the same `%` unit label. Rows 291 and 293 have `evidence_level` = `name` with `value_missing_p` = 100 and no `UNIT`, yet `reference_ranges` are still populated and clearly distinguish absolute concentration (`1.18-4.41` for `b-lymfosyytit`) from percentage (`20.59-47.48` for `l-lymfosyytit`); including `reference_ranges` in the evidence-level classification or using it explicitly when `UNIT` is missing makes those rows unambiguous. Also, for `lymfosyytit` without a specimen prefix (rows 294-295), assuming `Blood` is strongly supported by the reference ranges and units, though in principle an unprefixed `lymfosyytit` code could occasionally originate from another body fluid if values differed.

#### Group 160

This single-row group (`lymfosyytit(b-ly)`) combines the Finnish analyte name with its national code in parentheses, which prevented automatic prefix/analyte decoding (`LongName`, `analyte_meaning`, and `prefix_meaning` are all empty). Parsing parenthetical national codes like `(b-ly)` in preprocessing would recover the structured metadata, though here the name, `e9/l` unit, and `[1.3,3.6]` reference range unambiguously identify absolute blood lymphocyte count without a stated method.

#### Group 161

The TEST_NAME combines the full Finnish name with the standard national code in parentheses (`basofiilisetleukosyytit(b-baso)`), which prevented automated lookup of `LongName`, `analyte_meaning`, and `prefix_meaning`; extracting parenthetical standard codes during preprocessing would resolve these metadata gaps. The unit `e9/l` and reference range `[0,0.1]` unambiguously indicate an absolute basophil count (`[#/volume]`) in blood, and no method is specified so `by Automated count` is omitted. Note also that `value_missing_p` is 0 while `value_deciles` is blank, which is minor here because the unit and reference ranges already confirm the quantity.

#### Group 162

Group 162 contains a single row (row_id 298) with a clear local Finnish name (`basofiilit,absol.arvot,osatutkimus(b-baso)`) corresponding to absolute basophil count in blood (`B-Baso`), backed by `e9/l` units and reference ranges `[0.01,0.09]`. The only slight ambiguity is whether `osatutkimus` (part of a differential panel, typically automated) implies `by Automated count` or the methodless LOINC term `Basophils [#/volume] in Blood`; since no method is explicitly named in the code, the plain methodless form is safest for retrieval.

#### Group 163

In row 299, the local test name `l-lylymfosyytit,absoluuttiset/tvk` contains the word `absoluuttiset` (absolute), which conflicts with the unit `%`, the deciles `[21..43]`, and the reference range `[20, 45]`; all quantitative evidence points clearly to a relative lymphocyte percentage rather than an absolute count. Additionally, the `L-` prefix decodes as `Leukocyte`, whereas in LOINC the leukocyte denominator belongs in the component (`Lymphocytes/100 leukocytes`) and the system is `Blood`.

#### Group 164

Row 300 (`basofiilit,absoluuttiset` in `e9/l` with deciles 0.02–0.08) clearly represents an absolute basophil count (`Basophils [#/volume]`). The two minor ambiguities are the implicit specimen (`Blood`, not stated in the locally formatted name, though standard for `10^9/L` leukocyte differential counts) and the lack of a stated method (whether `Automated count` or plain `Basophils [#/volume] in Blood` should be preferred, though omitting the unstated method cleanly retrieves the right concept family).

#### Group 165

This single-row group (`b-eosinofiilit,absoluuttiset`) is unambiguous: the Finnish text names absolute eosinophils in blood (`b-` prefix) and the `e9/l` unit confirms a `[#/volume]` count. The only minor ambiguity is the counting method (plain `in Blood` vs `by Automated count` vs `by Manual count`), since `TEST_NAME` does not specify one and `value_deciles` and `reference_ranges` are missing; leaving the method out keeps the query aligned with the plain LOINC term while still retrieving method-specific candidates.

#### Group 166

Both rows represent the same local test `l-monosyytit,automaatio`, where the `L-` prefix indicates a leukocyte differential percentage in blood and `automaatio` specifies `by Automated count`. Row 303 lacks a unit (`name+values`), but its deciles (6-13) and reference range (1-11) match a percentage of leukocytes rather than an absolute count, unambiguously confirming the same LOINC concept as row 302. One minor ambiguity in LOINC naming for WBC differentials is `Monocytes/100 leukocytes` versus `Monocytes/Leukocytes`, as real LOINC uses `/100 leukocytes` for the percentage (`NFr`) scale.

#### Group 167

Both rows share the locally concatenated Finnish descriptive name `u-leukosyytit,virtsatieinfektionseulonta` (urine leukocytes, urinary tract infection screening), leaving `LongName` and `analyte_meaning` empty. For row 304, the unit `e6/l` and continuous values (`[1, 1, 2, 4, 8, 18, 46, 154, 818]`) clearly indicate a quantitative leukocyte count (`Leukocytes [#/volume] in Urine`), though in Finnish practice UTI screening in `e6/l` is typically performed by automated flow cytometry (`by Automated count`), which is omitted here because no method is stated in the name. Row 305 has `evidence_level` `name` with `value_missing_p` 100 and `unit_share` 5%; without borrowing from row 304, the screening label (`seulonta`) and absence of numeric values point to `Leukocytes [Presence] in Urine`, though it is likely a subset of the same assay missing units or containing non-numeric strings (such as cancellations). Having a summary of top non-numeric result strings when `value_missing_p` is high would help distinguish true qualitative results from missing or cancelled records.

#### Group 168

Both rows represent the Finnish leukocyte differential test L-Baso written out in descriptive form (`l-leukosyytit,basofiiliset,mikroskopointi`). A key gotcha with `L-` prefixed Finnish codes is that `prefix_meaning` says `Leukocyte`, which could mislead a naive mapper into putting `in Leukocytes` as the LOINC System, whereas clinically `L-` in Finnish differential counts (`L-Baso`, `L-Neut`, etc.) denotes a fraction of total leukocytes in `Blood` (`Basophils/100 leukocytes in Blood`), while `mikroskopointi` specifies `by Manual count`. For row 307 (`evidence_level` = `name`, `value_missing_p` = 10.71, no unit), the `L-` prefix alone still indicates a leukocyte fraction rather than an absolute `B-` concentration, though having `value_deciles` even when the unit is missing would help confirm `%` versus a decimal ratio.

#### Group 169

In this group, the Finnish prefix `L-` (`prefix_meaning` = Leukocyte) indicates a leukocyte differential fraction in peripheral blood rather than `Leukocytes` as the LOINC System, so it maps to `Monocytes/100 leukocytes in Blood`, and `,mikroskopointi` specifies `by Manual count`. An ambiguity in row 309 is that `evidence_level` is labeled `name` even though `reference_ranges` (`AM[4,12]`) and `value_missing_p` (8.57) are present while `value_deciles` is blank; surfacing why `value_deciles` was omitted for small `n` (35) or including `reference_ranges` in the evidence summary would make such rows clearer, though here the leukocyte-fraction prefix and manual microscopy method already determine the LOINC name without brackets.

#### Group 170

Row 310 (`b-neutrofiilit,b-diffiosatutkimus`) concatenates the analyte name and a note that it is a sub-test of a blood differential (`diffiosatutkimus`), which prevents matching against the national code table (`LongName` and `analyte_meaning` are empty). The unit (`e9/l`), deciles (`1.9` to `6.7`), and reference ranges (`[1.6, 6.3]`) unambiguously identify an absolute neutrophil count (`#/volume`) rather than a percentage or a panel. The main ambiguity is that the code does not specify whether the differential was performed by automated count or manual microscopy, so the method-free LOINC name (`Neutrophils [#/volume] in Blood`) is safest for retrieval.

#### Group 171

Both rows represent segmented neutrophils (`liuskatumaiset neutrofiilit`) with the Finnish `L-` (`Leukocyte`) prefix, which denotes a leukocyte differential percentage in blood rather than an absolute blood count (`B-` prefix) and maps to LOINC system `Blood` rather than `Leukocytes`. Row 312 is labeled `evidence_level` `name` with no unit or deciles, yet it still carries numeric `reference_ranges` (`AF[41,81] AM[41,81]`) and `value_missing_p` 44.25, confirming it is the same percentage measure; exposing reference ranges even when values are omitted is very helpful, though the `evidence_level` taxonomy could note when reference ranges are present. A minor LOINC naming ambiguity is whether differential fractions are best queried with `/100 leukocytes` or `/Leukocytes` and whether a `by Manual count` or `by Automated count` method applies, since segmented vs. band neutrophils are classically distinguished by manual microscopy even when the local code omits the method.

#### Group 172

All three rows in this group represent erythrocyte mean corpuscular volume (MCV) written as a Finnish long name (erytrosyytit,keskitilavuus) instead of the national mnemonic E-MCV, so LongName and analyte_meaning are empty. Row 315 also omits the e- prefix, leaving prefix_meaning blank even though the specimen (erythrocytes / Red Blood Cells) is stated in the analyte text itself. Row 314 has evidence_level=name (no unit or deciles), yet it carries reference_ranges (AF[82,98] AM[82,98]) that confirm the femtoliter scale; treating reference_ranges as part of evidence_level would better reflect available evidence. None of the rows specify an analytical method, so the queries omit by Automated count, though in LOINC MCV concepts are commonly method-qualified.

#### Group 173

Group 173 contains a single row (u-erytdys, U -Erytrosyytit, dysmorfiset) with evidence_level 'name', 100% missing numeric values, no unit, and only N/A test_outcome flags. Because dysmorphic erythrocytes in urine can be reported either qualitatively (presence/morphology comment), as a percentage of total erythrocytes, or per microscopy field in urine sediment, and the code carries no -O suffix or method qualifier, the property bracket and method were omitted so the search retrieves all candidate Urine and Urine sediment concepts.

#### Group 174

Group 174 contains a single row (`ly-hla`, `Ly-Kudosantigeeni`) with `evidence_level` `name` and 100% missing numeric values. The code gives no specific HLA loci (e.g., Class I vs. Class II, A/B/C/DR) or method (serological lymphocytotoxicity vs. molecular typing), and `Ly-` reflects historical lymphocyte-based typing whereas modern LOINC HLA typing concepts more commonly use `Blood` or `Blood or Tissue`. Having a few sample text results or knowing whether `ly-hla` is reported as a multi-locus panel versus a single unstructured typing string would help narrow down between a single `[Type]` concept and an HLA typing panel.

#### Group 175

The single code `-ca12-5` has a leading hyphen where the specimen prefix (typically `S` or `P` in Finnish lab codes) was stripped or truncated during extraction, leaving `prefix_meaning` and `LongName` empty. The analyte `CA 12-5` with unit `u/ml` (`evidence_level` `name+unit`) clearly indicates Cancer Ag 125 in `[Units/volume]`, and defaulting to `Serum or Plasma` is the safest choice for this routine tumor marker, though the specific specimen (serum vs. plasma vs. ascitic/pleural fluid) cannot be verified without the missing prefix or reference ranges/values.

#### Group 176

All four rows in group 176 represent the CA 19-9 tumor marker in plasma (`p-ca19-9`) and serum (`s-ca19-9`), mapping to `Cancer Ag 19-9 [Units/volume] in Serum or Plasma` since LOINC combines serum and plasma for routine chemistry and no specific method is indicated. A notable data pattern here is that rows 320 and 322 lack `MEASUREMENT_UNIT` and have very high `value_missing_p` (94.13% and 96.03%), yet their non-missing numeric deciles and upper reference limits (~28–30) match the `U/ml` scale of rows 319 and 321; this confirms they are quantitative entries whose units or numeric values (likely censored `<` values or text comments) were dropped during extraction rather than qualitative tests. Additionally, the `test_outcome` column shows heavy use of generic `A` flags alongside `H` in rows 319 and 321, illustrating that abnormality flags alone cannot distinguish qualitative from quantitative tests.

#### Group 177

Group 177 contains a single row (-pin2ag, Parainfluenza virus 2 antigen) with a leading hyphen and no specimen prefix, which in the Finnish nomenclature indicates a variable or unspecified specimen (typically mapped to Specimen in LOINC, though respiratory specimens such as Nasopharynx or Upper respiratory specimen are also common in practice). Because evidence_level is name only with 100% missing numeric values and no method specified in TEST_NAME or LongName, [Presence] without a method is the safest search query, though knowing the specimen or assay method (e.g. Immunofluorescence vs Immunoassay) from order metadata would narrow the LOINC candidate set.

#### Group 178

Row 324 (`-pin3ag`, `-Parainfluenssa 3 -virus, antigeeni`) starts with a hyphen instead of a specimen prefix, which in the Finnish nomenclature denotes an unspecified or separately recorded specimen (typically a respiratory swab or aspirate for parainfluenza antigen testing). Because `evidence_level` is `name` with 100% missing values and only `A` outcome flags, `[Presence]` is the natural property, and `Specimen` is used for the missing system rather than guessing `Nasopharynx` or `Respiratory` or inventing an immunoassay/immunofluorescence method. Knowing the accompanying specimen code or test method from the local source system would resolve the exact LOINC system and method.

#### Group 179

This single-row group (`s-aspeag`, `S -Aspergillus, antigeeni`) has `evidence_level` = `name` with 100% missing numeric values and only `N[414]` in `test_outcome`. The main ambiguity is that Finnish `S-AspeAg` typically targets Aspergillus galactomannan by immunoassay (often reported either qualitatively as negative/positive or as a numeric optical-density index), whereas neither the code nor `LongName` specifies galactomannan, the assay method, or a unit/property. Including sample qualitative text values or assay method metadata would help distinguish between generic `Aspergillus sp Ag [Presence]` and `Aspergillus sp galactomannan Ag` (presence vs. numeric index) in the next mapping step.

#### Group 180

Group 180 is clean and homogeneous, covering Carcinoembryonic antigen (`cea`) in plasma (`p-cea`), serum (`s-cea`), and pleural fluid (`pf-cea`). Each test appears twice: once with `ug/l` and numeric deciles, and once as a `name`-only row with missing units and nearly 100% missing numeric values (rows 327, 329, 331). For `p-cea` (327) and `s-cea` (331), the reference ranges (~0-4.8) still corroborate mass concentration (`[Mass/volume]`), whereas `pf-cea` (329) lacks reference ranges altogether, leaving a slight theoretical ambiguity against `[Units/volume]` if older arbitrary-unit CEA assays existed. In addition, `p-cea` and `s-cea` both map to LOINC's combined `Serum or Plasma` system, though local codes separate serum and plasma; noting the reference range unit when values are missing would make the `name`-only rows unambiguous.

#### Group 181

This group consists entirely of local long-form Finnish names for ionized calcium (`kalsium,ionisoitunut`) across several specimen prefixes (`cb-`, `fp-`, `fs-`, `p-`, `pt-`, `s-`). Key gotchas: (1) `pt-kalsium,ionisoitunut` (row 338) uses the `Pt-` (Patient) prefix for a biochemical analyte reported in `mmol/l` with values matching blood/serum ionized calcium (1.15–1.33); since `Pt-` does not identify a blood vs. serum/plasma specimen, omitting the system (`Calcium.ionized [Moles/volume]`) avoids biasing the search toward the wrong specimen. (2) Row 340 is labeled `evidence_level = name` despite having adult reference ranges (`AF[1.15,1.3] AM[1.15,1.3]`) that confirm `mmol/l` (`[Moles/volume]`); incorporating reference range presence into `evidence_level` would make that clearer. (3) `fp-` and `fs-` fasting prefixes are mapped with `--fasting`, though LOINC often lacks separate fasting concepts for electrolytes like ionized calcium, so the next selection step may need to fall back to the non-fasting `Serum or Plasma` term.

#### Group 182

Single unambiguous row (`s-mg-ion`) with strong evidence (`mmol/l` unit, deciles 0.50-0.71, and reference range 0.57-0.70 mmol/l matching ionized magnesium). The only minor ambiguity is whether the target LOINC concept uses `Serum or Plasma` or strictly `Serum` (since `s-` is serum and some ionized electrolyte terms exist in both `Serum or Plasma` and `Blood` or `Serum`), and whether `test_outcome` showing many `A` flags alongside `L`/`H` reflects laboratory-specific abnormality coding rather than a qualitative result. Including candidate LOINC system variants in downstream ranking easily resolves `Serum` vs `Serum or Plasma`.

#### Group 183

Single-row group with a descriptive Finnish name ('s-kalsium,ionisoitunut,aktuaalisessaph:ssa' = serum ionized calcium at actual pH) and unit 'mmol/l'. Although value_missing_p is 0, value_deciles and reference_ranges are empty, leaving only name+unit evidence. The main ambiguity is whether to keep the specimen broad ('Serum or Plasma') as standard in LOINC chemistry or narrow it to 'Serum' as the 's-' prefix indicates, and noting that 'at actual pH' corresponds to the unadjusted LOINC term rather than a pH-7.4-adjusted concept.

#### Group 184

Row 343 (`-kalsium,ionisoitunut,korjattuph7,40`) clearly specifies pH 7.40-adjusted ionized calcium with units `mmol/l` and reference range `1.19-1.32`, which cleanly determines the component and `[Moles/volume]` property. The main ambiguity is the missing specimen prefix (leading hyphen only), leaving unclear whether the source test is `Serum or Plasma` (e.g., `S-Ca-Ion` / `P-Ca-Ion`) or whole `Blood` (`B-Ca-Ion` / blood gas). Having the original unstripped specimen prefix or analyzer context (chemistry vs. blood gas) would resolve the system axis directly.

#### Group 185

All five rows in group 185 represent pH 7.4-corrected ionized calcium (`kalsium,ionisoitunut,ph7.4-korjattu`), differing by specimen prefix (`cb-` for capillary blood, `s-` for serum, and an unprefixed local name in row 346) and by whether the unit `mmol/l` and numeric values were captured (rows 345 and 348 have `evidence_level` `name` with 100% missing values). Two minor ambiguities arise: first, whether LOINC places `adjusted to pH 7.4` inside the component or as a trailing modifier (both should retrieve the same neighborhood); second, for the unprefixed row 346, `Serum or Plasma` was chosen over `Blood` since pH 7.4 correction is standard for serum/plasma ionized calcium due to CO2 loss, though a blood-gas analyzer source cannot be ruled out from the name alone.

#### Group 186

Single-row group with a descriptive local Finnish test name (`glukoosi(verikaasulaite),valtimoveri`) and no national code metadata (`LongName`, `analyte_meaning`, `prefix_meaning`, `suffix_meaning` are all empty). The specimen (`valtimoveri` = arterial blood) and analyte (`glukoosi` = glucose) are unambiguous, and `mmol/l` with values 5.3–12.9 and reference ranges 4–6 mmol/l clearly indicate `[Moles/volume]`. The main ambiguity is whether the parenthetical `(verikaasulaite)` (blood gas analyzer) maps to a specific LOINC method or simply reflects the arterial whole-blood specimen without a method qualifier; the plain `Glucose [Moles/volume] in Arterial blood` is the safest search query.

#### Group 187

In this group, `TEST_NAME` (`laktaatti(verikaasulaite),kapillaariveri`) is a descriptive local Finnish label rather than a standard Kuntaliitto code, leaving `LongName`, `analyte_meaning`, `prefix_meaning`, and `suffix_meaning` completely empty. The specimen (`kapillaariveri`, capillary blood) is embedded as a Finnish word at the end of the string, while `(verikaasulaite)` indicates an analyzer class (blood gas analyzer) rather than a LOINC method axis and was omitted from the LOINC name. Row 351 has `evidence_level` = `name` with no unit and 100% missing values, so the brackets were left off rather than guessing between `[Moles/volume]` and `[Mass/volume]` or borrowing from row 350; parsing Finnish parenthetical instrument tags and compound specimen words (`kapillaariveri`) into structured hints would improve automated pre-decoding.

#### Group 188

For row 352 (`fp-glukoosi(gluk.ras2h)`), there is an apparent contradiction between the `fp-` (fasting plasma) prefix and the parenthetical `(gluk.ras2h)` (2-hour oral glucose tolerance test). The reference range (`[4,7.8]` mmol/l) and value distribution (median 6.6, 90th percentile 10.4 mmol/l) decisively confirm the 2-hour post-glucose challenge rather than a fasting measurement, since standard fasting plasma glucose upper limits sit around 6.0 mmol/l while 7.8 mmol/l is the WHO threshold for normal 2-hour post-load glucose. This kind of composite local code where a fasting specimen prefix is carried onto a post-challenge sub-test is a common pitfall if `prefix_meaning` is trusted over the full test name and reference range.

#### Group 189

Row 353 (`p-glukoosi,60min-näyterasituksessa`) provides `name+unit` evidence (`mmol/l`) and clearly denotes plasma glucose measured 60 minutes into a challenge test. The main ambiguity is that `rasituksessa` does not explicitly specify the challenge agent or dose (standard oral glucose load vs. another challenge such as lactose), though an oral glucose tolerance test is standard; mapping to `Glucose [Moles/volume] in Serum or Plasma --1 hour post dose glucose` aligns with LOINC's `Serum or Plasma` convention for routine glucose and the `--1 hour post dose glucose` challenge modifier. Including the parent panel or order code when available would help confirm the exact tolerance protocol.

#### Group 190

All three rows correspond to fasting plasma parathyroid hormone (`fP-Parathormoni`). Two ambiguities arise in mapping to LOINC: first, whether modern Finnish `fP-PTH` assays should map to `Parathyrin` or `Parathyrin.intact` (the Finnish code does not explicitly specify intact, though most clinical PTH assays measure intact PTH); second, whether LOINC includes `--fasting` variants for PTH (LOINC often lacks `--fasting` concepts for analytes where fasting is only a local pre-analytical convention, so semantic search will need to match against both fasting and non-fasting `Parathyrin` / `Parathyrin.intact` terms). For row 356 (`evidence_level` = `name`), although both unit and numeric values are missing, the row's own `reference_ranges` (`AF[13.87,61.96]`) clearly match the `ng/l` (`[Mass/volume]`) scale rather than `pmol/l` (`[Moles/volume]`), so including `reference_ranges` in `evidence_level` classification would better reflect available quantity evidence.

#### Group 191

Both rows represent the same test code (`p-pthrp`, parathyroid hormone-related protein in plasma), split by whether `pmol/l` was populated (`row_id` 357) or missing (`row_id` 358). In `row_id` 358 (`evidence_level=name`), 97.46% of numeric values are missing, yet the reference ranges (`AF[0,1.3]`, `AM[0,1.83]`) confirm molar concentration (`pmol/l`) rather than mass concentration (`pg/ml` or `ng/l`). A minor ambiguity in LOINC naming for PTHrP is punctuation (`Parathyroid hormone related protein` vs `Parathyroid hormone-related protein`) and system (`in Plasma` vs `in Serum or Plasma`), though semantic search should retrieve the correct LOINC concepts either way.

#### Group 192

Row 359 (-tbvr) has a leading hyphen with no specimen prefix and a Finnish LongName of '-Mycobacterium tuberculosis, värjäys', meaning the specimen type is unspecified ('Specimen' in LOINC) and is likely recorded in a separate specimen-source field not present in this table. Another ambiguity is that Finnish nomenclature names the stain after Mycobacterium tuberculosis, whereas microscopy/acid-fast staining only identifies acid-fast bacilli (or Mycobacterium species) rather than M. tuberculosis specifically, and could also correspond to a '[Presence]' or '[Identifier]' ('Microscopic observation [Identifier] in Specimen by Acid fast stain') LOINC term depending on how results are reported.

#### Group 193

All rows in this group represent rheumatoid factor (`rf`), spanning fasting plasma/serum (`fp-rf`, `fs-rf`), plasma/serum (`p-rf`, `s-rf`), pleural fluid (`pf-rf`), synovial fluid (`sy-rf`), and an unprefixed `rf` code. Key ambiguities: (1) LOINC often lacks `--fasting` variants for analytes that do not physiologically require fasting like rheumatoid factor, so `fp-rf` and `fs-rf` may ultimately map to the plain `in Serum or Plasma` concept during candidate selection; (2) `rf` without a specimen prefix (rows 371-372) has no explicit system, so omitting the system avoids biasing toward Serum or Plasma if it came from a non-blood source, though serum/plasma is likely; (3) `s-rf` in `iu/l` (row 373, n=9, 0% share) and `u/ml` (rows 367, 376, 1% share) show unit-entry inconsistency alongside `iu/ml` and `kiu/l` (which are numerically equivalent, both having reference upper limits around 14-15), and all map to `[Units/volume]`; (4) `p-rf` and `s-rf` with empty units (rows 368, 377) carry 100% missing numeric values yet still show quantitative reference ranges around `[0, 14-16]`, confirming they are quantitative tests whose numeric values were simply not extracted.

#### Group 194

All three rows represent the same national code `p-antifxa` (anti-factor Xa activity measuring heparin inhibition of factor Xa), split across `iu/ml`, `u/ml`, and missing units (`value_missing_p` 100%). The decile distributions for `iu/ml` (0.13-0.69) and `u/ml` (0.14-0.90) are nearly identical, confirming `u/ml` and `iu/ml` are equivalent reporting variants of `[Units/volume]` rather than distinct assays. The main LOINC ambiguity in this group is twofold: first, the Finnish code does not distinguish unfractionated heparin (`Heparin.unfractionated`) from low-molecular-weight heparin (`Heparin.low molecular weight`), so the generic `Heparin` component is the safest target; second, Finnish `P-` codes map literally to `Plasma`, whereas LOINC coagulation assays are typically defined in `Platelet poor plasma` (and often `by Chromogenic method`), so candidate selection should check both `Plasma` and `Platelet poor plasma` concepts.

#### Group 195

The single code `cd4/cd8` has no specimen prefix and no `LongName`, leaving minor ambiguity as to whether it represents only peripheral blood or also non-blood specimens (such as BAL fluid). However, the value deciles (0.3 to 3.29, median 1.25) across 1,288 subjects fit routine blood T-cell subset monitoring, and `analyte_meaning` confirms the helper-to-suppressor T-cell ratio by immunophenotyping; knowing whether a local unprefixed code ever includes BAL/CSF samples or whether LOINC distinguishes a plain vs. flow-cytometry-qualified term here would remove the remaining uncertainty.

#### Group 196

The Finnish LongName qualifier `(32-)` in `P -Natriureettinen peptidi, B-tyypin (32-)` clearly disambiguates active BNP-32 (`Natriuretic peptide B`) from NT-proBNP. Row 384 shows a likely unit data-entry error (`ng/ml` at 0% unit_share, n=14) paired with an upper reference limit of 100 that matches `ng/l` (`pg/ml`); because both are mass concentrations, `[Mass/volume]` still holds. Row 385 has `evidence_level` `name` with 100% missing numeric values, yet its own `reference_ranges` (`AF[,79.32] AM[,79.35]`) confirm mass concentration (`ng/l`) rather than molar concentration (`pmol/l`, which would have roughly 3-4x lower cutoffs).

#### Group 197

The local code `-cv19ag5` lacks a specimen prefix, and `LongName` (`SARS-CoV-2 Antigen Rapid Test, Roche (SD BIOSENSOR)`) specifies the commercial rapid antigen kit rather than the swab site (e.g., nasopharyngeal vs. anterior nasal). Without specimen metadata, choosing between `Respiratory system specimen`, `Upper respiratory specimen`, or `Nasopharynx` is ambiguous, though LOINC's `Respiratory system specimen` with `by Rapid immunoassay` captures the assay family well for search.

#### Group 198

Single-row group representing mononuclear leukocytes percentage in synovial fluid (`sy-mononukleaarisetleukosyytit,nivelnesteestä`, unit `%`). Without numeric deciles or reference ranges (`evidence_level` = `name+unit`), `%` points to a number fraction (`NFr`), though LOINC candidates may be phrased as either `Mononuclear cells/100 leukocytes` or `Mononuclear cells/Leukocytes` and may or may not specify a manual count method.

#### Group 199

The single row in this group (`sy-polymorfologisetleukosyytit,nivelnesteestä`) is a locally worded variant where `polymorfologiset` appears to be a typo or non-standard spelling for polymorphonuclear (`polymorfonukleaariset`) leukocytes, and the specimen is stated twice via both the `sy-` prefix and `,nivelnesteestä`. With unit `%` and no numeric deciles or reference ranges provided, the main ambiguity in LOINC is whether the concept uses `Polymorphonuclear cells/100 leukocytes in Synovial fluid` or the more specific `Neutrophils/100 leukocytes in Synovial fluid` (or `Polymorphonuclear cells/Leukocytes` without `/100`), as local Finnish labs often treat PMNs and neutrophils interchangeably in body fluid differentials. Including `value_deciles` or distinguishing whether mononuclear cells were also reported in the same lab context would help confirm the exact cell grouping.

#### Group 200

Both rows share the Finnish code `s-ch100al` (`S -Komplementti, kokonaishemolyyttinen, vaihtoehtonen tie`), which corresponds to total hemolytic activity of the alternative complement pathway (typically AH50/AH100). Two specific ambiguities arise here: (1) LOINC naming varies between `Complement alternative pathway`, `Complement alternate pathway`, and `Complement total hemolytic` qualifiers, and for row 389 the `%` unit with values centered near 100% represents relative activity compared to a normal pool (`[Relative activity]`, though some LOINC terms use `[Units/volume]` or `%` as `[Ratio]`); (2) row 390 has `evidence_level` `name` with 84.62% missing values and no unit, so it is unclear whether those records are qualitative/text reports or simply missing numeric/unit fields. Because complement hemolytic assays require Mg2+/Ca2+ and cannot be run on EDTA plasma, `in Serum` was kept narrow rather than `Serum or Plasma`.

#### Group 201

Row 391 (pölyerittely,ige:vat(s-)) reports quantitative IgE results in u/ml with a 0.35 cutoff and 0% missing values, indicating a single numeric multi-allergen house dust mix (hx2-type) IgE assay rather than a multi-result order panel. The main ambiguity is whether the local test corresponds to the specific 4-allergen house dust mix (house dust, D. pteronyssinus, D. farinae, cockroach) or a single house dust extract, since 'pölyerittely' in Finnish lab catalogs can refer to a screening mix with reflex differentiation. Also, the unit u/ml in Kanta represents kU/l / IU/ml for allergen-specific IgE, which maps to [Units/volume], and the local code embeds the specimen prefix inside parentheses at the end rather than at the beginning, leaving prefix_meaning and LongName empty.

#### Group 202

Row 392 (`kolesteroli,highdensitylipoproteiinit,plasmasta`) clearly names HDL cholesterol from plasma, mapped to `Cholesterol.in HDL` and `Serum or Plasma`. Because `evidence_level` is `name` with 100% missing values and no unit (`unit_share` is 1%, indicating 99% of records for this code carry a unit elsewhere), the property cannot be confirmed from this row alone; `[Moles/volume]` was chosen as the standard Finnish unit (`mmol/l`) rather than `[Mass/volume]`, which should be verified against candidate terms or the main unit rows for this code.

#### Group 203

This single-row group (`fp-triglyseriditplasmasta`) is unambiguous: both the `fp-` prefix and the Finnish suffix `plasmasta` indicate fasting plasma triglycerides, and the `mmol/l` unit alongside deciles `[0.5, ..., 2.07]` aligns cleanly with `[Moles/volume]`. Note that `LongName` and `analyte_meaning` were empty because the local code concatenated the national abbreviation `fP-Trigly` with a full-word description (`triglyseriditplasmasta`), which prevents exact lookup against the national code table.

#### Group 204

The single code paastoseeruminkalsium-ioni.aktuaali is a fully spelled-out Finnish local name combining fasting (paasto), serum (seerumin), ionized calcium (kalsium-ioni), and actual/uncorrected for pH (aktuaali), with mmol/l values (1.13 to 1.31) confirming ionized calcium. No LongName or prefix decoding was populated because the Finnish words were written out rather than using the national fS-Ca-Ion abbreviation. A potential ambiguity for LOINC mapping is whether LOINC includes a --fasting term for Calcium.ionized or whether the next step should select the plain Calcium.ionized [Moles/volume] in Serum or Plasma (which represents actual, non-pH-adjusted ionized calcium by default).

#### Group 205

Row 395 (`ph,seerumista,osatutk`) is straightforward: the free-text Finnish name explicitly specifies pH in serum (`seerumista`), and the deciles (7.37-7.47) and reference ranges (7.35-7.45) confirm physiological serum/blood pH. Note that `osatutk` (osatutkimus, sub-test) indicates it is an individual result rather than a panel, and LOINC names pH as `pH of <System>` without property brackets. No `prefix_meaning` or `LongName` was populated because the code uses comma-separated Finnish words rather than a standard national prefix-abbreviation format.

#### Group 206

Row 396 (`perusterveyspakettikol`) combines a local order-bundle label (`perusterveyspaketti`, basic health package) with a truncated analyte suffix (`kol`, kolesteroli). Because the row reports numeric values (deciles 4.4 to 7.2 mmol/l) for a single analyte, it maps to a single-analyte Cholesterol measurement rather than a panel concept, though the specimen (`Serum or Plasma`) is inferred from clinical convention rather than stated in the code.

#### Group 207

Both rows in group 207 represent the same descriptive Finnish test name for calculated free testosterone in serum (`s-testosteroni,vapaa,laskettu,seerumista` and its prefix-less duplicate), both measured in `pmol/l`. A minor ambiguity is whether LOINC models this under `Serum or Plasma` vs `Serum`, and whether a generic `by calculation` vs a formula-specific method (such as Vermeulen) exists in the target LOINC subset. Data gaps include empty `LongName`, `analyte_meaning`, `value_deciles`, and `reference_ranges`, as well as a missing `prefix_meaning` on row 398 despite `seerumista` appearing in the test name; normalizing comma-separated local strings to national codes (e.g. `S-TestoVl`) would improve automated metadata enrichment.

#### Group 208

In row 399 (`fibriinind-dimeerit,pikatesti(3939b-fidd-o)`), embedding the national code `3939B-FiDD-O` inside a longer Finnish label prevented automated extraction of `LongName`, `analyte_meaning`, `prefix_meaning`, and `suffix_meaning`. Although `-O` and `pikatesti` normally suggest a qualitative rapid test, `value_missing_p` is `0`, `UNIT` is `mg/l`, and `reference_ranges` are `[0,0.5]`, so the assay is reported quantitatively as `[Mass/volume]`. Two small ambiguities remain for candidate selection: whether the `0.5 mg/l` cutoff reflects FEU vs. un-qualified `Fibrin D-dimer`, and whether a whole-blood POC test (`B-`) is mapped to `in Blood` or `in Platelet poor plasma`.

#### Group 209

Both rows carry the Finnish concatenated string `fibriinind-dimeerit,plasmasta(p-fidd)` (plasma fibrin D-dimer, national code P-FiDD), with `LongName`, `analyte_meaning`, and prefix/suffix columns unpopulated because the code text is formatted as a local description. Row 401 has `evidence_level` `name` and 100% missing numeric values, but its own reference range `AF[0.1,0.5] AM[0.1,0.5]` and `N[19]` flags support a quantitative `[Mass/volume]` assay rather than a qualitative test. Two LOINC ambiguities will matter in the candidate-selection step: first, LOINC commonly places coagulation D-dimer tests in `Platelet poor plasma` whereas the local code only specifies plasma (`plasmasta` / `P-`); second, LOINC separates plain `Fibrin D-dimer` from `Fibrin D-dimer FEU` and `Fibrin D-dimer DDU`, and while a `0.5` upper limit in `mg/l` is typical of FEU assays, the code name alone does not state the unit basis.

#### Group 210

In this group, `fp-renin-m` (`fP-Reniini, makuu`) carries two physiological qualifiers—fasting (`f`) and supine posture (`-M`)—whereas standard LOINC renin terms typically encode `--supine` alone rather than combining both `--supine` and `--fasting`. For row 402, the `mu/l` unit (`mU/L`) identifies direct renin concentration (`[Units/volume]`) rather than plasma renin activity (`[Enzymatic activity/volume]`) or mass concentration (`[Mass/volume]`). For row 403 (`evidence_level` = `name`), omitting the property brackets avoids borrowing `mu/l` from row 402 when renin can otherwise be measured as units, mass, or enzymatic activity. Note also that units are lowercased (`mu/l`), which relies on context to distinguish `mU/L` from `µU/L`.

#### Group 211

Both rows carry the descriptive Finnish name p-kreatiinikinaasi,mb-alayksikko,massa (CK-MB mass in plasma), where the word massa already disambiguates mass concentration from enzymatic activity even in row 405 where unit and values are missing. The main subtlety is LOINC system naming: although the Finnish prefix p- specifies plasma, LOINC maps routine chemistry CK-MB mass to Serum or Plasma rather than Plasma alone. Row 404 also shows A[33] flags without L/H flags, which is a common artifact in Finnish Kanta extracts for quantitative tests with an upper reference limit only and should not be mistaken for qualitative data.

#### Group 212

Row 406 (`kreatiniini(4600p-krea)`) is an example of a concatenated local label combining the Finnish analyte name, the 4-digit national code (`4600`), and the standard mnemonic (`P-Krea`). Because of this formatting, the automated lookup columns (`LongName`, `analyte_meaning`, `prefix_meaning`) remained empty, even though the unit (`umol/l`), reference ranges (`AF[50,90] AM[60,100]`), and values unambiguously point to plasma/serum creatinine. Pre-parsing embedded parenthetical national codes and 4-digit numbers before dictionary matching would automatically resolve this type of composite test name.

#### Group 213

Group 213 contains a single row, `b-hlakeli` (`B -Keliakia, HLA-tautiassosiaatio, DNA-tutkimus`), with `evidence_level` = `name`, `value_missing_p` = 100, and `test_outcome` = `N[119];A[316]`. The main ambiguity is whether laboratories report this as a single summarized presence or risk interpretation for celiac-associated HLA-DQ2/DQ8 haplotypes (which aligns with the binary `N`/`A` flags) or as a multi-analyte HLA-DQA1/HLA-DQB1 typing panel; additionally, the Finnish `LongName` does not explicitly list DQ2/DQ8 or DQA1/DQB1. Including a few representative non-numeric text result strings when `value_missing_p` is 100 would immediately resolve whether the code carries a single qualitative interpretation or allele-level typing.

#### Group 214

All five rows in group 214 represent point-of-care hemoglobin measurements (`-vt` = *vieritutkimus*) across three specimen types: `ab-` (`Arterial blood`), `b-` (`Blood`), and `vb-` (`Venous blood`). The main ambiguity is whether `-vt` warrants a LOINC method such as `by Point of care` or `by Oximetry` (if performed on a blood gas analyzer) or should remain methodless; keeping the names plain avoids missing the standard LOINC terms (`Hemoglobin [Mass/volume] in Blood`, `...in Arterial blood`, `...in Venous blood`). In row 412 (`vb-hb-vt`), the unit is missing (`33%` share), but the deciles (`109–156`) unambiguously indicate `g/l` (`[Mass/volume]`) rather than `mmol/l`. Row 410 (`b-hb-vt`) has neither unit nor values (`n=7`), so `[Mass/volume]` was chosen as hemoglobin's ordinary property.

#### Group 215

Both rows represent p-krea-vt (plasma creatinine, point-of-care test / vieritutkimus), with row 413 carrying umol/l directly and row 414 missing its unit but showing identical umol/l magnitudes (deciles 53 to 153 and adult reference ranges 50-90 and 60-100). A minor ambiguity is how LOINC represents Finnish vieritutkimus (-vt) codes: while the -vt suffix explicitly denotes point-of-care testing, LOINC generally does not include a point-of-care method qualifier for creatinine, and the P- prefix indicates plasma-calibrated reporting (Serum or Plasma) rather than whole blood. Note also the high proportion of abnormal flags (A) without L/H flags in test_outcome despite clearly quantitative values, confirming that abnormality flags alone should not trigger a qualitative mapping.

#### Group 216

Row 415 (pt-fvspio) represents flow-volume spirometry without physician interpretation (Virtaustilavuus-spirometria ilman lausuntoa), with 100% missing numeric values and no unit. In LOINC, spirometry orders that bundle multiple lung-function measurements (such as FVC, FEV1, and flow parameters) are modeled as panels without a specimen, such as Spirometry panel, whereas the Finnish qualifier ilman lausuntoa argues against an [Interpretation] concept. A minor ambiguity is whether the local system recorded any sub-results under separate analyte codes or attached a free-text/document result here, which cannot be seen from value_missing_p alone.

#### Group 217

All five rows in group 217 represent standard C-reactive protein (CRP) spelled out in Finnish without a national code LongName, distinguished only by specimen/fasting prefix (fs-, p-, s-) and presence or absence of units. Rows 418 and 420 have `evidence_level` = `name` and almost 100% missing numeric values, yet both carry reference ranges (~0-4 and ~0-10) consistent with mg/l (`[Mass/volume]`), illustrating that high missingness with N/A flags (row 418) reflects unextracted numeric results rather than a qualitative assay. A minor ambiguity in row 419 (`s-c-reaktiivinenproteiini`) is that its lower deciles reach 0.4 mg/l (suggesting a sensitive assay), though the ~5 mg/l reference upper limit and plain code name point to standard CRP rather than a high-sensitivity CRP method. For row 416 (`fs-`), it is worth noting whether LOINC actually carries a `--fasting` variant for CRP or if it collapses to plain `C reactive protein [Mass/volume] in Serum or Plasma` in candidate selection.

#### Group 218

Group 218 contains a single row, `c-reaktiivinenproteiini,vieritutkimus`, which clearly identifies C-reactive protein in mg/l (`[Mass/volume]`), with a detection floor at 5 mg/l and reference range 0-10 mg/l confirming a standard (non-high-sensitivity) assay. The main ambiguity is the specimen: `vieritutkimus` indicates a point-of-care test (commonly performed on whole or capillary blood in Finland, though often calibrated to plasma), while the test name omits any explicit specimen word or prefix. Providing information on whether Finnish POC CRP codes map to `Blood`, `Capillary blood`, `Serum or Plasma`, or `Serum, Plasma or Blood` in the target LOINC subset would help resolve this ambiguity.

#### Group 219

All four rows represent conjugated bilirubin (`p-bil-kj` and `s-bil-kj`, official Finnish name `Bilirubiinikonjugaatit`), which maps to `Bilirubin.conjugated [Moles/volume] in Serum or Plasma`. Two minor gotchas stand out in this group: first, LOINC distinguishes `Bilirubin.conjugated` from `Bilirubin.direct`, and while the Finnish name specifically denotes conjugated bilirubin, some local labs may use direct-reacting diazo methods under the same code, so the candidate-selection step should inspect both concepts. Second, rows 423 and 425 are labeled `evidence_level` = `name` because both `UNIT` and numeric `value_deciles` are missing, yet both rows still have `reference_ranges` (`[0,5]` / `[0.03,5.04]`) that unambiguously confirm `umol/l` (`[Moles/volume]`) rather than `mg/dL`; factoring `reference_ranges` into `evidence_level` would better reflect available quantity evidence. Finally, the `value_deciles` in rows 422 and 424 show a floor at 3 umol/l while the reference range starts near 0, reflecting censored low values (e.g., `<3`).

#### Group 220

Both rows represent `s-tymidk` (`S -Tymidiinikinaasi`, thymidine kinase). Row 426 has `u/l` and deciles consistent with enzymatic activity (`[Enzymatic activity/volume]`), while row 427 lacks a unit and value deciles (`evidence_level` = `name`), though it still carries matching reference ranges (`[,8]`) and the analyte name itself indicates an enzyme ordinarily measured by enzymatic activity. One minor ambiguity is whether LOINC models thymidine kinase strictly `in Serum` rather than `in Serum or Plasma`, as well as whether mass concentration assays (e.g., `ug/l`) could ever share this code without a unit in row 427.

#### Group 221

Both rows share the Finnish code `tromboplastiiniaika,inr-tulostus` (thromboplastin time, INR reporting), which lacks an explicit specimen prefix (`P-` vs `B-`) in the `TEST_NAME` string. Without a specimen indicator, it is ambiguous whether the source is routine citrated plasma (`Platelet poor plasma`, typical for central lab P-TT-INR) or whole blood (`Blood`, typical for point-of-care testing), though the absence of `pikatesti` or `veri` favors plasma. Row 429 has `evidence_level` marked as `name` with 100% missing values and no unit, yet still carries `reference_ranges` (`AF[0.9,1.2] AM[0.92,1.23]`) confirming the INR scale; surfacing reference range availability in `evidence_level` or keeping specimen hints when mapped from local codes would reduce ambiguity.

#### Group 222

In group 222, both rows are `p-aptt` (`P -Tromboplastiiniaika, aktivoitu, partiaalinen`), which presents a classic specimen-granularity gap: Finnish `P` codes `Plasma`, whereas LOINC aPTT concepts usually specify `Platelet poor plasma` and often `by Coagulation assay` (and omit `[Time]` brackets). Row 431 has `evidence_level` `name` with missing unit and 100% missing numeric values (2% share), yet its `reference_ranges` (~25-35) match seconds just like row 430, showing that reference ranges could be surfaced as quantity evidence when units and deciles are absent. Also, both rows carry large `A` abnormality counts alongside `N`, `L`, and `H`, confirming that `A` flags occur frequently on continuous quantitative tests.

#### Group 223

Both rows represent `s-pinp` (serum procollagen type I N-terminal propeptide), a bone formation marker. Row 432 has clear `ug/l` units and numeric values matching the `[15,59]` reference range, confirming `[Mass/volume]`. Row 433 lacks a recorded unit and has 93.28% missing numeric values (likely text comments or unreported values in this extract), though it retains the exact same `[15,59]` reference range and is not a qualitative `-O` test, so `[Mass/volume]` remains the ordinary property. Note that LOINC may also distinguish total vs. intact PINP or use `Serum` instead of `Serum or Plasma`, which candidate selection should verify against the Finnish assay standard.

#### Group 224

Both rows represent point-of-care blood hemoglobin (hemoglobiini,pikatesti,veri) with deciles in the g/l range (87-156), clearly supporting [Mass/volume] in Blood even for row 435 where the unit is missing. The main ambiguity is whether the local qualifier pikatesti (point-of-care/rapid test) warrants a LOINC Method or simply maps to the plain Hemoglobin [Mass/volume] in Blood, since local systems often tag POC tests this way to distinguish them from central laboratory orders without specifying an analytical principle. Additionally, because the TEST_NAME is written as comma-separated full Finnish words rather than a standard national prefix-abbreviation code, LongName, analyte_meaning, and prefix_meaning are all empty.

#### Group 225

Row 436 (`b-hb-ief`, `B -Hemoglobiini, isoelektrinen fokusointi`) has `evidence_level` = `name` with 100% missing numeric values and `test_outcome` = `N[45]`, which fits a qualitative or interpretive text result rather than a single numeric concentration. The main ambiguity is whether LOINC models this assay as an interpretive single result (`Hemoglobin [Interpretation] in Blood by Isoelectric focusing`), a hemoglobin variant/type identification, or an overarching hemoglobinopathy panel when subcomponents (HbA, HbA2, HbF, variants) are reported under separate codes. Knowing whether sub-results are reported under separate test codes in the source data would help disambiguate single interpretive report vs. order panel.

#### Group 226

Row 437 (s-ribonukleoproteiini,nukleaarinen,vasta-aineet) has evidence_level 'name' with 100% missing values and no unit, though the reference range AF[,5] indicates a numeric cutoff (typically U/mL or kU/L, so [Units/volume] was chosen as the ordinary property for autoantibodies). Two minor ambiguities exist: Finnish 'vasta-aineet' does not specify immunoglobulin class (total Ab vs IgG, since many modern RNP assays measure IgG specifically), and LOINC uses both 'Ribonucleoprotein extractable nuclear Ab' and 'Ribonucleoprotein.U1 Ab' / 'Ribonucleoprotein Ab' depending on the assay specificity, so having the assay method or exact national code mapping (S-RNPAb) would help disambiguate.

#### Group 227

Group 227 contains a single truncated Finnish free-text code (`s-ribonukleoproteiinit,nukleaarinen,vasta-ainee`, missing the final `t` of `vasta-aineet` due to field-length truncation) with `evidence_level` = `name` and 100% missing values. The analyte and specimen are clear (nuclear ribonucleoprotein / RNP antibodies in serum), but without a unit, numeric distribution, or `-O` suffix, it is ambiguous whether this local code represents a quantitative `[Units/volume]`, `[Titer]`, or qualitative `[Presence]` assay, so the property brackets were omitted to let the downstream search retrieve all matching scales.

#### Group 228

Both codes in this group use a long Finnish descriptive string (plasmaproteiinia,raskauteenliittyvä) for pregnancy-associated plasma protein A (PAPP-A) instead of the standard national abbreviation (S-PAPP-A), which explains why LongName and analyte_meaning are empty. A minor parsing gotcha is that 'plasmaproteiini a' is concatenated into 'plasmaproteiinia', resembling a Finnish partitive singular inflection rather than protein subtype A. The unit mu/l (mU/l) and observed deciles (roughly 220 to 2100) clearly distinguish the raw concentration measurement ([Units/volume]) from the gestational-age-corrected multiple of the median (MoM). Row 439 omits the specimen prefix entirely while row 440 includes the S- (serum) prefix, though in LOINC routine immunoassays typically map to Serum or Plasma.

#### Group 229

Both rows share the descriptive Finnish name p-prostataspesifinenantigeeni,suhde, which lacks LongName and analyte_meaning entries despite matching the standard Finnish test P-PSA-Su (free-to-total PSA ratio); normalizing commas and compound spaces against the national code table would populate LongName automatically. An ambiguity in the raw text is that suhde (ratio) does not explicitly name free versus total PSA, requiring domain knowledge to select Prostate specific Ag.free/Prostate specific Ag.total rather than an unspecified ratio. Additionally, row 442 is labeled evidence_level = name because its unit and numeric values are missing, even though reference_ranges (AM[26,100]) still clearly indicates a percentage scale; surfacing reference range availability in evidence_level would help when units are absent.

#### Group 230

Group 230 contains two rows for p-ps-agv (P -Proteiini S, antigeeni, vapaa). Row 443 has unit % with deciles 65-131 and sex-specific reference ranges ~53-150, while row 444 lacks a unit but shows nearly identical deciles (56-125) and reference ranges (AF 54.62-132.63, AM 68.84-147.08), indicating both report % of normal (actual/normal). Two ambiguities arise when translating Finnish coagulation codes to LOINC: first, Finnish P- (Plasma) must be inferred as Platelet poor plasma for coagulation factors; second, LOINC represents free Protein S antigen in % as actual/normal (RelCnc) in some terms and [Units/volume] (ACnc) in others, while using by Immunoassay to separate antigen assays from functional coagulation assays. Including an explicit example of actual/normal (RelCnc) in the property table for coagulation % of normal would make this pattern clearer.

#### Group 231

Both rows carry the local code u-osmoie, which does not match the national table (LongName and analyte_meaning are empty) and appears to be a typo or mangled variant of U-Osmol (urine osmolality). Row 445 confirms osmolality via the unit mosm/kgh2o and typical urine values (284-721), while row 446 lacks a unit but shows the same magnitude distribution (402-944) and classic adult urine osmolality reference ranges (approx. 233-900 and 282-900). Adding fuzzy matching of TEST_NAME against the national Kuntaliitto abbreviation list (e.g. matching u-osmoie to U-Osmol) would help resolve corrupted local codes automatically.

#### Group 232

Both rows represent `u-osmole` (an alternate/non-standard spelling of the Finnish national code `U-Osmol`, urine osmolality), so `LongName` and `analyte_meaning` were empty because the `-e` suffix prevented an exact dictionary match. Row 447 has `mosm/kgh2o` with deciles 347-869 and reference ranges ~150-900, confirming osmolality (weight-based, mosm/kg H2O) rather than osmolarity. Row 448 lacks a unit and numeric values (`evidence_level` = `name`), though its identical `168-900` reference range also aligns with urine osmolality; LOINC Long Common Names omit the `[Osmolality]` property bracket for `Osmolality in Urine` (2695-5). Matching `u-osmole` to `U-Osmol` via fuzzy code lookup would populate `LongName`.

#### Group 233

Group 233 contains a single well-defined national code (`f-yersvi`, `F -Yersinia, viljely`) with `evidence_level` = `name` and 100% missing numeric values alongside `N`/`A` outcome flags, matching a qualitative stool culture. Note that `suffix_meaning` was empty even though `vi` (`viljely` = culture) is a standard suffix, so recognizing `-vi` without a hyphen would make suffix decoding more consistent; the main remaining ambiguity is whether LOINC models this as `Yersinia sp [Presence] in Stool by Organism specific culture` or an `identified` nominal term.

#### Group 234

The code s-estdio lacks LongName and analyte_meaning because it appears to be a truncated or misspelled variant of the Finnish national code S-Estdiol (Estradiol). Both rows show numeric deciles around 0.08 to 0.63 (with an adult male upper reference limit of 0.13 in row 450), which unambiguously correspond to nanomoles per liter rather than picomoles per liter or mass units, allowing [Moles/volume] to be assigned confidently even for the unitless row 451. Fuzzy matching of local test mnemonics against the national code table would help resolve simple truncations like estdio to estdiol automatically.

#### Group 235

This group splits cleanly between absolute blood eosinophil counts (`b-eosin`, rows 452-453) and eosinophil percentages of leukocytes (`eosin` and `l-eosin`, rows 454-457). A key gotcha is the Finnish `L-` (`Leukocyte`) prefix in `l-eosin`: in LOINC, the specimen remains `Blood`, while `L-` denotes the denominator (`Eosinophils/100 leukocytes in Blood`). Two data anomalies stood out: row 455 (`eosin`) is labeled `evidence_level = name` with empty `value_deciles` despite `value_missing_p = 9.7` across 495 records, and rows 453, 455, and 457 carry helpful `reference_ranges` (`[0.03,0.44]` vs `[1,6]`/`[1,5.04]`) even when `UNIT` and `value_deciles` are absent. Additionally, row 452 shows `N[8];A[5579]` flags instead of `L`/`H` for a clearly quantitative test.

#### Group 236

All three rows represent the same Finnish code s-hepsid (S -Hepsidiini, serum hepcidin). Row 458 has unit mmol/l (1% unit_share), which is almost certainly a data-entry typo for nmol/l given the physiological concentration of hepcidin, though both map to [Moles/volume]. Row 460 is labeled evidence_level 'name' and lacks a unit and deciles, yet it does carry its own reference range AF[0.5,11.73], which matches nmol/l ([Moles/volume]) rather than mass concentration; surfacing reference_ranges in evidence_level or a dedicated flag would make that distinction clearer. A minor ambiguity for the next step is whether LOINC models this assay as general 'Hepcidin' or specifically 'Hepcidin-25', and whether the system is 'Serum' or 'Serum or Plasma'.

#### Group 237

Group 237 contains only a single row (`u-buprect`, U -Buprenorfiini, varmistus) with `evidence_level` = `name`, no unit, and 100% missing numeric values. The Finnish term `varmistus` and `-ct` suffix clearly identify a confirmatory urine drug test (`by Confirmatory method`), but the lack of units or numeric values leaves ambiguity between qualitative reporting (`[Presence]`), quantitative concentration (`[Mass/volume]`), or a confirmation panel including norbuprenorphine; having sample text results or units would disambiguate this.

#### Group 238

All three rows share the same national code `s-bupre` (`S -Buprenorfiini`), where `ng/ml` and `ug/l` are equivalent mass concentration units (`[Mass/volume]`). For row 464 (`evidence_level` = `name`, `value_missing_p` = 84.96%), the missing unit and high missing-value rate could tempt one toward a qualitative `[Presence]` guess, but the code lacks the `-O` suffix and `S -Buprenorfiini` is the quantitative serum assay (confirming the need to rely on the code rather than `value_missing_p`). One minor ambiguity in LOINC is whether `S -Bupre` also includes metabolites (e.g., norbuprenorphine) or uses `Serum` versus `Serum or Plasma`; including `value_deciles` or `reference_ranges` when available, or checking whether Finland's Kuntaliitto `S -Bupre` specification includes norbuprenorphine, would help disambiguate parent drug vs. parent+metabolite concepts.

#### Group 239

This single-row group (`u-bupre-o`, `U -Buprenorfiini (kval)`) has clear evidence for component (Buprenorphine), system (Urine), and qualitative property (`[Presence]`, supported by `-O`, `(kval)`, 100% missing numeric values, and `N`/`A` outcome flags). The main ambiguity is method: Finnish qualitative urine drug codes without `-Ps`/`-Ss` or confirmation suffixes may represent either an immunoassay screen (`by Screen method`) or a generic qualitative presence test (`Buprenorphine [Presence] in Urine`), so omitting the unstated method avoids over-constraining the search.

#### Group 240

This single-row group (`li-beeta-amyloidi42proteiini,likvor` in `ng/l`) is straightforward to interpret: both the `li-` prefix and the Finnish suffix `,likvor` confirm cerebrospinal fluid (`Cerebral spinal fluid` in LOINC), and `beeta-amyloidi42proteiini` maps directly to `Amyloid beta 42 peptide` with `[Mass/volume]` from `ng/l`. The only minor ambiguity is LOINC's exact component naming (`Amyloid beta 42 peptide` vs. `Beta amyloid 42`) and whether a specific immunoassay method exists in the target LOINC terms, though no method is stated in the local code. Having `value_deciles` or `reference_ranges` populated even when `value_missing_p` is 0 would help verify the unit magnitude, though `ng/l` is clinically standard for CSF Aβ42.

#### Group 241

Both rows represent the same CSF Alzheimer biomarker (`li-bam42`, `Li-Beeta-amyloidi 42 proteiini`). Row 467 carries `ng/l` explicitly while row 468 lacks a unit (`77.11%` missing values), yet its numeric deciles (`302` to `1095`) and reference cutoffs (`~594-599`) match the `ng/l` (`pg/ml`) mass concentration scale rather than a molar unit, supporting `[Mass/volume]` for both. A minor ambiguity in LOINC phrasing is whether the component uses `Amyloid beta 42 peptide` or `Beta-amyloid 42`, and whether a specific immunoassay method is attached in LOINC, though none is indicated in the Finnish code or name.

#### Group 242

This group consists of two local Finnish variants for total vitamin B12 (`b12-vitamiini` without a specimen prefix and `s-b12-vitamiini` with the `S` serum prefix), each appearing with `pmol/l` and with an empty unit. The `b12-vitamiini` rows lack an explicit specimen prefix in the code string, so `Serum or Plasma` is inferred from clinical routine, and the two `evidence_level=name` rows (470 and 472) rely on the analyte's standard SI property (`[Moles/volume]`) rather than borrowing units from their sibling rows. One minor ambiguity in Finnish local codes is whether `b12-vitamiini` could occasionally represent active B12 (holotranscobalamin, `S-B12-TC2`), though the reference ranges in rows 469 and 471 (roughly 145-655 pmol/l) confirm these are total vitamin B12 rather than holotranscobalamin (which typically ranges around 35-150 pmol/l).

#### Group 243

The single row `s-b12-vitamiini(ko)` has an unparsed local suffix `(ko)`, likely denoting *kokonais* (total) vitamin B12 to distinguish it from active holotranscobalamin (`B12-TC2`). Although `value_deciles` are absent (`evidence_level` is `name+unit`), the `pmol/l` unit together with the reference range (~150–660 pmol/l) confirms total serum cobalamin rather than holotranscobalamin. Including a short lookup of common local parenthetical qualifiers like `(ko)` would reduce ambiguity.

#### Group 244

All four rows represent urine albumin-to-creatinine ratio (U-AlbKre and nU-AlbKre) measured in mg/mmol (`[Mass/Moles]`), confirmed even on the rows without a unit (475 and 477) by their own reference ranges around 0-3 (characteristic of mg/mmol rather than mg/g). Two minor ambiguities exist: first, `nu-albkre` specifies night/first-morning urine (`nU`), which LOINC typically collapses into `Urine` for spot ratios rather than a distinct timed urine system; second, LOINC has historically shifted between `Microalbumin/Creatinine` and `Albumin/Creatinine` (and uses `[Mass/Moles]` or `[Mass/mole]` for mg/mmol), which downstream candidate selection will resolve.

#### Group 245

Both rows share the truncated Finnish test name `b12-vitamiini,transkobalamiiniii:eens` (from "B12-vitamiini, transkobalamiini II:een sitoutunut", corresponding to national code `S-B12-TC2` / holotranscobalamin). Two main issues arose: (1) truncation of `TEST_NAME` at 36 characters cut off "sitoutunut" and omitted any specimen prefix, requiring reliance on Finnish naming conventions and LOINC's default `Serum or Plasma` system; (2) row 479 lacks a unit and values (with only `N[22]` abnormality flags), though holotranscobalamin is ordinarily reported in substance concentration (`[Moles/volume]`). Knowing whether a Finnish code's LOINC target uses `Holotranscobalamin` versus a qualified `Cobalamin (Vitamin B12)` component—or surfacing the truncated tail of `TEST_NAME` if available in source metadata—would reduce ambiguity.

#### Group 246

All three rows in group 246 represent IGH (immunoglobulin heavy chain) gene rearrangement DNA tests (`-igh-d`) across different specimens (blood, bone marrow, tissue), all with `evidence_level = name` and 100% missing numeric values. The main ambiguity is LOINC's exact granularity for these molecular pathology terms: LOINC frequently groups specimen types (e.g., `Blood or Tissue`) or uses `[Interpretation]` / nominal reporting instead of `[Presence]`, and may omit or specify `by Molecular genetics method` (versus PCR/Southern blot). Having the unstructured text results or assay method (e.g., PCR clonality vs. sequencing) from the source records would clarify whether `[Presence]` or `[Interpretation]` and `by Molecular genetics method` vs. a more specific method is expected.

#### Group 247

This group is clean and consistent, covering Immunoglobulin M across cerebrospinal fluid (`li-igm`) and serum/plasma (`p-igm`, `s-igm`, and unprefixed `igm`). Two minor ambiguities appear: (1) row 483 (`igm`) lacks a specimen prefix and value distribution, so assuming `Serum or Plasma` based on the `g/l` unit is the safest query though it could theoretically represent another `g/l` fluid or unspecified specimen; (2) the Finnish system splits `P-IgM` and `S-IgM`, which map to the combined LOINC `Serum or Plasma` system unless a narrower specimen-specific concept is required. Also, row 486 has `evidence_level`=`name` (100% missing numeric values) yet still carries reference ranges (`AF[0.47,2.84]`) that confirm the `[Mass/volume]` (`g/l`) scale.

#### Group 248

This group is clean and unambiguous: all six rows represent Beta-2-microglobulin (`b2miglo`) across three specimens (CSF `li-`, serum `s-`, and spot urine `u-`). Two minor observations: (1) row 493 (`u-b2miglo` in `ug/l`, 3% share, `n=6`) has `value_missing_p=0` yet no `value_deciles` are shown—likely because `n=6` is below the decile reporting threshold, which makes it harder to verify whether `ug/l` is a genuine unit variant or a unit-entry error for `mg/l`, though both map to `[Mass/volume]`; (2) rows 490 and 491 carry the `S-` prefix (`Serum`), where LOINC typically prefers the broader `Serum or Plasma` system for routine immunoassay chemistry.

#### Group 249

This group highlights a few data quirks. First, row 495 (`b-hba1c`, `%`) has observed deciles `[5.3..8.5]` consistent with NGSP `%`, yet its `reference_ranges` (`AF[10.06,19.64]`, `AM[6.82,12.35]`) do not match either `%` or `mmol/mol` reference intervals, likely due to a mix-up or partial conversion across source labs. Second, row 497 has `evidence_level` = `name` (`UNIT` and `value_deciles` missing), yet its `reference_ranges` (`~20-42`) clearly indicate the IFCC `mmol/mol` scale rather than `%`, showing that `reference_ranges` can still disambiguate the unit when `UNIT` and `value_deciles` are empty. Finally, `cb-hba1c` (row 498) explicitly specifies capillary blood, unlike `b-hba1c`, so preserving `in Capillary blood` avoids conflating it with venous/whole-blood HbA1c.

#### Group 250

Group 250 has a single well-evidenced row (`vb-methemoglobiini`, `%`, deciles 0.3–1.0, reference range `[0,1]`). Although `LongName` and `analyte_meaning` are empty, `vb-` clearly resolves to venous blood (`Blood venous` in LOINC) and `methemoglobiini` to Methemoglobin/Hemoglobin.total. The only minor ambiguity is whether LOINC omits the property brackets for this hemoglobin fraction (`Methemoglobin/Hemoglobin.total in Blood venous`) versus including `[Mass Fraction]` or `[Molar fraction]` depending on the underlying LOINC property (MFr vs SFr), though standard LOINC naming for percentage hemoglobin fractions omits brackets.

#### Group 251

Both rows map to phosphorylated tau protein in cerebrospinal fluid (`Li-Fosfo-tau proteiini`) measured as mass concentration (`[Mass/volume]`). Row 501 is missing its unit and has high missingness (75.7%), yet its reference ranges (`[0,58.24]` and `[0,60.55]`) and value distribution (`30` to `124`) match `ng/l` (equivalent to `pg/ml`). Two minor ambiguities exist: (1) the code and Finnish `LongName` do not specify the phosphorylation site (commonly Thr181 in clinical routine, though generic vs. 181-specific LOINC terms exist), so the plainest generic component is used; and (2) row 501 shows noticeably higher deciles than row 500 despite similar upper reference limits, suggesting site-level assay differences or selective numeric reporting where units were omitted.

#### Group 252

This group is straightforward: all four rows are Finnish national codes for Cystatin C (`P -Kystatiini C` and `S -Kystatiini C`), which map to LOINC's combined `Serum or Plasma` system. Rows 503 and 505 lack a recorded unit, but row 505's deciles (0.94–3.0) and both rows' upper reference bounds (~1.1–1.4) align with `mg/l` (`[Mass/volume]`). One small data quirk is that rows 502 and 503 show reference range lower bounds of `0` or `0.02`, likely due to missing lower limits in some source lab reference tables being recorded as zero, though this does not create ambiguity for the mapping.

#### Group 253

Both rows represent `p-pc` (`P -Proteiini C`), with row 506 explicitly carrying `%` and row 507 lacking a unit (`name+values`) but having an identical value distribution (~82-154) and reference range (~73-131) indicating `%` of normal activity. The main ambiguity in LOINC mapping for `P -Proteiini C` is that LOINC often assigns coagulation factor and Protein C assays to `Platelet poor plasma` (and distinguishes chromogenic vs. coagulation assay methods), whereas the Finnish code `P-PC` only specifies `Plasma` and no method; additionally, Protein C antigen vs. activity cannot be distinguished from the code name alone beyond the `%` activity scale (`actual/normal`).

#### Group 254

This single-row group (`s-osteoca`, `S -Osteokalsiini` in `ug/l`) is straightforward to map to `Osteocalcin [Mass/volume] in Serum or Plasma`. The only minor ambiguity is whether the real LOINC concept specifies `Serum or Plasma` versus `Serum` alone, and whether intact vs. total/N-MID osteocalcin fragments are distinguished in the Finnish assay since `value_deciles` and `reference_ranges` are absent despite `value_missing_p` being 0.

#### Group 255

Both rows represent `s-teofy` (`S -Teofylliini`, theophylline), differing only by unit (`mg/l` vs `umol/l`). For row 510 (`umol/l`, 77% share), the value deciles (20-84) and reference ranges (~29-103) clearly confirm molar concentration, as the therapeutic mass range of 5-20 mg/l converts to roughly 28-111 umol/l. Row 509 (`mg/l`, 1% share) has `evidence_level` `name+unit` with `value_missing_p` 0 yet empty `value_deciles` and `reference_ranges` (likely suppressed due to small n=10); because a 1% unit share often reflects a data-entry error when the dominant unit is `umol/l`, having the raw value range or min/max for small-n rows would help distinguish a genuine mass-concentration subset from a mislabeled molar result.

#### Group 256

The main ambiguity in row 511 (`p-troponiinit`) is that lowercasing and removing spaces turns Finnish "Troponiini T" into `troponiinit`, which looks like the Finnish plural "troponiinit" (troponins) when `LongName` and `analyte_meaning` are empty. However, the `ng/l` unit, lowest decile of 8, and nearly identical adult female and male upper reference limits around 14.3 ng/L (`AF[0,14.34] AM[0,14.31]`) clearly identify a high-sensitivity cardiac troponin T assay rather than troponin I (which has sex-differentiated cutoffs) or a non-hs assay. Having a space-preserving normalized name or matching against Kuntaliitto synonyms would avoid the `troponiini t` vs plural `troponiinit` collision.

#### Group 257

This group is clean and homogeneous, covering plasma (`p-tsh`), serum (`s-tsh`), and umbilical cord serum (`us-tsh`) thyrotropin measurements. Main observations: (1) Several low-share unit variants reflect minor entry/OCR errors rather than distinct quantities—`mlu/l` (rows 513, 518, likely `mIU/l` misread as `mlU/l`) and `u/l` (row 519, `0%` share with deciles `[0.46, ..., 3.74]` identical to `mU/l` rather than 1000x different). (2) Rows 515 and 520 have `evidence_level = name` and `value_missing_p = 100`, yet still carry reference ranges (`AF[0.39,4.26]`, `AF[0.43,4.03]`) consistent with `[Units/volume]`. (3) For `us-tsh` (rows 521-522, `uS-Tyreotropiini`), Finnish coding specifies umbilical cord serum (`Umbilical (blood) serum`), which has visibly higher neonatal values (`[3.6, ..., 17]` mU/L); LOINC typically represents cord specimens as `in Cord blood` rather than `in Cord serum`, which could cause a slight system mismatch when selecting between `Cord blood` and `Serum or Plasma` candidates if `Cord serum` does not exist in LOINC.

#### Group 258

Group 258 contains a single unambiguous row (row_id 523, s-t4, S -Tyroksiini in nmol/l). With no -V (free) suffix and nmol/l units, it maps cleanly to total Thyroxine (T4) [Moles/volume] in Serum or Plasma. Although value_missing_p is 0, value_deciles and reference_ranges are missing, likely due to the small sample size (n=8), though the unit and national LongName leave no ambiguity.

#### Group 259

Both rows carry the Finnish local code `hdl/kol` (HDL cholesterol to total cholesterol) with no specimen prefix or fasting indicator, so `Serum or Plasma` is assumed as the standard chemistry specimen. Row 524 clearly represents a percentage (`%`, deciles 21-47), which corresponds to a fraction property (`MFr`/`SFr`, where LOINC omits the bracketed property in the Long Common Name). Row 525 has only `evidence_level` = `name` with 100% missing values, so it is ambiguous whether its underlying records were reported as a percentage or a plain ratio, though omitting brackets still targets the `Cholesterol in HDL/Cholesterol.total` LOINC family effectively.

#### Group 260

Both rows share the unprefixed local code `hdl/kol.` with empty `LongName`, `analyte_meaning`, and `prefix_meaning` fields, so the specimen (`Serum or Plasma`) had to be inferred from standard Finnish lipid chemistry practice. In row 526, the `%` unit and deciles (23 to 50) confirm a percentage fraction of total cholesterol rather than a decimal ratio, whereas row 527 (`evidence_level=name`, 1% share, 100% missing values) has no unit or numeric evidence to distinguish between a percentage fraction and a `[Molar ratio]` or `[Mass Ratio]`. Expanding Finnish mnemonic parsing for slash-delimited ratios (`kol.` for cholesterol) and missing specimen prefixes would reduce ambiguity here.

#### Group 261

Row 528 (`fl-gyn-hoi`) is highly ambiguous because neither `LongName` nor `analyte_meaning` is populated, there are no units or numeric values (`value_missing_p` = 100), and only the `Fl-` prefix (vaginal discharge / `Vaginal fluid`) plus `N[54]` outcome flags are present. The segments `gyn` (gynecologic) and `hoi` (likely Finnish *hoito* for treatment/follow-up or *hoitaja* for nurse) do not identify a specific analyte or method, so it is uncertain whether this represents a genuine vaginal fluid microscopy/cytology test or an administrative/treatment-related code. A generic `Vaginal fluid` microscopic observation query was chosen to anchor the search on the known specimen so the selection step can evaluate real candidates or decline.

#### Group 262

Group 262 consists of a single code, pt-ekghoi, which has no LongName, no analyte_meaning, no units, and 100% missing numeric values, leaving only the test name, Patient prefix, and N[89] abnormality flags. While ekg clearly identifies an electrocardiogram, the trailing hoi is an unrecognized local suffix (possibly indicating a ward, care-unit, or nurse-recorded ECG, Finnish hoito/hoitaja) that does not specify lead count, challenge, or whether multiple numeric intervals are bundled. Because neither a panel structure nor a specific lead count is stated, the plainest general LOINC name (EKG study) was used rather than assuming a 12 lead EKG panel or EKG impression; including sample free-text results or local system code descriptions would resolve what hoi denotes.

#### Group 263

Both rows share the local code p-lakthoi without LongName or analyte_meaning entries. The prefix p- indicates plasma, lakt clearly abbreviates lactate (laktaatti), and the trailing hoi appears to be a local qualifier (likely hoitoyksikkö / care unit or point-of-care testing), which does not specify a distinct LOINC method. Row 530 provides mmol/l directly and row 531 shows deciles from 0.75 to 2.56, matching physiological plasma lactate in mmol/l and confirming [Moles/volume] for both. Having local suffix definitions (such as hoi) or specimen-specific blood gas vs. central lab metadata would clarify whether a narrow Plasma or point-of-care concept is warranted.

#### Group 264

All five rows in group 264 represent serum or plasma cortisol (`korsol`), where `p-korsol` and `s-korsol` map cleanly to `Cortisol [Moles/volume] in Serum or Plasma`. Two minor gotchas stand out: first, `fs-korsol` (row 532) is not in the national `LongName` table, so `analyte_meaning` returned both `Kortisoli` and `Syljen kortisoli`, whereas the `fs-` prefix clearly specifies fasting serum (`--fasting`), assuming LOINC contains a `--fasting` variant rather than only baseline or time-of-day variants for cortisol. Second, rows 534 and 536 have `evidence_level` labeled `name` with `value_missing_p` = 100 and empty `UNIT`, yet they still carry numeric `reference_ranges` around 140-650 that confirm molar concentration (`nmol/l`), so noting reference range availability in `evidence_level` would make that column more accurate. Also, because cortisol exhibits strong diurnal variation (morning vs. afternoon reference ranges), it is ambiguous from `p-korsol` and `s-korsol` alone whether labs mix morning and untimed draws under the same code.

#### Group 265

Both rows represent `sa-korsol` (`Sa-Syljen kortisoli`, salivary cortisol). Row 537 explicitly reports `nmol/l`, matching `Cortisol [Moles/volume] in Saliva`. Row 538 lacks a unit (`name+values`) and has high missingness (`value_missing_p` 82.65%), likely because qualitative comments or sampling-time notes were stored instead of numbers in some extracts, or missing numeric entries; however, the code itself is not qualitative, and its observed numeric deciles (`0.5` to `5.6`) and reference ranges (`[0,3]`) match the `nmol/l` scale (whereas mass concentration in `ug/l` or `ng/ml` would sit ~2.75x lower). One minor ambiguity in LOINC is whether salivary cortisol specifies `--evening` / `--midnight` collection timing, since the reference upper limit of `3 nmol/l` is typical for late-night salivary cortisol, though the Finnish code `sa-korsol` itself does not specify collection time.

#### Group 266

Both rows represent `l-myelos` (Finnish leukocyte differential fraction for myelocytes), where `prefix_meaning` is decoded as `Leukocyte` (`L-`) indicating the denominator (`Myelocytes/100 leukocytes`) while the LOINC system is `Blood`. Row 539 carries `%` with small integer deciles (`0-4`) and `[0,0]` reference ranges, while row 540 has no unit and 99.64% missing numeric values, though its remaining numeric deciles (`0-2`), `[0,0]` reference ranges, and `H` flags point to the same quantitative percentage concept. Key ambiguities here are the missing `LongName` and `analyte_meaning`, the high rate of non-numeric or missing values in the unitless row (likely text entries or omitted units in Kanta), and whether local practice uses manual microscopy (`by Manual count`) versus automated differential, which cannot be resolved from `TEST_NAME` alone.

#### Group 267

Both rows represent S-MeOH (S -Metanoli, serum methanol). Row 541 carries mmol/l, giving [Moles/volume], while row 542 (93% of records) has no unit and 100% missing numeric values with only N abnormality flags. Because S-MeOH lacks a qualitative -O suffix, it cannot be assumed qualitative, yet without a unit or values the property could be molar, mass concentration, or presence depending on whether local labs used it quantitatively or as a screen; leaving the property brackets off in row 542 avoids committing to an unverified scale.

#### Group 268

Both rows represent Finnish code `p-mypa` (`P -Mykofenolihappo`, mycophenolic acid in plasma). Potential ambiguities are: (1) LOINC component spelling (`Mycophenolate` vs `Mycophenolic acid`), (2) whether LOINC distinguishes `Serum or Plasma` vs `Plasma`, and (3) whether clinical ordering includes trough/peak timing not encoded in `p-mypa` (as opposed to timed codes like `P-Mypa-0`). Row 543 confirms mass concentration (`mg/l`, deciles 0.63 to 6.29 consistent with therapeutic plasma levels), while row 544 lacks unit and value deciles (76.52% missing values) and relies on the ordinary quantitative form of the analyte.

#### Group 269

This single-row group (`konediffi,lym`) is an informal local Finnish name rather than a standard national code: `konediffi` means automated leukocyte differential (`kone` = machine/automated, `diffi` = differential) and `lym` means lymphocytes. The `%` unit and deciles (`16` to `42`) confirm a blood lymphocyte percentage, even though `Blood` is implicit rather than carried by a specimen prefix, and `konediffi` justifies adding `by Automated count`. No major ambiguity here, though recognizing informal Finnish compound terms (`konediffi`) would be easier if local panel/method words were included in a synonym lookup.

#### Group 270

Row 546 (`konediffi,neuttot`) is a local compound name combining the method/panel context (`konediffi`, Finnish slang for automated leukocyte differential) with the specific sub-analyte (`neuttot`, total/absolute neutrophils). Although no specimen prefix or `LongName` is present, the unit `e9/l` and deciles (2.1-7.1) unambiguously confirm an absolute neutrophil count in blood, and `konediffi` explicitly calls for `by Automated count`. One minor ambiguity is whether LOINC distinguishes automated count from automated count with manual review, though plain `by Automated count` is standard.

#### Group 271

`b-kdiffi,mono` is a local code for monocytes from an automated leukocyte differential count (*koneellinen erittelylaskenta*, `kdiffi`), where `b-` denotes Blood and `kdiffi` indicates `by Automated count`. Row 547 has unit `%` with deciles 6.2-11.6 and reference range 4-12, matching `Monocytes/100 leukocytes in Blood by Automated count`. Row 548 has `evidence_level = name` with no unit or numeric values; since automated differentials may report either percentages or absolute counts (`#/volume`), no property was invented from the sibling row (`Monocytes in Blood by Automated count`). Including common Finnish local sub-code abbreviations like `kdiffi` in `analyte_meaning` would help disambiguate percentage versus absolute count rows when units are missing.

#### Group 272

The single code `b-diffi,l-eos` concatenates the order/panel abbreviation (`b-diffi`, blood leukocyte differential) with the specific sub-component (`l-eos`, leukocyte eosinophils), which caused `LongName` and `analyte_meaning` to remain empty. Pre-splitting comma-joined `TEST_NAME` strings before matching against the national code table would resolve `l-eos` directly. Because the integer `%` deciles `[0, 0, 0, 1, 1, 2, 2, 3, 5]` could come from either a manual differential or rounded automated counts and `b-diffi` does not explicitly specify a method, omitting `by Manual count` or `by Automated count` aims at the plain concept so the next step can review all method variants.

#### Group 273

Row 550 (`b-diffi-kd`) has `evidence_level` = `name` with 100% missing numeric values and no `LongName`, `analyte_meaning`, or `suffix_meaning`. In Finnish laboratory terminology, `B-Diffi` is the leukocyte differential count (`WBC Differential panel - Blood`), which explains why numeric values are 100% missing at the order/panel level while `test_outcome` reports `N[113]`. The main ambiguity is the unrecognized `-kd` suffix: it may represent a local abbreviation such as *koneellinen diffi* (automated differential), or another local qualifier, so omitting a method qualifier from the query avoids steering the search away from the right LOINC differential panel term. Having local suffix expansions or linked child test codes for panel rows would resolve whether a specific method (`by Automated count` vs unspecified) applies.

#### Group 274

Group 274 is a clean set of potassium (Kalium) measurements across arterial blood, capillary blood, plasma, fasting plasma, serum, spot urine, and 24-hour urine. A subtle detail is row 557 (p-k, labeled evidence_level 'name' with 100% missing values), which still carries numeric reference ranges [3.44, 4.81] confirming [Moles/volume], showing that reference ranges can establish the property even when numeric values and units are absent. Another potential pitfall is row 555 (fp-k), where LOINC may represent fasting plasma potassium either via the '--fasting' challenge qualifier on Serum or Plasma or simply map it to the standard Serum or Plasma potassium term if no distinct fasting LOINC term exists in the vocabulary. For du-k (row 553 vs 554), unit_share is only 1% for mmol/24h and 28% for missing unit, meaning other unit variants (likely mmol/d) were grouped elsewhere; having the dominant unit or reminding that 'd' vs '24h' splits the same 24-hour collection across groups would clarify why unit_share sums to less than 100%.

#### Group 275

This group covers total calcium across 24-hour urine (du-ca), fasting plasma/serum (fp-ca, fs-ca), non-fasting plasma/serum (p-ca, s-ca), and spot urine (u-ca). Two data-quality patterns stood out: (1) du-ca row 562 originally arrived with unit 'mmol' instead of 'mmol/24h' (88% share), which was already normalized in UNIT; and (2) s-ca row 570 (n=13, 0% unit_share) has UNIT 'g/l' with no deciles or reference ranges, which under the name+unit rule yields [Mass/volume] even though a 0% share mass unit for Finnish serum calcium is almost certainly a local unit-entry error for mmol/l (especially since value_missing_p is 0, meaning numeric values exist in the source but deciles were omitted due to small n). Including deciles or min/max even for small n (e.g. n=13) would resolve whether row 570's values are around 2.3 (mmol/l) or 0.09 (g/l). Also, rows 564, 566, and 569 are marked evidence_level='name' despite having clear reference_ranges consistent with mmol/24h and mmol/l, which confirm the property alongside standard Finnish reporting.

#### Group 276

Both rows represent S-Litium (serum lithium), with row 574 providing mmol/l and therapeutic-range values (0.4-1.0) and row 575 having no unit or numeric values (evidence_level=name) while still carrying the 0.49-1.2 reference range consistent with mmol/l. A minor ambiguity is whether routine lithium assays map to the plain concept or a trough-timed concept, as s-li does not encode sampling timing, and whether the S- prefix warrants Serum or Plasma versus Serum alone.

#### Group 277

A systematic data issue in this group is the false-positive `suffix_meaning` of "Native preparation" on all 11 rows: the suffix parser matched the analyte abbreviation `-na` (Natrium/Sodium) as if it were the Finnish `-Na` suffix, leaving no analyte if stripped. Improving the parser to check whether a candidate suffix actually leaves a valid analyte stem (or skipping suffix decoding when the full code matches `LongName`) would eliminate this misleading hint. For `fp-na` (rows 579–580), the `fP-` prefix indicates fasting plasma, so `--fasting` is included per the LOINC naming convention, though in practice LOINC may only have the non-fasting `Sodium [Moles/volume] in Serum or Plasma` concept and the downstream selector should allow falling back to it. Row 577 (`du-na`) illustrates helpful unit normalization where `mmol` was corrected to `mmol/24h` matching the 24-hour urine collection values (77–274), while rows 582, 584, and 586 lack units in `UNIT` yet still provide reference ranges or decile magnitudes that unambiguously confirm `[Moles/volume]`.

#### Group 278

Row 587 (`b-trombos`) is a straightforward local variant of the Finnish national code `B-Trom` (blood platelets / trombosyytit), strongly confirmed by the unit `e9/l`, deciles (169-345), and reference ranges (150-360). Although `LongName` and `analyte_meaning` were empty because the abbreviation is truncated slightly differently than `B-Trom`, the Finnish root is unambiguous; the only minor ambiguity for LOINC selection is whether the downstream step should pick the methodless `Platelets [#/volume] in Blood` or `by Automated count`, which cannot be told from the code text alone.

#### Group 279

Both rows represent the Finnish code `b-everoli` (`B -Everolimuusi`), measuring blood everolimus levels. Row 588 provides `ug/l` (`[Mass/volume]`), while row 589 has `evidence_level` `name` with no unit or values (47.83% missing values, no deciles reported). An ambiguity with immunosuppressant therapeutic drug monitoring in LOINC is whether terms specify `--trough` or a method such as LC/MS/MS, neither of which is indicated in the Finnish code; keeping the plainest LOINC name (`Everolimus [Mass/volume] in Blood`) avoids over-specifying and ensures the candidate list includes the plain concept. Having `value_deciles` populated when `value_missing_p` is under 100% (as in row 588 where `value_missing_p` is 0, and row 589 where it is 47.83%) would help verify expected concentration scales.

#### Group 280

Both rows represent `b-tacro` (`B -Tacrolimus`). Row 590 has `ug/l` with deciles (4.5 to 11.6) and reference ranges `[5,15]`, directly supporting `Tacrolimus [Mass/volume] in Blood`. Row 591 lacks `UNIT` and `value_deciles` (`evidence_level` = `name`, `value_missing_p` = 100), but still carries the same `[5,15]` reference ranges and tacrolimus TDM is ordinarily mass concentration, so it takes the same name. One minor ambiguity is whether `B -Tacrolimus` in practice implies a trough level (`--trough`), though following the rule not to invent unstated qualifiers keeps it to the plain `Tacrolimus [Mass/volume] in Blood`. Notice also that `evidence_level` ignores `reference_ranges`, which are populated on row 591 despite being labeled `name`.

#### Group 281

All three codes have the truncated Finnish analyte `tilavu` (`tilavuus`, volume) with `analyte_meaning` and `LongName` empty, so recognizing the truncation was essential. For `cu-tilavu` (`cU`, collected/timed urine of unspecified duration), LOINC typically models urine volume without a fixed collection period as `Volume of Urine` (or with an unspecified time modifier), whereas `du-tilavu` (`dU`) maps cleanly to `Volume of 24 hour Urine` (supported by deciles 1200-3200 ml in row 593). Note also that LOINC omits the redundant `[Volume]` property bracket in `Volume of ...` names. Adding `tilavu` -> `Tilavuus` to the analyte lookup table would help disambiguate similar truncated codes.

#### Group 282

Both rows use the local Finnish code `s-tygl-va`, where `tygl` stands for thyroglobulin (`tyreoglobuliini`) and `-va` is the Finnish abbreviation for antibodies (`vasta-aineet`, equivalent to the national `-Ab` suffix). Because `-va` was not recognized by the suffix decoder, `suffix_meaning`, `analyte_meaning`, and `LongName` were all empty; adding `-va` -> Antibodies to the suffix mapping table would improve future runs. In row 596 (`evidence_level` = `name`, `value_missing_p` = 99.67%), the lack of numeric values could mislead one toward `[Presence]`, but the presence of numeric upper reference limits (`AF[,40.04] AM[,40]`) and the absence of a qualitative `-O` suffix confirm it is a quantitative antibody measurement ordinarily reported in `[Units/volume]`.

#### Group 283

This single-row group (`fp-kolhdl`) is a straightforward non-hyphenated variant of the standard Finnish code `fP-Kol-HDL` (fasting plasma HDL cholesterol), strongly corroborated by `mmol/l` units, deciles (0.97-2.12), and >=1 reference ranges. No major ambiguity in the analyte or property; the only potential LOINC nuance is whether a `--fasting` qualified term exists in LOINC for HDL cholesterol or if the downstream selector should fall back to the unqualified `Cholesterol.in HDL [Moles/volume] in Serum or Plasma`, since the `fP` prefix specifies fasting in the order.

#### Group 284

The code s-kipa is a single-row group with no LongName, no unit, and 100% missing numeric values, with 600 normal flags (N[600]). In Finnish primary care and occupational health lab systems, local -pa abbreviations denote test packages (paketti), and S-KiPa stands for kilpirauhaspaketti (thyroid panel, typically S-TSH and S-T4-V), which also explains why 100% of numeric values are missing on the order-level row across 39,615 records. However, local package codes can vary in exact composition across laboratories (some may include T3 or thyroid antibodies), and having linked child/component codes or Finnish local code descriptions from the source systems would remove ambiguity about whether S-KiPa is strictly TSH + Free T4 or a broader thyroid panel.

#### Group 285

Both rows use the bare Finnish word `koivu` (birch) with no specimen prefix, analyte suffix, or `LongName`. Only the numeric magnitudes and the classic 0.35 cutoff in row 600's reference ranges (`AF[0,0.35]`), together with `u/ml` in row 599, reveal that this is allergen-specific IgE rather than a skin prick test or another allergen panel. An extra ambiguity for LOINC search is whether the target LOINC term uses the Latin allergen name (`Betula verrucosa`) or an English common name (`Silver birch` / `White birch`).


### 3_FindConceptId

#### Group 1

Row 1 (`sjögreninsyndroma,b(la)vasta-aineet,seerumista`) clearly identifies Sjogren syndrome B (La) antibodies in serum and maps to the methodless `in_target` concept `3008914` (`Sjogrens syndrome-B extractable nuclear Ab [Presence] in Serum`). Certainty is `medium` because `evidence_level` is `name` with 100% missing numeric values and no unit; quantitative `[Units/volume]` candidates were absent from the candidate pool (which was steered toward qualitative/unspecified concepts by the guess), and the only non-`[Presence]` candidate was the out-of-target `645335` (`[Measurement]`, 0 records).

#### Group 2

Both rows in group 2 share the local code `s-sjögreninsyndroma,b(la)-vasta-aineet` and were mapped to `3027450` (`Sjogrens syndrome-B extractable nuclear Ab [Units/volume] in Serum`). Row 2 (`u/ml`) maps with high certainty, whereas row 3 (97% of records for this code) lacks both `UNIT` and numeric values (`evidence_level` = `name`, `value_missing_p` = 100), leaving ambiguity between quantitative `[Units/volume]` and qualitative `[Presence]` (`3008914`). No concept was missing from the candidate list, and the earlier pass's guesses pointed directly to the right LOINC concepts, though retaining raw text result summaries for `value_missing_p` = 100 rows would clarify whether row 3 represents qualitative reporting or stripped units.

#### Group 3

Group 3 contains a single row (row_id 4, `s-sjögreninsyndroma,a(ro60)-vasta-aineet`) with `evidence_level` = `name`, 100% missing numeric values, and no unit. Because the code carries no qualitative `-O` suffix or method (such as immunoblot), it was mapped to the quantitative unmethoded concept `3041423` (`Sjogrens syndrome-A extractable nuclear 60kD Ab [Units/volume] in Serum`, `in_target` = TRUE, `record_count` = 20,970) with `low` certainty, and the qualitative unmethoded concept `3040499` (`[Presence] in Serum`) was listed as an alternative. The candidate list covered the needed concepts well, and the main gap is the absence of units, values, or text-result summaries in the input row to distinguish quantitative from qualitative reporting.

#### Group 4

Both rows in group 4 share the local code `s-sjögreninsyndroma,a(ro)-vasta-aineet` and were mapped to `3023939` (`Sjogrens syndrome-A extractable nuclear Ab [Units/volume] in Serum`), which matches the analyte and serum specimen without inventing an unstated method or subtype (such as 52kD, 60kD, or IgG). Row 5 is high-certainty because `u/ml` confirms `[Units/volume]`, whereas row 6 has `evidence_level` `name` with no unit or numeric values (`value_missing_p` 100), so it was mapped conservatively to `[Units/volume]` at low certainty with `3015154` (`[Presence]`) noted as an alternative. The candidate list had full coverage for the analyte and both quantitative and qualitative properties, and the earlier guesses were in the right neighborhood (though row 6's guess omitted a bracketed property).

#### Group 5

Group 5 contains a single row (row_id 7, `s-sjögreninsyndroma,a(ro52)-vasta-aineet`) with `evidence_level` = `name` only (no unit, 100% missing numeric values, and `N`/`A` outcome flags). Because the code lacks a qualitative suffix (`-O`) or method qualifier (`bl`), it was mapped to the plain quantitative concept `3041067` (`[Units/volume] in Serum`, `in_target` = TRUE, 24,930 OHDSI records) with `low` certainty, while retaining `3039348` (`[Presence] in Serum`) as an alternative in case the missing values and empty unit reflect a qualitative assay in the source laboratory. The candidate list covered the needed quantitative, qualitative, and method-specific LOINC concepts well; the main ambiguity stems from missing units and values in the extract rather than the search.

#### Group 6

Both rows in group 6 belong to the same local code `s-ranao3e` (recombinant cashew nut allergen rAna o 3 IgE antibodies in serum) and both map cleanly to `42528717` (`Cashew nut recombinant (rAna o) 3 IgE Ab [Units/volume] in Serum`). Row 8 has strong combined evidence (`u/ml` unit and numeric deciles up to 9.48), while row 9 lacks a unit and has mostly zero values (with 0.01 at the 90th percentile and 48% missing values), still supporting the quantitative `[Units/volume]` concept over `[Presence]` (`3965713`, which also adds an unstated RAST method). The candidate list contained the exact target concept, and the earlier guess matched cleanly. One data anomaly worth checking downstream is that `42528717` lists `target_unit` as `10*6.[iU]/L`, whereas the other specific IgE candidates in the table use `10*3.[iU]/L` (equivalent to the observed `u/ml`).

#### Group 7

Both rows in group 7 represent `s-ihotab` (`S -Ihon epiteelin tyvikalvon vasta-aineet`), which could be mapped to `3002044` (`Basement membrane Ab [Titer] in Serum`). Row 10 has clear evidence from `UNIT` (`titre`), dilution-like `value_deciles`, and `reference_ranges` (`[,10]`), whereas row 11 lacks a unit and has 99.02% missing numeric values (likely because negative or `< 10` titer results are stored as text), leaving genuine ambiguity between `[Titer]` (`3002044`), `[Units/volume]` (`3021865`), and `[Presence]` (`3013968`). A vocabulary gap is that the LOINC candidates (`Basement membrane Ab` and `Basement membrane zone Ab`) do not explicitly include `Skin` as a component qualifier in the way the SNOMED candidate (`37172580`) does, and the earlier pass's guess (`Skin basement membrane Ab [Titer] in Serum`) does not exist verbatim in LOINC.

#### Group 8

Both rows represent `s-mansike` (`S -Mansikka (f44), IgE-vasta-aineet`) and map cleanly to `3017958` (`Strawberry IgE Ab [Units/volume] in Serum`), which is in-target with 52,050 OHDSI records and a matching `10*3.[iU]/L` target unit. Row 12 has strong supporting evidence (`u/ml` unit, low positive deciles, and `<0.35` reference range), while row 13 lacks both unit and numeric values (`evidence_level = name`) and is mapped with medium certainty based on the standard quantitative reporting of allergen-specific IgE in Finnish labs. The earlier pass's guess was accurate and retrieved the exact target concept.

#### Group 9

Both rows in group 9 (`s-paprike`) mapped cleanly to **3003843** (`Paprika IgE Ab [Units/volume] in Serum`), which is `in_target`, matches the unmethoded national code (`S -Paprika (f218), IgE-vasta-aineet`), and has strong OHDSI usage (`5,430` records). Row 14 had `u/ml` units and typical low-level quantitative deciles (`0`–`0.15`), matching the target unit `10*3.[iU]/L` (`kU/L` = `U/mL`), while row 15 lacked units and numeric values (`evidence_level` = `name`) and was mapped with `medium` certainty since the code is not marked as qualitative. The earlier pass's guess matched the right LOINC concept directly, and no gaps were found in the candidate list.

#### Group 10

Both rows (16 and 17) represent the same Finnish allergen-specific IgE test s-hevohie (S -Hevosen hilse (e3), IgE-vasta-aineet) and cleanly map to 3010726 (Horse dander IgE Ab [Units/volume] in Serum). Row 17 lacks a recorded unit and has 95.41% missing numeric values, likely due to censored/qualitative reporting of negative results in some source systems, yet its observed numeric deciles and [0,0.35] reference ranges confirm the same quantitative [Units/volume] property. The candidate list included the exact in-target LOINC concept with strong OHDSI record support.

#### Group 11

Group 11 contained a single row (`row_id` 18, `s-leppäe`), which mapped cleanly with high certainty to `3028136` (`Grey Alder IgE Ab [Units/volume] in Serum`, `in_target` = `TRUE`, 68,390 records). The `LongName` explicitly provided the international allergen code `(t2)`, which identifies *Alnus incana* (Grey Alder), and the `u/ml` unit and `0-0.35` reference range confirmed `[Units/volume]`. The earlier pass's guess used the Latin binomial (*Alnus incana*) rather than LOINC's common name (*Grey Alder*), but the semantic search still retrieved the exact LOINC concept among the top candidates.

#### Group 12

Both rows in group 12 (`row_id` 19 and 20, both `s-psolab`) mapped cleanly with high certainty to standard `in_target` LOINC concepts with strong OHDSI `record_count` support: `3008717` (`Parietal cell Ab [Titer] in Serum`) for `titre` and `3014178` (`Parietal cell Ab [Units/volume] in Serum`) for `u/ml`. Neither `TEST_NAME` nor `LongName` specifies an IgG class or a method (such as immunofluorescence or immunoassay), so the unqualified concepts were preferred over `3048517`, `3042621`, `3010090`, and `40759268`. The candidate list and initial guesses were accurate for this group, though `target_unit` on `3014178` is listed as `1` rather than a unit-per-volume target such as `[arb'U]/L`.

#### Group 13

All four rows in group 13 could be mapped to in-target LOINC concepts: rows 21 and 22 (`li-borrabm`) to `3014973` (CSF) and rows 23 and 24 (`s-borrabm`) to `3008230` (Serum). Neither code states an assay method, so methodless `[Units/volume]` concepts were chosen over higher-count `by Immunoassay` variants (`3035695` also had `target_unit` `1` rather than `10*3.[arb'U]/L`). A notable gap in the candidate pool is the absence of any `[Presence]` concepts: while the code names are not `-O` and both unitless rows (22 and 24) carry numeric reference ranges, their `value_missing_p` values are very high (99.81% and 97.95%) with `N`/`A` flags, indicating many laboratories report qualitative results under these unitless codes.

#### Group 14

Group 14 contained a single row (`s-legiabm`, `S -Legionella, IgM-vasta-aineet`), which mapped cleanly to `21494567` (`Legionella sp IgM Ab [Presence] in Serum`). The candidate list included appropriate `in_target` LOINC concepts, and the earlier guess matched the exact specificity of the Finnish LongName without inventing `pneumophila` or a method. Certainty is `medium` rather than `high` because `evidence_level` is `name` only and generic `Legionella` codes in Finland may occasionally represent *L. pneumophila*-specific assays.

#### Group 15

All three rows in group 15 share `TEST_NAME` `s-ttgaba` and mapped cleanly to `3019050` (`Tissue transglutaminase IgA Ab [Units/volume] in Serum`, `in_target` = `TRUE`). Rows 26 (`eliau/ml`) and 27 (`u/ml`) had full `name+unit+values` evidence confirming `[Units/volume]` with reference ranges up to 7. Row 28 (`evidence_level` = `name`) lacked `UNIT` and numeric values (`value_missing_p` = 100), so certainty was lowered to `medium`, though the `[0,7]` reference ranges, `H` flags, and absence of a qualitative `-O` suffix still strongly point to the same quantitative concept rather than `[Presence]` (`3033171`). The candidate list contained the exact target concept, and the earlier pass's guess was accurate for this group.

#### Group 16

Both rows (29 and 30) share TEST_NAME `s-munavae` (`S -Munanvalkuainen (f1), IgE-vasta-aineet`) and map cleanly to `3014599` (`Egg white IgE Ab [Units/volume] in Serum`), which is `in_target` (`10*3.[iU]/L`) and widely used (`414,710` records). Row 29 has complete evidence (`u/ml`, deciles `0.04-12.5`, and `[0,0.35]` reference ranges). Row 30 lacks a unit and has `96.34%` missing numeric values, likely reflecting text or censored reporting (e.g. `<0.35`) in source systems, but the national code has no qualitative suffix and the observed deciles (`0.09-3.14`) and `[0,0.35]` reference ranges confirm the same quantitative `[Units/volume]` concept. The candidate list was well-targeted, with the earlier guess matching the exact LOINC concept.

#### Group 17

Both rows 31 and 32 represent `p-c1qabg` (`P-Komplementti C1q, IgG-vasta-aineet`) and were mapped to `3042951` (`Complement C1q Ab [Units/volume] in Serum`). The candidate list had two gaps relative to the Finnish code: no candidate specified the `.IgG` antibody class (even though the search query included `Ab.IgG`), and no antibody candidate offered `Plasma` or `Serum or Plasma` as the specimen. Row 31 has `u/ml` confirming `[Units/volume]`, whereas row 32 has no unit and 95.65% missing values (`N[40]` only), making `3041700` (`[Presence]`) a plausible alternative if those records were reported qualitatively.

#### Group 18

All four rows in group 18 could be mapped to in-target LOINC concepts. Rows 34, 35, and 36 (`s-chpnabg`) had clear unit and value evidence separating `[Units/volume]` (`au/ml`, `u/ml`) from `[Titer]` (`titre` with two-fold dilution deciles), and methodless LOINC concepts were appropriately available and chosen over `by Immunoassay` or `by Immunofluorescence` variants. Row 33 (`li-chpnabg`) lacked both units and numeric values (`evidence_level` = `name`), making it uncertain whether CSF IgG is reported in `[Units/volume]` or as a `[Titer]`; the earlier pass's guess omitted the property altogether, which still retrieved all relevant CSF candidates.

#### Group 19

Group 19 contains a single unambiguous row (`37`, `s-ampise`). Both the Finnish LongName ('S -Ampisilliini (c5), IgE-vasta-aineet') and the unit (`u/ml` with low quantitative values 0.02–0.09 and `N` flags) map directly to `3018688` (`Ampicillin IgE Ab [Units/volume] in Serum`, `in_target` = TRUE).

#### Group 20

Both rows in group 20 (`p-kardabm` and `s-kardabm`) mapped cleanly to `3037492` (`Cardiolipin IgM Ab [Units/volume] in Serum or Plasma`). Neither row carried a `UNIT` and both had high `value_missing_p` (>90%), so certainty was capped at `medium` even though the Finnish names, reference ranges (cutoffs ~11 for row 38 and ~27-29 for row 39), and row 38 deciles all supported quantitative antibody units. For `s-kardabm`, the earlier pass guessed `Cardiolipin IgM Ab [Units/volume] in Serum` (no method), which was absent from the candidate list, leaving a choice between broadening specimen to `Serum or Plasma` (`3037492`) or adding `by Immunoassay` (`3015813`).

#### Group 21

Group 21 contains a single row (row_id 40, `li-hsv2abg`), which was mapped to `3007695` (`Herpes simplex virus 2 IgG Ab [Presence] in Cerebral spinal fluid`) with low certainty. The analyte, IgG class, and CSF specimen are unambiguous from `TEST_NAME` and `LongName`, and the earlier guess retrieved the right LOINC neighborhood. However, because `evidence_level` is `name` with no `UNIT` and `value_missing_p` at 100, the property/scale cannot be verified from the data: `[Presence]` and `[Titer]` are in-target, `[Measurement]` is out-of-target, and `[Units/volume]` (e.g., EIU) is absent from the candidate list.

#### Group 22

Both rows (`41` `li-hsvab` and `42` `s-hsvab`) could be mapped to `in_target` LOINC concepts (`3043525` and `3028679`), though both carry `low` certainty because `evidence_level` is `name` with 100% missing numeric values and no units. The main ambiguity is the property (`[Presence]` vs `[Units/volume]` vs `[Titer]` vs `panel`), as Finnish `HSVAb` codes without an `-O` suffix can represent qualitative screening, quantitative EIA arbitrary units, or an antibody panel depending on the laboratory. In the candidate list, `Herpes simplex virus Ab [Units/volume] in Cerebral spinal fluid` was absent for `li-hsvab`, whereas `Herpes simplex virus Ab [Units/volume] in Serum` (`3025369`) was present for `s-hsvab`. Both `loinc_name_guess` strings lacked a LOINC property bracket, which appropriately retrieved multiple property variants, though having text-result summaries or units from source labs would be needed to raise certainty above `low`.

#### Group 23

Group 23 contains a single row (`row_id` 43, `s-infbab`) with `evidence_level` `name`, `value_missing_p` 100, and `unit_share` 16%, meaning the unit and numeric distribution are missing in this subset. The analyte (`Influenza virus B Ab`) and specimen (`Serum`) are unambiguous from `TEST_NAME` and `LongName`, and the candidate pool contains the relevant method-free `in_target` concepts. However, without `UNIT` or `value_deciles`, distinguishing `[Titer]` (`3002853`, selected on `record_count` 52,180 and typical Finnish complement-fixation total antibody reporting), `[Units/volume]` (`3018940`), and `[Presence]` (`3042988`) cannot be done with high certainty; inspecting the sibling unit shares of `s-infbab` would resolve the property.

#### Group 24

Group 24 contained a single row (44, `s-dengab`), which clearly identifies Dengue virus antibodies in serum from both the code and `LongName`. It was mapped to `Dengue virus Ab [Presence] in Serum` (`3009677`), the only candidate with network usage (`record_count` 2,130). Because `evidence_level` is `name` with 100% missing numeric values and no unit, the property (`[Presence]` vs `[Titer]` or `[Units/volume]`) remains uncertain, so certainty was set to `medium` with those quantitative forms listed as alternatives. The candidate list was appropriate and the earlier guess (`Dengue virus Ab in Serum`) retrieved the right neighbourhood.

#### Group 25

Group 25 contains a single row (`row_id` 45, `s-hivab`) which could be mapped to `3020171` (`HIV 1+2 Ab [Units/volume] in Serum`) with medium certainty. The numeric `value_deciles` (0.067–0.091) with low missingness (28.57%) clearly established a quantitative assay despite the missing `UNIT` field, though the absence of a recorded unit prevents confirming whether laboratories report a dimensionless index (`1`) or arbitrary units (`10*3.[arb'U]/L`). The candidate list contained only `[Units/volume]` concepts (all aligned with the earlier guess), lacking a generic `HIV Ab [Units/volume] in Serum` concept without explicit `1+2` typing, leaving minor ambiguity against `3049147` (`HIV 1+O+2 Ab`) and `3021850` (`by Immunoassay`).

#### Group 26

All three rows in group 26 could be mapped to in-target LOINC concepts without unstated immunoassay methods: `s-toxoabg` with `iu/ml` (row 47) mapped with high certainty to `3014959`, while unitless `s-toxoabg` (row 48) also matched `3014959` based on its numeric deciles and `[0,1.6]` reference range, though its 98.71% missing numeric values suggest many records may hold qualitative text results (and `Toxoplasma gondii IgG Ab [Presence] in Serum` was absent from the candidate list). For `li-toxoabg` (row 46), the earlier guess omitted a property (`Toxoplasma gondii IgG Ab in Cerebral spinal fluid`), and with 100% missing values and no unit, choosing between `[Units/volume]` (`3025566`), `[Presence]` (`3023835`), and `[Titer]` (`3011527`) remains uncertain.

#### Group 27

Group 27 contains a single row (`row_id` 49, `s-toxoab`, `S -Toxoplasma, vasta-aineet`), which was mapped with medium certainty to `3011392` (`Toxoplasma gondii Ab [Presence] in Serum`). The analyte (unspecified-class *Toxoplasma gondii* antibodies) and specimen (serum, from `s-`) are unambiguous from both `TEST_NAME` and `LongName`, and the earlier pass's guess (`Toxoplasma gondii Ab in Serum`) retrieved the right candidate neighbourhood. The main limitation is `evidence_level` = `name` with 100% missing values and no unit: because `s-toxoab` lacks a `-O` qualitative suffix, `[Presence]` vs `[Interpretation]` vs quantitative `[Units/volume]` or `[Titer]` cannot be definitively separated from the extract alone.

#### Group 28

Both rows in group 28 (`s-tuma,vasta-aineet`) could be mapped to `3037522` (`Nuclear Ab [Titer] in Serum`). Row 50 has complete agreement across name, `titre` unit, dilution deciles (80 to 1280), and reference ranges. Row 51 lacks a unit and numeric values (`value_missing_p` = 100), likely because titer strings (such as `1:320` or `<80`) or qualitative text were not parsed into numeric values, though its numeric reference ranges (`0-340.29`) still point to titer rather than `[Presence]`. The candidate pool was complete and accurate, and the earlier pass's guess (`Nuclear Ab [Titer] in Serum`) matched the right methodless concept.

#### Group 29

Group 29 contains a single row (row_id 52, `s-chlaab`, `S -Chlamydia, vasta-aineet`), which was mapped to `3005011` (`Chlamydia sp Ab [Titer] in Serum`) with `low` certainty. The earlier pass's guess (`Chlamydia sp Ab in Serum`) successfully retrieved the right `Chlamydia sp Ab` candidate concepts in Serum (`[Titer]`, `[Presence]`, `[Units/volume]`, and out-of-target `[Measurement]`). However, because `UNIT` is empty and `value_missing_p` is 100 (`evidence_level` = `name`), the extract lacks the numeric or textual result values (such as titers like `<8` or qualitative `neg`/`pos` strings) needed to verify the exact reporting property.

#### Group 30

Group 30 contains a single row (row 53, `s-schiab`, `S -Schistosoma, vasta-aineet`) with `evidence_level` `name`, no unit, and 100% missing numeric values. The analyte and specimen (`Schistosoma sp Ab` in `Serum`) are clear from the Finnish code and `LongName`, and the candidate list includes the exact un-qualified concept `3017897` (`Schistosoma sp Ab [Presence] in Serum`), as well as `[Titer]`, `[Units/volume]`, and `IgG Ab` variants. Because `s-schiab` lacks a `-O` qualitative suffix and has no unit or value distribution in this extract, the property (`[Presence]` vs `[Titer]` vs `[Units/volume]`) cannot be confirmed from the data alone, keeping certainty `low`.

#### Group 31

Group 31 contains a single row (`sentromeeri(cnpb),vasta-aineet`, row 54), which clearly names centromere protein B antibodies. The candidate list includes the exact target concept (`3039162`, `Centromere protein B Ab [Units/volume] in Serum`) as well as the qualitative counterpart (`3042239`). Because `evidence_level` is `name` with 100% missing values, no unit, and no specimen prefix in `TEST_NAME`, both the serum specimen and the quantitative `[Units/volume]` property had to be inferred rather than confirmed from data, leaving qualitative `[Presence]` as a plausible alternative.

#### Group 32

Both rows in group 32 (`55` and `56`) map to `3019832` (`Treponema pallidum Ab [Presence] in Serum`), which is in target and heavily used (`2,043,280` records). Row `55` (`s-treponemapallidum,vasta-aineet`) explicitly specifies serum via the `s-` prefix, whereas row `56` (`treponemapallidum,vasta-aineet`) omits the specimen prefix, lowering certainty to `low` because all candidates are serum-based and a non-serum specimen (such as CSF) cannot be ruled out from the name alone. Both rows have `evidence_level` `name` with `100%` missing numeric values and only `N`/`A` abnormality flags, which supports `[Presence]` over `[Titer]` (`3010055`), and neither specifies an assay method, ruling out the method-specific immunoassay, agglutination, immunofluorescence, and immunoblot candidates. The earlier pass's guesses were accurate for this group, though adding a specimen-agnostic or CSF Treponema pallidum Ab candidate would help resolve unprefixed codes like row `56`.

#### Group 33

All four rows in group 33 represent thyroglobulin antibody tests and map cleanly to `3025547` (`Thyroglobulin Ab [Units/volume] in Serum or Plasma`), which is `in_target`, has no unstated method or immunoglobulin subclass qualifier, and carries the highest OHDSI `record_count` (1,417,220). Rows 57 and 58 are supported by units (`iu/ml` and `u/ml`) and the `s-` serum prefix, whereas rows 59 and 60 lack units and values (`evidence_level` = `name`), lowering certainty to `medium` (supported by numeric reference ranges in row 59) and `low` (no specimen prefix or reference ranges in row 60). The earlier pass's `loinc_name_guess` (`Thyroglobulin Ab [Units/volume] in Serum` for rows 57-59) asked for a Serum-only concept without subclass or method, which does not exist in the candidate list (where `in Serum` variants all add IgG, IgM, RIA, or non-target `[Measurement]`), so `in Serum or Plasma` is the appropriate standard LOINC match.

#### Group 34

Group 34 contains a single row (row_id 61, `0mgluk-r1`), which was mapped with medium certainty to `3007821` (`Glucose [Moles/volume] in Serum or Plasma --baseline`). The analyte (`gluk`), units (`mmol/l`), value distribution (`5.4-7`), and 0-minute timing (`0m`) are all clear, while `-r1` likely reflects a local glucose tolerance test (`rasitus`) code. Certainty is kept at `medium` because `LongName` is absent, no specimen is stated in the code, and the candidate pool only contained `Serum or Plasma --baseline` (no `Blood --baseline` or `Serum, Plasma or Blood --baseline` option). The earlier pass's guess matched `3007821` directly and retrieved the relevant baseline and pre-dose glucose candidates.

#### Group 35

Group 35 contains a single row (`row_id` 62, `120mgluk`), which could be mapped with medium certainty to `3016701` (`Glucose [Moles/volume] in Serum or Plasma --2 hours post dose glucose`). The code lacks a specimen prefix and `LongName`, so `Serum or Plasma` is inferred rather than explicitly stated (whole blood or capillary glucose concepts were also not present in the candidate list). The earlier guess (`Glucose [Moles/volume] in Serum or Plasma --2 hours post dose glucose`) matched the code well without adding an unstated `75 g ... PO` dose qualifier, though `3017538` remains a plausible alternative if local convention implies a standard 75 g OGTT.

#### Group 36

Group 36 contained a single row (`row_id` 63, `2hgluk`), which could be mapped to `3016701` (`Glucose [Moles/volume] in Serum or Plasma --2 hours post dose glucose`) based on the 2-hour glucose abbreviation, `mmol/l` unit, and typical post-load glucose deciles (4.6 to 11.4). The candidate list covered the relevant molar Serum or Plasma OGTT concepts well, though it did not include any whole-blood or capillary-blood glucose concepts, which would be relevant to check given that `2hgluk` lacks a specimen prefix and `LongName`.

#### Group 37

Group 37 contained a single row (`p-gluk-vt/0m`, `row_id` 64) with `mmol/l` as unit and no numeric values or `LongName`. It mapped cleanly to `3007821` (`Glucose [Moles/volume] in Serum or Plasma --baseline`, `in_target` = TRUE), matching the `p-` plasma prefix, `gluk` analyte, `mmol/l` substance concentration unit, and `/0m` zero-minute time point. The only minor uncertainty is the unexpanded local `-vt` segment, for which `--pre dose glucose` (`3048522`) is noted as an alternative if `-vt` specifically denotes a glucose load; the earlier pass's guess matched `3007821` well and the candidate list included all relevant timing variants.

#### Group 38

Mapped the single row (row_id 65, glukras-0) to 3007821 (Glucose [Moles/volume] in Serum or Plasma --baseline) with medium certainty because glukras-0 indicates a glucose tolerance test baseline (-0) and the mmol/l unit and deciles (4.6-6.3) confirm [Moles/volume], while the specimen is unstated in the local code. No candidate list gaps were found for this row, though both --baseline and --pre dose glucose were present and record_count helped select --baseline.

#### Group 39

All five rows in group 39 could be mapped to `3007821` (`Glucose [Moles/volume] in Serum or Plasma --baseline`). Rows 67 and 70 lacked units (`name+values`), but their decile distributions (4.9-7.2) and reference ranges (`[4,6]`) unambiguously confirmed `mmol/l`. Two minor gaps exist in the candidate list: for `fp-gluk0` (rows 66-67), no candidate combines both fasting (`fP`) and `--baseline` (`0`), and for `gluk0` (row 68), there is no specimen prefix and no `--baseline` candidate for `Serum, Plasma or Blood` or `Blood`.

#### Group 40

Both rows in group 40 represent p-gluk60 (plasma glucose 60 minutes post glucose dose) and map cleanly to 3015024 (Glucose [Moles/volume] in Serum or Plasma --1 hour post dose glucose). Row 71 is supported by name, mmol/l unit, and typical mmol/l post-load deciles (5.6 to 10.2), giving high certainty. Row 72 lacks unit and value deciles in this extract, so it maps to the same SI substance concentration concept with medium certainty. Dose-specific concepts such as 75 g glucose PO were not chosen because the code p-gluk60 does not specify the challenge dose.

#### Group 41

Group 41 contained a single row (`p-gluk120`), which mapped cleanly with high certainty to `3016701` (`Glucose [Moles/volume] in Serum or Plasma --2 hours post dose glucose`). The unit (`mmol/l`), deciles (`4.8` to `10`), specimen prefix (`p-`), and timepoint (`120` minutes) all aligned. While `3017538` (`--2 hours post 75 g glucose PO`) is also in the candidate list with a similar record count, the local code does not specify the 75 g oral dose, so the unqualified `--2 hours post dose glucose` concept was chosen.

#### Group 42

Group 42 contains a single row (`row_id` 74, `fp-glukgr0`, `mmol/l`), which lacks a `LongName` and value distribution (`evidence_level` `name+unit`). It was mapped to `3007821` (`Glucose [Moles/volume] in Serum or Plasma --baseline`) because `fp` indicates fasting plasma, `gluk` indicates glucose, `mmol/l` fixes `[Moles/volume]`, and `gr0` points to the 0-minute baseline of a glucose tolerance test (glukoosirasitus / gestational OGTT). The earlier pass guessed `Glucose [Moles/volume] in Serum or Plasma --fasting`, which missed the `0` time point in the code, though the candidate pool still retrieved `--baseline` and `--pre dose glucose` alongside `Fasting glucose`. Adding `LongName` or `analyte_meaning` for `glukgr0` would remove the remaining ambiguity between a challenge baseline and a plain fasting glucose.

#### Group 43

Group 43 contained a single row (`row_id` 75, `p-gluk,tk`). It mapped cleanly to `3013826` (`Glucose [Moles/volume] in Serum or Plasma`), supported by the `p-gluk` mnemonic, `Plasma` prefix meaning, `mmol/l` unit, and value deciles (`5.6` to `14.5`). The candidate list covered the required concept and relevant variants well. The only minor uncertainty is the unparsed `,tk` suffix in `TEST_NAME` (not explained in `LongName` or `suffix_meaning`) and the `6.1` mmol/l upper reference limit, which is often used for fasting glucose despite no `f` prefix in the code.

#### Group 44

Group 44 contained a single row (76, 'p-gluk:'), which mapped cleanly with high certainty to 3013826 (Glucose [Moles/volume] in Serum or Plasma) supported by the 'p-' plasma prefix, 'gluk' analyte abbreviation, 'mmol/l' unit, and physiological deciles (5.4-11.8). The candidate list included the exact in-target concept, and the earlier pass guess aligned with the row evidence.

#### Group 45

Group 45 has a single row (`cb-glukr`, row 77), which clearly maps to capillary blood glucose in mmol/L (`3040151`, `Glucose [Moles/volume] in Capillary blood`) based on the `cb` prefix, `gluk` analyte stem, `mmol/l` unit, and deciles 4.4-6.7. Because `LongName` is missing, the trailing `r` cannot be verified (it may represent rapid/reagent-strip glucometer testing, which would point to `3001501`), so certainty is `medium` with `3001501` recorded as an alternative. No candidate gaps affected this group, though having the national `LongName` for local suffix variants like `cb-glukr` would resolve whether a method qualifier is warranted.

#### Group 46

All three rows in group 46 could be mapped to in-target LOINC concepts with high record counts: rows 78 and 79 (`fp-gluk-p`) to `3018251` (`Fasting glucose [Moles/volume] in Serum or Plasma`), and row 80 (`p-gluk-p`) to `3013826` (`Glucose [Moles/volume] in Serum or Plasma`). The earlier pass guessed `Glucose [Moles/volume] in Serum or Plasma --fasting` for `fp-gluk-p`, which is not an exact LOINC name, but the candidate list still contained the standard `Fasting glucose [Moles/volume] in Serum or Plasma` (`3018251`). The main ambiguity across all three rows is the trailing `-p` suffix, which the national code decoder labelled `Upright (standing)` (from `-P` used in renin/aldosterone tests), whereas in local glucose codes `-p` may represent a rapid/point-of-care test (`pikatesti`) or local variant; no rapid-test or posture-specific glucose concepts exist in the candidate pool, so certainty was kept at `medium`.

#### Group 47

Group 47 contains a single row (row_id 81, p-gluk(2 in mmol/l), which was mapped to 3016701 (Glucose [Moles/volume] in Serum or Plasma --2 hours post dose glucose) with medium certainty. The code is truncated to 8 characters and lacks LongName, value_deciles (likely suppressed due to small n=18), and reference_ranges, so the 2-hour OGTT time point is inferred from the truncated '(2' suffix. The candidate list included the right general post-dose concept as well as the 75 g PO variant (3017538), and avoiding unstated dose specificity favored 3016701.

#### Group 48

All three rows in group 48 (`fp-gluk-2` and `p-gluk-2`) mapped cleanly to `3016701` (`Glucose [Moles/volume] in Serum or Plasma --2 hours post dose glucose`), which is in-target (`mmol/L`) and avoids assuming the unstated `75 g PO` dose from `3017538`. Row 82 had strong corroboration from both `mmol/l` units and the 7.8 mmol/L OGTT upper reference limit, whereas row 83 lacked units/values (`evidence_level` = `name`) and row 84 lacked `LongName` or values to confirm whether `-2` is strictly post-glucose load versus post-meal. The candidate pool and the earlier pass's guess were both well aligned for this group.

#### Group 49

Both rows in group 49 could be mapped for the local code `b-vthba1c` (likely a point-of-care / vieritutkimus HbA1c code missing from the national LongName table). Row `85` mapped cleanly to `40762352` (`Hemoglobin A1c/Hemoglobin.total in Blood by IFCC protocol`) based on `mmol/mol` units, deciles `46–77`, and reference range `AM[20,42]`. Row `86` had `evidence_level` `name` with no unit or values, so it was mapped conservatively to the unmethoded `3004410` (`Hemoglobin A1c/Hemoglobin.total in Blood`) with `40762352` listed as an alternative. Note that `40762352` carries `target_unit` `%` in the candidate table even though the IFCC protocol concept uses `mmol/mol` (requiring IFCC-to-NGSP equation conversion if harmonised to `%`), and no point-of-care (`vt`) specific LOINC concept was present in the candidate list.

#### Group 50

Both rows (87 and 88) for `b-ghba1c/p` were mapped with high certainty to `3004410` (`Hemoglobin A1c/Hemoglobin.total in Blood`). Row 87 had explicit `%` units while row 88 lacked a unit, but its reference ranges (`[4,6]`) and deciles (`6-9`) unambiguously confirmed the `%` scale rather than `mmol/mol`. The candidate list included the exact unmethodized LOINC concept with `in_target = TRUE`, and the earlier guess matched well.

#### Group 51

Group 51 contains a single row (row 89, `b-hba1c,tk` in `mmol/mol`), which could not be mapped because the right concept—IFCC HbA1c as a substance ratio in blood (LOINC `59261-8`, named `Hemoglobin A1c/Hemoglobin.total in Blood by IFCC protocol` in LOINC/OMOP)—was missing from the candidate list. Although the earlier pass correctly identified the test's quantity as a molar ratio, its guess (`Hemoglobin A1c/Hemoglobin.total [Molar ratio] in Blood`) used wording that differs from LOINC's Long Common Name (`by IFCC protocol`), causing semantic search to retrieve `%` and `[Pure mass fraction]` concepts instead. Adding `by IFCC protocol` or `mmol/mol` synonyms to the search query for substance-ratio HbA1c codes would resolve this gap.

#### Group 52

Group 52 contains two rows for the same local code `b-hb-p` (row 90 with `g/l` and row 91 without a unit). Both were mapped to `3000963` (`Hemoglobin [Mass/volume] in Blood`), which matches the analyte (`hb`), specimen (`b-` = Blood), and Finnish standard mass concentration reporting (`g/l`), though certainty was lowered to `medium` (row 90) and `low` (row 91) because the `-p` suffix (`Upright (standing)` in `suffix_meaning`, or potentially a local point-of-care/rapid test abbreviation) is not captured in any candidate concept, and row 91 lacks unit and value distribution evidence. The earlier pass guess matched `3000963` directly and retrieved the right blood hemoglobin neighbourhood, though no posture-qualified or rapid-test-method hemoglobin candidate appeared in the candidate list.

#### Group 53

Both rows in group 53 represent the same local code `b-hb-pt` (with and without an explicit `g/l` unit) and map cleanly to `3000963` (`Hemoglobin [Mass/volume] in Blood`). Both the unit (`g/l`) in row 92 and the value distributions and adult reference ranges (`AF[117,155]`, `AM[134,167]`) in both rows confirm `[Mass/volume]` rather than `[Moles/volume]`. The `-pt` suffix (not decoded by the national table, likely indicating a point-of-care/pikatesti test) is not represented as a separate method in the candidate list, and adopting `Capillary blood` or `by Oximetry` without explicit evidence in the code would over-specify the mapping.

#### Group 54

Group 54 contained a single row (`b-hbpoc`, row 94), which mapped cleanly to `3000963` (`Hemoglobin [Mass/volume] in Blood`) supported by the `b-` prefix, `hb` analyte, `g/l` unit, and typical hemoglobin values (98-147 g/l). Although `poc` denotes point-of-care testing, it does not specify an analytical method (e.g., oximetry or calculation) or a narrowed specimen (e.g., capillary blood), so the plain methodless Blood concept is the appropriate choice and no candidate was missing.

#### Group 55

Group 55 contains a single row (`p-tnt-poc`, row 95), which could be mapped to `1469858` (`Troponin T.cardiac [Mass/volume] in Serum, Plasma or Blood by Rapid immunoassay`) based on the `p-` plasma prefix, `tnt` analyte, and `-poc` qualifier. The earlier pass's guess (`Troponin T.cardiac [Mass/volume] in Serum or Plasma`, `3019800`) ignored the `-poc` point-of-care suffix, though `3019800` remains a plausible alternative if POC is treated as a care setting rather than a rapid immunoassay method, especially since `1469858` currently has zero `record_count`. Because `evidence_level` is `name` with 100% missing values and no unit, unit-dependent distinctions (such as `ug/L` vs `ng/L`) cannot be confirmed from data.

#### Group 56

Group 56 contains a single row (row_id 96, `alfa-2-glo`), which could be mapped to `1092292` (`Alpha 2 globulin [Mass/volume] in Serum or Plasma`). The candidate list included both the methodless concept (`1092292`, `record_count` 0) and the electrophoresis concept (`3005229`, `record_count` 2,244,770); because `alfa-2-glo` carries neither a specimen prefix nor a method qualifier and lacks a `LongName`, the methodless concept was selected per the rules while flagging `3005229` as an alternative for reviewer confirmation.

#### Group 57

Group 57 contains a single row (`row_id` 97, `alfa1-glob`), which could be mapped to `1091762` (`Alpha 1 globulin [Mass/volume] in Serum or Plasma`). The row lacked `LongName` and a specimen prefix, so Serum or Plasma had to be inferred from the `g/l` unit, deciles (1.3-3.1), and reference ranges (1-2). The candidate list included both the methodless concept `1091762` (0 OHDSI records) and `3015322` (`by Electrophoresis`, 2,246,980 records); following the rule against inventing an unstated method, `1091762` was chosen with `3015322` recorded as an alternative.

#### Group 58

All 4 rows in group 58 were mapped cleanly to in-target LOINC concepts. Rows 98 and 99 (`b-b-cd19`) both map to `CD19 cells [#/volume] in Blood` (3010503): row 98 carries `e9/l` (`10^9/L`, deciles 0-0.47), while row 99 lacks a unit and has 89.51% missing values but its reference ranges (`80-616`) clearly represent `10^6/L`, matching the OMOP target unit. Rows 100 and 101 (`ly-b-cd19`) were mapped to `CD19 cells/Lymphocytes in Blood` (1092118) rather than the earlier guess `CD19 cells/100 cells in Blood` (`CD19 cells/cells in Blood`, 3016228), because the Finnish `ly-` prefix explicitly specifies lymphocytes as the denominator and the 5-22% reference range fits CD19+ cells as a percentage of lymphocytes; however, 3016228 is kept as a strong alternative given its 204,270 OHDSI record count versus 0 for 1092118. Notably, rows 99 and 101 have `evidence_level` labeled `name` despite carrying informative `reference_ranges`, which were essential for confirming their units.

#### Group 59

Both rows (`row_id` 102 and 103) represent `p-b12-bc` and were mapped to `3006096` (`Cobalamin (Vitamin B12).unsaturated Binding Capacity [Moles/volume] in Serum or Plasma`). Two gaps stand out: first, the LOINC candidates only include `.unsaturated Binding Capacity` rather than a plain total Vitamin B12 binding capacity concept (only SNOMED `4148855` omits `.unsaturated`, but loses property, specimen, and `target_unit`), and second, `row_id` 102 shows `value_deciles` of 48-119 pmol/l, which is unusually low for B12 binding capacity and warrants checking whether local labs actually use `p-b12-bc` for holotranscobalamin (active B12) or a specific transcobalamin fraction. Additionally, `row_id` 103 lacks `UNIT` and has 83.33% missing values with `A[13]` flags, forcing reliance on Finnish SI molar convention and lowering certainty to `low`.

#### Group 60

All three rows in group 60 (`li-borabmv` and `s-borabmv`) could be mapped to standard LOINC Borrelia burgdorferi IgM Ab [Units/volume] concepts in CSF (`3014973`) and Serum (`3008230`), with both concepts present as `in_target = TRUE` and matching `target_unit` (`10*3.[arb'U]/L` for `au/ml`). The main gap in the row metadata is that `LongName` is empty for all three rows, leaving the trailing `v` in `borabmv` unexplained (preventing `high` certainty). For row 105 (`li-borabmv` without a unit), `value_missing_p` is 72.97% with `A[6]` flags, creating ambiguity between quantitative `[Units/volume]` and qualitative `[Presence]` (`3011050`). The earlier guesses were well aligned with the codes and units, though row 105's guess omitted a property.

#### Group 61

Group 61 contains a single row (`107`, `vb-be-vt`), which was mapped to `3002032` (`Base excess in Venous blood by calculation`). The prefix (`vb` = Venous blood), unit (`mmol/l`), and value distribution (`-2` to `5`) clearly support venous base excess, while `3002032` is in-target (`mmol/L`) and overwhelmingly used in OHDSI (`1,178,870` records). Two minor gaps remain: `LongName` and `suffix_meaning` are empty for `-vt` (likely a local point-of-care suffix such as *vieritesti*), and the candidate list includes no methodless `Base excess in Venous blood` concept (only `by calculation`), though base excess is inherently a calculated quantity.

#### Group 62

Mapped row 108 (`p-prbnp-vt`) to `1469712` (`by Rapid immunoassay`) because the `-vt` suffix in Finnish local lab codes denotes *vieritesti* (point-of-care rapid test), with `3029187` as the main alternative if `-vt` is not intended as a LOINC method qualifier. The earlier pass's `loinc_name_guess` ignored the `-vt` suffix and pointed to the plain concept `3029187`. Having `LongName` or `suffix_meaning` populated for local `-vt` codes would resolve whether the method should be included.

#### Group 63

Group 63 contains a single row (`109`, `s-hstesvl`), which was mapped to `36032269` (`Testosterone Free [Moles/volume] in Serum or Plasma by calculation`). The `UNIT` (`pmol/l`) and `value_deciles` (`97`–`469`) align well with molar free testosterone in serum. Because `LongName` and `analyte_meaning` are missing in the input, the decoding of `hstesvl` (including the `hs` prefix, likely high-sensitivity input testosterone, and `vl` = *vapaa, laskettu*) rests on Finnish laboratory abbreviation conventions rather than an explicit national code table entry, warranting `medium` certainty with the methodless `3018301` noted as an alternative.

#### Group 64

Both rows (`110` and `111`) for `s-testo-vl` were mapped to `36032269` (`Testosterone Free [Moles/volume] in Serum or Plasma by calculation`), which is `in_target` with target unit `pmol/L`. Although `LongName` and `suffix_meaning` were empty because `-vl` is a compound suffix not parsed by the prefix/suffix splitter, `-vl` unambiguously denotes *vapaa, laskettu* (free, calculated) in the Finnish national nomenclature, and the value distributions in both rows (`89-334` with `pmol/l` and `AM[190.24,561.9]` in row `110`, and `69-243` in row `111`) align with `pmol/L`. Expanding the Finnish suffix dictionary to recognize `-vl` (*vapaa, laskettu*) would make this decoding explicit in future runs.

#### Group 65

Group 65 contained a single local code, `hb(vo.hoitaja)` (row 112), which could be mapped to `Hemoglobin [Mass/volume] in Blood` (`3000963`) based on the abbreviation `hb` and unit `g/l`. The parenthetical `(vo.hoitaja)` denotes the performer (outpatient clinic nurse) rather than a specimen or method, so no qualifier was added, though `Hemoglobin [Mass/volume] in Capillary blood` (`3006184`) was noted as an alternative given common point-of-care practice. The candidate list contained the appropriate standard LOINC concepts, and the earlier guess matched the expected mapping without distorting the choice.

#### Group 66

Group 66 contained a single row (`ab-ph(t)`), which mapped cleanly with high certainty to `3029473` (`pH of Arterial blood adjusted to patient's actual temperature`). The Finnish `aB-` prefix, `(T)` temperature-adjustment notation, observed deciles (7.31-7.50), and reference ranges (7.35-7.45) all aligned with the top candidate, and no gaps or search issues were observed.

#### Group 67

Group 67 contains a single row (`s-hevabg`, row 114) which mapped cleanly to **Hepatitis E virus IgG Ab [Presence] in Serum** (`3003867`). Although `LongName` was missing and `evidence_level` was `name`, the Finnish mnemonic `s-hevabg` unambiguously identifies serum Hepatitis E virus IgG antibodies, and the `N`/`A` abnormality flags with 99.28% missing numeric values support a qualitative `[Presence]` concept without inventing an unstated method. The earlier pass's guess matched the exact LOINC concept and retrieved the relevant HEV and HAV antibody candidates.

#### Group 68

Group 68 contains only a single row (`row_id` 115, `TEST_NAME` `y.pse3aba`) and could not be mapped. There are no candidate OMOP concepts because `loinc_name_guess` was empty, and the row lacks `LongName`, `analyte_meaning`, units, and numeric values, leaving the cryptic local code `y.pse3aba` unidentifiable without local dictionary metadata.

#### Group 69

Both rows in group 69 (`beeta-2` and `s-beeta-2`) mapped cleanly to `3043747` (`Beta 2 globulin [Mass/volume] in Serum or Plasma by Electrophoresis`). Although `beeta-2` lacks a specimen prefix and neither code has a `LongName`, the `g/l` units and decile distributions (2.0-5.5 g/l and 2.5-4.7 g/l) confirm the serum protein electrophoresis beta-2 globulin fraction and rule out beta-2 microglobulin or urine/CSF specimens. No gaps in the candidate list were encountered.

#### Group 70

Group 70 contains a single row (`vb-he-tase,vb-ph`, row 118) representing venous blood pH reported from an acid-base balance panel. The analyte, specimen (`vb` = venous blood), and scale are clearly confirmed by both the code name and the numeric values/reference ranges (7.32-7.42), mapping cleanly to `3012544` (`pH of Venous blood`) with high certainty. No candidate gaps or issues were encountered.

#### Group 71

Row 119 (`s-anaabbl`) was mapped to `3004616` (`Nuclear Ab [Presence] in Serum`) with medium certainty. The code clearly indicates serum (`s-`), antinuclear antibodies (`anaab`), and an immunoblot (`bl`), which together with 100% missing numeric values and `N[967]` outcomes points to a qualitative `[Presence]` test. However, the candidate list lacked `Nuclear Ab [Presence] in Serum by Immunoblot` (LOINC may not carry that exact combination or the search missed it), offering only methodless `Nuclear Ab [Presence] in Serum`, `by Immunoassay`, or `Extractable nuclear Ab ... by Immunoblot` (`40760543`), so the methodless concept was chosen to avoid changing the component to ENA or broadening the method.

#### Group 72

Group 72 contains a single row (`120`, `s-enaabse`), which was mapped to `3013293` (`Extractable nuclear Ab [Presence] in Serum`). The candidate list included the right methodless concept as well as immunoassay, immunoblot, and interpretation variants, and the earlier guess matched the best candidate. The main limitation is the lack of `LongName` and `UNIT` (`evidence_level` = `name`), requiring reliance on the Finnish abbreviation `se` (seulonta/screening) and the 100% missing value rate to confirm `[Presence]`.

#### Group 73

Group 73 contains a single local code (`s-enaab2`, n=6) with `evidence_level` = `name` and no `LongName`, `UNIT`, or numeric values. It was mapped with `low` certainty to `3013293` (`Extractable nuclear Ab [Presence] in Serum`), which is the highest-count method-free ENA antibody concept in the pool and matches the `s-` serum prefix and `enaab` analyte, while `3015171` (`[Units/volume]`) and `3029075` (`panel`) were recorded as alternatives because the missing unit and unexplained `2` suffix leave the result property ambiguous. The earlier pass's guess (`Extractable nuclear Ab in Serum`) retrieved the right ENA antibody neighbourhood, and the candidate list covered all plausible LOINC options well.

#### Group 74

Group 74 contains a single unmapped local code, `s-enaabl` (`row_id` 122, `n` = 40), which is absent from the national code table (`LongName` and `analyte_meaning` are empty) and has `evidence_level` = `name` with no `UNIT` or `value_deciles`. The component (`ena` + `ab` = extractable nuclear Ab) and specimen (`s-` = Serum) are clear, and `value_missing_p` = 67.5 indicates that 32.5% of records carry numeric values, pointing toward the quantitative candidate `3015171` (`Extractable nuclear Ab [Units/volume] in Serum`) with `low` certainty. The main ambiguity is the trailing `l` in `s-enaabl`, which could denote Finnish *laaja* (extended panel, `3029075`), *liuska* (strip/immunoblot, `40760543`), or a qualitative screen (`3013293`); having `LongName` or `value_deciles` for small local codes with partially populated numeric values would resolve whether the numbers represent concentrations, ratios, or qualitative codes.

#### Group 75

Group 75 contains a single row, `b-sop.koe` (row 123), which was mapped to `3004592` (`Major crossmatch [Interpretation]`) with medium certainty. Because `b-sop.koe` is an unexpanded local abbreviation for Finnish *sopivuuskoe* (crossmatch) with no `LongName`, no `UNIT`, and 100% missing values, the plain methodless major crossmatch concept was preferred over high-volume method-specific candidates (`by Immediate spin` and `by Electronic`). The earlier guess (`Crossmatch [Interpretation] in Blood`) retrieved the right LOINC crossmatch neighborhood despite adding an explicit `in Blood` phrase that LOINC omits.

#### Group 76

Both rows (`row_id` 124 and 125) represent `s-stpn1` and were mapped to `36203821` (`Streptococcus pneumoniae Danish serotype 1 IgG Ab [Mass/volume] in Serum`). The candidate list contained the right target concepts (`in_target` = TRUE), including the methodless `IgG Ab` (`36203821`), the `by Immunoassay` variant (`36203822`), the class-unspecified `Ab` (`36203819`), and the `[Units/volume]` variant (`36203891`). The earlier guess correctly identified the serotype and specimen, though `LongName` is missing for `s-stpn1`, leaving IgG class versus unspecified `Ab` unconfirmed from the code text alone (so `36203819` is noted as an alternative), and `row_id` 125 lacks a `UNIT` (only `value_deciles` support `[Mass/volume]`).

#### Group 77

Both rows in group 77 (row 126 and row 127, both for `s-stpn23f`) were mapped to `36204094` (`Streptococcus pneumoniae Danish serotype 23F IgG Ab [Mass/volume] in Serum`), which is an `in_target` LOINC concept with the highest OHDSI record count (64,960) and no unstated method qualifier (unlike `36204091` `by Immunoassay`). The main gap in the row evidence is the absence of `LongName` in the national table extract, which leaves antibody class (`IgG Ab` vs plain `Ab`, `36204090`) unconfirmed by the short code alone, and the missing `UNIT` on row 127 requiring inference from `value_deciles`.

#### Group 78

Group 78 contains a single row (`p-tsh/60`, row 128), which was mapped to `3047203` (`Thyrotropin [Units/volume] in Serum or Plasma --1 hour post dose TRH`). The analyte, plasma specimen, and `mu/l` unit align cleanly with the candidate's target unit (`10*-3.[iU]/L`), and the candidate list covered the relevant TRH timing variants well. Certainty is `medium` because `LongName` is missing and `/60` implies the TRH stimulation test rather than stating TRH or the administration route explicitly; adding national `LongName` entries or reference values for local `/` timing suffixes would confirm the stimulus.

#### Group 79

Group 79 contains a single non-national local code, s-statabg (n=7, evidence_level=name), mapped with low certainty to LOINC 3019060 (Gas panel - Arterial blood) based on abg meaning arterial blood gas and 100% missing numeric values consistent with a panel. The candidate list included the appropriate LOINC arterial gas panel and its common extended variants, though the s- prefix caused prefix_meaning to decode as Serum, which is physiologically incompatible with blood gas analysis.

#### Group 80

Group 80 contains a single row (row 130, `s-stchabe`) with `evidence_level` = `name` and 100% missing values/units. It mapped cleanly to `3013851` (`Stachybotrys chartarum IgE Ab [Units/volume] in Serum`) based on the mnemonic structure (`s-` serum, `stch` *Stachybotrys chartarum*, `ab` antibody, `e` IgE) and standard IgE reporting conventions, though certainty is kept at `medium` due to the absence of unit and value evidence. The earlier pass's guess matched this concept accurately and the candidate list contained the right options.

#### Group 81

Group 81 contains a single row (131, `fe-folaatt`) which was cleanly mapped to `3019309` (`Folate [Moles/volume] in Red Blood Cells`, `in_target=TRUE`). The unit (`nmol/l`) and observed value deciles (1045 to 2545) firmly confirm both `[Moles/volume]` and the erythrocyte specimen. Although the `fe-` prefix indicates a fasting sample (`loinc_name_guess` included `--fasting`), no fasting variant exists in the candidate list, so the plain RBC folate concept was selected as instructed.

#### Group 82

All 13 rows in group 82 (all measuring urate across 24-hour urine, fasting plasma, plasma, serum, synovial fluid, and spot urine) could be mapped to `in_target` LOINC concepts. The only candidate gap was for row 133 (`fp-uraat`), where no fasting-qualified urate concept (`--fasting`) was present in the candidate list, so it fell back to the plain `Urate [Moles/volume] in Serum or Plasma` (`3026493`). Rows 134 and 137 illustrate unit typos in source data (`mmol/l` recorded alongside `umol/l`-magnitude values and reference ranges), which still map cleanly to `[Moles/volume]`. Rows 132, 141, and 144 lacked both units and numeric values (`evidence_level = name`), lowering certainty to `medium`.

#### Group 83

Both rows in group 83 belong to `s-mtx` (`S -Metotreksaatti`) and map cleanly to `Methotrexate [Moles/volume] in Serum or Plasma` (`3017115`), which is `in_target` with `target_unit` `umol/L` and high OHDSI `record_count` (34,460). Row 145 has strong converging evidence (`umol/l` unit and `0.09-6.8` value deciles), whereas row 146 lacks both unit and numeric values (`evidence_level` = `name`), lowering certainty to `medium` with `Methotrexate [Mass/volume] in Serum or Plasma` (`3004187`) noted as an alternative. The candidate list was complete and well-targeted; the earlier guesses pointed directly to the right LOINC component without misleading qualifiers.

#### Group 84

Group 84 contained a single row (`147`, `s-tiosyan`, `umol/l`), which mapped cleanly to `3014171` (`Thiocyanate [Moles/volume] in Serum or Plasma`, `in_target` = TRUE). The `LongName`, `s-` specimen prefix, and `umol/l` unit agreed unambiguously, and the earlier pass's guess pointed directly to the right concept. No gaps or issues were encountered in this group.

#### Group 85

Group 85 contains a single row (`row_id` 148, `xxbaso`), mapped with `low` certainty to `3022096` (`Basophils/Leukocytes in Blood`). The analyte (`baso`), unit (`%`), deciles (`0` to `1`), and adult reference ranges (`AF[0,1] AM[0,1]`) all support a basophil percentage in blood, and the candidate list covered all relevant systems (`Blood`, `Specimen`, `Body fluid`, `Pleural fluid`, `Bronchial specimen`, `Sputum`) as well as method-free and manual/automated variants. The main uncertainty comes from the `xx` prefix and empty `LongName`, which do not confirm `Blood` over an unspecified `Specimen` (`3022055`). The earlier pass's guess (`Basophils/100 leukocytes in Blood`) retrieved the right neighborhood of concepts, though it assumed `Blood` without explicit prefix evidence.

#### Group 86

Both rows (149 and 150) for local code `afosmaksa2` mapped cleanly to `3036185` (`Alkaline phosphatase.liver 2 [Enzymatic activity/volume] in Serum or Plasma`). Row 149 provides explicit `u/l` units and a reference range of `0-12`, and row 150 lacks a unit but shares the same `0-12` reference range and magnitude distribution (`[4..43]`), confirming enzymatic activity concentration rather than a percentage fraction (`3026942`). The only minor gap in the source metadata is the absence of a specimen prefix in the local sub-component code `afosmaksa2`, which is expected for sub-analyte codes from an alkaline phosphatase isoenzyme panel.

#### Group 87

Group 87 contains a single row (`ab-artkaas`, row 151), which could be mapped to `3019060` (`Gas panel - Arterial blood`) based on the `ab-` arterial blood prefix, `artkaas` (arterial gases), and 100% missing values consistent with a panel code. No candidate gaps were observed and the earlier pass's guess matched the code well; the only limitation is the absence of `LongName` in the national table to verify the exact panel scope.

#### Group 88

Group 88 contains a single row (152, `b-hlabdt`), which mapped cleanly to `40760410` (`HLA-B [Type] by High resolution`, `in_target` = TRUE) based on the Finnish LongName `B -HLA-B, DNA-tutkimus, tarkennettu` indicating high-resolution DNA typing. The earlier pass guessed `HLA-B [Type] in Blood by High resolution`, adding an explicit `in Blood` system that LOINC omits on standard HLA typing concepts, but semantic search still retrieved the exact target concept as the top candidate.

#### Group 89

Both rows in group 89 represent the same local test (`e-rdw,osatutkimus(e-rdw)`), with row 153 providing full unit (`%`) and value evidence (`12-14`) and row 154 lacking both. Both map cleanly to `3002385` (`Erythrocyte [DistWidth] in Red Blood Cells`, target unit `%`), which is in-target and matches the unstated method and erythrocyte specimen. The earlier pass's guess used `[Ratio]` instead of OMOP's `[DistWidth]` spelling, but semantic search still retrieved the exact target concept at score 0.963.

#### Group 90

Both rows in group 90 share the local code `s-psa-suh,s-psa-v/t` (serum free-to-total PSA ratio) and could be mapped cleanly to `3001784` (`Prostate Specific Ag Free/Prostate specific Ag.total in Serum or Plasma`). Row 155 has strong corroborating evidence (`UNIT` = `%` and `reference_ranges` = `AM[15,]`), while row 156 lacks unit and value data (`evidence_level` = `name`, `value_missing_p` = 100), lowering certainty to `medium`. The candidate pool and the earlier pass's guess both hit the exact right neighbourhood, and no gaps were encountered.

#### Group 91

Both rows in group 91 (`row_id` 157 and 158) represent the local code `u-sakka,leuk` (urine sediment leukocytes) and were mapped to `3035583` (`Leukocytes [#/area] in Urine sediment by Microscopy high power field`). Row 157 provides `u/field`, integer deciles `0-10`, and reference ranges `AF[0,4] AM[0,4]`, which confirm a per-HPF count; row 158 lacks `UNIT` and values (`evidence_level` = `name`), but shares the `AF[0,4] AM[0,4]` reference range supporting `[#/area]` rather than `#/volume`. The main ambiguity is method specificity: `u-sakka,leuk` does not explicitly state manual HPF microscopy versus automated count or no method, leaving `1092217` (methodless, 0 records) and `3051014` (`Automated count`, 1.4M records) as plausible alternatives. The candidate list contained all relevant LOINC options and the earlier pass's guess matched `3035583` appropriately.

#### Group 92

Both rows in group 92 represent `l-sauvat` (band form neutrophils as a percentage of leukocytes in blood) and map cleanly to `3004809` (`Band form neutrophils/Leukocytes in Blood`). The candidate list contained the exact un-qualified LOINC concept alongside manual, automated, body fluid, and absolute count variants. The earlier pass's guess (`Neutrophils.band/100 leukocytes in Blood`) accurately retrieved the relevant neighborhood, and the Finnish `L-` prefix together with the `[1,6]` reference range allowed mapping row 160 despite its missing unit and values.

#### Group 93

Group 93 contains a single row (`row_id` 161, `-caio7.4`), which could be mapped to `3016431` (`Calcium.ionized [Moles/volume] adjusted to pH 7.4 in Serum or Plasma`). The analyte, pH 7.4 adjustment, and molar concentration unit (`mmol/l`) are unambiguous, but the local code lacks a specimen prefix before the hyphen, leaving `Serum or Plasma` versus `Blood` (`3048816`) uncertain. Having the source specimen metadata or value/reference range distributions alongside the bare mnemonic would resolve this ambiguity without relying on `record_count` tie-breaking.

#### Group 94

All four rows in group 94 (`p-caion7.4` and `s-caion7.4`) mapped cleanly to `3016431` (`Calcium.ionized [Moles/volume] adjusted to pH 7.4 in Serum or Plasma`). The candidate list contained the exact in-target LOINC concept with high usage (`288,870` records), and the earlier pass's guess pointed directly to the right neighborhood. Rows `163` and `165` lacked units and value deciles (`evidence_level` = `name`), though row `165` still carried an adult female reference range (`AF[1.16,1.3]`) that confirmed molar concentration, whereas row `163` had to rely on standard Finnish SI reporting conventions (`medium` certainty).

#### Group 95

Both rows in group 95 (166 and 167) represent `p-ca(7.4)` and map cleanly to `3016431` (`Calcium.ionized [Moles/volume] adjusted to pH 7.4 in Serum or Plasma`). Although `LongName` and `analyte_meaning` were empty in the input table, the `(7.4)` qualifier in `TEST_NAME` combined with the `1.15-1.3` reference ranges unambiguously identifies pH-adjusted ionized calcium in `mmol/L` rather than total calcium. The candidate list contained the exact in-target LOINC concept, and the earlier pass's guess matched it accurately.

#### Group 96

All three rows in group 96 represent ionized calcium adjusted to pH 7.4 (`ca++/7.40` and `fs-ca++/7.40`) and were mapped to `3016431` (`Calcium.ionized [Moles/volume] adjusted to pH 7.4 in Serum or Plasma`). Rows 168 and 169 lack a specimen prefix in `TEST_NAME`, leaving `3048816` (`... in Blood`) as an alternative if any laboratories report whole-blood ionized calcium under `ca++/7.40`; notably, row 169 is labeled `evidence_level` `name` even though its `reference_ranges` (`1.16-1.3`) clearly establish `[Moles/volume]`. For row 170 (`fs-ca++/7.40`), the earlier guess appropriately requested `--fasting`, but no fasting concept exists in the retrieved candidate list, so the plain Serum or Plasma concept was chosen per the fallback rule.

#### Group 97

Group 97 contains a single row (row_id 171, `p-amyl.` in `u/l`). It maps cleanly to `3016771` (Amylase [Enzymatic activity/volume] in Serum or Plasma) based on the plasma prefix `p-`, the amylase abbreviation `amyl.`, and the enzymatic activity unit `u/l`. Note that `value_missing_p` is 0 yet `value_deciles` is empty, though the name and unit are already sufficient for high certainty.

#### Group 98

Both rows (`172` and `173`) represent the same local code `p-at3.` (Finnish `P-AT3`, plasma antithrombin III activity) and were mapped to LOINC `3018676` (`Antithrombin [Units/volume] in Platelet poor plasma by Chromogenic method`). Row `172` explicitly carries `%` as its unit (`95%` share) with deciles `83-124` and reference ranges `85-125`, and row `173` has no unit but shows the exact same distribution (`88-123`, reference ranges `84.45-120.75`). The main gap in the candidate list is the absence of a methodless LOINC concept (or a `%` relative activity property concept), forcing selection of a `Chromogenic method` concept with `target_unit` `10*3.[iU]/L` (`100% = 1 kIU/L`) over SNOMED `4268295` (`Plasma antithrombin III activity`, `1,162,770` records). The earlier guess (`Antithrombin [Units/volume] in Plasma`) pointed to the right analyte neighbourhood despite omitting `Platelet poor` and the method.

#### Group 99

All four rows in group 99 could be mapped cleanly to `in_target` LOINC concepts for mercury (`b-hg` and `u-hg`). Rows 174 and 176 have `name+unit` evidence (`nmol/l`) confirming molar concentration (`[Moles/volume]`) with high certainty. Rows 175 and 177 lack both units and numeric values (`value_missing_p` = 100%, `evidence_level` = `name`), so they were mapped to the standard Finnish SI `[Moles/volume]` concepts with `low` certainty and the corresponding `[Mass/volume]` concepts noted as alternatives. The candidate list contained all necessary Blood and Urine LOINC concepts, and the earlier guesses were accurate.

#### Group 100

Group 100 contained a single row (`row_id` 178, `igehevonen`), which could be mapped to `3010726` (`Horse dander IgE Ab [Units/volume] in Serum`) based on the Finnish allergen name (`ige` + `hevonen`), `u/ml` unit, and typical specific IgE deciles (`0.14` to `6.7`). Certainty is `medium` rather than `high` because the local code lacks both a specimen prefix and `LongName` detail distinguishing dander (`3010726`) from epithelium (`3022101`) or hair+dander (`3035633`). The candidate list covered the relevant `in_target` horse allergen IgE concepts well, and the earlier guess matched the highest-count standard target concept.

#### Group 101

Group 101 has a single row (`bm-tel-qr`, row 179), which could be mapped to `43055187` (`t(12;21)(p13;q22.3)(ETV6,RUNX1) fusion transcript/control transcript [# Ratio] in Bone marrow by Molecular genetics method`). The candidate pool contained all relevant LOINC variants (`[Presence]`, `[# Ratio]`, `Bone marrow`, `Blood or Tissue`), even though the earlier pass's guess omitted the quantitative ratio property and used a combined `Blood or Marrow` system. The main ambiguity in this row comes from the Finnish metadata itself: `TEST_NAME` (`bm-tel-qr`) and the start of `LongName` (`Bm-`) specify bone marrow, whereas the body of `LongName` says `verestä` (from blood), and the extract has no unit or numeric values (`value_missing_p` = 100) to confirm whether results are reported as a quantitative ratio or qualitatively.

#### Group 102

Group 102 contained a single row (`b-tvk`, `B -Täydellinen verenkuva`), which was mapped to `42870592` (`CBC W Differential panel, method unspecified - Blood`). The candidate list covered all relevant CBC differential panel variants in `in_target` concepts, and the earlier pass's guess (`CBC W Differential panel - Blood`) retrieved the exact target neighborhood cleanly; the only decision point was avoiding adding an unstated `Auto` method (`40760140`) since the Finnish code name leaves the differential method unspecified.

#### Group 103

Group 103 contains a single row (`181`, `ts-pad-ev`) with no `LongName`, no `UNIT`, and 100% missing numeric values (`N[524];AA[99]`). The earlier pass guessed `Microscopic observation [Identifier] in Tissue`, which yielded an un-methoded `in Specimen` concept (`1091136`) and nine stain- or mount-specific `in Tissue` concepts (`3021269` `Other stain`, `3011173` `Hematoxylin and eosin stain` with 49,040 records, etc.), with no un-methoded `in Tissue` concept available. I mapped to `1091136` with `low` certainty to avoid inventing a stain method for an undocumented `-ev` suffix, while flagging `3021269` and `3011173` as alternatives depending on whether `-ev` denotes a special stain (`erityisvarjays`) or standard histology.

#### Group 104

Both rows (182 and 183) represent the same Finnish code `s-prlrec` (serum prolactin recovery, with `%` in row 182 and missing unit in row 183, both showing deciles around 59-86 typical of recovery percentages). Neither row could be mapped to LOINC because all LOINC candidates retrieved were plain or challenge-test prolactin concentrations (`[Mass/volume]` or `[Units/volume]`), with no LOINC recovery or monomeric/total ratio concept present in the candidate list. Both rows were therefore mapped to the in-target SNOMED concept `44809987` (`Serum prolactin polyethylene glycol recovery measurement`) with `medium` certainty, noting `37171541` (`Monomeric prolactin/total prolactin ratio in serum`) as an alternative since `s-prlrec` does not explicitly name PEG. The earlier guess (`Prolactin recovery [Ratio] in Serum or Plasma`) correctly identified the recovery concept rather than plain prolactin, though the semantic search still mostly surfaced standard prolactin concentration LOINC codes.

#### Group 105

Group 105 contains a single row (184, `p-gfr-kre`), which has no recorded unit but clear eGFR deciles (`46` to `109`). The earlier pass's guess pointed to a generic creatinine-based GFR concept without a named equation, which is not present in the retrieved candidate list—all creatinine-based candidates specify MDRD, CKD-EPI, Schwartz, or CKiD. I mapped to `40771922` (`... by based on 1.73 sq M`) to avoid inventing an unstated formula, while listing CKD-EPI (`40764999`) and MDRD (`46236952`) as alternatives; adding the generic creatinine-based LOINC concept to the target/candidate pool would resolve this gap.

#### Group 106

Both rows in group 106 (row 185 and row 186) represent the same Finnish concatenated order-component code `p-krea+gfr,pt-gfre-md` (plasma creatinine + estimated GFR by MDRD, reporting the `Pt-GFRe-MD` sub-component) and map cleanly to `46236952` (`Glomerular filtration rate [Volume Rate/Area] in Serum, Plasma or Blood by Creatinine-based formula (MDRD)/1.73 sq M`). Row 185 has complete unit (`ml/min/173m2`), value decile, and reference range evidence, while row 186 lacks a unit and has 97.14% missing numeric values (likely reflecting non-numeric `>60` reporting in Finnish MDRD outputs, consistent with `AF[60,]` and `N`/`L` flags). The candidate list included the exact required `in_target` concept and the earlier guess closely matched it, though `target_unit` is listed as `mL/min` without `/1.73m2` in the candidate metadata.

#### Group 107

Group 107 contained a single row (`kalium,kokoveren`, row 187), which mapped cleanly with high certainty to `3005456` (`Potassium [Moles/volume] in Blood`). The Finnish name explicitly specifies both the analyte (`kalium`) and whole blood (`kokoveren`), matching `UNIT` (`mmol/l`). Note that the observed `value_deciles` (39.2 to 49.8 mmol/l, all flagged normal) reflect total whole-blood potassium including intracellular red-cell potassium rather than plasma/extracellular potassium (~3.5-5.0 mmol/l), though both map to the same LOINC concept.

#### Group 108

Group 108 contained a single row (`row_id` 188, `s-aspvere`), which mapped cleanly to `3017986` (`Aspergillus versicolor IgE Ab [Units/volume] in Serum`). Even without a `LongName` in the national table, the Finnish abbreviation (`s-` for serum, `aspver` for *Aspergillus versicolor*, and trailing `e` for IgE), the `u/ml` unit, and the low numeric deciles (0 to 0.03) all agree with specific IgE testing in `[Units/volume]`. The candidate list was appropriate and the earlier guess matched the best target concept.

#### Group 109

Group 109 contains a single row (`mrsaperin`, row_id 189), which was mapped to the generic specimen MRSA culture concept (`3019902`) with low certainty. The earlier pass correctly interpreted `mrsaperin` as MRSA in perineum, and the retrieved candidates covered MRSA culture across several anatomical sites (Genital, Skin, Nose, Pharynx, Axilla) plus generic `Specimen`, but lacked both a perineum-specific LOINC concept and a methodless LOINC concept. Adding a LOINC concept for MRSA in Perineum (or anorectal/perineal specimen) and a methodless MRSA `[Presence]` concept to the candidate pool would improve precision for this local screening code.

#### Group 110

Both rows in group 110 share the local code `u-kreintp` without a `LongName` or `analyte_meaning`. Row 190 could be mapped with medium certainty to `Creatinine [Moles/volume] in Urine` (3009508) because the `mmol/l` unit, deciles (2.4-13.5), and reference range (`AF[3,16.86]`) match spot urine creatinine, though the `intp` part of the mnemonic remains opaque. Row 191 has `evidence_level` `name` only and was mapped to the same SI substance concentration concept with low certainty. The candidate list covered the needed urine creatinine concepts well, and the earlier guess matched the best available candidate, though missing national code metadata (`LongName`) for `u-kreintp` limits certainty.

#### Group 111

All 14 rows in group 111 represent Finnish urea assays across 24-hour urine (`du-urea`), fasting plasma/serum (`fp-urea`, `fs-urea`), plasma/serum (`p-urea`, `s-urea`), peritoneal dialysis fluid (`pd-urea`), secretion/body fluid (`se-urea`), and spot urine (`u-urea`), and all could be mapped to `in_target` LOINC concepts. Two notable issues appeared: first, no `--fasting` LOINC concept for Urea was present in the candidate list (or LOINC may lack one), forcing `fp-urea` and `fs-urea` (rows 193-196) to fall back to the plain `Urea [Moles/volume] in Serum or Plasma` (`3020779`); second, `du-urea` (row 192) lacked a unit and showed an unusually low reference range `AF[34.24,55.16]` compared to typical 24h urine molar urea excretion (250-600 mmol/24h), leaving ambiguity between `mmol/(24.h)` (`3036525`), `g/(24.h)` (`3050448`), and `mmol/L` (`3015672`). Rows with missing units (194, 196, 198, 200, 203, 205) were mapped using SI molar defaults and reference ranges where present, with lowered certainty.

#### Group 112

Both rows in group 112 (`kreapika` and `p-kreapika`) could be mapped to `in_target` LOINC concepts for creatinine in `umol/L`. Row 207 (`p-kreapika`) explicitly specifies a plasma specimen (`p-`) and maps cleanly to `3020564` (`Creatinine [Moles/volume] in Serum or Plasma`). Row 206 (`kreapika`) lacks a specimen prefix and is a rapid/point-of-care test (`pika`), which in clinical practice may use whole blood or plasma/serum, so `46235076` (`Creatinine [Moles/volume] in Serum, Plasma or Blood`) was chosen over the narrower `3020564` (`Serum or Plasma`) and `40762887` (`Blood`), with both listed as alternatives. No candidate in the pooled list carried a rapid-test or point-of-care method qualifier matching `pika`.

#### Group 113

Both rows in group 113 (`p-traika`, Plasma thrombin time) map cleanly to LOINC `3036489` (`Thrombin time`, `in_target` = TRUE, `target_unit` = `s`). Row 208 provides strong corroborating evidence (`UNIT` = `s`, deciles 19–26 s), while row 209 lacks a unit and value distribution (`evidence_level` = `name`, `value_missing_p` = 80.1) so its certainty is `medium`. The remaining candidates were over-qualified variants (control plasma, high-dose thrombin, heparinase addition, factor substitution mixing tests, `%` ratio, or blood interpretation) that are not supported by the bare `p-traika` code. The earlier pass's guess (`Thrombin time in Plasma`) retrieved the appropriate LOINC neighborhood effectively.

#### Group 114

Group 114 contains a single row (`p-larvvva`) with `evidence_level = name`, `value_missing_p = 100`, and no `LongName` or `UNIT`. It was mapped with `low` certainty to `3015350` (`Toxocara sp Ab [Presence] in Serum`), matching the unspecific antibody abbreviation `larvvva` (larva migrans / *Toxocara* vasta-aineet) rather than narrowing to *T. canis* IgG (`3023649`) or adding an unstated immunoassay method (`36031863`). Gaps in the candidate list and data: no `in Plasma` or `in Serum or Plasma` LOINC candidate was present to match the `p-` prefix, and the absence of `LongName` or any non-missing values prevents confirming whether the lab reports qualitative results or quantitative units (`3040489`).

#### Group 115

Both rows in group 115 represent the same Finnish code `b-la` (`B -Lasko`, erythrocyte sedimentation rate) and map cleanly to LOINC `3015183` (`Erythrocyte sedimentation rate [Velocity] in Red Blood Cells`), which is `in_target` with `target_unit` `mm/h` and high usage. Row 211 has full `name+unit+values` support in `mm/h`, while row 212 has `evidence_level` `name` (100% missing values and no unit) and therefore receives `medium` certainty, though its reference ranges match `mm/h` as well. The candidate list included the right methodless LOINC concept alongside SNOMED concepts and method-specific LOINC variants (Westergren, Zetafuge), which were appropriately excluded because `B -Lasko` states no method.

#### Group 116

Both rows in group 116 represent the same Finnish code `l-liuska` (segmented neutrophils as a percentage of leukocytes) and map cleanly to `3017354` (`Segmented neutrophils/Leukocytes in Blood`). The candidate list contained all relevant options, including the exact methodless target concept as well as automated, manual, body-fluid, and absolute-count variants. Row 213 has `high` certainty backed by `%` units, value deciles, and reference ranges, whereas row 214 is rated `medium` because `UNIT` and `value_deciles` are absent (`evidence_level` is `name`), although its `reference_ranges` (`~40-75`) still confirm the percentage scale. The earlier guess (`Segmented neutrophils/100 leukocytes in Blood`) matched the intended concept well and guided the search to the right LOINC family.

#### Group 117

Both rows of `u-levyepi` (squamous epithelial cells in urine) could be mapped cleanly by unit: row 215 (`e6/l`) to `[#/volume]` (`3009220`) and row 216 (`u/field`) to `[#/area]` (`1092204`). Two minor gaps in the candidate list lower certainty from high to medium: for row 215, there is no methodless `Epithelial cells.squamous [#/volume] in Urine` candidate (forcing a choice between `in Urine sediment` and `in Urine by Automated count`); for row 216, `u/field` does not specify HPF vs LPF or manual vs automated microscopy, so the methodless `1092204` was chosen over higher-count method-specific candidates (`3001008`, `3029162`, `3046731`), even though `1092204` currently has `record_count` 0.

#### Group 118

Both rows in group 118 (`b-leuc`) mapped cleanly to `3010813` (`Leukocytes [#/volume] in Blood`), which is `in_target` with matching `target_unit` `10*9/L`. Row 217 has full confirmation from `e9/l`, deciles (`4.6-11.2`), and reference ranges (`3.4-8.2`), whereas row 218 lacks unit and values (`evidence_level` = `name`) so its certainty is `medium`. The candidate list was complete and no guesses led the search astray.

#### Group 119

Group 119 contains a single row (row_id 219, TEST_NAME `reuma`) with `evidence_level` `name`, no `LongName`, no `UNIT`, and 100% missing values. I mapped it with low certainty to `3021614` (`Rheumatoid factor [Units/volume] in Serum or Plasma`), the standard quantitative LOINC concept used heavily in OHDSI (`record_count` 3,621,630), because the code lacks a qualitative `-O` suffix. However, because no numeric values or units were captured in this extract, qualitative (`3043745`) or titer (`3026797`) rheumatoid factor concepts remain plausible alternatives. Having original text results or source laboratory descriptions for uncoded local names like `reuma` would resolve whether this was quantitative, qualitative, or a panel.

#### Group 120

Group 120 contains a single straightforward row (`p-cl:`, row 220) representing plasma chloride in `mmol/l`. All evidence (`TEST_NAME`, `UNIT`, and `value_deciles` 99-111) aligns directly with `3014576` (`Chloride [Moles/volume] in Serum or Plasma`). No gaps or issues in the candidate list.

#### Group 121

Group 121 contains a single row (`cldinho`, row 221) with `evidence_level` `name` and no `LongName` or decoded prefix/suffix. It decodes clearly to `ClDiNhO` (Clostridioides difficile nucleic acid qualitative detection), but lacks a specimen prefix (`F-`) and does not specify whether plain organism DNA or toxin genes are targeted. The earlier pass guessed `Clostridioides difficile [Presence] in Stool by NAA with probe detection`, which assumed stool as the specimen; choosing `40764128` (`in Specimen`, 13,720 records) avoids inventing an unstated specimen while preserving `DNA` and `[Presence]`, with `3966351` (`in Stool`) and `3051552` (`toxin genes ... in Stool`, 5.5M records) flagged as alternatives for human review.

#### Group 122

Group 122 contains a single row (222, `f-calpro2` in `ug/g`), which mapped cleanly with high certainty to `3048689` (`Calprotectin [Mass/mass] in Stool`). The `f-` prefix, `ug/g` unit (matching `/10*6`), and numeric distribution `[29..1258]` all agree, and the correct LOINC concept was present in the candidate list with high network usage.

#### Group 123

Group 123 contains a single row (row 223, `u-kemseul,prot`), which was mapped to `Protein [Presence] in Urine by Test strip` (3014051). The high missing-value rate (89.56%) and integer deciles `[1, 1, 1, 1, 1, 2, 2, 2, 2]` support qualitative/semi-quantitative dipstick reporting rather than a mass concentration, and `kemseul` (kemiallinen seulonta) refers to urine dipstick chemical screening in Finnish laboratory practice. Because `kemseul` does not literally contain the word test strip and no `UNIT` or `LongName` is present, certainty is set to `medium` with `Protein [Presence] in Urine` (3037185) noted as an alternative. The candidate list covered all relevant qualitative and quantitative urine protein concepts well, and the earlier guess matched appropriately.

#### Group 124

Group 124 contained a single row (`224`, `e-mchp`), which mapped cleanly to `3035941` (`MCH [Entitic mass]`) based on the code, `pg` unit, reference ranges (`[27,33]`), and value deciles (`27.5-32.1`). The candidate list included the standard unmethoded concept alongside `Automated count` and substance-based (`fmol`) variants, so no concept was missing. Although `LongName` was absent and the trailing `p` in `e-mchp` is not explained by the national table, the evidence strongly supports plain `MCH [Entitic mass]`.

#### Group 125

Both rows in group 125 (`row_id` 225 and 226) represent the same local code `p-crp.` (plasma C-reactive protein) and were mapped to `3020460` (`C reactive protein [Mass/volume] in Serum or Plasma`). Row 225 has full `name+unit+values` evidence (`mg/l`, deciles 2 to 106, `AF[,10]`) confirming standard quantitative mass concentration rather than a high-sensitivity assay. Row 226 lacks `UNIT` and numeric values (`evidence_level` = `name`), so certainty was set to `medium`, though its reference ranges `AF[,10] AM[,10]` still corroborate quantitative `mg/l` measurement. No candidate gaps or misleading guesses occurred in this group.

#### Group 126

Group 126 contained a single row (`227`, `fs-jc-pept`), which mapped cleanly to `3032836` (`C peptide [Moles/volume] in Serum or Plasma --fasting`, `in_target` = TRUE, `target_unit` = `nmol/L`). Although the national `LongName` was missing and `TEST_NAME` contained an unexplained `j` before `c-pept`, the `fs-` fasting serum prefix, `nmol/l` unit, and value deciles (`0.37`–`1.8`) independently confirmed fasting C-peptide in molar concentration, and the candidate list included the exact fasting molar concept.

#### Group 127

Both rows of `vp-na` (rows 228 and 229) were mapped to `3019550` (`Sodium [Moles/volume] in Serum or Plasma`), with `3041473` (`Sodium [Moles/volume] in Venous blood`) as the main alternative. **Candidate gap:** Finnish `vP-` stands for venous plasma (`laskimoplasma`), which neither LOINC nor the candidate table models directly; the earlier guess (`Sodium [Moles/volume] in Venous plasma`) does not exist as a LOINC concept, forcing a choice between dropping the venous qualifier (`Serum or Plasma`) or changing plasma to whole blood (`Venous blood`). **Data/decoding note:** `suffix_meaning` automatically decoded `-na` as `Native preparation`, which is false because `na` is the analyte (`Natrium`), and `prefix_meaning` failed to decode `vp-`.

#### Group 128

Both rows 230 and 231 represent `ap-na` (arterial plasma sodium) and were mapped to `3043706` (`Sodium [Moles/volume] in Arterial blood`), as no `Arterial plasma` sodium concept exists in the candidate list. Note two process issues in the input metadata: `suffix_meaning` misparsed the analyte `-na` (Natrium) as `Native preparation`, and `prefix_meaning` was blank because the `ap-` (arterial plasma) prefix was not decoded. While row 230 had full unit and decile evidence, row 231 lacked both `UNIT` and `value_deciles` and relied on the code and the `AM[137,144]` reference range.

#### Group 129

Both rows (232 and 233) represent `cp-na` (capillary plasma sodium) and were mapped to `Sodium [Moles/volume] in Serum or Plasma` (3019550), with row 232 at medium certainty and row 233 at low certainty due to missing unit and values. The candidate list lacks an exact `Capillary plasma` LOINC concept because LOINC does not subdivide `Serum or Plasma` by draw site, forcing a trade-off between preserving the plasma matrix (`3019550`) and preserving the capillary collection site (`3038702`, `Sodium [Moles/volume] in Capillary blood`). Additionally, the automated `suffix_meaning` parser falsely decoded `-na` as `Native preparation` when `na` is actually the analyte Natrium.

#### Group 130

Group 130 consists of a single row (`row_id` 234, `ca-ionpika`). It mapped cleanly on analyte and unit (`Calcium.ionized [Moles/volume]`) to `3021119` (`Calcium.ionized [Moles/volume] in Blood`), supported by the `mmol/l` unit, deciles (1.10-1.27), and reference ranges (1.16-1.30). Two uncertainties remain: `ca-ionpika` lacks a specimen prefix (though `pika` points toward whole blood POC testing rather than serum/plasma or a specific arterial/venous/capillary draw), and no candidate reflects a rapid/POC method qualifier.

#### Group 131

Group 131 contains a single row (`p-na-pika`, `row_id` 235) with `name+unit` evidence (`mmol/l`). It was straightforwardly mapped to `3019550` (`Sodium [Moles/volume] in Serum or Plasma`), matching the `p-` plasma prefix, `na` analyte, and `mmol/l` unit. The `-pika` (rapid test) suffix had no corresponding method-qualified candidate in the retrieved list (which focused on specimen and timing variants), likely because the earlier guess omitted the rapid-test qualifier and because LOINC typically represents plasma sodium without a rapid-test method.

#### Group 132

Both rows in group 132 (`row_id` 236 and 237) represent the local code `fiddpika` (fibrin D-dimer rapid test) and were mapped to `42870366` (`Fibrin D-dimer [Mass/volume] in Blood by Rapid immunoassay`). Row 236 carried `mg/l` (matching the target unit `mg/L`), while row 237 lacked a unit and was mapped at `low` certainty based on standard Finnish reporting practice. The earlier `loinc_name_guess` (`Fibrin D-dimer [Mass/volume] in Serum or Plasma`) missed the `pika` (rapid test) qualifier in the code, though the pooled candidate list still included the rapid immunoassay concept. A gap in the candidate list is that no rapid immunoassay concept exists for plasma or unspecified specimen, nor is FEU vs DDU distinguishable from `fiddpika` alone.

#### Group 133

Both rows of group 133 (`p-pctpika`) were mapped to **3046279** (`Procalcitonin [Mass/volume] in Serum or Plasma`). Row 238 has strong corroborating evidence (`ug/l` and quantitative values `0.06-2.1`), while row 239 lacks both a unit and numeric values and therefore receives `medium` certainty. The `pika` element in the code denotes a rapid test, but the candidate list contains only the methodless concept and generic `by Immunoassay` (**44817130**), with no rapid-test-specific concept; the methodless standard concept was chosen rather than substituting generic `by Immunoassay`. The earlier pass's guess pointed directly to **3046279** and aligned with the row evidence.

#### Group 134

Group 134 contained a single row (`240`, `scl-70-ab`) with `evidence_level` `name` and 100% missing numeric values. It was mapped with `low` certainty to `3014568` (`SCL-70 extractable nuclear Ab [Presence] in Serum`), preferring the methodless, `in_target` concept with the highest `record_count` (109,190). Two gaps limit confidence: the local code lacks both a specimen prefix and a quantitative/qualitative suffix (`-O`), and the candidate list retrieved from the earlier pass's guess (`Scl-70 extractable nuclear Ab in Serum`) contained only `[Presence]`, `[Titer]`, and out-of-target `[Measurement]` concepts without any `[Units/volume]` option.

#### Group 135

All four rows in group 135 could be mapped to standard LOINC concepts for native (double-stranded) DNA antibodies (`dnan-ab`). Rows **242** (`s-dnan-ab`, `iu/ml` with matching deciles `1` to `20`) and **243** (`s-dnan-ab`, `titre`) had clear unit evidence and mapped with high certainty to `3023420` and `3007916`. Rows **241** (`pf-dnan-ab`) and **244** (`s-dnan-ab`) lacked both units and numeric values (`value_missing_p = 100`), lowering certainty to `low` because dsDNA antibodies can be reported as `[Units/volume]`, `[Titer]`, or `[Presence]`. For row **241**, the candidate list lacked a methodless `in_target` concept in Pleural fluid (only `by Immunoassay` / `by Immunofluorescence` `in_target` concepts or an out-of-target `[Measurement]` concept `645483` were available), forcing reliance on the least-restrictive immunoassay candidate `40765954`. The earlier guesses accurately identified `dnan` as double-stranded DNA across all four rows.

#### Group 136

Group 136 contains a single sparse row (`row_id` 245, `s-rnpo2ab`, n=13) with `evidence_level` `name`, no `LongName`, no `UNIT`, and 100% missing numeric values. The earlier pass's guess (`Ribonucleoprotein extractable nuclear Ab in Serum`) retrieved the right RNP antibody candidates in Serum, including both methodless `[Units/volume]` (`3006999`) and `[Presence]` (`3008025`). The row was mapped with `low` certainty to `3006999` rather than `[Presence]` because `s-rnpo2ab` lacks a standard `-O` suffix, though the unexplained `o2` substring leaves genuine ambiguity that local code metadata or a `LongName` would resolve.

#### Group 137

Both rows of `transf-sat` (row 246 with `%` and numeric deciles, row 247 without a recorded unit) could be mapped to `3000185` (`Iron saturation [Mass Fraction] in Serum or Plasma`). The main ambiguity is between `[Mass Fraction]` (`3000185`, 9.2M records) and `[Molar fraction]` (`3009814`, 308k records), as both report in `%` and yield the same percentage value for iron/TIBC saturation, while the local code `transf-sat` omits both a specimen prefix and `LongName` metadata. The earlier pass's guess pointed directly to the highest-count matching LOINC concept, and the candidate list contained the relevant options.

#### Group 138

Group 138 contains a single row (row_id 248, `-transferriini` in `g/l`), which mapped cleanly to `3004789` (`Transferrin [Mass/volume] in Serum or Plasma`). The specimen prefix appears truncated before the hyphen, so specimen selection rests on `g/l` being the standard clinical unit for serum/plasma rather than urine transferrin, warranting `medium` certainty. Also, `value_missing_p` is 0 yet `value_deciles` and `reference_ranges` are empty in the extract, which prevented confirming the expected ~2-3.6 g/L range.

#### Group 139

Both rows in group 139 share the local code s-c-ancif (serum cytoplasmic/classic ANCA by immunofluorescence) and map to OMOP concept 3004383 (Neutrophil cytoplasmic Ab.classic [Titer] in Serum by Immunofluorescence). Row 249 has explicit titre units, dilution deciles, and reference ranges up to 20, making the mapping high certainty. Row 250 lacks a unit and has 99.81% missing numeric values, likely because negative or below-cutoff (<20) results are stored as text; its [0,20] reference ranges support the titer concept, though a [Presence] candidate was absent from the pool as an alternative. The earlier pass guessed '.cytoplasmic' instead of LOINC's '.classic' term, which still successfully retrieved the right concept.

#### Group 140

Both rows in group 140 carry the local code `p-psa-i` (Plasma PSA-indeksi, the free-to-total PSA ratio), which is absent from the national code table (`LongName` empty). Row 251 (`name+unit+values`) maps with high certainty to `3001784` (`Prostate Specific Ag Free/Prostate specific Ag.total in Serum or Plasma`, `target_unit` `%`, 2.17M records) supported by `UNIT` `%`, deciles `8.7-28.4`, and reference range `AM[10,100]`. Row 252 (`name` only, 100% missing values and no unit) also maps to `3001784` based on the code and standard Finnish practice, with `medium` certainty and `43055410` (`[Pure mass fraction]`) noted as an alternative since no unit fixes `%` vs unitless fraction. The candidate pool was well-targeted by the earlier guess and required no out-of-target fallbacks.

#### Group 141

Both rows in group 141 (`row_id` 253 and 254) represent `b-inr` (Blood INR) and mapped cleanly to `3032080` (`INR in Blood by Coagulation assay`), which matches the blood specimen prefix `b-`, the dimensionless ratio `inr` (in row 253), and carries the largest OHDSI record count (116,475,150). Row 254 lacked a unit and numeric values (`evidence_level` `name`), lowering its certainty to `medium`, though INR has only one standard quantity type. The earlier guess `INR in Blood` retrieved the appropriate LOINC and SNOMED concepts without issues; the only minor note is that LOINC includes `by Coagulation assay` as the standard method where the Finnish code `b-inr` does not explicitly name a method.

#### Group 142

Both rows in group 142 (`row_id` 255 and 256, `b-inr-pt`) were mapped to **3032080** (`INR in Blood by Coagulation assay`). Row 255 has strong corroborating evidence (`UNIT` = `inr`, deciles 1.0–1.3), whereas row 256 lacks a unit and has 87.23% missing values, lowering its certainty to `medium`. The candidate list was complete and appropriate, with the earlier pass's guess matching the right concept. One minor gap in the national code metadata (`LongName` empty) leaves it slightly ambiguous whether `-pt` refers to prothrombin time (`PT`) or `pikatesti` (point-of-care test, which could occasionally reflect capillary blood `3051593`), though the `b-` prefix supports `Blood`.

#### Group 143

Group 143 contains a single local point-of-care code (`oma-na+epoc`, row 257) with no `UNIT` or `LongName` metadata. It could be mapped using the analyte abbreviation (`na+`), the analyzer name (`epoc`, a whole-blood POC system), and the value deciles (133-144 mmol/l) to `Sodium [Moles/volume] in Blood` (`3000285`). The candidate list covered all relevant sodium specimens well, and the earlier guess matched the best candidate.

#### Group 144

Group 144 contains a single row (258, `u-ominp-h`), which clearly measures urine specific gravity based on the `u-` prefix, `ominp` stem (ominaispaino), and deciles `1.005`-`1.026`. The main gap in the candidate list is the absence of a methodless LOINC concept (`Specific gravity of Urine`), leaving only SNOMED methodless concepts with 0 OHDSI records (`4147583`, `35609595`) or LOINC concepts with specific methods (`Test strip`, `Refractometry`, `Automated test strip`). Because the `-h` suffix has no decoded `suffix_meaning` or `LongName`, `3000330` (`Specific gravity of Urine by Test strip`) was chosen with `medium` certainty as the highest-count LOINC candidate.

#### Group 145

All 10 rows in group 145 were mapped to in-target LOINC concepts for `Mononuclear cells/Leukocytes` across five body fluids (`as-` ascitic/peritoneal fluid, `li-` cerebrospinal fluid, `pd-` peritoneal dialysis fluid, `pf-` pleural fluid, and `sy-` synovial fluid), preferring unmethoded concepts over `by Manual count` or `by Automated count` variants because no method was stated in `TEST_NAME`. The five rows with `UNIT` = `%` (and row 262 with `reference_ranges` `[94,100]`) had strong evidence, whereas the unitless rows (260, 264, 266, 268) were assigned medium certainty; notably, row 268 (`sy-mononuk` without a unit) shows lower deciles `0.18, 0.38, 0.75` mixed with `4..66`, likely reflecting mixed decimal-fraction and percentage reporting, and no `[#/volume]` candidates were retrieved for pleural or synovial fluid to verify or rule out absolute-count reporting.

#### Group 146

Both rows in group 146 share the truncated Finnish code `p-probnp(k` (likely `P-ProBNP` with a truncated local qualifier such as `(kiireellinen)`), which maps cleanly to `Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Serum or Plasma` (`3029187`). Row 269 has strong corroborating evidence from `ng/l`, deciles, and reference ranges, whereas row 270 lacks unit and value data (`evidence_level` = `name`) and therefore carries `medium` certainty with the molar concept (`3029435`) noted as an alternative. The candidate list included all relevant concepts, and the earlier pass's guess was accurate.

#### Group 147

Mapped the single row `campnho` (row 271) to `1092359` (`Campylobacter sp DNA [Presence] in Specimen by NAA with probe detection`). Because `campnho` lacks a specimen prefix and `LongName`, `in Specimen` was chosen over `in Stool` from the earlier guess, which assumed a fecal specimen. All available LOINC candidates specified either probe or non-probe detection rather than plain NAA.

#### Group 148

Group 148 contains a single row (`-chtrnho`, `row_id` 272), which mapped cleanly to `3006093` (`Chlamydia trachomatis DNA [Presence] in Specimen by NAA with probe detection`). The code's leading hyphen indicates an unspecified specimen, matching `in Specimen` rather than the site-specific genital, cervical, or conjunctival candidates, and the `-o` suffix, `(kval)` label, 100% missing numeric values, and `N`/`A` flags confirm `[Presence]`. Note that Finnish `nukleiinihappo` (`nh`) covers nucleic acid tests broadly without distinguishing DNA from rRNA or probe from non-probe NAA, though `3006093` is the standard high-usage LOINC concept (1.45M records) and no generic nucleic acid concept was in the candidate list.

#### Group 149

Group 149 contained a single unprefixed code (`infbnho`, row 273) which was mapped to `3038288` (`Influenza virus B RNA [Presence] in Specimen by NAA with probe detection`). The candidate list covered the relevant `Specimen` and specific respiratory specimen concepts well, and the earlier guess matched the generic specimen concept appropriately; the main uncertainty is whether downstream users expect the generic `Specimen` concept (matching the lack of specimen prefix) or `Respiratory system specimen` (`37021252`), which dominates OHDSI record counts.

#### Group 150

Group 150 contains a single unprefixed code (`pin3nho`, row 274), which was mapped to `3006262` (`Parainfluenza virus 3 RNA [Presence] in Specimen by NAA with probe detection`) with medium certainty. The analyte, qualitative property, and nucleic acid method are clearly supported by `pin3nho`, `analyte_meaning`, and `test_outcome`, and the earlier guess matched the best `in_target` candidate. The main limitation in the candidate list is the absence of a generic `by NAA` concept without the `with probe detection` sub-method, and the lack of specimen information in the local code.

#### Group 151

Group 151 contains a single row (`275`, `f-baktnho`), mapped with **low** certainty to `1092116` (`Bacteria DNA [Presence] in Specimen by NAA with probe detection`). The earlier guess (`Bacteria [Presence] in Stool by NAA with probe detection`) retrieved mostly organism-specific stool PCR concepts (such as *Plesiomonas*, *Campylobacter*, *Yersinia*, *Salmonella*, *Shigella*, and *E. coli*) rather than a stool-specific generic bacteria nucleic acid test or an enteric bacterial panel concept. Because none of the organism-specific `in Stool` candidates fits a generic `f-baktnho` code, `1092116` is the only candidate with the right analyte, property, and method, at the cost of losing the `Stool` specimen specificity.

#### Group 152

Group 152 has a single row (`276`, `-bokanho`, `-Bokavirus, nukleiinihappo (kval)`), which was mapped to `40765161` (`Human bocavirus DNA [Presence] in Specimen by NAA with probe detection`). The earlier pass's guess matched this concept accurately, and the candidate pool provided the appropriate unspecified-specimen concept (`in Specimen`) alongside more specific respiratory, tissue, and BAL variants that would have over-specified the unprefixed `-` code. The only minor limitation is that `nho` specifies nucleic acid amplification without distinguishing probe vs. non-probe detection, and `evidence_level` is `name` (though `(kval)` in `LongName` and `N`/`A` flags in `test_outcome` clearly confirm a qualitative test).

#### Group 153

Group 153 contained a single row (`s-hbvnho`, `row_id` 277), which mapped cleanly to `3022058` (`Hepatitis B virus DNA [Presence] in Serum or Plasma by NAA with probe detection`). Although `evidence_level` was `name` with no unit or numeric values, the Finnish code suffix `-o`, the explicit `(kval)` in `LongName`, 100% missing numeric values, and `N[121];A[12]` abnormality flags all confirmed a qualitative presence test, while the `s-` prefix and `nh` (`nukleiinihappo`) established serum specimen and nucleic acid amplification. The candidate list included the exact `in_target` concept and the earlier pass guess matched the evidence.

#### Group 154

All three rows in group 154 represent `p-cmvnh` (`P -Cytomegalovirus, nukleiinihappo (kvant)`) and mapped cleanly to `43055120` (`Cytomegalovirus DNA [Units/volume] (viral load) in Serum or Plasma by NAA with probe detection`). Rows 278 (`iu/ml`) and 279 (`u/ml`) have strong supporting units and value deciles. Row 280 accounts for 81% of records (`n=52104`) and has `value_missing_p` of 99.91% with no `UNIT`, likely because below-limit or textual results (e.g. `<20` or negative) were not captured as numeric values; however, `LongName` `(kvant)` confirms it is quantitative and `reference_ranges` `[,20.08]` rules out log units, leaving only minor ambiguity between `[Units/volume]` and `[#/volume]` (`3012381`). There were no gaps in the candidate list and the earlier pass's guess was accurate.

#### Group 155

Both rows in group 155 share the Finnish code `-ebvnh` (`-Epstein-Barrin virus, nukleiinihappo (kvant)`), where the leading hyphen denotes an unspecified specimen. Row 281 (`u/ml`, numeric deciles 50–120000) maps cleanly to `648911` (`[Units/volume] ... in Specimen`), which is flagged `in_target = FALSE`—indicating a target-list gap, as `in_target` `[Units/volume]` concepts exist only for `Blood` (`1001833`) and `Serum or Plasma` (`3043849`) while `Specimen` is only covered in target for `[#/volume]` (`3000453`), `[Log #/volume]` (`3050637`), and `[Presence]` (`3014258`). Row 282 has no unit and 100% missing values; because `LongName` explicitly states `(kvant)`, it maps as quantitative (`3000453`, `in_target = TRUE`, `record_count = 365,840`) with `low` certainty, while noting `[Units/volume]`, `[Log #/volume]`, and `[Presence]` as alternatives.

#### Group 156

All four rows in group 156 were mapped to `3038058` (`Lymphocytes/Leukocytes in Blood by Manual count`). Rows 283, 285, and 286 have strong evidence (`%` unit, deciles roughly 8-84, and reference ranges `18-52`), whereas row 284 (`b-lymf-m` with `evidence_level` = `name`) lacks unit and values so `3003215` (`Lymphocytes [#/volume] in Blood by Manual count`) remains an alternative. A clear data issue in this group is `suffix_meaning` decoding `-m` as `Supine (lying down)`: in Finnish hematology differential codes (`b-lymf-m`, `l-lymf-m`), `-m` stands for microscopic/manual count rather than patient posture.

#### Group 157

Group 157 contains a single row (`row_id` 287, `lymfosyytit-osuus(diffi)`), which mapped cleanly to `3002030` (`Lymphocytes/Leukocytes in Blood`). The name, `%` unit, deciles (22.4-49.2), and adult female reference range (`AF[20,45]`) all align with blood lymphocyte percentage, and the method-less concept was chosen over automated (`3037511`) and manual (`3038058`) variants because `(diffi)` does not specify the counting method.

#### Group 158

Group 158 contained a single row (`288`, `fb-leukosyytit/ima`), which mapped cleanly to `3010813` (`Leukocytes [#/volume] in Blood`) supported by the name, `e9/l` unit, deciles, and standard Finnish leukocyte reference range `AF[3.4,8.2]`. No `--fasting` variant for blood leukocytes was present in the candidate list (matching the earlier guess `Leukocytes [#/volume] in Blood --fasting`), so the plain concept was selected per the rules; the local `/ima` suffix and missing `LongName` did not block identification, though decoding local hospital suffixes in the table would confirm `/ima`.

#### Group 159

All 7 rows in group 159 mapped cleanly to the two standard, in-target methodless LOINC concepts `3002030` (`Lymphocytes/Leukocytes in Blood`) and `3019198` (`Lymphocytes [#/volume] in Blood`). Even for rows 291 and 293 with `evidence_level` = `name` (missing both unit and numeric values), the `reference_ranges` clearly distinguished absolute counts (1.18-4.41) from percentages (20.59-47.48), and for rows 294-295 lacking a specimen prefix in `lymfosyytit`, the demographic reference ranges confirmed blood rather than body fluid. Notably, row 289 (`b-lymfosyytit` with unit `%`) contains mixed decimal fractions (0.276-0.433) alongside percentages (11.1-40) in `value_deciles`, which downstream ETL should normalize to percentages for `target_unit` `%`.

#### Group 160

Group 160 contains a single row (row 296, `lymfosyytit(b-ly)`), which mapped cleanly with high certainty to `3019198` (`Lymphocytes [#/volume] in Blood`). The name, `e9/l` unit, and adult reference ranges `[1.3, 3.6]` all agree on absolute lymphocyte count in blood without a specified counting method, and the candidate pool provided the exact unmethodized LOINC concept in target.

#### Group 161

Group 161 contained a single row (`row_id` 297, `basofiilisetleukosyytit(b-baso)`), which mapped cleanly with high certainty to `3006315` (`Basophils [#/volume] in Blood`). The Finnish name, embedded `(b-baso)` code, unit `e9/l`, and reference ranges `[0,0.1]` all aligned, and the unmethoded LOINC concept was appropriately present in the candidate list.

#### Group 162

Group 162 contained a single row (`basofiilit,absol.arvot,osatutkimus(b-baso)`), which mapped cleanly and with high certainty to `Basophils [#/volume] in Blood` (3006315). All evidence—the embedded code `(b-baso)`, the Finnish description specifying absolute values, the unit `e9/l`, the value deciles, and the reference ranges—agreed, and the methodless LOINC concept was appropriately present in the candidate list.

#### Group 163

Group 163 contains a single row (`row_id` 299, `l-lylymfosyytit,absoluuttiset/tvk`), which was mapped with high certainty to `3002030` (`Lymphocytes/Leukocytes in Blood`). Although the local string includes the word `absoluuttiset`, the `l-ly` prefix, `UNIT` (`%`), `value_deciles` (`21` to `43`), and `reference_ranges` (`20-45`) unambiguously establish that it reports the percentage of lymphocytes among leukocytes rather than an absolute count. The candidate list was appropriate and complete, and the earlier pass's guess (`Lymphocytes/100 leukocytes in Blood`) successfully retrieved the exact target concept.

#### Group 164

Group 164 contained a single row (`row_id` 300, `basofiilit,absoluuttiset`) which mapped cleanly to `3006315` (`Basophils [#/volume] in Blood`). The name, `e9/l` unit, and value deciles (`0.02` to `0.08`) all aligned with an absolute blood basophil count, and the methodless concept was chosen over the automated/manual count candidates since no method is specified in the local code. No candidate gaps or search issues were observed in this group.

#### Group 165

Group 165 contained a single row (`row_id` 301, `b-eosinofiilit,absoluuttiset` with unit `e9/l`). It mapped cleanly with high certainty to `3013115` (`Eosinophils [#/volume] in Blood`), as the Finnish name specifies absolute eosinophils in blood, the unit `e9/l` confirms `[#/volume]` (`10*9/L`), and no counting method is stated in the code to warrant the automated or manual count variants.

#### Group 166

Both rows (302 and 303) for `l-monosyytit,automaatio` mapped cleanly with high certainty to `3011948` (`Monocytes/Leukocytes in Blood by Automated count`). The `L-` prefix indicates the leukocyte differential denominator, the deciles (`6-13`) and reference ranges (`1-11`) confirm percentage units even when `UNIT` is missing in row 303, and `automaatio` explicitly earns the `by Automated count` method qualifier. No candidate gaps or process issues occurred in this group.

#### Group 167

Both rows of group 167 (`u-leukosyytit,virtsatieinfektionseulonta`) could be mapped using in-target LOINC concepts without method qualifiers, since the Finnish suffix specifies the clinical screening indication rather than an analytical method. Row 304 clearly maps to `Leukocytes [#/volume] in Urine` (3018095) supported by `e6/l` units and numeric deciles, while row 305 has no unit and 100% missing values alongside the `seulonta` (screening) label, fitting `Leukocytes [Presence] in Urine` (3045414) with medium certainty. The candidate list was complete and appropriate, and the guesses matched the chosen concepts.

#### Group 168

Both rows in group 168 (row_id 306 and 307) share the code `l-leukosyytit,basofiiliset,mikroskopointi` and were mapped to `3009797` (`Basophils/Leukocytes in Blood by Manual count`). Row 306 has strong supporting evidence (`UNIT` `%`, `value_deciles` `[0..2]`, `reference_ranges` `AF[0,1] AM[0,1]`), whereas row 307 lacks a unit and value distribution (`evidence_level` `name`), lowering its certainty to `medium`. The candidate pool was well aligned with the analyte and method (`mikroskopointi` -> `by Manual count`), although the earlier pass's guess used the older phrasing `Basophils/100 leukocytes` which still retrieved the current `Basophils/Leukocytes` LOINC concepts.

#### Group 169

Both rows in group 169 represent the same Finnish local test (`l-monosyytit,mikroskopointi`), differing only in whether the `%` unit was recorded. Both mapped cleanly to `3022407` (`Monocytes/Leukocytes in Blood by Manual count`), as `l-` indicates a leukocyte percentage in blood (corroborated by the `[4,12]` reference ranges and deciles `[2..16]`) and `mikroskopointi` explicitly specifies manual microscopy. The candidate list included the exact in-target concept, and the earlier pass's guess (`Monocytes/100 leukocytes in Blood by Manual count`) aligned well with the code.

#### Group 170

Group 170 contained a single row (`310`, `b-neutrofiilit,b-diffiosatutkimus`) which mapped cleanly with high certainty to `3017732` (`Neutrophils [#/volume] in Blood`). The unit `e9/l`, observed deciles (`1.9` to `6.7`), and reference ranges (`1.6` to `6.3`) all confirm an absolute blood neutrophil count, and no counting method (automated vs manual) is stated in the local name, so the unmethoded LOINC concept is appropriate. The candidate list included the exact target concept, and the earlier pass's guess aligned with the evidence.

#### Group 171

Both rows in group 171 represent the local code `l-neutrofiilit,liuskatumaiset` (segmented neutrophils as a fraction of leukocytes) and map cleanly to `3017354` (`Segmented neutrophils/Leukocytes in Blood`), which is in target and well supported. Row 311 has full unit (`%`) and numeric distribution evidence (`high` certainty), while row 312 lacks a recorded unit and value deciles (`evidence_level` = `name`) so it receives `medium` certainty, though its reference ranges (`[41,81]`) independently confirm the percentage scale. The candidate pool contained all relevant segmented and total neutrophil fraction concepts without gaps, and the earlier pass guess accurately pointed to the right analyte and property (aside from using the slightly older `/100 leukocytes` wording).

#### Group 172

All three rows in group 172 (`313`, `314`, `315`) represent erythrocyte mean corpuscular volume (`erytrosyytit,keskitilavuus`, with or without the `e-` prefix) and mapped cleanly to `3024731` (`MCV [Entitic mean volume] in Red Blood Cells`). None of the codes specified an automated counting method, so `3023599` (`... by Automated count`) was avoided. Row `314` lacked a recorded `UNIT` and numeric values (`evidence_level` = `name`), so its certainty was set to `medium` even though its reference range (`82-98`) aligns with femtoliters. The earlier pass's guess (`MCV [Entitic volume] in Red Blood Cells`) omitted `mean`, which slightly shifted the exact wording, but the semantic search still surfaced the exact target LOINC concept (`3024731`) at the top of the candidate list.

#### Group 173

Group 173 contains a single row (`row_id` 316, `u-erytdys`), which could be mapped to `40761545` (`Erythrocytes.dysmorphic [Presence] in Urine sediment by Light microscopy`) with medium certainty. The main limitation is `evidence_level` = `name` with 100% missing numeric values and an empty `UNIT`, leaving it uncertain from the extract alone whether the underlying laboratory reports are qualitative (`[Presence]`), a percentage (`3038315`), or a concentration (`3043133`). Additionally, the candidate list includes only method-qualified concepts (`by Light microscopy`, `by Computer assisted method`, `by Automated count`) and `Urine sediment` for `[Presence]`, with no plain `Erythrocytes.dysmorphic [Presence] in Urine` candidate. The earlier pass's guess (`Erythrocytes.dysmorphic in Urine`) identified the right analyte and specimen and retrieved all relevant candidates.

#### Group 174

Group 174 contains a single row (`317`, `ly-hla` / `Ly-Kudosantigeeni`), which could not be mapped. While the earlier guess (`HLA [Type] in Lymphocytes`) accurately reflects the Finnish code and prefix (`Lymphocyte`), the candidate retrieval only returned individual HLA locus typing concepts (`HLA-A`, `HLA-B`, `HLA-C`, `HLA-DR`, `HLA-A+B`, etc.) and `HLA Ab [Type] in Serum`. None of these represents a generic HLA typing or broad HLA panel in lymphocytes or leukocytes, so leaving it unmapped avoids erroneously narrowing the code to a single locus.

#### Group 175

Group 175 contains a single row (`318`, `-ca12-5` in `u/ml`). It was mapped to `3037551` (`Cancer Ag 125 [Units/volume] in Serum or Plasma`, `in_target = TRUE`, 1.56M records), which matches the analyte and units without adding an unstated method such as Immunoassay (`42529199`). The only uncertainty is that `-ca12-5` lacks a specimen prefix before the hyphen and has no `LongName` or `value_deciles` in this extract, so `Serum or Plasma` is inferred rather than directly attested.

#### Group 176

All four rows in group 176 (`p-ca19-9` and `s-ca19-9`, with and without `u/ml`) mapped cleanly to `3022914` (`Cancer Ag 19-9 [Units/volume] in Serum or Plasma`). Rows 320 and 322 lacked `UNIT` and had >94% missing values, likely due to unrecorded units/values in those subsets, but their available numeric deciles and reference ranges (~0-30) confirmed the quantitative `[Units/volume]` property rather than `[Presence]`. The candidate list included the exact in-target concept with high network usage, and the earlier guesses were accurate.

#### Group 177

Group 177 contained a single row (`-pin2ag`, `row_id` 323), which mapped cleanly to `3021578` (`Parainfluenza virus 2 Ag [Presence] in Specimen`). The Finnish `LongName` unambiguously identifies Parainfluenza virus 2 antigen with an unspecified specimen (`-` prefix) and no stated method, matching the highest-count `in_target` LOINC candidate rather than the method- or specimen-specific alternatives (`by Immunofluorescence`, `Throat`, `Lower respiratory specimen`, `Isolate`). Certainty is `medium` because `evidence_level` is `name` with 100% missing numeric values and no unit.

#### Group 178

Group 178 contained a single row (`-pin3ag`), which mapped cleanly to `3005880` (`Parainfluenza virus 3 Ag [Presence] in Specimen`). Although `evidence_level` is `name`, the Finnish `LongName`, missing specimen prefix, 100% missing numeric values, and `A`-only abnormality flags consistently support a qualitative antigen detection test in an unspecified specimen without inventing a method or site. No candidate gaps or misleading guesses occurred in this group.

#### Group 179

Group 179 contains a single row (325, `s-aspeag`, `S -Aspergillus, antigeeni`) which could not be mapped. Although the earlier pass correctly guessed `Aspergillus sp Ag [Presence] in Serum or Plasma`, the semantic search returned only `Aspergillus ... Ab [Presence] in Serum` antibody concepts and missed all `Ag` (antigen) concepts, likely because the short token `Ag` was treated as semantically close to `Ab` in embedding space. Improving lexical weighting or filtering on `Ag` vs `Ab` during candidate retrieval would prevent this gap.

#### Group 180

All 6 rows in group 180 could be mapped cleanly to `in_target` LOINC concepts (`3003785` for `p-cea` and `s-cea`, and `3009804` for `pf-cea`). The candidate list contained all exact concepts needed without method over-specification. Rows 326, 328, and 330 had `ug/l` units and numeric distributions confirming `[Mass/volume]` with high certainty, whereas rows 327, 329, and 331 lacked units (`evidence_level` = `name`), lowering certainty to `medium`, though reference ranges on 327 and 331 (`0-5`) still aligned with `ug/l`.

#### Group 181

All 9 rows in group 181 represent ionized calcium (`kalsium,ionisoitunut`) across different specimen prefixes (`cb-`, `fp-`, `fs-`, `p-`, `pt-`, `s-`), and all could be mapped using `[Moles/volume]` LOINC concepts (`3035279`, `3021347`, `3021119`). Two candidate-list gaps lowered certainty: (1) rows `334`, `335`, and `336` carry fasting prefixes (`fp-`, `fs-`), and the earlier pass correctly guessed `Calcium.ionized [Moles/volume] in Serum or Plasma --fasting`, yet no `--fasting` concept was retrieved in the candidate list so they fell back to the non-fasting concept `3021347`; (2) row `338` (`pt-kalsium,ionisoitunut`) lacks a fixed specimen in its code and had to be mapped to `in Blood` (`3021119`) with low certainty. Rows `333`, `335`, and `340` lacked `UNIT` and numeric values, though row `340` still provided `reference_ranges` (`[1.15, 1.3]`) confirming molar concentration.

#### Group 182

Group 182 consists of a single row (row_id 341, s-mg-ion in mmol/l). It mapped cleanly with high certainty to 3021197 (Magnesium Ionized [Moles/volume] in Serum or Plasma), supported by the code components, analyte/prefix/suffix meanings, mmol/l unit, deciles (0.5-0.71), and reference ranges (0.57-0.7). There were no gaps in the candidate list or issues with the search.

#### Group 183

Group 183 contained a single row (row 342, s-kalsium,ionisoitunut,aktuaalisessaph:ssa in mmol/l), which mapped cleanly to 3021347 (Calcium.ionized [Moles/volume] in Serum or Plasma). The Finnish name explicitly specifies actual pH (aktuaalisessa pH:ssa), ruling out the pH 7.4 adjusted candidate (3016431), and no measurement method is stated so the plain unadjusted concept is the exact match. The candidate list and initial guess both surfaced the correct concept.

#### Group 184

Group 184 contains a single row (`row_id` 343, `-kalsium,ionisoitunut,korjattuph7,40`) which clearly specifies ionized calcium adjusted to pH 7.4 in `mmol/l`, supported by the reference range `1.19-1.32`. It was mapped with medium certainty to `3016431` (`Serum or Plasma`) because the local code lacks a specimen prefix, leaving `3048816` (`Blood`) as a plausible alternative. The candidate list covered the required concept well and the earlier guess matched the chosen concept.

#### Group 185

All 5 rows in group 185 represent pH 7.4-adjusted ionized calcium and were successfully mapped to `in_target` LOINC concepts (`3039602` for capillary blood and `3016431` for serum/plasma). Rows 344 and 347 had `name+unit+values` evidence plus explicit specimen prefixes (`cb-` and `s-`), allowing high-certainty mappings. Rows 345 and 348 lacked units and numeric values (`evidence_level` = `name`), and row 346 lacked a specimen prefix in `TEST_NAME`, so these three received `medium` certainty with explicit doubts/alternatives noted. The candidate list contained all necessary specimens and properties, and the earlier guesses aligned with the underlying Finnish code names.

#### Group 186

Group 186 contained a single row (`glukoosi(verikaasulaite),valtimoveri`, `row_id` 349), which mapped cleanly with high certainty to `3044242` (`Glucose [Moles/volume] in Arterial blood`). The Finnish name explicitly states both the analyte (`glukoosi`) and the specimen (`valtimoveri`), while the unit (`mmol/l`), deciles, and reference ranges (`[4,6]`) confirm `[Moles/volume]`. The parenthetical `(verikaasulaite)` (blood gas analyzer) has no method qualifier among the candidates and does not require a separate concept.

#### Group 187

Both rows in group 187 represent `laktaatti(verikaasulaite),kapillaariveri` and map cleanly to `3028271` (`Lactate [Moles/volume] in Capillary blood`). Row 350 has `name+unit+values` (`mmol/l`, deciles `0.9` to `3.2`, reference range `0.5-1.6`) confirming molar concentration with high certainty, whereas row 351 lacks a unit and numeric values (`evidence_level` `name`) and is mapped to the same SI molar concept with medium certainty. No concept gaps were encountered; the candidate list contained the exact in-target LOINC concept, and although the code mentions `(verikaasulaite)` (blood gas analyzer), LOINC correctly omits method here.

#### Group 188

Group 188 contains a single row (352, `fp-glukoosi(gluk.ras2h)`), which was mapped to `3016701` (`Glucose [Moles/volume] in Serum or Plasma --2 hours post dose glucose`). The code's analyte, specimen (`fp` = fasting plasma), molar unit (`mmol/l`), value deciles (`4.9` to `10.4`), and reference range (`4` to `7.8`) all align well with a 2-hour post-glucose-load serum/plasma measurement. The only minor ambiguity is whether to choose the generic `--2 hours post dose glucose` (`3016701`) or `--2 hours post 75 g glucose PO` (`3017538`), since standard OGTT uses 75 g oral glucose; `3016701` was preferred because the code itself does not specify the 75 g dose or oral route, and `3017538` is listed as an alternative. The earlier guess matched `3016701` directly and retrieved the relevant neighbourhood.

#### Group 189

Group 189 contained a single row (`353`, `p-glukoosi,60min-näyterasituksessa` in `mmol/l`), which mapped cleanly to `3015024` (`Glucose [Moles/volume] in Serum or Plasma --1 hour post dose glucose`, `in_target` = `TRUE`). The candidate list included the exact matching concept alongside dose-specific variants (50 g, 75 g, 100 g) and a mass-concentration variant, and the row's own name and unit supported the dose-unspecified molar concept directly without relying on the guess.

#### Group 190

All three rows of `fp-pth` (`fP-Parathormoni`) were mapped to `Parathyrin.intact`: rows 354 and 356 to `3000067` (`[Mass/volume]`, ng/L) and row 355 to `3010566` (`[Moles/volume]`, pmol/L). Row 356 has `evidence_level` `name` with no unit or numeric values, yet its `reference_ranges` (13.72-67.56) clearly point to ng/L rather than pmol/L (1.6-7.49). The earlier pass guessed `Parathyrin ... --fasting`, which is not present in the candidate list (LOINC/the candidate pool has no `--fasting` Parathyrin concept and uses `Parathyrin.intact` for routine clinical PTH assays), so all three mappings carry `medium` certainty.

#### Group 191

Both rows in group 191 (`357` and `358`) represent `p-pthrp` (`P -Parathormonin kaltainen peptidi`) and mapped cleanly to LOINC concept `3033670` (`Parathyrin related protein [Moles/volume] in Serum or Plasma`, `in_target=TRUE`). Row `357` had explicit unit (`pmol/l`) and matching value deciles, while row `358` lacked a recorded unit (`evidence_level=name`) and numeric values (`97.46%` missing) but provided adult reference ranges (`AF[0,1.3] AM[0,1.83]`) consistent with `pmol/L` rather than `ng/L`. The candidate list was complete and well-targeted despite the earlier pass writing `Parathyroid hormone related protein` instead of LOINC's `Parathyrin related protein`.

#### Group 192

Group 192 contains a single unprefixed code, `359` (`-tbvr`, `-Mycobacterium tuberculosis, värjäys`), which was mapped to `Microscopic observation [Presence] in Specimen by Acid fast stain` (`43054991`) with medium certainty. The guess pointed to the right acid-fast stain neighbourhood, though LOINC models this under `Microscopic observation` rather than `Acid fast bacilli`. The main ambiguity is between `[Presence]` (`43054991`) and `[Identifier]` (`3027744`), since no text values were available in this extract to confirm whether laboratories report simple positive/negative results or descriptive stain findings.

#### Group 193

All 19 rows in group 193 (rheumatoid factor across serum, plasma, fasting serum/plasma, pleural fluid, synovial fluid, and unprefixed rf) could be mapped to in-target LOINC concepts. The main vocabulary gap was the absence of any `--fasting` LOINC concepts for rheumatoid factor (affecting `fp-rf`, `fp-rf-o`, and `fs-rf`), as well as no `Serum or Plasma` `[Presence]` candidate for `fp-rf-o` (requiring fallback to `3043745` in `Serum`). For unprefixed `rf` (`371`, `372`), `1091917` (`in Specimen`) strictly matches the lack of a specimen prefix, though `3021614` (`in Serum or Plasma`) was noted as an alternative if these small local codes represent routine blood samples. Notably, `iu/ml`, `kiu/l`, and `u/ml` all showed identical reference ranges (~0-14) and deciles, confirming unit equivalence to `10*3.[iU]/L`.

#### Group 194

None of the three rows (379, 380, 381, all `p-antifxa` with different unit representations `iu/ml`, `u/ml`, and missing) could be mapped cleanly because the Finnish national code measures anti-factor Xa activity of heparin generically (used clinically for both LMWH and unfractionated heparin) without specifying the heparin subtype, whereas the candidate list only offers subtype-specific concepts in platelet-poor plasma (`40769146` `Heparin unfractionated` and `3045452` `LMW Heparin`) alongside `3012343` (`Heparin anti Xa [Units/volume] in Nonbiological fluid`), which has the wrong system. The earlier guess (`Heparin [Units/volume] in Plasma`) was accurate for the Finnish code, but LOINC/the candidate retrieval lacked a generic plasma heparin anti-Xa concept; a reviewer should decide whether LOINC offers an un-subtyped plasma anti-Xa concept not retrieved here or whether Finnish `p-antifxa` must remain unmapped / mapped by institutional drug-usage policy.

#### Group 195

Group 195 contains a single row (`382`, `cd4/cd8`), which was mapped to `40757349` (`CD3+CD4+ (T4 helper) cells/CD3+CD8+ (T8 suppressor cells) cells [# Ratio] in Blood`) with `medium` certainty. The analyte and ratio property are unambiguous from `TEST_NAME`, `analyte_meaning`, `UNIT` (`ratio`), and `value_deciles` (`0.3` to `3.29`), but the code lacks a specimen prefix. `3020073` (`... in Specimen`) was listed as an alternative in case the local code aggregates non-blood specimens such as bronchoalveolar lavage, and because `40757349` carries a `%` `target_unit` despite `[# Ratio]`.

#### Group 196

All three rows in group 196 share the code `p-bnp` (`P -Natriureettinen peptidi, B-tyypin (32-)`) and map cleanly to `3011960` (`Natriuretic peptide B [Mass/volume] in Serum or Plasma`). The candidate list contained the exact target concept, and the earlier pass's guess matched appropriately. Note on data quality: row 384 carries `UNIT` `ng/ml` alongside an adult reference upper limit of `100`, which strongly suggests `ng/ml` is a source-system unit typo for `ng/l` (or `pg/ml`); while this does not change the LOINC `[Mass/volume]` concept, downstream unit harmonization to `ng/L` would mis-scale values by 1000x if `ng/ml` is taken literally.

#### Group 197

Group 197 contains a single row (`-cv19ag5`), which mapped cleanly to `723477` (`SARS-CoV-2 (COVID-19) Ag [Presence] in Respiratory system specimen by Rapid immunoassay`) based on `LongName` (`SARS-CoV-2 Antigen Rapid Test, Roche (SD BIOSENSOR)`), 100% missing numeric values, and `N`/`A` outcome flags. Certainty is set to `medium` because `evidence_level` is `name` and neither `TEST_NAME` nor `LongName` explicitly states the specimen (respiratory vs upper respiratory), leaving `36033641` as a plausible narrower alternative. The candidate list was complete and appropriate, and the earlier pass's guess pointed directly to the right concept.

#### Group 198

Group 198 contained a single row (`sy-mononukleaarisetleukosyytit,nivelnesteestä`) with `name+unit` evidence (`%`). It mapped cleanly to `3012215` (`Mononuclear cells/Leukocytes in Synovial fluid`), preferring the methodless concept over the Manual count (`3009490`) and Automated count (`42868528`) variants because no counting method is stated in the test name. No gaps in the candidate list were observed.

#### Group 199

Group 199 contained a single row (`sy-polymorfologisetleukosyytit,nivelnesteestä`, row 388), which could be mapped to `3006571` (`Granulocytes/Leukocytes in Synovial fluid`, `in_target=TRUE`, `target_unit=%`). The earlier pass guessed `Polymorphonuclear cells/100 leukocytes in Synovial fluid`, which did not appear in the candidate list (only `Body fluid`, `Blood`, and `Cerebral spinal fluid` variants of `Polymorphonuclear cells/100 leukocytes` were retrieved, all `in_target=FALSE`). Because polymorphonuclear leukocytes correspond to granulocytes and the unstated-method `Granulocytes/Leukocytes in Synovial fluid` concept matches the specimen and `%` unit, `3006571` is a solid target mapping.

#### Group 200

Both rows in group 200 represent `s-ch100al` (`S -Komplementti, kokonaishemolyyttinen, vaihtoehtonen tie`) and could be mapped to SNOMED `37174451` (`Alternative (AP100) complement pathway haemolytic activity percent in serum`, `in_target = TRUE`), with `medium` certainty for row 389 (supported by `%` and deciles `46-129`) and `low` certainty for row 390 (missing unit and values). The main vocabulary gap is that LOINC lacks a methodless CH100/AP100 alternative complement pathway concept: the closest LOINC candidate (`44817194`, `Complement alternate pathway AH50 actual/normal in Serum by Immunoassay`) carries `target_unit = '%'` and 4,230 records but introduces both `AH50` (instead of CH100/AP100) and `by Immunoassay` (not present in the Finnish code or LongName), whereas the SNOMED `in_target` concepts lack a populated `target_unit` and have 0 `record_count`. Clarifying whether Finnish Kanta `s-ch100al` measurements in practice come from immunoassay kits (e.g., Wieslab) or hemolytic assays, and whether SNOMED target concepts can carry `target_unit = '%'`, would settle the LOINC vs. SNOMED choice.

#### Group 201

Row 391 (`pölyerittely,ige:vat(s-)`) could not be mapped because the candidate list only returned single-allergen house dust and dust mite concepts (`House dust IgE Ab`, `American house dust mite IgE Ab`, `European house dust mite IgE Ab`, `Dermatophagoides sp IgE Ab`) and lacked the multi-allergen dust mix concept (hx2: House dust + Dermatophagoides pteronyssinus + Dermatophagoides farinae + Blattella germanica/Cockroach IgE Ab [Units/volume] in Serum). The row evidence (`n=83` for `n_subjects=79`, `u/ml` unit, and `[,0.35]` reference range) confirms a single quantitative IgE mix assay rather than a multi-component panel. The earlier pass correctly recognized the multi-allergen mix, though using `Cockroach` instead of LOINC's `Blattella germanica` (or limited retrieval of multi-allergen mix concepts) likely prevented the exact LOINC mix concept from appearing in the candidate list.

#### Group 202

Group 202 contains a single row (392, `kolesteroli,highdensitylipoproteiinit,plasmasta`) with `evidence_level` `name` and no unit or numeric values (`value_missing_p` 100%). The analyte and plasma specimen are unambiguous from the spelled-out Finnish test name, and the candidate list included the exact standard SI concept `3023602` (`Cholesterol in HDL [Moles/volume] in Serum or Plasma`). Certainty is set to `medium` only because the lack of unit and value data prevents verifying `[Moles/volume]` against `[Mass/volume]` (`3007070`).

#### Group 203

Group 203 contained a single row (`fp-triglyseriditplasmasta`, row 393), which mapped cleanly with high certainty to `3048773` (`Triglyceride [Moles/volume] in Serum or Plasma --fasting`) supported by the Finnish name, `fp-` fasting plasma prefix, `mmol/l` unit, and typical fasting triglyceride deciles (0.5-2.07). The candidate pool included the exact in-target concept, though `3048773` has a `record_count` of 0 in the OHDSI reference counts compared to the non-fasting (`3025839`) or mass-concentration (`3027997`) variants.

#### Group 204

Group 204 contains a single row (row_id 394, `paastoseeruminkalsium-ioni.aktuaali`), which mapped to `3021347` (`Calcium.ionized [Moles/volume] in Serum or Plasma`) based on the unit (`mmol/l`), deciles (`1.13`–`1.31`), specimen (`seerumin`), and non-pH-adjusted qualifier (`.aktuaali`, excluding `3016431`). Although `loinc_name_guess` requested a `--fasting` variant matching `paasto`, no fasting-qualified ionized calcium concept appeared in the candidate list, so the plain concept was chosen per the mapping rules.

#### Group 205

Group 205 contained a single row (`395`, `ph,seerumista,osatutk`) which mapped cleanly with high certainty to `3018418` (`pH of Serum or Plasma`). Both the Finnish specimen word `seerumista` and the physiologic pH values (`7.37-7.47`) and reference ranges (`7.35-7.45`) confirmed the exact LOINC candidate, and the earlier guess matched the best target concept.

#### Group 206

Group 206 contained a single row (`row_id` 396, `perusterveyspakettikol`), which was mapped to `Cholesterol [Moles/volume] in Serum or Plasma` (`3019900`). Although `TEST_NAME` is a local health-package code without `LongName` or an explicit specimen prefix, the trailing `kol` abbreviation together with `mmol/l` and `value_deciles` `[4.4..7.2]` clearly identify total cholesterol rather than a subfraction or a panel order. The candidate list included the appropriate concept and the earlier guess pointed directly to it.

#### Group 207

Both rows 397 and 398 mapped cleanly to LOINC `36032269` (`Testosterone Free [Moles/volume] in Serum or Plasma by calculation`). The Finnish descriptive names explicitly specify free testosterone (`testosteroni,vapaa`), calculated method (`laskettu`), and serum specimen (`s-` and `seerumista`), while the unit `pmol/l` confirms molar concentration (`[Moles/volume]`). The candidate pool contained the exact LOINC concept with matching `target_unit` (`pmol/L`) and the earlier pass's guess pointed directly to the right concept.

#### Group 208

Group 208 contains a single row (`399`, `fibriinind-dimeerit,pikatesti(3939b-fidd-o)`), which mapped cleanly to LOINC concept `42870366` (`Fibrin D-dimer [Mass/volume] in Blood by Rapid immunoassay`). Although the embedded national code carries the `-o` qualitative suffix, `value_missing_p` is 0 with `mg/l` units and `[0,0.5]` reference ranges, confirming quantitative reporting, and `pikatesti` explicitly supports the `by Rapid immunoassay` method that the earlier pass's plain guess omitted.

#### Group 209

Both rows (`400` and `401`) carry `fibriinind-dimeerit,plasmasta(p-fidd)` and were mapped to `3051714` (`Fibrin D-dimer FEU [Mass/volume] in Platelet poor plasma`) with `medium` certainty. Neither the Finnish code nor `LongName` (empty here) states FEU vs DDU or platelet-poor plasma explicitly, but the `[0.1,0.5]` reference ranges (with `mg/l` in row `400`) point to FEU rather than DDU. The earlier pass's guess (`Fibrin D-dimer [Mass/volume] in Serum or Plasma`) was a non-standard/broad phrasing and neither a plain `in Plasma` nor a plain `in Platelet poor plasma` concept without FEU/DDU appeared in the candidate list; additionally, `3051714` has `target_unit` `ug/L` while `3052648` (`by Immunoassay.FEU`) has `mg/L`, even though Finnish P-FiDD is reported in `mg/L`.

#### Group 210

Both rows in group 210 (`fp-renin-m`) could be mapped to `37019676` (`Renin [Units/volume] in Plasma --supine`). Row 402 has `mu/l` and matching deciles supporting `[Units/volume]` with high certainty, whereas row 403 lacks both unit and numeric values, so its property is inferred from standard Finnish practice for `fP-Reniini` with low certainty and mass/activity supine concepts listed as alternatives. Note two minor gaps: LOINC lacks a combined `--fasting+supine` challenge modifier to capture the `f` fasting prefix alongside `-m` (supine), and the candidate `37019676` has `target_unit` `[iU]/L` (whereas the non-postural `3011985` has `10*-3.[iU]/L`) and `record_count` 0 in the OHDSI reference.

#### Group 211

Both rows of group 211 (`p-kreatiinikinaasi,mb-alayksikkö,massa`) mapped cleanly to `3005785` (`Creatine kinase.MB [Mass/volume] in Serum or Plasma`). Row 404 has full evidence (`name+unit+values`) with `ug/l` and deciles `1`–`19` confirming mass concentration, while row 405 has `evidence_level` `name` only (100% missing values and no unit) so its certainty is `medium` even though `massa` in `TEST_NAME` explicitly indicates mass concentration. The candidate list contained the exact in-target concept with high OHDSI usage (`8,158,990` records), and the earlier pass's guess matched it accurately.

#### Group 212

Group 212 contains a single row (406, kreatiniini(4600p-krea)) which mapped cleanly with high certainty to Creatinine [Moles/volume] in Serum or Plasma (3020564). Although LongName and decoded prefix/suffix fields were empty because the local TEST_NAME combined the Finnish name with the national code in parentheses, the embedded '4600p-krea' code, 'umol/l' unit, value deciles, and reference ranges aligned unambiguously with the candidate concept.

#### Group 213

This single-row group (`407`, `b-hlakeli`, `B -Keliakia, HLA-tautiassosiaatio, DNA-tutkimus`) could be mapped to `3046992` (`HLA-DQ2 and HLA-DQ8 [Interpretation]`), which is `in_target` and used in OHDSI (`record_count` 1,750). However, the candidate list lacked a Blood/Molecular-genetics-method-qualified interpretation concept matching the `b-` prefix and `DNA-tutkimus` in `LongName` (the earlier pass's guess also aimed at a Blood + Molecular genetics method concept that was not present in the candidates), and `36660223` (`HLA-DQA1 and HLA-DQB1 typing panel - Blood or Tissue by Molecular genetics method`) remains a plausible alternative if the local code acts as a panel rather than an interpretative result.

#### Group 214

All five rows in group 214 (`ab-hb-vt`, `b-hb-vt`, and `vb-hb-vt`) mapped cleanly to in-target LOINC hemoglobin mass-concentration concepts matching their specimen prefixes (`Arterial blood`, `Blood`, and `Venous blood`). The earlier pass's guesses were accurate and retrieved the exact concepts. None of the candidates represent the `-vt` (`vieritutkimus`, point-of-care testing) suffix as a distinct LOINC method or qualifier, which is expected since LOINC generally maps POC hemoglobin to the plain specimen-specific concept unless a specific method such as oximetry is explicitly stated. Row 410 lacked both unit and values (`evidence_level` = `name`) and was therefore assigned `medium` certainty, whereas rows 408, 409, 411, and 412 all had numeric distributions around 103-167 confirming `g/l` (`[Mass/volume]`).

#### Group 215

Both rows in group 215 (row 413 with unit umol/l and row 414 without a recorded unit, both for `p-krea-vt`) could be mapped to `3020564` (`Creatinine [Moles/volume] in Serum or Plasma`), supported by the `p-` plasma prefix, the `umol/l` unit on row 413, and the reference ranges (`AF[50,90] AM[60,100]`) and deciles (~50-153) matching micromolar creatinine. The main gap in the candidate list and search guess is that `loinc_name_guess` ignored the `-vt` suffix (`vieritutkimus`, point-of-care testing), so no point-of-care or rapid-method creatinine concepts were retrieved; `46235076` (`in Serum, Plasma or Blood`) was also kept as an alternative in case the POCT assay uses whole blood.

#### Group 216

Group 216 contained a single row (`pt-fvspio`, `Virtaustilavuus-spirometria ilman lausuntoa`), which mapped cleanly to `Spirometry panel` (`21493451`). The candidate list included both `Spirometry panel` and `Spirometry study` (`3000492`), both `in_target = TRUE` with `record_count = 0`; the absence of a physician report (`ilman lausuntoa`) favors the panel concept, though distinguishing panel vs. study in clinical physiology codes requires checking whether downstream Kanta records attach child component measurements to this code.

#### Group 217

All five rows in group 217 represent C reactive protein (`c-reaktiivinenproteiini`) and map to `3020460` (`C reactive protein [Mass/volume] in Serum or Plasma`). Rows 417 and 419 have `name+unit+values` with `mg/l` and standard reference ranges (0-4 and 0-5.7 mg/l); although row 419 has deciles down to 0.4, the code lacks a high-sensitivity qualifier and the reference range matches routine CRP rather than hs-CRP (`3010156`). Rows 418 and 420 lack units and numeric values in this extract (`evidence_level` = `name`), but their reference ranges (up to ~4.08 and ~9.79) support `mg/l` (`[Mass/volume]`) rather than a qualitative `[Presence]` test despite `test_outcome` showing `N` and `A` flags in row 418. Row 416 (`fs-c-reaktiivinenproteiini`) specifies fasting serum, for which the earlier guess sought a `--fasting` concept, but no `--fasting` CRP concept exists in the candidate list so the plain `3020460` concept was selected.

#### Group 218

Group 218 has a single row (421, c-reaktiivinenproteiini,vieritutkimus), which was mapped with medium certainty to 3020460 (C reactive protein [Mass/volume] in Serum or Plasma). The unit (mg/l), reference range (0-10), and value deciles (floored at 5 mg/l, typical of point-of-care CRP and excluding high-sensitivity assays) clearly confirm standard quantitative CRP. The main ambiguity is that vieritutkimus specifies point-of-care testing without naming the specimen or analytical method; the candidate list includes broader-specimen and rapid-immunoassay alternatives (1091617 and 1469985), both with zero OHDSI record_count, whereas 3020460 has 19.5M records and avoids inventing an unstated capillary specimen or immunoassay method.

#### Group 219

All four rows in group 219 represent plasma (`p-bil-kj`) or serum (`s-bil-kj`) conjugated bilirubin (`Bilirubiinikonjugaatit`) and map cleanly to `3005772` (`Bilirubin.conjugated [Moles/volume] in Serum or Plasma`), which is an `in_target` concept with `umol/L` as its target unit. Rows 422 and 424 have `umol/l` units, numeric deciles, and reference ranges around 0–5 matching SI molar concentration, giving high certainty; rows 423 and 425 lack units and numeric values (`evidence_level` = `name`) so certainty is lowered to medium, though their `[0,5]` reference ranges still strongly support molar units over mass units (`3019676`). The candidate list contained the exact needed LOINC concepts and the earlier pass's guesses were accurate.

#### Group 220

Both rows in group 220 (`s-tymidk`, `S -Tymidiinikinaasi`) mapped cleanly to `3045066` (`Thymidine kinase [Enzymatic activity/volume] in Serum`, `in_target` = TRUE). Row 426 has strong `name+unit+values` support (`u/l`, deciles 4-43.7, reference range up to 8), while row 427 lacks a recorded unit (`evidence_level` `name`) but has a matching upper reference limit `[,8]`. The earlier pass guessed `Serum or Plasma`, whereas the candidate list provided the exact `Serum` concept matching the `s-` prefix.

#### Group 221

Both rows (428 and 429) in group 221 share `TEST_NAME` `tromboplastiiniaika,inr-tulostus` and map to `3022217` (`INR in Platelet poor plasma by Coagulation assay`), with `3042605` (`INR in Platelet poor plasma or blood by Coagulation assay`) noted as a valid alternative because the local code text omits any specimen prefix or word. The candidate list contained all relevant INR concepts and the guess (`INR in Platelet poor plasma by Coagulation assay`) hit the right neighbourhood, though the missing specimen in `TEST_NAME` keeps certainty at `medium`. Even for row 429 (`evidence_level` `name`), the populated `reference_ranges` (`AF[0.9,1.2] AM[0.92,1.23]`) helped confirm the dimensionless INR quantity.

#### Group 222

Both rows (430 and 431, both `p-aptt`) were mapped to the SNOMED concept `4175016` (`Partial thromboplastin time, activated`), which is `in_target = TRUE` and heavily used across OHDSI databases (12,959,970 records), with `44809202` (`Activated partial thromboplastin time`) as a closely equivalent SNOMED alternative. The main gap in this group's candidate list is the complete absence of a plain LOINC aPTT concept (such as `Activated partial thromboplastin time (aPTT) in Platelet poor plasma by Coagulation assay`); the only LOINC candidates retrieved (`3041944` and `40760873`) were specialized protein C activator and factor-substitution ratio tests. This likely happened because `loinc_name_guess` wrote `... in Plasma` without `Platelet poor plasma` or `by Coagulation assay`, causing semantic search to surface SNOMED strings and specialized LOINC ratios rather than the standard LOINC coagulation assay concept.

#### Group 223

Both rows in group 223 (`s-pinp`) mapped cleanly to `3049714` (`Procollagen type I.N-terminal propeptide [Mass/volume] in Serum`). Row 432 has full evidence (`ug/l` unit, deciles, and reference ranges `[15,59]`), while row 433 lacks a unit and most numeric values (`value_missing_p` 93.28%) so it receives `medium` certainty, though its reference ranges `[15,59]` still point to mass concentration in `ug/l`. The earlier guess used `Serum or Plasma`, whereas the Finnish `s-` prefix specifically indicates serum and matched the top LOINC candidate `3049714` without needing the `by Immunoassay` method variant (`46236075`).

#### Group 224

Both rows in group 224 (`row_id` 434 and 435) share the local name `hemoglobiini,pikatesti,veri` and map cleanly to `3000963` (`Hemoglobin [Mass/volume] in Blood`). In `row_id` 434 the unit `g/l` and deciles `113-156` confirm `[Mass/volume]`, and in `row_id` 435 (missing `UNIT`) the deciles `87-143` independently confirm `g/l` (`[Mass/volume]`). The `pikatesti` (rapid/point-of-care test) qualifier has no corresponding method-specific candidate in the retrieved list (only `by calculation` and `by Oximetry` were offered, neither of which is supported by `pikatesti`), so the plain Blood concept is the most accurate fit. The earlier guess matched `3000963` directly and retrieved the right candidate neighborhood.

#### Group 225

Group 225 contained a single row (`436`, `b-hb-ief`, blood hemoglobin isoelectric focusing). It was mapped with medium certainty to `3053000` (`Hemoglobin pattern [Interpretation] in Blood by Electrophoresis`) because the candidate list lacks an `Isoelectric focusing` method concept and `Electrophoresis` is the closest parent method, while the methodless concept (`3015697`) and the `Narrative` variant (`3014482`) remain plausible alternatives.

#### Group 226

Group 226 contained a single row (`row_id` 437, `s-ribonukleoproteiini,nukleaarinen,vasta-aineet`), which mapped cleanly to `3006999` (`Ribonucleoprotein extractable nuclear Ab [Units/volume] in Serum`). Although `UNIT` and `value_deciles` were missing (`evidence_level` = `name`), the full Finnish descriptive name unambiguously identified the analyte, antibody class (unspecified Ab), and serum specimen (`s-`), and the adult female reference range upper limit `AF[,5]` supported `[Units/volume]` over `[Titer]`. The earlier pass's guess matched the best candidate directly, and no candidate gap was observed.

#### Group 227

Group 227 contains a single row (438, `s-ribonukleoproteiinit,nukleaarinen,vasta-ainee`, truncated at 46 characters) with `evidence_level` = `name` and 100% missing values/units. Because the code has no qualitative suffix (such as `-O`), it was mapped to the plain quantitative `in_target` concept `3006999` (`[Units/volume]`, `record_count` 548,880) with `low` certainty, with `[Presence]` (`3008025`) and `[Titer]` (`3021168`) noted as alternatives. The candidate list had all standard options needed; resolving the ambiguity between quantitative units and qualitative presence would require inspecting raw textual results or units from the source system.

#### Group 228

Both rows in group 228 (`plasmaproteiinia,raskauteenliittyvä` and `s-plasmaproteiinia,raskauteenliittyvä`, rows 439 and 440) could be mapped cleanly to `3021584` (`Pregnancy associated plasma protein A [Units/volume] in Serum or Plasma`). The Finnish names unambiguously identify PAPP-A, and the `mu/l` unit together with value deciles around 224–2088 confirm `[Units/volume]` rather than `[Mass/volume]` (`3051741`) or `[Multiple of the median]` (`3014064`). Note that `target_unit` on `3021584` is `10*3.[iU]/L` while the source data reports `mu/l`, so downstream ETL will need appropriate unit conversion (mU/L to kIU/L, factor 10^-6). The earlier pass's guess retrieved the exact right candidate and there were no gaps in the candidate list.

#### Group 229

Both rows in group 229 (`row_id` 441 and 442) represent `p-prostataspesifinenantigeeni,suhde` (plasma free/total PSA ratio) and map cleanly to `3001784` (`Prostate Specific Ag Free/Prostate specific Ag.total in Serum or Plasma`, `target_unit` `%`). For `row_id` 441, the name, `%` unit, deciles (10.1-38.3), and adult male reference range `[24.93,100]` all align. For `row_id` 442, `evidence_level` is `name` with `UNIT` and `value_deciles` missing, so certainty is lowered to `medium`, though `reference_ranges` `AM[26,100]` independently confirms the percentage scale against `[Pure mass fraction]` (`43055410`). The candidate list contained the exact needed `in_target` concept and the earlier pass's guess retrieved the right neighborhood.

#### Group 230

Both rows (443 and 444) represent `p-ps-agv` (Plasma free Protein S antigen) and map cleanly to `3020629` (`Protein S Free Ag actual/normal in Platelet poor plasma by Immunoassay`), which is `in_target` with target unit `%`. Row 443 has explicit `%` units matching the value deciles (65-131) and reference ranges (50-150), while row 444 lacks a unit but shows the exact same numeric range (deciles 56-125, reference ranges 54.62-147.08). The earlier guess (`Protein S.free actual/normal...`) missed `Ag` in its wording, yet the search still retrieved the exact `Protein S Free Ag` concept at the top of the candidate list.

#### Group 231

Both rows in group 231 (`u-osmoie`, with and without unit `mosm/kgh2o`) map cleanly to LOINC `3026782` (`Osmolality of Urine`), which is `in_target` with `target_unit` `mmol/kg`. The code `u-osmoie` appears to be a local typo or OCR artifact for `U-Osmol`, and the unit `mosm/kgh2o`, value distributions (284-944), and reference ranges (~233-900) confirm urine osmolality without any ambiguity. The candidate list included the exact plain LOINC concept alongside more specific variants (`24 hour Urine`, `--baseline`, `calculated by sum of electrolytes`), and the search guess pointed directly to the right neighborhood.

#### Group 232

Both rows in group 232 (`u-osmole`, row 447 with `mosm/kgh2o` and values, row 448 with `name` evidence level plus reference ranges) mapped directly to LOINC `3026782` (`Osmolality of Urine`), an `in_target` concept with `mmol/kg` matching `mosm/kgh2o`. The earlier pass's guess (`Osmolality in Urine`) retrieved the exact right candidate neighborhood, and the `u-` prefix plus reference ranges (150-900) rule out 24-hour (`3006147`) or calculated (`3051698`) variants. Notably, `LongName` and `analyte_meaning` are empty for `u-osmole`, likely because it is a local variant/typo of the standard Finnish code `U-Osmol`.

#### Group 233

Group 233 contains a single row (449, f-yersvi, F -Yersinia, viljely), which mapped cleanly to in-target LOINC concept 3014765 (Yersinia sp identified in Stool by Organism specific culture, record_count 11,640). Note that suffix_meaning was empty even though -vi in f-yersvi clearly denotes culture (viljely), and the earlier guess used [Presence] rather than identified; the candidate list properly included the standard nominal LOINC concept (identified) used across OHDSI databases.

#### Group 234

Both rows in group 234 (`450` and `451`, `s-estdio`) were mapped with high certainty to `3026725` (`Estradiol (E2) [Moles/volume] in Serum or Plasma`). The analyte abbreviation `estdio` clearly identifies estradiol (E2) and the `s-` prefix identifies serum. In row `450`, the `nmol/l` unit, deciles (`0.08`–`0.63`), and adult male reference limit (`<=0.13`) all confirm `[Moles/volume]`, and in row `451` (missing unit) the matching value deciles (`0.1`–`0.5`) confirm `[Moles/volume]` in nmol/l. No candidate gaps or process issues affected this group.

#### Group 235

**Summary:** All 6 rows in group 235 were mapped to in-target methodless LOINC concepts: `3013115` (`Eosinophils [#/volume] in Blood`) for `b-eosin` (rows 452-453) and `3006504` (`Eosinophils/Leukocytes in Blood`) for `eosin` and `l-eosin` (rows 454-457). **Candidate list and guesses:** The candidate table contained all required methodless concepts; the earlier guesses used `Eosinophils/100 leukocytes in Blood` instead of `Eosinophils/Leukocytes in Blood`, which still retrieved `3006504` at score 1.000. **Data notes:** Rows 453, 455, and 457 were labelled `evidence_level` = `name` without `UNIT` or `value_deciles`, yet still carried `reference_ranges` (`0.03-0.44` vs `1-6`) that clearly distinguished absolute counts from percentages; bare `eosin` (rows 454-455) lacks a specimen prefix, leaving minor ambiguity with `3002272` (`Eosinophils/Leukocytes in Specimen`).

#### Group 236

All three rows (458, 459, 460) represent the same Finnish test `s-hepsid` (`S -Hepsidiini`) and map to `42870325` (`Hepcidin 25 amino acid peptide [Moles/volume] in Serum or Plasma`, `in_target=TRUE`, `target_unit=nmol/L`). Row 459 has complete evidence (`nmol/l`, deciles `1-15.9`, reference ranges `0.49-15.6`), confirming bioactive hepcidin-25 rather than the precursor `Pro-hepcidin [Mass/volume]` (`3052622`). Row 458 carries `mmol/l` at 1% `unit_share` without values, likely a source-system typo for `nmol/l`, while row 460 lacks a unit (`evidence_level=name`) but has `reference_ranges AF[0.5,11.73]` consistent with `nmol/l`. No unmapped rows or candidate gaps were observed, though `Hepcidin 25 amino acid peptide` has `record_count=0` in the OHDSI network summary.

#### Group 237

Group 237 contains a single code (`u-buprect`, `U -Buprenorfiini, varmistus`), which maps cleanly to `Buprenorphine [Presence] in Urine by Confirmatory method` (`3014603`). Every element of the LOINC name—analyte, urine specimen, and confirmatory method (`ct` / `varmistus`)—is explicitly stated by the code and LongName, and the candidate list included the exact in-target concept. Certainty is set to `medium` rather than `high` because `evidence_level` is `name` with no recorded unit or numeric values, leaving a slight residual possibility of a quantitative `[Mass/volume]` confirmatory result (`3032729`), though 100% missing numeric values across 1,905 rows with `N[100];A[82]` flags strongly support `[Presence]`.

#### Group 238

All three rows in group 238 (`462`, `463`, `464`) belong to `s-bupre` (`S -Buprenorfiini`) and map cleanly to `3004982` (`Buprenorphine [Mass/volume] in Serum or Plasma`), which is `in_target` with target unit `ug/L` and high network usage (`243,670` records). Rows `462` (`ng/ml`) and `463` (`ug/l`) are confirmed at `high` certainty because both units represent mass concentration equivalent to `ug/L`. Row `464` lacks a unit and has `84.96%` missing numeric values, but the code is quantitative rather than qualitative (`-O` is absent), so it maps to the same concept at `medium` certainty. The earlier guess matched the exact LOINC concept and retrieved all relevant candidates without gaps.

#### Group 239

Group 239 contains a single row (465, `u-bupre-o`, `U -Buprenorfiini (kval)`), which maps cleanly to `3007463` (`Buprenorphine [Presence] in Urine`). Although `evidence_level` is `name`, the `-o` suffix, `(kval)` designation, 100% missing numeric values, and `N`/`A` outcome flags all confirm a qualitative urine assay with no method specified, so the methodless `in_target` concept is preferred over screen or confirmatory variants.

#### Group 240

Group 240 contains a single row (`row_id` 466, `li-beeta-amyloidi42proteiini,likvor` in `ng/l`), which mapped cleanly with high certainty to `3042810` (`Amyloid beta 42 peptide [Mass/volume] in Cerebral spinal fluid`). The analyte, cerebrospinal fluid specimen (`li-` and `likvor`), and mass concentration unit (`ng/l`, matching `target_unit` `ng/L`) all align directly with the candidate concept.

#### Group 241

Both rows (`row_id` 467 and 468) represent `li-bam42` (`Li-Beeta-amyloidi 42 proteiini`) and mapped cleanly to `3042810` (`Amyloid beta 42 peptide [Mass/volume] in Cerebral spinal fluid`, `in_target` = `TRUE`, `target_unit` = `ng/L`). Row 467 carries explicit `ng/l` units and matching deciles/reference ranges, while row 468 lacks a unit (`evidence_level` = `name+values`) but shows the exact same numeric magnitude distribution and reference limits (~594–599), confirming mass concentration in `ng/L`. No gaps in the candidate list or issues with the initial guess were observed in this group.

#### Group 242

All four rows in group 242 mapped cleanly to in-target LOINC concept 3009035 (`Cobalamin (Vitamin B12) [Moles/volume] in Serum or Plasma`). Rows 469 (`b12-vitamiini`) and 471 (`s-b12-vitamiini`) had complete `name+unit+values` evidence confirming `pmol/l` and standard total serum/plasma vitamin B12 reference ranges (~145-655 pmol/l). Rows 470 and 472 were unitless `name`-only splits of the same local codes (3% and 4% share, respectively) and were mapped to the Finnish SI `[Moles/volume]` standard with reduced certainty and `3000593` (`[Mass/volume]`) noted as an alternative. The candidate list contained the exact target concept, and the earlier pass's guess matched the row evidence.

#### Group 243

Group 243 has a single row (473, `s-b12-vitamiini(ko)`), which mapped cleanly with high certainty to `3009035` (`Cobalamin (Vitamin B12) [Moles/volume] in Serum or Plasma`). Both the `pmol/l` unit and the adult reference ranges (~146-667 pmol/l) confirm total cobalamin in molar concentration, ruling out mass-concentration candidates and transcobalamin II (`3027515`). The candidate list and earlier guess were well aligned for this code.

#### Group 244

All four rows in group 244 (`nu-albkre` and `u-albkre`) were mapped to `3020682` (`Albumin/Creatinine [Ratio] in Urine`), whose `target_unit` is `g/mol` (equivalent to `mg/mmol`). The earlier pass guessed the non-existent LOINC property `[Mass/Moles]`, which still retrieved `3020682` at score 0.927, though `[Mass Ratio]` (`3034485`, `target_unit` `/10*3` i.e. mg/g) scored higher due to string similarity; checking `target_unit` and the `<3` reference ranges clearly distinguished `[Ratio]` (`g/mol`) from `[Mass Ratio]`. For `nu-albkre` (rows 474 and 475), the candidate list lacked a first-morning or overnight urine specimen concept, so the broader `in Urine` concept was selected with `medium` certainty.

#### Group 245

Both rows (478 and 479) share the truncated Finnish descriptive name b12-vitamiini,transkobalamiiniii:eens (vitamin B12 bound to transcobalamin II, i.e., holotranscobalamin II) and were mapped to 43054903 (Holo-transcobalamin II [Moles/volume] in Serum). Row 478 has pmol/l as its unit supporting [Moles/volume], whereas row 479 has only the name and normal flags (evidence_level name). No Serum or Plasma candidate exists in the candidate list for holotranscobalamin, and the specimen is omitted in the truncated Finnish string (the final s belongs to sitoutunut), limiting certainty to medium and low respectively.

#### Group 246

All three rows in group 246 (b-igh-d, bm-igh-d, ts-igh-d) could be mapped to in-target LOINC molecular genetics concepts for immunoglobulin heavy chain (HC) gene rearrangements: 3017312 for blood and tissue, and 40763629 for bone marrow. The earlier pass guessed 'IGH gene rearrangement', which caused the FISH concept (21492159, 'IGH gene rearrangements [Presence] in Blood or Tissue by FISH') to rank highest by string similarity even though the Finnish '-d' suffix specifies a DNA molecular genetics test rather than FISH. Fortunately, the correct 'HC gene rearrangements ... by Molecular genetics method' concepts were still retrieved in the top three candidates.

#### Group 247

All 6 rows in group 247 could be mapped to in-target LOINC concepts (`3006706` for `li-igm` in CSF and `3028026` for the serum, plasma, and unprefixed IgM codes). The candidate list had exact high-usage LOINC matches, and the initial guesses were accurate. Certainty was kept at `medium` for row 483 (no specimen prefix in `igm`, though `g/l` strongly points to serum/plasma) and for rows 486 and 488 (missing `UNIT`, where IgM's ~970 kDa molecular weight makes `g/l` and `umol/l` numerically close around 0.4–2.8).

#### Group 248

All 6 rows in group 248 mapped cleanly to standard `in_target` LOINC concepts for Beta-2-Microglobulin (`3009385` for CSF `li-b2miglo`, `3013201` for serum `s-b2miglo`, and `3018081` for urine `u-b2miglo`). The candidate list contained all needed specimens and properties with strong OHDSI network usage (`record_count`), and the earlier guesses accurately identified the right concepts. Row 491 lacked a unit (`evidence_level` = `name+values`) but its deciles (1.5-6) and reference ranges (~0.75-2.26) unambiguously confirmed mg/l (`[Mass/volume]`). Row 494 (`u-b2miglo`) had neither unit nor values (`value_missing_p` = 100), so it was mapped to `[Mass/volume]` at `medium` certainty based on standard Finnish reporting for proteins and absence of a qualitative `-O` suffix, rather than assuming `[Presence]`.

#### Group 249

In group 249, only row 495 (`b-hba1c` in `%`) could be mapped (to `3004410`, `Hemoglobin A1c/Hemoglobin.total in Blood`), supported by both the `%` unit and deciles 5.3-8.5 (note that its `reference_ranges` of 6.82-19.64 appear anomalous or mixed). Rows 496 (`b-hba1c` in `mmol/mol`), 497 (`b-hba1c` with no unit but `mmol/mol` reference ranges of 20-42), and 498 (`cb-hba1c` in `mmol/mol`) could not be mapped because the candidate list completely lacked `[Moles/mole]` HbA1c concepts (such as `Hemoglobin A1c/Hemoglobin.total [Moles/mole] in Blood` and its `Capillary blood` counterpart), even though the earlier guesses explicitly requested `[Moles/mole]`. Improving candidate retrieval to include `[Moles/mole]` LOINC concepts (e.g. IFCC HbA1c) and capillary blood variants would resolve these unmapped rows.

#### Group 250

Row 499 (`vb-methemoglobiini`, `%`) mapped cleanly with high certainty to `3024889` (`Methemoglobin/Hemoglobin.total in Venous blood`), supported by the `vb-` prefix, `%` unit, and 0-1% reference ranges. No candidate gaps or process issues were observed in this single-row group.

#### Group 251

Both rows (`500` with `ng/l` and `501` without a unit) represent `li-fostau` (`Li-Fosfo-tau proteiini`) and could be mapped to `43055225` (`Phosphorylated tau 181 [Mass/volume] in Cerebral spinal fluid by Immunoassay`). The earlier pass guessed `Tau protein.phosphorylated [Mass/volume] in Cerebral spinal fluid`, which pulled in many total tau and ratio concepts (`3000242` scored highest at 0.930, but total tau is the wrong analyte given both the `fostau` name and the ~60 ng/l upper reference limits). No methodless or un-numbered phosphorylated tau in CSF candidate appeared in the retrieved list, leaving `43055225` as the best fit with `medium` certainty due to the added `181` and `by Immunoassay` qualifiers.

#### Group 252

All four rows in group 252 (`p-kysc` and `s-kysc`) mapped cleanly to LOINC `3030366` (`Cystatin C [Mass/volume] in Serum or Plasma`). The candidate list contained the exact `in_target` LOINC concept with strong network usage (`record_count` 680,530), and the earlier pass's guess was accurate across all rows. Rows 503 and 505 lacked `UNIT` values in the extract, but row 505 had numeric `value_deciles` and both had `reference_ranges` (~0-1.4) confirming `mg/l` mass concentration.

#### Group 253

Both rows (506 and 507) represent `p-pc` (`P -Proteiini C`) and could be mapped using their numeric distributions and reference ranges (~73-140%), which clearly indicate Protein C functional activity (`actual/normal`, `%`) rather than mass concentration or antigen (`-Ag`). The earlier guess (`Protein C actual/normal in Plasma`) rightly pointed to functional activity in plasma, though no methodless LOINC concept exists in the candidate list, leaving an unavoidable choice between Coagulation assay (`3020287`) and Chromogenic method (`3037384`); `3020287` was selected by higher `record_count` with `3037384` recorded as an alternative.

#### Group 254

Group 254 contains a single row (row_id 508, `s-osteoca`, `ug/l`), which mapped cleanly with high certainty to `3028772` (`Osteocalcin [Mass/volume] in Serum or Plasma`). Both the Finnish LongName (`S -Osteokalsiini`) and the unit (`ug/l`, matching `target_unit` `ug/L`) agree directly with the LOINC concept, and the earlier guess accurately retrieved the right candidate.

#### Group 255

Both rows in group 255 (`s-teofy`, `S -Teofylliini`) mapped cleanly with high certainty to `in_target` LOINC concepts: row 509 (`mg/l`, 1% share) to `3016072` (`Theophylline [Mass/volume] in Serum or Plasma`) and row 510 (`umol/l`, 77% share, supported by deciles 20-84 and reference ranges ~29-103) to `3018851` (`Theophylline [Moles/volume] in Serum or Plasma`). The candidate list contained the exact plain, unqualified serum/plasma concepts needed for both mass and molar units, and the earlier guesses were accurate.

#### Group 256

Group 256 contained a single row (`511`, `p-troponiinit`), which mapped cleanly with high certainty to `40769783` (`Troponin T.cardiac [Mass/volume] in Serum or Plasma by High sensitivity method`). Although `TEST_NAME` did not include a high-sensitivity qualifier in text, the `ng/l` unit, deciles starting at 8 ng/l, and unisex adult reference upper limit of ~14.3 ng/l decisively identify the high-sensitivity cardiac troponin T assay over the conventional `ug/L` concept (`3019800`). The candidate list and initial guess covered the exact target concept.

#### Group 257

All 11 rows in group 257 were mapped. Rows 512-520 (`p-tsh` and `s-tsh`) map cleanly to `3009201` (`Thyrotropin [Units/volume] in Serum or Plasma`), including row 519 where `u/l` has values 0.46-3.74 indicating a missing `m` prefix for `mu/l`, and rows 515 and 520 where `UNIT` and `value_deciles` are absent but `reference_ranges` still confirm the standard mIU/L scale. Rows 521-522 (`us-tsh`, `uS-Tyreotropiini`) map to `42870560` (`Thyrotropin [Units/volume] in Cord blood`) with `medium`/`low` certainty because no `Cord serum` concept exists in the candidate list (and `target_unit` on `42870560` is `10*-6.[iU]/L` while Finnish cord TSH is reported in `mu/l`, i.e., `10*-3.[iU]/L`).

#### Group 258

Group 258 contained a single row (523, `s-t4`, `S -Tyroksiini`, `nmol/l`) which mapped cleanly with high certainty to `3014620` (`Thyroxine (T4) [Moles/volume] in Serum or Plasma`), matching component, molar property, serum specimen, and absence of a method qualifier. No gaps in the candidate list or issues with the initial guess were observed.

#### Group 259

Both rows in group 259 (`hdl/kol`, row 524 with `%` and deciles `21` to `47`, and row 525 with `evidence_level` `name`) were mapped to `3023884` (`Cholesterol in HDL/Cholesterol.total [Mass Ratio] in Serum or Plasma`). The earlier pass's guess (`Cholesterol in HDL/Cholesterol.total in Serum or Plasma`) correctly identified the component ratio and specimen, and the pooled candidates included the key options (`3023884` `[Mass Ratio]` and `42868674` `[Molar ratio]`, alongside the inverted `total/HDL` concepts `3011163` and `3016087`). The only subtle tension is between `[Mass Ratio]` (`3023884`, `target_unit` `1`, 5.1M records) and `[Molar ratio]` (`42868674`, `target_unit` `/10*3`, 0 records): because Finnish labs measure both `hdl` and `kol` in `mmol/L`, the underlying calculation is technically a molar ratio, yet for identical molecules it is numerically identical to a mass ratio and `3023884` is the standard OHDSI target whose unit `1` matches `%` cleanly.

#### Group 260

Both rows (526 and 527) share the Finnish local code `hdl/kol.` (HDL cholesterol to total cholesterol ratio) without a specimen prefix and map to `3023884` (`Cholesterol in HDL/Cholesterol.total [Mass Ratio] in Serum or Plasma`). Row 526 provides strong quantitative confirmation via `UNIT` `%` and deciles `[23..50]`, matching HDL as a percentage of total cholesterol and harmonizing cleanly to `target_unit` `1`, whereas row 527 has `evidence_level` `name` only and is therefore assigned `medium` certainty with the `[Molar ratio]` concept (`42868674`) noted as an alternative. The candidate list included the exact needed ratio concepts alongside inverse (`total/HDL`) and single-analyte (`HDL`) concepts, and the earlier pass's guess pointed directly to the right neighbourhood.

#### Group 261

Group 261 contains a single row (row 528, `fl-gyn-hoi`), which could not be mapped. While the `fl-` prefix identifies the specimen as vaginal discharge (`prefix_meaning`: Vaginal discharge), the local suffix `-gyn-hoi` does not identify a specific analyte or method, and there is no `LongName`, `analyte_meaning`, `UNIT`, or value distribution to clarify what was measured. The earlier pass guessed `Microscopic observation [Identifier] in Vaginal fluid` purely from the specimen, which retrieved method-specific microscopy candidates (Wet preparation, Gram stain, KOH preparation, cytology) that neither match a method-less observation nor have support in the code itself. Mapping this code reliably would require a local laboratory catalogue definition for `fl-gyn-hoi`.

#### Group 262

Group 262 contains a single uncoded local test, `pt-ekghoi` (row 529), with `evidence_level` = `name` and no `LongName` or numeric values. The `pt-` prefix and `ekg` root clearly identify a patient ECG investigation, so it was mapped to `3013512` (`EKG study`) with `low` certainty because the trailing `hoi` element could not be definitively decoded (likely Finnish `hoito`/`hoitaja`/`hoitoyksikko`, i.e., ward or nurse-performed ECG). The candidate list covered general EKG study, narrative observation, stress test, and Holter options adequately; resolving the local `hoi` convention from source system metadata would raise certainty.

#### Group 263

Both rows in group 263 share the local code `p-lakthoi` and were mapped to `3014111` (`Lactate [Moles/volume] in Serum or Plasma`). Row 530 provides the unit `mmol/l` directly, while row 531 lacks a unit but has deciles (`0.75` to `2.56`) that clearly correspond to `mmol/l`. Neither `LongName` nor `analyte_meaning` is populated, leaving the trailing `hoi` in `p-lakthoi` unexplained (possibly referring to care/treatment context such as `hoito` or `hoitoyksikkö`), so certainty is kept at `medium` for both rows. The candidate list contained the right concept at rank 1, and the earlier guess matched the available evidence.

#### Group 264

All five rows in group 264 mapped to `3036481` (`Cortisol [Moles/volume] in Serum or Plasma`). Rows 533 (`p-korsol`) and 535 (`s-korsol`) had `nmol/l` units, deciles, and reference ranges confirming `[Moles/volume]`, while rows 534 and 536 lacked units and numeric values (`evidence_level` `name`) but still showed morning cortisol `nmol/l` reference ranges (~140-650). Row 532 (`fs-korsol`, fasting serum) lacked an exact fasting `[Moles/volume]` candidate—the only fasting candidate (`3024231`) was `[Mass/volume]` and `--pre 12 hour fast`—so it fell back to the plain `3036481` concept per the fallback rule.

#### Group 265

Both rows in group 265 represent Finnish salivary cortisol (`sa-korsol`, `Sa-Syljen kortisoli`) and map cleanly to `3039429` (`Cortisol [Moles/volume] in Saliva (oral fluid)`). Row 537 has explicit `nmol/l` units, while row 538 lacks a unit and has 82.65% missing numeric values, but its quantitative code, observed deciles (`0.5` to `5.6`), and reference range (`[0,3]`) match salivary cortisol in `nmol/L` rather than a qualitative assay or mass concentration. The candidate list contained the exact in-target LOINC concept, and the earlier pass guess aligned accurately with the row evidence.

#### Group 266

Both rows in group 266 represent the same Finnish code `l-myelos` (myelocytes as a percentage of leukocytes in blood) and map cleanly to `3017181` (`Myelocytes/Leukocytes in Blood`), which is `in_target` with a high record count. Row 539 has unit `%` and numeric values, while row 540 lacks a unit and has 99.64% missing numeric values, though its remaining deciles (`[0..2]`), `[0,0]` reference ranges, and `L-` prefix confirm the same percentage property. No candidate gaps or misleading guesses were present in this group.

#### Group 267

Both rows of `s-meoh` (`S -Metanoli`) could be mapped to `Methanol [Moles/volume] in Serum or Plasma` (`3008402`). Row 541 has `UNIT` `mmol/l`, confirming `[Moles/volume]` with high certainty. Row 542 accounts for 93% of records (`n=690`) but lacks `UNIT` and has 100% missing numeric values with only `N[153]` in `test_outcome`, leaving `[Mass/volume]` (`3018173`), `[Presence]` (`3017633`), or the out-of-target property-agnostic `Methanol [Measurement] in Serum or Plasma` (`646946`) as plausible alternatives and reducing certainty to `low`. The candidate list was complete and the earlier guesses were appropriate.

#### Group 268

Group 268 contains two rows for `p-mypa` (`P -Mykofenolihappo`), both mapping cleanly to `3027653` (`Mycophenolate [Mass/volume] in Serum or Plasma`), an in-target LOINC concept matching the `P-` plasma specimen without adding unstated method (`LC/MS/MS`) or timing (`--trough`/`--peak`) qualifiers. Row 543 has high certainty supported by `mg/l` and therapeutic-range deciles (0.63-6.29), whereas row 544 has `evidence_level` `name` only (missing unit and deciles), so its certainty is `medium` with `42868685` (`[Moles/volume]`) noted as an alternative. The candidate list and initial guesses were well aligned with the analyte and no candidate gaps were observed.

#### Group 269

Group 269 contains a single row (row_id 545, `konediffi,lym`) which mapped cleanly with high certainty to `3037511` (`Lymphocytes/Leukocytes in Blood by Automated count`). The Finnish term `konediffi` explicitly denotes an automated (`kone`) leukocyte differential (`diffi`), `lym` specifies lymphocytes, and the `%` unit plus deciles (`[16, 20, 24, 27, 29, 32, 34, 37, 42]`) confirm a peripheral blood lymphocyte percentage. The candidate list included the exact `in_target` concept as well as the methodless (`3002030`) and specimen-unspecified (`3033622`) variants, and the earlier guess accurately retrieved the right concept neighborhood.

#### Group 270

Group 270 contains a single row (`konediffi,neuttot`, row 546), which mapped cleanly to `3013650` (`Neutrophils [#/volume] in Blood by Automated count`). The `TEST_NAME` explicitly specifies both the analyte (`neuttot`, total neutrophils) and the automated method (`kone` in `konediffi`), and the `e9/l` unit with deciles from `2.1` to `7.1` confirms both the `[#/volume]` property and a peripheral blood specimen despite the absence of a `B-` prefix. The candidate list included the exact `in_target` concept needed, and the earlier pass's guess aligned with the row's own evidence.

#### Group 271

Both rows in group 271 share the local code `b-kdiffi,mono` and could be mapped to `3011948` (`Monocytes/Leukocytes in Blood by Automated count`). Row `547` has strong evidence (`UNIT` `%`, deciles `6.2`–`11.6`, and reference ranges `4`–`12`), leaving only the `by Automated count` qualifier dependent on interpreting `k` in `kdiffi` as *koneellinen* (automated) in the absence of `LongName`. Row `548` lacks both `UNIT` and numeric values (`evidence_level` `name`), so it carries `low` certainty and lists the absolute count (`3033575`) as an alternative. The candidate list contained all relevant target concepts (`%`, `#/volume`, automated, manual, and methodless), though the earlier pass's guess for row `548` (`Monocytes in Blood by Automated count`) omitted the denominator (`Leukocytes` or `[#/volume]`). Populating `LongName` from the national nomenclature would confirm whether `kdiffi` explicitly denotes automated counting.

#### Group 272

Group 272 contains a single row (row_id 549, `b-diffi,l-eos`), which mapped cleanly with high certainty to `3006504` (`Eosinophils/Leukocytes in Blood`). The candidate list included the methodless concept as well as manual and automated count variants; following the rule not to invent an unstated method, the methodless `in_target` concept with `%` as target unit and 267M network records was selected.

#### Group 273

Group 273 contains a single row (`b-diffi-kd`, `row_id` 550) with `evidence_level` `name`, no `LongName`, and 100% missing numeric values, which is consistent with a panel header code. It was mapped to `42870588` (`Differential panel, method unspecified - Blood`), which is `in_target` and well-used (`record_count` 684,850), rather than the CBC-including candidates (`40760140`) or the zero-count `Auto Differential panel - Blood` (`40760142`). Because `-kd` is not a standard national suffix and no `LongName` is present to confirm whether it means automated differential (`koneellinen diffi`) or a local lab suffix, certainty is `medium` and those alternatives are noted.

#### Group 274

All 11 rows in group 274 are potassium (`-k` / `Kalium`) measurements across arterial blood, capillary blood, 24-hour urine, plasma/serum, and spot urine, and all 11 mapped cleanly to `in_target` LOINC concepts. The only minor gap is row 555 (`fp-k`), which specifies a fasting plasma sample (`fP`); because no `--fasting` potassium concept exists in the candidate list (likely absent from LOINC itself), it falls back to the plain `Potassium [Moles/volume] in Serum or Plasma` (`3023103`). Even for rows missing `UNIT` (554, 557, 559, 561), the `value_deciles` and `reference_ranges` unambiguously confirm the molar concentration (`mmol/l`) or 24-hour molar excretion (`mmol/24h`) properties.

#### Group 275

All 12 rows in group 275 represent Calcium measurements (`du-ca`, `fp-ca`, `fs-ca`, `p-ca`, `s-ca`, `u-ca`) and could be mapped using in-target LOINC concepts. For `fp-ca` (rows 565-566) and `fs-ca` (row 567), the earlier pass guessed `Calcium [Moles/volume] in Serum or Plasma --fasting`, which does not exist in LOINC or the candidate list, so these mapped to the plain `Calcium [Moles/volume] in Serum or Plasma` (3015377). Rows without units (`du-ca` 564, `fp-ca` 566, `p-ca` 569, `u-ca` 573) still had reference ranges or value deciles that clearly confirmed SI molar units, while `s-ca` with `g/l` (row 570, n=13, unit_share 0%) was mapped to `[Mass/volume]` (3006906) at low certainty because `g/l` lacks supporting values and could be a source-system unit error.

#### Group 276

Both rows in group 276 (rows 574 and 575 for `s-li`, `S -Litium`) were mapped to `3024666` (`Lithium [Moles/volume] in Serum or Plasma`), an `in_target` LOINC concept with `target_unit` `mmol/L` and high OHDSI usage. Row 574 had full `name+unit+values` evidence (`mmol/l`, deciles `0.4-1`, reference ranges `0.49-1.2`), while row 575 lacked `UNIT` and numeric values (`value_missing_p` 100%) but still carried `reference_ranges` (`0.49-1.2`) and abnormality flags confirming a quantitative molar assay, justifying `medium` certainty. The candidate list contained all relevant lithium concepts and the earlier pass's guess (`Lithium [Moles/volume] in Serum or Plasma`) accurately matched the plain serum lithium code without inventing a `--trough` qualifier.

#### Group 277

All 11 rows in group 277 represent sodium measurements (`Natrium`) across capillary blood (`cb-na`), 24-hour urine (`du-na`), fasting plasma (`fp-na`), plasma (`p-na`), serum (`s-na`), and spot urine (`u-na`), and all could be mapped to standard, `in_target` LOINC concepts. For `fp-na` (rows 579 and 580), the earlier pass guessed `Sodium [Moles/volume] in Serum or Plasma --fasting`, which does not appear in the candidate list (and does not exist as a standard LOINC concept here), so both rows were mapped to the plain `Sodium [Moles/volume] in Serum or Plasma` (`3019550`) with lowered certainty. For row 577 (`du-na`), the raw `MEASUREMENT_UNIT` was `mmol` but was corrected to `mmol/24h` in `UNIT`, which agrees well with the deciles and reference ranges for `[Moles/time] in 24 hour Urine` (`3002079`).

#### Group 278

Group 278 contains a single row (`row_id` 587, `b-trombos`), which maps cleanly with high certainty to `Platelets [#/volume] in Blood` (`3007461`). The `b-` prefix, `trombos` stem, `e9/l` unit, deciles (169-345), and reference range (150-360) all consistently identify an unspecified-method blood platelet count, and the plain concept was chosen over `by Automated count` (`3024929`) since no method is indicated in the code.

#### Group 279

Both rows in group 279 represent `b-everoli` (`B -Everolimuusi`) and map cleanly to LOINC `3030703` (`Everolimus [Mass/volume] in Blood`). Row 588 has strong agreement between name and unit (`ug/l`), whereas row 589 lacks a unit and value deciles (`evidence_level` `name`) and therefore receives `medium` certainty. The candidate pool included appropriate LOINC and SNOMED concepts for everolimus, and the earlier guess (`Everolimus [Mass/volume] in Blood`) accurately retrieved the plain blood concept without falsely steering toward the `--trough` or `by LC/MS/MS` variants.

#### Group 280

Both rows in group 280 represent `b-tacro` (`B -Tacrolimus`) and mapped cleanly to `3026250` (`Tacrolimus [Mass/volume] in Blood`), which is an `in_target` LOINC concept matching the plain code without inventing an unstated method or `--trough` timing. Row 590 had full unit and value evidence (`ug/l`, deciles `4.5-11.6`) supporting `high` certainty, while row 591 lacked a unit and numeric values (`evidence_level` = `name`, `value_missing_p` = 100) and was therefore graded `medium` certainty using its `5-15` reference ranges and standard reporting convention. The candidate list and earlier guess (`Tacrolimus [Mass/volume] in Blood`) were accurate and complete for this group.

#### Group 281

All three rows in group 281 could be mapped to in-target LOINC concepts. Row 593 (`du-tilavu` with `ml` and deciles 1200-3200) is an unambiguous match for `Volume of 24 hour Urine` (`3012565`), and row 594 (`du-tilavu` without unit or values) maps to the same concept with medium certainty because a 24-hour flow concept (`3017768`) cannot be ruled out without units. Row 592 (`cu-tilavu`, collected urine of unspecified duration) maps to `Volume of Urine` (`3036603`) as the closest general urine volume, since the candidate list only includes specific fixed-hour collections (2h, 4h, 5h, 8h, 10h, 12h, 24h, 72h) and no generic timed/collected urine volume concept.

#### Group 282

Both rows (595 and 596) represent the Finnish code `s-tygl-va` (serum thyroglobulin antibodies, where `-va` stands for vasta-aineet) and mapped cleanly to `3025547` (`Thyroglobulin Ab [Units/volume] in Serum or Plasma`, `in_target` = TRUE, 1.4M OHDSI records). Row 595 has full evidence (`u/ml`, deciles, and reference ranges around 42), while row 596 lacks a unit and numeric values but retains numeric reference ranges (`[,40]`) confirming it is the same quantitative assay rather than a qualitative test. The candidate list was appropriate and the earlier pass's guess pointed to the right analyte, though `Thyroglobulin Ab [Units/volume] in Serum` without a method does not exist in the candidate pool and `Serum or Plasma` is the standard LOINC concept.

#### Group 283

Group 283 contains a single row (row_id 597, fp-kolhdl), which mapped cleanly to 3023602 (Cholesterol in HDL [Moles/volume] in Serum or Plasma) with high certainty supported by the code, mmol/l unit, value deciles (0.97-2.12), and reference ranges (AF/AM >=1). No --fasting HDL cholesterol candidate was present in the candidate list (the earlier guess included --fasting), so the plain in-target Serum or Plasma concept was chosen.

#### Group 284

Group 284 contains a single row (row 598, `s-kipa`) with `evidence_level` `name`, `value_missing_p` 100, and no `LongName` or `analyte_meaning`. It was mapped to `3001019` (`Free T4 and TSH panel - Serum or Plasma`) with `low` certainty because `s-kipa` abbreviates *kilpirauhaspaketti* (serum thyroid panel, matching a panel order with 100% missing numeric values), which standardly includes TSH and free T4 in Finnish laboratories, though the exact panel composition is not documented in the row and no broader thyroid panel concept appeared in the candidates.

#### Group 285

Both rows (599 and 600) share the bare local TEST_NAME 'koivu' without a specimen prefix, LongName, or explicit IgE qualifier, and both mapped cleanly to Silver Birch IgE Ab [Units/volume] in Serum (3027300). Even though row 600 lacked a unit, its reference range [0,0.35] and value deciles [0.4..37] matched the classic 0.35 kU/L specific IgE cutoff, reinforcing the reading of row 599 (u/ml, deciles [0.44..29]). The candidate list was well targeted by the earlier guess ('Betula verrucosa IgE Ab [Units/volume] in Serum') and contained the appropriate in-target concept with high network usage, though a broader birch-allergy or Serum-or-Plasma in-target option was not needed here.


## group-size-05

### 2_GuessLoincName

#### Group 1

This group consists of local non-standard Finnish autoantibody strings for Sjögren syndrome A (Ro, Ro52, Ro60) and B (La) in serum, none of which have `LongName` or `analyte_meaning` populated. The main ambiguity is the LOINC property for rows 2, 3, 4, 6, and 7 (`evidence_level` = `name`, `value_missing_p` = 100): while rows 1 and 5 carry `u/ml` (`[Units/volume]`) at low `unit_share` (3-5%) and `test_outcome` flags (`N`/`A`) suggest some labs may report qualitative/ordinal interpretations alongside or instead of numeric titers/units, the code names lack a `-O` suffix, so brackets were omitted rather than guessing between `[Units/volume]` and `[Presence]`. Note also that row 7 encodes the specimen as a Finnish word (`seerumista`) rather than an `s-` prefix, leaving `prefix_meaning` blank.

#### Group 2

In this group, both codes have exact official LongName entries, making analyte and specimen identification straightforward. For row 9 (s-ihotab without a unit or numeric distribution, 99.02% missing values), the reference range [0,10] and H flags suggest a titer cutoff just like row 8, though leaving the property bracket off avoids borrowing the sibling row's unit and keeps both titer and presence/concentration LOINC candidates retrievable; notably, in Finnish practice qualitative/text-formatted titer results like '<10' often drop numeric values during extraction. For rows 10 and 11 (s-ranao3e), LOINC naming for allergen components varies between common names and Latin binomials (Cashew nut vs Anacardium occidentale) and whether 'recombinant' or the allergen code (f443) appears in the component, while row 11's low deciles (up to 0.01) reflect predominantly negative specific IgE results in U/ml (or kU/l) matching [Units/volume].

#### Group 3

This group contains two allergen-specific IgE tests (f44 strawberry and f218 paprika/sweet pepper), each split into a quantitative `u/ml` row and a unitless row with 100% missing numeric values. The main ambiguity is LOINC's exact allergen naming for f218 (`Paprika` vs. `Sweet pepper` or `Bell pepper` or Latin species `Capsicum annuum`) and whether the missing-unit rows represent unrecorded units or qualitative/text reports (e.g. RAST class or `<0.35` strings stripped during numeric extraction), since `test_outcome` still shows `N` flags.

#### Group 4

All three rows in this group are allergen-specific IgE tests (horse dander e3 and alder pollen t2) with a standard 0.35 cutoff matching kU/l or U/ml. A notable gotcha is row 17 (s-hevohie with missing unit): despite having 95.41% missing numeric values, its code is not qualitative, its test_outcome includes H flags, and its reference range [0,0.35] and numeric deciles [0, 0.1, 0.18, 0.36, ...] clearly point to the same quantitative [Units/volume] assay as row 16 (likely because below-detection results like '<0.35' or text interpretations caused numeric extraction to fail). Two minor ambiguities remain for LOINC matching: Finnish 'leppä (t2)' corresponds specifically to grey alder (Alnus incana) in allergen panels, which LOINC may name 'Grey alder' or 'Alnus incana' rather than generic 'Alder', and ImmunoCAP allergen IgE units in Finland are typically kU/l (equivalent to U/ml), so preserving the allergen code (e3, t2) or knowing whether '<0.35' strings drove the missingness in row 17 would further reduce ambiguity.

#### Group 5

In this group, serology codes without units (`li-borrabm` row 20, `s-borrabm` row 22, `s-legiabm` row 23) have very high `value_missing_p` (96-99.8%) and `A` flags in `test_outcome`, making it ambiguous whether laboratories report them qualitatively (`[Presence]`), as titers, or as numeric units/indices (row 20 even carries `reference_ranges` `[,3]` without a unit). `s-psolab` (rows 24-25) splits cleanly into two distinct LOINC properties by unit (`titre` vs `u/ml`), showing how one local code spans different assay types (IIF vs immunoassay). Finally, the Finnish `LongName`s omit organism species (`Borrelia` vs `Borrelia burgdorferi`, `Legionella` vs `Legionella pneumophila`); including assay/text-result snippets or species metadata from the LIS would resolve both the scale and component ambiguities.

#### Group 6

Both tests in this group (`s-munavae` and `s-ttgaba`) have complete `LongName` values and identical reference ranges across their unitless and unit-bearing rows (`0-0.35` for egg white IgE and `0-7` for tissue transglutaminase IgA). A minor ambiguity in row 28 is the proprietary/method-encoded unit `eliau/ml` (Phadia EliA fluoroenzymeimmunoassay, 2% share), which shares the exact same `0-7` reference range as the `u/ml` row (row 29) and therefore likely represents the same assay rather than a distinct LOINC method variant, though semantic search may return both plain `in Serum` and `by Immunoassay` candidates. In row 27 (`s-munavae`), `value_missing_p` is 96.34% with no unit recorded, yet the numeric deciles and `[0,0.35]` cutoff clearly indicate the quantitative `[Units/volume]` test rather than a qualitative screen.

#### Group 7

Both rows share the same code (`p-c1qabg`, Finnish `P-Komplementti C1q, IgG-vasta-aineet`). Row 31 has `u/ml` (`[Units/volume]`) with almost no missing numeric values (3.03%), whereas row 32 has `evidence_level = name` (no unit, no value deciles) and 95.65% missing numeric values. Even though row 32 likely reflects either unrecorded units or qualitative/text-only reporting (negative/positive/equivocal), the code lacks `-O` or a qualitative label, so `[Presence]` cannot be inferred from missingness alone and the unit cannot be borrowed from row 31; omitting the property bracket in row 32 keeps the search open to both quantitative and qualitative candidates. Having the distribution of text/non-numeric results (e.g., top string values when `value_missing_p` is high) would help disambiguate whether row 32 is truly qualitative `[Presence]` vs. quantitative results with missing unit metadata. Also, Finnish labs frequently prefix autoantibodies with `P-` even when LOINC terms are predominantly defined on `Serum` or `Serum or Plasma`.

#### Group 8

In this group, `s-chpnabg` splits cleanly by unit: row 37 (`titre`, 2-fold dilutions 32–256) maps to `[Titer]`, whereas rows 36 (`au/ml`, 0% unit_share) and 38 (`u/ml`) both map to `[Units/volume]`. A potential search pitfall for rows 33 and 36–38 is LOINC's historical naming split between `Chlamydia pneumoniae` and `Chlamydophila pneumoniae`. Both cardiolipin IgM rows (`p-kardabm` row 34 and `s-kardabm` row 39) have >90% missing numeric values and `N`/`A` outcome flags, which could falsely suggest qualitative reporting, but their numeric upper reference limits (~11 and ~27–29) confirm quantitative `[Units/volume]` (MPL-U/mL) assays; notably, `s-kardabm` is marked `evidence_level` = `name` even though `reference_ranges` are populated. For `li-chpnabg` (row 33), no unit or range is given, leaving ambiguity between `[Units/volume]`, `[Titer]`, and CSF/serum antibody index, so the property brackets were omitted.

#### Group 9

All three rows in this group (`li-hsv2abg`, `li-hsvab`, `s-hsvab`) have `evidence_level` equal to `name` with `value_missing_p` at 100% and no units or reference ranges, so the property (`[Units/volume]`, `[Titer]`, or `[Presence]`) cannot be determined from the data. In Finnish lab practice, `Li-HSVAb` and `S-HSVAb` without an immunoglobulin class or `-O` qualifier can represent either a single total/complement-fixation/EIA antibody measurement or a bundle/panel ordering IgG and IgM together (often reported as EIU or titers), and `Herpes simplex virus Ab` without serotype can also correspond to HSV 1+2 combined assays in LOINC. Omitting the property brackets allows the semantic search to surface both quantitative and qualitative candidates as well as panel vs. single-analyte terms; having even a few non-missing numeric values, units, or sub-test structure would resolve whether these are quantitative EIU/titer assays or panels.

#### Group 10

All three rows are serum viral antibody tests (`S-*Ab`) without units recorded in this extract. For `s-dengab` (row 43) and `s-infbab` (row 45), `evidence_level` is `name` with 100% missing numeric values and no `-O` suffix, so the scale/property (whether `[Presence]`, `[Titer]`, or `[Units/volume]`) is ambiguous; omitting the property brackets keeps the search focused on the component and serum specimen. Note that `s-infbab` has `unit_share` of 16%, meaning 84% of its records carry a unit elsewhere that would clarify its property. For `s-hivab` (row 44), 71% of records contain numeric values tightly clustered around 0.067-0.091 with no unit, characteristic of unitless immunoassay signal-to-cutoff (S/CO) index values below 1.0; whether this maps to a quantitative `[Units/volume]`/`[Ratio]` index term or a `[Presence]` term whose raw S/CO was stored numerically will depend on the available LOINC candidates.

#### Group 11

Row 49 (`s-toxoabg`) illustrates an important ambiguity in this data: 98.71% of its 6,512 records have no numeric value, yet the remaining ~1.3% carry numeric deciles (`3.1` to `69`) and a reference range (`AF[0,1.6]`) consistent with IU/mL (`[Units/volume]`). This suggests most laboratories report `s-toxoabg` qualitatively as text (negative/positive) without using a `-O` suffix, while a minority report the underlying quantitative IU/mL values without populating `MEASUREMENT_UNIT`; having access to the frequent text result strings (e.g., neg/pos vs numeric) would clarify whether row 49 maps better to `[Units/volume]` or `[Presence]`. Row 47 (`s-toxoab`) has no unit or values and no `-O` suffix, so it is ambiguous between a qualitative screening test (`[Presence]`), a `[Titer]`, or a quantitative concentration, as well as whether it represents total antibodies (`Toxoplasma gondii Ab`) or an IgG/IgM panel. Similarly, row 46 (`li-toxoabg`) lacks units and values, leaving `[Units/volume]`, `[Presence]`, and `[Titer]` all plausible in CSF.

#### Group 12

In this group, rows 50 and 51 (`s-chlaab`, `s-schiab`) have `evidence_level` `name` and 100% missing numeric values, so it is ambiguous whether the laboratories reported them as qualitative `[Presence]`, `[Titer]`, or quantitative `[Units/volume]` (e.g., ELISA IgG/IgA/IgM panels or total antibodies); omitting the property brackets keeps the search broad across scale variants. Rows 52 and 53 (`s-tuma,vasta-aineet`, Finnish for antinuclear antibodies) illustrate how a single test can appear with an explicit `titre` unit in one row and an empty unit with 100% missing values in another, even though row 53 shares nearly identical numeric `reference_ranges` (`AF[0,340.29]`) indicative of titer cutoffs averaged across labs. Including specimen-specific antibody class information (such as total Ab vs. IgG/IgM) or qualitative text results when numeric values are 100% missing would substantially narrow the LOINC search in similar antibody groups.

#### Group 13

This group consists of locally formatted Finnish antibody test names written out in full (with `,vasta-aineet` instead of national `Ab` mnemonics), so none matched `LongName` or `analyte_meaning` in the national table. Three rows (58, 59, 60) lack a specimen prefix altogether, requiring an assumption of serum based on clinical context, while row 58 uses the compressed abbreviation `cnpb` for CENP-B (`Centromere B`). For `s-tyreoglobuliini,vasta-aineet` (rows 55–57), two different unit strings (`iu/ml` and `u/ml`) and an empty-unit row with reference ranges (`0–28.17` / `0–22.25`) all map to `[Units/volume]`, though without knowing whether `u/ml` reflects a local arbitrary unit or a typo for `iu/ml`, they cannot be distinguished at the LOINC level. For `treponemapallidum,vasta-aineet` (rows 54 and 59), all values are missing and only `N`/`A` outcome flags exist, leaving genuine ambiguity between a qualitative `[Presence]` screening result and a quantitative index (`[Units/volume]`) or `[Titer]`—having sample text values or assay method metadata would resolve this.

#### Group 14

All three codes in this group (`0mgluk-r1`, `120mgluk`, `2hgluk`) are local time-point glucose abbreviations lacking a national specimen prefix (`P-`, `S-`, or `B-`), `LongName`, and `reference_ranges`. Because `Serum or Plasma` vs `Blood` (including capillary whole blood) cannot be confirmed from the code text or the overlapping mmol/l deciles alone, defaulting to `Serum or Plasma` is the safest search query, though capillary or whole-blood OGTT variants may also appear in candidate results. In `0mgluk-r1`, the `-r1` suffix indicates the oral glucose tolerance challenge (confirming `--baseline` rather than an isolated fasting measurement), whereas the exact challenge load (e.g., 75 g vs 100 g glucose) is absent from all three codes. Capturing specimen information from the source laboratory catalog or pre-normalizing local challenge time-point prefixes (`0m`, `120m`, `2h`) would reduce ambiguity here.

#### Group 15

Both rows in this group represent baseline (0-minute) glucose measurements in mmol/l (`glukras-0` and `p-gluk-vt/0m`), with `glukras-0` clearly indicating a glucose tolerance test (`glukoosirasitus`) and `p-gluk-vt/0m` carrying an ambiguous local `vt` abbreviation. Key ambiguities are the missing specimen prefix on `glukras-0` (mapped to `Serum or Plasma` as standard chemistry, supported by the fasting/baseline `mmol/l` value deciles) and whether `vt` in `p-gluk-vt/0m` denotes a specific provocation test (e.g., tolerance test) or a local administrative/specimen qualifier. Including linked timepoints from the same order (such as `/60m` or `/120m`) or expanding local abbreviations like `vt` would help distinguish between a generic fasting glucose, an OGTT baseline, and another challenge test.

#### Group 16

This group consists of oral glucose tolerance test (OGTT) 0-minute and 60-minute glucose measurements (`fp-gluk0`, `p-gluk0`, `gluk0`, `p-gluk60`), all missing `LongName` and `analyte_meaning`. Main ambiguities: (1) LOINC distinguishes `Fasting glucose [Moles/volume] in Serum or Plasma`, `--baseline`, and `--pre dose glucose` challenge qualifiers, so `fp-gluk0` (carrying both `f` for fasting and `0` for baseline) versus `p-gluk0` (omitting `f`) could plausibly map to either `--baseline` or `--fasting` depending on whether the Finnish source treated them as a standalone fasting draw or an OGTT time point; (2) `gluk0` (row 68) lacks any specimen prefix, requiring a default assumption of `Serum or Plasma` rather than whole or capillary blood; and (3) row 72 (`p-gluk60`) has `evidence_level = name` and empty `value_deciles` despite `value_missing_p` being only 13.95%, so the numeric distribution exists in the underlying data and exposing it would let the property (`[Moles/volume]`) be confirmed directly without omitting the brackets.

#### Group 17

Both codes represent time-point glucose measurements in an oral glucose tolerance test (OGTT), where p-gluk120 clearly corresponds to the 2-hour post-glucose challenge in mmol/l. The main ambiguity is fp-glukgr0: without LongName or value deciles, the gr element most likely stands for glukoosirasitus or gravida (gestational OGTT) at 0 minutes, which could map either to a general fasting plasma glucose concept or specifically to an OGTT baseline (--baseline / --pre dose glucose) concept.

#### Group 18

In row 75 (`p-gluk,tk`), the analyte (`gluk` = glucose), system (`p-` = plasma), and unit (`mmol/l`) clearly point to `Glucose [Moles/volume] in Serum or Plasma`. The local `,tk` suffix is ambiguous (likely indicating a health center / `terveyskeskus` setting rather than a distinct clinical challenge or specimen, as the upper reference limit of 6.1 mmol/l does not fit a post-load test), and the low bound `0.2` in `AF[0.2,6.1]` looks like a data artifact in the aggregated reference range. Knowing local suffix conventions like `,tk` would help confirm whether a setting or point-of-care method was intended.

#### Group 19

Both rows in this small group represent glucose measurements in mmol/l, with two minor local-code quirks. In row 76 (`cb-glukr`), the trailing `r` is ambiguous without a `LongName` (it could reflect a challenge/load test `-R`, a local suffix for test strip/glucometer, or pregnancy screening), though the narrow, near-normal deciles (4.4 to 6.7 mmol/l) and roughly 1:1 record-to-subject ratio point to baseline capillary glucose rather than a multi-point challenge, so omitting an unconfirmed method or challenge qualifier keeps the query focused on `Glucose [Moles/volume] in Capillary blood`. In row 77 (`p-gluk:`), the trailing colon appears to be an artifact of local formatting or truncation, and the value distribution (5.4 to 11.8 mmol/l) fits routine plasma glucose, mapped to LOINC's standard `Serum or Plasma` system. Having raw sample comments or local test descriptions when trailing characters like `r` or `:` occur would help confirm whether a method or challenge timepoint was stripped.

#### Group 20

Two systematic Finnish-code pitfalls appeared in this group. First, the suffix decoder mapped `-p` on `fp-gluk-p` and `p-gluk-p` (rows 80, 81, 84) to `Upright (standing)`, which is clinically implausible for plasma glucose; in local Finnish EHRs `-p` on glucose typically indicates a point-of-care rapid test (`pikatesti`) or urgent (`päivystys`) order, and the `[4,6.1]` mmol/l reference range on rows 80-81 confirms standard fasting plasma glucose rather than a postural or postprandial test. Second, `fp-gluk-2` (rows 78-79) combines the fasting prefix `fP-` with `-2` because some laboratories prefix the entire OGTT series with `fP-`; the `[0,7.8]` / `[3,7.8]` mmol/l reference ranges and elevated deciles (median 6.8 mmol/l) confirm this is the 2-hour post-dose glucose sample rather than fasting, while `p-gluk(2` (row 82) is clearly a truncated `p-gluk(2h)` variant of `p-gluk-2` (row 83). Having `analyte_meaning` populated for `gluk` or flagging posture-specific suffixes (`-P`, `-M`) as invalid for non-postural analytes would improve automated pre-decoding, and knowing whether local `-p` glucose codes represent plasma-calibrated capillary POC devices would clarify whether a glucometer method or `Capillary blood` system is warranted.

#### Group 21

This group consists entirely of blood HbA1c codes with empty LongName and analyte_meaning fields due to local suffixes and prefixes: /p in b-ghba1c/p (likely pikatesti or percent), ,tk in b-hba1c,tk (likely terveyskeskus), and vt in b-vthba1c (likely vieritesti, point-of-care). The main disambiguation was between NGSP/DCCT percent (rows 85-86, deciles ~6-9 and reference range 4-6) and IFCC mmol/mol (rows 87-88, deciles ~36-77 and reference range 20-42), which correspond to different LOINC terms. Row 86 lacked a unit entirely and relied on value magnitudes and reference ranges to confirm percent, while row 89 had neither unit nor values and could only be aimed at the plain blood HbA1c term without borrowing IFCC status from row 88. Expanding the suffix/prefix lookup to recognize common Finnish POCT and clinic qualifiers like vt, ,tk, and /p would reduce ambiguity here.

#### Group 22

In this group, the automated suffix decoder misread `-p` in `b-hb-p` as 'Upright (standing)', whereas alongside `b-hb-pt` and `b-hbpoc` it clearly represents a local point-of-care / rapid test suffix (`pikatesti`). Recognizing local `-p`/`-pt`/`-poc` suffixes as point-of-care indicators rather than posture qualifiers would prevent misleading suffix hints. For `p-tnt-poc` (point-of-care cardiac troponin T), 100% of numeric values are missing and no unit is recorded, creating ambiguity between quantitative mass concentration (`ng/l`) and a qualitative rapid strip (`[Presence]`); recording qualitative result strings or unit metadata when numeric values are absent would resolve this.

#### Group 23

Both codes (`alfa-2-glo` and `alfa1-glob`) are truncated 10-character local codes lacking a specimen prefix, `LongName`, and `analyte_meaning`. However, the `g/l` units, decile magnitudes (around 5.7-8.8 g/l for alpha-2 and 1.3-3.1 g/l for alpha-1), and `AF[1,2] AM[1,2]` reference ranges unambiguously identify serum/plasma protein fractions rather than CSF or urine measurements. The main ambiguity is whether these are reported as part of a serum protein electrophoresis panel (`by Electrophoresis`) or as general globulin fractions; omitting the unstated method follows the naming rules while keeping both plain and electrophoresis candidates reachable in semantic search.

#### Group 24

Three ambiguities stood out in this group. First, `p-b12-bc` (rows 104-105) decodes `-bc` as 'Binding capacity', yet its observed deciles (48-119 pmol/l) sit right in the normal range for active B12 / holotranscobalamin (`P-B12-TC2`), whereas unsaturated B12 binding capacity is typically much higher; having `LongName` or `analyte_meaning` populated would resolve whether `-bc` is truly binding capacity or a local alias for bioactive cobalamin. Second, `b-b-cd19` without a unit (row 99) has reference ranges of ~80-616 (corresponding to cells/uL, E6/l) compared with the E9/l deciles (0-0.47) in row 98; both still map to `[#/volume]` in LOINC, though knowing the unit scaling confirms it is an absolute count rather than a percentage. Third, the trailing `v` in `li-borabmv` and `s-borabmv` is not decoded by `suffix_meaning` (likely standing for Finnish *vasta-aineet*, antibodies, or a VlsE/EIA variant), so clarifying unrecognised trailing letters in `analyte_meaning` would reduce guesswork.

#### Group 25

In this group, none of the rows had `LongName` or `analyte_meaning` populated, and `suffix_meaning` missed two common Finnish suffixes: `-vt` (*vieritesti*, point-of-care test, in `p-prbnp-vt` and `vb-be-vt`) and `-vl` (*vapaa, laskettu*, free calculated, in `s-testo-vl` and `s-hstesvl`). Adding `-vt` and `-vl` to the suffix decoder would make the analyte and method signals clearer. The code `s-hstesvl` (row 108) is slightly ambiguous because of the leading `hs` (likely high-sensitivity or a local prefix variant), though its `pmol/l` deciles (97 to 469) closely match calculated free testosterone in `s-testo-vl` (rows 109-110). Also, LOINC omits `[Moles/volume]` from `Base excess in Venous blood`, and it is worth verifying whether the POC marker `-vt` corresponds to a distinct method-qualified LOINC term or the standard chemistry/blood-gas term.

#### Group 26

Row 112 (`ab-ph(t)`) combines the `ab-` arterial blood prefix with `(t)` for temperature correction, which is not explicitly expanded in `LongName` or `suffix_meaning`; recognizing `(T)` as temperature-corrected blood gas parameters is essential so it maps to `adjusted to patient's actual temperature` rather than plain `pH of Arterial blood`. Row 113 (`hb(vo.hoitaja)`) embeds an administrative/performer note (`vo.hoitaja`, Finnish for clinic/reception nurse, implying point-of-care testing) inside parentheses rather than a specimen prefix or method, and `value_deciles` are absent despite `value_missing_p` being 0 (likely due to small `n=9`). Having a small lookup or rule for common parenthetical suffixes like `(T)` (temperature-corrected) and performer tags like `(vo.hoitaja)` would reduce ambiguity.

#### Group 27

In this group, rows 114 and 115 (`beeta-2`, `s-beeta-2`) lack `LongName` and explicit method labels, but the `g/l` unit and values around 2-5 g/l distinguish the serum protein electrophoresis beta-2 globulin fraction from beta-2 microglobulin (which is measured in mg/l); whether the target LOINC term includes `by Electrophoresis` will depend on the candidate concepts returned. Row 116 (`s-hevabg`) has `name` evidence only with 99.28% missing numeric values and `N`/`A` flags, leaving it ambiguous between `[Presence]` and a quantitative or titer property. Row 117 (`vb-he-tase,vb-ph`) concatenates a broader acid-base study mnemonic with the specific pH code, which the numeric values and reference range (`[7.32,7.42]`) clearly disambiguate as venous blood pH. Row 118 (`y.pse3aba`) is a compact local abbreviation with no decoded prefix, unit, or numeric values, decoded here as *Yersinia pseudotuberculosis* serotype 3 IgA antibodies in serum, though without unit/values the property (`[Titer]`, `[Presence]`, or `[Units/volume]`) cannot be pinned down.

#### Group 28

All four rows in this group (`s-anaabbl`, `s-enaab2`, `s-enaabl`, `s-enaabse`) have `evidence_level` = `name` with empty `LongName`, `analyte_meaning`, `suffix_meaning`, `UNIT`, and `value_deciles`. Two systematic gaps created ambiguity: first, common local suffixes such as `bl` (immunoblot) and `se` (seulonta/screen) are not decoded in `suffix_meaning`, and the trailing `2` in `s-enaab2` gives no clue whether it denotes a second-generation assay, a quantitative variant, or a local duplicate; second, `s-enaabl` has `value_missing_p` = 67.5 (implying about 13 numeric records out of 40) yet `value_deciles` is blank, making it uncertain whether those numbers are true concentrations (`[Units/volume]`), titers, or stray codes in what is ordinarily a qualitative immunoblot. Including decoded `bl`/`se` suffixes and surfacing sample value magnitudes or deciles even for smaller `n` would make quantitative vs. qualitative disambiguation much more reliable.

#### Group 29

Group 29 illustrates two clear challenges with truncated local Finnish codes when `LongName` and `analyte_meaning` are empty: (1) `b-sop.koe` uses a local dot-separated abbreviation for *sopivuuskoe* (crossmatch) with 100% missing numeric values and no unit, leaving ambiguity over the exact LOINC system (e.g. `Blood` vs `Blood product unit` vs `Serum or Plasma`) and whether it represents a single crossmatch interpretation or a compatibility panel; (2) `s-stpn1` and `s-stpn23f` lack `LongName` and `analyte_meaning`, so identifying them as *Streptococcus pneumoniae* serotype 1 and 23F IgG antibodies relies on recognizing the pneumococcal serotype nomenclature (`1`, `23F`) together with the `mg/l` concentration range around the 0.35 mg/l protective threshold. Rows 125 and 127 also show high rates of missing units (41% and 32%) despite having numeric deciles matching rows 124 and 126, reinforcing the need to infer `[Mass/volume]` from value magnitudes when units are omitted.

#### Group 30

Group 30 highlights two naming challenges in legacy Finnish codes without `LongName` or `analyte_meaning`. First, `p-tsh/60` uses a slash rather than a hyphen for a challenge time point (60 min post-TRH), so suffix decoding missed it. Second, `s-statabg` and `s-stchabe` use heavily compressed species codes (`StAt` = *Stachybotrys atra*, `StCh` = *Stachybotrys chartarum*) paired with non-standard antibody class suffixes (`AbG` for IgG, `AbE` for IgE) and have `evidence_level` = `name` only, leaving the exact property (`[Units/volume]` vs `[Titer]` or `[Presence]` for the IgG assay) uncertain.

#### Group 31

Row 131 (`fe-folaatt`) is clearly truncated from `fE-Folaatti` (10-character limit), representing fasting erythrocyte folate. Both the `fe-` prefix (`Fasting erythrocyte`) and the high `nmol/l` deciles (1045–2545 nmol/l, vs. much lower serum folate levels) confirm `Red Blood Cells` rather than serum/plasma. One minor ambiguity for LOINC retrieval is whether LOINC models a dedicated `--fasting` term for RBC folate or only the plain `Folate [Moles/volume] in Red Blood Cells` term, as red blood cell folate reflects long-term stores rather than acute fasting status.

#### Group 32

In group 32, all rows measure urate across four specimens (24-hour urine, serum/plasma including fasting, synovial fluid, and spot urine). A clear data-entry issue appears in rows 134 (p-uraat) and 137 (s-uraat), where the unit is recorded as mmol/l with low unit_share (1% and 0%) while the observed values (244-503) and reference ranges (155-480) are clearly in umol/l; fortunately both map to [Moles/volume] in LOINC. For row 132 (du-uraat), unit_share is 22% with no unit or values present (85.11% missing), so [Moles/time] was chosen as the standard SI property for 24-hour urine urate excretion, though if the missing unit were concentration rather than daily output it would map to [Moles/volume]. Similarly, row 141 (sy-uraat) lacks a unit and values, so it is mapped quantitatively to [Moles/volume] based on the LongName Sy-Uraatti lacking a qualitative -O suffix.

#### Group 33

In this small group, all three codes had official Finnish `LongName` entries (`S -Metotreksaatti` and `S -Tiosyanaatti`), making analyte identification straightforward. The main ambiguity is whether Finnish `S -` prefixes map to `Serum` or `Serum or Plasma` in LOINC, so `Serum or Plasma` was chosen as the standard LOINC convention for routine drug/toxicology monitoring. For `row_id` 146 (`s-mtx` with `evidence_level` `name` and 82.46% missing values), no unit or numeric distribution was present; although high-dose methotrexate monitoring is clinically molar, brackets were omitted rather than borrowing the unit from sibling `row_id` 145, since LOINC contains both molar and mass concentration terms for methotrexate.

#### Group 34

In this group, all four rows lacked `LongName` and `analyte_meaning`, and three lacked `prefix_meaning`. Row 148 (`ab-artkaas`) has 100% missing values and appears to be an order-level code for an arterial blood gas panel, though without any component breakdown it is slightly ambiguous whether it maps to a gas-only panel or a pH and gas panel. Rows 149 and 150 (`afosmaksa2`) omit the specimen prefix and method, representing the liver-2 isoenzyme fraction of alkaline phosphatase based on the 0–12 U/L reference range; row 150 lacks a unit, but its deciles and reference range match row 149's U/L scale. Row 151 (`xxbaso`) uses a non-standard `xx` prefix, making the specimen ambiguous from the code alone, though the 0–1% adult male and female reference ranges strongly point to blood basophils (`Basophils/100 leukocytes in Blood`). Adding a mapping hint for common local placeholder prefixes like `xx` or `maksa2` isoenzyme qualifiers would reduce guesswork.

#### Group 35

Several codes in this group are concatenated local sub-test labels (`e-rdw,osatutkimus(e-rdw)`, `s-psa-suh,s-psa-v/t`, `u-sakka,leuk`) that fail to match `LongName` or `analyte_meaning`, requiring direct parsing of Finnish terms (`sakka` = urine sediment, `sauvat` = band neutrophils, `v/t` = free/total). Rows 154, 156, 158, and 160 are marked `evidence_level = name` with `value_missing_p = 100` due to missing units and numeric values, yet rows 156 and 160 still carry `reference_ranges` (`[1,6]` and `[0,4]`) that independently confirm the scale (percentage of leukocytes and count per high-power field, respectively). For `b-hlabdt` (row 152), `LongName` clarifies that it is a refined (`tarkennettu`) DNA HLA-B typing test, though exact LOINC method phrasing (e.g., high-resolution vs. general molecular genetics) remains an ambiguity for candidate selection.

#### Group 36

All five rows represent ionized calcium adjusted to pH 7.4 (`caion7.4` / `caio7.4`). Two data issues stood out in this group: first, row 161 (`-caio7.4`) has a leading hyphen with a missing specimen prefix, leaving a slight ambiguity between `Serum or Plasma` and `Blood` (though pH 7.4-adjusted ionized calcium in Finnish lab coding is typically serum or plasma). Second, row 163 (`p-caion7.4`) has `value_missing_p` of 10.2%—meaning roughly 90% of its 49 records actually have numeric values—yet `value_deciles` is empty and `evidence_level` is downgraded to `name`. Populating `value_deciles` whenever numeric results exist would provide direct magnitude evidence when `UNIT` is missing, just as `reference_ranges` (`AF[1.16,1.3]`) did for row 165.

#### Group 37

Two main ambiguities appeared in this group. First, `ca++/7.40` (rows 166-167) has no specimen prefix, leaving it slightly ambiguous between `Blood` (blood gas analyzer) and `Serum or Plasma`, although its reference range (`[1.16,1.3]`) matches `fs-ca++/7.40` rather than the slightly lower `p-ca(7.4)` range (`[1.15,1.3]`). Second, `p-ca(7.4)` (rows 169-170) drops the `++` or `Ion` marker from the code name, so distinguishing it from total calcium depends on recognizing `(7.4)` as pH 7.40 adjustment and seeing the ~1.2 mmol/l range. Note also that rows 167 and 170 are marked `evidence_level = name` yet still provide `reference_ranges`, which confirm `[Moles/volume]` even without a unit column; adding `ca++/7.40` and `ca(7.4)` variants to the `analyte_meaning` lookup table would help future runs.

#### Group 38

Both codes in this group (`p-amyl.` and `p-at3.`) carry a trailing period, which likely prevented exact lookup against the national Kuntaliitto table and left `LongName` and `analyte_meaning` empty; stripping trailing punctuation before matching would resolve `P-Amyl` and `P-AT3` directly. For `p-at3.`, row 173 lacks a unit (`5%` share) but its deciles (`88`–`123`) and reference ranges (`84`–`121`) clearly represent percentage of normal activity (`%`). A minor LOINC ambiguity for `p-at3.` is that antithrombin assays in `%` are typically mapped in LOINC with `[Units/volume]` (arbitrary units) in `Platelet poor plasma` and sometimes specify a method (e.g., chromogenic vs. coagulation assay), none of which is indicated in the local code.

#### Group 39

This group highlights several recurring challenges: first, `bm-tel-qr` (`row_id` 177) has a conflict between its `Bm-` prefix (bone marrow) and its official Finnish `LongName` stating *verestä* (from blood), requiring a combined `Blood or Marrow` system and lacking units to distinguish copies/volume vs. normalized ratio. Second, `b-hg` (`row_id` 175) and `u-hg` (`row_id` 180) lack units and values (`evidence_level` = `name`), so the property bracket must be omitted rather than borrowed from their `nmol/l` sibling rows. Third, `igehevonen` (`row_id` 178) omits a specimen prefix and uses `u/ml` (20% `unit_share`), where allergen-specific IgE assays in Finland are typically serum tests in `kU/l` (numerically equivalent to `U/ml`), and the values (`0.14` to `6.7` with `H[72]`) align well with a standard ~0.35 allergen IgE cutoff. Finally, `b-tvk` (`row_id` 176) represents a full blood count with differential panel rather than a single result.

#### Group 40

This group contains two distinct codes without LongName or analyte_meaning populated, requiring reliance on Finnish laboratory nomenclature conventions. For rows 181 and 182 (s-prlrec), the abbreviation indicates serum prolactin recovery (post-PEG precipitation for macroprolactinemia), supported by the 60-86 value range and AF[60,] reference floor; row 182 lacks a unit, though its deciles align with percentage recovery. Ambiguity exists in LOINC phrasing between monomeric-to-total prolactin ratio/fraction and post-PEG prolactin recovery. For row 183 (ts-pad-ev), ts-pad denotes tissue pathologic-anatomic diagnosis (histopathology), while the local -ev suffix is opaque without a LongName entry, leaving uncertainty between a general surgical pathology study and a more specific microscopic/histology observation term.

#### Group 41

This group contains several local Finnish lab code quirks: (1) `kalium,kokoveren` (row 184) has values in 39-50 mmol/l, reflecting lysed whole blood potassium (including intracellular erythrocyte K+) rather than plasma-equivalent blood gas K+, which LOINC typically collapses or distinguishes subtly from `in Blood` plasma-calibrated measurements; (2) `p-krea+gfr,pt-gfre-md` (rows 187-188) concatenates an orderable bundle (`P-Krea+GFR`) with a specific result component (`Pt-GFRe-MD`), creating ambiguity when values/units are missing in row 188, though the `AF[60,]` reference range supports the eGFR component rather than a panel; (3) `mrsaperin` (row 185) and `s-aspvere` (row 189) rely heavily on Finnish domain abbreviations for anatomical site (`perin` = perineum) and allergen IgE naming conventions (`AspVerE` = *Aspergillus versicolor* IgE), where a fuller Finnish allergen/specimen dictionary would remove guesswork.

#### Group 42

Both rows carry the non-standard local code `u-kreintp` with empty `LongName` and `analyte_meaning`. In row 190, the `mmol/l` unit, deciles (`2.4–13.5`), and reference range (`AF[3,16.86]`) clearly identify spot urine creatinine (likely measured for urine drug-screen specimen integrity/validity, given `intp` and the frequent low flags below 3 mmol/l). Row 191 has `evidence_level` `name` with no unit or values, making `kreintp` ambiguous on its own because `intp` could be misread as an interpretation or panel code rather than a quantitative creatinine assay; documenting local suffix conventions such as `intp` would help disambiguate `name`-only rows.

#### Group 43

All rows in group 43 measure `Urea` across different specimens. Two notable ambiguities arose: (1) `du-urea` (row 192) has no unit or value distribution (`evidence_level` = `name`) and shows an adult female reference range of `[34.24,55.16]`, which looks low for `mmol/d` (typically several hundred mmol/24h) and could reflect `g/24h`, `mmol/l`, or an incomplete unit entry, so `[Moles/time]` was chosen as the standard molar 24-hour urine property for Finnish urea testing; (2) `se-urea` (rows 202–203) has `prefix_meaning` = `Secretion`, which has no direct LOINC System equivalent and was mapped to `Body fluid`. Also, `fP-Urea` and `fS-Urea` (rows 193–196) rely on LOINC supporting the `--fasting` suffix on `Urea [Moles/volume] in Serum or Plasma` (if the LOINC release lacks a dedicated fasting term for urea, the next step will need to decide whether to fall back to the non-fasting concept).

#### Group 44

This group has two main ambiguities. First, `kreapika` and `p-kreapika` are point-of-care rapid creatinine tests (`pika` = pikatesti), where `kreapika` lacks a specimen prefix and could represent whole blood rather than serum/plasma, even though its reference ranges (`AF[,90] AM[,100]` umol/l) match plasma-calibrated creatinine; additionally, the national code table columns (`LongName`, `analyte_meaning`) were empty here even though `P-Krea` and `P-TrAika` are standard Finnish analytes. Second, `p-traika` (trombiiniaika = thrombin time, supported by deciles 19-26 s in row 208) is split across two rows where row 209 has no unit (`evidence_level=name`, `value_missing_p=80.1`), and LOINC typically models thrombin time in `Platelet poor plasma by Coagulation assay` rather than plain `Plasma`, so mapping `p-` to `Plasma` vs `Platelet poor plasma` may require care during candidate selection.

#### Group 45

Two main challenges appeared in this group. First, `l-liuska` lacks a `LongName` and `analyte_meaning`, and its `prefix_meaning` (`Leukocyte`) indicates the denominator cell population rather than the LOINC specimen (`Blood`); recognizing `liuska` as `liuskatumaiset neutrofiilit` (segmented neutrophils) and checking the adult reference ranges (around 40-75%) was essential to map it to `Segmented neutrophils/100 leukocytes in Blood` (note that in row 213 the unit is missing, though the reference range confirms percentage). Second, `p-larvvva` has no `LongName`, no units, and 100% missing numeric values, with an opaque concatenated abbreviation (`la` + `rvv` + `va` for lupus anticoagulant Russell viper venom confirmation / dRVVT confirm) that cannot easily be distinguished between time, ratio, or qualitative presence without an extract unit or `LongName`. Having `LongName` or subtest-to-parent-panel links (e.g. linking `p-larvvva` to `P-LupusAK`) and ensuring `L-` leukocyte differential prefixes clarify `Blood` as the LOINC system would significantly improve accuracy.

#### Group 46

Group 46 illustrates three common ambiguities in this dataset: non-standard spelling, missing units/values, and unit-dependent method differences. `b-leuc` (rows 215-216) uses `c` instead of the standard Finnish `B-Leuk`, and row 216 has no unit or values at all, though the analyte ordinarily uses `[#/volume]`. `reuma` (row 217) lacks a specimen prefix, unit, and numeric values (`value_missing_p` = 100), making it ambiguous between quantitative rheumatoid factor (`IU/ml`), titer (Waaler-Rose), or a qualitative screen, so omitting the property bracket avoids overcommitting. Finally, `u-levyepi` splits cleanly by unit into a volumetric count (`e6/l`, row 218) versus a microscopic field count (`u/field`, row 219), where `u/field` does not distinguish low-power (LPF) from high-power (HPF) fields; including qualitative/text result examples for rows with 100% missing numeric values like `reuma` would help resolve scale.

#### Group 47

In group 47, `cldinho` (row 220) lacked any specimen prefix, reference data, or national table lookup because its `-NhO` qualitative nucleic acid suffix was run together with the `Cldi` (*Clostridioides difficile*) analyte code without hyphens, forcing reliance on microbiological domain knowledge to infer both the organism and a stool specimen. Row 221 (`p-cl:`) had a trailing colon punctuation artifact that prevented matching `P-Cl` to the national code table, though its `mmol/l` unit and deciles (99-111) unambiguously identified plasma chloride. Stripping trailing punctuation like colons and recognizing common suffix endings such as `nho` during preprocessing would improve automated matching to `LongName` and `suffix_meaning`.

#### Group 48

This group contains several local code variants missing from the national LongName table. In row 222 (`e-mchp`) and row 224 (`fs-jc-pept`), stray characters (`p` at the end of `mch` and `j` before `c-pept`) obscure whether there is a specific local modifier (such as point-of-care or post-challenge) or simply a local code artifact, though the reference ranges (`27-33 pg`) and deciles (`0.37-1.8 nmol/l`) strongly support standard MCH and fasting C-peptide. Row 227 (`u-kemseul,prot`) illustrates how urine dipstick subtests can have small integer codes (`1`, `2`) stored as numeric values alongside ~90% missing numeric values, which should be recognized as qualitative/ordinal `[Presence]` by test strip rather than quantitative mass concentration. Providing the distribution of non-numeric text values (e.g., `+`, `++`, `neg`) when `value_missing_p` is high would make distinguishing ordinal dipstick results even clearer.

#### Group 49

Several systematic metadata issues appeared in this group: `prefix_meaning` failed to decode the arterial (`ap-`), capillary (`cp-`), and venous (`vp-`) plasma prefixes, while `suffix_meaning` misclassified the analyte `-na` (Natrium) as `Native preparation`. Extending the prefix parser for vascular-source plasma prefixes (`aP`, `cP`, `vP`) and preventing analyte stems from being parsed as suffixes would avoid misleading hints. A conceptual ambiguity is that Finnish nomenclature specifies arterial/capillary/venous *plasma* (reflecting plasma-equivalent ISE reporting on blood gas analyzers), whereas LOINC generally indexes these under `Arterial blood`, `Capillary blood`, and `Venous blood` (or generic `Serum or Plasma`). Finally, rows 229, 231, and 233 have `evidence_level` = `name` with missing units, though row 229 still provides a molar reference range (`[137,144]`).

#### Group 50

All six rows in this group are local Finnish point-of-care ('pika') codes lacking official LongName and analyte_meaning entries because the 'pika' suffix prevented matching to the national code table (ca-ion, fidd, p-na, p-pct). Main ambiguities in this group are specimen specificity when no prefix is given (ca-ionpika and fiddpika are frequently run on whole blood in POC devices, whereas standard LOINC terms often use Serum or Plasma or Platelet poor plasma) and whether 'pika' implies a specific method such as Rapid immunoassay for D-dimer or procalcitonin. Note also that row 236 (fiddpika) is labeled evidence_level 'name' with no unit or deciles despite value_missing_p being 1.96%. Stripping '-pika'/'pika' during preprocessing would allow automatic analyte_meaning and LongName matching.

#### Group 51

None of the rows in this group had LongName, analyte_meaning, or reference_ranges populated, and 4 of 6 rows had evidence_level 'name' with 100% missing numeric values. For autoantibodies like s-dnan-ab (row 243) and pf-dnan-ab (row 240), lacking units makes the property ambiguous because dsDNA antibodies are commonly reported as [Units/volume] (ELISA), [Titer] (IFA), or [Presence]. In row 244 (s-rnpo2ab), suffix_meaning failed to detect 'Antibodies' because 'ab' was attached directly after '2' without a hyphen, and it is slightly ambiguous whether 'rnpo2' means RNA polymerase II specifically or is a local typo for RNA polymerase III (commonly tested in systemic sclerosis alongside Scl-70). Row 245 (scl-70-ab) omitted its specimen prefix entirely, forcing omission of the system. Including qualitative text value frequencies (e.g., positive/negative or titer strings) for rows with value_missing_p=100 would greatly clarify whether rows like 240, 243, 244, and 245 are quantitative, titered, or qualitative.

#### Group 52

This group illustrates several recurring data issues: truncated prefixes (`-transferriini` missing its `s-`/`p-` prefix, and `transf-sat` lacking a specimen prefix altogether), local non-standard abbreviations (`p-psa-i` for PSA-indeksi / free-to-total PSA ratio, `s-c-ancif` combining cytoplasmic ANCA with immunofluorescence), and empty `LongName`/`analyte_meaning` fields across all 7 rows. Notably, `s-c-ancif` (row 250) has `value_missing_p` at 99.81% and `evidence_level` = `name` even though its `reference_ranges` (`[0,20]`) and `H[7]` flags still point to a titer cutoff (likely reported as text like `<20` that was stripped when extracting numeric values). Similarly, `transf-sat` (row 252) has `value_missing_p` = 9.52% and `AF[15,50]` yet lacks `value_deciles` and is labeled `name`. Preserving censored/string results (like `<20` for titers) and matching common Finnish hyphenated suffixes (`-i` for index, `-sat` for saturation) would help disambiguate these codes.

#### Group 53

All four rows represent whole-blood INR testing (`b-inr` and `b-inr-pt`), but `LongName` and `analyte_meaning` are empty for every row and `suffix_meaning` gives no decode for `-pt`. In Finnish lab naming, `-pt` on `b-inr-pt` is ambiguous between `pikatesti` (point-of-care, which could favour a capillary blood or POC-specific LOINC term) and `prothrombin time`; resolving local `-pt` conventions in the reference dictionary would help disambiguate `INR in Blood by Coagulation assay` from `INR in Capillary blood by Coagulation assay`. Rows 254 and 256 also lack both `UNIT` and `value_deciles`, though the analyte mnemonic `inr` still identifies the quantity, and row 255 shows `A[26]` flags without `L`/`H` on a clearly quantitative numeric distribution (`1` to `1.3`).

#### Group 54

Both rows in this group had empty units (`name+values` evidence level) and non-standard local prefixes or suffixes. For `oma-na+epoc` (row 257), `epoc` identifies a point-of-care whole-blood analyzer and `oma-` indicates a local/ward test, while the deciles (133-144) confirm `mmol/L` (`[Moles/volume]`) in blood; however, without knowing whether samples were arterial, venous, or mixed whole blood, the plain `in Blood` system is the safest target. For `u-ominp-h` (row 258), `ominp` clearly maps to urine specific gravity (`ominaispaino`) with typical density values (1.005-1.026), but the `-h` suffix is ambiguous (possibly hydrometer or a local system qualifier), so omitting an uncertain method and querying `Specific gravity of Urine` avoids missing the right candidate in the next step.

#### Group 55

All 10 rows in group 55 represent the mononuclear cell proportion of leukocytes (`-mononuk`) across five body fluids (`as-`, `li-`, `pd-`, `pf-`, `sy-`), but `LongName` and `analyte_meaning` are empty for every row despite these being standard Finnish body-fluid differential codes. Two data issues stand out: (1) missing units account for 19-62% of records per code, even when `reference_ranges` (`AF[94,100] AM[94,100]` on row 262) show the test is reported as 0-100%; and (2) row 268 (`sy-mononuk`, missing unit) has mixed scales in `value_deciles` (`[0.18, 0.38, 0.75, 4, 11, ...]`), suggesting some source systems report decimal fractions (0-1) without a unit alongside percentages (0-100). Populating `LongName` from the national nomenclature and distinguishing true `0-1` fraction values from `<1%` low values in `sy-mononuk` would clarify whether `/100 leukocytes` or an unscaled `ratio` concept is needed.

#### Group 56

The code `p-probnp(k` is truncated at the 10-character limit from a local parenthetical qualifier such as `(kiireellinen)` (urgent), which prevented it from matching the national code `P-ProBNP` and left `LongName` empty. A key domain gotcha is that Finnish `P-ProBNP` actually measures NT-proBNP (`Natriuretic peptide.B prohormone N-Terminal`), which is supported here by the `ng/l` unit and upper reference limits around 350-460 ng/l in row 269. Row 270 has no unit or numeric values (`evidence_level` = `name`), leaving an ambiguity between mass concentration (`[Mass/volume]`) and substance concentration (`[Moles/volume]`), though mass concentration is the standard reporting form for NT-proBNP. Stripping incomplete trailing parenthetical suffixes during preprocessing would allow codes like this to inherit the official `LongName`.

#### Group 57

Both rows represent qualitative nucleic acid tests (-NhO suffix) with 100% missing numeric values and N/A test outcomes, clearly indicating [Presence] by NAA with probe detection. The main ambiguity is the specimen: row 271 has the explicit leading hyphen (-chtrnho) denoting an unspecified specimen (mapped to Specimen, though in practice it is often urine or genital swabs), while row 272 (campnho) lacks any specimen prefix or LongName match, so Specimen was used rather than assuming Stool. Additionally, suffix_meaning was empty for both rows despite the clear -nho suffix, and LOINC distinguishes DNA vs. rRNA vs. DNA+rRNA assays as well as genus-level vs. specific Campylobacter species (e.g. C. jejuni/coli), which cannot be disambiguated from the code alone.

#### Group 58

Both `infbnho` and `pin3nho` are missing their specimen prefix in `TEST_NAME` (matching the leading hyphen in `analyte_meaning`, e.g. `-InfBNhO` and `-Pin3NhO`), and neither `prefix_meaning` nor `suffix_meaning` was populated even though both clearly end in `nho` (nucleic acid, qualitative). Without a specimen prefix, the search query falls back to `Specimen` alongside `by NAA with probe detection`, though in practice these respiratory viral panels are often taken from nasopharyngeal or respiratory tract specimens; mapping to the exact specimen-specific vs. `Specimen` LOINC term will depend on whether the source system kept specimen information elsewhere.

#### Group 59

In group 59, all codes are nucleic acid amplification (`nh`/`nho`) assays. Three main ambiguities arose: (1) Rows 277 (`-ebvnh`) and 281 (`p-cmvnh`) are explicitly quantitative in `LongName` (`(kvant)`), and row 281 even carries a numeric upper reference limit (`20.08`/`20.02`), yet both have ~100% missing numeric values and no unit; because quantitative viral loads exist in LOINC as both `[Units/volume]` (IU/mL) and `[#/volume]` (copies/mL), the property brackets were omitted while retaining `(viral load)` to avoid borrowing units from sibling rows. (2) Row 278 (`f-baktnho`) reads in `analyte_meaning` as a generic qualitative bacterial nucleic acid test (`Bacteria DNA [Presence] in Stool by NAA with probe detection`), though in Finnish practice `F-BaktNhO` is frequently ordered as an enteric bacterial pathogen multiplex panel; surfacing panel membership or child result codes in the table would help disambiguate single-target vs. multiplex PCR orders. (3) The leading hyphen codes (`-bokanho`, `-ebvnh`) leave the specimen unspecified (`in Specimen`), and `prefix_meaning` is left blank for `-`, which could be explicitly decoded as unspecified specimen.

#### Group 60

In this group (`b-lymf-m` and `l-lymf-m`), the automated `suffix_meaning` column decoded `-m` as `Supine (lying down)` (`-M` = *makuulla*, used for posture-dependent hormones like renin/aldosterone), whereas in Finnish hematology differential codes `-m` stands for *mikroskooppinen* (microscopic/manual count). Making the suffix decoder context-aware by analyte family (hematology vs. endocrinology) would prevent this misleading hint. Additionally, `prefix_meaning` maps `l-` to `Leukocyte`, which in Finnish differential naming (`L-Lymf-m`) actually indicates the denominator (`per 100 leukocytes` in Blood) rather than a separated leukocyte specimen, while `b-lymf-m` (row 283) uses the `B-` prefix for the same `%` differential measurement. For row 284 (`b-lymf-m` with `evidence_level = name`), omitting the unit leaves ambiguity between an absolute manual count and a percentage, so the property brackets were left off.

#### Group 61

Row 287 (`lymfosyytit-osuus(diffi)`) uses a descriptive Finnish local label without a specimen prefix or national `LongName` match, so the `Blood` system has to be inferred from `diffi` (leukocyte differential) together with the `%` unit, deciles (22.4-49.2), and `AF[20,45]` reference range. Two minor ambiguities: `(diffi)` does not specify automated vs. manual differential count (so omitting a method and targeting the plain `Lymphocytes/100 leukocytes in Blood` term is safest), and `test_outcome` reports `A[42]` rather than `L`/`H` despite the numeric values and reference range.

#### Group 62

In this group, row 288 (`b-lymfosyytit`, `%`) shows a mixed scale in `value_deciles`: the lower deciles (0.276 to 0.433) are recorded as decimal fractions while the upper deciles (11.1 to 40) and reference range (`AF[20,45]`) are percentages, indicating inconsistent unit-to-value scaling across source systems. Row 291 (`fb-leukosyytit/ima`) has an unclear `/ima` suffix and a spurious second `prefix_meaning` (`Foreign body / implant`) generated by automated parsing, though the unit (`e9/l`) and reference range (`AF[3.4,8.2]`) confirm a standard fasting blood leukocyte count. Rows 290 and 293 have `evidence_level` `name` with 100% missing values, yet both still carry `reference_ranges` that independently distinguish between absolute count (`[1.39,4.41]`) and percentage (`[20.59,46.8]`); incorporating `reference_ranges` into the `evidence_level` classification would better reflect available evidence. Finally, `L-` prefixed codes (`l-lymfosyytit`) denote leukocyte differential percentages rather than a specimen of isolated leukocytes, so mapping them to `Lymphocytes/100 leukocytes in Blood` avoids misinterpreting `prefix_meaning` (`Leukocyte`) as the LOINC System.

#### Group 63

This group contains several local Finnish synonyms for white blood cell differential counts where automated prefix/suffix extraction mostly failed because the specimen was omitted or embedded in parentheses (`basofiilisetleukosyytit(b-baso)`). Row 300 (`basofiilit,absoluuttiset`) omits the blood prefix entirely, requiring inference from the `e9/l` unit and typical adult blood basophil deciles (`0.02`-`0.08`). The clearest data conflict is row 301 (`l-lylymfosyytit,absoluuttiset/tvk`): the text contains a typo (`lylymfosyytit`) and misleadingly says `absoluuttiset`, yet the `l-` prefix (`L-Ly`), `%` unit, deciles (`21`-`43`), and reference range (`20`-`45`) unambiguously indicate percentage of leukocytes rather than an absolute concentration. Parsing Finnish code tokens inside parentheses and flagging contradictory keywords like `absoluuttiset` paired with `%` would reduce ambiguity in similar groups.

#### Group 64

In this group, all `l-` codes had empty `LongName` and `analyte_meaning` fields because they use spelled-out local Finnish descriptions (`l-leukosyytit,basofiiliset,mikroskopointi`, `l-monosyytit,automaatio`) rather than standard short codes like `L-Baso` or `L-Mono`. For rows 303 and 307 with missing `UNIT` and `value_deciles`, the Finnish `L-` prefix (leukocyte fraction, as opposed to `B-` for absolute count) and the `AM[4,12]` reference range on row 307 still identify them as percentages of leukocytes. A subtle ambiguity appears in `u-leukosyytit,virtsatieinfektionseulonta`: row 308 is clearly quantitative in `e6/l` (likely flow cytometry/automated particle screening for UTI), whereas row 309 has 100% missing numeric values and a screening code name (`virtsatieinfektionseulonta`), leading to `[Presence]` under the screening-test rule even though `u-leukosyytit` without `-O` may just be unparsed or text-commented quantitative counts in the source system.

#### Group 65

In this group, rows 312 and 315 are labeled `evidence_level = name` despite having populated `reference_ranges` (`AF[82,98]` and `AF[41,81]`), which strongly corroborate the missing units (`fl` and `%` respectively); including reference range presence in `evidence_level` or making sure downstream steps weight reference ranges would help. Row 316 (`u-erytdys`, `U -Erytrosyytit, dysmorfiset`) has 100% missing numeric values and only `N`/`A` flags without an `-O` suffix, leaving it ambiguous between `[Presence]` and a percentage (`/100 erythrocytes`) in urine microscopy—omitting the property brackets avoids guessing the wrong scale. Also, `b-neutrofiilit,b-diffiosatutkimus` (row 310) and `l-neutrofiilit,liuskatumaiset` (rows 314–315) demonstrate local concatenated naming conventions where the `L-` prefix indicates a leukocyte fraction reported in Blood rather than an isolated leukocyte specimen.

#### Group 66

In this group, row 317 (`-ca12-5`) has a truncated code missing its specimen prefix (`S-` or `P-`), requiring Serum or Plasma to be inferred from standard clinical practice for CA 125 alongside the `u/ml` unit. Row 318 (`ly-hla` / `Ly-Kudosantigeeni`) is ambiguous because it lacks values, units, and specificity about which HLA loci (e.g. Class I vs Class II or specific alleles) are typed, and LOINC often uses `Blood` or `Specimen` rather than `Lymphocytes` for HLA typing. Rows 320 and 322 (`p-ca19-9` and `s-ca19-9` without units) have high `value_missing_p` (94-96%) likely due to unrecorded units or text-formatted results, but the remaining numeric deciles and reference ranges (~0-30) confirm they are the same `[Units/volume]` (`U/ml`) assays as rows 319 and 321.

#### Group 67

Both `-pin2ag` and `-pin3ag` are microbiology codes with an empty specimen prefix (leading `-`), `100%` missing numeric values, and no unit. In the Finnish national nomenclature, respiratory virus antigen tests like `-Pin2Ag` and `-Pin3Ag` are qualitative detection assays (supported by the `A[6]` abnormal flags without `L`/`H` on row 324), even though they do not carry an explicit `-O` suffix. Because the specimen is unspecified (`-`), mapping to `Specimen` rather than guessing `Nasopharynx` or `Respiratory specimen` avoids over-specifying, and omitting the method (such as `Immunofluorescence` or `Immunoassay`) keeps the search open to whichever method is actually used in the source labs.

#### Group 68

Group 68 consists mostly of carcinoembryonic antigen (`p-cea`, `s-cea`, `pf-cea`) split between `ug/l` rows and unitless rows with 97-100% missing numeric values, alongside one outlier (`s-aspeag`). Even though rows 326 and 331 are labeled `evidence_level=name`, they still carry numeric `reference_ranges` (`[0,4.73]` to `[0,5]`) that confirm `ug/l`; including reference range availability in `evidence_level` would better represent the evidence present. For `s-aspeag` (row 329), the absence of units, values, reference ranges, or an `-O` suffix leaves ambiguity between a qualitative `[Presence]` assay and a quantitative galactomannan index/unit assay, so leaving the property bracket off is safest for retrieval.

#### Group 69

All rows in this group share the Finnish analyte name kalsium,ionisoitunut (ionized calcium), which lacks an official LongName or analyte_meaning match in the reference columns, likely because the local strings spell out the full Finnish words rather than using the standard abbreviation (Ca-Ion). Two main ambiguities arose: first, row 338 uses the pt- (Patient) prefix, which in Finnish local codes typically reflects bedside/point-of-care testing or an unspecified whole-blood/serum specimen rather than a true patient-level physiological trait, so it was mapped to Blood as the closest standard LOINC specimen. Second, rows 334-336 carry fasting prefixes (fp-, fs-), and LOINC may not maintain separate --fasting concepts for ionized calcium if fasting does not clinically alter the term, so the candidate selection step should check whether plain Serum or Plasma concepts are the only available targets. Additionally, ionized calcium in clinical practice is sometimes pH-adjusted (e.g., to pH 7.4), which could explain the slightly lower deciles in row 337 (p-kalsium,ionisoitunut) compared to row 339 (s-kalsium,ionisoitunut), though the test names themselves do not specify pH correction.

#### Group 70

Row 341 (`s-mg-ion`) is straightforward: `mmol/l`, values around 0.50-0.71, and reference range 0.57-0.70 clearly confirm ionized magnesium substance concentration in serum/plasma. The only minor ambiguity is whether the target LOINC term uses `Serum or Plasma` or `Serum`, as both patterns occur for ionized electrolytes in LOINC depending on the analyzer/method convention, though `Serum or Plasma` is the standard default for `s-` chemistry codes.

#### Group 71

All rows in this group lack `LongName` and `analyte_meaning` entries because they use long descriptive Finnish strings rather than short national mnemonic codes. Two rows lack a usable specimen prefix (`-kalsium,ionisoitunut,korjattuph7,40` appears truncated before the hyphen and `kalsium,ionisoitunut,ph7.4-korjattu` omits the prefix altogether), leaving ambiguity between serum/plasma and whole/capillary blood; defaulting to `Serum or Plasma` relies on the downstream selection step to verify against candidate concepts. Rows 344 and 348 are low-share (`7%` and `1%`), unitless subsets with 100% missing values, likely reflecting incomplete source-system extracts rather than distinct tests. Finally, distinguishing `aktuaalisessaph:ssa` (actual pH, row 346) from `ph7.4-korjattu` / `korjattuph7,40` (adjusted to pH 7.4) is essential since units and reference ranges overlap closely.

#### Group 72

This group illustrates two common Finnish local naming patterns: (1) oral glucose tolerance test (OGTT) time points embedded in free-text parentheses or suffixes (`fp-glukoosi(gluk.ras2h)` and `p-glukoosi,60min-näyterasituksessa`), where `fp-` (fasting plasma) reflects the patient's baseline preparation rather than a 0-min fasting sample, confirmed by the `[4, 7.8]` mmol/l reference range on row 349; and (2) blood-gas analyzer analytes specifying exact blood types (`valtimoveri` arterial blood, `kapillaariveri` capillary blood) alongside a parenthetical device note `(verikaasulaite)`. Automated prefix parsing missed the full context on `fp-glukoosi(gluk.ras2h)` and could not parse the Finnish specimen words in the blood-gas strings. Row 352 lacks unit and values (`evidence_level=name`), requiring reliance on standard SI units (`[Moles/volume]`) for lactate without copying from row 351.

#### Group 73

In this group, two rows (356 and 358) are labeled `evidence_level = name` with empty `UNIT` and missing values (`value_missing_p` 100% and 97.46%), yet both still contain clear `reference_ranges` (`[13.87,61.96]` for `fp-pth` indicating `ng/l` and `[0,1.3]`/`[0,1.83]` for `p-pthrp` indicating `pmol/l`). Distinguishing `evidence_level` to account for populated `reference_ranges` would make unit inference more transparent. Ambiguities in this group include whether Finnish `fP-PTH` maps to plain `Parathyrin` or `Parathyrin.intact` (and whether LOINC models a `--fasting` variant for PTH), as well as whether `p-pthrp` maps to `in Serum or Plasma` or specifically `in Plasma` given EDTA plasma collection requirements; additionally, row 358's `value_missing_p` is 97.46% rather than 100%, likely due to censored `<` strings or non-numeric entries in the source data.

#### Group 74

Row 359 (`-tbvr`) is a prefixless Finnish national code (`-Mycobacterium tuberculosis, värjäys`) with `evidence_level` = `name`, 100% missing numeric values, and `N[43]` outcomes, clearly indicating a qualitative staining test on an unspecified specimen (`in Specimen`). The main ambiguity is biological/naming granularity: the Finnish national `LongName` names *Mycobacterium tuberculosis* specifically, whereas microscopy/staining (`värjäys`, i.e., acid-fast / Ziehl-Neelsen / auramine stain) only detects acid-fast bacilli (`Mycobacterium sp`) rather than speciating *M. tuberculosis*, and LOINC typically codes this at the genus or microscopic observation level (`by Acid fast stain`). Additionally, because the specimen is omitted in `-tbvr` (unlike e.g. `U-TbVr` or `Ysk-TbVr`), mapping relies on LOINC's generic `Specimen` system.

#### Group 75

Group 75 covers rheumatoid factor (`rf`) across fasting and non-fasting serum/plasma, pleural fluid (`pf-rf`), synovial fluid (`sy-rf`), and unprefixed `rf`. A notable data issue is unit heterogeneity and entry noise: `s-rf` includes `iu/l` (row 373, 0% share, n=9) alongside `iu/ml`, `kiu/l`, and `u/ml`, and `u/ml` appears in `p-rf` and `s-rf` with identical reference ranges (~0-14 or 0-15) to `iu/ml`, indicating laboratories often omit the `I` in `IU/ml` or mix `IU/mL` and `kIU/L` (which are numerically equivalent). Additionally, fasting variants (`fp-rf`, `fs-rf`) share the same reference ranges as non-fasting `p-rf` and `s-rf`, and LOINC typically uses `Serum or Plasma` without separate `--fasting` terms for rheumatoid factor, so downstream candidate selection should allow falling back to the non-fasting `Serum or Plasma` LOINC term if `--fasting` yields no exact match. For unprefixed `rf` (rows 371-372), no specimen is encoded in the name, so omitting the system lets search retrieve all specimen candidates, though it likely represents routine serum/plasma testing. Finally, many rows with `evidence_level` `name` (e.g., rows 368 and 377) still carry reference ranges `[0,14]` and high counts of `N` outcomes, which strongly confirms quantitative testing even when `value_missing_p` is 100%.

#### Group 76

This group had a few notable ambiguities and data quirks:

1. **Missing specimen prefixes (`-cv19ag5`, `cd4/cd8`)**: `-cv19ag5` lacks a specimen prefix even though it is a rapid antigen test (`SARS-CoV-2 Antigen Rapid Test, Roche (SD BIOSENSOR)`), which in practice is typically nasopharyngeal or nasal, leaving ambiguity between `Nasopharynx`, `Upper respiratory specimen`, and `Respiratory system specimen`. Similarly, `cd4/cd8` lacks a `B-` prefix, requiring reliance on clinical convention (`Blood` for routine T-cell subset immunophenotyping) rather than an explicit code prefix.
2. **Unit data-entry error in `p-bnp` (row 385)**: `ng/ml` (`0%` unit share, `n=14`) has reference ranges of `[,100]`, which numerically match `ng/L` (the standard `ng/l` range in row 384 is `~75`) rather than `ng/mL` (which would be `0.1`). Even though `ng/ml` is a data-entry error, both units map to `[Mass/volume]`.
3. **Multiple equivalent unit strings (`p-antifxa`)**: `iu/ml` (row 381) and `u/ml` (row 382) show nearly identical value deciles (`0.13-0.69` vs `0.14-0.90`), indicating local variation in unit string formatting rather than distinct assays. In addition, the Finnish code `P-antiFXa` covers both unfractionated and low-molecular-weight heparin anti-Xa activity, whereas LOINC separates `Heparin`, `Heparin.low molecular weight`, and `Coagulation factor Xa inhibitor` (and typically specifies `Platelet poor plasma` and `Chromogenic method`).
4. **Distinguishing BNP vs NT-proBNP (`p-bnp`)**: The LongName notation `(32-)` in `P -Natriureettinen peptidi, B-tyypin (32-)` plus the reference range upper limit of `~75 ng/l` are critical to confirm active 32-aa BNP (`Natriuretic peptide B`) rather than `Natriuretic peptide.B prohormone N-Terminal`.

#### Group 77

In this group, row 387 (`pölyerittely,ige:vat(s-)`) illustrates an ambiguity where the Finnish word `erittely` usually indicates a multi-allergen breakdown panel, yet the single numeric distribution in `u/ml` with an `AF[,0.35]` cutoff points to a single allergen-mix IgE assay. Rows 388 and 389 (`s-ch100al`) cover alternative pathway complement activity; row 388 clearly reports relative activity in `%`, while row 389 has no unit and 84.62% missing values, leaving the property ambiguous between `%` and `U/mL` when evaluated independently. Row 391 (`sy-polymorfologisetleukosyytit,nivelnesteestä`) contains a non-standard/misspelled Finnish term (`polymorfologiset` for `polymorfonukleaariset`), and rows 390–391 lack `LongName` and numeric value deciles, though `%` and the synovial fluid prefix still constrain the differential cell count well. Including the national 4-digit Kuntaliitto lab codes when available would help disambiguate whether `pölyerittely` corresponds to a specific allergen mix code.

#### Group 78

This 2-row group illustrates verbose, locally concatenated Finnish test names without standard Kuntaliitto short codes (`fp-triglyseriditplasmasta` redundantly states `fp-` and `plasmasta`, and `kolesteroli,highdensitylipoproteiinit,plasmasta` spells out the full test description separated by commas). Row 392 has clear unit and decile evidence (`mmol/l`, median ~1.0 mmol/l) confirming `[Moles/volume]` plus the fasting qualifier from the `fp-` prefix. Row 393 has `evidence_level` `name` only (100% missing values, `unit_share` 1% with no unit), so the property (`[Moles/volume]` vs `[Mass/volume]`) cannot be verified from the row itself and must be disambiguated during candidate selection.

#### Group 79

This group highlights several typical Finnish local-code quirks. First, row 395 (`perusterveyspakettikol`) embeds a package name (`perusterveyspaketti`, basic health package) directly before the actual analyte abbreviation (`kol`, cholesterol), which could easily mislead a literal reader into treating it as a panel even though the `mmol/l` values (4.4-7.2) clearly belong to total cholesterol. Second, row 394 (`paastoseeruminkalsium-ioni.aktuaali`) specifies both fasting (`paasto`) and actual/unadjusted ionized calcium (`.aktuaali`), where LOINC typically omits the fasting qualifier for ionized calcium, so the search step will need to decide whether to drop `--fasting`. Third, row 396 (`ph,seerumista,osatutk`) is an osatutkimus (subtest, likely from a blood gas or ionized-calcium pH measurement) with no unit recorded, though the deciles (7.37-7.47) and reference range (7.35-7.45) unambiguously confirm pH. Finally, rows 397 and 398 both specify `laskettu` (calculated) free testosterone with `pmol/l` units, cleanly matching `by calculation`.

#### Group 80

In this group, local codes concatenate Finnish descriptions with national codes in parentheses without spaces (`fibriinind-dimeerit,pikatesti(3939b-fidd-o)` and `fibriinind-dimeerit,plasmasta(p-fidd)`), which prevented `LongName`, `prefix_meaning`, and `suffix_meaning` from being populated automatically. Row 399 carries the `-O` qualitative suffix and `pikatesti` (rapid test) label, yet `value_missing_p` is 0 with `mg/l` units and `[0,0.5]` reference ranges, showing it is reported quantitatively. Two ambiguities remain for the candidate-selection step: whether the `mg/l` assays report FEU or DDU (a `[0,0.5]` or `[0.1,0.5]` mg/l cutoff usually indicates FEU, though laboratories vary), and whether `P-FiDD` maps to `Plasma` or `Platelet poor plasma` in LOINC.

#### Group 81

In this group, `fp-renin-m` combines two modifiers (`fP` fasting plasma and `-M` supine posture), whereas LOINC typically captures only `--supine` in the challenge slot for renin tests; additionally, without a unit in row 403, renin is ambiguous between direct renin concentration (`[Units/volume]`) and plasma renin activity (`[Enzymatic activity/volume]` or mass per time), so omitting the property brackets avoids aiming the query at the wrong scale. Row 404 (`kreatiniini(4600p-krea)`) illustrates a local naming pattern that embeds the 4-digit Kuntaliitto code and national abbreviation inside a descriptive Finnish string, which prevented `LongName` and `prefix_meaning` from matching automatically even though the code is unambiguous. For rows 405 and 406, the Finnish analyte text explicitly specifies `massa`, which resolves the property to `[Mass/volume]` even when the unit is absent.

#### Group 82

Most rows in this group are point-of-care (`-vt`, vieritutkimus) hemoglobin and creatinine tests where the Finnish specimen prefix (`ab-`, `b-`, `vb-`, `p-`) clearly distinguishes arterial, venous, general blood, and plasma/serum. Two main ambiguities arose: (1) Whether LOINC differentiates point-of-care tests by method (e.g., `by Oximetry` or `by Test strip`) or omits method—since `-vt` indicates setting rather than a specific analytical method, omitting the method avoids over-specifying, though blood gas analyzers vs. photometric POC devices could matter in downstream selection. (2) Row 410 (`b-hlakeli`, celiac HLA DNA association) has no numeric values and combines HLA-DQ2/DQ8 risk genotyping into a single interpretive result (`N`/`A`), making it uncertain whether the target LOINC term uses `HLA-DQ2 and HLA-DQ8`, `HLA-DQA1 and HLA-DQB1`, or a Celiac disease panel; having sample text values for qualitative DNA tests would disambiguate single-interpretation terms from multi-allele panels.

#### Group 83

This group highlights several typical ambiguities in Finnish Kanta lab data: (1) Row 415 (`c-reaktiivinenproteiini,vieritutkimus`) indicates a point-of-care test without specifying the specimen, which in practice is often capillary or whole blood rather than serum/plasma, so the candidate selection step should consider both `in Blood` and `in Serum or Plasma` terms; (2) Row 416 (`fs-c-reaktiivinenproteiini`) specifies fasting serum for an analyte where fasting is clinically irrelevant, so LOINC likely lacks a `--fasting` CRP term and will require falling back to standard CRP; (3) Row 418 (`p-c-reaktiivinenproteiini`, 99.82% missing values, heavy `A` flags) shows how legacy extracts can drop numeric values and use generic abnormal flags while still representing a standard quantitative `mg/l` test (confirmed by the `[,4.08]` reference range); (4) Row 420 has low deciles down to `0.4` mg/l unlike the censored rows 415 and 417 (floors at 5 and 3), which reflects a lower detection limit on a modern analyzer rather than a dedicated high-sensitivity cardiac CRP (`hs-CRP`), given the standard `0-5` mg/l reference range and plain test name; and (5) Row 419 (`pt-fvspio`, flow-volume spirometry without interpretation) is an unrelated physiological study grouped here with no numeric values, likely because its individual spirometry parameters are reported elsewhere or as text.

#### Group 84

In this group, `p-bil-kj` and `s-bil-kj` (`Bilirubiinikonjugaatit`) highlight a potential LOINC vocabulary ambiguity between `Bilirubin.conjugated` and `Bilirubin.direct`, as Finnish nomenclature uses conjugated bilirubin where some laboratory assays report direct bilirubin; candidate selection should consider both terms in `[Moles/volume]`. Similarly, `s-tymidk` (`Thymidiinikinaasi`) has `u/l` units pointing to `[Enzymatic activity/volume]`, though some LOINC thymidine kinase entries use `[Units/volume]` or `Serum or Plasma` instead of `Serum`. Note also that rows 423, 425, and 427 have `evidence_level` = `name` (`value_missing_p` = 100% or 78% with missing `UNIT`), yet still carry `reference_ranges` (`[0,5]` and `[,8]`) matching the `umol/l` and `u/l` scales, so surfacing reference ranges alongside `evidence_level` helps confirm the ordinary property when unit and values are absent.

#### Group 85

This group highlights several typical ambiguities between Finnish local codes and LOINC naming conventions: 1) `b-hb-ief` (row 428) has 100% missing numeric values and likely represents an interpretive report or pattern identification (`[Interpretation]` vs `[Type]` vs a fractionation panel), which cannot be resolved without seeing the actual text results. 2) `hemoglobiini,pikatesti,veri` (rows 429-430) specifies a point-of-care test (`pikatesti`) in blood (`veri`), whereas LOINC typically does not distinguish point-of-care as a separate method for plain hemoglobin, and row 430 has missing units despite deciles clearly matching g/l. 3) `tromboplastiiniaika,inr-tulostus` (rows 435-436) omits any specimen prefix (unlike `p-aptt`), leaving ambiguity between plasma (`P-INR`) and capillary/whole blood POC testing, and LOINC coagulation terms often use `Platelet poor plasma` rather than plain `Plasma`. 4) Rows 432, 434, and 436 have `evidence_level` = `name` with 93-100% missing numeric values, yet still carry `reference_ranges` that strongly confirm the underlying unit (`s`, `ug/l`, and `inr`).

#### Group 86

Both rows represent local descriptive spellings of serum nuclear ribonucleoprotein (RNP / U1-RNP) antibodies, with row 438 showing a minor pluralization and trailing truncation ('vasta-ainee' for 'vasta-aineet'). Both rows have `evidence_level` = `name` with 100% missing numeric values (`value_missing_p` = 100), so the exact unit cannot be verified directly from data; however, row 437 carries an adult female upper reference limit `AF[,5]`, which is typical of quantitative `U/ml` or `kU/L` ENA/RNP antibody assays (`<5`) rather than titers or purely qualitative reports, supporting `[Units/volume]`. A key ambiguity in LOINC mapping for Finnish `S-RNPAb` / nuclear RNP tests is whether the underlying laboratory assay measures total RNP antibodies (`Ribonucleoprotein extractable nuclear Ab`) or specifically IgG (`Ribonucleoprotein extractable nuclear IgG Ab`) or U1-RNP (`U1 small nuclear ribonucleoprotein 70kD Ab`), which cannot be resolved from the generic Finnish wording `vasta-aineet` alone.

#### Group 87

In this group, `p-prostataspesifinenantigeeni,suhde` lacks a `LongName` and row 440 has `value_missing_p` of 100 with `evidence_level` `name`, though its `reference_ranges` (`AM[26,100]`) confirms the same percentage scale as row 439. For `p-ps-agv`, `%` of normal activity/antigen maps to LOINC's `[Units/volume]` (ACnc), and LOINC frequently uses `in Platelet poor plasma` for coagulation factors even when Finnish codes only specify `P -` (`Plasma`). Finally, `plasmaproteiinia,raskauteenliittyvä` (row 443) has no specimen prefix because 'plasma' is part of the analyte name (PAPP-A) rather than the specimen, and `mu/l` represents milli-international units per liter (`[Units/volume]`).

#### Group 88

All four rows represent urine osmolality: `u-osmole` is a non-standard spelling of `U-Osmol`, and `u-osmoie` is an OCR/typographical variant (`i` for `l`) confirmed by identical `mosm/kgh2o` units, deciles (~300-900), and reference ranges (~150-900). Notice that `LongName` and `analyte_meaning` were empty because the Finnish national code is `U-Osmol` rather than `U-Osmole`, so fuzzy matching against national `TEST_NAME` mnemonics could help populate `analyte_meaning` for such variants. Row 448 is marked `evidence_level = name`, yet still carries `reference_ranges` (`AF[187.18,900] AM[168.57,900]`), which strongly confirm the quantity even when numeric results and units are missing.

#### Group 89

This single-row group (`f-yersvi`) is unambiguous in analyte and specimen from `LongName` (`F -Yersinia, viljely`) and `prefix_meaning` (`Feces`). Note that `suffix_meaning` was empty because the culture suffix `vi` is attached without a hyphen (`yersvi` instead of `yers-vi`), so `LongName` was essential to confirm culture as the method. The main ambiguity for candidate selection is whether labs report this as genus-level `[Presence]` (`Yersinia sp [Presence] in Stool by Organism specific culture`) or as species identification (`identified`), though `test_outcome` (`N[464];A[110]`) with 100% missing numeric values strongly supports `[Presence]`.

#### Group 90

In this group, two systematic naming quirks stand out: first, Finnish leukocyte differential codes use the prefix L- (Leukocyte, rows 454-455) and sometimes omit the specimen prefix entirely (eosin, rows 452-453), whereas LOINC places the denominator in the component (Eosinophils/100 leukocytes) and uses Blood as the system. Second, row 458 (s-hepsid) shows a 1% unit_share entry with mmol/l instead of nmol/l, likely a data-entry typo, though both map to [Moles/volume]. Additionally, rows 453 and 460 have low or moderate value_missing_p (9.7% and 73.26%) and populated reference_ranges, yet are labeled evidence_level name with empty value_deciles.

#### Group 91

In this group, s-bupre is split across equivalent mass units (ng/ml in row 461 and ug/l in row 462) and a unitless row (463) with high missingness (84.96%); having deciles or text-result samples for row 463 would clarify whether it is a quantitative concentration missing its unit or a qualitative/text report. For u-buprect (row 465, 'varmistus'), LOINC uses 'by Confirmatory method', but without units or numeric values it is ambiguous whether the local test reports a single qualitative result ([Presence]), a quantitative concentration ([Mass/volume]), or a confirmatory panel that also measures norbuprenorphine.

#### Group 92

This group is clean and unambiguous: all three rows represent CSF beta-amyloid 42 measured in ng/l (or with matching ~300-1100 value magnitudes and ~600 lower reference limits in row 467 despite the missing unit). The main potential pitfall for downstream selection is whether LOINC includes a method qualifier (such as Immunoassay) for specific local platforms, though none is indicated in the Finnish code or long name here.

#### Group 93

The main ambiguity in this group was the parenthetical suffix `(ko)` in row 473 (`s-b12-vitamiini(ko)`), which could be misread as something else if not compared with the reference ranges (~146-667 pmol/l) that clearly confirm total vitamin B12 (`kokonais`) rather than active B12/holotranscobalamin (which runs around 20-150 pmol/l). Similarly, rows 469-470 (`b12-vitamiini`) omit the specimen prefix, requiring reliance on the chemistry context (and units/ranges in row 469) to infer `Serum or Plasma`. For the `name`-only rows (470 and 472), omitting the property brackets avoids guessing between `[Moles/volume]` (standard in Finland) and `[Mass/volume]` (common in LOINC), though `LongName` or `analyte_meaning` entries from the national table—currently blank for all five rows—and an expansion dictionary for parenthetical modifiers like `(ko)` would make this disambiguation much cleaner.

#### Group 94

Two main ambiguities appeared in Group 94. First, `b12-vitamiini,transkobalamiiniii:eens` (rows 474-475) is a truncated Finnish local string meaning vitamin B12 bound to transcobalamin II (holotranscobalamin), with no specimen prefix or `LongName`, requiring inference of the standard `Serum or Plasma` specimen and `[Moles/volume]` property for row 475 (which has no unit or values). Second, `mg/mmol` for albumin/creatinine ratio (`nu-albkre`, `u-albkre`) is represented in LOINC as `[Ratio]` rather than `[Mass Ratio]`, and `nU` (night/morning urine) does not always have a dedicated LOINC system distinct from spot `Urine`, so the downstream selection step will need to verify whether an overnight/first-morning urine LOINC term exists or whether spot `Urine` is the target. Additionally, rows 477 and 479 lack units (`evidence_level` `name+values` and `name`, respectively), though their reference ranges (~0-3) align with `mg/mmol`.

#### Group 95

All three rows in this group represent immunoglobulin heavy chain (IGH) gene rearrangement DNA tests differing only by specimen prefix (blood, bone marrow, and tissue) and all lack numeric values and units (evidence_level is name only). Two ambiguities arise for LOINC mapping: first, whether the real LOINC concepts split by individual specimen (Blood, Bone marrow, Tissue) or use a combined system such as Blood or Tissue, and second, whether these clinical clonality assays are coded as qualitative [Presence] or [Interpretation] (or even a panel if both clonality and sequence analysis are reported). Having the text result categories (e.g., clonal vs polyclonal vs negative) or knowledge of whether Southern blot vs PCR is implied by -D in local laboratories would help narrow the scale and method axes.

#### Group 96

This group is clean and consistent, covering Immunoglobulin M across CSF (`li-igm`) and plasma/serum (`p-igm`, `s-igm`, plus unprefixed `igm`). Two minor ambiguities exist: (1) row 483 (`igm`) lacks a specimen prefix, so `Serum or Plasma` is inferred from the `g/l` unit and clinical convention rather than stated in the code; (2) `p-igm` and `s-igm` distinguish plasma and serum locally, which LOINC collapses into `Serum or Plasma` unless separate specimen-specific terms are strictly needed. Also note row 486 has `evidence_level` marked `name` despite carrying reference ranges (`[0.47,2.84]`) that confirm the `g/l` mass concentration scale.

#### Group 97

This group is clean and consistent: all six rows measure Beta-2-Microglobulin (`b2miglo`) across three specimens (`Li` = Cerebral spinal fluid, `S` = Serum, `U` = Urine). For `s-b2miglo` row 491, the unit is missing, but the deciles (`[1.5..6]`) and reference ranges (`AF[0.76,2.24]`) confirm `[Mass/volume]` in mg/l rather than a molar concentration. Row 493 (`u-b2miglo` in `ug/l`, 3% share, `n=6`) has `value_missing_p=0` yet empty `value_deciles` (likely because `n` is too small to compute deciles), though `ug/l` still maps unambiguously to `[Mass/volume]`. Row 494 (`u-b2miglo` with no unit or values) could theoretically represent a mass/creatinine ratio if mislabelled, since urine beta-2-microglobulin is sometimes normalized to creatinine, so the next step should check whether any urine creatinine-normalized LOINC candidates arise, though plain spot urine `u-b2miglo` ordinarily uses `[Mass/volume]`.

#### Group 98

In this group, row 495 (`b-hba1c`, `%`) has `value_deciles` (`5.3` to `8.5`) clearly matching DCCT percentage values, whereas its `reference_ranges` (`AF[10.06,19.64]`, `AM[6.82,12.35]`) appear anomalous and inconsistent with both `%` and `mmol/mol`, highlighting that averaged reference ranges across heterogeneous source systems can be noisy. Row 497 (`b-hba1c`) is labeled `evidence_level = name` because values and units are missing, yet its `reference_ranges` (`[20, 42]`) still reveal the `mmol/mol` IFCC scale. For row 498 (`cb-hba1c` in `mmol/mol`), LOINC may lack an exact `Capillary blood` term with `Molar ratio`/IFCC protocol, so the next step will need to decide between matching the capillary specimen or the IFCC property. Finally, row 499 (`vb-methemoglobiini`) had empty `LongName` and `analyte_meaning` because the analyte was written out in full Finnish rather than the national abbreviation (`MetHb`), showing that a Finnish-to-English lexical lookup on spelled-out analyte names would improve metadata coverage.

#### Group 99

This group was relatively clean, as all four distinct codes (`li-fostau`, `p-kysc`, `p-pc`, `s-kysc`) had matched Finnish `LongName` values. Two main ambiguities arose: (1) For `p-pc` (`P -Proteiini C`) reported in `%` (or unitless values around 73–154), LOINC commonly models `%` of normal coagulation activity as `[Units/volume]` (IU/dL equivalent) in `Platelet poor plasma` (and sometimes distinguishes chromogenic vs. clot-based methods), whereas the plain `P -Proteiini C` name neither specifies a method nor explicitly states platelet-poor plasma; additionally, without a method it is slightly ambiguous against `Protein C.antigen` (though the 70–140% reference range fits both). (2) For `li-fostau` (`Li-Fosfo-tau proteiini`), standard clinical assays usually target phosphorylated tau at threonine 181 (`Tau protein.phosphorylated 181`), which the generic Finnish name does not specify. Having the official Kuntaliitto national test code number alongside `LongName` would help resolve whether `P -PC` corresponds to the functional activity or antigen assay.

#### Group 100

This group is clean and unambiguous: all three rows match national Finnish codes (`S -Osteokalsiini` and `S -Teofylliini`) with clear units. Row 509 (`s-teofy` in `mg/l`, `unit_share` 1%, n=10) has `value_missing_p=0` yet no `value_deciles` are shown in the `name+unit` row; displaying deciles or median/range even for small `n` (n=10) would let us verify whether `mg/l` is a genuine mass-concentration entry (values ~5-20) or a mislabeled `umol/l` entry (values ~28-110). Also note that Finnish `S -` codes typically map to `Serum or Plasma` in LOINC rather than strictly `Serum`.

#### Group 101

In this group, three main ambiguities and data-quality patterns stood out: (1) `p-troponiinit` (row 511) lacks a `LongName` entry, but its reference ranges (`[0,14.34]` ng/l) and low deciles indicate a high-sensitivity cardiac troponin T assay, creating ambiguity between the plain `Troponin T.cardiac [Mass/volume] in Serum or Plasma` and the `by High sensitivity method` LOINC term; (2) unit-entry errors are visible across TSH rows, such as `mlu/l` (OCR/typo of `mIU/l` in rows 513 and 519) and `u/l` (missing milli-prefix in row 520, where deciles 0.46-3.74 clearly match mU/l rather than U/l); and (3) `us-tsh` (rows 522-523) specifies umbilical serum (`uS-`), where LOINC concepts more commonly use `Cord blood` than `Cord serum`, so the candidate-selection step should consider both systems.

#### Group 102

All four rows represent the HDL-to-total cholesterol ratio (`hdl/kol` and `hdl/kol.` with a trailing dot). Because there is no specimen prefix or `LongName`, the system `Serum or Plasma` and fasting status cannot be directly verified from the code string, though routine Finnish lipid panels use serum or plasma. Another ambiguity is the LOINC property for `%` (`[Molar ratio]` vs `[Mass Ratio]` vs `[Ratio]`), as both HDL and total cholesterol share the same molar weight and Finnish laboratories measure them in `mmol/l`; for rows 525 and 527 (`evidence_level` = `name`), the property bracket was omitted since neither unit nor numeric values were present.

#### Group 103

All four rows in this group share the local suffix `hoi` (likely indicating a ward/nurse-performed or point-of-care test, *hoitoyksikkö* / *hoitaja*), which caused them to cluster together despite measuring completely unrelated things. Because `hoi` is not in the national suffix table, `LongName` and `analyte_meaning` were empty for every row. For `p-lakthoi`, the deciles (`0.75` to `2.56`) confirm plasma lactate in `mmol/l` even when the unit is missing in row 530. The main ambiguity is `fl-gyn-hoi`: `fl-` points to vaginal discharge (*fluor*), and as a clinic/ward test (`hoi`) it most plausibly represents a wet-mount or microscopic examination, though without a `LongName` or test values it could also represent another gynecological discharge screen (e.g., pH or smear). Recognizing `hoi` as an administrative/POC suffix in preprocessing would allow stripping it to match the underlying national codes (`P-Lakt`, `Pt-EKG`, `Fl-Gyn`).

#### Group 104

This group is very clean and homogeneous, covering plasma, serum, fasting serum, and saliva cortisol (`korsol`). A minor ambiguity is `fs-korsol` (row 532): LOINC often omits `--fasting` for analytes where fasting is not a distinct standard challenge (like morning cortisol), so semantic search may need to fall back from `Cortisol [Moles/volume] in Serum or Plasma --fasting` to the un-timed `Cortisol [Moles/volume] in Serum or Plasma`. Similarly, salivary cortisol (`sa-korsol`, rows 537-538) is often collected late at night (reference range `0-3` nmol/l), which is not encoded in the Finnish test name, so omitting `--late night` keeps the query general enough to match plain `Cortisol [Moles/volume] in Saliva`. Finally, rows 534 and 536 are labeled `evidence_level = name` because numeric values and units are missing, yet their `reference_ranges` (~140-650) still strongly confirm `nmol/l` (`[Moles/volume]`); explicitly noting how `reference_ranges` interacts with `evidence_level = name` could further clarify similar cases.

#### Group 105

In this group, three Finnish analyte abbreviations appear each with a unit-bearing row and a unitless row. For `l-myelos` (rows 539 and 540), `LongName` is missing and `prefix_meaning` only states `Leukocyte`, which could be ambiguous without domain knowledge that the `L-` prefix in the Finnish nomenclature designates a leukocyte differential percentage (`Myelocytes/100 leukocytes in Blood`) rather than an absolute count (`B-Myelos`); row 540 also had 99.64% missing numeric values, though its remaining values and `[0,0]` reference range still aligned with a percentage scale. For `s-meoh` (row 544), `value_missing_p` is 100% with only `N[153]` outcomes, illustrating why missing numeric values cannot be treated as qualitative without an `-O` suffix, and why omitting the property bracket (`Methanol in Serum or Plasma`) is safer when both mass and molar units are common internationally.

#### Group 106

This group mixes individual leukocyte differential components (`b-diffi,l-eos`, `b-kdiffi,mono`, `konediffi,lym`, `konediffi,neuttot`) with an orderable automated differential panel (`b-diffi-kd`, which has 16,103 records and 100% missing numeric values because results are reported under its sub-codes). Key observations and ambiguities: (1) The Finnish prefixes `kdiffi`, `konediffi`, and `-kd` all indicate an automated differential (`kone` = machine/automated), whereas `b-diffi,l-eos` omits `k`/`kone` and has strictly integer deciles `[0,0,0,1,1,2,2,3,5]`, suggesting a manual 100-cell count, though the methodless term was kept since the code itself does not explicitly state manual microscopy. (2) `konediffi,lym` and `konediffi,neuttot` lack a `b-` specimen prefix, so `prefix_meaning` is empty and Blood must be inferred from the differential test name. (3) Row 548 (`b-kdiffi,mono` with missing unit, 2% share) has no unit or values, so it relies on the `mono` component naming convention (percentage rather than `monotot` as in `neuttot`), though in real data it may simply be missing-unit records of the percentage test. Providing the parent panel relationship or specimen hints for unprefixed `konediffi` codes would reduce ambiguity.

#### Group 107

All 11 rows in group 107 represent potassium (`-k`, Kalium) across different specimens and collection conditions. Two minor ambiguities arise here: first, whether `fp-k` (row 555) should map to a `--fasting` LOINC term or the standard non-fasting `Potassium [Moles/volume] in Serum or Plasma` if LOINC lacks a distinct fasting potassium concept; second, `p-k` (rows 556-557) and `s-k` (rows 558-559) have slightly different reference ranges (about 3.35-4.83 vs 3.58-5.05 mmol/l due to potassium release from platelets during clotting), yet both map to `Serum or Plasma` under LOINC convention. Note also that `du-k` in row 553 accounts for only 1% (`mmol/24h`) while row 554 has empty units (`28%`), likely meaning the remaining ~71% of `du-k` records carry another unit variant (such as `mmol` or `mmol/d`) not shown in this slice.

#### Group 108

This group is clean and homogeneous, covering calcium measurements across 24-hour urine (du-ca), fasting plasma/serum (fp-ca, fs-ca), non-fasting plasma/serum (p-ca, s-ca), and spot urine (u-ca). Two small ambiguities stand out: row 570 (s-ca in g/l) has unit_share 0% with n=13 and no values, which strongly suggests a rare local unit-entry error rather than a true mass-concentration assay, yet following the name+unit rule yields [Mass/volume]; and for fp-ca/fs-ca (rows 565-567), Finnish practice distinguishes fasting calcium codes even though LOINC may only have or primarily use non-fasting Serum or Plasma terms for calcium, so adding --fasting tests whether a fasting-qualified concept exists in the search index. Additionally, rows 564, 566, and 569 have evidence_level=name despite carrying reference_ranges that clearly confirm mmol/24h and mmol/l respectively; surfacing reference_ranges in the evidence_level classification or allowing them as quantitative evidence would help when deciles are missing.

#### Group 109

This group is straightforward: both rows represent the Finnish code s-li (S -Litium, serum lithium). Row 574 has mmol/l units, deciles 0.4-1.0, and reference ranges [0.5,1.2], clearly indicating Lithium [Moles/volume] in Serum or Plasma (using LOINC's standard combined Serum or Plasma system rather than Serum alone despite the S- prefix). Row 575 has evidence_level 'name' with 100% missing numeric values and no unit, yet it still includes reference ranges [0.49,1.2] and abnormality flags (N/A/L) that confirm the same molar concentration; treating non-empty reference ranges as quantitative evidence in evidence_level would better reflect the information available on such rows.

#### Group 110

Systematic parser artifact in `suffix_meaning`: every row in this group has `-na` falsely decoded as `Native preparation` because the analyte abbreviation (`na` for Natrium/Sodium) matches the Finnish suffix `-Na`. The suffix decoder should only look for suffixes after a hyphen when not part of the core analyte token, or suppress suffix matching when the analyte is already matched to `Natrium`. Additionally, for `fp-na` (rows 579 and 580), LOINC may not maintain a separate `--fasting` Sodium term in Serum or Plasma, so the downstream selection step should be prepared to fall back to the non-fasting `Sodium [Moles/volume] in Serum or Plasma` concept if no `--fasting` variant exists in the vocabulary.

#### Group 111

This group is relatively clean and consists of three well-known whole-blood tests: everolimus (`b-everoli`), tacrolimus (`b-tacro`), and platelets (`b-trombos`). Two minor ambiguities arise: first, rows 588 and 590 lack a `UNIT` (labeled `evidence_level = name`), though row 590 still carries numeric `reference_ranges` (`[5,15]`) that confirm `[Mass/volume]`, and therapeutic drug monitoring for everolimus and tacrolimus in whole blood is standardly reported as mass concentration (`ug/l`). Note that `evidence_level` only tracks whether `UNIT` and `value_deciles` exist, ignoring `reference_ranges` which still provide strong quantity evidence on row 590. Second, `b-trombos` (row 591) lacks an official `LongName` and does not specify a method, so the plain `Platelets [#/volume] in Blood` is used rather than guessing `by Automated count`, even though automated counters are standard in practice.

#### Group 112

In this group, `cu-tilavu` and `du-tilavu` are truncated Finnish mnemonics for urine volume (`tilavuus`) in collected urine (`cU`) and 24-hour urine (`dU`). For `cU-tilavu`, the exact collection duration is unspecified (`collected urine` vs. `timed urine`), so mapping to the plain `Volume [Volume] in Urine` avoids inventing an unstated duration. For `s-tygl-va`, the code is a non-standard/older variant of thyroglobulin antibodies (`tyreoglobuliini-vasta-aineet`, cf. national `S-TyglAb`), so `LongName` and `analyte_meaning` were both empty; linking `-va` as an antibody suffix variant alongside `-Ab` in the preprocessing lookup would make such local codes immediately recognisable. Row 596 has `value_missing_p` at 99.67% and no `UNIT`, yet carries quantitative upper reference limits (`[,40.04]` / `[,40]`) and lacks a `-O` suffix, highlighting why missing numeric values (likely caused by `<` censored text results or unextracted units) should not be mistaken for a qualitative assay.

#### Group 113

Group 113 contains three distinct tests with different ambiguities: (1) `fp-kolhdl` (row 597) is straightforward as fasting HDL cholesterol in `mmol/l`, though in practice LOINC often omits `--fasting` for HDL cholesterol because fasting does not alter HDL as strongly as triglycerides, so search candidates with and without `--fasting` should be reviewed. (2) `koivu` (rows 598-599) lacks a specimen prefix and `LongName`/`analyte_meaning`, and has `u/ml` in row 598 versus no unit in row 599; the `0-0.35` reference range and deciles identify it as birch-specific IgE (`kU/l`/`U/ml`), whereas a plain allergen name alone could otherwise be ambiguous with skin prick testing or IgG. (3) `s-kipa` (row 600) has `n=39615` with 100% missing numeric values and no `LongName` or `analyte_meaning`; `-pa` is a common Finnish local abbreviation for `paketti` (panel) and `ki` points to `kilpirauhanen` (thyroid panel), but without a component breakdown or `LongName` from the source lab, the exact panel composition (e.g., TSH + free T4 vs. broader thyroid tests) remains uncertain.


### 3_FindConceptId

#### Group 1

All 7 rows in this group were mapped to in-target LOINC concepts covering SS-A/Ro, Ro52, Ro60, and SS-B/La antibodies in serum. Rows 1 and 5 have high certainty because `u/ml` confirms `[Units/volume]`. Rows 2, 3, 4, 6, and 7 have `evidence_level` = `name` with no unit and 100% missing numeric values; because their names do not specify a qualitative or immunoblot method, they were mapped to the standard quantitative `[Units/volume]` concepts with `low` certainty and the corresponding `[Presence]` concepts listed as alternatives. Note that `row_id` 7 carries its specimen in the Finnish suffix `seerumista` rather than an `s-` prefix. The earlier pass omitted the LOINC property on the unitless rows, which surfaced out-of-target `[Measurement]` concepts, though all needed `[Units/volume]` and `[Presence]` target concepts were present in the candidate list.

#### Group 2

All four rows in group 2 could be mapped to in-target LOINC concepts. Rows 10 and 11 (`s-ranao3e`) matched `42528717` (`Cashew nut recombinant (rAna o) 3 IgE Ab [Units/volume] in Serum`) cleanly, though note that `42528717` carries a `target_unit` of `10*6.[iU]/L` in the candidate table whereas `u/ml` corresponds to `10*3.[iU]/L` (as seen on the sibling allergen IgE concepts). Rows 8 and 9 (`s-ihotab`, skin epithelium basement membrane antibodies) were mapped to `3002044` (`Basement membrane Ab [Titer] in Serum`) rather than `3049645` (`Basement membrane zone Ab [Titer] in Serum`) because the Finnish name specifies basement membrane (`tyvikalvo`) and `3002044` has existing OHDSI usage, though LOINC does not distinguish skin from glomerular basement membrane in `3002044`. For row 9, `evidence_level` is listed as `name` despite `reference_ranges` (`[0,10]`) and `test_outcome` (`H[26]`) being populated, which helped support a quantitative titer over `[Presence]` even with 99% missing numeric values.

#### Group 3

All four rows in group 3 mapped cleanly to in-target LOINC concepts (`3017958` for `s-mansike` / Strawberry f44 IgE and `3003843` for `s-paprike` / Paprika f218 IgE). Rows 12 and 14 have `u/ml` units and low numeric deciles consistent with allergen-specific IgE (`kU/L` / `U/ml`, standard 0.35 cutoff shown in row 12), giving high certainty. Rows 13 and 15 lack units and numeric values (`evidence_level` = `name`), so they were mapped with `medium` certainty based on the absence of a qualitative `-O` suffix and standard allergen-specific IgE reporting. The candidate list contained the exact plain LOINC concepts with strong OHDSI usage counts, and the earlier pass's guesses matched accurately.

#### Group 4

All three rows in group 4 mapped cleanly to in-target LOINC concepts with substantial OHDSI record counts. Rows 16 and 17 (`s-hevohie`, horse dander allergen e3) both mapped to `3010726` (`Horse dander IgE Ab [Units/volume] in Serum`), as row 17 lacks a recorded `UNIT` and has 95.41% missing values yet still reports quantitative deciles, `H` flags, and `[0,0.35]` reference ranges matching kU/L (U/mL) allergen-specific IgE. Row 18 (`s-leppäe`, alder pollen allergen t2) mapped to `3028136` (`Grey Alder IgE Ab [Units/volume] in Serum`), because allergen code `t2` specifically corresponds to *Alnus incana* (grey alder) and `3028136` is the established LOINC mapping (68,390 records), whereas the earlier pass's generic guess (`Alder pollen IgE Ab [Units/volume] in Serum`) does not exist as a LOINC concept and also pulled in unrelated alder species and non-alder pollens.

#### Group 5

All 7 rows in group 5 could be mapped, with high certainty for rows carrying explicit units (rows 19, 21, 24, 25) and lower certainty for rows missing units (rows 20, 22, 23). In rows 20 and 22 (`li-borrabm` and `s-borrabm`), numeric values were missing in >97% of records while numeric reference ranges and/or `H` flags were still present, highlighting that text-based results or missing unit strings leave ambiguity between quantitative `[Units/volume]` and qualitative `[Presence]` concepts. For row 23 (`s-legiabm`), the candidate pool lacked a `Legionella sp IgM Ab [Units/volume] in Serum` option, forcing a choice between `[Presence]` and `[Titer]`. Also, the earlier pass's guesses for rows 20 and 23 omitted the bracketed property (producing non-LOINC `[Measurement]` candidates at `in_target = FALSE`), which required relying on the `in_target` `[Units/volume]`, `[Presence]`, and `[Titer]` candidates instead.

#### Group 6

All five rows in group 6 mapped cleanly to two in-target LOINC concepts: `3014599` (Egg white IgE Ab [Units/volume] in Serum) for `s-munavae` (rows 26-27) and `3019050` (Tissue transglutaminase IgA Ab [Units/volume] in Serum) for `s-ttgaba` (rows 28-30). The candidate list had both analytes with exact specimen and property matches, and high OHDSI record counts supported the methodless concepts. Rows 27 and 30 had high `value_missing_p` (96.34% and 100%) and missing `UNIT`, yet their `LongName`, quantitative reference ranges (`0-0.35` and `0-7`), and `H` abnormality flags confirmed they are quantitative assays rather than qualitative presence tests. Row 28 carried `eliau/ml` (EliA immunoassay units), creating a minor choice between the methodless `3019050` and `3046538` (`by Immunoassay`); `3019050` was preferred because the Finnish code `s-ttgaba` does not specify a method.

#### Group 7

Both rows in group 7 represent `p-c1qabg` (`P-Komplementti C1q, IgG-vasta-aineet`), with row 31 carrying `u/ml` and row 32 having no unit or value distribution (`evidence_level` = `name`). No single-analyte LOINC candidate captures both the IgG isotype (`Ab.IgG`) and the plasma specimen (`P-`), as the candidate LOINC terms are either generic `Complement C1q Ab` in Serum (`3042951`, `3041700`) or a multi-analyte panel (`648592`). Consequently, both rows were mapped to the `in_target` SNOMED concept `37174021` (`Complement C1q Immunoglobulin G antibody arbitrary concentration in plasma`), which matches component, property, and system, while listing the high-count LOINC alternatives (`3042951` and, for the unitless row 32, `3041700`) because `37174021` has zero `record_count` and no `target_unit`. The earlier pass's LOINC guesses were clinically accurate descriptions of the Finnish test, highlighting a genuine LOINC vocabulary gap for single-analyte Complement C1q IgG antibodies.

#### Group 8

All 7 rows in group 8 were mapped to standard in-target LOINC concepts. Rows 34, 35, 36, 37, and 38 had strong supporting evidence (units and/or value deciles and reference ranges) cleanly distinguishing `[Units/volume]` (`au/ml`, `u/ml`) from `[Titer]` (`titre` with power-of-two deciles 32-256 on row 37). Row 33 (`li-chpnabg`) had `evidence_level = name` and 100% missing values, leaving ambiguity between `[Units/volume]` (3007936) and `[Titer]` (3015694). For row 39 (`s-kardabm`), the candidate list lacked a methodless `Cardiolipin IgM Ab [Units/volume] in Serum`, so `Serum or Plasma` (3037492) was preferred over `in Serum by Immunoassay` (3015813) to avoid inventing an unstated method.

#### Group 9

All three rows in group 9 (40 li-hsv2abg, 41 li-hsvab, 42 s-hsvab) could be mapped to in-target LOINC [Presence] concepts matching their exact analyte and specimen, though all with low certainty because evidence_level is name with 100% missing numeric values and no units. Without units or sample text results, [Presence] cannot be distinguished from [Titer] or [Units/volume] (and no CSF [Units/volume] candidates were retrieved for rows 40 and 41). The earlier guesses omitted the property bracket altogether, which worked well for retrieving the neighbourhood of Presence, Titer, and Measurement concepts.

#### Group 10

All three rows in group 10 could be mapped to `in_target` LOINC concepts, though none had a `UNIT` populated. Row 44 (`s-hivab`) had the strongest evidence (`name+values`), where the low decimal distribution (`0.067-0.091`) confirmed a quantitative S/CO index (`[Units/volume]`, `target_unit = 1`) rather than a qualitative `[Presence]` test; however, the candidate list lacks a generic `HIV Ab [Units/volume] in Serum` without serotype specification, forcing a choice among `HIV 1+2 Ab`, `HIV 1+O+2 Ab`, and `HIV 1+2 Ab+HIV1 p24 Ag`. Rows 43 (`s-dengab`) and 45 (`s-infbab`) had `evidence_level = name` with 100% missing values, leaving `[Presence]` vs `[Titer]` vs `[Units/volume]` unprovable from the row data alone and requiring reliance on Finnish laboratory convention and OHDSI `record_count`.

#### Group 11

All four rows in group 11 could be mapped to in-target LOINC concepts, though certainty varies strongly by evidence availability. **Row 48** (`s-toxoabg`, `iu/ml`) mapped with high certainty to `3014959` (`Toxoplasma gondii IgG Ab [Units/volume] in Serum`), avoiding the higher-count immunoassay variant `3006957` since the code states no method. **Row 49** (`s-toxoabg`, no unit) also mapped to `3014959` based on its numeric deciles and `AF[0,1.6]` reference range, but the 98.71% missing-value rate raises the possibility that unitless records include qualitative text reporting (`3024995`). **Row 46** (`li-toxoabg`) and **Row 47** (`s-toxoab`) had 100% missing values and no units, leaving the property (`[Units/volume]` vs `[Presence]` vs `[Titer]`/`[Interpretation]`) uncertain; the earlier pass's guesses omitted properties (`[Units/volume]` or `[Presence]`), which worked well for retrieving the candidate neighbourhood.

#### Group 12

All four rows in group 12 could be mapped to in-target LOINC concepts. Row 52 (`s-tuma,vasta-aineet` with unit `titre`) was straightforward with high certainty because the unit, serial-dilution deciles (`80` to `1280`), and reference ranges (`~352`) all agreed on `Nuclear Ab [Titer] in Serum` (`3037522`), without inventing an unstated immunofluorescence method. Row 53 (`s-tuma,vasta-aineet` without a unit) lacked numeric values (`value_missing_p` 100) and had `evidence_level` `name`, yet its `reference_ranges` (`AF[0,340.29] AM[0,328.89]`) strongly pointed to `[Titer]` (`3037522`) rather than `[Presence]` (`3004616`), which is kept as an alternative. Rows 50 (`s-chlaab`) and 51 (`s-schiab`) had no units, values, or reference ranges, so they were mapped to `[Presence]` at `low` certainty with `[Titer]` and `[Units/volume]` noted as alternatives; notably, the earlier pass's guesses (`Chlamydia sp Ab in Serum` and `Schistosoma sp Ab in Serum`) corresponded to out-of-target `[Measurement]` concepts (`646401`, `645481`), which were appropriately avoided.

#### Group 13

All 7 rows in group 13 could be mapped to `in_target` LOINC concepts covering three analytes: Treponema pallidum Ab (rows 54 and 59), Thyroglobulin Ab (rows 55, 56, 57, and 60), and Centromere protein B Ab (row 58). Rows 55, 56, and 57 had strong quantitative evidence from units (`iu/ml`, `u/ml`), deciles, or numeric reference ranges (`AF[0,28.17]`, `AM[0,22.25]`), whereas rows 58, 59, and 60 lacked a specimen prefix in `TEST_NAME` and relied on `name`-only evidence. For row 58 (`sentromeeri(cnpb),vasta-aineet`), the earlier guess (`Centromere B Ab in Serum`) omitted a property, and the candidate pool only contained `Centromere protein B Ab [Presence] in Serum` (`3042239`) with no `[Units/volume]` variant for CENP-B; if Finnish labs report anti-CENP-B quantitatively in U/ml, that specific LOINC concept is missing from the candidate list.

#### Group 14

All three rows (`0mgluk-r1`, `120mgluk`, `2hgluk`) are local time-point codes for glucose tolerance testing (or post-challenge glucose) with consistent `mmol/l` units and matching value distributions, and all three mapped cleanly to `in_target` LOINC concepts. None of the codes carry a Finnish specimen prefix (`P-`, `S-`, or `B-`) or a `LongName`, which lowers certainty from `high` to `medium` because `Serum or Plasma` had to be assumed over `Blood` (though the candidate list also lacked `--baseline` / `--2 hours post dose glucose` concepts in `Blood`). Additionally, the codes do not state the `75 g` oral glucose dose, so the plainer `--2 hours post dose glucose` (`3016701`) was preferred over `--2 hours post 75 g glucose PO` (`3017538`).

#### Group 15

Both rows in group 15 could be mapped to **3007821** (`Glucose [Moles/volume] in Serum or Plasma --baseline`). Row 64 (`glukras-0`) is a clear glucose tolerance test 0-minute sample supported by `mmol/l` units and normal fasting glucose deciles (4.6 to 6.3), though the specimen is not explicitly stated in the code. Row 65 (`p-gluk-vt/0m`) explicitly specifies plasma (`p-`), glucose (`gluk`), `mmol/l`, and a 0-minute timepoint (`/0m`), though the local `vt` abbreviation is not decoded in the reference table and no value distribution is available. The candidate list contained the appropriate `--baseline` concept, and the earlier pass's guess matched it accurately.

#### Group 16

All 7 rows in group 16 are glucose tolerance test time points (`0` baseline and `60` 1-hour post dose) and could be mapped cleanly to in-target LOINC concepts (`3007821` and `3015024`). Rows 66-67 (`fp-gluk0`) explicitly indicate fasting (`f`) in addition to baseline (`0`), whereas the candidate list has `--baseline` (`3007821`) without a separate fasting qualifier; in an oral glucose tolerance test, baseline is inherently fasting, so `--baseline` is appropriate. Row 68 (`gluk0`) lacks a specimen prefix, and row 72 (`p-gluk60`) lacks unit and value distribution, which lowers certainty to `medium` for those two rows.

#### Group 17

Both rows in group 17 mapped cleanly with high certainty: `fp-glukgr0` (row 73) to `3007821` (`Glucose [Moles/volume] in Serum or Plasma --baseline`) and `p-gluk120` (row 74) to `3016701` (`Glucose [Moles/volume] in Serum or Plasma --2 hours post dose glucose`). The candidate pool contained all expected `[Moles/volume]` timing variants and matched the unit and value evidence well, while avoiding overly specific dose qualifiers like `75 g glucose PO` that are not stated in `p-gluk120`. Note that `fp-glukgr0` lacks `LongName` and numeric values in this extract, though the mnemonic, fasting plasma prefix, and `mmol/l` unit are unambiguous.

#### Group 18

Group 18 contained a single row (75, p-gluk,tk), which mapped to 3013826 (Glucose [Moles/volume] in Serum or Plasma) based on the p- plasma prefix, gluk component, mmol/l unit, and glucose-range deciles (5.6 to 14.5 mmol/l). The candidate list covered the relevant glucose concepts well, including fasting and blood variants. The main gap is the missing LongName for the local suffix ,tk, leaving minor uncertainty as to whether a qualifier such as fasting applies despite the absence of an f- prefix.

#### Group 19

Both rows in group 19 could be mapped to in-target LOINC concepts matching their specimen and mmol/l unit. Row 77 (p-gluk:) mapped cleanly to Glucose [Moles/volume] in Serum or Plasma despite the trailing colon in TEST_NAME. Row 76 (cb-glukr) has an unexplained trailing r with no LongName or suffix_meaning; it was mapped to the methodless Glucose [Moles/volume] in Capillary blood per the rule against inventing unstated methods, with the heavily used by Glucometer concept (3001501) noted as an alternative if local practice confirms r means point-of-care glucometer testing.

#### Group 20

All seven rows in group 20 represent plasma or fasting plasma glucose measurements and were mapped to in-target LOINC concepts in mmol/L (`3016701`, `3018251`, and `3013826`). Rows 78, 79, 82, and 83 represent 2-hour post-dose glucose tolerance tests (`-2` and truncated `(2`), supported by the `7.8` and `8.6` mmol/L upper reference limits in rows 78 and 83. Rows 80, 81, and 84 carry a `-p` suffix that the automated suffix decoder erroneously labeled `Upright (standing)`—clinically implausible for glucose and most likely denoting a point-of-care/rapid test (`pikatesti`) or local variant; no POC/method-qualified candidate was present in the retrieved list, lowering certainty on those rows to `medium`. For rows 80 and 81, the `loinc_name_guess` used `Glucose ... --fasting` while the real standard OMOP concept in the candidate list is `Fasting glucose [Moles/volume] in Serum or Plasma` (`3018251`).

#### Group 21

All 5 rows in group 21 could be mapped cleanly to `in_target` LOINC concepts: rows 85 and 86 (`b-ghba1c/p`) map to plain `Hemoglobin A1c/Hemoglobin.total in Blood` (`3004410`) based on `%` units, NGSP deciles (5.9–9.4), and reference ranges (4–6), while rows 87 (`b-hba1c,tk`) and 88 (`b-vthba1c`) map to `Hemoglobin A1c/Hemoglobin.total in Blood by IFCC protocol` (`40762352`) based on `mmol/mol` units, IFCC deciles (36–77), and reference range `[20,42]`. Row 89 (`b-vthba1c` with `evidence_level` = `name`) lacks units and values so it maps conservatively to `3004410` with `low` certainty and `40762352` noted as an alternative. Note that `target_unit` on `40762352` is listed as `%` rather than `mmol/mol`, which assumes downstream IFCC-to-NGSP equation conversion rather than direct UCUM scaling, and no point-of-care (`vt`) HbA1c candidate exists in the candidate list.

#### Group 22

All six rows in group 22 could be mapped. Rows 90-94 are blood hemoglobin variants (`b-hb-p`, `b-hb-pt`, `b-hbpoc`) that map cleanly to `Hemoglobin [Mass/volume] in Blood` (`3000963`), strongly supported by `g/l` units and deciles/reference ranges in rows 92-94; local point-of-care (`-pt`, `poc`) and `-p` suffixes are not distinguished by LOINC hemoglobin concepts in the candidate list. Row 95 (`p-tnt-poc`) has 100% missing values and no unit; it was mapped to `Troponin T.cardiac [Mass/volume] in Serum, Plasma or Blood by Rapid immunoassay` (`1469858`) based on `-poc`, with the plain `Serum or Plasma` concept (`3019800`) and the high-sensitivity concept (`40769783`) noted as alternatives since no unit or values confirm the assay generation or reporting scale.

#### Group 23

Both rows in group 23 (`alfa-2-glo` in row 96 and `alfa1-glob` in row 97) could be mapped cleanly using their abbreviated Finnish names, `g/l` units, and observed value distributions (5.7-8.8 g/l and 1.3-3.1 g/l with reference range 1-2 g/l, respectively). Neither code includes a standard specimen prefix or method suffix, and both lacked `LongName` metadata, so `Serum or Plasma` was inferred from the physiological `g/l` ranges while the methodless LOINC concepts (`1092292` and `1091762`) were preferred over the much more heavily used `by Electrophoresis` concepts (`3005229` and `3015322`, listed as alternatives). The earlier pass's guesses matched the methodless concepts directly and retrieved the right candidate neighbourhood.

#### Group 24

All 9 rows in group 24 were mapped to in-target LOINC concepts. For `b-b-cd19` (rows 98-99), the unit `e9/l` and reference ranges `78.87-616` clearly confirm `CD19 cells [#/volume] in Blood` (`3010503`). For `ly-b-cd19` (rows 102-103), the `ly-` prefix and `5-22%` reference ranges point to `CD19 cells/Lymphocytes in Blood` (`1092118`) rather than the earlier pass's `Cells.CD19/100 cells in Blood` guess (`3016228`), though `1092118` currently has 0 record count in the OHDSI network. For `li-borabmv` (rows 100-101) and `s-borabmv` (row 106), methodless `Borrelia burgdorferi IgM Ab [Units/volume]` concepts (`3014973` and `3008230`) match the `au/ml` unit (`10*3.[arb'U]/L`), but the trailing `v` in `borabmv` is not decoded in the metadata and warrants verification. For `p-b12-bc` (rows 104-105), LOINC only offered `.unsaturated Binding Capacity` (`3006096`) in `pmol/L`, whereas the code does not state `unsaturated` and the observed deciles (`48-119 pmol/l`) are unusually low for typical UBBC (closer to holotranscobalamin ranges), suggesting local definition verification of `p-b12-bc` would be valuable.

#### Group 25

All five rows in group 25 could be mapped to in-target LOINC concepts. The earlier pass's guesses missed the Finnish `-vl` (`vapaa laskettu`, calculated free) suffix on rows 108-110 (`s-hstesvl` and `s-testo-vl`), guessing the method-free concept instead of `by calculation` (`36032269`), which was nonetheless present in the pooled candidates. Similarly, `-vt` (`vieritutkimus`, point-of-care) on rows 107 (`p-prbnp-vt`) and 111 (`vb-be-vt`) was not decoded in `suffix_meaning`; adding `-vt` and `-vl` to the Finnish suffix decoder would help surface POC/rapid and calculated qualifiers more reliably.

#### Group 26

Both rows in group 26 could be mapped to in-target LOINC concepts with large OHDSI record counts. Row 112 (`ab-ph(t)`) had strong alignment between the code components (`ab-`, `ph`, `(t)`), observed deciles, and reference ranges. Row 113 (`hb(vo.hoitaja)`) clearly measures hemoglobin mass concentration (`g/l`), though the local qualifier `vo.hoitaja` (outpatient clinic nurse) leaves open whether the specimen was capillary or unspecified blood; no gaps in the candidate list were encountered.

#### Group 27

Four of the five rows in group 27 could be mapped (`114` `beeta-2`, `115` `s-beeta-2`, `116` `s-hevabg`, and `117` `vb-he-tase,vb-ph`), while `118` (`y.pse3aba`) was left unmapped. For `114` and `115`, the `g/l` unit and deciles (2.0-5.5 g/l) cleanly distinguish Beta 2 globulin from Beta-2-microglobulin (mg/L) and Beta 2 glycoprotein 1, though LOINC lacks a methodless Serum/Plasma Beta 2 globulin concept so `by Electrophoresis` (`3043747`) was selected. For `116` (`s-hevabg`), 99.28% missing numeric values and `N/A` flags confirmed the qualitative `[Presence]` concept without method (`3003867`). For `117`, values and reference ranges confirmed `pH of Venous blood` (`3012544`). Row `118` (`y.pse3aba`) could not be mapped because the candidate list lacks any `Yersinia pseudotuberculosis 3 IgA Ab` (or even `Yersinia pseudotuberculosis IgA Ab`) concept, likely reflecting a gap in LOINC granularity for serotype- and class-specific Yersinia antibodies.

#### Group 28

All four rows in group 28 (`s-anaabbl`, `s-enaab2`, `s-enaabl`, `s-enaabse`) could be mapped to `in_target` LOINC concepts, though none had units, `LongName`, or `value_deciles`. For `119` (`s-anaabbl`), the candidate list lacked `Nuclear Ab [Presence] in Serum by Immunoblot` (even though `loinc_name_guess` targeted it), so it was mapped to the methodless `3004616` (`Nuclear Ab [Presence] in Serum`). For `121` (`s-enaabl`), the earlier guess assumed `[Units/volume] in Serum by Immunoblot` (which also does not exist in the candidate list) and `value_missing_p` of 67.5% pushed the choice to the methodless quantitative `3015171` rather than qualitative immunoblot `40760543`, though without `UNIT` or `value_deciles` it remains uncertain whether the numeric values are true concentrations or semi-quantitative blot scores. Rows `120` (`s-enaab2`) and `122` (`s-enaabse`) mapped to `3013293`, with `s-enaab2` having low certainty due to its unexplained `2` suffix and small sample size (`n=6`).

#### Group 29

All 5 rows in group 29 were mapped using `in_target = TRUE` LOINC concepts. Row 123 (`b-sop.koe`) lacked `LongName`, `UNIT`, and values, so it was mapped to the plain `Major crossmatch [Interpretation]` (`3004592`) rather than method-qualified variants (`3003488`, `3038350`). Rows 124-127 (`s-stpn1` and `s-stpn23f`) had clear value distributions (medians ~0.4-0.6) supporting `[Mass/volume]` (`mg/L`) even on the unitless rows (125 and 127); however, because `LongName` was missing and `TEST_NAME` did not explicitly state `IgG`, the plainer `Ab` concepts (`36203819`, `36204090`) were chosen over the `IgG Ab` guesses (`36203821`, `36204094`), with `IgG Ab` retained as alternatives. Having `LongName` populated from the national code table would resolve whether `s-stpn1` and `s-stpn23f` are officially IgG-specific.

#### Group 30

All three rows in group 30 could be mapped to in-target LOINC concepts. Row 128 (`p-tsh/60`) had both name and unit (`mu/l`), matching 60-minute post-TRH thyrotropin (`3047203`), though TRH stimulation is inferred from `/60` rather than explicitly written. Rows 129 (`s-statabg`) and 130 (`s-stchabe`) both had `evidence_level = name` with 100% missing values and no units, lowering certainty, especially for IgG (`s-statabg`) where both `[Mass/volume]` (`3029088`, record_count 1,530) and `[Units/volume]` (`3014231`, record_count 0) exist in LOINC and *Stachybotrys atra* maps to *S. chartarum*.

#### Group 31

Group 31 contains a single row (row 131, `fe-folaatt` in `nmol/l`), which maps cleanly to `3019309` (`Folate [Moles/volume] in Red Blood Cells`) based on the name, `nmol/l` unit, and erythrocyte-range values (1045-2545). Although the `f` prefix indicates fasting (`Fasting erythrocyte`), no `--fasting` RBC folate candidate exists in the candidate list, so the plain concept was selected.

#### Group 32

All 13 rows in group 32 (urate across serum/plasma, fasting plasma, synovial fluid, spot urine, and 24-hour urine) were mapped to in-target LOINC concepts. Two data/vocabulary gaps stood out: (1) for `fp-uraat` (row 133), no `--fasting` urate LOINC concept was retrieved in the candidate pool, so it fell back to the plain `Urate [Moles/volume] in Serum or Plasma` (`3026493`); (2) for `p-uraat` (row 134) and `s-uraat` (row 137), the source `UNIT` is recorded as `mmol/l` even though the observed deciles (244-503) and reference ranges (155-480) are clearly in `umol/l`, which still maps to `[Moles/volume]` but will require a unit-correction check during ETL harmonisation.

#### Group 33

All three rows in group 33 were mapped cleanly to standard in-target LOINC concepts: row 145 (`s-mtx` with `umol/l` and molar deciles) and row 146 (`s-mtx` without unit/values) map to `3017115` (`Methotrexate [Moles/volume] in Serum or Plasma`), and row 147 (`s-tiosyan` with `umol/l`) maps to `3014171` (`Thiocyanate [Moles/volume] in Serum or Plasma`). The candidate list contained the exact plain and molar/mass concepts needed, and the earlier pass's guesses pointed directly to the right analytes without introducing spurious timing qualifiers.

#### Group 34

All four rows in group 34 were mapped to in-target LOINC concepts. For rows 149 and 150 ('afosmaksa2'), the earlier guess ('Alkaline phosphatase.liver') missed the trailing '2' specifying liver isoenzyme 2 ('3036185'), which is also supported by the 0-12 U/L reference range. For row 148 ('ab-artkaas'), the truncated code and 'Arterial blood' prefix mapped cleanly to 'Gas panel - Arterial blood' ('3019060'). For row 151 ('xxbaso'), the 'xx' prefix leaves the specimen unspecified ('3022055'), though the adult 0-1% reference range suggests 'in Blood' ('3022096') as a plausible alternative if 'xx' is a local placeholder rather than a generic specimen indicator.

#### Group 35

All 9 rows in group 35 could be mapped to `in_target` LOINC concepts. The group consists of 5 distinct tests (`b-hlabdt`, `e-rdw`, `l-sauvat`, `s-psa-suh`, `u-sakka,leuk`), four of which appear in paired rows with and without `UNIT`. For `b-hlabdt` (row 152), the candidate list had `HLA-B [Type] by High resolution` (40760410) and `HLA-B [Type]` (3025311) without a `Blood` specimen qualifier, whereas the earlier guess (`HLA-B [Type] in Blood by Molecular genetics method`) was slightly off-target; `tarkennettu` in `LongName` favors `by High resolution`. For `u-sakka,leuk` (rows 159-160), the methodless candidate `1092217` (`Leukocytes [#/area] in Urine sediment`) has `record_count` 0, while `3035583` (`... by Microscopy high power field`) has 76M records and matches the `u/field` unit and `[0,4]` reference range. Notably, rows 156 and 160 are labelled `evidence_level = name` despite carrying populated `reference_ranges` that meaningfully constrain the property.

#### Group 36

All five rows in group 36 could be mapped to `3016431` (`Calcium.ionized [Moles/volume] adjusted to pH 7.4 in Serum or Plasma`). Rows 162–165 carry explicit `p-` or `s-` prefixes, and rows 161, 162, 164, and 165 have `mmol/l` units and/or reference ranges (`1.16-1.3`) confirming `[Moles/volume]`. Row 161 (`-caio7.4`) lacks a specimen prefix, making `3048816` (`...in Blood`) a plausible alternative, and row 163 (`p-caion7.4`) lacks both a unit and value distributions. The candidate list covered the required analyte, property, pH adjustment, and specimen options well, and the earlier pass's guesses were accurate.

#### Group 37

All five rows in group 37 represent pH 7.4-adjusted ionized calcium in mmol/L and map to `3016431` (`Calcium.ionized [Moles/volume] adjusted to pH 7.4 in Serum or Plasma`). Two gaps remain: row 168 (`fs-ca++/7.40`) indicates a fasting serum sample, which the earlier pass guessed with `--fasting`, but no `--fasting` concept appeared in the candidate list so it fell back to the plain serum/plasma concept; and rows 166-167 (`ca++/7.40`) lack a specimen prefix, leaving ambiguity between `Serum or Plasma` (`3016431`) and `Blood` (`3048816`). Reference ranges (`1.15-1.3` / `1.16-1.3`) were essential on rows 167, 168, and 170 where `UNIT` was missing, confirming `[Moles/volume]`.

#### Group 38

All 3 rows in group 38 were mapped. Row 171 (`p-amyl.` in `u/l`) maps cleanly with high certainty to `3016771` (`Amylase [Enzymatic activity/volume] in Serum or Plasma`). Rows 172 and 173 (`p-at3.` with `%` or unlabelled values around 85-125) map to `3018676` (`Antithrombin [Units/volume] in Platelet poor plasma by Chromogenic method`), with medium certainty because `p-at3.` does not state the chromogenic method, no methodless LOINC `[Units/volume]` antithrombin concept was retrieved in the candidate pool, and SNOMED `4268295` (`Plasma antithrombin III activity`) is also an in-target candidate with a large record count.

#### Group 39

All 7 rows in group 39 could be mapped to in-target LOINC concepts. Rows 174 (`b-hg`, `nmol/l`) and 179 (`u-hg`, `nmol/l`) had unambiguous unit and specimen evidence, while rows 175 and 180 lacked units (`evidence_level=name`) and required assuming standard Finnish SI molar units. For row 176 (`b-tvk`), the earlier guess pointed to `CBC W Differential panel - Blood` (which matched `40760140` with `Auto Differential` highest), whereas `42870592` (`method unspecified`) better fits the bare code without inventing an automated method. Row 177 (`bm-tel-qr`) had an internal conflict between its `bm-` bone marrow prefix and `verestä` (from blood) in `LongName`, and the guess omitted the `(kvant)` / `-qr` quantitative ratio property. Row 178 (`igehevonen`) lacked a generic in-target `Horse IgE Ab` concept (`649456` is out of target and adds `by Immunoassay`), so it was mapped to `Horse dander IgE Ab` as the standard clinical allergen extract with epithelium and hair+dander noted as alternatives.

#### Group 40

All three rows in group 40 were mapped. Rows 181 and 182 (`s-prlrec`) mapped cleanly with high certainty to `3031309` (`Prolactin monomeric/Prolactin.total in Serum or Plasma`), supported by the `%` unit (row 181) and recovery percentage deciles around 60-86% with an adult female lower limit of 60% matching monomeric prolactin recovery after PEG precipitation. Row 183 (`ts-pad-ev`) lacked a `LongName` and had an unexpanded `-ev` suffix; the candidate list contained no plain LOINC general surgical pathology study concept (only specific qualifiers such as biopsy report, gross, microscopic, or intraoperative observation), so SNOMED `4098214` (`Histopathology test`, 2.7M records) was chosen with low certainty and LOINC `40768804` (`Tissue Pathology biopsy report`) noted as an alternative. Adding national `LongName` expansions for `ts-pad-ev` and `s-prlrec` and including broader LOINC surgical pathology study concepts in retrieval would improve confidence.

#### Group 41

All 6 rows in group 41 were mapped, with 3 high-certainty matches (`kalium,kokoveren`, `p-krea+gfr,pt-gfre-md` with unit, and `s-aspvere`). Two candidate-list gaps lowered certainty: for `mrsaperin` (row 185), no perineum-specific MRSA culture concept was retrieved, requiring fallback to generic `Specimen` (`3019902`); and for `p-gfr-kre` (row 186), the un-named creatinine-based formula concept (without specifying MDRD or CKD-EPI) was missing from the candidate list, requiring fallback to `40771922`. Additionally, `kalium,kokoveren` (row 184) shows deciles 39.2-49.8 mmol/l (roughly 10x normal plasma potassium, consistent with hemolyzed whole-blood total potassium or a decimal scaling difference) while all records are flagged normal (`N[310]`).

#### Group 42

Both rows of `u-kreintp` (row 190 with `mmol/l` and numeric deciles, row 191 with `evidence_level` `name`) were mapped to **3009508** (`Creatinine [Moles/volume] in Urine`). The candidate list contained the appropriate `in_target` molar urine concept and relevant alternatives (`[Mass/volume]`, timed collections), and the earlier pass's guess pointed to the right concept. The main gap in the source data is that `u-kreintp` lacks a `LongName` and has an unexplained `intp` substring; while row 190's values (`2.4–13.5 mmol/l`) and reference range (`AF[3,16.86]`) strongly confirm spot urine creatinine, row 191 must be graded `low` certainty because it lacks unit and value evidence of its own.

#### Group 43

All 14 rows in group 43 represent urea measurements across plasma/serum (`p-urea`, `s-urea`, `fp-urea`, `fs-urea`), urine (`u-urea`, `du-urea`), peritoneal dialysis fluid (`pd-urea`), and body fluid/secretion (`se-urea`), and all 14 could be mapped to LOINC `in_target` concepts. Two notable gaps/issues appeared: (1) the earlier pass guessed `Urea [Moles/volume] in Serum or Plasma --fasting` for `fp-urea` and `fs-urea` (rows 193-196), which does not appear in the candidate list, so those rows fell back to the non-fasting `Urea [Moles/volume] in Serum or Plasma` (`3020779`); and (2) `du-urea` (row 192) lacks both a unit and value deciles, while its `reference_ranges` (`AF[34.24,55.16]`) does not match standard Finnish 24-hour urine urea excretion in `mmol/d` (~250-600 mmol/d), leaving ambiguity between `Urea [Moles/time] in 24 hour Urine` (`3036525`) and `Urea [Mass/time] in 24 hour Urine` (`3050448`). Additionally, `3020779`, `3040661`, and `3014594` all have `record_count` = 0 in the OHDSI network summary (unlike `Urea nitrogen` concepts), which reflects US vs European/Nordic LOINC coding practices for urea.

#### Group 44

All four rows in group 44 could be mapped to in-target LOINC concepts. Row 206 (`kreapika`) and row 207 (`p-kreapika`) are point-of-care creatinine rapid tests in `umol/l`; `p-kreapika` maps cleanly to `3020564` (`Creatinine [Moles/volume] in Serum or Plasma`), whereas `kreapika` omits a specimen prefix and maps best to `46235076` (`Creatinine [Moles/volume] in Serum, Plasma or Blood`), though neither concept captures the `pika` (rapid/POC) aspect because no POC method candidate was present. Rows 208 and 209 (`p-traika`, Finnish *trombiiniaika* = thrombin time) map to `3036489` (`Thrombin time`, `target_unit = s`), supported by the 19-26 s value deciles in row 208; a plasma-specific plain coagulation-assay concept (`Thrombin time in Platelet poor plasma by Coagulation assay`) was absent from the candidate list, and row 209 lacked both unit and values.

#### Group 45

**Group 45 summary:** Rows 210 and 211 (`b-la`, ESR) mapped cleanly to LOINC `3015183` (`Erythrocyte sedimentation rate [Velocity] in Red Blood Cells`), and rows 212 and 213 (`l-liuska`, segmented neutrophils %) mapped cleanly to LOINC `3017354` (`Segmented neutrophils/Leukocytes in Blood`), with row 211 and row 213 lowered to `medium` certainty due to missing `UNIT` and deciles (though both still had confirming `reference_ranges`). **Candidate gap:** For row 214 (`p-larvvva`, lupus anticoagulant Russell viper venom confirm in plasma), the semantic search failed to retrieve any LOINC dRVVT / `Russell viper venom time.confirm` concepts (which in LOINC use `Platelet poor plasma`), leaving only two SNOMED concepts (`4289228` and `4016516`). Improving retrieval over LOINC coagulation `Platelet poor plasma` concepts and `.confirm` variants, as well as carrying `UNIT` and numeric values for `p-larvvva`, would resolve the ambiguity between time and ratio.

#### Group 46

All 5 rows in group 46 could be mapped to LOINC in_target concepts. Rows 215 and 216 (`b-leuc`) mapped cleanly to `3010813` (`Leukocytes [#/volume] in Blood`), with row 216 lowered to medium certainty due to absent unit and values. Row 217 (`reuma`) had no specimen prefix, no unit, and 100% missing values, leaving low certainty between quantitative `[Units/volume]` (`3021614`), `[Presence]` (`3043745`), and `[Titer]` (`3026797`). For `u-levyepi`, the candidate list lacked a method-free `in Urine` concept for `[#/volume]` (row 218), forcing a trade-off between adding `sediment` (`3009220`) or adding `Automated count` (`3029879`, whose `10*6/L` target unit directly matches `e6/l`). Similarly, row 219 (`u/field`) mapped to the method-free `1092204` (`in Urine sediment`), though `1092204` has 0 `record_count` while labs in practice commonly map per-field counts to HPF (`3001008`), LPF (`3046731`), or automated (`3029162`) variants because `u/field` does not distinguish field magnification.

#### Group 47

Both rows in group 47 could be mapped to in-target LOINC concepts. Row 221 (`p-cl:`) is an unambiguous match to `Chloride [Moles/volume] in Serum or Plasma` (`3014576`) supported by the `p-` prefix, `mmol/l` unit, and deciles `99-111`. Row 220 (`cldinho`) has no `LongName`, no values (`value_missing_p` 100), and omits the usual `F-` stool prefix; `Clostridioides difficile DNA [Presence] in Specimen by NAA with probe detection` (`40764128`) was chosen over the earlier pass's `in Stool` guess (`3966351`) because no specimen is stated in the code and `40764128` also has non-zero OHDSI usage, though stool and toxin-gene-specific concepts remain plausible clinical alternatives.

#### Group 48

All 6 rows in group 48 were mappable to in-target LOINC concepts. Rows 222 (`e-mchp`), 223 (`f-calpro2`), and 225 (`p-crp.`) had strong agreement between code, unit, and numeric distribution. Row 226 (`p-crp.`) lacked a unit and numeric values, but its `[,10]` reference range confirmed standard mass-concentration CRP (`3020460`). Row 224 (`fs-jc-pept`) matched fasting C-peptide (`3032836`), though the `j` in `jc-pept` is unexplained and the `--fasting` LOINC concept has 0 OHDSI network records compared to the plain concept (`3027923`). For row 227 (`u-kemseul,prot`), the earlier pass guessed `Protein [Presence] in Urine by Test strip` (`3014051`), which reflects clinical reality for Finnish `U-KemSeul`, but `Protein [Presence] in Urine` (`3037185`) was preferred because `TEST_NAME` states chemical screening without naming a test strip method.

#### Group 49

All 6 rows in group 49 were mapped: `ap-na` (rows 228, 229) to `Sodium [Moles/volume] in Arterial blood` (`3043706`), `cp-na` (rows 230, 231) to `Sodium [Moles/volume] in Capillary blood` (`3038702`), and `vp-na` (rows 232, 233) to `Sodium [Moles/volume] in Venous blood` (`3041473`). All three codes represent arterial, capillary, and venous plasma sodium in Finnish nomenclature (typically blood gas / POC measurements), which LOINC models on arterial/capillary/venous blood rather than separate plasma systems; no arterial/capillary/venous plasma candidates were present. Two metadata issues stood out in this group: `suffix_meaning` misparsed the analyte `-na` (`Natrium`) as `Native preparation` on every row, and `prefix_meaning` failed to decode `ap-`, `cp-`, and `vp-`. Rows 229, 231, and 233 lacked units and value deciles (`evidence_level = name`), though row 229 still provided `reference_ranges` (`AM[137,144]`) supporting `mmol/l`.

#### Group 50

All 6 rows in Group 50 represent point-of-care (`pika`) assays and all could be mapped to standard `in_target` LOINC concepts. Rows 237 (`p-na-pika`) and 238 (`p-pctpika` with `ug/l`) were mapped with high certainty, while rows 234 (`ca-ionpika`), 235–236 (`fiddpika`), and 239 (`p-pctpika` without unit) were mapped with medium certainty due to either missing specimen prefixes (`ca-ionpika`, `fiddpika`) or missing units/values (rows 236 and 239). The candidate list lacked rapid/point-of-care method variants for ionized calcium, sodium, and procalcitonin, and lacked an un-qualified `Fibrin D-dimer [Mass/volume] in Serum or Plasma` or `Rapid immunoassay` plasma option for `fiddpika`, forcing a choice between `Blood by Rapid immunoassay` (`42870366`) and non-rapid `Platelet poor plasma` FEU/DDU concepts.

#### Group 51

Group 51 contains anti-dsDNA (`dnan-ab`), anti-RNA polymerase II (`s-rnpo2ab`), and anti-Scl-70 (`scl-70-ab`) antibody tests. Five of the six rows were mapped: `s-dnan-ab` with `iu/ml` (row 241) and `titre` (row 242) mapped with high certainty to `3023420` and `3007916`, while unitless `s-dnan-ab` (row 243) and `pf-dnan-ab` (row 240) mapped with low certainty because units and numeric values were missing (and no methodless `in_target` Pleural fluid concept exists). `scl-70-ab` (row 245) mapped with medium certainty to `3014568` despite lacking a specimen prefix and units/values, as only `[Presence]` (and one `[Titer]`) concepts were in the candidate list. Row 244 (`s-rnpo2ab`) was left unmapped because the candidate list lacked any standalone `RNA polymerase II Ab` concept, returning only RNA polymerase I, III, and combined I+II+III concepts.

#### Group 52

All 7 rows in group 52 were mappable to in-target LOINC concepts. Row 246 (`-transferriini`) lacks a specimen prefix in the local code, requiring `Serum or Plasma` to be inferred from the `g/l` unit. Rows 249 and 250 (`s-c-ancif`) show a helpful nuance where the earlier pass guessed `.cytoplasmic` (not a LOINC sub-part) whereas LOINC represents c-ANCA as `Neutrophil cytoplasmic Ab.classic`, which was nonetheless retrieved in the candidate pool (`3004383`). For rows 251 and 252 (`transf-sat`), both `Iron saturation [Mass Fraction]` (`3000185`) and `Iron saturation [Molar fraction]` (`3009814`) share target unit `%` and numerically identical values; `3000185` was selected based on overwhelming OHDSI usage (9.23M vs 308k).

#### Group 53

All four rows in group 53 (`b-inr` and `b-inr-pt`, with and without units) could be mapped to `3032080` (`INR in Blood by Coagulation assay`). The candidate list contained the standard Blood INR concept (`in_target` = TRUE, heavily used across OHDSI) as well as Capillary blood and Platelet poor plasma variants, and the earlier pass's guess (`INR in Blood by Coagulation assay`) was on target for `b-`. The main gap in the metadata is that `LongName` and `suffix_meaning` are empty for all rows, leaving the `-pt` suffix in `b-inr-pt` unconfirmed (likely prothrombin time or *pikatesti* / point-of-care testing, which in primary care could use capillary blood `3051593` or have a POCT-specific concept not present in the candidates), and rows 254 and 256 lack units and value distributions.

#### Group 54

Both rows in group 54 were mappable using the analyte names and value deciles despite having no recorded units or LongName metadata. Row 257 (`oma-na+epoc`) maps cleanly to `3000285` (`Sodium [Moles/volume] in Blood`) based on `na+`, the Siemens epoc whole-blood POC analyzer name, and deciles 133-144 mmol/L. For row 258 (`u-ominp-h`), the earlier pass guessed the plain LOINC concept `Specific gravity of Urine`, which is missing from the candidate list (only methodless SNOMED concepts with 0 record_count and method-qualified LOINC concepts were returned); `3019150` (`Specific gravity of Urine by Refractometry`) was chosen with medium certainty because the 0.001-resolution deciles (1.007, 1.012, 1.017, 1.022, 1.026) exclude 0.005-step manual test strips, though the local `-h` suffix could not be decoded from the metadata.

#### Group 55

All 10 rows in group 55 were mapped cleanly to the `in_target` LOINC `Mononuclear cells/Leukocytes` percentage concepts matching their specimen prefixes (`as-` Peritoneal fluid, `li-` Cerebrospinal fluid, `pd-` Peritoneal dialysis fluid, `pf-` Pleural fluid, `sy-` Synovial fluid).

- **What mapped with high certainty**: Rows 259, 261, 263, 265, and 267 had explicit `%` units (and supporting deciles where present), and row 262 (`li-mononuk` without a unit) had `AF[94,100] AM[94,100]` reference ranges confirming percentage.
- **Unitless rows (`evidence_level` = `name` or `name+values`)**: Rows 260, 264, 266, and 268 lacked `UNIT`. Finnish `-mononuk` codes report the mononuclear cell percentage of leukocytes, and row 268's upper deciles (`4..66`) support `%`, though its lower deciles (`0.18, 0.38, 0.75`) suggest occasional decimal fractions or mixed units in the unitless extract.
- **Candidate list**: The exact unmethoded `in_target` concepts were present for all five specimens, and manual/automated method variants were appropriately passed over since none of the codes specify a counting method.

#### Group 56

Both rows of group 56 share the truncated local code `p-probnp(k` and map cleanly to `Natriuretic peptide.B prohormone N-Terminal [Mass/volume] in Serum or Plasma` (`3029187`). Row 269 has strong confirmation from `ng/l`, deciles, and reference ranges, whereas row 270 has `evidence_level` `name` only and therefore carries `medium` certainty with the molar concept (`3029435`) and the truncated `(k` suffix noted as alternatives. The candidate list included the exact `in_target` concept at the top and the search guesses did not mislead.

#### Group 57

Both rows in group 57 could be mapped to in-target LOINC concepts for nucleic acid amplification presence tests. Row 271 (-chtrnho) mapped cleanly with high certainty because LongName explicitly confirms Chlamydia trachomatis nucleic acid qualitative testing on an unspecified specimen, matching a heavily used concept (3006093). Row 272 (campnho) lacks a LongName and specimen prefix; while it literally maps to the unspecified Specimen concept (1092359, 0 records), clinical context suggests it may be a stool test with a dropped F- prefix. Note that for both rows the presence of N/A outcome flags and 100% missing numeric values supports qualitative [Presence] mapping despite evidence_level being name.

#### Group 58

Both rows in group 58 (`infbnho` and `pin3nho`) were mapped cleanly to their corresponding in-target LOINC `[Presence] in Specimen by NAA with probe detection` concepts (`3038288` and `3006262`). Because neither local code carries a specimen prefix, generic `Specimen` was chosen over `Respiratory system specimen` (`37021252` and `37021465`), with the respiratory concepts noted as alternatives in case local Kanta context implies respiratory swabs. Both rows had `evidence_level` = `name` and 100% missing numeric values, which is expected for qualitative viral nucleic acid tests (`-NhO`) and consistent with the `A` abnormality flags.

#### Group 59

All 8 rows in group 59 were mapped. **Clean high-certainty matches:** `275` (`-bokanho` -> `40765161`), `279` and `280` (`p-cmvnh` with `iu/ml`/`u/ml` -> `43055120`), and `282` (`s-hbvnho` -> `3022058`). **Target and candidate gaps:** For `276` (`-ebvnh`, `u/ml`), the exact LOINC match `648911` (`[Units/volume]` in `Specimen`) has `in_target=FALSE` (whereas `[Units/volume]` in `Blood` and `Serum or Plasma` are `in_target=TRUE`), highlighting a gap in the target concept list for unspecified-specimen EBV viral load in units/volume. For `278` (`f-baktnho`), no `Bacteria DNA [Presence] in Stool` concept appeared in the candidates (only individual stool pathogens or `1092116` `in Specimen`), and `f-baktnho` is also commonly a multiplex stool PCR order, making `1092116` an imperfect specimen/granularity match. **Missing-unit ambiguity:** Rows `277` (`-ebvnh`) and `281` (`p-cmvnh`) lacked units and values (`evidence_level=name`), leaving `[Units/volume]` vs `[#/volume]` unresolved by the row's own data.

#### Group 60

All four rows (283, 284, 285, 286) mapped to 3038058 (Lymphocytes/Leukocytes in Blood by Manual count), with high certainty for 283, 285, and 286 where units and/or reference ranges [18,52] and deciles confirmed percentage of leukocytes, and low certainty for row 284 (evidence_level = name only, where 3003215 [#/volume] remains an alternative). The candidate list contained the right target concepts. One systematic data/decoding issue to flag: the suffix decoder expanded `-m` in `b-lymf-m` and `l-lymf-m` as `Supine (lying down)`, whereas in Finnish leukocyte differential codes (`-M`) it means `mikroskooppinen` (microscopic / manual count); additionally, `L-` (`Leukocyte`) denotes the denominator of a blood leukocyte differential rather than an isolated leukocyte specimen.

#### Group 61

Group 61 contained a single row (`row_id` 287, `lymfosyytit-osuus(diffi)`), which mapped cleanly to `3002030` (`Lymphocytes/Leukocytes in Blood`). The candidate list contained the exact methodless concept as well as the automated and manual count variants, allowing straightforward adherence to the rule against inventing an unstated method. The earlier guess (`Lymphocytes/100 leukocytes in Blood`) retrieved the exact right concept neighbourhood.

#### Group 62

All 9 rows in group 62 mapped cleanly to three high-volume `in_target` LOINC concepts (`3002030`, `3019198`, `3010813`). Two data and vocabulary nuances stood out: first, row `291` (`fb-leukosyytit/ima`) has a fasting prefix (`fb-`) and an unexplained `/ima` suffix, and because no `--fasting` leukocyte concept exists in the candidate list it fell back to the plain `Leukocytes [#/volume] in Blood` (`3010813`) with `medium` certainty; second, row `288` (`b-lymfosyytit` with `UNIT` = `%`) shows mixed value scales in `value_deciles` (deciles 1-5 are decimal fractions `0.276-0.433` while deciles 6-9 are percentages `11.1-40`), so downstream ETL value harmonization should normalize those fraction values to `%`.

#### Group 63

All 5 rows in group 63 could be mapped to `in_target` LOINC concepts without method qualifiers (`3013115`, `3006315`, and `3002030`).

- **Mapped cleanly:** Rows 297, 298, and 299 have explicit `b-` blood indicators, `e9/l` units, and compatible reference ranges/deciles.
- **Ambiguities noted:** Row 300 (`basofiilit,absoluuttiset`) lacks a specimen prefix in `TEST_NAME`, though `e9/l` and deciles `0.02–0.08` match blood basophils. Row 301 (`l-lylymfosyytit,absoluuttiset/tvk`) has a local naming contradiction (`absoluuttiset` in the text despite the `l-` leukocyte-ratio prefix, `/tvk`, `%` unit, deciles `21–43`, and reference range `20–45`), which the numeric and unit evidence resolved decisively to `Lymphocytes/Leukocytes in Blood`.

#### Group 64

All 8 rows in group 64 were mapped to in-target LOINC concepts. Rows 302-307 are straightforward blood leukocyte differential counts (`l-` prefix) where `mikroskopointi` and `automaatio` cleanly distinguish manual from automated counts, even in rows 303, 305, and 307 where `UNIT` is missing (with deciles/reference ranges confirming `%` in 305 and 307). Rows 308 and 309 represent the same urine screening code (`u-leukosyytit,virtsatieinfektionseulonta`): row 308 has `e6/l` and continuous numeric deciles up to 818 supporting `Leukocytes [#/volume] in Urine` without adding an unstated method, while row 309 has no unit and `value_missing_p` = 100, which fits `Leukocytes [Presence] in Urine` given `seulonta` (screening) in the name, though missing abnormality flags (`test_outcome` empty) leave minor ambiguity with un-united quantitative records. The candidate list was complete and the earlier guesses aligned well with the row evidence.

#### Group 65

All seven rows in group 65 could be mapped to `in_target` LOINC concepts. Rows 310, 311, 313, and 314 had complete `name+unit+values` evidence and clean un-methoded matches (`3017732`, `3024731`, `3017354`), while rows 312 and 315 lacked units/deciles (`evidence_level: name`) yet had clear `reference_ranges` confirming the exact same properties as their populated counterparts. Row 316 (`u-erytdys`) was the most ambiguous: it has no unit, no numeric values, and no `-O` suffix, and the candidate pool contained no methodless `Erythrocytes.dysmorphic ... in Urine` concept, forcing a choice among `by Light microscopy` concepts (`[Presence]` vs. `%` vs. `[#/volume]`).

#### Group 66

**Mapped rows:** Rows 319-322 (`p-ca19-9` and `s-ca19-9`, with and without `u/ml`) mapped cleanly with high certainty to `Cancer Ag 19-9 [Units/volume] in Serum or Plasma` (3022914), supported by the observed numeric deciles and reference ranges around 0-30 even when `UNIT` was absent (rows 320 and 322). Row 317 (`-ca12-5`) mapped to `Cancer Ag 125 [Units/volume] in Serum or Plasma` (3037551) with medium certainty because the specimen prefix is missing from `TEST_NAME`. **Unmapped row and candidate gap:** Row 318 (`ly-hla`, `Ly-Kudosantigeeni`) could not be mapped because the candidate list only included locus-specific HLA typing concepts (`HLA-A`, `HLA-B`, `HLA-C`, `HLA-DR`, `HLA-A+B`) or `HLA Ab [Type] in Serum`, with no generic HLA antigen/typing concept matching `HLA [Type] in Lymphocytes` or `Leukocytes`.

#### Group 67

Both rows in group 67 (323 `-pin2ag` and 324 `-pin3ag`) mapped cleanly to `in_target` LOINC concepts (`3021578` and `3005880`). Because neither code specifies a specimen prefix (leading `-`) or assay method, the unmethoded `in Specimen` concepts were chosen over the `by Immunofluorescence`, `in Throat`, or `in Lower respiratory specimen` candidates. Certainty is set to `medium` because `evidence_level` is `name` with 100% missing numeric values rather than unit or value confirmation, though `LongName` unambiguously confirms the analyte and `test_outcome` `A[6]` on row 324 supports a qualitative test.

#### Group 68

All 7 rows in group 68 were mapped. The six CEA rows (`p-cea`, `s-cea`, `pf-cea`, rows 325-328 and 330-331) mapped cleanly to LOINC `3003785` (`Serum or Plasma`) and `3009804` (`Pleural fluid`), with `medium` certainty on the rows missing units/values (326, 328, 331) despite matching reference ranges on 326 and 331. For row 329 (`s-aspeag`, `S -Aspergillus, antigeeni`), the guess `Aspergillus sp Ag in Serum` lacked a LOINC property and retrieved nine LOINC `Aspergillus ... Ab` concepts instead of any LOINC `Aspergillus Ag` (e.g. galactomannan antigen) concept; consequently, it was mapped with `low` certainty to the only antigen candidate present, SNOMED `37171779` (`Aspergillus Ag arbitrary concentration in serum`, `in_target=TRUE`).

#### Group 69

All 9 rows in group 69 measure ionized calcium (`kalsium,ionisoitunut`) and could be mapped to standard `in_target` LOINC concepts (`3035279`, `3021347`, `3021119`). Two vocabulary/evidence issues stood out: first, rows 334-336 carry fasting prefixes (`fp-`, `fs-`), and while `loinc_name_guess` requested a `--fasting` concept, no fasting ionized calcium concept exists in the candidate list (so they fell back to plain `Serum or Plasma` `3021347`); second, row 338 (`pt-kalsium,ionisoitunut`) uses the `Patient` prefix without naming a specific specimen, requiring a low-certainty choice between `Blood` (`3021119`) and `Serum or Plasma` (`3021347`). Notably, row 340 lacked `UNIT` and `value_deciles` (`evidence_level` = `name`) yet had `reference_ranges` (`1.15-1.3`) that independently confirmed `[Moles/volume]`.

#### Group 70

Group 70 contained a single row (`s-mg-ion`, `row_id` 341) with complete `name+unit+values` evidence. All evidence aligned cleanly with candidate `3021197` (`Magnesium Ionized [Moles/volume] in Serum or Plasma`), with no gaps in the candidate list and an accurate initial search guess.

#### Group 71

All 7 rows in group 71 could be mapped cleanly to in-target LOINC concepts for ionized calcium in [Moles/volume]. Rows 343, 346, and 347 had full specimen, analyte, adjustment status (pH 7.4-adjusted vs actual pH in 346), and unit/value evidence, giving high confidence. Rows 342 and 345 lacked a specimen prefix (342 had a truncated leading hyphen), so they were mapped to Serum or Plasma by default with Blood listed as an alternative. Rows 344 and 348 had evidence_level name only (missing units and values) and were mapped at medium certainty using standard Finnish SI units. The candidate list contained all needed target concepts, and the earlier guesses aligned well with the underlying Finnish names.

#### Group 72

All 5 rows in group 72 were cleanly mapped to `in_target` LOINC concepts with `mmol/L` target units. Rows 349, 350, 351, and 353 had `high` certainty supported by explicit Finnish specimen/challenge descriptions (`valtimoveri`, `kapillaariveri`, `gluk.ras2h`, `60min-näyterasituksessa`) and `mmol/l` units (plus matching reference ranges/deciles for 349–351). Row 352 (`laktaatti(verikaasulaite),kapillaariveri`) had no unit or values (`evidence_level` = `name`), so it was mapped with `medium` certainty based on standard Finnish SI reporting (`mmol/l`). The earlier pass's guesses were accurate across this group and retrieved the exact matching concepts, including dose-unspecified OGTT concepts (`3016701` and `3015024`) that avoid inventing a 75 g dose not present in the local code names.

#### Group 73

All 5 rows in group 73 could be mapped to in-target LOINC concepts. Rows 357 and 358 (`p-pthrp`) mapped cleanly to `3033670` (`Parathyrin related protein [Moles/volume] in Serum or Plasma`), with row 358's missing unit resolved by its `reference_ranges` (`0-1.3` / `0-1.83` pmol/l). For rows 354-356 (`fp-pth`), the earlier pass guessed plain `Parathyrin ... --fasting`, which was not present in the candidate list (neither `--fasting` nor unsplit plain `Parathyrin [Mass/volume]` or `[Moles/volume]` appeared). However, in Finnish clinical practice `fP-PTH` measures intact PTH and the observed deciles and reference ranges (`~14-72 ng/l` and `~1.6-7.5 pmol/l`) match `Parathyrin.intact` (`3000067` and `3010566`), with row 356's missing unit likewise disambiguated to `[Mass/volume]` by its `reference_ranges`.

#### Group 74

Group 74 contained a single row (`-tbvr`, `-Mycobacterium tuberculosis, värjäys`). It could be mapped to `Microscopic observation [Presence] in Specimen by Acid fast stain` (`43054991`), with `Microscopic observation [Identifier] in Specimen by Acid fast stain` (`3027744`) noted as a close alternative depending on whether Finnish labs report binary presence or nominal text findings. The earlier guess (`Mycobacterium sp [Presence] in Specimen by Acid fast stain`) does not exist in LOINC because acid-fast staining cannot identify *Mycobacterium* specifically, only acid-fast bacilli via microscopic observation; the semantic search nevertheless successfully retrieved the right `Microscopic observation ... by Acid fast stain` candidates.

#### Group 75

All 19 rows in group 75 could be mapped to in-target LOINC concepts (`3021614`, `3043745`, `3042552`, `1091917`, and `3003095`). The earlier pass's guesses were accurate in analyte and property, though `--fasting` concepts were not present in the candidate list for `fp-rf`, `fp-rf-o`, and `fs-rf` (likely because LOINC does not model fasting rheumatoid factor), so these fell back to the non-fasting `Serum or Plasma` (`3021614`) and `Serum` (`3043745`) concepts. For the unprefixed `rf` rows (`371`, `372`), `1091917` (`in Specimen`) avoided inventing a specimen while noting `3021614` (`in Serum or Plasma`) as the likely clinical equivalent if the prefix was omitted. Note also that row `373` carries `iu/l` at 0% unit_share (n=9), which still maps to `[Units/volume]` (`3021614`) but may require a unit-conversion check or represent a local `iu/ml` typo.

#### Group 76

All 8 rows in group 76 could be mapped to in-target LOINC concepts: `-cv19ag5` (379) to SARS-CoV-2 Ag rapid immunoassay, `cd4/cd8` (380) to the specimen-nonspecific CD4/CD8 ratio, `p-antifxa` (381-383) to unfractionated heparin anti-Xa in platelet poor plasma, and `p-bnp` (384-386) to BNP `[Mass/volume]` in serum or plasma. Two notable gaps/ambiguities appeared: (1) `p-antifxa` is a generic Finnish anti-Xa code that does not distinguish unfractionated from LMW heparin, and no generic `Heparin [Units/volume] in Platelet poor plasma` (nor a methodless `Heparin anti Xa` in plasma) appeared in the candidates; (2) `cd4/cd8` lacked a specimen prefix, forcing a choice between `in Specimen` (faithful to the code) and `in Blood` (much higher record count, though its `target_unit` `%` looks anomalous for a `[# Ratio]`). Note also that row 385 (`p-bnp` with `ng/ml`) has adult reference limits of `[,100]`, indicating `ng/ml` is likely a source typo for `ng/l` (`pg/ml`), though both remain `[Mass/volume]`.

#### Group 77

All 5 rows in group 77 were mapped to in-target concepts. Rows 390 and 391 (`sy-mononukleaarisetleukosyytit,nivelnesteestä` and `sy-polymorfologisetleukosyytit,nivelnesteestä`) mapped cleanly to unmethodized LOINC synovial fluid leukocyte fraction concepts (`3012215` and `3006571`), avoiding the `by Manual count` variants and noting the gap for a synovial-fluid-specific `Polymorphonuclear cells/100 leukocytes` concept. Row 387 (`pölyerittely,ige:vat(s-)`) matched `House dust IgE Ab [Units/volume] in Serum` (`3021147`) on specimen, unit (`u/ml`), and `0.35` cutoff, with minor ambiguity around whether `pölyerittely` refers to a house dust allergen mix. For rows 388 and 389 (`s-ch100al`), no LOINC concept captured `CH100` alternative pathway without adding `AH50` and `by Immunoassay`, so SNOMED concepts (`37174451` for the `%` row and `37173177` for the unitless row) were selected.

#### Group 78

Both rows in group 78 could be mapped cleanly to `in_target` LOINC concepts matching Finnish SI units (`mmol/L`). Row 392 (`fp-triglyseriditplasmasta`) has strong evidence across name, unit, and deciles (`0.5` to `2.07 mmol/L`) supporting `3048773` (`Triglyceride [Moles/volume] in Serum or Plasma --fasting`), despite that concept having a zero `record_count` in the OHDSI network summary compared to the non-fasting concept `3025839`. Row 393 (`kolesteroli,highdensitylipoproteiinit,plasmasta`) has `evidence_level` `name` with 100% missing values and no unit, so its mapping to `3023602` (`[Moles/volume]`) relies on standard Finnish SI reporting practice and carries `medium` certainty.

#### Group 79

All 5 rows in group 79 could be mapped cleanly to `in_target` LOINC concepts. For `paastoseeruminkalsium-ioni.aktuaali` (row 394), the code specifies fasting (`paasto`) and actual/non-pH-adjusted (`aktuaali`) ionized calcium, so `3021347` (`Calcium.ionized [Moles/volume] in Serum or Plasma`) was chosen over the pH 7.4-adjusted candidate (`3016431`), though no `--fasting` ionized calcium concept was present in the candidate list. For `perusterveyspakettikol` (row 395), the code reflects a local package/panel prefix (`perusterveyspaketti`) attached to a single cholesterol result, and the numeric distribution confirmed total cholesterol. Rows 396–398 had explicit specimen (`seerumista`) and method (`laskettu`) terms in their names matching the retrieved LOINC concepts directly.

#### Group 80

All three rows in group 80 could be mapped to standard in-target LOINC concepts. Row 399 (`3939b-fidd-o`, `pikatesti`) carried numeric values (`value_missing_p` 0) and `mg/l` units, so it mapped to `42870366` (`by Rapid immunoassay` in `Blood`) rather than a qualitative `[Presence]` concept despite the `-o` suffix; the earlier guess missed the `pikatesti` rapid method qualifier. Rows 400 and 401 (`p-fidd`, plasma) mapped to `3051714` (`Fibrin D-dimer FEU [Mass/volume] in Platelet poor plasma`) rather than DDU or method-qualified candidates because the `[0.1,0.5]` reference range aligns with the standard 0.5 mg/l FEU cutoff, though `TEST_NAME` itself does not specify FEU vs DDU. Note that for row 401 (`evidence_level` = `name`, `value_missing_p` = 100), `reference_ranges` still provided strong quantitative confirmation.

#### Group 81

All 5 rows in group 81 could be mapped cleanly from the candidate pool. Rows 402, 404, and 405 have strong agreement across name, unit, and numeric values (and reference ranges for row 404). Row 406 has no unit or values, but the local code explicitly specifies mass concentration via `,massa`, making `Creatine kinase.MB [Mass/volume] in Serum or Plasma` clear at medium certainty. Row 403 (`fp-renin-m` without unit or values) was mapped to `Renin [Units/volume] in Plasma --supine` with low certainty and mass/activity alternatives noted because the extract lacks unit/value evidence. Note that `fp-renin-m` also specifies fasting (`fP-`), and LOINC does not have a combined `--fasting` and `--supine` renin concept in the candidate list.

#### Group 82

All 8 rows in group 82 could be mapped to in-target LOINC concepts. Seven rows are point-of-care (`-vt`, vieritutkimus) hemoglobin (`ab-hb-vt`, `b-hb-vt`, `vb-hb-vt`) and creatinine (`p-krea-vt`) tests where the specimen prefixes (`ab-`, `b-`, `vb-`, `p-`) and units/deciles cleanly identified the methodless LOINC concepts (`3002173`, `3000963`, `3004119`, `3020564`). Row 409 (`b-hb-vt` without unit or values) was mapped with `medium` certainty using standard Finnish g/L reporting. For row 410 (`b-hlakeli`, celiac HLA disease-association DNA test), the earlier pass guessed `HLA-DQ2 and HLA-DQ8 [Interpretation] in Blood by Molecular genetics method`, which was not present in the candidate list; the closest available concept is `3046992` (`HLA-DQ2 and HLA-DQ8 [Interpretation]`), which lacks the Blood specimen and Molecular genetics method, while `36660223` (`HLA-DQA1 and HLA-DQB1 typing panel - Blood or Tissue by Molecular genetics method`) is a panel rather than a single interpretation.

#### Group 83

All 7 rows in group 83 could be mapped to in-target LOINC concepts. Six rows (415-418, 420, 421) are C-reactive protein tests: rows 416, 417, and 420 have explicit units and map cleanly to `3020460` (`C reactive protein [Mass/volume] in Serum or Plasma`), while rows 418 and 421 lack `UNIT` in the extract but have quantitative reference ranges (`[,4.08]` and `[0,9.79]`) confirming `mg/l` mass concentration (mapped with medium certainty). Note that row 416 has a fasting serum prefix (`fs`), and the candidate list lacked a `--fasting` CRP concept, so the plain serum/plasma concept was chosen per rules. Row 415 (`c-reaktiivinenproteiini,vieritutkimus`) has no stated specimen and specifies point-of-care testing (`vieritutkimus`), mapped to `1469985` (`... in Serum, Plasma or Blood by Rapid immunoassay`) with `1091617` and `3020460` noted as alternatives because POC CRP does not strictly guarantee immunoassay. Row 419 (`pt-fvspio`, flow-volume spirometry without statement) mapped to `21493451` (`Spirometry panel`) with `3000492` (`Spirometry study`) as an alternative.

#### Group 84

All 6 rows in group 84 mapped cleanly to in-target LOINC concepts: rows 422-425 (`p-bil-kj` and `s-bil-kj`, conjugated bilirubin) mapped to `3005772` (`Bilirubin.conjugated [Moles/volume] in Serum or Plasma`), and rows 426-427 (`s-tymidk`, thymidine kinase) mapped to `3045066` (`Thymidine kinase [Enzymatic activity/volume] in Serum`). The earlier guesses matched the exact right LOINC concepts and no candidate gaps were found. Rows 423, 425, and 427 lacked `UNIT` and `value_deciles` (`evidence_level` = `name`), so they were rated `medium` certainty even though their `reference_ranges` (`[0,5]` and `[,8]`) strongly confirmed `umol/L` and `U/L` respectively.

#### Group 85

All 9 rows in group 85 could be mapped to in-target LOINC concepts. Rows with units and values (`hemoglobiini,pikatesti,veri`, `p-aptt`, `s-pinp`) mapped with high certainty, and their unitless counterparts (`430`, `432`, `434`, `436`) could still be anchored using `value_deciles` or `reference_ranges`. Two gaps and ambiguities stood out: first, for `b-hb-ief` (`428`), no LOINC concept with `by Isoelectric focusing` appeared in the candidates, requiring a fallback to `by Electrophoresis` (`3053000`); second, for `tromboplastiiniaika,inr-tulostus` (`435`, `436`), the earlier guess assumed `Plasma` even though the local name states no specimen, whereas `INR in Platelet poor plasma or blood by Coagulation assay` (`3042605`) better reflects the unspecified specimen while leaving plasma (`3022217`) and whole blood (`3032080`) as plausible alternatives.

#### Group 86

Both rows (437 and 438) are clearly identifiable from their full Finnish test names as serum nuclear ribonucleoprotein (RNP) antibodies and map cleanly to `3006999` (`Ribonucleoprotein extractable nuclear Ab [Units/volume] in Serum`), avoiding the method-qualified immunoassay/immunofluorescence candidates (`3038792`, `3018114`) because no method is stated. Neither row carries a `UNIT` or numeric values (`value_missing_p` = 100), so certainty cannot be `high`: row 437 has a numeric reference range (`AF[,5]`) that supports `[Units/volume]`, whereas row 438 has no supporting unit or range evidence at all (and its `TEST_NAME` is slightly truncated at the end). The candidate pool lacked a `[Presence]` concept for RNP Ab, though neither code carries the `-O` qualitative suffix.

#### Group 87

All 6 rows in group 87 could be mapped to in-target LOINC concepts: `p-prostataspesifinenantigeeni,suhde` (439, 440) mapped to `3001784` (Free/Total PSA in %), `p-ps-agv` (441, 442) mapped to `3026591` (Protein S Free Ag [Units/volume] in Platelet poor plasma by Immunoassay), and `plasmaproteiinia,raskauteenliittyvä` / `s-plasmaproteiinia,raskauteenliittyvä` (443, 444) mapped to `3021584` (PAPP-A [Units/volume] in Serum or Plasma). Even where units were missing (440, 442), reference ranges and value distributions clearly fixed the scale. Note for `p-ps-agv` (441, 442) that `%` of normal plasma is conventionally represented as `[Units/volume]` with `target_unit` `10*3.[arb'U]/L` (so unit harmonization will need scaling), and LOINC specifies `Platelet poor plasma` and `by Immunoassay` whereas the local code only specifies `P-` and `Ag`. The earlier guesses pointed to the right concepts in all cases.

#### Group 88

All four rows in group 88 (`u-osmoie` and `u-osmole`) clearly map to LOINC `3026782` (`Osmolality of Urine`, `in_target = TRUE`, `target_unit = mmol/kg`). Both code strings appear to be local spelling/OCR variants of the Finnish national code `U-Osmol` (which explains why `LongName` and `analyte_meaning` were empty), yet the `u-` prefix, the `mosm/kgh2o` unit (rows 445, 447), the value deciles (~280-940), and the reference ranges (~150-900) unambiguously confirm urine osmolality. The candidate list contained the exact needed LOINC concept at the top, and the earlier guess (`Osmolality in Urine`) found the right neighbourhood.

#### Group 89

Group 89 contained a single row (`f-yersvi`, `F -Yersinia, viljely`), which mapped cleanly to `3014765` (`Yersinia sp identified in Stool by Organism specific culture`, `in_target` = TRUE, 11,640 records). Although `loinc_name_guess` used `[Presence]` instead of `identified`, the semantic search still surfaced the standard LOINC organism-specific culture concept at the top of the candidate list.

#### Group 90

All 11 rows in group 90 were mapped cleanly to in-target LOINC concepts (`3013115`, `3006504`, `3026725`, `42870325`). Even rows with `evidence_level` = `name` (`451`, `453`, `455`, `460`) still carried `reference_ranges` that confirmed the expected unit scale (`10*9/L`, `%`, and `nmol/l`). For `eosin` (`452`, `453`), the specimen is not written in `TEST_NAME`, so `Eosinophils/Leukocytes in Blood` was chosen from the 1-6% reference ranges with `in Specimen` (`3002272`) noted as an alternative. For `s-hepsid` (`458`-`460`), the Finnish name `S -Hepsidiini` does not state `25 amino acid peptide`, but `42870325` is the standard LOINC molar concept for bioactive serum hepcidin and no generic `Hepcidin [Moles/volume]` concept exists; row `458` also shows `mmol/l` (likely a source-system entry error for `nmol/l`).

#### Group 91

All five rows in group 91 (covering `s-bupre`, `u-bupre-o`, and `u-buprect`) were mapped to well-populated, `in_target` LOINC concepts. The candidate list was comprehensive for buprenorphine in serum and urine, and the earlier pass's guesses aligned well with the code evidence. The only uncertainties were rows lacking units or values (`row_id` 463 for `s-bupre` without unit, and `row_id` 465 for `u-buprect` which lacks a `-O` suffix though `value_missing_p` of 100 and `N`/`A` flags support `[Presence]`).

#### Group 92

All three rows in group 92 (466, 467, 468) represent CSF amyloid beta 42 peptide mass concentration and map cleanly with high certainty to 3042810 (`Amyloid beta 42 peptide [Mass/volume] in Cerebral spinal fluid`), which is in_target with target_unit `ng/L`. Row 467 lacks a recorded unit, but its value deciles (302-1095) and reference ranges (~594-599) confirm the ng/L mass concentration scale; row 468 lacks LongName and value deciles (n=13), but its spelled-out TEST_NAME (`li-beeta-amyloidi42proteiini,likvor`) and unit (`ng/l`) unambiguously identify the same concept. The earlier pass's guess matched the exact LOINC concept and the candidate list was complete with no gaps.

#### Group 93

All five rows in group 93 were mapped to `3009035` (`Cobalamin (Vitamin B12) [Moles/volume] in Serum or Plasma`), which is in-target with matching `pmol/L` target unit. Rows 469, 471, and 473 have strong agreement across name, `pmol/l` unit, and reference ranges/values (for row 473, the `(ko)` suffix indicating total/kokonais B12 is confirmed by the 146-667 pmol/l reference range rather than active holotranscobalamin). Rows 470 and 472 lack units and value distributions (`evidence_level` = `name`), so their property relies on Finnish SI convention with `[Mass/volume]` (`3000593`) noted as an alternative. The candidate list was complete and well-targeted by the earlier guesses.

#### Group 94

All 6 rows in group 94 could be mapped to `in_target` LOINC concepts. Rows 478-479 (`u-albkre`) mapped cleanly to `3020682` (`Albumin/Creatinine [Ratio] in Urine`), where `target_unit` `g/mol` matches Finnish `mg/mmol` (1 g/mol = 1 mg/mmol) and distinguishes it from `[Mass Ratio]` (`3034485`, `/10*3`) and `[Molar ratio]` (`3002812`, `/10*3`). Rows 476-477 (`nu-albkre`) also mapped to `3020682` with medium certainty because no `Overnight Urine` candidate was present in the pool despite the `nu-` prefix and overnight urine guess. Rows 474-475 (`b12-vitamiini,transkobalamiiniii:eens`, truncated Finnish for vitamin B12 bound to transcobalamin II) mapped to `43054903` (`Holo-transcobalamin II [Moles/volume] in Serum`), with reduced certainty because the truncated name omits the specimen and row 475 lacks both unit and values.

#### Group 95

All three rows in group 95 (`b-igh-d`, `bm-igh-d`, `ts-igh-d`) were mapped to `in_target` LOINC concepts (`3017312` for blood and tissue, `40763629` for bone marrow). Although the earlier pass guessed `IGH gene rearrangement`, LOINC encodes immunoglobulin heavy chain gene rearrangements under the component `HC gene rearrangements` (distinguishing them from `IGH` FISH concepts like `21492159`, which have the wrong method for a `-d` DNA test, and from `IGH mutation status` `648406`). The semantic search successfully surfaced the `HC gene rearrangements` concepts despite the `IGH` vs `HC` naming difference.

#### Group 96

All 6 rows in group 96 were mapped cleanly to standard `in_target` LOINC concepts (`3028026` for serum/plasma/unspecified IgM and `3006706` for CSF IgM). The candidate list covered both specimens and the relevant mass concentration property well, and the earlier pass's guesses were accurate. The only minor ambiguities were row `483` (`igm`, which lacks a specimen prefix, though `g/l` strongly indicates serum/plasma) and row `486` (`p-igm` with missing unit and values, though its reference ranges match standard `g/l` mass concentration).

#### Group 97

All six rows in group 97 were cleanly mapped to in-target LOINC concepts (`3009385` for CSF `li-b2miglo`, `3013201` for serum `s-b2miglo`, and `3018081` for urine `u-b2miglo`). Rows 489, 490, 492, and 493 have explicit mass/volume units (`mg/l` or `ug/l`), and row 491 has value deciles and reference ranges that unambiguously match `mg/l`. Only row 494 (`u-b2miglo` with `evidence_level` `name` and 100% missing values) lacked unit and value evidence, so it was mapped with medium certainty to the standard mass concentration concept with `3036303` (`[Moles/volume]`) noted as an alternative. The candidate list had full coverage for all specimens and properties, and the earlier pass guesses aligned well with the underlying Finnish national codes.

#### Group 98

All five rows in group 98 could be mapped to standard in-target LOINC concepts: row 495 (`b-hba1c` in `%`) to `3004410`, rows 496-498 (`b-hba1c` and `cb-hba1c` in `mmol/mol` or with IFCC reference ranges 20-42) to `40762352` (`by IFCC protocol`), and row 499 (`vb-methemoglobiini` in `%`) to `3024889`. Two data/vocabulary gaps stand out: (1) no `Capillary blood` HbA1c candidate was present for `cb-hba1c` (row 498), requiring generalization to `in Blood`; (2) `40762352` (LOINC 59261-8, IFCC `mmol/mol`) carries `target_unit = %` in the candidate table, which requires IFCC-to-NGSP conversion during ETL harmonization. Additionally, row 495 had anomalous adult reference ranges (`AF[10.06,19.64]`, `AM[6.82,12.35]`) despite clear `%` deciles (`5.3-8.5`), and row 497 had `evidence_level = name` even though `reference_ranges` (`20-41.9`) were populated and decisively identified IFCC `mmol/mol`.

#### Group 99

All 8 rows in group 99 could be mapped to in-target LOINC concepts: `p-kysc` (rows 502, 503) and `s-kysc` (rows 506, 507) map cleanly to `3030366` (`Cystatin C [Mass/volume] in Serum or Plasma`, with row 503 lowered to medium certainty due to missing unit and values despite matching reference ranges). For `li-fostau` (rows 500, 501), the earlier guess (`Tau protein.phosphorylated [Mass/volume] in Cerebral spinal fluid`) did not retrieve an unnumbered, methodless phosphorylated tau concept, leaving `43055225` (`Phosphorylated tau 181 [Mass/volume] in Cerebral spinal fluid by Immunoassay`) as the only CSF phosphorylated tau mass concentration candidate; this fits clinical practice and the ~55-65 ng/L reference limits, though epitope 181 and the immunoassay method are not explicit in the code. For `p-pc` (rows 504, 505), the earlier guess (`Protein C [Units/volume] in Plasma`) missed that the actual unit is `%` with values ~74-154%, pointing instead to `3020287` (`Protein C actual/normal in Platelet poor plasma by Coagulation assay`); a methodless or chromogenic `actual/normal` candidate would be an even closer fit if available.

#### Group 100

All three rows in group 100 mapped cleanly to in-target LOINC concepts: row 508 (`s-osteoca` in `ug/l`) to `3028772` (`Osteocalcin [Mass/volume] in Serum or Plasma`), row 509 (`s-teofy` in `mg/l`) to `3016072` (`Theophylline [Mass/volume] in Serum or Plasma`), and row 510 (`s-teofy` in `umol/l`) to `3018851` (`Theophylline [Moles/volume] in Serum or Plasma`). For row 510, the deciles and reference ranges (`~29-103`) confirm molar concentration rather than mass concentration, and no timing qualifiers (`--trough` or `--peak`) were added since `s-teofy` specifies none. There were no missing candidates or misleading guesses in this group.

#### Group 101

All 13 rows in group 101 were mapped to `in_target` LOINC concepts. Rows 512-515 (`p-tsh`) and 517-521 (`s-tsh`) mapped cleanly to `3009201` (`Thyrotropin [Units/volume] in Serum or Plasma`), with row 520 showing a unit typo (`u/l` at `0%` share while deciles `[0.46, ..., 3.74]` are clearly `mU/l`) and rows 515 and 521 lacking units in the extract. Row 516 (`s-t4`, `nmol/l`) mapped to `3014620`. Row 511 (`p-troponiinit`) did not explicitly name high sensitivity in `TEST_NAME`, so the earlier pass guessed the plain Troponin T concept `3019800` (`target_unit` `ug/L`), whereas the `ng/l` unit, deciles `[8, 10, ..., 95]`, and reference ranges `AF[0,14.34] AM[0,14.31]` identify the high-sensitivity assay `40769783`. For rows 522-523 (`us-tsh`, Umbilical (blood) serum), no `Cord serum` LOINC concept was in the candidate list, so they were mapped to `42870560` (`Thyrotropin [Units/volume] in Cord blood`) with `Cord serum` vs `Cord blood` noted as a specimen gap.

#### Group 102

All four rows in group 102 (`hdl/kol` and `hdl/kol.`) represent the HDL-to-total cholesterol ratio and could be mapped to `3023884` (`Cholesterol in HDL/Cholesterol.total [Mass Ratio] in Serum or Plasma`). Rows 524 and 526 carry `UNIT = %` and deciles around 21-50, matching `3023884` (`target_unit = 1`, 5.1M OHDSI records); rows 525 and 527 lack units and values (`evidence_level = name`) and were mapped with `medium` certainty. The earlier pass guessed `[Molar ratio]` (`42868674`), which scored highest (0.971) but has 0 OHDSI records and `target_unit = /10*3`, whereas for cholesterol the molar and mass ratios are numerically identical and `%` is conventionally mapped to `[Mass Ratio]` in LOINC/OMOP. Note also that none of the `TEST_NAME` strings include a specimen prefix, requiring `Serum or Plasma` to be inferred from standard lipid chemistry.

#### Group 103

All four rows in group 103 share the unexplained local suffix `hoi` (likely indicating a ward or point-of-care test, `hoitoyksikkö`/`hoitaja`) and lack `LongName` entries. Both `p-lakthoi` rows (529 with `mmol/l` and 530 with deciles `0.75-2.56`) mapped cleanly with high certainty to `3014111` (`Lactate [Moles/volume] in Serum or Plasma`). Row 528 (`fl-gyn-hoi`) could only be mapped with low certainty to `3021466` (`Microscopic observation [Identifier] in Vaginal fluid by Wet preparation`) because the candidate list lacked a methodless `Microscopic observation [Identifier] in Vaginal fluid` concept, forcing selection of the least specific method. For row 531 (`pt-ekghoi`), the earlier guess `12 lead EKG panel` added an unstated `12 lead` qualifier, so the plainer `3013512` (`EKG study`) was chosen instead with `3044889` kept as an alternative.

#### Group 104

All 7 rows in group 104 were mapped to in-target LOINC concepts (`3036481` for serum/plasma cortisol in nmol/L and `3039429` for salivary cortisol in nmol/L). Two gaps stood out: (1) for row 532 (`fs-korsol`, fasting serum cortisol in `nmol/l`), no fasting `[Moles/volume]` candidate existed in the candidate pool (only `[Mass/volume] ... --pre 12 hour fast`, `3024231`, was retrieved), forcing fallback to the non-fasting concept `3036481`; (2) rows 534 and 536 are labeled `evidence_level` `name` because both unit and numeric values are missing, yet they carry informative `reference_ranges` (`~138-650`) that confirm `[Moles/volume]` over `[Mass/volume]`.

#### Group 105

All 6 rows in Group 105 were mapped cleanly to in-target LOINC concepts (`3017181`, `3027653`, and `3008402`). The candidate list contained all exact component, property, and specimen matches without needing to fall back to out-of-target or non-LOINC concepts. The two rows missing units (`542` `p-mypa` and `544` `s-meoh`) were mapped to the standard Finnish reporting properties (`[Mass/volume]` for mycophenolate and `[Moles/volume]` for methanol) with `medium` certainty and appropriate alternatives noted; note that `3008402` has `record_count` 0 in the reference network despite being the exact SI LOINC match for serum methanol.

#### Group 106

All 6 rows in group 106 were mapped to `in_target` LOINC concepts. The group consists of Finnish leukocyte differential codes (`diffi`, `kdiffi`, `diffi-kd`, `konediffi`) where `k`, `-kd`, and `kone` denote automated differential counting (`koneellinen diffi`), while `b-diffi,l-eos` (row 545) lacked an automated qualifier and was mapped to the method-unspecified concept `3006504`. Row 546 (`b-diffi-kd`) was mapped to `Auto Differential panel - Blood` (`40760142`), though that concept has `record_count` 0 in the network and no `LongName` was present to independently confirm `-kd`. Row 548 (`b-kdiffi,mono` with missing unit/values) was mapped to the percentage concept (`3011948`) with medium certainty, as no absolute count concept for monocytes (`Monocytes [#/volume] in Blood by Automated count`) was present in the candidate list. Rows 549 and 550 (`konediffi,lym` and `konediffi,neuttot`) lacked an explicit `b-` prefix in `TEST_NAME`, so the Blood specimen is inferred from the `konediffi` hematology analyzer context and typical peripheral blood value distributions.

#### Group 107

All 11 rows in group 107 (potassium tests across arterial blood, capillary blood, plasma, serum, spot urine, and 24-hour urine) could be mapped to in-target LOINC concepts. The only gap in the candidate list is a `--fasting` variant for `fp-k` (row 555), which was mapped to the plain `Potassium [Moles/volume] in Serum or Plasma` (`3023103`) with `medium` certainty. Rows missing units (`554`, `557`, `559`, `561`) were still clearly disambiguated by their numeric deciles and/or reference ranges, notably `du-k` (row 554) where the 60-90 reference range confirmed 24-hour excretion (`Moles/time`) rather than concentration (`Moles/volume`).

#### Group 108

All 12 rows in group 108 (calcium across 24-hour urine, spot urine, plasma/serum, and fasting plasma/serum) were mapped to in-target LOINC concepts. Two notable gaps/issues appeared: first, rows 565-567 (`fp-ca` and `fs-ca`) represent fasting plasma/serum calcium, for which no `--fasting` Serum or Plasma concept exists in the candidate list (or standard LOINC), requiring fallback to plain `3015377` (`Calcium [Moles/volume] in Serum or Plasma`). Second, row 570 (`s-ca` with `g/l`, `n=13`, 0% `unit_share`, no values) was mapped to `3006906` (`Calcium [Mass/volume] in Serum or Plasma`) per the `name+unit` rule, though `g/l` may be a source-system unit error for `mmol/l`. Rows 564, 566, and 569 lacked `UNIT` and numeric values (`evidence_level` = `name`), but their reference ranges still aligned with Finnish SI conventions.

#### Group 109

Both rows in group 109 (`s-li`, `S -Litium`) mapped cleanly to `3024666` (`Lithium [Moles/volume] in Serum or Plasma`). Row 574 has full `name+unit+values` evidence (`mmol/l`, deciles 0.4–1.0, reference range 0.5–1.2), giving high certainty. Row 575 lacks a unit and numeric values (`evidence_level` = `name`), so certainty is graded `medium`, though its reference ranges (`0.49–1.2`) and `L` abnormality flags still point clearly to quantitative `[Moles/volume]` rather than `[Mass/volume]`. The candidate list included the exact target concept with high `record_count`, and the earlier guess matched the correct concept without misleading qualifications such as `--trough`.

#### Group 110

All 11 rows in group 110 (sodium/natrium across capillary blood, 24-hour urine, fasting plasma, plasma, serum, and spot urine) were mapped to in-target LOINC concepts (`3038702`, `3002079`, `3019550`, `3003181`). The only vocabulary/candidate gap was for `fp-na` (rows 579 and 580): the earlier pass guessed `Sodium [Moles/volume] in Serum or Plasma --fasting`, which is not in the candidate list (and likely not a standard LOINC concept), so both rows fell back to the plain `Sodium [Moles/volume] in Serum or Plasma` (`3019550`) with lowered certainty. For row 577 (`du-na`), the raw unit `mmol` was appropriately harmonized to `mmol/24h` matching the `[Moles/time]` concept, and for rows 582, 584, and 586 without units, reference ranges and value deciles clearly confirmed `mmol/l`.

#### Group 111

All 5 rows in group 111 (`b-everoli`, `b-tacro`, and `b-trombos`) were mapped cleanly to `in_target` LOINC concepts matching their specimen, property, and lack of stated method or timing qualifiers. No concepts were missing from the candidate list, and the earlier pass's guesses matched the appropriate methodless, non-trough blood concepts. Rows 588 and 590 had `evidence_level` `name` due to missing units, though row 590 still carried `reference_ranges` (`[5,15]`) supporting `ug/l`; lowering certainty to `medium` reflects the missing unit data.

#### Group 112

All five rows in group 112 could be mapped cleanly to `in_target = TRUE` LOINC concepts.

- **Urine volumes (`cu-tilavu`, `du-tilavu`)**: For `593` (`du-tilavu`, `ml`), the values (1200–3200 ml) confirmed `Volume of 24 hour Urine` (`3012565`) over `Volume [Flow] of 24 hour Urine` (`3017768`). Row `594` (`du-tilavu` without unit/values) received the same concept at `medium` certainty. For `592` (`cu-tilavu`, `ml`), `Volume in Urine collected for unspecified duration` (`3004775`) specifically captures the `cU` (collected urine) prefix, whereas `loinc_name_guess` (`Volume [Volume] in Urine`) overlooked the collection qualifier.
- **Thyroglobulin antibodies (`s-tygl-va`)**: Both `595` (`u/ml`) and `596` (no unit, 99.67% missing values, ref range `<40`) mapped to `Thyroglobulin Ab [Units/volume] in Serum or Plasma` (`3025547`), which has the highest network usage (1.4M records) and avoids inventing an unstated IgG subclass or assay method. Note that `596` has quantitative reference ranges despite missing numeric values in the extract, reinforcing the need not to confuse missing values with a qualitative test.

#### Group 113

All four rows in group 113 could be mapped. Row 597 (`fp-kolhdl`) had strong unit and value support for HDL cholesterol in mmol/L, though the candidate list lacked a `--fasting` HDL concept so it mapped to the plain concept `3023602`. Rows 598 and 599 (`koivu`) were supported by `u/ml` (row 598) and the classic `0.35` IgE cutoff and deciles (row 599), mapping to `Silver Birch IgE Ab [Units/volume] in Serum` (`3027300`), though the bare Finnish name leaves IgE, specimen, and birch species implicit. Row 600 (`s-kipa`) lacked `LongName`, `UNIT`, and numeric values (`value_missing_p` = 100); it fits a local thyroid panel order (`Free T4 and TSH panel - Serum or Plasma`, `3001019`), which was retrieved directly by the earlier pass's guess, but remains low certainty without a national `LongName` definition.


## group-size-10

### 2_GuessLoincName

#### Group 1

In this group, rows 2, 3, 4, 6, and 7 have `evidence_level` = `name` with `value_missing_p` = 100 and no units, while rows 2, 3, and 4 carry only `N`/`A` flags in `test_outcome`. Because Finnish SS-A/Ro, Ro52, Ro60, and SS-B/La autoantibody tests can be reported either quantitatively (e.g., U/ml, as seen in the minor shares of rows 1 and 5) or qualitatively/ordinally (statement/titer/presence), the missing values and units leave the LOINC property (`[Units/volume]` vs. `[Presence]` vs. `[Titer]`) ambiguous, as well as the immunoglobulin class (total `Ab` vs. `IgG Ab`) and method (e.g., Immunoassay vs. Immunoblot). Also, row 7 spells out the specimen in Finnish (`seerumista`) rather than using an `s-` prefix, so `prefix_meaning` is empty. Having the actual non-numeric text results (e.g., positive/negative or statement codes) or knowing whether an immunoblot vs. ELISA/FEIA was used would resolve the property and method ambiguity.

#### Group 2

In row 9 (s-ihotab, evidence_level=name), 99.02% of records lack a numeric value while the reference range AF[0,10] AM[0,10] and H[26] flags point to a titer cutoff (likely non-numeric strings such as '<10' or 'neg' in Kanta), leaving ambiguity between [Titer] and [Presence]; omitting the property brackets allows the search to retrieve both. For s-ihotab, LOINC may phrase the component as 'Basement membrane zone Ab' or 'Skin basement membrane Ab' rather than translating 'epiteelin' literally. For s-ranao3e (rows 10-11), LOINC allergen component naming varies between common name ('Cashew nut'), taxonomic name ('Anacardium occidentale'), and allergen code ('Ana o 3'), and row 11's deciles ([0, ..., 0.01]) are too near zero to determine the unit from magnitude alone without relying on the allergen-specific IgE convention ([Units/volume]).

#### Group 3

In this group all codes had official Finnish LongName values, which made identifying the analytes straightforward, including WHO/IUIS allergen codes (e3, t2, f44, f218). Main ambiguities were: (1) missing units paired with high value_missing_p (95-100%) on rows 13, 15, 17, 18, 21, and 23—for allergen IgE tests [Units/volume] is standard, whereas s-legiabm (row 18) has no unit, value deciles, or reference range so it could be [Units/volume], [Titer], or [Presence]; (2) species specificity in Borrelia (row 12-15) and Legionella (row 18), since Finnish LongNames omit the species while LOINC distinguishes e.g. Borrelia burgdorferi vs Borrelia sp and Legionella pneumophila vs Legionella sp; and (3) allergen naming nuances in LOINC (e.g. alder t2 may be listed as Alder or Grey alder, paprika f218 as Paprika or Bell/Sweet pepper). Including the allergen code directly in the query or normalizing Finnish antibody units (such as au/ml vs u/ml and missing unit rows with reference ranges like AF[,3] in row 13) helps narrow candidate selection in the next step.

#### Group 4

All 14 rows in this group are specific immunoglobulin tests with matched national LongNames, so component identification was straightforward. Two systematic data patterns stood out: first, rows 34 (s-kardabm) and 39 (s-ttgaba) are tagged as evidence_level=name even though they carry numeric reference_ranges ([0,26.6] and [0,7]) that confirm quantitative reporting; incorporating reference_ranges presence into evidence_level would make that signal explicit. Second, several distinct arbitrary unit strings map to the same LOINC property [Units/volume] (u/ml, au/ml, eliau/ml, and allergen IgE u/ml representing kU/l with a 0.35 cutoff), whereas s-chpnabg splits genuinely into [Titer] (row 32) and [Units/volume] (rows 31 and 33). The main ambiguity is row 26 (li-chpnabg), which has no unit, values, or reference range, leaving [Titer], [Units/volume], and [Presence] all plausible in CSF.

#### Group 5

This group consists entirely of viral serology codes (`li-hsv2abg`, `li-hsvab`, `s-dengab`, `s-hivab`, `s-hsvab`, `s-infbab`) where five of the six rows have `evidence_level` = `name` (`value_missing_p` = 100, no `MEASUREMENT_UNIT`, and no `reference_ranges`). Without units or numeric deciles, it is impossible to distinguish whether these antibody tests are reported as qualitative `[Presence]`, `[Titer]` (e.g., complement fixation or hemagglutination inhibition for `s-infbab`), `[Units/volume]` (enzyme immunoassay units), or index `[Ratio]`, so the property brackets were omitted on rows 40-42 and 44-45 to avoid biasing retrieval. Even in row 43 (`s-hivab`), the unit is blank while the deciles (`0.067` to `0.091`) indicate an automated immunoassay signal-to-cutoff ratio (S/CO), which in LOINC could correspond either to a `[Ratio]` term or to a qualitative `[Presence]` screening test whose raw index value was stored numerically. Having the qualitative text results or laboratory method notes (e.g., EIA vs. CFT) would resolve the scale and property ambiguities across these serologies.

#### Group 6

In this group, rows 46–49 lacked both units and numeric values (`value_missing_p = 100`), making it impossible to distinguish whether they are reported qualitatively (`[Presence]`), as titers (`[Titer]`), or quantitatively (`[Units/volume]`), so omitting the property brackets keeps the search broad across LOINC scales. Row 51 (`s-toxoabg`) shows an interesting data pattern: `value_missing_p` is 98.71%, yet the 1.29% of records with numeric values fall between 3.1 and 69 while the reference range upper bound is 1.6, indicating that negative results are likely reported as text without numbers while positive results carry quantitative IU/ml values. Rows 52–53 (`s-tuma,vasta-aineet`) were unmapped in `LongName` and `analyte_meaning` due to the non-standard local formatting with a comma, requiring recognition of the Finnish word `tuma` (cell nucleus) for antinuclear antibodies (`Nuclear Ab`); row 53 also carries a numeric reference range around `0–340` despite 100% missing numeric values and no unit, likely reflecting a titer cutoff (e.g., 1:320) stored alongside qualitative text results.

#### Group 7

In group 7, all codes are long-form Finnish antibody names (`...,vasta-aineet`) rather than standard national short codes, so `LongName` and `analyte_meaning` are empty throughout. Rows 58-60 lack a specimen prefix (`s-`) as well as units and numeric values, making it necessary to assume `Serum` as the default specimen for serology and autoantibody tests. For row 57, numeric `reference_ranges` (`[0,28.17]`, `[0,22.25]`) indicate a quantitative assay despite 100% missing values and no unit, whereas row 58 (`sentromeeri(cnpb),vasta-aineet`) could be either quantitative (`[Units/volume]`) or qualitative (`[Presence]`), so leaving the property bracket out keeps the search open to both. Including `test_outcome` and `reference_ranges` even when `value_missing_p` is 100 was helpful, though distinguishing `IU/mL` vs `U/mL` (rows 55 vs 56) in LOINC remains ambiguous because LOINC maps both to `[Units/volume]`.

#### Group 8

All three codes are legacy local OGTT (oral glucose tolerance test) glucose time-point abbreviations lacking a specimen prefix (no P-, S-, or B- prefix) and lacking LongName/reference_ranges metadata. Because Finnish laboratories overwhelmingly run OGTT glucose on plasma (or serum/plasma, with capillary blood sometimes used at point-of-care), Serum or Plasma was chosen as the default LOINC system; however, 0mgluk-r1 (values 5.4-7.0 mmol/l, N[56]) could also represent capillary blood or a fasting glucose term depending on the originating site's protocol, and LOINC separates baseline OGTT glucose (--baseline) from generic fasting glucose (Fasting glucose). Knowing the specimen type or test panel context (e.g., whether 0mgluk-r1 and 120mgluk came from the same Pt-Gluk-R1 order) would remove the remaining Serum or Plasma vs Blood ambiguity.

#### Group 9

Both codes are non-standard local names for a 0-minute (baseline) glucose measurement in a tolerance/challenge test and lack LongName and analyte_meaning metadata. In row 64 (glukras-0), the specimen prefix is omitted, though the value deciles (4.6 to 6.3 mmol/l) align with routine serum/plasma fasting/baseline glucose. In row 65 (p-gluk-vt/0m), the meaning of the local qualifier 'vt' is unclear without seeing sibling timepoints (such as 60m or 120m) or local protocol text, and there are no numeric values to cross-check. There is also natural LOINC overlap between '--baseline' and '--fasting' for a pre-dose 0-minute OGTT sample, and whether 'p-' should remain 'Serum or Plasma' rather than narrow 'Plasma'.

#### Group 10

All rows in group 10 represent oral glucose tolerance test (OGTT) time points (0, 60, and 120 minutes) without official LongName or analyte_meaning entries. A key ambiguity is whether the 0-minute codes with the fasting prefix (fp-gluk0, fp-glukgr0) should map to LOINC's OGTT --baseline concept or to Fasting glucose, as both are used in practice for the pre-dose OGTT draw; the next selection step should verify whether the target LOINC catalog distinguishes --baseline from --fasting or --pre dose glucose. Another code-specific nuance is fp-glukgr0, where 'gr' indicates gestational diabetes screening (gravidarum), which is a clinical context rather than a distinct LOINC analyte or system. Row 69 (gluk0) lacks a specimen prefix, though its reference-consistent deciles (4.6 to 6.7 mmol/l) support Serum or Plasma, and row 74 (p-gluk60) lacks both unit and values but follows standard Finnish plasma glucose reporting in Moles/volume.

#### Group 11

In this glucose group, the automated suffix decoder misclassified `-p` in `fp-gluk-p` and `p-gluk-p` as `Upright (standing)`, which is a postural suffix used for analytes like renin or aldosterone rather than glucose; here `-p` likely stands for `pikatesti` (point-of-care) or `paasto` (fasting), and the reference range `[4, 6.1]` in `fp-gluk-p` confirms standard fasting plasma glucose. Similarly, `fp-gluk-2`, `p-gluk-2`, and the truncated `p-gluk(2` represent 2-hour post-glucose-load (OGTT) measurements as confirmed by the `[0, 7.8]` and `[4, 8.6]` reference limits, while `cb-glukr` and `p-gluk,tk` carry undecoded local qualifiers (`r` and `,tk`) and `p-gluk:` has a trailing punctuation artifact. Restricting posture suffix decoding by analyte family or checking local lab dictionaries for `,tk`, `-p`, and `r` on glucose codes would reduce ambiguity around point-of-care versus standard laboratory assays.

#### Group 12

This group consists entirely of local point-of-care (POCT) codes (`-p`, `-pt`, `poc`, `vt` for *pikatesti*/*vieritesti*, and `,tk` for *terveyskeskus*), none of which matched `LongName` or `analyte_meaning`. A notable pitfall was the `suffix_meaning` decoder misinterpreting `-p` in `b-hb-p` (rows 87-88) as "Upright (standing)" from the national `-P` suffix rather than *pikatesti*. In rows 94 (`b-vthba1c`) and 95 (`p-tnt-poc`), both `UNIT` and numeric values are completely missing (`value_missing_p` = 100), leaving ambiguity between NGSP (`%`) and IFCC (`mmol/mol`) HbA1c for row 94 and between quantitative `[Mass/volume]` and qualitative/high-sensitivity cardiac troponin T for row 95. Recognizing local POCT markers (`vt`, `poc`, `-pt`, `-p`) when resolving `analyte_meaning` would reduce unannotated rows in similar groups.

#### Group 13

Several rows in this group had empty LongName and analyte_meaning fields despite recognizable Finnish lab mnemonics, requiring manual decoding. First, `alfa-2-glo` and `alfa1-glob` lack specimen prefixes (`S-` or `P-`), though protein electrophoresis fractions are routinely measured in serum or plasma. Second, `li-borabmv` and `s-borabmv` use the non-obvious `mv` ending (likely Borrelia IgM antibodies, possibly with a local suffix `v` for vasta-aineet or a specific assay such as VlsE/repertoire); having the national or local LongName would disambiguate whether `mv` specifies IgM alone or a combined IgM/IgG or VlsE target. Third, `b-b-cd19` (row 99) has an empty unit and `evidence_level` marked as `name`, yet its reference range (`80-616`) suggests cells/uL (`10^6/L`) rather than the `10^9/L` seen in row 98 (`0.01-0.47`), illustrating how un-united rows can still carry hidden scale differences in `reference_ranges`. Finally, `p-b12-bc` shows values (`48-119 pmol/l`) that are notably low for classic unsaturated B12 binding capacity and closer to holotranscobalamin (`P-B12-TC2`), so confirming whether local `BC` codes ever denote active B12 rather than binding capacity would prevent mis-mapping.

#### Group 14

In this group, none of the rows had `LongName` or `analyte_meaning` populated, so interpretation relied heavily on Finnish laboratory abbreviations and value distributions. Two specific ambiguities arose: first, the `-vt` suffix in `p-prbnp-vt` and `vb-be-vt` represents point-of-care testing (*vieritutkimus*), which does not have a single consistent LOINC method qualifier and was left out in favor of the standard LOINC terms. Second, `s-hstesvl` appears to be a local variant of calculated free testosterone (`s-testo-vl`, *testosteroni, vapaa, laskennallinen*) given its identical `pmol/l` magnitude and decile distribution, though the `hs` prefix (possibly *herkkä* / sensitive assay or a site-specific tag) is ambiguous. For row 110 (`s-testo-vl` without a unit), the deciles (`69` to `243`) and Finnish convention support `pmol/l` (`[Moles/volume]`) rather than `pg/ml`. Populating `analyte_meaning` for local suffix variants like `-vt` and `-vl` would make decoding much faster and less error-prone.

#### Group 15

This group highlights several typical Finnish Kanta mapping challenges: (1) **Ambiguous short names resolved only by units and values**: `beeta-2` and `s-beeta-2` could easily be mistaken for beta-2-microglobulin, but `g/l` units and deciles around 2.0-5.5 g/l identify them as the Beta-2 globulin fraction from serum protein electrophoresis. (2) **Concatenated panel/component strings**: `vb-he-tase,vb-ph` combines a blood gas panel name with a single analyte code (`vb-ph`), which the numeric deciles (7.34-7.48) confirm is just venous pH. (3) **Subtest codes without specimen prefixes**: `y.pse3aba` (*Yersinia pseudotuberculosis* serotype 3 IgA antibody) lacks the `S-` prefix because it is reported as a subcomponent under a broader Yersinia serology order, and `100%` missing values leave open whether it is reported as a titer, EIA units, or qualitative presence. Having the parent order code or textual result samples for `name`-only rows like `s-hevabg` and `y.pse3aba` would remove the remaining property uncertainty.

#### Group 16

All four rows in group 16 have evidence_level=name with empty LongName, analyte_meaning, UNIT, value_deciles, and reference_ranges, leaving only the local test codes (s-anaabbl, s-enaab2, s-enaabl, s-enaabse) and value_missing_p to work with. Two specific ambiguities came up: (1) s-enaabl has value_missing_p=67.5 (below the 80% qualitative threshold) despite having evidence_level=name and no value_deciles or unit, so it is unclear whether the 32.5% numeric values are semi-quantitative blot intensities/units or an artifact, and whether LOINC models an immunoblot quantitatively; (2) local suffixes like 2 (s-enaab2) and se (s-enaabse) can represent either single screening assays or multi-antigen panels depending on the laboratory, and having sample text results (e.g. Neg/Pos vs multi-line blot strings) or the national LongName for s-enaabse and s-anaabbl would resolve panel vs single-test ambiguity immediately.

#### Group 17

All 8 rows in this group lacked both `LongName` and `analyte_meaning`, requiring full reliance on Finnish mnemonic decoding and numeric distributions. Key ambiguities: (1) `s-statabg` and `s-stchabe` use compact 4-letter genus+species abbreviations (`StAt` for *Stachybotrys atra* and `StCh` for *Stachybotrys chartarum*) paired with `AbG`/`AbE` immunoglobulin-class suffixes that the suffix parser did not recognize, and neither had units or values to confirm `[Units/volume]` vs `[Mass/volume]`; (2) `p-tsh/60` encodes a 60-minute post-TRH challenge via `/60` rather than a hyphenated suffix, which was missed by `suffix_meaning`; (3) `b-sop.koe` (`sopivuuskoe`, crossmatch) has 100% missing values and no unit, leaving whether the local system reports an interpretation or compatibility status uncertain; and (4) `s-stpn1` and `s-stpn23f` each appear twice (with `mg/l` and with empty `UNIT` plus ~60-70% missing values), though the nearly identical deciles (~0.04-8.7) strongly indicate the unitless rows share `[Mass/volume]` (`mg/l`). Expanding the suffix decoder to recognize `AbG`/`AbM`/`AbA`/`AbE` and `/60` challenge timepoints would help future groups.

#### Group 18

In this group, rows 134 (`p-uraat`) and 140 (`s-uraat`) show a classic unit-entry error (`mmol/l` at 0–1% share alongside values and reference ranges in the 155–503 range that are clearly `umol/l`); here both units still correspond to `[Moles/volume]`, so the LOINC property is unaffected, though flagging `mmol/l` vs `umol/l` mismatches automatically would help when properties differ. Row 136 (`p-uraat`) is labeled `evidence_level = name` because `value_missing_p` is 100%, yet it still carries populated `reference_ranges` (`AF[155,388.77]`, `AM[230,480]`) that confirm `[Moles/volume]`—incorporating reference-range availability into `evidence_level` would better reflect what evidence is actually present. An ambiguity arises with `fe-folaatt` (row 132), where Finnish codes attach a fasting prefix (`fE-`) to erythrocyte folate even though LOINC rarely creates `--fasting` terms for `Red Blood Cells`, and with `du-uraat` (row 131), where a 24-hour urine code without unit or values could represent either an excretion rate (`[Moles/time]`) or a concentration (`[Moles/volume]`).

#### Group 19

This group contains several local Finnish variants without LongName matches that rely heavily on Finnish lab nomenclature knowledge and reference ranges. For example, `afosmaksa2` lacks a specimen prefix and `LongName`, but the `0-12` U/L reference range confirms it is the liver isoenzyme fraction of alkaline phosphatase rather than total ALP. Similarly, `u-sakka,leuk` (row 159) has no unit recorded, yet its `0-4` reference range distinguishes microscopy per high-power field (`[#/area]`) from automated particle counting (`[#/volume]`). Ambiguities include `xxbaso`, where the `xx` prefix obscures the specimen (inferred as blood from the `0-1%` reference range and sample size), and `ab-artkaas`, which represents an arterial blood gas order/panel rather than a single measurable quantity. Providing known local mappings for legacy prefixes like `xx` or resolving concatenated codes such as `s-psa-suh,s-psa-v/t` to their national `LongName` would reduce guesswork.

#### Group 20

This group has three main issues and ambiguities: (1) Punctuation artifacts block dictionary matching — trailing dots in `p-amyl.` and `p-at3.` prevented `LongName` lookup against standard Kuntaliitto codes `P-Amyl` and `P-AT3`, and `-caio7.4` has a leading hyphen where the specimen prefix was stripped or omitted; stripping leading/trailing punctuation during preprocessing would recover `LongName` and `analyte_meaning`. (2) Missing specimen prefixes on `ca++/7.40` and `-caio7.4` leave an ambiguity between whole blood (`Blood`, typical for blood-gas analyzers) and `Serum or Plasma` (typical for core-lab chemistry), even though both share the ~1.16–1.30 mmol/l reference range; similarly, `p-at3.` in `%` maps in LOINC to `Platelet poor plasma` rather than plain `Plasma` or `Serum or Plasma`, creating tension with the rule against narrowing to `Platelet poor plasma`. (3) In row 171 (`p-caion7.4`), `evidence_level` is `name` despite `value_missing_p` being only 10.2% (likely because n=49 fell below a decile-reporting threshold), and rows 163, 169, and 173 have `evidence_level` = `name` while still carrying informative `reference_ranges` (`[1.15,1.3]` / `[1.16,1.3]`).

#### Group 21

In this group, two key ambiguities stood out: first, row 177 (`bm-tel-qr`) has an internal contradiction between its code prefix/LongName prefix (`Bm` = Bone marrow) and the Finnish text within the same `LongName` (`verestä` = from blood), and lacks units to distinguish ratio vs. copy-number/molar reporting for quantitative ETV6-RUNX1 fusion RNA. Second, row 178 (`igehevonen`) lacks a specimen prefix and `LongName`, requiring domain knowledge that `hevonen` corresponds to horse dander (allergen e3) measured as serum IgE, while rows 175 and 180 lack units (`nmol/l` vs. `ug/l`) despite appearing alongside unit-bearing sibling rows (`b-hg`, `u-hg`). Providing allergen codes or clarifying whether `bm-tel-qr` is reported as a transcript ratio would help narrow those queries.

#### Group 22

This group highlights several recurring ambiguities in Finnish legacy codes: (1) `kalium,kokoveren` (row 181) has values 39.2-49.8 mmol/l, reflecting total lysed whole-blood potassium (dominated by intracellular erythrocyte K) rather than blood-gas plasma-equivalent whole blood K (~4 mmol/l), a distinction that standard LOINC `in Blood` terms do not always separate cleanly; (2) concatenated panel-like codes such as `p-krea+gfr,pt-gfre-md` (rows 184-185) appear to hold only the eGFR component here (verified by `ml/min/173m2` and `AF[60,]`), so knowing which sub-component of a bundled code is stored in a row would prevent confusion with panels; (3) cryptic local abbreviations like `s-aspvere` (row 186, likely Aspergillus antibodies/IgE given `u/ml` values 0-0.03, though `vere` is opaque) and `ts-pad-ev` (row 189, surgical pathology with an unclear `-ev` qualifier) lack any `LongName` or `analyte_meaning`, and sample qualitative text values or local lab descriptions would resolve them with much higher confidence.

#### Group 23

In this group, `u-kreintp` has no `LongName` or `analyte_meaning` match in the national table, leaving the `intp` suffix ambiguous from the code string alone (for instance, whether it denotes interpretation, intoxication screening, or a local LIS suffix). For row 190, the `mmol/l` unit, numeric deciles (2.4 to 13.5), and female reference range (`AF[3,16.86]`) resolve the ambiguity and clearly indicate a quantitative urine creatinine concentration (`Creatinine [Moles/volume] in Urine`), ruling out a qualitative interpretation or ratio. For row 191 (`evidence_level` = `name`, `value_missing_p` = 100), there are no units or values on the row itself, so the guess relies on reading `u-` as urine and `kre` as creatinine with the ordinary Finnish concentration property, though if `intp` actually represents a qualitative or interpretive component when values are absent, a mapping lookup of local `intp` suffixes would clarify it.

#### Group 24

This group consists entirely of urea measurements across different specimens, with a clear recurring pattern of missing-unit companion rows (e.g., rows 194, 196, 198, 200, 203, 205) alongside the primary `mmol/l` rows. Three specific ambiguities came up: (1) **Urea vs. Urea nitrogen**: European/Finnish labs measure whole urea (`Urea`), whereas many common LOINC terms are indexed under `Urea nitrogen` (BUN); searching with `Urea` matches SI practice, though the selection step should be ready to check both if `Urea` coverage is sparse for rarer fluids. (2) **24-hour urine `du-urea` (row 192)**: `value_missing_p` is 96.46% and `UNIT` is empty, while the reference range `AF[34.24,55.16]` is numerically much lower than typical `250-600 mmol/d` urinary urea excretion (closer to `g/24h` or concentration in `mmol/l`), creating uncertainty between `[Moles/time]` and `[Mass/time]`. (3) **Finnish `Se-` prefix (`Secretion`, rows 202–203)**: Finnish `Se-` (erite) covers unspecified body/drainage fluids, which maps to LOINC's `Body fluid` rather than a literal `Secretion` system; adding a hint mapping `Se-` to `Body fluid` in `prefix_meaning` would reduce ambiguity.

#### Group 25

In this group, `kreapika` and `p-kreapika` include the Finnish suffix `pika` (rapid/point-of-care test); while `kreapika` lacks a specimen prefix, its `umol/l` deciles (54-135) and adult reference limits (90 and 100) match standard plasma/serum creatinine rather than a separate LOINC POC method, though knowing whether `kreapika` is run on whole blood and plasma-calibrated versus serum/plasma would clarify `Blood` vs `Serum or Plasma`. For `p-traika`, the code is not in the national `LongName` table and could plausibly be misread as thromboplastin time (`P-TT`), but the `s` unit and tightly clustered deciles around 19-23 s in row 208 point to thrombin time (`trombiiniaika`). Row 209 (`p-traika`) has no unit and 80.1% missing numeric values, likely reflecting unparsed text comments or missing unit fields in the source feed; including sample text values or an automated Finnish analyte parser for compound endings like `-pika` and `-aika` would reduce ambiguity.

#### Group 26

Several codes in this group lacked LongName and analyte_meaning despite representing standard Finnish lab tests (e.g., `b-leuc` for leukocytes, `l-liuska` for segmented neutrophils, `u-levyepi` for urinary squamous epithelial cells). Two rows presented notable ambiguities: `p-larvvva` has no unit, no values, and a concatenated mnemonic (`LA` + `RVV` + `Va` = lupus anticoagulant Russell viper venom confirmation), where it is unclear from this row alone whether the lab reports a clotting time, a ratio, or a qualitative interpretation; and `reuma` lacks both a specimen prefix and numeric values, making it ambiguous between quantitative rheumatoid factor (`[Units/volume]`), titer, or qualitative screening. For `u-levyepi`, the `u/field` unit leaves open whether low-power or high-power field microscopy was used, though the `[#/area]` property and sediment microscopy method clearly distinguish it from the flow-cytometry/chamber count in `e6/l`. Finally, `b-la` and `l-liuska` had rows marked `evidence_level = name` that still carried informative `reference_ranges` matching the quantitative unit rows.

#### Group 27

Several codes in this group failed to match `LongName` or `analyte_meaning` due to minor formatting artifacts such as trailing punctuation (`p-cl:`, `p-crp.`), appended digits (`f-calpro2`), or extra/stray letters (`e-mchp`, `fs-jc-pept`), even though their units and reference ranges clearly identify standard chemistry and hematology tests. Two rows posed genuine ambiguities: `cldinho` lacks its specimen prefix and relies on recognizing the concatenated Finnish mnemonic for *Clostridioides difficile* qualitative nucleic acid detection (`F-CldiNhO`, usually stool, though toxin gene vs. organism DNA target cannot be distinguished from the code alone), and `u-kemseul,prot` carries sparse numeric deciles (`1` and `2`, likely representing `+`/`++` ordinal dipstick grades) with nearly 90% missing numeric values. Stripping trailing punctuation and variant suffixes before matching against the national code table would resolve most of these empty metadata columns automatically.

#### Group 28

In this group, the automatic prefix/suffix parser had systematic issues: `-na` in `ap-na`, `cp-na`, and `vp-na` was erroneously decoded as `suffix_meaning` = "Native preparation" (confusing the analyte Natrium with the `-Na` suffix), while `ap-`, `cp-`, and `vp-` were not recognized as arterial, capillary, and venous plasma prefixes. There is also a Finnish-to-LOINC system mismatch here, since Finnish blood-gas electrolyte codes use `aP-`/`cP-`/`vP-` (plasma-equivalent concentrations measured on whole blood) whereas LOINC typically models these under `Arterial blood`, `Capillary blood`, and `Venous blood`. Additionally, POC codes lacking a specimen prefix (`ca-ionpika`, `fiddpika`) are ambiguous between `Blood` and `Plasma` or `Serum or Plasma`, and `fiddpika` lacks distinction between FEU and DDU units. Finally, `row_id` 229 has a populated `reference_ranges` (`AM[137,144]`) and `row_id` 234 has `value_missing_p` = 1.96 despite both being labeled `evidence_level` = `name` with empty `value_deciles`.

#### Group 29

Several rows in this group had missing units and missing numeric distributions (`pf-dnan-ab`, `s-rnpo2ab`, `scl-70-ab`, and the un-united rows of `s-dnan-ab` and `s-c-ancif`), which leaves open whether the source assay reported titers, IU/ml, or qualitative results; for `s-c-ancif` (row 245), the `[0,20]` reference range still pointed to a titer cutoff. Two naming gotchas stood out: `s-rnpo2ab` (RNA polymerase II vs. possible typo for III) lacks a national `LongName` or `analyte_meaning`, and `-transferriini` (row 240) and `scl-70-ab` (row 250) lack specimen prefixes, requiring inference of routine serum/plasma testing. Finally, `p-psa-i` (PSA index, i.e., free/total PSA ratio) and `transf-sat` (transferrin/iron saturation) are ratios/fractions whose property conventions in LOINC (`Mass Ratio` vs. bracketless `MFr` for PSA ratio, and `Mass Fraction` for iron saturation) could easily be disambiguated if candidate LOINC terms were inspected directly.

#### Group 30

In group 30, every row lacked LongName and analyte_meaning, requiring decoding from Finnish mnemonics and value distributions. Key ambiguities included: (1) row 269 (sy-mononuk without a unit) shows deciles [0.18, 0.38, 0.75, 4, 11, 18, 27, 50, 66], likely mixing decimal fractions (0-1) and percentages (0-100) under one unitless row; (2) local or truncated suffixes such as -pt in b-inr-pt (likely Finnish pikatesti / point-of-care), (k in p-probnp(k (truncated qualifier; values 48-2800 ng/l and upper reference limits 352-461 confirm NT-proBNP), and -h in u-ominp-h (fine-grained deciles like 1.007 and 1.012 argue for a continuous specific gravity method rather than dipstick steps); and (3) oma-na+epoc, where oma- has no decoded prefix_meaning and blood specimen had to be inferred from the epoc POC analyzer name plus deciles 133-144 (mmol/l). Resolving analyte_meaning for common national stems (mononuk, probnp, ominp) and flagging non-standard local suffixes (-pt, -h, (k) would remove much of this ambiguity.

#### Group 31

This group consists entirely of nucleic acid amplification tests (`nh` / `nho`), where several rows have a leading hyphen (`-bokanho`, `-chtrnho`, `-ebvnh`) or lack a specimen prefix altogether (`campnho`, `infbnho`, `pin3nho`), indicating an unspecified specimen (`in Specimen`). A notable gotcha is `f-baktnho`, whose Finnish code literally translates to stool bacterial nucleic acid (qualitative), which in clinical practice may represent a multiplex enteric bacterial PCR panel rather than a single organism assay, though the metadata does not explicitly list panel members. For the quantitative viral load tests (`-ebvnh` row 274 and `p-cmvnh` row 280) that lack units, `kvant` in `LongName` (and the `<20` reference limit in row 280) distinguishes them from qualitative assays, though it remains ambiguous whether laboratories without units reported `IU/ml` (`[Units/volume]`) or `copies/ml` (`[#/volume]`); also, row 279 (`u/ml` at 2% share) is almost certainly a data-entry variant of `iu/ml` given the nearly identical value deciles. Finally, `prefix_meaning` and `suffix_meaning` were empty for all the `-nh`/`-nho` suffixes and leading-hyphen unspecified specimens, so recognizing `nh`/`nho` as `by NAA with probe detection` and distinguishing DNA vs. RNA viruses had to come from domain knowledge.

#### Group 32

Two systematic suffix-decoding errors appeared in this group: in `b-lymf-m` and `l-lymf-m` (rows 283, 284, 289, 290), `-m` stands for manual microscopy/differential count rather than "Supine (lying down)" (which only applies to posture-dependent endocrine tests like renin), and in `fb-leukosyytit/ima` (row 288), `/ima` is a local laboratory or analyzer suffix rather than "Foreign body / implant". Additionally, row 285 (`b-lymfosyytit` with unit `%`) shows a bimodal value distribution where deciles 1-5 are decimal fractions (0.276-0.433) while deciles 6-9 and the reference range `AF[20,45]` are percentages, indicating mixed ratio and percentage reporting under the same `%` unit label. Finally, rows 287 and 292 are labeled `evidence_level` `name` due to 100% missing numeric values, even though their `reference_ranges` (`[1.39,4.41]` vs `[20.59,46.8]`) still distinguish `#/volume` from `%`; making the suffix decoder context-aware for hematology codes and flagging mixed fraction/percentage deciles would improve future mapping.

#### Group 33

Row 301 (`l-lylymfosyytit,absoluuttiset/tvk`) illustrates a key data gotcha: the local name contains both a typo (`lylymfosyytit`) and the contradictory word `absoluuttiset`, yet the `l-` prefix (leukocyte fraction), `%` unit, deciles (21-43), and reference range `[20,45]` all confirm it is actually a relative lymphocyte percentage (`Lymphocytes/100 leukocytes in Blood`) rather than an absolute count. Rows 298-300 all represent absolute basophil counts in blood (`e9/l`), with rows 299 and 300 lacking a parsed `prefix_meaning` because the specimen `b-` is either buried inside parentheses (`(b-baso)`) or omitted entirely (`basofiilit,absoluuttiset`), requiring reliance on the unit and value magnitudes (`0.02-0.08`) to infer blood. Improving prefix extraction to detect parenthesized Finnish codes like `(b-baso)` would clarify specimen identity automatically.

#### Group 34

In this group, the Finnish `L-` (Leukocyte) prefix reliably disambiguates differential percentages (`<Cell>/100 leukocytes in Blood`) from absolute blood counts (`B-`, as in row 302), even for rows missing units (307, 311, 313). Two main ambiguities stood out: (1) row 314 (`u-erytdys`) has `value_missing_p=100` and no unit, so it is unclear from the row alone whether laboratories report dysmorphic erythrocytes qualitatively (`[Presence]`), as a percentage of erythrocytes, or per high-power field; (2) row 316 (`u-leukosyytit,virtsatieinfektionseulonta`) has `value_missing_p=100` and no unit while naming a screening test (`seulonta`), yielding `[Presence]` per the rules, whereas row 315 of the same code carries `e6/l` numeric counts. As a systematic data issue, rows 307, 311, and 313 are labeled `evidence_level=name` and lack `value_deciles` despite having 55-91% non-missing numeric values (`value_missing_p` 8.57-44.25), likely because small sample counts (`n` = 28, 35, 113) were suppressed from decile summaries; exposing basic min/median/max for smaller `n` rows would improve unitless inference.

#### Group 35

This group highlights three recurring ambiguities: (1) Leading-hyphen codes without a specimen prefix (`-ca12-5`, `-pin2ag`, `-pin3ag`): `-ca12-5` in `u/ml` is most likely serum/plasma despite the missing prefix, whereas `-pin2ag` and `-pin3ag` are respiratory antigen tests whose exact source site (nasopharynx, throat, or unspecified specimen) is not encoded. (2) Broad/historical codes like `ly-hla` (`Ly-Kudosantigeeni`), which lack information on whether a full class I/II HLA typing panel or a specific locus is meant. (3) Tests with `evidence_level` of `name` such as `s-aspeag`, where Aspergillus galactomannan antigen in serum can be reported either qualitatively (`[Presence]`) or as an index/concentration in LOINC, making it helpful to keep the query property-neutral.

#### Group 36

This group consists of ionized calcium codes across several specimen prefixes (`cb-`, `fp-`, `fs-`, `p-`, `pt-`, `s-`) plus ionized magnesium (`s-mg-ion`). Two notable issues appeared: first, `pt-kalsium,ionisoitunut` (row 338) uses the `Pt-` (Patient) prefix for a serum/blood concentration in `mmol/l` (likely a point-of-care or legacy specimen-unspecified code), which has no direct LOINC `in Patient` equivalent, so omitting the system lets the search match both `Blood` and `Serum or Plasma` concepts. Second, rows 336 and 340 have `100%` missing numeric values yet still carry valid metadata (`UNIT` in row 336, `reference_ranges` in row 340); notably row 340 is labeled `evidence_level` = `name` despite having `AF[1.15,1.3] AM[1.15,1.3]` reference ranges, which confirms `mmol/l`. Additionally, Finnish ionized calcium assays are often pH-adjusted (actual vs. pH 7.4), which is not indicated in these local code strings, so the plain `Calcium.ionized` concepts are the safest search targets.

#### Group 37

This group consists of ionized calcium codes, distinguishing between pH 7.4-adjusted (`ph7.4-korjattu` / `korjattuph7,40`) and actual-pH (`aktuaalisessaph:ssa`, row 346) measurements. Key ambiguities: (1) Rows 342 (`-kalsium,ionisoitunut,korjattuph7,40`, with a stray leading hyphen) and 345 (`kalsium,ionisoitunut,ph7.4-korjattu`) omit the specimen prefix entirely; Serum or Plasma was chosen as the standard LOINC default, though whole blood or capillary blood could also be used locally. (2) For `s-` codes (rows 346-348), LOINC routinely groups serum and plasma as `Serum or Plasma`, so that combined system was used rather than narrow `Serum`. (3) Rows 344 and 348 lack both units and values (`evidence_level = name`), but `[Moles/volume]` was retained as the standard SI property for ionized calcium. (4) `LongName` and `analyte_meaning` were empty across all rows because these are long descriptive Finnish test names rather than standard Kuntaliitto short mnemonics (`S-Ca-Ion`, `cB-Ca-Ion`); normalizing comma-separated descriptive names against the national table would improve metadata coverage.

#### Group 38

In row 349, the local code starts with the fasting plasma prefix `fp-` (`Fasting plasma`) while also specifying `(gluk.ras2h)` and carrying the 2-hour OGTT reference upper limit of 7.8 mmol/l; trusting the challenge timing over the generic `fp-` prefix is necessary to avoid misclassifying it as a fasting sample. In rows 350-352, `(verikaasulaite)` names a blood gas analyzer while the specimen is specified after the comma (`valtimoveri`, `kapillaariveri`); because LOINC typically captures the specimen (`Arterial blood`, `Capillary blood`) without a separate blood-gas analyzer method, knowing whether any local blood-gas terms require a method qualifier like `Point of care` would help disambiguate candidates. Row 352 lacks both unit and values (`evidence_level=name`), so the property bracket was omitted to avoid borrowing from row 351.

#### Group 39

In this group, both `fp-pth` (row 356) and `p-pthrp` (row 358) are marked `evidence_level` = `name` because both `UNIT` and `value_deciles` are missing, yet both rows still contain informative `reference_ranges` (`[13.87,61.96]` pointing to ng/l for `fp-pth`, and `[0,1.3]`/`[0,1.83]` pointing to pmol/l for `p-pthrp`). Incorporating `reference_ranges` presence into the `evidence_level` classification would help distinguish truly unitless/unquantified rows from those where the range constrains the property. Ambiguities remain around whether `fp-pth` maps to plain `Parathyrin` or `Parathyrin.intact` in LOINC (routine Finnish `fP-PTH` assays typically measure intact PTH even when not stated in the code), and whether LOINC models `p-pthrp` specifically `in Plasma` rather than `in Serum or Plasma`.

#### Group 40

This group consists of `-tbvr` (unspecified-specimen mycobacterial staining) and 19 rheumatoid factor (`rf`) rows across several specimens (`fp`, `fs`, `p`, `pf`, `s`, `sy`, and unprefixed `rf`). Key ambiguities and data issues in this group: (1) For `rf` (rows 371-372), no specimen prefix is given, so the system cannot be determined from the code alone, though serum/plasma is likely in practice. (2) For `s-rf` with `iu/l` (row 373, 0% share, n=9) and `p-rf`/`s-rf` with `u/ml` (rows 367, 376, 1% share), the units likely represent minor source-system variations or typos for `iu/ml` (especially given identical ~0-14 reference ranges), though all map to `[Units/volume]`. (3) Several quantitative `rf` rows (`fp-rf` row 361, `fs-rf` row 365, `p-rf` row 368, `s-rf` row 377) have missing units and 91-100% missing numeric values despite carrying numeric reference ranges around `[0, 14]`, confirming they are quantitative `[Units/volume]` tests rather than qualitative, unlike `fp-rf-o` (row 362). (4) For `-tbvr` (row 359), the Finnish name specifically names *Mycobacterium tuberculosis* staining (`värjäys`), whereas LOINC often represents acid-fast smears generically as `Acid fast bacilli` or `Mycobacterium sp` rather than species-specific.

#### Group 41

This group highlights three recurring challenges: (1) Unspecified specimen for local rapid test codes: `-cv19ag5` (row 379) identifies a commercial SARS-CoV-2 rapid antigen kit in `LongName` without stating the swab site (nasopharyngeal vs. anterior nasal vs. general respiratory specimen), requiring a broader `Respiratory specimen` guess. (2) Implicit specimen in non-prefixed local codes: `cd4/cd8` (row 380) lacks a `B-` prefix, so blood had to be inferred from `analyte_meaning` (`immunofenotyypitys`) and clinical context, and LOINC's component naming (`CD3+CD4+...` vs `Cells.CD4/Cells.CD8`) differs substantially from the shorthand `cd4/cd8`. (3) Unit typos and generic coagulation assays: row 385 (`p-bnp` in `ng/ml`) has `unit_share` 0% and a reference upper limit of 100 (matching `ng/l` / `pg/ml` rather than `ng/ml`), showing an obvious unit-entry error, while `p-antifxa` (rows 381-383) does not distinguish unfractionated heparin from low-molecular-weight heparin in the code or `LongName`, even though LOINC splits those by drug type and chromogenic method.

#### Group 42

Group 42 has three distinct analytical issues. First, row 387 (`pölyerittely,ige:vat(s-)`) uses a local compound label without a standard code: the `<0.35 u/ml` reference cutoff clearly indicates allergen-specific IgE, while `pölyerittely` (dust breakdown/specification) is ambiguous between a single house-dust mix IgE measurement (supported by `n=83` across `79` subjects) and an allergen panel, so clarifying whether local codes ending in `erittely` emit single vs. multi-allergen results would help. Second, `s-ch100al` (rows 388-389) has `LongName` calling it total hemolytic complement via the alternative pathway; in `%` (row 388) this maps to an `actual/normal` functional activity ratio rather than `[Units/volume]`, whereas row 389 has `evidence_level=name` and high missingness (`84.62%`), forcing a fallback to `[Units/volume]` without borrowing `%` from row 388. Third, rows 390-391 are local synovial fluid differential counts (`sy-` prefix) with a minor Finnish variant spelling (`polymorfologiset` for `polymorfonukleaariset`) and no `LongName` or numeric distribution, though `%` clearly points to `/100 leukocytes` terms.

#### Group 43

This group consists of locally formatted descriptive Finnish test names rather than standard Kuntaliitto short codes, so `LongName` and `analyte_meaning` were empty across all rows. Key ambiguities included: (1) row 393 (`kolesteroli,highdensitylipoproteiinit,plasmasta`) had `evidence_level=name` with 100% missing values and no unit, requiring `[Moles/volume]` to be inferred as the standard Finnish reporting scale for cholesterol; (2) row 394 (`paastoseeruminkalsium-ioni.aktuaali`) specifies both fasting and actual (non-pH-corrected) ionized calcium, whereas LOINC frequently omits `--fasting` for ionized calcium terms; (3) row 395 (`perusterveyspakettikol`) includes the word `paketti` (package) in the name, which could look like a panel, but the `kol` suffix and `mmol/l` values (4.4-7.2) confirm it is a single total cholesterol measurement within a package; and (4) row 396 (`ph,seerumista,osatutk`) is an ionized calcium sub-measurement (`osatutk`) for pH, which in LOINC does not take a bracketed property (`pH of Serum or Plasma`).

#### Group 44

In this group, all three TEST_NAME strings embed both the Finnish long name and the national code in parentheses without spaces, leaving LongName, analyte_meaning, prefix_meaning, and suffix_meaning empty because automated parsing could not split them. Parsing the embedded codes (3939 B-FiDD-O and P-FiDD) clarifies specimen and test type. Two classic pitfalls appear: first, row 399 carries the qualitative -O suffix (B-FiDD-O) but has 0% missing numeric values and quantitative reference ranges (0-0.5 mg/l), indicating it is actually reported quantitatively in whole blood; second, row 401 has 100% missing values and no unit, yet its quantitative reference range (0.1-0.5) and the P-FiDD code confirm it is a quantitative plasma D-dimer rather than a qualitative assay. An additional ambiguity in LOINC is whether mg/l D-dimer measurements represent FEU or DDU units (commonly 0.5 mg/l FEU is the standard cutoff, though D-dimer assays vary), which cannot be confirmed from the cutoff alone without method or manufacturer metadata.

#### Group 45

In this group, row 404 (`kreatiniini(4600p-krea)`) illustrates a common pattern where a local name embeds the 4-digit Kuntaliitto running number and specimen code inside parentheses (`4600p-krea`), which prevented automatic prefix/LongName lookup even though it is standard `P-Krea`. For `fp-renin-m` (rows 402 and 403), the Finnish test combines both fasting (`fP-`) and supine posture (`-m` / makuu) qualifiers, whereas LOINC typically models the posture challenge (`--supine`) without a simultaneous `--fasting` modifier; additionally, row 403 lacks unit and value data, so the property (`[Units/volume]` vs `[Mass/volume]` or enzymatic activity) cannot be fixed from the row alone. Conversely, row 406 (`p-kreatiinikinaasi,mb-alayksikkö,massa`) explicitly encodes `massa` in the test name itself, allowing `[Mass/volume]` to be inferred directly from the name even at `evidence_level = name`. Parsing embedded national codes out of parenthetical suffixes and recognizing property hints like `massa` in Finnish text would improve automated preprocessing.

#### Group 46

Several group-specific ambiguities stood out here. First, point-of-care codes (`-vt` / `vieritutkimus`, rows 407-409, 411, 415-416, 420-421) do not state a specific analytical method in LOINC terms; in particular, `c-reaktiivinenproteiini,vieritutkimus` (411) lacks a specimen prefix and could represent whole-blood POC CRP (`in Blood`) calibrated to plasma values (`in Serum or Plasma`). Second, `fs-c-reaktiivinenproteiini` (412) carries a fasting serum prefix, likely from bundling CRP with fasting orders; LOINC may not contain a `--fasting` CRP term, so the candidate selection step may need to fall back to the non-fasting CRP term. Third, `s-c-reaktiivinenproteiini` (418) has a low 10th percentile (`0.4 mg/l`) compared with rows 411 and 413, yet its reference upper limit (~5 mg/l) and plain name point to standard CRP rather than high-sensitivity CRP. Finally, `b-hlakeli` (410) and `pt-fvspio` (417) are complex non-numeric tests: `b-hlakeli` bundles or summarizes celiac HLA-DQ2/DQ8 alleles (which LOINC often models as separate allele tests or panels), while `pt-fvspio` is a physiological spirometry procedure without physician interpretation rather than a single lab analyte.

#### Group 47

In this group, nearly every code appears twice—once with a unit (holding 79-98% of records) and once with a missing unit (holding 2-21% of records) while still carrying identical reference ranges (e.g., `p-aptt`, `p-bil-kj`, `s-bil-kj`, `s-pinp`, `s-tymidk`, `tromboplastiiniaika,inr-tulostus`). Two notable ambiguities emerged: first, `tromboplastiiniaika,inr-tulostus` omits any specimen prefix or Finnish specimen word, leaving it unclear whether the underlying test is venous `Platelet poor plasma` or capillary `Blood` (though the name without `pika` or `veri` points to standard plasma PT-INR). Second, `b-hb-ief` has 100% missing numeric values and no unit; in LOINC, hemoglobin isoelectric focusing could map either to an interpretive text concept (`Hemoglobin [Interpretation] in Blood by Isoelectric focusing`) or to a fraction/variant panel depending on whether laboratories report free-text interpretations or individual hemoglobin bands. For `hemoglobiini,pikatesti,veri`, the `pikatesti` (POCT) qualifier does not map to a distinct LOINC method axis on its own, though distinguishing capillary from venous blood is impossible without further specimen metadata.

#### Group 48

This group highlights several recurring Finnish local-naming issues: (1) local descriptive test names lacking national `LongName` entries (`p-prostataspesifinenantigeeni,suhde`, `s-plasmaproteiinia,raskauteenliittyvä`, and `s-ribonukleoproteiini,nukleaarinen,vasta-aineet`), including a truncated variant (`vasta-ainee` in row 444) and a missing specimen prefix (`plasmaproteiinia,raskauteenliittyvä` in row 441); (2) missing `UNIT` and 100% `value_missing_p` for tests that still carry numeric `reference_ranges` (rows 438 and 443, e.g., `AM[26,100]` and `AF[,5]`), which is helpful evidence against assuming a qualitative test when values are absent; and (3) `%` ambiguity for `p-ps-agv` (rows 439-440), where `%` reflects relative concentration (`actual/normal`) rather than a fraction of total Protein S, making LOINC `actual/normal` vs `[Units/volume]` selection dependent on how the Finnish lab standardized the assay.

#### Group 49

Several data-quality patterns stand out in this group: (1) `u-osmoie` (rows 457-458) appears to be an OCR or transcription error for `u-osmole` (urine osmolality), identifiable only through the `mosm/kgh2o` unit and `233-900` reference ranges; (2) `s-hepsid` has a 1% `mmol/l` entry (row 454), clearly a unit typo for `nmol/l`, though both map to `[Moles/volume]`; (3) `evidence_level` is occasionally labeled `name` even when `reference_ranges` are present (rows 446, 448, 451, 456, 460) or when `value_missing_p` is under 100% (rows 448, 456), meaning reference ranges remain a critical fallback for disambiguating absolute counts (`b-eosin`) from percentage differentials (`eosin` without prefix, `l-eosin`); (4) `l-eosin` carries the Finnish `L-` (leukocyte) prefix, which represents the denominator rather than the LOINC specimen system (`Blood`), and LOINC physical-property tests like osmolality use `Osmolality of Urine` rather than the standard `<Component> [<Property>] in <System>` template.

#### Group 50

In this buprenorphine group, `s-bupre` appears in three rows with `ng/ml`, `ug/l` (equivalent mass concentration units), and a missing unit (row 463, where `value_missing_p` is 84.96% but the test itself is quantitative rather than qualitative). For `u-buprect` (`U -Buprenorfiini, varmistus`, row 465), all records lack numeric values and the name specifies confirmation (`Ct` / `varmistus`), making `by Confirmatory method` appropriate; however, in clinical practice urine buprenorphine confirmation in Finland often measures both buprenorphine and norbuprenorphine (sometimes quantitatively as metabolites even if numeric sub-results are stored under separate child codes or missing here), so having linked sub-test records or text values would clarify whether row 465 is a single qualitative confirmation or a quantitative/panel order.

#### Group 51

Several Finnish-specific naming and LOINC alignment issues stand out in group 51: (1) `b12-vitamiini,transkobalamiiniii:eens` (rows 468-469) is truncated mid-word from 'transkobalamiini II:een sitoutunut' (holotranscobalamin / active B12) and lacks a specimen prefix, while `s-b12-vitamiini(ko)` (row 477) uses an unparsed `(ko)` suffix for 'kokonais' (total) B12—having a dictionary of Finnish parenthetical qualifiers like `(ko)` would reduce ambiguity. (2) `nu-albkre` (rows 473-474) carries `prefix_meaning` 'Night (morning) urine', which in Finland denotes an overnight/first-morning spot urine rather than a timed collection (confirmed by the `<3 mg/mmol` reference range matching `u-albkre`), so mapping it to `in Urine` avoids missing the LOINC term; additionally, `mg/mmol` mixes mass and moles, making `[Ratio]` vs `[Mass Ratio]` a subtle distinction. (3) Row 479 (`u-albkre`) is labeled `evidence_level = name` because values and units are missing, yet its `reference_ranges` (`[0, 3.05]`) still clearly identify `mg/mmol`—factoring reference ranges into `evidence_level` would better reflect available evidence.

#### Group 52

This group splits cleanly into two test families: immunoglobulin M (IgM) mass concentration assays and IGH gene rearrangement DNA tests. For `p-igm` (row 485) and `s-igm` (row 487), the unit is missing, though the `reference_ranges` (`0.36-2.84`) and `value_deciles` (`0.31-5.5` in row 487) confirm `g/l` (`[Mass/volume]`); row 482 (`igm`) omits any specimen prefix, so `Serum or Plasma` is assumed from the `g/l` unit and standard clinical usage. For the `igh-d` tests (`b-igh-d`, `bm-igh-d`, `ts-igh-d`), `value_missing_p` is 100% and no method beyond DNA test (`-d`) is given, so `[Presence]` with `Molecular genetics method` is used; note that LOINC often bundles blood and bone marrow into `Blood or Marrow` for gene rearrangement panels, so candidate selection may need to check both specimen-specific and combined `Blood or Marrow` terms.

#### Group 53

In this group, `b-hba1c` spans both NGSP (`%`, row 489) and IFCC (`mmol/mol`, rows 490-491), requiring unit and reference-range cues to distinguish `Hemoglobin A1c/Hemoglobin.total in Blood` from the `by IFCC protocol` term. Notably, row 489 shows `%` deciles (`5.3-8.5`) that match NGSP while its `reference_ranges` (`AF[10.06,19.64]`, `AM[6.82,12.35]`) appear anomalous or mis-scaled. Conversely, row 491 is tagged `evidence_level = name` because both `UNIT` and `value_deciles` are missing, yet its `reference_ranges` (`~[20,41.9]`) still clearly identify it as IFCC `mmol/mol`; incorporating `reference_ranges` into `evidence_level` or flagging mixed-unit codes would improve future disambiguation. Specimen specificity was also key for `cb-hba1c` (Capillary blood) and `vb-methemoglobiini` (Venous blood), where `LongName` was absent and only the prefix/analyte text carried the specimen.

#### Group 54

This group is clean in that every code resolves to an official Finnish LongName, and the main ambiguities lie in LOINC method/system conventions rather than decoding the local names. For `li-fostau` (rows 500-501), LOINC distinguishes general phosphorylated tau from site-specific `Tau protein.phosphorylated 181`, which cannot be told apart from the Finnish name or reference ranges alone (though p-tau181 is standard clinically). For `p-pc` (rows 504-505), values around 74-140 in `%` represent relative activity (`actual/normal`, or equivalently `IU/dL`), and LOINC frequently assigns coagulation tests to `Platelet poor plasma` with a method (`by Chromogenic method` or `by Coagulation assay`) that the `P-Proteiini C` code does not specify; keeping the plain `Plasma` system without an assumed method relies on the downstream selection step to pick between chromogenic, clotting, or antigenic variants. Finally, rows 501, 503, 505, and 507 lack reported units but retain reference ranges (and values in 501, 505, and 507) that match the unit-bearing rows in magnitude, showing that un-united extracts remain usable when reference ranges are present.

#### Group 55

This group had several clear unit and assay-sensitivity nuances. In `p-troponiinit` (row 508), `LongName` was missing and the code itself does not carry an `hs` marker, yet the `ng/l` unit combined with reference ranges `[0, 14.3]` and deciles starting at `8` clearly indicate a high-sensitivity cardiac troponin T assay rather than a conventional assay. For `p-tsh` and `s-tsh`, `mlu/l` (rows 510, 519) is an OCR/typographic error for `mIU/l` (partially corrected in 510 and mapped to `mu/l` in 519), and `u/l` in row 520 (0% unit share) has deciles `[0.46..3.74]` matching `mU/l` rather than `U/l`. In `us-tsh` (rows 522-523), the elevated deciles `[3.6..17]` confirm umbilical cord serum screening, though LOINC splits cord specimens between `Cord serum` and `Cord blood` so the candidate selection step should check both. Finally, `s-teofy` properly splits into `[Mass/volume]` (`mg/l`, row 515) and `[Moles/volume]` (`umol/l`, row 516), though the `1%` unit share in row 515 without values could represent either a genuinely different unit or a data-entry mistake.

#### Group 56

All four rows represent locally abbreviated codes for the ratio of HDL cholesterol to total cholesterol (`hdl/kol` and the punctuation variant `hdl/kol.`), lacking a national prefix, `LongName`, or `analyte_meaning`. For rows 524 and 526, the `%` unit and deciles (21-50%) confirm this is the HDL-over-total percentage fraction rather than the inverse total-over-HDL ratio, matching LOINC's fraction convention without bracketed property (`Cholesterol in HDL/Cholesterol.total in Serum or Plasma`). Rows 525 and 527 have `evidence_level = name` (1% unit share with 100% missing values), reflecting unrecorded units rather than a separate test; omitting brackets aligns with the `name`-only rule without borrowing from siblings. Key ambiguities are the absent specimen and fasting status (assumed `Serum or Plasma` without fasting qualifier) and code fragmentation caused by the trailing period in `hdl/kol.`.

#### Group 57

A recurring pattern in this group is the undecoded local `-hoi` suffix (`fl-gyn-hoi`, `p-lakthoi`, `pt-ekghoi`), which denotes ward/point-of-care tests (`hoitoyksikkö`) and causes `LongName` and `suffix_meaning` to be blank. Among these, `fl-gyn-hoi` (row 528) is the most ambiguous because it has no unit, values, or reference ranges, so it could be wet-mount microscopy, Gram stain, or a general gynecological discharge examination. Similarly, `l-myelos` (rows 530–531) lacks a national `LongName`, though the `AF[0,0]` reference range and low integer deciles `[0..2]` confirm percentage per 100 leukocytes rather than an absolute count. Finally, rows labelled `evidence_level = name` (`p-korsol` 533, `s-korsol` 540) still carry `reference_ranges` (`[139,437]` and `[149,650]`) that clearly establish `nmol/l`; incorporating reference ranges into `evidence_level` and recognizing `-hoi` in suffix decoding would reduce uncertainty.

#### Group 58

This group mixes prefixed national-style differential codes (`b-diffi`, `b-kdiffi`, `b-diffi-kd`) with unprefixed local compound codes (`konediffi,lym`, `konediffi,neuttot`) where the specimen prefix `B-` is omitted and must be inferred from the hematology domain (`konediffi` = automated blood leukocyte differential). Two key ambiguities arose: first, `b-diffi,l-eos` has integer deciles (`0` to `5`) typical of a 100-cell manual microscopic differential, yet `b-diffi` itself does not explicitly state manual vs. unspecified method, so omitting the method keeps the query broad enough for the next step to decide between plain and manual count. Second, `b-diffi-kd` has `n = 16103` with 100% missing numeric values and only `N` outcome flags, which strongly suggests an automated differential panel order header rather than a single quantitative analyte, though local LIS systems sometimes also use `-kd` codes to hold free-text morphology comments. Finally, `b-kdiffi,mono` without a unit (row 548) is ambiguous between percentage (`/100 leukocytes`) and absolute count (`[#/volume]`), since automated differential panels produce both; leaving the property unspecified avoids guessing wrong.

#### Group 59

All 11 rows in group 59 represent potassium measurements across different specimens, with unitless rows (554, 557, 559, 561) cleanly disambiguated by their numeric deciles and reference ranges (e.g., 60-90 in du-k indicating mmol/24h, and 3.3-5.1 in p-k/s-k indicating mmol/l). An interesting biological subtlety in this group is that s-k (serum) shows systematically higher reference ranges (roughly 3.6-5.0 mmol/l) and medians (4.2 mmol/l) than p-k (plasma, roughly 3.35-4.83 mmol/l and median 4.0 mmol/l) due to potassium release from platelets during clotting; both were mapped to the standard LOINC combined system 'Serum or Plasma' per LOINC conventions, though if distinct Serum-only or Plasma-only LOINC codes exist in the target vocabulary, the candidate-selection step may want to distinguish them. Also, row 557 (p-k) has reference ranges present even though evidence_level is marked as 'name' with 100% missing values, which still helps confirm the underlying scale.

#### Group 60

This group consists entirely of calcium measurements across 24-hour urine (`du-ca`), spot urine (`u-ca`), fasting/non-fasting plasma (`fp-ca`, `p-ca`), and fasting/non-fasting serum (`fs-ca`, `s-ca`). Two data issues stand out: first, `du-ca` row 562 has raw unit `mmol` (88% share) corrected to `mmol/24h`, which is a systematic truncation of the 24-hour time denominator in source extracts; second, `s-ca` row 570 carries `g/l` (`n=13`, `0%` unit share, `value_missing_p=0` yet `evidence_level=name+unit` with no deciles shown). Following the `name+unit` rule maps row 570 to `[Mass/volume]`, though in Finland `s-ca` in `g/l` at 0% share is very likely a unit-entry error for `mmol/l`—having `value_deciles` or `reference_ranges` populated for small `n` rows (`n=13`) would immediately distinguish a genuine mass-concentration assay from a typo. Finally, rows 564, 566, and 569 are labeled `evidence_level=name` even though they carry `reference_ranges` (e.g., `[2.15,2.51]` for serum/plasma calcium) that clearly confirm `mmol/l` (`[Moles/volume]`) or `mmol/24h` (`[Moles/time]`); incorporating `reference_ranges` into `evidence_level` would better reflect the available evidence.

#### Group 61

A systematic parser bug appeared across all sodium rows in this group: suffix_meaning decoded the analyte name -na (Natrium) as Native preparation (-Na), which should be ignored because na is the analyte itself rather than a suffix. Similarly, the suffix parser should only match known suffixes after the analyte (or after a second hyphen) rather than treating the analyte stem of a hyphenated prefix-analyte code as a suffix. For fp-na (rows 577 and 578), the fasting prefix fP yields --fasting under LOINC naming rules, though in practice LOINC may not have a distinct fasting Sodium term and the downstream selector may need to match the plain Serum or Plasma term. On row 575 (du-na), MEASUREMENT_UNIT was mmol while UNIT was rightly corrected to mmol/24h, matching the 24-hour urine reference range.

#### Group 62

Key gotchas in this group: (1) `s-kipa` has no `LongName` or `analyte_meaning`, no unit, and 100% missing numeric values across nearly 40k records, which strongly points to an order-level panel abbreviation (`kilpirauhaspaketti` = thyroid panel), though the exact included analytes (e.g., TSH + free T4 vs. total T4) cannot be verified from this table alone. (2) `koivu` lacks a specimen prefix and could refer to a skin prick test or allergen-specific IgE, but the `u/ml` unit (and `<0.35` reference threshold in row 597) disambiguates it to serum allergen-specific IgE (`Betula verrucosa IgE Ab`). (3) `cu-tilavu` represents a timed/collected urine volume of unspecified duration (`cU`), which does not map cleanly to `24 hour Urine` like `du-tilavu`. (4) Several rows (`588`, `590`, `594`, `600`) are unitless splits of quantitative tests (`value_missing_p` up to 100%, yet carrying quantitative reference ranges like `[5,15]` or `[,40]`); knowing whether these represent `<` censored strings or header/panel lines in the source extract would reduce ambiguity.


### 3_FindConceptId

#### Group 1

All 7 rows in group 1 could be mapped to in-target LOINC concepts without gaps in the candidate list. Rows 1 and 5 have u/ml units and numeric values, giving high certainty for [Units/volume]. Rows 2, 3, 4, 6, and 7 have evidence_level = name with 100% missing numeric values and no unit; because the local names lack qualitative qualifiers (-O, bl), they were mapped to [Units/volume] with [Presence] listed as an alternative, as qualitative text results (e.g. neg/pos) in Kanta frequently lose their values during numeric extraction. For rows 2, 3, 4, 6, and 7, the earlier pass guessed propertyless names (omitting [Units/volume] or [Presence]), which retrieved out-of-target [Measurement] concepts alongside the right [Units/volume] and [Presence] candidates. Row 7 also illustrates specimen specification via the Finnish word seerumista when prefix_meaning is blank.

#### Group 2

All four rows in group 2 could be mapped to `in_target` LOINC concepts. Rows 10 and 11 (`s-ranao3e`) mapped cleanly to `Cashew nut recombinant (rAna o) 3 IgE Ab [Units/volume] in Serum` (`42528717`); note that `42528717` carries `target_unit = 10*6.[iU]/L` in the candidate table whereas sibling allergen IgE concepts carry `10*3.[iU]/L`, which may be worth checking in downstream unit harmonisation for `u/ml` (`10*3.[iU]/L`). Rows 8 and 9 (`s-ihotab`) illustrate a gap in LOINC granularity: LOINC lacks a `Skin basement membrane Ab` concept (SNOMED has `Skin basement membrane antibody measurement` and `Skin basement membrane antibody arbitrary concentration in serum`, but neither captures `[Titer]`), so `Basement membrane Ab [Titer] in Serum` (`3002044`) is the closest standard LOINC match, with `Basement membrane zone Ab [Titer] in Serum` (`3049645`) as a narrower dermatological alternative. For row 9 (`s-ihotab` with empty `UNIT` and `value_missing_p = 99.02%`), the earlier guess omitted the property; however, the presence of `reference_ranges` (`AF[0,10] AM[0,10]`) and `H[26]` flags supports `[Titer]` (or `[Units/volume]`) rather than `[Presence]`, likely reflecting string-formatted titers such as `<10` that failed numeric extraction.

#### Group 3

All 14 rows in group 3 could be mapped to in-target LOINC concepts. Rows with explicit units or specific IgE allergen reference ranges (12, 14, 16, 17, 19, 20, 22, 24, 25) were mapped with high certainty. Notably, for row 19 (`s-leppäe`), the earlier guess was generic (`Alder IgE Ab`), whereas the LongName allergen code `(t2)` identified the exact species as Grey Alder (*Alnus incana*, `3028136`). Similarly, for `s-psolab` (rows 24 and 25), the unit cleanly separated `[Titer]` (`3008717`) from `[Units/volume]` (`3014178`), and unstated methods like Immunoassay or Immunofluorescence were avoided. The main ambiguity was row 18 (`s-legiabm`), which had no unit and 96.11% missing numeric values; it was mapped to `[Units/volume]` (`3014972`) with low certainty and `[Presence]` (`21494567`) and `[Titer]` (`3038820`) as alternatives.

#### Group 4

All 14 rows (row_ids 26-39) in group 4 were mapped to in-target LOINC concepts. **Key gaps in the candidate list:** For `p-c1qabg` (rows 27-28, `P-Komplementti C1q, IgG-vasta-aineet`), no `Complement C1q IgG Ab` or `Plasma` concept was available, so both rows were mapped to the broader `Complement C1q Ab [Units/volume] in Serum` (`3042951`) with lowered certainty. **Guess and evidence observations:** The earlier pass guessed `Serum or Plasma` for `s-chpnabg` (rows 31-33) and `s-ttgaba` (rows 37-39) even though those Finnish codes carry an `S-` (Serum) prefix and the candidate table provided exact `in Serum` LOINC concepts (`3006237`, `3008436`, `3019050`). Rows with missing units or high `value_missing_p` (rows 29, 34, 36, 39) still had decisive quantitative evidence in their numeric `reference_ranges` and/or `value_deciles`, whereas `li-chpnabg` (row 26) had no unit, values, or reference ranges to distinguish `[Units/volume]` from `[Titer]`.

#### Group 5

All 6 viral serology rows in group 5 (`li-hsv2abg`, `li-hsvab`, `s-dengab`, `s-hivab`, `s-hsvab`, `s-infbab`) could be mapped to `in_target` LOINC concepts matching the analyte and specimen (`Cerebral spinal fluid` for `li-`, `Serum` for `s-`). However, 5 of the 6 rows had `evidence_level` = `name` with `value_missing_p` = 100 and no `UNIT`, leaving the LOINC property (`[Presence]`, `[Titer]`, or `[Units/volume]`) uncertain and forcing `low` or `medium` certainty based on OHDSI `record_count` tie-breakers (`s-infbab` mapped to `[Titer]` with 52,180 records, while `s-dengab` and `s-hsvab` mapped to `[Presence]`). For `s-hivab` (row 43), the earlier pass guessed `[Ratio]` based on numeric deciles (0.067-0.091, typical S/CO negative values), which returned no `[Ratio]` candidate; `3020171` (`HIV 1+2 Ab [Units/volume] in Serum`, `target_unit` `1`) fits the dimensionless numeric values, though a `[Ratio]` concept or `[Presence]` reporting cannot be ruled out without the laboratory's unit or cutoff definition.

#### Group 6

All 8 rows in group 6 had appropriate `in_target` LOINC candidates in the candidate pool and could be mapped. Rows 50 (`s-toxoabg` in `iu/ml`) and 52 (`s-tuma,vasta-aineet` in `titre`) had high certainty because both unit and value distributions aligned cleanly with method-free LOINC concepts (`3014959` and `3037522`). Notably, row 53 (`s-tuma,vasta-aineet` without unit) had `evidence_level = name` and 100% missing values, yet its `reference_ranges` (`AF[0,340.29] AM[0,328.89]`) clearly identified it as a titer (~320 cutoff), illustrating why reference ranges should be factored in even when `value_deciles` and `UNIT` are absent. Rows 46, 47, and 48 (`li-toxoabg`, `s-chlaab`, `s-schiab`) have `evidence_level = name` and 100% missing numeric values, leaving ambiguity between `[Presence]`, `[Titer]`, and `[Units/volume]`; capturing text-encoded results (e.g., `Negat`, `<8`, `<1.6`) in future extracts would resolve these properties decisively.

#### Group 7

All 7 rows in group 7 were mapped to standard in-target LOINC concepts: `s-treponemapallidum,vasta-aineet` and `treponemapallidum,vasta-aineet` (rows 54, 59) to `3019832` (`Treponema pallidum Ab [Presence] in Serum`), all four `tyreoglobuliini,vasta-aineet` rows (55, 56, 57, 60) to `3025547` (`Thyroglobulin Ab [Units/volume] in Serum or Plasma`), and `sentromeeri(cnpb),vasta-aineet` (row 58) to `3039162` (`Centromere protein B Ab [Units/volume] in Serum`). The candidate pool contained all appropriate LOINC concepts, though rows 58, 59, and 60 lacked a specimen prefix in `TEST_NAME` and had no units or numeric values. For row 58, the earlier pass's guess (`Centromere protein B Ab in Serum`) omitted the property entirely, leaving ambiguity between `[Units/volume]` (`3039162`) and `[Presence]` (`3042239`). Note also that row 57 is labeled `evidence_level = name` despite having quantitative `reference_ranges` (`AF[0,28.17] AM[0,22.25]`), which helped confirm `[Units/volume]`.

#### Group 8

All three rows in group 8 (`0mgluk-r1`, `120mgluk`, `2hgluk`) could be mapped to standard `in_target` LOINC `[Moles/volume]` concepts matching their `mmol/l` units and decile ranges. The candidate list contained the appropriate `--baseline` (`3007821`) and `--2 hours post dose glucose` (`3016701`) concepts, and the earlier pass's guesses pointed to the right concepts. Certainty is kept at `medium` for all three rows because these local codes lack a specimen prefix (making `Serum or Plasma` an assumption rather than explicit in the string), `0mgluk-r1` has an unexplained `-r1` suffix, and `120mgluk`/`2hgluk` omit the glucose dose (so `3017538` for 75 g PO cannot be selected without assuming unstated details).

#### Group 9

Both rows in group 9 (`glukras-0` and `p-gluk-vt/0m`) could be mapped to `3007821` (`Glucose [Moles/volume] in Serum or Plasma --baseline`), supported by `mmol/l` units (and deciles 4.6-6.3 for row 64) plus the `0`/`0m` time-point suffixes. Certainty was kept at `medium` because `LongName` was missing for both local codes: `glukras-0` lacks an explicit specimen prefix, and the local qualifier `vt` in `p-gluk-vt/0m` is unexpanded. The candidate list covered the relevant `Serum or Plasma --baseline` and `--pre dose glucose` concepts well, though a `--baseline` concept for `Serum, Plasma or Blood` was not among the candidates for unprefixed `glukras-0`.

#### Group 10

All 9 rows in group 10 represent oral glucose tolerance test (OGTT) plasma glucose timepoints (`0`, `60`, and `120` minutes) and were mapped to `in_target` LOINC concepts (`3007821`, `3015024`, and `3016701`). The earlier guesses matched the three main challenge-test timepoints well, and the candidate pool appropriately included the un-dosed `--1 hour post dose glucose` and `--2 hours post dose glucose` concepts rather than forcing a `75 g glucose PO` dose qualifier not stated in `p-gluk60` or `p-gluk120`. Minor gaps remain for `fp-gluk0` and `fp-glukgr0`, where no fasting-specific baseline concept (`--fasting` + `--baseline`) was in the candidate list, and for `fp-glukgr0`, where the `gr` modifier is not decoded in `LongName`.

#### Group 11

All 10 rows in group 11 could be mapped to LOINC `in_target` glucose concepts in `mmol/l`. The candidate list had good coverage for fasting plasma glucose (`3018251`), plain plasma glucose (`3013826`), capillary glucose (`3040151` and `3001501`), and 2-hour post-dose glucose (`3016701`), though no `by Glucometer` or POC concept exists for plasma if `-p` in `fp-gluk-p` / `p-gluk-p` means rapid test (`pikatesti`). Notably, the automated suffix decoder falsely labeled `-p` on glucose codes as `Upright (standing)` (which only applies to posture-sensitive hormones like renin/aldosterone), and local suffixes like `-r` (`cb-glukr`), `-p`, and `,tk` lack `LongName` definitions in the national table.

#### Group 12

All 11 rows in group 12 were mapped across Hemoglobin (`b-hb-p`, `b-hb-pt`, `b-hbpoc`), HbA1c (`b-ghba1c/p`, `b-hba1c,tk`, `b-vthba1c`), and point-of-care cardiac Troponin T (`p-tnt-poc`). Two data/vocabulary issues stood out: (1) `suffix_meaning` misdecoded `-p` in `b-hb-p` (rows 87-88) as Upright (standing) whereas `-p`, `-pt`, `/p`, `poc`, and `vt` across this group indicate point-of-care/rapid testing, and no POC-method candidates exist for Hemoglobin or HbA1c; (2) `40762352` (`by IFCC protocol`) lists `target_unit` `%` in the candidate table even though IFCC HbA1c rows (91, 93) carry `mmol/mol` with values 36-77 and reference range `AM[20,42]` (distinct from the `%` rows 85-86 with values 5.9-9.4 and ref `[4,6]`). Rows 88, 94, and 95 lacked units and values (`evidence_level` = `name`), limiting certainty—especially for `b-vthba1c` (row 94) and `p-tnt-poc` (row 95) which had 100% missing values.

#### Group 13

All 11 rows in group 13 could be mapped. Rows 96 and 97 (`alfa-2-glo`, `alfa1-glob`) mapped to the un-methodized LOINC serum/plasma concepts (`1092292`, `1091762`) rather than the high-count electrophoresis concepts (`3005229`, `3015322`) because the codes do not state a method or specimen. Rows 98-99 (`b-b-cd19`) and 102-103 (`ly-b-cd19`) mapped cleanly to `3010503` and `1092118`, with the missing-unit rows (99 and 103) disambiguated by their `reference_ranges` (`78.87-616` vs `5-22`). Rows 100-101 (`li-borabmv`) and 106 (`s-borabmv`) mapped to quantitative Borrelia IgM concepts (`3014973`, `3008230`), though row 101 lacks a unit and has no `[Presence]` CSF candidate in the pool if it were qualitative. Rows 104-105 (`p-b12-bc`) are problematic: no LOINC concept exists in the candidates for generic B12 binding capacity without `.unsaturated`, so SNOMED `4148855` was chosen, and the observed `pmol/l` deciles (48-119) on row 104 are suspiciously low for binding capacity and look more like holotranscobalamin (active B12).

#### Group 14

All 5 rows in group 14 could be mapped to standard `in_target` LOINC concepts. Rows 109 and 111 (`s-testo-vl` with `pmol/l` and `vb-be-vt` with `mmol/l`) had `high` certainty supported by matching units and value distributions. Rows 107 (`p-prbnp-vt`), 108 (`s-hstesvl`), and 110 (`s-testo-vl` without a unit) were mapped with `medium` certainty: `-vt` (vieritesti, POCT) is not decoded in `suffix_meaning`, and LOINC lacks a POCT-specific NT-proBNP concept in `Serum or Plasma` (`1469712` broadens the specimen to include `Blood` and specifies `Rapid immunoassay`); `hs` in `s-hstesvl` has no dedicated qualifier in calculated free testosterone candidates; and row 110 lacked a unit, requiring inference from deciles and SI convention. Decoding `-vt` as point-of-care/vieritesti in `suffix_meaning` and providing `LongName` where available would reduce ambiguity.

#### Group 15

Six of the seven rows in group 15 could be mapped: `ab-ph(t)` (row 112), `vb-he-tase,vb-ph` (row 117), `beeta-2` (row 113), `s-beeta-2` (row 115), `hb(vo.hoitaja)` (row 114), and `s-hevabg` (row 116). Row 118 (`y.pse3aba`) could not be mapped because the candidate pool lacked any *Yersinia pseudotuberculosis* IgA antibody concept, returning only total *Y. pseudotuberculosis* 3 Ab [Titer] (which loses the IgA class and assumes a titer unit despite 100% missing numeric values) or *Y. enterocolitica* / *Yersinia sp* IgA concepts. Note also that `beeta-2` and `hb(vo.hoitaja)` omit explicit specimen prefixes, and `vb-he-tase,vb-ph` combines a panel name with the specific reported pH sub-test, where the pH values and reference ranges confirm it is the single pH measurement rather than a panel.

#### Group 16

All four rows in group 16 could be mapped to an appropriate analyte and specimen, though none had units, deciles, or a LongName. Row 119 (`s-anaabbl`) clearly indicates an immunoblot (`bl`) for antinuclear antibodies, but `Nuclear Ab [Presence] in Serum by Immunoblot` was absent from the candidate list (likely because the candidate search was mostly anchored on `Extractable nuclear Ab` guesses and only pulled the exact `Nuclear Ab [Presence] in Serum by Immunoblot` guess string without retrieving a matching LOINC concept, or LOINC lacks that exact method variant), so it fell back to the methodless `3004616`. Row 121 (`s-enaabl`) had `value_missing_p` of 67.5% (below the 80% cutoff), pointing to a quantitative concept (`3015171`) despite `bl`, while no `Extractable nuclear Ab [Units/volume] in Serum by Immunoblot` candidate was available. Row 120 (`s-enaab2`) has an opaque trailing `2` suffix and only 6 records, making its exact distinction from a panel or quantitative test uncertain without a `LongName`. Row 122 (`s-enaabse`) cleanly represents ENA screening (`se` = `seulonta`) with 100% missing numeric values.

#### Group 17

All 8 rows in group 17 could be mapped to `in_target` LOINC concepts, though none reached `high` certainty due to missing units or unstated qualifiers. **Key gaps and ambiguities:** (1) For `b-sop.koe` (row 123), the generic `Crossmatch [Interpretation]` concept (not restricted to major/minor or a method) was absent from the candidate list, so it was mapped to `Major crossmatch [Interpretation]` (`3004592`), which reflects standard Finnish blood bank compatibility testing. (2) For `s-statabg` (row 125) and `s-stchabe` (row 126), both had 100% missing values and no `UNIT`; `s-statabg` is particularly uncertain (`low`) between `[Mass/volume]` (`mg/L`, ImmunoCAP) and `[Units/volume]` (ELISA), and relied on `record_count` as a tie-breaker. (3) For `p-tsh/60` (row 124), TRH stimulation is inferred from the `/60` challenge timing with TSH rather than written out in the code. (4) For `s-stpn1` and `s-stpn23f` (rows 127-130), the unitless rows (128, 130) were independently resolved to `[Mass/volume]` from their own `value_deciles` matching mg/L, while `IgG Ab` vs unqualified `Ab` remains a minor ambiguity because `IgG` is not explicit in the short codes.

#### Group 18

All 17 rows in Group 18 (urate across plasma, serum, synovial fluid, urine, and 24-hour urine; serum methotrexate; serum thiocyanate; and fasting erythrocyte folate) could be mapped to `in_target` LOINC concepts. Two gaps stood out in the candidate list: `fe-folaatt` (row 132) and `fp-uraat` (row 133) explicitly specify fasting specimens (`fe-` and `fp-`), but no `--fasting` LOINC candidates for RBC folate or serum/plasma urate were present, forcing fallback to the plain specimen concepts (`3019309` and `3026493`). Additionally, rows 134 (`p-uraat`) and 140 (`s-uraat`) carry `UNIT = mmol/l` while their `value_deciles` and `reference_ranges` (approx. 150–500) are clearly in `umol/l`, highlighting unit-prefix errors in source extracts that still map cleanly to `[Moles/volume]` but require unit correction downstream.

#### Group 19

All 13 rows in group 19 could be mapped to `in_target` LOINC concepts. A notable catch was `afosmaksa2` (rows 149 and 150): the earlier pass guessed generic `Alkaline phosphatase.liver` (dropping the `2`), whereas both the `2` in the code and the `AF[0,12]`/`AM[0,12]` reference ranges identify `Alkaline phosphatase.liver 2` (`3036185`). Rows without units (`153`, `155`, `157`, `159`) and local prefix `xxbaso` (`160`) carry lower certainty where the missing unit or unstated specimen leaves room for minor alternatives (`RDW` in fL vs `%`, `PSA-V/T` as a pure fraction, or `in Specimen` vs `in Blood`). For `u-sakka,leuk` (`158`, `159`), `by Microscopy high power field` (`3035583`, 76M records) fits the `u/field` unit and `[0,4]` reference range far better than the unpopulated methodless concept `1092217` (0 records).

#### Group 20

All 13 rows in group 20 were mapped: 10 pH-7.4-adjusted ionized calcium rows (3016431), 1 plasma amylase row (3016771), and 2 plasma antithrombin III rows (3018676). Three gaps or ambiguities stood out in the candidate list and data: (1) row 164 (fs-ca++/7.40) specifies fasting serum, but no --fasting concept exists for pH-7.4-adjusted ionized calcium, forcing fallback to the non-fasting concept 3016431; (2) rows 161-163 (-caio7.4 and ca++/7.40) lack a specimen prefix, leaving ambiguity between Serum or Plasma (3016431) and Blood (3048816); and (3) rows 166-167 (p-at3.) are reported in % activity without stating a method, so LOINC 3018676 requires assuming the chromogenic method (and converting % to 10*3.[iU]/L), whereas SNOMED 4268295 (Plasma antithrombin III activity) has 1.16M records and no method qualifier. The earlier pass's guess for p-at3. omitted Platelet poor plasma and method, which still retrieved the right neighborhood.

#### Group 21

All 7 rows in Group 21 could be mapped to `in_target` LOINC concepts. Two notable issues appeared in the metadata and guesses: (1) For `bm-tel-qr` (row 177), the earlier pass guessed a method/analyte without the quantitative ratio property even though `-qr` and `LongName` `(kvant)` explicitly indicate a quantitative assay (`43055187`); additionally, `LongName` has an internal contradiction (`Bm-` prefix vs `verestä` = from blood). (2) For `b-tvk` (row 176), the candidate list included both `CBC W Auto Differential panel - Blood` (`40760140`) and `CBC W Differential panel, method unspecified - Blood` (`42870592`); choosing the method-unspecified concept avoids assuming automation not stated in `b-tvk`. For `igehevonen` (row 178), the local code lacks both a specimen prefix and allergen sub-source (dander vs epithelium vs hair+dander), while the generic `Horse IgE Ab` concept (`649456`) is `in_target=FALSE` and specifies `by Immunoassay`, so `Horse dander IgE Ab [Units/volume] in Serum` (`3010726`) was chosen as the standard clinical allergen (`e3`).

#### Group 22

All 9 rows in group 22 were mapped, with 5 at high/medium certainty (`181` `kalium,kokoveren`, `183` `p-gfr-kre`, `184` and `185` `p-krea+gfr,pt-gfre-md`, `187` and `188` `s-prlrec`) and 3 at low certainty due to candidate list gaps or unstated methods (`182`, `186`, `189`). Notable data and search issues: in `181` (`kalium,kokoveren`), the numeric deciles (39.2-49.8 mmol/l) are 10x higher than physiological blood potassium despite all 310 results being flagged normal (`N[310]`), indicating a decimal-point shift in the source extract; in `186` (`s-aspvere`), the earlier pass guessed generic `Aspergillus sp Ab` instead of *Aspergillus versicolor* IgE Ab, so no *Aspergillus versicolor* IgE concept appeared in the candidates; in `183` (`p-gfr-kre`), no formula-agnostic creatinine-based eGFR concept was retrieved; in `182` (`mrsaperin`) and `189` (`ts-pad-ev`), the candidate list lacked a perineum MRSA concept and a generic light-microscopy or surgical pathology tissue concept.

#### Group 23

Both rows (`190` and `191`) share the local code `u-kreintp` and were mapped to `3009508` (`Creatinine [Moles/volume] in Urine`). The candidate list contained the appropriate `in_target` SI molar urine creatinine concept (`3009508`, target unit `mmol/L`) and the earlier guess matched it. The main limitation in this group is that `LongName` and `analyte_meaning` are empty for `u-kreintp`, leaving the trailing `intp` segment unexplained; while row `190` has strong unit and reference-range confirmation (`mmol/l`, `AF[3,16.86]`), adding a local dictionary lookup for the `intp` abbreviation would raise certainty from medium/low to high.

#### Group 24

All 14 rows in group 24 were mapped to in-target LOINC Urea concepts (`3036525`, `3020779`, `3040661`, `3014594`, `3012898`), avoiding Urea nitrogen (BUN) concepts because Finnish laboratories measure Urea directly in SI molar units. Two gaps stood out in the candidates and data: first, no `--fasting` Urea concept exists in the candidate list for `fp-urea` (rows 193-194) and `fs-urea` (rows 195-196), so those fell back to the plain `Urea [Moles/volume] in Serum or Plasma` (`3020779`) with medium or low certainty; second, `du-urea` (row 192) lacked a unit and values and carried a reference range `AF[34.24,55.16]` that is atypically low for `mmol/24h` (more consistent with `g/24h`), lowering certainty on the standard `[Moles/time]` mapping. Notice also that `3020779`, `3040661`, and `3014594` have `record_count` 0 in the OHDSI network counts compared to millions for BUN or mass-concentration Urea, showing that reliance on `record_count` alone would select the wrong analyte or property for Finnish SI Urea data.

#### Group 25

All four rows in group 25 could be mapped. Rows 206 (`kreapika`) and 207 (`p-kreapika`) are rapid/POC creatinine tests in `umol/l`, mapped to `Creatinine [Moles/volume] in Serum, Plasma or Blood` (46235076, since `kreapika` lacks a specimen prefix) and `Creatinine [Moles/volume] in Serum or Plasma` (3020564, since `p-` specifies plasma). Rows 208 and 209 (`p-traika`, Finnish `trombiiniaika`) represent thrombin time in plasma, supported by row 208's `s` unit and deciles 19-26 s; both map to `Thrombin time` (3036489), though a plain `Thrombin time in Platelet poor plasma by Coagulation assay` concept was missing from the candidate list (only control, heparinase, high-dose, and mixing-study variants appeared). Row 209 lacks a unit and numeric values (`evidence_level=name`), requiring low certainty.

#### Group 26

###### Group 26 Summary

- **High-certainty mappings (3 rows):** `210` (`b-la` in `mm/h`), `212` (`b-leuc` in `e9/l`), and `214` (`l-liuska` in `%`) all had clear codes, units, deciles, and reference ranges matching standard LOINC concepts (`3015183`, `3010813`, `3017354`).
- **Medium-certainty mappings (5 rows):** `211`, `213`, and `215` are unitless rows of `b-la`, `b-leuc`, and `l-liuska` mapped to the same LOINC concepts as their quantified counterparts (`reference_ranges` still confirmed `mm/h` and `%` for `211` and `215`). `218` (`u-levyepi` in `e6/l`) was mapped to methodless `3009220` (`in Urine sediment`, target `10*3/L`) rather than `3029879` (`in Urine by Automated count`, target `10*6/L`) because the code states no method, though `3029879` is a plausible alternative if `e6/l` implies automated urine particle analysis. `219` (`u-levyepi` in `u/field`) was mapped to `3001008` (`by Microscopy high power field`, 11.9M records) over methodless `1092204` (0 records) because `u/field` and deciles `0–2` indicate HPF microscopy.
- **Low-certainty mappings / candidate gaps (2 rows):**
  - `216` (`p-larvvva`, *Lupus anticoagulant, dilute Russell viper venom time, confirm* in Plasma) had **zero LOINC candidates** in the pool—only two SNOMED concepts (`4289228` `Dilute Russell viper venom time` and `4016516` `Russell viper venom time`). It was mapped with `low` certainty to `4289228`, but a LOINC `.confirm` concept in Plasma (Time or Ratio) is missing.
  - `217` (`reuma`, 100% missing values, no unit or specimen) lacked a plain quantitative LOINC `Rheumatoid factor [Units/volume] in Serum or Plasma` candidate (`loinc_name_guess` was `Rheumatoid factor in Serum`, which anchored on SNOMED `1246796` and left out LOINC `[Units/volume]`). Mapped with `low` certainty to SNOMED `37397812` (`Rheumatoid factor`, 266k records) to avoid inventing a specimen or `[Presence]`/`[Titer]` property.

#### Group 27

All 8 rows in group 27 could be mapped to in-target LOINC concepts, with high certainty for rows 221 (`e-mchp`), 222 (`f-calpro2`), 224 (`p-cl:`), and 225 (`p-crp.` with `mg/l`), and medium certainty for the remaining four rows. On row 220 (`cldinho`), the earlier pass guessed `in Stool` even though the local code omitted the `F-` specimen prefix, so `40764128` (`in Specimen`, 13,720 records) was preferred over `3966351` (`in Stool`, 0 records) while noting stool and toxin-gene alternatives. Row 223 (`fs-jc-pept`) has an unexplained `j` in the analyte string, though `fs-`, `nmol/l`, and deciles `0.37-1.8` fit fasting C-peptide (`3032836`, 0 OHDSI records). Row 226 (`p-crp.` without unit) lacked `UNIT` and values, but `reference_ranges` (`AF[,10] AM[,10]`) independently confirmed `mg/L`. Row 227 (`u-kemseul,prot`) had `value_missing_p` of 89.56% and ordinal deciles `1-2`, cleanly resolving to `[Presence]` (`3014051`) rather than a quantitative concentration.

#### Group 28

All 12 rows in group 28 could be mapped to standard `in_target` LOINC concepts. Two systematic patterns stood out in this group: (1) For `ap-na`, `cp-na`, and `vp-na`, the Finnish `-na` analyte (Natrium/Sodium) was mis-decoded by the upstream suffix parser as `Native preparation`, though `analyte_meaning` still identified `Natrium`, and LOINC models arterial/capillary/venous blood gas plasma electrolytes as `Arterial blood`, `Capillary blood`, and `Venous blood` rather than arterial/capillary/venous plasma. (2) Point-of-care (`pika`) codes such as `ca-ionpika`, `p-na-pika`, and `p-pctpika` had no rapid-test method variants in LOINC/candidates, whereas `fiddpika` matched `Fibrin D-dimer [Mass/volume] in Blood by Rapid immunoassay` (`42870366`), avoiding the earlier guess's generic `Fibrin D-dimer [Mass/volume] in Plasma` which missed both the rapid method and the available LOINC DDU/FEU distinctions.

#### Group 29

Twelve of 13 rows in group 29 could be mapped, while row 249 (`s-rnpo2ab`) was left unmapped because the candidate list contains RNA polymerase I, III, and I+II+III antibodies but no concept for RNA polymerase II Ab. Rows with units and values (`241`, `244`, `246`, `247`, `251`) mapped cleanly, with `s-c-ancif` (`244`, `245`) matching `Neutrophil cytoplasmic Ab.classic [Titer] in Serum by Immunofluorescence` and `s-dnan-ab` splitting cleanly by unit between `[Units/volume]` (`246`) and `[Titer]` (`247`). Rows missing units and values (`243`, `248`, `250`) required lower-certainty choices, and `40765954` for `pf-dnan-ab` (`243`) had to adopt `by Immunoassay` only because no methodless `[Units/volume]` concept for Pleural fluid dsDNA Ab was present. Notice that several `TEST_NAME` strings lack or truncate their specimen prefix (`-transferriini`, `scl-70-ab`, `transf-sat`), forcing specimen assumptions.

#### Group 30

All 18 rows in group 30 could be mapped to valid `in_target` concepts. Ten rows had units or reference ranges confirming the property (`as-mononuk`, `li-mononuk`, `pd-mononuk`, `pf-mononuk`, `sy-mononuk` with `%`, `b-inr` with `inr`, `p-probnp(k` with `ng/l`, `oma-na+epoc` and `u-ominp-h` with numeric deciles). Two notable gaps appeared in the candidate list: (1) no methodless LOINC concept was retrieved for `u-ominp-h` (`Specific gravity of Urine`, LOINC 2965-2), leaving only method-qualified LOINC concepts (`Test strip`, `Refractometry`, `Automated test strip`) or a zero-count SNOMED concept (`4147583`); and (2) `sy-mononuk` without a unit (row 269) had lower deciles `0.18, 0.38, 0.75` alongside `4..66`, suggesting mixed decimal fractions or absolute counts (`10*9/L`), for which no synovial `#/volume` candidate was retrieved. Clarifying local suffixes `-pt` (`b-inr-pt`), `(k` (`p-probnp(k`), and `-h` (`u-ominp-h`) from source system metadata would resolve remaining method and specimen ambiguities.

#### Group 31

All 12 rows in group 31 were mapped, as every analyte is a clear nucleic acid test (`nh` or `nho`). Two notable gaps appeared in the candidate and target tables: for row 273 (`-ebvnh` with `u/ml`), the exact match `648911` (`Epstein Barr virus DNA [Units/volume] (viral load) in Specimen by NAA with probe detection`) is marked `in_target=FALSE`, whereas all `in_target=TRUE` EBV concepts differ in either property (`[#/volume]`) or specimen (`Blood` or `Serum or Plasma`). For row 276 (`f-baktnho`), the candidate list lacked `Bacteria DNA [Presence] in Stool by NAA with probe detection`, forcing fallback to `1092116` (`in Specimen`). Additionally, local codes lacking specimen prefixes (`campnho`, `infbnho`, `pin3nho`) were mapped conservatively to `Specimen` rather than inferring `Stool` or `Respiratory system specimen`.

#### Group 32

All 14 rows in group 32 were mapped to in-target LOINC concepts. Two systematic data issues appeared in this group: first, the suffix decoder misread `-m` on `b-lymf-m` and `l-lymf-m` (rows 283, 284, 289, 290) as `Supine (lying down)`, whereas in Finnish hematology differential codes `-M` denotes manual microscopy (`by Manual count`)—fortunately the earlier guess still retrieved `3038058`. Second, `fb-leukosyytit/ima` (row 288) carries a fasting prefix (`fb-`) and an unexplained `/ima` suffix, while no fasting leukocyte concept existed in the candidate pool, requiring fallback to plain `3010813`. Additionally, row 285 (`b-lymfosyytit` with `%`) shows mixed unit scaling in `value_deciles` (0.276–0.433 as fractions alongside 11.1–40 as percentages), and rows 287 and 292 have `evidence_level` = `name` yet still carry clear `reference_ranges` that disambiguate concentration vs percentage.

#### Group 33

All five rows in group 33 were mapped to `in_target` LOINC concepts with strong alignment. Rows 297, 298, and 299 had explicit blood prefixes (`b-`) and `e9/l` units matching absolute eosinophil and basophil counts. Row 300 (`basofiilit,absoluuttiset`) lacked an explicit specimen prefix, so blood was inferred from the `0.02-0.08 e9/l` value distribution (`medium` certainty). Row 301 (`l-lylymfosyytit,absoluuttiset/tvk`) had a misleading local label containing `absoluuttiset`, but its `l-ly` prefix, `%` unit, `21-43` deciles, and `[20,45]` reference range clearly proved it is `Lymphocytes/Leukocytes in Blood` rather than an absolute count.

#### Group 34

All 15 rows in group 34 were mapped to in-target LOINC concepts. Most rows (302-313, 315) had clear analyte, specimen, and unit or reference-range evidence, with automated versus manual methods explicitly indicated by automaatio and mikroskopointi where present and left unspecified otherwise. Row 314 (u-erytdys) was the main challenge: the candidate pool lacked a plain Erythrocytes.dysmorphic concept without sediment or Light microscopy, and the absence of units and numeric values left ambiguity between [Presence], %, and #/volume. Row 316 (u-leukosyytit,virtsatieinfektionseulonta without unit or values) was mapped to [Presence] per the screening-test rule with 100% missing values, though [#/volume] remains a plausible alternative if quantitative values were simply unrecorded.

#### Group 35

All 15 rows in group 35 could be assigned a candidate, with strong confidence for the tumor markers (`p-ca19-9`, `s-ca19-9`, `p-cea`, `s-cea`, and `pf-cea` with unit) and parainfluenza 2/3 antigens (`-pin2ag`, `-pin3ag`). Two candidate-retrieval gaps stood out: first, for `s-aspeag` (row 327), the earlier guess `Aspergillus sp Ag in Serum` (missing a property bracket) retrieved almost exclusively LOINC `Aspergillus ... Ab` (antibody) concepts and zero LOINC Aspergillus/galactomannan antigen concepts, leaving only SNOMED `37171779` (`Aspergillus Ag arbitrary concentration in serum`, `record_count` 0); second, for `ly-hla` (row 320), no general `HLA Ag [Type]` or `HLA Ag [Type] in Lymphocytes/Leukocytes` LOINC concept was present among candidates, forcing a low-certainty fallback to `3034614` (`HLA Ag [Interpretation]`). Additionally, rows 324 and 331 carry quantitative `reference_ranges` despite being labeled `evidence_level` = `name`, which still proved useful for confirming `[Mass/volume]`.

#### Group 36

All 10 rows in group 36 were mapped to `in_target` LOINC concepts: 9 ionized calcium rows (`332`-`340`) and 1 ionized magnesium row (`341`). **High-confidence mappings** were straightforward for `cb-kalsium,ionisoitunut` (`332`, `3035279`), `p-kalsium,ionisoitunut` (`337`, `3021347`), `s-kalsium,ionisoitunut` (`339`, `3021347`), and `s-mg-ion` (`341`, `3021197`). **Gaps in the candidate list**: (1) Rows `334`, `335` (`fp-kalsium,ionisoitunut`), and `336` (`fs-kalsium,ionisoitunut`) indicate a fasting sample, but no `--fasting` ionized calcium concept appeared in the candidates, so they fell back to plain `Calcium.ionized [Moles/volume] in Serum or Plasma` (`3021347`). (2) Row `338` (`pt-kalsium,ionisoitunut`) carries the `pt-` (Patient) prefix; no systemless or `in Patient` concept was available, so it was mapped with `low` certainty to `Calcium.ionized [Moles/volume] in Blood` (`3021119`) with `3021347` noted as an alternative. **Data note**: Rows `333`, `335`, and `340` lacked units and numeric values (`evidence_level = name`), though row `340` still carried `reference_ranges` (`[1.15,1.3]`) confirming `mmol/l`.

#### Group 37

All 7 rows in group 37 were mapped to in-target LOINC `[Moles/volume]` ionized calcium concepts. Rows 343 and 344 (`cb-`) map cleanly to the capillary blood pH 7.4-adjusted concept (`3039602`), rows 347 and 348 (`s-`) to the serum/plasma pH 7.4-adjusted concept (`3016431`), and row 346 (`s-...aktuaalisessaph:ssa`) to the unadjusted serum/plasma concept (`3021347`). Rows 342 and 345 omit the specimen prefix entirely (`-kalsium...` and `kalsium...`), so they were mapped to Serum or Plasma (`3016431`) with `medium` certainty and Blood (`3048816`) noted as an alternative. The candidate list contained every needed concept with no gaps; the only process gap is that rows 344 and 348 lack `UNIT` values in the extract despite clearly representing the same SI-unit tests as rows 343 and 347.

#### Group 38

All five rows in group 38 mapped cleanly to `in_target` LOINC concepts with `mmol/L` target units. Rows 349 (`fp-glukoosi(gluk.ras2h)`), 350 (`glukoosi(verikaasulaite),valtimoveri`), 351 (`laktaatti(verikaasulaite),kapillaariveri`), and 353 (`p-glukoosi,60min-näyterasituksessa`) had full `name+unit+values` or `name+unit` evidence matching the standard unquantified-dose OGTT and blood gas concepts. Row 352 (`laktaatti(verikaasulaite),kapillaariveri`) lacked both unit and values (`evidence_level` = `name`), so it was mapped to `3028271` at `medium` certainty based on Finnish SI reporting convention. The earlier pass's guesses were accurate in this group, though the OGTT guesses could be separated from dose-specific variants (such as 75 g or 100 g glucose PO) by noting that local test names here do not specify the glucose load dose.

#### Group 39

All 5 rows in group 39 could be mapped to in-target LOINC concepts. For `p-pthrp` (rows 357 and 358), the match to `Parathyrin related protein [Moles/volume] in Serum or Plasma` (`3033670`) is straightforward, with row 358's missing unit resolved by its `pmol/L`-scale reference ranges (`AF[0,1.3]`, `AM[0,1.83]`). For `fp-pth` (rows 354-356), the candidate list lacked any `--fasting` Parathyrin concept or plain unqualified `Parathyrin` concept, so all three rows were mapped to the standard `Parathyrin.intact` concepts (`3000067` for `ng/L` in rows 354 and 356, and `3010566` for `pmol/L` in row 355) with `medium` certainty; row 356 had no `UNIT` or values, but its reference ranges (`13.72-67.56`) clearly indicated `ng/L` (`[Mass/volume]`).

#### Group 40

All 20 rows in group 40 were mapped to `in_target` LOINC concepts. Rows 360–378 are Rheumatoid factor (`rf`) tests across serum, plasma, fasting serum/plasma, pleural fluid (`pf-rf`), synovial fluid (`sy-rf`), and unprefixed `rf`, while row 359 (`-tbvr`) is an unrelated acid-fast stain grouped by string similarity (`-rf` / `-vr`). No `--fasting` Rheumatoid factor concept exists in LOINC/the candidate list for `fp-rf` and `fs-rf` (nor a `[Presence]` in `Serum or Plasma` for `fp-rf-o`), so the corresponding non-fasting serum/plasma or serum concepts were chosen. For `-tbvr` (row 359), the earlier guess assumed a species-specific `Mycobacterium tuberculosis` acid-fast stain concept, whereas LOINC models acid-fast smears generically as `Microscopic observation [Presence] in Specimen by Acid fast stain` (`43054991`). For bare `rf` (rows 371–372), `in Specimen` (`1091917`) avoids assuming a specimen, though `in Serum or Plasma` (`3021614`) is listed as a practical alternative given its 3.6M record count.

#### Group 41

In group 41, 5 of 8 rows could be mapped: `-cv19ag5` (379) to SARS-CoV-2 Ag rapid test in respiratory system specimen (`723477`), `cd4/cd8` (380) to the CD4/CD8 ratio in unspecified specimen (`3020073`), and all three `p-bnp` rows (384, 385, 386) to `3011960` (Natriuretic peptide B [Mass/volume] in Serum or Plasma). All three `p-antifxa` rows (381, 382, 383) could not be mapped because the candidate list only contained drug-specific heparin concepts (`40769146` Heparin unfractionated and `3045452` LMW Heparin) or `3012343` in Nonbiological fluid, lacking a generic Heparin or anti-factor Xa activity concept in plasma/platelet-poor plasma even though `loinc_name_guess` was `Heparin [Units/volume] in Plasma`. Notably, row 385 (`p-bnp` with `ng/ml`, n=14) has reference ranges `[,100]` that match `ng/L`, indicating a source-system unit typo that downstream harmonization to `ng/L` should guard against, and `40757349` (CD4/CD8 ratio in Blood) carries `target_unit = %` despite being a `# Ratio`.

#### Group 42

All 5 rows in group 42 were mapped. **Mapped cleanly:** `390` (`sy-mononukleaarisetleukosyytit,nivelnesteestä`) mapped directly to the unmethoded LOINC concept `3012215`, and `387` (`pölyerittely,ige:vat(s-)`) matched `3021147` supported by `u/ml` values and `<0.35` reference range. **Gaps in candidates / vocabulary trade-offs:** For `388` and `389` (`s-ch100al`), no LOINC candidate matched a 100% hemolytic alternative pathway assay without adding `AH50` and `by Immunoassay` (`44817194`), so `in_target` SNOMED concepts (`37174451` for `%` in row 388, `37173177` for un-united row 389) were chosen instead. For `391` (`sy-polymorfologisetleukosyytit,nivelnesteestä`), no `Polymorphonuclear cells/100 leukocytes in Synovial fluid` candidate was retrieved (the `Polymorphonuclear cells/100 leukocytes` candidates were all `in_target = FALSE` and wrong specimens), so the complementary `in_target` LOINC concept `3006571` (`Granulocytes/Leukocytes in Synovial fluid`) was chosen.

#### Group 43

All seven rows in group 43 were mapped to `in_target` LOINC concepts. Four rows (392, 396, 397, 398) matched with high certainty: `fp-triglyseriditplasmasta` (392) matched the `--fasting` triglyceride concept (`3048773`), `ph,seerumista,osatutk` (396) was confirmed by both its deciles and reference ranges despite a missing unit, and both calculated free testosterone rows (397, 398) explicitly stated `laskettu` and `pmol/l`. Three rows had medium certainty due to minor gaps: row 393 lacked a unit and values, row 394 (`paastoseeruminkalsium-ioni.aktuaali`) specified fasting (`paasto-`) which has no `--fasting` LOINC candidate for ionized calcium so it fell back to the plain actual ionized calcium concept (`3021347`), and row 395 (`perusterveyspakettikol`) abbreviated cholesterol without naming a specimen.

#### Group 44

All three rows in group 44 could be mapped to in-target LOINC concepts. Row 399 (`fibriinind-dimeerit,pikatesti(3939b-fidd-o)`) was a good example where the `-o` suffix would suggest qualitative, but `value_missing_p` = 0, `UNIT` = `mg/l`, and `pikatesti` in `TEST_NAME` clearly indicated quantitative `Fibrin D-dimer [Mass/volume] in Blood by Rapid immunoassay` (`42870366`), whereas the earlier guess (`Fibrin D-dimer [Mass/volume] in Blood`) missed the rapid test qualifier. Rows 400 and 401 (`fibriinind-dimeerit,plasmasta(p-fidd)`) were mapped to `Fibrin D-dimer FEU [Mass/volume] in Platelet poor plasma` (`3051714`) with medium certainty: no plain LOINC `[Mass/volume]` concept in Platelet poor plasma without FEU/DDU appeared in the candidate list, though the `[0.1,0.5]` reference range aligns with FEU (`0.5 mg/L` cutoff). In row 401, `UNIT` and numeric values were missing, so `reference_ranges` and the absence of a qualitative suffix were essential to avoid misclassifying it as `[Presence]`.

#### Group 45

All 5 rows in group 45 were mapped cleanly. Rows 402, 404, and 405 have strong evidence (`name+unit+values`) confirming exact LOINC matches (`37019676`, `3020564`, and `3005785`), while rows 403 and 406 are unitless `name`-only rows for `fp-renin-m` and `p-kreatiinikinaasi,mb-alayksikkö,massa`. One minor vocabulary gap is that `fp-renin-m` specifies both fasting (`fP-`) and supine (`-m`), whereas LOINC only provides `--supine` without a combined `--fasting+supine` timing qualifier; additionally, `37019676` has a target unit of `[iU]/L` while `3011985` (`Renin [Units/volume] in Plasma`) uses `10*-3.[iU]/L` (mU/L), though both convert cleanly within `[Units/volume]`.

#### Group 46

All 15 rows in group 46 (407-421) could be mapped to standard in-target LOINC concepts. The group mixes hemoglobin point-of-care tests across arterial, venous, and unspecified blood (407-409, 420-421), CRP across plasma, serum, fasting serum, and unspecified-specimen POC (411-414, 418-419), plasma POC creatinine (415-416), celiac HLA typing (410), and flow-volume spirometry (417). Candidate gaps were minor qualifier mismatches: there is no `--fasting` CRP concept for `fs-c-reaktiivinenproteiini` (412), no Blood/Molecular genetics Presence concept for `b-hlakeli` (410, where `HLA-DQ2 and HLA-DQ8 [Interpretation]` was the closest fit), and no generic point-of-care method qualifier for `-vt` (`vieritutkimus`) rows. Notice that for `c-reaktiivinenproteiini,vieritutkimus` (411), the earlier guess `C reactive protein [Mass/volume] in Serum or Plasma` assumed Serum or Plasma even though the code states no specimen and POC CRP frequently uses whole blood, making `Serum, Plasma or Blood` (`1091617`) a safer match. Also, `pt-fvspio` (417) appears to be a truncated/misspelled spelling of `pt-fvspiro`, which was still resolvable via `analyte_meaning`.

#### Group 47

All 15 rows in group 47 were mapped to standard in-target LOINC concepts. Most rows (`p-aptt`, `p-bil-kj`, `s-bil-kj`, `s-pinp`, `s-tymidk`, and `hemoglobiini,pikatesti,veri`) had unambiguous matches supported by units, value deciles, and/or reference ranges, including the unitless rows where reference ranges or deciles pinned down the property. Two candidate gaps/ambiguities stand out: (1) for row 422 (`b-hb-ief`), no `Hemoglobin pattern [Interpretation] in Blood by Isoelectric focusing` concept was present in the candidate list, forcing a choice between `by Electrophoresis` (3053000) and the methodless `Hemoglobin pattern [Interpretation] in Blood` (3015697); (2) for rows 423-424 (`hemoglobiini,pikatesti,veri`), no point-of-care/rapid-test method qualifier was available, though `Hemoglobin [Mass/volume] in Blood` (3000963) fits accurately; and (3) for rows 435-436 (`tromboplastiiniaika,inr-tulostus`), the earlier guess assumed `Platelet poor plasma` (3022217), whereas the local code states no specimen and could cover both plasma and whole-blood POC INR, making `INR in Platelet poor plasma or blood by Coagulation assay` (3042605) a more faithful fit with `3022217` as an alternative.

#### Group 48

All 8 rows in group 48 were successfully mapped to `in_target` LOINC concepts covering four distinct analytes: free/total PSA ratio (`3001784`, rows 437–438), free Protein S antigen (`3020629`, rows 439–440), PAPP-A in units/volume (`3021584`, rows 441–442), and nuclear RNP antibodies (`3006999`, rows 443–444). The candidate pool contained the exact LOINC concepts needed for every row, and the earlier guesses were accurate pointers. Note that for rows 438, 443, and 444 (`evidence_level = name`), `value_missing_p` was 100% and `UNIT` was empty, though `reference_ranges` still provided strong confirmation of `%` for row 438 (`AM[26,100]`) and quantitative `[Units/volume]` for row 443 (`AF[,5]`); row 444 had no unit, values, or reference ranges and a slightly truncated Finnish name (`vasta-ainee`), lowering certainty to `medium`. For row 441 (`plasmaproteiinia,raskauteenliittyvä`), no specimen prefix was present because `plasmaproteiini` is part of the analyte name, so certainty was set to `medium`.

#### Group 49

All 16 rows in group 49 could be mapped using the pooled candidate list. The group covers five distinct analytes: blood/leukocyte eosinophils (`b-eosin`, `eosin`, `l-eosin`), stool Yersinia culture (`f-yersvi`), serum estradiol (`s-estdio`), serum hepcidin (`s-hepsid`), and urine osmolality (`u-osmoie`, `u-osmole`). Two data quirks stood out: `u-osmoie` (rows 457-458) is a clear spelling/OCR variant of `u-osmole`, and `s-hepsid` row 454 carries `mmol/l` (likely a local unit typo for `nmol/l`, though still `[Moles/volume]`). For the unprefixed `eosin` rows (447-448), the 1-6% reference range supports blood leukocyte differential (`Eosinophils/Leukocytes in Blood`), though `Eosinophils/Leukocytes in Specimen` remains an alternative because no specimen is named in the code. No required LOINC concepts were missing from the candidate list.

#### Group 50

All five rows in group 50 could be mapped to `in_target` LOINC concepts. Rows 461 and 462 (`s-bupre` with `ng/ml` and `ug/l`) map cleanly to `Buprenorphine [Mass/volume] in Serum or Plasma`, and row 463 (`s-bupre` without a unit) maps to the same concept with `medium` certainty due to the missing unit and high `value_missing_p`. Row 464 (`u-bupre-o`, `U -Buprenorfiini (kval)`) maps directly to `Buprenorphine [Presence] in Urine` without adding an unstated screening method. Row 465 (`u-buprect`, `U -Buprenorfiini, varmistus`) maps to `Buprenorphine [Presence] in Urine by Confirmatory method` based on 100% missing numeric values and N/A flags, with `Buprenorphine [Mass/volume] in Urine by Confirmatory method` noted as an alternative because the Finnish code name does not state whether the confirmation is qualitative or quantitative. The candidate list covered all needed concepts well, and the earlier pass guesses were accurate for this group.

#### Group 51

All 14 rows in group 51 were mapped across four analytes: total vitamin B12 (`3009035`), holotranscobalamin II (`43054903`), CSF amyloid beta 42 (`3042810`), and urine albumin/creatinine ratio (`3020682`).

- **Truncated Finnish names and missing specimen prefixes:** `b12-vitamiini,transkobalamiiniii:eens` (rows 468–469) is truncated from *transkobalamiini II:een sitoutunut* (B12 bound to transcobalamin II, i.e., holotranscobalamin II) and lacks a specimen prefix, as does `b12-vitamiini` (rows 466–467). For `s-b12-vitamiini(ko)` (row 477), the `(ko)` suffix (*kokonais* = total) and the reference range (~150–660 pmol/L) confirmed total cobalamin rather than active B12.
- **Candidate granularity:** `nu-albkre` (rows 473–474) specifies night/morning urine (`nU-`), whereas the retrieved candidates only included generic `in Urine` (`3020682`) and `in 24 hour Urine`; a first-morning urine albumin/creatinine concept was not in the candidate set.
- **Evidence gaps:** Rows 467, 469, 476, and 479 lacked both units and numeric values (`evidence_level = name`), though row 479 still carried reference ranges (`0-3.14`) that reliably pointed to `mg/mmol` (`g/mol`).

#### Group 52

All 9 rows in group 52 could be mapped to in-target LOINC concepts. Rows 482-487 cover Immunoglobulin M (`igm`, `li-igm`, `p-igm`, `s-igm`), where `li-igm` maps cleanly to `IgM [Mass/volume] in Cerebral spinal fluid` (`3006706`) and `p-igm`/`s-igm` (plus unprefixed `igm` with `g/l`) map to `IgM [Mass/volume] in Serum or Plasma` (`3028026`). For the three immunoglobulin heavy chain gene rearrangement codes (`b-igh-d`, `bm-igh-d`, `ts-igh-d`), the earlier guesses used `IGH gene rearrangement ... by Molecular genetics method`, which do not exist as exact LOINC names because LOINC names those molecular genetics tests `HC gene rearrangements [Presence] ... by Molecular genetics method` (`3017312` for Blood or Tissue, `40763629` for Bone marrow), while reserving `IGH gene rearrangements` in this candidate pool for FISH (`21492159`). Pooled search still retrieved the correct `HC gene rearrangements` concepts at ~0.86-0.88, avoiding the method error of picking the FISH candidate.

#### Group 53

All 11 rows in group 53 were mapped cleanly. One candidate gap appeared on row 492 (`cb-hba1c`, Capillary blood), where no Capillary blood HbA1c concept exists in the candidate list and it was mapped to `Blood` (`40762352`, `Hemoglobin A1c/Hemoglobin.total in Blood by IFCC protocol`). Notice also that OMOP lists `target_unit = %` for `40762352`, even though LOINC's IFCC protocol concept specifically represents `mmol/mol` reporting (as confirmed by rows 490–492 with `mmol/mol` units and `[20, 42]` reference ranges), and row 489 (`b-hba1c`, `%`) has anomalously high `reference_ranges` (`AF[10.06,19.64]`) despite clear NGSP `%` deciles (`[5.3..8.5]`).

#### Group 54

All 8 rows in group 54 could be mapped to in-target LOINC concepts.

- **Cystatin C (`p-kysc`, `s-kysc`; rows 502, 503, 506, 507)**: Straightforward mapping to `3030366` (*Cystatin C [Mass/volume] in Serum or Plasma*), with `certainty` lowered to `medium` for row 503 due to missing `UNIT` and numeric values (though `reference_ranges` confirm `mg/l`).
- **Phosphorylated tau (`li-fostau`; rows 500, 501)**: The candidate list lacked an un-qualified *Tau protein.phosphorylated [Mass/volume] in Cerebral spinal fluid* concept (which was the earlier pass's guess), leaving only `43055225` (*Phosphorylated tau 181 [Mass/volume] in Cerebral spinal fluid by Immunoassay*). The `ng/l` unit and `<65 ng/l` reference ranges clearly distinguish it from total tau (`3000242`), and clinically CSF phospho-tau assays target p-tau181 by immunoassay, though adding a methodless/site-generic LOINC candidate if one exists would improve exactness.
- **Protein C (`p-pc`; rows 504, 505)**: The candidate list lacked a methodless *Protein C actual/normal in Platelet poor plasma* LOINC concept, forcing a choice between Coagulation assay (`3020287`) and Chromogenic method (`3037384`). `3020287` was chosen by `record_count`, though Finnish `P -PC` assays frequently use chromogenic methods as well.

#### Group 55

All 16 rows in group 55 could be mapped to in-target LOINC concepts. Rows 509-521 cover routine plasma/serum TSH (`3009201`), osteocalcin (`3028772`), total T4 (`3014620`), and mass/molar theophylline (`3016072`, `3018851`); note row 520 (`s-tsh` with `u/l` at 0% unit_share) has deciles `[0.46..3.74]` showing `u/l` is a source typo for `mU/l`, and rows 512 and 521 lack units/values in the extract but still carry mIU/L reference ranges. For row 508 (`p-troponiinit`), `TEST_NAME` lacks an explicit high-sensitivity qualifier, but the `ng/l` unit and `0-14.3` reference range identify high-sensitivity cardiac Troponin T (`40769783`), with `3019800` listed as an alternative. For rows 522-523 (`us-tsh`), no `Thyrotropin [Units/volume] in Cord serum` concept is present in the candidate list, so `42870560` (`in Cord blood`, target_unit `10*-6.[iU]/L`) was chosen with lowered certainty.

#### Group 56

All four rows in group 56 (`hdl/kol` and `hdl/kol.`) map cleanly to **3023884** (`Cholesterol in HDL/Cholesterol.total [Mass Ratio] in Serum or Plasma`). Rows 524 and 526 have `name+unit+values` evidence (`%` and deciles 21-50) supporting `high` certainty, whereas rows 525 and 527 have only `name` evidence (1% unitless share with 100% missing values) and are graded `medium` certainty. Note that while Finnish laboratories measure cholesterol in `mmol/l`, the molar ratio and mass ratio of HDL cholesterol to total cholesterol are mathematically identical (same molecular weight in numerator and denominator), and `3023884` (`target_unit` `1`, 5.1M records) is clearly preferable to `42868674` (`[Molar ratio]`, `target_unit` `/10*3`, 0 records). The candidate list was complete and the earlier pass's guess retrieved the right concepts.

#### Group 57

All 17 rows in group 57 were mapped to `in_target = TRUE` LOINC concepts, though three recurring issues lowered certainty on several rows. First, the earlier pass's guess anchored `pt-ekghoi` (row 538) to `12 lead EKG panel` (`3044889`, score 1.000) even though `pt-ekghoi` does not specify 12 leads, so `EKG study` (`3013512`, 19.5M records) was chosen instead. Second, the candidate list lacked a `--fasting` molar serum/plasma cortisol concept for `fs-korsol` (row 529, only `--pre 12 hour fast` in mass concentration was present) and lacked a methodless `Microscopic observation [Identifier] in Vaginal fluid` concept for `fl-gyn-hoi` (row 528), forcing fallback to plain cortisol (`3036481`) and `by Wet preparation` (`3021466`). Third, the undecoded local `-hoi` suffix on `fl-gyn-hoi`, `p-lakthoi`, and `pt-ekghoi` (without `LongName` entries) and missing units on `p-mypa` (row 537) and `s-meoh` (row 542) introduced ambiguity that should be verified against local laboratory manuals.

#### Group 58

All 6 rows in group 58 could be mapped. Rows 545 (`b-diffi,l-eos`), 547 (`b-kdiffi,mono` with `%`), 549 (`konediffi,lym`), and 550 (`konediffi,neuttot`) had clear component, unit, value distribution, and method signals (`diffi` unstated vs `kdiffi`/`konediffi` automated) and mapped with high certainty to standard LOINC concepts. Row 548 (`b-kdiffi,mono` with missing unit and values) was mapped to `%` as the typical differential fraction with `low` certainty and the `[#/volume]` concept (`3033575`) noted as an alternative. Row 546 (`b-diffi-kd`, an order/panel code with 100% missing values) highlighted a gap in the LOINC candidate pool: `WBC Differential panel - Blood by Automated count` was guessed in the earlier pass but did not appear among the retrieved LOINC candidates (which only included `CBC W Auto Differential panel - Blood` and `Leukogram panel - Blood`), so the SNOMED concept `37174416` (`Differential count of white blood cells by automated method`, record_count 0) was chosen as the closest target match.

#### Group 59

All 11 rows in group 59 represent potassium measurements across arterial blood (`ab-k`), capillary blood (`cb-k`), 24-hour urine (`du-k`), fasting plasma (`fp-k`), plasma (`p-k`), serum (`s-k`), and urine (`u-k`), and all 11 could be mapped to `in_target` LOINC concepts. The only notable candidate gap is for row 555 (`fp-k`, fasting plasma potassium): the earlier guess suggested `Potassium [Moles/volume] in Serum or Plasma --fasting`, which was not present in the candidate list (LOINC does not typically define a fasting potassium concept, so it fell back to the plain `3023103` concept). For rows missing `UNIT` (`554`, `557`, `559`, `561`), the observed `value_deciles` and/or `reference_ranges` cleanly confirmed the molar units (`mmol/24h` for `du-k`, `mmol/l` for `p-k`, `s-k`, and `u-k`).

#### Group 60

All 12 rows in group 60 (calcium across 24-hour urine, fasting plasma/serum, plasma, serum, and spot urine) were mapped cleanly to standard LOINC concepts. The main candidate gap was for the fasting codes `fp-ca` (rows 565, 566) and `fs-ca` (row 567): the earlier pass guessed `Calcium [Moles/volume] in Serum or Plasma --fasting`, which was not present in the candidate list, so they fell back to the plain `Calcium [Moles/volume] in Serum or Plasma` (`3015377`) with `medium` certainty. Row 570 (`s-ca` with `UNIT` `g/l`, `n=13`, `0%` unit share, no values or reference ranges) illustrates a potential source-unit typo where following the `name+unit` rule yields `[Mass/volume]` (`3006906`) with `low` certainty while flagging `[Moles/volume]` (`3015377`) as an alternative.

#### Group 61

All 13 rows in group 61 (sodium across capillary blood, 24-hour urine, fasting plasma, plasma, serum, and spot urine, plus serum lithium) were mapped to in-target LOINC concepts. The only candidate gap was for `fp-na` (rows 577 and 578), where no `--fasting` Sodium candidate was retrieved so the plain `Sodium [Moles/volume] in Serum or Plasma` (`3019550`) was chosen with lowered certainty. For `du-na` (row 575), `MEASUREMENT_UNIT` arrived as `mmol` while `UNIT` was corrected to `mmol/24h`, and both the 24-hour urine prefix and the deciles/reference ranges (`77-274`, ref `127-240`) confirm `Moles/time` (`3002079`). Even when `UNIT` was missing (rows 580, 582, 584, 586), `reference_ranges` or `value_deciles` cleanly confirmed `mmol/l` over mass units.

#### Group 62

All 14 rows in group 62 could be mapped to `in_target` LOINC concepts. Clear `high`-certainty mappings were achieved for `b-everoli`, `b-tacro`, `b-trombos`, `du-tilavu`, `fp-kolhdl`, and `s-tygl-va` when units and/or numeric distributions were present (`row_id` 587, 589, 591, 593, 595, 599), while unitless sibling rows (`row_id` 588, 590, 594, 600) were mapped to the same concepts at `medium` certainty (assisted by reference ranges on `b-tacro` and `s-tygl-va`). Key caveats: (1) `fp-kolhdl` (`row_id` 595) explicitly specifies fasting plasma, but no `--fasting` HDL cholesterol concept existed in the candidates, so the plain `Cholesterol in HDL [Moles/volume] in Serum or Plasma` was chosen per rule 3; (2) `koivu` (`row_id` 596, 597) lacks a specimen prefix and `IgE` in the string, though `u/ml` units and `0-0.35` reference ranges confirm allergen-specific IgE, mapped to `Silver Birch` (standard *Betula verrucosa* t3 allergen) at `medium` certainty; (3) `s-kipa` (`row_id` 598) has 39,615 records with 100% missing values and no `LongName`, reflecting a local thyroid panel order code (`KiPa` = kilpirauhaspaneeli) mapped at `low` certainty to `Free T4 and TSH panel - Serum or Plasma` because no generic thyroid panel concept was in the candidate list and exact bundled analytes cannot be verified from the code alone.


## group-size-100

### 2_GuessLoincName

#### Group 1

This group consists entirely of antibody, serology, and allergen-specific IgE tests (`-ab`, `-abg`, `-abm`, `-e`, `vasta-aineet`). Key ambiguities and data issues in this batch: (1) Many rows have `evidence_level = name` with `value_missing_p` near 100% yet still carry numeric `reference_ranges` cutoffs (such as `li-borrabm` row 2 with `[,3]`, `s-ttgaba` row 51 with `[0,7]`, and `s-ihotab` row 23 with `[0,10]`), making it unclear without sample text values whether labs report them as qualitative statements, titers, or unit concentrations; (2) `s-hivab` (row 20) reports small unitless values `[0.067..0.091]`, likely representing an S/CO ratio or index rather than a standard concentration or qualitative flag; (3) several local codes are descriptive Finnish strings without `LongName` (`s-tuma,vasta-aineet` for ANA, `sentromeeri(cnpb),vasta-aineet`, `s-sjögreninsyndroma,...`, `treponemapallidum,vasta-aineet`, `tyreoglobuliini,vasta-aineet`), three of which omit the specimen entirely (`sentromeeri(cnpb)`, `treponemapallidum`, `tyreoglobuliini`) while `sjögreninsyndroma,b(la)vasta-aineet,seerumista` embeds it in text; and (4) `s-chpnabg` and `s-psolab` split across `titre` and `u/ml` rows representing distinct LOINC properties (`[Titer]` vs `[Units/volume]`). Including the most common non-numeric result strings (e.g. `neg`/`pos` vs `<7` or `1:80`) on high-missingness rows would substantially help distinguish `[Presence]` from numeric/titer concepts.

#### Group 2

This group consists entirely of local glucose and oral glucose tolerance test (OGTT) variants, highlighting several systematic data and parsing issues: 1) **False-positive suffix decoding**: `suffix_meaning` mechanically decoded `-p` in `fp-gluk-p` and `p-gluk-p` as `Upright (standing)`, which is clinically implausible for glucose (the ref range `[4, 6.1]` confirms standard fasting glucose, and `-p` likely stands for *pikatesti*/POCT or *paasto*). Restricting `-P` suffix decoding to analytes where posture applies (e.g. renin, aldosterone) would prevent misleading hints. 2) **Ambiguity between `--baseline` and `--fasting`**: Codes like `fp-gluk0`, `fp-glukgr0`, and `p-gluk0` represent the 0-minute OGTT sample (taken fasting), whereas LOINC separates `--fasting` from `--baseline` challenge timepoints; knowing whether a code was ordered as part of an OGTT panel (`Pt-Gluk-R` / `Pt-Gluk-R1`) would disambiguate them. 3) **Truncation and local suffixes**: Codes show 8-character truncation (`p-gluk(2` for 2-hour OGTT), trailing punctuation (`p-gluk:`), and unclear local qualifiers (`cb-glukr`, `p-gluk,tk`, `p-gluk-vt/0m`), where knowing the local laboratory catalog or ordering panel name would clarify whether `,tk` or `-p` indicates a point-of-care method or site.

#### Group 3

Several data issues and ambiguities stood out in group 3: (1) **Unit entry errors**: `p-uraat` (row 123) and `s-uraat` (row 147) carry `mmol/l` at 0-1% `unit_share`, but their values (244-503) and reference ranges (155-480) are clearly `umol/l`. (2) **Misleading suffix decoding**: `b-hb-p` (rows 95-96) had `-p` decoded as `Upright (standing)`, whereas in Finnish local codes `-p` / `-pt` on hemoglobin commonly denotes point-of-care (`pikatesti`) or plasma rather than posture. (3) **Ambiguous legacy abbreviations**: `p-b12-bc` (rows 118-119) decodes literally as Vitamin B12 binding capacity, yet its observed deciles (48-119 pmol/l) sit right in the holotranscobalamin (active B12) range rather than total B12 binding capacity; `s-statabg` (row 138) could be either *Stachybotrys atra* IgG (matching `s-stchabe` next to it) or *Staphylococcus aureus* alpha-toxin IgG; `li-borabmv` / `s-borabmv` (`mv`) most likely denotes IgM antibodies (`M-vasta-aineet`), though a combined IgM/IgG or VlsE assay is also possible. (4) **Local prefixes/concatenations**: `xxbaso` (row 159) uses a placeholder prefix `xx`, `y.pse3aba` (row 160) drops the `S-` prefix so `Yersinia` looks like a specimen prefix, and `vb-he-tase,vb-ph` (row 158) bundles the panel name with the sub-test name. Adding common Finnish microbiology 2+2 organism codes and local POC suffixes (`-vt`, `-pt`, `-poc`, `-tk`) to the code decoder would reduce ambiguity in future batches.

#### Group 4

Several systematic patterns and edge cases stood out in group 4: 1) **False suffix decoding on sodium codes**: `ap-na`, `cp-na`, and `vp-na` had `suffix_meaning` set to `Native preparation` because the parser matched `-na` as a suffix (`Na` = Natrium/sodium), while missing the arterial (`aP`), capillary (`cP`), and venous (`vP`) plasma system prefixes. Fixing the prefix table and blocking analyte-matching as suffixes would prevent this. 2) **Truncated/run-together mnemonics without prefixes**: `cldinho` (`F-CldiNhO`, *Clostridioides difficile* nucleic acid qualitative) and `p-larvvva` (`P-LaRVVVa`, lupus anticoagulant dRVVT confirm) lack standard punctuation and were opaque until parsed as Finnish abbreviation components. 3) **Ambiguous local codes**: `s-aspvere` has clear allergen-IgE-like values (`0..0.03 u/ml`), suggesting *Aspergillus* IgE, though `vere` is unclear; `ts-pad-ev` (`Tissue`, `PAD`) represents a surgical pathology note/study without an exact LOINC analyte equivalent. 4) **Compound/concatenated names**: `p-krea+gfr,pt-gfre-md` combines two test codes, but the `ml/min/173m2` unit and `[40..103]` deciles confirm the row represents only the MDRD eGFR result. 5) **High numeric missingness on titer/qualitative cutoffs**: `s-c-ancif` (row 241) has 99.81% missing numeric values despite a numeric reference range `[0,20]`, likely because negative titers are stored as `<20` strings; capturing inequality/non-numeric sample values in a summary column would resolve whether such rows are reported as titers or presence.

#### Group 5

Several nucleic acid tests in this group (`-bokanho`, `-chtrnho`, `-ebvnh`, `campnho`, `infbnho`, `pin3nho`) lack a specimen prefix, requiring generic `in Specimen` guesses even when clinically the sample is almost always respiratory, urogenital, or stool; knowing the typical clinical specimen distribution from order context would narrow LOINC matches. Additionally, `f-baktnho` (`Bakteeri, nukleiinihappo (kval)`) in Finnish practice usually represents a multiplex enteric bacterial PCR panel rather than a single generic bacterial DNA assay, which is ambiguous without sub-component result structure. For quantitative viral loads (`-ebvnh`, `p-cmvnh`) with missing units, both `IU/ml` (`[Units/volume]`) and `copies/ml` (`[#/volume]`) are plausible in historical data, and `p-cmvnh` row 280 shows a numeric reference range (`[,20.08]`) despite having no unit recorded.

#### Group 6

A major systematic gotcha in this group was the automated `suffix_meaning` decoder misreading `-M` in `b-lymf-m` (284-285) and `l-lymf-m` (300-301) as 'Supine (lying down)' (which applies to endocrine posture tests, not hematology differentials where `-M` means *mikroskopointi* / manual count). Similarly, `fb-` on `fb-leukosyytit/ima` (296) produced an ambiguous `prefix_meaning` ('Fasting blood; Foreign body / implant'), and the trailing `/ima` tag is an unresolved local qualifier. Several rows showed internal naming or unit-scaling issues: `l-lylymfosyytit,absoluuttiset/tvk` (299) has a typo and says 'absoluuttiset' despite being a percentage (21-43%, ref 20-45), while `b-lymfosyytit` in `%` (286) mixes fractions (0.276-0.433) and percentages (11.1-40) under the same unit. Finally, `reference_ranges` on `name`-only rows (288, 294, 303, 307, 309) were critical for resolving `#/volume` vs leukocyte fraction without borrowing from sibling rows; making suffix decoding context-aware by test domain (hematology vs chemistry) would reduce misleading hints.

#### Group 7

This group highlights several recurring ambiguities in local Finnish lab codes:
- **Point-of-care and mis-prefixed tests**: `pt-kalsium,ionisoitunut` (row 403) carries a `Patient` prefix for a specimen chemistry test, while `c-reaktiivinenproteiini,vieritutkimus` (328) and `hemoglobiini,pikatesti,veri` (355-356) omit standard prefixes or specify whole blood (`veri`) without stating venous/capillary.
- **Qualitative codes reporting quantitative values**: `fibriinind-dimeerit,pikatesti(3939b-fidd-o)` (334) includes the `-O` qualitative suffix in the embedded code, yet `value_missing_p=0`, unit `mg/l`, and reference range `[0,0.5]` show it is reported quantitatively.
- **Unusual units and percentages**: `%` appears for ratios (`p-prostataspesifinenantigeeni,suhde`), relative activity (`s-ch100al`), relative antigen concentration (`p-ps-agv`), and cell differentials (`sy-mononukleaarisetleukosyytit,nivelnesteestä`). Similarly, `pölyerittely,ige:vat(s-)` (404) sounds like a panel (`erittely`) but reports a single quantitative `u/ml` result.
- **Specimen omissions and compound challenges**: Rows like `fp-glukoosi(gluk.ras2h)` (337) combine a fasting prefix (`fp-`) with a post-challenge timepoint (`2h`), and rows 317-322 lack specimen prefixes (`-`). Including a hint when `pt-` is known to be a local miscoding for `P-`/`B-` or documenting whether `S-PölyEr` in this dataset is a mix versus panel would improve disambiguation.

#### Group 8

Several systematic data quirks appeared in Group 8. First, the suffix parser consistently misclassified `-na` (Natrium, Sodium) as `Native preparation` in `cb-na` (468), `du-na` (475-476), `fp-na` (487-488), `p-na` (527-528), `s-na` (565-566), and `u-na` (592-593); excluding `-na` when `analyte_meaning` is Natrium or `LongName` contains Natrium would eliminate this noise. Second, local EHR suffixes like `-hoi` (point-of-care/care-unit testing in `fl-gyn-hoi`, `p-lakthoi`, `pt-ekghoi`), `-kd` (automated differential in `b-diffi-kd`), and `-pa` (panel/package in `s-kipa`) lack `LongName` mappings and remain ambiguous without local codebooks. Third, low-volume rows with likely unit-entry typos (`s-ca` in `g/l` at 0% share in row 545, and `s-hepsid` in `mmol/l` at 1% share in row 549) have `value_missing_p=0` yet lack `value_deciles` (leaving `evidence_level=name+unit`), forcing reliance on the suspect unit where deciles would have immediately exposed the error. Similarly, `b-hba1c` in `%` (452) has deciles `[5.3..8.5]` matching `%` but `reference_ranges` `[10.06,19.64]`/`[6.82,12.35]` likely distorted by mixed unit records. Finally, typos like `u-osmoie` for `u-osmole` (594-595) and unit typos like `mlu/l` (533) or `u/l` for `mU/l` in `s-tsh` (574) show the value of inspecting deciles alongside text.


### 3_FindConceptId

#### Group 1

All 60 rows in group 1 could be mapped to candidate OMOP concepts, with 25 high-certainty mappings where units, deciles, and/or reference ranges agreed with the test name. Key patterns and gaps observed:

- **Reference ranges rescue unitless rows**: Rows 2 (`li-borrabm`), 23 (`s-ihotab`), 25 (`s-kardabm`), 51 (`s-ttgaba`), 53 (`s-tuma,vasta-aineet`), and 56 (`s-tyreoglobuliini,vasta-aineet`) had `value_missing_p` near 100% and empty `UNIT`, yet their `reference_ranges` clearly distinguished `[Units/volume]` vs `[Titer]` from `[Presence]`.
- **Allergen code precision**: For row 27 (`s-leppäe`), the guess `Alder IgE Ab [Units/volume] in Serum` missed the ImmunoCAP allergen code `(t2)` in `LongName`, which specifically identifies *Alnus incana* (**Grey Alder**, `3028136`).
- **Vocabulary and LOINC coverage gaps**:
  - For rows 7 and 8 (`p-c1qabg`), LOINC lacks a `Complement C1q IgG Ab [Units/volume] in Serum or Plasma` concept (`3042951` omits IgG and specifies Serum), so the SNOMED concept `37174021` (`Complement C1q Immunoglobulin G antibody arbitrary concentration in plasma`, `in_target = TRUE`) provided the exact component, property, and specimen.
  - For rows 4 and 5 (`li-hsv2abg`, `li-hsvab`), no `[Units/volume]` LOINC candidate in CSF was retrieved (only `[Presence]`, `[Titer]`, and out-of-target `[Measurement]`).
  - For row 20 (`s-hivab`), numeric S/CO index values (`0.067–0.091`) lacked a `[Ratio]` candidate, so `3020171` (`HIV 1+2 Ab [Units/volume] in Serum`, `target_unit = 1`) was selected.
  - For row 57 (`sentromeeri(cnpb),vasta-aineet`), LOINC only offered `[Presence]` for CENP-B (`3042239`), with no `[Units/volume]` CENP-B option.

#### Group 2

All 24 rows in group 2 were mapped to in-target LOINC concepts (`3013826`, `3018251`, `3007821`, `3015024`, `3016701`, `3040151`). Several patterns in this group highlight issues in the automated preprocessing and guesses: (1) `fp-gluk-p` (rows 67–68) had `loinc_name_guess` = `Glucose [Moles/volume] in Serum or Plasma --fasting`, which is not an exact LOINC name (the real LOINC concept is `Fasting glucose [Moles/volume] in Serum or Plasma`, `3018251`), and `suffix_meaning` decoded `-p` as `Upright (standing)`, which is clinically inappropriate for glucose; (2) `fp-gluk-2` (rows 65–66) carries a fasting-plasma prefix on a 2-hour OGTT sample, where the `[0,7.8]`/`[3,7.8]` reference range and elevated deciles confirm `--2 hours post dose glucose` (`3016701`) rather than fasting; (3) codes combining `fp-` and `0` (`fp-gluk0`, `fp-glukgr0`, rows 69–71) sit on the boundary between `Fasting glucose` (`3018251`) and OGTT `--baseline` (`3007821`), because OGTT baseline samples are drawn fasting; and (4) `0mgluk-r1`, `120mgluk`, `2hgluk`, `gluk0`, and `glukras-0` omit the specimen prefix entirely, requiring inference of `Serum or Plasma` from standard OGTT practice.

#### Group 3

In group 3 (76 rows, row_id 85-160), 75 of 76 rows were mapped to `in_target` LOINC concepts, while 1 row (`y.pse3aba`, row 160) was left unmapped because the candidate pool lacked a `Yersinia pseudotuberculosis 3 IgA Ab` concept (offering only total Ab `[Titer]` `3040944` or genus-level `Yersinia sp IgA Ab` by Immunoblot `3034960`). Notable candidate gaps: `s-anaabbl` (row 126) had no `Nuclear Ab [Presence] in Serum by Immunoblot` candidate, requiring fallback to plain `3004616`; `beeta-2` / `s-beeta-2` (rows 105, 127) lacked a methodless Serum/Plasma Beta 2 globulin candidate, requiring `3043747` (`by Electrophoresis`); POC/standing qualifiers on hemoglobin (`b-hb-p`, `b-hb-pt`, `b-hbpoc`) and fasting qualifiers (`fe-folaatt`, `fp-uraat`) had no matching qualified LOINC concepts. In contrast, `p-prbnp-vt` (row 120) and `p-tnt-poc` (row 121) matched `by Rapid immunoassay` concepts (`1469712`, `1469858`) that the earlier plain guesses missed, and `b-hba1c,tk` / `b-vthba1c` (rows 99, 103) were confirmed as `by IFCC protocol` (`40762352`) via `mmol/mol` units and values while row 104 (`b-vthba1c` with no unit/values) stayed with plain `3004410`. Data quality issues observed: `p-uraat` (row 123) and `s-uraat` (row 147) carry erroneous `mmol/l` units contradicted by `umol/L` values (244-503) and reference ranges (155-480); and `alfa-2-glo`, `alfa1-glob`, `e-rdw`, `l-sauvat`, `u-sakka,leuk`, and `xxbaso` required avoiding over-specific `by Electrophoresis`, `by Automated count`, or `by Microscopy high power field` candidates not earned by the code strings.

#### Group 4

###### Group 4 Mapping Summary  Mapped **107 of 110** rows (`row_id` 161–270); **3 rows** (`219`, `239`, `249`) were left unmapped because the candidate table lacked the required concept.  ### Unmapped Rows & Candidate Gaps - **Row 219 (`p-larvvva`)**: Represents dRVVT confirm (*varmistus*, excess phospholipid). Candidates only included dRVVT screen (`3019174`), ratio presence (`3027112`), or excess phospholipid with `--post heparin neutralization` (`1001800`) / `--post DOAC neutralization` (`36660044`), missing plain dRVVT confirm. - **Row 239 (`s-aspvere`)**: The earlier pass guessed *Aspergillus fumigatus* IgE (`3011951`), missing that `aspver` is *Aspergillus versicolor* (Finnish moisture-damage mold IgE `S-AspVerE`). Neither *A. versicolor* IgE nor an exact match was in the candidates. - **Row 249 (`s-rnpo2ab`)**: Represents RNA polymerase II Ab, whereas candidates only contained RNA polymerase I, III, or I+II+III (`3013534`). - **Fasting qualifiers missing**: `fp-urea` (`190`, `191`), `fs-urea` (`194`, `195`), and `fs-ca++/7.40` (`192`) had no `--fasting` LOINC candidates in the table and fell back to plain concepts. - **Plasma subtypes & perineum**: `ap-na`, `cp-na`, and `vp-na` represent arterial/capillary/venous plasma (blood-gas plasma-calibrated Na) which LOINC models as `Arterial blood`, `Capillary blood`, or `Venous blood` rather than `... plasma`. `mrsaperin` (`203`) lacked a perineum specimen candidate and fell back to generic `Specimen`.  ### Data & Process Notes - **False suffix decoding**: On `ap-na`, `cp-na`, and `vp-na`, the automatic suffix parser misread `-na` (Natrium) as `Native preparation`. - **Whole-blood potassium (`197`, `kalium,kokoveren`)**: Values `39.2–49.8 mmol/l` reflect total whole-blood (intra- + extracellular) potassium rather than blood-gas extracellular potassium (~4 mmol/l), both mapping to `Potassium [Moles/volume] in Blood` (`3005456`). - **Urine specific gravity (`266`, `u-ominp-h`)**: Deciles with `0.001` increments (`1.007`, `1.012`, `1.017`, `1.022`, `1.026`) ruled out standard 0.005-step dipsticks and pointed to refractometry (`3019150`).

#### Group 5

All 12 rows in group 5 were mapped, covering qualitative (`-nho`) and quantitative (`-nh`) nucleic acid amplification tests. Rows 271, 272, 277, 278, 279, 281, and 282 had clear one-to-one matches in the candidate list. Two gaps in the candidate list and target mapping stood out:
- For row 273 (`-ebvnh`, `u/ml`), the exact match `648911` (`Epstein Barr virus DNA [Units/volume] (viral load) in Specimen by NAA with probe detection`) is marked `in_target = FALSE` (with 0 network records), while the `in_target = TRUE` Specimen concept `3000453` uses `[#/volume]`. For row 274 (same code `-ebvnh` with no unit or values), `3000453` was selected with low certainty per the in-target preference.
- For row 276 (`f-baktnho`), the candidate list contained no stool-specific bacterial DNA or enteric bacteria panel concept matching `Bacteria DNA [Presence] in Stool`, forcing fallback to `1092116` (`in Specimen`) with low certainty; additionally, `F-BaktNhO` in Finnish practice often represents a multiplex stool bacterial pathogen screen rather than generic bacterial DNA.

#### Group 6

All 34 rows in group 6 could be mapped to standard, in-target LOINC concepts. Two systematic pitfalls appeared in the metadata and code strings: first, the suffix decoder misread `-m` in hematology differential codes (`b-lymf-m` and `l-lymf-m`, rows 284, 285, 300, 301) as `Supine (lying down)` instead of `mikroskopointi` (manual microscopic count), though the earlier guesses still recovered `by Manual count`. Second, row 299 (`l-lylymfosyytit,absoluuttiset/tvk`) contains the word `absoluuttiset` even though its `l-` prefix, `%` unit, deciles (21-43), and reference ranges (20-45) clearly demonstrate a percentage of leukocytes. Additionally, row 286 (`b-lymfosyytit`, `%`) mixes pure number fractions (0.276-0.433) in the lower deciles with percentage values (11.1-40) in the upper deciles. Candidate gaps were minor: no fasting leukocyte concept was present for row 296 (`fb-leukosyytit/ima`), forcing fallback to the non-fasting `Leukocytes [#/volume] in Blood` (3010813), and no unmethodized `Erythrocytes.dysmorphic` concept in urine existed for row 314 (`u-erytdys`), requiring selection of `in Urine sediment by Light microscopy` (40761545) with low certainty.

#### Group 7

Most of the 128 rows in group 7 mapped cleanly to in-target LOINC concepts, aided by strong unit, decile, and reference range evidence (e.g., distinguishing `ng/L` vs `pmol/L` for `fp-pth` rows 340–342, identifying `[Moles/volume]` for `p-pthrp` row 390 from its `[0, 1.83]` reference range, and confirming `[Mass/volume]` vs `[Units/volume]` across `p-bnp`, `p-cea`, `s-pinp`, `p-rf`, and `s-tymidk`). Five rows were left unmapped due to candidate gaps: rows 363–365 (`p-antifxa`), where the earlier guess (`Coagulation factor Xa inhibitor [Units/volume] in Plasma`) sent semantic search to Factor X inhibitor autoantibodies (`3020427`, `3965093`) and DOAC mass concentration (`21493512`) instead of `Heparin` / `Heparin.low molecular weight` anti-Xa activity in `IU/mL`; row 362 (`ly-hla`), where only locus-specific HLA concepts were retrieved rather than generic broad HLA typing; and row 416 (`s-ch100al` in `%`), where the only AH50 candidate (`3015615`) uses `[Units/volume]` (`10*3.[arb'U]/L`) rather than relative `%` activity. Minor candidate-precision gaps were also noted for `b-hb-ief` (324, no `by Isoelectric focusing` candidate), `-tbvr` (322, `Microscopic observation` by acid fast stain rather than `M. tuberculosis`), `s-aspeag` (407, `Galactomannan Ag` with `by Immunoassay`), and `sy-polymorfologisetleukosyytit,nivelnesteestä` (438, `Granulocytes/Leukocytes` instead of `Polymorphonuclear cells/100 leukocytes in Synovial fluid`). Also note that LOINC lacks `--fasting` variants for ionized calcium, PTH, CRP, and RF (`fp-` / `fs-` rows), so plain `Serum or Plasma` concepts were used there.

#### Group 8

All 156 rows (445–600) in group 8 could be mapped to candidates in the table, though several required overriding the earlier pass's guesses or handling granularity gaps:

- **Where the earlier pass's guess went astray**: For `b-hba1c` in `mmol/mol` (453–454) and `cb-hba1c` (466), the guess wrote `[Molar ratio] in Blood`, which does not exist in LOINC; the actual LOINC concept for IFCC `mmol/mol` HbA1c is `40762352` (`Hemoglobin A1c/Hemoglobin.total in Blood by IFCC protocol`). For `u-albkre` / `nu-albkre` in `mg/mmol` (511–512, 581–582), the guess wrote `[Mass/moles]` whereas LOINC calls this `[Ratio]` (`3020682`, `target_unit` `g/mol` = `mg/mmol`). For `p-troponiinit` (531), the guess missed the high-sensitivity method clearly established by `ng/l` and ref `[0,14.34]` (`40769783`). For `pt-ekghoi` (536), the guess added `12 lead` (`3044889`), whereas the code states no lead count so `3013512` (`EKG study`) is more faithful. For `b-igh-d` and `ts-igh-d` (455, 580) and `bm-igh-d` (465), LOINC names the component `HC gene rearrangements` (`3017312`, `40763629`), which the guess missed by writing `IGH`.
- **Candidate list / target gaps**: There are no `--fasting` LOINC candidates for `fP`/`fS` calcium, potassium, HDL cholesterol, sodium, or `nmol/l` cortisol (483–490), no `Capillary blood` HbA1c for `cb-hba1c` (466), no `Night (morning) urine` albumin/creatinine ratio for `nu-albkre` (511–512), no methodless `Protein C actual/normal` for `p-pc` (529–530), and no LOINC automated WBC differential-only panel for `b-diffi-kd` (447, mapped to SNOMED `37174416`).
- **Data / unit quirks**: `us-tsh` (`42870560`, `Thyrotropin [Units/volume] in Cord blood`) lists `target_unit` `10*-6.[iU]/L` even though Finnish `mu/l` values `[3.6..17]` are `mIU/L` (`10*-3.[iU]/L`). `s-tsh` row 574 has `u/l` with `mU/l` values `[0.46..3.74]`, and `s-hepsid` row 549 has `mmol/l` as a likely typo for `nmol/l`.


## group-size-20

### 2_GuessLoincName

#### Group 1

All 7 rows in this group are local Finnish descriptive names for serum Sjögren syndrome A (Ro, Ro52, Ro60) and B (La) antibodies (`s-` prefix or `seerumista`). The main ambiguity is in rows 2, 3, 4, 6, and 7 (`evidence_level = name`, `value_missing_p = 100`, no unit): autoantibodies in Finnish labs may be reported either quantitatively in `U/ml` (as in rows 1 and 5) or qualitatively/semi-quantitatively (e.g., `Neg`/`Pos` or censored strings like `<7` that fail numeric extraction), and the `N`/`A` flags alone do not distinguish them. Leaving the property brackets off for the `name`-only rows avoids guessing between `[Units/volume]` and `[Presence]`. Summary counts of top non-numeric result strings when `value_missing_p = 100` would greatly help disambiguate qualitative vs. censored quantitative tests.

#### Group 2

This group consists entirely of antibody and allergen-specific IgE assays, which exposed several recurring data patterns and ambiguities. First, many rows lack a reported unit and have `value_missing_p` above 95% (such as rows 9, 10, 12, 16, 23, 24, 25, 39) while still carrying quantitative numeric reference ranges like `[0,10]` (`s-ihotab`), `[,3]` (`li-borrabm`), or `[0,7]` (`s-ttgaba`), confirming they are quantitative assays where numeric results or units were simply stripped or reported as text (e.g., `<0.35` or `<10`) rather than qualitative `[Presence]` tests; including text-result examples or censoring counts (`<` strings) would resolve this immediately. Second, identical test codes appear with genuinely different properties depending on the laboratory method, such as `s-chpnabg` and `s-psolab` appearing in both `titre` (`[Titer]`) and `u/ml`/`au/ml` (`[Units/volume]`), and `s-ttgaba` using `eliau/ml` (Phadia EliA assay) alongside generic `u/ml`. Third, for `s-legiabm`, the Finnish code does not specify whether only *Legionella pneumophila* or broader *Legionella sp* is measured, and for allergen codes like `s-ampise` (c5) and `s-leppäe` (t2), LOINC's preferred naming (e.g., `Ampicilloyl` vs `Ampicillin`, `Alder` vs `Alnus incana`, `Cashew nut rAna o 3`) relies heavily on matching the parenthetical allergen code (`c5`, `t2`, `f443`).

#### Group 3

In this serology and autoantibody group, most rows have `evidence_level`=`name` with `value_missing_p`=100 and no `UNIT`, which leaves ambiguity between `[Presence]`, `[Titer]`, `[Units/volume]`, and whether unspecified antibody codes (`li-hsvab`, `s-chlaab`, `s-dengab`, `s-hsvab`, `s-infbab`, `s-schiab`, `s-toxoab`) represent total Ab or multi-isotype panels. Row 45 (`s-hivab`) has unitless deciles between 0.067 and 0.091 (typical S/CO immunoassay index values), while row 51 (`s-toxoabg`) has `value_missing_p`=98.71 alongside quantitative deciles (3.1-69) and `AF[0,1.6]` without a unit, suggesting mixed qualitative text and numeric IU/ml reporting under the same missing-unit row. Rows 58-60 (`sentromeeri(cnpb),vasta-aineet`, `treponemapallidum,vasta-aineet`, `tyreoglobuliini,vasta-aineet`) lack specimen prefixes and `LongName` entries, requiring serum to be inferred from the analyte. Including top non-numeric result strings (e.g. `neg`/`pos` vs `<1.6`) when `value_missing_p` is high would clarify whether an assay is reported qualitatively or quantitatively.

#### Group 4

This group highlights several local coding quirks in Finnish glucose and OGTT records: 1) Misleading suffix decoding: `fp-gluk-p` and `p-gluk-p` have `suffix_meaning` set to `Upright (standing)` from the national `-P` suffix, which is clinically implausible for plasma glucose and more likely denotes a local suffix such as point-of-care (`pikatesti`). 2) Conflicting prefix and timepoint: `fp-gluk-2` retains the `fp-` (fasting plasma) prefix on a 2-hour post-glucose challenge sample (supported by deciles up to 10.2 and upper reference bound 7.8). 3) Truncations and local tags: codes like `p-gluk(2`, `p-gluk:`, `p-gluk,tk`, `cb-glukr`, and `p-gluk-vt/0m` mix stray punctuation or local protocol abbreviations (`tk`, `vt`, `r1`, `ras`, `gr`) with standard timepoints; a dictionary of common local OGTT/POC tags would reduce ambiguity. 4) Metadata edge cases: row 68 (`fp-gluk-p`) is labeled `evidence_level = name` despite carrying `reference_ranges` (`AF[4,6.1] AM[4,6.1]`), and row 83 (`p-gluk60`) has `value_missing_p` of only 13.95% yet no `value_deciles` provided.

#### Group 5

In this group, local point-of-care suffixes vary widely (`-p`, `-pt`, `poc`, `vt`, `tk`) and caused a systematic suffix-decoding error in `b-hb-p` (rows 87-88), where `-p` (pikatesti, point-of-care) was mislabeled as `Upright (standing)`. For HbA1c, separating NGSP `%` (`b-ghba1c/p`, rows 85-86) from IFCC `mmol/mol` (`b-hba1c,tk` and `b-vthba1c`, rows 91 and 93) relies directly on the unit or value magnitudes; row 94 (`b-vthba1c` without unit or values) remains ambiguous between NGSP and IFCC without borrowing from row 93. Row 95 (`p-tnt-poc`) also lacks units and values, leaving unclear whether it represents a quantitative high-sensitivity/POC Troponin T (`ng/l`) or a qualitative POC strip test. Adding common Finnish POC markers (`p`, `pt`, `vt`, `tk`, `poc`) to the suffix/local-tag parser would prevent false postural tags like `Upright (standing)`.

#### Group 6

Several rows in this group had empty `LongName` and `analyte_meaning` fields, requiring interpretation of local abbreviations and suffixes: (1) `p-b12-bc` (rows 107–108) had deciles 48–119 pmol/l, which is close to holotranscobalamin/active B12 reference ranges (~35–150 pmol/l) rather than typical unsaturated B12 binding capacity, yet both the code (`-bc`) and `suffix_meaning` ('Binding capacity') explicitly state binding capacity—resolving whether this local code was repurposed for holotranscobalamin or represents a differently scaled binding assay would benefit from source-system metadata. (2) `li-borabmv` and `s-borabmv` (rows 103–104, 111) use the non-standard `-mv` ending (likely IgM antibodies, vs. standard `-AbM`), and `y.pse3aba` (row 118) omits the specimen prefix altogether while embedding the pathogen name (`Y. pseudotuberculosis` serotype 3 IgA). (3) `vb-he-tase,vb-ph` (row 117) concatenates a panel-level label (`vb-he-tase`, acid-base balance) with the specific component (`vb-ph`) whose values (7.34–7.48) confirm it is purely venous pH. (4) Rows 100 and 106 are labeled `evidence_level = name` despite carrying `reference_ranges` (`AF[78.87,607.29]` and `AF[5.02,21.95]`); updating `evidence_level` to reflect reference range availability would make evidence classification more consistent.

#### Group 7

All four rows in this group had evidence_level='name' with empty MEASUREMENT_UNIT, UNIT, value_deciles, reference_ranges, LongName, and analyte_meaning, leaving suffix decoding unassisted. Key ambiguities: (1) s-enaabl (row 121) could be a typo/truncation of s-enaabbl (immunoblot, matching sibling s-anaabbl) or an abbreviation for a broad panel (laaja); because 32.5% of records had numeric values (value_missing_p=67.5), a quantitative property ([Units/volume]) was chosen, though without value magnitudes it is uncertain whether labs report arbitrary U/ml or an index/ratio. (2) s-enaab2 (row 120) carries an uninformative '2' suffix with n=6 and no qualitative or quantitative hint, so brackets were omitted. (3) s-enaabse (row 122, -se = seulonta/screen) could map to a single qualitative screening test (Extractable nuclear Ab [Presence] in Serum) or a screening panel depending on whether the local lab reports one aggregate result or separate antigens. Including a few representative text values (e.g., 'neg'/'pos') or recognizing Finnish suffixes like -bl (immunoblot) and -se (seulonta) in suffix_meaning would make these determinations much clearer.

#### Group 8

None of the 8 rows in this group had LongName or analyte_meaning populated, requiring manual decoding of abbreviated local or specialized Finnish codes. The main ambiguities were: (1) s-statabg and s-stchabe lack units and values; we decoded them as mold antibodies against Stachybotrys atra (IgG) and Stachybotrys chartarum (IgE), though s-statabg could conceivably be confused with staphylococcal alpha-toxin IgG if not viewed alongside s-stchabe, and without units s-statabg could be Mass/volume, Units/volume, or Titer; (2) p-tsh/60 uses a slash time suffix (/60) rather than the standard hyphen (-60) for a 60-minute TRH stimulation test; (3) b-sop.koe (blood crossmatch) has no unit or test_outcome values to distinguish whether a single compatibility interpretation or a panel is reported; and (4) s-stpn1 and s-stpn23f each split across a mg/l row and a unitless row (~32-41% of records) with identical numeric decile distributions (~0.04 to 8.7), showing systematic missingness of units in the extract rather than a distinct assay.

#### Group 9

In this group, several data quality and naming patterns stood out: (1) `p-uraat` (row 142) and `s-uraat` (row 150) carry `mmol/l` as the recorded unit at <=1% `unit_share`, yet their deciles (244–503) and reference ranges (155–480) are clearly `umol/l` (off by 1000x); fortunately both map to `[Moles/volume]`, though flagging such unit mismatches automatically could prevent downstream unit-conversion errors. (2) Local non-standard codes without `LongName` or `prefix_meaning` (`afosmaksa2`, `xxbaso`) rely heavily on Finnish domain knowledge plus value/reference distributions (`AF[0,12]` in `u/l` for ALP liver isoenzyme, `AF[0,1]` in `%` for basophils). (3) `ab-artkaas` (row 131) has 100% missing values and no `LongName`, making it ambiguous whether it represents an arterial blood gas order panel or a placeholder/header row in Kanta; including example child codes or order vs. result context would resolve such panel ambiguities.

#### Group 10

This group contains no `LongName` or `analyte_meaning` matches at all, partly due to local formatting variants of pH 7.4-adjusted ionized calcium (`-caio7.4`, `ca++/7.40`, `p-ca(7.4)`, `p-caion7.4`, `s-caion7.4`) and partly due to trailing periods in `p-amyl.` and `p-at3.` that likely prevented exact lookup against the national code table. Stripping trailing punctuation during preprocessing would recover official Finnish names for codes like `P-Amyl` and `P-AT3`. Ambiguities include: (1) missing specimen prefixes on `-caio7.4` and `ca++/7.40`, where `Serum or Plasma` and whole `Blood` share overlapping ionized calcium reference ranges (~1.15–1.30 mmol/l); (2) `p-at3.` reported in `%` (and with missing unit but deciles 88–123 in row 167), where LOINC commonly distinguishes `in Plasma` vs `in Platelet poor plasma` and chromogenic vs unspecified method; and (3) rows labeled `evidence_level = name` (163, 169, 173) that still provide `reference_ranges` (`[1.15,1.3]` or `[1.16,1.3]`), which strongly confirm the `[Moles/volume]` scale even when both `UNIT` and `value_deciles` are absent.

#### Group 11

Several gotchas appeared in group 11: (1) `kalium,kokoveren` (row 179) has values of 39.2-49.8 mmol/l, which looks 10x too high for plasma potassium but is physiologically accurate for whole-blood potassium due to high intracellular erythrocyte potassium; (2) concatenated `p-krea+gfr,pt-gfre-md` (rows 182-183) combines an order-level code with an MDRD eGFR code, where `AF[60,]` on row 183 confirmed it represents the eGFR result despite missing numeric values and unit; (3) `bm-tel-qr` (row 177) has a mismatch between its `Bm-` bone marrow prefix and its `LongName` stating `veresta` (blood), so the prefix was followed; and (4) unmapped local shorthands without `LongName` (`s-aspvere` for Aspergillus versicolor IgE, `s-prlrec` for prolactin PEG recovery, `mrsaperin` for perineal MRSA, and `ts-pad-ev` for pathology) relied heavily on combining Finnish clinical abbreviations with value ranges and reference cutoffs. Adding a small Finnish pathology sub-tier dictionary (`PAD` variants) and mold-allergen abbreviation hints would further improve disambiguation.

#### Group 12

Several rows in this group required interpreting opaque local or truncated abbreviations without `LongName` or `analyte_meaning`: `p-larvvva` (row 203, no unit or values) appears to be a lupus anticoagulant dilute Russell viper venom test (`dRVVT`, possibly with `va` for confirmation/`varmistus`), `p-traika` (rows 204-205) is thrombin time (`Trombiiniaika`, confirmed by the 19-26 s deciles), and `u-kreintp` (rows 214-215) has an unclear `intp` suffix even though its `mmol/l` values and `AF[3,16.86]` reference range clearly indicate spot urine creatinine. In `du-urea` (row 194), the unit is missing and `AF[34.24,55.16]` is lower than typical adult 24-hour urea excretion in `mmol/d` (more compatible with `g/24h` or an unusual local scale), making the choice between `[Moles/time]` and `[Mass/time]` ambiguous. Similarly, `kreapika` (row 199) and `reuma` (row 210) lack specimen prefixes; `kreapika` was mapped to `Serum or Plasma` based on standard adult creatinine reference ranges (`[,90]`/`[,100]` umol/l), though point-of-care devices sometimes report whole blood. Finally, `u-levyepi` in `u/field` (row 217) does not distinguish low-power (`LPF`) from high-power (`HPF`) microscopy, so a generic `Microscopy light` query was used.

#### Group 13

This group highlights several typical quirks in Finnish local lab codes: trailing punctuation (`p-cl:`, `p-crp.`), local suffixes or numeric variants (`e-mchp`, `f-calpro2`), an unexplained extra letter (`fs-jc-pept`, where the values in `nmol/l` confirm fasting C-peptide), and a prefixless microbiological code (`cldinho`, corresponding to *Clostridioides difficile* nucleic acid qualitative testing without a specimen code). In `u-kemseul,prot`, the comma-separated sub-component makes clear this is the protein dipstick analyte rather than the full chemical screening panel, and the 89.6% missingness with discrete 1-2 values confirms an ordinal/qualitative test strip result. Automated stripping of trailing punctuation (`:`, `.`) and sub-component splitting before lookup against the national `LongName` table would improve `LongName` and `analyte_meaning` match rates here.

#### Group 14

This group highlights two systematic issues in the preprocessed metadata and Finnish local codes. First, the automated suffix parser misread the analyte `-na` (Natrium/Sodium) in `ap-na`, `cp-na`, and `vp-na` as the `-Na` suffix meaning `Native preparation`, and missed the specimen prefixes `aP-` (arterial plasma), `cP-` (capillary plasma), and `vP-` (venous plasma). Second, several point-of-care (`pika`) codes such as `ca-ionpika` and `fiddpika` omit any specimen prefix, creating an ambiguity in LOINC between whole `Blood` (typical for POC/blood gas analyzers) and `Serum or Plasma` / `Platelet poor plasma` (the matrix in which results are sometimes calibrated or reported). Similarly, Finnish blood-gas electrolyte codes like `aP-Na`, `cP-Na`, and `vP-Na` specify arterial/capillary/venous plasma whereas LOINC typically models vessel-specific electrolytes on `Arterial blood`, `Capillary blood`, or `Venous blood` rather than separate plasma systems. Having the analyzer/method metadata or knowing whether `fiddpika` is reported in FEU vs DDU units would help disambiguate the exact LOINC candidate in the selection step.

#### Group 15

All 31 rows in this group had empty `LongName` and `analyte_meaning` fields, leaving interpretation entirely dependent on the raw `TEST_NAME` strings, units, and numeric distributions. Several local naming quirks and truncations caused ambiguity: `-transferriini` (row 240) and `scl-70-ab` (row 265) lack specimen prefixes, `p-probnp(k` (rows 250-251) is truncated mid-parenthesis, and `oma-na+epoc` (row 249) uses a local device/care-setting prefix (`oma-`, `epoc`) rather than a standard specimen code. Cryptic abbreviations like `s-rnpo2ab` (row 264, interpreted as RNA polymerase II vs. an alternative RNP sub-specificity) and local suffixes like `-i` in `p-psa-i` (rows 252-253, resolved as free/total PSA ratio from the 8.7-28.4% values and AM[10,100] range) or `-h` in `u-ominp-h` (row 270) would benefit greatly from source-system descriptions or partial-match lookups against national codes. In row 267 (`sy-mononuk` without unit), the lowest deciles (0.18-0.75) sit far below row 266's `%` deciles (6-89), suggesting either mixed fraction/percentage reporting or occasional low mononuclear percentages in acute neutrophilic effusions. Finally, `s-c-ancif` (row 260) and `transf-sat` (row 269) had no unit or values, yet their `reference_ranges` (`[0,20]` and `[15,50]`) still allowed unambiguous selection of `[Titer]` and `[Mass Fraction]`.

#### Group 16

This group consists entirely of nucleic acid amplification (`nh`/`nho`) tests. Several gotchas appear here: (1) Many codes lack a specimen prefix (`-bokanho`, `-chtrnho`, `-ebvnh`, `campnho`, `infbnho`, `pin3nho`), which in Finnish national codes indicates an unspecified specimen (`in Specimen` in LOINC), though in practice respiratory or genital/stool swabs are typical—exposing sample-source metadata if available would help distinguish `Specimen` vs `Respiratory` or `Genital`. (2) `f-baktnho` (`Bakteeri, nukleiinihappo (kval)`) is often implemented in Finnish labs as a multiplex enteric bacterial PCR panel rather than a generic 16S/bacterial DNA assay, which is ambiguous from the short code alone. (3) In `p-cmvnh` (row 280) and `-ebvnh` (row 274), `value_missing_p` is ~100% despite the `(kvant)` LongName, likely because below-detection-limit results (e.g., `<20` IU/ml, visible in `p-cmvnh` reference_ranges) are stored as non-numeric text strings without units. (4) In `p-cmvnh`, `u/ml` (2% unit_share) vs `iu/ml` (16% unit_share) likely represent the same IU/ml assay with inconsistent unit entry, as their value deciles sit in the same range.

#### Group 17

Several prefix/suffix decoding pitfalls appeared in this hematology group: (1) On `b-lymf-m` and `l-lymf-m` (rows 283, 284, 289, 290), `suffix_meaning` expanded `-m` as `Supine (lying down)`, whereas in Finnish hematology `-M` denotes *mikroskooppinen* (manual differential count). Context-aware suffix disambiguation by analyte class would prevent this. (2) For `l-lymf-m` and `l-lymfosyytit` (rows 289-292), `prefix_meaning` lists `Leukocyte`; in Finnish coding `L-` here specifies the denominator of a blood leukocyte differential (`Lymphocytes/100 leukocytes in Blood`) rather than a separate specimen. (3) In `fb-leukosyytit/ima` (row 288), the trailing `/ima` caused a spurious `Foreign body / implant` match in `prefix_meaning`, though the reference range (`AF[3.4,8.2]` e9/l) clearly points to total blood leukocytes. (4) Row 285 (`b-lymfosyytit` in `%`) has bimodal deciles (`0.276-0.433` in the lower half, `11.1-40` in the upper half), indicating mixed ratio and percentage reporting under the `%` unit.

#### Group 18

Key gotchas in this group include row 307 (`l-lylymfosyytit,absoluuttiset/tvk`), where the local name contains `absoluuttiset` (absolute) and a typo (`lylymfosyytit`), yet the `l-` prefix, `%` unit, deciles (21-43), and reference range (20-45) all prove it is actually a relative lymphocyte percentage. Rows 315 and 316 (`u-leukosyytit,virtsatieinfektionseulonta`) diverge based on data completeness: the name says screening (`seulonta`), which maps to `[Presence]` in row 316 (100% missing values), whereas row 315 has `e6/l` numeric values and maps to `[#/volume]`. Finally, `u-erytdys` (row 314) lacks both a unit and numeric values, making it ambiguous between `[Presence]`, `#/volume`, and `%` of urine erythrocytes; knowing whether the raw text results contained words like `neg/pos` or percentages would resolve this.

#### Group 19

This group mostly consists of tumor markers (CA 19-9, CA 125, CEA) and infectious/tissue antigens, with several ambiguities caused by missing specimen prefixes and missing units. First, codes starting with a bare hyphen (`-ca12-5`, `-pin2ag`, `-pin3ag`) have no specimen prefix; for `-pin2ag` and `-pin3ag` this maps naturally to `Specimen` (or respiratory/nasopharyngeal variants), whereas `-ca12-5` lacks a specimen entirely and requires assuming `Serum or Plasma` as the routine clinical matrix. Second, `ly-hla` (`Ly-Kudosantigeeni`) is a broad legacy tissue-typing code without locus specificity or values, making it ambiguous between a general HLA typing panel and an `[Identifier]` concept on lymphocytes or blood. Third, `s-aspeag` (`S -Aspergillus, antigeeni`) has 100% missing numeric values and no unit, so it is uncertain whether the underlying Finnish test was reported qualitatively (`[Presence]`) or as a galactomannan index (`[Units/volume]` or `[Ratio]`). Finally, several rows labeled `evidence_level = name` (`p-cea` row 324, `s-cea` row 331) actually carry populated `reference_ranges` (`0-4.8`) that strongly corroborate the mass concentration unit (`ug/l`), suggesting `evidence_level` could also reflect whether reference ranges are available.

#### Group 20

This group consists almost entirely of ionized calcium variants (rows 332-347) plus one ionized magnesium row (348). Several ambiguities arose: (1) Rows 332 and 340 lack a specimen prefix (`-kalsium,ionisoitunut,korjattuph7,40` and `kalsium,ionisoitunut,ph7.4-korjattu`), forcing a default to `Serum or Plasma`, even though ionized calcium is also commonly run on whole blood. (2) Row 342 (`pt-kalsium,ionisoitunut`) uses the `Pt-` (Patient) prefix, which in Finnish laboratories often represents bedside/point-of-care whole-blood measurements, making `Blood` vs `Serum or Plasma` slightly ambiguous without method metadata. (3) Row 345 explicitly states `aktuaalisessaph:ssa` (at actual pH), which maps to the plain unadjusted `Calcium.ionized` LOINC concept, whereas plain `s-kalsium,ionisoitunut` (343-344) could occasionally be pH-7.4-adjusted in local practice (notice reference ranges 1.15-1.30 vs 1.20-1.33 for pH-adjusted rows 340/346). (4) Row 339 (`fs-kalsium,ionisoitunut`) has an empty `MEASUREMENT_UNIT` but `UNIT` filled as `mmol/l` with 100% missing values, and rows 334, 336, 338, 344, 347 are unitless duplicate rows (1-14% share) that simply lost their unit strings in the extract.

#### Group 21

In this group, local free-text test names override or clarify the specimen and challenge timing: row 349 carries an fp- (fasting plasma) prefix but explicitly states gluk.ras2h with a 4-7.8 mmol/l reference range corresponding to a 2-hour post-glucose tolerance test, and rows 350-352 specify arterial and capillary blood in the text without a prefix. The parenthetical (verikaasulaite) indicates a blood gas analyzer, which raises a minor ambiguity about whether a point-of-care or blood-gas method qualifier is needed in LOINC, though standard arterial/capillary blood glucose and lactate terms generally omit the method. Row 352 has no unit or values (5% unit share for the same capillary lactate code as row 351), so omitting the property brackets avoids guessing between molar and mass concentration while still retrieving the capillary lactate concepts.

#### Group 22

In this group, several rows had `evidence_level` labeled `name` despite carrying populated `reference_ranges` (such as `fp-pth` row 359 with `[13.87,61.96]` indicating ng/l, and `p-pthrp` row 373 with `[0,1.3]` indicating pmol/l), which is helpful evidence when numeric values and units are missing. Two codes (`-cv19ag5` and `-tbvr`) had a leading hyphen indicating an unspecified specimen rather than a missing prefix, and `rf` (rows 379-380) lacked a specimen prefix altogether, requiring an assumption of serum or plasma. Another ambiguity arises with `p-antifxa` (rows 366-368): LOINC differentiates unfractionated heparin, low-molecular-weight heparin, and general chromogenic anti-Xa assays, which cannot be distinguished from the generic Finnish code `p-antifxa`. Similarly, `p-bnp` row 370 carries `ng/ml` at 0% unit share with a reference range up to `100` (matching the `ng/l` distribution in row 369), illustrating a likely unit entry error, though both map to `[Mass/volume]`.

#### Group 23

This group mixes clean national codes (`s-ch100al`) with verbose legacy local strings where the specimen and modifiers are spelled out in Finnish (`paastoseeruminkalsium-ioni.aktuaali`, `ph,seerumista,osatutk`, `testosteroni,vapaa,laskettu,seerumista`). Two notable gotchas occurred: first, `perusterveyspakettikol` looks like a panel name at first glance (`paketti`), but the trailing `kol`, unit (`mmol/l`), and value deciles (`4.4-7.2`) clearly show it is a single cholesterol component extracted from a health package rather than an order bundle. Second, `pölyerittely,ige:vat(s-)` (`u/ml`, upper limit `0.35`) is ambiguous as to the exact allergen mix (house dust vs. a specific dust panel), and `s-ch100al` in `%` (`row_id` 393) has an ambiguous LOINC property because alternative pathway complement activity in `%` of normal can map either to a ratio/relative activity term or a `[Units/volume]` term depending on the target LOINC concept. Additionally, `paastoseeruminkalsium-ioni.aktuaali` specifies non-pH-adjusted (`aktuaali`) ionized calcium, which may map to the plain `Calcium.ionized` concept rather than an actual-pH-qualified variant depending on LOINC granularity.

#### Group 24

In this group, TEST_NAME embeds both the Finnish long description, the national code, and in row 399 the 4-digit code number (3939b-fidd-o) concatenated without spaces. Two specific ambiguities arose: first, row 399 carries the -O qualitative suffix (pikatesti / B-FiDD-O), yet value_missing_p is 0 with unit mg/l and numeric reference ranges [0,0.5], requiring a quantitative [Mass/volume] mapping despite -O; second, LOINC distinguishes plain Fibrin D-dimer, FEU, and DDU units as well as Blood vs Platelet poor plasma, which cannot be resolved from mg/l and [0,0.5] / [0.1,0.5] alone without knowing whether the local assay reports FEU or DDU. Additionally, rows 400 and 401 share the exact same TEST_NAME and identical reference_ranges AF[0.1,0.5] AM[0.1,0.5], where row 401 simply lacks the unit and numeric values (100% missing).

#### Group 25

Key ambiguities in this group included: (1) the `-vt` (vieritutkimus / point-of-care) suffix on hemoglobin, creatinine, and CRP (`ab-hb-vt`, `b-hb-vt`, `vb-hb-vt`, `p-krea-vt`, `c-reaktiivinenproteiini,vieritutkimus`), where POC CRP without a specified specimen (`row 406`) may correspond to whole blood or serum/plasma depending on the local analyzer; (2) `s-c-reaktiivinenproteiini` (`row 418`) showing deciles down to 0.4 mg/l, which overlaps with high-sensitivity CRP ranges even though the code name and upper reference limit (~5 mg/l) point to a standard CRP assay with a low detection limit; (3) `fp-renin-m` (`rows 407-408`) carrying both fasting and posture (`--supine`) qualifiers, which LOINC sometimes encodes in separate challenge fields or omits fasting for; and (4) non-quantitative codes `b-hlakeli` (celiac HLA-DQ2/DQ8 DNA association, which could map to a panel or an interpretive/presence term) and `pt-fvspio` (flow-volume spirometry without statement, treated as a spirometry panel since individual measurements are not listed here).

#### Group 26

Several local Finnish codes in this group spell out the analyte name without a standard national code or LongName match: `plasmaproteiinia,raskauteenliittyvä` (433) and `tromboplastiiniaika,inr-tulostus` (443, 444) lack specimen prefixes, while `s-ribonukleoproteiinit,nukleaarinen,vasta-ainee` (440) is truncated at the end and lacks both units and reference ranges (making the property ambiguous between `[Units/volume]` and `[Presence]`, though 439's `AF[,5]` range points to a quantitative assay). For coagulation assays (`p-aptt`, `p-ps-agv`, `tromboplastiiniaika,inr-tulostus`), Finnish `P-` codes map to `Platelet poor plasma` in LOINC rather than generic `Plasma`, and `tromboplastiiniaika,inr-tulostus` could also represent whole-blood POC INR if ordered without a `P-` prefix. Similarly, `hemoglobiini,pikatesti,veri` (423, 424) encodes point-of-care testing (`pikatesti`) in the name without an explicit LOINC method, and `b-hb-ief` (422) has 100% missing numeric values with `N[45]`, leaving some ambiguity between a single interpretive hemoglobin IEF term and a hemoglobin fractionation panel.

#### Group 27

Key gotchas in group 27: (1) For `l-eosin` (rows 450-451), the Finnish `L-` prefix (`Leukocyte`) denotes the denominator of a blood leukocyte differential (`Eosinophils/100 leukocytes in Blood`), not a non-blood leukocyte specimen. (2) `eosin` (rows 447-448) has no specimen prefix at all, so the Blood system must be inferred from the `%` unit and `[1,6]` reference range. (3) `u-osmoie` (rows 457-458) is a clear typo/OCR error (`i` for `l`) for `u-osmole` (rows 459-460). (4) Row 454 (`s-hepsid` with `mmol/l`, 1% share) appears to be a unit entry typo for `nmol/l`, though both map to `[Moles/volume]`. (5) Row 448 is labeled `evidence_level = name` despite having `value_missing_p = 9.7` and populated `reference_ranges`; including deciles whenever `value_missing_p < 100` (or when sample size allows) would strengthen evidence for unitless rows.

#### Group 28

Key gotchas in this group: (1) `b12-vitamiini,transkobalamiiniii:eens` (rows 463-464) is truncated Finnish for *transkobalamiini II:een sitoutunut* (holotranscobalamin / active B12), whereas `s-b12-vitamiini(ko)` (row 472) likely denotes *kokonais* (total) vitamin B12. (2) `nu-albkre` (rows 468-469) carries a night/first-morning urine prefix (`nU`), which is mapped to the plain `Urine` system to avoid over-specifying a LOINC system, and `mg/mmol` sits between `[Mass Ratio]` and `[Molar ratio]` so `[Ratio]` was used. (3) `u-buprect` (row 479, *varmistus* = confirmation) has 100% missing numeric values and only `N`/`A` outcome flags, making it ambiguous between qualitative confirmatory `[Presence]` and quantitative `[Mass/volume]` confirmation; `LongName` and `test_outcome` support `[Presence]` as the initial search target.

#### Group 29

Several data issues stood out in this group: (1) Row 480 (`b-hba1c` in `%`) has deciles `[5.3..8.5]` consistent with NGSP %, yet its mean `reference_ranges` (`AF[10.06,19.64] AM[6.82,12.35]`) appear skewed/mixed, likely from legacy unit-conversion artifacts or misentered bounds. (2) Row 482 (`b-hba1c` with missing unit and 100% missing values, `evidence_level` = `name`) carries `reference_ranges` around `[20, 42]`, which strongly indicate IFCC `mmol/mol` even though neither unit nor values are populated; factoring `reference_ranges` into `evidence_level` when numeric values are absent would make that disambiguation explicit. (3) Row 486 (`igm` in `g/l`) lacks a specimen prefix in `TEST_NAME`, though the `g/l` unit suggests serum/plasma rather than CSF (`mg/l`). (4) Rows 496 and 497 (`u-b2miglo` in `mg/l` vs `ug/l`) map to the same LOINC mass-concentration concept (`[Mass/volume]`) despite differing unit scales.

#### Group 30

Key ambiguities and data issues in this group: (1) `p-pc` (rows 504-505) reports Protein C in `%`, which in LOINC can map either to `[Units/volume]` (U/dL = % activity) or to `actual/normal` (`[Relative activity]`/`[Ratio]`), and LOINC typically assigns coagulation Protein C to `Platelet poor plasma` rather than `Serum or Plasma`, so the downstream candidate selector will need to verify both property and specimen axis as well as chromogenic vs coagulation method. (2) `p-troponiinit` (row 506) lacked a `LongName` entry, but the deciles (`[8..95]` ng/l) and upper reference limit (`~14.3` ng/l) identify it as a high-sensitivity cardiac Troponin T assay rather than conventional Troponin T. (3) `s-tsh` row 520 carries unit `u/l` (0% share) with deciles `[0.46..3.74]`, clearly a prefix-drop typo for `mU/l` (`mu/l`). (4) `us-tsh` (rows 522-523) specifies umbilical cord serum (`uS-`), whereas LOINC generally represents umbilical cord specimens as `Cord blood`; having a note in the prompt or candidate retrieval about LOINC's `Cord blood` vs `Serum or Plasma` mapping for umbilical specimens would help. (5) `li-fostau` (rows 500-501) likely measures p-tau181 specifically in clinical practice, though the national code name does not specify the phosphorylation site.

#### Group 31

This group highlights several local Finnish naming conventions and data artifacts: (1) Three codes share a trailing `hoi` suffix (`fl-gyn-hoi`, `p-lakthoi`, `pt-ekghoi`) that is unrecognized by `suffix_meaning`; in Finnish hospital systems `hoi` typically indicates ward/nurse/point-of-care (`hoito`/`hoitaja`), and `fl-gyn-hoi` remains somewhat ambiguous between wet-mount microscopy, cytology, or a general gynecological discharge examination because it lacks `LongName`, units, and values. (2) `hdl/kol` and `hdl/kol.` lack a specimen prefix and `LongName`, though the values (21–50%) clearly confirm the HDL-to-total cholesterol ratio in serum or plasma; stripping trailing punctuation like `.` during preprocessing would merge duplicate codes. (3) `fs-korsol` shows a noisy `analyte_meaning` combining `Kortisoli; Syljen kortisoli`, where `prefix_meaning` (`Fasting serum`) properly disambiguates the system. (4) For `l-myelos` (row 531), `value_missing_p` is 99.64% despite `evidence_level` being `name+values`—highlighting that high missingness here reflects uncarried numeric records rather than a qualitative assay, as confirmed by the `H` abnormality flags and `[0,0]` reference range.

#### Group 32

This group consists of leukocyte differential codes using local compound names (`b-diffi`, `b-kdiffi`, `konediffi`) with sub-analytes appended after a comma, none of which matched `LongName` or `analyte_meaning` in the national table. Two notable ambiguities arose: `b-diffi-kd` (row 546) has 100% missing numeric values and acts as a panel/order header for an automated differential (`-kd` = konediffi), and `b-kdiffi,mono` (row 548) lacks both unit and values, so the property could be either percentage (`/100 leukocytes`) or absolute count (`[#/volume]`, as seen for neutrophils in `konediffi,neuttot`). Additionally, `konediffi` codes omit the `b-` specimen prefix, requiring domain inference that leukocyte differentials are performed on blood.

#### Group 33

1. **False suffix decoding on `-na`**: Every sodium code (`cb-na`, `du-na`, `fp-na`, `p-na`, `s-na`, `u-na`) has `suffix_meaning` set to `Native preparation`, because the suffix parser matched the analyte stem `-na` (Natrium) as if it were the `-Na` (natiivivalmiste) suffix. Blocking suffix extraction when the remaining analyte stem would be empty (or checking against `LongName`/`analyte_meaning`) would eliminate this noise. 2. **Possible unit typo in `s-ca` (`g/l`, row 573)**: Row 573 has `n=13`, `unit_share=0%`, and `evidence_level=name+unit` with no `value_deciles` or `reference_ranges`. Following the rule for `name+unit` produces `Calcium [Mass/volume] in Serum or Plasma`, though in practice `g/l` at `0%` share next to 24,988 `mmol/l` records may be a source-system unit typo; including `value_deciles` when `n` is small would resolve this. 3. **`reference_ranges` ignored in `evidence_level`**: Rows 556, 562, 568, 570, 572, and 578 are labeled `evidence_level=name` because they lack `UNIT` and `value_deciles`, yet all carry `reference_ranges` that unambiguously confirm the molar units (`mmol/24h` or `mmol/l`). Factoring `reference_ranges` into `evidence_level` would better reflect the available evidence. 4. **Fasting electrolytes (`fp-ca`, `fp-k`, `fp-na`, `fs-ca`)**: These carry `--fasting` per LOINC naming rules, though LOINC may lack dedicated `--fasting` terms for routine electrolytes like sodium or potassium, meaning the selection step may need to fall back to the non-fasting `Serum or Plasma` concepts.

#### Group 34

Most rows in this group had clear analytes, though several lacked entries in `LongName` and `analyte_meaning` (e.g., `b-trombos`, `cu-tilavu`, `du-tilavu`, `fp-kolhdl`, `koivu`, `s-kipa`, `s-tygl-va`). A few specific ambiguities arose: `koivu` (birch) carries no specimen prefix, so identifying it as serum allergen-specific IgE rather than a skin test depended on the `u/ml` unit in row 596 and the `0.35` reference cutoff and numeric values in row 597; `s-kipa` has 100% missing numeric values and likely represents the Finnish local thyroid panel abbreviation (`kilpirauhaspaketti`, TSH + free T4), though without a `LongName` or component breakdown the exact panel breadth cannot be confirmed from this table alone; and `cu-tilavu` (collected urine volume) has an unspecified collection duration compared to `du-tilavu` (24-hour urine). Expanding the `LongName` / `analyte_meaning` lookup to cover common local panel codes (`-pa`/`-pak`) and Finnish allergen names would reduce ambiguity in similar groups.


### 3_FindConceptId

#### Group 1

All 7 rows in Group 1 represent Sjögren's syndrome A (Ro, Ro52, Ro60) and B (La) serum antibodies and could be mapped to in-target LOINC `[Units/volume] in Serum` concepts. Rows 1 and 5 have explicit `u/ml` units and `value_missing_p` = 0, making their `[Units/volume]` mapping high-certainty. Rows 2, 3, 4, 6, and 7 lack units and have 100% missing numeric values (and no `LongName` or `-O` suffix); for these, `loinc_name_guess` omitted the LOINC property, which usefully pulled both `[Units/volume]`, `[Presence]`, and out-of-target `[Measurement]` candidates. While `[Units/volume]` was chosen per the rule not to infer qualitative from missing numbers alone, the presence of only `N`/`A` flags and 100% missing values—especially for Ro52 and Ro60 which are frequently reported qualitatively via ENA immunoblots—means `[Presence]` remains a realistic alternative requiring local lab/text-result verification.

#### Group 2

All 32 rows (row_ids 8-39) in group 2 were mapped to `in_target = TRUE` LOINC concepts, covering serology and allergen-specific IgE tests.

- **Candidate list & guess observations:** For `s-leppäe` (row 26), the earlier pass guessed generic `Alder IgE Ab [Units/volume] in Serum`, which does not exist in the candidate list; using the ImmunoCAP allergen code `(t2)` in `LongName` resolved it accurately to `Grey Alder IgE Ab [Units/volume] in Serum` (`3028136`). Similarly, `s-ihotab` (rows 22-23) guessed `Skin basement membrane Ab [Titer] in Serum`, which matched a SNOMED arbitrary-concentration concept (`37172580`), whereas LOINC represents skin epithelial BMZ antibodies as `Basement membrane zone Ab [Titer] in Serum` (`3049645`, with `Basement membrane Ab [Titer] in Serum` `3002044` as an alternative).
- **Vocabulary / specimen gaps:** For `p-c1qabg` (rows 11-12), no candidate included both the IgG subclass and a `Plasma` / `Serum or Plasma` system, so it was mapped to `Complement C1q Ab [Units/volume] in Serum` (`3042951`) with lowered certainty. Also note that `42528717` (`Cashew nut recombinant (rAna o) 3 IgE Ab`) lists `target_unit = 10*6.[iU]/L` in the candidate table, which looks anomalous compared to `10*3.[iU]/L` for other IgE concepts and `u/ml` values up to 9.48.

#### Group 3

All 21 rows in group 3 could be mapped to standard, in-target LOINC concepts. Rows with units and/or numeric reference ranges (`s-toxoabg` row 50, `s-tuma,vasta-aineet` rows 53-54, `s-tyreoglobuliini,vasta-aineet` rows 55-57, and `s-hivab` row 45) had strong evidence for property (`[Units/volume]` vs `[Titer]`), and the candidate list correctly provided plain unmethoded concepts alongside method-specific ones so no method needed to be invented. The main limitation in this group is that 12 rows had `evidence_level` of `name` with `value_missing_p = 100` (for example `li-hsv2abg`, `li-hsvab`, `li-toxoabg`, `s-chlaab`, `s-hsvab`, `s-infbab`, `s-schiab`, `s-toxoab`, and the prefixless rows 58-60), leaving uncertainty between `[Presence]`, `[Titer]`, and `[Units/volume]`; notably, row 54 (`s-tuma,vasta-aineet`) and row 57 (`s-tyreoglobuliini,vasta-aineet`) are labeled `evidence_level = name` even though their `reference_ranges` (`AF[0,340.29]` and `AF[0,28.17]`) provide decisive quantitative/titer scale information. Note also that `Thyroglobulin Ab [Units/volume]` is only offered as `in Serum or Plasma` without a method (no plain `in Serum` candidate exists), which is an acceptable match for `s-tyreoglobuliini,vasta-aineet`.

#### Group 4

All 24 rows in group 4 are glucose measurements (mostly plasma or OGTT timepoints) and could be mapped to valid `in_target` LOINC `[Moles/volume]` concepts. The main ambiguities were:
- **Generic suffix decoding**: `fp-gluk-p` (rows 67-68) and `p-gluk-p` (row 77) had `-p` decoded by the prefix/suffix table as `Upright (standing)` (from Kuntaliitto's posture suffix `-P`), which does not apply to glucose; `-p` is more likely a local rapid/point-of-care or plasma marker, and no rapid/glucometer Serum/Plasma glucose concept was in the candidates.
- **Fasting vs. OGTT baseline**: `fp-gluk0` (rows 69-70) combines fasting (`fp`) with the `0` OGTT baseline marker; LOINC separates `Fasting glucose ...` (`3018251`) from `Glucose ... --baseline` (`3007821`), so `3007821` was chosen with `3018251` listed as an alternative.
- **Unstated specimens & local qualifiers**: Rows `0mgluk-r1`, `120mgluk`, `2hgluk`, `gluk0`, and `glukras-0` omit the specimen prefix (defaulted to `Serum or Plasma` as standard for Finnish OGTT), while local tags like `-r1`, `,tk`, `-vt`, and `r` in `cb-glukr` could not be resolved from the table alone.

#### Group 5

All 11 rows in group 5 could be mapped, covering local point-of-care (POC) codes for Hemoglobin (b-hb-p, b-hb-pt, b-hbpoc), HbA1c (b-ghba1c/p, b-hba1c,tk, b-vthba1c), and cardiac Troponin T (p-tnt-poc). Several data and vocabulary gaps stood out: (1) suffix_meaning misread -p in b-hb-p as Upright (standing), whereas in these local codes -p, -pt, poc, and vt (vieritesti) all denote POC testing; (2) the candidate list has no POC-specific concepts for Hemoglobin or HbA1c, and no qualitative [Presence] concept for Troponin T (needed as an alternative for row 95 where value_missing_p=100); (3) candidate 40762352 (Hemoglobin A1c/Hemoglobin.total in Blood by IFCC protocol) lists target_unit as %, even though IFCC HbA1c in rows 91 and 93 is reported in mmol/mol.

#### Group 6

Mapped 22 of 23 rows in group 6 and left row 118 (`y.pse3aba`) unmapped because no candidate captured *Yersinia pseudotuberculosis* serotype 3 IgA antibody (the closest candidates either omitted IgA class and used `[Titer]`, omitted serotype 3, or were genus-level `Yersinia sp` by Immunoblot). Several rows diverged from the earlier guesses or showed vocabulary tensions: for `ly-b-cd19` (rows 105–106), the earlier guess `CD19 cells/100 cells in Blood` missed the `ly-` (`Lymphocyte`) denominator, which matches `1092118` (`CD19 cells/Lymphocytes in Blood`, 0 OHDSI records) over the high-count legacy concept `3016228` (`CD19 cells/cells in Blood`); for `p-prbnp-vt` (row 109), the earlier guess missed the `-vt` (`vieritesti`, POC/rapid test) suffix matching `1469712` (`by Rapid immunoassay`); and for `alfa-2-glo` (97) and `alfa1-glob` (98), the legacy `by Electrophoresis` concepts (`2.2M` records) were preferred over newer unmethoded concepts (`0` records) because electrophoretic globulin fractions are inherently separated by electrophoresis. Finally, `p-b12-bc` (rows 107–108) had low certainty because observed values (`48–119 pmol/l`) resemble holotranscobalamin rather than unsaturated vitamin B12 binding capacity, yet only binding-capacity concepts were present in the candidate pool.

#### Group 7

All four rows in group 7 were mapped, though none at high certainty because every row had `evidence_level` = `name` with no `UNIT`, `value_deciles`, `reference_ranges`, or `LongName`. For row 119 (`s-anaabbl`), the candidate list lacked `Nuclear Ab [Presence] in Serum by Immunoblot` (even though the earlier guess named it), forcing a fallback to the unmethoded `Nuclear Ab [Presence] in Serum` (`3004616`). For rows 120 (`s-enaab2`) and 121 (`s-enaabl`), the trailing characters (`2` and `l`/`bl`) are ambiguous without `LongName` or units; in particular, `s-enaabl` has `value_missing_p` = 67.5 (32.5% numeric), which steered the choice to `[Units/volume]` rather than `[Presence] in Serum by Immunoblot`. Including national code table `LongName` or raw text/unit examples for small-count antibody rows would resolve whether these local variants are quantitative indices, qualitative screens, or immunoblots.

#### Group 8

All 8 rows in group 8 could be mapped to `in_target` LOINC concepts, though none with complete certainty due to missing `LongName` metadata and abbreviated local mnemonics. **Rows 127-130 (`s-stpn1`, `s-stpn23f`)**: The unit (`mg/l`) and decile distributions (roughly 0.04 to 8.7) clearly confirm `[Mass/volume]` even in rows 128 and 130 where `UNIT` is missing, and `IgG Ab` fits standard Finnish pneumococcal serotype assays, though the codes lack explicit `Ab`/`IgG` characters so the generic `Ab` concepts (`36203819`, `36204090`) remain plausible alternatives. **Rows 125-126 (`s-statabg`, `s-stchabe`)**: Both lack units and numeric values (`evidence_level = name`); `s-statabg` is especially ambiguous between `[Mass/volume]` (`3029088`) and `[Units/volume]` (`3014231`), and the older taxonomic name *Stachybotrys atra* in the guess still retrieved the current *Stachybotrys chartarum* LOINC concepts. **Row 123 (`b-sop.koe`)**: LOINC lacks a generic `Crossmatch [Interpretation]` without Major/Minor/B-cell/Platelet specification, so `3004592` (`Major crossmatch [Interpretation]`) is the closest clinical fit. **Row 124 (`p-tsh/60`)**: `/60` implies a 60-minute post-TRH stimulation TSH, which `3047203` captures without adding an unstated IV route.

#### Group 9

All 30 rows (131-160) in group 9 could be mapped to in-target LOINC concepts. Two notable points arose where the earlier guess needed refinement: first, `afosmaksa2` (rows 132-133) explicitly designates liver isoenzyme 2 (`Alkaline phosphatase.liver 2`, 3036185) rather than generic `Alkaline phosphatase.liver` (3035400) which the guess picked; second, `b-hlabdt` (row 134, `LongName` `B -HLA-B, DNA-tutkimus, tarkennettu`) indicates high-resolution typing (`40760410`), though the plain `HLA-B [Type]` (3025311) remains a plausible alternative. For `fe-folaatt` (row 138) and `fp-uraat` (row 139), no `--fasting` LOINC candidates exist in the candidate pool, so the plain concepts were chosen. For `p-uraat` (row 142) and `s-uraat` (row 150), the `mmol/l` unit contradicts the `umol/l`-scale values and reference ranges, confirming a unit entry typo that still maps to `[Moles/volume]`. Finally, `u-sakka,leuk` (rows 155-156) highlights the tension between the methodless `1092217` (0 records) and the standard `3035583` (`by Microscopy high power field`, 76M records).

#### Group 10

All 13 rows in group 10 could be mapped to `in_target` LOINC concepts (`3016431`, `3016771`, and `3000515`). Two main gaps appeared in the candidate list: first, row 164 (`fs-ca++/7.40`) explicitly specifies fasting serum, but no `--fasting` LOINC candidate for `Calcium.ionized [Moles/volume] adjusted to pH 7.4 in Serum or Plasma` was available (possibly because LOINC lacks that pre-coordinated term or it was not retrieved), forcing a fallback to the non-fasting concept `3016431`. Second, rows 166 and 167 (`p-at3.`) have no methodless LOINC candidate for antithrombin activity (`actual/normal`), leaving `3000515` (`by Chromogenic method`) as the best LOINC match even though the code does not explicitly state the method. Additionally, rows 161-163 (`-caio7.4`, `ca++/7.40`) lack a specimen prefix, creating ambiguity between `Serum or Plasma` (`3016431`) and `Blood` (`3048816`), and several rows lack `UNIT` or `value_deciles` despite having valid `reference_ranges`.

#### Group 11

All 16 rows in group 11 could be mapped to `in_target` LOINC concepts, though several highlighted subtle mismatches between the Finnish codes and the retrieved candidate set:

- **Missing exact LOINC concepts in the candidate pool:**
  - Row 180 (`mrsaperin`): no `in Perineum` MRSA culture concept was retrieved, forcing fallback to `Methicillin resistant Staphylococcus aureus [Presence] in Specimen by Organism specific culture` (`3019902`).
  - Row 181 (`p-gfr-kre`): the earlier pass guessed the exact generic creatinine-based eGFR concept (`Glomerular filtration rate/1.73 sq M.predicted ... by Creatinine-based formula`, LOINC 33914-3), yet it was absent from the candidate table, leaving only formula-unspecified `40771922` (`by based on 1.73 sq M`) or specific MDRD/CKD-EPI/Schwartz formulas.
  - Row 187 (`ts-pad-ev`): represents a complex surgical pathology report (`erityisen vaativa`), while the candidate list lacked a general surgical pathology report concept (`Tissue Pathology biopsy report` `40768804` was the closest Tissue pathology concept).
- **Where the earlier pass's guess went astray:**
  - Row 177 (`bm-tel-qr`): the guess dropped `(kvant)` / `-qr` and proposed the qualitative `[Presence]` concept (`3053306`), whereas the code and LongName explicitly specify quantitative transcript measurement (`43055187`, `fusion transcript/control transcript [# Ratio]`). Note also an inconsistency in Kuntaliitto's LongName (`Bm-ETV6-RUNX1 ... verestä`).
  - Row 176 (`b-tvk`): the guess dropped the `Differential` method nuance (`CBC W Differential panel - Blood`), while the candidate list separates `Auto Differential` (`40760140`) from `method unspecified` (`42870592`); since `B-TVK` does not specify automated vs manual, `42870592` avoids inventing a method.
- **Data/harmonisation note:**
  - Row 179 (`kalium,kokoveren`) has deciles of `39.2–49.8 mmol/l` (`N[310]`), indicating lysed total whole-blood potassium (including RBC intracellular potassium) rather than extracellular blood-gas potassium (~4 mmol/l). Mapping it to `Potassium [Moles/volume] in Blood` (`3005456`) will mix two physiologically distinct distributions in OMOP unless distinguished.

#### Group 12

Group 12 had 30 rows spanning routine chemistry (`b-la`, `b-leuc`, `p-urea`, `s-urea`, `fp-urea`, `fs-urea`, `pd-urea`, `se-urea`, `du-urea`, `u-urea`, `kreapika`, `p-kreapika`, `u-kreintp`), hematology (`l-liuska`), coagulation (`p-traika`, `p-larvvva`), rheumatology (`reuma`), and urine microscopy (`u-levyepi`). 29 of 30 rows were mapped, with 1 row (`203` `p-larvvva`) left unmapped because `Va` denotes the confirmatory dRVVT test (excess phospholipid / *varmistus*), whereas the earlier pass's generic guess (`Lupus anticoagulant in Plasma by dRVVT`) failed to retrieve the plain dRVVT confirmation concept and only surfaced dRVVT screen, control, delta, dilute phospholipid, or post-heparin neutralization candidates. Candidate gaps also affected `fp-urea` and `fs-urea` (rows `195`-`198`), where no `--fasting` Urea LOINC concept was offered so the plain `Urea [Moles/volume] in Serum or Plasma` (`3020779`) was selected per guidelines, and `reuma` (row `210`), where no non-IgG quantitative `Rheumatoid factor [Units/volume]` candidate was retrieved. Two Finnish-specific nuances were critical: `l-liuska` (`200`-`201`) uses the `L-` prefix to mean fraction of leukocytes in blood rather than specimen=leukocyte, and `u-kreintp` (`214`-`215`) had an unexplained `intp` suffix, though its `mmol/l` deciles (`2.4`-`13.5`) and `AF[3,16.86]` reference range clearly confirmed spot urine creatinine.

#### Group 13

All 8 rows in group 13 could be mapped to valid, in-target LOINC concepts. Six rows (e-mchp, f-calpro2, fs-jc-pept, p-cl:, p-crp. with unit, and u-kemseul,prot) had straightforward analytes supported by units, deciles, or Finnish screening conventions, while p-crp. without unit (row 226) was supported by its <10 reference range matching mg/L. Row 220 (cldinho) lacked a specimen prefix and toxin gene specification, so it was mapped to the specimen-agnostic Clostridioides difficile DNA concept (40764128) with stool and toxin-gene variants noted as alternatives. No gaps in the candidate list were observed for this group, though minor local code artifacts (trailing punctuation on p-cl: and p-crp., extra characters in e-mchp and fs-jc-pept) prevented national table lookups.

#### Group 14

All 12 rows in group 14 could be mapped to standard in-target LOINC concepts. Two systematic issues appeared in the metadata and candidate space: (1) For `ap-na`, `cp-na`, and `vp-na`, the prefix decoder failed to split the specimen (`ap`, `cp`, `vp`) and instead misparsed the analyte `-na` (Natrium) as `suffix_meaning = Native preparation`; additionally, LOINC/the candidate list lacks `Arterial plasma`, `Capillary plasma`, and `Venous plasma` concepts for sodium, forcing a choice between preserving the vascular site (`Arterial blood`, `Capillary blood`, `Venous blood`) versus preserving the plasma fraction (`Serum or Plasma`). (2) Four codes carry the rapid point-of-care suffix `pika` (`ca-ionpika`, `fiddpika`, `p-na-pika`, `p-pctpika`), of which only `fiddpika` had a matching `by Rapid immunoassay` LOINC candidate (`42870366`), while the others had to map to methodless concepts.

#### Group 15

Mapped 30 of 31 rows in group 15; only row 264 (`s-rnpo2ab`) was left unmapped because the candidate pool contains RNA polymerase I, III, and I+II+III antibodies, with no RNA polymerase II Ab concept. Notable candidate-list gaps include no unmethoded LOINC `Specific gravity of Urine` (forcing a choice between methoded LOINC concepts like `3000330` and methodless SNOMED `4147583` for `u-ominp-h` in row 270), no unmethoded Pleural fluid dsDNA Ab LOINC concept for row 256 (`pf-dnan-ab`), and no `[Units/volume]` SCL-70 Ab concept for row 265 (`scl-70-ab`). Several local or truncated codes lacked specimen prefixes (`-transferriini`, `oma-na+epoc`, `scl-70-ab`, `transf-sat`) or carried unexplained local suffixes (`b-inr-pt`, `p-probnp(k`, `u-ominp-h`), requiring medium or low certainty.

#### Group 16

All 12 rows in group 16 (qualitative `-nho` and quantitative `-nh` nucleic acid tests) could be mapped. Two candidate gaps were identified: (1) for row 273 (`-ebvnh` in `u/ml`), the exact matching concept `648911` (`Epstein Barr virus DNA [Units/volume] (viral load) in Specimen by NAA with probe detection`) has `in_target = FALSE`, leaving no `in_target` concept that preserves both `[Units/volume]` and `Specimen`; (2) for row 276 (`f-baktnho`), the code specifies Feces (`Stool`), but no `Bacteria DNA [Presence] in Stool` candidate exists in the retrieved list, requiring fallback to `1092116` (`in Specimen`). Rows 274 (`-ebvnh`) and 280 (`p-cmvnh`) lacked units and numeric values (`value_missing_p` 100 and 99.91), requiring lower certainty due to ambiguity between `[Units/volume]` and `[#/volume]`.

#### Group 17

All 14 rows in group 17 could be mapped to in-target LOINC concepts. Two systematic decoding issues appeared in the metadata: (1) suffix_meaning misdecoded -m in b-lymf-m and l-lymf-m (rows 283, 284, 289, 290) as Supine (lying down) instead of microscopic/manual differential count, and /ima in fb-leukosyytit/ima (row 288) as Foreign body / implant; (2) prefix_meaning decoded l- in l-lymf-m and l-lymfosyytit (rows 289-292) literally as Leukocyte, which in Finnish hematology denotes the denominator (Lymphocytes/Leukocytes in Blood) rather than a non-blood specimen. For row 288 (fb-leukosyytit/ima), no fasting leukocyte count candidate was present in the candidate list, so the plain Blood concept (3010813) was chosen with medium certainty. Additionally, row 285 shows mixed decimal proportions (0.276-0.433) alongside percentages (11.1-40) under UNIT %.

#### Group 18

All 20 rows in group 18 could be mapped to LOINC concepts in the target vocabulary (`in_target = TRUE`). Most rows were straightforward blood cell counts, red blood cell MCV, and leukocyte differential percentages with clear Finnish names, units, and reference ranges (`rows 297-313`, `315`). Notable cases:
- **Method qualifiers**: `mikroskopointi` (rows `305-306`, `310-311`) and `automaatio` (rows `308-309`) explicitly earned `by Manual count` and `by Automated count`, whereas bare differential/count codes (`297-304`, `307`, `312-313`, `315`) correctly stayed methodless.
- **Contradictory code text**: Row `307` (`l-lylymfosyytit,absoluuttiset/tvk`) contains `absoluuttiset` in the local name, yet `l-` prefix, `%` unit, deciles `[21..43]`, and reference ranges `[20,45]` clearly establish `Lymphocytes/Leukocytes in Blood` (`3002030`).
- **Candidate pool gap**: For row `314` (`u-erytdys`, `U -Erytrosyytit, dysmorfiset`), the candidate pool contained no methodless `in Urine` concept for dysmorphic erythrocytes (only `by Light microscopy` / `in Urine sediment` or `by Automated count`), and without units or values it remains uncertain between `[Presence]` (`40761545`) and `%` (`3038315`).
- **Screening split**: Rows `315` and `316` share `u-leukosyytit,virtsatieinfektionseulonta`; row `315` carries `e6/l` and continuous integer deciles (`1-818`), while row `316` has `value_missing_p = 100` on a screening code and maps to `[Presence]` (`3045414`).

#### Group 19

14 of 15 rows in group 19 could be mapped, covering tumor markers (CA 125, CA 19-9, CEA in serum/plasma and pleural fluid), parainfluenza virus 2 and 3 antigens, and lymphocyte HLA antigen typing. Row 327 (`s-aspeag`, `S -Aspergillus, antigeeni`) could not be mapped because the semantic search returned only `Aspergillus ... Ab` (antibody) concepts and missed `Aspergillus sp Ag` / galactomannan antigen concepts despite the guess explicitly saying `Aspergillus sp Ag [Presence] in Serum`. For row 320 (`ly-hla`), no candidate included a Lymphocytes specimen, forcing a low-certainty mapping to `HLA Ag present [Identifier]`. For rows 317, 318, and 319, the leading hyphen in `TEST_NAME` indicates missing specimen prefixes.

#### Group 20

All 17 rows in group 20 (16 ionized calcium codes and 1 ionized magnesium code, row 348) could be mapped to standard `in_target` LOINC concepts. Two main gaps appeared in the candidate list and source data: (1) fasting ionized calcium codes (`fp-kalsium,ionisoitunut` in rows 337-338 and `fs-kalsium,ionisoitunut` in row 339) have no `--fasting` LOINC candidate in the list, forcing fallback to the non-fasting Serum or Plasma concept `3021347`; and (2) rows 332 and 340 lack a specimen prefix while row 342 uses `pt-` (Patient), leaving minor ambiguity between Serum or Plasma and Blood. Rows 334, 336, 338, and 347 had `evidence_level` = `name` without unit or values, whereas row 344 lacked `UNIT` and `value_deciles` yet provided `reference_ranges` (`1.15-1.3`) that independently confirmed `mmol/l`.

#### Group 21

All five rows in group 21 could be mapped cleanly to `in_target` LOINC concepts with `mmol/L` target units. Rows 349, 350, 351, and 353 had explicit units (and values/reference ranges for 349-351) confirming `[Moles/volume]`, exact specimens (`valtimoveri`, `kapillaariveri`, `p-`), and challenge timings (`gluk.ras2h` -> `--2 hours post dose glucose`, `60min-näyterasituksessa` -> `--1 hour post dose glucose`) without needing to assume an unstated oral glucose dose (such as 75 g). Row 352 lacked a unit and numeric values (`evidence_level` = `name`), so `[Moles/volume]` was chosen at `medium` certainty based on standard Finnish SI reporting for lactate, with the mass concentration concept noted as a formal alternative.

#### Group 22

###### Group 22 Summary

- **Mapped rows (30/33):**
  - `p-bnp` (369–371), `p-pthrp` (372–373), `p-rf` (374–376), `pf-rf` (377–378), `s-rf` (381–385), and `sy-rf` (386) mapped cleanly to standard `in_target` LOINC concepts.
  - `fp-pth` (357–359) mapped to `Parathyrin.intact` (`3000067` / `3010566`), and `fp-rf` / `fs-rf` (360–365) mapped to `Rheumatoid factor` (`3021614` / `3043745`), with `medium` certainty because no `--fasting` LOINC candidate was present in the candidate table.
  - Unprefixed codes `-cv19ag5` (354), `-tbvr` (355), `cd4/cd8` (356), and `rf` (379–380) were mapped to specimen-neutral concepts (`Respiratory system specimen` or `Specimen`) to avoid inventing an unstated specimen, with the more specific `Upper respiratory`, `Blood`, or `Serum or Plasma` concepts noted as alternatives.
- **Unmapped rows (3/33):**
  - `p-antifxa` (366–368) was left unmapped because the earlier guess (`Heparin anti-Factor Xa [Units/volume] in Plasma`) retrieved `Heparin anti Xa [Units/volume] in Nonbiological fluid` (`3012343`, wrong specimen) and drug-specific concepts (`Heparin unfractionated`, `LMW Heparin`), missing a generic plasma `Heparin [Units/volume] in Platelet poor plasma` concept.
- **Gaps & process observations:**
  - The candidate pool lacked `--fasting` variants for PTH and RF, and lacked `Rheumatoid factor [Presence] in Serum or Plasma` (forcing `fp-rf-o` onto `in Serum`).
  - Note that `40757349` (`CD3+CD4+/CD3+CD8+ [# Ratio] in Blood`) lists `target_unit = %`, which does not match a plain ratio (`0.3–3.29`).

#### Group 23

All 12 rows in group 23 could be mapped, with high certainty on `fp-triglyseriditplasmasta` (387), `ph,seerumista,osatutk` (391), `s-testosteroni,vapaa,laskettu,seerumista` (395), `sy-mononukleaarisetleukosyytit,nivelnesteestä` (396), and `testosteroni,vapaa,laskettu,seerumista` (398).

Notable gaps and ambiguities in the candidate list:
- **Fasting ionized calcium (389):** `paastoseeruminkalsium-ioni.aktuaali` specifies fasting, which is absent from the `Calcium.ionized` LOINC candidates, forcing fallback to the plain `Calcium.ionized [Moles/volume] in Serum or Plasma` (`3021347`).
- **Complement alternative pathway `s-ch100al` (393, 394):** The earlier guess searched for `Complement alternative pathway [Ratio] in Serum`, which missed a direct LOINC CH100/AP100 match (only LOINC AH50 concepts were retrieved). SNOMED `37174451` (`Alternative (AP100) complement pathway haemolytic activity percent in serum`) and `37173177` (`CH100 (100% haemolytic complement) alternative pathway in serum`) fit the Finnish LongName better than LOINC AH50 (`44817194`).
- **Synovial fluid PMNs (397):** `sy-polymorfologisetleukosyytit,nivelnesteestä` had no in-target LOINC `Polymorphonuclear cells/100 leukocytes in Synovial fluid` candidate (only `in Body fluid`, out-of-target), so it was mapped to `Granulocytes/Leukocytes in Synovial fluid` (`3006571`).
- **Abbreviated/generic names (390, 392):** `perusterveyspakettikol` lacks an explicit specimen in the code, and `pölyerittely,ige:vat(s-)` is ambiguous between generic house dust IgE and a specific allergen breakdown.

#### Group 24

All three rows in Group 24 could be mapped. Row 399 (3939b-fidd-o) carried a qualitative -o suffix in its code, but the 0% missing values, mg/l unit, [0,0.5] reference range, and pikatesti label clearly established it as a quantitative rapid blood test (LOINC 42870366). Rows 400 and 401 (p-fidd, with and without unit) mapped to LOINC 3051714 (Fibrin D-dimer FEU [Mass/volume] in Platelet poor plasma), which has no unstated method and high record usage; the candidate list lacked a plain LOINC Fibrin D-dimer [Mass/volume] in Platelet poor plasma concept without FEU/DDU specification, though the [0.1,0.5] mg/l reference range supports FEU. The earlier guesses omitted both the rapid test qualifier on row 399 and the FEU/Platelet poor plasma specificity on rows 400-401, which the pooled candidate search still successfully surfaced.

#### Group 25

All 20 rows in group 25 were mapped using `in_target = TRUE` LOINC concepts. Most rows (hemoglobin `-vt` variants, creatinine, CK-MB mass, and plain serum/plasma CRP) matched cleanly on analyte, specimen, and SI units/deciles. Several rows required judgment where LOINC granularity differed from the Finnish code: `b-hlakeli` (row 405) mapped to `HLA-DQ2 and HLA-DQ8 [Interpretation]` because no candidate combines both alleles with a `[Presence]` property, Blood specimen, and Molecular genetics method; `fp-renin-m` (rows 407-408) mapped to `Renin [Units/volume] in Plasma --supine` and `fs-c-reaktiivinenproteiini` (row 409) to plain CRP because `--fasting` variants for supine renin and CRP were absent from the candidates; and `c-reaktiivinenproteiini,vieritutkimus` (row 406) mapped to `1091617` (`in Serum, Plasma or Blood`) rather than `Serum or Plasma` (`3020460`) or `by Rapid immunoassay` (`1469985`) because neither a specimen nor a specific immunoassay method was stated in the local code. Noticeably, several `evidence_level = name` rows (408, 412, 419) still carried useful `reference_ranges` or `test_outcome` counts that helped constrain the property and interpretation.

#### Group 26

All 23 rows in group 26 could be mapped to `in_target = TRUE` LOINC concepts. Most rows (aPTT, conjugated bilirubin, free/total PSA ratio, free protein S antigen, PAPP-A, PINP, thymidine kinase, and blood hemoglobin rapid test) had unambiguous matches backed by units, value deciles, or reference ranges. Two gaps/ambiguities stood out: (1) for `b-hb-ief` (row 422), no `by Isoelectric focusing` LOINC candidate was retrieved despite the exact guess, so it was mapped to the methodless `Hemoglobin pattern [Interpretation] in Blood` (`3015697`) with `by Electrophoresis` (`3053000`) as an alternative; (2) for `tromboplastiiniaika,inr-tulostus` (rows 443-444), the code omits any specimen while the earlier pass guessed `INR in Plasma`, whereas `INR in Platelet poor plasma or blood by Coagulation assay` (`3042605`) better reflects the unstated specimen. Additionally, `s-ribonukleoproteiinit,nukleaarinen,vasta-ainee` (row 440) is truncated at 45 characters and lacks both units and reference ranges, leaving `[Units/volume]` vs `[Presence]` uncertain.

#### Group 27

All 16 rows in group 27 were mapped to in-target LOINC concepts: `b-eosin` (445-446) to `3013115` (`Eosinophils [#/volume] in Blood`), `eosin` and `l-eosin` (447-448, 450-451) to `3006504` (`Eosinophils/Leukocytes in Blood`), `f-yersvi` (449) to `3014765` (`Yersinia sp identified in Stool by Organism specific culture`), `s-estdio` (452-453) to `3026725` (`Estradiol (E2) [Moles/volume] in Serum or Plasma`), `s-hepsid` (454-456) to `42870325` (`Hepcidin 25 amino acid peptide [Moles/volume] in Serum or Plasma`), and `u-osmoie`/`u-osmole` (457-460) to `3026782` (`Osmolality of Urine`). Note two data/process points: row 454 (`s-hepsid`) carries an implausible unit `mmol/l` (1% unit_share, likely a typo for `nmol/l`), though it still points to `[Moles/volume]`; and rows 446, 448, 451, 456, and 460 are marked `evidence_level` `name` even though `reference_ranges` are populated and clearly distinguish `10^9/L` vs `%` and `nmol/L` vs `mOsm/kg`.

#### Group 28

All 19 rows in group 28 were mapped to standard in-target LOINC concepts. For rows 463 and 464 (`b12-vitamiini,transkobalamiiniii:eens`), the earlier pass guessed a non-existent LOINC name (`Cobalamin (Vitamin B12).transcobalamin bound ...`), but the candidate list still contained the exact biochemical equivalent `Holo-transcobalamin II [Moles/volume] in Serum` (`43054903`). Two minor gaps appeared in the candidate pool: `nU-AlbKre` (rows 468 and 469) specifies night/morning urine (`nU-`), for which only general `in Urine` (`3020682`) was available rather than a first-morning or timed-overnight urine concept; and rows with missing units (`462`, `464`, `471`, `475`, `479`) required inferring standard Finnish SI or qualitative reporting, lowering certainty accordingly.

#### Group 29

All 20 rows in group 29 could be mapped to in-target LOINC concepts. Two specimen/naming gaps stood out: `cb-hba1c` (row 485) had no `in Capillary blood` HbA1c candidate and was mapped to the `Blood` IFCC concept (`40762352`), and `igm` (row 486) lacked a specimen prefix and was mapped to Serum or Plasma (`3028026`) with low certainty based on `g/l`. For the `igh-d` rows (483, 484, 495), LOINC names immunoglobulin heavy chain rearrangements as `HC gene rearrangements` (`3017312`, `40763629`), which matched the `-d` DNA test suffix (`by Molecular genetics method`) better than the `IGH ... by FISH` candidate (`21492159`). Notably, row 482 (`b-hba1c` with missing `UNIT`) had IFCC `mmol/mol` reference ranges (`20-42`) that favored `40762352` over the earlier pass's plain `3004410` guess.

#### Group 30

All 24 rows in group 30 were mapped to in-target LOINC concepts. Two candidate-list gaps lowered certainty on four rows: (1) for `li-fostau` (rows 500-501), the candidate table lacked a plain `Tau.phosphorylated [Mass/volume] in Cerebral spinal fluid` concept without epitope 181 or `by Immunoassay`, so `43055225` was chosen at medium certainty; (2) for `p-pc` (rows 504-505, reported in `%` activity), there was no method-free `Protein C [Units/volume] in Platelet poor plasma` concept, leaving ambiguity between `by Coagulation assay` (`3020665`) and `by Chromogenic method` (`3001149`). For `p-troponiinit` (row 506), the high-sensitivity concept (`40769783`) was strongly confirmed by the `ng/l` unit and `0-14.3` reference range despite no `hs` marker in the code name. Also note two data/metadata anomalies: row 520 (`s-tsh`) has an erroneous `u/l` unit contradicted by `mU/L`-scale deciles (`0.46-3.74`), and `42870560` (`Thyrotropin [Units/volume] in Cord blood`, rows 522-523) lists `target_unit` `10*-6.[iU]/L` (`uIU/L`) rather than `10*-3.[iU]/L` (`mIU/L`), which should be checked during unit harmonization.

#### Group 31

All 21 rows in group 31 were mapped, covering cortisol (`fs-korsol`, `p-korsol`, `s-korsol`, `sa-korsol`), HDL/total cholesterol ratios (`hdl/kol`, `hdl/kol.`), blood myelocytes (`l-myelos`), mycophenolate (`p-mypa`), methanol (`s-meoh`), and three local `-hoi` codes (`fl-gyn-hoi`, `p-lakthoi`, `pt-ekghoi`). Two candidate-list gaps were noted: there is no fasting `Cortisol [Moles/volume] in Serum or Plasma` concept for `fs-korsol` (row 525, forcing fallback to the plain concept `3036481`), and there is no method-free `Microscopic observation [Identifier] in Vaginal fluid` concept for `fl-gyn-hoi` (row 524, mapped with low certainty to `Wet preparation` `3021466`). Additionally, the local `-hoi` suffix (appearing on `fl-gyn-hoi`, `p-lakthoi`, and `pt-ekghoi`) is absent from the national code table; verifying its exact local meaning (likely ward/point-of-care or nursing-performed) would confirm whether `p-lakthoi` uses plasma or whole blood and whether `fl-gyn-hoi` is indeed wet-prep microscopy.

#### Group 32

All six rows in group 32 were mapped. Rows 547 (`b-kdiffi,mono`, `%`), 549 (`konediffi,lym`, `%`), and 550 (`konediffi,neuttot`, `e9/l`) mapped with high certainty using their explicit automated differential (`kdiffi`/`konediffi`) qualifier, units, and value distributions, though rows 549 and 550 lack an explicit `b-` specimen prefix in the code. Row 545 (`b-diffi,l-eos`, `%`) mapped to the unmethoded LOINC concept `3006504` with medium certainty because `diffi` without `k` does not explicitly name a method even though the integer deciles suggest manual counting. Row 548 (`b-kdiffi,mono`, no unit or values) was mapped to the `%` differential form (`3011948`) with low certainty and `3033575` (`[#/volume]`) as an alternative. The main candidate gap was for row 546 (`b-diffi-kd`), an automated leukocyte differential panel order without CBC: the earlier pass guessed `WBC Differential panel - Blood by Automated count`, which has no exact LOINC candidate here, leaving a choice between LOINC `Leukogram panel - Blood` (`3050452`, missing the automated qualifier) and SNOMED `Differential count of white blood cells by automated method` (`37174416`).

#### Group 33

All 36 rows in group 33 (electrolytes and minerals: Ca, K, Na, Li across arterial/capillary blood, serum/plasma, fasting serum/plasma, spot urine, and 24-hour urine) were mapped to in-target LOINC concepts. For the fasting electrolyte rows (`fp-ca` rows 561-562, `fp-k` row 563, `fp-na` rows 564-565, `fs-ca` row 566), no `--fasting` LOINC concepts exist in the candidate pool (or in LOINC for routine Serum/Plasma Ca/K/Na), so the plain `Serum or Plasma` concepts were used as instructed. Two minor data quality quirks stood out: the automated `suffix_meaning` parser falsely decoded the element symbol `-na` (Natrium/Sodium) as `Native preparation` on rows 553, 559-560, 564-565, 571-572, 579-580, and 585-586, and row 573 (`s-ca`, `UNIT` `g/l`, `n`=13, `unit_share` 0%) may reflect a source unit typo for `mmol/l` despite mapping to `Calcium [Mass/volume] in Serum or Plasma` (`3006906`) based on its `name+unit` evidence.

#### Group 34

All 14 rows in group 34 were mapped. Rows with explicit units and values (`b-everoli`, `b-tacro`, `b-trombos`, `du-tilavu`, `s-tygl-va` with `u/ml`) mapped cleanly at high certainty, and care was taken not to add unstated methods such as Automated count on `b-trombos` or `--trough` on TDM levels. Two candidate gaps lowered certainty: no `--fasting` HDL cholesterol candidate was available for `fp-kolhdl` (row 595), and no plain `Thyroglobulin Ab [Units/volume] in Serum` without a method was available for `s-tygl-va` (rows 599-600), requiring `in Serum or Plasma`. `cu-tilavu` (row 592) represents a timed urine collection of unspecified duration rather than a spot sample, which `Volume of Urine` only approximates. Finally, `s-kipa` (row 598) lacks a `LongName` in the national table; while `ki`+`pa` (kilpirauhaspaketti), `n=39,615`, and 100% missing values fit `Free T4 and TSH panel - Serum or Plasma`, confirming local panel definitions would improve confidence.


## group-size-30

### 2_GuessLoincName

#### Group 1

All 7 rows represent locally formatted Finnish names for Sjögren syndrome A (Ro, Ro52, Ro60) and B (La) extractable nuclear antibodies in serum, none of which matched the national `LongName` or `analyte_meaning` lookup tables. Two notable ambiguities appeared: (1) rows 2, 3, 4, 6, and 7 have `evidence_level` = `name`, `value_missing_p` = 100, and `N`/`A` outcome flags without a `-O` suffix, making it uncertain whether those local systems actually report qualitative text (`[Presence]`) or simply lacked extracted numeric values for `[Units/volume]`; (2) row 7 encodes the specimen as a trailing Finnish word (`seerumista`) rather than an `s-` prefix, so `prefix_meaning` is blank. Having sample non-numeric result strings (e.g., positive/negative) or assay method hints for `value_missing_p` = 100 rows would resolve the qualitative vs. quantitative ambiguity.

#### Group 2

This group consists entirely of antibody assays (infectious serology, autoantibodies, and allergen-specific IgE), with complete LongName coverage that made component identification unambiguous. The main ambiguities were: (1) missing units in rows like `li-borrabm` (row 9), `li-chpnabg` (row 10), `s-ihotab` (row 23), and `s-legiabm` (row 25) where antibodies could potentially be reported either as `[Units/volume]` (EIA) or `[Titer]` (IFA) or qualitatively; reference ranges (`[,3]` for CSF Borrelia, `[0,10]` for skin basement membrane) helped anchor the likely scale, though without explicit units in the `name`-only rows there remains uncertainty between `[Units/volume]`, `[Titer]`, and `[Presence]` (e.g., when 96-100% of values are missing and only N/A flags appear, some laboratories may report these as qualitative text results rather than censored numeric values); (2) LOINC's `Serum` vs `Serum or Plasma` distinction for `P-` prefixed tests (`p-c1qabg`, `p-kardabm`) versus `S-` prefixed tests; and (3) exact LOINC allergen phrasing for `s-leppäe` (t2: Alder vs Grey alder vs Alnus incana), `s-paprike` (f218: Paprika vs Sweet pepper), and `s-ranao3e` (f443: Ana o 3 recombinant cashew). Normalizing or mapping Phadia/ImmunoCAP allergen codes (`c5`, `e3`, `t2`, `f44`, `f1`, `f218`, `f443`) directly to LOINC allergen names would eliminate spelling variation in semantic retrieval.

#### Group 3

Several serology and autoantibody rows in this group (`li-hsv2abg`, `li-hsvab`, `li-toxoabg`, `s-chlaab`, `s-dengab`, `s-hsvab`, `s-infbab`, `s-schiab`, `s-toxoab`, `s-treponemapallidum,vasta-aineet`) lack both units and numeric values (`value_missing_p` 100) and carry no `-O` suffix, leaving it ambiguous whether they are reported qualitatively (`[Presence]`), as titers, or quantitatively (`[Units/volume]`); having sample text values (e.g., positive/negative vs. `<` censored strings) would resolve this cleanly. Row 45 (`s-hivab`) has unitless decimal values `[0.067..0.091]`, characteristic of an automated S/CO index/ratio, which maps ambiguously across `[Units/volume]`, `[Ratio]`, and `[Presence]` in LOINC. Row 51 (`s-toxoabg`, no unit) has `value_missing_p` 98.71 with numeric deciles `[3.1..69]` matching `iu/ml` (as in row 50) alongside a much lower mean reference range (`AF[0,1.6]`), suggesting mixed qualitative/text-censored and index/IU reporting under the same missing-unit bucket. In row 54 (`s-tuma,vasta-aineet`), the unit is missing (`evidence_level` `name`), but the reference range upper bound (`~330-340`) still indicates a `1:320` titer cutoff. Finally, rows 58-60 (`sentromeeri(cnpb),vasta-aineet`, `treponemapallidum,vasta-aineet`, `tyreoglobuliini,vasta-aineet`) omit the specimen prefix in `TEST_NAME`, leaving the system unstated.

#### Group 4

This group consists entirely of glucose tests, highlighting several systematic ambiguities in local Finnish codes. First, the `-p` suffix on `fp-gluk-p` (rows 67-68) and `p-gluk-p` (row 77) was falsely decoded by the prefix/suffix parser as `Upright (standing)` (from posture-dependent tests like renin/aldosterone), whereas the `4-6.1 mmol/l` reference ranges show these are standard glucose measurements where `-p` likely denotes `pikatesti` (point-of-care) or `päivystys` (stat). Second, `fp-gluk-2` (rows 65-66) and `fp-gluk0` (rows 69-70) carry the `fP-` fasting prefix alongside OGTT challenge timepoints (`-2` and `0`); for `fp-gluk-2`, the `[0,7.8]` mmol/l reference range confirms it is the 2-hour post-glucose load sample rather than a true fasting sample, while `fp-gluk0` blurs `--fasting` and `--baseline`. Third, several local suffixes and truncations remain opaque without source-system dictionaries, such as `cb-glukr` (whether `-r` means challenge/rasitus or routine), `p-gluk,tk`, `p-gluk-vt/0m`, `p-gluk(2`, and `p-gluk:`. Finally, row 83 (`p-gluk60`) has `evidence_level` `name` despite `value_missing_p` being 13.95%, meaning numeric deciles were suppressed or unavailable, and row 68 has `evidence_level` `name` even though `reference_ranges` (`[4,6.1]`) are present and already imply `mmol/l`.

#### Group 5

Several local suffix conventions created ambiguity in this group. First, `b-hb-p` (rows 92-93) had its `-p` decoded by the prefix/suffix parser as `Upright (standing)`, whereas in Finnish clinical hemoglobin codes `-p` alongside `b-hb-pt` and `b-hbpoc` almost certainly means `pikatesti` (point-of-care) rather than posture. Second, `p-b12-bc` (rows 106-107) has values 48-119 pmol/l, which fits holotranscobalamin (active B12, `bound cobalamin`) much better than total/unsaturated vitamin B12 binding capacity (which is typically an order of magnitude higher), even though `-bc` is conventionally decoded as `Binding capacity`. Third, `vb-he-tase,vb-ph` (row 117) is a concatenated code where the acid-base balance panel name precedes the specific analyte (`vb-ph`) shown by the 7.34-7.48 values. Finally, `y.pse3aba` (row 118) has no unit, values, or recognizable analyte root and was left empty; having the originating laboratory or system name for `y.`-prefixed legacy codes would help disambiguate such entries.

#### Group 6

Several data quality issues and ambiguities stood out in this group: (1) Unit entry errors on `p-uraat` (row 132) and `s-uraat` (row 150) where `mmol/l` is recorded in 0-1% of rows alongside values and reference ranges clearly on the `umol/l` scale (155-480). (2) Truncated or non-standard mnemonic codes without `LongName` or `analyte_meaning`, such as `s-enaabl` (row 137, ambiguous between a missing `b` in `bl` for immunoblot vs `l` for `laaja` extended panel, complicated by `value_missing_p` of 67.5% without deciles), `s-enaab2` (row 136), and the mold antibody codes `s-statabg` and `s-stchabe` (rows 143-144, where *Stachybotrys atra* vs *S. chartarum* and IgG vs IgE must be inferred purely from two-letter abbreviations). (3) `xxbaso` (row 160) lacks a standard specimen prefix (`xx` placeholder), requiring the `[0,1]` `%` distribution and reference range to confirm blood leukocyte differential basophils. Providing `LongName` or `analyte_meaning` from regional sub-tables or including observed non-numeric result strings (e.g., `pos`/`neg` vs titers) when `value_missing_p` is high would significantly reduce guesswork on the ENA and mold antibody rows.

#### Group 7

This group consists mostly of local variants of pH 7.4-adjusted ionized calcium (`-caio7.4`, `ca++/7.40`, `fs-ca++/7.40`, `p-ca(7.4)`, `p-caion7.4`, `s-caion7.4`) plus two legacy dotted codes (`p-amyl.`, `p-at3.`), none of which matched `LongName` or `analyte_meaning` because of punctuation, missing prefixes, or non-standard abbreviations. Two ambiguities arose: first, rows 161-163 omit the specimen prefix entirely (`-caio7.4`, `ca++/7.40`), so it is unclear from the name alone whether they come from whole blood (`in Blood`, e.g., blood gas analyzer) or `in Serum or Plasma` (though the fasting serum row `fs-ca++/7.40` suggests serum/plasma); second, `p-at3.` (Antithrombin III) reported in `%` maps in LOINC either to `[Units/volume]` (ACnc) or to an `actual/normal` ratio and is often scoped to `Platelet poor plasma` rather than generic `Serum or Plasma`. Additionally, row 171 (`p-caion7.4`) is labeled `evidence_level = name` despite having `value_missing_p = 10.2` (values present in the underlying data without deciles/unit displayed), and trailing dots (`p-amyl.`, `p-at3.`) and parenthesized/slashed suffixes (`(7.4)`, `++/7.40`) prevented national dictionary matching; normalizing punctuation and mapping `caio`/`ca++`/`caion` before lookup would recover `analyte_meaning` automatically.

#### Group 8

Several rows in this group highlight important local-coding ambiguities: `p-krea+gfr,pt-gfre-md` looks like a concatenated panel code (`p-krea+gfr`), yet the observed values (`40-103`) and unit (`ml/min/173m2`) clearly belong only to the MDRD eGFR component. `du-urea` (row 182) shows a reference range of `AF[34.24,55.16]` with no unit, which sits awkwardly between typical `mmol/24h` (`250-550`) and `g/24h` (`12-20`) ranges, making `[Moles/time]` vs `[Mass/time]` uncertain without a unit. `kalium,kokoveren` (row 188) has deciles `39.2-49.8 mmol/l`, confirming true whole-blood intracellular+extracellular potassium rather than plasma potassium. Highly compressed local mnemonics without `LongName` (`p-larvvva`, `s-aspvere`, `s-prlrec`, `u-kreintp`, `ts-pad-ev`, `mrsaperin`) required careful clinical inference; surfacing sample text values (for `value_missing_p` near 100%) or local laboratory catalog descriptions would substantially reduce guesswork for qualitative and pathology codes.

#### Group 9

All eight rows in this group had empty `LongName` and `analyte_meaning` fields because of minor formatting and local-naming variations: trailing punctuation (`p-cl:`, `p-crp.`), an added character or version number (`e-mchp`, `f-calpro2`, `fs-jc-pept`), a dropped specimen prefix (`cldinho` for `F-CldiNhO`), and a comma-qualified sub-analyte of a urine dipstick screen (`u-kemseul,prot`). Two ambiguities stand out: `cldinho` lacks a specimen prefix and could target either Clostridioides difficile organism or toxin B gene (`tcdB`) nucleic acid, and `u-kemseul,prot` has 10.4% numeric entries of `1` and `2` (ordinal dipstick grades rather than a concentration), so `Protein [Presence] in Urine by Test strip` was chosen over a mass concentration. Stripping trailing punctuation (such as `.` and `:`) and ignoring trailing version digits before matching against the national code table would resolve several of these codes automatically in preprocessing.

#### Group 10

Group 10 highlights two systematic issues in the Finnish code parsing: first, `ap-na`, `cp-na`, and `vp-na` have `suffix_meaning` misdecoded as Native preparation (confusing `-Na` with `-Na` native suffix instead of the sodium analyte) and empty `prefix_meaning` because arterial (`aP`), capillary (`cP`), and venous (`vP`) plasma prefixes are not in the prefix dictionary; second, local point-of-care (`pika`, `oma-na+epoc`) and truncated (`p-probnp(k`, `-transferriini`) codes drop specimen prefixes or standard endings. Additionally, `s-rnpo2ab` is ambiguous between U1-RNP and RNA polymerase II antibodies, `u-ominp-h` does not clarify whether `-h` indicates hydrometer or another method, and `sy-mononuk` (row 265) mixes low decimal values (0.18–0.75) with integer percentages (4–66) when the unit is missing.

#### Group 11

This group consists of nucleic acid amplification (NAA) tests (`nh`/`nho`) and highlights several recurring ambiguities: (1) Many codes carry a leading hyphen or omit the specimen prefix entirely (`-bokanho`, `-chtrnho`, `-ebvnh`, `campnho`, `infbnho`, `pin3nho`), forcing `Specimen` as the system even when a respiratory or stool sample is clinically typical, and leaving `suffix_meaning` empty despite clear `-nh`/`-nho` endings. (2) Quantitative viral load codes (`-ebvnh` in row 274 and `p-cmvnh` in row 280) show 99.9–100% missing numeric values and no units, likely because undetectable or censored results (`<20`) are stored as text strings; without knowing whether labs report IU/mL or copies/mL, the property bracket had to be omitted on those unitless rows. (3) `f-baktnho` (row 276) literally reads as bacterial nucleic acid in stool, but in Finnish practice this code commonly orders a multiplex gastrointestinal pathogen PCR panel, which could map to `Bacteria identified in Stool by NAA with probe detection` or a GI panel term rather than a single `[Presence]` concept.

#### Group 12

Several systematic issues stand out in this hematology and urinalysis group: (1) False suffix decoding on `-m` in `b-lymf-m` (rows 284-285) and `l-lymf-m` (rows 300-301), where the parser decoded `-m` as `Supine (lying down)` instead of microscopy (`mikroskopointi` / manual differential count); (2) False suffix decoding on `/ima` in `fb-leukosyytit/ima` (row 296) as `Foreign body / implant`, whereas `/ima` is likely a local site or workflow tag; (3) Contradictory local naming in `l-lylymfosyytit,absoluuttiset/tvk` (row 299), which contains the word `absoluuttiset` (absolute) alongside a typo (`lylymfosyytit`), even though the `l-` prefix, `%` unit, deciles `[21..43]`, and reference ranges `[20,45]` clearly show it is a relative lymphocyte fraction; (4) Mixed fraction and percentage reporting under `%` in `b-lymfosyytit` (row 286), where lower deciles `[0.276..0.433]` are proportions while upper deciles `[11.1..40]` and the reference range `[20,45]` are percentages; and (5) `u-erytdys` (row 314) and `u-leukosyytit,virtsatieinfektionseulonta` (row 316) lack both units and numeric values (`value_missing_p = 100`), making it ambiguous whether they represent qualitative presence/ordinal reporting or quantitative counts/fractions where numbers were omitted.

#### Group 13

This group contains several tumor marker codes (`p-ca19-9`, `s-ca19-9`, `p-cea`, `pf-cea`, `s-cea`) split into rows with and without units; in `p-cea` (row 324) and `s-cea` (row 331), `evidence_level` is `name`, yet `reference_ranges` (`AF[0,4.73]`, `AF[0,4.83]`) are present and confirm `[Mass/volume]`. Three codes start with a bare hyphen (`-ca12-5`, `-pin2ag`, `-pin3ag`) because the specimen prefix was omitted in the source data; `-ca12-5` can still be mapped to `Serum or Plasma` via its `u/ml` unit, whereas `-pin2ag` and `-pin3ag` lack any specimen context, leaving ambiguity in LOINC between `Specimen`, `Respiratory specimen`, `Nose`, or `Nasopharynx`. `ly-hla` (`Ly-Kudosantigeeni`, row 320) is also underspecified: without values, units, or text samples, it is unclear whether it represents a single qualitative/identifier HLA result or a multi-locus HLA typing panel, and whether LOINC expects `Blood` or `Lymphocytes`. Similarly, `s-aspeag` (row 327) has 100% missing values and no unit, creating ambiguity between a qualitative `[Presence]` concept and a quantitative/index galactomannan assay; capturing sample text values (e.g., `pos`/`neg`, index numbers, or respiratory specimen strings) for 100%-missing-numeric rows would resolve these ambiguities.

#### Group 14

This group consists mostly of ionized calcium variants written as descriptive Finnish strings rather than standard Kuntaliitto abbreviations, leaving LongName and analyte_meaning empty for rows 332-347. Key ambiguities included: (1) row 342 (pt-kalsium,ionisoitunut) uses the Pt- (Patient) prefix for a concentration in mmol/l, likely representing a point-of-care whole blood or serum/plasma measurement; (2) rows 332 and 340 lack a specimen prefix entirely, requiring defaulting to Serum or Plasma; (3) distinguishing plain ionized calcium (actual pH, e.g., row 345 s-kalsium,ionisoitunut,aktuaalisessaph:ssa) from pH 7.4-adjusted ionized calcium, where reference ranges helpfully differed slightly (1.15-1.31 vs 1.19-1.33 mmol/l); and (4) missing units in minor unit-share rows (334, 336, 338, 344, 347) and fasting variants (fp-, fs-) where LOINC may not maintain separate fasting terms for ionized calcium.

#### Group 15

Key ambiguities and data patterns in this group: (1) Row 371 (`p-bnp`) has unit `ng/ml` (0% share, n=14) paired with a reference range upper limit of `100`, which clearly corresponds to `ng/l` (`pg/ml`) rather than `ng/ml` — suggesting a manual unit entry error, though both map to `[Mass/volume]`. (2) Several `name`-only rows lacking units (`355`, `372`, `375`, `378`, `393`) carry `reference_ranges` whose magnitudes cleanly disambiguate mass vs. molar units (e.g., `fp-pth` 13.87-61.96 confirms `ng/l` `[Mass/volume]`, while `p-pthrp` 0-1.83 confirms `pmol/l` `[Moles/volume]`). (3) Row 352 (`fp-glukoosi(gluk.ras2h)`) combines a fasting prefix (`fp-`) with a 2-hour oral glucose tolerance challenge marker in the analyte string, requiring `--2 hours post dose glucose` rather than `--fasting`. (4) Row 384 (`pölyerittely,ige:vat(s-)`) uses the word `erittely` (panel/mix) while reporting a single quantitative IgE value (<0.35), likely representing a house dust allergen mix IgE rather than a multi-test panel; clarifying the exact allergen mix (e.g. `hx2`) would tighten the LOINC match. (5) Row 380 (`perusterveyspakettikol`) embeds a package name prefix before the analyte abbreviation `kol` (cholesterol), which is confirmed by the `4.4-7.2 mmol/l` deciles; flagging package-prefixed single-component codes in preprocessing would help avoid mistaking them for panels.

#### Group 16

Key observations and ambiguities in group 16:

1. **Qualitative suffix contradicted by quantitative data**: Row 405 (`fibriinind-dimeerit,pikatesti(3939b-fidd-o)`) embeds the qualitative Finnish code `-o`, yet has `UNIT = mg/l`, `value_missing_p = 0`, and a quantitative reference range `[0,0.5]`. Quantitative POC D-dimer readers often reuse the legacy `-O` code, so trusting the unit/values over the `-o` suffix was essential.
2. **Compound modifiers (`fP` + `-m`)**: Rows 408–409 (`fp-renin-m`) specify both fasting (`fP`) and supine posture (`-m`). LOINC typically models `--supine` rather than combining fasting and posture in one challenge suffix, making it a choice between which modifier to surface for search.
3. **Multiple CRP variants and detection floors**: Rows 404, 410, 418–419, and 432–433 all measure CRP. Row 404 is clearly censored at 5 mg/l (standard POC CRP), whereas row 432 has deciles starting at 0.4 mg/l alongside a standard reference range `[0,5]`—ambiguous between a low-detection standard CRP and high-sensitivity CRP.
4. **Truncated and unparsed local names**: Several rows use long Finnish names with embedded national codes in parentheses (`kreatiniini(4600p-krea)`, `fibriinind-dimeerit,plasmasta(p-fidd)`) or truncated strings (`s-ribonukleoproteiinit,nukleaarinen,vasta-ainee` in row 438) where `LongName`, `prefix_meaning`, and `suffix_meaning` remain empty. Extracting the parenthetical Finnish code when present would immediately populate `LongName` and `prefix_meaning`.

#### Group 17

In this group, three main ambiguities stood out: (1) `eosin` (rows 447-448) lacks a specimen prefix, though `%` values of 1-6 and matching reference ranges point to blood leukocyte differential (`Eosinophils/100 leukocytes in Blood`); similarly, `l-eosin` (rows 450-451) has a `Leukocyte` prefix meaning fraction of leukocytes in blood rather than a separate leukocyte specimen. (2) `s-hepsid` row 454 carries `mmol/l` at 1% `unit_share` without numeric values, likely a data-entry typo for `nmol/l`, though both map to `[Moles/volume]`. (3) `u-osmoie` (rows 457-458) appears to be an OCR or spelling variant of `u-osmole` (`U-Osmol`), confirmed by `mosm/kgh2o` and urine reference ranges (~150-900). Also, rows labeled `evidence_level` = `name` (such as 446, 448, 451, 456, 460) still carry `reference_ranges`, which are very helpful for confirming scale/units even when `value_deciles` are absent.

#### Group 18

Several ambiguities came up in group 18: (1) `b12-vitamiini,transkobalamiiniii:eens` (rows 463-464) lacks a national `LongName` and has a truncated Finnish phrase (transkobalamiini II:een sitoutunut, i.e. holotranscobalamin/active B12) with no system prefix, so assuming Serum or Plasma was necessary. (2) `s-b12-vitamiini(ko)` (row 472) has an unannotated `(ko)` suffix; reference ranges (~150-660 pmol/l) confirm it is total B12 rather than holotranscobalamin. (3) `nu-albkre` (rows 468-469) uses the `nU` (night/overnight urine) prefix, whereas LOINC typically maps ACR in mg/mmol to plain `Urine` rather than a timed collection, and `mg/mmol` sits awkwardly between `[Mass Ratio]` (mg/g), `[Molar ratio]`, and `[Ratio]` in LOINC display naming. (4) Row 477 (`u-albkre`) is labeled `evidence_level=name` despite carrying `reference_ranges` (`[0,3.05]`), which already identifies the unit scale (`mg/mmol`). (5) `u-buprect` (row 479) had no decoded `ct` suffix, so only the `LongName` (`varmistus`) revealed that it requires `by Confirmatory method`.

#### Group 19

This group highlights several recurring unit and reference-range quirks: (1) `b-hba1c` in `%` (row 480) has DCCT values `[5.3..8.5]` but reference ranges `[10.06, 19.64]` / `[6.82, 12.35]` that appear corrupted or mis-converted, whereas `b-hba1c` without a unit (row 482) retains IFCC reference ranges `[20, 42]`. (2) `s-tsh` includes unit typos (`mlu/l` in rows 499/514 and `u/l` in row 515) whose value distributions match `mIU/l`. (3) Some LOINC system/assay nuances are ambiguous without seeing candidate concepts: `us-tsh` (umbilical cord serum, rows 521-522) maps closely to `Cord blood` in LOINC though cord serum terms may exist; `li-fostau` (rows 488-489) does not specify phospho-tau 181 in the Finnish name; and `p-pc` in `%` (rows 495-496) uses `Protein C [Units/volume]` in LOINC (typically in `Platelet poor plasma` rather than generic `Serum or Plasma`).

#### Group 20

Several local codes in this group (`fl-gyn-hoi`, `p-lakthoi`, `pt-ekghoi`) carry a `-hoi` / `hoi` suffix (likely denoting ward/point-of-care/nursing context, *hoito*/*hoitoyksikkö*) that is unrecognized by the national `LongName` and `suffix_meaning` lookups; while `p-lakthoi` and `pt-ekghoi` remain clear from the analyte and deciles, `fl-gyn-hoi` lacks any analyte description, unit, or values, making it ambiguous whether it represents a vaginal wet mount/microscopy, culture, or general exam. Rows 533 (`p-korsol`) and 540 (`s-korsol`) are labeled `evidence_level = name` despite having explicit `reference_ranges` (~140-650) that unambiguously fix the quantity as `nmol/l` (`[Moles/volume]`); incorporating `reference_ranges` into `evidence_level` would better reflect the available evidence. Finally, trailing punctuation like the period in `hdl/kol.` (rows 528-529) splits what appears to be the same local test (`hdl/kol`), and high `value_missing_p` values in quantitative tests such as `l-myelos` (99.64%) and `sa-korsol` (82.65%) reinforce that missingness cannot be treated as qualitative evidence.

#### Group 21

This group contains local composite codes combining the differential panel name with a specific sub-component (e.g., `b-diffi,l-eos`, `b-kdiffi,mono`, `konediffi,lym`, `konediffi,neuttot`), plus the bare panel/order code `b-diffi-kd`. Two main ambiguities stand out: first, `b-diffi,l-eos` does not state a method in the code, though its integer deciles suggest manual microscopy whereas `kdiffi`/`konediffi` (`koneellinen`) explicitly indicate an automated count; second, `konediffi` rows omit the `b-` specimen prefix, leaving `prefix_meaning` empty even though blood is implied by the hematology differential context. Additionally, `b-diffi-kd` has `value_missing_p` = 100 and no `LongName`, making it slightly ambiguous between a panel header (`Auto Differential panel - Blood`) and a qualitative/comment-only result, and `b-kdiffi,mono` without a unit (row 548) could represent either the fraction (`%`) or an absolute count (`#/volume`). Including a lookup or flag for sub-analytes separated by commas and expanding common Finnish hematology abbreviations like `kone` (automated) and `-kd` (`konediffi`) would reduce guesswork.

#### Group 22

Several systematic issues and ambiguities appeared in group 22:

- **Spurious suffix decoding for sodium**: Whenever `TEST_NAME` ended in `-na` (`cb-na`, `du-na`, `fp-na`, `p-na`, `s-na`, `u-na`), the automated parser mislabeled `suffix_meaning` as `Native preparation` instead of recognizing `Na` (Natrium) as the analyte. Improving the suffix parser to avoid matching `-na` when `na` is the analyte stem (and similarly recognizing `-va` as `vasta-aineet`/antibodies in `s-tygl-va`) would prevent misleading hints.
- **Ambiguous high-volume code without metadata (`s-kipa`, row 588)**: With `n = 39,615`, `value_missing_p = 100%`, and no `LongName`, `analyte_meaning`, or reference range, `s-kipa` is the hardest row in this group. It likely stands for *kilpirauhaspaketti* (thyroid panel), which explains the high patient count and 100% missing numeric values, but co-occurring order/subtest metadata or local catalog descriptions would make this certain.
- **Unprefixed allergen (`koivu`, rows 576-577)**: `koivu` (birch) lacks both a specimen prefix and an antibody suffix, so identifying it as serum birch IgE (`Betula verrucosa IgE Ab [Units/volume] in Serum`) depended on the `u/ml` unit and the `<0.35` reference range.
- **Low-share unit without values (`s-ca` in `g/l`, row 584)**: `s-ca` with `g/l` (`n = 13`, `unit_share = 0%`, `name+unit`) is very likely a source-system unit typo for `mmol/l`, yet without `value_deciles` the `name+unit` rule forces `[Mass/volume]`.


### 3_FindConceptId

#### Group 1

All 7 rows in group 1 could be mapped to exact in-target LOINC concepts matching the analyte (SSA/Ro, SSA/Ro52, SSA/Ro60, SSB/La) and serum specimen (either via `s-` prefix or `,seerumista` in row 7). Rows 1 and 5 have `u/ml` units confirming `[Units/volume]` with high certainty. Rows 2, 3, 4, 6, and 7 lack units and have 100% missing numeric values (with `N`/`A` outcome flags on rows 2, 3, 4, and 6); because the earlier pass guessed `[Units/volume]` for every row, no `[Presence]` or qualitative candidates were retrieved in the candidate pool, leaving uncertainty over whether those unitless rows represent qualitative reporting in source systems.

#### Group 2

All 32 rows (row_id 8–39) in group 2 could be mapped to standard LOINC concepts, mostly with high or medium certainty. The allergen IgE rows (`s-ampise`, `s-hevohie`, `s-leppäe`, `s-mansike`, `s-munavae`, `s-paprike`, `s-ranao3e`), Borrelia/Chlamydia/Legionella serology (`li-borrabm`, `s-borrabm`, `li-chpnabg`, `s-chpnabg`, `s-legiabm`), parietal cell antibodies (`s-psolab`), cardiolipin IgM (`p-kardabm`, `s-kardabm`), and tissue transglutaminase IgA (`s-ttgaba`) aligned cleanly with LOINC concepts. Two notable gaps or ambiguities in the candidate list appeared: (1) for `p-c1qabg` (rows 11–12, Complement C1q IgG Ab in Plasma), the candidate pool contained only `Complement C1q Ab [Units/volume] in Serum` (`3042951`), lacking both IgG subclass specificity and a Plasma / Serum or Plasma specimen, so those rows were mapped with `low` certainty; (2) for `s-ihotab` (rows 22–23, skin epithelium basement membrane antibodies), LOINC offers `Basement membrane Ab [Titer] in Serum` (`3002044`) and `Basement membrane zone Ab [Titer] in Serum` (`3049645`) without the word 'Skin', whereas the SNOMED candidates mentioning 'Skin' lacked `[Titer]`. For `s-leppäe` (row 26), the earlier pass guessed generic 'Alder pollen IgE Ab', but the Phadia code `(t2)` in `LongName` accurately resolves to `Grey Alder IgE Ab [Units/volume] in Serum` (`3028136`). Finally, note that target_unit metadata for `42528717` (`rAna o 3 IgE Ab`) lists `10*6.[iU]/L` rather than `10*3.[iU]/L` like the other IgE tests, which appears to be a target-unit table quirk rather than a property mismatch.

#### Group 3

All 21 rows in group 3 could be mapped to in-target LOINC concepts, with no analyte identification failures. Rows with explicit units and values (50, 53, 55, 56) or clear numeric reference ranges (51, 54, 57) mapped cleanly, while `name`-only infectious serology and unprefixed codes (40-49, 52, 58-60) required relying on standard Finnish reporting conventions and OHDSI record counts to choose between `[Presence]`, `[Titer]`, and `[Units/volume]`. For `s-hivab` (row 45), numeric deciles of 0.067-0.091 indicated an S/CO index (`target_unit` `1`), favoring `HIV 1+2 Ab [Units/volume] in Serum` (`3020171`) over `HIV 1+O+2 Ab [Units/volume] in Serum or Plasma` (`3049147`). Note that for `s-infbab` (row 47), `unit_share` of 16% shows that most records carry an explicit unit in another group; preserving or surfacing non-numeric qualitative text values (e.g. pos/neg) would remove ambiguity on `value_missing_p = 100` serology rows.

#### Group 4

All 24 rows in group 4 (rows 61–84) are glucose measurements and could be mapped using the candidate list. Key observations:
- **Challenge/OGTT timepoints vs fasting**: Codes with `0` / `0m` (`0mgluk-r1`, `fp-gluk0`, `fp-glukgr0`, `gluk0`, `glukras-0`, `p-gluk-vt/0m`, `p-gluk0`) map cleanly to `--baseline` (`3007821`), while `60` (`p-gluk60`) maps to `--1 hour post dose glucose` (`3015024`) and `2`/`2h`/`120m`/`120` (`120mgluk`, `2hgluk`, `fp-gluk-2`, `p-gluk(2`, `p-gluk-2`, `p-gluk120`) map to `--2 hours post dose glucose` (`3016701`). For `fp-gluk-2` (row 65), the reference range upper limit of 7.8 mmol/l confirms a 2-hour OGTT measurement despite the `fp-` prefix.
- **Misleading decoded suffixes and guesses**: `fp-gluk-p` and `p-gluk-p` had `suffix_meaning` decoded as `Upright (standing)` because of the `-p` suffix, which is spurious for glucose; `fp-gluk-p` has a standard fasting reference range (`4–6.1` mmol/l) and maps to `Fasting glucose [Moles/volume] in Serum or Plasma` (`3018251`). Notice that the earlier pass guessed `--fasting` (not in LOINC as a double-dash qualifier here, as LOINC uses `Fasting glucose`).
- **Ambiguities**: `fp-gluk0` and `fp-glukgr0` carry both a fasting prefix (`fp-`) and a `0` timepoint, leaving a minor choice between `--baseline` (`3007821`) and `Fasting glucose` (`3018251`). `cb-glukr` (row 64) maps to `Glucose [Moles/volume] in Capillary blood` (`3040151`) rather than `by Glucometer` (`3001501`) because the `r` suffix does not explicitly state a glucometer method, though `3001501` is noted as an alternative.

#### Group 5

33 of 34 rows in group 5 were mapped, leaving only `y.pse3aba` (row 118) unmapped because the local code is unidentifiable without metadata/values and has no matching candidate. Key candidate-list gaps and mismatches observed: (1) for `b-hba1c,tk` and `b-vthba1c` in `mmol/mol` (rows 96, 98), there is no explicit `[Molar ratio]` concept and `40762352` (`by IFCC protocol`) lists `target_unit` as `%`, creating a unit harmonization discrepancy; (2) `b-hb-p`, `b-hb-pt`, and `b-hbpoc` (rows 92-95, 97) lack a point-of-care/rapid Hemoglobin candidate; (3) `beeta-2` and `s-beeta-2` (rows 100, 110) only have a `by Electrophoresis` candidate while `alfa-2-glo` and `alfa1-glob` (rows 86, 87) have unmethodized concepts with 0 record counts; (4) `p-prbnp-vt` and `p-tnt-poc` (rows 108, 109) only have `by Rapid immunoassay` concepts under the broader `Serum, Plasma or Blood` system with 0 record counts. For `ly-b-cd19` (rows 104, 105), the earlier guess `CD19 cells/100 cells in Blood` (`3016228`) would have been wrong; the `ly-` prefix and 5-22% reference range point to `1092118` (`CD19 cells/Lymphocytes in Blood`).

#### Group 6

All 42 rows (row_id 119-160) in group 6 were mapped to in-target LOINC concepts. Several notable patterns and gaps appeared: (1) For `afosmaksa2` (rows 120-121), the earlier guess missed the trailing `2` and proposed general liver ALP (`3035400`), whereas both the code and the low reference range `0-12 U/L` identify `Alkaline phosphatase.liver 2` (`3036185`). (2) `p-uraat` with `mmol/l` (row 132, 1% unit_share) and `s-uraat` with `mmol/l` (row 150, 0% unit_share) had values/reference ranges in `155-480`, showing `mmol/l` is a source-system unit typo for `umol/l`. (3) Several codes lacked exact qualifier matches in the candidate list: `Nuclear Ab [Presence] in Serum by Immunoblot` was absent for `s-anaabbl` (row 135, mapped to methodless `3004616`), and fasting variants were absent for `fe-folaatt` (row 127) and `fp-uraat` (row 128). (4) `s-enaabl` (row 137) had `bl` in the code with `value_missing_p = 67.5`, triggering the quantitative threshold (`3015171`), though immunoblot is normally qualitative (`40760543`) and should be verified against actual non-missing values. (5) `s-stpn1` and `s-stpn23f` (rows 145-148) omit `IgG` in the abbreviation, though their `mg/L` values straddle the 0.35 mg/L protective IgG threshold.

#### Group 7

All 13 rows in group 7 were mapped to in-target LOINC concepts: 10 ionized calcium adjusted to pH 7.4 rows (`3016431`), 1 plasma amylase row (`3016771`), and 2 plasma antithrombin III rows (`3018676`). Three gaps in the candidate list lowered certainty: (1) row 164 (`fs-ca++/7.40`) indicates a fasting serum sample, but no `--fasting` concept for pH 7.4-adjusted ionized calcium was present in the candidates (even though the earlier pass guessed `--fasting`); (2) rows 161-163 (`-caio7.4` and `ca++/7.40`) lack a specimen prefix, leaving ambiguity between `Serum or Plasma` (`3016431`) and `Blood` (`3048816`); and (3) rows 166-167 (`p-at3.`) report `%` activity without stating a method, whereas the only non-antigen functional Antithrombin candidate (`3018676`) specifies `by Chromogenic method` and target unit `10*3.[iU]/L` (no `[Relative activity]` or methodless `[Units/volume]` concept was retrieved).

#### Group 8

All 46 rows in group 8 could be mapped to a candidate concept, with high certainty on routine SI chemistry, hematology, and allergy tests (`b-hg`, `b-la`, `b-leuc`, `b-tvk`, `p-krea+gfr,pt-gfre-md`, `p-kreapika`, `p-traika`, `p-urea`, `pd-urea`, `s-aspvere`, `s-prlrec`, `s-urea`, `se-urea`, `u-hg`, `u-kreintp` with mmol/l, `u-urea`). Several vocabulary and data gaps required lower certainty or caveats: (1) No fasting Urea concept (`--fasting`) exists in the candidate list for `fp-urea` and `fs-urea` (rows 183-186), so they map to plain `Urea [Moles/volume] in Serum or Plasma` (`3020779`, which also has `record_count = 0` because US OHDSI databases predominantly report BUN rather than Urea). (2) `kalium,kokoveren` (row 188) has deciles 39.2-49.8 mmol/l (`N[310]`), representing lysed whole-blood total potassium rather than plasma-equivalent blood gas potassium, which LOINC `3005456` (`Potassium [Moles/volume] in Blood`) usually denotes in clinical data. (3) Candidate gaps forced fallback to generic specimens, SNOMED, or uncertain qualifiers on `mrsaperin` (row 192, no Perineum site in MRSA candidates), `reuma` (row 204, no plain quantitative `Rheumatoid factor [Units/volume] in Serum` in candidates, requiring SNOMED `37397812`), `ts-pad-ev` (row 211, no LOINC `Histopathology [Interpretation] in Tissue`), `p-larvvva` (row 197, ambiguous confirmatory dRVVT result without values), and `bm-tel-qr` (row 181, `Bm-` bone marrow prefix conflicts with `verestä` in `LongName`). Also, `du-urea` (row 182) had a puzzling reference range `AF[34.24,55.16]` without units or numeric values, leaving ambiguity between `mmol/(24.h)` and `g/(24.h)`.

#### Group 9

All 8 rows in group 9 could be mapped using the candidate table. Rows 221-225 (`e-mchp`, `f-calpro2`, `fs-jc-pept`, `p-cl:`, `p-crp.` with mg/l) had `name+unit+values` evidence and mapped cleanly with high certainty; note that for `e-mchp` (row 221), the candidate table returned both the methodless `MCH [Entitic mass]` (`3035941`) and `Automated count` (`3012030`), and the former was chosen because the code does not specify automation. Row 226 (`p-crp.` without unit or values) was mapped to standard CRP in `mg/L` at medium certainty supported by its `[,10]` reference ranges. Row 227 (`u-kemseul,prot`) had 89.56% missing numeric values and ordinal `1`/`2` deciles, confirming a qualitative dipstick `[Presence]` result (`3014051`) rather than a quantitative concentration. For row 220 (`cldinho`), the earlier guess assumed `in Stool` even though the local code lacked the `f-` specimen prefix, and omitted `DNA`; choosing `40764128` (`in Specimen`) avoids inventing an unstated specimen while listing stool DNA (`3966351`) and stool toxin genes (`3051552`) as alternatives.

#### Group 10

All 43 rows in group 10 were mapped, though several recurring vocabulary and data-representation gaps lowered certainty:

- **Arterial, capillary, and venous plasma (`ap-na`, `cp-na`, `vp-na`, rows 229-230, 238-239, 269-270)**: Finnish blood-gas/electrolyte codes specify plasma-equivalent measurements on specific vascular sites (`aP`, `cP`, `vP`), for which LOINC/candidate concepts only offer whole blood by site (`Arterial blood`, `Capillary blood`, `Venous blood`) or generic `Serum or Plasma`. Additionally, the prefix/suffix decoder misparsed `-na` (Natrium) as `Native preparation` in `suffix_meaning`.
- **Missing methodless LOINC concepts (`b-inr`, `b-inr-pt`, `u-ominp-h`, `pf-dnan-ab`)**: No methodless LOINC candidate was present for `INR in Blood` or `Specific gravity of Urine` (only SNOMED `4147583` had no method for urine SG, while the 0.001-step deciles on `u-ominp-h` pointed to `Refractometry` `3019150` over 0.005-step manual test strips). Similarly, `pf-dnan-ab` (row 254) had no methodless `in_target` LOINC candidate.
- **Rapid/POC qualifiers (`ca-ionpika`, `fiddpika`, `p-na-pika`, `p-pctpika`, `oma-na+epoc`)**: Point-of-care tests (`pika`, `epoc`) generally lacked matching rapid-method LOINC candidates, and `fiddpika` did not distinguish FEU (`3051714`) from DDU (`3048530`).
- **Unitless antibody and mononuclear rows (`pf-dnan-ab`, `s-dnan-ab` row 261, `s-rnpo2ab`, `scl-70-ab`, `sy-mononuk` row 265)**: Without units or values, distinguishing `[Units/volume]`, `[Titer]`, and `[Presence]` remains uncertain, and `scl-70-ab` lacked a `[Units/volume]` candidate altogether. In `sy-mononuk` row 265, low deciles (`0.18-0.75`) mixed with values up to `66` suggest heterogeneous unlabelled units (fractions vs percentages).

#### Group 11

All 12 nucleic acid amplification (`nh`/`nho`) rows in group 11 could be mapped, though two candidate-list gaps reduced specificity or target coverage: (1) for `f-baktnho` (row 276), `Bacteria DNA [Presence] in Stool by NAA with probe detection` was absent from the candidate pool, forcing fallback to the unspecified `in Specimen` concept (`1092116`); (2) for `-ebvnh` with `u/ml` (row 273), the matching `[Units/volume]` concept in `Specimen` (`648911`) has `in_target = FALSE` and `record_count = 0`, whereas the `in_target` concept (`3000453`) uses `[#/volume]`. For the unitless quantitative viral loads (`-ebvnh` row 274 and `p-cmvnh` row 280), missing units prevented distinguishing `[Units/volume]` from `[#/volume]`, though `reference_ranges` (`[,20.08]`) on row 280 confirmed a linear rather than logarithmic scale.

#### Group 12

All 34 rows in group 12 could be mapped to LOINC concepts in the target vocabulary (`in_target = TRUE`). Most rows are straightforward blood leukocyte differential counts, absolute blood cell counts, MCV, and urine leukocyte counts.

Key observations and issues in this group:
- **Incorrect suffix decoding**: For `b-lymf-m` (rows 284-285) and `l-lymf-m` (rows 300-301), `suffix_meaning` misdecoded `-m` as `Supine (lying down)`. In Finnish hematology differential codes, `-m` stands for *mikroskopointi* (manual microscopic count), which aligns with the earlier pass's guess and the `%` values.
- **Contradictory local name vs. data**: Row 299 (`l-lylymfosyytit,absoluuttiset/tvk`) includes `absoluuttiset` in the name, yet its `UNIT` (`%`), `value_deciles` (21–43), and `reference_ranges` (`AF[20,45]`) prove it is a percentage (`Lymphocytes/Leukocytes in Blood`), not an absolute count. Conversely, row 286 (`b-lymfosyytit` with `%`) has mixed scale values in `value_deciles` (`[0.276..0.433]` alongside `[11.1..40]`), indicating some sources reported proportions (0–1) under `%`.
- **Candidate gaps**: Row 296 (`fb-leukosyytit/ima`) has a fasting blood prefix (`fb-`), but no fasting Leukocytes concept exists in the candidate list, so it falls back to `Leukocytes [#/volume] in Blood` (`3010813`).
- **Uncertain empty-unit rows**: Row 314 (`u-erytdys`) has 100% missing values and no unit, leaving `[Presence]` (`40761545`) vs. `%` (`3038315`) uncertain; similarly row 316 (`u-leukosyytit,virtsatieinfektionseulonta` with no unit and 100% missing values) maps to `[Presence]` (`3045414`) per the screening + missing-values rule, though it could represent unrecorded quantitative screening counts.

#### Group 13

Mapped 14 of 15 rows in group 13: the tumor markers (`p-ca19-9`, `s-ca19-9`, `p-cea`, `s-cea`, `pf-cea`, and `-ca12-5`) and respiratory viral antigens (`-pin2ag`, `-pin3ag`) matched cleanly to in-target LOINC concepts, with lower certainty where specimen (`-ca12-5`) or unit/values (`p-cea` row 324, `pf-cea` row 326, `s-cea` row 331) were missing. Row 320 (`ly-hla`, `Ly-Kudosantigeeni`) could only be mapped with low certainty to `HLA Ag present [Identifier]` because no candidate specified `Lymphocytes` as the specimen. Row 327 (`s-aspeag`, `S -Aspergillus, antigeeni`) had to be left unmapped because semantic search for `Aspergillus sp Ag [Presence] in Serum` retrieved only `Aspergillus ... Ab` (antibody) concepts and no Aspergillus/galactomannan antigen concept—semantic retrieval should enforce Ag vs Ab matching so antigen queries do not return exclusively antibody concepts.

#### Group 14

All 17 rows in group 14 could be mapped to in-target LOINC concepts: 16 rows represent ionized calcium (plain or adjusted to pH 7.4 across serum/plasma, capillary blood, or unspecified specimens) and row 348 represents ionized magnesium in serum. The main candidate list gap was the absence of any `--fasting` concept for `Calcium.ionized [Moles/volume] in Serum or Plasma`, forcing rows 337, 338 (`fp-`), and 339 (`fs-`) to fall back to the non-fasting concept (`3021347`). Additionally, rows without specimen prefixes (332, 340) or with the `pt-` patient prefix (342) had to be defaulted to `Serum or Plasma` with `Blood` noted as a plausible alternative.

#### Group 15

###### Group 15 Summary  Out of 50 rows (349–398), 47 rows were mapped and 3 rows (367–369, `p-antifxa`) were left unmapped.  ### Candidate List Gaps - **`p-antifxa` (367–369):** The Finnish code `P-AntiFXa` measures general heparin anti-Xa activity without specifying unfractionated heparin (UFH) versus low-molecular-weight heparin (LMWH). The candidate pool contained only `Heparin unfractionated`, `LMW Heparin`, `Heparinoid`, and `Hirudin`, omitting generic `Heparin [Units/volume] in Platelet poor plasma` (and `Coagulation factor Xa inhibitor`), so these three rows were left unmapped. - **Missing `--fasting` LOINC variants:** `fp-pth` (353–355), `fp-rf`/`fs-rf` (356–358, 360–362), and `paastoseeruminkalsium-ioni.aktuaali` (379) explicitly indicate fasting, but only `Triglyceride` had a `--fasting` candidate (`3048773`), forcing fallback to non-fasting LOINC concepts with lowered certainty. - **`s-ch100al` (387–388):** The only LOINC percentage candidate was `Complement alternate pathway AH50 actual/normal in Serum by Immunoassay` (`44817194`), which specifies `AH50` and `by Immunoassay`, whereas the Finnish code specifies `CH100` and hemolytic activity (`kokonaishemolyyttinen`); SNOMED `37174451` (`Alternative (AP100) complement pathway haemolytic activity percent in serum`) fits the name better, though `44817194` matches the immunoassay cutoff (`>39%`) used in Finnish labs. - **`pölyerittely,ige:vat(s-)` (384):** Mapped to `House dust IgE Ab` (`3021147`) with low certainty because Finnish `pölyerittely` often represents a dust allergen mix or breakdown rather than a single Greer house dust IgE test.  ### Earlier Guess Issues & Data Observations - On `sy-polymorfologisetleukosyytit,nivelnesteestä` (396), the guess (`Polymorphonuclear cells/Leukocytes in Synovial fluid`) was not an exact LOINC name; `Granulocytes/Leukocytes in Synovial fluid` (`3006571`) pairs well with `Mononuclear cells/Leukocytes in Synovial fluid` (`3012215`), with `Neutrophils/Leukocytes` (`3013166`) as an alternative. - On `p-bnp` row 371 (`UNIT` = `ng/ml`), the reference range (`[,100]`) matches `ng/l` rather than `ng/ml`, indicating a likely source-system unit entry error; both map to `[Mass/volume]` (`3011960`).

#### Group 16

In group 16, 44 of 46 rows were mapped, covering hemoglobin variants (arterial, venous, whole blood, IEF), CRP, creatinine, conjugated bilirubin, CK-MB mass, free/total PSA ratio, free protein S antigen, PAPP-A, PINP, thymidine kinase, renin (supine), D-dimer (plasma and rapid whole blood), anti-RNP, HLA celiac typing, INR, and spirometry. **Key candidate gaps and search issues:** 1) **Missing target concept for `p-aptt` (rows 414, 415):** The candidate pool lacked the standard LOINC concept `aPTT in Platelet poor plasma by Coagulation assay` (returning only Blood, Control, Pooled, Delta, ratio, and `--baseline` variants), because the earlier guess (`aPTT [Time] in Plasma`) omitted `Platelet poor` and `by Coagulation assay` and added `[Time]`, lowering semantic search recall (~0.72). Rows 414 and 415 were left unmapped rather than assigning an incorrect specimen or timing. 2) **Missing method/specimen qualifiers:** `b-hb-ief` (row 400) lacked an `Isoelectric focusing` concept and was mapped to plain `Hemoglobin pattern [Interpretation] in Blood`; `b-hlakeli` (row 403) lacked a `Blood by Molecular genetics method` qualifier on `HLA-DQ2 and HLA-DQ8 [Interpretation]`; and `fs-c-reaktiivinenproteiini` (row 410) has no `--fasting` CRP concept in LOINC. 3) **Positive notes:** For `fibriinind-dimeerit,pikatesti(3939b-fidd-o)` (row 405), the numeric unit (`mg/l`) and reference range (`0-0.5`) with 0% missing values properly overrode the `-o` qualitative suffix in the embedded code.

#### Group 17

All 16 rows in group 17 mapped cleanly to `in_target` LOINC concepts (`3013115`, `3006504`, `3014765`, `3026725`, `42870325`, `3026782`). The candidate list contained appropriate unmethoded LOINC concepts alongside automated/manual count and immunoassay variants, allowing method-free matching for `b-eosin`, `l-eosin`, `eosin`, and `s-estdio`. Notable data quirks in this group include `u-osmoie` (rows 457-458) as a local spelling variant/typo of `u-osmole`, and `s-hepsid` row 454 carrying `mmol/l` (1% unit share, no deciles) which is almost certainly a typo for `nmol/l`.

#### Group 18

All 19 rows in group 18 mapped cleanly to `in_target = TRUE` LOINC concepts covering five distinct analytes: Vitamin B12 (`3009035`), holotranscobalamin II (`43054903`), CSF amyloid beta 42 (`3042810`), urine albumin/creatinine ratio (`3020682`), and buprenorphine in serum/urine (`3004982`, `3007463`, `3014603`). Notably, row 477 (`u-albkre` with empty unit) was classified as `evidence_level = name`, yet its `reference_ranges` (`0–3.14`) still provided strong confirmation of `mg/mmol` (`g/mol`). For row 463/464, the truncated Finnish string `b12-vitamiini,transkobalamiiniii:eens` (`transkobalamiini II:een sitoutunut`) was accurately resolved to `Holo-transcobalamin II [Moles/volume] in Serum` (`43054903`) rather than total transcobalamin II (`3027515`). Rows missing units or numeric values (`462`, `464`, `471`, `475`, `479`) were assigned `low` or `medium` certainty with explicit alternatives where quantitative vs. qualitative or molar vs. mass reporting could differ.

#### Group 19

All 44 rows (480-523) in group 19 could be mapped to `in_target = TRUE` LOINC concepts, though several required careful handling of candidate gaps and unit/method clues: **Candidate list gaps / method specificity**: `cb-hba1c` (485) had no `in Capillary blood` candidate so it fell back to `Blood by IFCC protocol` (`40762352`); `li-fostau` (488, 489) only had `Phosphorylated tau 181 ... by Immunoassay` (`43055225`) without a generic or non-immunoassay p-tau concept, though the ~60 ng/l cutoff confirms p-tau181; and `p-pc` (495, 496) in `%` had no methodless `[Units/volume]` LOINC candidate, forcing a choice between `by Coagulation assay` (`3020665`) and `by Chromogenic method` (`3001149`). **Evidence overrides**: For `p-troponiinit` (497), the plain name did not state high sensitivity, but the `ng/l` values down to 8 and 99th percentile reference limit ~14.3 ng/l established `by High sensitivity method` (`40769783`). For `b-hba1c` without unit (482), the reference range `[20,41.9]` identified IFCC `mmol/mol` (`40762352`). For `s-tsh` with `UNIT = u/l` (515), the values `[0.46..3.74]` showed `u/l` is a missing-milli typo for `mU/L`. Note also that `42870560` (`Thyrotropin [Units/volume] in Cord blood`) lists `target_unit = 10*-6.[iU]/L` in the candidate table, so unit harmonisation for `us-tsh` (`mu/l`) should be checked.

#### Group 20

Mapped 20 of 21 rows in group 20 across cortisol (`p-korsol`, `s-korsol`, `fs-korsol`, `sa-korsol`), HDL/total cholesterol ratio (`hdl/kol`, `hdl/kol.`), blood myelocytes (`l-myelos`), plasma lactate (`p-lakthoi`), plasma mycophenolate (`p-mypa`), serum methanol (`s-meoh`), and EKG (`pt-ekghoi`). Left row 524 (`fl-gyn-hoi`) unmapped because `-hoi` is an undefined local suffix and the code states only vaginal discharge (`fl-`) and gynecological (`gyn`), without naming a specific analyte or microscopy method (and no unmethodized vaginal fluid microscopy concept exists in the candidate list). Two candidate/guess issues stood out: for `fs-korsol` (row 525), no fasting `Cortisol [Moles/volume] in Serum or Plasma` concept exists in the candidate pool (the only fasting candidate `3024231` is `Mass/volume`, incompatible with `nmol/l`), so it fell back to the plain `3036481`; for `pt-ekghoi` (row 538), the earlier pass guessed `12 lead EKG panel` (`3044889`), which adds an unstated `12 lead` qualifier, so the plainer `EKG study` (`3013512`) was chosen instead with `3044889` noted as an alternative. In general, codes ending in the local `-hoi` suffix (`fl-gyn-hoi`, `p-lakthoi`, `pt-ekghoi`) lack `LongName` entries in the national table, lowering certainty or preventing mapping when the analyte itself is absent.

#### Group 21

All 6 rows in group 21 could be mapped, covering WBC differential components and one differential panel. Rows 545 and 547 had full `name+unit+values` evidence with explicit `b-` Blood prefixes and clear method distinction (`b-diffi` without method -> `3006504`, `b-kdiffi` automated -> `3011948`). Rows 549 and 550 (`konediffi,lym` and `konediffi,neuttot`) lacked a specimen prefix in `TEST_NAME`, though `konediffi` and the value deciles (`16..42` % and `2.1..7.1` e9/l) fit peripheral blood; `in Specimen` was available only for lymphocytes (`3033622`), not for neutrophils [#/volume]. Row 548 (`b-kdiffi,mono` with missing unit and values) was mapped to `%` (`3011948`) at medium certainty, and no `Monocytes [#/volume] in Blood` candidate was present in the pool. For row 546 (`b-diffi-kd`), the candidate list lacked a LOINC standalone WBC differential panel (such as `WBC Differential panel - Blood`), leaving only the SNOMED concept `37174416` (`Differential count of white blood cells by automated method`), LOINC `3050452` (`Leukogram panel - Blood`), or broader CBC+differential LOINC panels (`40760140`).

#### Group 22

All 50 rows (551–600) in group 22 could be mapped using `in_target` LOINC concepts. Most rows are straightforward electrolyte (`K`, `Na`, `Ca`), therapeutic drug (`everolimus`, `tacrolimus`, `lithium`), platelet, or urine volume tests with clear prefixes and matching units or reference ranges. Key nuances: (1) Fasting prefixes (`fp-ca`, `fp-k`, `fp-kolhdl`, `fp-na`, `fs-ca`) had no `--fasting` candidates in the candidate pool, so they were mapped to the plain `Serum or Plasma` concepts per rule 3. (2) `s-kipa` (row 588, Finnish *kilpirauhaspaketti*) was mapped with low certainty to `Free T4 and TSH panel - Serum or Plasma` (`3001019`) because no generic `Thyroid panel - Serum or Plasma` was in the candidate list and the row lacked a `LongName`. (3) `koivu` (rows 576–577) lacks a specimen prefix or IgE qualifier in the code itself, though its `u/ml` units and `<0.35` cutoffs confirm birch-specific IgE (`Silver Birch IgE Ab`). (4) `s-ca` with `g/l` (row 584, 0% unit share, `n=13`) was mapped to `Calcium [Mass/volume]` per its unit with `medium` certainty, noting it could be a source-system unit typo for `mmol/l`. (5) `suffix_meaning` again mis-decoded `-na` as `Native preparation` on sodium codes (`cb-na`, `du-na`, `fp-na`, `p-na`, `s-na`, `u-na`), which was safely ignored.


## group-size-30-repeat

### 2_GuessLoincName

#### Group 1

In this group, rows 2, 3, 4, 6, and 7 lack both units and numeric values (`value_missing_p` = 100%) and show only `N`/`A` abnormality flags (or none in row 7), making it ambiguous whether the underlying local tests are reported quantitatively (e.g., in U/ml) or qualitatively as positive/negative; omitting the property brackets for those rows avoids committing to the wrong scale before candidate selection. Additionally, row 7 spells out the specimen in Finnish (`seerumista`) rather than using the `s-` prefix, so `prefix_meaning` is empty and must be inferred from the full name, and the national `LongName` and `analyte_meaning` fields are missing across all rows.

#### Group 2

In this group of serology and allergen-specific IgE tests, many rows lack `MEASUREMENT_UNIT` and have `value_missing_p > 95`, yet their `reference_ranges` (`[0,0.35]` for IgE, `[0,7]` for `s-ttgaba`, `[0,10]` for `s-ihotab`, `[,3]` for `li-borrabm`) still confirm quantitative or titer reporting. Ambiguities remain for unitless rows of analytes that exist in both titer and concentration forms in LOINC, such as `li-chpnabg` (row 10) and `s-ihotab` (row 23), as well as `li-borrabm` (row 9) where `[,3]` could represent an index ratio rather than `[Units/volume]`. Allergen codes in `LongName` (such as `c5`, `t2`, `f443`) are helpful for disambiguating LOINC allergen names (`Ampicilloyl`, `Grey alder`, `rAna o 3`), and a minor mismatch exists between Finnish `P-` vs `S-` prefixes (`p-c1qabg`, `p-kardabm`) and LOINC's preference for `in Serum` or `in Serum or Plasma`.

#### Group 3

This group consists entirely of infectious disease and autoimmune serology/CSF antibody tests, which highlights a few recurring ambiguities: (1) Many rows lack both units and numeric values (`evidence_level` = `name`) because qualitative or text-based serology results (positive/negative/borderline) are stripped out, leaving uncertainty between `[Presence]`, `[Titer]`, and `[Units/volume]` (e.g., `s-toxoabg` in row 51 has 98.71% missing numeric values, likely because negative results were reported as text while positive titers/IU/ml values above 3.1 were numeric). (2) `s-hivab` (row 45) has no unit but numeric deciles between 0.067 and 0.091, strongly suggesting an S/CO index or absorbance ratio (`[Ratio]`) rather than a standard concentration or qualitative result. (3) Unspecified antibody tests such as `s-chlaab`, `s-dengab`, `s-hsvab`, and `s-toxoab` could represent total antibodies, IgG/IgM panels, or screening assays depending on the laboratory, and locally formatted names without specimen prefixes (`sentromeeri(cnpb),vasta-aineet`, `treponemapallidum,vasta-aineet`, `tyreoglobuliini,vasta-aineet`) lack `prefix_meaning` and `LongName` despite clearly referring to serum autoantibodies/serology. Including sample text values (e.g. most frequent non-numeric results like `neg`/`pos` or `<1.6`) would substantially clarify whether `name`-only antibody rows are reported qualitatively or quantitatively.

#### Group 4

This group consists entirely of glucose measurements, largely oral glucose tolerance test (OGTT) time points (`0m`, `60`, `120`, `2h`, `-2`) and fasting/point-of-care variants. A key gotcha in this group is the false `suffix_meaning` decoding on `fp-gluk-p` (rows 67-68) and `p-gluk-p` (row 77): `-P` was decoded as `Upright (standing)` (which applies to renin/aldosterone), whereas for glucose `-p` denotes point-of-care (`pikatesti`) or fasting (`paasto`), confirmed by the standard fasting reference range `[4, 6.1]`. Another ambiguity is the `fp-` (fasting plasma) prefix on `fp-gluk-2` (rows 65-66), where the reference range upper limit of `7.8` (and `8.6` on `p-gluk-2`, row 76) confirms these are 2-hour post-load OGTT glucose measurements that merely inherited the fasting prefix from the panel order. Local abbreviations like `,tk` in `p-gluk,tk` (row 75), `vt` in `p-gluk-vt/0m` (row 78, likely `vieritesti`/POCT), and `cb-glukr` (row 64, unclear if `r` is rapid or `rasitus`/tolerance) would benefit from a small dictionary of local Finnish lab suffix conventions (such as `-p` = pikatesti, `-vt` = vieritesti, `-tk` = terveyskeskus) to avoid over-interpreting administrative tags as physiological states.

#### Group 5

Several specific pitfalls appeared in group 5: (1) False suffix decoding on `b-hb-p` (rows 92-93), where `-p` was decoded as `Upright (standing)` rather than point-of-care (`pikatesti`), similar to `b-hb-pt` and `b-hbpoc`; (2) `p-b12-bc` (rows 106-107) has values of 48-119 pmol/l, which numerically resemble active B12 (holotranscobalamin) more than unsaturated B12 binding capacity, creating tension between the code/suffix (`Binding capacity`) and the observed distribution; (3) `li-borabmv` and `s-borabmv` (rows 102, 103, 111) use the non-standard suffix `mv` alongside `au/ml` units, making it slightly ambiguous whether `mv` denotes IgM only or an IgM/VlsE assay; (4) `beeta-2` (row 100) and `s-beeta-2` (row 110) could easily be confused with beta-2 microglobulin by name alone, but their `g/l` units and values of 2-5.5 g/l disambiguate them as the beta-2 globulin electrophoresis fraction; (5) `y.pse3aba` (row 118) has no unit, values, or national metadata and an uninterpretable `TEST_NAME`, so it was left empty. Notice also that `vb-he-tase,vb-ph` (row 117) concatenates a panel-like header (`vb-he-tase`) with the reported analyte (`vb-ph`), which only the pH values (7.34-7.48) resolved.

#### Group 6

Several systematic issues and ambiguities appeared in this group: (1) Unit entry errors are visible in `p-uraat` (row 132) and `s-uraat` (row 150), where `mmol/l` is reported alongside `umol/l`-magnitude deciles and reference ranges (155-480), though both still resolve to `[Moles/volume]`. (2) `s-enaabl` (row 137) has `evidence_level = name` and no `value_deciles`, yet `value_missing_p = 67.5%` indicates ~13 numeric results exist; per the 80% threshold rule this pushes toward a quantitative property (`[Units/volume]`) despite immunoblot codes typically being qualitative `[Presence]`. (3) Compact local mnemonics without `LongName` such as `s-statabg` (*Stachybotrys atra* IgG vs. *Staphylococcus* alpha-toxin IgG) and `s-stchabe` (*Stachybotrys chartarum* IgE), as well as `xxbaso` (missing specimen prefix), rely heavily on abbreviation conventions; adding a lookup of Finnish microbial/allergen 4-letter organism codes would reduce guesswork. (4) `s-anaabbl`, `s-enaabl`, and `s-enaabse` sit on the boundary between single screening results and multi-antigen panels when no `LongName` or `n`-per-order metadata is provided.

#### Group 7

Most rows in this group are local variants of pH 7.4-adjusted ionized calcium (`-caio7.4`, `ca++/7.40`, `fs-ca++/7.40`, `p-ca(7.4)`, `p-caion7.4`, `s-caion7.4`), where `LongName` and `analyte_meaning` were empty across all rows, making the reference ranges (1.15-1.30 mmol/l) essential to distinguish `p-ca(7.4)` from total calcium. Two non-calcium codes (`p-amyl.` and `p-at3.`) were pulled into the group due to trailing punctuation (`p-` + `.`), and `p-at3.` in `%` highlights an ambiguity in LOINC between `[Units/volume]` (arbitrary activity concentration) and relative activity terms as well as `Plasma` vs `Platelet poor plasma`. Finally, row 171 is labeled `evidence_level = name` despite `value_missing_p = 10.2` (having numeric values that were not summarized into deciles), and `ca++/7.40` / `-caio7.4` lack explicit specimen prefixes so `Serum or Plasma` had to be inferred from standard Finnish practice and the reference intervals.

#### Group 8

Several local codes in this group were opaque or ambiguous without a LongName: `p-larvvva` (row 197) could be a Lupus anticoagulant dRVVT confirmation (`P-LA-RVV-va`) or a typo for Parvovirus antibodies (`P-ParvVva`), `s-aspvere` (row 205, `u/ml` with deciles 0 to 0.03) looks like an Aspergillus antibody assay but the `vere` suffix is unclear, and `u-kreintp` (rows 214-215) has creatinine-range values in mmol/l (`2.4-13.5`) despite the unexplained `intp` suffix. Two notable data nuances stood out: `kalium,kokoveren` (row 188) shows deciles `39.2-49.8 mmol/l`, reflecting total intracellular+extracellular whole-blood potassium (hemolyzed mineral analysis) rather than standard extracellular blood-gas potassium (`3.5-5.0 mmol/l`), and `p-krea+gfr,pt-gfre-md` (rows 194-195) looks like a concatenated order+component code that in Kanta actually holds only the MDRD eGFR result (`ml/min/173m2`, ref `>60`). Also `bm-tel-qr` (row 181) has a `Bm-` bone marrow prefix while its `LongName` states `verestä` (from blood), creating a specimen conflict. Including local source-system descriptions or Finnish text comments alongside `LongName` would resolve `p-larvvva`, `s-aspvere`, `u-kreintp`, and `ts-pad-ev`.

#### Group 9

This group highlighted several common data quirks in the Finnish extracts: trailing punctuation artifacts (`p-cl:`, `p-crp.`), local suffix or prefix characters attached to standard mnemonics (`e-mchp`, `f-calpro2`, `fs-jc-pept`), and missing specimen prefixes when a code is entered without its leading `<prefix>-` (`cldinho` for `F-CldiNhO`). For `cldinho`, recognizing the Finnish microbiological suffix pattern (`Cldi` + `Nh` + `O`) was critical since there were no units, values, or decoded prefix/suffix hints. For `u-kemseul,prot`, the high missing-value percentage (89.56%) combined with ordinal 1-2 values and the `kemseul` (chemical screen) component cleanly resolved it to a dipstick `[Presence]` test rather than a quantitative urine protein. Improving the prefix/suffix parser to strip trailing punctuation like `:` and `.` and recognize embedded `-NhO` suffixes without a specimen prefix would make future rows easier to interpret.

#### Group 10

Several systematic issues appeared in this group. First, the suffix parser misread `-na` (Natrium/sodium) in `ap-na`, `cp-na`, and `vp-na` as `Native preparation` (the Finnish `-Na` suffix for `natiivivalmiste`), and failed to recognize the `aP-`, `cP-`, and `vP-` prefixes (arterial, capillary, and venous plasma). In LOINC, blood-gas plasma-equivalent sodium measurements are typically mapped to `Arterial blood`, `Capillary blood`, or `Venous blood` rather than separate plasma systems, which creates a mild specimen ambiguity during candidate selection. Second, `sy-mononuk` without a unit (row 265) shows a bimodal decile distribution (`0.18, 0.38, 0.75` vs `4..66`), indicating a mixture of decimal fractions (0-1) and percentages (0-100) stored under the same missing-unit row. Third, `s-rnpo2ab` (row 262) is ambiguous without values or LongName (most likely U1-RNP antibody, though RNA polymerase II antibody is an alternative reading), and `fiddpika` / `ca-ionpika` lack specimen prefixes, leaving uncertainty between `Blood` and `Plasma` for POC assays.

#### Group 11

This group consists entirely of nucleic acid amplification tests (`nh`/`nho`). Several systematic patterns and ambiguities stand out: (1) For quantitative viral load rows without a unit (`-ebvnh` row 274 and `p-cmvnh` row 280, where `value_missing_p` is 99.9–100% likely because `<20` or text results were stripped from numeric storage), `LongName` (`kvant`) and `reference_ranges` (`[,20.08]`) confirm the test is still quantitative, but without a unit it is ambiguous in LOINC between `[Units/volume]` (IU/mL) and `[#/volume]` (copies/mL). (2) Three codes (`campnho`, `infbnho`, `pin3nho`) omit the leading hyphen that national codes use for unspecified specimen (`-CampNhO`, `-InfBNhO`, `-Pin3NhO`), and `prefix_meaning` / `suffix_meaning` failed to decode `-nh` and `-nho` across the entire group even though `suffix_meaning` is meant to catch `-Nh` and `-O`. (3) `f-baktnho` (`-Bakteeri, nukleiinihappo (kval)`) in Finnish practice often represents an enteric bacterial PCR panel rather than a generic single bacterial DNA target, which is ambiguous from the code text alone.

#### Group 12

Several systematic issues appeared in this hematology/urinalysis group: (1) The `-M` suffix in `b-lymf-m` (rows 284-285) and `l-lymf-m` (rows 300-301) was decoded by the preprocessing step as `Supine (lying down)`, which is wrong for leukocyte differentials where `-M` stands for `mikroskopointi` (manual microscopic count); making suffix decoding specimen/analyte-aware would prevent this. (2) In `fb-leukosyytit/ima` (row 296), `prefix_meaning` parsed `/ima` as `Foreign body / implant` even though it is a local suffix on a fasting blood leukocyte count. (3) Row 286 (`b-lymfosyytit` in `%`) contains mixed fractions (`0.276-0.433`) and percentages (`11.1-40`) under the `%` unit, and row 299 (`l-lylymfosyytit,absoluuttiset/tvk`) says `absoluuttiset` in the name despite being `%` (`21-43`, ref `20-45`). (4) `u-erytdys` (row 314) has no unit or numeric values, leaving ambiguity between qualitative `[Presence]` and percentage of dysmorphic RBCs.

#### Group 13

Group 13 mainly consists of well-defined tumor markers (CA 19-9, CEA, CA 12-5) and viral/fungal antigens. Key ambiguities in this group: (1) Three codes (`-ca12-5`, `-pin2ag`, `-pin3ag`) carry a leading hyphen with no specimen prefix; for `-ca12-5` in `u/ml` the standard serum/plasma system was assumed, whereas for respiratory viral antigens `-pin2ag` and `-pin3ag` the generic `Specimen` had to be used since nasopharyngeal vs. other respiratory sites cannot be distinguished from the code. (2) `ly-hla` (`Ly-Kudosantigeeni`) has no unit, values, or specificity for HLA locus/class (e.g., HLA-A, B, DR) or whether it represents a single locus or a typing panel, making it ambiguous between a generic `HLA [Type]` term and a panel concept. (3) `s-aspeag` (`S -Aspergillus, antigeeni`) lacks numeric values and units here, leaving ambiguity between a qualitative `[Presence]` result and the quantitative optical density index (`[Units/volume]` or ratio) often used for Aspergillus galactomannan; additionally, LOINC commonly uses `Aspergillus galactomannan Ag` for serum assays rather than generic `Aspergillus sp Ag`. (4) Several high-volume tumor marker rows (`p-cea` row 324, `s-cea` row 331, `pf-cea` row 326) lack units and deciles despite having reference ranges (`AF[0,4.73]` etc.) that clearly reflect `ug/l`; preserving or parsing reference-range evidence alongside missing units helps confirm the property.

#### Group 14

In this group, almost all rows are ionized calcium variants (plus one ionized magnesium row, 348), with several recurring issues: (1) Missing or non-standard specimen prefixes (`-kalsium,ionisoitunut,korjattuph7,40` in row 332 and `kalsium,ionisoitunut,ph7.4-korjattu` in row 340 have no specimen prefix, while `pt-kalsium,ionisoitunut` in row 342 uses the `Pt` Patient prefix, which does not match a LOINC specimen for ionized calcium and likely represents a serum/plasma or whole-blood point-of-care measurement). (2) `LongName` and `analyte_meaning` were empty for every ionized calcium row (332-347), even though `s-kalsium,ionisoitunut` and `p-kalsium,ionisoitunut` correspond to well-known Finnish tests (Kuntaliitto `S-Ca-Ion` / `P-Ca-Ion`), likely because local systems spelled out the long Finnish text in `TEST_NAME` instead of the short mnemonic. (3) Ambiguity between plain and pH-7.4-adjusted ionized calcium: Finnish labs sometimes report pH-7.4-adjusted calcium under plain `S-Ca-Ion` (note row 341 `p-kalsium,ionisoitunut` has deciles 1.04-1.23 and reference 1.16-1.31 while row 346 `ph7.4-korjattu` has reference 1.20-1.33, whereas row 345 explicitly states `aktuaalisessaph:ssa`, i.e., actual pH / unadjusted). (4) Fasting prefixes (`fp-`, `fs-`) in rows 337-339 map to `--fasting`, though LOINC may only have the non-fasting `Calcium.ionized` concept in some systems.

#### Group 15

This group highlights several recurring ambiguities in local Finnish lab codes. First, `fp-glukoosi(gluk.ras2h)` (row 352) carries an `fp-` (fasting plasma) prefix from the overarching OGTT order even though it explicitly measures the 2-hour post-glucose load sample; trusting the parenthetical challenge time over the `fp-` prefix is essential. Second, several codes use misleading unit labels or lack units while carrying numeric reference ranges: `p-bnp` with `ng/ml` (row 371) has an upper reference limit of 100 (matching `ng/l`, not `ng/ml`), and unitless `fp-pth` (row 355) and `p-pthrp` (row 375) can still be disambiguated between mass and molar concentration via their reference ranges. Third, `pölyerittely,ige:vat(s-)` (row 384) looks superficially like a panel name ("erittely") but its single numeric value distribution (`0.03–4.3`, ref `<0.35` U/ml) reveals it is a single quantitative allergen-mix IgE assay. Finally, rows 349 (`-cv19ag5`) and 350 (`-tbvr`) lack specimen prefixes (`-`), so LOINC matching would benefit from knowing the most common local respiratory/sputum specimen conventions.

#### Group 16

This group highlights several recurring ambiguities in local Finnish codes. First, `fibriinind-dimeerit,pikatesti(3939b-fidd-o)` (row 405) carries the `-o` qualitative suffix in its embedded national code yet has `value_missing_p` of 0, unit `mg/l`, and numeric reference ranges `[0,0.5]`, requiring a quantitative D-dimer name rather than `[Presence]`. Second, several long descriptive local names (`c-reaktiivinenproteiini,vieritutkimus`, `plasmaproteiinia,raskauteenliittyvä`, `tromboplastiiniaika,inr-tulostus`) lack specimen prefixes, while point-of-care (`-vt` / `vieritutkimus` / `pikatesti`) markers vary between arterial, venous, and unspecified blood or plasma and may or may not map to distinct LOINC point-of-care or oximetry methods. Third, rows with `evidence_level` = `name` still often carry `reference_ranges` (such as `AF[,5]` on row 437 or `[0.1,0.5]` on row 407) that clarify whether a test is quantitative, though `evidence_level` only reflects unit and decile availability. Finally, complex non-standard or multi-analyte orders like `b-hb-ief`, `b-hlakeli`, and `pt-fvspio` remain hard to align to exact LOINC property/scale conventions (`[Interpretation]`, `[Presence]`, or `panel`) without seeing candidate terms.

#### Group 17

Group 17 highlights several Finnish-to-LOINC mapping gotchas: (1) `l-eosin` carries `prefix_meaning = Leukocyte`, which in Finnish nomenclature denotes a fraction of leukocytes (`Eosinophils/100 leukocytes in Blood`) rather than a specimen of isolated leukocytes; similarly bare `eosin` (rows 447-448) maps to the percentage rather than absolute count (`b-eosin`). (2) `u-osmoie` (rows 457-458) is an obvious spelling/OCR variant of `u-osmole`, and osmolality is a template exception in LOINC (`Osmolality of Urine` rather than `[Property] in System`). (3) `s-hepsid` row 454 has `mmol/l` (1% share), clearly a unit-entry typo for `nmol/l`, though both resolve to `[Moles/volume]`. (4) Rows labeled `evidence_level = name` (446, 448, 451, 456, 460) still contain `reference_ranges`, which are crucial for confirming the scale/unit; row 448 also shows `value_missing_p = 9.7` despite having no `value_deciles`, suggesting numeric values exist in the source but were excluded from decile calculation.

#### Group 18

Key ambiguities in this group: (1) `b12-vitamiini,transkobalamiiniii:eens` (rows 463-464) is truncated Finnish (`transkobalamiini II:een sitoutunut`), meaning holotranscobalamin (active B12), while `s-b12-vitamiini(ko)` (row 472) carries a local `(ko)` suffix (`kokonais`, total) that maps to plain Cobalamin rather than holotranscobalamin as confirmed by its reference range (~150-667 pmol/l). (2) `nu-albkre` (rows 468-469) specifies overnight/morning urine (`nU-`), which could map either to a generic `Urine` ACR term or a `First morning Urine` / `Overnight Urine` term depending on LOINC coverage, and `mg/mmol` sits awkwardly between LOINC's `[Mass Ratio]` (mg/g) and `[Ratio]`/`[Molar ratio]` property labels. (3) `u-buprect` (row 479) has `LongName` `U -Buprenorfiini, varmistus` with 100% missing numeric values and only `N`/`A` flags, leaving it ambiguous whether the confirmatory assay is reported qualitatively (`[Presence]`) or quantitatively (`[Mass/volume]`). (4) Noticeable data pattern: row 477 (`u-albkre`, n=224,218) has `evidence_level` = `name` and 100% missing values despite having clear reference ranges `[0, 3.05]` that establish `mg/mmol`; incorporating reference ranges into `evidence_level` or unit inference would improve handling of unitless rows.

#### Group 19

Several data quality issues stand out in group 19: `p-tsh` and `s-tsh` (rows 499, 514, 515) contain unit typos such as `mlu/l` (for `mIU/l`) and `u/l` despite deciles matching `mU/l`. In `b-hba1c` (row 480), `%` values `[5.3..8.5]` conflict with the recorded reference ranges (`AF[10.06,19.64]`), while row 482 has no unit (`evidence_level` `name`) yet carries `mmol/mol`-scale reference ranges (`[20,42]`). `p-troponiinit` (row 497) has no `LongName` and does not state high-sensitivity in the code, so high-sensitivity had to be inferred from `ng/l` deciles down to 8 and the ~14 ng/l upper reference limit. `igm` (row 486) omits the specimen prefix, and `us-tsh` (rows 521-522, umbilical cord serum) has a slight system mismatch against standard LOINC terms that usually code umbilical samples as `Cord blood`. Having `evidence_level` distinguish rows with reference ranges from those without would help when `UNIT` and `value_deciles` are missing (as in row 482).

#### Group 20

This group highlights several recurring Finnish local coding patterns and ambiguities: (1) The local `-hoi` suffix (seen in `fl-gyn-hoi`, `p-lakthoi`, and `pt-ekghoi`) is not in the national suffix decoder and likely denotes ward/clinic-performed (`hoitoyksikkö`) tests; for `p-lakthoi` (534-535) and `pt-ekghoi` (538) the analyte is clear, whereas `fl-gyn-hoi` (524) has no `LongName`, no unit, and 100% missing values, leaving ambiguity over whether it represents a wet-mount microscopic observation, gynecological cytology, or a clinical note. (2) `hdl/kol` and `hdl/kol.` (526-529) omit the specimen prefix (`P-`/`S-`) and use a trailing punctuation variant, though `%` with deciles 21-50 clearly identifies HDL/total cholesterol ratio in serum or plasma; in LOINC, HDL/total cholesterol expressed as `%` may map to either `[Mass Ratio]` or `[Molar ratio]` (since molecular weight cancels out). (3) `l-myelos` (530-531) has `value_missing_p` 99.64% in the unitless row (531), but the `L-` leukocyte differential prefix, `[0,0]` reference range, and 0-2 deciles still point to myelocytes per 100 leukocytes in blood. (4) For unitless `name`-only rows that still carry reference ranges (`p-korsol` 533, `s-korsol` 540), the reference ranges (~140-650) resolve the `nmol/l` `[Moles/volume]` property even without numeric deciles, whereas `p-mypa` (537) and `s-meoh` (542) lack both values and ranges so the property brackets are omitted.

#### Group 21

This group mixes a panel order code (`b-diffi-kd`, the automated leukocyte differential panel) with concatenated sub-component result codes (`b-diffi,l-eos`, `b-kdiffi,mono`, `konediffi,lym`, `konediffi,neuttot`), none of which matched `LongName` or `analyte_meaning` because of the comma-concatenated local naming and the Finnish word `kone` (machine/automated). Key ambiguities: (1) `konediffi` lacks a `b-` prefix so `prefix_meaning` is empty, requiring domain knowledge that leukocyte differentials are performed on blood; (2) distinguishing manual (`b-diffi`) from automated (`b-kdiffi`, `b-diffi-kd`, `konediffi`) depends on recognizing `k`, `kd`, and `kone`, where `b-diffi,l-eos` integer deciles `[0..5]` also support manual counting; (3) row 548 (`b-kdiffi,mono` with `evidence_level` `name`) cannot distinguish percentage from absolute count without borrowing from row 547, so omitting the property/denominator is safest; and (4) `neuttot` denotes total neutrophils (`Neutrophils`) rather than segmented neutrophils, which LOINC maps simply to `Neutrophils` rather than `Neutrophils.total`. Pre-splitting comma-joined `panel,analyte` codes before matching `analyte_meaning` and adding Finnish method tokens like `kone`/`kd` to suffix/method rules would significantly improve metadata coverage.

#### Group 22

A systematic issue visible in this group is the suffix decoder misreading every sodium test (`cb-na`, `du-na`, `fp-na`, `p-na`, `s-na`, `u-na`) as `Native preparation` because the analyte ends in `-na`. Filtering suffix extraction so it does not trigger on the analyte itself (or on known analytes like `Natrium`) would eliminate that noise. Another pattern is `s-kipa` (row 588): with `n=39615`, `value_missing_p=100`, `N[600]`, and no `LongName`, it appears to be a local panel abbreviation (`Kilpirauhaspaketti`, i.e., thyroid panel), though local free-text/order-only codes like `s-kipa` or unprefixed allergen names like `koivu` (rows 576-577) are the hardest to be certain about without local Finnish EHR order descriptions or linked child observations. Finally, `s-ca` in `g/l` (row 584, `unit_share=0%`, `n=13`, no values) was mapped to `[Mass/volume]` per the `name+unit` rule, though in practice a tiny unit share like that on an electrolyte almost always reflects a local data-entry error for `mmol/l`.


### 3_FindConceptId

#### Group 1

All 7 rows in this group could be mapped to in-target LOINC concepts with exact analyte (SS-A/Ro, Ro52, Ro60, SS-B/La) and specimen (Serum, from `s-` or `seerumista`). Rows 1 and 5 have `u/ml` units and numeric records, giving high certainty for `[Units/volume]`. Rows 2, 3, 4, 6, and 7 lack units and numeric values (`value_missing_p` = 100), so although `[Units/volume]` was chosen as the standard quantitative form for these analytes, `[Presence]` alternatives are included with low certainty because autoantibodies without units in Kanta may represent qualitative text results. Notice that the earlier pass left the property unspecified for rows 2, 3, 4, 6, and 7, which retrieved out-of-target `[Measurement]` concepts; also row 7 lacked a decoded `prefix_meaning` because the specimen (`seerumista`) appeared as a Finnish suffix word rather than a prefix.

#### Group 2

All 32 rows (row_id 8-39) in group 2 could be mapped to `in_target=TRUE` LOINC concepts.

###### Key observations & candidate gaps
- **`p-c1qabg` (rows 11-12):** The Finnish code specifies `P-Komplementti C1q, IgG-vasta-aineet` (IgG antibodies in Plasma), but the candidate list lacked `Complement C1q IgG Ab [Units/volume] in Serum or Plasma` (or `in Serum`). Both rows were mapped with `low` certainty to the nearest available LOINC concept `3042951` (`Complement C1q Ab [Units/volume] in Serum`).
- **`s-ihotab` (rows 22-23):** The Finnish LongName `S -Ihon epiteelin tyvikalvon vasta-aineet` specifies skin epithelial basement membrane antibodies. Both `3002044` (`Basement membrane Ab [Titer] in Serum`, 2,230 records) and `3049645` (`Basement membrane zone Ab [Titer] in Serum`, 0 records) are in the pool; `3002044` was selected as primary with `3049645` noted as an alternative.
- **`s-legiabm` (row 25):** The earlier pass guessed `Legionella pneumophila IgM Ab`, which steered candidates toward *L. pneumophila* serogroups, whereas the Finnish code/LongName (`S -Legionella, IgM-vasta-aineet`) does not restrict to *pneumophila*. Mapped to `3014972` (`Legionella sp IgM Ab [Units/volume] in Serum`) with `3013858` as an alternative.
- **`s-ampise` (row 14) & `s-ranao3e` (rows 35-36):** In `3018688` (`Ampicillin IgE Ab`), LOINC uses `Ampicillin` rather than `Ampicilloyl` (despite the c5 allergen nomenclature), matching the Finnish LongName directly. Note also that `42528717` (`Cashew nut recombinant (rAna o) 3 IgE Ab`) carries an unusual `target_unit` of `10*6.[iU]/L` in the metadata despite observed values (`[0..9.48] u/ml`) matching standard `10*3.[iU]/L`.

#### Group 3

All 21 rows in Group 3 (rows 40–60) could be mapped to standard `in_target` LOINC antibody concepts. Rows with explicit units and/or reference ranges (`s-toxoabg` with `iu/ml`, `s-tuma,vasta-aineet`, and `s-tyreoglobuliini,vasta-aineet`) mapped with high or medium certainty. Several serology rows (`40`–`44`, `46`–`49`, `52`, `58`–`60`) had `value_missing_p = 100` and no units, leaving ambiguity between `[Presence]`, `[Titer]`, and `[Units/volume]`. Notable candidate gaps: (1) for `s-hivab` (row 45), numeric values `[0.067..0.091]` represent an S/CO ratio, so `HIV 1+2 Ab [Ratio] in Serum` (from the guess) was absent from the candidate list and `3020171` (`[Units/volume]`, `target_unit=1`) was used instead; (2) for `sentromeeri(cnpb),vasta-aineet` (row 58), `Centromere protein B Ab [Units/volume] in Serum` was not in the candidate list. Also, row 51 (`s-toxoabg` without unit) has `value_missing_p = 98.71%` alongside numeric `value_deciles` and `AF[0,1.6]` reference ranges, suggesting mixed qualitative text and un-united IU/ml records in the same un-united stratum.

#### Group 4

All 24 rows in group 4 could be mapped to standard `in_target` LOINC concepts in `mmol/L`, covering plain plasma glucose (`3013826`), fasting glucose (`3018251`), capillary glucose (`3040151`), and OGTT time points (`--baseline` `3007821`, `--1 hour post dose glucose` `3015024`, `--2 hours post dose glucose` `3016701`). Two systematic issues stood out in this group: (1) `suffix_meaning` decoded `-p` in `fp-gluk-p` and `p-gluk-p` as `Upright (standing)`, which is a posture suffix for renin/aldosterone rather than glucose (where `-p` typically denotes rapid/POC or plasma); (2) codes combining a fasting prefix with an OGTT time point (`fp-gluk0`, `fp-glukgr0`, `fp-gluk-2`) create ambiguity between `Fasting glucose` and `Glucose --baseline` or `--2 hours post dose glucose`, because local labs attach `fP-` to the entire tolerance test series. Additionally, `fp-gluk-p` and `p-gluk-p` may represent rapid/POC plasma glucose if a point-of-care plasma method concept were desired, and `cb-glukr` has an unclear `r` suffix where `Glucose [Moles/volume] in Capillary blood` (`3040151`) has 0 OHDSI record count compared to `by Glucometer` (`3001501`).

#### Group 5

33 of 34 rows in group 5 were mapped, leaving only row 118 (`y.pse3aba`) unmapped because the code is opaque with no LongName, unit, values, or guess and no candidate exists for it. Key improvements over the earlier pass's guesses: (1) for rows 104 and 105 (`ly-b-cd19`), the `ly-` prefix and `[5,22]` % reference range clearly indicate `CD19 cells/Lymphocytes in Blood` (`1092118`) rather than the guessed `Cells.CD19/100 cells in Blood` (`3016228`); (2) for rows 108 (`p-prbnp-vt`) and 109 (`p-tnt-poc`), the `-vt` (`vieritesti`) and `-poc` suffixes earned the `by Rapid immunoassay` concepts (`1469712`, `1469858`), whereas the guesses omitted the rapid method; (3) for rows 86 (`alfa-2-glo`), 87 (`alfa1-glob`), 102 (`li-borabmv`), 111 (`s-borabmv`), and 112 (`s-hevabg`), method-free LOINC concepts were chosen since the codes do not state a method. Candidate gaps noted: there is no method-free `Beta 2 globulin [Mass/volume] in Serum or Plasma` (forcing `by Electrophoresis` `3043747` on rows 100 and 110), no `Rapid immunoassay` or POC Hemoglobin concept for `b-hbpoc` (row 97), and no `mmol/mol` target_unit distinction on `40762352` (`by IFCC protocol`, whose `target_unit` column shows `%` even though IFCC HbA1c is `mmol/mol`).

#### Group 6

All 42 rows (119-160) in group 6 were mapped to `in_target = TRUE` LOINC concepts.

**Notable adjustments from the earlier pass's guesses:**
- **Row 120-121 (`afosmaksa2`)**: The guess `Alkaline phosphatase.liver` missed the `2` isoenzyme explicitly named in `afosmaksa2`; mapped to `3036185` (`Alkaline phosphatase.liver 2`).
- **Row 122 (`b-hlabdt`)**: The guess `HLA-B [Type] in Blood by High resolution` does not exist in LOINC; mapped to `40760410` (`HLA-B [Type] by High resolution`).
- **Row 123 (`b-sop.koe`)**: The guess `Crossmatch [Interpretation] in Blood` did not match a real concept; mapped to `3004592` (`Major crossmatch [Interpretation]`).
- **Row 135 (`s-anaabbl`)**: No `Nuclear Ab [Presence] in Serum by Immunoblot` candidate existed, so mapped to the plain `3004616` (`Nuclear Ab [Presence] in Serum`) and flagged the missing immunoblot method.
- **Row 137 (`s-enaabl`)**: Although `bl` indicates immunoblot, `value_missing_p` is `67.5%` (<= 80%), triggering the quantitative rule (`3015171`), with `40760543` (`[Presence] ... by Immunoblot`) kept as an alternative.
- **Row 143 (`s-statabg`)**: `Stachybotrys atra` is a synonym of `Stachybotrys chartarum`; mapped to `3029088` (`[Mass/volume]`, 1,530 records) over `[Units/volume]` (0 records), with low certainty because no unit/values were present.
- **Row 155-156 (`u-sakka,leuk`)**: Chose methodless `1092217` (`Leukocytes [#/area] in Urine sediment`) over the guess `3035583` (`by Microscopy high power field`), because neither `u-sakka,leuk` nor `u/field` specifies microscopy vs automated counting.

**Data quality observations:**
- **Row 132 (`p-uraat`, `mmol/l`, 1% share)** and **Row 150 (`s-uraat`, `mmol/l`, 0% share)** had `mmol/l` unit errors contradicted by `umol/l`-magnitude values/reference ranges (`155-480`).
- **Row 160 (`xxbaso`)** used an uninformative `xx` prefix, leaving the specimen unstated in the code.

#### Group 7

All 13 rows in group 7 could be mapped to in-target LOINC concepts: 10 rows of pH 7.4-adjusted ionized calcium (`3016431`), 1 row of plasma amylase (`3016771`), and 2 rows of plasma antithrombin III (`3018676`). Two candidate-list gaps lowered certainty on specific rows: (1) row 164 (`fs-ca++/7.40`) specifies fasting serum, but no `--fasting` LOINC concept for pH 7.4-adjusted ionized calcium appeared in the candidates, forcing fallback to the non-fasting concept `3016431`; (2) rows 166 and 167 (`p-at3.`, reported in `%` activity without stating a method) lacked a methodless LOINC antithrombin activity candidate (the earlier guess `Antithrombin [Units/volume] in Plasma` also omitted `Platelet poor plasma`), leaving a choice between LOINC `3018676` (`by Chromogenic method`, target unit `10*3.[iU]/L`) and SNOMED `4268295` (`Plasma antithrombin III activity`). Additionally, rows 161-163 (`-caio7.4`, `ca++/7.40`) lack a specimen prefix and could represent whole-blood gas measurements (`3048816`) rather than serum/plasma (`3016431`).

#### Group 8

All 46 rows (row_id 174-219) in group 8 were mapped to standard in-target OMOP concepts (45 LOINC, 1 SNOMED).

###### Notable findings and edge cases
- **Value distribution vs. code / guess**:
  - `u-kreintp` (row 214) had `intp` in the code name, which could mislead toward `[Interpretation]`, but `UNIT = mmol/l`, `value_deciles = [2.4..13.5]`, and `reference_ranges = AF[3,16.86]` proved it is quantitative `Creatinine [Moles/volume] in Urine` (`3009508`). Conversely, row 215 (`u-kreintp` with no unit and 100% missing values) was mapped independently on its own evidence to `Creatinine [Interpretation] in Urine` (`3007081`) with `3009508` listed as an alternative.
  - `kalium,kokoveren` (row 188) has `value_deciles = [39.2..49.8]` mmol/l with 100% `N` flags, pointing to a 10x decimal-shift data issue in the source extract rather than a different analyte.
  - `s-prlrec` (rows 206-207) had a non-existent `loinc_name_guess` (`Prolactin/Prolactin.total [Mass Ratio] ... --post PEG precipitation`), while the candidate list held the real LOINC concept `Prolactin monomeric/Prolactin.total in Serum or Plasma` (`3031309`, `%`).
- **Candidate gaps & qualifier mismatches**:
  - `fp-urea` and `fs-urea` (rows 183-186): no `--fasting` Urea LOINC concept exists in the candidate list, so they fell back to plain `Urea [Moles/volume] in Serum or Plasma` (`3020779`).
  - `bm-tel-qr` (row 181): `loinc_name_guess` missed the `-qr` / `(kvant)` quantitative signal, whereas the candidate list held `43055187` (`fusion transcript/control transcript [# Ratio] in Bone marrow`).
  - `p-gfr-kre` (row 193): no LOINC concept states a generic creatinine-based formula without specifying MDRD/CKD-EPI/Schwartz, forcing a choice between formula-neutral `40771922` and guessing a specific equation.
  - `mrsaperin` (row 192), `s-aspvere` (row 205), `p-larvvva` (row 197), and `ts-pad-ev` (row 211) have truncated/local suffixes (`perin`, `vere`, `va`, `ev`) without `LongName` or `analyte_meaning`, lowering certainty.

#### Group 9

All 8 rows in Group 9 were mappable to standard in-target LOINC concepts. Rows 221-225 and 227 had strong multi-part evidence from `TEST_NAME`, `UNIT`, `value_deciles`, and `reference_ranges`, while row 226 (`p-crp.` without a unit) still had quantitative upper reference limits (`[,10]`) confirming `[Mass/volume]` in mg/L. Row 220 (`cldinho`) lacked a specimen prefix (`F-`) and did not specify toxin genes vs. organism DNA, so `Clostridioides difficile DNA [Presence] in Specimen by NAA with probe detection` (`40764128`) was chosen over the earlier pass's `in Stool` guess (`3966351`, which also had 0 network records), with `in Stool` and `toxin genes` concepts noted as alternatives. Trailing local characters or punctuation in `TEST_NAME` (`e-mchp`, `f-calpro2`, `fs-jc-pept`, `p-cl:`, `p-crp.`) caused `LongName` and `analyte_meaning` to be empty across the entire group, though the analytes remained identifiable.

#### Group 10

All 43 rows in group 10 could be mapped to candidate OMOP concepts, mostly with high or medium certainty for rows carrying units or reference ranges. Several gaps and process issues stood out: (1) For `u-ominp-h` (row 268), the methodless LOINC `Specific gravity of Urine` (2964-5) was absent from the candidates, leaving only method-specific LOINC concepts (`by Refractometry`, `by Test strip`, `by Automated test strip`) and a SNOMED concept (`4147583`); additionally `-H` was not decoded in `suffix_meaning`. (2) For `scl-70-ab` (row 263), no quantitative `[Units/volume]` LOINC candidate was present, forcing a low-certainty `[Presence]` fallback. (3) For `pf-dnan-ab` (row 254), no methodless `in_target` Pleural fluid candidate existed, requiring selection of `by Immunoassay`. (4) The `suffix_meaning` parser falsely decoded `-na` in `ap-na`, `cp-na`, and `vp-na` as `Native preparation` when `na` is the analyte (Natrium), which was ignored in favor of the code and values.

#### Group 11

All 12 rows in group 11 are nucleic acid amplification (`-nh` / `-nho`) tests and could be mapped to LOINC concepts. Most qualitative tests (`-bokanho`, `-chtrnho`, `infbnho`, `pin3nho`, `s-hbvnho`) and the quantified plasma CMV rows (`p-cmvnh` with `iu/ml` or `u/ml`) had exact `in_target` matches. Notable gaps and ambiguities: (1) For row 273 (`-ebvnh` with `u/ml`), the exact match `648911` (`[Units/volume] ... in Specimen`) is `in_target=FALSE`, indicating a target-list gap for quantitative EBV viral load in unspecified specimen; for row 274 (`-ebvnh` with no unit), the `in_target=TRUE` `[#/volume]` concept `3000453` was selected instead since no unit disambiguates `[Units/volume]` vs `[#/volume]`. (2) For row 276 (`f-baktnho`), the candidate list contained `Bacteria DNA [Presence] in Specimen` (`1092116`) rather than `in Stool`; in Finnish practice `F-BaktNhO` also commonly represents a multiplex stool enteric pathogen PCR panel rather than a single generic bacteria test. (3) Row 280 (`p-cmvnh` without unit) relies on the `<20` reference range and `record_count` to prefer `[Units/volume]` over `[#/volume]`.

#### Group 12

All 34 rows (283-316) in group 12 could be mapped to standard in-target LOINC concepts. Two systematic data/decoding issues stood out: (1) the automated suffix decoder misinterpreted `-m` in `b-lymf-m` (rows 284-285) and `l-lymf-m` (rows 300-301) as `Supine (lying down)` rather than microscopic/manual differential count (`mikroskopointi`), and mis-split `fb-leukosyytit/ima` (row 296) as `Foreign body / implant`; (2) `l-lylymfosyytit,absoluuttiset/tvk` (row 299) has a contradictory local label saying `absoluuttiset` despite having `l-`, `%`, values 21-43, and reference range 20-45, while `b-lymfosyytit` in `%` (row 286) mixes 0-1 decimal fractions (0.276-0.433) in its lower deciles with percentage values (11.1-40) in its upper deciles. The only candidate-list gap was for row 296 (`fb-leukosyytit/ima`), as no fasting `Leukocytes [#/volume] in Blood` concept was present among the candidates, requiring fallback to the plain concept `3010813`. Finally, `u-erytdys` (row 314) had no unit or numeric values in the extract, leaving ambiguity between qualitative `[Presence]`, `%`, and `10^6/L`.

#### Group 13

In group 13, 13 of 15 rows were mapped cleanly to in-target LOINC concepts covering CA 125 (`-ca12-5`), CA 19-9 (`p-ca19-9`, `s-ca19-9`), CEA (`p-cea`, `s-cea`, `pf-cea`), and Parainfluenza 2 and 3 antigens (`-pin2ag`, `-pin3ag`). Two rows could not be mapped due to candidate-retrieval gaps: row 320 (`ly-hla`, general HLA typing in lymphocytes) had only locus-specific HLA concepts or `HLA Ab` in the candidate list, and row 327 (`s-aspeag`, serum *Aspergillus* antigen) retrieved only *Aspergillus* antibody (`Ab`) concepts instead of antigen (`Ag`, e.g., galactomannan). Semantic retrieval should distinguish `Ag` vs `Ab` more strictly and include broad `HLA [Type]` concepts.

#### Group 14

All 17 rows in group 14 (rows 332-348) could be mapped to in-target LOINC concepts: 16 ionized calcium measurements (plain, capillary blood, and pH 7.4-adjusted variants) and 1 ionized magnesium measurement (`s-mg-ion`, row 348). There were two main gaps/ambiguities in the candidate list and codes: (1) fasting ionized calcium codes (`fp-kalsium,ionisoitunut` in rows 337-338 and `fs-kalsium,ionisoitunut` in row 339) had no `--fasting` concept among the candidates, so they fell back to the plain `Serum or Plasma` concept (`3021347`); and (2) three rows lacked a blood/serum/plasma specimen prefix—rows 332 and 340 omitted any specimen prefix, while row 342 (`pt-kalsium,ionisoitunut`) used `Pt-` (Patient), leaving ambiguity between `Serum or Plasma` and whole `Blood`.

#### Group 15

In Group 15, 47 of 50 rows could be mapped, while 3 rows (`367`, `368`, `369` for `p-antifxa`) were left unmapped.

- **Search misled by guess (`p-antifxa`, rows 367–369):** The Finnish code `P-AntiFXa` (`P -Antifactori X-aktiivisuus (hepariinin estovaikutus aktivoituneeseen hyytymistekijä X)`) measures heparin/LMWH anti-Xa activity in `IU/mL` (`U/mL`). The earlier guess wrote `Coagulation factor Xa inhibitor [Units/volume] in Platelet poor plasma`, which retrieved Factor X/XI/V/XII autoantibody inhibitor assays (Bethesda units) and DOAC mass concentrations (`mg/L`), missing all `Heparin` / `Heparin.low molecular weight` anti-Xa LOINC concepts.
- **Missing exact LOINC candidates:**
  - `350` (`-tbvr`, *Mycobacterium tuberculosis* acid-fast stain) lacked a TB-specific acid-fast stain concept, so it was mapped to the generic `Microscopic observation [Presence] in Specimen by Acid fast stain` (`43054991`).
  - `396` (`sy-polymorfologisetleukosyytit,nivelnesteestä`) lacked a `Polymorphonuclear cells/Leukocytes in Synovial fluid` candidate and was mapped to `Granulocytes/Leukocytes in Synovial fluid` (`3006571`), with `Neutrophils/Leukocytes` (`3013166`) as an alternative.
  - `387`–`388` (`s-ch100al`, alternative pathway 100% hemolytic complement) had no LOINC CH100/AP100 candidate (only LOINC `AH50 actual/normal by Immunoassay`), so the SNOMED concept `37174451` (`Alternative (AP100) complement pathway haemolytic activity percent in serum`) was chosen.
  - Fasting variants (`--fasting`) were absent for `fp-pth` (`353`–`355`), `fp-rf`/`fs-rf` (`356`–`362`), and `paastoseeruminkalsium-ioni.aktuaali` (`379`), so plain `Serum or Plasma` concepts were used, whereas `fp-triglyseriditplasmasta` (`359`) had `--fasting` (`3048773`).
- **Unit anomaly:** Row `371` (`p-bnp`) is labelled `ng/ml` (`0%` unit share) yet carries a reference range upper limit of `100`, matching `ng/l` (`3011960`); because both are `[Mass/volume]`, the concept choice is unaffected.

#### Group 16

All 46 rows (399-444) in group 16 were mapped to standard in-target LOINC concepts. Several minor vocabulary gaps and qualifier nuances appeared: `b-hb-ief` (400) has no exact `by Isoelectric focusing` LOINC candidate so it fell back to plain `Hemoglobin pattern [Interpretation] in Blood` with `by Electrophoresis` as an alternative; `fp-renin-m` (408-409) and `fs-c-reaktiivinenproteiini` (410) lack `--fasting` variants among the candidates (`--supine --fasting` for renin and `--fasting` for CRP), though the guesses for 408-410 had already included `--fasting` in the search query; and POCT hemoglobin codes (`-vt`, `pikatesti`) lack POCT method concepts in LOINC. On row 405 (`fibriinind-dimeerit,pikatesti(3939b-fidd-o)`), the earlier guess omitted `by Rapid immunoassay`, whereas the pooled candidate list provided `42870366` (`Fibrin D-dimer [Mass/volume] in Blood by Rapid immunoassay`), and its quantitative `mg/l` unit and `[0,0.5]` reference range correctly overruled the `-o` suffix. Similarly, for `p-fidd` (406-407) the `[0.1,0.5]` mg/l reference range pointed to FEU (`3051714`), and for `s-ribonukleoproteiini,nukleaarinen,vasta-aineet` (437) the `AF[,5]` reference range confirmed `[Units/volume]` despite `value_missing_p` = 100.

#### Group 17

All 16 rows in group 17 could be mapped to in-target LOINC concepts. **Eosinophils** (`b-eosin`, `l-eosin`, and unprefixed `eosin`) mapped cleanly to `Eosinophils [#/volume] in Blood` (3013115) and `Eosinophils/Leukocytes in Blood` (3006504), though unprefixed `eosin` (rows 447-448) carries mild specimen ambiguity (`Eosinophils/Leukocytes in Specimen`, 3002272, noted as an alternative). **Yersinia culture** (`f-yersvi`, row 449), **Estradiol** (`s-estdio`, rows 452-453), and **Urine osmolality** (`u-osmole` and the obvious typo `u-osmoie`, rows 457-460) all matched directly with strong corroboration from units, deciles, and reference ranges. **Hepcidin** (`s-hepsid`, rows 454-456) had no generic `Hepcidin [Moles/volume]` candidate and was mapped to `Hepcidin 25 amino acid peptide [Moles/volume] in Serum or Plasma` (42870325), which reflects the biologically active peptide measured in clinical `S -Hepsidiini` assays (1-16 nmol/L); row 454's `mmol/l` unit (1% share, n=17) appears to be a source unit typo for `nmol/l`. Notably, several `evidence_level = name` rows (446, 448, 451, 456, 460) actually carried informative `reference_ranges` that helped confirm their property.

#### Group 18

All 19 rows in group 18 (rows 461-479) were mapped to in-target LOINC concepts across five analytes: total vitamin B12, holotranscobalamin II, CSF amyloid beta 42, urine albumin/creatinine ratio, and serum/urine buprenorphine. Two notable gaps or ambiguities appeared in the candidate list and data: (1) `nu-albkre` (rows 468-469) specifies overnight/morning urine (`nu-`), which had to be mapped to plain `in Urine` (`3020682`) because no overnight/morning urine albumin/creatinine ratio concept was among the candidates; and (2) `u-buprect` (row 479) specifies a confirmatory urine buprenorphine test (`varmistus`), but with 100% missing numeric values and only `N`/`A` flags it cannot be definitively separated between `[Presence]` (`3014603`) and `[Mass/volume]` (`3032729`) without knowing whether text results were qualitative positive/negative. Additionally, rows 462, 464, 471, and 475 had `evidence_level` = `name` without units or values, lowering certainty for their property.

#### Group 19

All 44 rows (480–523) in group 19 could be mapped to in-target LOINC concepts.

###### Highlights and candidate gaps
- **`li-fostau` (rows 488–489)**: The guess `Tau protein.phosphorylated [Mass/volume] in Cerebral spinal fluid` retrieved no unnumbered phosphorylated tau concept; the only CSF phosphorylated tau candidate is `43055225` (`Phosphorylated tau 181 [Mass/volume] in Cerebral spinal fluid by Immunoassay`). Clinically, Finnish `Li-FosTau` (with values ~12–80 ng/L and upper reference limits ~55–65 ng/L) represents p-Tau181 by immunoassay, making `43055225` much more accurate than total `Tau protein` (`3000242`), though the code does not state `181` or `Immunoassay`.
- **`b-hba1c` and `cb-hba1c` in `mmol/mol` (rows 481, 482, 485)**: No `[Molar ratio]` HbA1c concept was present in the candidate list (the guess `Hemoglobin A1c/Hemoglobin.total [Molar ratio] in Blood` did not match one). Instead, `40762352` (`Hemoglobin A1c/Hemoglobin.total in Blood by IFCC protocol`) captures the IFCC standardization behind `mmol/mol` and the `20–42` reference range (even in row 482 where `UNIT` was missing), though its `target_unit` in the project table is `%`.
- **`p-pc` (rows 495–496)**: No unmethodized `Protein C actual/normal in Platelet poor plasma` LOINC candidate appeared; `3020287` (`by Coagulation assay`, 80k records) was chosen with `3037384` (`by Chromogenic method`) noted as a close alternative since Finnish `P-PC` is often chromogenic.
- **`b-igh-d`, `bm-igh-d`, `ts-igh-d` (rows 483, 484, 517)**: The guess used `IGH`, whereas LOINC names the molecular-genetics concepts `HC gene rearrangements` (`3017312` for Blood or Tissue, `40763629` for Bone marrow), which match the `-d` (DNA test) suffix better than the `IGH ... by FISH` concept (`21492159`).
- **`us-tsh` (rows 521–522)**: Mapped to `42870560` (`Thyrotropin [Units/volume] in Cord blood`), which has `target_unit` `10*-6.[iU]/L` (`uIU/L`) rather than `10*-3.[iU]/L` (`mIU/L`); the target unit metadata for this zero-count concept should be checked.
- **Data quality**: Row 515 (`s-tsh`) carried `UNIT` = `u/l` (0% share) alongside values `0.46–3.74` that are clearly in `mU/L`, confirming a unit-entry error at the source.

#### Group 20

All 21 rows in group 20 were mapped to `in_target` LOINC concepts. Two systematic patterns stood out: first, three local codes shared an undecoded `-hoi` suffix (`fl-gyn-hoi`, `p-lakthoi`, `pt-ekghoi`, likely indicating care-unit/nursing/POC performance), where `pt-ekghoi` was mapped to the broader `EKG study` rather than the earlier pass's `12 lead EKG panel` because the code does not state 12 leads, and `fl-gyn-hoi` required choosing `by Wet preparation` because no method-free vaginal fluid microscopy concept existed in the candidate pool. Second, `fs-korsol` lacked a `--fasting` `[Moles/volume]` candidate (only `--pre 12 hour fast` in `[Mass/volume]` was present), requiring fallback to the plain serum/plasma cortisol concept, and `hdl/kol` (`%`) required choosing between the widely used `[Mass Ratio]` (`3023884`, target_unit `1`) and `[Molar ratio]` (`42868674`, target_unit `/10*3`, 0 records), which are numerically identical for cholesterol.

#### Group 21

All 6 rows in group 21 could be mapped to in-target LOINC concepts, covering leukocyte differential components and an automated differential panel (`b-diffi-kd`). Key nuances: (1) `b-diffi,l-eos` (row 545) lacked an explicit method qualifier in the code string so the methodless `Eosinophils/Leukocytes in Blood` (`3006504`) was preferred over `by Manual count` (`3015956`), even though the earlier guess assumed manual; (2) `b-kdiffi,mono` without a unit (row 548) had to be assigned `low` certainty with absolute monocyte count (`3033575`) as an alternative since the row itself lacks unit and value evidence; and (3) `konediffi,lym` and `konediffi,neuttot` (rows 549-550) lack an explicit `b-` specimen prefix in their names, leaving specimen inferred from the clinical meaning of `konediffi` and the blood-typical deciles. The candidate list was complete and well-populated for this group.

#### Group 22

All 50 rows (551–600) in group 22 were mapped to in-target LOINC concepts, mostly straightforward routine electrolytes (`K`, `Na`, `Ca`), therapeutic drug monitoring (`everoli`, `tacro`, `li`), `b-trombos`, `fp-kolhdl`, `s-tygl-va`, and urine volumes.

**Notable ambiguities and candidate gaps:**
- **Fasting qualifiers (`fp-ca`, `fp-k`, `fp-kolhdl`, `fp-na`, `fs-ca`)**: No `--fasting` LOINC concepts exist in the candidate list for these analytes, so they were mapped to the plain `Serum or Plasma` concepts per mapping rules.
- **Panel breadth (`s-kipa`, row 588)**: The code lacks a `LongName` and has 100% missing values; `s-kipa` likely stands for *kilpirauhaspaneeli* (thyroid panel), and `Free T4 and TSH panel - Serum or Plasma` (`3001019`) was chosen over an unmapped blank at `low` certainty because generic `Thyroid panel - Serum or Plasma` was absent from the candidates.
- **Collected urine volume (`cu-tilavu`, row 559)**: Mapped to `Volume of Urine` (`3036603`) since `cu-` means collected urine of unspecified duration and no unspecified-duration urine volume concept was offered (avoiding `Volume of 24 hour Urine`).
- **Birch IgE (`koivu`, rows 576–577)**: Mapped to `Silver Birch IgE Ab` (`3027300`, *Betula verrucosa* t3) with `White Birch IgE Ab` (`3034683`) flagged as an alternative.
- **Data quality / preprocessing notes**: In `du-ca` (560) and `du-na` (565), `MEASUREMENT_UNIT` arrived as `mmol` and was correctly harmonized to `mmol/24h` in `UNIT`. In `s-ca` (584, `n=13`, `unit_share=0%`), `g/l` has no values and may be a typo for `mmol/l`, though it was mapped to `Calcium [Mass/volume]` per `name+unit` rules. Additionally, the suffix decoder repeatedly misread `-na` (Natrium/Sodium) in `cb-na`, `du-na`, `fp-na`, `p-na`, `s-na`, and `u-na` as `Native preparation`.


## group-size-60

### 2_GuessLoincName

#### Group 1

This group consists entirely of antibody assays (infectious serology, allergen-specific IgE, and autoantibodies), where the main ambiguity is property selection when `UNIT` and `value_deciles` are missing. For generic unspecified-class antibody codes with `evidence_level = name` (`li-hsvab`, `s-chlaab`, `s-dengab`, `s-hsvab`, `s-infbab`, `s-schiab`, `s-toxoab`, `s-treponemapallidum,vasta-aineet`), the Finnish code lacks an `-O` qualitative suffix yet could be reported as `[Presence]`, `[Titer]`, or `[Units/volume]`, so omitting the property brackets avoids biasing the search toward the wrong scale. In `s-hivab` (row 20), numeric deciles `[0.067..0.091]` without a unit likely represent S/CO ratio values (`[Ratio]`) rather than concentrations, though `[Presence]` or `[Units/volume]` could also match depending on whether labs report a cutoff index alongside a qualitative flag. Several unitless rows (`p-kardabm`, `s-borrabm`, `s-hevohie`, `s-munavae`, `s-toxoabg`) have `value_missing_p` over 90% because qualitative text results lack a unit, while a small numeric tail still produces `value_deciles`. Finally, locally worded codes without `LongName` (`s-sjögreninsyndroma...`, `s-tuma,vasta-aineet`, `sentromeeri(cnpb),vasta-aineet`) and trailing Finnish specimen words (`seerumista` in row 58) require parsing the Finnish test text directly, and knowing whether text-only results are reported as positive/negative vs. titer strings would further disambiguate `s-tuma,vasta-aineet` (row 53) and `treponemapallidum,vasta-aineet` (rows 48, 59).

#### Group 2

Several data quirks stood out in this glucose group: (1) `suffix_meaning` misdecoded `-p` as `Upright (standing)` on `fp-gluk-p` and `p-gluk-p`, whereas glucose is not a postural test and `-p` likely indicates a rapid/POC (`pika`) or emergency (`päivystys`) variant; suppressing posture suffixes for analytes where posture is irrelevant would avoid noise. (2) `fp-gluk-2` carries the `fp-` (Fasting plasma) prefix while `-2` and the `[0,7.8]`/`[3,7.8]` reference range show it is actually the 2-hour post-dose OGTT sample. (3) None of the 24 rows had `LongName` or `analyte_meaning` populated, and several local suffixes remain ambiguous (`cb-glukr`, `p-gluk,tk`, `p-gluk-vt/0m`, truncated `p-gluk(2` and `p-gluk:`), so a small glossary of common Finnish local suffix abbreviations (e.g. `,tk`, `-vt`, `-p`) and whether `fP-Gluk0` should map to `--baseline` vs `--fasting` in LOINC OGTT panels would further improve precision.

#### Group 3

Several systematic patterns and ambiguities stood out in this group. First, suffix_meaning can be actively misleading on local or POC codes: for `b-hb-p` (rows 95-96), `-p` was decoded as Upright (standing), when in hemoglobin it almost certainly indicates point-of-care (`pika`) or a local variant. Second, unit errors appear at low unit_share: `p-uraat` and `s-uraat` have small fractions labeled `mmol/l` (rows 123, 147) even though the deciles and reference ranges (155-480) are clearly in `umol/l`, and `u-uraat` has 8% in `umol/l` vs 59% in `mmol/l`. Third, several highly abbreviated Finnish sub-codes lack `LongName` or `analyte_meaning` and have 100% missing values, creating genuine ambiguity: `p-b12-bc` (rows 118-119) decodes as vitamin B12 binding capacity, yet its pmol/l deciles (48-119) resemble active B12 (holotranscobalamin); `li-borabmv` and `s-borabmv` (rows 114-115, 128) could be Borrelia IgM or combined IgM/IgG; `s-statabg` (row 138) could be `Stachybotrys atra` IgG (matching adjacent `s-stchabe` for `Stachybotrys chartarum` IgE) or `Staphylococcus` teichoic acid IgG; and `s-hstesvl` (row 133) only became clear as high-sensitivity free testosterone via its pmol/l distribution matching `s-testo-vl`. Finally, `b-b-cd19` (row 92) had `evidence_level` = `name` and 89.5% missing values, yet its reference ranges `[80, 616]` revealed it is an absolute count per microliter rather than qualitative. Including sub-code dictionaries for occupational/mold serology (`stat`, `stch`) and microbial sub-components (`y.pse3`) would reduce guesswork.

#### Group 4

None of the 13 rows in this group matched `LongName` or `analyte_meaning`, largely due to non-standard local spellings (`ca++/7.40`, `caio7.4`, `p-ca(7.4)`), truncated prefixes (`-caio7.4`), and trailing periods (`p-amyl.`, `p-at3.`). Stripping trailing punctuation during preprocessing would recover `analyte_meaning` for `p-amyl.` and `p-at3.`. Two main ambiguities came up: (1) prefixless `ca++/7.40` and `-caio7.4` could be either `Serum or Plasma` or `Blood` (blood-gas analyzer), though `Serum or Plasma` was chosen as the primary candidate; (2) for `p-at3.` in `%`, LOINC encodes coagulation tests under `Platelet poor plasma` even though the Finnish prefix is simply `P-`, and percentage of normal activity can appear as `[Units/volume]` or `actual/normal`. Finally, row 171 (`p-caion7.4`) has `value_missing_p` of 10.2 (meaning most records had numeric values) but `evidence_level` `name` and empty `value_deciles`, likely suppressed because `n` = 49 fell below a privacy/summary threshold.

#### Group 5

Several rows in this group highlight common data quirks and ambiguities: (1) Concatenated codes such as `p-krea+gfr,pt-gfre-md` (rows 194-195) combine an order/panel string with a specific result component (`pt-gfre-md`), where the `ml/min/173m2` unit and `>=60` reference range clarify that the row records only the MDRD eGFR result rather than a creatinine value or panel. (2) Unrecognized local abbreviations with `evidence_level` = `name` remain ambiguous when garbled (`p-larvvva` in row 197, left empty) or generic (`ts-pad-ev` in row 211, surgical pathology with an unclear `-ev` qualifier; `u-kreintp` in rows 214-215, where `mmol/l` values and `[3, 16.86]` reference range confirm urine creatinine despite the `intp` suffix). (3) `kalium,kokoveren` (row 188) has `mmol/l` values around 40-50, consistent with lysed total whole-blood potassium rather than plasma/blood-gas potassium, though it still maps to `Potassium [Moles/volume] in Blood`. (4) `bm-tel-qr` (row 181) has a mismatch between its `Bm-` (Bone marrow) prefix and its official LongName mentioning `verestä` (blood); keeping the `Bm-` specimen while noting this discrepancy would help disambiguate in the next step.

#### Group 6

Several systematic patterns and ambiguities stood out in this group. First, the suffix decoder misclassified `-na` (Natrium/sodium) as `Native preparation` in `ap-na`, `cp-na`, and `vp-na`, and missed the blood-gas plasma prefixes `aP-`, `cP-`, and `vP-`; in LOINC these correspond to `Arterial blood`, `Capillary blood`, and `Venous blood` rather than separate arterial/capillary/venous plasma systems. Second, several codes had trailing punctuation, truncation, or extra characters (`-transferriini`, `p-cl:`, `p-crp.`, `p-probnp(k`, `e-mchp`, `fs-jc-pept`, `s-rnpo2ab`), which prevents exact national-code lookup; normalizing trailing punctuation and recognizing `cldinho` as `CldiNhO` (`Clostridioides difficile` qualitative nucleic acid detection) was essential. Third, point-of-care codes (`ca-ionpika`, `fiddpika`, `oma-na+epoc`, `p-na-pika`, `p-pctpika`) mix plasma prefixes with whole-blood POC reality, creating ambiguity between `Blood` and `Serum or Plasma`. Finally, `sy-mononuk` without a unit (row 264) shows mixed decimals and percentages in its deciles (`0.18` to `66`), suggesting mixed fractional/percentage reporting or occasional cell-count mix-ups in source systems, and `u-ominp-h` leaves open whether `-h` indicates hydrometer or a local instrument suffix.

#### Group 7

Several nucleic acid codes in this group have no specimen prefix (`-bokanho`, `-chtrnho`, `-ebvnh`, `campnho`, `infbnho`, `pin3nho`), which reflects Kuntaliitto's `-` placeholder for an unspecified specimen reported separately in Kanta; mapping these to `Specimen` is faithful to the code, though in practice LOINC candidates may also exist under respiratory, urogenital, or stool systems. For quantitative viral load tests (`-ebvnh` row 274 and `p-cmvnh` row 280), the majority of records (~81-88%) lack both a unit and numeric values while carrying `N`/`A` flags and a numeric upper reference limit (`20.08` for `p-cmvnh`), likely because undetectable or censored results (`<20` or negative text) stripped the numeric value and unit during extraction. Finally, `f-baktnho` (`Bakteeri, nukleiinihappo (kval)`) is an ambiguous umbrella code that often wraps a multiplex gastrointestinal bacterial PCR panel or specific organism identification in practice, so having sample text results or sub-code context would help distinguish a single generic bacteria DNA assay from a panel.

#### Group 8

Several context-dependent decoding pitfalls appeared in this hematology/urinalysis group: (1) `suffix_meaning` decoded `-m` in `b-lymf-m` (rows 284-285) and `l-lymf-m` (rows 300-301) as `Supine (lying down)`, whereas in leukocyte differential counts `-M` means `mikroskopointi` (manual microscopy); (2) `prefix_meaning` for `fb-leukosyytit/ima` (row 296) ambiguously added `Foreign body / implant` alongside `Fasting blood`; (3) row 286 (`b-lymfosyytit`, `%`) mixes fractional (`0.276-0.433`) and percentage (`11.1-40`) values under the `%` unit; and (4) row 299 (`l-lylymfosyytit,absoluuttiset/tvk`) contains both a typo and contradictory naming (`absoluuttiset` vs prefix `l-`, unit `%`, values `21-43`, and reference range `[20,45]`). Making the suffix decoder domain-aware (distinguishing `-M` on hematology diffs from posture tests) and flagging mixed fraction/percentage deciles would reduce ambiguity in downstream matching.

#### Group 9

This group highlights three recurring ambiguities in Finnish lab mappings: (1) Leading-hyphen codes without a specimen prefix (`-ca12-5`, `-pin2ag`, `-pin3ag`), where `-ca12-5` lacks a `LongName` and requires inferring `Serum or Plasma` from the analyte, whereas `-pin2ag` and `-pin3ag` map to `Specimen` (though respiratory specimens like nasopharynx are often intended clinically). (2) `s-aspeag` (`S -Aspergillus, antigeeni`) has 100% missing numeric values and only `N` flags without an `-O` suffix, leaving ambiguity between qualitative `[Presence]` and quantitative galactomannan index/ratio concepts. (3) `ly-hla` (`Ly-Kudosantigeeni`) is a broad tissue-antigen/HLA typing code without class or locus detail, making it hard to distinguish a single HLA `[Type]` concept from a broader HLA typing panel. Additionally, rows like `p-cea` (324) and `s-cea` (331) have `evidence_level` = `name` and 100% missing values yet still carry valid numeric `reference_ranges` (`[0,4.73]`, `[0,4.83]`) that confirm `[Mass/volume]`; surfacing `reference_ranges` explicitly in the evidence rules would formalize this signal.

#### Group 10

This group consists almost entirely of ionized calcium variants (`kalsium,ionisoitunut`) plus one ionized magnesium (`s-mg-ion`, row 348). Several ambiguities arose: (1) `pt-kalsium,ionisoitunut` (row 342) carries the `Pt-` (Patient) prefix, which is not a valid LOINC specimen for a blood chemistry test and likely reflects a local point-of-care or misprefixed code, making `Blood` vs `Serum or Plasma` uncertain; (2) rows 332 and 340 lack a specimen prefix (`-kalsium...` and `kalsium...`), so `Serum or Plasma` was assumed over `Blood`; (3) `fp-` and `fs-` codes (rows 337-339) imply `--fasting`, though LOINC may lack dedicated fasting ionized calcium terms, meaning the selection step may need to fall back to non-fasting concepts; (4) `s-kalsium,ionisoitunut,aktuaalisessaph:ssa` (row 345) explicitly denotes unadjusted (actual pH) ionized calcium, matching plain `Calcium.ionized` rather than the `adjusted to pH 7.4` component; and (5) five rows (334, 336, 338, 344, 347) lack units and values (`evidence_level` = `name`), though ionized calcium in Finland is consistently reported in `[Moles/volume]`. Also note that `LongName` and `analyte_meaning` were empty for all 16 ionized calcium rows, likely because the comma-separated long-form Finnish names (`kalsium,ionisoitunut`) were not matched to the standard `Ca-Ion` mnemonic.

#### Group 11

Several interesting data quirks and ambiguities appeared in group 11:

- **Prefix vs. test-name conflicts**: Row 361 (`fp-glukoosi(gluk.ras2h)`) carries a `Fasting plasma` decoded prefix, yet the body of the code and the reference range (`[4, 7.8]`) clearly show it is a 2-hour post-glucose challenge (`--2 hours post dose glucose`), not a fasting baseline.
- **Misleading panel/bundle words**: Row 409 (`perusterveyspakettikol`) contains `paketti` ('package'), which normally hints at a panel, but the `-kol` suffix, `mmol/l` unit, and deciles (`[4.4..7.2]`) confirm it is an individual cholesterol sub-result. Similarly, row 415 (`pölyerittely,ige:vat(s-)`) is a single quantitative allergen-mix IgE result (`[,0.35]`), not a multi-row panel.
- **Qualitative suffix `-O` with quantitative values**: Row 358 (`fibriinind-dimeerit,pikatesti(3939b-fidd-o)`) has `-o` in the embedded national code (`B-FiDD-O`), yet `value_missing_p` is 0 with `mg/l` and a numeric reference range `[0,0.5]`, so it was mapped quantitatively.
- **Unit/reference-range mismatches**: Row 390 (`p-bnp`) is recorded with `ng/ml` while its reference range upper bound (`[,100]`) is clearly in `ng/l`; both map to `[Mass/volume]`, so the property is unaffected, though downstream unit harmonization will need care.
- **Unspecified specimens on rapid/staining codes**: Rows 349 (`-cv19ag5`) and 350 (`-tbvr`) lack specimen prefixes, requiring generic specimen choices (`Respiratory specimen` and `Specimen`) that may match multiple candidate terms in the next step.

#### Group 12

This group had several clear data-quality quirks: (1) unit typos/mislabellings such as `u/l` for `mu/l` on `s-tsh` (row 507, deciles 0.46-3.74) and `mmol/l` for `nmol/l` on `s-hepsid` (row 493), neither of which changed the LOINC property; (2) an OCR/typo code `u-osmoie` (rows 517-518) alongside `u-osmole`; (3) corrupted reference ranges on `b-hba1c` in `%` (row 447, AF[10.06,19.64] despite deciles 5.3-8.5); and (4) a truncated long Finnish string `b12-vitamiini,transkobalamiiniii:eens` (rows 453-454, holotranscobalamin) plus an unexpanded parenthetical qualifier `(ko)` on `s-b12-vitamiini(ko)` (row 485). Ambiguities included whether `nu-albkre` (overnight/morning urine) maps to plain `in Urine` or a morning-urine qualifier, and whether `us-tsh` (`Umbilical (blood) serum`) is best represented in LOINC with system `Cord blood` since LOINC rarely distinguishes cord serum from cord blood for TSH.

#### Group 13

Several systematic quirks appeared in this group: (1) The prefix/suffix parser systematically mislabels any sodium code ending in `-na` (`cb-na`, `du-na`, `fp-na`, `p-na`, `s-na`, `u-na`) with `suffix_meaning` = 'Native preparation', even when `LongName` already identifies it as Natrium. (2) Three codes end in `-hoi` (`fl-gyn-hoi`, `p-lakthoi`, `pt-ekghoi`); `p-lakthoi` clearly shows lactate concentrations (`0.75-2.56 mmol/l`), suggesting `-hoi` may denote a care-unit / point-of-care or treatment-related local suffix (`hoito`/`hoitoyksikkö`) rather than an analyte, making `fl-gyn-hoi` and `pt-ekghoi` slightly ambiguous between a procedure/microscopy order and a treatment note. (3) Row 578 (`s-ca` with unit `g/l`, `unit_share` 0%, no values) is almost certainly a source data-entry typo for `mmol/l`, though following the `name+unit` rule forces `[Mass/volume]`. (4) `s-kipa` (kilpirauhaspaketti) and `b-diffi-kd` have no `LongName` match despite high volume (n=39,615 and n=16,103); expanding the national abbreviation dictionary with common panel/package codes (`KiPa`, `Diffi-kd`, `kolhdl`, `tygl-va`) and local suffixes like `-hoi` would reduce ambiguity.


### 3_FindConceptId

#### Group 1

All 60 rows in group 1 could be mapped to standard in-target LOINC concepts, though with notable certainty differences depending on available unit/value evidence and exact concept coverage. Rows with units or numeric distributions/reference ranges (such as IgE allergens, Borrelia IgM, tTG IgA, Cardiolipin IgM, ANA titer, and Thyroglobulin Ab) mapped cleanly at high certainty. Several rows had gaps in the candidate list or mismatched specificity: for `p-c1qabg` (rows 7-8), no candidate combined Complement C1q **IgG** Ab with **Plasma** or **Serum or Plasma**, forcing a fallback to total `Complement C1q Ab [Units/volume] in Serum` (`3042951`); for `s-hivab` (row 20), the numeric deciles (0.067-0.091) indicate a signal-to-cutoff ratio, and the earlier pass guessed `[Ratio]`, which was absent from the candidate list, so `3020171` (`HIV 1+2 Ab [Units/volume] in Serum` with `target_unit = 1`) was chosen; for `s-leppäe` (row 27), the generic `Alder pollen IgE Ab` guess did not distinguish species, whereas the `(t2)` allergen code in `LongName` allowed exact selection of `Grey Alder IgE Ab` (`3028136`). Unspecified-isotype antibody screens without units or values (e.g. `li-hsvab`, `s-hsvab`, `s-chlaab`, `s-dengab`, `s-infbab`, `s-schiab`, `s-toxoab`) remain low-certainty because `[Presence]`, `[Titer]`, and `[Units/volume]` cannot be definitively separated without raw text/unit data.

#### Group 2

All 24 rows in this group could be mapped to valid `in_target` LOINC glucose `[Moles/volume]` concepts. Key nuances in this group: (1) `fp-gluk-2` (rows 65-66) carries the `fp` (fasting plasma) prefix from the OGTT panel, while its `-2` suffix, elevated deciles (up to 10.2 mmol/l), and 7.8 mmol/l upper reference limit clearly show it is the 2-hour post-dose glucose rather than a fasting glucose; (2) `fp-gluk-p` (rows 67-68) had a non-existent `--fasting` suffix in `loinc_name_guess` and an automatic `Upright (standing)` decode for `-p`, but the real LOINC concept `Fasting glucose [Moles/volume] in Serum or Plasma` (`3018251`) was in the candidate pool and matches the fasting reference range [4,6.1]; (3) `fp-gluk0` and `fp-glukgr0` combine both `fp-` (fasting) and `0` (OGTT baseline), creating genuine ambiguity between `--baseline` (`3007821`) and `Fasting glucose` (`3018251`); (4) codes without a specimen prefix (`0mgluk-r1`, `120mgluk`, `2hgluk`, `gluk0`, `glukras-0`) were mapped to `Serum or Plasma` as standard for Finnish OGTTs, while `cb-glukr` was mapped to methodless `Capillary blood` (`3040151`, `record_count` 0) rather than `by Glucometer` (`3001501`) since `r` is ambiguous.

#### Group 3

Of the 76 rows in group 3, 70 could be mapped and 6 were left unmapped due to missing concepts in the candidate pool. **Unmapped gaps:** (1) `b-hba1c,tk` (row 99) and `b-vthba1c` (rows 103, 104) are Finnish IFCC HbA1c (`mmol/mol`), but the earlier guess `Hemoglobin A1c/Hemoglobin.total [Molar ratio] in Blood` missed the real LOINC IFCC concept (`Hemoglobin A1c/Hemoglobin.total in Blood by IFCC protocol`), leaving only `%` (NGSP) and `[Pure mass fraction]` candidates; (2) `b-hlabdt` (row 101, `B -HLA-B, DNA-tutkimus, tarkennettu`) lacked a general HLA-B molecular typing candidate (only a specific SNP `g.31431780T>G` and HLA antibodies were returned); (3) `y.pse3aba` (row 160) lacked a `Yersinia pseudotuberculosis` (serotype 3) `IgA Ab` concept (only total `Ab [Titer]` and `Y. enterocolitica IgA Ab` were returned). **Notable edge cases:** Row 123 (`p-uraat` with `UNIT` `mmol/l` at 1% share vs values `[244..503]`) is a clear unit typo for `umol/l`, still within `[Moles/volume]`. Row 130 (`s-enaabl`, immunoblot) had `value_missing_p` 67.5 (<=80%), forcing the quantitative `[Units/volume]` concept (`3015171`) over `[Presence] in Serum by Immunoblot` (`40760543`) under the quantitative-threshold rule despite having no shown unit or numeric deciles. Several methodless concepts (`1092292` Alpha 2 globulin, `1091762` Alpha 1 globulin, `1092217` Urine sediment leukocytes) have `0` OHDSI record counts compared to millions on the method-qualified counterparts (`by Electrophoresis`, `by Microscopy high power field`), making them important candidates for downstream validation.

#### Group 4

All 13 rows in group 4 were mapped across three concepts (`3016431`, `3016771`, and `3000515`). Two issues stood out in this group: (1) The earlier pass's guess for `p-at3.` (rows 166-167) was `Antithrombin [Units/volume] in Platelet poor plasma`, which had the wrong property—both the `%` unit and the 83-124 value deciles clearly show `actual/normal` (`3000515`), not `[Units/volume]`. (2) For `fs-ca++/7.40` (row 164), the earlier pass guessed a `--fasting` LOINC name that does not exist in the candidate list, so it fell back to the non-fasting concept `3016431`. Additionally, rows without a specimen prefix (`-caio7.4`, `ca++/7.40`, rows 161-163) remain slightly ambiguous between `Serum or Plasma` (`3016431`) and `Blood` (`3048816`).

#### Group 5

###### Group 5 Summary

- **Mapped (45 of 46 rows):** Nearly all rows mapped cleanly to `in_target` LOINC concepts, including mercury (`b-hg`, `u-hg`), ESR (`b-la`), leukocytes (`b-leuc`), segmented neutrophils (`l-liuska`), urea across serum/plasma/pd-fluid/secretion/urine (`fp-urea`, `fs-urea`, `p-urea`, `s-urea`, `pd-urea`, `se-urea`, `u-urea`), thrombin time (`p-traika`), *Aspergillus versicolor* IgE (`s-aspvere`), monomeric prolactin recovery (`s-prlrec`), creatinine (`kreapika`, `p-kreapika`, `u-kreintp`), eGFR (`p-gfr-kre`, `p-krea+gfr,pt-gfre-md`), and squamous epithelial cells (`u-levyepi`).
- **Unmapped (1 row):** `197` (`p-larvvva`) had no LongName, no unit, no values, no reference ranges, and no search guess; the code appears too garbled or locally administrative to identify.

###### Notable Observations & Process Issues

1. **Over-specific guesses vs. code evidence:** Several earlier guesses invented details not present in the local codes—e.g., guessing `Serum or Plasma` for `p-gfr-kre` / `p-krea+gfr,pt-gfre-md` (whereas standard LOINC GFR uses `Serum, Plasma or Blood`), guessing `Microscopy light` for `u-levyepi` (`u/field`), or guessing `--fasting` for `fp-urea` and `fs-urea` (LOINC lacks fasting urea concepts, so the plain `Serum or Plasma` concept `3020779` was used).
2. **Missing specific specimen or method concepts in candidates:**
   - `192` (`mrsaperin`): No `in Perineum` MRSA LOINC concept was retrieved, requiring fallback to `in Specimen` (`3019902`).
   - `211` (`ts-pad-ev`): The local `-ev` suffix on tissue pathology could not be resolved with high certainty from the retrieved pathology concepts.
3. **Unusual value distributions:**
   - `188` (`kalium,kokoveren`): Values (`39.2–49.8 mmol/l`, all flagged Normal) reflect total lysed whole-blood potassium (intracellular + extracellular) or a 10x scaling factor, rather than blood-gas extracellular potassium (`3.5–5.0 mmol/l`), though LOINC only provides `Potassium [Moles/volume] in Blood` (`3005456`).
   - `182` (`du-urea`): Missing unit, with reference range `AF[34.24,55.16]` fitting `g/(24.h)` (`3050448`) better than the standard Finnish SI `mmol/(24.h)` (`3036525`), highlighting mixed-unit reporting in source systems.

#### Group 6

All 51 rows (220-270) in group 6 could be mapped to candidate concepts, with varying certainty depending on missing units or local suffixes. Strongest mappings include the sodium codes (`ap-na`, `cp-na`, `vp-na`, `p-na-pika`), routine plasma/serum chemistry (`p-cl:`, `p-crp.`, `p-probnp(k`, `p-psa-i`, `fs-jc-pept`), stool calprotectin (`f-calpro2`), mononuclear cell differentials (`as-mononuk`, `li-mononuk`, `pd-mononuk`, `pf-mononuk`, `sy-mononuk` with `%`), and `s-c-ancif` / `u-kemseul,prot`. Several process and candidate gaps stood out: (1) `suffix_meaning` misdecoded `-na` as `Native preparation` on `ap-na`, `cp-na`, and `vp-na`, which was easily overridden by `analyte_meaning = Natrium` and mmol/l values; (2) `ca-ionpika` (row 229) had an empty `loinc_name_guess` yet was cleanly mapped using pooled candidates and its `mmol/l` / `1.16-1.3` evidence; (3) candidate gaps forced method choices or compromises on `u-ominp-h` (row 268, no methodless LOINC `Specific gravity of Urine`, only SNOMED or method-specific LOINC), `pf-dnan-ab` (row 253, no methodless `in_target` LOINC `[Units/volume]` concept), `p-pctpika` (rows 245-246, no `Rapid immunoassay` PCT concept), and `cldinho` (row 230, missing specimen prefix and unstated toxin gene qualifier); (4) row 264 (`sy-mononuk` without unit) showed bimodal deciles (`0.18-0.75` vs `4-66`), suggesting mixed units (`#/volume` or pure fraction alongside `%`).

#### Group 7

All 12 rows in group 7 (nucleic acid amplification tests, qualitative `-nho` and quantitative `-nh`) were mapped. Two notable candidate/target gaps appeared: (1) for row 273 (`-ebvnh`, `u/ml`), the exact matching concept `648911` (`Epstein Barr virus DNA [Units/volume] (viral load) in Specimen by NAA with probe detection`) has `in_target = FALSE` (`record_count = 0`), while `3000453` in `in_target = TRUE` uses `[#/volume]`; for sibling row 274 without a unit, the in-target `3000453` was preferred at low certainty; (2) for row 276 (`f-baktnho`), the candidate pool lacked a Stool-specific `Bacteria DNA [Presence] in Stool` concept (likely because LOINC lacks a broad `Bacteria DNA` in Stool code), requiring fallback to `1092116` (`in Specimen`). Unprefixed qualitative codes (`-bokanho`, `-chtrnho`, `campnho`, `infbnho`, `pin3nho`) cleanly matched `in Specimen` concepts without inventing respiratory or stool specimens.

#### Group 8

All 34 rows (283-316) in Group 8 were mapped to standard in-target LOINC concepts, covering blood differential counts (eosinophils, basophils, lymphocytes, monocytes, segmented neutrophils), MCV, blood leukocytes, and urine leukocytes and dysmorphic erythrocytes. Key issues observed in the data: (1) the automated `suffix_meaning` decoder misread `-m` in `b-lymf-m` and `l-lymf-m` (rows 284, 285, 300, 301) as `Supine (lying down)`, whereas in Finnish hematology nomenclature `-M` denotes microscopy/manual differential count (`mikroskopointi`), confirmed by the elevated lymphocyte deciles; (2) row 286 (`b-lymfosyytit` in `%`) contains mixed reporting of decimal fractions (0.276-0.433) alongside percentages (11.1-40) in its deciles, and row 299 (`l-lylymfosyytit,absoluuttiset/tvk`) includes the word `absoluuttiset` despite being a `%` leukocyte fraction (21-43%); (3) candidate gaps exist for `fb-leukosyytit/ima` (row 296, no fasting blood leukocyte concept in candidates) and `u-erytdys` (row 314, no methodless `Erythrocytes.dysmorphic [Presence] in Urine` candidate).

#### Group 9

In group 9, 13 of 15 rows mapped cleanly to high-usage LOINC concepts covering CA 125 (`3037551`), CA 19-9 (`3022914`), CEA in serum/plasma (`3003785`) and pleural fluid (`3009804`), and parainfluenza virus 2 and 3 antigens (`3021578`, `3005880`). Two rows could not be mapped because the candidate pool lacked the right analyte: row 320 (`ly-hla`, general HLA typing in lymphocytes) only had locus-specific HLA concepts (`HLA-A`, `HLA-B`, `HLA-C`, `HLA-DR`, `HLA-A+B`) and `HLA Ab`, and row 327 (`s-aspeag`, Aspergillus antigen in serum) only had `Aspergillus` antibody (`Ab`) candidates despite the guess correctly naming `Aspergillus sp Ag [Presence] in Serum`. Semantic retrieval should explicitly enforce `Ag` vs `Ab` matching and include generic `HLA [Type]` concepts when broad typing codes are searched.

#### Group 10

All 17 rows in group 10 (ionized calcium variants and one ionized magnesium row 348) could be mapped to in-target LOINC concepts. Two systematic gaps limited certainty on a subset of rows: first, no `--fasting` concept for `Calcium.ionized [Moles/volume] in Serum or Plasma` appeared in the candidate list for fasting codes `fp-kalsium,ionisoitunut` (rows 337-338) and `fs-kalsium,ionisoitunut` (row 339), forcing fallback to the non-fasting concept `3021347`; second, rows with no specimen prefix (`-kalsium,ionisoitunut,korjattuph7,40` in row 332 and `kalsium,ionisoitunut,ph7.4-korjattu` in row 340) or the non-specific `pt-` prefix (row 342) leave ambiguity between `Serum or Plasma` and `Blood`.

#### Group 11

##### Group 11 Reflection

All 96 rows (349–444) could be mapped to valid, `in_target = TRUE` LOINC concepts.

###### Key observations & candidate gaps
- **Missing `--fasting` modifiers**: Several `fP-` and `fS-` codes (`fp-pth` 362–364, `fp-renin-m` 365–366, `fp-rf` 367–368, `fp-rf-o` 369, `fs-c-reaktiivinenproteiini` 371, `fs-rf` 372–374, `paastoseeruminkalsium-ioni.aktuaali` 408) lacked `--fasting` LOINC candidates, so the plain non-fasting concepts were chosen with `medium` (or `low`) certainty.
- **Missing exact methods**: `b-hb-ief` (352) lacked an `Isoelectric focusing` candidate, so the plain `Hemoglobin pattern [Interpretation] in Blood` (`3015697`) was selected rather than guessing `Electrophoresis` or `HPLC`. For `p-antifxa` (382–384), LOINC only provides `Heparin anti Xa` in `Nonbiological fluid`, requiring fallback to `Heparin unfractionated [Units/volume] in Platelet poor plasma` (`40769146`, with `LMW Heparin` `3045452` as alternative).
- **Unspecified specimen codes**: Guessing `Serum or Plasma` or `Blood` from `loinc_name_guess` was avoided when the code gave no specimen: `c-reaktiivinenproteiini,vieritutkimus` (356) mapped to `Serum, Plasma or Blood` (`1091617`), `cd4/cd8` (357) mapped to `in Specimen` (`3020073`), and `tromboplastiiniaika,inr-tulostus` (441–442) mapped to `Platelet poor plasma or blood` (`3042605`).
- **Unit anomalies & `%` scaling**: Row 390 (`p-bnp`) carries `UNIT: ng/ml` against `reference_ranges: [,100]`, indicating a source unit typo for `ng/l` (or `pg/ml`), though both map to `[Mass/volume]` (`3011960`). Rows 401–402 (`p-ps-agv`, `%`) and 422–423 (`s-ch100al`, `%`) represent percentage of normal plasma concentration/activity, which LOINC models as `[Units/volume]` (`target_unit` `10*3.[arb'U]/L`); ETL harmonization will need attention for these `%` units.

#### Group 12

All 79 rows (445-523) in group 12 could be mapped to standard `in_target=TRUE` LOINC concepts.

Key observations and edge cases:
- **HbA1c in `mmol/mol` (rows 448, 449, 456):** The earlier pass guessed `Hemoglobin A1c/Hemoglobin.total [Molar ratio]`, which does not exist in LOINC; LOINC instead represents IFCC `mmol/mol` HbA1c as `40762352` (`Hemoglobin A1c/Hemoglobin.total in Blood by IFCC protocol`), even though `target_unit` is `%`. Additionally, row 456 (`cb-hba1c`) lacked a `Capillary blood` candidate and was mapped to `in Blood`.
- **Phospho-tau (`li-fostau`, rows 467-468):** The code does not specify epitope 181 or method, but the reference range (`<55-65 ng/l`) and clinical practice match `43055225` (`Phosphorylated tau 181 [Mass/volume] in Cerebral spinal fluid by Immunoassay`), whereas the plain `Tau protein` candidate (`3000242`) is total tau.
- **Albumin/Creatinine in `mg/mmol` (rows 470-471, 510-511):** `3020682` (`Albumin/Creatinine [Ratio] in Urine`, `target_unit` `g/mol`) is the exact match (`1 mg/mmol = 1 g/mol`), whereas `[Mass Ratio]` and `[Molar ratio]` have `target_unit` `/10*3`.
- **Method and specimen precision:** `p-troponiinit` (row 478) earned `by High sensitivity method` (`40769783`) via its `ng/l` deciles (`8-95`) and reference range (`0-14.3`). `p-pc` (rows 476-477) lacked an unmethoded activity concept, requiring a choice between `by Coagulation assay` (`3020287`, higher `record_count`) and `by Chromogenic method` (`3037384`).
- **Source data unit typos:** Row 507 (`s-tsh`, `u/l`) had deciles (`0.46-3.74`) matching `mIU/l`, and row 493 (`s-hepsid`, `mmol/l`) is likely a unit typo for `nmol/l`.

#### Group 13

**Group 13 summary:** 76 of 77 rows were mapped (only row 546 `fl-gyn-hoi` was left unmapped). **Unmapped & candidate gaps:** Row 546 (`fl-gyn-hoi`) lacked a LongName, unit, or values, leaving `-hoi` ambiguous; moreover, no method-less LOINC `Microscopic observation [Identifier] in Vaginal fluid` concept was in the candidate pool (every vaginal fluid microscopy candidate specified Wet prep, Gram stain, KOH, or cytology). Row 526 (`b-diffi-kd`) lacked a LOINC WBC differential panel without full CBC in the candidate list, requiring fallback to SNOMED `37174416` (`Differential count of white blood cells by automated method`). Fasting chemistry codes (`fp-ca`, `fp-k`, `fp-kolhdl`, `fp-na`, `fs-ca`, `fs-korsol`) had no `--fasting` candidates for these analytes and were mapped to the corresponding non-fasting Serum or Plasma concepts. **Guess & metadata issues:** For row 577 (`pt-ekghoi`), `loinc_name_guess` over-specified `12 lead EKG panel`, whereas the code only supports `EKG study` (`3013512`). On all `-na` (Natrium/Sodium) rows (`cb-na`, `du-na`, `fp-na`, `p-na`, `s-na`, `u-na`), `suffix_meaning` erroneously decoded `-na` as `Native preparation`—a systematic parser bug for sodium codes. Row 578 (`s-ca` with unit `g/l`, `n=13`, `0%` share) likely reflects a source-system unit entry error for `mmol/l`, though per `name+unit` rules it was mapped to `Calcium [Mass/volume] in Serum or Plasma` with `low` certainty.


