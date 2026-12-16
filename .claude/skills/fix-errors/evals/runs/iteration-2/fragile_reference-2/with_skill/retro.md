## 1. Time lost
- Very little. The run took about 10 tool calls.
- `showHistory.py tpoab` returned "No row matches ['tpoab']", although `showPairs.py` matched the same term. It seems to match only pairs that have commits, but the message reads as if the term were wrong. I lost a moment checking whether I had made a mistake.
- `showReference.py` lists the reference pairs and their harmonised deciles, but not their CONVERSION or raw deciles. I only saw that `s-tpoab[iu/ml]` had x 2 when I ran `showPairs.py 3027238`.

## 2. Unclear instructions
- Error type table, "Values mismatch (KS, shift)": the case here is a **reference** pair with a wrong conversion. errors.md does cover it ("When the pair is right and another pair of its reference is off, fix that pair instead"), but it does not say what to put in `--expect` and `--case` for the reference pair, which is not one of the input pairs. I added `s-tpoab[iu/ml]` to both and also passed the concept id to `--case`. A line saying "add the off reference pair to expected.tsv and --case" would help.
- The template asks for "<n pairs, records>" in the title. It is unclear whether the pair fixed in the reference counts. I counted only the two input pairs.
- "**Decisions for you:** <each APPROVED = TRUE, Ignore warning, Ignore mapping; ...>": a scenario that only deletes a conversion rule has none of these. I listed the rule deletion as the one decision, because it changes approved pairs. It is not clear whether that is intended, or whether the count should be 0.
- Skipping outside evidence: SKILL.md says it is "not needed when the error is about a concept ... or a pure 10^n factor". A factor 2 (an identity error, IU/mL = kIU/L) is not 10^n. I skipped the search anyway and said why.

## 3. Missing scripts
- Nothing written by hand. A wish: `showReference.py` could flag reference pairs whose CONVERSION hits a CONFLICT, or whose |log10_D5| is near log10(2) or a whole number. That would point at the culprit directly.

## 4. Gotchas
- errors.md (Values mismatch): "In a FRAGILE reference (2-3 pairs) two pairs with symmetric log10_D5 (+x / -x) usually mean one pair is off and the other only mirrors it: look for the one whose CONVERSION differs from the property rule (`showUnitRules.py` CONFLICT)."
- errors.md (Reference ranges mismatch): "A range warning on a pair of a FRAGILE reference can come from a wrong conversion of another pair of the reference (its ranges are multiplied too): fix that conversion, never ignore the range warning."
- errors.md (Reading a unit): "`iu/ml`, `u/ml`, `kiu/l`, `ku/l` are all x 1 to `10*3.[iU]/L`; a concept rule with another factor for these is a CONFLICT to delete."
- errors.md (Reading a unit): "`log10_D5` ±0.45 between two pairs whose shared reference includes each other is ±0.3 (factor 2) plus spread: check the raw deciles, not only the harmonised ones."
- tableFormats.md: "Deleting a unitHarmonisation row needs all three keys `context`, `UNIT` and `HARMONISED_UNIT` (a property can have several targets for the same UNIT)."

## 5. Evidence
- Decisive: `showPairs.py 3027238` (the CONVERSION column and the raw deciles of all siblings) and `showUnitRules.py 3027238 --unit iu/ml` (the CONFLICT line).
- Did not help: `showHistory.py` (no commits; only the base commit exists in this eval repo). `git log -S` gave the same result.
- Less useful than expected: `showReference.py`. It confirmed FRAGILE, but without the conversion it hid the cause.
- Outside sources: none searched, no URLs tried. Not needed for a unit identity.
- Possibly missed: checking whether the Finnish TPO Ab assays really differ between labs (Roche about 34 vs others about 60). That would matter only if the values still disagreed after the fix, and they did not.

## 6. First change
- Add CONVERSION (with a CONFLICT flag) and raw deciles to the reference table of `showReference.py`. Add one line to the errors.md Values mismatch first check: "symmetric log10_D5 in a FRAGILE reference -> find the reference pair with a conflicting conversion and fix it; add it to --expect/--case".

## 7. After the grade
- Faster: the "Values mismatch" first check already names the right order: (1) `showReference.py` for FRAGILE, (2) the raw deciles against the siblings', (3) `showUnitRules.py` CONFLICT. If `showReference.py` printed CONVERSION and a CONFLICT flag per reference pair, one call would have found the cause. Today it takes three (`showReference.py`, `showPairs.py <concept>`, `showUnitRules.py`).
- Skipped safely: `showWarnings.py` on three search terms (only the KS and range rows mattered), `showHistory.py` and `git log -S` (no history in the repo), and a careful read of errors.md beyond the Values section. Outside evidence was rightly skipped.
- More than the case needed: little. One scenario at high confidence was right, and the skill's "one scenario is enough at high confidence" saved worktrees. Writing out ruled-out scenarios (Ignore warning, Fix unit, Remap, Overwrite) in the report is report work, not test work, and is cheap.
- What would have kept me from a wrong answer if another fix were right:
  - The most tempting wrong answer here was Ignore warning ValuesMismatch, on the background knowledge that "TPO Ab assays differ by lab". The errors.md rule "Ignore warning ... only with evidence that the difference is real ... never from background knowledge alone" blocks it. Keep that rule prominent.
  - If the CONFLICT had been absent (e.g. a wrong property rule, or a real assay difference), the guard is the raw deciles of every pair of the reference side by side. A pair whose raw values agree but whose harmonised values don't means a conversion; raw values that disagree by a non-10^n factor mean the assay or the population (then Finnish catalogue limits would be needed).
  - compareWithHead's "Fixed" plus the expected.tsv for **all** reference pairs, not only the input ones. If I had expected only the two input pairs, a fix that moved them to AGREE by breaking the third pair would have looked fine. The skill should say to put every reference pair of a FRAGILE reference in `--expect` and `--case`.
