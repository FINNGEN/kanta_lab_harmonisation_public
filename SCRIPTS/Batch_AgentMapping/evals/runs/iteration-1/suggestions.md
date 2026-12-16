# Suggestions of the models, iteration-1

The reflections each run wrote per group in steps 2 and 3. A point that comes back in many groups weighs more.

## gemini-2.5-pro

### 2_GuessLoincName

#### Group 1

This group concerned antibodies for Sjögren's syndrome (SS-A/Ro and SS-B/La). The Finnish names were quite specific, even differentiating Ro52 and Ro60 subcomponents.

The main ambiguity was distinguishing between quantitative (`[Units/volume]`) and qualitative (`[Presence]`) versions of the tests. The same base test code appeared in different rows with and without a unit. I handled this by deciding each row on its own evidence: a `u/ml` unit led to a `[Units/volume]` guess. For rows without a unit, the presence of `A` (Abnormal) flags in `test_outcome` without corresponding `L` or `H` flags suggested a qualitative or semi-quantitative result, making `[Presence]` the most likely property. 

A key gotcha was in rows 12 and 13. They lacked a unit but provided a numeric reference range (`[0,7]`). This strongly implies a quantitative test where values are compared against a cutoff, so I chose `[Units/volume]` despite the missing unit string. The parenthetical code abbreviations (`s-ssaab`) in these rows were also excellent confirmation of the analyte.

#### Group 5

This group contained variants of Chorionic Gonadotropin (hCG) and Ribonucleoprotein (RNP) antibodies. The hCG tests were relatively clear due to distinct Finnish names for 'free beta subunit' (`vapaa b-alayksikkö`), 'total' (`totaali`), and unspecified. The units `ug/l` and `u/l` mapped cleanly to `[Mass/volume]` and `[Units/volume]` respectively.

The main challenge was with the RNP antibody tests, which all lacked units and values. For these autoantibody tests, I defaulted the property to `[Arbitrary Concentration]`. This is a robust guess for a search query, as modern immunoassays often produce a quantitative index or U/mL value, and it's a better fit than `[Presence]` when no `-O` suffix is present. The single reference range `[,5]` for row 86 also supports a quantitative interpretation. The Finnish names were specific enough to distinguish between general `Ribonucleoprotein Ab`, `Nuclear ribonucleoprotein Ab` (`nukleaarinen`), and `Ribonucleoprotein 70kD Ab` (`70kdaantigeeni`), which I reflected in the component names.

#### Group 9

This group primarily consists of absolute and relative white blood cell counts. The main challenge was a systematic contradiction in local naming: several test codes combined the `L-` prefix (indicating a fraction of leukocytes) and a `%` unit with the word `absoluuttiset` (absolute). The unit, value distributions, and reference ranges consistently pointed to a relative count (percentage), so I prioritized that evidence over the misleading `absoluuttiset` in the name. This suggests a local convention where `L-` codes are used for differential counts, regardless of other text.

The group also contained specific neutrophil types: `liuskatumaiset` (segmented) and `sauvatumaiset` (band form), which I mapped to `Neutrophils.segmented` and `Neutrophils.band form` respectively. The `automaatio` qualifier was straightforward to map to `by Automated count`. For `erytroblastit`, I used the LOINC standard component `Nucleated erythrocytes`.

#### Group 13

This group was straightforward, as all test names unambiguously referred to albumin-corrected calcium (`kalsium, albumiinikorjattu`). The different system indicators in the names (`p-`, `s-`, `,plasma`) all correctly map to the general LOINC system `Serum or Plasma`, since this calculated test is not specific to either specimen type. The consistency of the unit (`mmol/l`), reference ranges, and value deciles across rows with data strongly confirmed the quantity as `[Moles/volume]`. Even for rows lacking units and values, the test name was specific enough to confidently infer the property. The note `(sis.p-alb)` in one name, meaning "includes P-Alb", is an interesting local annotation confirming that the albumin value needed for the calculation was also measured, but this doesn't alter the identity of the final calculated result.

#### Group 17

This group was entirely about C-reactive protein (CRP) and its variations. The main challenges were distinguishing between standard CRP, high-sensitivity CRP, and point-of-care (PoC) tests, and then determining the correct specimen system.

**Gotchas and Ambiguities:**
1.  **Implicit High Sensitivity:** Several rows (e.g., 362, 366) had names for standard CRP (`S-CRP`) but value distributions and reference ranges strongly suggested a high-sensitivity assay. I followed the instruction to prioritize the name over the values, mapping them to standard CRP. This is because a lab might use a sensitive assay to report a standard test, but the concept ordered is the standard one. This is a common real-world mapping problem.
2.  **Point-of-Care Specimen:** The terms `pika`, `pikatesti`, and `vieritutkimus` all indicate a rapid or point-of-care test. The specimen for these can be whole blood (from a fingerprick), plasma, or serum. I adopted a rule: if a specimen prefix (`P-`, `S-`) or explicit word (`veri`, `plasman`) was present, I used it. If not, I defaulted to `Blood`, as this is a very common specimen for PoC tests. Row 347 (`...pikatesti,veri`) supported this as a good default.
3.  **Ignoring Method Qualifiers:** For the rapid tests, I decided to omit a method like `by Rapid immunoassay` from the final name. While the Finnish code implies it, including it makes the search query more specific and might miss the more common, methodless LOINC term. I used the `pika` hint to decide on the *system* (Blood) rather than the method.
4.  **Weak Specimen Hints:** Names like `c-reaktiivinenproteiini(p-crp)` (row 343) contain a hint for `Plasma` inside parentheses. I treated this as a stronger hint than nothing, but weaker than a formal `P-` prefix. Consistency here is key.

#### Group 21

This group was quite consistent, revolving around calculated free testosterone. The Finnish word `laskettu` (calculated) was a clear signal for the `by calculation` method in LOINC. Minor typos and word spacing variations (`vapaalaskettu`, `testostoni`) were easy to resolve due to the high consistency within the group.

The key distinction was between absolute concentration (`pmol/l`) and percentage. For the percentage tests (`prosentti`), I mapped them to a LOINC ratio component, `Testosterone.free/Testosterone.total`, with a `[Molar ratio]` property, which is a common pattern for this type of calculation.

An interesting ambiguity was row 453, `testosteroni,vapaa,laskettu,herkkämenetelmä` (sensitive method). Since the result is calculated, the 'sensitivity' likely applies to one of the input measurements (e.g., total testosterone or SHBG), not the calculation itself. The LOINC name for the calculated result typically doesn't reflect the method of its inputs, so I opted for the standard `by calculation` name without a sensitivity qualifier. This highlights a limitation where nuances of underlying measurements might be lost when naming a calculated result.

#### Group 25

This group contained a good mix of straightforward chemistry, point-of-care tests, calculated results, and panels. 

A key challenge was interpreting qualifiers like `pikatesti` (rapid test), `vieritutkimus` (point-of-care test), and `päivystystutkimus` (emergency test). While these hint at the context or method, they don't always map cleanly to a specific part of a LOINC name. For search purposes, it's often better to omit a specific method like `by POC` unless it's strongly implied (e.g., a test strip), as this allows for matching against the more general, methodless term which is often the intended target.

Another point of ambiguity was the system for some tests. For example, `natrium, pikatesti, veri` (row 515) explicitly states `veri` (blood), so `in Blood` is the correct system to name. However, the values are typical for plasma/serum. This is common with point-of-care devices that measure in whole blood but report a plasma-equivalent value. Sticking to the stated system (`in Blood`) is the correct approach here, as the next step can evaluate the real LOINC concepts which may specify this nuance. Similarly, for a common analyte like Troponin T (row 536) with no system specified, guessing the most common system (`Serum or Plasma`) is a reasonable strategy.

The EKG tests (526, 527) were good examples of how to apply the panel naming convention. The `Pt-` prefix and descriptive name (`12 kytkentää`, `sisältäen tietokoneanalyysin`) clearly pointed to the `12 lead EKG panel` and `12 lead EKG with interpretation panel` concepts, respectively.

#### Group 29

This group was dominated by standard hematology components from a complete blood count (CBC). Most abbreviations (`eo`/`eos`, `mono`/`monos`, `mch`, `mchc`, `mcv`) were straightforward to interpret.

The main gotcha was that the same abbreviation (e.g., `eos`, `mono`) was used for both the relative count (`%`, mapping to a `[# Ratio]` property) and the absolute count (`e9/l`, mapping to a `[#/volume]` property). The provided `UNIT` was essential for distinguishing these, and when it was missing, the `value_deciles` or `reference_ranges` were critical for inferring the correct property.

The code `hbov` (row 648) was too ambiguous to guess. While `Hb` suggests hemoglobin, the `ov` part is unclear. It could be a typo for `HbF`, `HbV` (variant), or part of a code like `Hb-O-V` (qualitative free hemoglobin), but any guess would be highly speculative and likely to point the search in a completely wrong direction. This highlights a limit of the process: when a code is sufficiently garbled or obscure, even a mandate to guess is unhelpful.

The `mda5` code (row 654) for an autoantibody test lacked any explicit suffix like `-Ab` or `-O`, but the nature of the analyte and the `N` outcome flags strongly suggested a qualitative antibody test. This shows that context about the analyte itself is sometimes needed to supplement the code structure.

#### Group 33

This group was mostly straightforward chemistry, but highlighted several areas for improvement.

1.  **Suffix Decoder Errors**: The suffix decoder consistently misinterpreted `-Na` (Sodium) as `-Nh` (`Native preparation`). This suggests the decoder logic is too aggressive and should not be trusted when the suffix matches a common analyte abbreviation.
2.  **Non-Standard Prefixes**: Codes like `ab-`, `cb-`, `ap-`, and `vp-` require interpretation. `a` for arterial, `c` for capillary, and `v` for venous are reasonable assumptions. For `ap-` and `cp-`, I interpreted them as Arterial Plasma and Capillary Plasma, respectively. `vp-` is likely just Venous Plasma, which is the default for `P-`, so I mapped it to the standard `Plasma` system.
3.  **Panel Identification**: The code `p-nak` is a clear panel, combining analytes `Na` and `K`. Identifying this requires parsing the test name for multiple analyte abbreviations. The lack of unit and value data further supports the panel interpretation. A dedicated pattern for combined analytes would be valuable.
4.  **Implicit System**: The code `crp,tk` lacked a system prefix. In such cases, the most clinically common system (Serum or Plasma for CRP) is the best guess. Documenting these common defaults would improve consistency.
5.  **Data Cleaning**: Noise characters like the trailing `.` and `:` in `p-na.` and `p-na:` should be stripped during a pre-processing step to simplify mapping logic.

#### Group 37

This group was relatively straightforward as it was dominated by pH measurements in various blood specimen types. The Finnish prefixes (`aB-`, `vB-`, `cB-`, `mB-`, `zB-`, `ua-`, `uv-`) were highly informative and mapped directly to specific LOINC systems like `Arterial blood`, `Venous blood`, `Capillary blood`, `Mixed venous blood`, `Central venous blood`, and `Umbilical artery/vein blood`. The `prefix_meaning` column was particularly helpful for confirming less common prefixes like `mB-` and `zB-`.

The analyte abbreviations (`ph`, `pb`, `pi`) were also unambiguous. The provided values and reference ranges were crucial for confirming the interpretations, such as distinguishing the pH levels characteristic of different blood sources (e.g., arterial vs. venous vs. umbilical). A minor data quality issue was observed in row 930, where the unit was `form`, but the values clearly indicated it was a pH measurement, making the correction easy. For rows without units, the context from sibling rows and standard clinical practice (e.g., using `[Moles/time]` for a 24-hour urine collection) allowed for confident guessing.

#### Group 41

This group highlighted a common ambiguity in Finnish laboratory codes: the use of the `L-` (Leukocyte) prefix for differential counts. Codes like `L-Ly` and `B-Ly` refer to the same clinical measurement (lymphocyte count in blood), but are distinguished locally. I interpreted `B-Ly %` and `L-Ly %` as the same LOINC concept: `Lymphocytes/Leukocytes in Blood`, and `B-Ly E9/l` and `L-Ly E9/l` as `Lymphocytes [#/volume] in Blood`. The local convention seems to use `L-` for relative counts and `B-` for absolute counts, but this is not consistently applied, as `B-Ly %` also exists. A rule for resolving this prefix ambiguity would be beneficial.

The code `B-La` for Erythrocyte Sedimentation Rate ("Lasko") was clear due to the unit `mm/h` and the LongName. Similarly, `Lzm` for Lysozyme was straightforward, with prefixes like `Li-`, `Pf-`, and `S-` correctly identifying the specimen.

For `Li-Ly %` (Lymphocytes in CSF), I inferred the denominator to be 'Nucleated cells', as is standard for CSF differentials, resulting in the LOINC component `Lymphocytes/Nucleated cells`. This required specific domain knowledge beyond just parsing the code.

#### Group 45

This group contained many serology and endocrinology tests. A primary challenge was differentiating between screening tests (often qualitative, `[Presence]`) and quantitative follow-ups (e.g., titer, concentration) when units were missing. For `S-ANA` (row 1187), the high volume (74% share) and lack of unit strongly suggested it was the initial screen, leading me to guess `[Presence]`, whereas the `titre` unit for row 1186 was definitive. A similar logic was applied to `S-TPHA`.

A key gotcha was the abbreviation `S-AST` (Antistreptolysin), which could be confused with the liver enzyme AST (ASAT). The Finnish `LongName` was essential for correct identification. Another was `S-fPSA`, where the 'f' denotes 'free' rather than 'fasting', changing the LOINC component to `Prostate specific Ag.free`.

Row 1207 (`S-PSA` in `mg/l`) highlights a likely data quality issue. The `mg/l` unit is 1000 times larger than the standard `ug/l` and would lead to physiologically implausible values given the reference range. I mapped it to `[Mass/volume]`, which is technically correct, but the next mapping step must be cautious not to confuse it with the standard concentration test.

Finally, the distinction between prefixes like `S-`, `P-`, and `fS-` generally collapses into `Serum or Plasma` in the LOINC name, as fasting is a pre-analytic condition and most assays work on both specimen types. My guesses reflect this common LOINC practice.

#### Group 49

This group was characterized by a mix of well-known tests and a few ambiguous local codes. The thyroid hormone tests (`T3-v`, `T4-v`) were straightforward, with `P` and `S` prefixes clearly indicating Plasma or Serum. The `sLDL` codes were readily interpreted as Small Dense LDL cholesterol, supported by the `mmol/l` unit and typical reference ranges.

The main ambiguities were:
1.  `jo-1-ib` (row 1297): The `-ib` suffix is not standard. I assumed it was a qualitative test like the other `jo-1` entries and did not guess a specific method like immunoblot to keep the search broad.
2.  `s-dt4v` and `s-t4-vd` (rows 1309, 1330, 1331): The non-standard `d` prefix/suffix was challenging. I interpreted it as 'dialysis', a known reference method for free hormone measurement, which felt like a reasonable and specific guess that could be confirmed or denied by the search results.
3.  `s-suoli` (row 1325): 'suoli' means intestine. Combined with the `U/L` unit, I had to infer the analyte. I guessed 'Alkaline phosphatase.intestinal', which is a plausible intestinal enzyme marker in serum. This is a case where a guess is much better than leaving it blank, as it directs the search to a relevant area.
4.  `sy-väri` (row 1333): This was a simple observation test, `Color in Synovial fluid`, where the Finnish name was very descriptive.

#### Group 53

This group was predominantly about glucose measurement in various specimens and under different conditions (fasting, glucose tolerance test, self-monitoring). The Finnish prefixes (`b-`, `p-`, `s-`, `fS-`, `cB-`, `vB-`, etc.) and timing indicators (`120m`, `1h`) were quite clear and mapped well to LOINC's system and challenge/timing conventions.

**Gotchas and Ambiguities:**
*   **`oma-gluk` (Self-monitored glucose):** I interpreted 'oma' (own/self) as self-monitoring, which implies a point-of-care device. I added `by Glucose meter` to the name. The code `p-omagluk` was contradictory, as self-monitoring is typically done on whole capillary blood, not plasma. I stuck to the `p-` prefix meaning 'Plasma' but noted the oddity.
*   **`pika-gluk` (Quick glucose):** Similar to `oma-gluk`, I interpreted 'pika' (quick) as a point-of-care test and added `by Glucose meter`.
*   **`u-gluk` (Urine glucose):** The row with deciles `[0, 0, 0, 0, 0, 1, 2, 3, 4]` (row 1480) was ambiguous. This pattern strongly suggests semi-quantitative results from a urine dipstick, often reported as `neg, +, ++, +++, ++++`. I mapped this to `Glucose [Presence] in Urine by Test strip`, as `[Presence]` covers both qualitative and semi-quantitative reporting and is a good search query for this type of test.
*   **Ambiguous prefixes/suffixes:** `ap-gluk` (row 1456) prefix is non-standard; I guessed it meant Arterial Plasma. `cb-glukr` (row 1461) suffix '-r' was unclear; I ignored it and mapped it as a standard capillary glucose.

**Process Improvement:**
*   Having a dictionary of common non-standard local abbreviations (like `oma` for self-monitoring and `pika` for quick/POC) would be very helpful. This would make interpretations less of a guess.
*   For tests with challenge timing (e.g., GTT), the name I generated (`--2 hours post dose glucose`) is generic. If the national coding system implies a specific dose (e.g., 75g), having access to that information would allow for a more precise LOINC name guess (e.g., `--2 hours post 75 g glucose PO`).

#### Group 57

This group was almost entirely focused on glucose measurements, primarily related to glucose tolerance tests (GTT). The key to mapping these was correctly interpreting the timing suffixes (`0h`, `1h`, `2h`, `120`, `2t`) and challenge indicators (`r`).

The main gotchas were:

1.  **Differentiating challenge samples from random/fasting samples:** Suffixes like `/1h`, `r2h` clearly indicate a post-dose sample, which maps to a LOINC name with a `--<time> post dose glucose` challenge. Suffixes like `/pik`, `poc`, `,tk`, or `hoi` lack this timing and represent a simple point-in-time glucose measurement.
2.  **Identifying the panel:** The `Pt-` prefix on `pt-glukr2h` (row 1606) was a crucial clue that this was not a single measurement but an orderable panel for the entire GTT procedure. The 100% missing values for this row supported this interpretation. The correct mapping was to a `... panel` concept, not a single analyte measurement.
3.  **Handling ambiguous prefixes:** The `fP-` prefix (Fasting Plasma) on a 2-hour post-dose sample (`fp-gluk-2h`, row 1575) is confusing. I interpreted this as referring to the patient's state at the start of the GTT protocol, not the state of the 2h sample itself. Therefore, I mapped it as a standard 2-hour challenge test.

Following the instruction to stick to the specific specimen type in the code (e.g., `P-` -> Plasma, `S-` -> Serum) rather than defaulting to `Serum or Plasma` was helpful, especially for GTTs where protocols can be specific.

#### Group 61

This group of autoantibody tests demonstrates several common challenges. The high proportion of records missing numeric values and units makes property assignment difficult. However, for several rows (e.g., 1692, 1696, 1698), the presence of a reference range like `AF[0,7]` was crucial evidence that the test was quantitative, allowing the inference of a property like `[Units/volume]` even without explicit units or values. The grouping by string similarity was helpful; for instance, seeing `s-rnp70-ab` clarified that the more ambiguous `s-rnp70` was also an antibody test. A recurring issue was the presence of unclear suffixes like `-bi`, `-bl`, and `-b` (e.g., `s-rnpabbi`). These might indicate a specific method like immunoblot, but without a definitive key, I chose to omit the method to create a broader, safer search query. A dictionary of common local suffixes would be a valuable asset for future mapping.

#### Group 65

This group was composed entirely of cerebrospinal fluid (`li-`) tests, which made the system straightforward (`Cerebral spinal fluid`). The main challenges were interpreting non-standard abbreviations and deciding on properties for tests without units.

- **Ambiguous Abbreviations**: `li-cnab` for 'Neuronal antibodies' was a good example where the `LongName` was crucial. Without it, the `cn` part would have been guesswork. I opted for a panel name as this is common for broad antibody screens.
- **Tube-specific tests**: The codes `li-eryt-1` and `li-eryt-3` clearly pointed to tube-specific erythrocyte counts in CSF, used to distinguish traumatic taps from hemorrhage. It was good to see that LOINC has specific concepts for these (`...from Tube 1`, `...from Tube 3`), which I used.
- **Ratio vs. Index**: The code `li-/s-alb` clearly indicates a ratio between CSF (`li-`) and serum (`s-`). This maps well to the LOINC concept for Albumin Index. In contrast, `li-igg/alb` only has the `li-` prefix, suggesting a ratio of two components within CSF, not an index against serum. I named it accordingly.
- **Defaulting Properties**: For the many antibody tests (`-ab` suffix) with no unit or value data, defaulting to `[Presence]` is a reasonable strategy for generating a useful search query. For quantitative tests like `li-borrabg` where a sibling row had a unit (`au/ml`), I applied that property (`[Units/volume]`) to the row without a unit, assuming they represent the same underlying test, which is a common scenario in this data.

#### Group 69

This group primarily consisted of serological tests for antibodies and antigens. The abbreviations were mostly decipherable:

