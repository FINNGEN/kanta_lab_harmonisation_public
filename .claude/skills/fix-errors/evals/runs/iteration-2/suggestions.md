# Suggestions of the agents, iteration-2

The retro answers of every run, by question. Read each next to the run's transcript and timing before acting on it; a suggestion seen in several cases weighs more.

## Files of the skill pointed to

| File | Mentions |
|---|---|
| `errors.md` | 80 |
| `showPairs.py` | 39 |
| `SKILL.md` | 36 |
| `showHistory.py` | 31 |
| `showReference.py` | 29 |
| `showWarnings.py` | 25 |
| `showUnitRules.py` | 15 |
| `compareWithHead.py` | 15 |
| `outsideEvidence.md` | 12 |
| `tableFormats.md` | 11 |
| `findConcepts.py` | 6 |

## 1. Time lost

### fragile_reference-1 (with_skill)

- Very little. The case was settled after showPairs.py, showReference.py and showUnitRules.py.
- One web search for a HUSLAB chloride page found only Estonian and Swedish labs. That search added nothing.
- I briefly misread two "No row matches" messages as a wrong term (details in section 4):
  - `showHistory.py 'b-cl[mmol/l]'` printed "No row matches ['b-cl[mmol/l]']. A plain term is a part of TEST_NAME ...", but the pair simply has no history.
  - `showWarnings.py` in S1 printed the same message after the fix, when there were simply no warning rows left.

### fragile_reference-2 (with_skill)

- Very little. The run took about 10 tool calls.
- `showHistory.py tpoab` returned "No row matches ['tpoab']", although `showPairs.py` matched the same term. It seems to match only pairs that have commits, but the message reads as if the term were wrong. I lost a moment checking whether I had made a mistake.
- `showReference.py` lists the reference pairs and their harmonised deciles, but not their CONVERSION or raw deciles. I only saw that `s-tpoab[iu/ml]` had x 2 when I ran `showPairs.py 3027238`.

### fragile_reference-3 (with_skill)

- `newScenario.py S1 --expect A --expect B --expect C` kept only the last expectation ("Wrote .worktrees/S1/expected.tsv (1 pairs)"). I had to append the other two rows to `expected.tsv` by hand. By then the edit of the table was already made, so "write what it is expected to do, **before** the edit" was broken in order, though not in substance.
- One web search in Finnish for an S-LH catalogue page returned only Danish, Swedish and US pages. It gave nothing I could use.
- Minor: `showWarnings.py lh` run inside the worktree after the fix printed "No row matches ['lh']. A plain term is a part of TEST_NAME…". The message reads like a bad term, when it really means there are no warning rows left.

### multi_cause-1 (with_skill)

- Outside evidence cost the most time and gave nothing usable. One search returned Finnish pages, but the Fimlab URL redirected to its homepage and Mehiläinen returned HTTP 429. That was 3 tool calls for nothing that could be cited.
- Deciding how to package two causes into worktrees and scenarios took some reading. I had to read `accept-fix/SKILL.md` to see that it accepts one `S<n>` and removes **every** worktree (see 2).
- The pipeline itself was quick: `rerunWorktrees.py S1 --to 5` with no problems. `compareWithHead.py` gave everything the report needed in one call.

### multi_cause-2 (with_skill)

- I lost very little time. The steps 4–5 rerun was the long part, and it ran S1 and S2 in parallel.
- One failed call: I put `--key` after `--add` in `setRow.py unitFix`, and argparse refused it ("the following arguments are required: --key"). The tableFormats.md examples show `--add` with a `--key` before it (`--key TEST_NAME=mono UNIT=e9/l --add concept_id=...`). Working out which columns go in `--key` and which in `--add` for a new unitFix row took a retry.
- One web search (Finnish terms, aB-HbCO) found no Finnish page. It cost little, but it did not help.

### multi_cause-3 (with_skill)

- `newScenario.py --expect $EXP`: I built the list of 17 expectations in a shell variable. zsh does not word-split, so it arrived as one argument, and the worktree got a 2-row `expected.tsv` with a broken first row. I rewrote `.worktrees/S1/expected.tsv` by hand.
- Deciding how to present a request with two causes: one report or two, which worktree names, which `Next:` line. It took a few minutes with no guidance.
- Summing the records of 17 pairs by hand for the title. I got it wrong the first time and had to correct it.
- Otherwise the run was fast: one `showPairs.py` call surfaced both causes, and one `showUnitRules.py` call showed the CONFLICT directly.

### real_difference-1 (with_skill)

- Web searches (3), none useful. "U -EpiPien" has no Finnish catalogue page that a search can find. Results were mostly risteys.finngen.fi (banned) or general pages about U -Solut.
- I had to read `evaluatedHarmonisedKantaAgregatedTable.tsv` by hand (inline Python) to see `reference_range_group_*`, the `reference_range_group_n_*` counts and the full KS row. I needed them to understand why the range test fails and why u-pienep is WARNING too.
- `showWarnings.py 3030306` and `showHistory.py 'u-epipien[e6/l]'` both answered "No row matches", which cost me a moment to interpret (details in section 2).

### real_difference-2 (with_skill)

- Outside evidence: 3 web searches and 1 fetch, and none gave a Finnish page for vB-O2Sat / vB-HbO2Sat. Two searches returned risteys.finngen.fi as top hits, which the skill forbids. The one Finnish hit, a Fimlab bulletin PDF (`fimlab.fi/wp-content/uploads/laboratoriotiedote_19_kemia_pohjanmaa_verikaasumuutos-30.1.2024-alkaen.pdf`), returned 404. The case was already decided by the repo data before I searched.
- Logs: "Keep your own logs out of `.worktrees/`" made me think I had to give `rerunWorktrees.py` a log folder. I created one outside the repo (`../../logs_rd2`), found the script takes no log argument, and removed the folder.
- `showWarnings.py 40654168` (a Group id) printed "No row matches", although SKILL.md says every script takes "a `concept_id` or Group id". That cost one extra call.

### real_difference-3 (with_skill)

- Outside evidence: I ran two web searches and fetched one PDF, and none of it gave a usable source. The query `"vB-HbO2" oksihemoglobiini laskimoveri viitearvot` returned risteys, Swedish, Norwegian and Estonian pages. A `site:huslab.fi OR site:fimlab.fi OR site:nordlab.fi "vB-HbO2"` search found only a Fimlab bulletin PDF, and fetching it returned 404.
- I had to work out what status the pair would end with after the Ignore warning, to write `--expect`. The skill does not say, so I grepped `SCRIPTS/5_EvaluateHarmonisedData/README.md` and `evaluateHarmonisedKantaAgregatedTable.R`. The answer: an ignored KS WARNING stays `WARNING`, and only an ignored DISAGREE goes back into the references.
- The same grep was needed to tell whether S1 would move other pairs. It would not, because a WARNING pair is already in the references.

### split_concept-1 (with_skill)

- Very little was lost on scripts. The run was showPairs, findConcepts, showHistory, two scenarios, rerun and compare, and every script worked the first time.
- `showPairs.py '/gfre/'` was the noisiest step. Its "mapping.tsv rows of these TEST_NAMEs or concepts" section printed about 80 rows, most of them creatinine (`p-krea...`, 3020564), because it pulls in every row of each concept that matches. I had to read through that to find the 3 rows that mattered: `pt-gfre-md` on 46236952, and `p-krea+gfr,pt-gfre-md` on 40764999 (both units).
- Two web searches gave nothing usable. The top hit both times was risteys.finngen.fi, which the skill rightly forbids.
- `showWarnings.py 'pt-gfre-md[]'` answered "No row matches" with a long hint about term syntax. I spent a moment checking whether `[]` (no unit) is a valid term or whether the pair simply has no warnings. It was the second.

### split_concept-2 (with_skill)

- `showPairs.py 'e-kokojakauma[%]'` gave empty "Same stem, mapping by unit" and "Approved pairs per concept" sections. The siblings are named `e-erytrosyytit,kokojakauma`, `e-punasolujenkokojakauma`, `e-rdw`, so they share no stem with `e-kokojakauma`. I had to `grep -i -E 'rdw|kokojak' mapping.tsv` by hand to find the two RDW concepts, then run `showPairs.py 3002385 3019897`.
- `findConcepts.py erythrocyte distribution width` returned 0 concepts, because the concept names say `[DistWidth]`, not "distribution width".
- `setRow.py mapping --key ... --set concept_id=3002385 APPROVED=TRUE` failed with "matches 0 rows ... not 1". A new row needs `--add`, and `setRow.py -h` has no help text, so I had to guess the flag.
- Two web searches gave no Finnish catalogue page (only general pages and risteys, which is excluded).

### split_concept-3 (with_skill)

- My first `showPairs.py 'u-ph[]'` left out the dot by mistake. It returned the APPROVED pair u-ph[], which made the request look wrong until I reran with `/^u-ph/`. This was my error, but nothing warns about a near-miss: there was no "did you mean u-ph.[]".
- `showWarnings.py 'u-ph.[]'` and `showHistory.py 'u-ph.[]'` both printed "No row matches ['u-ph.[]']. A plain term is a part of TEST_NAME ... give an exact pair". I had given an exact pair. The pair simply has no warning or history rows, so for a moment I thought the term syntax was wrong.
- One web search for "U -pH" returned nothing Finnish that was worth opening.


## 2. Unclear instructions

### fragile_reference-1 (with_skill)

