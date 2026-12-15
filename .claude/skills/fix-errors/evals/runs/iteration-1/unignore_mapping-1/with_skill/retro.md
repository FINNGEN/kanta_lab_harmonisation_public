## 1. Time lost
- `showPairs.py 'u-rakkoai|aika/ed'` returned 0 pairs. The pattern is not a regex alternation, so I had to rerun it once per stem.
- `findConcepts.py duration urine` returned 90 "unspecified duration" concepts, all noise. `micturition` and `void` found the right concept at once.
- Writing the S2 rows took one extra round trip: `showUnitRules.py 4088671` printed "(29672 concepts in targetTable.tsv)" and a heading with an empty property. A concept with no `has_property` makes the script treat "" as the property and list every concept.
- Overall the run was quick: the case was settled by the `mapping.tsv` block of `showPairs.py`, which showed the sibling rows with "Patient characteristic/vital sign".

## 2. Unclear instructions
- SKILL.md: "**Ignore mapping** only when the other scenarios are unreliable ... When a scenario has high confidence, it is the suggestion and Ignore mapping is not listed at all". Also "Ignore mapping, when it is there at all, last".
  - These rules clash with a case where the repo already ignored the same concept or stem. Approving 4088671 is technically reliable (the concept is exact) but contradicts earlier decisions.
  - What I did: ranked Ignore mapping first, as the recommended scenario, and Approve second as "Not recommended". I explained why in the report. The skill should say that consistency with existing Ignore mapping rows of the same TEST_NAME or concept counts as evidence, and can make Ignore mapping the recommendation.
- errors.md NOT-APPROVED: "Scenarios: **Approve**; **Remap**; **Ignore mapping**". It does not say what to do when the row is NOT-APPROVED with an empty `ignore_mapping_reason` while its siblings have one, i.e. a lost ignore. I treated it as a lost ignore.
- For Approve on a concept with no target unit, the skill does not say that Overwrite target unit also needs a concept-context rule in `unitHarmonisation.tsv` (X -> X, 1). Without the rule the pair would end in MissingConversion. I added both rows.
- "Not compared" counts as no problem, so S2 was "Fixed: yes". There is no guidance on whether approving a pair that can never be compared (a SNOMED concept with no Group) is worth it.

## 3. Missing scripts
- `showPairs.py`: accept a regex or a `|` alternation, like the dashboard filter does.
- A "siblings" view: every `mapping.tsv` row on the same concept or stem, with its `ignore_mapping_reason`, flagging rows with an empty reason where the siblings have one. `showPairs` gives part of this, but only for the given pattern and the concept.
- A helper to write a scenario row safely (awk set column / printf append, plus the column-count check), e.g. `setRow.py mapping rakkoaika h --approved TRUE`. I wrote the awk by hand through a scratch file.
- `compareWithHead.py` could print whether the validation `.md` changed against HEAD. I checked it by hand with `git diff --stat`.

## 4. Gotchas
- errors.md (NOT-APPROVED): "A NOT-APPROVED row with an empty `ignore_mapping_reason` whose siblings (same TEST_NAME or same concept_id) are Ignore mapping is usually a lost ignore: reuse the siblings' reason."
- errors.md (MissingConversion / Overwrite target unit): "A concept with no target unit (SNOMED, not in lab2clean) needs both a `harmonisedUnitOverwrite.tsv` row and a concept-context rule `<concept_id> <UNIT> <unit> 1` in `unitHarmonisation.tsv`, or it stays MissingConversion."
- errors.md (Overwrite target unit): "A concept-context rule or overwrite also converts the IGNORE and NOT-APPROVED pairs on that concept: they show up as side effects with a new HARMONISED_UNIT and an unchanged status."
- errors.md (Not errors): "A NOT-APPROVED pair also carries a MissingConversion row in the step 4 warning table; both Approve-with-unit and Ignore mapping remove it."
- outsideEvidence.md: "Sample metadata recorded with the request (rakkoaika, aika/ed.virt, pregnancy week) has no lab-catalogue page; sample-collection instructions (näytteenotto-ohje, potilasohje) are the Finnish source."
- tableFormats.md: "`showUnitRules.py <concept_id>` on a concept with no `has_property` lists all of targetTable; read only its overwrite and rule sections."

