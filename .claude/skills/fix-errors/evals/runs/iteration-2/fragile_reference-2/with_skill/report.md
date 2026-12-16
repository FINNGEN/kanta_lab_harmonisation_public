## TPO antibodies: a wrong conversion in the reference — Values mismatch (KS WARNING, median shift), Reference ranges mismatch — 2 pairs, 8,516 records

**Input:** `p-tpoab[u/ml]` (WARNING, RangesMismatch), `s-tpoab[u/ml]` (WARNING, ValuesMismatch) · **Source:** user · **Suggestion given:** none

### Summary
| | Solution | Recommendation | Fixed | Side effects | Decisions for you |
|---|---|---|---|---|---|
| S1 | Delete the concept rule `3027238 iu/ml -> 10*3.[iU]/L x 2`, so the property rule x 1 applies (Fix conversion) | Recommended · high | yes | 2 small pairs `[iu/ml]` take x 1 too (wanted) | 1 |

### Evidence
The reference of both pairs is LOINC Group 40653832 [10*3.[iU]/L]: only 3 pairs with values (FRAGILE).

| pair | n | CONVERSION | raw deciles (D2–D6) | harmonised D5 | KS | log10_D5 | range_match | status |
|---|---|---|---|---|---|---|---|---|
| s-tpoab[iu/ml] | 10905 | **2** | 8.7, 17.6, 35, 52, 100 | **104** | 0.3 | **0.449** | 1 | WARNING |
| s-tpoab[u/ml] | 5290 | 1 | 7.6, 20.4, 32, 37, 47 | 37 | 0.3 | -0.449 | 1 | WARNING |
| p-tpoab[u/ml] | 3226 | 1 | 16, 20, 31, 57, 98 | 57 | 0.3 | -0.261 | **0** | WARNING |

- The two case pairs are correct; their reference is not. In a 3-pair reference each pair is compared with the other two, and `s-tpoab[iu/ml]` (the largest, 10,905 records) is doubled by a concept rule `3027238 iu/ml -> 10*3.[iU]/L x 2`, which overrides the property rule `Arbitrary Concentration iu/ml -> 10*3.[iU]/L x 1` (`showUnitRules.py`: CONFLICT, ratio 2).
- `log10_D5` of 0.449 / -0.449 includes log10(2) = 0.30: a factor 2, the conversion, not a different test. The raw deciles of `s-tpoab[iu/ml]` (median 52) sit between those of `s-tpoab[u/ml]` (37) and `p-tpoab[u/ml]` (57).
- The range warning of `p-tpoab[u/ml]` (its upper limit about 34 against a reference about 66) is the same factor 2: the doubled upper limit of `s-tpoab[iu/ml]` (raw about 33).
- IU/mL = kIU/L = 10*3.[iU]/L by definition, so the factor is 1, as for `u/ml` and `ku/l` in the same property. The concept rule has no note and no history other than the base commit.
- No earlier decision on these pairs (`showHistory.py`: no commits).
- **Decided by:** the CONFLICT between the concept rule and the property rule, together with the raw deciles of the three pairs, which agree without the factor 2. Confirmed by the test: all three pairs AGREE.
- Sources: not needed: the cause is a factor 2 in a conversion rule between units that are the same by definition (IU/mL = kIU/L).

### S1 — Delete the wrong TPO Ab concept rule (recommended) — .worktrees/S1
**Changes:** unitHarmonisation: delete `3027238	iu/ml	10*3.[iU]/L	2` (the property rule `Arbitrary Concentration	iu/ml	10*3.[iU]/L	1` applies).
**Why:** the concept rule doubles every `iu/ml` value of Thyroperoxidase Ab. The case pairs only disagree because the largest pair of their 3-pair reference is doubled.
**Expected -> Result:**
- p-tpoab[u/ml]: WARNING -> APPROVED / AGREE (log10_D5 -0.261 -> 0.04, range_match 0 -> 1) — matches
- s-tpoab[u/ml]: WARNING -> APPROVED / AGREE (log10_D5 -0.449 -> -0.148, KS 0.3 -> 0.2) — matches
- s-tpoab[iu/ml]: WARNING -> APPROVED / AGREE (CONVERSION 2 -> 1, log10_D5 0.449 -> 0.148, range_match 1 -> 0.98) — matches
- Fixed: yes (16 pairs of the concept and Group checked, none with a new problem).
**Side effects:** `s-tpo-ab[iu/ml]` (76) and `p-tpoab[iu/ml]` (66): CONVERSION 2 -> 1. This is wanted: it is the same wrong rule, and their raw medians (96, 49) fit x 1. Both are "No value" (too few records), so no status changes. (reference changes only: none apart from the case pairs.) Warning rows removed: ValuesMismatch `s-tpoab[iu/ml]`, `s-tpoab[u/ml]`; RangesMismatch `p-tpoab[u/ml]`. Validation: no new ERROR or WARNING.
**Dashboard counts:** values AGREE 804 -> 807, WARNING 138 -> 135; mapping statuses unchanged; newly APPROVED: 0 pairs.
**Decisions for you:** deleting the concept rule `3027238 iu/ml x 2`. This changes the conversion of four approved `[iu/ml]` pairs of TPO Ab, about 11,000 records, from x 2 to x 1. No `APPROVED`, Ignore warning or Ignore mapping is set.

### Ruled out
- Ignore warning ValuesMismatch / RangesMismatch on the case pairs: the difference is not real. It is a factor 2 from a conversion, and it disappears once that is fixed.
- Fix unit on `s-tpoab[u/ml]` / `p-tpoab[u/ml]`: their raw values are right (U/mL = kIU/L, x 1, median 37–57, upper limit about 34–45).
- Remap: every TPO Ab pair is on 3027238, Serum or Plasma, and the specimen check is OK. There is no other test.
- Fix conversion by setting the concept rule to x 1 (equivalent): it gives the same result by construction, and a concept rule that only repeats the property rule is deleted (`references/errors.md`). Not tested.
- Overwrite target unit: the target unit 10*3.[iU]/L is right. All pairs agree once converted x 1.

### Left out / reported
- `-tpoab[%]` (not approved): ERROR PropertyUnitMismatch / MissingConversion. `%` is not an Arbitrary Concentration unit (probably not a TPO Ab level). Another case.
- `s-tpoab[ku/l]`: NOT-APPROVED, untested candidate on 3027238 (ku/l -> x 1 exists). Another case (Approve).
- The reference of Group 40653832 stays fragile (3 pairs with enough values). Most TPO Ab records have no unit (`s-tpoab[]` 19,569, `p-tpoab[]` 4,413) and are not compared.
- Decisions made without the user (no questions possible in this run): only one scenario tested, because the evidence (CONFLICT ratio exactly 2, raw deciles) gives high confidence. No Finnish catalogue searched, because the cause is a unit identity, not a property of the lab code.

**Dashboard (HEAD):** not built (step 7 skipped: output instructions)
**Side by side:** not built (step 7 skipped: output instructions)
**Next:** accept-fix S1 | reject
