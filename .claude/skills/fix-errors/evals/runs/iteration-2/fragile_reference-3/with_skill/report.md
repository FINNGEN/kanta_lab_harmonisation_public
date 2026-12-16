## LH: a wrong concept rule doubles s-lh[iu/l] and breaks a 3-pair reference — Values / Reference ranges mismatch (WARNING) — 3 pairs, 21,880 records

**Input:** p-lh[u/l] (WARNING), s-lh[u/l] (WARNING); s-lh[iu/l] (WARNING) added to the case because it causes both · **Source:** user · **Suggestion given:** none

### Summary
| | Solution | Recommendation | Fixed | Side effects | Decisions for you |
|---|---|---|---|---|---|
| S1 | Delete the concept rule `3009214 iu/l -> [iU]/L x 2`, so the property rule `Arbitrary Concentration iu/l -> [iU]/L x 1` applies (Fix conversion) | Recommended · high | yes | none | 1 |

### Evidence
Pairs in HEAD (LOINC Group 40653282, concept 3009214 Lutropin [Units/volume] in Serum or Plasma, target `[iU]/L`):

| pair | n | CONVERSION | raw deciles (D5) | harmonised D5 | reference range (harmonised) | KS | log10_D5 | range_match | values_status |
|---|---|---|---|---|---|---|---|---|---|
| s-lh[iu/l] | 9111 | **2** | 4.4 | **8.8** | **AF[1,18];AM[1.24,24]** | 0.3 | 0.189 | **0** | WARNING |
| s-lh[u/l] | 7843 | 1 | 5.7 | 5.7 | AM[1.34,9.4] | 0.3 | -0.189 | **0** | WARNING |
| p-lh[u/l] | 4926 | 1 | 7.2 | 7.2 | AF[7.3,55.5];AM[1.7,8.6] | 0.2 | -0.087 | **0** | WARNING |

- None of the three fails the KS test (all KS ≤ 0.3, |log10_D5| < 0.3). They are WARNING because of **RangesMismatch** (`range_test_warning.tsv`, range_match 0 for all three, `ignore` = FALSE).
- The reference is **FRAGILE** (`showReference.py`): the Group has only 3 compared pairs, so each pair is compared with the other 2. One wrong pair is half the reference of each of the others.
- That wrong pair is s-lh[iu/l]. A concept rule `3009214 iu/l -> [iU]/L x 2` overrides the property rule `Arbitrary Concentration iu/l -> [iU]/L x 1` (`showUnitRules.py`: CONFLICT, ratio 2). IU/l and U/l are the same unit for LH (WHO-calibrated). A factor 2 has no basis.
- The raw values of s-lh[iu/l] already sit with their siblings: raw D5 4.4 against 5.7 and 7.2, raw male upper limit 12.0 against 9.4 and 8.6. Doubling them gives a male upper limit of 24 IU/l, which no lab uses for LH. The male ranges of p-lh[u/l] and s-lh[u/l] then miss the reference by more than the factor of 1.5, and the shifted D5 drags the other two pairs' log10_D5.
- The rule has no history beyond the base commit (`git log -S`), so it was never a reviewed decision.
- **Decided by:** the CONFLICT of the concept rule against the property rule, and the raw deciles and ranges of s-lh[iu/l] matching the siblings with no factor. The test confirmed it: with the rule deleted, all three pairs AGREE.
- Sources: no Finnish source found (one search for an S-LH catalogue page returned only non-Finnish pages, which are not used). The decision rests on the repo data. That does not lower the confidence: the repo evidence is strong, and the error is a conversion factor, not what the test is.

### S1 — Delete the wrong LH concept rule (recommended) — .worktrees/S1
**Changes:** `unitHarmonisation.tsv`: delete the row `3009214	iu/l	[iU]/L	2`. The property rule `Arbitrary Concentration	iu/l	[iU]/L	1` then applies.
**Why:** the concept rule only repeats the property rule with a different factor. The `references/errors.md` rule for that case is to delete it. The raw data of s-lh[iu/l] show the factor is 1.
**Expected -> Result:**
- s-lh[iu/l]: WARNING -> AGREE (conversion 2 -> 1, KS 0.3 -> 0.2, log10_D5 0.189 -> -0.112, range_match 0 -> 1). Matches.
- s-lh[u/l]: WARNING -> AGREE (KS 0.3 -> 0.2, log10_D5 -0.189 -> 0.112, range_match 0 -> 1). Matches.
- p-lh[u/l]: WARNING -> AGREE (KS 0.2 -> 0.3, log10_D5 -0.087 -> 0.214, range_match 0 -> 0.87). Matches. Its female range AF[7.3,55.5] (a postmenopausal-type range) still differs from the reference's AF[0.5,9], but 87% of its records with a range match, which is above the 0.8 pass.
- Fixed: yes (3 case pairs; 5 pairs checked in the concept and Group). Steps 4 and 5 exited 0, with no new validation ERROR or WARNING.

**Side effects:** none. No other pair uses the concept rule. s-lh[] and p-lh[] have no values ("No value") and are unchanged. Reference changes only: none outside the case.
**Warning rows:** RangesMismatch removed (3): p-lh[u/l], s-lh[iu/l], s-lh[u/l].
**Dashboard counts:** harmonisation_values_status AGREE 804 -> 807, WARNING 138 -> 135. mapping_status unchanged. Newly APPROVED: 0 pairs.
**Decisions for you:**
- Delete the concept rule `3009214 iu/l x 2`, so s-lh[iu/l] (9,111 records) is converted ×1 instead of ×2. No APPROVED, Ignore warning or Ignore mapping is set; all three pairs were already APPROVED = TRUE.

### Ruled out
- Correcting the concept rule to `x 1` instead of deleting it: equivalent by construction to S1 (the property rule already gives ×1). Not tested. Deleting it is preferred because it leaves no redundant rule.
- Ignore warning RangesMismatch on p-lh[u/l] / s-lh[u/l]: these pairs are right. Their range warnings come from a reference distorted by a wrong conversion, and a range warning is never ignored when a conversion is wrong.
- Fix unit for s-lh[iu/l]: the unit iu/l is right. The error is in the conversion rule, not in the reported unit.
- Remap any of the pairs: all three are serum/plasma LH in IU/l, the concept and specimen checks are OK, and the values agree once the conversion is right.
- Overwrite target unit: `[iU]/L` is right for LH, and all pairs agree on it.

### Left out / reported
- The Group stays a small reference (3 compared pairs). It is no longer broken, but any new error in one of the three LH pairs will again show on the other two.
- The female ranges in Kanta differ by cycle phase or menopause (p-lh[u/l] AF[7.3,55.5] against s-lh[iu/l] AF[0.5,9]). Here p-lh[u/l] still passes (0.87). If it falls under 0.8 later, that is a real difference in the labs' range choices, not a unit problem.
- Decisions made without the user (no questions possible during the run): s-lh[iu/l] was added to the case, because it is the cause of the two disagreements. Only one scenario was tested, given the high confidence.

**Dashboard (HEAD):** not built (step 7 skipped: output instructions)
**Side by side:** not built (step 7 skipped: output instructions)
**Next:** accept-fix S1 | reject
