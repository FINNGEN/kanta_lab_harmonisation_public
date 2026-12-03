#
# Suggests the unit fix of a pair whose rows do not harmonize (the unit-fix step of the fix-errors skill), from the
# aggregated data alone: for each pair it finds the concept the pair should convert into, tests every unit that
# converts into the concept's HARMONISED_UNIT on the pair's deciles and reference ranges against a reference built
# like step 5's (the approved pairs of the concept's LOINC Group, else of the concept; see "The reference" below, it
# is not the same pool), and decides with the categories of kanta_lab_injection's row-level unit-fix engine
# (scripts/unharmonized/suggest.py and validate.py there), which it was benchmarked against:
#
#   Suggest fix                    High: values (decile KS) and reference ranges agree on one unit; Medium: one
#                                  kind of evidence only, or the values pass only the median test
#   Unit is right: no unit fix     the best unit is the pair's own: the (TEST_NAME, unit) row is missing from
#                                  mapping.tsv (add it), or is there and does not convert (check it)
#   Review: ...                    values and ranges disagree / ranges do not separate the candidates / needs a
#                                  split / the fixed pair is not approved in the table
#   No unit fits
#   Not decidable: ...             nothing to compare against, or the table decided against the pair (IGNORE,
#                                  NOT-APPROVED) or holds an error for it (ERROR:*, fixed in the table first): no fix
#                                  is suggested around those rows
#
# A fixed unit is always a unit unitHarmonisation.tsv converts FROM (e.g. e9/l), never the HARMONISED_UNIT it
# converts into (10*9/L): the fix rewrites the pair's unit before the lookup. A fix needs the mapping.tsv row of the
# fixed pair: when it is missing the row to add is given too (FALSE until the user approves it). A pair that already
# has a unitFix.tsv rule shows it (CURRENT_RULE), and no row is proposed when the suggestion is that rule.
#
# With --check-rules, every row of unitFix.tsv is evaluated as if it did not exist (its pair, the unit before the
# fix, with the concept of the test's other approved units) and compared with the rule:
#   Confirmed / Disagrees / No effect (the fixed pair is not APPROVED with a conversion) / Not confirmed (the
#   evidence picks no unit) / Cannot check (not decidable, or the rule's own concept has no reference) /
#   Not applied (the pair is not in the data, or none of its records has a value)
#
# Usage, from the root of the repo:
#   python3 .claude/skills/fix-errors/scripts/suggestUnitFix.py "TEST_NAME[unit]" [<pattern> ...]
#   python3 .claude/skills/fix-errors/scripts/suggestUnitFix.py --failed [--min-n 1000] [--tsv PATH]
#   python3 .claude/skills/fix-errors/scripts/suggestUnitFix.py --check-rules [--rules-tsv PATH]
#
# A term TEST_NAME[unit] is one pair ([] for no unit); any other term is a part of TEST_NAME. --failed takes every
# pair whose rows do not harmonize (not APPROVED, or APPROVED with no conversion, except the qualitative and panel
# concepts, which have none by design) with at least --min-n values.
#

#
# --- Imports -------------------------------------------------------------
#
import argparse
import bisect
import csv
import math
import re
import sys

#
# --- Configuration -------------------------------------------------------------
#
EVALUATED_FILE = "DATA/5_EvaluateHarmonisedData/evaluatedHarmonisedKantaAgregatedTable.tsv"
HARMONISATION_FILE = "DATA/4_BuildHarmonisationTable/harmonisationTable.tsv"
UNIT_HARMONISATION_FILE = "DATA/2_Harmonisation/unitHarmonisation.tsv"
UNIT_FIX_FILE = "DATA/2_Harmonisation/unitFix.tsv"
REFERENCE_FILE = "DATA/1_Input/0_KantaAgregatedData/summaryReference.tsv"
SETTINGS_FILE = "DATA/settings.yaml"

# The reference of a concept: the approved pairs of its LOINC Group (else of the concept) with harmonised deciles.
# Unlike step 5, which needs 2 pairs each over the no-value threshold, any such pair counts, and the pool as a whole
# needs at least MIN_REFERENCE_VALUES values and MIN_REFERENCE_SUBJECTS subjects. Pairs whose unit comes from a
# unitFix.tsv rule never count, so a rule is never confirmed by its own output.
MIN_REFERENCE_VALUES = 100
MIN_REFERENCE_SUBJECTS = 5
# --check-rules evaluates a rule's own pair from this many subjects (not the no-value threshold, which would leave
# most rules unchecked).
MIN_RULE_SUBJECTS = 5
# The target_unit_source of the concepts that have no HARMONISED_UNIT by design.
NO_UNIT_BY_DESIGN = ("isQualitative", "panel")

parser = argparse.ArgumentParser()
parser.add_argument("terms", nargs="*")
parser.add_argument("--failed", action="store_true", help="every pair whose rows do not harmonize")
parser.add_argument("--check-rules", action="store_true", help="evaluate every unitFix.tsv row as if it did not exist")
parser.add_argument("--min-n", type=float, default=1000, help="--failed: fewest values of a pair (default 1000)")
parser.add_argument("--margin", type=float, default=1.5, help="range match tolerance, a factor (default 1.5)")
parser.add_argument("--range-pass", type=float, default=0.8, help="share of ranged records that must match")
parser.add_argument("--split-share", type=float, default=0.2, help="share for a second unit to call a split")
parser.add_argument("--min-ranged", type=int, default=30, help="fewest records with a range for range evidence")
parser.add_argument("--min-coverage", type=float, default=0.05, help="smallest share of records with a range")
parser.add_argument("--n-mad", type=float, default=3.0, help="median test: |median - reference median| <= n MAD")
parser.add_argument("--tsv", help="write the per-pair results to this TSV")
parser.add_argument("--rules-tsv", help="write the --check-rules results to this TSV")
# Test names can start with "-" (-baso, -h-ind): a single-dash argument other than -h is a term, not an option.
argv = sys.argv[1:]
terms = [a for a in argv if a.startswith("-") and not a.startswith("--") and a != "-h"]
args = parser.parse_args([a for a in argv if a not in terms] + (["--", *terms] if terms else []))
if not (args.terms or args.failed or args.check_rules):
    parser.error("give pairs or patterns, --failed or --check-rules")


