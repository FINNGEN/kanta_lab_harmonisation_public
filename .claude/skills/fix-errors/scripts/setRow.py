#
# Writing a scenario (step 4 of the fix-errors skill): sets, adds or deletes one row of a hand-edited table, or sets
# the ignore flag of one warning row, in the worktree it runs in. It keeps the format of the file (column order,
# empty cells, the missing final newline of unitFix.tsv), checks that every row has as many columns as the header,
# and prints the git diff of the file.
#
# Usage (inside .worktrees/S<n>):
#   python3 ../../.claude/skills/fix-errors/scripts/setRow.py <table> --key COL=VALUE [...] --set COL=VALUE [...]
#   python3 ../../.claude/skills/fix-errors/scripts/setRow.py <table> --key COL=VALUE [...] --add COL=VALUE [...]
#   python3 ../../.claude/skills/fix-errors/scripts/setRow.py <table> --key COL=VALUE [...] --delete
#
# <table>: mapping, unitFix, unitHarmonisation, harmonisedUnitOverwrite, specimenSystems, or a warning label
# (PropertyUnitMismatch, SharedProperty, MissingConversion, LoincGroupUnitsMissmatch, SpecimenMismatch,
# ValuesMismatch, RangesMismatch), for which only --set ignore=TRUE|FALSE is allowed (the steps write those rows).
# The key must match exactly one row for --set and --delete, and none for --add (the new row is the key + --add
# columns). COL= (no value) is an empty cell. A row of mapping is checked as step 4 does: concept_id is a number (0 =
# not mapped yet; a new row with no concept_id gets 0), ignore_undecided is empty, IGNORE or UNDECIDED, and
# ignore_undecided_reason is set when, and only when, ignore_undecided is. Examples:
#   setRow.py mapping --key TEST_NAME=p-inr UNIT=inr --set concept_id=3022217
#   setRow.py mapping --key TEST_NAME=rakkoaika UNIT=h --set ignore_undecided=IGNORE "ignore_undecided_reason=Patient characteristic/vital sign"
#   setRow.py unitFix --key TEST_NAME=pt-gfreepi MEASUREMENT_UNIT=form --add UNIT=ml/min/173m2 "unit_fix_reasoning=..."
#   setRow.py ValuesMismatch --key TEST_NAME=vb-o2sat MEASUREMENT_UNIT=% --set ignore=TRUE
#
# It refuses to run outside a worktree of .worktrees/: the main tree stays at HEAD.
#

#
# --- Imports -------------------------------------------------------------
#
import argparse
import os
import subprocess
import sys

from _common import (
    MAPPING_FILE, SPECIMEN_SYSTEMS_FILE, UNIT_FIX_FILE, UNIT_HARMONISATION_FILE, UNIT_OVERWRITE_FILE, WARNING_FILES,
)

#
# --- Configuration -------------------------------------------------------------
#
TABLES = {
    "mapping": MAPPING_FILE, "unitFix": UNIT_FIX_FILE, "unitHarmonisation": UNIT_HARMONISATION_FILE,
    "harmonisedUnitOverwrite": UNIT_OVERWRITE_FILE, "specimenSystems": SPECIMEN_SYSTEMS_FILE,
}
parser = argparse.ArgumentParser()
parser.add_argument("table")
parser.add_argument("--key", nargs="+", required=True)
parser.add_argument("--set", nargs="+", default=[])
parser.add_argument("--add", nargs="+", default=None)
parser.add_argument("--delete", action="store_true")
args = parser.parse_args()


def pairs(items: list) -> dict:
    out = {}
    for item in items or []:
        if "=" not in item:
            sys.exit(f"expected COL=VALUE, got {item!r}")
        column, value = item.split("=", 1)
        out[column] = value
    return out


key, values = pairs(args.key), pairs(args.set)
operations = [bool(args.set), args.add is not None, args.delete]
if sum(operations) != 1:
    sys.exit("give exactly one of --set, --add, --delete")
