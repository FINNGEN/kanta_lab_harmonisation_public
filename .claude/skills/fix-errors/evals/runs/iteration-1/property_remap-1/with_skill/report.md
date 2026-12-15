## HbA1c IFCC pair on the Substance Fraction concept — ERROR:PropertyUnitMismatch — 1 pair, 112,723 records

**Input:** b-hemoglobiini-a1c[mmol/mol], ERROR:PropertyUnitMismatch (it also has an open MissingConversion warning) · **Source:** user · **Suggestion given:** none

### Summary
| | Solution | Recommendation | Fixed | Side effects | Decisions for you |
|---|---|---|---|---|---|
| S1 | Remap to 3004410 (4548-4, HbA1c in Blood), the concept of all 70 other HbA1c pairs (Remap) | Recommended · high | yes | 1 pair's reference changed (b-hba1c[mmol/mol], still AGREE, KS 0.3 -> 0.1) | 1 |
| S2 | Keep 40762352 (59261-8, IFCC); set its target unit to mmol/mol with a 1:1 rule (Overwrite target unit + Add conversion) | Not recommended (tested for completeness) · low | yes (but "Not compared") | none | 1 |

### Evidence
| pair | n | mapping_status | concept_id | property | target unit | rule for UNIT | deciles (mmol/mol) | reference range |
|---|---|---|---|---|---|---|---|---|
| b-hemoglobiini-a1c[mmol/mol] | 112,723 | **ERROR:PropertyUnitMismatch** | **40762352** (59261-8, HbA1c by IFCC protocol) | **Substance Fraction** | **%** | **none** for Substance Fraction + mmol/mol | 33, 35, 37, 38, 39, 41, 44, 48, 57 | 20–42 |
| b-hemoglobiini-a1c[] | 473 | APPROVED | 3004410 (4548-4) | Mass fraction | % | — | — | 20–42 |
| b-hba1c[mmol/mol] | 2,160,569 | APPROVED · AGREE | 3004410 | Mass fraction | % | 3004410 mmol/mol -> % `(X+23.50)/10.93` | — | — |

- The same test, with the same unit, is mapped to 3004410 for every other HbA1c code: `b-hba1c`, `b-hb-a1c`, `b-ghb-a1c`, `cb-hba1c`, `pika-hba1c`, … (70 approved pairs, 2.56 M records, in both `%` and `mmol/mol`). The no-unit sibling `b-hemoglobiini-a1c[]` is already on 3004410. Only this pair sits on 40762352.
- 40762352 (Substance Fraction) has no rule in `unitHarmonisation.tsv`, its target unit from lab2clean is `%`, and it is in no LOINC Group. That is why the pair gets PropertyUnitMismatch and MissingConversion. 3004410 already has a concept rule that converts IFCC mmol/mol to NGSP `%` (`(X+23.50)/10.93`), and it is used by 25+ approved mmol/mol pairs.
- The deciles (median 39 mmol/mol, 90th percentile 57) and the reference range of 20–42 mmol/mol are the Finnish adult IFCC HbA1c range, so this is ordinary blood HbA1c. No unit or factor problem.
- In S1 the converted pair agrees with Group 1621295: KS 0.1, log10_D5 -0.007, range_match 1.
- Finnish sources: Fimlab lists HAEMOGLOBIN-A1c, B-HbA1c, with the reference range "20–42 mmol/mol (4.0–6.0 %)". The Hyvinvointialue Etelä-Pohjanmaa point-of-care instruction ("HbA1c, laskimo- tai ihopistosnäyte, vieritesti") reports in mmol/mol (mmol HbA1c / mol HbA), range 20–42 mmol/mol. The PDF body could not be read as text, so only its metadata and the search summary were used. Finnish labs report HbA1c in IFCC mmol/mol as a matter of course, and the repo maps all of these to 4548-4. I found no Finnish catalogue page for the exact name "B -Hemoglobiini-A1c".
- No earlier commit changed this pair (`showHistory.py`: 0).
- Sources: https://fimlab.fi/en/the-most-common-examinations/blood-glucose-tests/ , https://fimlab.fi/en/tutkimus-2/blood-glucose-test , https://www.hyvaep.fi/uploads/2026/01/hemoglobin-a1c-vieritesti-1.1.pdf

