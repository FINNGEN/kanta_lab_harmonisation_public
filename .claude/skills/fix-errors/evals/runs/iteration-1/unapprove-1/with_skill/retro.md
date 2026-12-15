## 1. Time lost
- Outside evidence was most of the lost time: two web searches and two fetches, and none reached a Finnish catalogue page for E -RDW. The HUSLAB ohjekirja search URL redirects (301) to `https://diagnostiikka.hus.fi/hakusivu?search=&tabs=ebs`. I guessed the Nordlab search URL `https://www.nordlab.fi/tutkimusohjekirja/?s=RDW` and got a 404.
- A small one: `cat -A` does not exist on macOS (BSD cat), so my first look at the tabs in mapping.tsv failed. I used `git diff` instead.
- The pipeline (steps 4 and 5) and `compareWithHead.py` ran quickly and cleanly. No time lost there.

## 2. Unclear instructions
- errors.md, NOT-APPROVED: "Scenarios: **Approve**; **Remap**; **Ignore mapping**." It does not say what decides Approve against Remap. The checks I made myself:
  - the siblings on the same concept;
  - the other units of the same `TEST_NAME` (here `[]` was already APPROVED);
  - the deciles and ranges against the reference of the concept;
  - the specimen check.
  A short checklist there would make the case faster and more uniform.
- SKILL.md step 4.2 says to write `expected.tsv` before the run. For a NOT-APPROVED pair on a concept with no Group, I could not tell whether to expect "AGREE" or "Not compared". errors.md (SpecimenMismatch) says "the new concept may have no Group (the pair becomes "Not compared")". Here the pair was still compared against a `concept_id` reference (7 pairs), and the result was AGREE. I guessed AGREE because showPairs printed "reference: concept_id (7)" for the siblings.
- SKILL.md step 3: "Test the ones worth testing (usually 1-3)." The same step also says "When a scenario has high confidence, it is the suggestion and Ignore mapping is not listed at all." It does not say whether a Remap to an equivalent concept (788-0) must also be tested. I ruled it out without testing it and said why.
- The report template's "Side by side" line and the "Show the pairs in the dashboard" section have no wording for when step 7 is skipped. I wrote "not built (step 7 skipped per instructions)".

## 3. Missing scripts
- An "apply a mapping.tsv change" helper, e.g. `setMapping.py <TEST_NAME> <UNIT> --approved TRUE [--concept ID] [--ignore-reason ...]`. I wrote the awk one-liner from tableFormats.md by hand, copied the file through the scratchpad, then ran the column check. It is the most common edit and easy to get wrong.
- A worktree setup helper (`newScenario.sh S1 'pair<TAB>status<TAB>values'`) that runs `git worktree add` and writes `expected.tsv`. A minor one.
- A `rerun.sh <worktree> [--from 4] [--skip 7]` that runs the steps, reports the exit codes, and diffs `harmonisationTable.validation.md` against HEAD. I checked the validation by hand with grep and `git diff --stat`.

## 4. Gotchas
- errors.md (NOT-APPROVED): "A NOT-APPROVED pair whose concept already holds approved siblings of the same stem (and whose other units of the same `TEST_NAME` are APPROVED) is usually just an unflipped `APPROVED` flag: check the deciles against the concept reference and Approve."
- errors.md (Mapping): "A concept with no Group is still compared against a `concept_id` reference (the approved pairs of the concept); the pair is "Not compared" only when that reference has no pairs."
- errors.md (NOT-APPROVED): "Same component, two LOINC concepts (e.g. RDW 30385-9 / 3002385 and 788-0 / 3019897 by Automated count): keep the pair on the concept that holds most of its siblings; do not remap without evidence of a different method."
- tableFormats.md: "On macOS use `cat -vet` or `git diff`, not `cat -A`, to see the tabs; awk edits must be checked with `git diff` of the table (one changed line expected)."
- outsideEvidence.md: "HUSLAB's old ohjekirja (`huslab.fi/ohjekirja/...`) redirects to `https://diagnostiikka.hus.fi/hakusivu`; that search page is script-driven and not readable by fetch."

## 5. Evidence
- What helped:
  - `showPairs.py -- e-punasolujenkokojakauma` gave the pair, the unitless sibling on the same concept, the deciles and the ranges.
  - `showPairs.py 3002385 --min-n 1000` gave the siblings with AGREE and their deciles. Together these settled the case.
  - `findConcepts.py DistWidth` gave the alternative concept 788-0.
  - `compareWithHead.py` confirmed the result and showed no side effects.
