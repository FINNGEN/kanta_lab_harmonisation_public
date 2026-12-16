## 1. Time lost
- My first `showPairs.py 'u-ph[]'` left out the dot by mistake. It returned the APPROVED pair u-ph[], which made the request look wrong until I reran with `/^u-ph/`. This was my error, but nothing warns about a near-miss: there was no "did you mean u-ph.[]".
- `showWarnings.py 'u-ph.[]'` and `showHistory.py 'u-ph.[]'` both printed "No row matches ['u-ph.[]']. A plain term is a part of TEST_NAME ... give an exact pair". I had given an exact pair. The pair simply has no warning or history rows, so for a moment I thought the term syntax was wrong.
- One web search for "U -pH" returned nothing Finnish that was worth opening.

## 2. Unclear instructions
- errors.md, MISSING, Pitfalls: "two concepts that differ only in the method can both have approved pairs ... take the one most siblings of the same stem use". Read literally, the stem u-ph points to 3015736 (u-ph[], u-ph-huu, most records). But the same TEST_NAME already had `u-ph.	ph	3022621`, and mapping to 3015736 gives ERROR:SharedProperty. I followed the same TEST_NAME's other unit instead and tested both. The rule needs an order: same TEST_NAME (other units) first, then stem siblings.
- errors.md, MISSING, First check: "When the `TEST_NAME` has an approved unit whose deciles match, **Fix unit** to that unit ... `mapping.tsv` needs no edit." Here the approved unit `ph` has no Kanta records, so there are no deciles to match. The empty unit is also an accepted unit for pH in this repo. It is unclear whether Fix unit or Map is preferred when the empty unit is a valid unit for the property. I chose Map with the empty UNIT, following the repo convention (u-ph[], u-ph-o[] ...), and listed Fix unit as equivalent.
- SKILL.md: "Outside evidence ... Usually one or two targeted searches". I did not read references/outsideEvidence.md before searching (my omission). SKILL.md could name the first catalogues to try for a lab code.

## 3. Missing scripts
- Nothing heavy was done by hand. I ran `grep -n 'u-ph\.' DATA/2_Harmonisation/*.tsv` and an `awk` over mapping.tsv for the two concepts. showPairs already gives most of this, but "mapping.tsv rows of these TEST_NAMEs or concepts" only showed the concept of the case pair's TEST_NAME, not every row of the competing concept 3015736.
- showPairs on a MISSING pair could list "mapping.tsv rows of the same TEST_NAME with other units" with an explicit warning: "mapping to another concept with the same has_property will raise SharedProperty".

## 4. Gotchas
- errors.md (MISSING): "When the same TEST_NAME already has a mapping.tsv row for another unit, map the new unit to the same concept: another concept with the same has_property raises ERROR:SharedProperty."
- errors.md (MISSING): "For pH (and other unitless properties) the empty UNIT is a valid mapped unit (e.g. u-ph[] -> 3015736); map `TEST_NAME[]` directly rather than adding a unitFix to `ph`."
- errors.md (MISSING): "A trailing '.' is part of the TEST_NAME (u-ph. is not u-ph); its stem siblings in showPairs are only the names with the dot."
- tableFormats.md: "A mapping.tsv row can exist for a pair with no Kanta records (e.g. u-ph.[ph]); it still counts for SharedProperty and as the TEST_NAME's precedent."
- SKILL.md (scripts): "showWarnings.py / showHistory.py print 'No row matches' when an exact pair has no rows; for a MISSING pair this is normal, not a bad term."

## 5. Evidence
- Helped: showPairs `/^u-ph/` (deciles and both concepts side by side), the mapping.tsv rows of u-ph., and the test itself (S2 showing SharedProperty settled the choice).
- Did not help: the web search (Finnish strip screening sheet on peda.net, Swedish Karolinska and Region Värmland pages). I opened none of them and cited none. Deciles did not help either: the 0.5-step distributions are the same for both concepts.
- Missed: I did not try the Finnish national lab code list (Kuntaliitto/THL "Laboratoriotutkimusnimikkeistö") or HUSLAB / Fimlab / Tykslab catalogues for "U -pH" against strip methods. That could have said whether U -pH is measured by strip, which would justify 3022621 on method grounds rather than only by consistency.
- No URLs failed. I did not fetch any.

## 6. First change
- Add to errors.md MISSING a precedence rule: "First, the concept of the same TEST_NAME's other units (another concept with the same has_property raises SharedProperty); then the concept most stem siblings use." Have showPairs print that existing row prominently for a MISSING pair.

## 7. After the grade
- **Faster:** the deciding fact was one line of showPairs on the exact pair: "mapping.tsv rows of these TEST_NAMEs", which showed `u-ph.	ph	3022621	TRUE`. Had the MISSING rule in errors.md said "if the same TEST_NAME has a row for another unit, Map to that concept (one scenario, high confidence)", I would have gone straight there. I would have skipped the `/^u-ph/` sweep, the grep/awk and the web search.
- **Could have skipped safely:** the web search. It could not decide a choice between two method variants that are in the same Group with the same unit and identical deciles. SKILL.md already says "one scenario is enough at high confidence", and testing S2 was more than the case needed. In my case it was useful only as a demonstration of the SharedProperty trap. A rule that predicts SharedProperty (same TEST_NAME, same has_property, other concept) would make S2 a "Ruled out" line without a worktree.
- **Confidence / evidence:** "high" was right, but it rested on precedent and the test, not on the method. The paragraph on the deciles and the Group could be one line ("values cannot tell the concepts apart; same Group, same unit").
- **If the right fix had been the other concept** (e.g. u-ph.[ph] itself wrongly on 3022621): the consistency rule would have carried the error forward. What would have caught it: (a) treat the same-TEST_NAME row as a precedent to check, not as ground truth. errors.md already says "a precedent can itself be wrong"; that check should be concrete here: does the precedent row have Kanta records and an AGREE values status? u-ph.[ph] has no records, so it was never value-checked. (b) Outside evidence on the method: a Finnish catalogue page saying whether U -pH is a strip or a meter measurement. That is the only evidence that tells the two concepts apart. (c) If the evidence pointed to 3015736, the scenario must move both rows of the TEST_NAME together (u-ph.[] and u-ph.[ph]) to avoid SharedProperty, and list the change of the existing approved row under Decisions for you. S2 as I tested it (one row only) could never have passed, so a wrong-way precedent would have looked "confirmed" by a test that was biased by construction.
