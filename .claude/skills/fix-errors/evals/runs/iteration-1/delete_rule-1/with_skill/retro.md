## 1. Time lost
- `showWarnings.py 'tsh|tyreotropiini|s-prl'` and `showPairs.py -- '^(p-tsh|s-tsh|...)\['` both returned 0 rows and no message. The patterns are plain substrings of TEST_NAME, not regular expressions. I had to read the header of `showPairs.py` to find this out, then rerun with several separate patterns.
- `showPairs.py -- tsh tyreotropiini s-prl` printed 119 pairs, most of them MISSING variants I did not need. To find my 6 pairs I had to scan the table by eye. There is no exact-pair filter.
- I wrote `expected.tsv` with `p-tsh[mlu/l]`, the form the user gave. compareWithHead looked for `p-tsh[mlu/l->miu/l]` and reported "NOT FOUND". I had to explain it in the report instead of getting a match.
- `showUnitRules.py 'Arbitrary Concentration' --unit miu/l` showed only the miu/l rule (to 10*-6). I had to grep `unitHarmonisation.tsv` by hand to find the equivalent `mu/l -> 10*-3.[iU]/L x 1` rule, which is the main argument for the fix.
- The two web searches gave HUSLAB nothing and prolactin only Estonian/US results.
- `cat -A` does not exist on macOS, so I fell back to `od -c` to check the tabs.

## 2. Unclear instructions
- SKILL.md: "`scripts/showPairs.py <pattern|concept_id>`" and "Put `--` before a pattern that starts with `-`". Neither says the pattern is a substring and not a regex. The dashboard section of the same file uses `/.../` regular expressions, which is why I expected a regex. I passed several substrings instead.
- SKILL.md step 4.2: "Write what the scenario is expected to do in `.worktrees/S1/expected.tsv`" with the example key `p-inr[inr]`. It does not say how to key a pair that `unitFix.tsv` rewrites (`TEST[MEASUREMENT_UNIT->UNIT]`). I used the user's form, and it did not match.
- SKILL.md step 4.4: "check each exits with 0 and the validation has no new ERROR or WARNING". It gives no command to compare the validation with HEAD. I ran `git diff --no-index` on `harmonisationTable.validation.md` by hand.
- tableFormats.md, "add rows with `printf '...' >> <file>`": this appends at the end of the file. `unitHarmonisation.tsv` is grouped by context (property rules first, concept rules last). I appended at the end, so the new property rule sits after the concept rules. The instructions do not say whether order matters.
- errors.md, MissingConversion: "a property rule applies to every concept of the property with that `UNIT`: expect side effects". It does not say that compareWithHead only sees pairs with Kanta records. Mapped rows with no records (fs-gh[miu/l], s-tshhypo[miu/l]) silently lose their warning. I found them only by diffing the warning table by hand.

## 3. Missing scripts
- Finding the analogous rule: for a missing `UNIT -> target`, list the rules of the same property to the same target from units with the same scale (here mu/l -> 10*-3.[iU]/L). I grepped this by hand.
- Comparing the case pairs' deciles with their siblings on the same concept, as a factor estimate (median ratio, log10). I compared by eye from showPairs.
- A per-table diff of the warning tables and the validation file between the worktree and HEAD, listing rows added or removed. compareWithHead covers only the evaluated table. I used `git diff` and `cut` by hand.
- An exact-pair mode for showPairs and showWarnings (`--pair 'p-tsh[miu/l]'`) that also resolves the unitFix form.

## 4. Gotchas
- errors.md (MissingConversion): "mIU/L (`miu/l`) and mU/L (`mu/l`) are the same unit for WHO-calibrated hormones (TSH, PRL, GH, LH, FSH); if `mu/l -> X` exists but `miu/l -> X` does not, add the same rule with the same factor."
- errors.md (MissingConversion): "A property rule also clears the warnings of mapped rows that have no Kanta records; compareWithHead does not list them, so diff `test_unit_context_unit_missing_warning.tsv` against HEAD."
- tableFormats.md: "A pair rewritten by `unitFix.tsv` is keyed `TEST_NAME[MEASUREMENT_UNIT->UNIT]` in the evaluated table, expected.tsv and compareWithHead (e.g. `p-tsh[mlu/l->miu/l]`)."
- tableFormats.md: "The script patterns are substrings of TEST_NAME, not regexes; pass several patterns instead of `a|b`."
- tableFormats.md: "`unitHarmonisation.tsv` lists property rules first and concept rules last; appending puts a property rule after the concept rules (it still works)."
- outsideEvidence.md: "For TSH, Fimlab's English page https://fimlab.fi/en/thyroid-function-tests/ gives the unit (mU/l) and the ranges; searches for S-Prl return mostly Estonian (itk.ee, kliinikum.ee) pages, which are not usable."

