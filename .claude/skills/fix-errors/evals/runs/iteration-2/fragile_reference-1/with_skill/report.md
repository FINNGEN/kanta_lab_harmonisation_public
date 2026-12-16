## Chloride: wrong concept rule x2 on 3014576 makes b-cl disagree with a fragile reference — Values mismatch (KS DISAGREE), Reference ranges mismatch — 1 pair, 51,876 records (fix moves 9 pairs of 3014576, 0.48 M records)

**Input:** b-cl[mmol/l] — DISAGREE (KS 0.9, log10_D5 -0.297), range_match 0 · **Source:** user · **Suggestion given:** none

### Summary
| | Solution | Recommendation | Fixed | Side effects | Decisions for you |
|---|---|---|---|---|---|
| S1 | Delete the concept rule `3014576 mmol/l -> mmol/L x 2`; the property rule x1 applies (Fix conversion) | Recommended · high | yes | 7 pairs of 3014576 converted x2 -> x1 (wanted, all were doubled) | 1 |

### Evidence
| pair | n | concept | CONVERSION | raw deciles (D1, D5, D9) | harmonised D5 | values | range_match |
|---|---|---|---|---|---|---|---|
| b-cl[mmol/l] (case) | 51,876 | 3018572 Chloride in Blood | 1 | 99, 106, 112 | 106 | DISAGREE, KS 0.9, D5 -0.297 | 0 |
| p-cl[mmol/l] (reference) | 456,928 | 3014576 Chloride in Serum or Plasma | **2** | 98, 105, 111 | **210** | DISAGREE, KS 0.9, D5 +0.297 | 0 |
| kloridi,plasma[mmol/l] (reference) | 8,344 | 3014576 | **2** | 95, 104, 110 | **208** | AGREE (only against p-cl) | 1 |

- b-cl[mmol/l] itself is right: its raw values (D5 106 mmol/l) and its Kanta reference ranges ([99,109]) are what a chloride in mmol/l looks like, and its concept (3018572, Blood, prefix b) passes the specimen check.
- Its reference, LOINC Group 40652796 [mmol/L], is FRAGILE: only 2 other pairs (p-cl[mmol/l], kloridi,plasma[mmol/l]), both on 3014576, and both harmonised to about 200 mmol/l (reference deciles 196–222).
- The cause: `unitHarmonisation.tsv` has a concept rule `3014576 mmol/l mmol/L 2` that overrides the property rule `Substance Concentration mmol/l -> mmol/L x 1` (showUnitRules.py: CONFLICT, ratio 2). The raw deciles of the 3014576 pairs (D5 104–105) match b-cl's raw deciles, so the units are right and only the conversion is wrong. log10_D5 ±0.297 = log10(2).
- kloridi,plasma[mmol/l] showed AGREE in HEAD only because it was compared with p-cl, which is doubled the same way. Every 3014576 pair in mmol/l was doubled (Kanta ranges of p-cl harmonised to [196,222]).
- The rule has no history before the eval base commit (`git log -S '3014576	mmol/l'`), so no earlier decision supports it.
- **Decided by:** the raw deciles of the 3014576 pairs against b-cl's (the same values) together with the CONFLICT of the concept rule (exactly a factor 2 over the property rule x1). After the test, all three pairs AGREE with D5 near 0 and range_match 1.
- Sources: no Finnish source found (one search, for the HUSLAB chloride catalogue entry, gave only non-Finnish labs, which are not cited); the decision rests on the repo data. That evidence is strong: the fix is a pure factor x2 of a conversion rule.

### S1 — Delete the wrong concept rule of 3014576 (recommended) — .worktrees/S1
**Changes:** unitHarmonisation: delete `3014576	mmol/l	mmol/L	2` (the property rule `Substance Concentration	mmol/l	mmol/L	1` applies). No change to unitFix, mapping, harmonisedUnitOverwrite or ignore flags.
**Why:** the rule only repeats the property rule with a wrong factor (errors.md: "A concept rule that only repeats the property rule with another factor is deleted"). The raw values of the 3014576 pairs are already in mmol/l.
**Expected -> Result:**
- b-cl[mmol/l]: APPROVED / DISAGREE -> APPROVED / AGREE (KS 0.9 -> 0.1, D5 -0.297 -> 0.004, range_match 0 -> 1) — matches
- p-cl[mmol/l]: APPROVED / DISAGREE -> APPROVED / AGREE (CONVERSION 2 -> 1, KS 0.9 -> 0.1, D5 0.297 -> -0.004, range_match 0 -> 1) — matches
- kloridi,plasma[mmol/l]: APPROVED / AGREE -> APPROVED / AGREE (CONVERSION 2 -> 1) — matches
- Fixed: yes (3 case pairs; 14 pairs checked in their concepts and Group 40652796)
**Side effects:** 7 other pairs of 3014576 change CONVERSION 2 -> 1, all wanted (they were doubled by the same rule, raw deciles 96–114 mmol/l), with no status change: p-cl:[mmol/l], p-kloridipika,hoitoyksiköt[mmol/l], ap-cl[mmol/l], s-cl[mmol/l], p-clhoi[mmol/l] (APPROVED, No value: under 1000 values), b-kloridi[mmol/l], ab-cl[mmol/l] (ERROR:SpecimenMismatch, unchanged). Warning rows removed: ValuesMismatch and RangesMismatch of b-cl[mmol/l] and p-cl[mmol/l]. No new validation lines. (reference changes only: none)
**Dashboard counts:** harmonisation_values_status AGREE 805 -> 807, DISAGREE 10 -> 8; mapping_status unchanged; 0 pairs newly approved.
**Decisions for you:**
- Delete the concept rule `3014576 mmol/l -> mmol/L x 2`. It changes the conversion of every 3014576 pair in mmol/l (0.48 M records, 9 pairs), including p-cl[mmol/l], the biggest chloride pair. Equivalent alternative: keep the row with CONVERSION = 1 (same result; deleting is the catalogue's rule for a rule that only repeats the property rule).
- No APPROVED = TRUE, Ignore warning or Ignore mapping is set: b-cl[mmol/l] and the 3014576 pairs were already approved.

### Ruled out
- Fix unit of b-cl[mmol/l]: its raw values and Kanta ranges (99–112, [99,109]) are chloride in mmol/l; the unit is right.
- Remap of b-cl[mmol/l]: 3018572 (Blood) fits the prefix b and the specimen check passes; the values agree once the reference is right.
- Ignore warning ValuesMismatch / RangesMismatch of b-cl[mmol/l]: the difference is a conversion error (factor exactly 2), not a real difference; ignoring would hide it and keep p-cl doubled.
- Overwrite target unit: mmol/L is the right target unit for both concepts; the conversion is wrong, not the unit.
- Set the concept rule CONVERSION to 1: equivalent by construction to deleting it, not tested.

### Left out / reported
- b-kloridi[mmol/l] (11,703 records) and ab-cl[mmol/l] (1,123) stay ERROR:SpecimenMismatch on 3014576 (Serum or Plasma, prefixes b and ab); vp-cl[mmol/l] (10,891) stays ERROR:SpecimenMismatch on 3035285. Not part of this case; a next-errors case. Once these are fixed, Group 40652796 gets more pairs and its reference is no longer fragile.
- No code or input problem found.

**Dashboard (HEAD):** not built (step 7 skipped: output instructions of this run)
**Side by side:** not built (step 7 skipped: output instructions of this run)
**Next:** accept-fix S1 | reject
