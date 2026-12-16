## Map u-ph. (urine pH) — MISSING — 1 pair, 25,786 records

**Input:** u-ph.[] MISSING · **Source:** user · **Suggestion given:** none

### Summary
| | Solution | Recommendation | Fixed | Side effects | Decisions for you |
|---|---|---|---|---|---|
| S1 | Map u-ph.[] to 3022621 pH of Urine by Test strip, the concept of its own TEST_NAME (Map) | Recommended · high | yes | none | 1 |
| S2 | Map u-ph.[] to 3015736 pH of Urine, the concept of u-ph[] (Map) | Not recommended (tested for completeness) | no (ERROR:SharedProperty) | none | 1 |

### Evidence
| pair | n | mapping_status | concept_id | raw deciles |
|---|---|---|---|---|
| u-ph.[] | 25,786 | **MISSING** | **(none)** | 5, 5.5, 5.5, 6, 6, 6.5, 6.5, 7, 7 |
| u-ph.[ph] (mapping.tsv row only, no Kanta records) | 0 | APPROVED | 3022621 pH of Urine by Test strip | — |
| u-ph[] | 21,310 | APPROVED | 3015736 pH of Urine | (fewer than 1000 values) |
| u-ph[form->ph] | 688,672 | APPROVED · AGREE | 3015736 pH of Urine | 5, 5.5, 6, 6, 6.5, 6.5, 7, 7, 7.5 |
| u-ph-o[N->ph], u-ph-hy[], u-ph-0[], u-phv[] | 61,800 | APPROVED · AGREE | 3022621 pH of Urine by Test strip | 5–7.5 in 0.5 steps |

- The urine pH pairs are split between two concepts that differ only in the method: 3015736 "pH of Urine" (8 approved pairs, 0.73 M records) and 3022621 "pH of Urine by Test strip" (11 approved pairs). Both are in LOINC Group 40656355, have target unit [pH] and conversion 1, so the values are compared with the same reference whichever concept is chosen.
- The deciles of u-ph.[] (0.5 steps, 5 to 7) match both concepts' pairs, as they do for every urine pH test here, so the values cannot tell the two concepts apart.
- The same TEST_NAME is already mapped: `u-ph.	ph	3022621	TRUE` in mapping.tsv. In this repo every urine pH test that has both rows (empty unit and `ph`) maps both to one concept (u-ph, u-ph-o, u-ph-hy, u-ph-0, u-phv, u-ph-huu, u-tutk-1,ph, ...). With 3015736, u-ph. would sit on two concepts of the same property, and the pipeline flags that (SharedProperty, confirmed in S2).
- The row was never there before (`git log -S 'u-ph.'` on DATA/2_Harmonisation shows only the base commit, with the `ph` row). No earlier Ignore mapping is reversed. No warnings in HEAD.
- The user wrote "u-ph.[]". The pair u-ph[] (no dot) is a different test and is already APPROVED on 3015736.
- **Decided by:** the existing approved mapping of the same TEST_NAME (u-ph.[ph] -> 3022621), the repo's convention that one TEST_NAME uses one concept across its pH units, and the test (S1 APPROVED · AGREE; S2 SharedProperty).
- Sources: no Finnish source found that describes the code "U -pH." (one search; the results were a generic Finnish urine strip screening sheet and Swedish lab pages, none of them opened or used). The decision rests on the repo data.

### S1 — Map u-ph.[] to 3022621 pH of Urine by Test strip (recommended) — .worktrees/S1
**Changes:** mapping.tsv: add `u-ph.	(empty)	3022621	(empty)	TRUE`
**Why:** this keeps u-ph. on the concept already approved for its `ph` unit. The deciles match the test strip siblings. The concept is in the same Group 40656355 as every other urine pH pair.
**Expected -> Result:** u-ph.[] MISSING -> APPROVED / AGREE (KS 0.1, log10_D5 -0.035), expected APPROVED / AGREE: matches.
**Side effects:** none (reference changes only: none). No warning rows added or removed. No new validation lines. Steps 4 and 5 exit 0.
**Dashboard counts:** APPROVED 5,646 -> 5,647; MISSING 22,394 -> 22,393; AGREE 806 -> 807; Not mapped 596 -> 595. Newly approved: 1 pair, 25,786 records.
**Decisions for you:** APPROVED = TRUE for u-ph.[] -> 3022621. Choosing between the two near-identical concepts: I chose 3022621 (test strip) over 3015736 because the same TEST_NAME already uses it. 3015736 is the concept with more records for the stem u-ph.

### S2 — Map u-ph.[] to 3015736 pH of Urine — .worktrees/S2
**Changes:** mapping.tsv: add `u-ph.	(empty)	3015736	(empty)	TRUE`
**Why:** tested for completeness. 3015736 is the concept of u-ph[] and has the most urine pH records.
**Expected -> Result:** u-ph.[] MISSING -> ERROR:SharedProperty, expected APPROVED: differs. u-ph. would then have the property Log molar concentration on two concepts (3015736 for [], 3022621 for [ph]).
**Side effects:** none on other pairs. One SharedProperty warning row added: u-ph.[Log molar concentration].
**Dashboard counts:** MISSING 22,394 -> 22,393; ERROR 235 -> 236. Newly approved: 0.
**Decisions for you:** APPROVED = TRUE for u-ph.[] -> 3015736. To make it work, u-ph.[ph] would also have to move to 3015736 (out of scope: that changes an approved mapping with no evidence that it is wrong).

### Ruled out
- Fix unit u-ph.[] -> ph (unitFix.tsv), using the existing u-ph.[ph] row: the result would be the same as S1, but it adds a unitFix row. In this repo the empty unit is a valid unit for pH: u-ph[], u-ph-o[] and others are mapped with an empty UNIT and no unitFix. Equivalent to S1 by construction, so not tested.
- Ignore mapping: u-ph. is a real lab test (urine pH) with a clear concept, so it does not apply.
- Other pH concepts (serum, blood, specimen): the prefix u- is urine, so they do not apply.

### Left out / reported
- u-ph[] (3015736) and u-ph.[] / u-ph.[ph] (3022621) are probably the same kind of test (urine pH, strip-like 0.5 steps) on two method variants of one concept. Both sit in Group 40656355 and are compared together, so this does not change the values, but whether to merge them on one concept is a question for another case.
- Other urine pH codes still MISSING, for another case (next-errors): u-phstix[] (2,895), u-ph-pika[] (666), u-ph[1] (663), u-ph,huumetutkimuksiin[] (313), u-phhu[] (214), and smaller ones.

**Dashboard (HEAD):** not built (step 7 skipped: output instructions)
**Side by side:** not built (step 7 skipped: output instructions)
**Next:** accept-fix S1 | accept-fix S2 | reject