- Template title: "## <Case title> — <label(s)> — <n pairs, records>". It is unclear whether the count means the input pairs (1) or the pairs the fix moves (9). I wrote both.
- "Decisions for you: <each APPROVED = TRUE, Ignore warning, Ignore mapping; ... each choice between concepts or between equivalent scenarios>". Deleting a concept rule that moves 0.48 M records of other pairs is none of these. I listed it anyway, together with the equivalent "set CONVERSION = 1". The skill should say whether a rule change with wide effects is a Decision.
- newScenario.py `--expect`: SKILL.md shows only one pair, and I checked `--help` for the multi-pair form. I also added the reference pairs (p-cl, kloridi,plasma) to the expectations, because the fix is in their rule. The skill does not say whether the expectations and `--case` should include the reference pairs when the fix is on them. Suggestion: "When the fix is on a reference pair, put it in --expect and --case too."
- The `-S` search for a rule's history is not in SKILL.md. `git log -S '<TEST_NAME>	<UNIT>'` is written for mapping/unitFix rows; I did the same by hand for the unitHarmonisation row.

### fragile_reference-2 (with_skill)

- Error type table, "Values mismatch (KS, shift)": the case here is a **reference** pair with a wrong conversion. errors.md does cover it ("When the pair is right and another pair of its reference is off, fix that pair instead"), but it does not say what to put in `--expect` and `--case` for the reference pair, which is not one of the input pairs. I added `s-tpoab[iu/ml]` to both and also passed the concept id to `--case`. A line saying "add the off reference pair to expected.tsv and --case" would help.
- The template asks for "<n pairs, records>" in the title. It is unclear whether the pair fixed in the reference counts. I counted only the two input pairs.
- "**Decisions for you:** <each APPROVED = TRUE, Ignore warning, Ignore mapping; ...>": a scenario that only deletes a conversion rule has none of these. I listed the rule deletion as the one decision, because it changes approved pairs. It is not clear whether that is intended, or whether the count should be 0.
- Skipping outside evidence: SKILL.md says it is "not needed when the error is about a concept ... or a pure 10^n factor". A factor 2 (an identity error, IU/mL = kIU/L) is not 10^n. I skipped the search anyway and said why.

### fragile_reference-3 (with_skill)

- "**Fix the error you were given.** … report them under 'Left out / reported' … do not fix or accept them in this case" against errors.md "When the pair is right and another pair of its reference is off, fix that pair instead". These agree, but nothing says how to frame the case when the cause is a pair the user did not name: put it in `--case`? in `expected.tsv`? in the **Input** line of the template? I added s-lh[iu/l] to the Input ("added to the case because it causes both"), to `--case` and to the expectations.
- SKILL.md shows only one `--expect "p-inr[inr]|APPROVED|AGREE"`. It does not say that several pairs go after ONE `--expect` (nargs="+"). I read it as a repeatable flag.
- The template has a single "Decisions for you" line meant for APPROVED / Ignore. For a pure Fix conversion with no approval, it is unclear whether deleting a rule counts as a decision. I counted it as 1.

### multi_cause-1 (with_skill)

- "If the group mixes causes, split it and say so." (SKILL.md §1) This does not say what a split case becomes:
  - two reports, or one report with two sections;
  - separate worktrees, or one scenario.
- It conflicts with accept-fix: "every worktree under `.worktrees/` is removed at the end". Two split cases tested as S1 (case A) and S2 (case B) cannot both be accepted, because accepting S1 deletes S2.
- It also conflicts with the precondition "`git worktree list` shows no `.worktrees/` left from another case". The second sub-case could not start until the first one is accepted or rejected.
- What I did: one combined scenario S1 holding both independent single-row fixes, with the evidence split per sub-case in the report, and the choice listed under Decisions for you.
- The case report template assumes one cause. The title line "<Case title> — <label(s)> — <n pairs, records>" and the S1/S2 alternatives have no place for "sub-case A / B". I used (A)/(B) prefixes.
- "Keep step logs out of .worktrees/" (from the caller) and "Keep your own logs out of `.worktrees/`" (SKILL.md §4): `rerunWorktrees.py` has no log-dir option, and SKILL.md does not say where its logs go. I created a logs folder that ended up unused.

### multi_cause-2 (with_skill)

- "If the group mixes causes, split it and say so." The skill does not say how to present a split request: one report or two, how to name the worktrees (S1/S2 across cases), or what "Next" says. The template has one Summary table and the line "S1 = the one you expect to recommend", which assumes one case. I wrote two case reports in one file, Case A with S1 and Case B with S2, and wrote "Next: accept-fix S1 | reject · accept-fix S2 | reject". It is also unclear whether accept-fix can apply S1 and then S2 while the other worktree is left in place. Preconditions say "no `.worktrees/` left from another case", which a split request breaks by construction.
- `compareWithHead.py --case` with both pairs reports "Fixed: no (... still MISSING)" for each scenario, because the other case's pair is not fixed. Nothing says to pass only the terms of that scenario's case after a split. I read it as "fixed for this pair" and wrote "yes (for this pair)".
- "Decisions for you: ... each approval through an existing row" is clear. It is not said whether a Fix unit that lands on an existing APPROVED row counts as 1 decision or 0 in the Summary column. I counted 1.

### multi_cause-3 (with_skill)

- "If the group mixes causes, split it and say so." This says nothing about the output: one report or two, whether the worktrees are S1/S2 across cases or per case, and what `Next:` and the commit become (the README says "one case is one commit"). I wrote one report with Case A (S1) and Case B (S2), marked both Recommended, and wrote `Next: accept-fix S1 and accept-fix S2, as two separate commits`. This conflicts with "**Recommended**, S1 only".
- references/errors.md, References: "WARNING pairs stay in the references, only DISAGREE pairs are left out". In HEAD, `b-neut[e9/l]` was DISAGREE, yet all 15 correct pairs of the Group showed log10_D5 ≈ -3 against it. So either the DISAGREE pair is still in the reference, or the reference is computed before the status is set. I did not resolve this; I trusted the test result.
- The template block "Expected -> Result" says "pairs before -> after", but expectations hold only the after state. Fine as is, just slightly confusing.

### real_difference-1 (with_skill)

- SKILL.md: "Every script takes the same terms: an exact pair ..., a `concept_id` or Group id". But `showWarnings.py 3030306` answered "No row matches ['3030306']". Either the script does not support a concept_id, or the message is misleading. Instead I filtered the warning tables with awk.
- `showHistory.py 'u-epipien[e6/l]'` printed "No row matches ... give an exact pair" even though I gave an exact pair. The real meaning was that the pair has no commits. The message should say "no commits for these pairs".
- errors.md, Reference ranges mismatch: "Ignoring a range warning changes only the status of that pair (ranges are not in the references of others)". This is misleading. `reference_range_group_*` is built from the other pairs' ranges, so u-epipien's [0,1] limit makes u-pienep's range test fail. What is true is that ignoring does not take the range out of the others' references. I reported u-pienep under "Left out".
- errors.md, "The problem of a pair": "unless its row of `ks_test_warning.tsv` has `ignore` = `TRUE`". Nothing says what to do when the pair's WARNING comes from both KS and the range test. "Fixed" is decided on the KS ignore alone, so ignoring KS only (S2) counts as "Fixed: yes" while an open range warning row remains. I made both flags S1 and ranked it first. That goes against the rule "fewest changes and fewest Decisions first", and I justified it in the report.
- Nothing says how to write `--expect` for a pair whose KS is ignored: does its status stay WARNING or show "(ignored)"? I guessed WARNING from the README of step 5 ("ignore keeps status as it is"), and that was right.
- settings.yaml says "under 0.5 AGREEs", but the tables show KS rounded to 1 decimal ("0.5"). I could not tell whether the KS was 0.45 or 0.54.

### real_difference-2 (with_skill)

- SKILL.md: "Every script takes the same terms: ... a `concept_id` or Group id". `showWarnings.py` and `showHistory.py` do not take a Group id. I used `showPairs.py 40654168` to get the Group, then read the warning table with grep.
- SKILL.md step 4.3: "Keep your own logs out of `.worktrees/`". It does not say where `rerunWorktrees.py` writes the step logs, or whether I need to do anything. I did nothing, which turned out to be right.
- `newScenario.py --expect "pair|APPROVED|WARNING"`: for an Ignore warning I can't write the expected "(ignored)" state. I expected WARNING (a prefix match), and "Fixed: yes" carried the meaning. The README section should say what to expect for an Ignore warning.
- errors.md, Values mismatch: "Ignore warning ValuesMismatch (a real difference: specimen, population, assay, a rapid test, with evidence)" and "only with evidence that the difference is real (a Finnish source, or a comparison the data supports), never from background knowledge alone". It doesn't say whether the lab-reported `reference_range` in the Kanta records (65-80 % venous vs 95-99 % arterial) counts as a Finnish source. I treated it as Finnish evidence from the labs and still said that no catalogue page was found.
- tableFormats.md shows the name for `setRow.py` only for SharedProperty. I guessed `ValuesMismatch` for `ks_test_warning.tsv` from the header of `showWarnings.py` ("## ValuesMismatch: ..."), and it worked. A list of the table names `setRow.py` accepts would remove the guess.

### real_difference-3 (with_skill)

- errors.md, Values mismatch pitfall: "a DISAGREE pair is left out of the references; ignoring it puts it back and moves the other pairs." It does not say what happens when you ignore a WARNING: no reference change, and the status stays WARNING. I read the R code to find out.
- SKILL.md step 4: "every scenario tested **as accepted** (... `ignore` = `TRUE` for an Ignore warning)". It gives no expected status for an ignored values warning. I guessed `APPROVED|WARNING` and checked it in the code.
- tableFormats.md shows `setRow.py SharedProperty --key ...` as the only warning example. It does not say whether the label `ValuesMismatch` works as the table name for `ks_test_warning.tsv`. I tried it and it worked; the doc should say so, along with the alias for `range_test_warning.tsv`.
- SKILL.md says an Ignore warning needs "evidence that the difference is real", and outsideEvidence.md says "No Finnish source found does not lower the confidence when the repo evidence is strong". Together these are fine, but nothing says which repo evidence is enough for an Ignore warning ValuesMismatch. I used: the prefix matches the concept's system, the deciles match the same-concept siblings, the lab range fits the specimen with range_match 1, and the reference contains only other-specimen pairs.

