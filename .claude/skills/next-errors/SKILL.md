---
name: next-errors
description: Use when the user asks what to fix next, or for the next cases of errors to work on (e.g. "next fix", "what should we fix", "work on the dashboard errors", "top SpecimenMismatch errors"). Lists the open errors of the pipeline, groups the pairs with the same cause, orders them, and returns the cases as input for the fix-errors skill. It does not fix anything.
---

# Next errors

Picks the next cases for the `fix-errors` skill. A case is an error, or a group of pairs with the same cause, with
its label. Choosing is here; fixing is in `fix-errors`; applying the chosen fix is in `accept-fix`.

## 1. List the open errors

```
python3 .claude/skills/next-errors/scripts/listErrors.py [--label L] [--min-n N] [--top K]
```

It lists the pairs with work left (`mapping_status` `ERROR:<reason>`, `MISSING`, `NOT-MAPPED`, `UNDECIDED`, or a
`MAPPED` pair whose values are `WARNING`, `DISAGREE` or `Error`), grouped by label and concept (by `TEST_NAME` for
`MISSING` and `NOT-MAPPED`), with their records. `IGNORE` is a decision of a person and is not listed.

## 2. Order them

When the user names no label or pair:

- **The errors of mapped pairs first**, in the order of `README.md` ("Errors of the mappings"):
  `MissingConceptId`, `PropertyUnitMismatch`, `SharedProperty`, `MissingConversion`,
  `LoincGroupUnitsMissmatch`, `SpecimenMismatch`. They block pairs that already have a concept, and a pair shows
  only its first error.
- **Then the values**: `Error: values with missing units`, `DISAGREE`, `WARNING`. A wrong pair in a reference can
  make the others disagree: a `DISAGREE` before the `WARNING`s of its Group.
- **Then the pairs to map**: `NOT-MAPPED` (in `mapping.tsv` with `concept_id` 0), then `MISSING` (not in
  `mapping.tsv` yet).
- **Last, `UNDECIDED`**: pairs left with errors that could not be fixed, with the reason. Only when there is new
  evidence for them, or the user asks.
- **Largest first** within each label: the records of the group.

The user may ask for another order (e.g. by records only, or one label).

## 3. Group the pairs with the same cause

One case per cause, so one fix (and one commit) covers them:

- the same `TEST_NAME` in several units;
- the same concept with the same error (e.g. the 34 `p-` INR pairs on "INR in Blood");
- the same missing rule (the same property + `UNIT` in `test_unit_context_unit_missing_warning.tsv`);
- the same prefix and component across concepts (e.g. the `b-crp` point-of-care pairs).

Split a group of `listErrors.py` when its pairs clearly differ (e.g. the `cb-` INR pairs are point-of-care
blood, the `p-` ones plasma).

## 4. Return the cases

```
| Case | Label | Pairs | Records | Why grouped |
|---|---|---|---|---|
| 1 | ERROR:SpecimenMismatch | p-inr[inr], p-tt-inr[inr], ... (34) | 2.82 M | p- INR pairs mapped to "INR in Blood" |
```

Then, for the case the user picks (or the first one when the user asked to go on), call `fix-errors` with the
pairs, the label, the source (`next-errors`), and any suggestion the user gave.
