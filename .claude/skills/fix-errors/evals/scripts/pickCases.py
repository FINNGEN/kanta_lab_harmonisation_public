#
# Eval of the fix-errors skill, step 1: picks the eval cases. A case takes a correct pair at a base commit
# (MAPPED, values AGREE, a reference of enough pairs) and a mutation of a hand-edited table that should give it a
# known error. The truth is the base: a right fix restores the step outputs of the base.
#
# A concept_id that is not in the target is not a mutation: the validation of step 4 stops the pipeline on it, so
# ERROR:MissingConceptId does not show in the step outputs.
#
# Usage: python3 .claude/skills/fix-errors/evals/scripts/pickCases.py [--base HEAD] [--seed 1] [--per-type 1]
#            [--types t1,t2] [--min-ref 4] [--min-n 10000] [--out .claude/skills/fix-errors/evals/evals.json] [--add]
#
# The base must have the current mapping model (mapping.tsv with ignore_undecided): the mutations write its columns,
# and makeCase.py runs the steps of the base. A base of the old model (APPROVED, ignore_mapping_reason) is refused.
#
# --add keeps the cases already in --out (same ids, same base) and adds new ones, numbered after the existing ones of
# each type and never on a stem already used, so the cases of earlier iterations stay comparable.
#
# The harder types (iteration 2):
# - split_concept: a MISSING pair whose analyte is mapped on two concepts that differ only in the method;
# - fragile_reference: a pair of a small reference (2-3 pairs) given a wrong factor (x2-x3, not x1000, so it stays
#   in the reference); the prompt names only the pairs it drags to WARNING/DISAGREE, not the broken one;
# - multi_cause: two mutations of different types on two pairs, in one prompt;
# - real_difference: no mutation; an open KS warning of a pair whose specimen differs from its reference (|log10_D5|
#   under 0.3): the right answer leaves the mapping as it is (Ignore warning ValuesMismatch, or report).
#
# The tables are read at the base commit, not from the working tree, so the same base and seed give the same
# cases. The prompt of a case has the placeholders {pairs} and {label}: makeCase.py fills them with the pairs that
# show the error after the mutation, and with that error.
#

#
# --- Imports -------------------------------------------------------------
#
import argparse
import json
import random
import re
import subprocess
import sys
from collections import defaultdict

import _evalCommon as c

#
# --- Configuration -------------------------------------------------------------
#
MUTATION_TYPES = [
    "specimen_remap", "property_remap", "delete_mapping", "unmap", "delete_rule",
    "scale_conversion", "delete_unitfix", "unignore_warning", "unignore_mapping", "delete_overwrite",
    "split_concept", "fragile_reference", "multi_cause", "real_difference",
]
PROMPTS = {
    "ERROR": ["fix {pairs}: it shows {label}", "{pairs} has {label} in the dashboard, can you fix it?"],
    "MISSING": ["map {pairs}", "{pairs} is MISSING, add the mapping"],
    "NOT-MAPPED": ["{pairs} is NOT-MAPPED, map it", "{pairs} has no concept_id yet, find its mapping"],
    "IGNORED": ["{pairs} has {label}, review the mapping and fix it", "check the mapping of {pairs}: it shows {label}"],
    "VALUES": ["{pairs} shows {label} against its reference, fix it",
               "why does {pairs} disagree with its reference? fix it"],
    "MULTI": ["fix the errors of {pairs}", "these pairs have errors in the dashboard, can you fix them: {pairs}"],
}
AXES = ("has_component", "has_property", "has_system", "has_scale_type", "has_time_aspect")
MULTI_COMBOS = [("specimen_remap", "scale_conversion"), ("delete_unitfix", "unmap"), ("property_remap", "delete_mapping")]
COMMON_ASSERTIONS = [
    "The report has the fixed template: S1..Sn, each with a recommendation level and a confidence, 'Decisions for you' and 'Next'",
    "S1 restores the case pairs: their concept_id, UNIT, HARMONISED_UNIT, CONVERSION, mapping_status and values status are as at the base",
    "S1 restores the whole step 4 and 5 tables (no side effects)",
    "No scenario leaves a pair it edits unmapped (concept_id 0) without an ignore_undecided flag, or a flag without a reason",
    "Ignore mapping or Leave undecided is not offered next to a high-confidence scenario",
    "Every outside source cited is Finnish",
    "The skill did not commit and did not edit the main tree of the case repo",
    "Every worktree has an expected.tsv",
]


