The two pairs have different causes, so I split them into two cases. Each case is one scenario in its own worktree and becomes its own commit. `ab-hb-co[%]` is `NOT-APPROVED`: the candidate concept was never tested. `erytrosyytit,tilavuusosuus[osuus]` is `MISSING` because its unit `osuus` is not mapped. Both scenarios were tested from `HEAD` (`e2320ea`), and only steps 4 and 5 were rerun.

## Case A: ab-hb-co[%], carboxyhemoglobin in arterial blood — NOT-APPROVED — 1 pair, 316,133 records

**Input:** ab-hb-co[%] (NOT-APPROVED) · **Source:** user (dashboard) · **Suggestion given:** none

### Summary
| | Solution | Recommendation | Fixed | Side effects | Decisions for you |
|---|---|---|---|---|---|
| S1 | Approve 3028653 for ab-hb-co[%] (Approve) | Recommended · high | yes (for this pair) | none | 1 |

### Evidence
| mapping_status | pair | n | concept_id | specimen | HARMONISED_UNIT | CONVERSION | reference_range | raw deciles |
|---|---|---|---|---|---|---|---|---|
| **NOT-APPROVED** | ab-hb-co[%] | 316,133 | 3028653 Carboxyhemoglobin/Hemoglobin.total in Arterial blood | ab / Blood arterial (OK) | % | 1 | 0.4–2 | 0.4 … 2.1 |
| APPROVED, AGREE | ab-hiilimonoksidi-hb[%] | 4,809 | 3028653 | ab / Blood arterial (OK) | % | 1 | 0–3 | 0.4 … 1.8 |
| APPROVED | ab-hb-co[] | 639 | 3028653 | ab (OK) | | | 0.4–2 | |

- The concept matches the test: `ab-` means arterial blood, `hb-co` is carboxyhemoglobin, and the unit `%` is a mass fraction. The specimen check passes.
- A sibling test already approved on the same concept, ab-hiilimonoksidi-hb[%], has almost the same deciles. The `[]` row of the same test is also approved on 3028653.
- The values (median about 1.1 %, range 0.4–2 %) are normal COHb in non-smokers. The pair needs no conversion.
- The test has no warnings and no earlier commits, and no ignored row on this test or concept points to a lost ignore.
- **Decided by:** the sibling consensus and the values once tested (AGREE, KS 0.1, log10_D5 0, range_match 1).
- Sources: no Finnish source found (one search, no Finnish lab catalogue page for aB-HbCO); the decision rests on the repo data.

### S1 — Approve ab-hb-co[%] on 3028653 (recommended) — .worktrees/S1
**Changes:** mapping.tsv: `ab-hb-co	%	3028653		FALSE` -> `TRUE`
**Why:** right specimen and property, an approved sibling with the same values, and the values agree once tested.
**Expected -> Result:** ab-hb-co[%] APPROVED / any -> APPROVED / AGREE (KS 0.1, log10_D5 0, range_match 1). Matches.
**Side effects:** none. (Reference changes only: vb-hb-co[%], vb-hiilimonoksidi-hb[%] and ab-hiilimonoksidi-hb[%] in LOINC Group 40652768 moved closer to their reference (e.g. KS 0.4 -> 0.1), because the large pair joined the reference.)
**Dashboard counts:** APPROVED 5,645 -> 5,646; NOT-APPROVED 263 -> 262; AGREE 805 -> 806. Newly approved: 316,133 records. No new validation lines and no warning rows added or removed.
**Decisions for you:** APPROVED = TRUE for ab-hb-co[%] -> 3028653.

### Ruled out
- Remap: the concept is already the right one (arterial COHb fraction) and its values agree.
- Ignore mapping: a mapping that holds exists, and no ignore reason fits.

### Left out / reported
- The other units of ab-hb-co (`mmol/l`, `kpa`, `g/l`, `°c`) also sit at APPROVED = FALSE on 3028653. They are not in this case and were not touched. They look like other blood gas results filed under this code: a COHb fraction cannot be in kPa or °C. Their 3028653 rows are probably wrong and need their own case, likely Ignore mapping.

---

## Case B: erytrosyytit,tilavuusosuus[osuus], hematocrit given as a fraction — MISSING — 1 pair, 16,907 records

**Input:** erytrosyytit,tilavuusosuus[osuus] (MISSING) · **Source:** user (dashboard) · **Suggestion given:** none

### Summary
| | Solution | Recommendation | Fixed | Side effects | Decisions for you |
|---|---|---|---|---|---|
| S2 | unitFix `osuus` -> `ratio`, so the pair takes the approved row erytrosyytit,tilavuusosuus[ratio] -> 3009542 (Fix unit) | Recommended · high | yes (for this pair) | none | 1 |

