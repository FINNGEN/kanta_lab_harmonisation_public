#
# Shared helpers of the evidence scripts of the fix-errors skill: the paths of the tables (relative to the root
# of the repo or of a worktree, the current directory), reading a table, and selecting pairs by pattern or id.
#

#
# --- Imports -------------------------------------------------------------
#
import csv
import re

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
# The warning tables, with the error they hold (the label of the skill: "Ignore warning <label>").
WARNING_FILES = {
    "PropertyUnitMismatch": "DATA/4_BuildHarmonisationTable/testname_unit_property_missmatch_warning.tsv",
    "SharedProperty": "DATA/4_BuildHarmonisationTable/testname_property_shared_warning.tsv",
    "MissingConversion": "DATA/4_BuildHarmonisationTable/test_unit_context_unit_missing_warning.tsv",
    "LoincGroupUnitsMissmatch": "DATA/4_BuildHarmonisationTable/test_unit_loinc_group_unit_mismatch_warning.tsv",
    "SpecimenMismatch": "DATA/4_BuildHarmonisationTable/testname_specimen_mismatch_warning.tsv",
    "ValuesMismatch": "DATA/5_EvaluateHarmonisedData/ks_test_warning.tsv",
    "RangesMismatch": "DATA/5_EvaluateHarmonisedData/range_test_warning.tsv",
}
BINS = ("AF", "AM", "MF", "MM")


#
# --- Action -------------------------------------------------------------
#
def readTable(path: str) -> list:
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def splitTerms(terms: list) -> tuple:
    """A number is a concept_id or group_concept_id, anything else a part of TEST_NAME."""
    ids = {t for t in terms if t.isdigit()}
    patterns = [t.lower() for t in terms if not t.isdigit()]
    return ids, patterns


def groupIds(row: dict) -> set:
    return set(row.get("group_concept_id", "").split(";")) - {""}


def matchesPair(row: dict, ids: set, patterns: list) -> bool:
    return (
        row.get("concept_id", "") in ids
        or bool(groupIds(row) & ids)
        or any(p in row["TEST_NAME"].lower() for p in patterns)
    )


def pairLabel(row: dict) -> str:
    """TEST_NAME[MEASUREMENT_UNIT->UNIT], or TEST_NAME[UNIT] when the unit is not fixed."""
    measurement, unit = row.get("MEASUREMENT_UNIT", ""), row.get("UNIT", "")
    shown = measurement if measurement == unit or not unit else f"{measurement}->{unit}"
    return f'{row["TEST_NAME"]}[{shown}]'


def prefix(testName: str) -> str:
    """The specimen prefix of a TEST_NAME: the letters before the first '-' (empty when none)."""
    found = re.match(r"^([A-Za-z]+)-", testName)
    return found.group(1).lower() if found else ""


def ranges(row: dict, column: str = "reference_range") -> str:
    return ";".join(f"{b}{row[f'{column}_{b}']}" for b in BINS if row.get(f"{column}_{b}"))


def cell(value: str) -> str:
    return (value or "").replace("|", "/")


def number(value: str) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0
