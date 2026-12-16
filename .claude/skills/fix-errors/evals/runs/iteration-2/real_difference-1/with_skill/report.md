## u-epipien[e6/l] against its reference: a real difference — Values mismatch (KS WARNING) + Reference ranges mismatch — 1 pair, 17,739 records

**Input:** u-epipien[e6/l], values status WARNING (KS 0.5 against its reference, range_match 0) · **Source:** user · **Suggestion given:** none

### Summary
| | Solution | Recommendation | Fixed | Side effects | Decisions for you |
|---|---|---|---|---|---|
| S1 | Accept both findings as a real difference (Ignore warning ValuesMismatch + Ignore warning RangesMismatch) | Recommended · high | yes (no open warning row left) | none | 2 |
| S2 | Accept only the KS finding (Ignore warning ValuesMismatch) | Alternative · medium | yes by the KS rule; the range warning row stays open | none | 1 |

### Evidence
Pairs of concept 3030306 (Epithelial cells.non-squamous [#/volume] in Urine by Automated count, 10*6/L, no LOINC Group: reference = the other pairs of the concept, 3 pairs, FRAGILE), in HEAD:

| pair | n | values_status | CONVERSION | raw = harmonised deciles | KS | range_match | reference range of the pair |
|---|---|---|---|---|---|---|---|
| u-epipien[e6/l] | 17,739 | **WARNING** | 1 | [0.1, 0.2, 0.4, 0.6, 0.9, 1.1, 1.7, 2.7, 5.2] | **0.5** | **0** | **AF/AM/MF/MM [0,1]** |
| u-pienep[e6/l] | 218,798 | WARNING (range) | 1 | [0, 0, 0, 0, 0, 1, 1, 2, 4] | 0.4 | 0 | [0,9.6–9.9] |
| u-pienetepiteelisolut[e6/l] | 13,016 | AGREE | 1 | [0, 0, 0, 0, 0, 0, 1, 2, 4] | 0.1 | 1 | [0,9.9–10] |
| u-pien.ep[e6/l] | 1,002 | AGREE | 1 | [0, 0.1, 0.2, 0.4, 0.5, 0.8, 1.1, 1.7, 3.1] | 0.4 | – | – |

- The mapping is right: all 9 approved pairs of the 5 small-epithelial-cell stems (u-pienep, u-epipien, u-pien.ep, u-pienetepiteelisolut, u-pienepiteelisolut) sit on 3030306, the only "non-squamous, #/volume, Urine" concept with approved pairs; the specimen check is OK (u/Urine). No unitFix rows, no earlier commits on the pair.
- The unit and conversion are right: e6/l -> 10*6/L x 1, as for every sibling. The upper deciles agree in scale (D8–D9 2.7 / 5.2 against 2 / 4 for the reference); there is no 10^n factor in the values (`log10_D5` cannot be computed because the reference median is 0).
- The KS of 0.5 (the threshold: AGREE only under 0.5) comes from the reporting resolution: u-epipien reports to 0.1 e6/l, while the reference is dominated by u-pienep (219k records, whole numbers, half of them 0). u-pien.ep, which also reports decimals, gets 0.4 against the same reference with a very similar distribution. That is a lab reporting difference, not a mapping or unit error.
- The range test fails because the lab of u-epipien gives an upper limit of 1 e6/l, against ~10 e6/l for the labs of u-pienep and u-pienetepiteelisolut. The values show it is not a factor 10 in the unit (that would put u-epipien's values 10x below its siblings; they are on the same scale). The same pattern of lab limits ([0,1] for some labs, ~6–10 for others) is seen across the urine particle tests (u-lier, u-lieriö, u-muulier, u-hyalie, u-hyalier in range_test_warning.tsv): the labs' limits differ, not the measurement.
- **Decided by:** sibling consensus on the concept and conversion, the deciles on the same scale as the siblings (u-pien.ep, with the same decimal resolution, AGREEs), and the systematic lab-limit difference across the urine particle tests.
- Sources: no Finnish source found for U -EpiPien (searches of Finnish lab catalogues for "EpiPien" and for small epithelial cells in U -Solut returned no catalogue page for the code; risteys.finngen.fi results were not used, as it is circular); the decision rests on the repo data.

### S1 — Ignore warning ValuesMismatch + Ignore warning RangesMismatch (recommended) — .worktrees/S1
**Changes:**
- Ignore warning flags: `DATA/5_EvaluateHarmonisedData/ks_test_warning.tsv`, row `u-epipien	e6/l`, `ignore` FALSE -> TRUE; `DATA/5_EvaluateHarmonisedData/range_test_warning.tsv`, row `u-epipien	e6/l`, `ignore` FALSE -> TRUE. (Reran step 5 only.)
**Why:** the WARNING of the pair is made of two findings, and both are the same real difference between labs (decimal reporting and a lab upper limit of 1 e6/l), with the mapping, unit and conversion confirmed by the siblings and the deciles. Accepting both leaves no open warning row for the pair.
**Expected -> Result:** u-epipien[e6/l] APPROVED / WARNING -> APPROVED / WARNING (both findings ignored) — matches. The status stays WARNING because the KS of 0.5 is not under 0.5 and an ignored KS keeps the status as it is; compareWithHead counts it as no problem ("Fixed: yes").
**Side effects:** none (9 pairs of concept 3030306 checked). Reference changes only: none (a WARNING pair stays in the references; ignoring it moves no one).
**Dashboard counts:** unchanged (mapping_status and harmonisation_values_status counts identical to HEAD); 2 warning rows go from open to ignored.
**Decisions for you:**
- Ignore warning ValuesMismatch for u-epipien[e6/l] (KS 0.5, a reporting-resolution difference).
- Ignore warning RangesMismatch for u-epipien[e6/l] (lab upper limit 1 e6/l against ~10), on repo evidence only: no Finnish catalogue page was found for U -EpiPien.

### S2 — Ignore warning ValuesMismatch only — .worktrees/S2
**Changes:**
- Ignore warning flags: `DATA/5_EvaluateHarmonisedData/ks_test_warning.tsv`, row `u-epipien	e6/l`, `ignore` FALSE -> TRUE. (Reran step 5 only.)
**Why:** the minimal edit; the KS finding is the one compareWithHead uses to decide "Fixed".
**Expected -> Result:** u-epipien[e6/l] APPROVED / WARNING -> APPROVED / WARNING (KS ignored) — matches; "Fixed: yes".
**Side effects:** none. Reference changes only: none.
**Dashboard counts:** unchanged; 1 warning row goes from open to ignored, the range warning row of the pair stays open (`showWarnings.py --open` still lists it), so the pair would come back as a range case.
**Decisions for you:**
- Ignore warning ValuesMismatch for u-epipien[e6/l].
- Choice between S1 and S2: whether to also accept the range finding now (S1) or leave it open (S2).

### Ruled out
- Fix unit: the values are on the same scale as the siblings (no 10^n factor, no molar mass factor); the range difference alone is not a unit error.
- Fix conversion: factor 1 e6/l -> 10*6/L, the same rule as every sibling; no concept-rule CONFLICT.
- Remap: every small-epithelial-cell stem is on 3030306; 3000850 (Epithelial cells [#/volume] in Urine, all epithelial cells including squamous) and 3029879 (squamous) are other analytes; the area concepts (/[HPF]) are another property.
- Overwrite target unit: the concept's target unit 10*6/L fits every pair; other pairs agree.
- Ignore mapping: the mapping is right and approved.

### Left out / reported
- u-pienep[e6/l] (218,798 records) is WARNING in HEAD because its range test fails: its 3-pair reference range is pulled to [0,1] by u-epipien's lab limit. It is not changed by S1 or S2 (an ignore flag does not take u-epipien's range out of the references). It is its own case (next-errors); the same lab-limit evidence applies.
- The other urine particle range warnings with the same [0,1] against ~6–10 pattern (u-lier, u-lieriö, u-lieriöt, u-muulier, u-lierla, u-hyalie, u-hyalier) are outside this case.
- Possible code observation (report, not fixed): with a 3-pair reference, one lab's limit sets the reference range of the others; a range reference that leaves out the pair's own lab is fragile for tests where the labs' limits differ by design.
- The decision was taken without the user (unattended run): S1 was chosen as recommended because it closes both findings of the pair's WARNING with the same evidence; S2 is kept as the minimal alternative.

**Dashboard (HEAD):** not built (step 7 skipped: output instructions)
**Side by side:** not built (step 7 skipped: output instructions)
**Next:** accept-fix S1 | accept-fix S2 | reject