def readSettings(path: str) -> dict:
    """DATA/settings.yaml as {section: {key: number}} (the file is two levels of 'key: value' lines)."""
    settings, section = {}, None
    with open(path, encoding="utf-8") as f:
        for line in f:
            body = line.split("#", 1)[0].rstrip()
            if not body.strip():
                continue
            key, _, value = body.strip().partition(":")
            if not line.startswith((" ", "\t")):
                section = key
                settings[section] = {}
            elif value.strip():
                try:
                    settings[section][key] = float(value)
                except ValueError:
                    settings[section][key] = value.strip()
    return settings


settings = readSettings(SETTINGS_FILE)
ksAgree = settings["5_EvaluateHarmonisedData"]["ks_agree_threshold"]
minValues = settings["1_Input"]["n_records_no_value_threshold"]
minSubjects = settings["1_Input"]["n_subjects_no_value_threshold"]
print(
    f"Configuration: terms = {args.terms}, failed = {args.failed}, check_rules = {args.check_rules}, "
    f"min_n = {args.min_n}, ks_agree = {ksAgree}, margin = {args.margin}, range_pass = {args.range_pass}, "
    f"n_mad = {args.n_mad}, split_share = {args.split_share}, min_ranged = {args.min_ranged}, "
    f"min_coverage = {args.min_coverage}, min_values = {minValues}, min_subjects = {minSubjects}, "
    f"min_reference_values = {MIN_REFERENCE_VALUES}, min_reference_subjects = {MIN_REFERENCE_SUBJECTS}, "
    f"min_rule_subjects = {MIN_RULE_SUBJECTS}, tsv = {args.tsv}, rules_tsv = {args.rules_tsv}"
)


#
# --- Input -------------------------------------------------------------
#
def readTable(path: str) -> list:
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


evaluated = readTable(EVALUATED_FILE)
harmonisation = readTable(HARMONISATION_FILE)
unitHarmonisation = readTable(UNIT_HARMONISATION_FILE)
unitFix = readTable(UNIT_FIX_FILE)
references = readTable(REFERENCE_FILE)
print(
    f"Input: {len(evaluated)} pairs, {len(harmonisation)} harmonisation rows, {len(unitHarmonisation)} conversions, "
    f"{len(unitFix)} unit fixes, {len(references)} reference range rows"
)


#
# --- Action -------------------------------------------------------------
#
def label(test: str, unit: str) -> str:
    return f"{test}[{unit}]"


def number(text: str) -> float:
    try:
        return float(text)
    except (TypeError, ValueError):
        return math.nan


def parseDeciles(text: str) -> list:
    values = [number(v) for v in text.strip().strip("[]").split(",")] if text.strip() else []
    return values if len(values) == 9 and all(math.isfinite(v) for v in values) else []


def linear(conversion: str) -> tuple | None:
    """(a, b) of a CONVERSION: a factor 'a', or a formula in X that is linear (value in the target = a * x + b), with
    a > 0; None otherwise (a factor of 0 or below cannot be tested)."""
    conversion = (conversion or "").strip()
    if not conversion:
        return None
    try:
        a = float(conversion)
        return (a, 0.0) if math.isfinite(a) and a > 0 else None
    except ValueError:
        pass
    if "X" not in conversion or not re.fullmatch(r"[0-9eE.+*/() X-]+", conversion):
        return None
    try:
        f = [eval(conversion, {"__builtins__": {}}, {"X": x}) for x in (0.0, 1.0, 2.0)]  # digits, X and + - * / ( )
    except (SyntaxError, ZeroDivisionError, NameError, TypeError):
        return None
    a, b = f[1] - f[0], f[0]
    return (a, b) if abs((f[2] - f[1]) - a) <= 1e-9 * max(1.0, abs(a)) and a > 0 else None


def conversionText(a: float, b: float) -> str:
    return f"x {a:.6g}" + (f" {'-' if b < 0 else '+'} {abs(b):.6g}" if b else "")


def nValues(r: dict) -> float:
    return number(r["n"]) * (1 - (number(r["value_missing_p"]) if r["value_missing_p"] else 0) / 100)


def hasDeciles(r: dict, column: str = "decile_value") -> bool:
    return bool(parseDeciles(r[column])) and nValues(r) >= minValues and number(r["n_subjects"]) >= minSubjects


# The pairs, the table's rows and decisions, the approved concepts of each test.
pairByKey = {(r["TEST_NAME"], r["MEASUREMENT_UNIT"]): r for r in evaluated}
tableByKey = {(r["TEST_NAME"], r["MEASUREMENT_UNIT"]): r for r in harmonisation}
approvedRows = [r for r in harmonisation if r["mapping_status"] == "APPROVED" and r["concept_id"] not in ("", "0")]
approvedConcepts = {}
approvedUnits = set()
for r in approvedRows:
    approvedConcepts.setdefault(r["TEST_NAME"], set()).add(r["concept_id"])
    approvedUnits.add((r["TEST_NAME"], r["UNIT"]))
testsInTable = {r["TEST_NAME"] for r in harmonisation}
fixRules = {(r["TEST_NAME"], r["MEASUREMENT_UNIT"]): r["UNIT"] for r in unitFix if r["UNIT"] != r["MEASUREMENT_UNIT"]}


def converts(row: dict | None) -> bool:
    """Do the rows of a harmonisation table row convert (APPROVED with a CONVERSION)?"""
    return bool(row and row["mapping_status"] == "APPROVED" and row["CONVERSION"])


def noUnitByDesign(row: dict | None) -> bool:
    """An APPROVED row of a qualitative or panel concept: it has no conversion on purpose."""
    return bool(row and row["mapping_status"] == "APPROVED" and row["target_unit_source"] in NO_UNIT_BY_DESIGN)


otherConcepts = {}
for r in harmonisation:
    if r["mapping_status"] != "APPROVED" and r["concept_id"] not in ("", "0"):
        otherConcepts.setdefault(r["TEST_NAME"], set()).add(r["concept_id"])