## 5. Evidence
- Did not help: `showHistory.py` (no commits; the repo has only the eval base commit). `showWarnings.py` gave only what the status already said, plus warnings on other units.
- Did not help: the second web search, for prolactin. All results were non-Finnish.
- Helped most: the deciles and reference ranges of the miu/l pairs against their approved mu/l siblings (showPairs), and the existing `mu/l -> 10*-3.[iU]/L x 1` rule.
- Outside sources that worked: Fimlab, https://fimlab.fi/en/thyroid-function-tests/ (P-TSH in mU/l, 0.27-4.2). I cited it from the search result only and did not fetch the page, which I should have done.
- Outside sources that failed: no HUSLAB page came up for P -TSH, and no Finnish catalogue page for S -Prl. I did not try the national code list (Kuntaliitto) or Nordlab/ISLAB directly.
- Missed: I did not check the GH concept 3046904 against a Finnish source before accepting fs-gh[miu/l] as a harmless side effect.

## 6. First change
- Make the scripts take exact case pairs the same way everywhere (`showPairs`, `showWarnings`, `expected.tsv`, compareWithHead), resolving the unitFix form automatically (`p-tsh[mlu/l]` -> `p-tsh[mlu/l->miu/l]`). Document that the free patterns are substrings, and have every script say so when it matches 0 rows. That removes the 0-row confusion, the 119-row scan and the false "NOT FOUND".

## 7. After the grade
- What would have been faster: a "nearest rule" check in `showUnitRules.py`. Given a MissingConversion pair, it would print the rules of the same property to the same target unit, and the synonym units (miu/l ~ mu/l) with their factor. The analogous `mu/l -> 10*-3.[iU]/L x 1` rule was the decisive clue. With that check I would have had the fix after one call instead of grepping.
- Also faster: errors.md could tell me to check first whether every case pair has the same (property, UNIT, target) and is already `APPROVED` = `TRUE` in `mapping.tsv`. That shape (many approved pairs of several tests sharing one missing unit) almost always means one missing property rule. The skill could say so and send me straight to Add conversion, property context.
- Safe to skip in this case:
  - `showHistory.py` (empty).
  - The broad 119-row `showPairs` scan.
  - The second web search (prolactin), which brought nothing Finnish.
  - Ruling out Fix unit, Overwrite target unit and Ignore warning at length.
  - The values check did the real work: the deciles of the miu/l pairs equal those of their mu/l siblings, so the factor is 1. One Finnish source for the unit (Fimlab TSH in mU/l) was enough. "Outside evidence is always gathered" cost two searches for little gain when the unit identity is textbook and the repo data already shows factor 1.
- Confidence: "high" was right. I could have stated it from the sibling deciles plus the existing mu/l rule alone. Judging the concept-context alternative was more than the case needed.
- Side effects: I read the p-tsh[mu/l] log10_D5 shift as a side effect. It was only the reference returning to normal. The skill could say that an Add conversion bringing pairs into a Group moves the reference of the siblings, and that this is expected.
- What would have kept me from a wrong answer if another scenario had been right:
  - The factor check against siblings on the same concept, whatever the case: a log10_D5 near 0 after the rerun. A wrong factor (x1000, as the existing miu/l -> 10*-6 rule has) would have shown up as DISAGREE with log10_D5 near ±3 in compareWithHead.
  - Checking the target unit of the Group: if the siblings had used another target, Overwrite target unit would have been the fix.
  - Checking the mapping: if the miu/l pairs' deciles had differed from their siblings, Remap or Fix unit would have been the fix.
  - Requiring the AGREE values status in `expected.tsv` (not just APPROVED) is what turns the rerun into this test. errors.md should say it outright for MissingConversion: "expect AGREE with |log10_D5| < 0.3 for pairs with values; otherwise the factor or the mapping is wrong".
