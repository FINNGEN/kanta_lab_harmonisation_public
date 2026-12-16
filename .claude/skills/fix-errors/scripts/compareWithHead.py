#
# Evaluates a scenario (step 5 of the fix-errors skill): compares evaluatedHarmonisedKantaAgregatedTable.tsv of
# the working tree (run it inside .worktrees/S<n>) with a commit (default HEAD) and prints:
#   - Expected: each pair of expected.tsv against its result (when the file exists);
#   - Fixed: the rule of README.md: the problem of every pair of the case is gone, and no new problem appeared in
#     the pairs of the case or in the other pairs of their concepts or LOINC Groups;
#   - the changed pairs of the case; the other pairs changed, split into side effects (their mapping or conversion
#     changed, or they have a new problem: each to be explained) and reference changes only (same mapping and
#     conversion, only KS / log10_D5 / range_match moved because the case pairs joined or left their reference: a
#     return to the state before the error, not a side effect);
#   - the rows added to or removed from the warning tables (also of mapped rows with no Kanta records, which are
#     not in the evaluated table) and the ERROR / WARNING lines of the step 4 validation that are new;
#   - the records newly MAPPED and the change of the counts of mapping_status and harmonisation_values_status.
#
# Usage: python3 ../../.claude/skills/fix-errors/scripts/compareWithHead.py [<commit>] [--expected FILE]
#                                                                [--case <TEST_NAME[UNIT]|pattern|concept_id> ...]
# (--case last: everything after it is a case term, also a TEST_NAME that starts with "-")
#
# The problem of a pair is its mapping_status when it is ERROR:<reason>, MISSING, NOT-MAPPED or UNDECIDED (work left),
# else, for a MAPPED pair, its values status when it is WARNING, DISAGREE or Error. IGNORE and the informative values
# statuses (Not compared, No value) are no problem. A values WARNING or DISAGREE whose row of ks_test_warning.tsv
# has ignore = TRUE is accepted: shown as "<status> (ignored)", and no problem. The case terms are those of
# _common.py (exact pairs in any unitFix form, /regex/, parts of TEST_NAME); a concept_id or group_concept_id adds
# its pairs to the ones checked for new problems (and is the case only when no other term is given). The concepts
# and Groups of the case pairs, before and after, are always checked.
#
# expected.tsv (default: expected.tsv in the current directory, the root of the worktree), tab separated:
#   pair	mapping_status	values_status
#   p-inr[inr]	MAPPED	AGREE
# pair is TEST_NAME[UNIT] in any unitFix form (p-tsh[mlu/l], p-tsh[mlu/l->miu/l]); a status matches when the result
# starts with it (a prefix: "No value" matches "No value: fewer than ..."); empty = any.
#
# The commit may still have the old mapping model (APPROVED, NOT-APPROVED, ignore_mapping_reason): its statuses are
# read in the current names (_common.normaliseRow), so only real changes show.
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
from _common import (  # noqa: E402
    EVALUATED_FILE, WARNING_FILES, Selection, groupIds, number, readTable, readText, validationLines,
)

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
selection = Selection(caseTerms)
caseIds = selection.ids
hasPairTerms = bool(selection.pairs or selection.regexes or selection.patterns)
COMPARED_COLUMNS = [
    "mapping_status", "harmonisation_values_status", "UNIT", "concept_id", "target_unit", "HARMONISED_UNIT",
    "CONVERSION", "KS", "log10_D5", "range_match",
]
MAPPING_PROBLEMS = ("ERROR", "MISSING", "NOT-MAPPED", "UNDECIDED")
VALUES_PROBLEMS = ("WARNING", "DISAGREE", "Error")
print(f"Configuration: revision = {revision}, expected = {args.expected}, case = {caseTerms}")


#
# --- Input -------------------------------------------------------------
#
def readPairs(text: str) -> dict:
    return {(r["TEST_NAME"], r["MEASUREMENT_UNIT"]): r for r in readText(text)}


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


def ignoredKs(text: str) -> set:
    rows = csv.DictReader(io.StringIO(text), delimiter="\t")
    return {(r["TEST_NAME"], r["MEASUREMENT_UNIT"], r["harmonisation_values_status"]) for r in rows if r.get("ignore") == "TRUE"}


KS_FILE = WARNING_FILES["ValuesMismatch"]
ignoredAfter = ignoredKs(open(KS_FILE, encoding="utf-8").read()) if os.path.exists(KS_FILE) else set()
ignoredBefore = ignoredKs(subprocess.run(["git", "show", f"{revision}:{KS_FILE}"], capture_output=True, text=True).stdout)


def problem(r: dict, ignored: set = None) -> str:
    """The open problem of a pair, or "" when it has none (an ignored values warning is accepted)."""
    if not r:
        return ""
    status = r["mapping_status"]
    if status.startswith(MAPPING_PROBLEMS):
        return status
    values = r["harmonisation_values_status"].split(":")[0]
    if status == "MAPPED" and values.startswith(VALUES_PROBLEMS):
        if ignored is not None and (r["TEST_NAME"], r["MEASUREMENT_UNIT"], values) in ignored:
            return ""
        return values
    return ""


def problemAfter(key: tuple) -> str:
    return problem(after.get(key), ignoredAfter)


def problemBefore(key: tuple) -> str:
    return problem(before.get(key), ignoredBefore)


changed = [k for k in after if k not in before or any(before[k][c] != after[k][c] for c in COMPARED_COLUMNS)]
changed.sort(key=lambda k: -number(after[k]["n"]))
newlyMapped = [
    k for k in changed if after[k]["mapping_status"] == "MAPPED" and before.get(k, {}).get("mapping_status") != "MAPPED"
]