# Per concept: name, property, HARMONISED_UNIT (most common) and LOINC Groups (most specific first), from the
# approved rows, else any row.
conceptInfo = {}
for r in sorted(harmonisation, key=lambda r: r["mapping_status"] != "APPROVED"):
    c = r["concept_id"]
    if c in ("", "0"):
        continue
    groups = [g for g in r["group_concept_id"].split(";") if g]
    info = conceptInfo.setdefault(
        c,
        {
            "name": r["concept_name"],
            "property": r["has_property"],
            "units": {},
            "groups": groups,
            "source": r["target_unit_source"],
        },
    )
    if r["mapping_status"] == "APPROVED" and r["HARMONISED_UNIT"]:
        info["units"][r["HARMONISED_UNIT"]] = info["units"].get(r["HARMONISED_UNIT"], 0) + 1


def targetUnit(concept: str) -> str:
    units = conceptInfo.get(concept, {}).get("units", {})
    return max(units, key=units.get) if units else ""


# The reference pool: the approved pairs with harmonised deciles of a LOINC Group (else of the concept), with the same
# HARMONISED_UNIT, except the pairs a unitFix.tsv rule fixed (see MIN_REFERENCE_VALUES). A pair counts once, under
# every key of its concept.
ruled = {(r["TEST_NAME"], r["MEASUREMENT_UNIT"]) for r in unitFix if r["UNIT"] != r["MEASUREMENT_UNIT"]}
poolByKey = {}
for r in evaluated:
    if (
        r["mapping_status"] != "APPROVED"
        or not r["HARMONISED_UNIT"]
        or not parseDeciles(r["decile_value_harmonised"])
        or (r["TEST_NAME"], r["MEASUREMENT_UNIT"]) in ruled
    ):
        continue
    groups = [g for g in r["group_concept_id"].split(";") if g]
    keys = [f"group:{g}" for g in groups] if groups else ([f"concept:{r['concept_id']}"] if r["concept_id"] else [])
    for k in keys:
        poolByKey.setdefault(k, []).append(r)

# The reference ranges of each pair (one per demographic bin, with its records), and, for the pool, harmonised.
rangesByKey = {}
for r in references:
    lo, hi = number(r["REFERENCE_RANGE_LOW_MEAN"]), number(r["REFERENCE_RANGE_HIGH_MEAN"])
    rangesByKey.setdefault((r["TEST_NAME"], r["MEASUREMENT_UNIT"]), []).append((lo, hi, number(r["n_records"])))


def weightedMedian(values: list, weights: list) -> float:
    order = sorted(range(len(values)), key=lambda i: values[i])
    total, cumulative = sum(weights), 0.0
    for i in order:
        cumulative += weights[i]
        if cumulative >= total / 2:
            return values[i]
    return math.nan


def reference(concept: str, unit: str, exclude: set) -> dict | None:
    """The reference of a concept in a HARMONISED_UNIT: deciles (weighted median per decile, weights sqrt(n
    values), as step 5), the pairs, and where it came from: the first LOINC Group of the concept (most specific
    first), else the concept, whose pool reaches MIN_REFERENCE_VALUES values and MIN_REFERENCE_SUBJECTS subjects.
    None when none does."""
    info = conceptInfo.get(concept)
    if not info:
        return None
    keys = [f"group:{g}" for g in info["groups"]] if info["groups"] else [f"concept:{concept}"]
    for k in keys:
        pool = [
            r
            for r in poolByKey.get(k, [])
            if r["HARMONISED_UNIT"] == unit and (r["TEST_NAME"], r["MEASUREMENT_UNIT"]) not in exclude
        ]
        if (
            not pool
            or sum(nValues(r) for r in pool) < MIN_REFERENCE_VALUES
            or sum(number(r["n_subjects"]) for r in pool) < MIN_REFERENCE_SUBJECTS
        ):
            continue
        weights = [math.sqrt(nValues(r)) for r in pool]
        deciles = [parseDeciles(r["decile_value_harmonised"]) for r in pool]
        return {
            "deciles": [weightedMedian([d[i] for d in deciles], weights) for i in range(9)],
            "pairs": pool,
            "key": k,
            "n": sum(nValues(r) for r in pool),
        }
    return None


DECILE_LEVELS = [i / 10 for i in range(1, 10)]


def ks(deciles1: list, deciles2: list) -> float:
    """KS between two sets of deciles, each a step CDF, as step 5 (the largest gap over the decile values)."""
    v1, v2 = sorted(deciles1), sorted(deciles2)
    gap = 0.0
    for x in sorted(set(v1) | set(v2)):
        f1 = ([0] + DECILE_LEVELS)[bisect.bisect_right(v1, x)]
        f2 = ([0] + DECILE_LEVELS)[bisect.bisect_right(v2, x)]
        gap = max(gap, abs(f1 - f2))
    return gap


def mad(deciles: list) -> float:
    """The median absolute deviation, from the deciles: half the interquartile range (quartiles interpolated)."""
    q25 = deciles[1] + 0.5 * (deciles[2] - deciles[1])
    q75 = deciles[6] + 0.5 * (deciles[7] - deciles[6])
    return (q75 - q25) / 2


def rangeDistance(lo: float, hi: float, plo: float, phi: float) -> float:
    """The larger |log10| factor between the shared positive limits of two ranges; nan with none shared."""
    d = []
    if lo > 0 and plo > 0:
        d.append(abs(math.log10(lo / plo)))
    if hi > 0 and phi > 0:
        d.append(abs(math.log10(hi / phi)))
    return max(d) if d else math.nan


def validRanges(ranges: list) -> list:
    out = []
    for lo, hi, n in ranges:
        lo = lo if math.isfinite(lo) and lo > 0 else math.nan
        hi = hi if math.isfinite(hi) and hi > 0 else math.nan
        if math.isfinite(lo) and math.isfinite(hi) and lo >= hi:
            continue
        if (math.isfinite(lo) or math.isfinite(hi)) and n > 0:
            out.append((lo, hi, n))
    return out


