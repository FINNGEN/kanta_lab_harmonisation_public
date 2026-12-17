#!/usr/bin/env bash
set -euo pipefail

#
# --- Arguments -------------------------------------------------------------
#
# One eval run: writes runs/<iteration>/<run>/settings.yaml from settingsTemplate.yaml, runs the three steps of
# Batch_AgentMapping on it (--block-dir), records the time of each step in timing.json, and grades the run.
#
# Usage: runEval.sh <PATH_TO_DATA_FOLDER> <SET_ID> <ITERATION> <RUN_NAME> --provider <PROVIDER> --model <MODEL>
#          [--workers <N>] [--n-groups <N>] [--group-size <N>] [--max-rows <N>] [--location <LOCATION>] [--env <ENV_NAME>]
#   --workers: LLM calls in parallel (default 4); --n-groups: send only N groups, evenly spaced (default all);
#   --group-size: at most N TEST_NAMEs per group (default 60); --max-rows: at most N pairs per group (default 150);
#   --location: the Vertex location (default GOOGLE_CLOUD_LOCATION of --env; global for the models served only there)
#   e.g. runEval.sh DATA mapped-1 iteration-1 sonnet --provider claude_code --model sonnet --env build
if [[ $# -lt 4 ]]; then
  echo "Usage: $0 <PATH_TO_DATA_FOLDER> <SET_ID> <ITERATION> <RUN_NAME> --provider <PROVIDER> --model <MODEL> [--workers <N>] [--n-groups <N>] [--group-size <N>] [--max-rows <N>] [--location <LOCATION>] [--env <ENV_NAME>]" >&2
  exit 1
fi
DATA_DIR="$1"; SET_ID="$2"; ITERATION="$3"; RUN_NAME="$4"
shift 4

PROVIDER=""; MODEL=""; ENV_NAME=""; WORKERS=4; N_GROUPS="~"; GROUP_SIZE=60; MAX_ROWS=150; LOCATION="~"
while [[ $# -gt 0 ]]; do
  case "$1" in
    --provider) PROVIDER="$2"; shift 2 ;;
    --model) MODEL="$2"; shift 2 ;;
    --env) ENV_NAME="$2"; shift 2 ;;
    --workers) WORKERS="$2"; shift 2 ;;
    --n-groups) N_GROUPS="$2"; shift 2 ;;
    --group-size) GROUP_SIZE="$2"; shift 2 ;;
    --max-rows) MAX_ROWS="$2"; shift 2 ;;
    --location) LOCATION="$2"; shift 2 ;;
    *) echo "Unknown argument: $1" >&2; exit 1 ;;
  esac
done
if [[ -z "$PROVIDER" || -z "$MODEL" ]]; then
  echo "--provider and --model are required" >&2
  exit 1
fi

EVALS_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BLOCK_SCRIPTS_DIR="$(cd "$EVALS_DIR/.." && pwd)"
RUN_DIR="$EVALS_DIR/runs/$ITERATION/$RUN_NAME"
SET_FILE="$EVALS_DIR/sets/$SET_ID/codesToMap.tsv"
TARGET_TABLE_FILE="$DATA_DIR/3_Target/4_BuildTargetTable/targetTable.tsv"

#
# --- Input -------------------------------------------------------------
#
for f in "$SET_FILE" "$TARGET_TABLE_FILE" "$EVALS_DIR/settingsTemplate.yaml"; do
  if [[ ! -f "$f" ]]; then
    echo "Missing input file: $f (make the set with makeEvalSet.R)" >&2
    exit 1
  fi
done

#
# --- Action -------------------------------------------------------------
#
mkdir -p "$RUN_DIR"
sed -e "s#{set}#$SET_ID#" -e "s#{provider}#$PROVIDER#" -e "s#{model}#$MODEL#" -e "s#{workers}#$WORKERS#" -e "s#{n_groups}#$N_GROUPS#" -e "s#{group_size}#$GROUP_SIZE#" -e "s#{max_rows}#$MAX_ROWS#" -e "s#{location}#$LOCATION#" \
  "$EVALS_DIR/settingsTemplate.yaml" > "$RUN_DIR/settings.yaml"

ENV_ARGS=()
if [[ -n "$ENV_NAME" ]]; then ENV_ARGS=(--env "$ENV_NAME"); fi

TIMING="{"
for STEP in 1_GroupCodes 2_GuessLoincName 3_FindConceptId; do
  START=$(date +%s)
  echo "Running $STEP"
  "$BLOCK_SCRIPTS_DIR/$STEP/run.sh" "$DATA_DIR" "${ENV_ARGS[@]+"${ENV_ARGS[@]}"}" --block-dir "$RUN_DIR" > /dev/null
  SECONDS_TAKEN=$(( $(date +%s) - START ))
  echo "  $STEP took ${SECONDS_TAKEN}s (log: $RUN_DIR/$STEP/log.txt)"
  TIMING="$TIMING\"${STEP}_seconds\": $SECONDS_TAKEN, "
done
TIMING="${TIMING%, }}"
echo "$TIMING" > "$RUN_DIR/timing.json"

Rscript "$EVALS_DIR/scripts/grade.R" "$RUN_DIR" "$TARGET_TABLE_FILE"

#
# --- Output -------------------------------------------------------------
#
echo "Wrote $RUN_DIR/grading.tsv, grading.json, review.md"
echo "Next: Rscript $EVALS_DIR/scripts/aggregate.R $EVALS_DIR/runs/$ITERATION"
