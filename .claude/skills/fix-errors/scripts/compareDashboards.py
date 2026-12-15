#
# Writes .worktrees/compare.html, one page with a frame per dashboard, every frame with the same URL filters:
# the current dashboard (the main working tree, at HEAD) and the dashboard of each scenario worktree
# (.worktrees/<scenario>/DATA/7_BuildDashboard/dashboard.html). Opens it in the default browser.
#
# Usage: python3 .claude/skills/fix-errors/scripts/compareDashboards.py "<query>" <scenario> [<scenario> ...]
#   e.g. python3 .claude/skills/fix-errors/scripts/compareDashboards.py \
#          "tab=mappingtable&testcodeunit=-neut" S1 S2
#
# <query> is the part of the dashboard URL after "?" (see SCRIPTS/7_BuildDashboard/README.md, "URL parameters").
#

#
# --- Imports -------------------------------------------------------------
#
import html
import os
import subprocess
import sys

#
# --- Configuration -------------------------------------------------------------
#
repo = subprocess.run(
    ["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True, check=True
).stdout.strip()
query = sys.argv[1]
scenarios = sys.argv[2:]
DASHBOARD = "DATA/7_BuildDashboard/dashboard.html"
outFile = os.path.join(repo, ".worktrees", "compare.html")
print(f"Configuration: repo = {repo}, query = {query}, scenarios = {scenarios}")

#
# --- Input -------------------------------------------------------------
#
frames = [("Current dashboard (HEAD)", os.path.join(repo, DASHBOARD))]
frames += [(f"Scenario {o}", os.path.join(repo, ".worktrees", o, DASHBOARD)) for o in scenarios]
for title, path in frames:
    if not os.path.exists(path):
        sys.exit(f"{path} does not exist: run 7_BuildDashboard in it first")

#
# --- Action -------------------------------------------------------------
#
sections = []
for title, path in frames:
    url = html.escape(f"file://{path}?{query}")
    sections.append(
        f'<section><h2>{html.escape(title)} <a href="{url}" target="_blank">open in a tab</a></h2>'
        f'<iframe src="{url}"></iframe></section>'
    )
page = f"""<!doctype html>
<html><head><meta charset="utf-8"><title>Compare dashboards</title>
<style>
body {{ margin: 0; font-family: system-ui, sans-serif; background: #f4f5f7; }}
header {{ padding: 8px 16px; background: #1f2937; color: #fff; font-size: 14px; }}
section {{ padding: 6px 16px 10px; }}
h2 {{ font-size: 16px; margin: 6px 0; }}
h2 a {{ font-size: 12px; font-weight: normal; margin-left: 8px; }}
iframe {{ width: 100%; height: {max(30, 88 // len(frames))}vh; border: 1px solid #ccc; background: #fff; }}
</style></head>
<body><header>Filters: <code>{html.escape(query)}</code></header>
{"".join(sections)}
</body></html>
"""

#
# --- Output -------------------------------------------------------------
#
os.makedirs(os.path.dirname(outFile), exist_ok=True)
with open(outFile, "w", encoding="utf-8") as f:
    f.write(page)
print(f"Wrote {outFile}")
subprocess.run(["osascript", "-e", f'open location "file://{outFile}"'], check=False)
