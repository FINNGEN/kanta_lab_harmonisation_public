## e-kokojakauma[%] (erythrocyte size distribution, RDW) — MISSING — 1 pair, 33,553 records

**Input:** e-kokojakauma[%] MISSING · **Source:** user · **Suggestion given:** none

### Summary
| | Solution | Recommendation | Fixed | Side effects | Decisions for you |
|---|---|---|---|---|---|
| S1 | Map e-kokojakauma[%] to 3002385 Erythrocyte [DistWidth] in Red Blood Cells (Map) | Recommended · high | yes | none | 2 |

### Evidence
| pair | n | status | prefix | raw deciles | reference_range |
|---|---|---|---|---|---|
| e-kokojakauma[%] (HEAD) | 33,553 | MISSING | e (Red Blood Cells) | 12.5, 12.9, 13.2, 13.4, 13.7, 14.1, 14.6, 15.4, 16.8 | AF[0,15]; AM[0,14.53]; MF[0,15]; MM[0,14.42] |
| e-rdw[%] (3002385) | 6,598,517 | APPROVED / AGREE | e | 12.6, 13, 13, 13.6, 14, 14, 15, 16, 17 | AF[0,15]; AM[0,14]; MF[0,15]; MM[0,14.28] |
| e-punasolujenkokojakauma[%] (3002385) | 293,622 | APPROVED / AGREE | e | 12, 13, 13, 13, 14, 14, 14, 15, 17 | AF[0,15]; AM[0,14]; MF[0,15]; MM[0,14.66] |
| e-erytrosyytit,kokojakauma[%] (3002385) | 179,386 | APPROVED / AGREE | e | 12, 13, 13, 13, 14, 14, 15, 16, 17 | AF[0,15]; AM[0,14]; MM[,14] |
| b-pvk+tkd,rdw[%] (3019897) | 4,300 | APPROVED / AGREE | b | 12.5, 12.8, 13.2, 13.5, 13.8, 14.1, 14.6, 15.1, 16.5 | AF[0,15]; AM[0,14]; MF[0,15] |

- "Kokojakauma" means size distribution and the prefix `e` means red cells, so this is the RDW (RDW-CV, %). The values (median 13.7 %, upper limits 14.4-15 %) match the RDW siblings exactly.
- The RDW pairs are split over two concepts that differ only in the method: **3002385** "Erythrocyte [DistWidth] in Red Blood Cells" (15 approved pairs, 7.65 M records, including every `kokojakauma` variant except one: e-erytrosyytit,kokojakauma, erytrosyytit,kokojakauma, e-punasolujenkokojakauma, punasolujenkokojakauma, ...) and **3019897** "... by Automated count" (9 approved pairs, 0.02 M records: rdw, b-rdw, b-pvk+tkd,rdw, e-rdw,osatutkimus, e-rdw,kokojakauma). The catalogue pitfall says to take the concept most siblings of the same stem use: 3002385. Neither concept has a LOINC Group, so the pair is compared only with the pairs of the concept it is mapped to.
- No earlier history: `git log -S 'e-kokojakauma' -- DATA/2_Harmonisation/` is empty (no ignore mapping was lost, no unitFix row). No no-unit pair e-kokojakauma[] exists in the data.
- `%` is the right unit for RDW-CV (the `%` -> ratio rows of unitFix.tsv are for leukocyte differentials only, and do not apply).
- **Decided by:** sibling consensus (the e- RDW / kokojakauma pairs sit on 3002385, which holds almost all the records), matching raw deciles and ranges, and the test: S1 ends APPROVED / AGREE (KS 0.1, log10_D5 -0.009, range_match 1).
- Sources: no Finnish source found (two searches for the catalogue code `E -RDW` / "punasolujen kokojakauma" turned up only general or non-Finnish pages, plus risteys.finngen.fi, which is excluded because it is circular); the decision rests on the repo data.

### S1 — Map to 3002385 Erythrocyte [DistWidth] in Red Blood Cells (recommended) — .worktrees/S1
**Changes:** mapping.tsv: new row `e-kokojakauma	%	3002385		TRUE`
**Why:** the RDW pairs of the same stem with an `e` prefix are on 3002385, which holds 7.65 M of the 7.67 M approved RDW records. The deciles and reference ranges match those siblings.
**Expected -> Result:** e-kokojakauma[%] MISSING -> APPROVED / AGREE (expected APPROVED / AGREE: matches). Target unit %, conversion 1, KS 0.1, log10_D5 -0.009, range_match 1, reference concept_id (8 pairs). Fixed: yes (16 pairs checked in the concept).
**Side effects:** none (reference changes only: none; no warning rows added or removed; no new validation lines)
**Dashboard counts:** APPROVED 5,646 -> 5,647; MISSING 22,394 -> 22,393; AGREE 806 -> 807; Not mapped 596 -> 595; 33,553 records newly approved
**Decisions for you:**
- APPROVED = TRUE for e-kokojakauma[%] on 3002385.
- The choice between 3002385 (plain) and 3019897 ("by Automated count"), which differ only in the method: 3002385 was taken because most siblings use it. I made this choice for you, since nobody could be asked during the run.

### Ruled out
- Map to 3019897 "Erythrocyte [DistWidth] in Red Blood Cells by Automated count": also an RDW concept with AGREE pairs, but fewer siblings use it (9 pairs, 0.02 M records). The `e-...kokojakauma` names are on 3002385, except e-rdw,kokojakauma. The values would agree either way, so it would be a valid alternative only if the reviewer prefers the method-specific concept. It was not tested, because S1 is high confidence.
- Fix unit: `%` is right for RDW-CV (values 12-17), and the pair has no other unit to borrow.
- Ignore mapping: this is a real lab test with a clear concept.

### Left out / reported
- The RDW pairs are split over 3002385 and 3019897, which differ only in the method and have no common LOINC Group, so each concept's pairs are compared only among themselves. One example is e-rdw,kokojakauma[%] on 3019897, while every other `kokojakauma` name is on 3002385. Bringing them together (remapping the 3019897 pairs, or a Group) would be its own case. Nothing was changed here.

**Dashboard (HEAD):** not built (step 7 skipped: output instructions)
**Side by side:** not built (step 7 skipped: output instructions)
**Next:** accept-fix S1 | reject