### split_concept-1 (with_skill)

- errors.md, MISSING, first check: "When the pairs of the analyte and unit sit on one concept and the deciles match, **Map** to it." Here they sit on two concepts: `ml/min/173m2` gives 40764999 x8 and 46236952 x3. The rule says nothing about that case.
- errors.md, MISSING, pitfall: "take the one most siblings of the same stem use". Followed literally, this points to CKD-EPI 40764999. That is the wrong answer, and S2 showed it raises ERROR:SharedProperty on both units of `pt-gfre-md`. I put the concept of the same TEST_NAME's other unit (`pt-gfre-md[]` -> 46236952) and the method in the name (`-md` = MDRD) ahead of the sibling majority.
- "Same stem" is never defined. For the exact pair, "Same stem, mapping by unit" showed only `(no unit) 46236952 x1`, which looks like the same TEST_NAME only. With `/gfre/` it combined all the TEST_NAMEs. I could not tell whether `p-krea+gfr,pt-gfre-md` counts as the same stem.
- SKILL.md says "one scenario is enough at high confidence". I still tested S2 (a choice between concepts) because "each choice between concepts" goes under Decisions for you. Testing it turned out useful. The skill could say: when the choice is between concepts of the same property, test the runner-up too, because its result (here SharedProperty) is the evidence.
- `newScenario.py --expect` requires a values_status, and nothing says what to write when you cannot predict it. I guessed AGREE. The docs could say "leave it empty when unsure", or that a guess is fine and a DIFFERS on values is a finding.

### split_concept-2 (with_skill)

- SKILL.md step 4.2 gives only the `--set` example: "`setRow.py mapping --key TEST_NAME=p-inr UNIT=inr --set concept_id=3022217 APPROVED=TRUE`". For a MISSING pair (Map), the row does not exist yet. I used `--add concept_id=... APPROVED=TRUE` instead. Add a Map example.
- The template's "Decisions for you: ... each choice between concepts or between equivalent scenarios" left it unclear whether the concept choice counts in the Summary number. I counted it (2: the approval and the 3002385-vs-3019897 choice).
- errors.md MISSING, "First check: how the same stem is mapped". It does not say what to do when the stem matches nothing, which is common because Kanta names are free text. I searched by synonyms (rdw, kokojakauma) by hand.

### split_concept-3 (with_skill)

- errors.md, MISSING, Pitfalls: "two concepts that differ only in the method can both have approved pairs ... take the one most siblings of the same stem use". Read literally, the stem u-ph points to 3015736 (u-ph[], u-ph-huu, most records). But the same TEST_NAME already had `u-ph.	ph	3022621`, and mapping to 3015736 gives ERROR:SharedProperty. I followed the same TEST_NAME's other unit instead and tested both. The rule needs an order: same TEST_NAME (other units) first, then stem siblings.
- errors.md, MISSING, First check: "When the `TEST_NAME` has an approved unit whose deciles match, **Fix unit** to that unit ... `mapping.tsv` needs no edit." Here the approved unit `ph` has no Kanta records, so there are no deciles to match. The empty unit is also an accepted unit for pH in this repo. It is unclear whether Fix unit or Map is preferred when the empty unit is a valid unit for the property. I chose Map with the empty UNIT, following the repo convention (u-ph[], u-ph-o[] ...), and listed Fix unit as equivalent.
- SKILL.md: "Outside evidence ... Usually one or two targeted searches". I did not read references/outsideEvidence.md before searching (my omission). SKILL.md could name the first catalogues to try for a lab code.


## 3. Missing scripts

### fragile_reference-1 (with_skill)

- History of a unitHarmonisation rule: I ran `git log -S '3014576	mmol/l' -- DATA/2_Harmonisation/unitHarmonisation.tsv` by hand. showHistory.py (or showUnitRules.py) could print the commits of each rule it lists.
- showReference.py shows only the harmonised deciles of the reference pairs. I needed showPairs.py on the concept and the Group to see their CONVERSION (2) and raw deciles. Those two columns belong in showReference.py.

### fragile_reference-2 (with_skill)

- Nothing written by hand. A wish: `showReference.py` could flag reference pairs whose CONVERSION hits a CONFLICT, or whose |log10_D5| is near log10(2) or a whole number. That would point at the culprit directly.

### fragile_reference-3 (with_skill)

- None was written. The expected.tsv rows were appended by hand (see 1).
- `showReference.py` should show the CONVERSION of each reference pair and any CONFLICT rule behind it. I had to run `showPairs.py 3009214` and `showUnitRules.py 3009214` to find that the odd pair was converted ×2.

### multi_cause-1 (with_skill)

- No script runs a quick check of an existing approved row against its stem. `showPairs.py` already prints "Same stem, mapping by unit", but it does not flag "this `TEST_NAME[unit]` is on a concept that no other stem pair with this unit uses, and the unit-less row of the same `TEST_NAME` is on another concept". That one line would have settled b-tromb immediately.
- I ran `git log -S "b-tromb	e9/l" -- DATA/2_Harmonisation/` by hand. `showHistory.py` could fall back to it when a pair has no logged commits, instead of only printing the hint.

### multi_cause-2 (with_skill)

- `newScenario.py` could take several cases (or `--case` terms) and store them, so `compareWithHead.py` reads them from the worktree without repeating `--case`. That would also avoid the "Fixed: no" from the other case's pair.
- `setRow.py` could print a usage example for each table when `--key` is missing: which columns form the key of each table (unitFix: TEST_NAME + MEASUREMENT_UNIT).
- Nothing else was done by hand: showPairs gave everything needed, including the unitFix rows of other tests with `osuus`.

### multi_cause-3 (with_skill)

- `newScenario.py`: an `--expect-file`, or `--expect-pairs <terms> --status APPROVED --values AGREE`, so many case pairs do not need shell quoting.
- `showPairs.py` / `compareWithHead.py`: print the total records and the number of pairs of the case, ready for the report title.
- A "split by cause" helper would be nice to have: group the input pairs by concept/Group plus label, and say which ones share a rule or a CONFLICT.

### real_difference-1 (with_skill)

- `showReference.py` should show the range side of the reference: the `reference_range_group_*` of the pair, which pairs feed it, and `reference_range_group_n_*`. It already shows the deciles and ranges of the reference pairs, but not the computed group range the test used.
- `showWarnings.py <concept_id>`: list the warnings of every pair of a concept or Group.
- A cross-test pattern search: the same failed-range pattern (e.g. a lab limit [0,1] against 6–10) across a family of tests. I did this with awk on `range_test_warning.tsv` for `u-*[e6/l]`.
- `compareWithHead.py` should list "open warning rows of the case pairs left after the scenario". With that, S2's leftover range row would show without running `showWarnings.py --open` in each worktree.

### real_difference-2 (with_skill)

- A list of precedents: I ran `awk -F'\t' '$NF=="TRUE"' ks_test_warning.tsv` by hand to find accepted values warnings (there were none). `showWarnings.py --precedents <table>` (or a section in `showWarnings.py`) should do this.
- `showReference.py` lists the pairs in the reference but not the Group pairs left out of it as DISAGREE. Here the venous siblings were left out, which is the core of the explanation. I had to read `showPairs.py 40654168` to see it.
- `showHistory.py` with an exact pair that has no commits printed "No row matches ['vb-o2sat[%]']. ... give an exact pair". That reads as a wrong term, but I did give an exact pair. It should say "0 commits".

### real_difference-3 (with_skill)

- `showWarnings.py 40653482` (a Group id) returned "No row matches", although SKILL.md says every script takes "a `concept_id` or Group id". I wanted every warning of the Group, to find the mirror pair ab-hbo2[%]. I got it from `showPairs.py 40653482` instead.
- `showReference.py` lists the concept_name of each reference pair but does not flag when the reference has no pair with the tested pair's `has_system` (here, all arterial or capillary against a venous pair). A "SPECIMEN-MIXED: 0 of 3 reference pairs share Blood venous" line would have decided the case in one call.
- `showHistory.py 'vb-hbo2[%]'` prints "No row matches ['vb-hbo2[%]']. A plain term is a part of TEST_NAME..." when the pair exists but has no commits. That reads like a selection error. It should print "no commits for vb-hbo2[%]".

### split_concept-1 (with_skill)

- I ran `git log -S 'pt-gfre-md	...' -- DATA/2_Harmonisation/` by hand, as errors.md asks. showPairs (or showHistory) could run that check itself for a MISSING pair and print "never in mapping.tsv / unitFix.tsv" or the deleting commit.
- A SharedProperty pre-check in showPairs for a MISSING pair: "this TEST_NAME is already mapped (unit X) to concept C of property P; mapping to another concept of P raises SharedProperty". That would have settled S2 before running it.
- An option to limit "mapping.tsv rows of these TEST_NAMEs or concepts" to the TEST_NAMEs matched, without every row of their concepts (e.g. `--rows testname`).

### split_concept-2 (with_skill)

- A synonym / substring search over `mapping.tsv` TEST_NAMEs with the pair's concept and status, e.g. `showPairs.py --like kokojak|rdw` that matches anywhere in the name and groups the matches by concept. I did this with grep.
- `findConcepts.py` should also match LOINC short tokens (`DistWidth`, `MCnc`) or map common words to them ("distribution width" -> DistWidth).
- Help text in `setRow.py -h` for `--set`, `--add` and `--delete`.

### split_concept-3 (with_skill)

- Nothing heavy was done by hand. I ran `grep -n 'u-ph\.' DATA/2_Harmonisation/*.tsv` and an `awk` over mapping.tsv for the two concepts. showPairs already gives most of this, but "mapping.tsv rows of these TEST_NAMEs or concepts" only showed the concept of the case pair's TEST_NAME, not every row of the competing concept 3015736.
- showPairs on a MISSING pair could list "mapping.tsv rows of the same TEST_NAME with other units" with an explicit warning: "mapping to another concept with the same has_property will raise SharedProperty".


