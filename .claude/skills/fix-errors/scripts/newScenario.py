#
# Starting a scenario (step 4 of the fix-errors skill): creates the worktree .worktrees/S<n> at HEAD and writes its
# expected.tsv, before any edit, so the result can be compared with what was expected.
#
# Usage (from the root of the repo):
#   python3 .claude/skills/fix-errors/scripts/newScenario.py S1 --expect "p-inr[inr]|APPROVED|AGREE" [...]
#
# Each --expect is pair|mapping_status|values_status (a status is matched as a prefix: "No value" is enough; empty =
# any). The pair can be written in any unitFix form (p-tsh[mlu/l] or p-tsh[mlu/l->miu/l]). A % in a unit needs no
# escaping. Name the scenarios after ranking them when you can; otherwise rename with `git worktree move`.
#

#
# --- Imports -------------------------------------------------------------
#
import argparse
import os
import subprocess
import sys

#
# --- Configuration -------------------------------------------------------------
#
parser = argparse.ArgumentParser()
parser.add_argument("name", help="S1, S2, ...")
parser.add_argument("--expect", nargs="+", required=True)
args = parser.parse_args()
path = os.path.join(".worktrees", args.name)
print(f"Configuration: worktree = {path}, expect = {args.expect}")

#
# --- Action -------------------------------------------------------------
#
if not os.path.isdir(".git") and not os.path.isfile(".git"):
    sys.exit("run it from the root of the repo")
if os.path.exists(path):
    sys.exit(f"{path} already exists")
rows = []
for item in args.expect:
    parts = item.split("|")
    if len(parts) != 3:
        sys.exit(f"expected pair|mapping_status|values_status, got {item!r}")
    rows.append("\t".join(p.strip() for p in parts))
subprocess.run(["git", "worktree", "add", "--detach", path, "HEAD"], check=True)

#
# --- Output -------------------------------------------------------------
#
with open(os.path.join(path, "expected.tsv"), "w", encoding="utf-8") as f:
    f.write("pair\tmapping_status\tvalues_status\n" + "\n".join(rows) + "\n")
print(f"Wrote {path}/expected.tsv ({len(rows)} pairs)")
