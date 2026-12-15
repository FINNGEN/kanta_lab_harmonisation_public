## rakkoaika[h], bladder time — NOT-APPROVED (+ MissingConversion in the warning table) — 1 pair, 61,377 records

**Input:** rakkoaika[h], NOT-APPROVED · **Source:** user · **Suggestion given:** none

### Summary
| | Solution | Recommendation | Fixed | Side effects | Decisions for you |
|---|---|---|---|---|---|
| S1 | Ignore the mapping with reason "Patient characteristic/vital sign", the same as its siblings on concept 4088671 (Ignore mapping) | Recommended · high | yes | none | 1 |
| S2 | Approve 4088671 and give the concept target unit h (Approve + Overwrite target unit + Add conversion) | Not recommended (tested for completeness) · low | yes | 2 pairs get HARMONISED_UNIT h (statuses unchanged) | 3 |

### Evidence
| pair | mapping_status | n | subjects | concept_id | concept | target unit | ignore_mapping_reason | deciles (h) |
|---|---|---|---|---|---|---|---|---|
| rakkoaika[h] | **NOT-APPROVED** | 61,377 | 21,514 | 4088671 | Time since previous micturition (SNOMED 251411003) | **none** | **(empty)** | 2, 3, 4, 4, 4, 5, 6, 7, 8 |
| rakkoaika[] | IGNORE | 1,603 | 1,319 | 0 | | | Patient characteristic/vital sign | |
| aika/ed.virt[h] | IGNORE | 4,668 | 3,309 | 4088671 | Time since previous micturition | none | Patient characteristic/vital sign | 2, 3, 3, 4, 4, 5, 5, 6.5, 8 |
| u-rakkoai[h] | NOT-APPROVED | 373 | 242 | 4088671 | Time since previous micturition | none | (empty) | 3, 4, 4, 4, 5, 6, 7, 8, 8 |

