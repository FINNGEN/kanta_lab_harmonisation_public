## 1. Time lost
- `showPairs.py leukosyytit` matched 184 pairs: the pattern matches any `TEST_NAME` that contains the word, so the output (44 KB) was cut off. `showPairs.py '^leukosyytit\['` matched 0 pairs, because patterns are lowercase substrings of `TEST_NAME` (`any(p in row["TEST_NAME"].lower() ...)` in `_common.py`), not regular expressions or pair labels. I had to read `_common.py`, then switch to concept ids (`showPairs.py 3010813 3018095`) and to `awk -F'\t' '$2=="leukosyytit"'` on `harmonisationTable.tsv` and the warning tables.
- `showWarnings.py` and `showHistory.py` have the same problem. I read the warning tables with awk instead.
- Three web searches returned no Finnish catalogue page. Most results were Swedish, Danish or Estonian.

## 2. Unclear instructions
- "Scripts run from the root of the repo ... Put `--` before a pattern that starts with `-`." It does not say that a pattern is a substring of `TEST_NAME` with no exact match and no regex, while the case input is given as pairs (`TEST_NAME[UNIT]`). I used concept ids and awk instead.
- Step 4.4: "check each exits with 0 and the validation has no new ERROR or WARNING". There is no tool for this, and step 5 has no `*.validation.md` (my glob failed). I diffed `grep -E "ERROR|WARNING"` of `harmonisationTable.validation.md` between `HEAD` and the worktree by hand.
- "Every `APPROVED` = `TRUE`, Ignore warning and Ignore mapping it sets is listed under Decisions for you." It is unclear what to list when the `mapping.tsv` rows are already `TRUE` and only the warning blocks the pairs. I listed the Ignore warning and added a note that no new `APPROVED` = `TRUE` is set.
- `expected.tsv`: SKILL.md does not say that `values_status` is matched as a prefix (`startswith` in `compareWithHead.py`). I read the script to learn that `No value` is enough.
- Step 1, "Read the earlier changes of the pairs ... was this decided before?" It does not say what to do when the warning row is `FALSE` but similar warnings are `TRUE`. I used the `TRUE` rows of the same table (`albumiini`, `kreatiniini`) as precedent, because that was the only history available.

## 3. Missing scripts
- An exact selector for every script: `TEST_NAME[UNIT]` pairs and/or `--exact` / `--regex`.
- `setIgnore.py <warning table> <key...>`: flip `ignore` `FALSE` -> `TRUE` on one row and show the diff. I did it with awk plus a copy back.
- `checkValidation.py`: the ERROR/WARNING lines of the validation files, worktree against `HEAD`.
- A one-call worktree setup: `git worktree add` plus an `expected.tsv` stub.

## 4. Gotchas
- errors.md (SharedProperty): "A prefix-less `TEST_NAME` (e.g. `leukosyytit`, `albumiini`, `kreatiniini`) is often used for two specimens, told apart by the unit (e9/l blood vs e6/l urine): compare the deciles and ranges of each unit with the prefixed siblings (`showPairs.py <concept_id>`); when each matches, Ignore warning SharedProperty."
- errors.md (SharedProperty): "Look for precedent in the `TRUE` rows of `testname_property_shared_warning.tsv` (`awk -F'\t' '$4==\"TRUE\"'`)."
- errors.md (Ignore warning, any step 4 label): "Accepting a pair that was blocked adds it to its Group reference: expect small `log10_D5` shifts in the large sibling pairs (e.g. b-leuk[e9/l] 0.003 -> 0.013); this is a wanted side effect."
- tableFormats.md: "An `ignore` = `TRUE` set in a step 4 `_warning.tsv` survives the rerun of step 4 (the step keeps the flag of an existing key)."
- tableFormats.md: "Only step 4 writes a `*.validation.md` (`harmonisationTable.validation.md`); step 5 writes none."
- SKILL.md (tools table): "Patterns are lowercase substrings of `TEST_NAME`, not regex: `leukosyytit` matches 184 names; use concept ids to narrow."
- outsideEvidence.md: "A prefix-less Kanta name has no catalogue page; search the prefixed codes (`B -Leuk`, `U -Leuk`) and the Finnish lab sites directly (`site:huslab.fi`, `site:fimlab.fi`); general web search returns mostly Nordic non-Finnish labs."

