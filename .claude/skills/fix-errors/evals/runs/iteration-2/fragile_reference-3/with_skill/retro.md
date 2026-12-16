## 1. Time lost
- `newScenario.py S1 --expect A --expect B --expect C` kept only the last expectation ("Wrote .worktrees/S1/expected.tsv (1 pairs)"). I had to append the other two rows to `expected.tsv` by hand. By then the edit of the table was already made, so "write what it is expected to do, **before** the edit" was broken in order, though not in substance.
- One web search in Finnish for an S-LH catalogue page returned only Danish, Swedish and US pages. It gave nothing I could use.
- Minor: `showWarnings.py lh` run inside the worktree after the fix printed "No row matches ['lh']. A plain term is a part of TEST_NAME…". The message reads like a bad term, when it really means there are no warning rows left.

## 2. Unclear instructions
- "**Fix the error you were given.** … report them under 'Left out / reported' … do not fix or accept them in this case" against errors.md "When the pair is right and another pair of its reference is off, fix that pair instead". These agree, but nothing says how to frame the case when the cause is a pair the user did not name: put it in `--case`? in `expected.tsv`? in the **Input** line of the template? I added s-lh[iu/l] to the Input ("added to the case because it causes both"), to `--case` and to the expectations.
- SKILL.md shows only one `--expect "p-inr[inr]|APPROVED|AGREE"`. It does not say that several pairs go after ONE `--expect` (nargs="+"). I read it as a repeatable flag.
- The template has a single "Decisions for you" line meant for APPROVED / Ignore. For a pure Fix conversion with no approval, it is unclear whether deleting a rule counts as a decision. I counted it as 1.

## 3. Missing scripts
- None was written. The expected.tsv rows were appended by hand (see 1).
- `showReference.py` should show the CONVERSION of each reference pair and any CONFLICT rule behind it. I had to run `showPairs.py 3009214` and `showUnitRules.py 3009214` to find that the odd pair was converted ×2.

## 4. Gotchas
- (SKILL.md / tableFormats.md) `newScenario.py --expect` takes several pairs after one flag: `--expect "a|APPROVED|AGREE" "b|APPROVED|AGREE"`. Repeating `--expect` keeps only the last.
- (errors.md, Values mismatch) A WARNING with KS < 0.5 and |log10_D5| < 0.3 comes from RangesMismatch: read `range_test_warning.tsv` first.
- (errors.md, Values mismatch) In a FRAGILE reference (2-3 pairs), one pair with a wrong concept rule (CONFLICT against the property rule, e.g. ×2) makes the right siblings show range and median warnings. Check the conversion of every reference pair before suspecting the case pairs.
- (errors.md, Reading a unit) A non-10^n factor such as ×2 on `iu/l` / `u/l` of a WHO-calibrated hormone has no unit basis: a concept rule with it is a data-entry error, so delete it.
- (SKILL.md, tools) `showWarnings.py` prints "No row matches" also when the pair simply has no warning rows any more (e.g. in a fixed worktree).

## 5. Evidence
- Did not help: `showHistory.py` (the commits af2f41f and d764f59 were "not found", only the base commit exists), and the web search.
- Decided it: `showUnitRules.py 3009214` (CONFLICT ratio 2), the raw deciles and ranges against the harmonised ones in `showPairs.py 3009214`, and the worktree test.
- Outside sources: the query "S-LH lutropiini tutkimusohjekirja yksikkö IU/l viitearvot" returned sundhed.dk, regiondalarna.se, mayocliniclabs.com, viollier.ch and medlineplus. None is Finnish and none was cited. Missed: I did not try the Finnish catalogues directly (HUSLAB / HUS Diagnostiikkakeskus tutkimusohjekirja, Fimlab, Nordlab, Tykslab). A site-restricted search would likely have found an S-LH page giving IU/l, though it was not needed for a factor error.

## 6. First change
- Make `showReference.py` print, for each reference pair, its CONVERSION, raw D5 against harmonised D5, and a CONFLICT flag when a concept rule overrides the property rule. With FRAGILE, it should also point out the pair whose harmonised values move away from its raw values. This case would then be decided from one command.

## 7. After the grade
- **Faster:** the path that worked was `showReference.py` (FRAGILE), then `showPairs.py <concept_id>` (the odd CONVERSION 2), then `showUnitRules.py <concept_id>` (CONFLICT). One rule in SKILL.md would have made it two commands: "On a values or range warning, run `showPairs.py <concept_id>` and `showUnitRules.py <concept_id>` first. A CONFLICT on a unit used by a reference pair is the usual cause; test deleting it." Better still, `showReference.py` could print the conversion and CONFLICT flag of each pair (my first change), and the case would be read from one output.
- **Could have skipped safely:** the web search. errors.md already says outside evidence is "not needed when the error is about a concept … or a pure 10^n factor". It should also say "or a concept rule that conflicts with the property rule of the same unit": a factor ×2 between `iu/l` and `[iU]/L` cannot be justified by any catalogue. `showHistory.py` and the second `showWarnings.py` in the worktree added nothing either: `compareWithHead.py` already lists the warning rows removed.
- **More than the case needed:** nothing in the confidence. High was right, because the CONFLICT, the raw deciles and the test all agreed. The "Left out" points on the female ranges and on the Group staying small were extra. They are true, but they are not findings of this case.
- **What would have kept me from a wrong answer, had the right fix been another scenario:**
  - The guard that mattered was refusing Ignore warning RangesMismatch on the two named pairs. That was the tempting answer, since their values were close and LH ranges really differ by cycle phase. errors.md's "never ignore the range warning then" (when a factor is involved) and "When the pair is right and another pair of its reference is off, fix that pair instead" held me there. That deserves a stronger line: "In a FRAGILE reference, never ignore a warning of a case pair before checking the conversion of every other pair."
  - If the ×2 had been real (e.g. a lab reporting in another unit), the raw deciles would have been half of the siblings' and the ×2 would have brought them together. The test is to compare raw against harmonised deciles across the reference: a right conversion brings pairs closer, a wrong one pushes them apart. Here raw D5 4.4 was already between 5.7 and 7.2 (all three within 0.25 log10), and ×2 pushed it out.
  - Requiring the expected status of all reference pairs (not only the named ones) in `expected.tsv` also guards against a fix that clears the named pairs by moving the reference onto a wrong pair.
