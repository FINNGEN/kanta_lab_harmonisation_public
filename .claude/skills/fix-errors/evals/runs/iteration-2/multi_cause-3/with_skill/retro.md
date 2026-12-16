## 1. Time lost
- `newScenario.py --expect $EXP`: I built the list of 17 expectations in a shell variable. zsh does not word-split, so it arrived as one argument, and the worktree got a 2-row `expected.tsv` with a broken first row. I rewrote `.worktrees/S1/expected.tsv` by hand.
- Deciding how to present a request with two causes: one report or two, which worktree names, which `Next:` line. It took a few minutes with no guidance.
- Summing the records of 17 pairs by hand for the title. I got it wrong the first time and had to correct it.
- Otherwise the run was fast: one `showPairs.py` call surfaced both causes, and one `showUnitRules.py` call showed the CONFLICT directly.

## 2. Unclear instructions
- "If the group mixes causes, split it and say so." This says nothing about the output: one report or two, whether the worktrees are S1/S2 across cases or per case, and what `Next:` and the commit become (the README says "one case is one commit"). I wrote one report with Case A (S1) and Case B (S2), marked both Recommended, and wrote `Next: accept-fix S1 and accept-fix S2, as two separate commits`. This conflicts with "**Recommended**, S1 only".
- references/errors.md, References: "WARNING pairs stay in the references, only DISAGREE pairs are left out". In HEAD, `b-neut[e9/l]` was DISAGREE, yet all 15 correct pairs of the Group showed log10_D5 ≈ -3 against it. So either the DISAGREE pair is still in the reference, or the reference is computed before the status is set. I did not resolve this; I trusted the test result.
- The template block "Expected -> Result" says "pairs before -> after", but expectations hold only the after state. Fine as is, just slightly confusing.

## 3. Missing scripts
- `newScenario.py`: an `--expect-file`, or `--expect-pairs <terms> --status APPROVED --values AGREE`, so many case pairs do not need shell quoting.
- `showPairs.py` / `compareWithHead.py`: print the total records and the number of pairs of the case, ready for the report title.
- A "split by cause" helper would be nice to have: group the input pairs by concept/Group plus label, and say which ones share a rule or a CONFLICT.

## 4. Gotchas
- errors.md (Values mismatch): "When every pair of a Group DISAGREEs with log10_D5 ≈ ±3 and one large pair has the opposite sign, the fault is that pair's conversion (often a concept rule CONFLICT): fix that one rule, and the whole Group returns to AGREE."
- errors.md (Values mismatch): "A pair that AGREEs on the same wrong conversion as the dominant pair of its reference (e.g. `b-neu[e9/l]` with x1000) is wrong too; AGREE does not prove the conversion when one pair holds most of the records."
- errors.md (Scope): "A request with pairs of unrelated causes is split into cases A, B, ...; each gets its own scenarios and its own commit, and the report says which accept-fix applies to which case."
- tableFormats.md (newScenario): "Pass each `--expect` item as its own quoted argument; a shell variable holding many items is one argument in zsh."

## 5. Evidence
- Decisive: the CONFLICT line of `showUnitRules.py`, the raw deciles against the siblings', the "Same stem, mapping by unit" section and the `ab-` siblings (`ab-hb`, `ab-thb` on 3002173), and the `specimenSystems.tsv` rows of `ab`.
- Did not help: `showHistory.py` (no history beyond the base commit; I passed a plain part together with an exact pair and got "No row matches").
- Missed: I did no outside search. For the neutrophils it was not needed (a pure 10^3 factor). For `ab-hemoglobiini` the sibling evidence was strong, but a Finnish catalogue page for AB-Hb (e.g. HUSLAB) would have confirmed the specimen. No URLs were tried, so none failed.

## 6. First change
- Add a section to SKILL.md on mixed-cause input: how to split the request, how to name the worktrees, the report layout (one report with Case A/B sections, a Recommended scenario per case), and `Next:` with one accept-fix and one commit per case.

## 7. After the grade
- **What would have got me there with less effort:** a rule in SKILL.md like "a request with N independent causes is tested and presented as one combined scenario S1 (all the fixes), which must restore every case pair; the per-cause scenarios are optional diagnostics". I found both causes in one `showPairs.py` call. What cost me the grade was the packaging, not the diagnosis.
- **What I could have skipped:** the separate per-cause worktrees. One worktree with both edits would have run once, and `compareWithHead.py --case <all 17 pairs> 40654088 3002173 3006184` would have given one Fixed: yes for the whole request. The two worktrees did not interfere, since they touch disjoint tables, concepts and Groups. The long "Ruled out" lists (8 items) and the full evidence tables per case were more than this case needed: both causes were high-confidence after one check each (a CONFLICT line; sibling consensus plus `specimenSystems.tsv`).
- **Confidence and evidence:** the confidence was right (high for both), and skipping outside sources was fine. What was missing was a check on the whole request: I asked "is each cause fixed?" but not "does the scenario I recommend as S1 fix every pair the user gave?". `compareWithHead.py` should be run with all the input pairs, and "Fixed: yes" must mean the whole input. A per-cause run should print "partial: N of M input pairs".
- **Packaging (my recommendation):** make S1 the combined scenario (Case A + Case B edits), Recommended. Keep per-cause scenarios only when a cause is uncertain or has real alternatives, so the user can drop one part. The report can still have Evidence subsections per cause, and the commit body can list both causes. If one commit per cause must be kept, change accept-fix to accept several scenarios with disjoint table edits (`accept-fix S1 S2`): apply both, rerun once, verify, then remove the worktrees. Or let it remove only the accepted worktree. But "one combined S1" is the smaller change and matches "one case is one commit", treating the user's request as the case.
- **Proposed lines:**
  - SKILL.md section 3: "When the input has several independent causes, S1 combines the fixes of all of them; test single-cause scenarios only when one cause is uncertain."
  - SKILL.md section 5: "Run `compareWithHead.py --case` with every input pair; a scenario that does not fix all of them is at most an Alternative."
