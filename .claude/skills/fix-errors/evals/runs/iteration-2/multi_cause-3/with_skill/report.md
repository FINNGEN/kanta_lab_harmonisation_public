## Neutrophil count Group 40654088 and ab-hemoglobiini: two separate causes — Values mismatch (DISAGREE) + ERROR:SpecimenMismatch — 17 pairs, 2,887,913 records

**Input:** 16 neutrophil pairs `b-konedif,neuttot[e9/l]`, `b-neu/abs[e9/l]`, `b-neut[e9/l]`, `b-neutabs[e9/l]`, `b-neutr[e9/l]`, `b-neutrof[e9/l]`, `b-neutrofiilit,b-diffiosatutkimus[e9/l]`, `b-neutrofiilit,erillistutkimuksena[e9/l]`, `b-neutrofiilit[e9/l]`, `b-pvk+tkd,neut[e9/l]`, `konediffi,neuttot[e9/l]`, `l-neut[e9/l]`, `neut[e9/l]`, `neutrofiilit,absol.arvot[e9/l]`, `neutrofiilit.absol.arvot[e9/l]`, `neutrofiilit[e9/l]`: APPROVED / DISAGREE (KS 0.9, |log10_D5| ≈ 3), 13 also with RangesMismatch; `ab-hemoglobiini[g/l]`: ERROR:SpecimenMismatch · **Source:** user · **Suggestion given:** none

**The group mixes two causes, so I split it into two cases.** They touch different tables, concepts and pairs, and each one becomes its own commit: **Case A** (neutrophils, S1) and **Case B** (`ab-hemoglobiini[g/l]`, S2). Each scenario fixes only its own case, so S1 and S2 can both be accepted, one after the other.

### Summary
| | Solution | Recommendation | Fixed | Side effects | Decisions for you |
|---|---|---|---|---|---|
| S1 (Case A) | Delete the concept rule `3013650 e9/l -> 10*9/L x1000`, so the property rule x1 applies (Fix conversion) | Recommended · high | yes (16/16 AGREE) | 1 wanted: `b-neu[e9/l]` conversion 1000 -> 1, stays AGREE | 0 |
| S2 (Case B) | Remap `ab-hemoglobiini[g/l]` 3006184 -> 3002173 Hemoglobin [Mass/volume] in Arterial blood (Remap) | Recommended · high | yes (APPROVED / AGREE) | none | 1 |

### Evidence
**Case A: neutrophils (LOINC Group 40654088, 10*9/L)**

| pair | n | concept | CONVERSION | raw deciles (median) | KS | log10_D5 |
|---|---|---|---|---|---|---|
| b-neut[e9/l] | 2,638,717 | 3013650 | **1000** | 3.67 | 0.9 | **2.989** |
| b-neu[e9/l] (not in input) | 3,653 | 3013650 | **1000** | 3.58 | 0.1 | -0.011 (AGREE only because b-neut dominates the reference) |
| b-neutrofiilit[e9/l] | 112,867 | 3017732 | 1 | 3.74 | 0.9 | **-2.992** |
| 14 other pairs on 3017732 | 1,017–41,605 each | 3017732 | 1 | 3.26–3.9 | 0.9 | **-2.96 to -3.05** |

- `showUnitRules.py` flags a CONFLICT: the concept rule `3013650 e9/l -> 10*9/L x1000` overrides the property rule `Number Concentration e9/l -> 10*9/L x1` (ratio 10^3). For a count in `e9/l`, 10*9/L is the same unit, so the factor is 1.
- The raw deciles of `b-neut[e9/l]` (1.69–7.57) are the same as those of every pair on 3017732 (about 1.5–9), and its harmonised reference range comes out as AF[1540,6670], against [1.6,6.62] for the Group. Only the conversion of 3013650 is wrong.
- `b-neut[e9/l]` has 2.6 M records and dominates the Group reference, so every correct pair on 3017732 shows log10_D5 ≈ -3. That one rule causes all 16 DISAGREE flags. The mappings themselves are right: count, Blood, `e9/l`, and 3013650 ("by Automated count") is in the same Group as 3017732.
- The rule has no history beyond the base commit.
- **Decided by:** the CONFLICT of the concept rule (a 10^3 factor), the raw deciles matching the siblings', and the test (the 16 case pairs and b-neu[e9/l] all AGREE with log10_D5 near 0).
- Sources: not needed: this is a pure 10^3 conversion factor, settled by the unit (`e9/l` = 10*9/L) and the repo data.

**Case B: ab-hemoglobiini[g/l]**

| pair | n | concept | system | raw deciles |
|---|---|---|---|---|
| ab-hemoglobiini[g/l] | 13,076 | 3006184 | **Blood capillary** (prefix `ab-` = arterial blood) | 88, 95, 102, 108, **114**, 121, 127, 134, 144 |
| ab-hb[g/l] | 329,964 | 3002173 | Blood arterial | 87, 94, 99, 104, **109**, 116, 122, 130, 140 |
| ab-thb[g/l] | 48,639 | 3002173 | Blood arterial | 87, 95, 101, 108, **114**, 121, 127, 136, 147 |
| cb-hb[g/l] | 16,463 | 3006184 | Blood capillary | 97, 107, 115, 121, **128**, 134, 140, 147, 157 |

