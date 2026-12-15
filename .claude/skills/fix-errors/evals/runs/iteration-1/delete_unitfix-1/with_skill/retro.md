## 1. Time lost
- Outside evidence: I ran 3 web searches and 2 fetches for "Pt -GFReEPI". None returned a Finnish catalogue page. Results were mostly Estonian, Danish and US pages, which the skill says not to use. The HUS lab catalogue (huslab.fi/ohjekirja) redirects to a search page at diagnostiikka.hus.fi, and that page returns no results to WebFetch.
- `showPairs.py -- '^pt-gfreepi\['` returned 0 pairs. Patterns are plain substrings matched on TEST_NAME only (`_common.py:60`, `p in row["TEST_NAME"].lower()`), not regular expressions. One wasted call. Because of this, the plain `gfreepi` pattern also pulled in unrelated pairs such as `p-kreatiniinitykslab(sis.gfreepi)`.

## 2. Unclear instructions
- errors.md, MISSING: "If `unitFix.tsv` already fixes it (...), map the fixed `UNIT`." This covers only the case where a unit fix already exists. It does not cover the common opposite case: the pair needs a new unit fix pointing to a `TEST_NAME[UNIT]` that is already mapped and approved, so no `mapping.tsv` edit is needed. I worked that out from the `unitFix.tsv` row of `tableFormats.md` ("the `TEST_NAME` + `UNIT` is (otherwise the fix is unused)").
- The scenario table in errors.md says "**Fix unit** | ... | the `UNIT` changes" but does not say the pair can end `APPROVED` through an existing mapping row. It is also unclear whether that counts as a "Decision for you", since no `APPROVED` = `TRUE` is set by the scenario itself. I listed it as a decision anyway.
- SKILL.md step 4.4 says "Rerun from the step that reads the edit (4 ...), then 7". The run instructions overrode this; nothing was unclear here.
- SKILL.md step 4.2, `expected.tsv`: it does not say what values_status to expect when you are not sure (AGREE or a reference shift). I guessed AGREE.

## 3. Missing scripts
- A "which unit is this" helper. For a pair with a placeholder or missing unit, it would compare its deciles and ranges against every approved unit of the same TEST_NAME (and stem) and print the ratio per decile and `log10`. I did this by eye from the `showPairs.py` table.
- `showPairs.py` could print the existing `unitFix.tsv` rows for the same `MEASUREMENT_UNIT` across all tests (e.g. every `form` row). I grepped `unitFix.tsv` by hand to learn what `form` means.
- A safe `addRow.py <table> <cols...>` that handles the missing final newline of `unitFix.tsv` and checks the column count. I wrote it with `printf '\n...\n'`, which also adds a final newline and changes the diff of the last existing line.

## 4. Gotchas
- errors.md (MISSING): `MEASUREMENT_UNIT` = `form` is a Kanta placeholder for a result entered in a form field, not a unit. Fix the unit to the unit of an approved sibling pair whose deciles match (e.g. p-tt-inr[form->inr]); never map `form` itself.
- errors.md (MISSING): when the values match an approved `TEST_NAME[UNIT]`, a **Fix unit** row alone maps the pair. `mapping.tsv` stays unchanged, and the approval comes from the existing row.
- tableFormats.md: appending with `printf '\n<row>\n'` to `unitFix.tsv` (no final newline) leaves the file ending in a newline, so `git diff` also shows the previous last line as changed. This is harmless, but expect it in the diff.
- SKILL.md (tools): script patterns are case-insensitive substrings of TEST_NAME, not regular expressions. `^` and `\[` match nothing, and a unit cannot be part of the pattern.
- errors.md (Values): after a Fix unit to an already approved unit, `compareWithHead.py` lists the sibling pair as a side effect because its `log10_D5` moved slightly (-0.011 -> 0). This is the reference absorbing the fixed pair, and it is wanted.

## 5. Evidence
- Helped: `showPairs.py` (deciles, ranges, the existing mapping row). That alone settled the case. The `form` rows of `unitFix.tsv` explained the placeholder.
- Did not help: `showWarnings.py` and `showHistory.py`. The repo has a single "eval base" commit, so `ecfc5df` was "not found". There is no history to tell whether a unit fix row for this pair existed before and was deleted. A `git log -S 'pt-gfreepi\tform' -- DATA/2_Harmonisation/unitFix.tsv` step would be the right check in a real repo.
- Not needed: `findConcepts.py` and `hecate.py`. The concept was obvious from the sibling pairs.
- Outside sources:
  - Failed: https://huslab.fi/ohjekirja/ (301 redirect to https://diagnostiikka.hus.fi/hakusivu?search=&tabs=ebs).
  - Failed: https://diagnostiikka.hus.fi/hakusivu?search=GFReEPI&tabs=ebs (search interface only, no results).
  - Web search: returned only risteys.finngen.fi and non-Finnish pages.
  - I did not try Fimlab, Nordlab or ISLAB catalogue pages directly. outsideEvidence.md gives only their home pages, not a search URL that can be fetched.
- Missed: a direct Kuntaliitto nimikkeistö lookup for the code number of Pt -GFReEPI.

## 6. First change
- In outsideEvidence.md, give one fetchable search URL per Finnish catalogue, plus a fallback: "if no page found after 2 searches, say so and decide from the repo data". In errors.md MISSING, add the placeholder `form` rule and the "Fix unit to an already approved UNIT, no mapping edit" scenario.

## 7. After the grade
- What would have been faster: a rule in errors.md MISSING saying "a MISSING pair whose TEST_NAME has an approved unit with matching deciles: try **Fix unit** to that unit first". With that rule, `showPairs.py` plus one look at the `form` rows of `unitFix.tsv` would have decided the case in two calls.
- What I could have skipped:
  - Most of the outside search. 5 web calls produced nothing usable, and the test identity (eGFR, the same TEST_NAME as an approved pair) was never in doubt.
  - `showWarnings.py` and `showHistory.py`. Neither added anything here.
  - Both "Ruled out" scenarios still deserve one line each, but they did not need any thought.
  - A cap of about 2 searches would do when the test identity is already given by an approved sibling of the same TEST_NAME.
- Confidence: "high" was right, but it rested on the data alone. The report should say that plainly, rather than spending a paragraph on a failed outside search.
- Side effect wording: the sibling `log10_D5` shift (-0.011 -> 0) was a return to the correct state, not a new effect. `compareWithHead.py` cannot know that. The skill could say: "a small reference shift of pairs of the same concept after a pair joins its Group is expected; list it as wanted, no investigation".
- What would have kept me from a wrong answer if another scenario had been right:
  - The decile-by-decile comparison against every unit of the TEST_NAME is the key safeguard. It would have shown a factor of 10^n (a conversion, not the same unit), or a different scale (another test, so Remap or Ignore mapping).
  - Checking that the target `TEST_NAME[UNIT]` is APPROVED and itself AGREE matters too. Fixing the unit into a pair that is wrong only spreads the error.
  - The worktree test with `expected.tsv` and `compareWithHead.py` would have caught a fix that did not produce AGREE.
  - A cheap extra check, a `git log -S` of the deleted row (`unitFix.tsv` history), would have pointed straight at the old decision in a repo with history.
