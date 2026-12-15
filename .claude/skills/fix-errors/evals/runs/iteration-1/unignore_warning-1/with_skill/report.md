## leukosyytit: blood and urine leukocyte counts — ERROR:SharedProperty — 2 pairs, 31,661 records

**Input:** leukosyytit[e9/l], leukosyytit[e6/l] — `ERROR:SharedProperty` · **Source:** user · **Suggestion given:** none

Preconditions: `DATA/` was clean at `HEAD` (89582be) and no `.worktrees/` were left over. The scenario ran the committed code.

### Summary
| | Solution | Recommendation | Fixed | Side effects | Decisions for you |
|---|---|---|---|---|---|
| S1 | Accept both mappings: `leukosyytit` is one name used for blood and urine leukocytes (Ignore warning SharedProperty) | Recommended · high | yes | 1 pair moved slightly (b-leuk[e9/l] `log10_D5` 0.003 -> 0.013, still AGREE), expected | 1 |

### Evidence
| pair | n | mapping_status | concept_id | target unit | deciles | reference_range | test_outcome |
|---|---|---|---|---|---|---|---|
| leukosyytit[e9/l] | 31,100 | **ERROR:SharedProperty** | 3010813 Leukocytes [#/volume] in Blood | 10*9/L | [4.6, 5.2, 5.7, 6.2, 6.7, 7.3, 8.0, 8.9, 10.4] | AF/AM [3.4, 8.2] | N, A, L, H |
| leukosyytit[e6/l] | 561 | **ERROR:SharedProperty** | 3018095 Leukocytes [#/volume] in Urine | 10*6/L | [0.4, 0.7, 1.1, 1.6, 2.4, 4.0, 7.9, 19.1, 108] | AF/AM [0, 10] | N, A |
| b-leukosyytit[e9/l] (reference, blood) | 557,709 | APPROVED · AGREE | 3010813 | 10*9/L | [4.4, 5.2, 5.7, 6.3, 6.85, 7.5, 8.3, 9.3, 11.3] | [3.4, 8.2] | |
| u-leukosyytit[e6/l] (reference, urine) | 32,822 | APPROVED · AGREE | 3018095 | 10*6/L | [0.5, 1, 1.7, 3, 5, 10.3, 26, 83, 380] | [0, 10] | |

- The only open warning of the pair is the `testname_property_shared_warning.tsv` row `leukosyytit` + `Number Concentration` (`ignore` = `FALSE`); no other warning table has a row for `leukosyytit`. The two other units, leukosyytit[u/field] and leukosyytit[] (3051014, urine sediment per area), are APPROVED and have another property, so they are not part of the warning.
- `leukosyytit` has no specimen prefix, so the lab code alone does not say the specimen. The unit and the values do: e9/l with deciles 4.6–10.4 and reference range 3.4–8.2 E9/l is the blood leukocyte count (it matches b-leukosyytit[e9/l] and b-leuk[e9/l]). e6/l with a skewed distribution from 0.4 to 108 and range 0–10 E6/l is the urine particle count (it matches u-leukosyytit[e6/l] and u-leuk[e6/l]). The two units differ by 1000x, and the distributions are completely different, so this is two different tests, not one test in two units. Both mappings are right.
- In S1, leukosyytit[e9/l] agrees with the blood Group: KS 0.1, `log10_D5` -0.013, range_match 1.
- Precedent: the same warning is already accepted (`ignore` = `TRUE`) for other prefix-less names that labs use for two specimens, e.g. `albumiini` and `kreatiniini` (urine vs serum/plasma), and `album` and `ap-k`.
- History: `showHistory.py` finds no earlier commit for these pairs; in this repo the only commit is the base, so there is no earlier decision to check.
- Sources: no Finnish lab catalogue page covers the prefix-less name `leukosyytit`, which is expected, since the labs list it under B -Leuk and U -Leuk. The Finnish sources I found are consistent with the reading above. Mehiläinen describes B -Leuk as the blood white-cell count (https://www.mehilainen.fi/en/laboratory-tests/basic-blood-count-and-blood-platelets). A Finnish urine-test text gives urine leukocyte thresholds in the order of 10^6/l (https://core.ac.uk/download/401691891.pdf). I found no HUSLAB/Fimlab page for this code. The decision rests mainly on the repo data (units, deciles, ranges), which is unambiguous.

### S1 — Ignore warning SharedProperty for leukosyytit (recommended) — .worktrees/S1
**Changes:**
- unitFix.tsv: none
- mapping.tsv: none (both rows are already `APPROVED` = `TRUE`: `leukosyytit	e9/l	3010813		TRUE`, `leukosyytit	e6/l	3018095		TRUE`)
- unitHarmonisation.tsv: none
- harmonisedUnitOverwrite.tsv: none
- Ignore warning flags: `DATA/4_BuildHarmonisationTable/testname_property_shared_warning.tsv`, row `leukosyytit	Number Concentration`, `ignore` `FALSE` -> `TRUE`

**Why:** both concepts are right. The name `leukosyytit` is used for the blood count (e9/l) and for the urine count (e6/l), and the unit separates them without ambiguity (values and ranges match the blood and urine references). This is the catalogue's case "a test name used for two specimens". The same warning is accepted for `albumiini` and `kreatiniini`.

**Expected -> Result:**
- leukosyytit[e9/l]: ERROR:SharedProperty / Not mapped -> APPROVED / AGREE (KS 0.1, `log10_D5` -0.013, range_match 1). Expected APPROVED / AGREE: matches.
- leukosyytit[e6/l]: ERROR:SharedProperty / No value -> APPROVED / No value: fewer than 1000 values or 60 subjects (n = 561). Expected APPROVED / No value: matches.
- Steps 4 and 5 exit 0. `harmonisationTable.validation.md` has the same ERROR/WARNING lines as `HEAD` (none new). The `ignore` = `TRUE` flag survives the rerun of step 4.

**Side effects:**
- b-leuk[e9/l] (10,999,117 records): `log10_D5` 0.003 -> 0.013, still APPROVED / AGREE. This is expected: leukosyytit[e9/l] is now approved and joins the reference of LOINC Group 40654026, which moves the reference a little. No other pair changed (63 pairs checked in the concepts and Groups).

**Dashboard counts:** mapping_status APPROVED 5,645 -> 5,647, ERROR 237 -> 235; values AGREE 806 -> 807, Not mapped 596 -> 595. Newly approved: 2 pairs, 31,661 records.

**Decisions for you:**
- Ignore warning SharedProperty: `leukosyytit` + `Number Concentration` (accepting that leukosyytit[e9/l] -> 3010813 Blood and leukosyytit[e6/l] -> 3018095 Urine are both right).
- No new `APPROVED` = `TRUE` is set: both rows were already `TRUE` in `mapping.tsv`; the warning flag is what makes them APPROVED.

### Ruled out
- Remap: both concepts match their values (blood range 3.4–8.2 E9/l, urine range 0–10 E6/l). Moving either pair to the other specimen's concept would be wrong.
- Fix unit: e9/l and e6/l are each the correct unit for their specimen, and the values confirm them. There is no factor-of-1000 error, since the distributions are different tests, not rescaled copies.
- Ignore mapping: not listed, because S1 has high confidence.

### Left out / reported
- Other `leukosyytit` names are still MISSING and are not part of this case, e.g. `leukosyytit,verestä,osatutk.2474[e9/l]` (3,673, blood), `leukosyytit,virtsasta[e6/l]` (2,922, urine), `li-leukosyytit[e6/l]`, `pf-leukosyytit[e6/l]`. They could be the next case (next-errors).
- `s-igd` + `Arbitrary Concentration` is the other open SharedProperty warning. It looks suspicious (s-igd mapped to H. pylori Ab and IgG concepts) and is a separate case.
- Steps 7, the dashboards and compare.html were skipped, as instructed. No questions could be asked during this run: the choice of S1 (ignore the warning rather than remap) is the expert decision taken here.

**Dashboard (HEAD):** file:///private/tmp/claude-1322679522/-Users-javier-Documents-Repos-FINNGEN-kanta-lab-harmonisation-public/dea32e92-441e-4df8-9825-3745d650bec8/scratchpad/evalcases/repos/unignore_warning-1/DATA/7_BuildDashboard/dashboard.html?tab=mappingtable&testcodeunit=%2F%5Eleukosyytit%5C%5B%2F (not rebuilt in this run)
**Side by side:** not built (step 7 skipped by instruction)
**Next:** accept-fix S1 | reject