- "Rakkoaika" (bladder time) is how many hours the urine sat in the bladder before the sample was taken, i.e. the time since the patient last urinated. It is pre-analytic information about the sample, mostly reported by the patient, and is written on the request together with a urine test (U -KemSeul, U -BaktVi, nitrite). It is not a measured lab result. The deciles of 2-8 h match the usual instruction to give a sample that has been at least 4 h in the bladder.
- The concept describes the pair correctly (Time since previous micturition). But the repo already decided how to handle this information: the other unit of the same TEST_NAME (rakkoaika[]) and the other Kanta name for the same concept (aika/ed.virt[h]) are both Ignore mapping with "Patient characteristic/vital sign". This is the same reason used for weight, height, temperature and smoking. rakkoaika[h] is the only row of the stem with no reason, so it reads as an ignore that was lost.
- 4088671 is SNOMED, has no LOINC axes, no target unit (it is not in lab2clean) and no Group. Hence the MissingConversion warning (`test_unit_context_unit_missing_warning.tsv`: "concept_id 4088671 has no target unit ... UNIT 'h' cannot be converted"). Approving it would need a new overwrite and a new conversion rule, and the pair would still be "Not compared" because it is the only pair in its group.
- `findConcepts.py` / LOINC: no LOINC concept for bladder or holding time. 13362-9 "Collection duration of Urine" is the collection period of a timed urine (dU), not the time since the last void, so it is ruled out.
- History: no earlier commit touches the pair (`showHistory.py` finds nothing; the repo has a single base commit).
- Sources: Finnish sample-collection instructions (I found no lab-catalogue page for a "rakkoaika" test, because it is not a test):
  - [HyvaEP, patient instruction U-KemSeul, U-Solut, U-BaktVi](https://www.hyvaep.fi/uploads/2026/08/potilasohje-virtsanayte-sailontaaineellinen-u-kemseul-solut-ja-baktvi.pdf): at least 4-6 h since the last voiding.
  - [HyvaEP, urine sampling for lab tests](https://www.hyvaep.fi/uploads/2023/09/4.1-virtsanaytteiden-otto-laboratoriotutkimuksia-varten-1.8.pdf): the request records "pyyntöindikaatio, rakkoaika, mahdollinen antimikrobihoito".
  - [Kaarina, urine sample instruction](https://kaarina.fi/sites/default/files/media/files/virtsanayte.pdf): "yli 4 tuntia virtsarakossa ollut näyte".
  - [SYNLAB Suomi, home urine sampling](https://synlab.fi/wp-content/uploads/2024/07/Potilasohje-Virtsanaytteenotto-kotona.pdf): at least 4 h since the previous voiding.

### S1 — Ignore mapping, "Patient characteristic/vital sign" (recommended) — .worktrees/S1
**Changes:**
- mapping.tsv: `rakkoaika	h	4088671	Patient characteristic/vital sign	FALSE` (was `rakkoaika	h	4088671		FALSE`)

**Why:** rakkoaika is information about how the urine sample was collected, not a lab measurement. The repo ignores exactly this information for the same TEST_NAME (rakkoaika[]) and for the same concept (aika/ed.virt[h]), and the reason is reused as is.
**Expected -> Result:** rakkoaika[h] IGNORE / Not mapped -> IGNORE / Not mapped. Matches. The MissingConversion warning row of the pair is gone. Steps 4 and 5 exit 0, and the validation has no new ERROR or WARNING.
**Side effects:** none
**Dashboard counts:** IGNORE 237 -> 238; NOT-APPROVED 263 -> 262; values statuses unchanged; newly approved 0 records.
**Decisions for you:** Ignore mapping rakkoaika[h], reason "Patient characteristic/vital sign".

### S2 — Approve 4088671 with target unit h — .worktrees/S2
**Changes:**
- mapping.tsv: `rakkoaika	h	4088671		TRUE`
- unitHarmonisation.tsv: `4088671	h	h	1	` (new concept-context rule)
- harmonisedUnitOverwrite.tsv: `4088671	h	Time since previous micturition (SNOMED) has no target unit; rakkoaika is reported in hours`

**Why:** the concept names the quantity exactly and the unit is hours, so the mapping can be made technically valid.
**Expected -> Result:** rakkoaika[h] APPROVED / Not compared -> APPROVED / Not compared: only one pair per group. Matches. The MissingConversion warning is gone, and the steps exit 0.
**Side effects:** aika/ed.virt[h] (IGNORE) and u-rakkoai[h] (NOT-APPROVED) get HARMONISED_UNIT h and CONVERSION 1 through the new concept rule. Their statuses do not change.
**Dashboard counts:** APPROVED 5,647 -> 5,648; NOT-APPROVED 263 -> 262; Not compared 394 -> 395; Not mapped 595 -> 594; newly approved 61,377 records.
**Decisions for you:** APPROVED = TRUE for rakkoaika[h]; adding a target unit for a SNOMED non-lab concept (overwrite + rule); this would contradict the existing Ignore mapping of aika/ed.virt[h] and rakkoaika[], which would need to be reopened for consistency.

### Ruled out
- Remap to LOINC 13362-9 "Collection duration of Urine": this is the collection period of a timed urine sample, not the time since the last void.
- Fix unit: hours is right; the deciles (2-8) fit bladder times in hours.
- Approve as is, with no target unit: the pair would end ERROR:MissingConversion. That is why S2 adds the overwrite and the rule.

### Left out / reported
- u-rakkoai[h] (373 records, concept 4088671) is also NOT-APPROVED with no reason. It has the same cause and should get the same Ignore mapping as S1. It was not part of the request, so I left it as a follow-up case.
- aika/ed.virt[] (178 records) and aika/ed.virt,osatutkimus[h] (8 records) are MISSING. They are the same information and are candidates for the same Ignore mapping (low n).
- Decisions made without the user: the user could not be asked during this run. S1 is recommended over approving because the repo's earlier decisions on the same information (rakkoaika[], aika/ed.virt[h]) treat it as a non-lab patient characteristic.
- Not run, as instructed: step 7, the dashboards and compare.html. The main tree is clean and still at HEAD. Both worktrees are left in place for accept-fix.

**Dashboard (HEAD):** file:///private/tmp/claude-1322679522/-Users-javier-Documents-Repos-FINNGEN-kanta-lab-harmonisation-public/dea32e92-441e-4df8-9825-3745d650bec8/scratchpad/evalcases/repos/unignore_mapping-1/DATA/7_BuildDashboard/dashboard.html?tab=mappingtable&testcodeunit=%2F%5Erakkoaika%5C%5Bh%5C%5D%2F
**Side by side:** not built (step 7 skipped as instructed)
**Next:** accept-fix S1 | accept-fix S2 | reject