def rangeClusters(ranges: list, tolerance: float) -> list:
    """The typical ranges of the reference: the most common range first, every range within the
    margin of a cluster's seed joins it; limits are weighted medians; clusters under 5% are dropped, at most 3."""
    seeds, members = [], []
    for lo, hi, n in sorted(ranges, key=lambda r: -r[2]):
        for k, (slo, shi) in enumerate(seeds):
            d = rangeDistance(lo, hi, slo, shi)
            if math.isfinite(d) and d <= tolerance:
                members[k].append((lo, hi, n))
                break
        else:
            seeds.append((lo, hi))
            members.append([(lo, hi, n)])
    total = sum(n for _, _, n in ranges) or 1
    clusters = []
    for m in members:
        los = [(lo, n) for lo, _, n in m if math.isfinite(lo)]
        his = [(hi, n) for _, hi, n in m if math.isfinite(hi)]
        weight = sum(n for _, _, n in m)
        clusters.append(
            (
                weightedMedian([v for v, _ in los], [w for _, w in los]) if los else math.nan,
                weightedMedian([v for v, _ in his], [w for _, w in his]) if his else math.nan,
                weight / total,
            )
        )
    clusters = [c for c in sorted(clusters, key=lambda c: -c[2]) if c[2] >= 0.05]
    return clusters[:3]


def referenceRanges(ref: dict) -> list:
    """The reference pairs' ranges in the HARMONISED_UNIT (each pair converted by its own CONVERSION)."""
    out = []
    for r in ref["pairs"]:
        ab = linear(r["CONVERSION"])
        if not ab:
            continue
        a, b = ab
        for lo, hi, n in validRanges(rangesByKey.get((r["TEST_NAME"], r["MEASUREMENT_UNIT"]), [])):
            out.append(
                (a * lo + b if math.isfinite(lo) else math.nan, a * hi + b if math.isfinite(hi) else math.nan, n)
            )
    return validRanges(out)


def candidates(concept: str, unit: str, test: str) -> list:
    """Every unit of unitHarmonisation.tsv that converts into the concept's HARMONISED_UNIT (context: the concept,
    which wins, or its property), merged when they convert the same way. Only units the table converts from."""
    prop = conceptInfo.get(concept, {}).get("property", "")
    byUnit = {}
    for r in sorted(unitHarmonisation, key=lambda r: r["context"] != concept):
        if r["HARMONISED_UNIT"] != unit or r["context"] not in (concept, prop) or r["UNIT"] in byUnit:
            continue
        byUnit[r["UNIT"]] = linear(r["CONVERSION"])
    merged = {}
    for u, ab in byUnit.items():
        if ab:
            merged.setdefault((round(math.log10(ab[0]), 6), round(ab[1], 6)), (ab, []))[1].append(u)
    out = []
    for ab, units in merged.values():
        # a real unit before "" (no unit): u-suhteellinentiheys[1] → kg/l, not "", when both are approved
        ordered = sorted(units, key=lambda u: (u == "", u))
        rep = next((u for u in ordered if (test, u) in approvedUnits), ordered[0])
        out.append({"unit": rep, "a": ab[0], "b": ab[1], "same": sorted(u for u in units if u != rep)})
    return sorted(out, key=lambda c: (c["a"], c["b"]))


def resolveConcept(test: str, unit: str, blind: bool = False) -> tuple:
    """(case, concepts, status): the pair's own row, else the test's other approved units. blind:
    the pair's own row is not looked at (a unit fix checked as if it did not exist)."""
    row = None if blind else tableByKey.get((test, unit))
    status = row["mapping_status"] if row else "MISSING"
    own = [row["concept_id"]] if row and row["concept_id"] not in ("", "0") else []
    if row and status == "APPROVED" and own:
        return "mapped", own, status
    if status == "IGNORE":
        return "ignored", own, status
    if status == "NOT-APPROVED":
        return "rejected", own, status
    if status.startswith("ERROR"):
        return "tableerror", own, status
    approved = sorted(approvedConcepts.get(test, []))
    if len(approved) == 1:
        return "inferred", approved, status
    if len(approved) > 1:
        return "several", approved, status
    return "noconcept", [], status


CONCEPT_CASES = {
    "mapped": "Mapped in the table, conversion failed",
    "inferred": "Concept taken from the test's other units",
    "several": "Test maps to several concepts",
    "ignored": "Ignored in the harmonisation table",
    "rejected": "Not approved in the harmonisation table",
    "tableerror": "Error in the harmonisation table",
    "noconcept": "No concept in the table",
}
RESULTS = {
    "suggest": "Suggest fix",
    "approve": "Unit is right: no unit fix",
    "conflict": "Review: values and ranges disagree",
    "tie": "Review: ranges do not separate the candidates",
    "fixdecided": "Review: the fixed pair is not approved in the table",
    "split": "Review: needs a split",
    "nofit": "No unit fits",
    "nd_ignored": "Not decidable: ignored in the harmonisation table",
    "nd_rejected": "Not decidable: not approved in the harmonisation table",
    "nd_tableerror": "Not decidable: error in the harmonisation table",
    "nd_missing": "Not decidable: test not in the harmonisation table",
    "nd_noapproved": "Not decidable: test has no approved row in the table",
    "nd_nodeciles": "Not decidable: no deciles in the summaries",
    "nd_lowtarget": "Not decidable: too few reference pairs",
    "nd_noconv": "Not decidable: no conversion into the concept's unit",
}
TABLE_DECISIONS = {"ignored": "nd_ignored", "rejected": "nd_rejected", "tableerror": "nd_tableerror"}


