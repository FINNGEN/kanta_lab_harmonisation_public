#
# Compares evaluatedHarmonisedKantaAgregatedTable.tsv in the working tree with a commit (default HEAD), for the
# Result of the report of the fix-errors skill (step 6): the pairs that changed, the records newly approved,
# and the change of the counts of mapping_status and harmonisation_values_status.
#
# Usage: python3 .claude/skills/fix-errors/scripts/compareWithHead.py [<commit>] [--case <pattern|concept_id> ...]
# (--case last: everything after it is a case term)
#
# A case must start from a clean working tree, so the difference with HEAD is the case. With --case, the
# changed pairs are split into the pairs of the case (TEST_NAME contains a pattern, or concept_id or
# group_concept_id, before or after, is one of the ids) and the other pairs changed: the side effects, each
# of which must be explained.
#

#
# --- Imports -------------------------------------------------------------
#
import argparse
import collections
import csv
import io
import subprocess
import sys

#
# --- Configuration -------------------------------------------------------------
#
# Everything after --case is a case term, also a TEST_NAME that starts with "-" (e.g. -neut).
argv = sys.argv[1:]
caseTerms = argv[argv.index("--case") + 1 :] if "--case" in argv else []
argv = argv[: argv.index("--case")] if "--case" in argv else argv
parser = argparse.ArgumentParser()
parser.add_argument("revision", nargs="?", default="HEAD")
args = parser.parse_args(argv)
args.case = caseTerms
revision = args.revision
caseIds = {t for t in args.case if t.isdigit()}
casePatterns = [t.lower() for t in args.case if not t.isdigit()]
EVALUATED_FILE = "DATA/5_EvaluateHarmonisedData/evaluatedHarmonisedKantaAgregatedTable.tsv"
COMPARED_COLUMNS = [
    "mapping_status",
    "harmonisation_values_status",
    "UNIT",
    "concept_id",
    "target_unit",
    "HARMONISED_UNIT",
    "CONVERSION",
    "KS",
    "log10_D5",
]
print(f"Configuration: revision = {revision}, case = {args.case}")


#
# --- Input -------------------------------------------------------------
#
def readPairs(text: str) -> dict:
    rows = csv.DictReader(io.StringIO(text), delimiter="\t")
    return {(r["TEST_NAME"], r["MEASUREMENT_UNIT"]): r for r in rows}


before = readPairs(
    subprocess.run(
        ["git", "show", f"{revision}:{EVALUATED_FILE}"], capture_output=True, text=True, check=True
    ).stdout
)
with open(EVALUATED_FILE, newline="", encoding="utf-8") as f:
    after = readPairs(f.read())

#
# --- Action -------------------------------------------------------------
#
changed = [
    key
    for key in after
    if key not in before or any(before[key][c] != after[key][c] for c in COMPARED_COLUMNS)
]
changed.sort(key=lambda key: -float(after[key]["n"] or 0))
newlyApproved = [
    key
    for key in changed
    if after[key]["mapping_status"] == "APPROVED"
    and before.get(key, {}).get("mapping_status") != "APPROVED"
]


def inCase(key: tuple) -> bool:
    rows = [r for r in (after.get(key), before.get(key)) if r]
    return any(
        r["concept_id"] in caseIds
        or any(g in caseIds for g in r["group_concept_id"].split(";"))
        or any(p in r["TEST_NAME"].lower() for p in casePatterns)
        for r in rows
    )


caseChanged = [key for key in changed if not args.case or inCase(key)]
otherChanged = [key for key in changed if args.case and not inCase(key)]


def counts(pairs: dict, column: str) -> collections.Counter:
    return collections.Counter(r[column].split(":")[0] for r in pairs.values())


#
# --- Output -------------------------------------------------------------
#
def printPairs(title: str, keys: list) -> None:
    print(f"\n## {title} ({len(keys)})\n")
    print("| pair | n | mapping_status | values_status | concept_id | HARMONISED_UNIT | CONVERSION | KS | log10_D5 |")
    print("|" + "---|" * 9)
    for key in keys:
        a, b = after[key], before.get(key, {})

        def show(column: str) -> str:
            old = b.get(column, "")
            return a[column] if old == a[column] else f"{old or '(none)'} -> {a[column] or '(none)'}"

        unit = a["MEASUREMENT_UNIT"] if a["MEASUREMENT_UNIT"] == a["UNIT"] else f'{a["MEASUREMENT_UNIT"]}->{a["UNIT"]}'
        print(
            f'| {a["TEST_NAME"]}[{unit}] | {a["n"]} | {show("mapping_status")} | '
            f'{show("harmonisation_values_status")[:60]} | {show("concept_id")} | {show("HARMONISED_UNIT")} | '
            f'{show("CONVERSION")} | {show("KS")} | {show("log10_D5")} |'
        )


if args.case:
    printPairs("Changed pairs of the case", caseChanged)
    printPairs("Other pairs changed: side effects, explain each one", otherChanged)
else:
    printPairs("Changed pairs", changed)

print(
    f"\nNewly APPROVED: {len(newlyApproved)} pairs, "
    f'{sum(int(float(after[k]["n"] or 0)) for k in newlyApproved):,} records'
)
for column in ["mapping_status", "harmonisation_values_status"]:
    old, new = counts(before, column), counts(after, column)
    diff = {k: (old[k], new[k]) for k in sorted(set(old) | set(new)) if old[k] != new[k]}
    print(f"\n## {column} counts that changed\n")
    for k, (o, n) in diff.items():
        print(f"- {k}: {o:,} -> {n:,}")
