## b-tromb[e9/l] wrong concept + b-basof[e9/l] unmapped — ERROR:PropertyUnitMismatch, MISSING — 2 pairs, 424,451 records

**Input:** b-tromb[e9/l] (ERROR:PropertyUnitMismatch, also MissingConversion), b-basof[e9/l] (MISSING) · **Source:** user (dashboard) · **Suggestion given:** none

**The group mixes two causes, so I split it into two sub-cases.** (A) b-tromb[e9/l] is on the wrong concept: platelets per microscope high power field instead of per volume. (B) b-basof[e9/l] has no row in `mapping.tsv`. The two fixes touch different concepts (3007461/21492791 and 3006315) and do not interact. Both are high confidence and both are one row of `mapping.tsv`. The user could not be asked during this run, so I tested them together in one scenario (S1): one accept-fix, one commit. Each row can still be dropped on its own before accepting. DATA was clean at HEAD (d8eaf12), and there were no leftover worktrees.

### Summary
| | Solution | Recommendation | Fixed | Side effects | Decisions for you |
|---|---|---|---|---|---|
| S1 | (A) b-tromb[e9/l] 21492791 -> 3007461 (Remap); (B) b-basof[e9/l] -> 3006315 (Map) | Recommended · high | yes | none (1 reference change only: b-baso[e9/l] WARNING -> AGREE) | 2 |