*   `ASCA` for Anti-Saccharomyces cerevisiae antibodies (markers for Crohn's disease), with `A` for IgA and `G` for IgG.
*   `AS...` codes for various `Aspergillus` species (`fum` for fumigatus, `ver` for versicolor), with `E` for IgE and `G` for IgG, or `Ag` for antigen.
*   `SCC-AG` for Squamous Cell Carcinoma Antigen was clear, especially with the `LongName` confirmation.

The main ambiguities arose from codes like `s-statabg` and `s-stchabe`. For `s-statabg`, `stat` is not a common microbiological abbreviation; I guessed `STAT protein`, an immunological target, but it's a very low-confidence guess. For `s-stchabe`, `Stachybotrys chartarum` seems a plausible allergen for an IgE test. For rows without units or values, I defaulted to the most basic property (`[Presence]`) or the property from a well-defined sibling row, which is the correct strategy for generating a broad but targeted search query.

#### Group 73

This group was dominated by serology tests for various infectious agents and autoimmune conditions. The Finnish abbreviations (`-ab`, `-abg`, `-abm`, `-ag`) were generally consistent and easy to interpret.

The primary ambiguity arose from test codes appearing both with and without quantitative information (e.g., `s-ebvabm` with `u/ml` vs. no unit). My approach was to generate a quantitative name (`[Units/volume]`) for the row with data and a qualitative one (`[Presence]`) for the row without. This acknowledges that the latter might be a qualitative screen or simply have poor data quality, and provides distinct search queries for the next step.

Several codes were highly ambiguous (`s-pavaabe`, `s-pebrabe`, `s-pespabg`). Without a `LongName`, I made educated guesses based on common pathogens (Parvovirus, Pertussis, Yersinia) to generate a plausible search query rather than leaving the name blank. These are low-confidence but provide a starting point.

Translating the `LongName` was critical, such as 'Langerhansin saareke' to 'Islet cell' and 'Pemfigoidi, BP180-antigeeni' to 'Bullous pemphigoid Ag (BP180)'. The granularity in EBV testing (general, VCA, nuclear antigen) was well-represented in the Finnish codes and I tried to capture this in the LOINC component names. For the tissue culture (`ts-hepyvi`), specifying the method (`by Organism specific culture`) was important for a correct LOINC representation.

#### Group 77

This group consisted entirely of infectious disease serology. The Finnish abbreviations (`-ab`, `-abg`, `-abm`, `-ag`) were clear and consistent.

**Gotchas and Ambiguities**

*   **Qualitative vs. Quantitative:** For many rows with `evidence_level: name`, the key decision was whether to use `[Presence]` or a quantitative property. Given these are screening tests, `[Presence]` is the safest and most common default. The presence of `A` (Abnormal) flags in the `test_outcome` column supported this choice, but its absence (e.g., for `s-havabm`) was potentially misleading, likely due to data incompleteness.
*   **Inferred Ratios:** For rows `s-hivab` and `s-hsvabm`, there were numeric values but no unit. The values' distribution (low numbers clustered around 1.0) strongly suggested an index or Signal-to-Cutoff ratio from an immunoassay. I mapped this to the `[Ratio]` property, which is an inference but a well-supported one in this context.
*   **Point-of-Care (`vt-`) Tests:** The `vt-` prefix (vieritesti) clearly indicates a point-of-care test. I interpreted this by changing the LOINC system from `Serum` (used for `s-` tests) to `Blood`, as POC tests commonly use whole blood from a fingerstick. This distinction is crucial for correct mapping.

**Process Improvements**

*   It would be helpful to include the `test_outcome` data in the `evidence_level` categorization. Knowing if a test has only `A` flags versus `L`/`H` flags is a strong hint about its scale (Qualitative/Ordinal vs. Quantitative) and would reduce ambiguity.

#### Group 81

This group was dominated by blood gas related analytes. The key challenges were:

1.  **Distinguishing O2 saturation from O2 content**: The test names (`-o2sat` vs. `-o2-sis` or `-o2-vol`) were clear, but the provided `UNIT` of `%` was used for both. The `value_deciles` and `reference_ranges` were essential for telling them apart. Saturation values cluster in the high 90s for arterial blood, while content values (in vol %) are much lower, around 15-20. This distinction was critical.
2.  **Identifying panels**: Codes like `-he-tase` (acid-base balance) and `-vekaas` (blood gas analysis) were clearly panels, which was confirmed by their `LongName` where available and their 100% `value_missing_p`. The panel naming convention (`<Name> panel - <System>`) was applied.
3.  **Handling specimen types**: The prefixes `aB-` (arterial), `vB-` (venous), `cB-` (capillary), and `zB-` (central) were consistent and required creating specific names for each system (e.g., `in Arterial blood`, `in Venous blood`). The `zB-` prefix for Central Venous blood was not in the provided documentation but is a standard abbreviation that could be inferred.
4.  **Contradiction between name and unit**: For `b-eosabs` (row 2239), the name suggested an absolute count, but the unit (`%`) and value distribution pointed to a percentage (differential) count. The quantitative evidence was stronger, so I named it as a ratio (`Eosinophils/Leukocytes`). This highlights the importance of using all available evidence and prioritizing quantitative data over potentially misleading abbreviations.

#### Group 85

This group was dominated by molecular genetics and hematology tests, many of which had clear Finnish long names that made interpretation straightforward. The prefixes `B-`, `Bm-`, and `Ts-` were consistently used for Blood, Bone marrow, and Tissue, respectively, which was very helpful.

Several gotchas and ambiguities were present:
1.  **Vague Codes**: `b-fuus-mr` (row 2400) is a prime example of a code that is too generic, only indicating a 'fusion' test in blood. I had to create a very generic LOINC name guess. Similarly, `bm-mm-ift` (row 2416) required interpreting `mm` as 'multiple myeloma' and `ift` as 'immunofluorescence' to guess a plausible panel.
2.  **Panel vs. Single Test**: For `bm-mggfe` (row 2415), the `LongName` clearly indicated two separate stains (MGG and iron), justifying a panel name. For procedural codes like `bm-aspir` (row 2409), guessing a panel name (`... evaluation panel`) felt like the best fit for an orderable that isn't a single analyte measurement.
3.  **Specific vs. General Components**: For genetic tests like Factor V (`b-fv-d`), I targeted the specific and most common mutation (`F5 gene.p.R506Q`). For others like hemochromatosis (`b-hemok-d`) where multiple mutations are typically screened, I used a more general name (`HFE gene mutations found [Identifier]`). This distinction is crucial for accurate mapping.
4.  **Property for qPCR**: The `-qr` suffix and `(kvant)` in the `LongName` consistently point to quantitative PCR. The standard LOINC property for this is a ratio (e.g., `[Ratio]`, `[# Ratio]`), as results are normalized to a housekeeping gene. I used `[Ratio]` as a safe and common choice.

#### Group 89

This group was dominated by nucleic acid amplification tests (NAAT) for various pathogens. The `-nho` suffix consistently indicated a nucleic acid test, and the provided `LongName` values often confirmed the target and qualitative nature (`kval`).

**Gotchas and Ambiguities:**
*   The leading hyphen in codes like `-baktnho` signified an unspecified specimen, which was handled by using the generic `Specimen` system in the LOINC name.
*   The code `ab-vkteho` was an outlier. Recognizing `ab-` as arterial blood and `VKT` as the common Finnish abbreviation for `Verikaasututkimus` (blood gas analysis) was key to identifying it as a panel.
*   Codes like `-koronho` were for a group of viruses (non-SARS-CoV-2 coronaviruses). Naming this with a broad term like `Coronavirus RNA...` provides a good search query that will retrieve the specific component concepts (like 229E, NL63) for the subsequent selection step.
*   For precision, distinguishing between DNA and RNA targets was necessary, which required external biological knowledge. Adding a field for target molecule type (DNA/RNA) would streamline this.

**Process Improvements:**
*   A curated dictionary of common Finnish clinical abbreviations (e.g., VKT, PVK, TVK) would be immensely valuable for deciphering codes that don't follow the standard `<system>-<analyte>` format.

#### Group 93

This group was straightforward, consisting entirely of nucleic acid tests for viruses (HHV-6 and HIV-1). The Finnish `nh` suffix (nukleiinihappo) and the `(kvant)`/`(kval)` qualifiers in the `LongName` were clear indicators for component, method, and property.

- **Component Naming**: I specified the analyte as `Human herpesvirus 6 DNA` and `HIV 1 RNA` respectively, based on the `nh` suffix and the virus type. This is more specific than just naming the virus and should lead to better search results.
- **Ambiguous System**: Row 2554 (`-hhv6nh`) had no system prefix. I opted to use `in Specimen` as a placeholder to create a syntactically valid LOINC name. This is a compromise; LOINC itself rarely uses "Specimen" but for a search query, it preserves the structure better than omitting the system part entirely.
- **Qualitative vs. Quantitative**: The distinction between quantitative (`kvant`) and qualitative (`kval`, `-O` suffix) was clear. Row 2557 (`li-hhv6nho`) was correctly identified as qualitative (`[Presence]`) while the others were quantitative (`[#/volume]`).
- **Property for Viral Loads**: For the quantitative tests without units, I defaulted to `[#/volume]`, which is a common property for viral load copy numbers. This seemed a safer and more general choice than `[Units/volume]` which implies International Units.

#### Group 97

This group was dominated by variations of testosterone tests, providing a good case study in parsing complex abbreviations. The suffixes `-v` (vapaa, free), `-l` (laskettu, calculated), and abbreviations like `ms` (mass spectrometry) and `hs` (high sensitivity) were crucial. Combining them, like in `s-tesmsvl` (Testosterone, MS, free, calculated?), required making an educated guess about which concepts can be combined (e.g., free testosterone measured by MS). The presence of a confirming `LongName` for `s-testovl` as "Testosteroni, vapaa, laskettu" was extremely valuable and validated the interpretation of `vl`. Without it, `vl` could easily be dismissed as a typo. The code `s-psatot+v` was a clear example of a panel request, where the `+` sign is a strong indicator. In contrast, `s-psa/oma` was ambiguous; interpreting `/oma` as a typo for 'total' was a judgment call based on the value ranges, but it carries uncertainty.

#### Group 102

This group was highly uniform, consisting entirely of specific IgE antibody tests for various allergens. The naming convention `s-<allergen>e` was consistent, where `s-` denotes Serum and `-e` implies IgE, which was often confirmed by the `LongName` (`IgE-vasta-aineet`). The standard LOINC pattern `Allergen.immunoglobulin E [Units/volume] in Serum` fit all rows.

The main challenge was decoding the truncated or misspelled Finnish allergen names in the `TEST_NAME` when a `LongName` was absent. Examples include `s-aukusie` (guessed as sunflower), `s-kanalie` (chicken meat), `s-karmpue` (cranberry), and `s-pinsiee` (spinach). These are educated guesses based on common allergens and phonetic similarity. For `s-nkaseie` (row 2834), the `LongName` was critical in identifying the specific allergen component `nBos d 8`.

For rows without an explicit unit, I consistently inferred the property `[Units/volume]`. This is justified by the universal use of `u/ml` in sibling rows with units, the presence of `A`/`H` flags indicating a quantitative scale, and the fact that this is the standard property for quantitative specific IgE tests. This approach follows the instruction to provide a best guess for the search query rather than leaving the property undefined.

#### Group 106

This group contained several common chemistry and allergy tests. A key challenge was interpreting underspecified or slightly misspelled local codes. For example, `maito` (milk) required inferring it was a serum IgE test based on context from other, more complete codes in the group (`s-maitoe`). Similarly, `s-caspähe` (cashew nut IgE) required recognizing the misspelling of 'pähkinä'.

Another point of ambiguity was `s-gamma`, which could mean total gamma globulins or just Immunoglobulin G. The provided values and reference range strongly pointed towards IgG, which I chose. For `s-parprot` (paraprotein), the absence of any quantitative information led me to guess an identification test, using the LOINC-preferred term 'M-protein' and the typical method, electrophoresis.

Finally, for many serum/plasma tests like Iron and Haptoglobin, I defaulted to the LOINC convention of using `Serum or Plasma` as the system, even when the Finnish code specified one or the other. This practice improves search recall, as LOINC often doesn't distinguish between the two for these analytes.

#### Group 110

This group consisted almost entirely of therapeutic drug monitoring (TDM) tests and a few specific antibody/allergen tests. The abbreviations were generally clear and followed standard patterns (`s-` for serum, drug name abbreviation).

One significant ambiguity was `s-krtiin` (row 3029), which has the Finnish `LongName` for Creatine (`Kreatiini`), but the value distribution and reference ranges are classic for *Creatinine* (`Kreatiniini`). Per instructions, I mapped to what the name says (Creatine), but this is a likely data error where the name and measurement are mismatched. A more advanced system could flag such discrepancies between name and value ranges for manual review.

Several drugs appeared in different units (`nmol/l` vs `umol/l`, `nmol/l` vs `ug/l`), correctly resulting in different LOINC properties (`[Moles/volume]`, `[Mass/volume]`). The presence of both forms is useful for cross-validation.

Rows with identical test codes but missing units (`s-digoks`, `s-nortrip`, etc.) could be confidently assigned a property by looking at the reference ranges, which often matched one of the explicitly-united rows. This reinforces the value of including reference range data.

The allergen test for Timothy grass (`s-timotee`, `timotei`) was a good example of needing to know the standard LOINC component name (`Phleum pratense IgE Ab`) which is not directly derivable from the Finnish common name.

#### Group 114

This group contained a mix of standard laboratory tests, point-of-care tests, calculated values, and one imaging measurement. The Finnish abbreviations were mostly clear.

- **Ambiguity in System:** For `epiteelit` (row 3132), the specimen was not specified in the code. I inferred `Urine` because it's the most common system for this test and a sibling code `u-epiteelit` confirmed it. This assumption is a potential source of error, but necessary for creating a useful search query.

- **Panel vs. Single Test:** The code `ruokafx5` (row 3139) for a food allergen mix required a decision on whether to name it as a panel or a single analyte. Since `fx5` is a screening test that produces a single result for the mix, I opted for a single analyte name (`Food allergen mix fx5...`) rather than a panel name (`Food allergen panel...`). This level of specificity is important for correct mapping.

- **Method Specificity:** Codes like `crp-pikatesti` (rapid test) and `inrvieritesti` (point-of-care test) explicitly state a method. I included `by Point of care` for the INR test, but omitted a specific method for CRP to generate a broader search query (`...in Serum or Plasma or Blood`), as

#### Group 118

This group was straightforward, primarily involving HDL and LDL cholesterol tests. The Finnish abbreviations (`kol-hdl`, `kol-ldl`) were consistent and easily translated.

There were two notable gotchas. First, for row 3279 (`fp-kol-ind`), the unit was given as `mmol/l` but the name's `-ind` suffix and the value distribution pointed to a unitless ratio (Total Cholesterol/HDL). I trusted the name and values over the unit, which was likely a data entry error. This highlights the importance of using all available evidence. Second, row 3288 (`hdl-kol/kol-suhde`) explicitly named the ratio as `HDL-cholesterol / cholesterol-ratio`, which was correctly interpreted as `Cholesterol.HDL/Cholesterol.total`.

Data quality issues were apparent, especially in the `reference_ranges` column (e.g., row 3283), which contained nonsensically high upper bounds. This reinforces the decision to prioritize value deciles over reference ranges when they conflict.

My consistent use of `Serum or Plasma` for all `S-`, `P-`, `fS-`, and `fP-` prefixed tests is a deliberate choice to align with LOINC's common practice for general chemistry tests, maximizing the likelihood of a correct search match.

#### Group 122

This group was centered around Albumin and Aldosterone, with a few Clostridium difficile and one Aldolase test. The main challenge was interpreting local, non-standard prefixes and suffixes.

*   **Ambiguous Prefixes/Suffixes**: The codes `s-aaldos` (row 3408), `s-valdos` (row 3426), and `u-alb-lb` (row 3427) contained prefixes/suffixes (`a-`, `v-`, `-lb`) with no clear meaning. The associated value distributions were key. The extremely high values for `s-valdos` suggest a different analyte, a severe unit error, or a specific challenge test, but without more information, I had to default to the base analyte name `Aldosterone`. Similarly, the high values for `s-aaldos` compared to baseline `s-aldos` point to a stimulation test, but which one is unclear.
*   **Conflicting Evidence**: For `s-alb/li` (row 3410), the code strongly suggests a Serum/CSF ratio (the Albumin Index), but the recorded unit (`g/l`) is a concentration. I trusted the more specific test code over the often-erroneous unit field and named it as a ratio, which is a common clinical test.
*   **Implied Method**: For the qualitative urine albumin (`u-alb-o`, rows 3431-3432), the `-O` suffix and context imply a dipstick test. I chose to add `by Test strip` to the LOINC name to create a more specific and likely correct search query.
*   **Distinguishing Systems**: I carefully distinguished between `Serum`, `Plasma`, and the more general `Serum or Plasma` based on the presence of specific prefixes (`S-`, `P-`) versus a generic name (`album`). This precision should improve search results, as LOINC has distinct concepts for these systems for some analytes like Aldosterone.

#### Group 126

This group consists almost entirely of components from a differential blood count, making it quite straightforward. The key was to distinguish between absolute counts (`B-Eosin` in `e9/l`, which is a `[#/volume]` property) and relative counts (`L-Eosin` or `eosin` in `%`, which is a `[# Ratio]` property, best represented as a ratio component like `Eosinophils/Leukocytes`).

Gotchas and ambiguities included:
*   **Unclear suffixes:** Codes like `l-eos-hy` and `l-eos-kd` had suffixes that aren't standard and whose meaning is unknown. The correct strategy was to ignore them and map to the base test, as they are likely local instrument identifiers without a distinct clinical meaning that would warrant a separate LOINC code.
*   **Posture suffix:** The `-M` suffix (`makuulla` = supine) on `l-eos-m` was a specific piece of information. I translated this into a LOINC challenge phrase, `--supine`. This is a specific guess, but it's the most accurate representation of the data provided. If no such LOINC term exists, a search for this name would still likely return the base term, which is an acceptable fallback.
*   **Instrument-based name:** `i-statna` is clearly `i-STAT Sodium`. I correctly interpreted this as a standard Sodium test, guessing the system as `Blood` because i-STAT is a point-of-care device that typically uses whole blood.
*   **Body fluid denominator:** For `pf-eosinof` (Eosinophils in Pleural Fluid), I correctly inferred that the denominator for a percentage count in a body fluid is `Nucleated cells`, not `Leukocytes` as it would be for blood.

#### Group 130

This group was dominated by hematology differential counts (monocytes, myelocytes, promyelocytes) and myoglobin tests. The main challenge was distinguishing between the relative count (percentage, fraction) and the absolute count (`e9/l`). The `UNIT` and `value_deciles` were crucial for this. For cell fractions in `%`, I used the `Component.Child/Component.Parent` format (e.g., `Monocytes/Leukocytes`), which is standard LOINC practice and implies a number ratio. For absolute counts, `[#/volume]` was the clear choice.

There were several interesting cases:
1.  **System prefixes**: The distinction between `B-` (Blood) and `L-` (Leukocyte) for the same underlying tests (e.g., `B-MONO` vs `L-MONO`) was noteworthy. Functionally, they map to the same LOINC concepts, as a monocyte count is always either an absolute count in blood or a fraction of leukocytes in blood. I treated `L-` as a signal for a differential count but mapped both prefixes to the `Blood` system.
2.  **Body fluids**: For differential counts in CSF (`Li-`), Pleural fluid (`Pf-`), and Synovial fluid (`Sy-`), the correct LOINC denominator is `Nucleated cells`, not `Leukocytes`. I applied this distinction.
3.  **Ambiguous/Local Suffixes**: Suffixes like `-m` (supine), `-hy`, and `-kd` appear to be local conventions for sample collection circumstances or instrument flags. The correct approach is to ignore these for mapping to the core LOINC concept, as LOINC generally doesn't encode these routine variations in the primary term name.
4.  **Truncated/Garbled Codes**: `xxmono` and `-mono` lacked a system prefix. I used the reference ranges and common use to infer the system was `Blood`.

#### Group 134

This group demonstrated the importance of distinguishing between total protein and protein in different body fluids. I used `Protein.total` for serum (`S-prot`) as this is the standard LOINC component, while for other fluids like CSF or urine, `Protein` is sufficient. The various prefixes (`As-`, `Li-`, `Pf-`, `Sy-`, etc.) mapped well to LOINC systems, highlighting the structured nature of the Finnish codes. The `-fr` suffix for 'fractions' correctly indicated a panel, which requires a different naming pattern. A key ambiguity was `cU-prot` (collected urine protein) with a unit of `g`. I mapped this to a `[Mass]` property, which is a direct interpretation of the unit, though a rate (`[Mass/time]`) is what's clinically intended. Finally, for the qualitative `u-prot-o`, adding `by Test strip` to the name is a reasonable assumption that significantly improves search targeting for this common screening test.

#### Group 138

This group was centered on the analyte Urate (Uric acid), Finnish `uraatti`. The mapping was generally straightforward.

A key challenge was incorrect units. Rows 3912 (`P-Uraat`) and 3916 (`S-Uraat`) were labeled with `mmol/l` but had value deciles and reference ranges clearly in the `umol/l` magnitude (hundreds). Having the value distributions was crucial for correcting this and choosing the right property, `[Moles/volume]`. Without values, I would have had to trust the unit, leading to an incorrect interpretation.

The code `p-rasuraat` (row 3911) was ambiguous. `ras-` could be a typo, or refer to a drug like Rasburicase, which would imply a post-dose timing challenge. Without further evidence, I treated it as a typo for `p-uraat`, but this highlights how local or non-standard abbreviations can create uncertainty.

For all serum (`S-`), plasma (`P-`), and unspecified (`uraatti`) blood-based tests, I consistently guessed `Urate [Moles/volume] in Serum or Plasma`. This is a standard LOINC practice for analytes like urate where the difference between serum and plasma is clinically insignificant, and it provides a robust search query that is likely to match the canonical term.

#### Group 142

This group predominantly featured urine albumin/creatinine and protein/creatinine ratios. A key ambiguity was the use of two different units, `mg/mmol` and `g/mol`, for what should be the same measurement. The conversion factor between these is 1 (`1 mg/mmol = 1 g/mol`). However, the value distributions and reference ranges were not always identical, suggesting either data quality issues, different patient populations being tested under each unit, or that `g/mol` is sometimes used colloquially where `mg/mmol` is meant. Since the dimensional property for LOINC is the same (`[Mass/moles]`), I mapped them identically. The `nU-` prefix (night/morning urine) was mapped to the general `in Urine` system, as LOINC doesn't typically distinguish first-morning from random spot urine for this specific test.

Several codes (`u-cakre`, `u-nakre`, `u-pikre`) lacked units, forcing an inference of the property based on common clinical practice (`[Mass/moles]` or `[Molar ratio]`). `U-makrof` was clearly a microscopy count, and `U-sakkaa` (urine sediment) was interpreted as an order for a panel, not a single result.

#### Group 146

This group demonstrated several types of data contradictions that require careful weighing of evidence. 

- **Name vs. Values**: Row 4152 (`u-keto-de`) had a name suggesting ketones, but the `value_deciles` clearly represented collection duration in minutes (e.g., values around 1400). I prioritized the values, mapping the concept to `Collection duration`, assuming the test code was repurposed or misused.
- **Suffix vs. Values**: Row 4161 (`u-suhti-o`) had a `-o` suffix (qualitative/semi-quantitative) and N/A flags, but the values were clearly quantitative specific gravity readings. I again prioritized the numerical data, mapping it as a quantitative test. This suggests local coding conventions can be inconsistent.
- **Panel vs. Single Value**: Row 4166 (`u-tutk-1`) had a `LongName` indicating a urinalysis panel (`Virtsatutkimus 1`), but also had associated numeric values. I mapped it as a panel, which is its primary purpose, treating the stray values as a data quality issue (e.g., a single result filed under the panel order code).
- **Metadata vs. Analysis**: The `cu-kesto` rows (4149, 4150) were good examples of codes that don't measure an analyte but rather a property of the collection process. Recognizing these as `Collection duration` is crucial.
- **Minor Typos**: The presence of `u-keto-o.` and `u-suhti.` highlights the need to be tolerant of minor string variations.

#### Group 150

This group was almost entirely microbiology cultures (`viljely` suffix). A major challenge was the prevalence of codes starting with a hyphen (e.g., `-activi`), indicating an unspecified specimen. For these, I created generic names using `in Unspecified specimen`, which is the correct action given the limited data but highlights a systematic ambiguity. 

One gotcha was `tbevi` (row 4257), which could be misread as 'Tick-Borne Encephalitis virus culture'. The provided `LongName` ("Mycobacterium, erikoisviljely") was crucial in correctly identifying it as a Mycobacterium culture. Another challenge was composite codes like `-tbvrvi` (stain and culture), which I interpreted as panels ordering both tests. I named these as panels (e.g., `Mycobacterium tuberculosis stain and culture panel - Sputum`), which should effectively guide the search towards the correct concepts. The `gfr-e-epi` code was highly specific, and correctly interpreting `e` as 'estimated' and `epi` as the 'CKD-EPI' formula was key to forming a precise LOINC name.

#### Group 154

This group was dominated by point-of-care (`pika`) tests. The main challenge was interpreting this suffix. For most chemistry and hematology tests, `pika` implies a point-of-care device but doesn't map to a specific LOINC method; the method is often omitted or implied by the System (e.g., `Blood` for an INR test normally done on plasma). However, for pathology (`Ts-padpika`), the `LongName` confirmed `pikaleiketutkimus` corresponds to a frozen section, which *is* a specific LOINC method (`by Frozen section`).

The prefixes `aB-`, `cB-`, and `vB-` were not always decoded by the upstream process but were readily interpretable as Arterial, Capillary, and Venous blood, respectively. This was crucial for assigning the correct LOINC System.

The distinction between HbA1c units was clear from the data: `%` values in the 4-10 range map to NGSP units (`[Molar Fraction]`), while `mmol/mol` values in the 20-80 range map to IFCC units (`[Molar ratio]`). This allowed confident naming even when the unit was missing but values were present.

`Ts-ihpika` (row 4364) was highly ambiguous. Lacking a `LongName` or any values, I had to infer from `Ts-` (Tissue) and `pika` (rapid) and its similarity to the `Ts-padpika` pathology code. I made an educated guess that it's a generic microscopic observation, but this is low-confidence. `ca-ionpika` was also ambiguous as the `ca-` prefix could be part of the component (Calcium) or a typo for the system (e.g., `cB-`). I assumed the former.

#### Group 158

This group was relatively straightforward, containing common patterns. The codes `beeta-1` and `beeta-2` are clearly serum protein electrophoresis fractions (Beta-1 and Beta-2 globulins), confirmed by the `g/l` unit and plausible value ranges. The `vertca...` codes (`vertca12-5`, `vertca15-3`, `vertca19-9`) are misspelled but easily recognizable tumor markers (CA 12-5, CA 15-3, CA 19-9). The `vert` prefix is likely a typo or local abbreviation for `veri` (blood), correctly pointing to a serum/plasma specimen. Finally, `virtsamäärä` is a direct Finnish term for "urine volume". The value deciles (e.g., 1100-3160 mL) were crucial here; they strongly suggest a 24-hour collection, allowing for a more specific LOINC name (`... in 24 hour Urine`) than would be possible from the name alone.

#### Group 162

This group covered vitamins and bilirubin, which involved differentiating between several related but distinct analytes based on subtle cues in the codes.

**Gotchas and Ambiguities:**
1.  **Differentiating Vitamin B12 forms:** The codes `S-B12-VIT`, `S-B12-AKT`, and `S-B12-TC2` all relate to Vitamin B12. It was crucial to recognize that `-VIT` is total B12, while `-AKT` (aktiivinen, active) and `-TC2` (transcobalamin II bound) both refer to Holotranscobalamin. The value distributions confirmed this: total B12 values are much higher than active B12 values.
2.  **Interpreting bilirubin suffixes:** Several non-standard suffixes for bilirubin (`-l`, `-lap`, `-vt`) required interpretation. I inferred `P-Bil-lap` (`lapsi`, child) and `P-Bil-vt` (`vastasyntynyt`, newborn) as neonatal bilirubin based on the very high values, which is clinically plausible. For `P-Bil-L`, I hypothesized it meant `laskettu` (calculated), leading to `Bilirubin.indirect`, as this is a common calculated result. This is a guess, but more specific than assuming it's another total bilirubin test.
3.  **System specificity:** Codes starting with `P-` or `S-` were generally mapped to `Serum or Plasma`, which is a safe default. However, for `fP-B6-Vit` and `P-B12-TC2`, the code explicitly points to plasma. Since LOINC has specific concepts for these in plasma, I chose the more specific system `Plasma` rather than the broader `Serum or Plasma`.

**Process Improvement Ideas:**
*   A glossary of common non-standard suffixes (like `-lap`, `-akt`) would be extremely helpful. While some can be deduced from Finnish language knowledge and clinical context, having a pre-compiled list would improve consistency and accuracy.
*   When a code is likely for a neonatal population (e.g., `p-bil-lap` with high values), it was useful to add `of Newborn` to the system. Having a clearer guideline on when to infer demographics like this into the LOINC name would be beneficial.

#### Group 166

This group was mostly straightforward, dealing with lymphocyte subset counts (CD markers). The Finnish codes are quite systematic: `b-` for absolute counts in blood, and `ly-` for fractions of lymphocytes. The main task was to translate these into standard LOINC component names (`T-helper cells`, `B-lymphocytes`, etc.) and to correctly distinguish absolute counts (`[# Gated] in Blood`) from relative fractions (`.../Lymphocytes in Blood`). The presence of both `e9/l` and `e6/l` units for the same test codes required careful attention to the property, but both map to `[#/volume]`. The `LongName` for free thyroid hormones (`s-t3-vdi`, `s-t4-vdi`) was very helpful in confirming that the `di` suffix meant 'dialysis', allowing for a more specific method to be included. The `s-gt-cdt` code was the most ambiguous; I interpreted it as Carbohydrate-Deficient Transferrin, treating the `gt` part as a localism or typo, which seems plausible given the context of lab mnemonics. The `ly-ttcd4/8` and similar codes with `tt` were also slightly ambiguous, but context strongly suggested typos for `t-` or a ratio.

#### Group 170

This group consisted entirely of patient-level (`Pt-`) investigations, which are often procedures or panels rather than single analyte tests. Decoding the abbreviations was key. For instance, `EKG` was straightforward, but suffixes like `-12`, `-15`, and `-pa` (long-term) were essential to distinguish between a standard 12-lead EKG, a 15-lead variant, and a Holter study. Similarly, for spirometry (`spiro`), the presence of `d` or `rd` indicated a bronchodilator test, guiding the choice between `Spirometry panel` and `Spirometry with bronchodilator panel`.

The `LongName` column was invaluable for confirming guesses, such as identifying `pt-polamb` as an ambulatory polygraphy (sleep study) and `pt-sper-2` as a comprehensive semen analysis. In contrast, some codes like `pt-potot` were too ambiguous or garbled to make a reasonable guess, forcing me to leave the name empty. Forcing a guess on such a code would likely introduce noise. It highlights the challenge of dealing with non-standard, local, or truncated codes.

#### Group 174

This group demonstrated several common challenges. 

First, there are many non-standard, likely lab-specific, suffixes in the test codes (e.g., `-spr`, `-ses`, `-hoi`, `-vt`). These do not correspond to standard Finnish suffixes and must be ignored to find the core LOINC concept. It would be helpful to have a dictionary of common local lab codes or analyzer identifiers to confirm these are indeed noise.

Second, the troponin tests (`p-tni-o`, `p-tnt-o`) highlight a key data pattern: a test explicitly marked as qualitative (`-O` suffix and `(kval)` in `LongName`) can still have quantitative data (`ng/l` unit, numeric values, and reference ranges). This occurs when a qualitative result is derived from an underlying quantitative measurement. The correct approach, which I followed, is to prioritize the explicit qualitative nature of the test from its name over the accompanying numeric data, mapping to a `[Presence]` property.

Third, some codes are very ambiguous. `pt-nkäsp` is uninterpretable and must be left unmapped. Others like `p-tnt(pi)` or `p-tnt-poc` require making an educated guess. For `poc`, inferring "Point of Care" and guessing a common method like "Rapid immunoassay" is reasonable for a search query. 

Finally, for `P-TT`, the unit `%` is crucial. It distinguishes the test as an activity measurement (`Prothrombin [Activity]`) rather than a time (`Prothrombin time (PT) [Time]`) or a ratio (`Prothrombin time.INR`). This underscores the importance of the `UNIT` column in disambiguation.

#### Group 178

This group was straightforward, covering two distinct analytes: Transferrin and Desialotransferrin (Carbohydrate-deficient transferrin, CDT).

For Transferrin (`transferriini`), all rows with quantitative evidence (unit `g/l`, values, reference ranges) consistently pointed to a mass concentration (`[Mass/volume]`). The specimen prefixes `fP-` (fasting plasma) and `fS-` (fasting serum) correctly resolve to the standard LOINC system `Serum or Plasma`, as fasting is a pre-analytic condition not typically included in the LOINC name.

For Desialotransferrin (`desialotransferriini`), the unit `%` and the characteristic low-percentage values/ranges strongly indicated it was CDT reported as a ratio of total transferrin. This maps well to the LOINC component `Carbohydrate deficient transferrin/Transferrin.total` with a property of `[Mass ratio]` or `[Molar ratio]`. I chose `[Mass ratio]` as a safe and common default. For the row with no quantitative information (5043), guessing this same ratio-based concept was a reasonable choice, as it's a very common way to report CDT and is explicitly present in its sibling rows.

#### Group 182

This group contained several common analytes (vitamins, tumor markers) and serum protein electrophoresis fractions. The main challenge was interpreting local, non-standard mnemonics. The codes `maksa-1-isoentsyymi` and `maksa-2-isoentsyymi` required an inferential leap. 'Maksa' means liver, and based on the `U/L` unit and common lab practice, I identified these as liver isoenzymes of Alkaline Phosphatase. This is a plausible guess that allows the search to find the right neighborhood of concepts, but it highlights the need for some Finnish-specific clinical domain knowledge.

The strategy of using `in Serum` for `S-` prefixes, `in Plasma` for `P-` prefixes, and `in Serum or Plasma` for unprefixed common chemistry tests worked well and seems robust. For the electrophoresis fractions (`-fraktio`), the `g/l` unit clearly indicated an absolute mass concentration, leading to the inclusion of `by Electrophoresis` in the name, which is standard LOINC practice for such results.

#### Group 186

This group of hematology and cytology codes was generally straightforward. The Finnish naming system is quite consistent here, making it easy to distinguish analytes and specimens.

**Gotchas and Ambiguities:**
*   **Implicit System:** Many codes (e.g., `erytrosyytit`, `leukosyytit`) lacked a specimen prefix. In these cases, the unit and value ranges were essential for distinguishing between a blood count (e.g., `e9/l` or `e12/l` with high values) and a body fluid count (`e6/l` with low values). For row 5279 (`leukosyytit` in `e6/l`), the system was ambiguous, so I chose the general `Body fluid`.
*   **Unit indicates Method:** The unit was a crucial clue for method. `e6/l` for urine cells implies an automated particle count (`... in Urine`), whereas `u/field` implies manual microscopy (`... in Urine sediment by Microscopy`). This distinction is important for accurate mapping.
*   **Data Quality:** Row 5260 (`b-lymfosyytit` in `%`) showed deciles indicating that values were stored as both fractions (e.g., 0.43) and percentages (e.g., 43). However, the `UNIT` column and reference ranges (`[20,45]`) clearly pointed to a percentage/ratio, allowing for a confident guess despite the messy values.

**Process Improvements:**
*   The `prefix_meaning` was very helpful for confirming the system. Expanding this to recognize more Finnish words within the name itself (like `virtsa`, `veri`, `likvori`) would be beneficial for codes that don't use the standard prefix system.
*   The `L-` prefix reliably indicates a differential count (fraction of leukocytes). Documenting such consistent patterns in the Finnish system helps tremendously.

#### Group 190

This group contained many common hematology and immunology tests, most of which were straightforward to map. 

The main ambiguities were:

1.  **Truncated/misspelled names**: `tyreoglobuliiniva` is likely Thyroglobulin antibodies (`vasta-aineet`), but without more context or a unit, this remains a guess. The leading dash on `-tyreoglobuliiniva` also suggests it's a fragment. I've provided a plausible search query based on the fragment.
2.  **Contextual vs. analytical mapping**: Codes like `b-hemoglobiinipvk:nosana` (Hemoglobin from a basic blood count) and `keliakia,immunoglobuliinia` (IgA in a celiac workup) describe the context of an order. Since the data represents a single measured result, I mapped them to the analyte itself (Hemoglobin, Immunoglobulin A) rather than a panel or an orderable concept. This seems to be the correct approach for mapping results.
3.  **Panel-like naming for single results**: `s-immunoglobuliinia(paketti)` (IgA `paketti`=package) is ambiguous. Since it's a row with a single measurement (`g/l`), mapping it to the single analyte `Immunoglobulin A` is more appropriate than to a panel, which would not have a single value. This highlights a common data quality issue where the name refers to the ordered panel but the data point is a constituent result.

#### Group 194

This group was characterized by routine chemistry tests. The local codes had a few interesting features:

1.  **Location Suffix:** The suffix `viitasaari` appeared on several codes. This is clearly a location-specific identifier and was correctly ignored.
2.  **Compound Order Codes:** The codes starting with `p-krea+gfr` were a good example of how local systems bundle related tests. The part of the string after the comma (e.g., `,p-krea` or `,pt-gfre`) was crucial for identifying which component's result was in the given row. This pattern is very helpful.
3.  **Method Hints:** The suffix `-md` in `pt-gfre-md` (row 5526) was a strong and useful hint for the MDRD formula for eGFR, allowing for a more specific LOINC name guess. In its absence (e.g., row 5524), a more generic name without a specified formula was appropriate.
4.  **Dual Units:** The HbA1c tests (`pika-ghb-a...`) were a perfect illustration of the same analyte being reported in two different standard units (`%` for NGSP and `mmol/mol` for IFCC). The data correctly presented these as separate rows, and they map to two distinct LOINC concepts distinguished by their Property (`[Mass Fraction]` vs. `[Molar ratio]`). This highlights the importance of not borrowing units from sibling rows.

#### Group 198

This group highlighted the importance of value distributions in disambiguating tests. For `folaatti` (folate), the extremely high values in nmol/l for row 5625 were the deciding factor to map it to Red Blood Cell Folate, as opposed to the more common serum folate. Without the values, the code `folaatti(fe-folaat)` would have been ambiguous. The `fb-folaatti` code (row 5624) lacked values, making it an educated guess for serum folate, the most common type.

The group also contained clear examples of blood gas analytes (`Bicarbonate`, `Bicarbonate.standard`) where the system prefixes `aB-`, `vB-`, and `cB-` directly translated to `Arterial blood`, `Venous blood`, and `Capillary blood` systems, which are distinct in LOINC.

There were many variations of names for the same concept, such as the numerous spellings for `punasolujen kokojakauma` (RDW) and `PSA vapaan ja totaalin suhde` (PSA free/total ratio). Grouping by string similarity was effective here. A typo (`punasolujenkokojakautuma`) was also easily resolved. For routine chemistry like Alkaline Phosphatase and LDH, I consistently used `Serum or Plasma` as the system, even when the prefix was `S-` or `P-`, to broaden the search and catch the common combined LOINC terms.


### 3_FindConceptId

#### Group 1

This group was mostly for Sjögren's syndrome antibodies (SS-A/Ro and SS-B/La). The candidate list was excellent for the specific Ro52 and Ro60 subunits, allowing for high-certainty mappings for rows 4 and 5. However, the search completely failed to retrieve standard LOINC codes for the general SS-A/Ro and SS-B/La antibody tests (e.g., LOINC 5345-3 for SS-A Ab, LOINC 5347-9 for SS-B Ab). For the SS-A/Ro tests, I used a generic SNOMED concept (`4241825`) as a fallback, which correctly identifies the analyte but is less specific than a LOINC code. For all SS-B/La tests, no suitable candidate existed, so half the rows in this group could not be mapped. This points to a significant gap in the candidate retrieval process for these common autoantibody tests.

#### Group 5

This group contained tests for Choriogonadotropin (hCG) and Ribonucleoprotein (RNP) antibodies. The hCG tests were successfully mapped when a unit was provided, as the Finnish names clearly distinguished between free beta-subunit, total, and unspecified hCG, and the units allowed differentiation between mass and activity concentration concepts. However, rows for the same tests with `evidence_level: name` had to be left unmapped because the property could not be determined. All RNP antibody tests had `evidence_level: name`. Since LOINC offers both qualitative and quantitative concepts for these antibodies, and no units or values were available to distinguish them, all RNP rows were left unmapped per the instructions. This highlights the critical importance of having unit or value data for mapping tests that can be reported in multiple ways.

#### Group 9

This group consisted entirely of hematology differential counts, distinguishing between absolute counts ([#/volume]) and relative fractions (%). The mappings were generally straightforward. The Finnish terms `absoluuttiset` or `absol.arvot` reliably indicated an absolute count (`#/volume`), corresponding to the unit `e9/l`. The `L-` prefix reliably indicated a ratio against Leukocytes, corresponding to the unit `%`. The term `automaatio` allowed for mapping to more specific `by Automated count` concepts, and terms like `liuskatumaiset` (segmented) and `sauvatumaiset` (band form) enabled mapping to specific neutrophil subtypes. A minor challenge was a few rows where the name included `absoluuttiset` but the unit was `%`; in these cases, I prioritized the unit and other quantitative evidence (values, reference ranges) over the potentially erroneous word in the test name, and set the certainty to `medium`. The candidate list was comprehensive and contained all necessary concepts for this group.

#### Group 13

This group was straightforward. The Finnish term `albumiinikorjattu` clearly means `corrected for albumin`, making the component identification easy. All rows that provided a unit (`mmol/l`) and/or value distributions could be confidently mapped to the single correct candidate `3020059: Calcium [Moles/volume] corrected for albumin in Serum or Plasma`. The various specimen indicators in the names (`p-`, `s-`, `plasma`) all aligned with the `Serum or Plasma` system of the target concept. Rows lacking units and values (`evidence_level: name`) were correctly left unmapped, as the property (`Moles/volume` vs. `Mass/volume`) could not be determined from the name alone, and following the rules prevented borrowing evidence from sibling rows.

#### Group 17

This group covered various forms of C-reactive protein tests. The candidate list was excellent and included specific concepts for standard, high-sensitivity, and rapid/point-of-care tests. The Finnish name qualifiers (`herkkä` for high-sensitivity, `pika` / `pikatesti` / `vieritutkimus` for rapid/POC) combined with value decile analysis allowed for precise mapping.

- Standard CRP tests (no qualifier, or with `P-`/`S-` prefixes) were mapped to the general `Serum or Plasma` concept `3020460`.
- High-sensitivity tests (`herkkä`) were clearly identifiable and mapped to `3010156`.
- Rapid/POC tests were mapped to `3051387` (Capillary blood) when no specimen was stated, and to `1469985` (Rapid immunoassay in S/P/B) when a serum or plasma specimen was explicitly named alongside `pika`. It was good to have concept `1469985` available, even with a zero record count, as it was the best semantic fit for tests like `s-crp, pika`.

There were a few challenging cases:
- Row 358 had a name (`p-crp, pika`) that indicated a rapid test, but its value distribution was characteristic of a standard lab assay, creating a contradiction. The mapping followed the name, but with low certainty.
- Rows 362 and 366 had low value deciles suggesting a high-sensitivity assay, but their names lacked the `herkkä` qualifier. Following the principle 'precision must be earned by the name', they were mapped to the standard concept with medium certainty.

#### Group 21

This group was mostly straightforward. The Finnish names were very specific, containing 'vapaa' (free) and 'laskettu' (calculated), which allowed for precise mapping to LOINC concepts with the 'by calculation' method. The candidate list was excellent and included the necessary specific concepts. The main challenge was with rows that lacked units and values (`evidence_level` = `name`). For these (445, 457), I could not distinguish between molar and mass concentration and therefore left them unmapped as per the instructions. One row (453) had a confusing name ('laskettu, herkkämenetelmä' - calculated, sensitive method), which is a contradiction, and also lacked a unit, making it unmappable.

#### Group 25

This group was mostly straightforward with many clear matches. The local codes often specified the specimen either with a prefix (`li-`, `pf-`, `s-`, `p-`) or in the name text (`pleuranesteestä`, `verestä`, `likvor`), which was very helpful. Several rows for the same test but with and without units/values highlighted the importance of the 'no mapping without quantity evidence' rule. For example, `leukosyytit` and `natrium` were mapped when units were present but not when they were absent. The Alzheimer's markers (Amyloid, Tau, Phospho-Tau) were well-defined. The `p-glukoosi, vieritutkimus` was tricky as no point-of-care concept for plasma was available. A difficult choice was `pt-ekg,sisältäentietokoneanalyysin` (row 527), where the specific concept for an EKG with interpretation wasn't in the candidate list, forcing a choice between a too-general concept (`EKG study`) and a potentially incomplete one (`12 lead EKG panel`). Mapping `tntvieritesti` (row 536) to a 'Rapid immunoassay' concept was a good find. The administrative code in row 505 was correctly identified and left unmapped.

#### Group 29

This group consisted primarily of standard hematology parameters from a complete blood count (CBC). Most rows were straightforward to map, as the test names (`eos`, `mono`, `mcv`, `mchc`, etc.) were clear abbreviations, and the provided units and value distributions allowed for clear distinction between absolute counts (`e9/l`, `[#/volume]`) and relative counts (`%`, `Number Fraction`). 

The candidate list was generally good. However, it was missing a standard LOINC concept for MCH (Mean Corpuscular Hemoglobin). I had to use a SNOMED concept (`37398674`) for rows 649 and 650, which was available and correct. One row (`hbov`) was unmappable due to an uninterpretable code. One row (`mono` without units or values) was left unmapped because the quantity (absolute vs. relative) was ambiguous, which is the correct action according to the instructions.
For `mda5` (row 654), the best-fitting concept was not in the target set, but it was a clear enough match to the test name to be chosen and flagged.

#### Group 33

This group was straightforward, consisting mainly of standard electrolyte and CRP tests. The Finnish laboratory codes were well-structured with clear prefixes for specimen type (`P-`, `S-`, `U-`, `dU-`, `aB-`, `cB-`, `fP-`, `vP-`) and analytes (`-K`, `-Na`, `-CK`, `CRP`). The candidate list was comprehensive and contained all the necessary LOINC concepts.

The most common mappings were to the general `Serum or Plasma` concepts for tests from serum (`S-`), plasma (`P-`), and fasting plasma (`fP-`), which is standard practice. More specific specimens like arterial blood (`aB-`), capillary blood (`cB-`), spot urine (`U-`), and 24h urine (`dU-`) had exact LOINC matches.

I was able to map all rows with sufficient evidence (`name+unit` or `name+unit+values`). Rows with only a name (`evidence_level: name`) were correctly left unmapped as their property (e.g., substance concentration vs. substance rate) could not be determined. I also identified and mapped a panel code (`p-nak`) to the corresponding panel concept. The process worked well for this group.

#### Group 37

This group was dominated by pH measurements from various blood sources and urine. The Finnish prefixes (`aB`, `vB`, `cB`, `mB`, `ua`, `uv`, `zB`) were extremely effective for identifying the correct specimen, leading to high-certainty mappings for most `pH` tests. The provided `value_deciles` and `reference_ranges` were crucial for confirming these mappings, as the pH ranges are characteristic for each blood source.

The main challenge arose with rows that lacked units or values (`evidence_level` = `name`). For tests like Lead (`b-pb`, `u-pb`) and Phosphate (`u-pi`), it was impossible to distinguish between molar concentration, mass concentration, or other properties. Consequently, these rows were left unmapped to avoid guessing the property. For the 24-hour urine phosphate (`du-pi`), a low-certainty mapping was made to the most logical property for a timed collection (`[Moles/time]`), but this is an educated guess. The candidate list was comprehensive and contained all necessary concepts for the mappable tests.

#### Group 41

This group was generally straightforward. It contained common hematology and chemistry tests: Erythrocyte Sedimentation Rate (`b-la`), Lymphocyte counts (`b-ly`, `l-ly`), and Lysozyme (`-lzm`) in various specimens.

The key distinction for the lymphocyte counts (`b-ly`, `b-lym`, `b-lyp`, `l-ly`) was differentiating between the relative count (%) and the absolute count (e9/L). The `UNIT` column was the primary determinant, but for rows without a unit, the `reference_ranges` were decisive.

The `L-` prefix for some lymphocyte counts (`l-ly`) was interpreted as a local convention for a blood count component, and mapped to the standard 'in Blood' LOINC concepts, as this is the only logical specimen for this type of routine test.

Row 1062 (`li-ly` with no unit) was left unmapped because it was impossible to distinguish between a relative and an absolute count in CSF without further information. The candidate list had valid options for both properties. Leaving it unmapped is the correct action in this case of ambiguity.

#### Group 45

This group was straightforward to map. Most local codes were standard abbreviations with clear Finnish long names. The candidate list was comprehensive and contained the correct LOINC concepts for all tests.

The main challenge was distinguishing between quantitative and qualitative/screening versions of the same test (e.g., `s-ana`, `s-ipro`, `s-tpha`). In these cases, the combination of `unit_share`, `value_missing_p`, and `test_outcome` flags was crucial. Rows with a high share, near 100% missing values, and only N/A flags were confidently mapped to `[Presence]` concepts, indicating they are screening tests. Rows with explicit units (`titre`, `u/l`, `mg/l`) or value distributions were mapped to the corresponding quantitative concepts.

For rows with `evidence_level` 'name' only, I relied on the standard reporting unit for that particular test in Finland, which allowed mapping with medium certainty. For example, PSA is almost always `[Mass/volume]` and Prolactin is almost always `[Units/volume]`.

`S-AMH` was correctly identified as Mullerian inhibiting substance.
`S-FFA` was correctly identified as nonesterified fatty acids.

#### Group 49

This group contained a mix of common hormone tests, isoenzymes, and some less common analytes. Most mappings were straightforward when a unit or value distribution was available to determine the property (e.g., T3-v, T4-v, sLDL). The LDH isoenzyme rows were a good example of needing the unit: rows with '%' were clearly fractions (LD-2/Total), while those without a unit were unmappable as they could be absolute activities. The main issue was a gap in the candidate list: several rows for `Jo-1` antibodies could not be mapped because no concept for Histidyl-tRNA synthetase antibodies was present. This is a clear gap to be addressed in the next search iteration. Finally, rows with `evidence_level: name` were generally unmappable if both molar and mass concentration concepts existed, reinforcing the importance of having quantitative evidence.

#### Group 53

This group consisted entirely of glucose tests, and the local codes were quite systematic and easy to interpret. Prefixes reliably indicated the specimen (S-, B-, Li-, cB-, vB-, fS-, fB-), and abbreviations like `oma-` (self-monitoring), `pika-` (rapid), and time markers (`120m`, `1h`) allowed for precise mapping to specific LOINC concepts.

The main challenges were:
1.  Choosing between a generic concept and one specifying a method. For capillary blood (`cB-gluk`), the concept specifying `by Glucometer` was chosen over the generic one based on its vastly higher `record_count`, reflecting real-world practice.
2.  Handling concepts with zero `record_count`. For `fB-gluk` (fasting blood glucose), the concept `Fasting glucose [Moles/volume] in Blood` was a perfect name match, so it was chosen despite having zero records, preferring correctness of the mapping over popularity.
3.  Interpreting rows with minimal evidence. One `u-gluk` row with no unit had ordinal-looking deciles (`[0, 0, ..., 4]`), which was strong evidence for a semi-quantitative test strip concept, `Glucose [Presence] in Urine by Test strip`.

#### Group 57

This group consisted entirely of glucose measurements, making the component identification straightforward. The main task was to distinguish between different types of glucose tests based on specimen and timing. The Finnish codes were quite systematic:

- Specimen prefixes (`B-`, `P-`, `S-`, `fP-`) were clear and mapped well to LOINC specimens (`Blood`, `Serum or Plasma`).
- Timing suffixes (`-2h`, `-1h`, `120`, `0h`, `r2h`) clearly indicated points in a glucose tolerance test, mapping to the corresponding timed LOINC concepts.
- Codes without timing suffixes, or with uninterpretable local suffixes (`tk`, `hoi`, `oma`), were mapped to the general, non-timed glucose concept.
- Point-of-care suffixes (`pik`, `pika`, `poc`) were noted, but as no specific 'POC' concept was available for plasma in the candidates, these were mapped to the general plasma glucose concept.
- One code with a `Pt-` (Patient) prefix and 100% missing values was clearly an order panel for a 2-hour glucose tolerance test, and was mapped to the corresponding panel concept.

The candidate list was excellent and contained all necessary concepts. The `loinc_name_guess` was accurate in almost all cases.

#### Group 61

This group contained various antibody tests, primarily for autoimmune diagnostics. Mapping was generally successful where the local code was specific (e.g., `s-rnapol3`, `s-rnp70`, `s-rrnpabbl`) and supported by evidence like units, values, or a clear `LongName`.

Several rows could not be mapped. The main reasons were:
1.  **Ambiguity in analyte**: `s-rnapoab` is a generic code for RNA polymerase antibodies, but the quantitative candidates were all for specific types (e.g., RNA Pol III). This prevented mapping the quantitative row.
2.  **Ambiguity in property**: For `s-rnpo1ab` and `s-rnpo3ab`, candidates existed for both quantitative (`[Units/volume]` or `[Titer]`) and qualitative (`[Presence]`) properties. Without units or values, a choice could not be made.
3.  **Missing candidates**: The code `s-rnpo2ab` had no corresponding candidate. The code `s-rnpabbl` suggested a qualitative blot test for RNP antibodies, but no such qualitative candidate was in the list.

The use of suffixes like `-bi` and `-bl` in local codes (e.g., `s-rnpabbi`, `s-rnpabbl`) to denote methods was evident. When a matching method-specific LOINC was available (as for `s-rrnpabbl`), the mapping was straightforward and precise. When not, it introduced uncertainty.

#### Group 65

This group covered a range of cerebrospinal fluid (CSF) tests, primarily immunoassays for antibodies. The Finnish `li-` prefix was a reliable indicator for CSF. I was able to map most rows with high confidence, especially when units, values, or reference ranges were present to confirm the property (e.g., quantitative `[Units/volume]` vs. qualitative `[Presence]`). For `li-borrabg` and `li-borrabm`, the presence of a reference range like `[,3]` was crucial for deciding on a quantitative concept even when most values were missing.

Some challenges and unmapped rows occurred due to gaps in the candidate list. For `li-cmvab` (total CMV Ab) and `li-evirab` (total Enterovirus Ab), the data suggested a qualitative `[Presence]` test, but no such general concept was available; candidates were either for specific Ig's (IgG/IgM) or for a quantitative `[Titer]` property. Similarly, for `li-vgkcab` (VGKC Ab), the data pointed to a qualitative test, but the only CSF candidate was quantitative. These represent good opportunities for expanding the search or target vocabulary.

For generic antibody panel codes like `li-cnab` (neuronal antibodies), I chose the most likely specific panel (`Paraneoplastic Ab panel`), but with medium certainty as the local code is ambiguous. For autoantibody tests like `li-lgi1ab`, I had to assume the test was for IgG, as no 'total Ab' concept was available, which is a reasonable but not certain assumption.

#### Group 69

This was a good group for serology tests, mostly for molds (Aspergillus) and yeast (Saccharomyces cerevisiae/ASCA). The local codes were quite specific, including the antibody class (IgA, IgG, IgE), which allowed for precise mapping. 

Several rows for the same test code appeared with and without units/values. Where a quantitative version existed, I mapped the unitless/valueless rows to the same quantitative concept, assuming data loss rather than a separate qualitative test. This seems like a reasonable and consistent approach.

Two rows could not be mapped due to gaps in the candidate list:
- Row 1885 (`s-aspeag`) was clearly for Aspergillus **antigen**, but all candidates were for antibodies.
- Row 1896 (`s-statabg`) was for STAT protein antibodies, but no such concept was available in the candidates.

For `s-fascab` (row 1893), I chose a `[Titer]` concept, which is an educated guess for an antibody test without a standard unit. For `s-stchabe` (row 1897), with no evidence to distinguish between a quantitative test with missing data and a true qualitative test, I followed the `loinc_name_guess` to a qualitative concept but marked certainty as low.

#### Group 73

This group was mostly straightforward serology tests. The Finnish codes were generally clear, with prefixes for specimen (`S-`, `F-`, `Ts-`) and suffixes for analyte type (`-Ab`, `-Ag`, `-Vi`) and immunoglobulin class (`-AbA`, `-AbG`, `-AbM`).

The main challenge was distinguishing between general and specific LOINC concepts. For Epstein-Barr virus (`s-ebvabg`, `s-ebvabm`), I inferred that the tests were for the viral capsid antigen (VCA) because that's the most common target and a separate code existed for the nuclear antigen (`s-ebvnabg`). For Legionella (`s-legiab`), I chose the `Legionella sp.` concepts over the more specific `L. pneumophila` because the Finnish name was generic.

Several rows could not be mapped due to gaps in the candidate list. Specifically, qualitative (`[Presence]`) concepts were missing for Enterovirus Ab (row 2021), Parvovirus B19 Ab (2036), Pemphigoid BP180 Ab (2039), and Teichoic acid Ab (2042). A quantitative `[Titer]` concept was missing for H. pylori IgG Ab (2025). These appear to be search retrieval failures or gaps in the target vocabulary, as the tests themselves are standard.

#### Group 77

This was a straightforward group of serology tests. The Finnish codes were generally clear, with `s-` for serum and suffixes like `-g` (IgG) and `-m` (IgM) being consistently used.

I was able to map most rows with high confidence. It was important to distinguish between qualitative `[Presence]` tests and semi-quantitative index/ratio tests based on whether numeric values were present. For `s-hivab` (row 2138) and `s-hsvabm` (row 2143), the presence of index-like values led to choosing `[Units/volume]` concepts over `[Presence]` ones.

The `vt-` prefix for point-of-care tests was handled well by specific LOINC concepts that include 'Rapid immunoassay' and 'Blood' in their names (e.g., rows 2146, 2147). This shows the value of having precise candidates.

The only unmapped row was 2148 (`vt-hivagab`). While the code clearly indicates a rapid HIV Ag/Ab combo test, no such concept was present in the candidate list. A concept like LOINC 87403-1 (`HIV 1+2 Ab+HIV1 p24 Ag [Presence] in Blood by Rapid immunoassay`) would have been a perfect match, indicating a gap in the search retrieval for this group.

#### Group 81

This group largely consisted of blood gas and hematology analytes. Mapping was straightforward for most concepts like Hemoglobin, Oxygen Saturation, cell counts, and blood gas panels, where the Finnish codes were clear and corresponding LOINC concepts were available.

The primary challenge was with 'Oxygen content' (`-o2-sis`, `-o2-vol`). The local data uses `vol%` (or `%` with values consistent with `vol%`), which requires a LOINC concept with a [Volume Fraction] property. For arterial, capillary, and central venous blood, the candidate list was missing the correct LOINC concepts with this property, providing only the [Moles/volume] (`mol/L`) versions. This forced me to leave these rows unmapped. For venous blood, a concept with a Volume Fraction property was available but included a 'by calculation' method not specified in the local code; I used this as a medium-certainty compromise. This suggests a systemic gap in candidate retrieval for Oxygen Content concepts with a Volume Fraction property.

For cell counts (e.g., `b-eosabs`), I adhered to the instruction to select the method-less LOINC concept when the local code didn't specify a method, which felt like the most accurate approach.

#### Group 85

This group consisted almost entirely of molecular genetics and esoteric hematology tests. The mapping was generally successful due to the structured nature of the Finnish codes (`<specimen>-<analyte>-<qualifier>`) and the availability of `LongName` for many rows. 

The main challenges were:
1.  Mapping generic test codes (e.g., `b-fv-d` for Factor V) to the most common specific LOINC (Factor V Leiden). This requires domain knowledge but is standard practice. 
2.  Mapping very broad test codes (`b-tcr-d` for T-cell receptor genes) to an appropriate panel concept that covers the likely scope (e.g., TCRB+TCRG+TCRD).
3.  Two rows (`b-fuus-mr` and `bm-mggfe`) were unmappable. `b-fuus-mr` was too generic ('fusion gene'), and no general concept was available. `bm-mggfe` specified a combination of stains (MGG and Iron) for which no single panel concept existed in the candidate list. These are valid mapping gaps.

The candidate list was excellent for this complex domain, containing specific quantitative fusion transcript concepts for different specimens and a good variety of genetic tests.

#### Group 89

This group consisted almost entirely of nucleic acid amplification tests (NAA/NAAT), identifiable by the `-nho` suffix. These were highly structured and generally easy to map with high certainty.

The main difficulty arose when a local code specified a specimen (e.g., `f-` for feces/stool) for which a matching LOINC concept was not present in the candidate list. This happened for `f-baktnho` (general bacteria in stool) and `f-saponho` (sapovirus in stool). In these cases, the correct LOINC concepts (82131-4 and 82136-3, respectively) exist but were not retrieved by the search. Mapping to a generic `Specimen` concept would be an error, so these rows were left unmapped.

The mapping of `-koronho` was successful due to the explicit `LongName` clarifying it was for endemic human coronaviruses, not SARS-CoV-2. The blood gas panel (`ab-vkteho`) was mapped based on common abbreviation patterns (`ab-` for arterial, `vk` for blood gas), but with medium certainty as part of the code (`eho`) was not fully decipherable.

#### Group 93

This group consisted of well-structured nucleic acid amplification tests (NAATs) for viruses. The Finnish codes were clear, with prefixes like `B-` (Blood), `Li-` (CSF), and `P-` (Plasma) specifying the specimen, and markers like `-nh` (nucleic acid), `kvant` (quantitative), and `-o` / `kval` (qualitative) defining the test. This allowed for confident mapping of all rows. The candidate list was comprehensive and contained appropriate LOINC concepts for both HHV-6 and HIV-1. For the `p-hiv1nh` code, the presence of one row with values and units helped confirm the quantitative nature (`[#/volume]`) for both rows sharing that code. The most common and appropriate LOINC concepts were available and selected.

#### Group 97

This group covered several related hormones (Estradiol, Testosterone) and other specific tests (PSA, Osteocalcin, Ustekinumab). The Finnish naming conventions were quite consistent and interpretable:
- `S-` prefix consistently meant Serum.
- Suffixes like `-v` (vapaa/free), `-vl` or `-vlik` (vapaa, laskettu/free, calculated) were key to selecting the correct concept for Testosterone.
- Units (`nmol/l`, `pmol/l`, `ug/l`, `mg/l`, `%`) were crucial for distinguishing between total vs. free analytes, molar vs. mass properties, and measurements vs. ratios.
- Rows without units or values (`evidence_level` = `name`) could not be reliably mapped if both mass and molar concepts existed, as the property was indeterminate.

A significant gap was the lack of a LOINC candidate for Testosterone measured by mass spectrometry with a molar property (`[Moles/volume]`). Codes like `s-hstesto` and `s-testoms` clearly indicated this method. I mapped them to the generic molar concept (`3017446`), losing the method specificity. A similar issue occurred with free testosterone by MS (`s-tesmsvl`).

#### Group 102

This group consisted almost entirely of specific IgE antibody tests for various allergens. The local codes were quite systematic: `S-` prefix for Serum, an abbreviation of the Finnish allergen name, and an `-e` suffix for IgE. The presence of `LongName` entries with official allergen codes (e.g., f1, e1, g4) was extremely helpful for confirmation. Most rows could be mapped with high certainty. Two local codes, `s-aukusie` for sunflower seed and `s-karmpue` for cranberry, were less obvious abbreviations, leading to 'medium' certainty. One row (2834, `s-nkaseie`) could not be mapped because it explicitly specified 'native' casein (`nBos d 8`), and the corresponding specific LOINC concept was not present in the candidate list. Mapping it to the generic 'Casein' concept would have been an incorrect overgeneralization.

#### Group 106

The group was quite varied but generally straightforward. Most codes were clearly identifiable from the combination of the Finnish abbreviation, the specimen prefix, and the unit.
- **Mappable rows**: The majority of rows with `evidence_level` of `name+unit+values` or `name+unit` were mappable with high certainty. I could also map a few `name+values` rows where the value distribution strongly indicated the property (e.g., IgE antibody tests).
- **Unmappable rows**: Rows with `evidence_level` of `name` only were consistently unmappable. Without a unit or values, it's impossible to distinguish between different properties (e.g., `[Mass/volume]` vs `[Moles/volume]`), and mapping these would be a guess. This is the correct approach. For example, `f-calpro` has a `[Mass/mass]` and `[Mass/volume]` version, and without a unit, it's ambiguous. Similarly for `s-valpr`, `s-haptog`, `s-17hprog`, `fs-gastr`.
- **Candidate List**: The candidate list was excellent for this group. It contained the correct LOINC concept for every mappable row.
- **Guesses**: The `loinc_name_guess` was generally accurate and helpful in pointing to the right neighborhood of concepts. In the case of `s-gamma`, the guess `Immunoglobulin G...` was more specific and correct than a literal `Gamma globulin` mapping, showing good interpretation.
- **Local Codes**: The `ng` in `s-ngapoa1` and `s-ngapob` is a bit of a mystery, but the rest of the code was clear enough to proceed.

Overall, a successful mapping exercise for the rows with sufficient evidence. The main takeaway is the critical importance of the `UNIT` or `value_deciles` columns for disambiguating properties.

#### Group 110

This group was mostly straightforward, containing many therapeutic drug monitoring (TDM) tests. The distinction between mass concentration (e.g., `mg/L`, `ug/L`) and molar concentration (e.g., `nmol/L`, `umol/L`) was critical and could usually be determined from the `UNIT` column or, in its absence, from value deciles or reference ranges. For example, digoxin was present with both `nmol/l` and `ug/l` units, mapping to two different LOINC concepts based on the property. I mapped `s-krtiin` to Creatine, trusting the name over the value range which was similar to Creatinine, as misidentifying the analyte is a more severe error.

A significant issue was the inability to map `s-timotee` and `timotei` (rows 3035, 3036, 3040, 3041). These codes refer to IgE antibodies against Timothy grass (`Phleum pratense`), a very common allergen. The candidate list contained IgE antibody tests for several other types of grass but not for Timothy grass. This represents a clear failure of the search step to retrieve the correct, common LOINC concept for this test. These rows had to be left unmapped.

#### Group 114

This group contained a mix of straightforward and challenging mappings. Codes with explicit qualifiers like `ckd-epi-yhtälö` (CKD-EPI equation), `niskaturvotus` (nuchal translucency), and `ruokafx5` (food allergen mix 5) were easily mapped with high certainty. Local terms for methods, such as `pikatesti` (rapid test) and `vieritesti` (point-of-care test), were successfully mapped to more specific LOINC concepts (rapid immunoassay and capillary blood, respectively).

The main difficulty arose from rows lacking units and values. For tests like CRP and urine cell counts, where multiple properties are possible ([Mass/volume], [#/volume], [#/area], [Presence]), the absence of quantitative information made it impossible to choose a concept, leading to several unmapped rows. This highlights the critical importance of the `evidence_level`.

For urine sediment microscopy (`u-sakka`), the local unit `u/field` indicated an area-based count, but did not specify high-power vs. low-power field. I conservatively chose the more general LOINC concepts that do not specify the method to avoid making an unsupported assumption.

The candidate list was generally excellent. The only notable gap was the lack of a generic concept for "Rheumatology interpretation" for the code `fs-reuma,lausunto`.

#### Group 118

This was a straightforward group of standard lipid panel components. The local codes were clear, with prefixes `S-`, `P-`, `fS-`, `fP-` consistently indicating Serum or Plasma, and `kol-hdl` or `kol-ldl` clearly indicating the analyte. The unit `mmol/l` and the value distributions strongly supported the `[Moles/volume]` concepts. 
Two ratio codes were present: `fp-kol-ind` was correctly identified as Total/HDL cholesterol ratio based on the `ind` (index) and value distribution, despite an incorrect unit of `mmol/l` in the source data. `hdl-kol/kol-suhde` was clearly HDL/Total cholesterol ratio based on its name and values. The candidate list was excellent and contained all necessary concepts. The generic `Serum or Plasma` concepts were appropriate as the codes did not specify any particular method.

#### Group 122

This group was mostly straightforward, covering various forms of albumin and aldosterone. The Finnish prefixes (`S-`, `P-`, `fP-`, `dU-`, `nU-`, `cU-`, `F-`) and suffixes (`-m`, `-p`, `-o`, `-fr`, `-mi`) were key to selecting the correct specific LOINC concept. The provided units and value distributions were crucial for distinguishing between properties, such as Moles/volume vs. Mass/volume for aldosterone, or Mass/volume vs. Mass/time for urine albumin.

Several rows were left unmapped because they lacked a unit or values (`evidence_level` = `name`), making it impossible to determine the correct property (e.g., mass vs. molar concentration). This is the correct action to avoid making unfounded assumptions.

Two rows were particularly problematic: 
- Row 3410 (`s-alb/li`) had a name suggesting a ratio but a unit (`g/l`) suggesting a concentration. I mapped it to the concentration component, but with low certainty.
- Row 3426 (`s-valdos`) was unmappable due to a non-standard name and wildly implausible values for aldosterone, suggesting a completely different test or a data error.

The candidate list was comprehensive and contained all the necessary concepts for the mappable rows.

#### Group 126

This group was mostly straightforward, dealing with common hematology differential counts. The Finnish codes were well-structured with clear prefixes for specimen (`B-` for blood, `L-` for leukocyte differential in blood, `Pf-` for pleural fluid) and suffixes for method (`(a)` for automated, `-m` for manual). This allowed for precise mappings. The main difficulty arose with rows lacking units or values, where mapping depended on reference ranges or had to be abandoned if no quantitative information was available. Some local, non-standard suffixes like `-hy` and `-kd` could not be interpreted, leading to a fallback to a more generic concept. The `i-statna` code was interesting, where 'i-stat' pointed to a point-of-care device and guided the specimen choice to 'Blood' rather than 'Serum or Plasma'.

#### Group 130

This group was mostly straightforward, dealing with monocyte, myelocyte, and promyelocyte counts, plus myoglobin and some mycobacterium tests. The evidence in the `TEST_NAME` prefixes (`b-`, `l-`, `p-`, `s-`, `li-`, `pf-`, `sy-`) and units (`%` vs `e9/l`) was very clear, allowing for confident mapping between relative (`[NumFr]`) and absolute (`[#/volume]`) counts.

Rows without explicit units were easily resolved using `value_deciles` or `reference_ranges`.

One row, 3633 (`l-mono+muu`), could not be mapped. The component `mono+muu` (monocytes + other cells) is a non-standard combination for which no LOINC concept exists in the candidate list. This is a correct gap.

The search candidates were comprehensive for the tests present. The `loinc_name_guess` was generally accurate and helpful.

#### Group 134

This group was mostly straightforward, covering protein measurements in various body fluids, progesterone, and promyelocytes. The Finnish prefixes (`as-`, `li-`, `pf-`, `sy-`, `du-`) were clear indicators of the specimen, and mapped well to LOINC systems. Panel tests ending in `-fr` (fractions) were also clearly identifiable. 

The main challenge was handling rows with `evidence_level` of `name` only. For these, I correctly refrained from mapping when the property (e.g., mass concentration vs. presence vs. mass/time) could not be determined. This happened for codes like `as-prot`, `cu-prot`, `s-prot`, `pd-prot`, and `u-prot`, where multiple valid LOINC properties exist. For `l-prom`, I could not distinguish between the relative (%) and absolute (#/vol) counts without a unit. The qualitative `u-prot-o` code was specific enough to map even without values.

I made an inference for `du-prot` with unit `mg` (row 3781), interpreting it as `mg/24h` based on the value distribution and consistency with other `du-prot` rows. This seemed a very safe and necessary interpretation to make the data usable. The candidate list was comprehensive for this group.

#### Group 138

This group was straightforward, focusing on 'Uraatti' (Urate) measurements. The majority of codes were for serum or plasma (`S-`, `P-`, `fP-`), and were easily mapped to the common LOINC concept `Urate [Moles/volume] in Serum or Plasma` (3026493). The provided value deciles and reference ranges were invaluable, allowing for confident mapping even when the stated `UNIT` was clearly wrong (e.g., `mmol/l` instead of `umol/l` for plasma urate) or when the specimen prefix was missing.

Specific mappings for 24-hour urine (`dU-`), spot urine (`U-`), and synovial fluid (`Sy-`) were also successful when sufficient evidence was present. 

Two rows (`3921` for `Sy-uraat` and `3924` for `U-uraat`) were left unmapped. This was the correct action according to the instructions, as they had only the test name as evidence (`evidence_level: name`) and lacked a unit or value distribution. This made it impossible to distinguish between the `[Moles/volume]` and `[Mass/volume]` concepts available in the candidate list.

The candidate list was excellent and contained all necessary concepts for mapping the identifiable rows. The `loinc_name_guess` was generally accurate and provided a good starting point.

#### Group 142

This group was dominated by urine creatinine ratios. The main challenge was distinguishing between different LOINC properties ([Mass Ratio], [Molar ratio], [Ratio]) for the same analyte pair. For albumin/creatinine and protein/creatinine, the unit was decisive: `mg/mmol` was mapped to the widely used `[Mass Ratio]` concepts (like `3034485` and `3001582`), as this unit is typically converted to `mg/g`. The `g/mol` unit was mapped to `[Ratio]` concepts (`3020682`, `3045462`) as it's a direct mass/moles measure. Rows with `evidence_level: name` could not be mapped for these ratio tests because the property was ambiguous without a unit or values, which is the correct outcome according to the instructions. The codes `u-makrof` (macrophages) and `u-sakkaa` (sediment) were straightforward to map. The candidate list was comprehensive for these tests.

#### Group 146

This group covered several common urinalysis tests: ketones, specific gravity, crystals, cytology, and collection duration. The Finnish codes were mostly clear abbreviations. The `LongName` property, when available, was very helpful in confirming the meaning (e.g., `suhteellinen tiheys` for `u-suhti`).

The most interesting case was `u-keto-de` (row 4152), where the name suggested ketones but the values unequivocally pointed to collection duration in minutes for a 24-hour sample. I mapped based on the values, assuming the code was a localism or a data entry error. The `loinc_name_guess` was correct for this row, which was crucial.

Distinguishing between generic concepts and method-specific ones was key. For `u-keto-o` and `u-suhti-o`, the `-O` suffix (qualitative/semi-quantitative) was used to justify selecting a more specific `by Test strip` concept. For the plain codes without the suffix, the more generic concept (without a specified method) was chosen. Panel codes (`u-tutk-1`, `u-tutkesi`) were correctly identified as ordering panels rather than reporting single results.

#### Group 150

This group consisted almost entirely of microbiology culture tests, plus one calculated GFR. The Finnish laboratory codes were highly structured, with prefixes for specimen (e.g., `f-` for feces, `b-` for blood, `sk-` for skin) and suffixes for method (`-vi` for culture, `-vr` for stain, `-em` for electron microscopy). This systematic naming made mapping straightforward for most rows.

Key decisions and challenges included:
- Codes starting with `-` or having no prefix were mapped to concepts with a generic 'Specimen' system.
- For `hsvpvi`, the `p` for `pika` (rapid) was correctly mapped to 'Shell vial culture', a more specific method.
- For `gfr-e-epi`, I chose the CKD-EPI 2021 formula for non-black populations, as it's the current standard and most appropriate for Finland.
- One row, `ex-tbvrvi` (TB stain and culture panel in Sputum), could not be mapped because the candidate list lacked a concept for this specific panel and specimen combination. The generic panel for 'Specimen' was available but deemed not specific enough.
- For `ex-tbvi` (TB culture in Sputum), the best available candidate was for `Mycobacterium sp.`, which is less specific than `Mycobacterium tuberculosis` but is a very common and standard mapping for this test.

The candidate list was effective overall but had a few gaps, particularly for specimen-specific microbiology panels and some specific M. tuberculosis concepts.

#### Group 154

This group was largely straightforward. The suffix 'pika' (rapid) generally indicated a point-of-care or blood gas analyzer test, which for most analytes could be mapped to the standard LOINC concepts without a specific method qualifier. HbA1c measurements were present in both DCCT (%) and IFCC (mmol/mol) units; both were mapped to the same standard LOINC concept `3004410`, which is common practice. Two rows were unmappable due to a lack of quantitative evidence to determine the property. The two tissue pathology codes (`ts-ihpika`, `ts-padpika`) were also unmappable because the concept they clearly refer to (frozen section examination) was not present in the candidate list, indicating a gap in the search results.

#### Group 158

This was a straightforward group. The `beeta-1` and `beeta-2` globulin fractions mapped well to the standard electrophoresis concepts; the method was inferred as it's the standard way to measure these fractions. The cancer antigen tests (`vertca12-5`, `vertca15-3`, `vertca19-9`) were also clear. The `vert` part of the name likely means `veri` (blood), supporting the Serum/Plasma specimen. Per instructions, I chose the generic concepts without a specified method, as the local codes didn't provide one. `virtsamäärä` mapped perfectly to 'Volume of 24 hour Urine' based on the name, unit, and especially the value distribution which strongly indicated a 24h collection. All mappings were high certainty.

#### Group 162

This group consisted of various vitamin and bilirubin measurements. The Finnish lab code system is quite systematic, which made interpretation relatively easy. Prefixes like `fS-`, `P-`, `B-`, `U-` clearly indicated the specimen. Suffixes like `-vit` (vitamin), `-kj` (conjugated), `-bc` (binding capacity), and `-o` (qualitative) were also very informative.

Most rows were mapped with high confidence. A few key decisions were made:
- Vitamin B6 (`-b6-vit`) was mapped to the more specific `Pyridoxal phosphate` as this is the standard analyte measured, rather than the general `Pyridoxine`.
- Active B12 (`-b12-akt`, `-b12-tc2`) was mapped to `Holo-transcobalamin II`. This concept had a record count of 0, which is unusual, but it was the only semantically correct choice.
- Neonatal bilirubin tests (`-bil-lap`, `-bil-vt`) were mapped to the general `Bilirubin.total` concept, as patient demographics like age are not typically part of the LOINC concept name.

Several rows (4568, 4577, 4586, 4589) were left unmapped because they only had `name` evidence for a quantitative test. Without a unit, value distribution, or reference range, it was impossible to distinguish between molar and mass concentration concepts. This is the correct action to avoid making an unsupportable guess.

#### Group 166

This group was mostly straightforward, containing lymphocyte subset counts (absolute and relative) and a few specific serum chemistry tests. The absolute counts (prefixed `b-`) were easily mapped to `[#/volume]` concepts, handling both `e6/L` and `e9/L` units. The relative counts (prefixed `ly-`, meaning denominator is lymphocytes) were more complex. A perfect candidate `CD3 cells/Lymphocytes in Blood` was available for `ly-cd3`, leading to a high-certainty mapping. However, for CD4, CD8, and NK cells, only candidates with a `/cells` denominator were available. I mapped to these (`.../cells in Blood`) with medium certainty, noting the discrepancy between the `ly-` prefix and the LOINC denominator. A major gap was the absence of a candidate for `B-lymphocytes/Lymphocytes %`, which corresponds to all `ly-cd19` codes; these were left unmapped. The candidate list was also missing the specific concept for free T3 by dialysis with a molar property, forcing a choice for a less specific concept with the correct property. The `s-t4-vdi` and `s-tymidk` codes were perfect matches to available candidates.

#### Group 170

This group consisted entirely of patient-level procedures (`Pt-` prefix), mainly EKG, spirometry, and cytology. The local codes were generally clear and well-structured. 

The primary challenge was gaps in the candidate list for specific, common tests. I could not map `pt-ekg-15` because no 15-lead EKG concept was provided. I could not map `pt-polamb` (ambulatory polygraphy) because the only sleep study candidates were for full polysomnography or simple oximetry. For the spirometry tests with a bronchodilator (`pt-fvspido`, `pt-fvspird`, `pt-spird-x`), no specific LOINC panel was available, so I used a less-specific OMOP Extension concept (`Bronchodilatation test`) as a compromise. The mappings for basic spirometry, basic EKG/Holter, Pap smears, and body weight were straightforward and resulted in high-certainty choices.

#### Group 174

This group was a mix of standard chemistry, coagulation, and cardiac markers. The electrolytes (Na, K, Cl) and Lactate were straightforward. The coagulation tests for Antithrombin III (`p-at3`) and Prothrombin Time (`p-tt`) were identifiable by their units (`%`) and typical values, mapping well to a SNOMED concept for AT3 activity and a LOINC concept for Prothrombin activity.

The main challenge was with the cardiac markers. The numerous Troponin T (`p-tnt`) codes were successfully differentiated into high-sensitivity vs. standard tests based on the `ng/L` unit, which consistently pointed to the high-sensitivity LOINC concept `40769783`. In the case of `p-tnt-o`, the quantitative evidence from units and values was strong enough to override a conflicting `(kval)` label in the `LongName`.

Mapping for Troponin I (`p-tni-o`) failed. The evidence was contradictory: the `LongName` and `-O` suffix indicated a qualitative test, but the unit `ng/L` for one row clearly showed a quantitative high-sensitivity assay. The candidate list lacked the LOINC concept for high-sensitivity Troponin I, making a correct mapping impossible. This is a gap in the candidate list.

Several codes without units or values (`p-tnt(pi)`, `p-tnt-p`) were too ambiguous to map, as the assay type (quantitative, HS-quantitative, qualitative) could not be determined. Finally, one code (`pt-nkäsp`) was clearly not a laboratory test and was left unmapped.

#### Group 178

This group covered transferrin and carbohydrate-deficient transferrin (CDT). The candidate list was excellent and contained the correct concepts for both analytes and their common properties.

Mapping was straightforward for rows with sufficient evidence. All `transferriini` codes with units or values indicating mass concentration (`g/l`) were mapped to LOINC `3004789` (Transferrin [Mass/volume] in Serum or Plasma). The `s-desialotransferriini` code with a unit of `%` and corresponding values was confidently mapped to `3052708` (Transferrin.carbohydrate deficient/Transferrin.total in Serum or Plasma).

Three rows (5043, 5047, 5049) were left unmapped. All had `evidence_level` = 'name', meaning there was no unit or value distribution to determine the property. Since both 'transferriini' and 'desialotransferriini' can be reported with different properties (e.g., mass concentration, molar concentration, or ratio), and the name alone does not specify which, these rows could not be mapped to a specific concept as per the instructions.

#### Group 182

This group was relatively straightforward. The local codes were clear and mapped well to the provided candidates. The distinction between general Vitamin D ('d-vitamiini') and specific Vitamin D3 ('d3-vitamiini') was crucial and possible to make. Similarly, protein electrophoresis fractions ('fraktio') were clearly identifiable. I left two rows for Vitamin B12 unmapped because they lacked unit and value information, and since both molar and mass concentration concepts are common for this analyte, a choice could not be safely made. For tumor markers, which are almost universally measured in Units/volume, I did map the rows without units, but with medium certainty.

#### Group 186

This group was straightforward, consisting mainly of common hematology cell counts. The Finnish codes were clear, with prefixes (`B-`, `Li-`, `Pf-`, `Sy-`, `U-`, `fB-`, `L-`) indicating the specimen or type of count (differential). Most mappings were high certainty.

The key distinctions were:
1.  **Property**: Absolute counts (`e9/l`, `e12/l`, `e6/l`) vs. relative/differential counts (`%`) vs. microscopy counts (`u/field`). The unit and values clearly distinguished these.
2.  **Specimen**: When a prefix was absent, the specimen was inferred from the combination of test and unit/values (e.g., cell counts with units like `e9/l` and values in the millions are blood; counts per field are urine sediment). This inference felt safe and is a standard approach.
3.  **Fasting**: The `fB-` prefix was treated as `B-` (Blood), as fasting status is a patient condition, not typically part of the LOINC component for a basic cell count.

One minor ambiguity was the `fb-leukosyytit/ima` code (row 5273). The `/ima` suffix could not be reliably interpreted, but all other evidence strongly supported a standard leukocyte count, so I mapped it as such with medium certainty.

The candidate list was excellent and contained the correct concepts for all rows.

#### Group 190

This group was mostly straightforward, with many clear mappings for hemoglobin, platelets, and various immunoglobulins based on prefixes, units, and value distributions. The main challenge was the absence of crucial concepts in the candidate list, leading to several unmapped rows. Specifically, the correct concepts for Mean Corpuscular Hemoglobin (MCH, OMOP 3019898) were missing for rows 5404-5408 and 5410, which were clearly identifiable by their names (`e-hemoglobiini(massa)`) and unit (`pg`). Similarly, the concept for HbA1c in IFCC units (`mmol/mol`, OMOP 3040263) was missing for row 5400, while only concepts for NGSP units (`%`) were available. These gaps in the candidate list were the primary reason for unmapped rows that otherwise had strong evidence. Rows with `evidence_level='name'` were correctly left unmapped when the property (e.g., mass vs. molar concentration) was ambiguous.

#### Group 194

This group contained common chemistry tests. Mappings were generally straightforward for rows with units. The `viitasaari` suffix appears to be a location and was ignored. Strict adherence to the 'no borrowing' rule for rows with only a name led to leaving several rows unmapped, which is correct as the property (molar vs mass concentration) was ambiguous. The GFR tests required an assumption about the default formula (CKD-EPI) when it wasn't specified, leading to medium certainty. The most significant issue was the inability to map HbA1c in IFCC units (`mmol/mol`). The candidate list lacked the correct LOINC concept (likely OMOP concept 3045233 / LOINC 41995-2) with a `[Substance Ratio]` property, and the available alternative was incorrect and had zero usage, preventing a mapping for rows 5534 and 5536.

#### Group 198

This group was mostly straightforward. The local codes were well-structured, with clear prefixes for specimens (`aB-`, `cB-`, `vB-`, `S-`, `P-`) and specific terms for analytes (e.g., `standardibikarbonaatti` vs `aktuaalibikarbonaatti`). This allowed for precise mapping.

- The many variations of Red Cell Distribution Width (`E-kokojakauma`, `punasolujen kokojakauma`, etc.) were all successfully mapped to the same RDW-CV concept (`3019897`) based on the `%` unit and typical values.
- The distinction between serum/plasma folate and red blood cell folate was crucial. For row 5625 (`folaatti(fe-folaat)`), the very high `nmol/L` values were definitive evidence for RBC folate.
- The mapping of `laktaatti,verestä,pikatesti` (rows 5628, 5629) was suboptimal. The name clearly indicates a rapid test (`pikatesti`), likely on a test strip. While a LOINC concept for this exists, it was not in the candidate list. I mapped it to the generic blood lactate concept (`3047181`) as the best available option, noting the loss of method information.
- All other rows were mapped with high or medium confidence.


## sonnet

### 2_GuessLoincName

#### Group 1

All rows are anti-SSA (Ro) / anti-SSB (La) antibodies. Most have no unit or values, so I chose [Presence] for the rows flagged N/A and without a reference range. Rows 12 and 13 have reference ranges of 0–7 but no unit, so I guessed [Units/volume]. Rows 2 and 7 have u/ml, so I used [Units/volume]. The Ro52 and Ro60 rows are separate LOINC components. The -O suffix is absent throughout, so qualitative vs. quantitative was inferred from the A/N flags alone.

#### Group 2

All rows are tissue transglutaminase (celiac) antibodies. The main ambiguity is IgA vs IgG, and that is readable from the names. Most rows have no unit. I defaulted to [Units/volume], since the rows that do have a unit use U/ml. Some may be semi-quantitative or qualitative, and row 14 (a "keliakia" panel-like name) might be a presence result, so I wrote it as [Presence]. Row 24, "iggva", is read as IgG antibodies. Row 26, "igava:t", is read as IgA antibodies.

#### Group 3

Most codes are autoantibody or allergen-IgE tests with no unit or with unit u/ml. Qualitative/quantitative was decided from unit presence: rows with u/ml get [Units/volume]; rows with no unit get [Presence] or the plain unit-less form. "tuma" is the Finnish abbreviation for ANA (antinuclear antibodies). "Titre" gives [Titer]. Ambiguity: the unitless rows may be quantitative with the unit missing, so I guessed [Presence] for them. The sentromeeri-P/B naming is ambiguous (CENP-B vs. the generic centromere antibody).

#### Group 4

Group is two analytes: thyroglobulin antibodies (TgAb) and thyroid peroxidase antibodies (TPOAb). Names were clear. Most rows have no unit or values, so I defaulted to [Units/volume], which is the usual form for these assays. Typos such as "tyroideaperoksidaasi" and "tyroideaperoksidaasiva(tpoab)" were easy to read. Osatutkimus (partial test) rows were treated as plain tests. A reference range showing 0–40 in IU/ml supports the units property.

#### Group 5

Group mixes hCG (total vs free beta) with anti-RNP antibodies. The anti-RNP rows have no unit or values, so the property is a guess; the next step should choose between Presence, Units/volume and Titer. Row 83 has an N flag but no numeric values, so I guessed Presence. The hCG rows 79 and 80 share a code but differ in unit and values, and the wide values (up to 35000 U/l) suggest pregnancy or tumour-marker use. Free beta hCG at 21–130 ug/l looks odd, since pregnancy-screening free beta is usually in ug/l or IU/l.

#### Group 6

Rows are "osatutkimus" (sub-test) of a CBC/differential, so I named single tests, not panels. Units (e9/l vs %) decide absolute count vs fraction of leukocytes. The erythroblast row has all-zero values with a ≤0.02 range, so it is an absolute count. Rows 90 and 96 have no unit or values, so I copied the name from the same analyte. RDW as % could also be RDW-SD (fL), but the 12–14 % range fits RDW-CV. The code (p-ca) says plasma, but I used Serum or Plasma.

#### Group 7

The group is hematocrit (tilavuusosuus), MCV (keskitilavuus) and RDW (kokojakauma). Units are mixed: `%` and ratio for hematocrit, which LOINC would map to different concepts. Row 107 has reference ranges of 1.47–1.87 and 0.77–0.98, which don't fit hematocrit, so it may be mislabelled. Row 129 has no unit and no values, so it is named as hematocrit from the code text alone. I gave every row the Automated count method, but the codes don't state a method. Dropping it might retrieve the plain terms better. Row 114 (kokojakaumaprosentti) could be RDW-CV; I wrote the same name as the other RDW rows.

#### Group 8

All rows are white-cell differential components. Percent units map to the fraction-of-leukocytes form with no brackets. e9/l maps to [#/volume]. "act5diff" refers to the Beckman Coulter ACT5 analyzer, so I gave it an automated count method. The prefix is missing on many codes, and I assumed blood. Row 137 has prefix L (leukocyte) even though the analyte is a blood differential, so I treated it as blood. The "konediffi" rows have no values, so the unit was the only evidence.

#### Group 9

Main gotcha: codes with "l-" prefix and "absoluuttiset" in the name carry % units and percent-range values, so I named them as fractions of leukocytes (not absolute counts). The unit and values decided the property, not the name. Rows with no unit but a sibling-like name were named by the analyte alone, with the plain count property. Row 146 (erythroblasts) has all-zero values with no unit, so I left the property as a count. The prefix is missing on many rows, so I assumed Blood.

#### Group 10

Most codes here are "analyte, ordering context" (osatutkimus = partial test within a panel; erillistutkimuksena = separate order; diffiosatutkimus = part of a differential). I treated them all as single tests, not panels. Row 197 (fb-leukosyytitpvk) was decoded as fasting blood/foreign body, but the name is blood leukocytes within a basic count, so I used plain Blood. Rows with no unit or values got the plain count property by assumption. The units e6/l for urine cells are consistent with [#/volume]. The method "Automated count" was only added for the differential-context rows, which is a guess.

#### Group 11

Mostly differential counts. The % rows are named as fractions of leukocytes. Rows with `mikroskopointi` in the name got "by Manual count". Rows with no unit or values were named from the analyte alone. The urine screening rows (e6/l) look like flow cytometry counts, so I used [#/volume]. Without a unit, the `basofiilisetleukosyytit` row without a prefix could be either % or absolute, so the unit was the deciding evidence there.

#### Group 12

All rows are HDL or LDL cholesterol, with misspellings (kolestroli) and Serum/Plasma variants. I used the combined Serum or Plasma system throughout, except row 246, which names plasma explicitly. Rows without a unit were given the usual mmol/l form. LDL may be calculated or direct, but the code doesn't say, so I left the method off. Reference ranges such as 97221 in row 239 are junk upper bounds.

#### Group 13

All rows are albumin-corrected calcium. Rows without a unit are assumed mmol/l, matching the other rows of the same code, which the ranges support. The specimen is ambiguous: some codes say plasma, one says serum, and some say neither. I used Serum or Plasma where the code names no specimen.

#### Group 14

All rows in this group are ionized calcium, and the only thing that varies is the specimen. I gave every row a mmol/l property, including the rows with no unit. Their sibling codes are the same analyte, but I wasn't allowed to borrow units from siblings. Ionized calcium is almost always reported in mmol/l, so I used that as the plain default.

- **Specimen:** `pt-` (patient) and the bare `kalsium,ionisoitunut(...)` codes have no clear specimen, so I used Serum or Plasma. `(7.4)` and `(akt)` are pH-corrected or actual values. LOINC has separate terms for ionized calcium at pH 7.4, but I left that out of the name because the code doesn't say it clearly.
- **Fasting prefixes:** `fS`, `fP` and `fB` are still serum, plasma and blood.
- **Capillary blood:** I wrote plain Blood for `cb-`. LOINC has a capillary-specific system, but the plain term seemed the safer search target.

#### Group 15

All rows in this group are ionized calcium in mmol/l. The only real differences are the specimen and whether the code says the value is pH-corrected to 7.4 or measured at the actual pH (aktuaali). I added "adjusted to pH 7.4" as a method on the corrected variants, which could hurt the search if LOINC has no such method. Some codes use a hyphen-leading name with no prefix, and some are "pt-" (patient). I treated those as Serum or Plasma. Rows 287, 289 and the other no-unit rows are the same test as their unit-bearing siblings, but I named each row from its own code. Row 289 is probably the same assay as row 288.

#### Group 16

All rows are PSA variants: total, free, and free/total ratio. I used Serum or Plasma throughout, since LOINC's PSA terms mostly use it. Rows with no unit were named from the code and any values. Two things could trip up the next step. The ratio rows have values in % and are LOINC "Free/Total" terms, not [Mass/volume]. The unsuffixed "prostataspesifinenantigeeni" is assumed to be total PSA. Rows 316 to 329 carry no clear specimen, and I assumed serum or plasma for them. The "(pi)" suffix in row 316 is unclear; it may mean a local lab, so I ignored it.

#### Group 17

All rows are CRP. Most are mg/l, so Mass/volume. The "herkkä" rows are sensitive CRP, but their value ranges (0.25–6) are only mildly low. Rows with no unit and no values (name only) were given the same plain CRP name. The point-of-care variants (pika, vieritutkimus) were left as the plain term, since LOINC usually does not separate them by method.

#### Group 18

Two analytes in this group: transferrin iron saturation (%) and soluble transferrin receptor (mg/l). Parenthesised suffixes such as (pi), (ko), (fp-trfesat) and (4606-trfesat) are local aliases and do not change the analyte. I used Serum or Plasma throughout. The LOINC property for iron saturation is probably [Mass Fraction] or [Pure number fraction], so the next step should check candidates. Rows with no unit were named from the analyte alone.

#### Group 19

Group covers D-dimer, eGFR, NT-proBNP/BNP, celiac screen, protein fractions and LDH isoenzymes. D-dimer unit mg/l could be FEU or DDU, which is unknowable here. Rows 403-405 say "b-tyypin" (BNP), but the "(32-)" tag suggests the BNP 32-amino-acid form, so I named it BNP. Row 406 is the N-terminal propeptide. The celiac screen was named as a panel because of the "sis." (includes) wording.

#### Group 20

Most rows have only a name, with no unit or values. I treated the blotting tests as qualitative [Presence] and named the specific antibody from the Finnish text. Row 421 is "IgM confirmatory" for Borrelia. I guessed the method from the AU/ml unit, which may be wrong. The "sklerodermatutkimus" rows (420 and 436) look like a panel, so I named them as panels. Some codes (439–442) have no prefix, but the name says "s-ana", so I used Serum. The identical n values across rows 423, 425 and 429–431 suggest they belong to one ordered panel.

#### Group 21

All 15 rows in this group are calculated free testosterone, apart from the two "prosentti" rows (447 and 455). I read those two as the free fraction as a percent of total testosterone. I mapped them to a mass ratio, but a plain `[Ratio]` or `[Fraction]` term might fit better.

Some rows have no unit and no values (445, 453, 457). I gave them the same name as their sibling rows because the code text says the same thing. Row 453 adds "herkkämenetelmä" (sensitive method). I did not add a method for it, to keep the query plain.

Rows 444 and 456 have values around 100–450 pmol/l. That fits free testosterone in pmol/l, although the reference range for men looks too high for free T.

#### Group 22

Perusterveyspaketti* codes are a health-check package prefix followed by an abbreviated analyte (alat = ALT, gt = GGT, krea = creatinine). Units made the property clear. The "perusverenkuvajatrombosyytit" codes are a CBC with platelets (panel), with no unit or values. The CRP "vo:n yhteydessä otettu" row is a CRP drawn with another test. Specimen was guessed as serum or plasma.

#### Group 23

All rows are FSH (follitropin). Units u/l and iu/l are both arbitrary units per volume. The suffixes (PI), (KO) are probably local qualifiers, so I ignored them. Row 473 has no prefix, so I used Serum or Plasma.

#### Group 24

Row 485 "klotsapiini" is read as clozapine (Finnish spelling; nmol/l values of 1000-2000 fit clozapine). HE4 is mapped to "Epididymal secretory protein E4". Row 493 has no unit but values of 2-6 with ranges of ~1.5-3.9 suggest a different unit or assay than row 492 (mg/l, ~1). The property is kept the same because the unit is unknown. Row 491 uses direct LDL, which a method term could also capture.

#### Group 25

Row 505 is an administrative billing label (lisävastauslaskutus), so I left it empty. The PAPP-A units (mU/l) and the TTR row are guesses. TNT point-of-care rows are unclear, since the qualitative and quantitative forms share one code. The "pikatesti" rows have a blank-unit twin, and it is unclear whether that twin differs from the unit row. Reference ranges and units were mostly absent, so I picked the plainest property.

#### Group 26

Most codes here are readable from the Finnish words. Rows 540–541 (e-hemoglobiini massakonsentraatio) have values around 330 g/l, so they are MCHC, not hemoglobin. I still named them as hemoglobin in red cells, going by the code text. They would be better named as MCHC. Rows 549–550 (hemoglobiini, pikatesti) have no unit-share ambiguity, but row 550 has no unit and its values are in g/l. The system for the verikaasulaite (blood gas) codes is a guess: capillary, venous or arterial blood follows the Finnish word. Hemoglobin A1c in mmol/mol is the IFCC form. INR is a plain ratio with no unit in the name. A table of canonical LOINC names for the common Finnish analytes would help, as would checking values against the named analyte.

#### Group 27

Most rows were clear enzyme or ratio names. Rows with no unit (e.g. 571, 574) are the same analyte as their sibling, so I gave them the plain form. The C-peptide codes mention "proinsuliinin" (probably "proinsulin-stimulated", or a truncated phrase), so I treated them as plain C-peptide with a meal-timing qualifier. The 593 values (37–117) look like a different unit or scale from the other ALAT rows, which sit around 13–55. Even so, I kept the activity property. The B12 "transkobalamiini II:eensitoutunut" is holotranscobalamin. The pmol/l unit and the 58–203 range fit that reading.

#### Group 28

Many codes here lack a specimen prefix (ana, ph, crp, hgb), so I had to infer the specimen from typical use. The tb1/tb2 codes are ambiguous. I read them as TSH-receptor antibodies from the IU/ml unit and a reference range of about 0.35, but they could be something else, such as thyroglobulin antibodies. The same goes for "-ana", which I read as ANA from its Finnish long name ("-Tuma, vasta-aineet"). The pH row could be blood or urine. Its values of 7.33–7.44 point to blood, but the reference range of 5–7 suggests urine. The %-unit hematocrit has values in fractions (0.34–0.46), so the unit is probably wrong and the real unit is a ratio. Specimen prefixes and Finnish long names would help more than the unit column.

#### Group 29

Codes here are bare hematology abbreviations with no prefix (eo, eos, mono, mch...). I assumed blood. The unit ('%' versus e9/l) decides between a fraction and a count. The 'eos' rows with no unit or values default to a count. The 'mchc' values of about 330 g/l point to a mass concentration. 'hbov' is read as human bocavirus, which is a guess. 'mda5' is read as an anti-MDA5 antibody.

#### Group 30

Ambiguities: p-tt (% unit) is likely the Owren-type thrombin-time/PT-like "Tromboplastiiniaika" in % — it could be PT INR-related (Quick), but the long name says tromboplastin time, so I guessed thrombin time; a search for prothrombin time activity may be better. p-tnl/p-tni/p-tnt/p-tnih are troponin I/T variants with mixed ng/l and ug/l units; high-sensitivity status is unclear. p-ttr is probably transthyretin (prealbumin), but % is odd. Dotted/dashed suffix variants (p-aptt., p-tt-) are legacy local codes. Rows without units were given the plain analyte property.

#### Group 31

Ambiguities in this group:
- `ap-cl` was decoded as "Clearance", but the values (96–114 mmol/l) show it is chloride. The prefix `aP` probably means arterial plasma, so I named it as arterial blood.
- The codes `p-k.`, `p-k:` and `p-cl:` have stray punctuation. I read them as potassium and chloride.
- `p-ps` was decoded as "Basic screening", but it is protein S. Values in % point to an activity assay.
- `p-pi` is inorganic phosphate, and `p-pp` is pancreatic polypeptide (I assumed this from the Finnish long name).
- The same code often appears with and without a unit, with similar values. A row with no unit still gets the name implied by the code.
- Suffix decoding is unreliable. A hint such as "the suffix decode conflicts with analyte values" would help.

#### Group 32

Most rows were pairs of the same code with and without a unit. I named the unitless rows the same way as their unit-carrying partners, because the analyte and specimen are explicit in the code. Two codes were ambiguous:
- `pneag` has no prefix. I guessed pneumococcal antigen in urine, but the specimen could instead be a respiratory sample.
- `pt-ekg` is an ECG study. I named it as a panel, but a LOINC EKG impression term might fit better.

The pleural differential codes (`pf-makro`, `pf-meso`, `pf-mn`, `pf-pmn`) have `%` units but no LongName. I assumed they are fractions of leukocytes, so I wrote them as ratios with the brackets left off. A LongName or a list of the code's source systems would have helped most.

#### Group 33

Mostly Na/K electrolytes across specimens. Ambiguities: `ab-`, `cb-`, `vp-` prefixes (arterial blood, capillary blood, venous plasma) were guessed; `ap-` was read as arterial plasma and named as arterial blood, which is uncertain. `crp,tk` was assumed to be a plain CRP. `crp-p` carries an "upright" suffix that is clearly a mis-decode of the `-P` plasma suffix. `p-nak` is a Na+K bundle, so it was named as a panel. `fp-ck` and `cp-` could not be resolved with certainty. The `Native preparation` suffix is also a mis-decode from `-na`, so it was ignored.

#### Group 34

Most rows are leukocyte differentials and CSF markers. The `-lymph` and `lymf` rows have no prefix, so I assumed blood. The `%` rows are read as fractions of leukocytes and the `e9/l` rows as counts. The CSF rows with no unit appear to mix units: li-alb and li-igg have values in both mg/l and g/l ranges, so I named them mass concentration. `lämpöt.` is a temperature with no specimen, so it is a guess. The same code often appears with and without a unit, and the no-unit rows only carry the name.

#### Group 35

Many codes are bare abbreviations with no unit or values (enaab, reuma, kissa, tif1y), so guesses are based on the Finnish mnemonic. The ascitic-fluid prefix `as-` maps to peritoneal fluid, which is a guess. Albumin in nu-alb was read as a rate in µg/min. Rows for cu-alb have no unit, so I used mass concentration. `kissa` is read as cat dander, which fits the allergen-IgE style values in U/ml. `trpaab` is read as Treponema pallidum antibodies, which is a guess.

#### Group 36

Most codes here are easy to read: fP-/fS- followed by an analyte. Several were ambiguous.

- **fp-ctx / fs-ctx:** I read it as CTX, the collagen C-telopeptide bone marker, and the µg/l values fit that. There was no LongName to confirm it.
- **fp-ph / fs-ph:** The values (7.3–7.4) are blood-pH-like, which is odd for serum or plasma. I used the plain "pH of …" form.
- **fs-ct:** The suffix decoding says "confirmation", but it is really calcitonin. The "CT" was misread as a suffix.
- **fs-pp:** I read it as C-peptide ("haimaperäinen peptidi", pancreatic peptide), not pancreatic polypeptide.
- **fs-gh:** It has two units, mU/l and µg/l, so I gave it two properties.
- **fs-cga ug/l (row 907):** This row has only 11 records, so it may be a unit error. I named it with a mass property because the unit says so.
- **fp-pth:** The ng/l and pmol/l rows are the same analyte under different properties.

Rows without a unit repeat the analyte's usual property.

#### Group 37

Most codes here are pH in different blood specimens, with the specimen set by the prefix (ab = arterial, cb = capillary, vb = venous, mb = mixed venous, ua/uv = umbilical artery/vein). Some calls were guesses:
- `zb-ph` is "central blood". I used plain Blood, but Venous blood may fit better.
- `mb-ph` was read as mixed venous.
- `u-phv` was read as a urine pH test-strip variant.
- `b-pb` values are around 0.1 µmol/l, so I treated it as lead in µmol/l. The rows with no unit are an assumption.
- `pi` is inorganic phosphate. `du-pi` has no unit or values, so its quantity (mass per time) is a guess.
Sibling rows with different units and low unit_share are probably data-entry noise.

#### Group 38

Several codes here (cu-vm, du-vm, du-vmml) aren't analytes. I read "vm" as virtsan määrä (urine volume). The values are 300–1100 ml for cu-vm and 1000–3000 ml for du-vm, which look like volumes. cu-vm may not be 24-hour, so I guessed its name. Rows with no unit take the analyte's usual unit. du-moma is MOMA, which LOINC calls vanillylmandelate (VMA). "Kloridi" has a Clearance suffix in the decoding, but that is probably a mis-decoding of "-cl", so I treated it as chloride. P-Mg and S-Mg both map to Serum or Plasma.

#### Group 39

Most rows are hemoglobin variants differing by specimen prefix (ab/cb/vb/ua/uv). Ambiguities: ab-chb/mb-hb (chb = cHb, mb unclear), p-hb in mg/l is free hemoglobin (values 30-130 mg/l), but p-hb with no unit has values around 140 (g/l-like), which suggests mixed units. hCG in U/l vs IU/l are treated the same. mi-2b is unreadable (probably anti-Mi-2 antibody, but I left it empty). Units for HCG are hard to tell between total and beta subunit.

#### Group 40

Group mixes bilirubin, base excess (BE) and BNP across specimens. The `-bil` and `-bnp` rows have no prefix, so I assumed serum/plasma. `probnp` is read as NT-proBNP. `mb-be` is read as mixed venous blood, though it could be something else. For `p-bnp` in ng/ml, the unit is likely mislabelled. I kept it as Mass/volume. Rows without a unit were named from the analyte alone.

#### Group 41

Main ambiguity: b-la / b-lap are "Lasko" (ESR), not lymphocytes, so the "la" prefix-like readings are misleading. For ESR I omitted the bracketed property and system; a better guess would be "Erythrocyte sedimentation rate [Length/time]..." but I'm unsure of the exact LOINC form. b-ly rows without a unit are ambiguous between count and percent; I guessed count for the unit-less rows. Lymphocyte codes like b-lym, b-lyp are variants of the same analyte. The l- (leukocyte) prefix is probably blood too.

#### Group 42

Several codes are ambiguous. `-cdt` has no prefix but is a mg/l CDT, which I read as serum. `-nt` is probably nuchal translucency in mm. `b-cl` is decoded as "Clearance", but the Finnish name is chloride and the values are about 105 mmol/l. `b-intem` is a ROTEM assay and I guessed clotting time. Rows with no unit or values got the plain property of their sibling analyte. That was a guess, because the data doesn't confirm it.

#### Group 43

Group is clean: immunoglobulins, insulin, IL-x, IGF-1. Unit-less rows were named the same as their sibling-unit counterpart, which is only reasonable because the analyte's usual unit is well known (and the reference ranges match). Ambiguities: s-igd has g/l and mg/l rows (both mass/volume); s-ige u/l vs u/ml are both Units/volume; IL-6/IL-8 in ng/l is mass/volume. Insulin mU/l is treated as Units/volume (LOINC has 'Insulin [Units/volume]').

#### Group 44

Most rows were readable from the Finnish LongName. Some points were uncertain:
- `s-igf1sds` is labelled nmol/l, but its values run from -2 to 2 and the reference range is [-2,2]. So it is an SDS score and the unit is wrong. I wrote it as a standard deviation score.
- `du-iglck` and `du-iglcl` carry no unit. Their values look like g/l or g/24h, so I used [Mass/volume] for those two.
- `du-iglc` has no unit and no values, so I used [Mass/time] as a guess.
- `s-igg-sc` could be a panel or a single subclass result. I wrote it as a panel.
- The IGH gene rearrangement rows have no property evidence, so I used [Presence].
- The prefix `Bm` means bone marrow.
- It would help to know the unit for the 24-hour urine tests, and whether the volume was recorded.

#### Group 45

Many rows lack units; named the analyte and used the ordinary property. Ambiguities: s-ana titre vs. qualitative (no unit rows -> Presence guess), s-ast is antistreptolysin (not AST enzyme), s-asta antistaphylolysin, s-ace unit U/l, s-ipro unit mmol/l. s-ffa assumed free fatty acids; s-fpsa free PSA.

#### Group 46

Most rows in this group were easy to read: the analyte is clear from the code, and the unit and values back it up. The main ambiguities:

- `l-mon` is a leukocyte-prefixed monocyte count. It appears with both % and e9/l, so I named the fraction and the absolute count as separate concepts.
- `b-mn` is manganese in blood, not mononuclear cells. The umol/l values around 0.1–0.2 fit manganese.
- `sy-mn` and `sy-pmn` are mononuclear and polymorphonuclear cell percentages in synovial fluid. The code doesn't say what the denominator is. I assumed leukocytes (nucleated cells).
- `s-gen` and `s-van` rows with no unit are most likely the same analytes. I gave them the plain mass concentration anyway.

#### Group 47

Most codes here were clear. s-c3h and s-c4h are guesses (likely nephritic factor or a C3/C4 variant), and s-cenp is probably CENP-B antibody. The s-ca g/l row is probably a unit error, so I named it as a mass concentration. s-cl has a "Clearance" suffix that comes from a wrong decode, because it is really chloride. s-hcrp and s-ucrp are high-sensitivity CRP, and their values of 0.4–10 mg/l fit that. I added the high-sensitivity method to those names even though the code doesn't spell it out.

#### Group 48

Most codes here are readable from the `s-` prefix and the analyte abbreviation. Ambiguous ones:
- `s-pi` is probably phosphate (S-Pi, in mmol/l), but I'm not certain.
- `s-lh` appears with both IU/L and U/L, so I gave both `[Units/volume]`.
- `s-ph` is a blood-gas style pH.
- `s-tni` has mixed units (ng/L and ug/L), so the mass property is a guess.
- `s-t3ab` has no unit, so I used Units/volume as the guess.
- `sae1` has no readable analyte, so I left it empty.
The unit-less duplicate rows add nothing, and the same name is the best guess for them.

#### Group 49

Mostly straightforward. Ambiguities: s-suoli (intestinal ALP guessed from "suoli" = intestine), s-ld-N fractions (% unit → mass fraction), s-salis with mixed mmol/l and umol/l units, and the -d suffix in s-t4-vd (guessed dialysis). Jo-1 is untyped: unit u/ml in one row, otherwise unknown, so the property is a guess.

#### Group 50

Several codes are guesses: p-fsl (seconds, ~26 s, probably a clotting time such as APTT, but "fsl" is unclear), s-kipa (probably PSA-related, since "kipa" is unclear), and s-kryopre (cryoprecipitate analysis, unit g/l). The FISH rows have no unit or values, so I named them as generic FISH studies. TSH appears with several unit spellings (mIU/l, mU/l, U/l), all of which I treated as Units/volume. A longName or a unit-corrected hint for the unclear codes would help.

#### Group 51

Most rows were readable. Ambiguities: `mugwort` is my reading of `pujo`, which means "Pujo" in Finnish allergy naming (w6 = mugwort). Eosinophil `%` rows could be blood or body fluid, and I took the system from the prefix. `l-eos` (leukocyte prefix) was mapped to blood. `-eos` with a ratio unit has no prefix, so I assumed blood. For `-rf` rows I guessed rheumatoid factor in serum or plasma. The porphyrin rows have no unit, so I guessed the property.

#### Group 52

All rows are OGTT glucose time points (0, 1h, 2h). Specimen is unknown (no prefix), so I defaulted to Serum or Plasma. `glukr`/`glukras` probably mean glucose load or "rasitus" (stress test). I assumed 75 g load, but the dose is not stated. The `gluk0` 93% unit share is fine. The 120-min rows have no unit, so I read mmol/l from the magnitudes.

#### Group 53

Group is all glucose variants. The main ambiguity is the timed OGTT codes (120m, 1h, 2h, 60m): I guessed post-dose glucose challenge, with specimen uncertain. oma-gluk and pika-gluk mean self-measured and point-of-care glucose, so I used capillary blood. u-gluk with no unit has values 0–4, which looks like semi-quantitative dipstick results, so I used a Presence name. Reference ranges and fasting prefixes helped. The Foreign body prefix decode for fb is wrong, since fb means fasting blood.

#### Group 54

All rows are fasting plasma glucose variants. The suffixes 0, 0h, 1 and 2 probably mean time points in a glucose tolerance test. I named 1h and 2h as post-dose challenges and left 0h plain. The nmol/l row looks like a unit typo for mmol/l, since its values are about 5. The "-o" suffix on fp-gluk-o carries numeric values, so I kept it quantitative. The "-p" suffix (upright) is probably not meaningful for glucose, so I ignored it. fb-gluk-o is read as qualitative blood glucose.

#### Group 55

Most codes are glucose OGTT time points (0h/1h/2h) or glucose in plasma, capillary blood, or urine. Suffixes such as -vt, -sn, -po and -a2 are ambiguous, so I used plain glucose names for them. The `pt-gluk-r*` rows have no unit or values, so I named them as tolerance-test panels. Reference ranges and test_outcome helped little here. Codes where the unit is empty look like the same test as their sibling rows, but I judged each row on its own evidence.

#### Group 56

Most codes are plasma glucose variants (p-gluk, p-gluc, timed OGTT points /0, /30m, 60). `pf-gluk` decoded as pleural fluid, but the values (median about 5.7 mmol/l) and the reference ranges look like fasting plasma glucose. In Finnish, `Pf` may instead mean fasting plasma. I kept pleural fluid because the prefix decoding says so, but this is uncertain. `p-glkg` is glucagon, not glucose. `p-glukp` may be post-prandial, which is a guess.

#### Group 57

Group is all glucose variants. Timed codes (1h/2h/120/0h) were mapped to OGTT challenge names; other variants (pik = capillary, poc, hoi = care/treatment, tk) were mapped to plain glucose. Row 1606 (pt-glukr2h) has no unit or values, so the property was guessed. Row 1574 (b-gluk/pik) is capillary blood but was named as plain Blood. Some codes such as glukgr2, glukoma and glukhoi are ambiguous.

#### Group 58

Group is glucose variants. Main ambiguity is the sampling time (fasting, 0 h, 2 h OGTT) and whether the fasting qualifier belongs in the name. I used "--fasting", "--pre dose glucose" and "--2 hours post dose glucose" challenge forms. The `nmol/l` row is almost certainly a typo for mmol/l. `u-glukoosi(kval)` with the unit `estimate` and with no unit are the same qualitative or semi-quantitative test, so I gave both the urine `[Presence]` name. Prefix `fp` (fasting plasma) maps to Serum or Plasma. Knowing which rows come from OGTT panels would help.

#### Group 59

The group is mostly ANCA variants (c-/p-ANCA, PIK/PIKA, -T, -AB). Prefix `c-` is part of "c-ANCA", not a specimen code, so rows 1634–1635 and 1636 are not "C" for another specimen. `munanvalku` is Finnish for egg white (ovalbumin); I guessed IgE from the U/ml unit, which is an assumption. `b-angap` and `p-angap` are anion gap, and the negative deciles in row 1633 look like bad values. `-pik`/`-pika` probably means PIK/PIKA (a local lab abbreviation, unclear), so I guessed a units/volume property. Without LongNames for most ANCA codes, the titer vs. presence choice is a guess. LongNames or specimen-specific method notes would help.

#### Group 60

Most rows had no unit or values, so properties are guesses from the analyte. The first three codes have no specimen prefix, because the leading '-' is empty. I assumed nasopharynx for the influenza antigen tests; the ps- rows (pharyngeal secretion) back this up. Row 1671 (A and B) is written as a panel. The s-infliab and s-infli rows have both unit and unitless variants. I treated these as the same analyte.

#### Group 61

Names are autoantibody abbreviations (RNP, RNP70, RNA pol III, ribosomal P). The suffixes bbl/bi probably mean immunoblot, which is a guess. Most rows have no unit or values, so I chose properties from the unit when one was present and otherwise from the plainest form. Reference ranges like [0,7] suggest quantitative U/ml results, even though the rows with no unit are mostly flagged as missing.

#### Group 62

Many codes are local variants (suffixes like -a, -bbi, -jt, -se) that are impossible to decode; I guessed the family (ANA or ENA antibodies). The "dnan" codes were read as dsDNA Ab, from the LongName "DNA, natiivi". Rows with no unit and no values were given the plainest property. Where ENA or ANA has a numeric unit, I used [Units/volume].

#### Group 63

Group is Scl-70 and CENP-A/B antibodies. "(ib)" and "bl" were read as immunoblot, which is a guess. Rows with no unit or values default to [Presence]. s-scl70ab without a unit has values around 1 and 97% missing, so it is probably a quantitative assay in U/ml, and I named it that way. Specimen was assumed to be serum for rows without a prefix.

#### Group 64

Most rows have no unit or values, so I used [Presence] for the antibody tests, which is the usual form for CSF antibody screens. The Li-HSV1/HSV2 rows could map to either "Human herpesvirus 1/2" or "Herpes simplex virus 1/2", so the search may need both. The s-vzvabg row has four different units (IU/l, mIU/ml, titre, U/l). The values suggest the IU/l and mIU/ml rows are quantitative. The IgM row (s-vzvabm) has values around 0.1–0.5 with a reference range up to 0.89, so it is probably an index rather than units/volume. I kept [Units/volume] for it, but an index/ratio property could fit better.

#### Group 65

Most rows are CSF (Li) tests. The main ambiguity was li-/s-alb, which is the CSF/serum albumin ratio; the unit mg/g and values 3–11 fit a ratio. Blank-unit rows with ~100% missing values are probably qualitative or titre-style results, so I guessed [Presence] for those, but some may be quantitative (for example Borrelia IgG/IgM, where the reference range <3 hints at an index or units). The li-eryt-1 and li-eryt-3 codes are the cell counts in tubes 1 and 3. The li-fostau name was read as phospho-tau 181, which is a guess.

#### Group 66

These `y.` codes have no unit, values or long name. I read `ent` as Enterobacterales and `pse` as Pseudomonas. I guessed the trailing letters (`aba`, `abg`, `abm`) are antibiotic-group or panel codes, but I couldn't decode them. The names are therefore generic susceptibility guesses, and the MIC method is a guess too. A code table for the local `y.` prefix would help.

#### Group 67

Names are readable from the abbreviations (chpn = Chlamydia pneumoniae, mypn = Mycoplasma pneumoniae). Units are often missing; I used [Units/volume] where reference ranges or values point to a quantitative assay. Rows without a suffix and without a unit (e.g. s-chpnab, li-*) were guessed as [Presence]. Rows with a unit but no values (au/ml) are likely the same assay as the u/ml rows.

#### Group 68

Most codes here are serology (Borrelia, Toxoplasma, pertussis, measles). Borrelia IgG/IgM codes borabgv/borabmv are read as Borrelia burgdorferi IgG/IgM, but I'm not certain of that. The `jt` codes (s-borabgjt, s-borabmjt) are likely immunoblot (jatkotutkimus, a confirmatory test). Rows with no unit and mostly missing values are probably qualitative or semi-quantitative, so I guessed [Presence] or [Units/volume] from the values and flags. Toxoplasma avidity values near 0.4 to 84 look like a % or index, so that guess is uncertain.

#### Group 69

Many codes are cryptic (asfuabe, asveabg, statabg, stchabe). I guessed: asfu = A. fumigatus, asve = A. versicolor, stat = anti-streptolysin/ASTA, stch = unclear. Trailing 'e'/'g' probably = IgE/IgG. Context such as units for sibling rows was not borrowed.

#### Group 70

Many codes here are local suffix variants (bl, bi, anbi) that probably denote lab-specific panel or result flavours (e.g. "bl" for a blot assay). I treated them as qualitative presence tests. straag-o has no prefix, so I guessed it is a Strep A antigen test, and the specimen is uncertain. The units on s-jo1ab and s-ssaab were u/ml on only a small share of records. The rest had no unit, but their values and ranges were similar, so I gave both the same name.

#### Group 71

Several codes are cryptic. I guessed s-chglabe and s-rhglabe as Chlamydia and Rubella IgG, and I'm unsure of both. I read the s-hcg-b* family as free beta-hCG. Values in ug/l at 20–130 look odd for free beta-hCG; they may be a different assay or unit. I treated s-tygl-va as thyroglobulin, not its antibody, because of the "va" (vapaa) ending. Its values of 6–548 are plausible for thyroglobulin in ug/l, but the unit is u/ml. The a1–b2 globulin values (g/l) look more like total protein fractions than the real fractions. They may be mislabelled, but I named them as globulin fractions.

#### Group 72

Most codes in this group are antibody tests whose names can be read from the Finnish LongName. The unit column was often blank, so I defaulted to `[Units/volume]` for quantitative antibodies. Several rows show more than one unit for the same code, such as `u/ml`, `iu/ml`, `au/ml` and `eliau/ml`. LOINC may not separate these units, so they probably map to the same term. I made some guesses:
- `s-fumoabg` could be a fungus or mould antibody; I guessed Fungus.
- `s-clclabg` is probably Chlamydia, but I'm not sure.
- Codes ending in `k` (`mpoabgk`, `pr3abgk`) are unclear. They may be a control, a confirmation or a quantitative variant.
- `s-cmvab` has only N and A flags and no values, so I treated it as qualitative.
- `s-cv19ab*` is probably qualitative.

#### Group 73

Most codes here are serology (Finnish "vasta-aineet" = antibodies). Several rows have no unit and no values, so property was guessed from the analyte's usual form. Some codes are ambiguous: s-pespabg could be pneumococcal polysaccharide Ab, s-evirab could be rabies or another virus, and s-pavaabe and s-pebrabe are my best readings. The same code appears with units (u/ml, titre) and without, so a titre/units split was guessed. The unit "titre" on EBV and H. pylori is probably a data-entry issue.

#### Group 74

Most rows here are antibody tests with no unit, so I guessed titer as the usual form. s-histab with u/ml looks like a quantitative histone antibody test. The groups pair a unit row with a unitless row for the same code. I read s-sital as citalopram, because "sitalopraami" is the Finnish spelling. A LongName was missing for the mito-ab codes, so the abbreviation alone had to carry the reading.

#### Group 75

Most rows in this group are autoantibody tests, and the abbreviations are readable (TPO, CCP, GAD, MPO, Sm). The ambiguous ones are the following:
- **`siliab` (row 2105):** I guessed islet cell Ab. It could be something else.
- **Qualitative, titre and unit rows:** The same code appears with a titre unit, a U/ml unit and no unit. Titre units seem the least certain. I gave `[Titer]` to the titre rows, `[Units/volume]` to the U/ml and IU/ml rows, and `[Presence]` to rows that have no unit and no values.
- **`s-myosab` (row 2091):** I treated it as a myositis antibody panel, but it may be a single test.
- **`ts-fnab` (row 2106):** The code is a tissue fine-needle biopsy. I named a cytology study instead of an analyte.
- **`p-tpoab` (rows 2061–2063):** The prefix says plasma. I used `Serum or Plasma`, which is the usual LOINC system for this test.

A decoded `LongName` or a method note would help on the no-unit rows.

#### Group 76

Many codes here are truncated (s-keliab, s-trciabe, s-trviabg) and I guessed them: keliab as celiac antibodies, trciabe as T. cruzi, and trviabg as a guess based on trichinella. These three are low confidence. s-achr-ab in nmol/l gave a mass-style value range (0.25 cutoff), so I used Moles/volume. The unitless rows have mostly missing values, so I took the property to be Presence, or Titer for smooth muscle Ab. The IgG/IgM class is not stated for most antibody codes.

#### Group 77

Mostly infectious-serology codes, easy to read. Ambiguities: the vt- prefix means point-of-care, and the specimen is unknown (serum or whole blood), so I guessed Serum. Most rows have no unit, so I assumed qualitative [Presence]. The s-hibab row with mg/l was named as a mass concentration. Rows with `A` flags and no numeric values support the qualitative reading.

#### Group 78

Most rows have no unit or values, so I defaulted to [Presence] for serology antibodies. s-hbsab has several units (IU/L, mIU/mL, U/L) that all map to Units/volume. s-hbvpak is ambiguous; I guessed anti-HBs. s-rubeab doesn't say IgG, so I assumed it. s-gbmab with no unit could be Presence or Units/volume; I chose Units/volume.

#### Group 79

Most codes here are hemoglobin variants (CO, Met, F) and Hb/Na by specimen. Ambiguities: the suffixes `-vt` (vieritutkimus, point of care), `-pt`, `-th` and `-hy` are unclear. I treated `-vt` as point of care only where the LongName said so. I read `-pt` and `-th` as plain Hb. `b-hb-p` is "upright" per the decoded suffix, but it may really be something else. Negative values in the unitless rows (methemoglobin, CO) suggest those are deltas or calibration values. `ab-hb-vt` is probably also point of care, though it is not stated. Whether the LOINC term is a Volume Fraction or a Mass Fraction for HbF, CO and Met is a guess.

#### Group 80

All rows are oxygen saturation; the only differences are the specimen, read from the prefix. I left the property off and used the LOINC form "Oxygen saturation in X", which is how LOINC names it (no bracketed property).

- `ab-hb02sat` uses a zero in place of the letter O. I treated it as `hbo2sat`.
- `pb-hbo2sat` and `abhbo2satp` have unclear prefixes. `pb` could be peripheral or pulse-oximetry blood, so I guessed Blood for `pb` and Arterial blood for `abhbo2satp`.
- `ab-hbo2svt` is probably a typo for `sat`, so I treated it as saturation.
- `zb` is probably central venous blood. That is a guess.

#### Group 81

Most codes here are blood-gas parameters whose specimen comes from the prefix (ab/cb/vb/zb). Several ambiguities remain:
- `o2-sis` (content) and `o2-vol` (volume fraction) both look like O2 content in vol%, so I used similar names for them.
- `zb` (central blood) was guessed as mixed venous.
- `hblask` was read as calculated hemoglobin.
- `vekaas` and `vekaasl` were treated as blood gas panels.
Knowing which analyte the lab reports (for example `tase` as base excess) would help.

#### Group 82

Blood-gas group. The main ambiguity is the sample type: the `zb-` prefix (central blood) and `mb-` prefix (mixed venous) are guesses. The `to2c` rows (total oxygen content) have mixed units (% and ml/dl). I used Volume/volume for ml/dl. LOINC may have a dedicated oxygen content property, so the later step should check. `hbo2` and `o2hb` are both oxyhemoglobin fraction. `(t)` suffix means temperature corrected, which I put in the method slot.

#### Group 83

The group is all bicarbonate, split by specimen prefix (ab, cb, vb, ua, uv, zb, mb, pb). Several variants are ambiguous. `ahco3` is probably actual HCO3. `shco3` is probably standard HCO3. `-st` is read as the Finnish "Stability" suffix, but it may be a calculated value. `vt` may mean "viitearvo" or "laskettu". I guessed `by calculation` for the `-st` and `vt` codes, which is uncertain. The `mb`, `pb` and `zb` prefixes are unclear, so I used plain Blood. Units were all mmol/l, so the property is clear. A lookup table of the blood-gas prefixes would help.

#### Group 84

All rows are HbA1c variants. I used the % unit for the NGSP form and mmol/mol for the IFCC form. Rows with no unit and no values are a guess. Where the reference range was about 4–6 I assumed %, and where it was about 20–42 I assumed mmol/mol. Some empty-unit rows have odd ranges (for example 5.4–9.2, 15–31), which suggests mixed or wrong units. I couldn't decode the suffixes (/p, -p, vt, hy, nla, oma), which look like local or point-of-care variants. The -p suffix was decoded as "upright", but it probably means "pitkä" or "plasma". I treated the -O row as an ordinary quantitative HbA1c because its flags were H only. Capillary blood is in the system only for the cb- prefix.

#### Group 85

Most rows in this group are molecular genetics tests (DNA or fusion-RNA) with no unit or values. The names therefore rest on the decoded LongName and the prefix. For these I guessed `[Presence]` or `[Identifier]` and a molecular-genetics method, so the search lands in the right family.

Some guesses are shaky:
- `b-cya-ms` (the unit is ug/l, so it is almost certainly cyclosporine by mass spectrometry) could have a `by Mass spectrometry` method in LOINC. I left the method off.
- `bm-cd34-ks` and `bm-mm-ift` are readings of abbreviations I'm not sure of.
- `b-fuus-mr` and `b-kml-qr` are generic fusion/BCR-ABL guesses.
- `bm-aspir` and `bm-mggfe` are procedure or morphology studies, not analytes.

The `qr` suffix looks like quantitative RT-PCR. The LongName column was very helpful. Reference ranges and `value_deciles` were empty for the genetics rows.

#### Group 86

All rows are HLA typing codes with no unit or values, so names rest on the code text. The DNA-tutkimus ("DNA study") suffix points to a molecular method. "tarkennettu" (refined/high-resolution) is not encoded in the names. ly-hlab27 is HLA-B27 antigen. It is flagged only N or A, so I treated it as qualitative. The prefix says lymphocyte, but I used Blood, which is the usual LOINC system for this test. LOINC has no plain "[Type]" property, so some of these queries may need loosening in the next step.

#### Group 87

All rows are INR (prothrombin time ratio), venous blood or capillary point-of-care. INR is unitless, so no property is bracketed. The "-pik" and "-hoi" suffixes are quick or point-of-care and anticoagulation-treatment hints. I kept the method as a generic coagulation assay. Units added no information here.

#### Group 88

Several codes were ambiguous. Examples are b-sikiörh, which I read as ESR, b-sop.koe and b-xkoe, which I read as crossmatch, and s-igakeli, which I read as IgA anti-tTG. The unit and value columns were empty for many of these, so I guessed from the names alone. The b-hkr unit variants, such as % versus ratio, would help if the property were chosen per row. I mapped them all to Volume Fraction.

#### Group 89

Nearly all rows are qualitative nucleic acid tests (the `nho` suffix means nukleiinihappo). The prefix is often missing or empty, so the specimen had to be guessed. Several pathogen mnemonics were read from truncated names: boppnho as B. parapertussis, kv229e/nl63/oc43 as coronavirus strains, and sh/eiec as Shigella/EIEC. `ab-vkteho` is unclear; I guessed base excess in arterial blood. The 100% missing values and absent units gave no help. A clear LongName would have helped most.

#### Group 90

Most codes are respiratory virus nucleic acid tests, with Finnish LongNames that decode them. Rows without a LongName (inanho, infanho, and the pin*nho codes) were read from siblings' spellings. The system is not given, so I assumed a respiratory specimen. `vibrnho` is ambiguous. It could be Vibrio, but it may be a local code for another respiratory pathogen, and the 'N' flags suggest a panel member. The `pinfnho` row probably means parainfluenza virus, unspecified type. Specimen type and method are guesses, and a later step should check them against the real candidates.

#### Group 91

All rows are qualitative nucleic-acid tests (NHO = nukleiinihappo), with no unit or values. The prefix is missing or empty, so I guessed the specimen. I used Stool for the enteric pathogens (Campylobacter, Salmonella, Yersinia, Plesiomonas, C. difficile) and Specimen for the respiratory and other tests. `-hinnho` is probably H. influenzae, and `-stinho` and `-cldinho` are guesses. The NAA method is an assumption. The specimen type is the main gap, and a source-system or specimen column would help.

#### Group 92

Codes are Finnish allergen names (hevonen = horse; hevonee/hevonhie truncated or typo forms of epithelium/dander "hilse"). I mapped all to horse dander (e3) IgE in kU/L-type units (u/ml). Rows without a unit are guessed as Units/volume. Some of the "hevonen" rows may lack an IgE marker, which is unconfirmed.

#### Group 93

Names were clear from LongName. Units were mostly missing, so quantity (copies vs IU) was guessed. Row 2558 has u/ml, so I used Units/volume. The first row has no prefix, so blood is a guess.

#### Group 94

Viral nucleic-acid tests (-nh = quantitative, -nho = qualitative). Rows with no unit are guessed as copies/volume [#/volume]; the real unit is probably IU/ml or copies/ml. The `-` prefix rows have no specimen, so I used "Specimen". `povnh` is probably polyomavirus (PoV) but this is a guess. A unit field that mixes u/ml and iu/ml for the same code suggests data-entry noise. The long names say "DNA" for all the viruses except HCV and RSV, which I read as RNA viruses.

#### Group 95

Most rows were readable from the Finnish abbreviations. The `l-met*` codes are all spelling variants of metamyelocytes (% of leukocytes). `ts-mgmtmet` is a guess: I read it as MGMT promoter methylation. `s-metnor` is probably a metanephrine/normetanephrine panel, but the LongName suggests it could also report each analyte separately. `du-metnef` has a unit of umol/24h, so I used Moles/time. The 24 h urine rows without a unit are probably the same test. Showing the full LongName for the `l-` codes would have helped.

#### Group 96

Several codes were non-obvious. `b-peth` is phosphatidylethanol (PEth). Its unit is labelled umol/l but the values and the 0.3 limit suggest mg/l or umol/l, so I used Mass/volume. The `s-sertoab` and `s-vedolpa` codes are drug antibody tests. Their names are guesses. The `s-ceakym` code was read as CEA, but the "kym" part is unclear. I assumed `s-beta-1` and `s-beta-2` are beta-1 and beta-2 globulin fractions from electrophoresis. They could instead be complement C3 and C4, since values near 3.5 g/l and 3.2 g/l are plausible for those. The `b-retind` row may be the immature reticulocyte fraction, which is an assumption. `p-pegtsh` is probably TSH measured after PEG precipitation, which looks like a macro-TSH check. The `e-retik` row is in % and `b-retik` is in E9/l, but the `b-retik` deciles (37–131) look like reticulocyte counts. A no-unit sibling row could mean the unit was dropped.

#### Group 97

Many local abbreviations are truncated (testovl = free testosterone calculated, testoms = mass spectrometry, hstesto = high-sensitivity testosterone). Some guesses are uncertain: s-tesmsvl (bioavailable?), s-testov in % (free fraction), s-psatot+v (treated as a total and free PSA panel). Units with a tiny unit_share were treated as the same analyte.

#### Group 98

Most rows are streptococcal tests. The s-stpnN rows are serotype-specific pneumococcal IgG antibodies in mg/l. I inferred this from the code and the values, and the LongName is empty. The "-stpnag" and "-strjvi" codes have no system prefix, so I used a generic Specimen. I guessed the "fl-" prefix is vaginal fluid, which the decoded prefix confirms. The ps-straag unit is missing, but it is qualitative, so I used Presence. Prefix-less codes and empty LongNames limited what I could confirm.

#### Group 99

Group mostly allergen-specific IgE (kU/l written as u/ml) and a few drug levels. s-anaspes is ambiguous (possibly anesthetic-related/antispecific); guessed loosely. Risperidone: the unit split nmol/l vs ug/l gives different properties. Missing-unit rows were named from the LongName alone.

#### Group 100

Allergen-specific IgE codes. Some are truncated or misspelled, e.g. `cladhee`, `s-cefacie`, `s-lehmäe`, where the umlaut was dropped. I read `s-lehmäe` as cow milk (lehmänmaito) and `s-lehmhie` as cow dander (from its LongName). `s-cefacie` and `s-cefacle` are probably cefaclor, a drug allergen. Values in kU/l equal U/ml, so I used [Units/volume]. Rows without a unit still show IgE concentration magnitudes.

#### Group 101

Most rows in this group are allergen-specific IgE tests whose allergen is only readable from truncated codes (alfgale = alpha-gal, amokige = amoxicillin, chipipe = chickpea, apim10e = rApi m 10). I guessed the allergen from the code, with no LongName to check it. The unit-less rows can't confirm the quantity, so I assumed U/ml in the same way as their sibling rows. The two aripiprazole codes were mapped on the unit alone (ug/l). sk-padihot is a histology study with no analyte, so the name is a generic one.

#### Group 102

All rows are allergen-specific IgE tests (kU/l-like, reported as u/ml). Codes are truncated allergen names (e.g. s-aukusie = mugwort/"Artemisia"? guessed; s-kaurae = oat, s-kaurjae likely oat too; s-pääryne = pear; s-pinsiee = pine nut guess; s-valksie = garlic). Several are uncertain guesses (aukusie, kanalie, karmpue, nkaseie, sinappe). Missing-unit rows were named the same as unit rows.

#### Group 103

Most rows are readable. Ambiguities: `sappih` is bile acids, which I took as total bile acids in µmol/l. `ts-breast` and `ts-padgast` look like pathology reports, so I named them as reports. The `ish` tests could be FISH or CISH, and I guessed FISH. Rows with the same code but different units, such as the empty-unit rows, got the same name because the code gives no reason to split them. The `s-hepsid` rows with mmol/l at 1% are probably a unit error.

#### Group 104

Ambiguous codes: `m-komp-1` and `s-mkomp-N` are monoclonal component (M-komponentti) bands. `s-maksa-1`/`s-maksa-2` and `s-maksa1`/`s-maksa2` look like liver panel result slots. I guessed ALT or ALP for 1 and GGT for 2, but this is uncertain. The `s-maksa-1` values of 30–100 U/l fit ALP or ALT, and `s-maksa1` has a similar range. `s-maksa2` has values of 4–46, which fits GGT or ALT. `s-mansike` is strawberry IgE. `s-mantele` is almond IgE. `s-marsepe` is guinea pig epithelium IgE. Unit-less rows were given the same name as their unit-bearing siblings.

#### Group 105

Most codes here were readable from the abbreviations (kardab = cardiolipin antibodies, karba = carbamazepine, ohkarba = hydroxycarbazepine, parv = parvovirus). For the same code, rows with and without a unit are ambiguous between titre and U/ml, so I used the unit and value shape to choose. IgM rows with no unit or values are a guess: I used [Presence] for parvovirus IgM, but the reference ranges on the cardiolipin IgM rows suggest a numeric result. Some p-kardab rows are labelled Plasma, but I used Serum or Plasma. s-kardab has no isotype in the code, so I left it generic.

#### Group 106

Guesses: s-caspähe read as cashew nut (cashew = cashewpähkinä) IgE; s-parprot read as PTH (parathyroid protein), uncertain. f-calpro units ug/g give Mass/mass. The maito rows have no prefix, so I assumed serum IgE. Rows with identical codes but empty units were named the same as their unit-bearing siblings, because the code alone carries the analyte.

#### Group 107

Ambiguous: the "pöly" codes are Finnish pollen/allergen IgE (pölyt could be dust or pollen). I guessed pollen for pölyryh, pölyryhmä and pölyt. I guessed dust mite for s-pöly-s, and a generic allergen mix for pölyer and pölyerittely. prlrec is prolactin recovery (%) after PEG precipitation, which is the macroprolactin screen. sy-polymor is probably the polymorphonuclear cell fraction in synovial fluid.

#### Group 108

Group is all cortisol (korsol/kortisoli). np-pkorsi is ambiguous (no unit, A flags only); I guessed a urine qualitative cortisol, but it could be something else (e.g. a "P-korsi" panel). Rows without a unit were named by analyte and specimen only.

#### Group 109

Several codes are cryptic: s-aurpulg (guessed uric acid, "urea/uric"?), s-thevulg (guessed theophylline, uncertain), s-keliseu(l) (celiac screen? guessed chemistry panel but could be coeliac antibody screening). Pure-name rows lack units, so properties are guesses. u-kemseul has junk units (form, h), likely data errors.

#### Group 110

Most rows are drug-level abbreviations that read easily from the LongName. Ambiguous ones:
- s-goodpk is probably Goodpasture (anti-GBM) antibody.
- s-tosilit is unclear. I guessed a tosyl compound, but it may be something else, e.g. tosylate.
- ex-kolonvi is likely a sputum colony culture, but that is a guess.
- s-krtiin is creatinine, despite the odd abbreviation.
- s-digoks, s-klotsa and s-dmklots each have mixed units (nmol/l and ug/l or umol/l). For these I assigned the property from the unit.
- Rows with no unit and no values got the analyte's usual property.

#### Group 111

Nearly all rows are bacterial culture or stain codes with no unit or values, so the names rest on the Finnish long names and prefixes. The u-bakt family is ambiguous. It could be a urine flow-cytometry bacteria count (e6/l) or a qualitative or semi-quantitative result. I used [#/volume] where a unit or values were present, and [Presence] otherwise. Some codes have a blank or odd prefix (-baktvi, -baktvr), so I used a generic Specimen system. u-partik is a guess at urine particles, and u-baktseu is a guess at a bacteria screen. Reading the system for the pu- (pus) codes as Wound is also a guess.

#### Group 112

All rows are lactate; the system prefix distinguishes specimens. Suffixes like -teh, -evt, -lakteh are local variants (probably 'tehohoito', i.e. intensive care, or similar) and were treated as plain lactate. Rows without a unit got mmol/l based on the analyte's ordinary form. 'as-' was read as ascitic fluid, rendered as Peritoneal fluid.

#### Group 113

The group was easy: it is all electrolytes. The prefix `ap-` is probably "arterial plasma" (blood-gas analyser). I mapped it to Serum or Plasma anyway, though a "Blood arterial" system could also fit. `du-kalsium` has no unit, but the 24-hour urine prefix and the reference range of 1.3–6.5 point to mmol/24h, so I used [Moles/time]. Rows with no unit or values got the ordinary mmol/l form. The `(ko)` and `(pi)` suffixes are local lab labels and I ignored them.

#### Group 114

Most rows were readable. Ambiguities: "niskaturvotus" (nape/neck edema, mm) is likely nuchal translucency, so my "Edema by US" guess is weak. "ruokafx5" is the fx5 food allergen mix. "epiteelit" has no prefix, so I assumed urine from the sibling "u-epiteelit"; its E6/l unit is consistent with that. Rows that differ only by unit (empty vs. present) got the same name. A decoded prefix or long name would help for the unprefixed codes.

#### Group 115

Group is all lymphocyte differentials. The unit (% vs e9/l) decides fraction vs. count. The specimen came from the prefix, and `l-` (leukocyte) was treated as Blood because it is really a blood differential. Ambiguous cases: `ly+mono` means lymphocytes plus monocytes (mononuclear cells); `-m` means supine; `u-lymf` in u/field is a urine microscopy count; `xxlymf` has no specimen, so I assumed Blood. Rows with no unit and no values are guesses at the property (a fraction for `l-` and body-fluid codes, a count for `b-` codes). Reference ranges did help here (20-45 means %, 1.3-3.6 means count).

#### Group 116

The group mixes two unrelated families: "liusk-" (neutrophil segmented, "liuskatumaiset") and "lipi-/lipo-" (lipids, lipase, apolipoproteins). "yksit" (yksitumaiset) is mononuclear cells. The "-liik.im" and "-liik.np" rows have no prefix, so I guessed immature cells and band neutrophils from the names and the values. In "b-liuskat" the values (1.9–7.6 E9/l) point to an absolute count, not a percentage. Fluid prefixes (as, pf, sy, li) were read from the prefix column. Lipid panels (-lipidit) have no values, so I named them as panels. The row 3215 "l/yksit" guess (lymphocytes plus monocytes) is uncertain.

#### Group 117

Two analytes in this group: transferrin iron saturation (tffesat, trfesat, trfe-sa, transf-sat) and folate (folaat, folat, folaatti). The prefix fb (fasting blood) is decoded ambiguously as "foreign body", and the unit levels suggest whole-blood folate. Row 3267 has unit "osuus"/ratio with values 0.09–0.42, so it is a fraction. I still used the same iron saturation name as the % rows, since the next step can choose the property. Rows 3239–3240 have a bare leading "-" with no prefix, so I assumed serum or plasma. Rows with no unit and no values were named from the analyte and specimen alone.

#### Group 118

Group is HDL/LDL cholesterol. Rows without a unit are probably the same analyte in mmol/l, so I used [Moles/volume]. `fp-kol-ind` is read as non-HDL cholesterol (values 2-5 mmol/l, upper limit 4) — an assumption. `hdl-kol/kol-suhde` is the HDL/total cholesterol ratio, and I guessed the LOINC phrasing. `fs-kolldls` is a garbled LDL code. Some reference ranges show corrupt upper bounds (e.g. 3127, 89883).

#### Group 119

Most codes decoded easily from Finnish abbreviations. Ambiguities: koirae/koivue/soijae likely mean recombinant or "e" allergen variants (guessed). Risk-score rows (down-risuh, ikäriski, tri18risuh) have no unit or values, so the guess is vague. Unit-less duplicates of hdl/kol are likely the same test with missing units.

#### Group 120

Many codes here are body-fluid cell counts (-solut = cells, -muutsol = other cells) with no unit, so the property is a guess. The ALP isoenzyme codes (luu = bone, maksa = liver, suoli = intestine) were readable from the abbreviations. Row 3347's ug/l unit is a different property from U/l for the same code, so I named it Mass/volume. The U-solut codes could be urine sediment cell counts, such as erythrocytes or leukocytes. I could not tell which, so I used a generic "Cells" component.

#### Group 121

Mostly amylase variants (total, pancreatic, salivary) across specimens. Ambiguities: `ab-artkaas` read as arterial blood gas (guessed CO2 partial pressure; could be another gas). `s-aridhas` guessed as arylsulfatase A, which is uncertain. `se-amyl` secretion mapped to generic body fluid. Rows without a unit were named from the analyte's usual unit, U/l.

#### Group 122

Several codes were ambiguous. `s-valdos` has values around 10^4 pmol/l, so I guessed an aldosterone variant, perhaps from a vein sample. `s-aaldos` could be an adrenal vein sample or a different test. `album` at 23% mg/l is probably urine, but that is a guess. `s-alb/li` might be an albumin ratio to CSF, and I named plain albumin. `s-albimm` is probably immunoassay albumin. `du-aldos` appears with both nmol/24h and nmol/l. I treated the nmol/l row as a concentration. Neighbouring rows can't settle these cases, so the unit and the reference ranges decide.

#### Group 123

Several codes are ambiguous. `afluu`, `afluust` and `luust` were read as liver ALP, which is a guess. `b-muut` was read as other cells in a differential count. `e-akantos` was read as acanthocytes. The `ph(akt)` rows have no clear specimen: the blood and serum prefixes are probably gas-analyser pH, so they may really be whole blood. Rows with `u/ml` AFP values in the thousands are amniotic fluid. Rows with the same code and no unit were named like their sibling that has a unit. That is the same test, but it is a weak basis.

#### Group 124

Many codes here are local abbreviations (afmakro, afsuol1, afmaks1) for alkaline phosphatase isoenzymes/fractions, and I inferred them from context and sibling codes. The interpretations are uncertain. The anti-Xa codes (p-afxa*) are drug-specific calibrated anti-Xa assays, so I guessed chromogenic methods. `p-antifxa` is heparin anti-Xa. `pancardp` is unclear, and I guessed a cardiolipin panel. A LongName was missing for most of the alkaline phosphatase fraction codes, which made the fraction numbering a guess.

#### Group 125

Most rows are basophil counts: % maps to Basophils/Leukocytes, and e9/l maps to Basophils [#/volume]. Prefix L- (leukocyte) is really blood, so I wrote Blood. The `-baso` row had unit % corrected to ratio, but I still used the fraction name. Rows without a unit (`b-baso` with no unit) default to the absolute count. Rows with a -m suffix (for example `l-baso-m`) were decoded as "supine", but the suffix more likely means manual count. Several codes (`b-lasko`, `f-elast1`, `blasti`) were guessed from the Finnish abbreviation. A few have no prefix, so the system is uncertain.

#### Group 126

Mostly white-cell differential codes. I read `l-sauva` and its variants as band neutrophils (sauvat = rods), though they could be segmented neutrophils. `i-statna` is an i-STAT sodium, so I named it blood sodium. `l-eos-hy` and `l-eos-kd` are my guesses at manual or hand-counted eosinophils. `l-eos-m` carries a supine-position suffix, which is probably a decoding error, so I ignored it. Rows without units share the unit of the code's main row, but I did not borrow from siblings.

#### Group 127

Group is mostly red-cell indices (MCV, MCH, MCHC) with the same code under several units, plus blood group and Coombs tests. The `e-` prefix means erythrocyte, but LOINC places these indices in Blood or Red Blood Cells, so system was a guess. `e-abo-rh` was decoded as "releasing hormone" in the suffix, which is wrong. The `-p` codes are probably point-of-care or a parallel analyser. The `ue-` rows are probably urine erythrocyte analyser output, so the urine system is uncertain, and I used the Red Blood Cells system anyway. The Coombs variants (`coomp`, `coomc3d`, `coomigg`) were read as polyspecific, complement and IgG reagents.

#### Group 128

The codes are clear: mononuk means mononuclear cells and polynuk means polymorphonuclear cells. The prefix gives the fluid. Rows without a unit or values are probably also differential percentages. The sy-mononuk row with no unit has values up to 66, so it is probably also a percentage. Li-mononuk has a 94–100 reference range, which looks odd for mononuclear cells. It may really be a combined value, or the range may be wrong. The ascitic fluid system was mapped to Peritoneal fluid, which is my best guess for LOINC's wording.

#### Group 129

Group mixes adenovirus tests (antigen/NAA) with amino acid tests. No units or values, so properties are guesses. The bare "-" prefix rows (3612, 3613) have no specimen; I assumed stool for the antigen and a generic specimen for the NAA. Amino acid rows may be panels of several amino acids, so the single-analyte name is only an approximation.

#### Group 130

Most rows are monocyte differentials. The share unit (%) is a fraction, so I used the no-bracket "X/Leukocytes" form. E9/l rows are absolute counts. Prefixes like l- and b- both mean the blood differential, so I used Blood for both. Rows with no unit or values were guessed from the analyte's usual form. The -mono and xxmono codes have no specimen, so I assumed Blood. The "-m" suffix means supine, which LOINC doesn't model, so I ignored it. For -myconho and -mycoty I relied on the LongName.

#### Group 131

Almost all rows are neutrophil counts; the main decision is % (fraction of leukocytes) versus e9/l (absolute count), taken from the unit. Rows with no unit and no values (e.g. b-neut with no unit) were guessed from reference ranges: 1.5–6.7 means an absolute count, 40–80 means a percentage. Several rows are uncertain: `l-neut` and `b-neut` are labelled Leukocyte or Blood by prefix, but both are almost certainly whole-blood differential counts, so I named them Blood. `b-pseutro` is probably a mislabel, with values of 53–263 that fit neither a neutrophil count nor a percentage. `l-neut-m` is a lying-down variant, but LOINC probably has no separate term for it. Unit-less codes with no reference range, such as `neutrof`, are only a guess at percent.

#### Group 132

Rows were mostly clear from the prefix: as = ascitic fluid, pd = peritoneal dialysis fluid, pf = pleural fluid, sy = synovial fluid, li = CSF. I used "Peritoneal fluid" for ascitic fluid, which is the closest LOINC system. I read `se-` as secretion and guessed "Body fluid", which is uncertain. `fb-leuk` has the prefix meaning "Fasting blood / foreign body", but its values and ranges look like blood WBC, so I treated it as blood. `leuk` and `uleuk` in u/field are urine sediment leukocytes per high-power field. The `leuk` row in e6/l is probably urine as well, but I couldn't confirm that. Odd units such as e9/l on `pf-leuk` and `sy-leuk` are likely entry errors. I kept the count property for them anyway.

#### Group 133

Most codes are leukocyte variants. Suffixes such as -pt, -vt, -pä, -hy, -bv and -la are local and ambiguous. I read -vt as point-of-care (vieritutkimus, per the LongName), but I still named it as an ordinary automated count. I read -bv as a automated urine count and guessed -la. Several u-leuk-o rows have `estimate` units or small integer values, so they are probably semi-quantitative strip grades. I named those as [Presence] by test strip. `s-leu-eo` is unclear. I guessed serum eosinophils, but it may be a different analyte. For `li-leukmuu` and `sy-leukmuu` I guessed a differential of other cells. The `-muu` suffix probably means "other cells", and the `%` unit supports a fraction.

#### Group 134

Most codes are `<prefix>-prot`, so the specimen is the main variable. `as-` is ascitic fluid, which I mapped to LOINC's Peritoneal fluid. `l-prom` is probably promyelocytes in the leukocyte differential, but that is a guess. `cu-prot` has unit `g` with no time, so I treated it as an amount per collection. The `du-prot` units `mg` and `g` are really per 24 h, so I used `[Mass/time]`. Fraction codes (`-fr`) were named as electrophoresis panels. `u-prot-o` values are semi-quantitative 0–2, so I used `[Presence]` by test strip. Some rows have no unit, and a sibling row's unit does not tell you theirs.

#### Group 135

Group is mostly erythrocyte counts across body fluids. The `-syto` rows (irtosolututkimus, free-cell study) are ambiguous between a panel and a cytology finding. Several have no unit or values, so the property was guessed. `u-erytla` is probably a different quantity (perhaps erythrocytes by flow cytometry); I mapped it to the plain count. `-notto` codes (probably "finding/note") are guessed vaguely.

#### Group 136

Most rows are transferrin or triglyceride, so they were straightforward. The unclear ones are the p-traihus, p-traika and p-traispr rows. I read them as thrombin time variants (trombiiniaika), but they could be other coagulation tests, such as TT with different reagents. I guessed the same name for all three. pt-ttr+inr is a Thrombotest (TT-%) plus INR. I mapped it to INR, but the % unit points to Thrombotest or Quick percent, so the real concept may differ. An empty unit with no values gave no property evidence, so I used the plain property for each analyte.

#### Group 137

Chromosome codes (kromos/kromhem) carry no unit or values; I named them as chromosome analysis panels by specimen. MoM codes (hcgbvkmom, ntkmom, pappakmom) are ratios; I guessed the analytes from the abbreviations (free beta-hCG, nuchal translucency, PAPP-A). heptem/ml is a guess: it could be a heparin-related test, and the % unit contradicts that. b-tacroms is probably the LC-MS/MS method, which the code implies but doesn't state. The b-trom* variants are all platelet counts.

#### Group 138

All rows are uric acid (uraatti), so the main task was choosing the specimen and property. Several p-uraat rows are labelled mmol/l, but their values (244–503) and reference ranges (155–480) are µmol/l. That is a unit typo, and I named them as µmol/l, which is still [Moles/volume]. The bare `uraatti` row has no specimen, so I assumed serum or plasma from its values and ranges. `du-uraat` has no unit, so I guessed a 24-hour urine amount ([Moles/time]). Its unit may really be a concentration. The `u-uraat` rows in mmol/l have values of 0.6–3.5, which fit a urine concentration. Adding a corrected-unit flag to the table would help.

#### Group 139

Most rows are plain creatinine or urea tests, so the system prefix decides the mapping. Some calls were judgment calls:
- `as-` is ascitic fluid, which I mapped to peritoneal fluid.
- `se-` is "secretion", which I mapped to the generic body fluid.
- `p-krea` in ml/min/173m2 is an eGFR, not creatinine, so I named an eGFR concept.
- `du-krea` has no unit on most rows. The values (about 5–15) and the 24 h prefix suggest mmol/24h, so I used `[Moles/time]`.
- `du-urea` has no values, so its property is a guess. I used `[Moles/time]`.
- `u-urea` is labelled mmol/l, but its values (64–356) look like mmol per day. I kept `[Moles/volume]` and did not change it.
- `p-krea` with mmol/l is probably a unit typo for umol/l.
It would help to have the specimen volume or collection duration for the urine rows.

#### Group 140

Row 3986 got a garbled guess, which was my error. The code s-ohrae (f6) is rock/ear-related allergen "Ohrajauho" = barley (f6), so the correct name is "Barley IgE Ab [Units/volume] in Serum". Row 3987 is also barley, not mugwort. Ohrajauho means barley, and f6 is the barley allergen code. u-krealb is ambiguous: mmol/l with values of 4-14 could be creatinine, but the code may be a creatinine/albumin variant, so it is a weak guess. The l-gran and similar codes in other fluids are differential percentages. Reference ranges are inconsistent across units for the same code (prealbumin).

#### Group 141

Many codes are local, truncated variants (p-krea-vt, u-kreahuu, p-urea-dj). Guesses were based on the analyte and the unit. p-urea-de has values of 13–26 mmol/l, which suggests dialysis pre-dialysis samples. Renin in mU/l is an active-renin concentration, but LOINC may hold it as mass or catalytic units. p-areninm, p-oreninm and p-vreninm are probably typo variants of renin. For pt-krea-cl I guessed a clearance name; the unit ml/s/173m2 suggests a body-surface-normalised rate.

#### Group 142

Most rows are albumin/creatinine ratio variants, with mg/mmol and g/mol units. Both are mass ratios, so I gave them the same name. Several codes are ambiguous: u-pikre could be a "pikre" (picrate) test or phosphate, u-sakkaa could be sucrose or a sugar test, and u-nakre and u-cakre are guesses. Reference ranges and units helped for the albumin and protein rows. The blank-unit rows with no values give no quantity evidence.

#### Group 143

Urine sediment group: many local abbreviations (levyep = squamous epithelial, pienep = small round epithelial, välimep = transitional/intermediate epithelial, jyvlier = waxy?? uncertain, "jyvä" means granule so jyvlier may actually be granular casts). Unit e6/l vs u/field distinguishes automated count from microscopy per field. Guesses for epit/epitla/epipien are uncertain; a LongName would have helped.

#### Group 144

Several codes carry no unit or values (hCG, CK, f-hhb-o), so I used the plainest property. The hCG codes are ambiguous between quantitative and qualitative. `p-hcg-tot` has a reference range up to 5 and no unit, so I guessed [Moles/volume]; it could be [Units/volume] instead. The `u-ph-*` variants (0, huu, hy) look like local suffix variants of urine pH, and I mapped them all to plain urine pH. Hand-corrected units such as `ph` or `form` would help if they were given consistently.

#### Group 145

u-ominp-h is likely urine specific gravity (values 1.005–1.026, "omin.paino"), which I inferred from the values and not from the code text. u-veri-o is urine blood, and I mapped it to hemoglobin by test strip. The confirmatory (-ct) codes are guesses at method wording. u-huumlct is a broad drug panel. The "estimate" and "form" units are placeholders, not real units.

#### Group 146

Most codes here are readable (keto = ketones, suhti = specific gravity). Ambiguous codes: u-syto-1 (probably urine cytology or a sediment test), u-tutk-1 and u-tutkesi (urine examination or pre-test), cu-kesto (collection duration in minutes), and u-keto-de (the values look like clock times). The unit "l" and "estimate" on u-keto-o are noise. Panel guesses for u-tutk-1 and u-tutkesi are uncertain.

#### Group 147

Most rows were easy: osmolality, immunofixation, normetanephrine, and the 24-hour urine volume and timing codes. The `cu-` prefix (collected urine) is ambiguous, and I treated it as plain Urine. `cu-aika(s)` is a collection time in seconds, around 30000 s, or about 8 hours. I guessed `Collection duration` for it. `f-noroag` is read as norovirus antigen, which is a guess. `u-osmest`, `u-osmoest`, `u-osmoie` and `u-osmole` are variant spellings, probably for estimated or specific timed samples, and I mapped them all to plain urine osmolality. Some units are wrong. `du-kors-v` is in `nmol/l` in one row, and `u-osmoest` is in `mosm/l` in another. I guessed the property from the code's usual unit instead. LOINC may also use `[Osmolality]` or `[Moles/mass]` for osmolality, and I wasn't sure which.

#### Group 148

The *-diffi rows have no unit or values, and the names don't say whether the result is a panel or a single text result. I named them as differential panels. The b-tbifng rows have mixed units (iu/l is likely a typo for iu/ml). The b-lydiff rows could instead be a single lymphocyte fraction, so those two are guesses.

#### Group 149

The group is "vieri" (Finnish for "foreign/other"?) variants. I read it as a suffix on routine tests. The prefix is unclear, so I used the usual system for each analyte. Row 4230 (crpvieri, no unit) has values of 1.3–9, which suggests a different CRP assay, and 4234 and 4236 have almost no values. A unit-less INR is a ratio, so I added no property. Names without a unit or values are guesses at the analyte's usual property.

#### Group 150

Most codes here are culture tests with the specimen prefix missing, so I used the generic "Specimen" system. Codes like -tbvrvi (stain plus culture) and vrevi (VRE) were read from sibling rows. gfr-e-epi is an eGFR (CKD-EPI) and is the only row with a unit. A decoded system for the bare "-" codes would help.

#### Group 151

The codes are nurse-performed (hoitaja) point-of-care variants. The suffix in parentheses is a source-system label and not part of the analyte. Rows with no unit and 100% missing values (e.g. 4278, 4280, 4288) are named from the analyte alone. I assumed the default property for each. TnT without a unit is probably ng/l, which gives Mass/volume. Some CRP or Hb rows may really be whole-blood point-of-care tests, so the system could be Blood instead of Serum or Plasma.

#### Group 152

"pika" = point-of-care (pikatesti) suffix. Rows without a unit give only the name. The CRP values (up to 125) are consistent with the standard mg/l unit. The "cv19pika" row has no unit, so I guessed a rapid antigen test, though it could be PCR. The mpoab and pr3ab rows have no unit, so the property is a guess. Because the n_subjects counts are lower than n, the same test was repeated per patient.

#### Group 153

The "pika" suffix means point-of-care (rapid test), which LOINC mostly doesn't encode, so I assumed Blood as the system. fiddpika is probably D-dimer (fibrin D-dimer), but that is a guess. tnipika and tnlpika are probably troponin I and troponin T, but tnl may be a typo. The INR rows have a unit of "inr" or none. Some INR values are therapeutic and others are normal. Sample type (capillary or whole blood) is unknown. A POC flag in the prompt would help.

#### Group 154

"pika" means point-of-care (quick test) here. It is a suffix, not part of the analyte. Prefixes like `cb`, `vb` and `ab` carry the system. `ts-padpika` is a quick frozen-section pathology test, and `ts-ihpika` is probably immunohistochemistry; both are guesses. Rows 4344 and 4359 have no clear prefix, so I inferred arterial for `ab` and capillary for `cb`. HbA1c in `%` and in `mmol/mol` are different units, so they map to different LOINC properties.

#### Group 155

Most codes here are ionized calcium (ca-ion, ca-iona, with stray punctuation) in various specimens. `het-ion` is ambiguous: LongName says "Happoemäste ja elektrolyytit" (acid-base and electrolytes) for cB/vB, so I named those as panels. For `ab-het-ion` there is no LongName, so I guessed hematocrit from "het", which may be wrong, since the same pattern probably means a blood-gas panel. `nh4-ion` is ammonium/ammonia in µmol/l. Rows with no unit and no values were named from the code alone.

#### Group 156

All rows are ionized calcium, pH-corrected to 7.4. The specimen is taken from the prefix: S, P, fS, cb (capillary blood), or none (default Serum or Plasma). Values of about 1.2 mmol/l make the property [Moles/volume]. Rows with no unit still carry that analyte, so I used the same property. LOINC has a pH-adjusted concept, "Calcium.ionized [Moles/volume] adjusted to pH 7.4 in ...", so I wrote the names in that form. Capillary blood is mapped to Blood.

#### Group 157

Globulin fractions (alfa1-glob etc.) have no prefix. I assumed serum protein electrophoresis in g/l. The cU-a1miglo rows are in ug/min, so I used [Mass/time], though the "collected urine" label might mean a timed collection. Rows with no unit were given the analyte's usual property. The unit-less u-b2miglo rows take the mg/l property as a guess. Reference ranges and a unit on every row would help.

#### Group 158

Beta-1/beta-2 are serum protein electrophoresis fractions (g/l). The vertca* codes are probably CA tumour markers (vert = verenkierto?), assumed serum. virtsamäärä is assumed to be a 24-hour volume because the values are 1100–3160 ml. It could also be a different collection period.

#### Group 159

Many codes are local (oma- = own-lab prefixes, isoenzyme ALP fractions). Guesses for "oma-b-fidd" (ferritin, mg/l magnitude odd; could be another analyte) and "maksa-1/2" (ALP liver fractions) are uncertain. The ekg row is an administrative count flag, so a study name was guessed.

#### Group 160

All rows are C-peptide in nmol/l. The Finnish suffix "a" or "aj" (aterianjälkeinen, post-meal) was read as a post-meal challenge, which is a guess. "fp"/"fs" fasting prefixes were not carried into the system. "jc-pept" was read as a typo for C-peptide. The LongName "proinsuliinin" is probably a mislabel.

#### Group 161

Most of this group is CRP with varied local suffixes (hoi, hy, vt, oma, poc, p). These are site tags, not methods, so I gave them all plain CRP in Serum or Plasma. The -O codes have mg/l values, so I treated them as quantitative. tth-screen is ambiguous (possibly TSH screening); I guessed thyrotropin. du-6c-porf is a guess at 6-carboxyl porphyrin, and I named urine porphyrins. For the vehnä (wheat) rows, I assumed IgE from the u/ml unit. Items that would have helped: a LongName for the local codes, and values for the rows that have none.

#### Group 162

Many codes are ambiguous. `b12-akt` (active B12) and `b12-tc2` (TC2-bound) were both mapped to holotranscobalamin. `p-bil-l`, `p-bil-lap` and `p-bil-vt` were read as total bilirubin. They might instead be bilirubin in other forms (such as "lapsi", child), so those guesses are uncertain. `fb-b1-vit` is thiamine in blood. The `fb` prefix was wrongly decoded as "foreign body" in the table. For `fp-b6-vit` I assumed pyridoxal phosphate, though LOINC may use plain pyridoxine. Rows with a blank unit got the same name as their sibling with a unit. Their reference ranges and values suggest the same unit, but the table gives no direct unit for them.

#### Group 163

Most codes are readable tumour markers (CA 12-5, 15-3, 19-9), C1 inhibitor (antigen in g/l, functional activity in %) and COVID tests. Ambiguities: the specimen for the COVID codes isn't stated, so I guessed a respiratory specimen or nasopharynx. The ionized calcium rows with the "-" prefix have no specimen, so I guessed blood. The same code appears with and without a unit, and the rows with no unit are most likely the same test. The ca153kym and ca153ver codes may mean "kymmen" and "veri" (specimen variants), which I couldn't confirm.

#### Group 164

Most rows were easy: the `LongName` column and the prefix decoded the analyte. Two things were ambiguous. `s-d-25-32` has a trailing "32" that may be a local assay or lab variant, so I treated it as total 25-OH vitamin D. `s-ck-bb` reads 0 at every decile, so it may be semi-quantitative. I guessed activity for the rows with a unit and Presence for the row with no unit, but that is a guess. The rows with no unit are the same code as their sibling rows with a unit, so I gave them the same property. I used "Serum or Plasma" throughout, including for `fp-ca-albk`.

#### Group 165

All rows are pathology (PAD) reports with no units or values, so I named them as generic pathology study terms by specimen. Suffixes such as -ev, -tk, -y, -5tu are ambiguous and were guessed. Separating the ts-pad-1 to -4 size categories isn't possible in LOINC naming.

#### Group 166

Lymphocyte subset codes are mostly clear. The ly- prefix means percent of lymphocytes. The b- prefix with e6/l or e9/l means an absolute count. Rows with no unit were assigned by analogy to the same code's name and reference ranges. For example, ref ranges around 80-600 point to an absolute count. The s-gt-cdt unit and values (about 3) suggest a % of total transferrin, but I'm not sure. The ly-ttcd4/8 row is probably the CD4/CD8 ratio. Better evidence on whether a count is in e6/l or e9/l would help. Both units belong to the same LOINC concept, since LOINC doesn't distinguish them.

#### Group 167

All rows are NT-proBNP variants. Many are local variants (vt, pika, ksks, lb, -o, -p) that I mapped to the plain NT-proBNP term. `-o` rows have ng/l units, so I treated them as quantitative. The `-p` suffix probably means upright, but I kept the plain name. `ps-probnp` (pharyngeal secretion) is probably a prefix error, so I used serum or plasma. Rows with no unit all share the ng/l analyte, so I gave them the same Mass/volume property.

#### Group 168

Most codes are PSA variants: total (-t), free (-v), free/total ratio (-v/t, -suh). Rows with ug/l under ratio codes (e.g. p-psa-suh in ug/l) are probably entries of total PSA, so I named them as total PSA mass concentration. The odd variants (psagen, psaleik, psamob, psasäde) are PSA density/velocity/age-specific or similar local codes. I guessed plain total PSA for them; this is uncertain. Rows with no unit or values rely on the code only.

#### Group 169

Nearly all rows are estimated GFR variants (MDRD, CKD-EPI, Cockcroft-Gault, cystatin C). Suffixes like -3, -o1, -tje, -arv were ambiguous, so I used generic eGFR names. pt-klr-tje is guessed as creatinine clearance (klr = kreatiniinipuhdistuma?) and may be wrong. pt-dxm-r1 without a unit is a dexamethasone suppression test; the row with nmol/l is probably cortisol rather than dexamethasone, so that guess is uncertain. Missing units are common, and the rows with no unit and no values rely on the name alone.

#### Group 170

Most codes in this group are Pt- procedures (EKG, spirometry, Pap smear, polygraphy), not specimen tests. They carry no unit, and the values are mostly 0/1 flags. I named them as panels or studies. Some guesses are loose: pt-potot, pt-paino and pt-ekg-15 are unclear. pt-fvspi* was read as FVS/spirometry (FVS probably stands for forced vital capacity). The LongName column was missing for most rows, so a fuller code table would help.

#### Group 171

Groups are "ulkonäkö" (appearance) tests on CSF, pleural and synovial fluid, plus patient temperature. There were no units or values for the appearance rows, so I used the plain "Appearance of <fluid>" form. The `-n` suffix is unclear. It may be a nominal or numeric variant, so I treated it like `-o`. The temperature rows are in °C and all sit around 37, so I used "Body temperature".

#### Group 172

All rows are P-FiDD (fibrin D-dimer) variants. The suffixes (-hoi, -hy, -lb, -vt, -pik, -os) are likely local site or sample-type codes and don't change the analyte. The -o rows have a "qualitative" suffix, but their mg/l values and ranges show a quantitative result, so I kept [Mass/volume]. Unit-less rows were given the same name, since the analyte is the same. The assay is DDU/FEU ambiguous. I used "Platelet poor plasma" for D-dimer because that is the usual LOINC system. The search may also need the plain "Plasma" variant. p-fimo-o is fibrin monomer, which I treated as qualitative.

#### Group 173

Many codes here are local variants: ver = veri (blood), ong = ongelma, peg = pegylated/precipitation, refl = reflex, abr = antibody receptor, and /0, /20, /60 are TRH-stimulation timepoints. I guessed these. The s-tshrab unit rows (iu/l, u/l, iu/ml) are all TSH-receptor antibody, and the value deciles differ between them. The p-t4-vver code could be free or total T4, and I assumed free. Short LongName hints were missing for most rows.

#### Group 174

Many codes use suffixes like -hoi (nursing/ward?), -ses, -spr, -spa, -hy, -lb, -vt that are local lab/site qualifiers, not methods. I read p-tt-sp* as Thrombotest/PT % activity (Quick) and p-at3-spr as antithrombin % activity. The troponin T rows are mostly unitless with missing values; I guessed Mass/volume (ng/l). p-tnt-o carries a qualitative suffix but values are numeric, so I treated it as quantitative. pt-nkäsp was too unclear and I left it empty.

#### Group 175

Many codes here are coagulation factors reported in % of normal, so I used LOINC's "actual/normal" form. I chose Platelet poor plasma as the system, but plain Plasma could be the better match. The viral antigen rows (-hsvag, -pin1ag and similar) have no specimen prefix, so I guessed "Specimen". The real specimen is probably a nasopharyngeal swab or aspirate. The row `hb(nla)` is in g/l, which I read as a hemoglobin value from a point-of-care or external source. Rows with a blank unit duplicate the code's main unit, so I named them the same way. Specimen prefixes and units would help on the antigen codes.

#### Group 176

The "pika" prefix means point-of-care quick test. I read it as a hint about the setting, not as a method, so I left it out of the names. Rows without a unit or values (5000, 5012) were named as plain CRP. Row 5010's "Native preparation" suffix is a false decode of "-na", which is sodium. For HbA1c I assumed the IFCC mmol/mol form for the unit-less rows too. Their values of 38–77 fit mmol/mol.

#### Group 177

Many codes are local, with no LongName. I guessed from the abbreviations. Examples: `veka` is probably "verikaasu" (blood gas), `pocabrc` and `poccv19` are POC COVID/ABRC-type tests, and `vekapak1` is a package. All of these are uncertain. The `p-posturea` and `p-preurea` codes are post- and pre-dialysis urea, and I guessed that from the prefixes. Rows with no unit and no values forced me to guess the property. The `-pocabrc` and `vekapak1` guesses are weak.

#### Group 178

Group is simple: transferrin (g/l) and desialotransferrin (carbohydrate-deficient transferrin, % of total). Ambiguity: a bare "-transferriini" has no specimen prefix, so I assumed Serum or Plasma. Desialotransferrin with no unit is assumed to be % like its sibling row (the reference ranges 0-2.4 support this).

#### Group 179

Mostly creatinine, PTH and CK. Row 5059 has no prefix, but its values (3–18) and mmol/l unit point to urine creatinine, so I named it that. Row 5067 (parathormoni, pmol/l) has no specimen, so I assumed serum or plasma. I treated all PTH as intact PTH. Rows without a unit or values got the usual property for the analyte. The name also fits the 'p-kreatiniini,pika' point-of-care row, which I left without a method.

#### Group 180

All rows are TSH (tyreotropiini). Units mU/l and mIU/l are both [Units/volume], so I gave every row the same name. The (ko) and (pi) suffixes are probably local lab or site markers, so I ignored them. Row 5075 has no unit, but its values and reference ranges point to TSH in mU/l. It also carries many A and L flags, which may mean mixed or low-value results. I used "Serum or Plasma" for the p- and s- prefixes alike, because LOINC's standard TSH term uses that combined system.

#### Group 181

Mostly straightforward. Ambiguities: p-troponiinit is assumed to be troponin T (the Finnish default; troponin I is possible). Stool calprotectin in ug/g is a mass ratio. Unitless rows were named like their unit-bearing siblings by analyte only. Erythropoietin u/l and iu/l were both treated as Units/volume. Plain "albumiini" with no prefix and g/l was assumed to be serum or plasma; the mg/l row was assumed to be urine.

#### Group 182

Most codes here are readable Finnish long names. Two guesses are uncertain. Neither has a LongName to confirm it.

- **"maksa-1/2-isoentsyymi"**: I read these as alkaline phosphatase isoenzymes, liver for 1 and bone for 2. The values (U/l, with 2 roughly 4–76) fit ALP isoenzymes. They could be another enzyme, such as a GGT isoenzyme.
- **"s-d3-vitamiini-25-oh"**: I mapped this to 25-OH vitamin D3 alone. The lab may report total 25-OH D instead.

I treated the albumin and globulin fractions as electrophoresis results. Rows with no unit and no values got the plainest property for the analyte.

#### Group 183

All rows in this group are white-cell differential components. I read the % rows as fractions of leukocytes and the e9/l rows as counts per volume. Codes with "konedif" or "konediffi" mean machine differential, so I added "by Automated count" to those. I left the method off the other rows. "l-" in "l-bas", "l-eos" and so on is probably "laskennallinen" (calculated), but I didn't add a method for it. Rows with no unit and no values (for example 5170) were named after the analyte, using the property of the sibling-code spelling. That is a guess. "neuttot" is total neutrophils, which I took as an absolute count in e9/l. Some manual-differential codes ("b-diffi") might map to "by Manual count". The codes don't say so, so I left that out.

#### Group 184

Group is a CBC with differential, one code per analyte, split by unit (% vs e9/l). Rows with no unit or values were named like their sibling analyte, as the code makes the analyte clear. Ambiguities: the "pvk+tkd" code is a combined count and differential, but each row is a single analyte, so I named single tests, not panels. For MCV, MCH, MCHC and RDW I wrote the LOINC property forms from memory. MCV is probably "[Entitic volume]" and MCHC probably "[Mass/volume]". Immature granulocytes (ig) is ambiguous between % and absolute count, but the unit here is %.

#### Group 185

Group mixes pH, bicarbonate, complement and testosterone codes. Urine pH and qualitative strip tests assumed test strip method. Free testosterone in pmol/l assumed. Fasting pH codes (paastoplasma/seerumin pH) are odd, probably blood gas pH. Missing values on the u-kemseul glucose/nitrite/protein rows made the semi-quantitative nature ambiguous.

#### Group 186

Cell-count group; mostly straightforward. Ambiguities: unprefixed codes (erytrosyytit, leukosyytit, lymfosyytit) assumed blood. Units "%" vs e9/l decide ratio vs count. Row 5260 has mixed deciles (fractions and percents) but still a % differential. "u/field" rows mapped to per-area microscopy (high-power field) in urine sediment, though unprefixed ones might be other specimens. Row 5279 (e6/l, unprefixed leukocytes) guessed as body fluid.

#### Group 187

Many "(kval)" rows lack a prefix but are clearly urine dipstick (acetone, nitrite) given the sibling u- codes; I inferred urine for the unprefixed ones, which is a guess. Rows 5307/5312 (erythrocytes/leukocytes kval) are also assumed urine. Unit "estimate" with all-zero deciles indicates ordinal results. Base excess in 5305 has "valtimoveri" (arterial blood) in the name but reference ranges are odd (0.7–3); this might be a different quantity, but I kept it as base excess.

#### Group 188

Group is mostly total cholesterol in mmol/l. Ratio rows (kolesteroli/hdl-suhde) were treated as total cholesterol/HDL ratio. 'kolesteroli/lipidit' looked like total cholesterol from the lipid panel, given values and range. Rows without a unit got the same name as their sibling because the analyte is unambiguous.

#### Group 189

Group is differential count components. The unit (% vs e9/l) decides between the fraction form and the [#/volume] form. Rows with no unit or values (5365, 5369, 5376, 5382, 5385, 5390) were guessed from the reference ranges. A range around 40-78 means a percentage, and a range around 0.03-0.45 means an absolute count. Some are ambiguous. The `l-` prefix (leukocyte) is really the blood differential, so I used Blood. Rows 5379 and 5383 (`basobasofiilit`, `eoseosinofiilit`) look like a prefix typo.

#### Group 190

Many codes are truncated Finnish words. "immunoglobuliinia/e/g/m" is the Ig class letter fused to the word, so I read it as IgA, IgE, IgG or IgM. "tyreoglobuliiniva" most likely means thyroglobulin antibodies (-vasta-aineet), but it could be thyroglobulin itself. Row 5420 (celiac, IgA) is ambiguous: it could be total IgA or tTG-IgA, and I guessed total IgA from the g/l unit. I could only guess the "pvk:nosana" rows as plain hemoglobin and platelets in blood. Hemoglobin A1c in mmol/mol is the IFCC ratio.

#### Group 191

All rows are free T3 or free T4. Units are pmol/l, so I used [Moles/volume] throughout. I named rows without a unit the same way, since the analyte and its usual form are clear. The suffixes (ko), (pi), (t3v) and (t4v) look like local lab or instrument variants, so I ignored them. Serum and plasma were both mapped to "Serum or Plasma".

#### Group 192

Most rows were simple analyte/specimen reads. Point-of-care codes ("pikatesti", "pikahoitoyksiköt") could map to blood-specific LOINC terms, but I used Serum or Plasma. Renin in mU/l is ambiguous between mass and activity, so I used [Units/volume]. Troponin T rows with no unit are ambiguous: the "-O" row is qualitative, and the others I guessed as ng/l mass concentration. The creatinine rows with no unit were named the same as their sibling units, because the name itself is clear.

#### Group 193

All rows are rheumatoid factor. The only real ambiguity is quantity versus qualitative. Unit-less rows are almost all missing values, with N flags only, so they could be qualitative. I named them by the quantitative form unless the name signals qualitative. Row 5491 (fp-, no unit) got a [Presence] guess, which is weak. Sibling rows with the same name carry iu/ml, so the unit-less rows are probably the same quantitative test with values not recorded. Rows 5493 and 5491 are the least certain. The kiu/l and u/ml units are equivalent to IU/ml, so I used [Units/volume] for all of them.

#### Group 194

Group is Viitasaari-site lipid/renal codes and point-of-care HbA1c. Rows with no unit/values were named like their sibling unit-bearing rows only because the same code text states the analyte. The GFR formula (CKD-EPI vs MDRD) is guessed from "-md" suffix; ambiguous. Concatenated codes (p-krea+gfr,pt-gfre) needed splitting to read the part that applies to each row.

#### Group 195

All 13 rows are triglycerides. I gave them all the plain `Triglyceride [Moles/volume] in Serum or Plasma`. The rows with a mmol/l unit have values of about 0.5–2.5, which fits that property. I used the same name for the rows with no unit, because the name is the only evidence there.

Fasting (fP, fS) isn't part of the LOINC system, so I dropped it. I also used the combined Serum or Plasma for the plasma-only and serum-only codes, because LOINC's standard triglyceride term uses it. Narrowing to Serum or Plasma alone would only help if the search came back empty.

#### Group 196

Qualitative albumin rows (kval/osoitus) have unit "estimate" and values 0/1/2, which I read as semi-quantitative dipstick. Troponin type (T vs I) is not stated in the code, so I guessed T, and the next step should check it. Rows with no unit and no values were named from the analyte alone.

#### Group 197

Many rows are the same analyte, differing only by unit presence. Casts (lieriöt) are guessed as hyaline casts, but the code doesn't say so, so that may be wrong. Rows 5583/5584 are point-of-care ("neste-pika") codes. 5587 (pölyerittely) is a pollen panel but reports a single unit, so a panel name is a guess. The name field is empty for no rows.

#### Group 198

Most codes were readable. Ambiguities: `e-kokojakauma` is RDW-CV (% ratio), not RDW-SD. `fb-folaatti(k-pks:n)(ko)` has an unclear specimen, so I guessed blood. `folaatti(fe-folaat)` is erythrocyte folate, judging by values around 2000 nmol/l. Standard bicarbonate is named with a "standard" challenge, which may not match LOINC phrasing exactly. The `!` prefix on the PSA ratio code is noise. Rows with no unit or values were named from the analyte alone.


### 3_FindConceptId

#### Group 1

Most rows map to Sjogren SSA/SSB serum concepts. Rows without units rely on the name and flags, so presence is inferred, not proven. Rows 12 and 13 have no unit or values, so I left them empty. Ro52 and Ro60 fit the 52kD and 60kD concepts well.

#### Group 2

Candidates covered tTG IgA/IgG well. Rows with no unit, values or range were left empty because quantitative vs presence can't be settled. Rows with only a reference range (upper limit 7) were mapped to Units/volume at low/medium certainty. I chose plain Serum concepts, not the "by Immunoassay" variants, as the code states no method. I could not tell whether the Serum or Plasma form was right for rows 15/16, since the Serum or Plasma IgA concept was not offered.

#### Group 3

Most rows are autoantibody or allergen IgE tests that map cleanly to Presence or Units/volume concepts. The unit (u/ml or none) chose the property. I left two rows unmapped. Row 32 (deamidated gliadin peptide IgA) had only a method-qualified candidate. Row 37 (pollen mix IgE) had no pollen mix concept. Rows with no stated specimen are low certainty, because I assumed serum. Row 36 (birch pollen) maps to the Silver Birch concept, which is an assumption.

#### Group 4

Mapped the rows with a unit (66, 67, 75, 77) confidently to the plain Units/volume Serum or Plasma concepts. I also mapped three rows that have only a numeric reference range (68, 72, 76), with low certainty. I left five name-only rows unmapped (69, 70, 71, 73, 74) because nothing in them fixes the quantity. The candidate list had the right concepts. The guesses were reasonable, and I chose the plain concepts over the method-specific ones because no code names a method.

#### Group 5

I mapped the three hCG rows that have a unit (78, 79, 81) and one free-beta row (84). Row 79 shows a wide range of values in U/l, so it fits the Units/volume concept. I left the seven rows with no unit and no values empty (80, 82, 83, 85–88). That includes the RNP antibody rows, where the quantity (presence, units or titer) can't be told from the name alone. The candidate list has no 70kD-specific concept in a clearly matching form. Row 81's guess said "pregnancy test", but the code is only total hCG, so I chose the plain concept.

#### Group 6

Differential and calcium rows mapped cleanly. Erythroblast rows (89, 90) left empty: the candidates held no erythroblast concept, only nucleated erythrocytes, which I did not want to assume. Row 96 has no unit or values, so I left it empty. Automated count was assumed for the differentials because it is the dominant concept, though the codes do not state a method. The RDW % rows went to the plain Red Blood Cells concept, since the code names no method.

#### Group 7

All 26 rows were mapped to hematocrit, MCV or RDW concepts. I set the name-only rows to low certainty. The candidate list held the right concepts. For RDW I chose the "in Red Blood Cells by Automated count" concept, 3019897, over the plainer 3002385 (no method). The code doesn't state a method, so the plainer concept may be the better choice; I took the automated-count one because it is the usual form for an analyser result. Rows 107, 112, 116, 118, 120, 122 and 129 have no unit or values. I mapped them from the name and the reference ranges anyway, since each test has one dominant LOINC form.

#### Group 8

All 14 rows are automated white-cell differentials, and the candidate list had the right concept for each. Rows 134-144 don't state the specimen. I assumed blood, which is the usual specimen for these codes, so I rated them medium. Row 137 has the prefix L (leukocyte), but I mapped it to the blood-based percentage concept, because "L" here most likely marks a blood count. Names like "konediffi" and "diffi" say the differential was machine-run, so I chose the automated-count concepts. I didn't choose the "Pure number fraction" concepts because their record counts are tiny, and the % unit fits the standard concepts.

#### Group 9

Nearly all rows mapped to the plain differential-count concepts. "Automaatio" in a name was taken as stating an automated count. Absolute-count names with no method got the plain concepts. Rows 158/159/162/165/166 are named "absoluuttiset" but carry a % unit, so I used the percent concepts. Row 146 (erythroblasts) has no exact candidate, so I mapped it to nucleated erythrocytes by automated count with medium certainty. Rows with no unit or values were mapped from the name only, because "absoluuttiset" or "absol.arvot" fixes the quantity as a count.

#### Group 10

All rows mapped. The guesses were mostly sound. For rows 187, 192 and 193 the guess added "by Automated count", and I took the plain concept because the code doesn't state a method. The `name`-only rows (188, 190, 202, 205) are low certainty because the quantity isn't fixed by a unit. Even so, each analyte has an obvious usual form.

#### Group 11

Most rows mapped to plain or manual-count differential concepts. Rows with no unit were mapped only where the reference range makes the % quantity clear; those are marked low. Row 227 (polymorphonuclear cells in synovial fluid) had no matching candidate. Rows 229 and 231 have no unit or values, so I left them unmapped.

#### Group 12

All rows with mmol/l mapped to plain HDL or LDL [Moles/volume] in Serum or Plasma. These are the high-use, in-target concepts, and they carry no method qualifier. I left the unitless, valueless rows (233, 235, 237, 240, 242, 246, 247, 250, 252) empty. Mass and moles forms both exist, so the name alone doesn't fix the property. Row 246 names plasma, but the candidates had no Plasma-only HDL concept. The typo spellings (kolestroli) were easy to read.

#### Group 13

All rows map to the albumin-corrected calcium concept in Serum or Plasma (mmol/L). The candidate list had no plasma-only concept, so plasma rows use the Serum or Plasma concept. Rows without a unit rely on the reference range of 2.15-2.51, which indicates mmol/l, so I gave them medium certainty.

#### Group 14

Most rows map to ionized calcium [Moles/volume] in Serum or Plasma. Four name-only rows (268, 270, 273, 282) have no unit or values, so I left them empty. Row 274 "(7.4)" maps to the pH-adjusted concept, and row 267 "cb-" maps to the capillary blood concept. Row 280 (patient prefix) is low certainty because the code gives no specimen. The candidate list had every concept I needed.

#### Group 15

Every row in this group is ionized calcium, so the work was choosing the specimen and whether the pH 7.4 adjustment applies. The candidate list had every concept I needed. I mapped rows with a unit or values. I left the eight name-only rows empty (287, 289, 291, 293, 302, 306, 309, 312), because the name alone doesn't fix the property: mass and molar forms both exist. Their sibling rows with units are all mmol/l, and I didn't borrow that. The capillary pH-adjusted concept (3039602) has 0 records but is the exact match for row 288. Specimen is often missing from the code. In those rows I used the generic Serum or Plasma concept, and I rated them medium.

#### Group 16

All 24 rows mapped to three concepts: total PSA, free PSA and the free/total ratio, all in Serum or Plasma. The candidate list covered all three. I chose the plain Serum or Plasma concepts, because no row's name states a method such as immunoassay. Rows with no unit or values (315, 319, 323, 327, 335) are medium certainty. For those I relied on the analyte name and, where present, a reference range of about 0–6 for total PSA or about 26–100 for the ratio.

#### Group 17

Nearly all rows are CRP mass/volume in serum/plasma; the herkkä rows (345, 364) map to the high-sensitivity concept. Row 347 (blood, rapid) is the only uncertain one: the rapid immunoassay concept 1469985 has zero records, and no plain blood concept exists in the list. The 'pika' rows in serum or plasma have no rapid concept, so I used the plain one. Rows with no unit were mapped from reference ranges, which fit mg/l.

#### Group 18

All rows mapped to two concepts: iron saturation (mass fraction, %) and soluble transferrin receptor (mass/volume). The guesses for the receptor rows said "Transferrin receptor" without "soluble", but the candidate list had the soluble concept and the code names liukoinen, so I used that. Rows with no unit or values (368, 378, 382) are low certainty. The molar-fraction iron saturation concept (3009814) was not chosen, since % with these values fits the mass-fraction concept, which has far more records.

#### Group 19

Mapped the electrophoresis fractions, LD isoenzymes and NT-proBNP/BNP well. D-dimer (mg/l) was mapped to the FEU concept from the unit only, so certainty is low. eGFR names state no formula, so the CKD-EPI 2021 choice is a guess. Rows with no unit or values were left empty where the property is unsettled. The celiac screening panel had no matching panel candidate.

#### Group 20

Most rows are name-only immunoblot antibody codes, mapped to Presence concepts by immunoblot. The two scleroderma panel rows (420, 436) have no panel candidate, so they are left empty. Row 421 (Borrelia confirmatory test) is left empty because the code does not say whether it is IgG or IgM. All other rows are mapped from the name alone, so most are medium or low certainty.

#### Group 21

All rows mapped to calculated free testosterone (pmol/l) or the free/total ratio for the % rows. Rows with no unit (445, 453, 457) rely on convention, so they are medium or low. The % rows use the in-target free/total concept, which carries no mass-ratio wording, so it is only a reasonable fit. The candidate list was adequate.

#### Group 22

Mapped the perusterveyspaketti (basic health package) rows to common serum/plasma chemistry concepts. Left blood count panels, the thyroid antibody panel, the unit-less CRP row and the erythroblast rows unmapped: no exact panel candidate, or no quantity evidence. Erythroblasts could arguably map to Nucleated erythrocytes in Blood (3001490) but I judged it uncertain.

#### Group 23

All seven rows are FSH and map to the plain, high-use Serum or Plasma concept 3023323. No plasma-only concept was among the candidates, so the p- rows use the Serum or Plasma term. The suffixes (pi) and (ko) are unexplained and were not treated as qualifiers. Row 478 has no unit or values, so its quantity rests on FSH's usual reporting form.

#### Group 24

Most rows mapped. Row 484 (HE4, no unit or values) was left empty because the quantity can't be fixed. Row 486 has no specimen, so I assumed serum or plasma, with low certainty. The osmolality rows with no unit were mapped to the plain concept. Their osmolality values fit it, and osmolality has only one common form. Ustekinumab only had an immunoassay-method candidate, so I used it. The guess "Epididymal secretory protein E4" was a different name for HE4, but the search still found the right concept.

#### Group 25

Most rows mapped from the name and unit. Rows 534 and 535 (time in therapeutic range) had no matching candidate. Row 505 is a billing code, so I left it unmapped. The specimen and property are uncertain for the unit-less rows (511, 516, 521, 522, 537). The phospho-tau, ANCA pattern and EKG rows are approximate matches. The guess-based search missed some concepts, for example TTR and a phospho-tau concept without a site number.

#### Group 26

Most rows mapped cleanly (blood gas, INR, triglyceride, lactate). Gaps: no Hb-in-RBC concept, so row 540/541 left empty (values look like MCHC but name says hemoglobin concentration). HbA1c mmol/mol (IFCC) has no mmol/mol candidate, only % concepts, so rows 551/552 were left empty. The candidate list has no plasma-only sodium or PTH concept; I used Serum or Plasma. Rows with no unit and no values were mapped only where the name or reference range fixed the quantity.

#### Group 27

Most rows are ALT, AST, GGT, urine albumin/creatinine, C-peptide, 25-OH vitamin D and holo-transcobalamin, and the candidate list covered them. I picked the `[Ratio]` urine albumin/creatinine concept (3020682, g/mol) over the `[Mass Ratio]` one, because mg/mmol is the same unit as g/mol. The candidates have no molar "1 hour post meal" C-peptide, so rows 605-607 went to the generic post-meal concept with low certainty. I mapped the name-only rows (no unit, no values) for enzymes and ratios because each analyte has one usual LOINC form. For the fS-C-peptide row I chose plain serum/plasma, not the fasting concept, since fasting is not part of the specimen.

#### Group 28

Most routine analytes (CRP, Hb, platelets, lymphocytes, Ca++, immunoglobulins) mapped well. The ANA rows with a titre unit went to a generic SNOMED titer concept because no clearly right LOINC titer was in the list. Rows with no unit and no values (ANA, ca++, cd4, rf) were left empty. The tb1 and tb2 codes are cryptic, and I mapped them to TRAb on a weak basis, so they are low certainty. I mapped hct, whose values are fractions despite the % unit, to the calculated hematocrit concept.

#### Group 29

Most blood-count codes mapped cleanly using unit (% vs e9/l). Rows with no unit and no values (647, 658), the ambiguous hbov (648) and mda5 (654) were left empty. Row 644 (no unit, values 1-7) is a weak count guess. The MCV and MCH choices rely on plain/automated-count candidates since the code states no method.

#### Group 30

Most rows mapped well (GGT, ACTH, aPTT, PCT, sTfR, troponins, antithrombin). Unmapped: p-pct-o (no Presence concept offered) and p-ttr (no transthyretin concept in the candidates, which had only a 'Mass in Blood' one). I read p-tt and p-tt. as PT activity in % (Quick) because the % unit and the 70-130 range fit, not thrombin time as the guess said. That is a low-certainty call. p-pc's method is an assumption: the code doesn't say chromogenic. Troponin rows without 'h' went to the plain concept. No-unit rows were mapped only where the analyte has one usual form or the reference ranges fix the unit.

#### Group 31

Nearly all rows mapped to common serum or plasma concepts. Rows with no unit and no values (714, 717, 721, 741, 745) were mapped with low or medium certainty on analyte-typical property. Row 713/714 'ap-cl' is arterial plasma chloride; the decoded 'Clearance' suffix is a spurious decode and was ignored. The candidate list covered every analyte.

#### Group 32

Most rows mapped cleanly: p-ca, p-cea and the pleural-fluid ACE, ADA, CEA, LD and differential counts. The no-unit twin rows were mapped to the same concept as their unit-bearing sibling, because the analyte and specimen are fixed by the code and by its reference ranges, not because I copied the sibling. Weak spots: pf-pmn has no polymorphonuclear concept in the list, so I used neutrophils. pf-makro was mapped to the "by Manual count" concept because it was the only pleural macrophage option. pneag has no specimen in its code, so urine is an inference. pt-ekg could be "EKG study" (3013512) rather than the 12-lead panel; I chose the panel, which the guess pointed to.

#### Group 33

Most rows mapped easily (Na, K, CK, CRP). Weak spots: ap-/vp- prefixes (arterial/venous plasma) map to blood concepts since no arterial/venous plasma concepts are offered. p-nak mapped to the Na+K panel. crp,tk has an unclear specimen suffix. Rows without unit rely on the analyte having one usual form.

#### Group 34

Most CSF and lymphocyte rows mapped well. Rows with no unit and no values (815, 817, 819, 841, 843, 846, 848) were left empty, even though some have reference ranges that suggest a unit. Rows 821 and 823 had no unit but were mapped, because the CSF ACE and ADA concepts only come in an enzymatic-activity form. Row 813 has fractional values (0.17–0.42) under a % unit, so its quantity is doubtful. The HLA row (837) and the temperature row (849) had no suitable candidate. For tau I chose the plain concept, since the code states no method.

#### Group 35

Most albumin, prealbumin, iron and factor B rows mapped well. Unit-less antibody rows (ENA, SSA, SSB, Sm, RNP, TPO, RF, treponema) were mapped on the usual LOINC form and are low certainty. I left cU-alb, TIF1-gamma and the mg/g serum albumin row unmapped. The candidate list had no sound match for them, and their quantity can't be fixed from the evidence.

#### Group 36

Most rows mapped cleanly to Serum or Plasma concepts. Unit-less rows were mapped only when reference ranges fixed the quantity (calcium, iron, phosphate, PTH, CTX, CgA, C-peptide). Rows 904 (VIP) and 909 (calcitonin) were left empty because nothing fixes mass vs molar. Row 897 (fP-pH) uses the Serum or Plasma pH concept, since no plasma-only pH concept was offered.

#### Group 37

Most pH rows mapped cleanly from the prefix and the values. I left rows 922, 927, 929 and 936 empty: they have no unit or values, so molar vs mass quantity can't be fixed. The urine pH rows use the plain urine concept because the codes don't state a test strip. The cord blood and central blood rows (937, 938, 941) rest on inferred prefixes, so I rated them medium.

#### Group 38

Most rows mapped easily. Unitless rows rely on typical Finnish units and reference ranges. cu-vm is ambiguous about collection duration (I chose 24h for the ml row and unspecified duration for the unitless row, which is inconsistent). du-hva has no quantity evidence, so I left it unmapped. MOMA was mapped to VMA, which is a guess because the names are close but not identical.

#### Group 39

Most rows mapped cleanly (Hb by specimen, hCG, SHBG, HE4, Hg). Name-only rows with no unit, values or ranges were left empty. Plasma Hb in g/l (995) and the mixed-scale row 997 were left unmapped. The "mb-" prefix was uncertain, so I used generic Blood at low certainty. Umbilical rows map to the cord-blood concepts.

#### Group 40

Most rows mapped from prefix and unit. Unitless bilirubin rows (as-bil, cb-bil) were left empty because the quantity can't be fixed. Where reference ranges gave the scale, I mapped the row. The candidate list has no non-"by calculation" base excess concepts, so the "by calculation" ones were used. Rows -bil and -bnp have no specimen prefix, so serum or plasma is an assumption.

#### Group 41

Mapped rows with a unit. Rows with no unit and no values (name-only) were left empty because the quantity (count vs percent, or mass vs other) can't be fixed. B-La and B-Lap were mapped to Westergren ESR, though the code doesn't state the method. The candidate list covered all the analytes.

#### Group 42

Mapped most analytes. Unmapped: rows without unit/values (chloride, titanium, NT), CD4/CD8 (no exact candidates), INTEM, urine NTx (quantity unsettled). Some name-only rows (b-inr, b-temp, CD3 without unit) were mapped because the analyte has a single form. CD4/CD8 were left empty conservatively.

#### Group 43

All rows mapped to plausible concepts. The candidate list had every needed concept. For rows with no unit, I relied on reference ranges and values, and graded those medium or low. The fasting insulin row maps to the plain insulin concept, since fasting is not part of the specimen. The soluble IL-2 receptor and urine IgG rows are less certain on property.

#### Group 44

Mapped gene rearrangements, kappa/lambda light chains, IGF-1 SDS, IgG and the IgG subclass panel. I left name-only rows unmapped (total and unspecified free light chains, CSF IgG index, the unit-less IgG and urine rows). I mapped the two unit-less serum free kappa/lambda rows only because their reference ranges fix the scale. The candidate list had no CSF IgG index concept, only ratio concepts. The oligoclonal band choice is uncertain because the code gives no method. The IGF1 SDS unit (nmol/l) was wrong, but the values and reference ranges settled it.

#### Group 45

Mapped most rows that carry a unit or values. Rows with evidence_level 'name' (no unit, no values) were left empty where the property could be titer/presence/mass/units, e.g. p-prl, p-psa, s-ana, s-asta, s-epo, s-tpha. AMH mapped to the Mullerian inhibiting substance concept, since no concept literally named AMH was in the candidates. ASCA had no suitable candidate. The s-psa mg/l row was treated as a mistyped ug/l.

#### Group 46

Mapped manganese, monocytes, vancomycin, gentamicin with units and mononuclear synovial rows. Left s-gen without a unit or values unmapped, since the quantity can't be fixed. Left sy-pmn unmapped: the candidate list had no polymorphonuclear concept; granulocytes or neutrophils are only near matches. The search missed the PMN concept.

#### Group 47

Most rows mapped cleanly to common serum concepts (C3, C4, Ca, CEA, CK, Cl, CRP, Cu, ECP). I left s-c3h and s-c4h unmapped: the codes are ambiguous, they have no values, and the nephritic-factor reading is a guess. s-cenp without a unit was also left unmapped because its quantity is unknown. The hs-CRP rows rely on the h and u prefixes, plus ref <3 mg/l and low values. I took the unit at face value for the 13 s-ca g/l records and the 11 s-ecp mg/l records, with low or medium certainty. Both are probably typos.

#### Group 48

Most rows with a unit or values mapped cleanly. Rows with name-only evidence were left empty when the analyte has several LOINC property forms (estrone, GH, methotrexate, phosphate, TNF, troponin, tobramycin). The exceptions were s-ph, s-ld, s-li and s-mta, where the reference ranges or a single dominant form settled the quantity, so I mapped them with low or medium certainty. s-t3ab is the weakest mapping: it rests on a numeric reference range and could instead be a presence concept. Troponin rows have no high-sensitivity marker in the code, so I took the plain serum/plasma concept. The candidate list covered every identifiable analyte; sae1 is unidentifiable.

#### Group 49

Most thyroid, LDL, salicylate and Jo-1 rows mapped easily. Unitless rows were mapped only when the reference ranges fixed the quantity. LD isoenzyme fractions have candidates only for LD2 and LD3 in serum, so LD4 was left unmapped. The unitless salicylate row and the umbilical free T4 row were left empty because nothing fixes the quantity. The dialysis qualifier for dt4v and t4-vd is inferred from the 'd' in the code, so those rows are medium or low certainty.

#### Group 50

Most hormone/cystatin/TSH rows mapped cleanly. FISH rows (no target) and kryopre, kipa, fsl left unmapped. p-k+na panel left empty; a serum/plasma Na+K panel existed (3045783) but plasma panel breadth was uncertain.

#### Group 51

Most unit-bearing rows mapped cleanly (cholesterol, RF, eosinophils, mugwort IgE, pyruvate). I left name-only rows blank when the property or specimen was undecidable (porphyrins, pyruvate, pleural/synovial name-only rows, and codes without a specimen prefix such as -eos, -rf, xxeos). Gaps in the candidates: no generic blood cell morphology concept, no plasma porphyrin presence concept, and no plain peritoneal dialysis fluid eosinophil concept. I mapped the ascitic fluid rows to peritoneal fluid.

#### Group 52

All 14 rows are OGTT glucose timepoints (0, 1h, 2h) and mapped to the matching post-dose or pre-dose glucose concepts in mmol/L. The specimen is not stated in the codes, so I assumed Serum or Plasma. Row 1436 has no unit, but its values (4-13) fit mmol/l. The pre-dose concept 3048522 has zero records, but it is the only fit for time 0.

#### Group 53

Most rows mapped from the specimen prefix plus mmol/l. Rows with no unit and no values (1470, 1471, 1473, 1475, 1477) were left empty because nothing fixes the quantity. The fasting-blood and capillary concepts that match exactly have few records, but I chose them because the name states the specimen. The "ap-" prefix is ambiguous (arterial vs plasma), so I rated row 1456 low. There is no plasma-specific OGTT concept, so Serum or Plasma was used for the timed glucose rows. For the unit-less u-gluk row (1480), I chose the test-strip presence concept because its values are 0–4 grades.

#### Group 54

Most rows are fasting plasma glucose in mmol/l and map to 3018251. Rows with only a name and no values or ranges (1483, 1495, 1497, 1501, 1508, 1510) were left empty. fp-gluk-1 and fp-gluk-2 were read as OGTT 1 h and 2 h results. The candidate list had no qualitative fasting blood glucose concept, so row 1483 stays unmapped. Rows 1485 (nmol/l) and 1486 (no unit) were mapped from values and reference ranges.

#### Group 55

Most plasma glucose rows mapped to serum/plasma mmol/l concepts with timing qualifiers read from the suffix (0h, 1h, 2h, po). Name-only rows with no unit were left empty. The three OGTT panel rows (pt-gluk-r, r1, r6) were left empty because the candidates had no generic or short-test panel. Urine rows were mapped to Presence by test strip, which is partly assumed.

#### Group 56

Rows with no unit and no values (1556, 1558, 1561, 1563, 1565, 1569) were left empty because glucose and glucagon have both mass and molar forms. Timed glucose rows (/30m, gluk0, gluk60) were mapped to the matching load-test concepts. There was no plasma-only glucagon concept, so I used Serum or Plasma. The Pf prefix was taken as pleural fluid, but the values look like plasma glucose, so that mapping is uncertain.

#### Group 57

I mapped rows that have a unit or values. I left rows with neither empty, because their quantity can't be fixed. The candidates covered the timing variants well. There is no rapid or POC concept, so the pik and poc rows got the plain serum/plasma concept. Some truncated codes ('(2', 'gr2') are low-confidence readings of 2h.

#### Group 58

Most rows mapped. Fasting codes went to the fasting-glucose concept. Load-test samples went to the pre-dose and 2-hour post-dose concepts. Rows 1619 and 1620 state no specimen in the code, so I mapped them as serum or plasma on low to medium certainty. Row 1616 (fasting serum, no unit, values or range) was left empty. Row 1609 has a nmol/l unit that I treated as a typo for mmol/l. The urine qualitative rows went to the plain "Presence in Urine" concept because the code states no test-strip method.

#### Group 59

Anion gap and ANA rows mapped well. ANCA rows are mostly no-unit, no-value, so property (titer, presence, units) is assumed from naming conventions and rated low. Prefix p- on p-anca was decoded as plasma but means perinuclear. Row 1633 has negative values with no unit, which suggests bad data, but I mapped it to anion gap in blood anyway. Row 1637/1638 (munanvalku) were assumed to be IgE, which the code doesn't state.

#### Group 60

Most rows mapped. Antigen rows with no unit or specimen (nasopharynx is assumed) are low confidence. Infliximab and inhibin B mapped well from units and values. The infliximab Ab rows have no ideal candidate (the Units/volume concept carries an Immunoassay method that the code doesn't state). Row 1671 maps to a panel only as the closest fit. Row 1682 has no unit, so its property is uncertain.

#### Group 61

Rows with a unit (u/ml) mapped to Units/volume concepts. Name-only rows were mostly left empty unless a reference range suggested units (low certainty). The rnpo1/2/3ab codes were unidentifiable. No generic RNA pol III presence concept without method was available, which blocked row 1690.

#### Group 62

I mapped the rows that had a unit or values. I left name-only rows empty, because nothing fixes whether the result is a titer, a presence flag or units/volume. That covers most of the ANA and ENA codes. Row 1724 (ANA typing) is low certainty, because I assumed immunofluorescence from the usual method for patterns. The candidate list had no plain presence concept for pleural fluid DNA Ab (row 1711).

#### Group 63

Mapped the SCL-70 and CENP-B rows. CENP-A immunoblot has no candidate (only line blot or IgG serum/plasma), so rows 1757 and 1760 are empty. Many rows have name-only evidence, so presence versus units is assumed and certainty is low. Serum is assumed on the rows with no prefix.

#### Group 64

Most CSF rows are name-only; I assumed Presence, which is the dominant CSF form among candidates. Row 1778 (HSV IgM in CSF, type unspecified) has no matching generic candidate, so I left it empty. Row 1787 (VZV IgM serum) has no unit and an index-like range, so its property is uncertain. Serum IgG rows were mapped to the plain Units/volume concept because the code states no method.

#### Group 65

Mapped most rows. Name-only rows with ambiguous quantity or class (CMV, enterovirus generic, VGKC) left empty. Several qualitative antibody rows only have method-qualified candidates, so those are low certainty. Borrelia IgG/IgM without unit assumed units/volume from reference ranges.

#### Group 66

All nine rows are local microbiology susceptibility codes (y.ent*, y.pse*) with name-only evidence and no unit, values or LongName. The candidates are single-antibiotic MIC concepts and one generic bacterial susceptibility panel, with no organism-specific panel. I could not defend any id, so I left all rows unmapped. The suffixes (aba, abg, abm) might encode antibiotic groups, but nothing in the rows confirms that.

#### Group 67

I mapped the serum rows using unit, values or reference ranges. I left the five CSF rows (1823–1827) unmapped. They have no unit or values, and the candidates offer titer, units/volume or measurement forms but no presence concept for these organisms. I mapped the two serum rows with no quantity evidence (1828 and 1837) to [Presence] concepts, with low certainty. The only support is that the flags are N/A with no unit. The guesses looked reasonable. The candidate list was fine.

#### Group 68

Most rows were mapped by antibody class, specimen and unit. Several no-unit rows rest on the assumption that the result is qualitative. For the Borrelia IgG and IgM rows, qualitative-vs-quantitative is only weakly settled. The `jt` codes (1852, 1854) are mapped to immunoblot on a guess about the suffix. Avidity (1872) has no exact serum-only in-target concept, so I took the Serum or Plasma immunoassay one.

#### Group 69

Mapped the Aspergillus IgE/IgG rows and SCC rows confidently. ASCA rows only partly mapped to Baker's yeast concepts, which is a plausible but not certain equivalence. Rows with no unit or values and an ambiguous quantity were left empty. The Aspergillus antigen concept and any ASCA-specific concept were missing from the candidates.

#### Group 70

Mapped most of the Sjögren SSA/SSB, Smith, MPO, antibody-screen and strep rows. I left the Jo-1 (histidyl-tRNA synthetase Ab) rows empty (1900–1906) because the candidates had no concept for that analyte. The guess pulled in histidine and histone concepts, which are different analytes. Many rows have no unit, so for those I inferred Units/volume versus Presence from the reference ranges and flags. Those rows are marked low or medium. The meaning of the "bl" and "bi" suffixes is unclear, so I did not add a method to any row.

#### Group 71

Mapped the globulin fractions, hCG free beta, tTG and thyroglobulin rows from name, unit and values. Rows with no unit and an ambiguous quantity (ethylene glycol and the free hCG beta rows 1935, 1938 and 1942) were left empty. Some name-only antibody rows were mapped with low certainty, relying on the antibody-units convention or on reference ranges. The chlamydia and rubella rows were mapped as IgG presence on the reading 'glab' = IgG antibodies; that reading is a guess. The free hCG beta ug/l values (22-130) look like intact hCG, but the code says free beta, so I followed the code.

#### Group 72

Most antibody codes mapped to Units/volume concepts. Rows with name-only evidence were left empty or given low certainty. The candidate list had no IgG-specific C1q concept for plasma. The Puumala and Chlamydia concepts have zero records, which may point to a gap in the target. The tetanus code maps only to a toxoid concept. My first submission had a stray extra field on row 2000 and failed schema validation, so I resubmitted without it.

#### Group 73

Most rows mapped. Some qualitative and unit-less rows are low confidence. Left empty: etanercept with no unit or values, the unidentifiable rabies and pertussis codes, the parvovirus code with no class, and the H pylori IgG titre row, because the candidates had no IgG titer concept. Row 2041 (teichoic acid titre) was left empty by mistake. Candidate 3026480 (Teichoate Ab [Titer] in Serum) fits it and should be used.

#### Group 74

Mapped the titre/nmol/l/umol/l rows. Rows with no unit or values (histamine, citalopram without unit) were left empty because the property can't be fixed. Qualitative-vs-titer for unit-less antibody rows is a guess (low certainty). Candidates were adequate.

#### Group 75

Most antibody rows mapped well (TPO, CCP, MPO, Sm, parietal, GAD, MAG). Unmapped: JC virus (no plain serum concept offered), myositis panel, Plasmodium, siliab (too sparse), and the FNA cytology code. Rows with no unit/values (name-only) are mostly low certainty. The guess "Glutamate decarboxylase Ab" retrieved GAD65 concepts, which is fine. Candidate list lacked a generic FNA cytology study concept and a plain JC virus Ab serum concept.

#### Group 76

Most rows mapped to the plain Ab concept in Serum. Rows with no unit or values got Presence concepts, which is an assumption and rated low. s-keliab (several possible analytes) and s-tocaab (combined canis/cati) were left unmapped. Row 2111 (diphtheria, iu/ml) chose IgG although the code doesn't say IgG. Row 2111 could also be the toxin Ab concept.

#### Group 77

Most rows are qualitative serology and mapped to the plain Presence concepts. I left s-hibab with no unit (row 2137) unmapped, because nothing fixes the quantity. The vt- point-of-care rows have no stated specimen, so I assumed serum and marked them low. The candidate list had no HBs Ab POC-specific concept.

#### Group 78

Most rows mapped from name; qualitative serology codes have no unit, so Presence was assumed from A/N flags. s-gbm-ab was left unmapped (name only, quantity unknown). TBE candidates carry "by Immunoassay" which the code doesn't state, but they were the only ones. s-hbvpak and s-rubeab are ambiguous in antibody specificity.

#### Group 79

Most rows mapped to the Hb fraction, Hb mass/volume, sodium and pH concepts. I left blank the name-only rows that have no unit, no values and no reference range (2177, 2179, 2180, 2185, 2187, 2194). The candidate list has no point-of-care Hb concept, so the vieritutkimus and poc rows fell back to plain Hb in Blood. The Hb isoelectric focusing row (2181) has no IEF-specific candidate, so I used the generic Hb pattern concept at low certainty. Rows 2170 and 2205 have no unit or values, so I mapped them only from their reference ranges (0-2), which point to a % fraction.

#### Group 80

Most rows are O2 saturation with specimen from prefix; mapped readily. Left ab-hbo2svt unmapped (suffix 'svt' undecodable). Umbilical rows mapped to cord-blood concepts; pb- and zb- specimen interpretations are less certain.

#### Group 81

Mapped most rows (counts, saturation, panels). Oxygen content in vol% was ambiguous: the candidate set only offered 'by calculation' % concepts, and the code doesn't state the method. Name-only rows with no unit or values were left empty. The zb- (central) prefix mapped to mixed venous is a weak guess.

#### Group 82

Nearly all rows mapped. Gaps: there is no plain "Oxyhemoglobin/Hemoglobin.total in Arterial blood" concept, so I used the Pure mass fraction variants. There is no umbilical-artery concept, so I used arterial cord blood. Capillary oxygen content has no volume-fraction variant, so one concept covers both the % and ml/dl rows. I read mb- as mixed venous and pb- as generic blood. Both are guesses, because neither prefix was decoded. Rows with no unit were mapped from the name only, with lower certainty.

#### Group 83

Every row in this group is bicarbonate, so the work was in choosing the specimen and telling actual from standard bicarbonate. I read "st" and "shco3" as standard bicarbonate. The decoded suffix "Stability" for "-st" looks wrong, so those mappings are low certainty.

I left pb-shco3 (row 2331) unmapped. Its specimen is unclear, and no candidate is standard bicarbonate in generic blood. The mb- (rows 2327, 2328) and zb- (rows 2346, 2347) prefixes are ambiguous. I mapped mb- to generic blood and zb- to central venous blood, both at low certainty. p-hco3 went to Serum or Plasma, because the plasma-only candidate was a "standard" concept.

The candidate list had no calculated-bicarbonate concept, so the "vt" suffix rows were mapped to the plain concepts.

#### Group 84

Most rows map to two concepts: 3004410 for % and 40762352 (IFCC protocol) for mmol/mol. The candidate list has no Moles/mole HbA1c concept, so 40762352 is the nearest fit for the mmol/mol rows. It is likely the LOINC concept that holds IFCC mmol/mol results. The list has no capillary-blood HbA1c concept, so the cb- rows fall back to the Blood concepts at low certainty. I left rows empty when they had no unit, no values and no reference range, because nothing fixes the quantity. I also left empty b-hb-a1c with no unit (2369), whose reference range of 5.4-9.2 fits neither % nor mmol/mol.

#### Group 85

Mapped the genetics rows to Blood or Tissue / Bone marrow concepts, with generic TCR rows low confidence. I made mistakes on two rows: row 2408 (TPMT) and row 2410 (marrow BCR-ABL1) have ids that don't match the reasoning. Correct choices would be 3037060 for 2408 and 42529040 for 2410. Row 2416 has no fitting candidate. Value-less rows were mostly qualitative genetics, so presence concepts were used.

#### Group 86

All rows mapped from names only (no unit or values). The candidate list had no HLA typing concept by molecular genetics without resolution, so the plain [Type] concepts are used for the non-'tarkennettu' codes. For the 'tarkennettu' codes I assumed high resolution, which is an interpretation, not stated in the code. For DRB codes I assumed DRB1. HLA-B27 is clear.

#### Group 87

All nine rows are INR. Blood rows map to 3032080 and capillary rows to 3051593. No rapid-test (pika) INR concept was among the candidates, so the plain concepts were used. Rows 2435 and 2440 have no unit or values, but INR has only one form, so I mapped them with medium certainty.

#### Group 88

Most hematocrit and panel rows were mapped to the nearest candidates, and the codes do not state the "by calculation" method on the hematocrit concepts. I left the crossmatch rows (2473, 2474), the DM2 allele test (2444) and the vacuolated lymphocyte rows (2471, 2472) unmapped because the candidate list had no concept that fit them. I also left 2442 unmapped. The candidate list had no CBC-with-platelets panel and no plain ESR concept.

#### Group 89

Almost all rows are qualitative NAA tests with no unit or values (evidence level name only). Rows were mapped from the analyte and specimen in the code. Uncertain cases:
- Rows 2478 and 2488 (generic bacteria NA): the candidate list has no stool-specific concept, and the generic-specimen concept for 2478 has no record use.
- Row 2496: only a specimen-generic sapovirus concept was offered, although the code says stool.
- Row 2486: base excess with no unit or values, so the property and calculation method are unconfirmed.
- Row 2482: borrelia species is not stated in the code, so I took burgdorferi.
- Row 2495: the generic rotavirus stool concept 647461 is out of target, so I took the in-target rotavirus dsRNA concept.
Several chosen concepts have zero record_count, which suggests the target list has gaps in how well it reflects real use.

#### Group 90

Most rows are name-only qualitative NAA virus tests, so the analyte was identifiable but the specimen was not. I chose the generic "Specimen" concepts rather than respiratory or nasopharynx ones, because the codes don't state a specimen. I left two rows empty: the influenza A variant code (row 2504), because only subtype concepts were offered, and the vibrio code (row 2518), because the species is unknown. The guesses used "Respiratory specimen", which isn't an exact LOINC system term, but the search still found the neighbours.

#### Group 91

Every row is a name-only qualitative NAA code, so the organism fixes the concept and the specimen is mostly "Specimen". Only u-gcnho names its specimen (urine). The candidate list had no concept for high-risk HPV or for a generic respiratory virus. I mapped the HPV rows to the generic HPV concept at low certainty and left -rvirnho empty. For the stool pathogens (campnho, cldinho, salmnho, yersnho, plesnho) the specimen is assumed from the organism, not stated in the code, so I rated them low or medium. Several of those concepts have zero record_count.

#### Group 92

All eight rows were mapped to horse IgE concepts. Epithelium vs dander is the main ambiguity. The code decides it for hevonee, s-hevonee, s-hevohie, s-hevonhie and igehevonen. The bare 'hevonen' rows (2547, 2548) are low certainty because nothing in the name separates the two allergens. The candidate list had both concepts, so nothing was missing from it.

#### Group 93

Rows 2556-2558 mapped with low or medium certainty. Rows 2554, 2555 and 2559 have name-only evidence, so I left them empty. Row 2554 also has no specimen prefix. The candidate list had no plasma-specific HIV 1 RNA [Units/volume] concept using NAA with probe detection, so 3017385 for row 2558 is an approximate fit.

#### Group 94

Rows with a unit (iu/ml, u/ml) and qualitative (-nho) rows were mapped. Quantitative rows with no unit or values were left empty, because copies, IU and log can't be told apart. The EBV u/ml row without a specimen prefix only had an out-of-target concept (648911), which is a gap in the target. The `povnh` code is a polyomavirus code with no specimen or unit, and no candidate fits it. u/ml is an ambiguous unit, so I mapped those rows to Units/volume with low or medium certainty.

#### Group 95

Most rows mapped. Metamyelocyte % rows all go to the plain blood concept; the code gives no manual-count qualifier. The s-metnor panel rows have no good candidate, since the offered panels are mass-based or free forms. For ts-mgmtmet the candidates did not fit reliably, so I left it empty.

#### Group 96

Most rows mapped to drug-level, reticulocyte and beta-globulin concepts. Unmapped: e-fenoty (erythrocyte phenotyping, no fitting concept) and s-vedolpa (no unit, quantity unclear; no vedolizumab Ab presence concept offered). Blank-unit rows were mapped from reference ranges and are lower certainty. b-peth had a unit conflict (umol/l recorded, mg/l named); I chose the mass/volume concept.

#### Group 97

Most rows mapped to testosterone, free testosterone, estradiol, PSA, osteocalcin and ustekinumab concepts. I left two rows empty. s-tesmsvl has no bioavailable-testosterone candidate. s-testoms is testosterone by mass spectrometry in nmol/l, and the only in-target mass-spectrometry candidate uses the wrong property. The ustekinumab concept carries an "Immunoassay" method that the code does not state, but it is the only in-target ustekinumab candidate. Rows with no unit rely on the typical unit for the analyte, so their certainty is low.

#### Group 98

Mapped the strep culture, antigen and serotype-antibody rows. Serotype rows assume IgG, which the codes don't state; 19F was mapped to the plain Ab concept for that reason. Row 2700 (gyn-hoi, vaginal discharge) is too vague, so I left it unmapped. The generic strep culture rows (2705, 2706) have no exact concept, so I used the beta-hemolytic throat culture and rated them low. Rows without a unit (2711, 2721) rest on a weak mass/volume assumption.

#### Group 99

Most rows mapped well; the allergen-component IgE codes have exact candidates. Gaps: rCor a 9 (rows 2751, 2752) has no recombinant candidate. The fx5 mix row (2763) was left empty because the Mix 5 candidates carry Multidisk or other method qualifiers and may not be the intended concept. Rows with no unit and no values (s-anaspes, s-gabapen without unit) were left empty because the quantity cannot be fixed. For s-bupre without unit I chose the mass concentration, which is the usual form. Row 2763 is the one mapping I'd most like a reviewer to check.

#### Group 100

All rows mapped to specific-allergen IgE [Units/volume] in Serum concepts. Weak spots: s-lehmäe (cow milk vs dander, left low), s-leppäe (no generic alder pollen concept, used Grey Alder as t2), and the no-unit name-only rows (2773, 2778, 2780), which I gave low certainty. The candidate list was good; the in-target Serum concepts were preferred over the out-of-target Serum or Plasma ones.

#### Group 101

Most IgE allergen rows mapped cleanly. I left several rows empty. Rows 2786 and 2790 have no unit or values, so the quantity can't be fixed. Rows 2789 and 2790 are generic allergen IgE, and the candidates have no generic concept. The D. pteronyssinus rows (2804, 2805) have no exact-species candidate. The skin histology row (2811) has no precise match. The guesses for the D. pteronyssinus and generic allergen rows didn't retrieve the right concepts.

#### Group 102

Nearly all rows are allergen-specific IgE tests and the candidate list covered them well. I left s-aukusie unmapped because the code can't be identified as an allergen. I mapped the unit-less rows because each allergen has one standard IgE form, but gave them medium certainty. s-nkaseie is native casein (nBos d 8), and no component concept was offered, so it got plain casein IgE at low certainty. s-hirssie went to Common Millet, which is the nearest millet concept but is not certain.

#### Group 103

Most chemistry rows mapped cleanly. Rows with no unit and no values were left empty when the analyte has both mass and molar forms (flecainide, hepcidin). I mapped ferritin, pepsinogen I and bile acid without a unit, because their reference ranges fit a single form. There is no EGFR FISH LOINC concept in the candidates. The hepcidin unit mmol/l looks like a typo for nmol/l. The BRAF, EGFR and BCL2 pathology mappings are approximate.

#### Group 104

Mapped allergen IgE rows, the macro-CK row and the s-mkomp-1..4 serum M-protein band rows. The m-komp-1 row with a unit was also mapped, but its specimen is not stated, so certainty is low. The s-maksa* rows were left unmapped. Their analyte is ambiguous (ALT, GGT and ALP guesses are not supported by the values), and the prefix "Muscle" for m-komp is a decoding error. Name-only rows for the monoclonal bands were left empty because the property is not fixed. The candidate list had the needed concepts.

#### Group 105

Most rows mapped. The two fecal parasite rows (f-para-o, f-paranho) were left empty because the candidates only held organism-specific concepts. The no-unit, no-value rows (s-kardab, s-karni, s-karni-v) rest on the usual property for the analyte, so I marked them low. s-kardab (the titre row) has no total-Ab titer candidate, so I used IgG titer at low certainty. The guess for s-kardab was also IgG-ish.

#### Group 106

Most rows mapped. Unit-less rows were mapped only where reference ranges clearly fix the quantity (haptoglobin, allergens, valproate, calprotectin). Left empty: fs-gastr, s-17hprog, s-pappa and s-parprot unit-less rows with no unit or range. s-gamma was ambiguous (plain vs electrophoresis concept; the plain one has 0 records). The candidate list was adequate.

#### Group 107

Prolactin rows mapped well (2960, 2961). PEG recovery only has SNOMED candidates (low confidence). Pollen/dust allergen mix codes had no fitting generic concepts in the candidates. The guesses were mostly reasonable, but the search returned specific allergens instead of mixes. Row 2962 has no value evidence, so its property is a guess.

#### Group 108

Serum, plasma and saliva cortisol rows were mapped to the plain Moles/volume concepts. Rows 2973 (np-pkorsi), 2977 and 2980 were left empty. 2977 and 2980 have no unit and no values, so the quantity cannot be fixed. 2973 has a garbled code and no unit or values. The guess for 2973 (urine presence) rests on nothing in the row. The qualified candidates (--baseline, --PM trough) were not used because no characters in the codes state them.

#### Group 109

Mapped the panel, ceruloplasmin, kappa/lambda ratio, cold agglutinin, chylomicron, synovial and urine screening rows. Left s-aurpulg, s-thevulg and s-keliseu(l) empty because the codes are unidentifiable and the guesses (uric acid, theophylline, chemistry screen) rested on nothing. s-ch100al without a unit was left empty because the property is not fixed by the name. The candidate list lacked a more specific concept for the synovial crystals row beyond the generic light-microscopy one.

#### Group 110

Most drug-level rows with units mapped cleanly. I left the unitless name-only rows empty, because the name can't tell mass from molar. Some of these have reference ranges that hint at nmol/l, but I didn't use them. The candidate list had no copeptin LOINC concept, so I used a SNOMED one. Golimumab antibody (3017) has no clear property. Tosyl-lithium (3039) is unidentifiable. The guess for 3006 may be wrong, because 'kolonvi' isn't clearly a sputum culture.

#### Group 111

Most rows are name-only culture/count codes, so mapping rested on the code itself. Gram-stain rows (3043, 3050, 3052) have no bacteria-by-Gram-stain concept in the candidates, so I gave low-confidence approximations or the generic one. Bone culture (3047) and urine particles (3071) were left empty because no candidate fits. Urine bacteria count rows chose Automated count, which the code doesn't state. That is a risk, but it is the concept most used for that unit.

#### Group 112

Most rows mapped cleanly by prefix. Row 3074 (as- = ascitic fluid) should map to peritoneal fluid (3009179), but I wrongly entered pleural fluid 3023383 in the output; this is an error to fix. Specimen-less units were assumed molar. Fasting plasma mapped to Serum or Plasma.

#### Group 113

Most rows mapped cleanly to the Serum or Plasma mmol/L concepts for K, Na, Ca and Mg. I left four rows with no unit, values or ranges unmapped (3102, 3104, 3107, 3115). I inferred mmol/l for a few unitless rows (3113, 3120, 3122) from their reference ranges, and I mapped 3105 to 24-hour urine calcium, mmol/24h, on the same basis. The 'ap-' prefix is unclear, so I used Serum or Plasma for it with medium certainty.

#### Group 114

Most rows mapped. Unmapped: niskaturvotus (nuchal edema, no candidate), the RF interpretation code (only a combined RF+CCP concept), and ruokafx5 (fx5 mix not in list). CRP rapid-test rows went to a rapid-immunoassay concept with zero record_count; the more used plain CRP concept is an alternative. Rows without unit rely on code convention, so they are low certainty.

#### Group 115

Mapped blood, CSF, pleural, synovial and ascitic lymphocyte rows. Rows with no unit, values or ranges were left empty. Lymphocyte+monocyte combos have no exact candidate, so I used the mononuclear cell concepts as low-certainty approximations. The -m suffix was decoded as "supine", which is implausible; I did not add a method. xxlymf has no specimen in its name, so blood is only inferred.

#### Group 116

Most rows mapped: apo A1/B, lipase, lipid panels, and fluid/blood differentials. Rows with no unit and no values were left empty where the quantity (% vs count) could not be fixed. -liik.im and -liik.np have no specimen and an unclear meaning; -liik.np got a low-certainty band-neutrophil mapping. Candidate list was adequate.

#### Group 117

Folate and transferrin iron saturation rows mapped. No plasma-specific iron saturation LOINC was offered, so Serum or Plasma was used. Name-only rows were mapped when reference ranges fixed the quantity; two folate rows with no evidence were left empty. The osuus (fraction) row mapped to the same % concept.

#### Group 118

Rows with a unit (mmol/l) mapped cleanly to the HDL, LDL and non-HDL mole/volume concepts. All the name-only duplicate rows (no unit, no values) were left empty, because HDL and LDL each have both mass and molar forms. The HDL/total cholesterol ratio row is the least certain: the candidates offered both molar and mass ratio, and I chose the mass-ratio concept because far more records use it. The guess of "HDL/Cholesterol [Molar ratio]" was not in the candidate list. The fp-kol-hd and fs-kolldls codes are truncated or garbled, so they are medium certainty.

#### Group 119

Lipid ratios, non-HDL and allergen IgE rows mapped well. Down syndrome risk, age risk and trisomy 18 risk had no matching candidate (only cfDNA concepts), so left empty. The koivue component number (rBet v 1) is inferred. The % unit on HDL/total cholesterol does not match the concept's target unit exactly, but it is the standard concept.

#### Group 120

I mapped the ALP isoenzyme rows and the hydroxybutyrate rows. I left most "solut" (cell count) rows empty or gave them low certainty, because they have no unit or values and the list has no generic concept for them. The guess for the "solut" rows pointed the search at unspecific cell-count concepts. I used the pleural other-cells concept for row 3343 because its unit is %. Rows 3344 and 3345 stayed empty because they have no unit or values.

#### Group 121

Most amylase rows mapped well. Rows with no unit and no values were left empty per the evidence rules, even where the analyte is clear. Gaps: no pancreatic-fluid amylase candidate, no mass-based arylsulfatase A candidate, and the arterial CO2 row has no quantity evidence.

#### Group 122

Most rows mapped to albumin and aldosterone concepts. Row 3407 was left empty because it has no unit or values, so aldosterone's property can't be fixed. Several unitless rows are low certainty. Fasting plasma and plasma aldosterone map to Serum or Plasma because the candidate list has no plasma-only concept. The urine albumin target unit is g/L, which doesn't fit mg/l rows. The s-valdos row (3426) has very high values, so it probably isn't ordinary aldosterone, and I mapped it with low certainty.

#### Group 123

Most rows mapped cleanly: ALP, ALT, AST, AFP, olanzapine, ionized calcium and the globulin fractions all had an obvious candidate. Weak spots:
- e-akantos (3437): the candidate uses a per-1000-erythrocytes denominator and a microscopy method that the code does not state.
- s-afp/d (3457): the /d suffix is unexplained.
- ph(akt) (3448, 3476, 3477): blood is assumed for the unprefixed code, and the s- prefix is taken at face value for serum.
- Globulin rows: the electrophoresis method is assumed, not stated in the code.

#### Group 124

Mapped most rows with a unit or values. I left no-unit, no-value rows empty where the quantity could not be fixed, for example the apixaban, edoxaban and rivaroxaban rows and stool AAT. Macro-ALP had no activity concept in the candidates. Fraction ALP mappings (liver 1/2, intestinal 3) are inferred from the Finnish abbreviations (maksa = liver, suoli = intestine), so they are low certainty. The anti-Xa heparin rows could be UFH or LMWH. I chose UFH, with low certainty.

#### Group 125

Most rows are basophil/blast variants and map readily. Rows without a unit or values were left empty only when the quantity could not be inferred (3521, 3523); some others were inferred from reference ranges. Row 3514 has a 'ratio' unit with fractional values, and I mapped it to the % concept because the pure-fraction concept has no records and the code carries no specimen. Row 3522's erythroblast mapping to nucleated erythrocytes is reasonable but not exact.

#### Group 126

Most rows are blood differential counts and map to plain in-target concepts. I avoided adding method qualifiers because the codes don't state them. The i-statna row is assumed to be blood sodium from the i-STAT analyzer. The 'l-eos-hy' and 'l-eos-kd' suffixes are ambiguous, so I used the plain concept. Rows with no unit rely on their reference ranges, so their certainty is lower.

#### Group 127

Most rows mapped to standard ABO/Rh, DAT, MCV, MCH and MCHC concepts. Row 3591 was left empty because MCHC has no unit or values to fix the property. Uncertain mappings are rows 3578 (abo/xko, a crossmatch-like code), 3597 and 3598 (urine erythrocyte indices, where no urine-specific concept was offered) and 3583 (C3d). The "Automated count" method was kept for MCH, MCHC and MCV because the common concepts carry it.

#### Group 128

Rows with a % unit mapped cleanly to the specimen-matched mononuclear/leukocytes concepts. Rows without unit were left empty because % versus count is not settled by the name. The polymorphonuclear codes have no direct candidate except an out-of-target PD one. I mapped pf-polynuk to neutrophils with low certainty.

#### Group 129

Adenovirus rows were mappable from the name. The amino acid rows (3614, 3617, 3618, 3619) have no unit or values, so I can't tell a panel from a total or fix the quantity. I left them empty. Row 3612 has no specimen prefix, so stool is inferred from the guess and I rated it low. The candidate list had no plasma-specific amino acid concept.

#### Group 130

Most rows were monocyte and myelocyte differential codes, and they mapped cleanly. Rows with no unit were read from reference ranges and value magnitudes. I used plain concepts (no Automated or Manual count method) because the codes don't state a method. Row 3655 (pleural fluid) is a mistake: I picked a Body fluid concept, but the pleural concept 3031199 was in the list and is the better fit. The `-m` suffix is decoded as "supine", which looks like a misreading of "manual", so I left the method off. The `-myconho` and `-mycoty` rows have no specimen, so those mappings are low confidence. The guess for row 3622 included a culture method that the code doesn't state.

#### Group 131

Most neutrophil rows mapped to the plain blood count and percent concepts, since the codes state no method. I left blank the rows with no unit, values or ranges, because they can't settle count versus percent. I also left blank the combined neutrophils+eosinophils CSF and synovial rows (the candidates had no combined-component concept), and b-pseutro. Row 3672 (b-neutmik) hints at a manual count, but no quantity is given. Row 3662 has fractional values under a % unit, which is ambiguous. The "-m" suffix on l-neut-m was wrongly decoded as supine.

#### Group 132

Most rows mapped directly from the specimen prefix and the e6/l or e9/l unit. Weak spots: capillary blood (cb-) and secretion (se-) have no specific candidate, so I used Blood and Body fluid, both at low or medium certainty. The unit-less rows were mapped from reference ranges and value magnitudes. The bare `leuk` code has no specimen, so I inferred urine from the unit and reference range. Rows 3725 and 3726 are the least certain on specimen.

#### Group 133

Most rows are leukocyte counts in blood or urine and mapped to the plain concepts, because the codes don't state a method. Capillary-blood rows (cb-leuk-*) had no capillary candidate, so they fell back to generic Blood with low certainty. Left empty: b-leuk-o with no unit (no blood presence concept offered), s-leu-eo (serum eosinophils, nothing fits) and li-leukmuu (no unit or values). The guesses of "by Automated count" were mostly not supported by the code text, so I did not adopt them.

#### Group 134

Most rows mapped cleanly. The fraction panel codes (-fr) have no exact panel in the candidates, so I used the interpretation-by-electrophoresis concepts at low certainty. Rows with no unit or values (cu-prot, du-prot with no unit) are weak. Row 3778 is left unmapped because nothing fixes its quantity.

#### Group 135

Most erythrocyte count rows mapped to plain specimen-specific concepts. Gaps: no urine or bronchial cell-count panel among candidates. Bare 'eryt' with no specimen (row 3826) and the 'notto' findings codes were left unmapped. Erythroblasts were mapped to nucleated erythrocytes, which is a reasonable synonym. No-unit rows got low certainty. The PD-fluid candidates all carry a method the code does not state.

#### Group 136

Transferrin and triglyceride rows mapped well. Rows with no unit and no values (name-only) left empty where the quantity could not be fixed, though some had reference ranges. Thrombin time (traihus/traika/traispr) and pt-ttr+inr (% activity) had no fitting plain candidates; the search returned control or special variants only.

#### Group 137

Mapped tacrolimus, platelets, PAPP-A MoM, free hCGb MoM and NT MoM. Weak spots: thrombin time (only a control-plasma concept was offered), d.pteronys (no species-specific concept, so I used the European house dust mite synonym), and bone marrow chromosome analysis (no candidate). heptem/ml was too unclear to map. Chromosome panels were mapped to G-banded concepts even though the code doesn't state the method.

#### Group 138

Most rows are serum/plasma urate in umol/l, mapped easily. Several rows have a mmol/l or missing unit but values/ranges show umol/l. The unitless dU-uraat, sy-uraat and u-uraat rows are low-confidence because the quantity cannot be fixed. The bare 'uraatti' has no specimen, so serum/plasma is an inference.

#### Group 139

Most rows mapped from unit and specimen. Rows with name-only evidence were left empty. Urea in Serum or Plasma (3020779) has 0 records, so I used the Serum, Plasma or Blood variant at low certainty. The Se- (secretion) rows were mapped to Body fluid as the closest fit. Row 3931 (du-urea) is a low-certainty guess at mmol/24h with no unit or values.

#### Group 140

Mapped most rows that have a unit or values. I left name-only rows unmapped because the quantity isn't fixed. Rows 3986 and 3987 (ohrajauho, barley flour) have no barley candidate, and the guess pointed to mugwort wrongly. Row 3972 (ESR) has no clean blood-ESR candidate. Row 3996's 'alb' part is unexplained, so I mapped it as urine creatinine with low certainty.

#### Group 141

Mapped renin, plasma/urine creatinine and plasma urea rows where a unit or values fixed the quantity. Left name-only rows empty. The creatinine clearance rows (ml/s/173m2) had no concept fitting: all candidates are mL/min with a stated collection time. Renin posture variants (makuu/pysty) mapped to supine/upright concepts. Qualifiers a/o/v in p-a/o/vreninm are unclear (possibly sampling site), so I used the plain concept at low certainty.

#### Group 142

Most rows are urine albumin/creatinine in mg/mmol or g/mol. I chose the [Ratio] concept 3020682 (g/mol target) over the Mass Ratio concept 3034485, because the Finnish unit is mass per mole. This is a judgement call: the Mass Ratio concept has far more records. Rows with no unit, values or ranges were left empty. These are the calcium, sodium and phosphate creatinine ratios, the protein/creatinine row with no unit, and u-albkres without a unit. For several unit-less albumin rows I relied on reference ranges of about 3, which suggest mg/mmol, so those are low certainty. u-makrof is mapped to the HPF macrophage concept, but the field size is not stated in the code. u-sakkaa is a weak match.

#### Group 143

Mapped rows with a unit (e6/l, u/field, ug/l, u/ml). Name-only rows left empty because the quantity (count vs presence) cannot be fixed. Small round epithelial cells and "other casts" have no exact concept; small round approximated as non-squamous (low certainty). Plain "Casts [#/volume] in Urine" was not among the candidates, so the automated-count concept was used for casts.

#### Group 144

Most rows mapped easily. Weak spots: f-hhb-o (no generic stool human Hb presence concept; picked a 1st-specimen one at low confidence — arguably should be empty), p-hcg-tot (no unit, property uncertain), s-ck-tot without unit left empty. Urine pH rows given plain concept since the code doesn't state test strip.

#### Group 145

Most drug-screen rows mapped cleanly to the plain urine Presence concepts. Rows with no unit or values rely on the name alone. That is acceptable for qualitative codes, where the suffix -O settles the property. Weak spots:
- u-huum-o and u-huumlct have only generic panel or screen concepts, so I mapped them with low certainty.
- u-ominp-h (specific gravity by value) has no clean method-free candidate, so I left it empty.
- For u-nitr-o I chose the test-strip concept for the 'estimate' row and the plain concept for the others, which is a judgment call.

#### Group 146

Mapped the ketone, specific gravity, crystals and collection-duration rows. Left u-keto-de (values look like clock times) and u-syto-1 (urine cytology, no clean candidate) empty. The panel rows (u-tutk-1, u-tutkesi) are low-certainty guesses at the complete urinalysis panel. For u-suhti-o I chose the test-strip concept on the strength of the -O suffix. That is a moderate inference, since the code does not name the method.

#### Group 147

Nearly all rows mapped; the candidate list had the right concepts. Weak spots: the immunofixation rows, which are qualitative, and the unit-less name-only rows. I mapped those on the analyte alone because each has only one LOINC form. I mapped nU- (night urine) osmolality to plain urine osmolality because the candidates had no night-urine concept. du-normet in umol/l and s-normet in umol/l have odd units; I chose the property from the name and values. I mapped cu-aika to collection duration even though the unit is seconds and the target is hours.

#### Group 148

Most rows are name-only differential panels, so panel choice is low-confidence. Unmapped: b-diffi-kd, b-diffi-m, the lymphocyte diffs, the unitless b-tbifng and u-diffi (no urine differential panel in the candidates). The b-tbifng rows with units mapped to the background-corrected IFN-gamma concept, which is a guess at its qualifier.

#### Group 149

Most rows mapped by analyte. Specimen 'vieri' (blood) was often mapped to Serum or Plasma concepts for CRP and troponin because they are the dominant forms; this is a judgement call. Row 4246 left empty since no evidence fixes the troponin quantity.

#### Group 150

Nearly all rows are name-only microbiology culture codes, so I mapped them on organism, specimen and culture alone. The candidate list had no Mycobacterium tuberculosis culture concept in LOINC, so rows 4258, 4260, 4264 and 4265 fall back to Mycobacterium sp, which is low or medium certainty. Row 4252 (Legionella qualitative) is a weak match: I assumed an antigen test. Row 4271 has a unit, but the unit alone doesn't fix the CKD-EPI creatinine formula. Row 4260's TB stain plus culture code, and row 4265's equivalent, are ambiguous.

#### Group 151

The CRP rows with a unit mapped easily. The rows with no unit or values got the usual CRP concept at low certainty. HbA1c in mmol/mol has no exact molar-ratio concept among the candidates, so I used the generic HbA1c/Hb concept at low certainty. I left the HbA1c and TnT rows with no unit or values unmapped. The TnT row with a ng/l unit has only 7 records, so it is weakly supported.

#### Group 152

Most rows mapped. "pika" (rapid test) led me to the rapid-immunoassay CRP concept, which has zero record_count, so that choice is a risk. Name-only rows were left empty. The MPO and PR3 antibody rows have no unit, so the quantity can't be fixed. The Troponin T row is uncertain between the plain and high-sensitivity concepts.

#### Group 153

Most point-of-care (pika) rows mapped to whole-blood concepts. Rows with name-only evidence were left empty. D-dimer DDU/FEU and troponin specimen choices are uncertain; the rapid-immunoassay troponin concepts have zero record counts.

#### Group 154

Most point-of-care blood gas, Hb, INR and pH rows mapped well. HbA1c in mmol/mol (IFCC) rows (4351, 4352, 4363) were left empty because no candidate holds a substance-ratio form. The HbA1c % rows map to the plain concept. Immunohistochemistry and frozen-section pathology rows (4364, 4365) had no fitting candidate. Rows with no unit (4346, 4347) are low certainty.

#### Group 155

Most rows are ionized calcium in various specimens. There is no plasma-only or serum-only candidate, so I used Serum or Plasma. Rows with no unit and no values were left empty, because ionized Ca has both molar and mass forms. The 'het-ion' codes are acid-base-with-electrolytes panels. I mapped the arterial and venous ones to the closest gas-and-electrolytes panels at low certainty. The capillary one had no panel candidate. The hematocrit guess for ab-het-ion misread 'het' as hematocrit.

#### Group 156

All rows are ionized calcium adjusted to pH 7.4. The candidate list has no serum-only concept, so I used Serum or Plasma for S, P, fS and unspecified-specimen codes. Capillary rows (`cb-`) went to the capillary blood concept, which has a record_count of 0 but matches the specimen. Rows with no unit were mapped from the name and from reference ranges around 1.2, which imply mmol/l, so they have low certainty. Rows 4407 and 4423 have no specimen prefix, so their specimen is a default and not stated in the code.

#### Group 157

Globulin fractions and microglobulins mapped; unitless rows left empty. The cU-a1miglo ug/min rows mapped to the 24 h urine mass/time concept as the closest available, with low certainty. Specimen for globulin fractions is assumed serum/plasma because the code has no prefix.

#### Group 158

All 8 rows were mapped to plain concepts. The code names give no method, so I chose the plain concepts over the "by Immunoassay" variants. The beta globulin rows have no specimen prefix, so I assumed serum or plasma. The 24-hour urine volume rests on the value magnitudes (median about 2 L), not on the code name. The candidate list covered every row.

#### Group 159

Mapped most rows. Gaps: MRSA perineum/rectal and nose+throat, testosterone/SHBG ratio, and RNP 70k have no fitting candidates. Immunoblot antibody rows only had approximate-method candidates, so they are low certainty. Row 4482 (oma-b-fidd) is ambiguous; I chose CRP with weak evidence, which is probably wrong, because 'fidd' may not be ferritin. The reasoning text is empty and the ferritin choice is contradictory, so that row should be reviewed.

#### Group 160

Most rows are C-peptide and mapped to the plain molar Serum or Plasma concept. The post-meal rows (suffix a / aterianjälkeinen) map to the post-meal concept, which has 0 records but is in target. There is no plasma-only candidate, so plasma rows use Serum or Plasma. I left row 4509 empty because it has no unit or values and C-peptide exists in both mass and molar forms. Row 4512 (s-c-pepaj) is an uncertain post-meal reading. I chose not to use the --fasting concept for the fP/fS rows because fasting is not part of the specimen.

#### Group 161

Most rows are CRP variants; I mapped rows with unit or values to plain serum/plasma CRP, hs variants to the high-sensitivity concept, and cb- rows to capillary blood. Name-only rows were left empty per the evidence rule, though CRP is almost always mg/l, so this is conservative. The b-crp row used the Serum/Plasma/Blood concept (0 records) because the specimen is blood. No candidate for porphyrin (no unit), TSH screen, or wheat antibody class was clearly settled.

#### Group 162

Vitamin and bilirubin rows mapped well. I left rows with only a name (no unit or values) unmapped. I mapped some of those anyway when the sibling code showed a plausible unit and the analyte was clear; that breaks the rule against borrowing from siblings, so treat it with caution. Plasma holotranscobalamin and active B12 (s-b12-akt) lacked a clear candidate. P-B12-BC only had an unsaturated binding capacity concept, which is a loose fit. The "lap" and "vt" bilirubin codes are undecoded, so those mappings are low confidence.

#### Group 163

Most CA tumour-marker rows map cleanly to the Serum or Plasma Units/volume concepts. Weak spots:
- C1 inhibitor functional (% of normal) was mapped to the functional/total ratio concept, which is only an approximation.
- COVID rows rest on the name alone, so specimen and method are assumed.
- Row 4598 (ionized calcium, no specimen stated) is a blood guess.
- Rows 4604, 4605, 4614 and 4615 (C1 inhibitor antigen) went to the Serum or Plasma concept because no serum-only or plasma-only candidate was offered.

#### Group 164

Most rows mapped. Name-only rows (4632, 4653, 4660, 4662, 4647) left empty because the quantity was not fixed. The candidate list lacks a CK-B concept and a CK-BB presence concept. CK-MM and CK-BB only had electrophoresis variants, so those mappings are low certainty. The "-32" suffix on s-d-25-32 is unexplained.

#### Group 165

All rows are name-only pathology report codes, so I mapped them to document-type concepts (organ Pathology biopsy report). Organ-specific rows (bone marrow, kidney, liver, breast, prostate) fit well. Several Ts-pad variants (surgical specimen, ISH, cytology, colon) only have the generic tissue report, so their certainty is low. Sentinel and frozen-section lymph node codes have no exact concept in the list. A colon biopsy report concept was not among the candidates.

#### Group 166

Counts (b-/e6,e9) mapped well. For percent rows I chose lymphocyte-denominator concepts for CD3/CD19 (zero records, but Ly- prefix states it); this is a judgment call that a record-count preference would reverse. No CD3+CD8+ fraction concept in the candidates, so the CD8 percent rows are left empty. No moles-by-dialysis free T3 candidate, so plain free T3 was used. Name-only rows have lower confidence.

#### Group 167

Nearly all rows are NT-proBNP in plasma/serum, mapped to 3029187 (the high-use concept). Rows with no unit and no values were left empty per the evidence rules, even though NT-proBNP is practically always ng/l in Finland. That is a conservative choice and could be relaxed for this analyte. The pleural fluid row mapped to the only pleural candidate. The point-of-care row (4727) and the 'ps-' row (4760) have uncertain specimens and are marked low.

#### Group 168

Nearly all rows map to three concepts: total PSA, free PSA and the free/total ratio. I left three rows empty. Rows 4769 and 4792 are ratio-named codes (suh) whose unit is ug/l with values of 0.2–3. The unit is probably mislabelled, and I couldn't tell total from free PSA. Row 4766 is name-only with an ambiguous code. The candidate list had every concept needed. I chose the % ratio concept over the pure-mass-fraction one because the latter has no records. For rows without a unit I inferred the quantity from the v/t or suh text in the name, so those are low or medium certainty.

#### Group 169

Most eGFR codes mapped by formula (MDRD, CKD-EPI, cystatin C, combined). Left empty: Cockcroft-Gault rows (no candidate), the dexamethasone test row with no data (4813), and creatinine clearance (4834). Formula-less variants (gfr-kre, gfre-3, gfr-arv) took the generic eGFR concept at low certainty. Assuming gfre means MDRD is an inference from the LongName on some rows.

#### Group 170

Mostly panel/study-type codes with no units. EKG variants (atk, oma, hoi, 15) can't be distinguished, so I used the generic EKG study at low certainty. pt-potot was left unmapped because the code is unclear. The polygraphy mapping is approximate.

#### Group 171

All rows mapped. Appearance codes lack unit and values but have one LOINC form per fluid, so they are medium confidence. Body temperature rows are clear from °C and values near 37.

#### Group 172

Most rows are D-dimer in mg/l (values ~0.2–2, reference <0.5), so I mapped them to the plain FEU [Mass/volume] concept. That is the most-used one, and the codes name no immunoassay method. Rows with no unit, values or ranges were left empty because the quantity can't be fixed. p-fimo-o (fibrin monomer, qualitative) only had a hemagglutination-method presence candidate, so it is low certainty. The mg/l versus ug/L target unit is a simple conversion.

#### Group 173

Most rows are TSH or TSH-receptor-antibody codes and mapped to the common Serum or Plasma and Serum concepts. The /0, /20 and /60 rows were mapped to the TRH-stimulation concepts. TRH is inferred from the time suffixes, so those are low certainty. Several rows have no unit or values, so the quantity rests on the usual form for TSH and is low certainty. Suffixes such as ong, ver, refl, peg and 1:10 have no concept equivalent and were ignored. The 'vver' suffix on the T4 row was read as 'free', which is uncertain.

#### Group 174

Electrolytes, lactate, antithrombin and viscosity mapped fairly directly. The troponin T codes (-hoi, -lb, -vt, -tntp) have unclear suffixes. I mapped them to the plain Serum or Plasma concept, and only -hy to the high-sensitivity concept. The p-tt-* codes were read as thromboplastin time (Quick) reported in percent. That reading is uncertain. pt-nkäsp could not be identified. The candidate list has no troponin point-of-care concept and no qualitative troponin concept.

#### Group 175

I mapped most rows. Panels were not an issue here. The rows with no unit or values were the weak ones. For some of them (fibrinogen, factors II, VII, VIII, IX, XII) a reference range implied the unit, so I mapped them with low or medium certainty. I left two rows empty: p-at3ag with no unit (4963) and p-fviiiab (4981). Antithrombin Ag and factor VIII antibodies each have several LOINC forms, and nothing in those rows picks one. Factor XIII only had a chromogenic candidate, and the code doesn't state a method, so those rows are low. Several code types (virus antigens, p-vwf-ty) gave no specimen or method, so I took the plain "in Specimen" concepts. The guesses for the parainfluenza rows named "Human parainfluenza", which doesn't match the candidate names, but the search still found the right concepts.

#### Group 176

Mapped most rows. Name-only rows (5000, 5012) left empty. The 'pika' (rapid test) prefix pushed CRP to the rapid immunoassay concept, which has 0 records, a risk. Specimen for pika K/Na/creatinine is unstated, so I used Serum or Plasma. For the HbA1c rows with no unit, I inferred mmol/mol from values.

#### Group 177

Mapped the K, Na, copper, urea pre/post, lactate, glucose and capillary rows with good evidence. COVID and lupus codes were ambiguous (specimen/method not stated), so they got low-certainty or empty results. No-unit rows with no values were left empty. The candidate list lacked an aPTT-based lupus screen concept and a plasma basic metabolic panel.

#### Group 178

All rows mapped. Transferrin rows go to the mass/volume serum-or-plasma concept (in target, most used). Desialotransferrin rows go to the generic CDT/total transferrin ratio concept; a more specific disialo concept exists but the name doesn't say disialo explicitly beyond 'desialo', which is ambiguous. Row 5043 has no evidence beyond the name, so it is low certainty.

#### Group 179

The candidate list covered every row. The creatinine, creatine kinase and intact PTH concepts were all present. Rows with no unit and no values (5056, 5058, 5070) are low certainty: I assumed the usual Finnish unit rather than reading it from the row. PTH ng/l and pmol/l are split by unit. The row 5052 name "parathomoni" is misspelt; I read it as PTH. Row 5065 "pika" (rapid) has no matching candidate, so it takes the plain concept.

#### Group 180

All 12 rows are TSH and map to Thyrotropin [Units/volume] in Serum or Plasma (3009201), which is in the candidate list and in target. The guess was right here. Rows with no prefix (5081–5084) got Serum or Plasma as the default, so their specimen is not confirmed by the code. Blood (3023399) is a possible alternative for them. Rows 5080, 5082 and 5084 have no unit or values. They rest on the analyte having one dominant LOINC form and on reference ranges that fit mIU/L.

#### Group 181

Most rows mapped cleanly. Prealbumin rows (5102, 5103, 5105, 5117, 5118) were left empty: the list has no Transthyretin [Mass/volume] concept, only Prealbumin mg/L (3013742), which is arguably the same analyte (LOINC prealbumin is transthyretin). That is a likely gap in the candidates, or a case where 3013742 should have been taken. Calprotectin ug/g (5088) has no good Mass/mass candidate, so the pick is low certainty. Troponin T in 5104 was assumed high-sensitivity from the ng/l unit and the values.

#### Group 182

Most rows mapped cleanly. The guess for maksa-2-isoentsyymi said bone ALP, but the name says liver 2, so I used the liver 2 concept instead. No plasma-only candidates were offered, so plasma-prefix rows went to Serum or Plasma. I left unit-less B12 and 25-OH D rows empty because the mass and molar forms can't be told apart. For the CA and liver-isoenzyme rows without a unit I still picked a concept, at low certainty, because only one property is normally used.

#### Group 183

Candidate list covered all analytes. Rows with no unit and no values (the 8-record blanks) were left unmapped as the quantity (count vs fraction) can't be determined from the name alone. Method "Automated count" was applied only where the code says kone (machine); plain concepts used for b-diffi and b-kdiffi, where the code does not state a method.

#### Group 184

Most rows are blood count components mapped from name, unit and values. The main ambiguity is plain vs "by Automated count" concepts: I chose plain where it was offered, since the code doesn't state the method, and automated where no plain % concept was in the list (baso%, neut%, lymph%, hct). That makes the choice inconsistent across the group and could be revisited. Rows without a unit were mapped from reference ranges at low certainty. The IG row with no unit, values or range was left empty.

#### Group 185

Most rows mapped well. Weak points: the urine strip rows with no unit or values (5240, 5242, 5244) assume the Presence form. The fasting-plasma/serum pH rows and the unspecified-specimen testosterone rows rest on defaults. The pleural-fluid C4 row with no unit is low certainty. The arterial bicarbonate rows (5225, 5226) mapped fine.

#### Group 186

Most rows are routine cell counts and mapped easily. Erythroblasts have no exact LOINC concept in the candidates, so I used Nucleated erythrocytes in Blood (medium or low certainty). Many rows have no unit, so I took the quantity from the reference ranges. Where a code has no specimen prefix, I assumed blood from the context. The u/field rows map to the generic urine-sediment [#/area] concepts, not the HPF-specific ones. Row 5279, leukosyytit in e6/l with no specimen, is a low-certainty guess (body fluid).

#### Group 187

Most rows mapped. Base excess, blood counts and differential rows are solid. Qualitative "(kval)" rows are weaker: the urine specimen is unstated for the unprefixed ones, and I chose the presence concept (e.g. 3045424, 3045414) rather than the guessed test-strip method, except for nitrite and ketones, where the test-strip concept has the most records. Rows with no unit and no values (name-only) were mapped at low certainty using reference ranges or analyte convention. No candidate for the CSF counts with a unit-neutral form was missing.

#### Group 188

Most rows mapped easily to total, LDL or VLDL cholesterol in mmol/l. I left the two ratio rows (5351, 5353) empty by mistake. The candidate 3016087, Cholesterol.total/Cholesterol in HDL [Molar ratio], fits both and should be chosen on a re-run. Rows with no unit or values (5345, 5348, 5358) were mapped at low or medium certainty from the name alone.

#### Group 189

Most rows mapped to the plain Blood concepts, with no method qualifier because no code states one. Four rows have no unit, no values and no reference range (5373, 5376, 5387, 5395), so I left them empty. Rows 5365, 5369, 5382, 5385 and 5390 also lack a unit and values. I mapped them anyway because their reference ranges fix the quantity (about 0.01-0.45 is a count, about 0-6 or 39-78 is a percentage). Row 5366 carries "(ko)", which I could not read, so I treated it as plain blood at low certainty. The candidate list had every concept I needed.

#### Group 190

Hemoglobin, platelet, IgA/E/G/M and subclass rows mapped. The candidate list had no MCH (Hemoglobin [Entitic mass] in Red Blood Cells), so the pg rows are unmapped. HbA1c in mmol/mol has no IFCC concept in the list. I mapped the pure-fraction concept 42869630 at low certainty, but it is probably wrong, so review it. Rows with no unit or specimen were left empty. I was conservative with the unspecified-specimen immunoglobulin rows 5411 and 5412. I could have mapped 5411 to IgA in serum or plasma, since values and unit support it.

#### Group 191

All rows are free T3 or free T4 and mapped to the molar Serum or Plasma concepts. Rows with a pmol/l unit are well supported. Rows with no unit and no values (5442, 5444, 5446, 5448, 5450) rest only on the Finnish convention of reporting these in pmol/l, so they are low certainty. Row 5438 has no unit or values, but its reference range of 11-22.7 matches pmol/l, so it is medium certainty. The candidate list held everything needed. I did not pick the Immunoassay variants because the names state no method.

#### Group 192

Nearly all rows mapped to common in-target concepts. Weak spots: rows with no unit and no values (name-only) were mapped where the code name fixes the unit (e.g. 'mmol/l' in the name) or the analyte has a single typical form. Renin and troponin T were assumed in units/volume and mass/volume respectively. Troponin T high-sensitivity was not claimed because the names don't state it. Pikatesti creatinine was mapped to the plain concept as no rapid-method candidate exists.

#### Group 193

Rows with a unit (iu/ml, u/ml, kiu/l) mapped to the Serum or Plasma Units/volume concept. The candidate list has no plain serum-only or plasma-only Units/volume concept, so I used the generic one. Rows with no unit and no values were left empty. Rheumatoid factor has both presence and quantitative forms, so the name alone can't settle which one applies. Some of these rows may be quantitative, for example the "(kvant)" ones, but I chose not to guess.

#### Group 194

Most rows mapped easily: lipids, creatinine, urate and NT-proBNP. The eGFR rows are uncertain because the code does not state the formula. I assumed CKD-EPI for gfre and MDRD for gfre-md. The two HbA1c mmol/mol rows (5534, 5536) are unmapped because the candidate list has no [Moles/mole] HbA1c concept. The guess "Hemoglobin A1c [Moles/mole] in Blood" retrieved nothing usable. Rows with no unit and no values (5517, 5519, 5521) are low certainty. They rest on the analyte's usual form, not on evidence in the row.

#### Group 195

All 13 rows are triglyceride variants, and all map to Triglyceride [Moles/volume] in Serum or Plasma (3025839). I ignored the fasting concepts because fasting is not part of the specimen, and the code doesn't state a fasting duration. Rows with no unit or values (5538, 5542, 5544, 5547, 5549) rest on the Finnish norm of reporting triglycerides in mmol/l. Their certainty is therefore medium or low. The candidate list had what I needed.

#### Group 196

I mapped most rows that have a unit or values. I left five rows unmapped (5556, 5558, 5564, 5566, 5568) because they have neither, so the quantity can't be fixed. I mapped the qualitative urine albumin rows to the test-strip presence concept, but the strip method is an assumption. For rows 5550 and 5551 the code doesn't state the specimen either. The troponin mapping in row 5567 is uncertain. The name doesn't say T or I, so I picked the high-sensitivity T concept because the values are in ng/l.

#### Group 197

Most rows mapped. Gaps: no plain birch IgE or pollen panel concept, no small round epithelial cell concept, and no plain urine specific gravity LOINC. The TTG antibody rows (name only) were left empty because the antibody class and unit aren't stated. Hyaline cast mappings are low certainty because 'lieriöt' doesn't say hyaline. Row 5578 has implausible potassium values (about 45), which suggests a unit or analyte problem.

#### Group 198

Most rows mapped cleanly. I left two name-only rows empty (5626 RBC folate, 5629 blood lactate) because moles and mass forms both exist and nothing fixes the quantity. RDW rows use the plain "Erythrocyte [DistWidth] in Red Blood Cells" concept because the codes don't state "automated count". The guesses' "by calculation" wording on the standard bicarbonate rows had no matching candidate, so I used the plain "standard" concepts. LDH concept 3016436 has no target_unit, but the row unit is U/l.


