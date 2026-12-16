## 1. Time lost
- Very little was lost on scripts. The run was showPairs, findConcepts, showHistory, two scenarios, rerun and compare, and every script worked the first time.
- `showPairs.py '/gfre/'` was the noisiest step. Its "mapping.tsv rows of these TEST_NAMEs or concepts" section printed about 80 rows, most of them creatinine (`p-krea...`, 3020564), because it pulls in every row of each concept that matches. I had to read through that to find the 3 rows that mattered: `pt-gfre-md` on 46236952, and `p-krea+gfr,pt-gfre-md` on 40764999 (both units).
- Two web searches gave nothing usable. The top hit both times was risteys.finngen.fi, which the skill rightly forbids.
- `showWarnings.py 'pt-gfre-md[]'` answered "No row matches" with a long hint about term syntax. I spent a moment checking whether `[]` (no unit) is a valid term or whether the pair simply has no warnings. It was the second.

## 2. Unclear instructions
- errors.md, MISSING, first check: "When the pairs of the analyte and unit sit on one concept and the deciles match, **Map** to it." Here they sit on two concepts: `ml/min/173m2` gives 40764999 x8 and 46236952 x3. The rule says nothing about that case.
- errors.md, MISSING, pitfall: "take the one most siblings of the same stem use". Followed literally, this points to CKD-EPI 40764999. That is the wrong answer, and S2 showed it raises ERROR:SharedProperty on both units of `pt-gfre-md`. I put the concept of the same TEST_NAME's other unit (`pt-gfre-md[]` -> 46236952) and the method in the name (`-md` = MDRD) ahead of the sibling majority.
- "Same stem" is never defined. For the exact pair, "Same stem, mapping by unit" showed only `(no unit) 46236952 x1`, which looks like the same TEST_NAME only. With `/gfre/` it combined all the TEST_NAMEs. I could not tell whether `p-krea+gfr,pt-gfre-md` counts as the same stem.
- SKILL.md says "one scenario is enough at high confidence". I still tested S2 (a choice between concepts) because "each choice between concepts" goes under Decisions for you. Testing it turned out useful. The skill could say: when the choice is between concepts of the same property, test the runner-up too, because its result (here SharedProperty) is the evidence.
- `newScenario.py --expect` requires a values_status, and nothing says what to write when you cannot predict it. I guessed AGREE. The docs could say "leave it empty when unsure", or that a guess is fine and a DIFFERS on values is a finding.

## 3. Missing scripts
- I ran `git log -S 'pt-gfre-md	...' -- DATA/2_Harmonisation/` by hand, as errors.md asks. showPairs (or showHistory) could run that check itself for a MISSING pair and print "never in mapping.tsv / unitFix.tsv" or the deleting commit.
- A SharedProperty pre-check in showPairs for a MISSING pair: "this TEST_NAME is already mapped (unit X) to concept C of property P; mapping to another concept of P raises SharedProperty". That would have settled S2 before running it.
- An option to limit "mapping.tsv rows of these TEST_NAMEs or concepts" to the TEST_NAMEs matched, without every row of their concepts (e.g. `--rows testname`).

## 4. Gotchas
- errors.md (MISSING): Map a new unit of a TEST_NAME to the concept its other units already use. Another concept of the same `has_property` raises ERROR:SharedProperty on every unit of that TEST_NAME, including the approved ones.
- errors.md (MISSING, pitfalls): A suffix in the TEST_NAME often names the method, and it outweighs the sibling majority. For eGFR: `-md` is MDRD (46236952), `epi`/`ep` is CKD-EPI (40764999), `-cg` is Cockcroft-Gault (3033962), `kys` is cystatin C (3029859), `kce` is creatinine + cystatin C (36660257).
- errors.md (Values mismatch): eGFR concepts by formula all sit in LOINC Group 36662614 with mL/min and factor 1. A wrong formula concept never shows as a unit problem, only as a KS / median shift (e.g. cystatin pairs `pt-gfrekys` / `pt-gfrekce` approved on MDRD 46236952 show KS 0.5-0.6).
- SKILL.md (step 1): `showHistory.py` can list a commit as "(not found)" (here ecfc5df) when the history has been squashed. The pair then has no readable history; use `git log -S` on the table instead.
- outsideEvidence.md: open web searches for a Kanta code (e.g. "Pt-GFRe-MD") return risteys.finngen.fi first and almost nothing Finnish. Search the Finnish catalogues directly instead (HUSLAB, Fimlab, Tykslab, Nordlab test guides, the national lab test code list at koodistopalvelu.kanta.fi), or search by the Finnish name ("glomerulusten suodatusnopeus MDRD").

