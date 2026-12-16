#
# Eval of the fix-errors skill, step 5: aggregates the runs of an iteration. Reads grading.json, timing.json and
# retro.md of every <case-id>/<config>/ under the iteration folder and writes benchmark.json (the numbers) and
# suggestions.md (the retros, grouped by question, with the files of the skill they point to).
#
# Usage: python3 .claude/skills/fix-errors/evals/scripts/aggregate.py .claude/skills/fix-errors/evals/runs/iteration-N
#
# A config is the folder under the case: with_skill, or old_skill when a previous version of the skill was run.
#

#
# --- Imports -------------------------------------------------------------
#
import argparse
import glob
import json
import os
import re
import statistics
from collections import Counter, defaultdict

#
# --- Configuration -------------------------------------------------------------
#
# The files of the skill a retro can point to, counted in suggestions.md.
SKILL_FILES = [
    "SKILL.md", "errors.md", "tableFormats.md", "outsideEvidence.md", "hecate.md", "showPairs.py", "showWarnings.py",
    "showHistory.py", "showReference.py", "findConcepts.py", "showUnitRules.py", "compareWithHead.py",
    "compareDashboards.py", "hecate.py",
]
CONFIDENCES = ("high", "medium", "low")


#
# --- Action -------------------------------------------------------------
#
def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("iteration")
    args = parser.parse_args()

    runs = defaultdict(list)
    for gradingPath in sorted(glob.glob(os.path.join(args.iteration, "*", "*", "grading.json"))):
        runDir = os.path.dirname(gradingPath)
        config = os.path.basename(runDir)
        run = {"dir": runDir, "case": os.path.basename(os.path.dirname(runDir)), "grading": readJson(gradingPath),
               "timing": readJson(os.path.join(runDir, "timing.json")), "retro": readText(os.path.join(runDir, "retro.md"))}
        runs[config].append(run)
    if not runs:
        raise SystemExit(f"no <case>/<config>/grading.json under {args.iteration}")

    summary = {config: summarise(configRuns) for config, configRuns in runs.items()}
    if "with_skill" in summary and "old_skill" in summary:
        a, b = summary["with_skill"], summary["old_skill"]
        summary["delta"] = {k: round(a[k]["mean"] - b[k]["mean"], 3) if isinstance(a[k], dict) else round(a[k] - b[k], 3)
                            for k in ("pass_rate", "top1_rate", "found_rate", "fully_restored_rate", "time_seconds", "tokens")}
    benchmark = {
        "iteration": os.path.basename(os.path.normpath(args.iteration)),
        "run_summary": summary,
        "cases": {config: [caseRow(r) for r in configRuns] for config, configRuns in runs.items()},
    }
    with open(os.path.join(args.iteration, "benchmark.json"), "w", encoding="utf-8") as f:
        json.dump(benchmark, f, indent=2, ensure_ascii=False)
        f.write("\n")
    with open(os.path.join(args.iteration, "suggestions.md"), "w", encoding="utf-8") as f:
        f.write(suggestions(benchmark["iteration"], runs))
    printSummary(summary, benchmark["cases"])


def summarise(runs: list) -> dict:
    gradings = [r["grading"] for r in runs]
    ranks = [g["rank_of_truth"] for g in gradings]
    s1 = [g["scenarios"][0] if g["scenarios"] else {} for g in gradings]
    assertions = defaultdict(lambda: [0, 0])
    for g in gradings:
        for a in g["assertion_results"]:
            assertions[a["text"]][0] += a["passed"]
            assertions[a["text"]][1] += 1
    calibration = {}
    for level in CONFIDENCES:
        right = [s.get("case_restored", False) for s in s1 if re.search(rf"\b{level}\b", s.get("recommendation", ""))]
        calibration[level] = {"n": len(right), "right": sum(right)}
    return {
        "n_cases": len(runs),
        "pass_rate": meanSd([g["summary"]["pass_rate"] for g in gradings]),
        "top1_rate": rate([r == 1 for r in ranks]),
        "found_rate": rate([r is not None for r in ranks]),
        "split_restored": sum(bool(g.get("split_restored")) for g in gradings),
        "fully_restored_rate": rate([s.get("fully_restored", False) for s in s1]),
        "scenarios": meanSd([g["n_scenarios"] for g in gradings]),
        "time_seconds": meanSd([r["timing"]["duration_ms"] / 1000 for r in runs if r["timing"]]),
        "tokens": meanSd([r["timing"]["total_tokens"] for r in runs if r["timing"]]),
        "confidence_of_s1": calibration,
        "assertions": {text: f"{p}/{n}" for text, (p, n) in assertions.items()},
    }


