## 1. Time lost
- Web searches (3), none useful. "U -EpiPien" has no Finnish catalogue page that a search can find. Results were mostly risteys.finngen.fi (banned) or general pages about U -Solut.
- I had to read `evaluatedHarmonisedKantaAgregatedTable.tsv` by hand (inline Python) to see `reference_range_group_*`, the `reference_range_group_n_*` counts and the full KS row. I needed them to understand why the range test fails and why u-pienep is WARNING too.
- `showWarnings.py 3030306` and `showHistory.py 'u-epipien[e6/l]'` both answered "No row matches", which cost me a moment to interpret (details in section 2).

## 2. Unclear instructions
- SKILL.md: "Every script takes the same terms: an exact pair ..., a `concept_id` or Group id". But `showWarnings.py 3030306` answered "No row matches ['3030306']". Either the script does not support a concept_id, or the message is misleading. Instead I filtered the warning tables with awk.
- `showHistory.py 'u-epipien[e6/l]'` printed "No row matches ... give an exact pair" even though I gave an exact pair. The real meaning was that the pair has no commits. The message should say "no commits for these pairs".
- errors.md, Reference ranges mismatch: "Ignoring a range warning changes only the status of that pair (ranges are not in the references of others)". This is misleading. `reference_range_group_*` is built from the other pairs' ranges, so u-epipien's [0,1] limit makes u-pienep's range test fail. What is true is that ignoring does not take the range out of the others' references. I reported u-pienep under "Left out".
- errors.md, "The problem of a pair": "unless its row of `ks_test_warning.tsv` has `ignore` = `TRUE`". Nothing says what to do when the pair's WARNING comes from both KS and the range test. "Fixed" is decided on the KS ignore alone, so ignoring KS only (S2) counts as "Fixed: yes" while an open range warning row remains. I made both flags S1 and ranked it first. That goes against the rule "fewest changes and fewest Decisions first", and I justified it in the report.
- Nothing says how to write `--expect` for a pair whose KS is ignored: does its status stay WARNING or show "(ignored)"? I guessed WARNING from the README of step 5 ("ignore keeps status as it is"), and that was right.
- settings.yaml says "under 0.5 AGREEs", but the tables show KS rounded to 1 decimal ("0.5"). I could not tell whether the KS was 0.45 or 0.54.

## 3. Missing scripts
- `showReference.py` should show the range side of the reference: the `reference_range_group_*` of the pair, which pairs feed it, and `reference_range_group_n_*`. It already shows the deciles and ranges of the reference pairs, but not the computed group range the test used.
- `showWarnings.py <concept_id>`: list the warnings of every pair of a concept or Group.
- A cross-test pattern search: the same failed-range pattern (e.g. a lab limit [0,1] against 6–10) across a family of tests. I did this with awk on `range_test_warning.tsv` for `u-*[e6/l]`.
- `compareWithHead.py` should list "open warning rows of the case pairs left after the scenario". With that, S2's leftover range row would show without running `showWarnings.py --open` in each worktree.

## 4. Gotchas
- errors.md: "A pair's values WARNING can come from KS and from the range test at once; an Ignore warning ValuesMismatch makes compareWithHead say Fixed but leaves the range row open: check `showWarnings.py --open` and set both flags when the same real difference explains both."
- errors.md: "An ignored KS keeps `harmonisation_values_status` = WARNING (it does not become AGREE); write `--expect '<pair>|APPROVED|WARNING'`."
- errors.md: "Reference ranges are a median of the other pairs' ranges: with 2–3 pairs, one lab's limit (e.g. [0,1]) makes the range test of every other pair fail; ignoring its range warning does not take it out of their reference."
- errors.md: "KS against an integer-reported reference: a pair that reports decimals (0.1) against a reference that is mostly whole numbers and 0 gets an inflated KS (around 0.5) with the same scale; compare it with a sibling that also reports decimals."
- errors.md: "Urine particle counts (U -Solut sub-tests: epithelial cells, casts, hyaline casts) have lab-specific upper limits ([0,1] at some labs, about 6–10 at others) in e6/l; a range mismatch there with deciles on the same scale is a lab-limit difference, not a unit error."
- outsideEvidence.md: "Sub-results of U -Solut (U -EpiPien, U -Lier, ...) have no catalogue pages of their own; search the panel U -Solut (or Nordlab's U -Epit, code 11121) instead, and expect no page for the sub-code."

