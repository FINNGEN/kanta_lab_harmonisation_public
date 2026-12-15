#
# Evidence (step 2 of the fix-errors skill): the unit rules of a property or a concept. For each has_property
# (or the property of each concept_id) given: the rows of unitHarmonisation.tsv for the property and for its
# concepts, the target units of its concepts (with where they come from: a target unit few concepts have points
# to a lab2clean error, not a missing rule), and the rows of harmonisedUnitOverwrite.tsv of its concepts.
#
# Usage: python3 .claude/skills/fix-errors/scripts/showUnitRules.py <has_property|concept_id> [...] [--unit U]
#
# --unit shows only the rules from that UNIT (case insensitive). A property with spaces goes in quotes, e.g.
# "Mass Concentration".
#

#
# --- Imports -------------------------------------------------------------
#
import argparse
import collections

from _common import TARGET_FILE, UNIT_HARMONISATION_FILE, UNIT_OVERWRITE_FILE, readTable

#
# --- Configuration -------------------------------------------------------------
#
parser = argparse.ArgumentParser()
parser.add_argument("terms", nargs="+")
parser.add_argument("--unit", default="")
args = parser.parse_args()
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
propertyOf = {r["concept_id"]: r["has_property"] for r in target}
properties = []
for t in args.terms:
    p = propertyOf.get(t, t) if t.isdigit() else t
    if p not in properties:
        properties.append(p)

#
# --- Output -------------------------------------------------------------
#
for prop in properties:
    concepts = {r["concept_id"]: r for r in target if r["has_property"] == prop}
    print(f"\n# {prop} ({len(concepts)} concepts in targetTable.tsv)")
    print("\n## unitHarmonisation.tsv rules (context = the property, or one of its concepts)\n")
    for r in rules:
        if (r["context"] == prop or r["context"] in concepts) and args.unit.lower() in r["UNIT"].lower():
            note = f'  [concept {concepts[r["context"]]["concept_name"][:50]}]' if r["context"] in concepts else ""
            print(f'{r["context"]}\t{r["UNIT"]}\t-> {r["HARMONISED_UNIT"]}\tx {r["CONVERSION"]}{note}')
    print("\n## Target units of its concepts (harmonised_unit [source] concepts)\n")
    units = collections.Counter((c["harmonised_unit"], c["harmonised_unit_source"]) for c in concepts.values())
    for (u, s), n in units.most_common():
        print(f"{u or '(none)'} [{s}] {n}")
    print("\n## harmonisedUnitOverwrite.tsv rows of its concepts\n")
    for r in overwrites:
        if r["concept_id"] in concepts:
            print(f'{r["concept_id"]}\t{concepts[r["concept_id"]]["concept_name"][:50]}\t{r["harmonised_unit"]}\t{r["note"]}')
