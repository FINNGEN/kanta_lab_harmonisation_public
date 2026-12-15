#
# Evidence (step 1 of the fix-errors skill): the commits that changed the pairs whose TEST_NAME contains one of
# the patterns (DATA/6_TrackChanges/TestCodeUnitChanges.tsv), with the subject of each commit. Read the body of a
# commit with `git show <hash>`: it holds the case that changed the pair and why.
#
# Usage: python3 .claude/skills/fix-errors/scripts/showHistory.py <pattern> [...]
#
# Put "--" before a pattern that starts with "-".
#

#
# --- Imports -------------------------------------------------------------
#
import argparse
import subprocess

from _common import CHANGES_FILE, readTable

#
# --- Configuration -------------------------------------------------------------
#
parser = argparse.ArgumentParser()
parser.add_argument("patterns", nargs="+")
args = parser.parse_args()
patterns = [p.lower() for p in args.patterns]
print(f"Configuration: patterns = {patterns}")

#
# --- Input -------------------------------------------------------------
#
changes = [r for r in readTable(CHANGES_FILE) if any(p in r["TEST_NAME"].lower() for p in patterns)]

#
# --- Action -------------------------------------------------------------
#
hashes = {}
for r in changes:
    for entry in filter(None, r["changes"].split(",")):
        hashes.setdefault(entry.split(":")[-1], []).append(f'{r["TEST_NAME"]}[{r["MEASUREMENT_UNIT"]}]')


def subject(commit: str) -> str:
    out = subprocess.run(["git", "log", "-1", "--format=%h %ad %s", "--date=short", commit],
                         capture_output=True, text=True)
    return out.stdout.strip() or f"{commit} (not found)"


#
# --- Output -------------------------------------------------------------
#
print(f"\n## Pairs and their commits ({len(changes)})\n")
for r in changes:
    print(f'{r["TEST_NAME"]}[{r["MEASUREMENT_UNIT"]}]\t{r["changes"]}')
print(f"\n## Commits ({len(hashes)})\n")
for commit, pairs in hashes.items():
    print(f"- {subject(commit)} — {len(pairs)} pairs of these")