### Evidence
| pair | n | mapping_status | concept_id (HEAD) | property | target unit | reference_range | raw deciles |
|---|---|---|---|---|---|---|---|
| b-tromb[e9/l] | 398,588 | ERROR:PropertyUnitMismatch | **21492791 Platelets [#/area] in Blood by Microscopy high power field** | **Number Areic (per area)** | **/[HPF]** | 150–360 | 164 … 245 … 360 |
| b-tromb[] | 3,206 | APPROVED | 3007461 Platelets [#/volume] in Blood | Number Concentration | 10*9/L | 150–360 | – |
| b-trom[e9/l] (sibling) | 11.1 M | APPROVED / AGREE | 3007461 | Number Concentration | 10*9/L | 150–360 | 153 … 247 … 375 |
| b-basof[e9/l] | 25,863 | **MISSING** | **(none)** | – | – | 0–0.1 | 0.02 … 0.04 … 0.08 |
| b-basof[] | 57 | APPROVED | 3006315 Basophils [#/volume] in Blood | Number Concentration | 10*9/L | – | – |
| b-baso[e9/l] (sibling) | 1.48 M | APPROVED | 3006315 | Number Concentration | 10*9/L | 0–0.1 | 0.01 … 0.04 … 0.09 |

- (A) `e9/l` is a number concentration. A count per high power field (`/[HPF]`) is a microscopy count of urine sediment type and has no conversion from `e9/l`. That is why the pair raises both PropertyUnitMismatch and MissingConversion.
- (A) The values of b-tromb[e9/l] (deciles 164–360) and its reference range (150–360) are the ones of the Finnish blood platelet count B -Trom. The same `TEST_NAME` without a unit, b-tromb[], is already approved on 3007461, and so are all 8 `e9/l` pairs of the stem (b-trom, b-trombosyytit, b-trombos, b-tromp, …). 21492791 has no approved pair at all. The row `b-tromb e9/l 21492791 TRUE` has been there since the base commit and has no recorded decision.
- (B) b-basof[e9/l] has deciles 0.02–0.08 and a reference range of 0–0.1 ×10^9/l. These match the absolute basophil count (b-baso[e9/l] 0.01–0.09, range 0–0.1) and not the fraction (`%`, concept 3022096). b-basof[] is already approved on 3006315, as are 17 `e9/l` pairs of the stem. `git log -S` shows no earlier row for b-basof[e9/l], so mapping it does not reverse an earlier Ignore mapping.
- **Decided by:** the sibling consensus (the same `TEST_NAME` without a unit, and every `e9/l` pair of the stem, on 3007461 and 3006315), the raw deciles and the reference ranges, and the values after the test (both pairs AGREE: KS 0.1 with log10_D5 -0.004, and KS 0.2 with log10_D5 0).
- Sources: no Finnish source could be opened. A search pointed to Finnish lab pages giving B -Trom as 150–360 ×10^9/l (Mehiläinen, Fimlab), but the Fimlab URL redirected to its homepage and Mehiläinen returned HTTP 429, so I cite neither. The decision rests on the repo data, which is strong.

### S1 — Remap b-tromb[e9/l] to platelets per volume; map b-basof[e9/l] to basophils per volume (recommended) — .worktrees/S1
**Changes:**
- unitFix.tsv: none
- mapping.tsv: `b-tromb	e9/l	21492791		TRUE` -> `b-tromb	e9/l	3007461		TRUE` (Remap)
- mapping.tsv: new row `b-basof	e9/l	3006315		TRUE` (Map)
- unitHarmonisation.tsv, harmonisedUnitOverwrite.tsv, Ignore warning flags: none

**Why:** Both pairs are the same tests as their approved siblings, in the unit the siblings use. The existing property rule `e9/l -> 10*9/L ×1` (Number Concentration) converts them, so no other table needs to change.

**Expected -> Result:**
- b-tromb[e9/l]: ERROR:PropertyUnitMismatch -> APPROVED / AGREE (KS 0.1, log10_D5 -0.004, range_match 1). Matches.
- b-basof[e9/l]: MISSING -> APPROVED / AGREE (KS 0.2, log10_D5 0, range_match 1). Matches.
- Fixed: yes (38 pairs checked in their concepts and Groups).

**Side effects:** none. Reference changes only: b-baso[e9/l] goes WARNING -> AGREE (range_match 0.43 -> 1) because b-basof[e9/l] joined Group 40653984. Its RangesMismatch row is removed.

**Dashboard counts:**
- APPROVED 5,645 -> 5,647
- ERROR 236 -> 235
- MISSING 22,394 -> 22,393
- AGREE 804 -> 807
- WARNING 136 -> 135
- Not mapped 597 -> 595
- Newly approved: 2 pairs, 424,451 records
- Warning rows removed: PropertyUnitMismatch and MissingConversion of b-tromb[e9/l]; RangesMismatch of b-baso[e9/l]. No new validation ERROR or WARNING.

**Decisions for you:**
1. b-tromb[e9/l] -> 3007461 with `APPROVED` = `TRUE`. This changes an existing approved row and drops concept 21492791.
2. b-basof[e9/l] -> 3006315 with `APPROVED` = `TRUE` (a new row).
3. Testing both sub-cases in one scenario (one commit) instead of two separate cases. I made this choice because the user could not be asked.

### Ruled out
- (A) Add conversion `e9/l -> /[HPF]`: not possible. A count per volume cannot be converted to a count per microscope field.
- (A) Fix unit: `e9/l` is the correct unit for a platelet count, and the values confirm it.
- (A) Ignore warning PropertyUnitMismatch: the mapping itself is wrong.
- (A) Ignore mapping: not needed, because a well-supported concept exists.
- (A) Remap to 3024929 "Platelets [#/volume] in Blood by Automated count" (same Group 40654106): this would also work, but the stem's siblings all use 3007461, so the pair stays with them. Not tested, since it is equivalent for the Group comparison.
- (B) Map to 3022096 Basophils/Leukocytes: that is the `%` fraction, and the unit and values are absolute counts.
- (B) Fix unit: `e9/l` is right.
- (B) Ignore mapping: it is a real lab test with a clear concept.

### Left out / reported
- b-pvk+tmd[%] is on 3007461 (a platelet count concept) with a `%` unit and shows ERROR:PropertyUnitMismatch. It is seen in the concept but is outside this case and unchanged by S1. It can be a separate next-errors case.
- No code or input problems found.

**Dashboard (HEAD):** not built (step 7 skipped: output instructions of this run)
**Side by side:** not built (step 7 skipped: output instructions of this run)
**Next:** accept-fix S1 | reject
