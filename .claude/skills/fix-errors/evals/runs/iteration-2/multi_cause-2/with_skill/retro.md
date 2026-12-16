## 1. Time lost
- I lost very little time. The steps 4–5 rerun was the long part, and it ran S1 and S2 in parallel.
- One failed call: I put `--key` after `--add` in `setRow.py unitFix`, and argparse refused it ("the following arguments are required: --key"). The tableFormats.md examples show `--add` with a `--key` before it (`--key TEST_NAME=mono UNIT=e9/l --add concept_id=...`). Working out which columns go in `--key` and which in `--add` for a new unitFix row took a retry.
- One web search (Finnish terms, aB-HbCO) found no Finnish page. It cost little, but it did not help.

## 2. Unclear instructions
- "If the group mixes causes, split it and say so." The skill does not say how to present a split request: one report or two, how to name the worktrees (S1/S2 across cases), or what "Next" says. The template has one Summary table and the line "S1 = the one you expect to recommend", which assumes one case. I wrote two case reports in one file, Case A with S1 and Case B with S2, and wrote "Next: accept-fix S1 | reject · accept-fix S2 | reject". It is also unclear whether accept-fix can apply S1 and then S2 while the other worktree is left in place. Preconditions say "no `.worktrees/` left from another case", which a split request breaks by construction.
- `compareWithHead.py --case` with both pairs reports "Fixed: no (... still MISSING)" for each scenario, because the other case's pair is not fixed. Nothing says to pass only the terms of that scenario's case after a split. I read it as "fixed for this pair" and wrote "yes (for this pair)".
- "Decisions for you: ... each approval through an existing row" is clear. It is not said whether a Fix unit that lands on an existing APPROVED row counts as 1 decision or 0 in the Summary column. I counted 1.

## 3. Missing scripts
- `newScenario.py` could take several cases (or `--case` terms) and store them, so `compareWithHead.py` reads them from the worktree without repeating `--case`. That would also avoid the "Fixed: no" from the other case's pair.
- `setRow.py` could print a usage example for each table when `--key` is missing: which columns form the key of each table (unitFix: TEST_NAME + MEASUREMENT_UNIT).
- Nothing else was done by hand: showPairs gave everything needed, including the unitFix rows of other tests with `osuus`.

## 4. Gotchas
- (tableFormats.md) `setRow.py --add` on unitFix: the key is `TEST_NAME` + `MEASUREMENT_UNIT` in `--key`; `UNIT`, `unit_fix_reasoning` and `INJECTION_NOTES` go in `--add`.
- (errors.md, MISSING) A MISSING pair whose `TEST_NAME[<fixed unit>]` already has an approved row in mapping.tsv that no Kanta pair uses (step 4 "not in the Kanta data") usually only lacks a unitFix row: Fix unit, no mapping edit.
- (errors.md, MISSING) `osuus` is a fraction: Fix unit to `ratio` (as the `b-` siblings do), never `%`, unless the property allows only `%` (e.g. b-retind).
- (errors.md, general) A Fix unit that lands on an unused mapping row lowers the count of the step 4 validation line "not in the Kanta data" by one. `rerunWorktrees.py` reports that as NEW, but it is an improvement, not a new warning.
- (errors.md, NOT-APPROVED) When one unit of a TEST_NAME is the real analyte (`ab-hb-co[%]`), its other NOT-APPROVED units on the same concept (`kpa`, `°c`, `mmol/l`, `g/l`) are often other blood gas results under the same code: report them for their own case (likely Ignore mapping), and do not approve them with the main pair.
- (SKILL.md, Preconditions or accept-fix) After a split request, the worktrees of all cases of that request are expected; that is not "a case left from before".

## 5. Evidence
- Helped: `showPairs.py` decided both cases: the sibling on the same concept with the same deciles, the `b-` sibling with the same unit fix, and the unused `[ratio]` mapping row. The values after the test (AGREE) confirmed both.
- Did not help: `showWarnings.py` and `showHistory.py` returned nothing for both pairs. They were cheap, but they added nothing.
- Did not help: the WebSearch "aB-HbCO karboksihemoglobiini viitearvot % laboratorio ohjekirja" gave only non-Finnish results (acutecaretesting.org, Wikipedia, sundhed.dk, skane.se, NHS). No Finnish catalogue page (HUSLAB, Fimlab, Tykslab) came up, so I opened no page and cite none.
- Missed: I did not try a direct search in the HUS (huslab.fi) or Fimlab catalogue for "HbCO" with `allowed_domains`. It would probably have given a Finnish source for case A, though the repo evidence was already strong.

## 6. First change
- Add a short "Split request" section to SKILL.md. Each cause is its own case with its own worktree and scenario names. Write one report per case in the same output (Case A, Case B), and run `compareWithHead.py --case` with only that case's pairs. "Next" lists one accept-fix per case, and accept-fix may apply them one after the other, one commit each. The Preconditions should allow the worktrees of the other cases of the same request.

## 7. After the grade
- **What misled me:** I read "If the group mixes causes, split it and say so" as "split into separate scenarios". I never checked that accept-fix takes one scenario and then removes all the worktrees. Had SKILL.md said "a user request is accepted as one scenario; when it holds several independent causes, put their fixes together in one scenario (S1)", I would have built one worktree straight away.
- **What would have been faster:** one combined S1 (Approve plus Fix unit). That is one worktree and one rerun instead of two, and `compareWithHead.py --case` with both pairs would have said "Fixed: yes" directly. I would not have needed the "yes (for this pair)" workaround or two report sections. The "Fixed: no (... still MISSING)" from each scenario was the warning sign, and I explained it away instead of acting on it.
- **What I could have skipped safely:**
  - The web search for aB-HbCO. The sibling consensus and the tested values carried the decision, and the skill already says outside evidence is "not needed when ... the repo evidence is strong".
  - `showWarnings.py` and `showHistory.py` for a NOT-APPROVED pair and a MISSING pair. Both came back empty. For these two statuses they could be optional.
  - The extra `showPairs.py` call on the regex stems. The first call already showed the `osuus` unitFix precedents and the approved `[ratio]` row.
- **Confidence:** "high" for each fix was right. What was overstated was "Fixed: yes" in each Summary, given that each scenario alone leaves half the request broken. The case-level answer was "no" for both S1 and S2.
- **How to package a two-cause request:**
  - Default: one combined scenario S1 that holds every independent fix of the request. Its Changes and Decisions for you are listed per pair, so the user still reviews each fix on its own. This fits the current accept-fix and makes one commit.
  - Split into separate scenarios only when the fixes interact or one is uncertain. Then add an S2 or S3 that leaves out the uncertain part, ranked below S1.
  - Optional change to accept-fix: allow `accept-fix S1 S2` when the scenarios touch different rows. It would merge their table edits, rerun once, check the combined result against the union of the expectations, and only then remove the worktrees.
  - The Preconditions line "no `.worktrees/` left from another case" then needs no change.
- **Line to add to SKILL.md, step 3:** "Several independent causes in one request: test them together in one scenario (accept-fix applies one scenario); report each cause's evidence and decisions separately inside it."