- What did not help:
  - `findConcepts.py erythrocyte distribution` returned 0 concepts. The LOINC name uses `[DistWidth]`, so the words did not match.
  - `showWarnings.py` and `showHistory.py` were empty. That is expected for a plain NOT-APPROVED pair, but they cost little.
  - The web searches returned mostly non-Finnish pages (Wikipedia, Cleveland Clinic, Karolinska, sundhed.dk). I could not use them under outsideEvidence.md.
- Finnish sources:
  - Worked (weak): risteys.finngen.fi/lab-tests/3019897, which is FinnGen-derived, not a lab catalogue, and kantesti.net/fi, which is not a lab.
  - Failed: `https://huslab.fi/ohjekirja/hakutulos.html?haku=RDW` (301 to a script-driven search page) and `https://www.nordlab.fi/tutkimusohjekirja/?s=RDW` (404, a guessed URL).
  - Not tried: Fimlab, ISLAB, Tyks, and the Kuntaliitto nimikkeistö PDF. That PDF is probably the best source for the official name and code of "E -RDW" (or of B -PVK, whose components include RDW).
- Missed: I did not look up the national code number for E -RDW. With it, a search would likely have hit a catalogue page directly. I also did not use `hecate.py`, which was not needed here.

## 6. First change
- Add working deep-link search patterns per Finnish catalogue to outsideEvidence.md: the HUS diagnostiikka URL, the Fimlab and Nordlab test page URL forms, and the Kuntaliitto nimikkeistö PDF with "search the code number first". Also add one fallback line: "if no catalogue page is reachable after these, stop searching and say so". Outside evidence was the only step where time was lost and no usable Finnish source was found.

## 7. After the grade
- **What would have been faster.** A "fast path" in errors.md under NOT-APPROVED would have settled this case after the first `showPairs.py` call and one `compareWithHead.py`:
  - if the pair's concept already has approved siblings that AGREE,
  - and the pair's deciles and ranges sit inside theirs,
  - and the specimen is OK,
  - and the other units of the same `TEST_NAME` are APPROVED on the same concept,
  - then test Approve first.
  The evidence for Approve was all in one `showPairs.py` call (the pair plus `e-punasolujenkokojakauma[]` APPROVED on the same concept) plus `showPairs.py 3002385`.
- **What I could have skipped safely:**
  - The second web search and both fetches. One search was enough to see that no catalogue page was reachable. The data alone fixed the concept and the unit.
  - `findConcepts.py erythrocyte distribution`, a failed word search.
  - `showWarnings.py` and `showHistory.py` gave nothing. They cost little, and I would keep them as cheap checks.
- **What was more than the case needed.** The confidence was right ("high"), but I hedged it with the long "no Finnish source" note. Once a dry run confirms AGREE against 7 approved sibling pairs, the missing catalogue page does not lower the confidence of an Approve. outsideEvidence.md could say: for an Approve where the concept and unit match approved siblings and the values AGREE, one search is enough, and a failed search does not lower the confidence.
- **What would keep me from a wrong answer if the fix were Remap or Ignore mapping:**
  - Always run the Approve dry run and read KS, `log10_D5` and `range_match`. A DISAGREE or a shift would have flagged a Remap. That step is already in the skill ("approving makes the pair compared; it may show a values problem") and is the main safety net.
  - Compare the pair's deciles with those of the other candidate concepts. For RDW, a values-only check cannot tell 30385-9 from 788-0, since both are RDW-CV in %. There, the deciding evidence would have to be the method in a Finnish catalogue page, so the outside search should be pressed harder exactly when two concepts fit the values equally well.
  - Check the deciles for a different quantity under the same name: RDW-SD in fL (values about 40-50), or a count in place of a fraction. A different quantity points to Remap or Fix unit, not Approve.
  - Ignore mapping: check whether the name is a panel, a POCT or derived test (`,vieritutkimus`), or an "osatutkimus". None applied here. A one-line hint in errors.md under NOT-APPROVED listing these name markers would help.
  - A commit history showing an earlier deliberate un-approval (`showHistory.py`) would have been a strong signal against Approve. It was empty here. The skill could state this as a rule: "if a commit set APPROVED = FALSE on purpose, read its body before approving".
