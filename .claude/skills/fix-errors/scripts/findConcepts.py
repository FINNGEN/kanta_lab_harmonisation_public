#
# Evidence (steps 2 and 3 of the fix-errors skill): candidate concepts in targetTable.tsv (what can be mapped),
# by words of the concept name or component, the property and the system, with their Groups, target unit and how
# many APPROVED pairs (and records) already use them. Search with Hecate (hecate.py) when nothing fits here.
#
# Usage: python3 .claude/skills/fix-errors/scripts/findConcepts.py <word> [...] [--property P] [--system S]
#                                                                  [--scale Qn] [--limit N]
#
# Every word must be in concept_name or has_component (case insensitive); --property, --system and --scale
# match a part of has_property, has_system and has_scale_type. The concepts used by approved pairs come first.
#

#
# --- Imports -------------------------------------------------------------
#
import argparse
import collections

from _common import EVALUATED_FILE, TARGET_FILE, number, readTable

#
# --- Configuration -------------------------------------------------------------
#
parser = argparse.ArgumentParser()
parser.add_argument("words", nargs="+")
parser.add_argument("--property", default="")
parser.add_argument("--system", default="")
parser.add_argument("--scale", default="")
parser.add_argument("--limit", type=int, default=40)
args = parser.parse_args()
words = [w.lower() for w in args.words]
print(f"Configuration: words = {words}, property = {args.property}, system = {args.system}, scale = {args.scale}")

#
# --- Input -------------------------------------------------------------
#
target = readTable(TARGET_FILE)
evaluated = readTable(EVALUATED_FILE)

#
# --- Action -------------------------------------------------------------
#
used = collections.defaultdict(lambda: [0, 0.0])
for r in evaluated:
    if r["mapping_status"] == "APPROVED":
        used[r["concept_id"]][0] += 1
        used[r["concept_id"]][1] += number(r["n"])


def fits(r: dict) -> bool:
    text = f'{r["concept_name"]} {r["has_component"]}'.lower()
    return (
        all(w in text for w in words)
        and args.property.lower() in r["has_property"].lower()
        and args.system.lower() in r["has_system"].lower()
        and args.scale.lower() in r["has_scale_type"].lower()
    )


concepts = {}
for r in target:
    if fits(r):
        c = concepts.setdefault(r["concept_id"], dict(r, groups=[]))
        if r["group_concept_id"]:
            c["groups"].append(f'{r["group_concept_id"]} ({r["group_source"]})')
found = sorted(concepts.values(), key=lambda c: (-used[c["concept_id"]][1], c["concept_name"]))

#
# --- Output -------------------------------------------------------------
#
print(f"\n## Concepts ({len(found)}, showing {min(len(found), args.limit)})\n")
print("| concept_id | code | vocabulary | concept_name | property | system | scale | method | target unit (source) | Groups | approved pairs (records) |")
print("|" + "---|" * 11)
for c in found[: args.limit]:
    pairs, records = used[c["concept_id"]]
    print(
        f'| {c["concept_id"]} | {c["concept_code"]} | {c["vocabulary_id"]} | {c["concept_name"][:70]} | '
        f'{c["has_property"]} | {c["has_system"]} | {c["has_scale_type"]} | {c["has_method"]} | '
        f'{c["harmonised_unit"]} ({c["harmonised_unit_source"]}) | {"; ".join(c["groups"])} | '
        f'{pairs} ({int(records):,}) |'
    )