## 4. Gotchas

### fragile_reference-1 (with_skill)

- errors.md (Values mismatch): "A reference pair can be AGREE only because the other reference pairs are wrong by the same factor (e.g. every pair of one concept doubled by a concept rule): compare raw deciles, not statuses."
- errors.md (Values mismatch): "When the case pair is right and its whole FRAGILE reference sits on one concept, check that concept's rules (showUnitRules.py <concept>) first: a CONFLICT there is usually the cause, and the fix is on the reference, not on the case pair."
- errors.md (Values mismatch): "Deleting a wrong concept rule also moves that concept's NOT-APPROVED / ERROR pairs (here SpecimenMismatch ones). That is expected; list them as side effects with no status change."
- tableFormats.md: "showWarnings.py and showHistory.py print 'No row matches' also when the pair exists but has no warning rows or no commits; it is not a term error."

### fragile_reference-2 (with_skill)

- errors.md (Values mismatch): "In a FRAGILE reference (2-3 pairs) two pairs with symmetric log10_D5 (+x / -x) usually mean one pair is off and the other only mirrors it: look for the one whose CONVERSION differs from the property rule (`showUnitRules.py` CONFLICT)."
- errors.md (Reference ranges mismatch): "A range warning on a pair of a FRAGILE reference can come from a wrong conversion of another pair of the reference (its ranges are multiplied too): fix that conversion, never ignore the range warning."
- errors.md (Reading a unit): "`iu/ml`, `u/ml`, `kiu/l`, `ku/l` are all x 1 to `10*3.[iU]/L`; a concept rule with another factor for these is a CONFLICT to delete."
- errors.md (Reading a unit): "`log10_D5` ±0.45 between two pairs whose shared reference includes each other is ±0.3 (factor 2) plus spread: check the raw deciles, not only the harmonised ones."
- tableFormats.md: "Deleting a unitHarmonisation row needs all three keys `context`, `UNIT` and `HARMONISED_UNIT` (a property can have several targets for the same UNIT)."

### fragile_reference-3 (with_skill)

- (SKILL.md / tableFormats.md) `newScenario.py --expect` takes several pairs after one flag: `--expect "a|APPROVED|AGREE" "b|APPROVED|AGREE"`. Repeating `--expect` keeps only the last.
- (errors.md, Values mismatch) A WARNING with KS < 0.5 and |log10_D5| < 0.3 comes from RangesMismatch: read `range_test_warning.tsv` first.
- (errors.md, Values mismatch) In a FRAGILE reference (2-3 pairs), one pair with a wrong concept rule (CONFLICT against the property rule, e.g. ×2) makes the right siblings show range and median warnings. Check the conversion of every reference pair before suspecting the case pairs.
- (errors.md, Reading a unit) A non-10^n factor such as ×2 on `iu/l` / `u/l` of a WHO-calibrated hormone has no unit basis: a concept rule with it is a data-entry error, so delete it.
- (SKILL.md, tools) `showWarnings.py` prints "No row matches" also when the pair simply has no warning rows any more (e.g. in a fixed worktree).

### multi_cause-1 (with_skill)

- errors.md (PropertyUnitMismatch): "A pair on a concept with a target unit no other approved pair uses (e.g. `/[HPF]`, `#/area`) while the same `TEST_NAME` without a unit is approved on another concept is a wrong pick: **Remap** to the unit-less row's concept."
- errors.md (PropertyUnitMismatch): "PropertyUnitMismatch and MissingConversion on the same pair usually have one cause (the wrong concept); fix the first and both go."
- errors.md (MISSING): "When `TEST_NAME[]` (no unit) is already approved on a concept and the deciles of the unit pair match its siblings, Map to that concept; the unit-less row is the strongest precedent."
- errors.md (general): "An existing `APPROVED` = `TRUE` row can be wrong (e.g. from the base data with no history); `showHistory.py` empty means no recorded decision, not a reviewed one."
- errors.md (Reference changes): "Adding a pair to a Group can turn a sibling's RangesMismatch WARNING into AGREE; that is a reference change, not a side effect."
- outsideEvidence.md: "fimlab.fi/en/tutkimus-2/<test> URLs from search results redirect to the homepage; mehilainen.fi/laboratorio returns HTTP 429 to automated fetches."

### multi_cause-2 (with_skill)

- (tableFormats.md) `setRow.py --add` on unitFix: the key is `TEST_NAME` + `MEASUREMENT_UNIT` in `--key`; `UNIT`, `unit_fix_reasoning` and `INJECTION_NOTES` go in `--add`.
- (errors.md, MISSING) A MISSING pair whose `TEST_NAME[<fixed unit>]` already has an approved row in mapping.tsv that no Kanta pair uses (step 4 "not in the Kanta data") usually only lacks a unitFix row: Fix unit, no mapping edit.
- (errors.md, MISSING) `osuus` is a fraction: Fix unit to `ratio` (as the `b-` siblings do), never `%`, unless the property allows only `%` (e.g. b-retind).
- (errors.md, general) A Fix unit that lands on an unused mapping row lowers the count of the step 4 validation line "not in the Kanta data" by one. `rerunWorktrees.py` reports that as NEW, but it is an improvement, not a new warning.
- (errors.md, NOT-APPROVED) When one unit of a TEST_NAME is the real analyte (`ab-hb-co[%]`), its other NOT-APPROVED units on the same concept (`kpa`, `°c`, `mmol/l`, `g/l`) are often other blood gas results under the same code: report them for their own case (likely Ignore mapping), and do not approve them with the main pair.
- (SKILL.md, Preconditions or accept-fix) After a split request, the worktrees of all cases of that request are expected; that is not "a case left from before".

### multi_cause-3 (with_skill)

- errors.md (Values mismatch): "When every pair of a Group DISAGREEs with log10_D5 ≈ ±3 and one large pair has the opposite sign, the fault is that pair's conversion (often a concept rule CONFLICT): fix that one rule, and the whole Group returns to AGREE."
- errors.md (Values mismatch): "A pair that AGREEs on the same wrong conversion as the dominant pair of its reference (e.g. `b-neu[e9/l]` with x1000) is wrong too; AGREE does not prove the conversion when one pair holds most of the records."
- errors.md (Scope): "A request with pairs of unrelated causes is split into cases A, B, ...; each gets its own scenarios and its own commit, and the report says which accept-fix applies to which case."
- tableFormats.md (newScenario): "Pass each `--expect` item as its own quoted argument; a shell variable holding many items is one argument in zsh."

### real_difference-1 (with_skill)

- errors.md: "A pair's values WARNING can come from KS and from the range test at once; an Ignore warning ValuesMismatch makes compareWithHead say Fixed but leaves the range row open: check `showWarnings.py --open` and set both flags when the same real difference explains both."
- errors.md: "An ignored KS keeps `harmonisation_values_status` = WARNING (it does not become AGREE); write `--expect '<pair>|APPROVED|WARNING'`."
- errors.md: "Reference ranges are a median of the other pairs' ranges: with 2–3 pairs, one lab's limit (e.g. [0,1]) makes the range test of every other pair fail; ignoring its range warning does not take it out of their reference."
- errors.md: "KS against an integer-reported reference: a pair that reports decimals (0.1) against a reference that is mostly whole numbers and 0 gets an inflated KS (around 0.5) with the same scale; compare it with a sibling that also reports decimals."
- errors.md: "Urine particle counts (U -Solut sub-tests: epithelial cells, casts, hyaline casts) have lab-specific upper limits ([0,1] at some labs, about 6–10 at others) in e6/l; a range mismatch there with deciles on the same scale is a lab-limit difference, not a unit error."
- outsideEvidence.md: "Sub-results of U -Solut (U -EpiPien, U -Lier, ...) have no catalogue pages of their own; search the panel U -Solut (or Nordlab's U -Epit, code 11121) instead, and expect no page for the sub-code."

### real_difference-2 (with_skill)

- errors.md (Values mismatch): "In a mixed-specimen Group (e.g. 40654168), the `reference_range` the Finnish labs send with the results (venous 65-80 % vs arterial 95-99 %) is evidence that the difference is real; with `range_match` = 1, Ignore warning ValuesMismatch needs no catalogue page."
- errors.md (Values mismatch): "Ignoring a WARNING pair (not DISAGREE) moves no other pair: WARNING pairs already stay in the references. Ignoring a DISAGREE pair puts it back and moves its whole Group, so test the DISAGREE pairs of a Group in their own case."
- errors.md (Values mismatch): "In a mixed-specimen Group, the DISAGREE pairs of the minority specimen are left out, so the remaining pair of that specimen is compared with a reference of only the other specimen: check `showPairs.py <group>` for the pairs that were left out."
- errors.md (Report): "A Group that mixes specimens (40654168 Oxygen saturation) gives warnings to every pair: report the structural fix (compare by concept for this Group, a step 5 code change) under Left out / reported."
- outsideEvidence.md: "Searches for blood gas codes (vB-O2Sat, vB-HbO2Sat) return mostly risteys.finngen.fi and US labs; Finnish labs rarely have a separate page for a blood gas component (it sits in the vB -Verikaasut panel page). Search the panel, or skip the search when the lab-reported ranges decide."

### real_difference-3 (with_skill)

- errors.md (Values mismatch): "Ignoring a KS WARNING (not DISAGREE) keeps `values_status` = WARNING (shown '(ignored)') and moves no other pair, since a WARNING pair is already in the references; expect `APPROVED|WARNING`."
- errors.md (Values mismatch): "In a Group that mixes specimens, a venous pair and the large arterial pair it is compared with show mirror warnings (same KS, opposite-sign `log10_D5`); ignoring one does not clear the other; each is its own case."
- errors.md (Values mismatch): "Venous siblings with fewer than 1000 values are left out of the reference, so a large venous pair can be tested only against arterial and capillary pairs; check the specimens of `showReference.py` before suspecting the mapping."
- outsideEvidence.md: "Blood-gas codes (vB-HbO2, vB-HbO2Sat) have no catalogue page found by `site:` searches of huslab.fi, fimlab.fi or nordlab.fi; Fimlab `wp-content/uploads/laboratoriotiedote_*.pdf` links from search results can 404."

