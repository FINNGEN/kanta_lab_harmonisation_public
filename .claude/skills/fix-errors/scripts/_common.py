#
# Shared helpers of the evidence scripts of the fix-errors skill: the paths of the tables (relative to the root
# of the repo or of a worktree, the current directory), reading a table, selecting pairs, and the options.
#
# Selecting pairs: every script takes terms of four kinds (see SKILL.md, "Selecting pairs"):
#   - TEST_NAME[UNIT]   an exact pair; UNIT can be the MEASUREMENT_UNIT, the fixed UNIT, or MEASUREMENT_UNIT->UNIT,
#                       so p-tsh[mlu/l], p-tsh[miu/l] and p-tsh[mlu/l->miu/l] all select the pair fixed by unitFix.tsv;
#   - /regex/           a regular expression on TEST_NAME[MEASUREMENT_UNIT] (case insensitive), e.g. /^mono\[/;
#   - a number          a concept_id or group_concept_id;
#   - anything else     a part of TEST_NAME (case insensitive); "a|b" is two parts.
#

#
# --- Imports -------------------------------------------------------------
#
import csv
import io
import os
import re
import signal
import subprocess

# A script piped into head exits quietly instead of printing a BrokenPipeError.
signal.signal(signal.SIGPIPE, signal.SIG_DFL)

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
# The mapping model before ignore_undecided (mapping.tsv with APPROVED and ignore_mapping_reason): a commit made
# before the change still has it, so a table read from it is translated to the current names (normaliseRow).
OLD_MAPPING_STATUS = {"APPROVED": "MAPPED", "NOT-APPROVED": "NOT-MAPPED"}
OLD_VALUES_STATUS = {
    "Not mapped (NOT-APPROVED, IGNORE, MISSING or ERROR)": "Not mapped (MISSING, NOT-MAPPED, ERROR, UNDECIDED or IGNORE)",
}


#
# --- Action -------------------------------------------------------------
#
def readTable(path: str) -> list:
    with open(path, newline="", encoding="utf-8") as f:
        return [normaliseRow(r) for r in csv.DictReader(f, delimiter="\t")]


def normaliseRow(row: dict) -> dict:
    """A row of a table written with the old mapping model, in the names of the current one:
    mapping_status APPROVED -> MAPPED, NOT-APPROVED -> NOT-MAPPED, the old "Not mapped (...)" values status;
    ignore_mapping_reason -> ignore_undecided_reason (with ignore_undecided = IGNORE when it is set); and in
    mapping.tsv, a row with APPROVED = FALSE and no reason gets concept_id 0 (NOT-MAPPED), as the change of the model
    did. A row of the current model is returned as it is."""
    if "mapping_status" in row:
        row["mapping_status"] = OLD_MAPPING_STATUS.get(row["mapping_status"], row["mapping_status"])
    if "harmonisation_values_status" in row:
        row["harmonisation_values_status"] = OLD_VALUES_STATUS.get(row["harmonisation_values_status"],
                                                                   row["harmonisation_values_status"])
    if "ignore_mapping_reason" in row:
        reason = row.pop("ignore_mapping_reason") or ""
        row["ignore_undecided_reason"] = reason
        if "mapping_status" not in row:  # mapping.tsv (the step tables show the flag in mapping_status)
            row["ignore_undecided"] = "IGNORE" if reason else ""
    if "APPROVED" in row:
        approved = row.pop("APPROVED")
        if approved != "TRUE" and not row.get("ignore_undecided_reason") and "mapping_status" not in row:
            row["concept_id"] = "0"
    return row


def readText(text: str) -> list:
    """A table given as text (e.g. git show of a commit), normalised as readTable."""
    return [normaliseRow(r) for r in csv.DictReader(io.StringIO(text), delimiter="\t")]


