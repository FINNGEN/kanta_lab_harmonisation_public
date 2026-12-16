---
name: fix-errors
description: Use when the user (or the next-errors skill) gives one or more Kanta pairs with an error the pipeline reports, or a pair to map (e.g. "fix p-inr SpecimenMismatch", "why does s-tsh disagree", "map p-xyz", "fix these errors"). With DATA committed, evaluates the error type, gathers the evidence (repo data and Finnish lab catalogues online), suggests fix scenarios, tests each in its own git worktree, evaluates the real effects against HEAD (expected, fixed, side effects), and returns ranked suggestions in a fixed case report. It does not choose the cases (next-errors) nor apply the chosen one (accept-fix).
---

# Fix errors

**Given an error, or a group of errors with the same cause, return ranked, tested fix suggestions in a fixed
format for a reviewer.** The aim is to **map as many correct pairs as possible** (`MAPPED`): every scenario tests
what happens if the pair is accepted. Tools suggest, the user decides (`README.md`, "Harmonisation workflow").

**Fix the error you were given.** A fix can bring out other errors (a pair that is compared for the first time can
disagree with its reference, or move other pairs). Those may need new evidence to be decided: report them under
"Left out / reported", where they become their own case (next-errors), and do not fix or accept them in this case.

```
next-errors (or the user) -> fix-errors: 1 evaluate, 2 evidence, 3 suggest, 4 test, 5 evaluate, 6 present
                          -> the user decides -> accept-fix S<n> | reject -> commit skill (when asked)
```

## Input

- **Errors:** one or more pairs `TEST_NAME[MEASUREMENT_UNIT]` and their labels (`ERROR:SpecimenMismatch`,
  Values mismatch, `MISSING`, ...). A group is pairs with the same cause (e.g. every `p-` INR pair).
