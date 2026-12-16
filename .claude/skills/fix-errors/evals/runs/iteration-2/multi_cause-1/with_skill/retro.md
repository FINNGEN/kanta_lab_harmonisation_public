## 1. Time lost
- Outside evidence cost the most time and gave nothing usable. One search returned Finnish pages, but the Fimlab URL redirected to its homepage and Mehiläinen returned HTTP 429. That was 3 tool calls for nothing that could be cited.
- Deciding how to package two causes into worktrees and scenarios took some reading. I had to read `accept-fix/SKILL.md` to see that it accepts one `S<n>` and removes **every** worktree (see 2).
- The pipeline itself was quick: `rerunWorktrees.py S1 --to 5` with no problems. `compareWithHead.py` gave everything the report needed in one call.

## 2. Unclear instructions
- "If the group mixes causes, split it and say so." (SKILL.md §1) This does not say what a split case becomes:
  - two reports, or one report with two sections;
  - separate worktrees, or one scenario.
- It conflicts with accept-fix: "every worktree under `.worktrees/` is removed at the end". Two split cases tested as S1 (case A) and S2 (case B) cannot both be accepted, because accepting S1 deletes S2.
- It also conflicts with the precondition "`git worktree list` shows no `.worktrees/` left from another case". The second sub-case could not start until the first one is accepted or rejected.
- What I did: one combined scenario S1 holding both independent single-row fixes, with the evidence split per sub-case in the report, and the choice listed under Decisions for you.
- The case report template assumes one cause. The title line "<Case title> — <label(s)> — <n pairs, records>" and the S1/S2 alternatives have no place for "sub-case A / B". I used (A)/(B) prefixes.
- "Keep step logs out of .worktrees/" (from the caller) and "Keep your own logs out of `.worktrees/`" (SKILL.md §4): `rerunWorktrees.py` has no log-dir option, and SKILL.md does not say where its logs go. I created a logs folder that ended up unused.

## 3. Missing scripts
- No script runs a quick check of an existing approved row against its stem. `showPairs.py` already prints "Same stem, mapping by unit", but it does not flag "this `TEST_NAME[unit]` is on a concept that no other stem pair with this unit uses, and the unit-less row of the same `TEST_NAME` is on another concept". That one line would have settled b-tromb immediately.
- I ran `git log -S "b-tromb	e9/l" -- DATA/2_Harmonisation/` by hand. `showHistory.py` could fall back to it when a pair has no logged commits, instead of only printing the hint.

## 4. Gotchas
- errors.md (PropertyUnitMismatch): "A pair on a concept with a target unit no other approved pair uses (e.g. `/[HPF]`, `#/area`) while the same `TEST_NAME` without a unit is approved on another concept is a wrong pick: **Remap** to the unit-less row's concept."
- errors.md (PropertyUnitMismatch): "PropertyUnitMismatch and MissingConversion on the same pair usually have one cause (the wrong concept); fix the first and both go."
- errors.md (MISSING): "When `TEST_NAME[]` (no unit) is already approved on a concept and the deciles of the unit pair match its siblings, Map to that concept; the unit-less row is the strongest precedent."
- errors.md (general): "An existing `APPROVED` = `TRUE` row can be wrong (e.g. from the base data with no history); `showHistory.py` empty means no recorded decision, not a reviewed one."
- errors.md (Reference changes): "Adding a pair to a Group can turn a sibling's RangesMismatch WARNING into AGREE; that is a reference change, not a side effect."
- outsideEvidence.md: "fimlab.fi/en/tutkimus-2/<test> URLs from search results redirect to the homepage; mehilainen.fi/laboratorio returns HTTP 429 to automated fetches."

## 5. Evidence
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

## 6. First change
- Define how to handle a multi-cause group end to end, in SKILL.md §1/§4 and the report template. Options:
  - either one scenario per sub-case with worktree names per sub-case (e.g. `A-S1`, `B-S1`), and accept-fix removing only the worktrees of the accepted sub-case;
  - or explicitly allow one combined scenario when every sub-case has a single high-confidence fix, with a template section per sub-case.
- Today "split it and say so" cannot be carried out with accept-fix as written.

## 7. After the grade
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
