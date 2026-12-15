#
# Evaluates a scenario (step 5 of the fix-errors skill): compares evaluatedHarmonisedKantaAgregatedTable.tsv of
# the working tree (run it inside .worktrees/S<n>) with a commit (default HEAD) and prints:
#   - Expected: each pair of expected.tsv against its result (when the file exists);
#   - Fixed: the rule of README.md: the problem of every pair of the case is gone, and no new problem appeared in
#     the pairs of the case or in the other pairs of their concepts or LOINC Groups;
#   - the changed pairs of the case, and the other pairs changed (side effects, each to be explained);
#   - the records newly approved and the change of the counts of mapping_status and harmonisation_values_status.
#
# Usage: python3 ../../.claude/skills/fix-errors/scripts/compareWithHead.py [<commit>] [--expected FILE]
#                                                                [--case <TEST_NAME[UNIT]|pattern|concept_id> ...]
# (--case last: everything after it is a case term, also a TEST_NAME that starts with "-")
#
# The problem of a pair is its mapping_status when it is ERROR:<reason>, MISSING or NOT-APPROVED, else, for an
# APPROVED pair, its values status when it is WARNING, DISAGREE or Error. IGNORE and the informative values
# statuses (Not compared, No value) are no problem. The case pairs are the exact pairs (TEST_NAME[MEASUREMENT_UNIT])
# and the pairs whose TEST_NAME contains a pattern; a concept_id or group_concept_id adds its pairs to the ones
# checked for new problems (and is the case only when no pair or pattern is given). The concepts and Groups of the
# case pairs, before and after, are always checked.
#
# expected.tsv (default: expected.tsv in the current directory, the root of the worktree), tab separated:
#   pair	mapping_status	values_status
#   p-inr[inr]	APPROVED	AGREE
# pair is TEST_NAME[MEASUREMENT_UNIT]; a status matches when the result starts with it; empty = any.
#

#
# --- Imports -------------------------------------------------------------
#
import argparse
import collections
import csv
import io
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import EVALUATED_FILE, groupIds, number  # noqa: E402

#
# --- Configuration -------------------------------------------------------------
#
argv = sys.argv[1:]
caseTerms = argv[argv.index("--case") + 1:] if "--case" in argv else []
argv = argv[: argv.index("--case")] if "--case" in argv else argv
parser = argparse.ArgumentParser()
parser.add_argument("revision", nargs="?", default="HEAD")
parser.add_argument("--expected", default="expected.tsv")
args = parser.parse_args(argv)
revision = args.revision
casePairs = {t for t in caseTerms if "[" in t}
caseIds = {t for t in caseTerms if t.isdigit()}
casePatterns = [t.lower() for t in caseTerms if not t.isdigit() and "[" not in t]
COMPARED_COLUMNS = [
    "mapping_status", "harmonisation_values_status", "UNIT", "concept_id", "target_unit", "HARMONISED_UNIT",
    "CONVERSION", "KS", "log10_D5", "range_match",
]
MAPPING_PROBLEMS = ("ERROR", "MISSING", "NOT-APPROVED")
VALUES_PROBLEMS = ("WARNING", "DISAGREE", "Error")
print(f"Configuration: revision = {revision}, expected = {args.expected}, case = {caseTerms}")


#
# --- Input -------------------------------------------------------------
#
def readPairs(text: str) -> dict:
    rows = csv.DictReader(io.StringIO(text), delimiter="\t")
    return {(r["TEST_NAME"], r["MEASUREMENT_UNIT"]): r for r in rows}


before = readPairs(
    subprocess.run(["git", "show", f"{revision}:{EVALUATED_FILE}"], capture_output=True, text=True, check=True).stdout
)
with open(EVALUATED_FILE, newline="", encoding="utf-8") as f:
    after = readPairs(f.read())
expected = []
if os.path.exists(args.expected):
    with open(args.expected, newline="", encoding="utf-8") as f:
        expected = list(csv.DictReader(f, delimiter="\t"))


#
# --- Action -------------------------------------------------------------
#
def label(key: tuple) -> str:
    return f"{key[0]}[{key[1]}]"


def problem(r: dict) -> str:
    """The open problem of a pair, or "" when it has none."""
    if not r:
        return ""
    status = r["mapping_status"]
    if status.startswith(MAPPING_PROBLEMS):
        return status
    values = r["harmonisation_values_status"].split(":")[0]
    if status == "APPROVED" and values.startswith(VALUES_PROBLEMS):
        return values
    return ""


changed = [k for k in after if k not in before or any(before[k][c] != after[k][c] for c in COMPARED_COLUMNS)]
changed.sort(key=lambda k: -number(after[k]["n"]))
newlyApproved = [
    k for k in changed if after[k]["mapping_status"] == "APPROVED" and before.get(k, {}).get("mapping_status") != "APPROVED"
]


