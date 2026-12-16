#
# Shared helpers of the eval scripts of the fix-errors skill: reading a table at a commit, editing a table row by
# key without changing its format, and the problem of a pair (as in compareWithHead.py).
#

#
# --- Imports -------------------------------------------------------------
#
import csv
import io
import re
import subprocess

#
# --- Configuration -------------------------------------------------------------
#
EVALUATED_FILE = "DATA/5_EvaluateHarmonisedData/evaluatedHarmonisedKantaAgregatedTable.tsv"
HARMONISATION_FILE = "DATA/4_BuildHarmonisationTable/harmonisationTable.tsv"
MAPPING_FILE = "DATA/2_Harmonisation/mapping.tsv"
UNIT_FIX_FILE = "DATA/2_Harmonisation/unitFix.tsv"
UNIT_HARMONISATION_FILE = "DATA/2_Harmonisation/unitHarmonisation.tsv"
UNIT_OVERWRITE_FILE = "DATA/2_Harmonisation/harmonisedUnitOverwrite.tsv"
SPECIMEN_SYSTEMS_FILE = "DATA/2_Harmonisation/specimenSystems.tsv"
TARGET_FILE = "DATA/3_Target/4_BuildTargetTable/targetTable.tsv"
CHANGES_FILE = "DATA/6_TrackChanges/TestCodeUnitChanges.tsv"
SHARED_PROPERTY_FILE = "DATA/4_BuildHarmonisationTable/testname_property_shared_warning.tsv"
EVALS_FILE = ".claude/skills/fix-errors/evals/evals.json"
SKILL_DIR = ".claude/skills/fix-errors"
# Values statuses that are a problem of a MAPPED pair.
VALUE_PROBLEMS = ("WARNING", "DISAGREE", "Error")
# mapping_status values that are work left (ERROR:<reason> too).
MAPPING_PROBLEMS = ("MISSING", "NOT-MAPPED", "UNDECIDED")
# The statuses of the mapping model before ignore_undecided (APPROVED column), in the current names, so a base
# commit made before the change compares with a run made after it.
OLD_STATUS = {
    "APPROVED": "MAPPED",
    "NOT-APPROVED": "NOT-MAPPED",
    "Not mapped (NOT-APPROVED, IGNORE, MISSING or ERROR)": "Not mapped (MISSING, NOT-MAPPED, ERROR, UNDECIDED or IGNORE)",
}


#
# --- Action -------------------------------------------------------------
#
def gitText(repo: str, ref: str, path: str) -> str:
    return subprocess.run(
        ["git", "-C", repo, "show", f"{ref}:{path}"], check=True, capture_output=True, text=True
    ).stdout


def parseTable(text: str) -> list:
    return list(csv.DictReader(io.StringIO(text), delimiter="\t", quoting=csv.QUOTE_NONE))


def readAt(repo: str, ref: str, path: str) -> list:
    """A table as it is at the commit ref (not the working tree)."""
    return parseTable(gitText(repo, ref, path))


def readFile(path: str) -> list:
    with open(path, newline="", encoding="utf-8") as f:
        return parseTable(f.read())


def pairKey(row: dict) -> str:
    """TEST_NAME[MEASUREMENT_UNIT], the pair as the dashboard and the evaluated table show it."""
    return f'{row["TEST_NAME"]}[{row.get("MEASUREMENT_UNIT", row.get("UNIT", ""))}]'


def status(value: str) -> str:
    """A mapping_status or values status in the current names (an old APPROVED is MAPPED)."""
    return OLD_STATUS.get(value, value)


def hasMappingModel(repo: str, ref: str) -> bool:
    """mapping.tsv at ref has the current columns (ignore_undecided), not APPROVED / ignore_mapping_reason."""
    return "ignore_undecided" in gitText(repo, ref, MAPPING_FILE).split("\n", 1)[0].split("\t")


def problem(row: dict) -> str:
    """The problem of a pair of the evaluated table, or "" when it has none (IGNORE is none)."""
    mapping = status(row["mapping_status"])
    if mapping.startswith("ERROR") or mapping in MAPPING_PROBLEMS:
        return mapping
    if mapping == "MAPPED" and row["harmonisation_values_status"].startswith(VALUE_PROBLEMS):
        return row["harmonisation_values_status"]
    return ""


def labelMatches(found: str, expected: list) -> bool:
    """expected is a list of labels; a label ending in '*' is a prefix (e.g. 'ERROR:*')."""
    return any(found.startswith(e[:-1]) if e.endswith("*") else found.startswith(e) for e in expected)


def number(value: str) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0


def prefix(testName: str) -> str:
    found = re.match(r"^([A-Za-z]+)-", testName)
    return found.group(1).lower() if found else ""


def applyOperation(path: str, operation: dict) -> None:
    """Applies one mutation to a TSV, keeping its format (column order, final newline).

    operation: {"op": "set" | "delete" | "add", "key": {column: value}, "set": {column: value}}. The key must
    match exactly one row for set and delete, and none for add; add writes a new row of the key + set columns.
    """
    with open(path, newline="", encoding="utf-8") as f:
        text = f.read()
    endsWithNewline = text.endswith("\n")
    lines = text.rstrip("\n").split("\n")
    header = lines[0].split("\t")
    index = {c: i for i, c in enumerate(header)}
    for column in list(operation["key"]) + list(operation.get("set", {})):
        if column not in index:
            raise ValueError(f"{path}: no column {column}")
    matches = [
        n for n, line in enumerate(lines[1:], start=1)
        if all(_field(line, index[c]) == v for c, v in operation["key"].items())
    ]
    if operation["op"] == "add":
        if matches:
            raise ValueError(f"{path}: the key {operation['key']} is already in the table")
        row = {**operation["key"], **operation.get("set", {})}
        lines.append("\t".join(row.get(column, "") for column in header))
        with open(path, "w", newline="", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
        return
    if len(matches) != 1:
        raise ValueError(f"{path}: the key {operation['key']} matches {len(matches)} rows, not 1")
    n = matches[0]
    if operation["op"] == "delete":
        del lines[n]
    elif operation["op"] == "set":
        fields = lines[n].split("\t")
        fields += [""] * (len(header) - len(fields))
        for column, value in operation["set"].items():
            fields[index[column]] = value
        lines[n] = "\t".join(fields)
    else:
        raise ValueError(f"unknown op {operation['op']}")
    with open(path, "w", newline="", encoding="utf-8") as f:
        f.write("\n".join(lines) + ("\n" if endsWithNewline else ""))


def _field(line: str, i: int) -> str:
    fields = line.split("\t")
    return fields[i] if i < len(fields) else ""