def evaluate(test: str, unit: str, blind: bool = False, exclude: set = frozenset()) -> dict:
    """Decide one pair (TEST_NAME, MEASUREMENT_UNIT before any fix)."""
    pair = pairByKey.get((test, unit), {})
    case, concepts, status = resolveConcept(test, unit, blind)
    out = {
        "TEST_NAME": test,
        "MEASUREMENT_UNIT": unit,
        "n": pair.get("n", ""),
        "n_subjects": pair.get("n_subjects", ""),
        "CONCEPT_CASE": CONCEPT_CASES[case],
        "TABLE_PAIR_STATUS": status,
        "concept_id": ";".join(concepts),
        "concept_name": conceptInfo.get(concepts[0], {}).get("name", "") if len(concepts) == 1 else "",
        "TARGET_UNIT": "",
        "RESULT": "",
        "CONFIDENCE": "",
        "FIX_UNIT": "",
        "CONVERSION": "",
        "VALUES": "",
        "VALUES_DECIDED_BY": "",
        "KS": "",
        "log10_D5": "",
        "RANGE_COVERAGE": "",
        "RANGE_MATCH": "",
        "N_REFERENCE_PAIRS": "",
        "REFERENCE": "",
        "CURRENT_RULE": "",
        "MAPPING_ROW": "",
        "REASON": "",
        "CANDIDATES": "",
    }
    rule = fixRules.get((test, unit)) if not blind else None
    if rule is not None:
        out["CURRENT_RULE"] = f"{test}[{unit}->{rule}]"
    pairLabel = label(test, unit)
    row = tableByKey.get((test, unit), {})
    if case in TABLE_DECISIONS:
        why = row.get("ignore_mapping_reason") or row.get("mapping_warning_messages") or ""
        why = f" ({why})" if why else ""
        out["RESULT"] = RESULTS[TABLE_DECISIONS[case]]
        out["REASON"] = {
            "ignored": f"The harmonisation table ignores {pairLabel} on purpose{why}, so no fix is suggested.",
            "rejected": f"{pairLabel} is NOT-APPROVED in the harmonisation table{why}: a decision, so no fix is "
            f"suggested around it.",
            "tableerror": f"{pairLabel} is {status} in the harmonisation table{why}: the row needs fixing first.",
        }[case]
        return out
    if case == "noconcept":
        if test not in testsInTable:
            out["RESULT"] = RESULTS["nd_missing"]
            out["REASON"] = f"{test} is not in the harmonisation table, so there is no concept to convert to."
        else:
            oth = sorted(otherConcepts.get(test, []))
            out["RESULT"] = RESULTS["nd_noapproved"]
            out["REASON"] = (
                f"{test} is in the harmonisation table, but none of its rows is approved"
                + (f" (they point to concept {', '.join(oth)})" if oth else "")
                + "."
            )
        return out
    # the pair's deciles: over step 5's no-value threshold; a rule's own pair (blind) needs only MIN_RULE_SUBJECTS
    own = parseDeciles(pair.get("decile_value", "")) if pair else []
    usable = pair and own and (hasDeciles(pair) or (blind and number(pair["n_subjects"]) >= MIN_RULE_SUBJECTS))
    deciles = own if usable else []
    if not deciles:
        out["RESULT"] = RESULTS["nd_nodeciles"]
        if not pair or nValues(pair) <= 0:
            out["REASON"] = f"{pairLabel} has no values in the summaries, so there is nothing to compare."
        elif not own:
            out["REASON"] = f"{pairLabel} has no deciles in the summaries, so its values cannot be compared."
        else:
            out["REASON"] = (
                f"{pairLabel} has too few values or subjects for its deciles to be used (fewer than "
                f"{minValues:.0f} values or {minSubjects:.0f} subjects, step 5's no-value threshold)."
            )
        return out

    # The pair's ranges and how many of its records have one.
    ranges = validRanges(rangesByKey.get((test, unit), []))
    nRanged = sum(n for _, _, n in ranges)
    coverage = nRanged / number(pair["n"]) if number(pair["n"]) > 0 else 0.0
    evidence = nRanged >= args.min_ranged and coverage >= args.min_coverage
    out["RANGE_COVERAGE"] = f"{coverage:.3g}"
    tolerance = math.log10(args.margin)

    cands, lowtarget, noTarget = [], [], []
    for concept in concepts:
        tu = targetUnit(concept)
        if not tu:
            noTarget.append(concept)
            continue
        ref = reference(concept, tu, exclude | {(test, unit)})
        if ref is None:
            lowtarget.append(concept)
            continue
        clusters = rangeClusters(referenceRanges(ref), tolerance)
        for c in candidates(concept, tu, test):
            converted = [c["a"] * d + c["b"] for d in deciles]
            stat = ks(converted, ref["deciles"])
            medianGap = abs(converted[4] - ref["deciles"][4])
            if stat < ksAgree:
                values, by, rank = "PASS", "KS", 0
            elif medianGap <= args.n_mad * mad(ref["deciles"]):
                values, by, rank = "PASS", "MAD", 2
            else:
                values, by, rank = "FAIL", "", 3
            matched = 0.0
            for lo, hi, n in ranges:
                clo = c["a"] * lo + c["b"] if math.isfinite(lo) else math.nan
                chi = c["a"] * hi + c["b"] if math.isfinite(hi) else math.nan
                if any(
                    math.isfinite(rangeDistance(clo, chi, plo, phi)) and rangeDistance(clo, chi, plo, phi) <= tolerance
                    for plo, phi, _ in clusters
                ):
                    matched += n
            c.update(
                concept=concept,
                target=tu,
                ref=ref,
                ks=stat,
                values=values,
                by=by,
                rank=rank,
                d5=(
                    math.log10(converted[4] / ref["deciles"][4])
                    if converted[4] > 0 and ref["deciles"][4] > 0
                    else math.nan
                ),
                rangeMatch=(matched / nRanged if nRanged else math.nan),
                matchedBins=matched,
            )
            cands.append(c)
    # records whose range matches exactly one candidate (for a split)
    for c in cands:
        c["assigned"] = math.nan
    if cands and ranges:
        for c in cands:
            c["assigned"] = 0.0
        for lo, hi, n in ranges:
            hits = []
            for c in cands:
                clo = c["a"] * lo + c["b"] if math.isfinite(lo) else math.nan
                chi = c["a"] * hi + c["b"] if math.isfinite(hi) else math.nan
                if any(
                    math.isfinite(rangeDistance(clo, chi, plo, phi)) and rangeDistance(clo, chi, plo, phi) <= tolerance
                    for plo, phi, _ in rangeClusters(referenceRanges(c["ref"]), tolerance)
                ):
                    hits.append(c)
            if len(hits) == 1:
                hits[0]["assigned"] += n / nRanged

    out["CANDIDATES"] = "; ".join(
        f"{c['unit']} {conversionText(c['a'], c['b'])} KS {c['ks']:.2g} {c['values']}"
        + (f" range {c['rangeMatch']:.2g}" if math.isfinite(c["rangeMatch"]) else "")
        for c in cands
    )
    out["_lowtarget"] = lowtarget
    if not cands and noTarget and not lowtarget:
        out["RESULT"] = RESULTS["nd_noconv"]
        out["REASON"] = (
            "; ".join(
                f"Concept {c} ({conceptInfo.get(c, {}).get('name', '')[:60]}) has no HARMONISED_UNIT"
                + (f" (target_unit_source {conceptInfo[c]['source']})" if conceptInfo.get(c, {}).get("source") else "")
                for c in noTarget
            )
            + ", so its values are not converted."
        )
        return out
    if not cands and lowtarget:
        out["RESULT"] = RESULTS["nd_lowtarget"]
        out["REASON"] = (
            "; ".join(
                f"Concept {c} ({conceptInfo.get(c, {}).get('name', '')[:60]}) has fewer than {MIN_REFERENCE_VALUES} "
                f"harmonised values (or {MIN_REFERENCE_SUBJECTS} subjects) in approved pairs to compare against"
                for c in lowtarget
            )
            + " (pairs fixed by a unitFix.tsv rule do not count)."
        )
        return out
    if not cands:
        out["RESULT"] = RESULTS["nd_noconv"]
        out["REASON"] = (
            "; ".join(
                f"unitHarmonisation.tsv has no conversion into {targetUnit(c) or '(no target unit)'} for "
                f"{conceptInfo.get(c, {}).get('property', '') or 'its property'}"
                for c in concepts
            )
            + "."
        )
        return out

    passing = sorted((c for c in cands if c["values"] == "PASS"), key=lambda c: (c["rank"], c["ks"], abs(c["d5"])))
    bestV = passing[0] if passing else None
    byRange = sorted(cands, key=lambda c: -(c["rangeMatch"] if math.isfinite(c["rangeMatch"]) else -1))
    bestR = byRange[0] if evidence and byRange[0]["rangeMatch"] >= args.range_pass else None
    # several candidates (other units or concepts) share the best range match: the ranges do not choose. The values
    # break the tie only when exactly one of them passes on KS; otherwise nothing is picked from candidate order.
    rangeTie = []
    if bestR:
        rangeTie = [c for c in cands if abs(c["rangeMatch"] - bestR["rangeMatch"]) < 1e-9]
        if len(rangeTie) > 1:
            byKs = [c for c in rangeTie if c["values"] == "PASS" and c["rank"] == 0]
            bestR = byKs[0] if len(byKs) == 1 else None
    two = [c for c in cands if math.isfinite(c["assigned"]) and c["assigned"] >= args.split_share]
    pick, result, confidence = None, "nofit", ""

    def rm(c: dict) -> str:
        return f"{100 * c['rangeMatch']:.0f}%" if math.isfinite(c["rangeMatch"]) else "none"

    if len(rangeTie) > 1 and not bestR:
        result = "tie"
        reason = (
            "The ranges do not separate the candidates: "
            + ", ".join(f"{c['unit']} ({c['concept']})" for c in rangeTie[:3])
            + f" match {rm(rangeTie[0])} of the records with a "
            f"range, and the values do not pick one of them on KS."
        )
    elif evidence and len(two) >= 2 and not bestR:
        result = "split"
        reason = (
            "The ranges point to two units: "
            + " and ".join(f"{c['unit']} ({100 * c['assigned']:.0f}% of the records with a range)" for c in two[:2])
            + ". The table holds one unit fix per pair, so this needs a split by lab or period."
        )
    elif bestV and bestR and bestV is bestR and bestV["rank"] < 2:
        result, confidence, pick = "suggest", "High", bestV
        reason = (
            f"The deciles match the reference in {bestV['target']} after {conversionText(bestV['a'], bestV['b'])}"
            f" (KS {bestV['ks']:.2g}), and {rm(bestR)} of the records with a range sit on the concept's "
            f"typical range."
        )
    elif bestV and bestR and bestV is bestR:
        result, confidence, pick = "suggest", "Medium", bestR
        reason = (
            f"{rm(bestR)} of the records with a range sit on the {bestR['unit']} range. The values pass only "
            f"the median test (KS {bestV['ks']:.2g})."
        )
    elif bestV and bestR:
        result = "conflict"
        reason = (
            f"The values fit {bestV['unit']} best (KS {bestV['ks']:.2g}), but {rm(bestR)} of the records "
            f"with a range point to {bestR['unit']}."
        )
    elif bestV and not evidence:
        result, confidence, pick = "suggest", "Medium", bestV
        reason = (
            f"The deciles match after {conversionText(bestV['a'], bestV['b'])} (decided by {bestV['by']}, "
            f"KS {bestV['ks']:.2g}). Too few records have a range to confirm it."
        )
    elif bestR and not bestV:
        result, confidence, pick = "suggest", "Medium", bestR
        reason = (
            f"No value test passes, but {rm(bestR)} of the records with a range sit on the {bestR['unit']} " f"range."
        )
    elif bestV and evidence:
        result = "conflict"
        reason = (
            f"The values fit {bestV['unit']}, but only {rm(byRange[0])} of the records with a range match "
            f"any candidate unit."
        )
    else:
        closest = min(cands, key=lambda c: c["ks"])
        d5 = f", log10_D5 {closest['d5']:.2g}" if math.isfinite(closest["d5"]) else ""
        reason = f"None of the concept's units fits: closest is {closest['unit']} (KS {closest['ks']:.2g}{d5}). " + (
            "Too few records have a range."
            if not evidence
            else f"The best range match is {byRange[0]['unit']} with {rm(byRange[0])}."
        )

    if result == "suggest" and pick and (pick["unit"] == unit or unit in pick["same"]):
        result = "approve"
        if converts(row):
            after = "Its row and conversion are already right: the difference is not a unit problem."
        elif status == "APPROVED":
            after = f"The table maps {pairLabel}, but it has no conversion: check it."
        else:
            after = f"Add {pairLabel} -> {pick['concept']} to mapping.tsv."
        reason = f"The unit {unit or '(no unit)'} is right: {reason[0].lower()}{reason[1:]} {after}"
    elif result == "suggest" and pick:
        # the fix lands on the pair (TEST_NAME, fixed unit): it must be (or become) an approved mapping.tsv row
        fixed = tableByKey.get((test, pick["unit"]))
        fixedStatus = fixed["mapping_status"] if fixed else "MISSING"
        if fixed and fixedStatus != "APPROVED":
            why = fixed.get("ignore_mapping_reason") or fixed.get("mapping_warning_messages") or ""
            result, confidence = "fixdecided", ""
            reason = (
                f"{reason} But the fixed pair {label(test, pick['unit'])} is {fixedStatus} in the table"
                + (f" ({why})" if why else "")
                + ", so the fix would not harmonize these records: decide that "
                f"row first."
            )
        elif not fixed:
            out["MAPPING_ROW"] = "\t".join([test, pick["unit"], pick["concept"], "", "FALSE"])
            reason += (
                f" {label(test, pick['unit'])} is not in mapping.tsv: the fix needs its row -> {pick['concept']}"
                f" too (given in MAPPING_ROW, FALSE until approved)."
            )
        elif fixed["concept_id"] != pick["concept"]:
            reason += f" Note: {label(test, pick['unit'])} maps to {fixed['concept_id']}, not {pick['concept']}."
    if rule is not None and pick is not None and result in ("suggest", "approve"):
        if rule == pick["unit"] or rule in pick["same"]:
            reason += f" This is the current rule {out['CURRENT_RULE']}."
        else:
            reason += f" The current rule {out['CURRENT_RULE']} sets another unit."

    ref = pick or bestV or bestR
    out.update(RESULT=RESULTS[result], CONFIDENCE=confidence, REASON=reason)
    if result == "suggest":
        out["FIX_UNIT"] = pick["unit"]
    out["_isRule"] = rule is not None and pick is not None and (rule == pick["unit"] or rule in pick["same"])
    if ref:
        out.update(
            concept_id=ref["concept"],
            concept_name=conceptInfo.get(ref["concept"], {}).get("name", ""),
            TARGET_UNIT=ref["target"],
            CONVERSION=conversionText(ref["a"], ref["b"]),
            VALUES=ref["values"],
            VALUES_DECIDED_BY=ref["by"],
            KS=f"{ref['ks']:.3g}",
            log10_D5=f"{ref['d5']:.3g}" if math.isfinite(ref["d5"]) else "",
            RANGE_MATCH=f"{ref['rangeMatch']:.3g}" if math.isfinite(ref["rangeMatch"]) else "",
            N_REFERENCE_PAIRS=str(len(ref["ref"]["pairs"])),
            REFERENCE=ref["ref"]["key"],
        )
    else:
        out["TARGET_UNIT"] = cands[0]["target"]
    out["_pick"] = pick
    out["_cands"] = cands
    out["_lowtarget"] = lowtarget
    return out