## 5. Evidence
- Helped:
  - showPairs on the exact pair: the same TEST_NAME with no unit is on 46236952.
  - findConcepts `--property "Volume Rate/Area"`: it gave the method column of every GFR concept, which is what told MDRD from CKD-EPI.
  - The S2 test itself: it showed SharedProperty.
- Did not help:
  - The broad `/gfre/` showPairs. It was mostly noise, although it did reveal the cystatin pairs on MDRD (reported under Left out).
  - showWarnings: the pair had no rows.
  - The two open web searches: no Finnish page, only risteys (not used) and foreign MDRD background pages.
- Missed:
  - I did not open any Finnish lab catalogue page (HUSLAB tutkimusohjekirja, Fimlab, or the national code list for Pt-GFRe-MD). With site-specific searches I might have confirmed MDRD from a source rather than from the name.
  - I did not run showReference. With 13 pairs in the Group reference it was not fragile, so it would not have changed anything.
- No URL failed. I fetched none, because the searches returned no Finnish candidates.

## 6. First change
- Rewrite the first check of MISSING in errors.md, and its pitfall, to set an order of evidence:
  1. The concept of the same TEST_NAME's other units (one TEST_NAME per concept within a property, or SharedProperty follows).
  2. The method or specimen named in the TEST_NAME.
  3. Only then the concept most siblings of the stem use.
- Today the pitfall says "take the one most siblings of the same stem use", which in this case picks the concept that breaks an approved pair.

## 7. After the grade
- **Faster route:** the decisive line was already in the first `showPairs.py` call on the exact pair: "mapping.tsv rows ... `pt-gfre-md		46236952		TRUE`". A rule in errors.md MISSING such as "the same TEST_NAME is already approved on a concept with another unit (or no unit): Map to it; test only that" would have ended the evidence step there. With that rule, one scenario and no web search would have been enough.
- **Safe to skip:**
  - the broad `/gfre/` showPairs;
  - showWarnings (a MISSING pair has no warning rows: step 4 builds only from mapping.tsv);
  - the two web searches (they returned only risteys);
  - arguably S2.
  - S2 cost one extra worktree and rerun. It was the cheapest way to prove the trap, but the SharedProperty outcome is predictable from the tables, so a showPairs pre-check could replace it.
- **More than the case needed:** the deeper evidence was not needed. The high confidence was right, though it rested on repo data only. The "Left out" items (the split of `p-krea+gfr,pt-gfre-md`, cystatin pairs on MDRD) are worth reporting, but they were extra digging this case did not need. Note that the split of `p-krea+gfr,pt-gfre-md` is in the correct data, so it may be intended and should not be "fixed" without its own evidence.
- **If the right answer had been the majority concept:** two things guard against a wrong answer either way.
  - The S2-style test: compareWithHead shows whether the TEST_NAME's existing units go to SharedProperty, and whether the values AGREE.
  - Matching the method in the concept name to the code. That means `-md`/MDRD here; a code with no method suffix (plain `pt-gfre`) would go to the majority concept.
  - So the rule I would write is: the same TEST_NAME's existing concept first, then the method named in the code, then the sibling majority; and always test the runner-up when two concepts differ only in method.
  - If the existing concept of the same TEST_NAME were itself the wrong one, S1 would still pass (same Group, same values). Neither the values test nor SharedProperty can tell MDRD from CKD-EPI here. Only the name, or a Finnish catalogue page, can, so the skill should say that the values test does not decide a choice between methods inside one Group.