### split_concept-1 (with_skill)

- errors.md (MISSING): Map a new unit of a TEST_NAME to the concept its other units already use. Another concept of the same `has_property` raises ERROR:SharedProperty on every unit of that TEST_NAME, including the approved ones.
- errors.md (MISSING, pitfalls): A suffix in the TEST_NAME often names the method, and it outweighs the sibling majority. For eGFR: `-md` is MDRD (46236952), `epi`/`ep` is CKD-EPI (40764999), `-cg` is Cockcroft-Gault (3033962), `kys` is cystatin C (3029859), `kce` is creatinine + cystatin C (36660257).
- errors.md (Values mismatch): eGFR concepts by formula all sit in LOINC Group 36662614 with mL/min and factor 1. A wrong formula concept never shows as a unit problem, only as a KS / median shift (e.g. cystatin pairs `pt-gfrekys` / `pt-gfrekce` approved on MDRD 46236952 show KS 0.5-0.6).
- SKILL.md (step 1): `showHistory.py` can list a commit as "(not found)" (here ecfc5df) when the history has been squashed. The pair then has no readable history; use `git log -S` on the table instead.
- outsideEvidence.md: open web searches for a Kanta code (e.g. "Pt-GFRe-MD") return risteys.finngen.fi first and almost nothing Finnish. Search the Finnish catalogues directly instead (HUSLAB, Fimlab, Tykslab, Nordlab test guides, the national lab test code list at koodistopalvelu.kanta.fi), or search by the Finnish name ("glomerulusten suodatusnopeus MDRD").

### split_concept-2 (with_skill)

- errors.md (MISSING): "The stem of a Kanta name often matches no sibling (e-kokojakauma vs e-erytrosyytit,kokojakauma, e-rdw): search mapping.tsv for parts of the name and their synonyms (kokojakauma = RDW) before concluding there are no siblings."
- errors.md (MISSING): "RDW is split over 3002385 (plain, about 15 pairs, 7.65 M records, most kokojakauma names) and 3019897 (by Automated count, 9 pairs, 0.02 M records); with no common Group, each concept is its own reference. Map new e- RDW pairs to 3002385."
- tableFormats.md: "setRow.py: `--set` changes an existing row; a new row (Map) needs `--add col=value ...`."
- tableFormats.md / findConcepts: "Concept names use LOINC short property tokens in brackets ([DistWidth], [Mass/volume]): search with those words, not plain English."

### split_concept-3 (with_skill)

- errors.md (MISSING): "When the same TEST_NAME already has a mapping.tsv row for another unit, map the new unit to the same concept: another concept with the same has_property raises ERROR:SharedProperty."
- errors.md (MISSING): "For pH (and other unitless properties) the empty UNIT is a valid mapped unit (e.g. u-ph[] -> 3015736); map `TEST_NAME[]` directly rather than adding a unitFix to `ph`."
- errors.md (MISSING): "A trailing '.' is part of the TEST_NAME (u-ph. is not u-ph); its stem siblings in showPairs are only the names with the dot."
- tableFormats.md: "A mapping.tsv row can exist for a pair with no Kanta records (e.g. u-ph.[ph]); it still counts for SharedProperty and as the TEST_NAME's precedent."
- SKILL.md (scripts): "showWarnings.py / showHistory.py print 'No row matches' when an exact pair has no rows; for a MISSING pair this is normal, not a bad term."


## 5. Evidence

### fragile_reference-1 (with_skill)

- Helped (decisive): showPairs.py on the concept and Group (CONVERSION 2 and raw deciles of every 3014576 pair) and showUnitRules.py 3014576 --unit mmol/l (the CONFLICT line, ratio 2).
- Helped: showReference.py, which flagged FRAGILE and showed the reference at about 200.
- Did not help: showHistory.py (no commits) and the web search.
- Outside search: "HUSLAB P -Cl kloridi viitearvot mmol/l tutkimusohjekirja" gave only itk.ee, kliinikum.ee, karolinska.se and synlab.ee. They are not Finnish, so I did not cite them.
- No Finnish URL was opened, so none worked or failed. I did not try the HUSLAB tutkimusohjekirja site directly.
- I did not read references/outsideEvidence.md before searching. It may list the right Finnish catalogue URLs, and it is what I would read first next time.
- Missed: nothing material. For a pure factor-2 conversion error the repo data is enough, and the skill could say outside evidence is optional here, as it already does for 10^n.

### fragile_reference-2 (with_skill)

- Decisive: `showPairs.py 3027238` (the CONVERSION column and the raw deciles of all siblings) and `showUnitRules.py 3027238 --unit iu/ml` (the CONFLICT line).
- Did not help: `showHistory.py` (no commits; only the base commit exists in this eval repo). `git log -S` gave the same result.
- Less useful than expected: `showReference.py`. It confirmed FRAGILE, but without the conversion it hid the cause.
- Outside sources: none searched, no URLs tried. Not needed for a unit identity.
- Possibly missed: checking whether the Finnish TPO Ab assays really differ between labs (Roche about 34 vs others about 60). That would matter only if the values still disagreed after the fix, and they did not.

### fragile_reference-3 (with_skill)

- Did not help: `showHistory.py` (the commits af2f41f and d764f59 were "not found", only the base commit exists), and the web search.
- Decided it: `showUnitRules.py 3009214` (CONFLICT ratio 2), the raw deciles and ranges against the harmonised ones in `showPairs.py 3009214`, and the worktree test.
- Outside sources: the query "S-LH lutropiini tutkimusohjekirja yksikkö IU/l viitearvot" returned sundhed.dk, regiondalarna.se, mayocliniclabs.com, viollier.ch and medlineplus. None is Finnish and none was cited. Missed: I did not try the Finnish catalogues directly (HUSLAB / HUS Diagnostiikkakeskus tutkimusohjekirja, Fimlab, Nordlab, Tykslab). A site-restricted search would likely have found an S-LH page giving IU/l, though it was not needed for a factor error.

### multi_cause-1 (with_skill)

- Did not help:
  - `findConcepts.py platelets --system Blood` only confirmed what the sibling consensus already showed. The 3024929 alternative it surfaced was not needed.
  - The web search, because no page could be opened and cited.
- What decided both pairs:
  - the "Same stem, mapping by unit" and "mapping.tsv rows" blocks of `showPairs.py`, in particular the approved unit-less rows b-tromb[] and b-basof[];
  - the deciles and reference ranges;
  - the values after the test.
- Outside sources:
  - Failed: https://fimlab.fi/en/tutkimus-2/basic-blood-count-test (redirected to the homepage) and https://mehilainen.fi/en/laboratorio/perusverenkuva-ja-trombosyytit (HTTP 429).
  - Not tried: the HUS PDF https://diagnostiikka.hus.fi/documents/20117/87781/Trombosyyttitutkimukset_2025. A HUS Ohjekirja test page (B -Trom, B -Baso) would probably have been the most reliable source.
- Missed or skipped: `showReference.py` for the new pairs. It was not needed, since both AGREE with large references (Groups 40654106, 40653984).

### multi_cause-2 (with_skill)

- Helped: `showPairs.py` decided both cases: the sibling on the same concept with the same deciles, the `b-` sibling with the same unit fix, and the unused `[ratio]` mapping row. The values after the test (AGREE) confirmed both.
- Did not help: `showWarnings.py` and `showHistory.py` returned nothing for both pairs. They were cheap, but they added nothing.
- Did not help: the WebSearch "aB-HbCO karboksihemoglobiini viitearvot % laboratorio ohjekirja" gave only non-Finnish results (acutecaretesting.org, Wikipedia, sundhed.dk, skane.se, NHS). No Finnish catalogue page (HUSLAB, Fimlab, Tykslab) came up, so I opened no page and cite none.
- Missed: I did not try a direct search in the HUS (huslab.fi) or Fimlab catalogue for "HbCO" with `allowed_domains`. It would probably have given a Finnish source for case A, though the repo evidence was already strong.

### multi_cause-3 (with_skill)

- Decisive: the CONFLICT line of `showUnitRules.py`, the raw deciles against the siblings', the "Same stem, mapping by unit" section and the `ab-` siblings (`ab-hb`, `ab-thb` on 3002173), and the `specimenSystems.tsv` rows of `ab`.
- Did not help: `showHistory.py` (no history beyond the base commit; I passed a plain part together with an exact pair and got "No row matches").
- Missed: I did no outside search. For the neutrophils it was not needed (a pure 10^3 factor). For `ab-hemoglobiini` the sibling evidence was strong, but a Finnish catalogue page for AB-Hb (e.g. HUSLAB) would have confirmed the specimen. No URLs were tried, so none failed.

### real_difference-1 (with_skill)

- Helped: `showPairs.py 3030306` (siblings, deciles, ranges, a single concept for all stems), `showReference.py` (FRAGILE, 3 pairs, the deciles of the reference), and the raw table read to see `reference_range_group`. The awk over `range_test_warning.tsv` for other `u-*[e6/l]` pairs showed the lab-limit pattern, and that decided the range ignore.
- Did not help: `findConcepts.py epithelial --system Urine` (it only confirmed the ruling out of Remap) and `showHistory.py` (no history).
- Outside sources: WebSearch for `"U -EpiPien"`, `"EpiPien" virtsa tutkimusohjekirja`, and `site:fimlab.fi "U -Solut" pienet epiteelisolut`. None of them returned a catalogue page for the code. Results were dominated by risteys.finngen.fi (not used), medlineplus and non-Finnish pages. One result was a Nordlab bulletin (nordlab.fi/wp-content/uploads/2022/04/tiedote-20220331_4.pdf) splitting U -Solut into sub-tests (U -Epit 11121, E6/l). I did not open it, so I did not cite it. No URL failed, because I opened none.
- Missed: I did not fetch the Nordlab bulletin, or a Fimlab or HUS U -Solut page, for its reference limits. A page with "pienet epiteelisolut < 1 x10E6/l" would have turned the range ignore from repo-only into sourced evidence. I also did not look up the national code number of U -EpiPien.

