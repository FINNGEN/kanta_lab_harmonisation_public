## 1. Time lost
- `showPairs.py`, `showWarnings.py` and `showHistory.py` with `'^mono\['` and with `-- '-mono\['` all returned 0 pairs. The patterns are plain substrings of TEST_NAME (`any(p in row["TEST_NAME"].lower() ...)` in `_common.py`), not regexes, and they never match the unit part. I only found this out by reading `_common.py`.
- A MISSING pair has no row in `harmonisationTable.tsv`, because step 4 builds its rows only from `mapping.tsv`. I went looking in step 4, then grepped the step 1 summaries, then read `buildHarmonisationTable.R`, before I found the pair in the step 5 table `evaluatedHarmonisedKantaAgregatedTable.tsv`.
- About 5 web searches and fetches gave no Finnish catalogue page. HUS diagnostiikka's search is rendered by JavaScript, so it came back empty.

## 2. Unclear instructions
- SKILL.md tool table: "`scripts/showPairs.py <pattern|concept_id>`". It does not say the pattern is a plain substring of TEST_NAME only, so `mono` matches about 40 names and `[unit]` or `^` do nothing. I used `awk -F'\t' '$3=="mono"'` on the step 5 table instead.
- Step 4.4 says "Rerun from the step that reads the edit (4 ...), then 7", and `tableFormats.md` says "then 5 and 7". SKILL.md never names step 5 in that line. I followed tableFormats (4 then 5) and skipped 7 because the caller told me to.
- errors.md, MISSING: "Scenarios: **Map** ...". It does not say whether a single obvious target is enough, or whether alternative concepts should be tested anyway. I tested only S1, citing "When a scenario has high confidence, it is the suggestion".
- The report template has a "Side by side: file://<repo>/.worktrees/compare.html" line, but nothing covers the case where step 7 is skipped. I wrote "(not built)".

## 3. Missing scripts
- A lookup of an exact pair or a regex across the step 5 table, MISSING rows included: `showPairs.py --exact 'mono[e9/l]'` or a `/regex/` form. I used awk.
- The siblings of the same unit: every `mapping.tsv` row whose TEST_NAME contains the stem, grouped by UNIT -> concept_id. That is the key evidence for a Map, and I read it from a raw grep.
- `compareWithHead.py` worked well as it is.

## 4. Gotchas
- errors.md (MISSING): "A MISSING pair is not in `harmonisationTable.tsv` (step 4 starts from `mapping.tsv`); its row, with n, ranges and deciles, is only in step 5 `evaluatedHarmonisedKantaAgregatedTable.tsv`."
- SKILL.md/tableFormats.md: "Patterns of the scripts are case-insensitive substrings of TEST_NAME only; no regex and no unit; `mono` also matches `b-mono`, `monosyytit`, `-mono`, ..."
- errors.md (MISSING): "A TEST_NAME without a specimen prefix (e.g. `mono`) is 'not checked' for specimen; take the system from its approved siblings of the other units (mono[%] -> Blood) and the values."
- errors.md (MISSING): "Mapping a pair into a Group adds it to the Group's reference: the log10_D5 of the other pairs moves slightly (e.g. -0.008 -> -0.022); that is a wanted side effect, not a change to narrow."
- outsideEvidence.md: "HUS Diagnostiikkakeskus (huslab.fi/ohjekirja redirects to diagnostiikka.hus.fi/hakusivu) is rendered by JavaScript; WebFetch gets no tests from it."
- outsideEvidence.md: "Do not cite risteys.finngen.fi lab-test pages as evidence: they are produced by this harmonisation (circular)."
- outsideEvidence.md: "Web searches for Finnish lab codes mostly return Estonian/Swedish pages (B-Mono#, B-Diff); filter them out or add `site:` filters for Finnish labs."

## 5. Evidence
- Helped: the step 5 row (deciles 0.38-1.0, ranges 0.2-0.9), the `mapping.tsv` siblings (every `*mono*[e9/l]` row -> 3001604), `showPairs.py 3001604` (the sibling deciles and ranges) and `compareWithHead.py`.
- Did not help: `showWarnings.py` and `showHistory.py` (empty for a MISSING pair, and also because of the pattern problem), and the generic web searches.
- Outside sources: none worked for the lab code itself. The Kuntaliitto 2021 guide PDF came up in a search, but I did not open it; the search summary only placed B -PVK in the blood-count naming. huslab.fi/ohjekirja/?q= returned a 301 to diagnostiikka.hus.fi/hakusivu, which was empty. I did not try the Fimlab, Nordlab or ISLAB catalogues directly, which I may have missed. Their direct test-page URL patterns would help.
- Missed: I did not run `findConcepts.py monocytes --property "Number Concentration"` to rule out other count concepts formally (for example a Leukocyte system). Because of the sibling consensus I judged it unnecessary.

## 6. First change
- Make the scripts' pair selection accept an exact pair `TEST_NAME[UNIT]` and an anchored regex, and make sure MISSING pairs (only in the step 5 table) are shown; I did not check whether `showPairs.py mono` already lists them. Also add a "same stem, mapping by unit" section to `showPairs.py`. This removes most of the time I lost and gives the main evidence for every MISSING case.

## 7. After the grade
- Faster: the deciding evidence was two reads, the step 5 row of the pair and the `mapping.tsv` rows of the same stem by unit. A MISSING recipe in errors.md would have taken me there in about 3 calls instead of about 10: "read the step 5 row; list the stem's mappings by unit; if the unit's siblings agree on one concept and the deciles match, Map to it; test it." So would an exact-pair lookup in `showPairs.py`.
- Safely skipped: reading `buildHarmonisationTable.R` and `_common.py` (a doc line covers both), grepping the step 1 summaries, and most of the web searches. For a stem with 25 sibling mappings on one concept and values identical to theirs, one targeted Finnish catalogue attempt was enough. The skill says "Outside evidence is always gathered", so the rule could allow a short attempt plus "no Finnish source found" when the repo consensus is strong.
- More than needed: `showWarnings.py` and `showHistory.py` for a pair that has no mapping row. The "high" confidence was justified. In hindsight the side-effects paragraph over-explained a reference shift that only existed relative to the broken HEAD. The skill could say: "a small reference shift in the pair's own Group when a pair joins it is expected; note it in one line."
- What would have kept me from a wrong answer if another scenario had been right:
  - the deciles and ranges, checked against the unit and against the candidate concept's target unit (a factor of 10^n or a fraction would point to Fix unit);
  - the specimen prefix, or for an unprefixed name its siblings, checked against `has_system`;
  - the KS / log10_D5 / range_match of the tested worktree: a DISAGREE or a WARNING after the Map is the signal to rethink.
  The one gap: `showHistory.py` cannot see a deleted row, and here HEAD had no history. A check like "was this pair ever in `mapping.tsv`" (`git log -S 'mono\te9/l'` on `mapping.tsv`) would show an earlier decision, such as an earlier Ignore mapping, that a plain Map would silently reverse. I would add it to the MISSING evidence.