class Selection:
    """The terms of a script, parsed into ids, exact pairs, regular expressions and parts of TEST_NAME."""

    def __init__(self, terms: list):
        self.terms = list(terms)
        self.ids = {t for t in terms if t.isdigit()}
        self.pairs = {t.lower() for t in terms if not t.isdigit() and re.fullmatch(r"[^/].*\[.*\]", t)}
        self.regexes = [re.compile(t[1:-1], re.I) for t in terms if len(t) > 2 and t.startswith("/") and t.endswith("/")]
        rest = [t for t in terms if not t.isdigit() and t.lower() not in self.pairs and not (t.startswith("/") and t.endswith("/") and len(t) > 2)]
        self.patterns = [p.lower() for t in rest for p in t.split("|") if p]
        self.byUnit = set(self.pairs)  # the forms to compare with a table keyed by UNIT only (step 4, mapping.tsv)
        self._addFixedForms()

    def _addFixedForms(self) -> None:
        """A pair fixed by unitFix.tsv, given as TEST[MEASUREMENT_UNIT], TEST[UNIT] or TEST[MEASUREMENT_UNIT->UNIT]:
        in a table with MEASUREMENT_UNIT it is the row TEST[MEASUREMENT_UNIT]; in a table keyed by UNIT, TEST[UNIT]."""
        if not self.pairs or not os.path.exists(UNIT_FIX_FILE):
            return
        for r in readTable(UNIT_FIX_FILE):
            name, raw, fixed = r["TEST_NAME"].lower(), r["MEASUREMENT_UNIT"].lower(), (r["UNIT"] or "").lower()
            if {f"{name}[{raw}]", f"{name}[{raw}->{fixed}]"} & self.pairs:
                self.pairs |= {f"{name}[{raw}]", f"{name}[{raw}->{fixed}]"}
                self.byUnit.add(f"{name}[{fixed}]")

    def matches(self, row: dict) -> bool:
        name = row.get("TEST_NAME", "")
        raw, unit = row.get("MEASUREMENT_UNIT"), row.get("UNIT")
        if raw is not None:  # the evaluated table, the KS and range warnings, the change log
            labels = {f"{name}[{raw}]".lower()}
            if unit:
                labels.add(f"{name}[{raw}->{unit}]".lower())
            pairs = self.pairs
        elif unit is not None:  # keyed by UNIT
            labels, pairs = {f"{name}[{unit}]".lower()}, self.byUnit
        else:  # keyed by TEST_NAME only (SharedProperty): a pair selects its TEST_NAME
            labels = {p for p in self.byUnit if p.startswith(name.lower() + "[")}
            pairs = self.byUnit
        label = f"{name}[{raw if raw is not None else (unit or '')}]"
        return (
            bool(labels & pairs)
            or any(rx.search(label) for rx in self.regexes)
            or any(p in name.lower() for p in self.patterns)
            or row.get("concept_id", "") in self.ids
            or bool(groupIds(row) & self.ids)
        )

    def warnIfEmpty(self, found: list) -> None:
        if not found:
            print(f"\nNo row matches {self.terms}. A plain term is a part of TEST_NAME (no unit, no regex); give an exact "
                  "pair TEST_NAME[UNIT], a /regex/ on TEST_NAME[UNIT], or a concept_id.")


def parseOptions(parser, argv: list):
    """argparse, but options are read wherever they are, also after "--" (which only protects terms that start
    with "-", e.g. -- -mono --min-n 1000)."""
    known = {o for a in parser._actions for o in a.option_strings}
    takesValue = {o for a in parser._actions for o in a.option_strings if a.nargs != 0}
    options, terms, i = [], [], 0
    while i < len(argv):
        token = argv[i]
        if token == "--":
            i += 1
            continue
        if token.split("=")[0] in known:
            options.append(token)
            if token in takesValue and "=" not in token and i + 1 < len(argv):
                options.append(argv[i + 1])
                i += 1
        else:
            terms.append(token)
        i += 1
    return parser.parse_args(options + ["--"] + terms)


def validationLines(revision: str = None) -> set:
    """The ERROR and WARNING lines of the step 4 validation, in the working tree or at a revision."""
    path = "DATA/4_BuildHarmonisationTable/harmonisationTable.validation.md"
    if revision:
        text = subprocess.run(["git", "show", f"{revision}:{path}"], capture_output=True, text=True).stdout
    else:
        text = open(path, encoding="utf-8").read() if os.path.exists(path) else ""
    return {line.strip() for line in text.splitlines() if re.search(r"\b(ERROR|WARNING)\b", line)}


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