def inCase(key: tuple) -> bool:
    """An exact pair, a regex or a part of TEST_NAME; the ids only when the case has no other term."""
    rows = [r for r in (after.get(key), before.get(key)) if r]
    if hasPairTerms:
        noIds = Selection([t for t in caseTerms if not t.isdigit()])
        return any(noIds.matches(r) for r in rows)
    return any(r["concept_id"] in caseIds or bool(groupIds(r) & caseIds) for r in rows)


caseKeys = [k for k in after if caseTerms and inCase(k)]
caseChanged = [k for k in changed if not caseTerms or inCase(k)]
otherChanged = [k for k in changed if caseTerms and not inCase(k)]
MAPPING_COLUMNS = ["mapping_status", "UNIT", "concept_id", "target_unit", "HARMONISED_UNIT", "CONVERSION"]


def referenceOnly(key: tuple) -> bool:
    """Same mapping and conversion, no new problem: only the values tests moved with the reference."""
    a, b = after[key], before.get(key)
    return bool(b) and all(a[c] == b[c] for c in MAPPING_COLUMNS) and (not problemAfter(key) or problemAfter(key) == problemBefore(key))


referenceChanged = [k for k in otherChanged if referenceOnly(k)]
otherChanged = [k for k in otherChanged if not referenceOnly(k)]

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
stillOpen = [k for k in caseKeys if problemAfter(k)]
newProblems = [k for k in neighbours if problemAfter(k) and problemAfter(k) != problemBefore(k)]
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
            old, new = b.get(column, ""), a[column]
            if column == "harmonisation_values_status":
                old = old + (" (ignored)" if b and (b["TEST_NAME"], b["MEASUREMENT_UNIT"], old.split(":")[0]) in ignoredBefore else "")
                new = new + (" (ignored)" if (a["TEST_NAME"], a["MEASUREMENT_UNIT"], new.split(":")[0]) in ignoredAfter else "")
            return new if old == new else f"{old or '(none)'} -> {new or '(none)'}"

        unit = a["MEASUREMENT_UNIT"] if a["MEASUREMENT_UNIT"] == a["UNIT"] else f'{a["MEASUREMENT_UNIT"]}->{a["UNIT"]}'
        print(
            f'| {a["TEST_NAME"]}[{unit}] | {a["n"]} | {show("mapping_status")} | '
            f'{show("harmonisation_values_status")[:60]} | {show("concept_id")} | {show("HARMONISED_UNIT")} | '
            f'{show("CONVERSION")} | {show("KS")} | {show("log10_D5")} | {show("range_match")} |'
        )


if expected:
    print(f"\n## Expected -> result ({len(expected)})\n")
    for e in expected:
        wanted = Selection([e["pair"]])  # any unitFix form of the pair
        key = next((k for k in after if wanted.matches(after[k])), None)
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
    reasons = [f"{label(k)} still {problemAfter(k)}" for k in stillOpen]
    reasons += [f"new {problemAfter(k)} in {label(k)} (was {problemBefore(k) or 'no problem'})" for k in newProblems]
    print(f"\nFixed: {'yes' if fixed else 'no (' + '; '.join(reasons[:10]) + (' ...' if len(reasons) > 10 else '') + ')'}")
    print(f"  ({len(caseKeys)} case pairs; {len(neighbours)} pairs checked in their concepts and Groups)")
    printPairs("Changed pairs of the case", caseChanged)
    printPairs("Other pairs changed: side effects, explain each one", otherChanged)
    printPairs("Reference changes only: same mapping and conversion, the reference moved (not a side effect)", referenceChanged)
else:
    printPairs("Changed pairs", changed)

# The warning tables: rows added or removed (also of mapped rows with no Kanta records, not in the evaluated table).
print("\n## Warning rows added or removed\n")
anyRow = False
for name, path in WARNING_FILES.items():
    keyOf = lambda r: tuple(v for k, v in r.items() if k not in ("message", "ignore"))[:2]
    old = subprocess.run(["git", "show", f"{revision}:{path}"], capture_output=True, text=True).stdout
    oldKeys = {keyOf(r) for r in csv.DictReader(io.StringIO(old), delimiter="\t")}
    newKeys = {keyOf(r) for r in readTable(path)} if os.path.exists(path) else set()
    for verb, keys in (("removed", oldKeys - newKeys), ("added", newKeys - oldKeys)):
        if keys:
            anyRow = True
            print(f"- {name} {verb} ({len(keys)}): " + ", ".join(f"{k[0]}[{k[1]}]" for k in sorted(keys)[:15]) + (" ..." if len(keys) > 15 else ""))
print("" if anyRow else "none")

newValidation = sorted(validationLines() - validationLines(revision))
print("\nValidation (step 4): " + ("no new ERROR or WARNING" if not newValidation else "NEW lines:\n  " + "\n  ".join(newValidation)))

print(f'\nNewly MAPPED: {len(newlyMapped)} pairs, {sum(int(number(after[k]["n"])) for k in newlyMapped):,} records')
for column in ["mapping_status", "harmonisation_values_status"]:
    old, new = counts(before, column), counts(after, column)
    diff = {k: (old[k], new[k]) for k in sorted(set(old) | set(new)) if old[k] != new[k]}
    print(f"\n## {column} counts that changed\n")
    for k, (o, n) in diff.items():
        print(f"- {k}: {o:,} -> {n:,}")