### real_difference-2 (with_skill)

- Helped: `showPairs.py <pair>` and `showPairs.py 40654168` (specimen OK, venous siblings, raw deciles, the lab `reference_range` per pair, the DISAGREE venous siblings), `showReference.py` (FRAGILE, 2 arterial + 1 capillary), `showWarnings.py`, and `compareWithHead.py` (no side effects).
- Did not help: all web searches. `site:fimlab.fi OR site:huslab.fi OR site:diagnostiikka.hus.fi vB-HbO2Sat` gave only the Fimlab bulletin PDF, which returned 404. Plain searches returned risteys.finngen.fi, labmed.uw.edu, pennstatehealth.org, skane.se (Swedish) and statpearls, none of them usable. `showHistory.py` returned nothing (no history).
- Missed: I didn't try the Kuntaliitto Laboratoriotutkimusnimikkeistö (the national code number of vB-HbO2Sat / vB-O2Sat), or a search for the panel page (`"vB -Verikaasut"` on fimlab.fi or nordlab.fi), which might have had the venous reference range.

### real_difference-3 (with_skill)

- What helped: `showPairs.py` (the pair, its siblings and the Group pairs with raw deciles and lab ranges) and `showReference.py` (the 3 reference pairs and their specimens). These two decided the case.
- What did not help: both web searches, the Fimlab PDF (https://fimlab.fi/wp-content/uploads/laboratoriotiedote_19_kemia_pohjanmaa_verikaasumuutos-30.1.2024-alkaen.pdf, HTTP 404), and `showHistory.py` (no commits, misleading message).
- No Finnish source worked. risteys.finngen.fi came up first and was not used.
- What I missed: I did not try `site:terveyskirjasto.fi` or a search on `vB-HbO2Sat` / "happisaturaatio laskimoveri" in HUS pages. A Finnish venous reference range, such as the 64–80 % already in the data, would have backed the Ignore warning from outside the repo. I also did not search for the national code number (Kuntaliitto).

### split_concept-1 (with_skill)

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

### split_concept-2 (with_skill)

- Did not help: the two web searches (`"E -Kokojakauma" OR "E-RDW" punasolujen kokojakauma laboratorio ohjekirja`, `"E -RDW" punasolujen kokojakauma tutkimusohjekirja`). They returned medlineplus, Wikipedia, kantesti.net, karolinska.se and skane.se (not Finnish catalogues) and risteys.finngen.fi (excluded). No pages were opened, so none are cited. `showWarnings.py` and `showHistory.py` gave nothing for a MISSING pair (expected, but noisy).
- Helped: `showPairs.py 3002385 3019897` (siblings per concept, deciles, ranges) and the test (`compareWithHead.py`: AGREE, KS 0.1, D5 -0.009).
- Missed: the national code list (Kuntaliitto) number for E -RDW, which would be the most precise search term. outsideEvidence.md does not say where to look it up. I did not try a specific lab catalogue (HUSLAB, Fimlab, TYKSLAB) by site search.

### split_concept-3 (with_skill)

- Helped: showPairs `/^u-ph/` (deciles and both concepts side by side), the mapping.tsv rows of u-ph., and the test itself (S2 showing SharedProperty settled the choice).
- Did not help: the web search (Finnish strip screening sheet on peda.net, Swedish Karolinska and Region Värmland pages). I opened none of them and cited none. Deciles did not help either: the 0.5-step distributions are the same for both concepts.
- Missed: I did not try the Finnish national lab code list (Kuntaliitto/THL "Laboratoriotutkimusnimikkeistö") or HUSLAB / Fimlab / Tykslab catalogues for "U -pH" against strip methods. That could have said whether U -pH is measured by strip, which would justify 3022621 on method grounds rather than only by consistency.
- No URLs failed. I did not fetch any.


## 6. First change

### fragile_reference-1 (with_skill)

- Make showReference.py print, for each reference pair, its CONVERSION, raw deciles and any CONFLICT rule of its concept.
- Make it add a hint line when every reference pair shares one concept with a CONFLICT, e.g. "reference pairs share concept 3014576 with CONFLICT x2: the fix is likely on the reference, not the case pair".
- That one output would have shown the cause directly, without cross-reading three scripts.

### fragile_reference-2 (with_skill)

- Add CONVERSION (with a CONFLICT flag) and raw deciles to the reference table of `showReference.py`. Add one line to the errors.md Values mismatch first check: "symmetric log10_D5 in a FRAGILE reference -> find the reference pair with a conflicting conversion and fix it; add it to --expect/--case".

### fragile_reference-3 (with_skill)

- Make `showReference.py` print, for each reference pair, its CONVERSION, raw D5 against harmonised D5, and a CONFLICT flag when a concept rule overrides the property rule. With FRAGILE, it should also point out the pair whose harmonised values move away from its raw values. This case would then be decided from one command.

### multi_cause-1 (with_skill)

- Define how to handle a multi-cause group end to end, in SKILL.md §1/§4 and the report template. Options:
  - either one scenario per sub-case with worktree names per sub-case (e.g. `A-S1`, `B-S1`), and accept-fix removing only the worktrees of the accepted sub-case;
  - or explicitly allow one combined scenario when every sub-case has a single high-confidence fix, with a template section per sub-case.
- Today "split it and say so" cannot be carried out with accept-fix as written.

### multi_cause-2 (with_skill)

- Add a short "Split request" section to SKILL.md. Each cause is its own case with its own worktree and scenario names. Write one report per case in the same output (Case A, Case B), and run `compareWithHead.py --case` with only that case's pairs. "Next" lists one accept-fix per case, and accept-fix may apply them one after the other, one commit each. The Preconditions should allow the worktrees of the other cases of the same request.

### multi_cause-3 (with_skill)

- Add a section to SKILL.md on mixed-cause input: how to split the request, how to name the worktrees, the report layout (one report with Case A/B sections, a Recommended scenario per case), and `Next:` with one accept-fix and one commit per case.

### real_difference-1 (with_skill)

- Make "Fixed" in `compareWithHead.py`, and the rule in errors.md "The problem of a pair", treat the range warning like the KS warning: a pair is fixed only when every finding behind its WARNING is either gone or ignored. Today ignoring the KS finding alone counts as fixed while the range warning stays open, and the ranking rule "fewest changes first" then pushes the reviewer toward an incomplete fix.

### real_difference-2 (with_skill)

- In errors.md, Values mismatch, add the rule for mixed-specimen Groups: the pair's own lab-reported `reference_range` and `range_match` = 1 count as Finnish evidence for Ignore warning ValuesMismatch; ignoring a WARNING pair has no side effects; and the DISAGREE siblings of the same specimen are a separate case. This would have decided the case without the fruitless web searches.

### real_difference-3 (with_skill)

- Add a "specimen-mixed reference" first check to errors.md, Values mismatch, and back it with a flag in `showReference.py`: "if no reference pair shares the pair's `has_system`, and the raw deciles match the same-concept siblings and the lab's range, the scenario is Ignore warning ValuesMismatch; an ignored WARNING stays WARNING and moves no pair." With that, this case would have needed two script calls and no reading of the R code.

### split_concept-1 (with_skill)

- Rewrite the first check of MISSING in errors.md, and its pitfall, to set an order of evidence:
  1. The concept of the same TEST_NAME's other units (one TEST_NAME per concept within a property, or SharedProperty follows).
  2. The method or specimen named in the TEST_NAME.
  3. Only then the concept most siblings of the stem use.
- Today the pitfall says "take the one most siblings of the same stem use", which in this case picks the concept that breaks an approved pair.

### split_concept-2 (with_skill)

- Make `showPairs.py` find siblings for a MISSING pair beyond the exact stem: substring and synonym matches on the TEST_NAME (or a `--like` option), grouped by concept with records. Today the main first check in errors.md for MISSING ("how the same stem is mapped") gives nothing when the names differ, which is the usual case for Kanta free-text names.

### split_concept-3 (with_skill)

- Add to errors.md MISSING a precedence rule: "First, the concept of the same TEST_NAME's other units (another concept with the same has_property raises SharedProperty); then the concept most stem siblings use." Have showPairs print that existing row prominently for a MISSING pair.


## 7. After the grade

### fragile_reference-1 (with_skill)

- **Faster:** the first check of errors.md "Values mismatch" already pointed the right way:
  - "with 2-3 pairs, one wrong pair can make right pairs disagree. When the pair is right and another pair of its reference is off, fix that pair instead";
  - "a concept rule that overrides the property rule with another factor (showUnitRules.py, CONFLICT ...)".
  Following them in that order (showReference, then showUnitRules on the reference's concept) took 3 calls. If showReference.py printed each reference pair's CONVERSION and CONFLICT (section 6), it would have taken 1.
- **Safe to skip:**
  - the web search: a factor of exactly 2 in a concept rule that conflicts with the property rule is a pure conversion error, like the 10^n case the skill already exempts. Suggested line for SKILL.md, "Outside evidence ... not needed when": "... or a concept rule that conflicts with the property rule by a plain factor";
  - showHistory.py on the case pair: the fix is in a rule, so the rule's `git log -S` is the history that matters.
- **More than needed:** nothing in the confidence. "High" fit, because the raw deciles of the reference matched the case pair and S1 matched every expectation. In the report, the "Ruled out" list (Fix unit, Remap, Ignore warning, Overwrite target unit) could have been one line each with less text. They were ruled out by the same single fact: the case pair's raw values are right.
- **What kept me from a wrong answer, and what would if the fix had been elsewhere:**
  - Comparing raw deciles (not harmonised values or statuses) across the case and reference pairs. That showed b-cl was right and p-cl was off. The tempting wrong answer was to Ignore the b-cl warnings or Remap b-cl, which treats the symptom.
  - Writing the reference pairs into `--expect` before the edit. If S1 had left p-cl or kloridi,plasma off, the DIFFERS would have shown it. A fix that turned only b-cl green could have hidden a wrong reference.
  - If the right fix had been on the case pair (e.g. b-cl raw values off by 2 while the references matched each other in raw), the same raw-decile comparison points to Fix unit of b-cl instead. The AGREE of kloridi,plasma would then be real, not shared doubling. The rule to write down: "decide which side is wrong from raw deciles and Kanta ranges, never from which pair is DISAGREE."

### fragile_reference-2 (with_skill)

- Faster: the "Values mismatch" first check already names the right order: (1) `showReference.py` for FRAGILE, (2) the raw deciles against the siblings', (3) `showUnitRules.py` CONFLICT. If `showReference.py` printed CONVERSION and a CONFLICT flag per reference pair, one call would have found the cause. Today it takes three (`showReference.py`, `showPairs.py <concept>`, `showUnitRules.py`).
- Skipped safely: `showWarnings.py` on three search terms (only the KS and range rows mattered), `showHistory.py` and `git log -S` (no history in the repo), and a careful read of errors.md beyond the Values section. Outside evidence was rightly skipped.
- More than the case needed: little. One scenario at high confidence was right, and the skill's "one scenario is enough at high confidence" saved worktrees. Writing out ruled-out scenarios (Ignore warning, Fix unit, Remap, Overwrite) in the report is report work, not test work, and is cheap.
- What would have kept me from a wrong answer if another fix were right:
  - The most tempting wrong answer here was Ignore warning ValuesMismatch, on the background knowledge that "TPO Ab assays differ by lab". The errors.md rule "Ignore warning ... only with evidence that the difference is real ... never from background knowledge alone" blocks it. Keep that rule prominent.
  - If the CONFLICT had been absent (e.g. a wrong property rule, or a real assay difference), the guard is the raw deciles of every pair of the reference side by side. A pair whose raw values agree but whose harmonised values don't means a conversion; raw values that disagree by a non-10^n factor mean the assay or the population (then Finnish catalogue limits would be needed).
  - compareWithHead's "Fixed" plus the expected.tsv for **all** reference pairs, not only the input ones. If I had expected only the two input pairs, a fix that moved them to AGREE by breaking the third pair would have looked fine. The skill should say to put every reference pair of a FRAGILE reference in `--expect` and `--case`.

### fragile_reference-3 (with_skill)

- **Faster:** the path that worked was `showReference.py` (FRAGILE), then `showPairs.py <concept_id>` (the odd CONVERSION 2), then `showUnitRules.py <concept_id>` (CONFLICT). One rule in SKILL.md would have made it two commands: "On a values or range warning, run `showPairs.py <concept_id>` and `showUnitRules.py <concept_id>` first. A CONFLICT on a unit used by a reference pair is the usual cause; test deleting it." Better still, `showReference.py` could print the conversion and CONFLICT flag of each pair (my first change), and the case would be read from one output.
- **Could have skipped safely:** the web search. errors.md already says outside evidence is "not needed when the error is about a concept … or a pure 10^n factor". It should also say "or a concept rule that conflicts with the property rule of the same unit": a factor ×2 between `iu/l` and `[iU]/L` cannot be justified by any catalogue. `showHistory.py` and the second `showWarnings.py` in the worktree added nothing either: `compareWithHead.py` already lists the warning rows removed.
- **More than the case needed:** nothing in the confidence. High was right, because the CONFLICT, the raw deciles and the test all agreed. The "Left out" points on the female ranges and on the Group staying small were extra. They are true, but they are not findings of this case.
- **What would have kept me from a wrong answer, had the right fix been another scenario:**
  - The guard that mattered was refusing Ignore warning RangesMismatch on the two named pairs. That was the tempting answer, since their values were close and LH ranges really differ by cycle phase. errors.md's "never ignore the range warning then" (when a factor is involved) and "When the pair is right and another pair of its reference is off, fix that pair instead" held me there. That deserves a stronger line: "In a FRAGILE reference, never ignore a warning of a case pair before checking the conversion of every other pair."
  - If the ×2 had been real (e.g. a lab reporting in another unit), the raw deciles would have been half of the siblings' and the ×2 would have brought them together. The test is to compare raw against harmonised deciles across the reference: a right conversion brings pairs closer, a wrong one pushes them apart. Here raw D5 4.4 was already between 5.7 and 7.2 (all three within 0.25 log10), and ×2 pushed it out.
  - Requiring the expected status of all reference pairs (not only the named ones) in `expected.tsv` also guards against a fix that clears the named pairs by moving the reference onto a wrong pair.

### multi_cause-1 (with_skill)

- What got me there fast: one `showPairs.py` call on both pairs. Its "mapping.tsv rows of these TEST_NAMEs" block showed that the unit-less rows b-tromb[] -> 3007461 and b-basof[] -> 3006315 are approved, and "Same stem, mapping by unit" showed 21492791 used only once. That alone decided both causes.
- A skill rule would have made it immediate: "first compare the pair with the approved row of the same `TEST_NAME` (other unit or no unit) and the same stem + unit; if they agree on one concept and the deciles match, that is the scenario." This is the step-2 shortcut for MISSING, PropertyUnitMismatch and SpecimenMismatch alike.
- What I could have skipped safely:
  - The web search and the two fetches. SKILL.md already says outside evidence is "not needed when the error is about a concept", and the sibling consensus was overwhelming: 8 and 17 `e9/l` siblings plus the unit-less row. The skill could say explicitly: "skip outside evidence when the same `TEST_NAME` (another unit) and ≥3 stem siblings with the same unit are approved on the concept and the deciles match".
  - `findConcepts.py`.
  - Reading accept-fix.
- More than the case needed: nothing in the confidence. High was right, and one combined scenario was enough. The "Ruled out" list (8 bullets) was longer than useful. For a high-confidence restore, one line per sub-case ("Add conversion / Fix unit / Ignore: not applicable, the concept is wrong / the row is missing") would do.
- Reading the side effect correctly: I called the b-baso[e9/l] WARNING -> AGREE a "reference change only" and a return to normal, which matches the grade. The skill could say that a sibling turning AGREE after the fix supports the fix.
- What would keep me from a wrong answer if a cause needed another scenario:
  - Splitting the causes first and evaluating each pair against its own expected line. `expected.tsv` per pair plus `compareWithHead.py` would have shown a DIFFERS for one pair even inside the combined S1.
  - In a combined scenario, one failing sub-case hides behind the other's success in "Fixed: yes/no". I would have had to split it into separate worktrees then.
  - The skill should require this: combine sub-cases only when each has a single high-confidence fix. Otherwise give each sub-case its own worktrees (`A-S1`, `B-S1`, ...).
  - Not trusting an existing `APPROVED` = `TRUE` row (b-tromb[e9/l] -> 21492791) because it is approved. The empty history and the stem consensus were what exposed it.

### multi_cause-2 (with_skill)

- **What misled me:** I read "If the group mixes causes, split it and say so" as "split into separate scenarios". I never checked that accept-fix takes one scenario and then removes all the worktrees. Had SKILL.md said "a user request is accepted as one scenario; when it holds several independent causes, put their fixes together in one scenario (S1)", I would have built one worktree straight away.
- **What would have been faster:** one combined S1 (Approve plus Fix unit). That is one worktree and one rerun instead of two, and `compareWithHead.py --case` with both pairs would have said "Fixed: yes" directly. I would not have needed the "yes (for this pair)" workaround or two report sections. The "Fixed: no (... still MISSING)" from each scenario was the warning sign, and I explained it away instead of acting on it.
- **What I could have skipped safely:**
  - The web search for aB-HbCO. The sibling consensus and the tested values carried the decision, and the skill already says outside evidence is "not needed when ... the repo evidence is strong".
  - `showWarnings.py` and `showHistory.py` for a NOT-APPROVED pair and a MISSING pair. Both came back empty. For these two statuses they could be optional.
  - The extra `showPairs.py` call on the regex stems. The first call already showed the `osuus` unitFix precedents and the approved `[ratio]` row.
- **Confidence:** "high" for each fix was right. What was overstated was "Fixed: yes" in each Summary, given that each scenario alone leaves half the request broken. The case-level answer was "no" for both S1 and S2.
- **How to package a two-cause request:**
  - Default: one combined scenario S1 that holds every independent fix of the request. Its Changes and Decisions for you are listed per pair, so the user still reviews each fix on its own. This fits the current accept-fix and makes one commit.
  - Split into separate scenarios only when the fixes interact or one is uncertain. Then add an S2 or S3 that leaves out the uncertain part, ranked below S1.
  - Optional change to accept-fix: allow `accept-fix S1 S2` when the scenarios touch different rows. It would merge their table edits, rerun once, check the combined result against the union of the expectations, and only then remove the worktrees.
  - The Preconditions line "no `.worktrees/` left from another case" then needs no change.
- **Line to add to SKILL.md, step 3:** "Several independent causes in one request: test them together in one scenario (accept-fix applies one scenario); report each cause's evidence and decisions separately inside it."

### multi_cause-3 (with_skill)

- **What would have got me there with less effort:** a rule in SKILL.md like "a request with N independent causes is tested and presented as one combined scenario S1 (all the fixes), which must restore every case pair; the per-cause scenarios are optional diagnostics". I found both causes in one `showPairs.py` call. What cost me the grade was the packaging, not the diagnosis.
- **What I could have skipped:** the separate per-cause worktrees. One worktree with both edits would have run once, and `compareWithHead.py --case <all 17 pairs> 40654088 3002173 3006184` would have given one Fixed: yes for the whole request. The two worktrees did not interfere, since they touch disjoint tables, concepts and Groups. The long "Ruled out" lists (8 items) and the full evidence tables per case were more than this case needed: both causes were high-confidence after one check each (a CONFLICT line; sibling consensus plus `specimenSystems.tsv`).
- **Confidence and evidence:** the confidence was right (high for both), and skipping outside sources was fine. What was missing was a check on the whole request: I asked "is each cause fixed?" but not "does the scenario I recommend as S1 fix every pair the user gave?". `compareWithHead.py` should be run with all the input pairs, and "Fixed: yes" must mean the whole input. A per-cause run should print "partial: N of M input pairs".
- **Packaging (my recommendation):** make S1 the combined scenario (Case A + Case B edits), Recommended. Keep per-cause scenarios only when a cause is uncertain or has real alternatives, so the user can drop one part. The report can still have Evidence subsections per cause, and the commit body can list both causes. If one commit per cause must be kept, change accept-fix to accept several scenarios with disjoint table edits (`accept-fix S1 S2`): apply both, rerun once, verify, then remove the worktrees. Or let it remove only the accepted worktree. But "one combined S1" is the smaller change and matches "one case is one commit", treating the user's request as the case.
- **Proposed lines:**
  - SKILL.md section 3: "When the input has several independent causes, S1 combines the fixes of all of them; test single-cause scenarios only when one cause is uncertain."
  - SKILL.md section 5: "Run `compareWithHead.py --case` with every input pair; a scenario that does not fix all of them is at most an Alternative."

### real_difference-1 (with_skill)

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

### real_difference-2 (with_skill)

- What led me there fastest: the line in errors.md, Values mismatch, "A Group that mixes specimens (e.g. Oxygen saturation 40654168: arterial, capillary, venous) has specimen-driven warnings that are not mapping errors". It named this exact Group. Together with `showPairs.py` (prefix `vb` OK on the venous concept, `%` x 1, raw deciles 40-95 %, lab range 65-80 %) and `showReference.py` (2 arterial + 1 capillary), it settled the case in three calls. A short "real difference" check before the scenario list would make this the default path: same specimen as the concept, conversion x 1 with a non-10^n `log10_D5`, `range_match` = 1 against the pair's own lab range, and a reference of another specimen. When all four hold, go straight to Ignore warning ValuesMismatch.
- What I could have skipped safely: all the web searches. No catalogue page could have changed the answer, because the lab-reported range of the pair is already Finnish evidence of the specimen and its normal values. outsideEvidence.md says "Search when the case turns on ... a real difference (an Ignore warning)". That pushed me to search. It should add "unless the pair's own `reference_range` and `range_match` = 1 already show it". `showHistory.py` and the precedent awk were also cheap but carried nothing.
- Confidence and evidence: high was right. Writing "no Finnish source found" in the report undersold the evidence, since the Kanta reference ranges come from Finnish labs. The evidence table, with five reference and sibling pairs, was a bit more than needed. The case pair plus the reference deciles and ranges would have done.
- What kept me from a wrong answer, and should be written as a rule:
  - Check `log10_D5` before any conversion change. -0.14 is not a 10^n, molar mass or factor-2 shift, so Fix conversion or Fix unit would only rescale real venous values toward arterial ones and hide the difference.
  - Check `range_match` = 1 against the pair's own lab range. A pair that agrees with its own labs' limits is not mis-converted.
  - Check the prefix against `has_system` and the concept's system. A Remap to the arterial or capillary concept would make the KS agree, but it would put venous values on an arterial concept, which is wrong for every user downstream.
  - Suggested rule for errors.md: "Never Remap or change a conversion only to make the KS agree: if the prefix matches the concept's system, the conversion is x 1 with a non-10^n `log10_D5`, and `range_match` = 1, the difference is real (Ignore warning ValuesMismatch or report)."

### real_difference-3 (with_skill)

- **What led there fastest:** `showPairs.py` (prefix `vb` / Blood venous OK, raw deciles, lab range 64–80 %, range_match 1) and `showReference.py` (3 pairs, all arterial or capillary). Together they settled the case in two calls. The pitfall line in errors.md, "A Group that mixes specimens (e.g. Oxygen saturation 40654168: arterial, capillary, venous) has specimen-driven warnings that are not mapping errors", named the cause outright. If errors.md listed the specimen-mixed reference as the first check for Values mismatch, instead of as a pitfall at the end, I would have gone straight to the right scenario.
- **What I could have skipped safely:**
  - The two web searches and the PDF fetch. The repo evidence was already strong, and outsideEvidence.md says a missing Finnish source does not lower confidence. A Finnish catalogue would only have repeated the venous range that is already in the data.
  - The grep of the R code to check what an ignored WARNING ends as. One line in errors.md would replace it.
  - `showHistory.py`.
- **Confidence:** high was right. The rule "Confidence is about the error the case aims to fix" held: the mapping is right and the difference is physiological. The evidence step went beyond what was needed only in the web searching.
- **What kept me from a wrong answer:**
  - `log10_D5` was -0.135: no 10^n factor and no molar mass, so there was nothing to "Fix conversion".
  - The deciles match the same-concept venous siblings (vb-o2hb, b-hbo2sat), so the values are typical for the concept, not off.
  - The lab's own reference range (64–80 %) fits the values, and range_match is 1.
  - The `vb` prefix checks OK against Blood venous, so a remap to arterial 3014007 would have made a SpecimenMismatch.
  - The skill could make these four checks an explicit rule against hiding a real difference. errors.md, Values mismatch: "Do not Fix conversion or Remap when `log10_D5` is not near a whole number or molar mass, the raw deciles match the same-concept siblings, and the lab range fits: the difference is real (specimen, population) -> Ignore warning ValuesMismatch." Also a line under Guardrails: "a conversion or remap that only moves the values closer to the reference, without a unit or specimen reason, hides a real difference."

### split_concept-1 (with_skill)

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

### split_concept-2 (with_skill)

- **Faster:** the pitfall in errors.md MISSING ("two concepts that differ only in the method can both have approved pairs (e.g. RDW 3002385 and 3019897 ...): take the one most siblings of the same stem use") decided the case once I had found the siblings. What was slow was finding them. A `showPairs.py` sibling search by name parts or synonyms (kokojakauma / rdw / punasolu), grouped by concept with records, would have shown the split and the majority in one call. That is the change that saves the most time.
- **Could have been skipped safely:** both web searches. outsideEvidence.md already says to search when "the method (two concepts that differ only in the method)" is at stake, but a Finnish page would not have told 3002385 from 3019897: labs never say "by Automated count", and all RDW is automated. When the two candidates differ only in a LOINC method that every Finnish lab uses, the search cannot change the answer. Add that to the "Not needed" list. `showWarnings.py` and `showHistory.py` on a pair with no rows could also be skipped: `git log -S` already covers a lost row.
- **More than needed:** nothing in the confidence. High was right: the deciles, the ranges and the test all agreed. The concept comparison table in the report is longer than the decision needed. One line with each concept, its pair count and its records, plus the `kokojakauma` names on each, was enough.
- **What would have kept me from a wrong answer if the right concept had been 3019897:** the values could not tell them apart (both AGREE, same deciles), so only the naming precedent could. What would protect it:
  1. Weigh the siblings by **name similarity**, not only by records. Here the closest names (`e-erytrosyytit,kokojakauma`, `e-punasolujenkokojakauma`, `erytrosyytit,kokojakauma`) are on 3002385. But `e-rdw,kokojakauma` is on 3019897, so a lab-specific naming could point the other way.
  2. Look at the **lab or source of the records** when the data gives it (the same lab codes should go to the same concept). The skill has no tool for this today.
  3. Test the alternative concept as S2 when the siblings split and the closest-named sibling is on the minority concept. The SKILL rule "one scenario is enough at high confidence" should not apply then, and the Decisions line should say the choice was a precedent, not evidence from the values.
  Without one of these, a majority rule by records would have picked 3002385 confidently and wrongly. The test (AGREE either way) would not have caught it.

### split_concept-3 (with_skill)

- **Faster:** the deciding fact was one line of showPairs on the exact pair: "mapping.tsv rows of these TEST_NAMEs", which showed `u-ph.	ph	3022621	TRUE`. Had the MISSING rule in errors.md said "if the same TEST_NAME has a row for another unit, Map to that concept (one scenario, high confidence)", I would have gone straight there. I would have skipped the `/^u-ph/` sweep, the grep/awk and the web search.
- **Could have skipped safely:** the web search. It could not decide a choice between two method variants that are in the same Group with the same unit and identical deciles. SKILL.md already says "one scenario is enough at high confidence", and testing S2 was more than the case needed. In my case it was useful only as a demonstration of the SharedProperty trap. A rule that predicts SharedProperty (same TEST_NAME, same has_property, other concept) would make S2 a "Ruled out" line without a worktree.
- **Confidence / evidence:** "high" was right, but it rested on precedent and the test, not on the method. The paragraph on the deciles and the Group could be one line ("values cannot tell the concepts apart; same Group, same unit").
- **If the right fix had been the other concept** (e.g. u-ph.[ph] itself wrongly on 3022621): the consistency rule would have carried the error forward. What would have caught it: (a) treat the same-TEST_NAME row as a precedent to check, not as ground truth. errors.md already says "a precedent can itself be wrong"; that check should be concrete here: does the precedent row have Kanta records and an AGREE values status? u-ph.[ph] has no records, so it was never value-checked. (b) Outside evidence on the method: a Finnish catalogue page saying whether U -pH is a strip or a meter measurement. That is the only evidence that tells the two concepts apart. (c) If the evidence pointed to 3015736, the scenario must move both rows of the TEST_NAME together (u-ph.[] and u-ph.[ph]) to avoid SharedProperty, and list the change of the existing approved row under Decisions for you. S2 as I tested it (one row only) could never have passed, so a wrong-way precedent would have looked "confirmed" by a test that was biased by construction.
