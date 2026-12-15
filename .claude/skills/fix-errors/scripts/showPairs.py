#
# Evidence (step 2 of the fix-errors skill): the pairs of evaluatedHarmonisedKantaAgregatedTable.tsv whose
# TEST_NAME contains one of the patterns, or whose concept_id or group_concept_id is one of the given ids, with
# their statuses, units, values tests (KS, log10_D5, range_match) and specimen (the prefix against has_system of
# the concept, from specimenSystems.tsv); their rows of mapping.tsv and unitFix.tsv; and their concepts.
#
# Usage: python3 .claude/skills/fix-errors/scripts/showPairs.py <pattern|concept_id> [...] [--min-n N]
#
# A number is taken as a concept_id or group_concept_id, anything else as a part of TEST_NAME (put "--" before a
# pattern that starts with "-"). Pairs with fewer than --min-n records (default 0) are left out of the pairs
# table. The target units of a property are in showUnitRules.py, the warning rows in showWarnings.py.
#

#
# --- Imports -------------------------------------------------------------
#
import argparse
import collections

from _common import (
    EVALUATED_FILE, MAPPING_FILE, SPECIMEN_SYSTEMS_FILE, TARGET_FILE, UNIT_FIX_FILE,
    cell, matchesPair, number, pairLabel, prefix, ranges, readTable, splitTerms,
)

#
# --- Configuration -------------------------------------------------------------
#
parser = argparse.ArgumentParser()
parser.add_argument("terms", nargs="+")
parser.add_argument("--min-n", type=float, default=0)
args = parser.parse_args()
ids, patterns = splitTerms(args.terms)
print(f"Configuration: ids = {sorted(ids)}, patterns = {patterns}, min_n = {args.min_n}")

#
# --- Input -------------------------------------------------------------
#
evaluated = readTable(EVALUATED_FILE)
mapping = readTable(MAPPING_FILE)
unitFix = readTable(UNIT_FIX_FILE)
target = readTable(TARGET_FILE)
specimenSystems = collections.defaultdict(set)
for r in readTable(SPECIMEN_SYSTEMS_FILE):
    specimenSystems[r["prefix"]].add(r["has_system"])

#
# --- Action -------------------------------------------------------------
#
systemOf = {r["concept_id"]: r["has_system"] for r in target}
pairs = sorted(
    (r for r in evaluated if matchesPair(r, ids, patterns) and number(r["n"]) >= args.min_n),
    key=lambda r: (r["concept_id"], -number(r["n"])),
)
testNames = {r["TEST_NAME"] for r in pairs}
conceptIds = {r["concept_id"] for r in pairs if r["concept_id"] not in ("", "0")} | ids


def specimen(r: dict) -> str:
    """prefix -> has_system, with OK, MISMATCH or 'not checked' (prefix not listed, or no system)."""
    p, system = prefix(r["TEST_NAME"]), systemOf.get(r["concept_id"], "")
    if not r["concept_id"] or r["concept_id"] == "0":
        return p
    if p not in specimenSystems or system in ("", "XXX") or system.startswith("Patient"):
        return f"{p or '-'}/{system or '-'} (not checked)"
    return f"{p}/{system} ({'OK' if system in specimenSystems[p] else 'MISMATCH'})"


def valuesTests(r: dict) -> str:
    shift = " shift" if r["log10_D5_warning"] == "TRUE" else ""
    ks = f'KS {r["KS"]} D5 {r["log10_D5"]}{shift}' if r["KS"] else ""
    rangeMatch = f'range {r["range_match"]} ({r["range_match_n_records"]})' if r["range_match"] else ""
    return "; ".join(v for v in (ks, rangeMatch) if v)


#
# --- Output -------------------------------------------------------------
#
print(f"\n## Pairs ({len(pairs)})\n")
header = [
    "mapping_status", "values_status", "pair", "n", "subjects", "concept_id", "concept_name", "property",
    "specimen (prefix/has_system)", "target_unit (source)", "group", "HARMONISED_UNIT", "CONVERSION",
    "values tests (KS, log10_D5, range_match)", "reference (pairs)", "reference_range", "test_outcome", "deciles",
]
print("| " + " | ".join(header) + " |")
print("|" + "---|" * len(header))
for r in pairs:
    reference = f'{r["reference_type"]} {r["reference_group_concept_id"]} ({r["n_reference_pairs"]})'.strip()
    print(
        "| "
        + " | ".join(
            cell(v)
            for v in [
                r["mapping_status"],
                r["harmonisation_values_status"][:30],
                pairLabel(r),
                r["n"],
                r["n_subjects"],
                r["concept_id"],
                r["concept_name"][:50],
                r["has_property"],
                specimen(r),
                f'{r["target_unit"]} ({r["target_unit_source"][:20]})' if r["target_unit"] else "",
                r["group_concept_id"],
                r["HARMONISED_UNIT"],
                r["CONVERSION"],
                valuesTests(r),
                reference if r["n_reference_pairs"] else "",
                ranges(r)[:50],
                r["test_outcome"][:30],
                r["decile_value"],
            ]
        )
        + " |"
    )

print("\n## mapping.tsv rows of these TEST_NAMEs or concepts\n")
for r in mapping:
    if r["TEST_NAME"] in testNames or r["concept_id"] in conceptIds:
        print("\t".join(v or "" for v in r.values()))

print("\n## unitFix.tsv rows of these TEST_NAMEs\n")
for r in unitFix:
    if r["TEST_NAME"] in testNames:
        print("\t".join(v or "" for v in r.values()))

print("\n## Concepts and their Groups (targetTable.tsv)\n")
for r in target:
    if r["concept_id"] in conceptIds or r["group_concept_id"] in ids:
        print(
            f'{r["concept_id"]}\t{r["concept_code"]}\t{r["concept_name"][:70]}\t{r["has_property"]}\t'
            f'{r["has_system"]}\t{r["has_scale_type"]}\t{r["harmonised_unit"]} ({r["harmonised_unit_source"]})\t'
            f'group {r["group_concept_id"]}'
        )
