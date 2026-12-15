#
# Evidence (step 2 of the fix-errors skill): the unit rules of a property or a concept. For each has_property
# (or the property of each concept_id) given: the rows of unitHarmonisation.tsv for the property and for its
# concepts, the target units of its concepts (with where they come from: a target unit few concepts have points
# to a lab2clean error, not a missing rule), and the rows of harmonisedUnitOverwrite.tsv of its concepts.
#
# Usage: python3 .claude/skills/fix-errors/scripts/showUnitRules.py <has_property|concept_id> [...] [--unit U]
#
# --unit shows only the rules from that UNIT (case insensitive), and then the other rules of the property to the same
# target units: the analogous rules (e.g. for a missing miu/l, the mu/l -> 10*-3.[iU]/L x 1 rule). A property with
# spaces goes in quotes, e.g. "Mass Concentration". It also flags a CONFLICT: a concept rule whose factor differs
# from the property rule for the same UNIT and target (a ratio of 10^n is a factor error; the property rule should
# win unless it has side effects). A concept with no has_property (SNOMED, ...) shows only its own rules and
# overwrite.
#

#
# --- Imports -------------------------------------------------------------
#
import argparse
import collections
import math
import re
import sys

from _common import TARGET_FILE, UNIT_HARMONISATION_FILE, UNIT_OVERWRITE_FILE, parseOptions, readTable

#
# --- Configuration -------------------------------------------------------------
#
parser = argparse.ArgumentParser()
parser.add_argument("terms", nargs="+")
parser.add_argument("--unit", default="")
args = parseOptions(parser, sys.argv[1:])
print(f"Configuration: terms = {args.terms}, unit = {args.unit}")

#
# --- Input -------------------------------------------------------------
#
target = readTable(TARGET_FILE)
rules = readTable(UNIT_HARMONISATION_FILE)
overwrites = readTable(UNIT_OVERWRITE_FILE)

#
# --- Action -------------------------------------------------------------
#
byId = {r["concept_id"]: r for r in target}
groups = []  # (property, concepts to show)
for t in args.terms:
    if t.isdigit() and not byId.get(t, {}).get("has_property"):
        groups.append(("", {t: byId.get(t, {"concept_name": "(not in targetTable.tsv)", "harmonised_unit": "",
                                           "harmonised_unit_source": ""})}))
        continue
    prop = byId[t]["has_property"] if t.isdigit() and t in byId else t
    if prop not in [g[0] for g in groups]:
        groups.append((prop, {r["concept_id"]: r for r in target if r["has_property"] == prop}))


def factor(value: str):
    return float(value) if re.fullmatch(r"[0-9.eE+-]+", value or "") else None


def show(r: dict, concepts: dict) -> str:
    note = f'  [concept {concepts[r["context"]]["concept_name"][:50]}]' if r["context"] in concepts else ""
    return f'{r["context"]}\t{r["UNIT"]}\t-> {r["HARMONISED_UNIT"]}\tx {r["CONVERSION"]}{note}'


#
# --- Output -------------------------------------------------------------
#
for prop, concepts in groups:
    unit = args.unit.lower()
    own = [r for r in rules if (r["context"] == prop and prop) or r["context"] in concepts]
    print(f"\n# {prop or 'concept ' + ', '.join(concepts) + ' (no has_property)'} ({len(concepts)} concepts)")
    print("\n## unitHarmonisation.tsv rules (context = the property, or one of its concepts)\n")
    shown = [r for r in own if unit in r["UNIT"].lower()]
    for r in shown:
        print(show(r, concepts))
    if unit:
        # the targets of the rules shown and of the concepts given; with neither, the 3 most common target units
        named = [byId[t]["harmonised_unit"] for t in args.terms if t in concepts and byId.get(t, {}).get("harmonised_unit")]
        common = [u for (u, _), _n in collections.Counter(
            (c["harmonised_unit"], 0) for c in concepts.values() if c["harmonised_unit"]).most_common(3)]
        targets = ({r["HARMONISED_UNIT"] for r in shown} | set(named)) or set(common)
        analogous = [r for r in own if r not in shown and r["HARMONISED_UNIT"] in targets]
        print(f"\n## Other rules of the property to the same target units (analogous rules)\n")
        for r in analogous[:30]:
            print(show(r, concepts))
    print("\n## Conflicts: a concept rule with another factor than the property rule\n")
    propertyRules = {(r["UNIT"], r["HARMONISED_UNIT"]): r for r in own if r["context"] == prop and prop}
    conflicts = 0
    for r in own:
        p = propertyRules.get((r["UNIT"], r["HARMONISED_UNIT"])) if r["context"] in concepts else None
        a, b = factor(r["CONVERSION"]), factor(p["CONVERSION"]) if p else None
        if p and a and b and abs(a / b - 1) > 1e-6:
            ratio = a / b
            power = " (10^%d: a factor error?)" % round(math.log10(ratio)) if abs(math.log10(ratio) - round(math.log10(ratio))) < 0.01 else ""
            print(f'CONFLICT: {r["context"]} {r["UNIT"]} x{r["CONVERSION"]} overrides {prop} {r["UNIT"]} x{p["CONVERSION"]} '
                  f"(ratio {ratio:g}){power}")
            conflicts += 1
    print("none" if not conflicts else "")
    if prop:
        print("\n## Target units of its concepts (harmonised_unit [source] concepts)\n")
        units = collections.Counter((c["harmonised_unit"], c["harmonised_unit_source"]) for c in concepts.values())
        for (u, src), n in units.most_common():
            print(f"{u or '(none)'} [{src}] {n}")
    print("\n## harmonisedUnitOverwrite.tsv rows of its concepts\n")
    for r in overwrites:
        if r["concept_id"] in concepts:
            print(f'{r["concept_id"]}\t{concepts[r["concept_id"]]["concept_name"][:50]}\t{r["harmonised_unit"]}\t{r["note"]}')