def selectPairs() -> list:
    keys = []
    for term in args.terms:
        m = re.fullmatch(r"(.+)\[(.*)\]", term)
        if m:
            keys.append((m.group(1), m.group(2)))
        else:
            keys += [k for k in pairByKey if term.lower() in k[0].lower()]
    if args.failed:
        for k, r in pairByKey.items():
            row = tableByKey.get(k)
            if not converts(row) and not noUnitByDesign(row) and nValues(r) >= args.min_n:
                keys.append(k)
    seen, out = set(), []
    for k in sorted(keys, key=lambda k: -number(pairByKey.get(k, {}).get("n", "0"))):
        if k not in seen:
            seen.add(k)
            out.append(k)
    return out


results = [evaluate(t, u) for t, u in selectPairs()]


def checkRule(rule: dict) -> dict:
    """A unitFix.tsv row, evaluated as if it did not exist: its pair (the unit before the fix) with the concept of
    the test's approved units, and a reference without the pair itself."""
    test, before, fix = rule["TEST_NAME"], rule["MEASUREMENT_UNIT"], rule["UNIT"]
    out = {
        "TEST_NAME": test,
        "MEASUREMENT_UNIT": before,
        "RULE_FIX": fix,
        "VALIDATION": "",
        "CONFIDENCE": "",
        "ENGINE_RESULT": "",
        "ENGINE_FIX": "",
        "RULE_CONVERSION": "",
        "concept_id": "",
        "KS": "",
        "RANGE_MATCH": "",
        "REASON": "",
    }
    pair = pairByKey.get((test, before))
    if pair is None or nValues(pair) <= 0:
        out.update(
            VALIDATION="Not applied",
            REASON=(
                "The pair is not in the summaries: no record has this unit."
                if pair is None
                else f"{label(test, before)} has {pair['n']} records but no value "
                f"(value_missing_p {pair['value_missing_p']}), "
                f"so the rule changes no record with a value."
            ),
        )
        return out
    e = evaluate(test, before, blind=True)
    out.update(ENGINE_RESULT=e["RESULT"], concept_id=e["concept_id"], KS=e["KS"], RANGE_MATCH=e["RANGE_MATCH"])
    pick = e.get("_pick")
    target = tableByKey.get((test, before))
    works = converts(target)
    # the rule's unit among the candidates, of the engine's concept first
    ruleCands = [c for c in e.get("_cands", []) if fix == c["unit"] or fix in c["same"]]
    ruleCand = next(
        (c for c in ruleCands if pick and c["concept"] == pick["concept"]), ruleCands[0] if ruleCands else None
    )
    if ruleCand:
        out["RULE_CONVERSION"] = conversionText(ruleCand["a"], ruleCand["b"])
    if not works:
        status = target["mapping_status"] if target else "MISSING"
        why = (target or {}).get("ignore_mapping_reason") or (target or {}).get("mapping_warning_messages") or ""
        state = "APPROVED but has no conversion" if status == "APPROVED" else f"{status} in the table"
        out.update(
            VALIDATION="No effect",
            REASON=f"After the fix, {label(test, fix)} is {state}"
            + (f" ({why})" if why else "")
            + f", so the pair does not convert. Engine: {e['RESULT']}.",
        )
        return out
    # the rule's own concept (of its fixed pair) has no reference: other concepts of the test cannot judge it
    ownConcept = (target or {}).get("concept_id", "")
    if ownConcept in e.get("_lowtarget", []):
        out.update(
            VALIDATION="Cannot check",
            REASON=(
                f"The rule's concept {ownConcept} ({conceptInfo.get(ownConcept, {}).get('name', '')[:60]}) has no "
                f"reference to compare against. Engine: {e['RESULT']}."
            ),
        )
        return out
    if e["RESULT"] in (RESULTS["suggest"], RESULTS["approve"]) and pick:
        out["ENGINE_FIX"] = before if e["RESULT"] == RESULTS["approve"] else pick["unit"]
        same = ruleCand is not None and ruleCand is pick
        out["VALIDATION"] = "Confirmed" if same else "Disagrees"
        out["CONFIDENCE"] = e["CONFIDENCE"]
        match = ""
        if ownConcept and pick["concept"] != ownConcept:
            match = f" The rule's pair maps to concept {ownConcept}, the engine's concept is {pick['concept']}."
        out["REASON"] = (
            f"Not knowing the rule, the engine suggests {out['ENGINE_FIX'] or '(no unit)'} "
            f"({conversionText(pick['a'], pick['b'])} into {pick['target']}); the rule sets "
            f"{fix or '(no unit)'}" + (" (same conversion)." if same else ".") + match + " " + e["REASON"]
        )
    elif e["RESULT"].startswith("Not decidable"):
        out.update(VALIDATION="Cannot check", REASON=e["REASON"])
    else:
        out.update(VALIDATION="Not confirmed", REASON=f"The engine picks no unit ({e['RESULT']}). " + e["REASON"])
    return out