### S1 — Remap to 3004410 Hemoglobin A1c/Hemoglobin.total in Blood (recommended) — .worktrees/S1
**Changes:**
- mapping.tsv: `b-hemoglobiini-a1c	mmol/mol	40762352		TRUE` -> `b-hemoglobiini-a1c	mmol/mol	3004410		TRUE`
**Why:** The pair is HbA1c in blood in IFCC mmol/mol, the same test as all its siblings. The repo's convention is 4548-4 with the existing concept rule mmol/mol -> % `(X+23.50)/10.93`. This puts the pair in Group 1621295, where its values can be compared, and its values agree there.
**Expected -> Result:** b-hemoglobiini-a1c[mmol/mol]: ERROR:PropertyUnitMismatch / Not mapped -> APPROVED / AGREE (KS 0.1, log10_D5 -0.007, range_match 1). Matches the expected result. Both warnings (PropertyUnitMismatch, MissingConversion) are gone from the warning tables. Steps 4 and 5 exit with 0, and the validation has no new ERROR or WARNING.
**Side effects:** b-hba1c[mmol/mol] stays APPROVED / AGREE, and its KS goes from 0.3 to 0.1 (log10_D5 from -0.039 to -0.007). This is wanted: the new pair, with 112 k records, joins the reference of Group 1621295. No other pair changed (76 pairs checked).
**Dashboard counts:** mapping_status APPROVED 5,646 -> 5,647, ERROR 236 -> 235; values AGREE 806 -> 807, Not mapped 596 -> 595. 1 pair newly approved, 112,723 records.
**Decisions for you:** `APPROVED` = `TRUE` for b-hemoglobiini-a1c[mmol/mol] on 3004410. The choice of concept is 3004410 (4548-4, Mass fraction, the repo convention, in a Group) over 40762352 (59261-8, IFCC Substance Fraction, no Group).

### S2 — Keep the IFCC concept and give it mmol/mol as target unit — .worktrees/S2
**Changes:**
- harmonisedUnitOverwrite.tsv: `40762352	mmol/mol	Substance fraction HbA1c by IFCC (LOINC 59261-8) is reported in mmol/mol, not %`
- unitHarmonisation.tsv: `40762352	mmol/mol	mmol/mol	1	`
**Why:** LOINC 59261-8 is, strictly, the IFCC (mmol/mol) HbA1c, and its lab2clean target `%` does not fit that property.
**Expected -> Result:** APPROVED / Not compared -> APPROVED / "Not compared: only one pair per group". Matches the expected result. The error is gone, but the pair is the only one on its concept and has no Group, so its values are never checked. HbA1c data would also be split across two concepts in two units, against the 70 sibling pairs.
**Side effects:** none.
**Dashboard counts:** APPROVED 5,646 -> 5,647, ERROR 236 -> 235; Not compared 394 -> 395, Not mapped 596 -> 595.
**Decisions for you:** `APPROVED` = `TRUE` on 40762352. A new target unit, mmol/mol, for concept 40762352.

### Ruled out
- Add conversion to `%` for Substance Fraction or 40762352 (keep the target `%`): the pair would still be on a concept with no Group (not compared). For an IFCC Substance Fraction, `%` would be mmol/mol ÷ 10, not the NGSP `%` of the 3004410 rule, so either factor is ambiguous. Remapping is cleaner.
- Fix unit: mmol/mol is the right unit (deciles and the 20–42 range, Finnish sources).
- Ignore warning PropertyUnitMismatch: the mapping is the problem, and the pair would still have no conversion (MissingConversion).
- Ignore mapping: not listed, because S1 has high confidence.

### Left out / reported
- 15 other `b-hemoglobiini-a1c,...` / `cb-hemoglobiini-a1c,...` pairs are MISSING, all with fewer than 1000 values. These include `b-hemoglobiini-a1c,glykoitunut[%]` and `b-hemoglobiini-a1c,(mmol/mol)pika,hoitoyksiköt[mmol/mol]`. Mapping them to 3004410 would be a separate case.
- No code or input problems.
- Run notes: the scenarios ran the committed code. As instructed, only steps 4 and 5 were rerun, and step 7, the dashboards and compare.html were skipped. The user could not be asked, so the recommendation is my choice of S1.

**Dashboard (HEAD):** file://<repo>/DATA/7_BuildDashboard/dashboard.html?tab=mappingtable&testcodeunit=%2F%5Eb-hemoglobiini-a1c%5C%5Bmmol%2Fmol%5C%5D%2F (not rebuilt in this run)
**Side by side:** skipped (step 7 not run, per the output instructions)
**Next:** accept-fix S1 | accept-fix S2 | reject