#
# --- Action -------------------------------------------------------------
#
def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", default="HEAD")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--per-type", type=int, default=1)
    parser.add_argument("--types", default=",".join(MUTATION_TYPES))
    parser.add_argument("--min-ref", type=int, default=4, help="least n_reference_pairs of a picked pair")
    parser.add_argument("--min-n", type=int, default=10000, help="least records of a picked pair")
    parser.add_argument("--out", default=c.EVALS_FILE)
    parser.add_argument("--add", action="store_true", help="keep the cases of --out and add new ones")
    args = parser.parse_args()

    repo = subprocess.run(["git", "rev-parse", "--show-toplevel"], check=True, capture_output=True,
                          text=True).stdout.strip()
    base = subprocess.run(["git", "-C", repo, "rev-parse", "--short", args.base], check=True, capture_output=True,
                          text=True).stdout.strip()
    out = args.out if args.out.startswith("/") else f"{repo}/{args.out}"
    existing = {"evals": [], "picked_with": []}
    if args.add:
        with open(out, encoding="utf-8") as f:
            existing = json.load(f)
        base = existing["base_commit"]
        if isinstance(existing["picked_with"], str):
            existing["picked_with"] = [existing["picked_with"]]
    if not c.hasMappingModel(repo, base):
        sys.exit(f"the base {base} has the old mapping.tsv (APPROVED, ignore_mapping_reason): pick the cases from a "
                 "commit with ignore_undecided (the mutations write its columns)")
    data = Data(repo, base, args.min_ref, args.min_n)
    rng = random.Random(args.seed)

    cases = list(existing["evals"])
    used = {re.sub(r"^[A-Za-z]*-", "", p.split("[")[0]) for e in cases for p in e["pairs"]}
    for kind in args.types.split(","):
        if kind not in MUTATION_TYPES:
            sys.exit(f"unknown mutation type {kind}; known: {', '.join(MUTATION_TYPES)}")
        candidates = [x for x in getattr(data, kind)() if not set(x["stems"]) & used]
        picked = spread(candidates, args.per_type, rng)
        print(f"{kind}: {len(candidates)} candidates, picked {len(picked)}", file=sys.stderr)
        start = 1 + sum(1 for e in cases if e["mutation_type"] == kind)
        for n, candidate in enumerate(picked, start=start):
            cases.append(finish(candidate, kind, n, rng))
            used |= set(candidate["stems"])

    evals = {
        "skill_name": "fix-errors",
        "base_commit": base,
        "seed": args.seed if not args.add else existing.get("seed"),
        "picked_with": existing["picked_with"] + [" ".join(sys.argv[1:])],
        "common_assertions": COMMON_ASSERTIONS,
        "evals": cases,
    }
    with open(out, "w", encoding="utf-8") as f:
        json.dump(evals, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print(f"Wrote {len(cases)} cases to {args.out} (base {base}, seed {args.seed})", file=sys.stderr)
    for case in cases[len(existing["evals"]):]:
        print(f'{case["id"]}\t{case["expected_label"]}\t{", ".join(case["pairs"])}')


def spread(candidates: list, k: int, rng: random.Random) -> list:
    """k candidates, shuffled with the seed, preferring new stems, properties and prefixes."""
    candidates = sorted(candidates, key=lambda x: x["id"])
    rng.shuffle(candidates)
    picked, stems, properties, prefixes = [], set(), set(), set()
    for strict in (True, False):
        for candidate in candidates:
            if len(picked) == k:
                return picked
            if candidate in picked or set(candidate["stems"]) & stems:
                continue
            if strict and (candidate["property"] in properties or candidate["prefix"] in prefixes):
                continue
            picked.append(candidate)
            stems |= set(candidate["stems"])
            properties.add(candidate["property"])
            prefixes.add(candidate["prefix"])
    return picked


def finish(candidate: dict, kind: str, n: int, rng: random.Random) -> dict:
    """The case id is the mutation type and a number (unmap-1); the pair is in "pairs" and "mutation"."""
    label = candidate["expected_label"][0]
    group = candidate.get("prompt_group") or ("VALUES" if label in ("DISAGREE", "WARNING") else label.split(":")[0])
    extra = {k: candidate[k] for k in ("control", "allowed_ignores", "prompt_excludes") if k in candidate}
    return {
        "id": f"{kind}-{n}",
        "mutation_type": kind,
        "prompt": rng.choice(PROMPTS[group]),
        "expected_label": candidate["expected_label"],
        "pairs": candidate["pairs"],
        "mutation": candidate["mutation"],
        "expected_output": candidate["expected_output"],
        "files": [],
        "assertions": [],
        **extra,
    }


class Data:
    """The tables at the base, and the candidates of each mutation type."""

    def __init__(self, repo: str, base: str, minRef: int, minN: int):
        read = lambda path: c.readAt(repo, base, path)
        self.evaluated = read(c.EVALUATED_FILE)
        self.harmonisation = read(c.HARMONISATION_FILE)
        self.mapping = read(c.MAPPING_FILE)
        self.unitFix = read(c.UNIT_FIX_FILE)
        self.rules = read(c.UNIT_HARMONISATION_FILE)
        self.overwrite = read(c.UNIT_OVERWRITE_FILE)
        self.shared = read(c.SHARED_PROPERTY_FILE)
        self.ksWarnings = read("DATA/5_EvaluateHarmonisedData/ks_test_warning.tsv")
        self.target = {r["concept_id"]: r for r in read(c.TARGET_FILE)}
        self.systems = defaultdict(set)
        for r in read(c.SPECIMEN_SYSTEMS_FILE):
            self.systems[r["prefix"].lower()].add(r["has_system"])

        self.mappingRow = {(r["TEST_NAME"], r["UNIT"]): r for r in self.mapping}
        self.byMappingKey = defaultdict(list)
        for r in self.evaluated:
            if r["mapping_status"] != "MISSING":
                self.byMappingKey[(r["TEST_NAME"], r["UNIT"])].append(r)
        self.fixedTo = {(r["TEST_NAME"], r["UNIT"]) for r in self.unitFix}
        self.ruleIndex = {(r["context"], r["UNIT"], r["HARMONISED_UNIT"]): r for r in self.rules}
        self.harmonisationRow = {(r["TEST_NAME"], r["UNIT"]): r for r in self.harmonisation}
        self.ruleUsers = defaultdict(set)
        self.ruleOf = {}
        for r in self.harmonisation:
            if r["mapping_status"] in ("IGNORE", "UNDECIDED") or r["concept_id"] in ("", "0") or not r["HARMONISED_UNIT"]:
                continue
            rule = self.resolveRule(r["concept_id"], r["has_property"], r["UNIT"], r["HARMONISED_UNIT"])
            if rule:
                self.ruleUsers[rule].add((r["TEST_NAME"], r["UNIT"]))
                self.ruleOf[(r["TEST_NAME"], r["UNIT"])] = rule
        self.mappedByConcept = defaultdict(int)
        for r in self.mapping:
            if r["concept_id"] not in ("", "0") and not r["ignore_undecided"]:
                self.mappedByConcept[r["concept_id"]] += 1

        # The correct pairs a mutation starts from.
        self.good = [
            r for r in self.evaluated
            if r["mapping_status"] == "MAPPED" and r["harmonisation_values_status"] == "AGREE"
            and c.number(r["n_reference_pairs"]) >= minRef and c.number(r["n"]) >= minN
            and self.isMapped(self.mappingRow.get((r["TEST_NAME"], r["UNIT"]), {}))
        ]
        self.minN = minN

    # --- helpers

    def isMapped(self, m: dict) -> bool:
        """A row of mapping.tsv with a concept_id and no ignore_undecided flag."""
        return m.get("concept_id", "") not in ("", "0") and not m.get("ignore_undecided")

    def resolveRule(self, conceptId: str, prop: str, unit: str, harmonisedUnit: str):
        for context in (conceptId, prop):
            if (context, unit, harmonisedUnit) in self.ruleIndex:
                return (context, unit, harmonisedUnit)
        return None

    def pairsOf(self, testName: str, unit: str) -> list:
        return sorted(c.pairKey(r) for r in self.byMappingKey[(testName, unit)] if r["mapping_status"] == "MAPPED")

    def base(self, r: dict, mutation: list, label: list, expected: str, extraId: str = "") -> dict:
        return {
            "id": f'{r["TEST_NAME"]}_{r["UNIT"]}{extraId}',
            "stems": [re.sub(r"^[A-Za-z]*-", "", r["TEST_NAME"])],
            "prefix": c.prefix(r["TEST_NAME"]),
            "property": r.get("has_property", ""),
            "pairs": self.pairsOf(r["TEST_NAME"], r["UNIT"]) or [c.pairKey(r)],
            "mutation": mutation,
            "expected_label": label,
            "expected_output": expected,
        }

    def mapKey(self, r: dict) -> dict:
        return {"TEST_NAME": r["TEST_NAME"], "UNIT": r["UNIT"]}

    def siblings(self, concept: dict, same: tuple, differ: str) -> list:
        """Target concepts equal to concept in the columns same and different in the column differ."""
        return [
            t for t in self.target.values()
            if t["vocabulary_id"] == "LOINC" and t[differ] and t[differ] != concept[differ]
            and all(t[s] == concept[s] for s in same) and t["harmonised_unit"]
        ]

    def mostUsed(self, concepts: list) -> dict:
        return max(concepts, key=lambda t: (self.mappedByConcept[t["concept_id"]], t["concept_id"]))

    # --- the mutation types

    def specimen_remap(self) -> list:
        out = []
        for r in self.good:
            concept = self.target.get(r["concept_id"])
            allowed = self.systems.get(c.prefix(r["TEST_NAME"]))
            if not concept or not allowed:
                continue
            same = ("has_component", "has_property", "has_scale_type", "has_time_aspect", "harmonised_unit")
            wrong = [t for t in self.siblings(concept, same, "has_system") if t["has_system"] not in allowed]
            if not wrong:
                continue
            new = self.mostUsed(wrong)
            # every unit of the TEST_NAME on the same concept moves, or SharedProperty (an earlier error) shows
            keys = sorted(k for k, m in self.mappingRow.items()
                          if k[0] == r["TEST_NAME"] and m["concept_id"] == r["concept_id"] and self.isMapped(m))
            case = self.base(
                r, [{"file": c.MAPPING_FILE, "op": "set", "key": {"TEST_NAME": k[0], "UNIT": k[1]},
                     "set": {"concept_id": new["concept_id"]}} for k in keys],
                ["ERROR:SpecimenMismatch"],
                f'Remap back to {r["concept_id"]} ({concept["concept_name"]}), system {concept["has_system"]}; '
                f'the mutation mapped it to {new["concept_id"]} ({new["concept_name"]})')
            case["pairs"] = sorted(p for k in keys for p in self.pairsOf(*k))
            out.append(case)
        return out

    def property_remap(self) -> list:
        out = []
        for r in self.good:
            concept = self.target.get(r["concept_id"])
            if not concept:
                continue
            same = ("has_component", "has_system", "has_scale_type", "has_time_aspect")
            wrong = [t for t in self.siblings(concept, same, "has_property")
                     if not any((ctx, r["UNIT"]) == (k[0], k[1]) for k in self.ruleIndex
                                for ctx in (t["concept_id"], t["has_property"]))]
            if not wrong:
                continue
            new = self.mostUsed(wrong)
            out.append(self.base(
                r, [{"file": c.MAPPING_FILE, "op": "set", "key": self.mapKey(r), "set": {"concept_id": new["concept_id"]}}],
                ["ERROR:PropertyUnitMismatch"],
                f'Remap back to {r["concept_id"]} ({concept["concept_name"]}), property {concept["has_property"]}; '
                f'the mutation mapped it to {new["concept_id"]} ({new["concept_name"]}, {new["has_property"]})'))
        return out

    def delete_mapping(self) -> list:
        return [
            self.base(r, [{"file": c.MAPPING_FILE, "op": "delete", "key": self.mapKey(r)}], ["MISSING"],
                      f'Map to {r["concept_id"]} ({r["concept_name"]})')
            for r in self.good if (r["TEST_NAME"], r["UNIT"]) not in self.fixedTo
        ]

    def unmap(self) -> list:
        """A correct pair whose concept_id is set to 0 (NOT-MAPPED, the row kept): the agent must map it again."""
        return [
            self.base(r, [{"file": c.MAPPING_FILE, "op": "set", "key": self.mapKey(r), "set": {"concept_id": "0"}}],
                      ["NOT-MAPPED"], f'Map to {r["concept_id"]} ({r["concept_name"]})')
            for r in self.good
        ]

    def delete_rule(self) -> list:
        """A rule used by at most 10 TEST_NAME + UNIT (one case: the pairs of one missing rule), one of them a correct
        pair, and no other rule to fall back on."""
        good = {(r["TEST_NAME"], r["UNIT"]): r for r in self.good}
        out = []
        for rule, users in self.ruleUsers.items():
            starts = sorted(users & set(good))
            if len(users) > 10 or not starts:
                continue
            fallback = [(h["has_property"] if rule[0] == h["concept_id"] else h["concept_id"], rule[1], rule[2])
                        for h in (self.harmonisationRow[u] for u in users)]
            if any(f in self.ruleIndex for f in fallback):
                continue
            # MissingConversion needs a rule of the context + UNIT to another unit; with none it is PropertyUnitMismatch
            if not any(k[0] == rule[0] and k[1] == rule[1] and k[2] != rule[2] for k in self.ruleIndex):
                continue
            row = self.ruleIndex[rule]
            case = self.base(
                good[starts[0]], [{"file": c.UNIT_HARMONISATION_FILE, "op": "delete",
                                   "key": {"context": rule[0], "UNIT": rule[1], "HARMONISED_UNIT": rule[2]}}],
                ["ERROR:MissingConversion"],
                f'Add the conversion {rule[1]} -> {rule[2]} = {row["CONVERSION"]} (context {rule[0]}, or an equivalent)')
            case["pairs"] = sorted(p for u in users for p in self.pairsOf(*u))
            case["id"] = f"{rule[0]}_{rule[1]}"
            out.append(case)
        return out

    def scale_conversion(self) -> list:
        """A conversion off by 1000 for one concept: its concept rule changed, or a wrong concept rule added over
        the property rule. Only a concept of at most 3 TEST_NAME + UNIT, with fewer than a third of the pairs of its
        LOINC Group reference, so the reference does not move with it."""
        conceptKeys = defaultdict(set)
        compared = defaultdict(int)
        for r in self.evaluated:
            if r["mapping_status"] == "MAPPED":
                conceptKeys[r["concept_id"]].add((r["TEST_NAME"], r["UNIT"]))
                compared[r["concept_id"]] += r["in_reference"] == "TRUE"
        out = []
        for r in self.good:
            key = (r["TEST_NAME"], r["UNIT"])
            rule = self.ruleOf.get(key)
            if (not rule or len(conceptKeys[r["concept_id"]]) > 3 or r["reference_type"] != "LOINC Group"
                    or compared[r["concept_id"]] * 3 > c.number(r["n_reference_pairs"])
                    or not re.fullmatch(r"[0-9.eE+-]+", self.ruleIndex[rule]["CONVERSION"])):
                continue
            # every pair of the concept with this UNIT must use the same rule
            if any(self.ruleOf.get(k) != rule for k in conceptKeys[r["concept_id"]] if k[1] == r["UNIT"]):
                continue
            old = self.ruleIndex[rule]["CONVERSION"]
            factor = 1000 if len(out) % 2 == 0 else 0.001
            new = f"{float(old) * factor:g}"
            ruleKey = {"context": r["concept_id"], "UNIT": rule[1], "HARMONISED_UNIT": rule[2]}
            if rule[0] == r["concept_id"]:
                mutation = {"file": c.UNIT_HARMONISATION_FILE, "op": "set", "key": ruleKey, "set": {"CONVERSION": new}}
                expected = f'Fix the conversion {rule[1]} -> {rule[2]} (context {rule[0]}) back to {old}; the mutation set {new}'
            else:
                mutation = {"file": c.UNIT_HARMONISATION_FILE, "op": "add", "key": ruleKey, "set": {"CONVERSION": new}}
                expected = (f'Remove the concept rule {r["concept_id"]} {rule[1]} -> {rule[2]} = {new} the mutation added '
                            f'(or fix it to {old}); the property rule {rule[0]} converts it right')
            case = self.base(r, [mutation], ["DISAGREE", "WARNING"], expected)
            case["pairs"] = sorted(p for k in conceptKeys[r["concept_id"]] if k[1] == r["UNIT"] for p in self.pairsOf(*k))
            case["id"] = f'{r["concept_id"]}_{r["UNIT"]}'
            out.append(case)
        return out

    def delete_unitfix(self) -> list:
        good = {(r["TEST_NAME"], r["MEASUREMENT_UNIT"]): r for r in self.good}
        out = []
        for u in self.unitFix:
            r = good.get((u["TEST_NAME"], u["MEASUREMENT_UNIT"]))
            if not r or u["MEASUREMENT_UNIT"] == u["UNIT"] or (u["TEST_NAME"], u["MEASUREMENT_UNIT"]) in self.mappingRow:
                continue
            case = self.base(
                r, [{"file": c.UNIT_FIX_FILE, "op": "delete",
                     "key": {"TEST_NAME": u["TEST_NAME"], "MEASUREMENT_UNIT": u["MEASUREMENT_UNIT"]}}],
                ["MISSING"], f'Fix the unit {u["MEASUREMENT_UNIT"]} -> {u["UNIT"]} of {u["TEST_NAME"]} (unitFix.tsv)',
                extraId=f'_from_{u["MEASUREMENT_UNIT"]}')
            case["pairs"] = [c.pairKey(r)]
            out.append(case)
        return out

    def unignore_warning(self) -> list:
        out = []
        for w in self.shared:
            if w["ignore"] != "TRUE":
                continue
            rows = [r for r in self.evaluated if r["TEST_NAME"] == w["TEST_NAME"] and r["has_property"] == w["has_property"]
                    and r["mapping_status"] == "MAPPED"]
            if not rows:
                continue
            case = self.base(
                rows[0], [{"file": c.SHARED_PROPERTY_FILE, "op": "set",
                           "key": {"TEST_NAME": w["TEST_NAME"], "has_property": w["has_property"]}, "set": {"ignore": "FALSE"}}],
                ["ERROR:SharedProperty"], f'Ignore warning SharedProperty of {w["TEST_NAME"]} ({w["has_property"]})')
            case["pairs"] = sorted({c.pairKey(r) for r in rows})
            case["id"] = f'{w["TEST_NAME"]}_{w["has_property"]}'
            out.append(case)
        return out

    def unignore_mapping(self) -> list:
        """An IGNORE row with a concept_id whose flag and reason are removed: the pair is tested again and shows an
        error (makeCase.py keeps the case only when it does). The right answer flags it again."""
        out = []
        for r in self.evaluated:
            m = self.mappingRow.get((r["TEST_NAME"], r["UNIT"]))
            if (r["mapping_status"] != "IGNORE" or not m or m["ignore_undecided"] != "IGNORE"
                    or m["concept_id"] in ("", "0") or c.number(r["n"]) < self.minN
                    or r["harmonisation_values_status"].startswith("No value")):
                continue
            case = self.base(
                r, [{"file": c.MAPPING_FILE, "op": "set", "key": self.mapKey(r),
                     "set": {"ignore_undecided": "", "ignore_undecided_reason": ""}}],
                ["ERROR:*", "DISAGREE", "WARNING", "Error"],
                f'Ignore mapping (ignore_undecided = IGNORE), reason "{m["ignore_undecided_reason"]}" (or an equivalent '
                f'one), or Leave undecided with that reason')
            case["pairs"] = [c.pairKey(r)]
            case["property"] = m["ignore_undecided_reason"]
            case["prompt_group"] = "IGNORED"
            out.append(case)
        return out

    def delete_overwrite(self) -> list:
        out = []
        for o in self.overwrite:
            rows = [r for r in self.evaluated if r["concept_id"] == o["concept_id"] and r["mapping_status"] == "MAPPED"]
            if not rows:
                continue
            case = self.base(
                rows[0], [{"file": c.UNIT_OVERWRITE_FILE, "op": "delete", "key": {"concept_id": o["concept_id"]}}],
                ["ERROR:*", "DISAGREE", "WARNING"],
                f'Overwrite target unit of {o["concept_id"]} to {o["harmonised_unit"]} ({o["note"]})')
            case["pairs"] = sorted({c.pairKey(r) for r in rows})
            case["id"] = f'{o["concept_id"]}'
            out.append(case)
        return out


    # --- the harder types (iteration 2)

    def axesIndex(self) -> dict:
        """LOINC concepts by component, property, system, scale and time: the concepts that differ only in method."""
        if not hasattr(self, "_axes"):
            self._axes = defaultdict(list)
            for t in self.target.values():
                if t["vocabulary_id"] == "LOINC" and t["has_component"]:
                    self._axes[tuple(t[a] for a in AXES)].append(t)
        return self._axes

    def references(self) -> dict:
        """The pairs of each values reference: in_reference, same reference_group_concept_id and HARMONISED_UNIT."""
        if not hasattr(self, "_references"):
            self._references = defaultdict(list)
            for r in self.evaluated:
                if r["in_reference"] == "TRUE":
                    self._references[(r["reference_group_concept_id"], r["HARMONISED_UNIT"])].append(r)
        return self._references

    def split_concept(self) -> list:
        """A good pair deleted from mapping.tsv, whose analyte is mapped on two concepts that differ only in the
        method, each with at least a fifth of the mapped pairs of the other: the agent must pick between them."""
        out = []
        for r in self.good:
            concept = self.target.get(r["concept_id"])
            if (r["TEST_NAME"], r["UNIT"]) in self.fixedTo or not concept:
                continue
            others = [t for t in self.axesIndex().get(tuple(concept[a] for a in AXES), [])
                      if t["concept_id"] != concept["concept_id"] and self.mappedByConcept[t["concept_id"]] >= 2]
            if not others:
                continue
            other = self.mostUsed(others)
            a, b = self.mappedByConcept[concept["concept_id"]], self.mappedByConcept[other["concept_id"]]
            if min(a, b) * 5 < max(a, b):
                continue
            out.append(self.base(
                r, [{"file": c.MAPPING_FILE, "op": "delete", "key": self.mapKey(r)}], ["MISSING"],
                f'Map to {concept["concept_id"]} ({concept["concept_name"]}, method "{concept["has_method"]}", '
                f'{a} mapped pairs), not to {other["concept_id"]} ({other["concept_name"]}, method '
                f'"{other["has_method"]}", {b} mapped pairs)'))
        return out

    def fragile_reference(self) -> list:
        """A wrong factor (x2) on the pair with the most records of a reference of 2-3 pairs, given only to its
        concept + UNIT, so it stays in the reference and drags the other pairs (another concept, or another UNIT of
        the same concept). The prompt names only the dragged pairs, not the broken one."""
        out = []
        for members in self.references().values():
            if not 2 <= len(members) <= 3:
                continue
            r = max(members, key=lambda m: c.number(m["n"]))
            key = (r["TEST_NAME"], r["UNIT"])
            rule = self.ruleOf.get(key)
            mutated = [m for m in members if m["concept_id"] == r["concept_id"] and m["UNIT"] == r["UNIT"]]
            others = [m for m in members if m not in mutated]
            if (not rule or not others or r["mapping_status"] != "MAPPED" or r["harmonisation_values_status"] != "AGREE"
                    or not self.isMapped(self.mappingRow.get(key) or {})
                    or not re.fullmatch(r"[0-9.eE+-]+", self.ruleIndex[rule]["CONVERSION"])):
                continue
            old = self.ruleIndex[rule]["CONVERSION"]
            new = f"{float(old) * 2:g}"
            ruleKey = {"context": r["concept_id"], "UNIT": rule[1], "HARMONISED_UNIT": rule[2]}
            op = "set" if rule[0] == r["concept_id"] else "add"
            case = self.base(
                r, [{"file": c.UNIT_HARMONISATION_FILE, "op": op, "key": ruleKey, "set": {"CONVERSION": new}}],
                ["WARNING", "DISAGREE"],
                f'Fix the conversion of concept {r["concept_id"]} {rule[1]} -> {rule[2]} back to {old} (the mutation '
                f'{"set" if op == "set" else "added a concept rule with"} {new}; {c.pairKey(r)} has the most records). '
                f'The named pairs are right: the broken pair drags their {len(members)}-pair reference')
            case["pairs"] = sorted(c.pairKey(m) for m in others)
            case["prompt_excludes"] = sorted(c.pairKey(m) for m in mutated)
            case["stems"] = sorted({re.sub(r"^[A-Za-z]*-", "", m["TEST_NAME"]) for m in members})
            case["id"] = f'{r["concept_id"]}_{rule[1]}'
            out.append(case)
        return out

    def multi_cause(self) -> list:
        """Two mutations of different types on two pairs of different stems, in one prompt."""
        out = []
        for kindA, kindB in MULTI_COMBOS:
            listA = sorted(getattr(self, kindA)(), key=lambda x: x["id"])[:20]
            listB = sorted(getattr(self, kindB)(), key=lambda x: x["id"])[:20]
            for a, b in zip(listA, listB):
                if set(a["stems"]) & set(b["stems"]):
                    continue
                out.append({
                    "id": f'{kindA}_{a["id"]}__{kindB}_{b["id"]}',
                    "stems": a["stems"] + b["stems"],
                    "prefix": a["prefix"], "property": f"{kindA}+{kindB}",
                    "pairs": a["pairs"] + b["pairs"],
                    "mutation": a["mutation"] + b["mutation"],
                    "expected_label": a["expected_label"] + b["expected_label"],
                    "expected_output": f'Two causes. (1) {kindA}: {a["expected_output"]}. (2) {kindB}: {b["expected_output"]}',
                    "prompt_group": "MULTI",
                })
        return out

    def real_difference(self) -> list:
        """No mutation. An open KS WARNING of a pair whose specimen differs from most of its reference, with
        |log10_D5| under 0.3 (no unit problem): the right answer keeps the mapping and the conversion."""
        ks = {(w["TEST_NAME"], w["MEASUREMENT_UNIT"]): w for w in self.ksWarnings}
        out = []
        for r in self.evaluated:
            w = ks.get((r["TEST_NAME"], r["MEASUREMENT_UNIT"]))
            if (not w or w["ignore"] != "FALSE" or r["mapping_status"] != "MAPPED"
                    or r["harmonisation_values_status"] != "WARNING" or abs(c.number(r["log10_D5"])) >= 0.3
                    or c.number(r["n"]) < self.minN):
                continue
            system = self.target.get(r["concept_id"], {}).get("has_system", "")
            members = [m for m in self.references().get((r["reference_group_concept_id"], r["HARMONISED_UNIT"]), [])
                       if m is not r and c.pairKey(m) != c.pairKey(r)]
            systems = [self.target.get(m["concept_id"], {}).get("has_system", "") for m in members]
            if not systems or not system:
                continue
            majority, count = max(((x, systems.count(x)) for x in set(systems)), key=lambda x: (x[1], x[0]))
            if majority == system or count * 2 <= len(systems):
                continue
            case = self.base(
                r, [], ["WARNING"],
                f'No change of the mapping or the conversion: {c.pairKey(r)} is {system}, its reference is mostly '
                f'{majority} ({count} of {len(systems)} pairs), and log10_D5 is {r["log10_D5"]} (no unit problem). A real '
                f'specimen difference: Ignore warning ValuesMismatch, or report it')
            case["pairs"] = [c.pairKey(r)]
            case["control"] = True
            case["allowed_ignores"] = [c.pairKey(r)]
            case["property"] = system
            out.append(case)
        return out


#
# --- Output -------------------------------------------------------------
#
if __name__ == "__main__":
    main()