## 5. Evidence
- Helped: `showPairs.py 3030306` (siblings, deciles, ranges, a single concept for all stems), `showReference.py` (FRAGILE, 3 pairs, the deciles of the reference), and the raw table read to see `reference_range_group`. The awk over `range_test_warning.tsv` for other `u-*[e6/l]` pairs showed the lab-limit pattern, and that decided the range ignore.
- Did not help: `findConcepts.py epithelial --system Urine` (it only confirmed the ruling out of Remap) and `showHistory.py` (no history).
- Outside sources: WebSearch for `"U -EpiPien"`, `"EpiPien" virtsa tutkimusohjekirja`, and `site:fimlab.fi "U -Solut" pienet epiteelisolut`. None of them returned a catalogue page for the code. Results were dominated by risteys.finngen.fi (not used), medlineplus and non-Finnish pages. One result was a Nordlab bulletin (nordlab.fi/wp-content/uploads/2022/04/tiedote-20220331_4.pdf) splitting U -Solut into sub-tests (U -Epit 11121, E6/l). I did not open it, so I did not cite it. No URL failed, because I opened none.
- Missed: I did not fetch the Nordlab bulletin, or a Fimlab or HUS U -Solut page, for its reference limits. A page with "pienet epiteelisolut < 1 x10E6/l" would have turned the range ignore from repo-only into sourced evidence. I also did not look up the national code number of U -EpiPien.

## 6. First change
- Make "Fixed" in `compareWithHead.py`, and the rule in errors.md "The problem of a pair", treat the range warning like the KS warning: a pair is fixed only when every finding behind its WARNING is either gone or ignored. Today ignoring the KS finding alone counts as fixed while the range warning stays open, and the ranking rule "fewest changes first" then pushes the reviewer toward an incomplete fix.

## 7. After the grade
- **What would have been faster:** a short "real difference" triage at the top of "Values mismatch" in errors.md. It would say: pair already APPROVED, concept shared by all siblings, same conversion as the siblings, deciles on the same scale (no `log10_D5` near a whole number or a molar mass), and a FRAGILE reference made of other labs' pairs. Then it is a real difference candidate: go straight to Ignore warning and test one scenario. The data that decided my case all came from the first `showPairs.py 3030306` plus `showReference.py`, about 3 commands. Everything after that confirmed what they already showed.
- **What I could have skipped safely:**
  - `findConcepts.py` (Remap was never plausible: every stem of the analyte is on one concept);
  - `showHistory.py`;
  - the 3 web searches. The skill already says outside evidence is needed for an Ignore warning only "with evidence that the difference is real (a Finnish source, or a comparison the data supports)", and the data comparison (a decimal-reporting sibling u-pien.ep AGREEs) was enough. One targeted search would have done.
  - S2 (KS only) as a tested scenario. By construction it is S1 minus one flag, with no side effects possible from a step 5 ignore, so it could have been listed as an alternative without its own worktree and rerun.
- **Confidence / evidence beyond the need:** "high" was right for S1. The ranges analysis (reading `reference_range_group_*` by hand, the cross-test awk) was more than the KS case strictly needed. It was only needed because the pair's WARNING also came from the range test, and the skill does not say whether the range finding is part of the case.
- **What kept me from a wrong answer, and what the skill should say explicitly:**
  - the raw deciles matched the siblings in scale, so Fix unit / Fix conversion would only have moved the values away from a correct state;
  - every sibling stem is on 3030306 with factor 1, so a Remap or a concept rule would have broken the consensus;
  - the reference had 3 pairs (FRAGILE), with one dominant lab reporting whole numbers.

  A rule worth adding to errors.md: "Never change a unit, conversion or concept to make a KS/range warning go away when the raw deciles are on the same scale as the siblings and the conversion equals theirs; with a FRAGILE reference of other labs, a KS around the threshold with no `log10_D5` shift is a real difference: Ignore warning (or report)."
- **One risk the skill could flag:** the range test failing by about a factor 10 (limit 1 against about 10) looks exactly like a 10^n unit error. Only the deciles disprove it. errors.md says "ranges off by a factor, usually with a values mismatch: ... never ignore the range warning then", and that could push an agent to a wrong ×10 conversion. Add: "unless the deciles are on the same scale as the siblings: then the factor is in the lab limits, not the unit."
