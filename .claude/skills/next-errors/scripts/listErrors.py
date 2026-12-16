#
# Lists the open errors of the pipeline as candidate cases for the fix-errors skill: the pairs with a problem,
# grouped by label and concept (pairs mapped to the same concept with the same error usually share a cause),
# in the order of work: the errors of mapped pairs (README order), then the values, then NOT-MAPPED and MISSING,
# and last UNDECIDED (pairs left undecided, to retry with new evidence); largest (records) first within each label.
#
# Usage: python3 .claude/skills/next-errors/scripts/listErrors.py [--label L] [--min-n N] [--top K]
#
# --label keeps the labels that contain L (e.g. SpecimenMismatch, DISAGREE, MISSING); --min-n drops the pairs
# with fewer records; --top shows the K largest groups per label (default 10). MISSING and NOT-MAPPED pairs have no
# concept and are grouped by TEST_NAME. IGNORE is no problem and is not listed.
#

#
# --- Imports -------------------------------------------------------------
#
import argparse
import collections
import csv

#
# --- Configuration -------------------------------------------------------------
#
EVALUATED_FILE = "DATA/5_EvaluateHarmonisedData/evaluatedHarmonisedKantaAgregatedTable.tsv"
ORDER = [
    "ERROR:MissingConceptId", "ERROR:PropertyUnitMismatch", "ERROR:SharedProperty", "ERROR:MissingConversion",
    "ERROR:LoincGroupUnitsMissmatch", "ERROR:SpecimenMismatch",
    "Error: values with missing units", "DISAGREE", "WARNING", "NOT-MAPPED", "MISSING", "UNDECIDED",
]
parser = argparse.ArgumentParser()
parser.add_argument("--label", default="")
parser.add_argument("--min-n", type=float, default=0)
parser.add_argument("--top", type=int, default=10)
args = parser.parse_args()
print(f"Configuration: label = {args.label}, min_n = {args.min_n}, top = {args.top}")

#
# --- Input -------------------------------------------------------------
#
with open(EVALUATED_FILE, newline="", encoding="utf-8") as f:
    evaluated = list(csv.DictReader(f, delimiter="\t"))


#
# --- Action -------------------------------------------------------------
#
def problem(r: dict) -> str:
    status = r["mapping_status"]
    if status.startswith(("ERROR", "MISSING", "NOT-MAPPED", "UNDECIDED")):
        return status
    values = r["harmonisation_values_status"]
    if status == "MAPPED":
        if values.startswith("Error"):
            return "Error: values with missing units"
        if values.startswith(("WARNING", "DISAGREE")):
            return values.split(":")[0]
    return ""


groups = collections.defaultdict(list)
for r in evaluated:
    label = problem(r)
    n = float(r["n"] or 0)
    if not label or n < args.min_n or args.label.lower() not in label.lower():
        continue
    key = (label, r["TEST_NAME"] if label in ("MISSING", "NOT-MAPPED") else f'{r["concept_id"]} {r["concept_name"][:60]}')
    groups[key].append(r)

#
# --- Output -------------------------------------------------------------
#
for label in ORDER:
    found = [(k, rows) for k, rows in groups.items() if k[0] == label]
    if not found:
        continue
    found.sort(key=lambda kr: -sum(float(r["n"] or 0) for r in kr[1]))
    total = sum(float(r["n"] or 0) for _, rows in found for r in rows)
    print(f"\n## {label}: {sum(len(rows) for _, rows in found)} pairs, {int(total):,} records, {len(found)} groups\n")
    for (_, group), rows in found[: args.top]:
        rows.sort(key=lambda r: -float(r["n"] or 0))
        records = int(sum(float(r["n"] or 0) for r in rows))
        pairs = ", ".join(f'{r["TEST_NAME"]}[{r["MEASUREMENT_UNIT"]}]' for r in rows[:6])
        more = f" (+{len(rows) - 6})" if len(rows) > 6 else ""
        print(f"- {group}: {len(rows)} pairs, {records:,} records — {pairs}{more}")
