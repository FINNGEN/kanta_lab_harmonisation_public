## 1. Time lost
- `showReference.py 3004410 | head` raised a BrokenPipeError traceback (line 75, `print("|" + "---|" * 9)`). It was harmless, but noisy.
- `showPairs.py -- b-hba1c --min-n 50000` read `--min-n` as a pattern and `50000` as a concept id (`ids = ['50000'], patterns = ['b-hba1c', '--min-n']`), so the filter did nothing. Options placed after `--` are not parsed.
- Outside evidence: the hyvaep.fi PDF was compressed and WebFetch could not read its text. The copy of the PDF that WebFetch saved is outside the case repo, so I could not open it. Searching for the exact Kanta name "B -Hemoglobiini-A1c" found nothing; the useful code was "B -HbA1c".
- `grep -c mmol/mol DATA/3_Target/*.tsv` failed because the files are in subfolders (`3_Target/4_BuildTargetTable/targetTable.tsv`). I lost a step finding out whether `mmol/mol` is a known target unit.

## 2. Unclear instructions
- SKILL.md step 4.4: "Rerun from the step that reads the edit ... then 7". It does not say whether `run.sh` of step 4 also runs 5. I ran 4 and 5 separately (and skipped 7 as instructed).
- errors.md, PropertyUnitMismatch: "**Remap** to the concept of the property the unit says". Here the unit (mmol/mol) literally says Substance Fraction, which is the current concept. The right fix was to remap to the concept the siblings use (Mass fraction 4548-4, with a concept rule that converts mmol/mol to NGSP %). I followed the sibling convention instead.
- errors.md, MissingConversion: "Overwrite target unit (no target unit, or a wrong one ...)". It gives no guidance for a concept with no Group: the fix then ends "Not compared", which is legal but weak. I ranked that scenario low myself.
- tableFormats.md says `HARMONISED_UNIT` must be written "exactly as in `targetTable.tsv`", but `harmonisedUnitOverwrite.tsv` already holds units that are not there (e.g. `°c`). For S2 I wrote `mmol/mol` without being sure it is allowed. Validation passed.

## 3. Missing scripts
- A "siblings" view: every approved pair of the same analyte or concept, grouped by `concept_id` and unit, to show at once that 70 pairs use 3004410 and only 1 uses 40762352. `showPairs.py <concept>` lists the mapping.tsv rows but not counts per concept.
- A helper that makes the worktree and applies a row edit (`setMapping.py TEST_NAME UNIT concept_id` and `addRow.py <table> ...`). I wrote the awk and copy by hand, and once wrote the scratch file to /tmp by mistake.
- A runner for steps 4 and 5 in every worktree in parallel that reports the exit codes and diffs the validation.md against HEAD. I wrote it as a shell function.

## 4. Gotchas
- errors.md (PropertyUnitMismatch): HbA1c in mmol/mol is mapped to 3004410 (4548-4, Mass fraction) with the concept rule `(X+23.50)/10.93` to NGSP %. 40762352 (59261-8, IFCC Substance Fraction) has no rule and no Group: remap to 3004410 rather than add rules.
- errors.md (general): a concept with no LOINC Group makes the fixed pair "Not compared: only one pair per group". Prefer the concept of the siblings that is in a Group.
- errors.md (Values mismatch): remapping a large pair into a Group changes the reference of every pair of the Group (here b-hba1c[mmol/mol] KS 0.3 -> 0.1). This is an expected side effect.
- tableFormats.md: the target tables are under `DATA/3_Target/4_BuildTargetTable/targetTable.tsv`, not `DATA/3_Target/*.tsv`.
- outsideEvidence.md: search the short Finnish code (`B -HbA1c`), not the long Kanta name (`b-hemoglobiini-a1c`). The long names are free-text variants and catalogues do not use them.
- outsideEvidence.md: hyvaep.fi PDFs are compressed and WebFetch cannot read them as text. Use HTML catalogue pages (Fimlab) instead.

## 5. Evidence
- Helped: `showPairs.py b-hemoglobiini-a1c` (it showed the mapping.tsv rows of the concepts: 70 siblings on 3004410), `showUnitRules.py 3004410 --unit mmol/mol` (the existing rule), `showWarnings.py` (the hidden MissingConversion warning), and `compareWithHead.py`.
- Did not help: `findConcepts.py A1c` (40 rows, mostly SNOMED and device concepts; 3004410 was already known). `showHistory.py` returned 0 commits.
- Outside sources: Fimlab worked (https://fimlab.fi/en/the-most-common-examinations/blood-glucose-tests/ , https://fimlab.fi/en/tutkimus-2/blood-glucose-test ; "B-HbA1c 20–42 mmol/mol (4.0–6.0 %)"). The search summary was enough, and I did not fetch those pages myself. https://www.hyvaep.fi/uploads/2026/01/hemoglobin-a1c-vieritesti-1.1.pdf failed: the PDF text could not be extracted. I did not try HUSLAB, Nordlab or ISLAB.
- Missed: I did not run `hecate.py` to check whether 40762352 is standard and valid, or whether LOINC lists mmol/mol as the example unit of 59261-8. That would have strengthened the S2 discussion.

## 6. First change
- In errors.md under PropertyUnitMismatch, add a first check: "how are the other pairs of the same analyte and unit mapped (`showPairs.py`, the mapping.tsv rows of the concept)? If they use another concept that has a rule for this unit, Remap to it". Back it with a counts-per-concept summary in `showPairs.py`. This would have settled the case in one step.

## 7. After the grade
- What would have been faster: a "sibling consensus" check at the top of step 1. When nearly every pair of the same analyte and unit (70 of 71) sits on one concept and the flagged pair is the only outlier, Remap to the consensus is the default scenario. The first `showPairs.py` output already made that plain. The concept summary in that output ("approved pairs (records)" per concept, as `findConcepts.py` prints it) would have made it a one-line read.
- What I could have skipped safely: `findConcepts.py A1c` (40 rows of noise), the second web search, and the attempt to fetch the hyvaep PDF. One Finnish source confirming B-HbA1c in mmol/mol was enough. S2 also mattered little: it was tested for completeness and was never a real contender. For a high-confidence remap, the skill could allow a single scenario plus the ruled-out list.
- Confidence: "high" was right, but it came from the repo data (sibling consensus, an existing concept rule, values that AGREE after the remap), not from outside evidence. The outside evidence only confirmed that the unit and range are normal. The report could say which evidence carried the decision instead of weighing everything equally.
- A side effect to read correctly: the b-hba1c KS shift (0.3 -> 0.1) looked like a side effect, but it was the reference returning to normal. The skill could say: "a reference shift in the same Group that improves agreement, caused by the case pair rejoining, is expected".
- What would have kept me from a wrong answer if the right fix had been different:
  - The values test after the remap (AGREE, log10_D5 ≈ 0, range_match 1) is the real check. If S1 had given DISAGREE or a whole-number log10_D5, the consensus would have been wrong for this pair (another unit or specimen). The skill should make "the remapped pair AGREEs with its new Group" a requirement for **high** confidence.
  - An outlier is not always the mistake: if the outlier concept had a Group and a unit rule while the siblings were the broken ones, consensus would mislead. Checking `showHistory.py` for the siblings, and checking that the consensus concept already has a rule for the unit, guards against that.
  - For a different specimen or method (e.g. a `vieritesti` point-of-care pair, or a true IFCC-only reporting), the Finnish source on the specimen and method would decide. So keep outside evidence mandatory, but make it short when the repo evidence is strong.