rules = [checkRule(r) for r in unitFix if r["UNIT"] != r["MEASUREMENT_UNIT"]] if args.check_rules else []


#
# --- Output -------------------------------------------------------------
#
def cell(value: object) -> str:
    return str(value).replace("|", "/")


if results:
    print(f"\n## Pairs ({len(results)})\n")
    print("| pair | n | concept | status | result | fix | conversion | KS | log10_D5 | range match | reason |")
    print("|" + "---|" * 11)
    for r in results:
        print(
            "| "
            + " | ".join(
                cell(v)
                for v in [
                    label(r["TEST_NAME"], r["MEASUREMENT_UNIT"]),
                    r["n"],
                    f"{r['concept_id']} {r['concept_name'][:40]}",
                    r["TABLE_PAIR_STATUS"],
                    r["RESULT"] + (f" ({r['CONFIDENCE']})" if r["CONFIDENCE"] else ""),
                    r["FIX_UNIT"],
                    r["CONVERSION"],
                    r["KS"],
                    r["log10_D5"],
                    r["RANGE_MATCH"],
                    r["REASON"],
                ]
            )
            + " |"
        )
    suggested = [r for r in results if r["FIX_UNIT"] and not r["_isRule"]]
    if suggested:
        print(
            "\n## Proposed unitFix.tsv rows (TEST_NAME, MEASUREMENT_UNIT, UNIT, unit_fix_reasoning, INJECTION_NOTES)\n"
        )
        for r in suggested:
            print(
                "\t".join(
                    [r["TEST_NAME"], r["MEASUREMENT_UNIT"], r["FIX_UNIT"], f"{r['CONFIDENCE']}: {r['REASON']}", ""]
                )
            )
    mappingRows = [r["MAPPING_ROW"] for r in suggested if r["MAPPING_ROW"]]
    if mappingRows:
        print(
            "\n## mapping.tsv rows the fixes also need (TEST_NAME, UNIT, concept_id, ignore_mapping_reason, APPROVED)\n"
        )
        print("\n".join(mappingRows))
    if len(results) <= 5:
        print("\n## Candidates\n")
        for r in results:
            if r["CANDIDATES"]:
                print(f"{label(r['TEST_NAME'], r['MEASUREMENT_UNIT'])}: {r['CANDIDATES']}")
    counts = {}
    for r in results:
        counts[(r["RESULT"], r["CONFIDENCE"])] = counts.get((r["RESULT"], r["CONFIDENCE"]), 0) + 1
    print("\n## Results\n")
    for (res, conf), n in sorted(counts.items(), key=lambda x: -x[1]):
        print(f"{n}\t{res}{' (' + conf + ')' if conf else ''}")