- `specimenSystems.tsv` allows `ab` to map only to Blood, Blood arterial or Blood cord arterial. Capillary blood is the wrong pick among concepts with almost the same name.
- Every other approved `ab-` hemoglobin pair (`ab-hb`, `ab-thb`) is on 3002173 Hemoglobin [Mass/volume] in Arterial blood (30313-1). The deciles of `ab-hemoglobiini` match theirs (a lower, blood-gas population) better than the capillary pairs'.
- `findConcepts.py --system "Blood arterial"` finds 3002173 (8 approved pairs) and 3006239 "by Oximetry" (0 pairs). The plain concept is the one the siblings use.
- **Decided by:** sibling consensus of the `ab-` stem and the `specimenSystems.tsv` row for `ab`; confirmed by the test (AGREE, KS 0.1, log10_D5 0.019, range_match 1).
- Sources: not needed: the specimen of the prefix `ab-` (arterial blood) comes from the national naming convention, already encoded in `specimenSystems.tsv`; the repo evidence is strong.

### S1 — Delete the wrong concept conversion rule of 3013650 (recommended, Case A) — .worktrees/S1
**Changes:**
- unitHarmonisation: delete `3013650	e9/l	10*9/L	1000`. The property rule `Number Concentration	e9/l	10*9/L	1` then applies.

**Why:** the concept rule only repeats the property rule with a 10^3 error (CONFLICT). With the error, the 2.6 M records of `b-neut[e9/l]` come out 1000 times too high and push every pair of the Group to DISAGREE.
**Expected -> Result:** all 16 case pairs plus `b-neu[e9/l]`, APPROVED / AGREE -> APPROVED / AGREE: all match. `b-neut[e9/l]`: conversion 1000 -> 1, KS 0.9 -> 0.1, log10_D5 2.989 -> -0.011, range_match 0 -> 1. The 15 pairs on 3017732: KS 0.9 -> 0.1 (0.2 for `b-konedif,neuttot`), log10_D5 ≈ -3 -> within ±0.05, range_match 0 -> 1 where ranges exist.
**Side effects:** `b-neu[e9/l]` (3013650, 3,653 records): conversion 1000 -> 1, stays AGREE (KS 0.1, log10_D5 -0.011). This is wanted: the same wrong rule fixed for the other pair of the concept. (Reference changes only: none.)
**Warning rows:** 16 ValuesMismatch rows and 13 RangesMismatch rows removed. Validation: no new ERROR or WARNING.
**Dashboard counts:** AGREE 790 -> 806; DISAGREE 24 -> 8; mapping_status unchanged.
**Decisions for you:** none (no APPROVED, Ignore warning or Ignore mapping is set; all the pairs were already APPROVED).

### S2 — Remap ab-hemoglobiini[g/l] to Hemoglobin in Arterial blood (recommended, Case B) — .worktrees/S2
**Changes:**
- mapping: `ab-hemoglobiini	g/l`: concept_id 3006184 -> **3002173**, APPROVED = TRUE.

**Why:** the prefix `ab-` is arterial blood. Its `ab-` siblings `ab-hb[g/l]` and `ab-thb[g/l]` are approved on 3002173, and the deciles match.
**Expected -> Result:** `ab-hemoglobiini[g/l]`: ERROR:SpecimenMismatch / Not mapped -> APPROVED / AGREE (KS 0.1, log10_D5 0.019, range_match 1): matches.
**Side effects:** none. The pair joins the concept_id reference of 3002173 (now 4 pairs), and no other pair moved. (Reference changes only: none.)
**Warning rows:** SpecimenMismatch removed (1). Validation: no new ERROR or WARNING.
**Dashboard counts:** APPROVED 5,646 -> 5,647; ERROR 236 -> 235; AGREE 790 -> 791; Not mapped 596 -> 595; 13,076 records newly approved.
**Decisions for you:** APPROVED = TRUE on `ab-hemoglobiini[g/l]` -> 3002173. The row was already TRUE on the wrong concept; it is now approved on the new concept. Between the two arterial concepts I chose 3002173 (plain, used by the siblings) over 3006239 (by Oximetry, no pairs).

### Ruled out
- Case A, set the 3013650 rule to x1 instead of deleting it: equivalent by construction to S1. A concept rule that repeats the property rule is deleted (references/errors.md). Not tested.
- Case A, Remap `b-neut[e9/l]` / `b-neu[e9/l]` from 3013650 to 3017732: the mapping is not wrong (same Group, same count; "by Automated count" fits). The fault is the conversion, and the remap would leave a wrong rule for any pair on 3013650.
- Case A, Fix unit, or Ignore warning ValuesMismatch / RangesMismatch on the 16 pairs: the units are right and the difference is not real, because it is a 10^3 conversion error.
- Case A, Overwrite target unit: the Group already shares 10*9/L.
- Case B, Remap to 3000963 Hemoglobin in Blood: allowed by `specimenSystems.tsv` for `ab`, but less specific than the arterial concept all `ab-` siblings use.
- Case B, Remap to 3006239 (Arterial blood by Oximetry): no approved pairs, and the method is not known from the lab code.
- Case B, Ignore warning SpecimenMismatch: a concept of the right system exists.
- Case B, Ignore mapping: a high-confidence mapping exists.

### Left out / reported
- `vb-hemoglobiini[g/l]` (2,782 records) is MISSING. Its `vb-` siblings `vb-hb[g/l]` and `vb-thb[g/l]` are on 3004119 Hemoglobin [Mass/volume] in Venous blood, and its deciles match theirs. This is a likely Map, left for its own case (next-errors).
- 8 DISAGREE pairs remain in the whole table after S1. They are outside this case and not reviewed.
- No code or input problem was found.

**Dashboard (HEAD):** not built (step 7 skipped: output instructions)
**Side by side:** not built (step 7 skipped: output instructions)
**Next:** accept-fix S1 (Case A) and accept-fix S2 (Case B), as two separate commits | reject either
