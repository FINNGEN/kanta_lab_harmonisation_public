## 1. Time lost
- Outside evidence: I ran two web searches and fetched one PDF, and none of it gave a usable source. The query `"vB-HbO2" oksihemoglobiini laskimoveri viitearvot` returned risteys, Swedish, Norwegian and Estonian pages. A `site:huslab.fi OR site:fimlab.fi OR site:nordlab.fi "vB-HbO2"` search found only a Fimlab bulletin PDF, and fetching it returned 404.
- I had to work out what status the pair would end with after the Ignore warning, to write `--expect`. The skill does not say, so I grepped `SCRIPTS/5_EvaluateHarmonisedData/README.md` and `evaluateHarmonisedKantaAgregatedTable.R`. The answer: an ignored KS WARNING stays `WARNING`, and only an ignored DISAGREE goes back into the references.
- The same grep was needed to tell whether S1 would move other pairs. It would not, because a WARNING pair is already in the references.

## 2. Unclear instructions
- errors.md, Values mismatch pitfall: "a DISAGREE pair is left out of the references; ignoring it puts it back and moves the other pairs." It does not say what happens when you ignore a WARNING: no reference change, and the status stays WARNING. I read the R code to find out.
- SKILL.md step 4: "every scenario tested **as accepted** (... `ignore` = `TRUE` for an Ignore warning)". It gives no expected status for an ignored values warning. I guessed `APPROVED|WARNING` and checked it in the code.
- tableFormats.md shows `setRow.py SharedProperty --key ...` as the only warning example. It does not say whether the label `ValuesMismatch` works as the table name for `ks_test_warning.tsv`. I tried it and it worked; the doc should say so, along with the alias for `range_test_warning.tsv`.
- SKILL.md says an Ignore warning needs "evidence that the difference is real", and outsideEvidence.md says "No Finnish source found does not lower the confidence when the repo evidence is strong". Together these are fine, but nothing says which repo evidence is enough for an Ignore warning ValuesMismatch. I used: the prefix matches the concept's system, the deciles match the same-concept siblings, the lab range fits the specimen with range_match 1, and the reference contains only other-specimen pairs.

## 3. Missing scripts
- `showWarnings.py 40653482` (a Group id) returned "No row matches", although SKILL.md says every script takes "a `concept_id` or Group id". I wanted every warning of the Group, to find the mirror pair ab-hbo2[%]. I got it from `showPairs.py 40653482` instead.
- `showReference.py` lists the concept_name of each reference pair but does not flag when the reference has no pair with the tested pair's `has_system` (here, all arterial or capillary against a venous pair). A "SPECIMEN-MIXED: 0 of 3 reference pairs share Blood venous" line would have decided the case in one call.
- `showHistory.py 'vb-hbo2[%]'` prints "No row matches ['vb-hbo2[%]']. A plain term is a part of TEST_NAME..." when the pair exists but has no commits. That reads like a selection error. It should print "no commits for vb-hbo2[%]".

## 4. Gotchas
- errors.md (Values mismatch): "Ignoring a KS WARNING (not DISAGREE) keeps `values_status` = WARNING (shown '(ignored)') and moves no other pair, since a WARNING pair is already in the references; expect `APPROVED|WARNING`."
- errors.md (Values mismatch): "In a Group that mixes specimens, a venous pair and the large arterial pair it is compared with show mirror warnings (same KS, opposite-sign `log10_D5`); ignoring one does not clear the other; each is its own case."
- errors.md (Values mismatch): "Venous siblings with fewer than 1000 values are left out of the reference, so a large venous pair can be tested only against arterial and capillary pairs; check the specimens of `showReference.py` before suspecting the mapping."
- outsideEvidence.md: "Blood-gas codes (vB-HbO2, vB-HbO2Sat) have no catalogue page found by `site:` searches of huslab.fi, fimlab.fi or nordlab.fi; Fimlab `wp-content/uploads/laboratoriotiedote_*.pdf` links from search results can 404."

## 5. Evidence
- What helped: `showPairs.py` (the pair, its siblings and the Group pairs with raw deciles and lab ranges) and `showReference.py` (the 3 reference pairs and their specimens). These two decided the case.
- What did not help: both web searches, the Fimlab PDF (https://fimlab.fi/wp-content/uploads/laboratoriotiedote_19_kemia_pohjanmaa_verikaasumuutos-30.1.2024-alkaen.pdf, HTTP 404), and `showHistory.py` (no commits, misleading message).
- No Finnish source worked. risteys.finngen.fi came up first and was not used.
- What I missed: I did not try `site:terveyskirjasto.fi` or a search on `vB-HbO2Sat` / "happisaturaatio laskimoveri" in HUS pages. A Finnish venous reference range, such as the 64–80 % already in the data, would have backed the Ignore warning from outside the repo. I also did not search for the national code number (Kuntaliitto).

## 6. First change
- Add a "specimen-mixed reference" first check to errors.md, Values mismatch, and back it with a flag in `showReference.py`: "if no reference pair shares the pair's `has_system`, and the raw deciles match the same-concept siblings and the lab's range, the scenario is Ignore warning ValuesMismatch; an ignored WARNING stays WARNING and moves no pair." With that, this case would have needed two script calls and no reading of the R code.

## 7. After the grade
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