def inCase(key: tuple) -> bool:
    """An exact pair or a pattern of TEST_NAME; the ids only when the case has no pair or pattern."""
    if label(key) in casePairs or any(p in key[0].lower() for p in casePatterns):
        return True
    if casePairs or casePatterns:
        return False
    rows = [r for r in (after.get(key), before.get(key)) if r]
    return any(r["concept_id"] in caseIds or bool(groupIds(r) & caseIds) for r in rows)


caseKeys = [k for k in after if caseTerms and inCase(k)]
caseChanged = [k for k in changed if not caseTerms or inCase(k)]
otherChanged = [k for k in changed if caseTerms and not inCase(k)]

# Fixed: the problems of the case pairs are gone, and no pair of the case or of their concepts / Groups has a new
# problem (a problem after that it did not have before).
neighbourConcepts, neighbourGroups = set(caseIds), set(caseIds)
for k in caseKeys:
    for r in (after.get(k), before.get(k)):
        if r:
            neighbourConcepts.add(r["concept_id"])
            neighbourGroups |= groupIds(r)
neighbourConcepts -= {"", "0"}
neighbours = [
    k for k in after
    if k in caseKeys
    or after[k]["concept_id"] in neighbourConcepts
    or groupIds(after[k]) & neighbourGroups
    or (k in before and (before[k]["concept_id"] in neighbourConcepts or groupIds(before[k]) & neighbourGroups))
]
stillOpen = [k for k in caseKeys if problem(after[k])]
newProblems = [k for k in neighbours if problem(after[k]) and problem(after[k]) != problem(before.get(k, {}))]
newProblems = [k for k in newProblems if k not in stillOpen]


def counts(pairs: dict, column: str) -> collections.Counter:
    return collections.Counter(r[column].split(":")[0] for r in pairs.values())


#
# --- Output -------------------------------------------------------------
#
def printPairs(title: str, keys: list) -> None:
    print(f"\n## {title} ({len(keys)})\n")
    print("| pair | n | mapping_status | values_status | concept_id | HARMONISED_UNIT | CONVERSION | KS | log10_D5 | range_match |")
    print("|" + "---|" * 10)
    for key in keys:
        a, b = after[key], before.get(key, {})

        def show(column: str) -> str:
            old = b.get(column, "")
            return a[column] if old == a[column] else f"{old or '(none)'} -> {a[column] or '(none)'}"

        unit = a["MEASUREMENT_UNIT"] if a["MEASUREMENT_UNIT"] == a["UNIT"] else f'{a["MEASUREMENT_UNIT"]}->{a["UNIT"]}'
        print(
            f'| {a["TEST_NAME"]}[{unit}] | {a["n"]} | {show("mapping_status")} | '
            f'{show("harmonisation_values_status")[:60]} | {show("concept_id")} | {show("HARMONISED_UNIT")} | '
            f'{show("CONVERSION")} | {show("KS")} | {show("log10_D5")} | {show("range_match")} |'
        )


if expected:
    print(f"\n## Expected -> result ({len(expected)})\n")
    for e in expected:
        key = next((k for k in after if label(k) == e["pair"]), None)
        if key is None:
            print(f'- {e["pair"]}: NOT FOUND in the evaluated table')
            continue
        a = after[key]
        ok = a["mapping_status"].startswith(e.get("mapping_status") or "") and a[
            "harmonisation_values_status"
        ].startswith(e.get("values_status") or "")
        print(
            f'- {e["pair"]}: expected {e.get("mapping_status") or "any"} / {e.get("values_status") or "any"}, '
            f'got {a["mapping_status"]} / {a["harmonisation_values_status"]} — {"matches" if ok else "DIFFERS"}'
        )

if caseTerms:
    fixed = not stillOpen and not newProblems
    reasons = [f"{label(k)} still {problem(after[k])}" for k in stillOpen]
    reasons += [f"new {problem(after[k])} in {label(k)} (was {problem(before.get(k, {})) or 'no problem'})" for k in newProblems]
    print(f"\nFixed: {'yes' if fixed else 'no (' + '; '.join(reasons[:10]) + (' ...' if len(reasons) > 10 else '') + ')'}")
    print(f"  ({len(caseKeys)} case pairs; {len(neighbours)} pairs checked in their concepts and Groups)")
    printPairs("Changed pairs of the case", caseChanged)
    printPairs("Other pairs changed: side effects, explain each one", otherChanged)
else:
    printPairs("Changed pairs", changed)

print(f'\nNewly APPROVED: {len(newlyApproved)} pairs, {sum(int(number(after[k]["n"])) for k in newlyApproved):,} records')
for column in ["mapping_status", "harmonisation_values_status"]:
    old, new = counts(before, column), counts(after, column)
    diff = {k: (old[k], new[k]) for k in sorted(set(old) | set(new)) if old[k] != new[k]}
    print(f"\n## {column} counts that changed\n")
    for k, (o, n) in diff.items():
        print(f"- {k}: {o:,} -> {n:,}")