## 5. Evidence
- Helped: `showPairs.py` by concept id (the deciles and ranges of the prefixed siblings decided the case); the `TRUE` precedents in the SharedProperty warning table; `compareWithHead.py`.
- Did not help: `showHistory.py` (this repo has a single commit); the substring searches of `showPairs.py`, `showWarnings.py` and `showHistory.py`.
- Outside sources: three `WebSearch` queries ("U -Leuk leukosyytit virtsasta tutkimusohjekirja viitearvo E6/l", "B -Leuk ... 3,4-8,2 E9/l", "huslab ohjekirja \"B -Leuk\" leukosyytit") returned no HUSLAB, Fimlab, Nordlab, ISLAB or Tyks catalogue page. The results were mostly sundhed.dk, karolinska.se, kliinikum.ee and 1177.se, which are not usable. The only Finnish hits were mehilainen.fi (basic blood count, B -Leuk) and a core.ac.uk PDF (urine tests). I cited both from the search snippets without opening them, which is weak.
- Missed: I did not fetch the catalogue pages directly (huslab.fi Ohjekirja, fimlab.fi Tutkimusohjekirja, the B -Leuk / U -Leuk entries). I did not check the Kuntaliitto Laboratoriotutkimusnimikkeistö for `leukosyytit`, and I did not run `showReference.py`. None of these would likely have changed the decision, but the outside evidence is thin.

## 6. First change
- Let every script take the case pairs exactly, as `TEST_NAME[UNIT]` or an anchored regex (in `_common.py` `matchesPair`), and say so in the SKILL.md tools table. Every case starts with pairs, and the substring match was the main loss of time and output.

## 7. After the grade
- **Faster:** the strongest clue was in the data: both `mapping.tsv` rows were already `APPROVED` = `TRUE`, and only the warning blocked them. A rule in errors.md (SharedProperty) such as "When every pair of the warning is already `APPROVED` = `TRUE` in `mapping.tsv`, the mapping was reviewed: test Ignore warning first" would have taken me straight to S1. An exact pair selector (round 1, section 6) would have saved the 184-pair detour.
- **Skipped safely:** the three web searches added nothing to a decision that rested on units, deciles and ranges. `showHistory.py` gives nothing in a one-commit repo. When the pairs are already approved and the deciles match the prefixed siblings, a single targeted catalogue check (B -Leuk / U -Leuk on huslab.fi or fimlab.fi) is enough.
- **More than needed or wrong:** citing mehilainen.fi and core.ac.uk from search snippets, without opening them, was wrong. core.ac.uk is not a Finnish source even if the PDF is Finnish. outsideEvidence.md should say: "Cite only pages you opened (WebFetch), on the domains of the list; when none opens, write 'no Finnish source found' and rate confidence on the repo data." Confidence "high" was right, but it should have been stated as based on the repo data, not on the sources.
- **Side effect wording:** I called the b-leuk `log10_D5` shift a side effect. It was a return to the correct state. compareWithHead compares against the broken `HEAD`, so a side effect is not always unwanted. errors.md could note: "a small shift in the reference siblings after an Ignore warning is a return to the earlier reference, not a new problem".
- **What would have kept me from a wrong answer if another scenario was right:**
  - the per-unit decile and range comparison against the prefixed siblings, which would show a Remap (e.g. e6/l values that look like blood) or a Fix unit (a 10^3 shift with the same shape);
  - testing more than one scenario when the evidence is less clear-cut. A Remap worktree would have shown new problems against the Group, and the "Fixed" rule would catch them;
  - reading the precedents in the warning table, while checking that they are comparable rather than copying them. `s-igd`, the other open SharedProperty row, is likely a real wrong mapping, so precedent alone is not enough.
