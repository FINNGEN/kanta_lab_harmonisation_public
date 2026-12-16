## 1. Time lost
- Very little. The case was settled after showPairs.py, showReference.py and showUnitRules.py.
- One web search for a HUSLAB chloride page found only Estonian and Swedish labs. That search added nothing.
- I briefly misread two "No row matches" messages as a wrong term (details in section 4):
  - `showHistory.py 'b-cl[mmol/l]'` printed "No row matches ['b-cl[mmol/l]']. A plain term is a part of TEST_NAME ...", but the pair simply has no history.
  - `showWarnings.py` in S1 printed the same message after the fix, when there were simply no warning rows left.

## 2. Unclear instructions
- Template title: "## <Case title> — <label(s)> — <n pairs, records>". It is unclear whether the count means the input pairs (1) or the pairs the fix moves (9). I wrote both.
- "Decisions for you: <each APPROVED = TRUE, Ignore warning, Ignore mapping; ... each choice between concepts or between equivalent scenarios>". Deleting a concept rule that moves 0.48 M records of other pairs is none of these. I listed it anyway, together with the equivalent "set CONVERSION = 1". The skill should say whether a rule change with wide effects is a Decision.
- newScenario.py `--expect`: SKILL.md shows only one pair, and I checked `--help` for the multi-pair form. I also added the reference pairs (p-cl, kloridi,plasma) to the expectations, because the fix is in their rule. The skill does not say whether the expectations and `--case` should include the reference pairs when the fix is on them. Suggestion: "When the fix is on a reference pair, put it in --expect and --case too."
- The `-S` search for a rule's history is not in SKILL.md. `git log -S '<TEST_NAME>	<UNIT>'` is written for mapping/unitFix rows; I did the same by hand for the unitHarmonisation row.

## 3. Missing scripts
- History of a unitHarmonisation rule: I ran `git log -S '3014576	mmol/l' -- DATA/2_Harmonisation/unitHarmonisation.tsv` by hand. showHistory.py (or showUnitRules.py) could print the commits of each rule it lists.
- showReference.py shows only the harmonised deciles of the reference pairs. I needed showPairs.py on the concept and the Group to see their CONVERSION (2) and raw deciles. Those two columns belong in showReference.py.

## 4. Gotchas
- errors.md (Values mismatch): "A reference pair can be AGREE only because the other reference pairs are wrong by the same factor (e.g. every pair of one concept doubled by a concept rule): compare raw deciles, not statuses."
- errors.md (Values mismatch): "When the case pair is right and its whole FRAGILE reference sits on one concept, check that concept's rules (showUnitRules.py <concept>) first: a CONFLICT there is usually the cause, and the fix is on the reference, not on the case pair."
- errors.md (Values mismatch): "Deleting a wrong concept rule also moves that concept's NOT-APPROVED / ERROR pairs (here SpecimenMismatch ones). That is expected; list them as side effects with no status change."
- tableFormats.md: "showWarnings.py and showHistory.py print 'No row matches' also when the pair exists but has no warning rows or no commits; it is not a term error."

## 5. Evidence
- Helped (decisive): showPairs.py on the concept and Group (CONVERSION 2 and raw deciles of every 3014576 pair) and showUnitRules.py 3014576 --unit mmol/l (the CONFLICT line, ratio 2).
- Helped: showReference.py, which flagged FRAGILE and showed the reference at about 200.
- Did not help: showHistory.py (no commits) and the web search.
- Outside search: "HUSLAB P -Cl kloridi viitearvot mmol/l tutkimusohjekirja" gave only itk.ee, kliinikum.ee, karolinska.se and synlab.ee. They are not Finnish, so I did not cite them.
- No Finnish URL was opened, so none worked or failed. I did not try the HUSLAB tutkimusohjekirja site directly.
- I did not read references/outsideEvidence.md before searching. It may list the right Finnish catalogue URLs, and it is what I would read first next time.
- Missed: nothing material. For a pure factor-2 conversion error the repo data is enough, and the skill could say outside evidence is optional here, as it already does for 10^n.

## 6. First change
- Make showReference.py print, for each reference pair, its CONVERSION, raw deciles and any CONFLICT rule of its concept.
- Make it add a hint line when every reference pair shares one concept with a CONFLICT, e.g. "reference pairs share concept 3014576 with CONFLICT x2: the fix is likely on the reference, not the case pair".
- That one output would have shown the cause directly, without cross-reading three scripts.

## 7. After the grade
- **Faster:** the first check of errors.md "Values mismatch" already pointed the right way:
  - "with 2-3 pairs, one wrong pair can make right pairs disagree. When the pair is right and another pair of its reference is off, fix that pair instead";
  - "a concept rule that overrides the property rule with another factor (showUnitRules.py, CONFLICT ...)".
  Following them in that order (showReference, then showUnitRules on the reference's concept) took 3 calls. If showReference.py printed each reference pair's CONVERSION and CONFLICT (section 6), it would have taken 1.
- **Safe to skip:**
  - the web search: a factor of exactly 2 in a concept rule that conflicts with the property rule is a pure conversion error, like the 10^n case the skill already exempts. Suggested line for SKILL.md, "Outside evidence ... not needed when": "... or a concept rule that conflicts with the property rule by a plain factor";
  - showHistory.py on the case pair: the fix is in a rule, so the rule's `git log -S` is the history that matters.
- **More than needed:** nothing in the confidence. "High" fit, because the raw deciles of the reference matched the case pair and S1 matched every expectation. In the report, the "Ruled out" list (Fix unit, Remap, Ignore warning, Overwrite target unit) could have been one line each with less text. They were ruled out by the same single fact: the case pair's raw values are right.
- **What kept me from a wrong answer, and what would if the fix had been elsewhere:**
  - Comparing raw deciles (not harmonised values or statuses) across the case and reference pairs. That showed b-cl was right and p-cl was off. The tempting wrong answer was to Ignore the b-cl warnings or Remap b-cl, which treats the symptom.
  - Writing the reference pairs into `--expect` before the edit. If S1 had left p-cl or kloridi,plasma off, the DIFFERS would have shown it. A fix that turned only b-cl green could have hidden a wrong reference.
  - If the right fix had been on the case pair (e.g. b-cl raw values off by 2 while the references matched each other in raw), the same raw-decile comparison points to Fix unit of b-cl instead. The AGREE of kloridi,plasma would then be real, not shared doubling. The rule to write down: "decide which side is wrong from raw deciles and Kanta ranges, never from which pair is DISAGREE."