isWarning = args.table in WARNING_FILES
path = WARNING_FILES.get(args.table) or TABLES.get(args.table)
if not path:
    sys.exit(f"unknown table {args.table}; known: {', '.join(list(TABLES) + list(WARNING_FILES))}")
if isWarning and (not args.set or set(values) != {"ignore"} or values["ignore"] not in ("TRUE", "FALSE")):
    sys.exit("a warning table takes only --set ignore=TRUE|FALSE (the steps write its rows)")
if "/.worktrees/" not in os.getcwd() + "/":
    sys.exit("run it inside a worktree (.worktrees/S<n>): the main tree stays at HEAD")
print(f"Configuration: table = {path}, key = {key}, set = {values}, add = {args.add}, delete = {args.delete}")

#
# --- Input -------------------------------------------------------------
#
with open(path, newline="", encoding="utf-8") as f:
    text = f.read()
endsWithNewline = text.endswith("\n")
lines = text.rstrip("\n").split("\n")
header = lines[0].split("\t")
index = {c: i for i, c in enumerate(header)}

#
# --- Action -------------------------------------------------------------
#
added = pairs(args.add) if args.add is not None else {}
for column in list(key) + list(values) + list(added):
    if column not in index:
        sys.exit(f"{path} has no column {column}; columns: {', '.join(header)}")


def field(line: str, i: int) -> str:
    cells = line.split("\t")
    return cells[i] if i < len(cells) else ""


matches = [n for n, line in enumerate(lines[1:], start=1) if all(field(line, index[c]) == v for c, v in key.items())]
if args.add is not None:
    if matches:
        sys.exit(f"the key {key} is already in {path} (line {matches[0] + 1}); use --set")
    row = {**key, **added}
    lines.append("\t".join(row.get(c, "") for c in header))
else:
    if len(matches) != 1:
        sys.exit(f"the key {key} matches {len(matches)} rows of {path}, not 1")
    n = matches[0]
    if args.delete:
        del lines[n]
    else:
        cells = lines[n].split("\t") + [""] * (len(header) - len(lines[n].split("\t")))
        for column, value in values.items():
            cells[index[column]] = value
        lines[n] = "\t".join(cells)

bad = [i + 1 for i, line in enumerate(lines) if len(line.split("\t")) != len(header)]
if bad:
    sys.exit(f"not written: lines {bad[:10]} would not have {len(header)} columns")


def mappingProblem(line: str) -> str:
    """The rules of a row of mapping.tsv (the ignore_undecided model), or "" when it follows them."""
    row = dict(zip(header, line.split("\t")))
    flag, reason = row.get("ignore_undecided", ""), row.get("ignore_undecided_reason", "")
    if not row.get("concept_id", "").isdigit():
        return f"concept_id must be a number (0 = not mapped yet), not {row.get('concept_id')!r}"
    if flag not in ("", "IGNORE", "UNDECIDED"):
        return f"ignore_undecided must be empty, IGNORE or UNDECIDED, not {flag!r}"
    if bool(flag) != bool(reason):
        return "ignore_undecided and ignore_undecided_reason go together: set both, or neither"
    return ""


if args.table == "mapping" and not args.delete and "ignore_undecided" in index:
    if args.add is not None and not added.get("concept_id"):
        cells = lines[-1].split("\t")
        cells[index["concept_id"]] = "0"
        lines[-1] = "\t".join(cells)
    edited = lines[-1] if args.add is not None else lines[matches[0]]
    if mappingProblem(edited):
        sys.exit(f"not written: {mappingProblem(edited)}")

#
# --- Output -------------------------------------------------------------
#
with open(path, "w", newline="", encoding="utf-8") as f:
    f.write("\n".join(lines) + ("\n" if endsWithNewline else ""))
print(subprocess.run(["git", "diff", "--", path], capture_output=True, text=True).stdout or "(no change)")
