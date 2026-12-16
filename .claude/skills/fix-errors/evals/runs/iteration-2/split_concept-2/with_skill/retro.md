## 1. Time lost
- `showPairs.py 'e-kokojakauma[%]'` gave empty "Same stem, mapping by unit" and "Approved pairs per concept" sections. The siblings are named `e-erytrosyytit,kokojakauma`, `e-punasolujenkokojakauma`, `e-rdw`, so they share no stem with `e-kokojakauma`. I had to `grep -i -E 'rdw|kokojak' mapping.tsv` by hand to find the two RDW concepts, then run `showPairs.py 3002385 3019897`.
- `findConcepts.py erythrocyte distribution width` returned 0 concepts, because the concept names say `[DistWidth]`, not "distribution width".
- `setRow.py mapping --key ... --set concept_id=3002385 APPROVED=TRUE` failed with "matches 0 rows ... not 1". A new row needs `--add`, and `setRow.py -h` has no help text, so I had to guess the flag.
- Two web searches gave no Finnish catalogue page (only general pages and risteys, which is excluded).

## 2. Unclear instructions
- SKILL.md step 4.2 gives only the `--set` example: "`setRow.py mapping --key TEST_NAME=p-inr UNIT=inr --set concept_id=3022217 APPROVED=TRUE`". For a MISSING pair (Map), the row does not exist yet. I used `--add concept_id=... APPROVED=TRUE` instead. Add a Map example.
- The template's "Decisions for you: ... each choice between concepts or between equivalent scenarios" left it unclear whether the concept choice counts in the Summary number. I counted it (2: the approval and the 3002385-vs-3019897 choice).
- errors.md MISSING, "First check: how the same stem is mapped". It does not say what to do when the stem matches nothing, which is common because Kanta names are free text. I searched by synonyms (rdw, kokojakauma) by hand.

## 3. Missing scripts
- A synonym / substring search over `mapping.tsv` TEST_NAMEs with the pair's concept and status, e.g. `showPairs.py --like kokojak|rdw` that matches anywhere in the name and groups the matches by concept. I did this with grep.
- `findConcepts.py` should also match LOINC short tokens (`DistWidth`, `MCnc`) or map common words to them ("distribution width" -> DistWidth).
- Help text in `setRow.py -h` for `--set`, `--add` and `--delete`.

## 4. Gotchas
- errors.md (MISSING): "The stem of a Kanta name often matches no sibling (e-kokojakauma vs e-erytrosyytit,kokojakauma, e-rdw): search mapping.tsv for parts of the name and their synonyms (kokojakauma = RDW) before concluding there are no siblings."
- errors.md (MISSING): "RDW is split over 3002385 (plain, about 15 pairs, 7.65 M records, most kokojakauma names) and 3019897 (by Automated count, 9 pairs, 0.02 M records); with no common Group, each concept is its own reference. Map new e- RDW pairs to 3002385."
- tableFormats.md: "setRow.py: `--set` changes an existing row; a new row (Map) needs `--add col=value ...`."
- tableFormats.md / findConcepts: "Concept names use LOINC short property tokens in brackets ([DistWidth], [Mass/volume]): search with those words, not plain English."

## 5. Evidence
- Did not help: the two web searches (`"E -Kokojakauma" OR "E-RDW" punasolujen kokojakauma laboratorio ohjekirja`, `"E -RDW" punasolujen kokojakauma tutkimusohjekirja`). They returned medlineplus, Wikipedia, kantesti.net, karolinska.se and skane.se (not Finnish catalogues) and risteys.finngen.fi (excluded). No pages were opened, so none are cited. `showWarnings.py` and `showHistory.py` gave nothing for a MISSING pair (expected, but noisy).
- Helped: `showPairs.py 3002385 3019897` (siblings per concept, deciles, ranges) and the test (`compareWithHead.py`: AGREE, KS 0.1, D5 -0.009).
- Missed: the national code list (Kuntaliitto) number for E -RDW, which would be the most precise search term. outsideEvidence.md does not say where to look it up. I did not try a specific lab catalogue (HUSLAB, Fimlab, TYKSLAB) by site search.

## 6. First change
- Make `showPairs.py` find siblings for a MISSING pair beyond the exact stem: substring and synonym matches on the TEST_NAME (or a `--like` option), grouped by concept with records. Today the main first check in errors.md for MISSING ("how the same stem is mapped") gives nothing when the names differ, which is the usual case for Kanta free-text names.

## 7. After the grade
- **Faster:** the pitfall in errors.md MISSING ("two concepts that differ only in the method can both have approved pairs (e.g. RDW 3002385 and 3019897 ...): take the one most siblings of the same stem use") decided the case once I had found the siblings. What was slow was finding them. A `showPairs.py` sibling search by name parts or synonyms (kokojakauma / rdw / punasolu), grouped by concept with records, would have shown the split and the majority in one call. That is the change that saves the most time.
- **Could have been skipped safely:** both web searches. outsideEvidence.md already says to search when "the method (two concepts that differ only in the method)" is at stake, but a Finnish page would not have told 3002385 from 3019897: labs never say "by Automated count", and all RDW is automated. When the two candidates differ only in a LOINC method that every Finnish lab uses, the search cannot change the answer. Add that to the "Not needed" list. `showWarnings.py` and `showHistory.py` on a pair with no rows could also be skipped: `git log -S` already covers a lost row.
- **More than needed:** nothing in the confidence. High was right: the deciles, the ranges and the test all agreed. The concept comparison table in the report is longer than the decision needed. One line with each concept, its pair count and its records, plus the `kokojakauma` names on each, was enough.
- **What would have kept me from a wrong answer if the right concept had been 3019897:** the values could not tell them apart (both AGREE, same deciles), so only the naming precedent could. What would protect it:
  1. Weigh the siblings by **name similarity**, not only by records. Here the closest names (`e-erytrosyytit,kokojakauma`, `e-punasolujenkokojakauma`, `erytrosyytit,kokojakauma`) are on 3002385. But `e-rdw,kokojakauma` is on 3019897, so a lab-specific naming could point the other way.
  2. Look at the **lab or source of the records** when the data gives it (the same lab codes should go to the same concept). The skill has no tool for this today.
  3. Test the alternative concept as S2 when the siblings split and the closest-named sibling is on the minority concept. The SKILL rule "one scenario is enough at high confidence" should not apply then, and the Decisions line should say the choice was a precedent, not evidence from the values.
  Without one of these, a majority rule by records would have picked 3002385 confidently and wrongly. The test (AGREE either way) would not have caught it.
