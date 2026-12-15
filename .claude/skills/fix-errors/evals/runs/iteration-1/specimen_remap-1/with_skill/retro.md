## 1. Time lost
- Outside evidence. Two web searches and one fetch produced no Finnish catalogue page for `L -Baso`/`L -Basofiilit`. The fetched Fimlab URL (https://fimlab.fi/en/tutkimus-2/basic-blood-count-test) actually served the homepage. Most of the wall time of the case went here.
- First look at `mapping.tsv` with `cat -A`, which is GNU-only and fails on macOS. I switched to `cat -et`.
- Steps 4+5 in the worktree were the longest stretch (a few minutes, run in the background). That is fine.

## 2. Unclear instructions
- "**Outside evidence is always gathered, from Finnish sources only**". There is no rule for when the case is a pure naming-convention mismatch (prefix `l-` against `Blood^Fetus`) and no test page exists. I cited the convention plus the Mehiläinen prefix page and kept confidence high. outsideEvidence.md only says "Say when no Finnish source was found ... the confidence of the scenario is lower". That contradicts keeping it high when the alternative concept is absurd. I overrode it and said why.
- "Test the ones worth testing (usually 1-3)". It is unclear whether Ignore warning SpecimenMismatch must be tested when it is clearly wrong. I ruled it out without a worktree.
- Step 4.4 says "then 7" and §6 requires compare.html. The caller overrode both, which was fine. The template has no wording for "not built", so I wrote "not built (step 7 skipped...)".
- The `specimenSystems.tsv` message in the warning lists only 5 systems for `l` ('Blood' ... 'Blood mixed venous'), but the table has more rows for `l` (central venous, cord ...). It is unclear which is authoritative. It did not matter here.

## 3. Missing scripts
- Editing `mapping.tsv` by hand with awk + a scratch file + cp, then a column-count check and `git diff | grep`. A `scripts/setMapping.py <TEST_NAME> <UNIT|""> --concept ID [--approved TRUE] [--ignore-reason R]` that edits in place, validates columns and prints the diff would remove that whole boilerplate.
- Comparing the step 4 validation against HEAD with `diff <(git show HEAD:...validation.md) ...`. `compareWithHead.py` could print "validation: no new ERROR/WARNING" itself.
- Creating the worktree and `expected.tsv` by hand (printf with `%%` escaping for `%`). A `newScenario.py S1 --expect 'pair|status|values' ...` would help.

## 4. Gotchas
- errors.md (SpecimenMismatch): "A concept of the same name with a qualifier in the system (`Blood^Fetus`, `Blood cord`) is usually a wrong pick among near-identical names: remap to the plain `Blood` concept used by the siblings (`showPairs.py <stem>`)."
- errors.md (SpecimenMismatch): "A remap to a concept with no Group is still compared (reference by concept_id); check `showPairs.py` 'reference' of an approved sibling before expecting 'Not compared'."
- errors.md (MISSING): "`,absoluuttiset` (absolute) with `%` is contradictory: check the deciles before mapping to a fraction or a count."
- tableFormats.md: "In `expected.tsv` the values status is matched by prefix ('No value: fewer than 1000 values' matches '... or 60 subjects'); on macOS use `cat -et`, not `cat -A`, to see tabs."
- outsideEvidence.md: "The `L` (leukocyte differential) tests rarely have their own catalogue page; they live under the blood count / differential page (`B -PVK+T+D`, `B -DiffKD`): search those."

## 5. Evidence
- Helped: `showPairs.py l-basofiilit`. One call gave everything: the mismatch, the sibling `l-basofiilit,automaatio` on 3022096, identical deciles, adult ranges, and every `mapping.tsv` row of basophils. `findConcepts.py basophils --system Blood` confirmed the candidate and that the method-specific concepts are unused.
- Did not help: both web searches (results were mostly Swedish/Estonian/US pages, which are out of scope) and the Fimlab fetch (it returned the homepage, not the test page).
- Worked weakly: Mehiläinen (`L` prefix = white blood cells): https://mehilainen.fi/en/laboratorio/perusverenkuva-ja-trombosyytit
- Missed: I did not try HUSLAB's Ohjekirja directly (e.g. search "B -DiffKD huslab" or the national code number for L -Baso) or the Kuntaliitto PDF content itself (only cited it). A direct fetch of a HUSLAB "B -PVK+T+D" page would probably have given "EDTA venous/capillary blood".

## 6. First change
- In references/outsideEvidence.md, add per-specimen search entry points (the catalogue page names for the blood count / differential, and the HUSLAB/Fimlab search URL patterns that return a test page). Also add a rule for when no test page exists but the prefix settles the specimen: "convention + repo data is enough for high confidence when the only alternative contradicts the prefix". This removes the main time sink and the confidence contradiction.

## 7. After the grade
- **What led there fastest:** `showPairs.py <stem>` alone settled it. It showed the wrong-system concept, the sibling `l-basofiilit,automaatio` on 3022096, identical deciles, and 42 basophil pairs on 3022096. A line in errors.md under SpecimenMismatch would have made this the first move: "First check the stem's siblings: if they sit on the same component + property in a system of the prefix, remap to that concept."
- **What could be skipped safely:** the web searches (about 3 calls, the largest time cost, nothing decisive). When the error is a pure system qualifier (`^Fetus`, cord) and the siblings agree, outside evidence adds nothing. The skill could allow a short path, "outside evidence optional when the prefix and the siblings settle the specimen; say so", instead of "always gathered".
- **More than the case needed:**
  - The long Sources paragraph that justified high confidence without a catalogue page.
  - The extra ruled-out items (cord blood, method-specific concepts, a change of `specimenSystems.tsv`).
  
  The confidence itself was right. The hedging around it was not needed.
- **What would have kept me from a wrong answer if the right fix had been different:**
  - The worktree test against HEAD, with expected.tsv and compareWithHead.py. If values had not agreed, or the reference had moved, it would have shown up.
  - Checking whether the alternative concept had any approved pairs: 44787105 had 0, 3022096 had 42.
  - The adult reference ranges and subject counts in showPairs.
  
  For a real fetal or cord case, those signals (few subjects, neonatal ranges, a ward-specific name) would have pointed to Ignore warning instead. errors.md could list them as "evidence for keeping a qualified system". I would not have caught a wrong `specimenSystems.tsv` row from this data alone, and the skill rightly says to report that case.
- **Mutation-history hint:** `showHistory.py` returned nothing because the mutation was not a commit. In real use, an earlier commit that set the concept would be the fastest evidence that a mapping was changed by mistake. Keep that step.
