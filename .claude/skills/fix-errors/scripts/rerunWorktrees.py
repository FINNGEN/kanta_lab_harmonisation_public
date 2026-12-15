#
# Running the scenarios (step 4 of the fix-errors skill): reruns the steps in each worktree, the worktrees in
# parallel, and prints the exit code of each step and the ERROR / WARNING lines of the step 4 validation that are
# new against HEAD. The logs of the steps stay where run.sh writes them (DATA/<step>/*.log.txt, ignored by git).
#
# Usage (from the root of the repo):
#   python3 .claude/skills/fix-errors/scripts/rerunWorktrees.py S1 S2 [--from 4|5] [--to 5|7] [--env build]
#
# --from 4 after an edit of 2_Harmonisation or of a step 4 ignore flag, 5 after a step 5 ignore flag; --to 7 by
# default (the dashboards too); --to 5 when the output instructions skip step 7.
#

#
# --- Imports -------------------------------------------------------------
#
import argparse
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

#
# --- Configuration -------------------------------------------------------------
#
STEPS = {4: "4_BuildHarmonisationTable", 5: "5_EvaluateHarmonisedData", 7: "7_BuildDashboard"}
parser = argparse.ArgumentParser()
parser.add_argument("names", nargs="+")
parser.add_argument("--from", dest="start", type=int, default=4, choices=[4, 5])
parser.add_argument("--to", dest="end", type=int, default=7, choices=[5, 7])
parser.add_argument("--env", default="build")
args = parser.parse_args()
steps = [n for n in (4, 5, 7) if args.start <= n <= args.end and not (n == 7 and args.end != 7)]
print(f"Configuration: worktrees = {args.names}, steps = {steps}, env = {args.env}")


#
# --- Action -------------------------------------------------------------
#
def validation(cwd: str, revision: str = None) -> set:
    path = "DATA/4_BuildHarmonisationTable/harmonisationTable.validation.md"
    if revision:
        text = subprocess.run(["git", "show", f"{revision}:{path}"], cwd=cwd, capture_output=True, text=True).stdout
    else:
        full = os.path.join(cwd, path)
        text = open(full, encoding="utf-8").read() if os.path.exists(full) else ""
    return {line.strip() for line in text.splitlines() if " ERROR" in line or " WARNING" in line or line.startswith(("ERROR", "WARNING"))}


def run(name: str) -> str:
    cwd = os.path.join(".worktrees", name)
    if not os.path.isdir(cwd):
        return f"{name}: no worktree {cwd}"
    out = [f"## {name}"]
    for n in steps:
        result = subprocess.run([f"./SCRIPTS/{STEPS[n]}/run.sh", "DATA", "--env", args.env], cwd=cwd,
                                capture_output=True, text=True)
        out.append(f"- step {n}: exit {result.returncode}")
        if result.returncode != 0:
            out.append("  " + (result.stdout + result.stderr)[-1500:].replace("\n", "\n  "))
            return "\n".join(out)
    new = sorted(validation(cwd) - validation(cwd, "HEAD"))
    out.append("- validation (step 4): " + ("no new ERROR or WARNING" if not new else "NEW:\n  " + "\n  ".join(new)))
    return "\n".join(out)


#
# --- Output -------------------------------------------------------------
#
with ThreadPoolExecutor(max_workers=len(args.names)) as pool:
    for report in pool.map(run, args.names):
        print(report)
