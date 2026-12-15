#
# Evidence (step 2 of the fix-errors skill): for each compared pair whose TEST_NAME contains one of the patterns
# (or whose concept_id or group_concept_id is one of the ids), the pairs that make up its reference in
# 5_EvaluateHarmonisedData: the other pairs with in_reference = TRUE, the same HARMONISED_UNIT and the same
# LOINC Group (reference_type "LOINC Group") or concept (reference_type "concept_id"). A reference of 2-3 pairs is
# FRAGILE: one wrong pair in it can make a right pair disagree, or a wrong one agree.
#
# Usage: python3 .claude/skills/fix-errors/scripts/showReference.py <pattern|concept_id> [...] [--min-n N]
#
# Put "--" before a pattern that starts with "-". The reference is rebuilt from the columns of the evaluated
# table; when its size differs from n_reference_pairs the script says so.
#

#
# --- Imports -------------------------------------------------------------
#
import argparse

import sys

from _common import EVALUATED_FILE, Selection, cell, groupIds, number, pairLabel, parseOptions, ranges, readTable

#
# --- Configuration -------------------------------------------------------------
#
parser = argparse.ArgumentParser()
parser.add_argument("terms", nargs="+")
parser.add_argument("--min-n", type=float, default=0)
args = parseOptions(parser, sys.argv[1:])
selection = Selection(args.terms)
FRAGILE_MAX = 3
print(f"Configuration: terms = {args.terms}, min_n = {args.min_n}")

#
# --- Input -------------------------------------------------------------
#
evaluated = readTable(EVALUATED_FILE)

#
# --- Action -------------------------------------------------------------
#
pairs = sorted(
    (r for r in evaluated if selection.matches(r) and r["n_reference_pairs"] and number(r["n"]) >= args.min_n),
    key=lambda r: -number(r["n"]),
)
selection.warnIfEmpty(pairs)
pool = [r for r in evaluated if r["in_reference"] == "TRUE"]


def referenceOf(r: dict) -> list:
    def same(o: dict) -> bool:
        if o is r or o["HARMONISED_UNIT"] != r["HARMONISED_UNIT"]:
            return False
        if r["reference_type"] == "LOINC Group":
            return r["reference_group_concept_id"] in groupIds(o)
        return o["concept_id"] == r["concept_id"]

    return sorted((o for o in pool if same(o)), key=lambda o: -number(o["n"]))


#
# --- Output -------------------------------------------------------------
#
for r in pairs:
    reference = referenceOf(r)
    size = int(number(r["n_reference_pairs"]))
    fragile = " — FRAGILE" if size <= FRAGILE_MAX else ""
    print(
        f'\n## {pairLabel(r)} (n {r["n"]}, {r["harmonisation_values_status"]}, KS {r["KS"]}, log10_D5 {r["log10_D5"]}, '
        f'range_match {r["range_match"] or "-"}): reference {r["reference_type"]} '
        f'{r["reference_group_concept_id"] or r["concept_id"]} [{r["HARMONISED_UNIT"]}], {size} pairs{fragile}\n'
    )
    if len(reference) != size:
        print(f"(rebuilt {len(reference)} pairs, n_reference_pairs says {size})\n")
    print(f'pair deciles: {r["decile_value_harmonised"]}')
    print(f'reference deciles: {r["reference_decile_value_harmonised"]}\n')
    print("| pair | n | concept_id | concept_name | values_status | KS | log10_D5 | deciles harmonised | range harmonised |")
    print("|" + "---|" * 9)
    for o in reference:
        print(
            "| " + " | ".join(cell(v) for v in [
                pairLabel(o), o["n"], o["concept_id"], o["concept_name"][:45], o["harmonisation_values_status"][:12],
                o["KS"], o["log10_D5"], o["decile_value_harmonised"], ranges(o, "reference_range_harmonised")[:40],
            ]) + " |"
        )