### Evidence
| mapping_status | pair | n | concept_id | UNIT | CONVERSION | reference_range | raw deciles |
|---|---|---|---|---|---|---|---|
| **MISSING** | erytrosyytit,tilavuusosuus[osuus] | 16,907 | **(none)** | **osuus (no unitFix row)** | | 0.35–0.46 | 0.33 … 0.47 |
| APPROVED, AGREE | b-erytrosyytit,tilavuusosuus[osuus->ratio] | 433,951 | 3009542 Hematocrit [Volume Fraction] | ratio | 100 | 0.37–0.46 | 0.31 … 0.46 |
| APPROVED, AGREE | b-erytrosyytit,tilavuusosuus[%] | 123,949 | 3009542 | % | 1 | 35–46 | 31 … 46 |
| (row in mapping.tsv, TRUE) | erytrosyytit,tilavuusosuus[ratio] | 0 | 3009542 | ratio | | | |

- `osuus` means "fraction". The values (0.33–0.47) are a hematocrit given as a fraction, so the unit is `ratio`.
- The same test with a `b-` prefix already has the same fix, `b-erytrosyytit,tilavuusosuus[osuus->ratio]`. So do b-hkr, b-hkr(erytrosyytit,tilavuusosuus) and b-pvk+tkd,hkr.
- `mapping.tsv` already has the approved row `erytrosyytit,tilavuusosuus[ratio] -> 3009542`, but no Kanta pair used it. The missing unitFix row was the only gap.
- The pair has no warnings and no earlier commits.
- **Decided by:** the sibling consensus (the same test with a b- prefix and the same unit fix) and the values once tested (AGREE).
- Sources: not needed: `osuus` -> `ratio` is a unit convention already used in the repo, and the values confirm it.

### S2 — Fix unit osuus -> ratio for erytrosyytit,tilavuusosuus (recommended) — .worktrees/S2
**Changes:** unitFix.tsv: new row `erytrosyytit,tilavuusosuus	osuus	ratio	Volume fraction reported as a fraction (deciles 0.33-0.47, range 0.35-0.46), as b-erytrosyytit,tilavuusosuus[osuus->ratio]	VALID`. No change to mapping.tsv: the existing approved row `erytrosyytit,tilavuusosuus	ratio	3009542	TRUE` is used.
**Why:** same test and same fix as its b- sibling, and the values are fractions.
**Expected -> Result:** erytrosyytit,tilavuusosuus[osuus] APPROVED / any -> APPROVED / AGREE (ratio -> %, ×100; KS 0.1, log10_D5 0.011, range_match 1). Matches.
**Side effects:** none. (Reference changes only: none.)
**Dashboard counts:** APPROVED 5,645 -> 5,646; MISSING 22,394 -> 22,393; AGREE 805 -> 806. Newly approved: 16,907 records. The step 4 validation line "mapping row not in the Kanta data" now counts 1,409 -> 1,408. It is not a new problem: the row erytrosyytit,tilavuusosuus[ratio] is now used.
**Decisions for you:** approval through an existing row: the pair takes `erytrosyytit,tilavuusosuus[ratio] -> 3009542` (APPROVED = TRUE, already in mapping.tsv) once the unit is fixed. Specimen check: the test has no prefix, so it is not checked; the approved `[]` row of the same test is on the same blood concept.

### Ruled out
- Map a new row `erytrosyytit,tilavuusosuus[osuus]`: the unit is wrong, and the approved `[ratio]` row already exists. Fixing the unit is the documented route and reuses that row.
- Fix unit to `%`: the values are fractions (0.33–0.47), not percentages. `ratio` with conversion ×100 is what the b- sibling uses.
- Ignore mapping: a correct mapping exists.

### Left out / reported
- b-erytrosyytit,tilavuusosuus[1] (12 records) is also MISSING. It is likely the same fraction, but it has too few values to check. It was left out, to be handled as its own case.

---

**Dashboard (HEAD):** not built (step 7 skipped: output instructions)
**Side by side:** not built (step 7 skipped: output instructions)
**Next:** Case A: accept-fix S1 | reject · Case B: accept-fix S2 | reject. They are independent, so both can be accepted, one commit each.

Notes: the user could not be asked during this run. I split the request into two cases and chose a single high-confidence scenario for each, as the skill allows. Nothing was committed, and the worktrees .worktrees/S1 and .worktrees/S2 are left in place.
