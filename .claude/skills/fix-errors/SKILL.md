---
name: fix-errors
description: Use when the user (or the next-errors skill) gives one or more Kanta pairs with an error the pipeline reports, or a pair to map (e.g. "fix p-inr SpecimenMismatch", "why does s-tsh disagree", "map p-xyz", "fix these errors"). With DATA committed, evaluates the error type, gathers the evidence (repo data and lab catalogues online), suggests fix scenarios, tests each in its own git worktree, evaluates the real effects against HEAD (expected, fixed, side effects), and returns ranked suggestions in a fixed case report. It does not choose the cases (next-errors) nor apply the chosen one (accept-fix).
---

# Fix errors

**Given an error, or a group of errors with the same cause, return ranked, tested fix suggestions in a fixed
format for a reviewer.** The aim is to **approve as many correct pairs as possible**: every scenario tests what
happens if the pair is accepted. Tools suggest, the user decides (`README.md`, "Working
mode").

```
next-errors (or the user) -> fix-errors: 1 evaluate, 2 evidence, 3 suggest, 4 test, 5 evaluate, 6 present
                          -> the user decides -> accept-fix S<n> | reject -> commit skill (when asked)
```

## Input

- **Errors:** one or more pairs `TEST_NAME[MEASUREMENT_UNIT]` and their labels (`ERROR:SpecimenMismatch`,
  Values mismatch, `MISSING`, ...). A group is pairs with the same cause (e.g. every `p-` INR pair).
- **Suggestions (optional):** a hint ("remap to 3022217", "the unit is mmol/l", issue #n). Tested like any other
  scenario, never assumed right.
- **Output instructions (optional):** where or how to give the report (e.g. a file, a short batch summary). By
  default, in the chat.

**Preconditions** — stop and say so when one fails:

- `git status -- DATA` is clean: `HEAD` is the baseline of every scenario, and one case is one commit.
  Uncommitted code, docs or skills are fine, but say the scenarios run the committed code.
- `git worktree list` shows no `.worktrees/` left from another case: ask the user to finish it with `accept-fix`
  (accept or reject) first.

## Guardrails

- Edit only the tables of `DATA/2_Harmonisation/` and the `ignore` column of the warning tables, and only in the
  worktrees. The main tree stays at `HEAD`. Never edit a step output or `3_Target` by hand.
- A problem in the code or the input data is reported, not fixed (mode 1 or the user).
- Two kinds of ignore, always named like this (`references/errors.md`):
  - **Ignore warning `<label>`**: `ignore` = `TRUE` in a `_warning.tsv`. The mapping is right; the pair ends
    `APPROVED`.
  - **Ignore mapping**: `ignore_mapping_reason` in `mapping.tsv`. No correct mapping exists; the pair ends
    `IGNORE`.
- Never leave a pair at `APPROVED` = `FALSE` as an outcome. Every `APPROVED` = `TRUE`, Ignore warning and Ignore
  mapping is listed under **Decisions for you**; it is final only through `accept-fix`.
- Never commit, and never commit in a worktree.

## 1. Evaluate the error type

- Look up each label in **`references/errors.md`**, the catalogue of this skill: where it is flagged, its fix
  scenarios and its pitfalls. Its scenarios are the allowed fixes.
- Read the rows that hold the errors (`showWarnings.py`): every warning of the pair, not only the one in its
  status (a pair shows only its first mapping error).
- Read the earlier changes of the pairs (`showHistory.py`, then `git show <hash>`): was this decided before?
- If the group mixes causes, split it and say so. If the cause is in the code or the input, report it and stop.

## 2. Gather the evidence

The guide below gives the usual evidence per error type. **It is a guide, not a limit**: gather whatever settles
the case, and say what was used. **Outside evidence is always gathered, from Finnish sources only** (`references/outsideEvidence.md`).

Tools, used on demand. Scripts run from the root of the repo, or inside a worktree to read that scenario's
tables (`cd .worktrees/S1 && python3 ../../.claude/skills/fix-errors/scripts/<script>`). Put `--` before a
pattern that starts with `-`.

| Tool | Gives |
|---|---|
| `scripts/showPairs.py <pattern\|concept_id> [--min-n N]` | the pairs: statuses, units, `n`, concept, specimen (prefix against `has_system`: OK / MISMATCH / not checked), target unit, conversion, KS, `log10_D5` (and shift), `range_match`, reference, ranges, outcomes, deciles; their rows of `mapping.tsv` and `unitFix.tsv`; their concepts and Groups |
| `scripts/showWarnings.py <pattern> [--open]` | the rows of every warning table (steps 4 and 5) of the pairs, with `message` and `ignore` |
| `scripts/showHistory.py <pattern>` | the commits that changed the pairs, with their subjects |
| `scripts/showReference.py <pattern\|concept_id>` | the pairs that make up each pair's reference, their deciles and ranges; FRAGILE when 2-3 pairs |
| `scripts/findConcepts.py <word> ... [--property P] [--system S] [--scale Qn]` | candidate concepts in `targetTable.tsv`, with Groups, target unit and the approved pairs using them |
| `scripts/showUnitRules.py <has_property\|concept_id> [--unit U]` | the rules of `unitHarmonisation.tsv` of a property or its concepts, the target units of its concepts, the overwrites |
| `scripts/hecate.py` (read `references/hecate.md`) | concepts outside `targetTable.tsv`, replacements, "Maps to" |
| web search (read `references/outsideEvidence.md`) | what the lab code is: specimen, method, unit, ranges, from **Finnish** lab catalogues only; cite the URLs |

| Error type | Usual evidence |
|---|---|
| `MISSING`, `NOT-APPROVED` | `showPairs.py`, the same stem in `mapping.tsv`, `findConcepts.py`, `hecate.py`, outside |
| `MissingConceptId` | `showPairs.py`, `hecate.py concept <id>` (replacement), outside |
| `PropertyUnitMismatch` | `showPairs.py` (other units of the `TEST_NAME`), `findConcepts.py` (the property of the unit), `showUnitRules.py`, outside |
| `SharedProperty` | `showPairs.py` (deciles per unit), `showWarnings.py`, `findConcepts.py`, outside |
| `MissingConversion` | `showUnitRules.py`, `showPairs.py` (deciles to confirm the factor), outside |
| `LoincGroupUnitsMissmatch` | `showPairs.py <group_id>`, `showUnitRules.py`, outside |
| `SpecimenMismatch` | `showPairs.py`, `findConcepts.py ... --system <system of the prefix>`, outside (the specimen of the lab code) |
| Values mismatch (KS, shift) | `showPairs.py` (`log10_D5`, other units), `showReference.py`, `findConcepts.py`, `showWarnings.py`, outside |
| Reference ranges mismatch | `showPairs.py` (ranges per bin, `test_outcome`), `showReference.py`, outside (rapid test, therapeutic range) |
| Values with missing units | `showPairs.py` (deciles and ranges against the candidate units), `showUnitRules.py`, outside |

## 3. Suggest fix scenarios

- Go through every scenario of the label in `references/errors.md` and keep or rule out each one, with a reason
  from the evidence. Add the caller's suggestion, if any.
- Each kept scenario is concrete: the exact rows of each table.
- **Ignore mapping** only when the other scenarios are unreliable (low confidence, or none fixes the error). When a
  scenario has high confidence, it is the suggestion and Ignore mapping is not listed at all.
- Test the ones worth testing (usually 1-3). The ones ruled out go in the report.

## 4. Test the scenarios in parallel worktrees

For each scenario, `S1`, `S2`, ... (independent, so they can run in parallel):

1. `git worktree add --detach .worktrees/S1 HEAD`
2. Write what the scenario is expected to do in `.worktrees/S1/expected.tsv` **before** the run:
   ```
   pair	mapping_status	values_status
   p-inr[inr]	APPROVED	AGREE
   ```
3. Write the rows in the worktree, every scenario tested **as accepted** (`APPROVED` = `TRUE`; `ignore` = `TRUE`
   for an Ignore warning). Formats, safe editing and the rerun: `references/tableFormats.md`.
4. Rerun from the step that reads the edit (4 for `2_Harmonisation` and step 4 `ignore` flags, 5 for step 5
   `ignore` flags), then 7; check each exits with 0 and the validation has no new ERROR or WARNING.

## 5. Evaluate the tested scenarios

In each worktree:

```
cd .worktrees/S1 && python3 ../../.claude/skills/fix-errors/scripts/compareWithHead.py --case <TEST_NAME[UNIT] | pattern | concept_id ...>
```

Give the exact pairs of the case (`p-inr[inr]`) or patterns; a concept or Group id adds its pairs to the ones
checked. It prints:

- **Expected -> result**, from `expected.tsv`: explain every `DIFFERS` (e.g. "Not compared": the new concept has
  no Group).
- **Fixed: yes / no (...)**, the README rule: the problem of every case pair is gone, and no pair of the case or
  of their concepts and Groups has a new problem.
- **Side effects**: every other pair that changed must be explained. A wanted one (another pair fixed by the same
  rule) is listed; an unwanted one means the change is too wide: narrow it (e.g. a concept context instead of a
  property) and rerun, or drop the scenario. For an Ignore warning ValuesMismatch, say whether the pair goes
  back into the references.
- The records newly approved and the change of the status counts.

Rank the scenarios: correct accepted pairs first, by fixed, no unwanted side effects, strength of evidence,
smallest change; Ignore mapping, when it is there at all, last. Give each a recommendation (**Recommended**, S1
only; **Alternative**; **Not recommended (tested for completeness)**) and a confidence (**high / medium / low**,
the strength of the evidence).

## 6. Present

### Show the pairs in the dashboard

The filter of the case, used for the link to the current dashboard and for the side-by-side view (URL
parameters: `SCRIPTS/7_BuildDashboard/README.md`):

```
file://<repo>/DATA/7_BuildDashboard/dashboard.html?tab=mappingtable&testcodeunit=<filter>
```

- One parameter per column filter, as typed in the filter box; `|` separates alternatives; `/.../` is a regular
  expression, anchored to show exactly the case (e.g. `testcodeunit=/^(-neut|-mono)\[/`); `status` takes a whole
  `mapping_status`. URL-encode the values (`%20`, `%2F`, `%3A`, `%5B`, `%5D`).
- To open it: `osascript -e 'open location "<url>"'` (`open "<url>"` drops the query of a `file://` URL on macOS).

Open the dashboards side by side with the same filter (when the code of step 7 has uncommitted changes, rebuild
each worktree's dashboard with the main tree's step first: `./SCRIPTS/7_BuildDashboard/run.sh .worktrees/S1/DATA --env build`):

```
python3 .claude/skills/fix-errors/scripts/compareDashboards.py "tab=mappingtable&testcodeunit=<...>" S1 S2
```

Then give the case report, always in this layout, so many cases read the same. If accepted, it becomes the body
of the `DATA (Harmonisation)` commit. The worktrees stay for `accept-fix`.

```
## <Case title> — <label(s)> — <n pairs, records>

**Input:** <pairs and labels> · **Source:** <pipeline flag | user | next-errors | issue #n> · **Suggestion given:** <none | ...>

### Summary
| | Solution | Recommendation | Fixed | Side effects | Decisions for you |
|---|---|---|---|---|---|
| S1 | <one line> (<scenario>) | Recommended · high | yes | none | 1 |
| S2 | <one line> (<scenario>) | Alternative · medium | yes | 3 pairs moved | 0 |

### Evidence
<table of the pairs in HEAD, only the relevant columns; the cells that make no sense in **bold**>
- <one point per finding>
- Sources: <URLs; say when no Finnish source was found>

### S1 — <title> (recommended) — .worktrees/S1
**Changes:** <rows per table, in the order unitFix, mapping, unitHarmonisation, harmonisedUnitOverwrite, Ignore warning flags>
**Why:** <the evidence that supports it>
**Expected -> Result:** <pairs before -> after; matches / differs, why>
**Side effects:** <none | each pair and why>
**Dashboard counts:** <before -> after>
**Decisions for you:** <each APPROVED = TRUE, Ignore warning, Ignore mapping; each choice between concepts>

### S2 — <title> — .worktrees/S2
<same blocks>

### Ruled out
- <scenario>: <why not>

### Left out / reported
- <problems seen outside the case; code or input problems to report>

**Dashboard (HEAD):** file://<repo>/DATA/7_BuildDashboard/dashboard.html?tab=mappingtable&<filter>
**Side by side:** file://<repo>/.worktrees/compare.html
**Next:** accept-fix S1 | accept-fix S2 | reject
```

## Learning

Each case is recorded in the body of the commit that fixes it, and logged against its pairs in
`DATA/6_TrackChanges/TestCodeUnitChanges.tsv`. When a case teaches a general rule, add it as one line where it
belongs (`references/errors.md` for an error, this file for the procedure), with no case narrative.