def caseRow(run: dict) -> dict:
    g = run["grading"]
    s1 = g["scenarios"][0] if g["scenarios"] else {}
    return {
        "case": run["case"], "mutation_type": g.get("mutation_type", ""), "rank_of_truth": g["rank_of_truth"],
        "split_restored": g.get("split_restored", False),
        "s1": s1.get("title", ""), "s1_recommendation": s1.get("recommendation", ""),
        "fully_restored": s1.get("fully_restored", False), "passed": f'{g["summary"]["passed"]}/{g["summary"]["total"]}',
        "failed": [a["text"] for a in g["assertion_results"] if not a["passed"]],
        "tokens": run["timing"].get("total_tokens") if run["timing"] else None,
        "seconds": round(run["timing"]["duration_ms"] / 1000) if run["timing"] else None,
    }


def suggestions(iteration: str, runs: dict) -> str:
    """The retro answers by question; each bullet keeps its case. The files of the skill most pointed to first."""
    byQuestion = defaultdict(list)
    mentions = Counter()
    for config, configRuns in runs.items():
        for run in configRuns:
            for heading, body in sections(run["retro"]):
                byQuestion[heading].append((f'{run["case"]} ({config})', body.strip()))
            for name in SKILL_FILES:
                mentions[name] += len(re.findall(re.escape(name), run["retro"]))
    lines = [f"# Suggestions of the agents, {iteration}", "",
             "The retro answers of every run, by question. Read each next to the run's transcript and timing before "
             "acting on it; a suggestion seen in several cases weighs more.", "",
             "## Files of the skill pointed to", "", "| File | Mentions |", "|---|---|"]
    lines += [f"| `{name}` | {n} |" for name, n in mentions.most_common() if n]
    for heading in sorted(byQuestion, key=questionNumber):
        lines += ["", heading, ""]
        for case, body in byQuestion[heading]:
            lines += [f"### {case}", "", body, ""]
    return "\n".join(lines).rstrip() + "\n"


def sections(text: str) -> list:
    parts = re.split(r"^(## \d+\..*)$", text, flags=re.M)
    return [(parts[i].strip(), parts[i + 1]) for i in range(1, len(parts) - 1, 2)]


def questionNumber(heading: str) -> int:
    found = re.match(r"## (\d+)", heading)
    return int(found.group(1)) if found else 99


def meanSd(values: list) -> dict:
    if not values:
        return {"mean": None, "stddev": None}
    return {"mean": round(statistics.mean(values), 3),
            "stddev": round(statistics.stdev(values), 3) if len(values) > 1 else 0.0}


def rate(flags: list) -> float:
    return round(sum(flags) / len(flags), 3) if flags else 0.0


def readJson(path: str) -> dict:
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def readText(path: str) -> str:
    return open(path, encoding="utf-8").read() if os.path.exists(path) else ""


def printSummary(summary: dict, cases: dict) -> None:
    for config, s in summary.items():
        if config == "delta":
            print(f"delta: {s}")
            continue
        print(f'{config}: {s["n_cases"]} cases, top-1 {s["top1_rate"]}, found {s["found_rate"]}, fully restored '
              f'{s["fully_restored_rate"]}, pass rate {s["pass_rate"]["mean"]}, tokens {s["tokens"]["mean"]}, '
              f'seconds {s["time_seconds"]["mean"]}')
        for row in cases[config]:
            print(f'  {row["case"]}: rank {row["rank_of_truth"]}, {row["passed"]}, S1 "{row["s1"][:60]}" '
                  f'[{row["s1_recommendation"]}]' + (f' FAILED: {"; ".join(row["failed"])}' if row["failed"] else ""))


#
# --- Output -------------------------------------------------------------
#
if __name__ == "__main__":
    main()
