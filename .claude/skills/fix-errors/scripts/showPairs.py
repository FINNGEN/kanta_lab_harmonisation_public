#
# Evidence (step 2 of the fix-errors skill): the pairs of evaluatedHarmonisedKantaAgregatedTable.tsv whose
# TEST_NAME contains one of the patterns, or whose concept_id or group_concept_id is one of the given ids, with
# their statuses, units, values tests (KS, log10_D5, range_match) and specimen (the prefix against has_system of
# the concept, from specimenSystems.tsv); their rows of mapping.tsv and unitFix.tsv; and their concepts.
#
# Usage: python3 .claude/skills/fix-errors/scripts/showPairs.py <TEST_NAME[UNIT]|/regex/|pattern|concept_id> [...]
#            [--min-n N]
#
# The terms are described in _common.py (an exact pair, a /regex/, a concept_id, or a part of TEST_NAME; put "--"
# before a term that starts with "-"). Pairs with fewer than --min-n records (default 0) are left out of the pairs
# table. Besides the pairs it prints the evidence most cases turn on:
#   - the MAPPED pairs and records of each concept of these pairs (sibling consensus: an outlier concept);
#   - the same stem (TEST_NAME without its prefix) mapped by unit, across all TEST_NAMEs;
#   - the rows of mapping.tsv and unitFix.tsv, with a note on a row that looks like a lost ignore (NOT-MAPPED with
#     no flag, while rows of the same TEST_NAME or concept are IGNORE or UNDECIDED);
#   - for a MISSING pair, the unitFix.tsv rows of other tests with the same MEASUREMENT_UNIT (e.g. every `form`).
# The deciles are the raw values (decile_value, before conversion). The target units of a property are in
# showUnitRules.py, the warning rows in showWarnings.py.
#

#
# --- Imports -------------------------------------------------------------
#
import argparse
import collections
import re
import sys

from _common import (
    EVALUATED_FILE, MAPPING_FILE, SPECIMEN_SYSTEMS_FILE, TARGET_FILE, UNIT_FIX_FILE,
    Selection, cell, number, pairLabel, parseOptions, prefix, ranges, readTable,
)

#
# --- Configuration -------------------------------------------------------------
#
parser = argparse.ArgumentParser()
parser.add_argument("terms", nargs="+")
parser.add_argument("--min-n", type=float, default=0)
args = parseOptions(parser, sys.argv[1:])
selection = Selection(args.terms)
ids = selection.ids
print(f"Configuration: terms = {args.terms}, min_n = {args.min_n}")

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
    (r for r in evaluated if selection.matches(r) and number(r["n"]) >= args.min_n),
    key=lambda r: (r["concept_id"], -number(r["n"])),
)
testNames = {r["TEST_NAME"] for r in pairs}
STEM = re.compile(r"^[a-z]*-")


def stem(testName: str) -> str:
    return STEM.sub("", testName.lower())


stems = {stem(t) for t in testNames}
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
    "values tests (KS, log10_D5, range_match)", "reference (pairs)", "reference_range", "test_outcome", "raw deciles",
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

selection.warnIfEmpty(pairs)

# Sibling consensus: the MAPPED pairs (and records) of each concept of these pairs and of their stems.
mapped = collections.defaultdict(lambda: [0, 0.0])
for r in evaluated:
    if r["mapping_status"] == "MAPPED" and r["concept_id"]:
        mapped[r["concept_id"]][0] += 1
        mapped[r["concept_id"]][1] += number(r["n"])
nameOf = {r["concept_id"]: r["concept_name"] for r in target}
stemConcepts = {r["concept_id"] for r in mapping if stem(r["TEST_NAME"]) in stems and r["concept_id"]}
print("\n## Mapped pairs per concept (these pairs and their stems)\n")
for cid in sorted(conceptIds | stemConcepts, key=lambda x: -mapped[x][0]):
    if cid in ("", "0"):
        continue
    n, records = mapped[cid]
    print(f"{cid}\t{n} mapped pairs ({records / 1e6:.2f} M records)\t{nameOf.get(cid, '')[:70]}")

print("\n## Same stem, mapping by unit (all TEST_NAMEs whose stem is one of these)\n")
byUnit = collections.defaultdict(collections.Counter)
for r in mapping:
    if stem(r["TEST_NAME"]) in stems:
        state = r["ignore_undecided"] and f'{r["ignore_undecided"]} ({r["concept_id"]}): {r["ignore_undecided_reason"]}' or (
            r["concept_id"] if r["concept_id"] not in ("", "0") else "0 (not mapped)")
        byUnit[r["UNIT"] or "(no unit)"][state] += 1
for unit, states in sorted(byUnit.items()):
    print(f"{unit}\t" + "; ".join(f"{s} x{n}" for s, n in states.most_common()))

print("\n## mapping.tsv rows of these TEST_NAMEs or concepts\n")
rows = [r for r in mapping if r["TEST_NAME"] in testNames or r["concept_id"] in conceptIds]
for r in rows:
    print("\t".join(v or "" for v in r.values()))
reasons = {f'{r["ignore_undecided"]}: {r["ignore_undecided_reason"]}' for r in rows if r["ignore_undecided"]}
lost = [r for r in rows if r["concept_id"] in ("", "0") and not r["ignore_undecided"]]
if reasons and lost:
    print(f"\nNote: {', '.join(r['TEST_NAME'] + '[' + r['UNIT'] + ']' for r in lost)} not mapped (concept_id 0) with no "
          f"flag, while rows of the same TEST_NAME or concept are flagged ({'; '.join(sorted(reasons))}): a lost ignore?")

print("\n## unitFix.tsv rows of these TEST_NAMEs\n")
for r in unitFix:
    if r["TEST_NAME"] in testNames:
        print("\t".join(v or "" for v in r.values()))

missingUnits = {r["MEASUREMENT_UNIT"] for r in pairs if r["mapping_status"] == "MISSING" and r["MEASUREMENT_UNIT"]}
if missingUnits:
    print("\n## unitFix.tsv rows of other tests with the MEASUREMENT_UNIT of a MISSING pair\n")
    for r in [u for u in unitFix if u["MEASUREMENT_UNIT"] in missingUnits and u["TEST_NAME"] not in testNames][:20]:
        print("\t".join(v or "" for v in r.values()))

print("\n## Concepts and their Groups (targetTable.tsv)\n")
for r in target:
    if r["concept_id"] in conceptIds or r["group_concept_id"] in ids:
        print(
            f'{r["concept_id"]}\t{r["concept_code"]}\t{r["concept_name"][:70]}\t{r["has_property"]}\t'
            f'{r["has_system"]}\t{r["has_scale_type"]}\t{r["harmonised_unit"]} ({r["harmonised_unit_source"]})\t'
            f'group {r["group_concept_id"]}'
        )