- **Suggestions (optional):** a hint ("remap to 3022217", "the unit is mmol/l", issue #n). Tested like any other
  scenario, never assumed right.
- **Output instructions (optional):** where or how to give the report (e.g. a file, a short batch summary), or a
  step to skip (e.g. step 7). By default, in the chat, with every step.

**The statuses of a pair** (`mapping_status`, first that applies; `README.md`, "Harmonisation workflow" and
"Mapping") say where to start. A pair with a `concept_id` (not `0`) and no flag is always tested: there is no
separate approval.

- `MISSING`: not in `mapping.tsv` (set by step 5). Add the row and **Map** it, or **Fix unit** first.
- `NOT-MAPPED`: in `mapping.tsv` with `concept_id` = `0`. **Map** it (its earlier candidate, if any, may be in the
  history of `mapping.tsv`).
- `ERROR:<reason>`: has a `concept_id`, and the pipeline finds an error: the scenarios of the reason.
- `MAPPED`: has a `concept_id` and no error; a case only for a values problem (`WARNING`, `DISAGREE`, `Error`).
- `UNDECIDED`: `ignore_undecided` = `UNDECIDED`: errors no one could fix yet, with the reason. A case only with new
  evidence or when the caller reopens it.
- `IGNORE`: `ignore_undecided` = `IGNORE`: a person decided to leave it out, with the reason. A case only when the
  caller reopens it.

**Preconditions** — stop and say so when one fails:

- `git status -- DATA` is clean: `HEAD` is the baseline of every scenario, and one case is one commit.
  Uncommitted code, docs or skills are fine, but say the scenarios run the committed code.
- `git worktree list` shows no `.worktrees/` left from another case: ask the user to finish it with `accept-fix`
  (accept or reject) first.

## Guardrails

- Edit only the tables of `DATA/2_Harmonisation/` and the `ignore` column of the warning tables, and only in the
  worktrees (`scripts/setRow.py` refuses the main tree). The main tree stays at `HEAD`. Never edit a step output
  or `3_Target` by hand.
- A problem in the code or the input data is reported, not fixed (mode 1 or the user).
- Three ways to set a finding aside, always named like this (`references/errors.md`):
  - **Ignore warning `<label>`**: `ignore` = `TRUE` in a `_warning.tsv`. The mapping is right; the pair ends
    `MAPPED`. Only for the warning of the case, and only with evidence that the difference is real.
  - **Leave undecided**: `ignore_undecided` = `UNDECIDED` and an `ignore_undecided_reason` in `mapping.tsv`. The
    errors cannot be fixed with the evidence at hand; the pair ends `UNDECIDED`, to be retried.
  - **Ignore mapping**: `ignore_undecided` = `IGNORE` and an `ignore_undecided_reason`. No correct mapping exists,
    or the code is not a lab test; the pair ends `IGNORE`. A decision of a person: suggest it, never assume it.
- Never leave a pair it edits at `concept_id` = `0` with no flag (`NOT-MAPPED`) as an outcome: map it, or Leave
  undecided. `ignore_undecided` always goes with a reason.
- **Decisions for you** lists every new `concept_id` given to a pair (Map, Remap), every `ignore_undecided` set
  (`IGNORE` or `UNDECIDED`) and every warning `ignore` = `TRUE`; each is final only through `accept-fix`.
- Never commit, and never commit in a worktree.

## 1. Evaluate the error type

- Look up each label in **`references/errors.md`**, the catalogue of this skill: where it is flagged, the first
  check that usually decides it, its fix scenarios and its pitfalls. Its scenarios are the allowed fixes.
- Read the rows that hold the errors (`showWarnings.py`): every warning of the pair, not only the one in its
  status (a pair shows only its first mapping error).
- Read the earlier changes of the pairs (`showHistory.py`, then `git show <hash>`): was this decided before? A
  deleted row has no history there: `git log -S '<TEST_NAME>	<UNIT>' -- DATA/2_Harmonisation/<table>`.
- If the group mixes causes, split it and say so. If the cause is in the code or the input, report it and stop.

## 2. Gather the evidence

The guide below gives the usual evidence per error type. **It is a guide, not a limit**: gather whatever settles
the case, and say which evidence decided it.

**Selecting pairs.** Every script takes the same terms: an exact pair `TEST_NAME[UNIT]` (any unitFix form:
`p-tsh[mlu/l]`, `p-tsh[miu/l]`, `p-tsh[mlu/l->miu/l]`), a `/regex/` on `TEST_NAME[UNIT]` (`/^mono\[/`), a
`concept_id` or Group id, or a part of `TEST_NAME` (`tsh|prl` is two parts; a plain part matches every test that
contains it, so prefer exact pairs). Options can go anywhere; put `--` before a term that starts with `-`. A script
says so when nothing matches.

Scripts run from the root of the repo, or inside a worktree to read that scenario's tables
(`cd .worktrees/S1 && python3 ../../.claude/skills/fix-errors/scripts/<script>`).

| Tool | Gives |
|---|---|
| `scripts/showPairs.py <terms> [--min-n N]` | the pairs: statuses, units, `n`, concept, specimen (prefix against `has_system`: OK / MISMATCH / not checked), target unit, conversion, KS, `log10_D5` (and shift), `range_match`, reference, ranges, outcomes, raw deciles; **mapped pairs per concept** (sibling consensus); **the same stem mapped by unit**; their rows of `mapping.tsv` (with a note on a lost ignore) and `unitFix.tsv`; for a MISSING pair, the `unitFix.tsv` rows of other tests with its unit (e.g. every `form`); their concepts and Groups |
| `scripts/showWarnings.py <terms> [--open]` | the rows of every warning table (steps 4 and 5) of the pairs, with `message` and `ignore` |
| `scripts/showHistory.py <terms>` | the commits that changed the pairs, with their subjects |
| `scripts/showReference.py <terms>` | the pairs that make up each pair's reference, their deciles and ranges; FRAGILE when 2-3 pairs |
| `scripts/findConcepts.py <word> ... [--property P] [--system S] [--scale Qn]` | candidate concepts in `targetTable.tsv`, with Groups, target unit and the mapped pairs using them |
| `scripts/showUnitRules.py <has_property\|concept_id> [--unit U]` | the rules of `unitHarmonisation.tsv` of a property or its concepts; with `--unit`, the **analogous rules** (same targets, other units); **CONFLICTs** (a concept rule with another factor than the property rule); the target units of its concepts; the overwrites |
| `scripts/hecate.py` (read `references/hecate.md`) | concepts outside `targetTable.tsv`, replacements, "Maps to" |
| web search (read `references/outsideEvidence.md`) | what the lab code is: specimen, method, unit, ranges, from **Finnish** lab catalogues only; cite only pages you opened |

| Error type | Usual evidence |
|---|---|
| `NOT-MAPPED` | `showPairs.py` (the same stem by unit, mapped pairs per concept, other units of the `TEST_NAME`), the earlier candidate (`git log -S '<TEST_NAME>	<UNIT>' -- DATA/2_Harmonisation/mapping.tsv`), `findConcepts.py`, `hecate.py`, outside |
| `MISSING` | `showPairs.py` (the same stem by unit, mapped pairs per concept), `findConcepts.py`, `hecate.py`, outside |
| `MissingConceptId` | `showPairs.py`, `hecate.py concept <id>` (replacement), outside |
| `PropertyUnitMismatch` | `showPairs.py` (other pairs of the analyte and unit, per concept), `findConcepts.py` (the property of the unit), `showUnitRules.py`, outside |
| `SharedProperty` | `showPairs.py` (deciles per unit), `showWarnings.py` (precedents: other `TRUE` rows), `findConcepts.py`, outside |
| `MissingConversion` | `showUnitRules.py --unit` (analogous rules, the overwrites of the Group siblings), `showPairs.py` (deciles to confirm the factor) |
| `LoincGroupUnitsMissmatch` | `showPairs.py <group_id>`, `showUnitRules.py` |
| `SpecimenMismatch` | `showPairs.py` (siblings per concept), `findConcepts.py ... --system <system of the prefix>`, outside (the specimen of the lab code) |
| Values mismatch (KS, shift) | `showPairs.py` (raw deciles against the siblings', `log10_D5`, other units), `showUnitRules.py` (conflicts), `showReference.py`, `showWarnings.py`, outside |
| Reference ranges mismatch | `showPairs.py` (ranges per bin, `test_outcome`), `showReference.py`, outside (rapid test, therapeutic range) |
| Values with missing units | `showPairs.py` (deciles and ranges against the candidate units), `showUnitRules.py`, outside |

**Outside evidence** (`references/outsideEvidence.md`): Finnish sources only, **never risteys.finngen.fi** (it is
made from this harmonisation, so it is circular). Usually one or two targeted searches; not needed when the error is
about a concept (a missing target unit, a Group's units) or a pure 10^n factor. Cite only pages you opened. When no
Finnish source is found, say so and say that the decision rests on the repo data; that does not lower the
confidence when the repo evidence is strong.

## 3. Suggest fix scenarios

- Go through every scenario of the label in `references/errors.md` and keep or rule out each one, with a reason
  from the evidence. Add the caller's suggestion, if any.
- Each kept scenario is concrete: the exact rows of each table.
- **Scope:** a scenario fixes the error of the case. It does not accept or fix other errors it brings out (report
  them), and an Ignore warning is a scenario only for the warning of the case, with its own evidence.
- **Leave undecided** when no other scenario is reliable: the errors stay, with the reason, for another round or a
  person. **Ignore mapping** when the evidence points to it (e.g. a lost ignore: the same `TEST_NAME` or concept
  is already ignored with a reason that fits; a code that is not a lab test). Neither next to a high-confidence
  scenario that maps the pair.
- Test what is worth testing: **one scenario is enough at high confidence**. Don't test scenarios that are
  equivalent by construction (e.g. deleting a wrong concept rule vs setting it to the property rule's factor): list
  them as equivalent. The ones ruled out go in the report.

## 4. Test the scenarios in parallel worktrees

Name the scenarios in the order of their ranking when you can (S1 = the one you expect to recommend); otherwise
rename with `git worktree move` before presenting. For each scenario:

1. Create the worktree and write what it is expected to do, **before** the edit:
   ```
   python3 .claude/skills/fix-errors/scripts/newScenario.py S1 --expect "p-inr[inr]|MAPPED|AGREE"
   ```
   (`expected.tsv`: a status is matched as a prefix, empty = any; the pair in any unitFix form.)
2. Write the rows in the worktree, every scenario tested **as accepted** (the `concept_id` set, with no flag;
   `ignore` = `TRUE` for an Ignore warning; `ignore_undecided` and its reason for Leave undecided or Ignore mapping):
   ```
   cd .worktrees/S1 && python3 ../../.claude/skills/fix-errors/scripts/setRow.py mapping --key TEST_NAME=p-inr UNIT=inr --set concept_id=3022217
   ```
   Formats and the rules of each table: `references/tableFormats.md`.
3. Rerun, all worktrees in parallel: from step 4 for `2_Harmonisation` and step 4 `ignore` flags, from 5 for step 5
   `ignore` flags; then 5 and 7, unless the output instructions skip step 7 (`--to 5`):
   ```
   python3 .claude/skills/fix-errors/scripts/rerunWorktrees.py S1 S2 [--from 5] [--to 5]
   ```
   It prints the exit code of each step and the new ERROR / WARNING lines of the validation. Keep your own logs
   out of `.worktrees/`.

A scenario that is another one plus step 5 `ignore` flags only may start from that scenario's tables: create its
worktree, copy the changed files of `2_Harmonisation` and the step 4 and 5 outputs from it, set the flags, and rerun
from step 5.

## 5. Evaluate the tested scenarios

In each worktree:

```
cd .worktrees/S1 && python3 ../../.claude/skills/fix-errors/scripts/compareWithHead.py --case <terms of the case>
```

Give the exact pairs of the case; a concept or Group id adds its pairs to the ones checked. It prints:

- **Expected -> result**, from `expected.tsv`: explain every `DIFFERS`. An expectation that was wrong is a
  finding, not something to make go away.
- **Fixed: yes / no (...)**, the README rule: the problem of every case pair is gone, and no pair of the case or
  of their concepts and Groups has a new problem. A values warning accepted with `ignore` = `TRUE` shows
  "(ignored)" and is no problem.
- **Side effects**: pairs whose mapping or conversion changed, or with a new problem. Explain each one. A wanted
  one (another pair fixed by the same rule) is listed; an unwanted one means the change is too wide: narrow it
  (a concept rule instead of a property rule) and rerun, or drop the scenario.
- **Reference changes only**: pairs with the same mapping and conversion whose KS / `log10_D5` moved because a
  case pair joined or left their reference. Against `HEAD` (the broken state) this is usually a return to normal:
  one line, not a side effect.
- **Warning rows added or removed**, also of mapped rows with no Kanta records (not in the evaluated table), and
  the new validation lines.
- The records newly `MAPPED` and the change of the status counts.

**Rank** the scenarios: the ones that fix the error of the case first; among those, the one with the fewest changes
and the fewest Decisions for you first (a scenario that also accepts or fixes other things needs more evidence),
then no unwanted side effects, then strength of evidence. Give each a recommendation (**Recommended**, S1 only;
**Alternative**; **Not recommended (tested for completeness)**) and a **confidence** (**high / medium / low**).

**Confidence is about the error the case aims to fix.** If the scenario fixes it (e.g. the mapping is right and
`MAPPED`), the confidence can be high even when a less problematic error appears, such as a values disagreement:
that one is reported and left to another fix-errors round, which may gather more evidence.

## 6. Present

### Show the pairs in the dashboard

When step 7 ran, the filter of the case is used for the link to the current dashboard and for the side-by-side
view (URL parameters: `SCRIPTS/7_BuildDashboard/README.md`):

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
- **Decided by:** <the evidence that carried the decision (e.g. sibling consensus, the values after the test, a Finnish catalogue page)>
- Sources: <URLs of the pages you opened | "no Finnish source found; the decision rests on the repo data" | "not needed: <why>">

### S1 — <title> (recommended) — .worktrees/S1
**Changes:** <rows per table, in the order unitFix, mapping, unitHarmonisation, harmonisedUnitOverwrite, Ignore warning flags>
**Why:** <the evidence that supports it>
**Expected -> Result:** <pairs before -> after; matches / differs, why>
**Side effects:** <none | each pair and why> (reference changes only: <one line>)
**Dashboard counts:** <before -> after>
**Decisions for you:** <each new concept_id (Map, Remap), each ignore_undecided set (Leave undecided, Ignore mapping), each Ignore warning; each pair mapped through an existing row (e.g. a Fix unit to a mapped UNIT); each choice between concepts or between equivalent scenarios>

### S2 — <title> — .worktrees/S2
<same blocks>

### Ruled out
- <scenario>: <why not> (equivalent scenarios: <which, and why not tested>)

### Left out / reported
- <errors the fix brings out, left for another case; problems seen outside the case; code or input problems to report>

**Dashboard (HEAD):** file://<repo>/DATA/7_BuildDashboard/dashboard.html?tab=mappingtable&<filter> | not built (step 7 skipped: <reason>)
**Side by side:** file://<repo>/.worktrees/compare.html | not built (step 7 skipped: <reason>)
**Next:** accept-fix S1 | accept-fix S2 | reject
```

## Learning

Each case is recorded in the body of the commit that fixes it, and logged against its pairs in
`DATA/6_TrackChanges/TestCodeUnitChanges.tsv`. When a case teaches a general rule, add it as one line where it
belongs (`references/errors.md` for an error, this file for the procedure), with no case narrative. The evals of
this skill (`evals/`) test these rules on cases made from correct data.