if rules:
    print(f"\n## Unit fixes checked as if they did not exist ({len(rules)})\n")
    print("| rule | validation | engine fix | engine result | KS | reason |")
    print("|" + "---|" * 6)
    for r in rules:
        print(
            "| "
            + " | ".join(
                cell(v)
                for v in [
                    f"{r['TEST_NAME']}[{r['MEASUREMENT_UNIT']}->{r['RULE_FIX']}]",
                    r["VALIDATION"] + (f" ({r['CONFIDENCE']})" if r["CONFIDENCE"] else ""),
                    r["ENGINE_FIX"],
                    r["ENGINE_RESULT"],
                    r["KS"],
                    r["REASON"][:200],
                ]
            )
            + " |"
        )
    counts = {}
    for r in rules:
        counts[r["VALIDATION"]] = counts.get(r["VALIDATION"], 0) + 1
    print("\n" + "; ".join(f"{k}: {v}" for k, v in sorted(counts.items(), key=lambda x: -x[1])))


def writeTsv(path: str, rows: list) -> None:
    columns = [k for k in rows[0] if not k.startswith("_")]
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(columns)
        for r in rows:
            w.writerow([r[c] for c in columns])
    print(f"Output: {path} ({len(rows)} rows)")


if args.tsv and results:
    writeTsv(args.tsv, results)
if args.rules_tsv and rules:
    writeTsv(args.rules_tsv, rules)