## 5. Evidence
- Helped: the `mapping.tsv` rows block of `showPairs.py`, which settled the case (siblings with "Patient characteristic/vital sign"). Also the reason counts from `cut -f4 mapping.tsv | sort | uniq -c`.
- Did not help: `findConcepts.py duration urine` (noise), `showHistory.py` (the repo has a single base commit) and `showUnitRules.py` (it printed only the empty-property listing, see section 1).
- Outside: one WebSearch, "rakkoaika virtsanäyte laboratorio tutkimusohjekirja", gave Finnish sample-collection PDFs (hyvaep.fi, kaarina.fi, synlab.fi, nordlab.fi).
  - Honest caveat: I did not WebFetch the PDFs. The quotes in the report come from the search tool's summary, not from reading the pages.
  - No lab-catalogue page (HUSLAB, Fimlab, Nordlab) exists for rakkoaika, because it is not a test.
  - No URL failed, since none was fetched.
- Missed:
  - Fetching at least one PDF to verify the quote.
  - Checking whether the national code list (Kuntaliitto) has a code for rakkoaika. That would show whether Kanta treats it as a "test".
  - Checking the HUSLAB U -KemSeul page for how bladder time is reported.
  - `hecate.py` (I did not run it; findConcepts already had the exact concept).

## 6. First change
- In SKILL.md step 3 and errors.md NOT-APPROVED, add one rule: "Existing Ignore mapping rows of the same TEST_NAME or concept_id are evidence. When the pair matches them (often a lost ignore: empty reason, NOT-APPROVED), Ignore mapping with the same reason is the recommended scenario, ranked first." This removes the clash with "Ignore mapping ... last / not listed at all".

## 7. After the grade
- **What would have been faster:** a first check in step 1 for "NOT-APPROVED with an empty `ignore_mapping_reason`, while siblings on the same TEST_NAME or concept_id carry a reason". It would have pointed straight at a lost ignore.
  - The signal was already in the first `showPairs.py` output. A "siblings" line in that output, or one line in errors.md NOT-APPROVED, would have made it the first hypothesis instead of an inference.
- **What I could have skipped safely:**
  - Most of the concept search: `findConcepts.py duration urine`, `void`, and the 13362-9 analysis.
  - The `showUnitRules.py` call.
  - Building and running S2 in full. One worktree (S1) was enough. S2 could have been "Ruled out: contradicts the Ignore mapping of rakkoaika[] and aika/ed.virt[h] on the same concept; approving would need a new target unit for a SNOMED non-lab concept and still be Not compared". The skill's "Test the ones worth testing (usually 1-3)" pushed me toward testing a second one for completeness.
  - The web search. It confirmed that rakkoaika is sample metadata, but the repo's own sibling decisions already settled it. outsideEvidence.md says outside evidence is "**always** gathered". For a lost-ignore case, one quick search is enough, and fetching the sources was rightly not needed.
- **Confidence:** "high" for S1 was right. Evidence: the same reason on the same stem and the same concept, and an S1 run that changes only that pair.
  - It would have been worth stating the strongest check explicitly: S1 makes the pair identical to its siblings, with zero side effects. That, not the web sources, carried the confidence.
- **What would have kept me from a wrong answer if another scenario had been right:**
  1. Not trusting sibling consistency blindly. A sibling ignore can itself be wrong. If the siblings' reason did not fit the pair, e.g. the pair had a real lab concept with a LOINC Group and values that agree with its reference, the right fix would be Approve or Remap. Then the siblings should be listed as a follow-up, not copied.
  2. Still running `compareWithHead.py`, and reading the side effects and "Newly APPROVED" of the Approve scenario.
  3. The skill's "approve as many correct pairs as possible" aim, balanced by one rule: "Approve only when the concept is a lab measurement that can be compared (has a target unit and a Group, or a clear reason to add one)". Without that rule, S2 ("Fixed: yes", 61k records newly approved) could look like the better outcome to a less careful run. The metric rewards it, and "Ignore mapping ... last" in SKILL.md points the same way.
