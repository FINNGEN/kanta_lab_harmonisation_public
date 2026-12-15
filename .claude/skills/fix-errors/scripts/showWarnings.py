#
# Evidence (step 2 of the fix-errors skill): the rows of every warning table of steps 4 and 5 for the TEST_NAMEs
# that contain one of the patterns, with their message and ignore flag. A row with ignore = FALSE is an open
# error; ignore = TRUE was reviewed and accepted (an "Ignore warning <label>" already done).
#
# Usage: python3 .claude/skills/fix-errors/scripts/showWarnings.py <pattern> [...] [--open]
#
# --open shows only the rows with ignore = FALSE. Put "--" before a pattern that starts with "-".
#

#
# --- Imports -------------------------------------------------------------
#
import argparse
import sys
import os

from _common import WARNING_FILES, cell, readTable, Selection, parseOptions

#
# --- Configuration -------------------------------------------------------------
#
parser = argparse.ArgumentParser()
parser.add_argument("patterns", nargs="+")
parser.add_argument("--open", action="store_true")
args = parseOptions(parser, sys.argv[1:])
selection = Selection(args.patterns)
print(f"Configuration: terms = {args.patterns}, open = {args.open}")

#
# --- Input -------------------------------------------------------------
#
tables = {label: readTable(path) for label, path in WARNING_FILES.items() if os.path.exists(path)}

#
# --- Action and output -------------------------------------------------------------
#
shown = 0
for label, rows in tables.items():
    found = [
        r for r in rows
        if selection.matches(r) and not (args.open and r["ignore"] == "TRUE")
    ]
    if not found:
        continue
    shown += len(found)
    columns = list(found[0].keys())
    print(f"\n## {label}: {WARNING_FILES[label]} ({len(found)})\n")
    print("| " + " | ".join(columns) + " |")
    print("|" + "---|" * len(columns))
    for r in found:
        print("| " + " | ".join(cell(r[c])[:200] for c in columns) + " |")
selection.warnIfEmpty([None] * shown)
