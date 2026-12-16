#!/usr/bin/env bash
set -euo pipefail

#
# --- Arguments -------------------------------------------------------------
#
if [[ $# -lt 1 ]]; then
  echo "Usage: $0 <PATH_TO_DATA_FOLDER> --env <ENV_NAME> [--block-dir <BLOCK_FOLDER>]" >&2
  exit 1
fi

DATA_DIR="$1"
shift

ENV_NAME=""
BLOCK_DIR=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --env)
      ENV_NAME="$2"
      shift 2
      ;;
    --block-dir)
      BLOCK_DIR="$2"
      shift 2
      ;;
    *)
      echo "Unknown argument: $1" >&2
      exit 1
      ;;
  esac
done

STEP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# The folder with settings.yaml, the codes file and the step outputs (e.g. an eval run under evals/)
BLOCK_DIR="${BLOCK_DIR:-$DATA_DIR/Batch_AgentMapping}"
OUTDIR="$BLOCK_DIR/3_FindConceptId"
mkdir -p "$OUTDIR"

exec > >(tee "$OUTDIR/log.txt") 2>&1

#
# --- Configuration -------------------------------------------------------------
#
if [[ -n "$ENV_NAME" ]]; then
  ENV_FILE="$STEP_DIR/../../../ENVIRONMENTS/$ENV_NAME.env"
  if [[ -f "$ENV_FILE" ]]; then
    set -a
    source "$ENV_FILE"
    set +a
  else
    echo "Warning: environment file not found: $ENV_FILE" >&2
  fi
fi

#
# --- Input -------------------------------------------------------------
#
SETTINGS_FILE="$BLOCK_DIR/settings.yaml"
INPUT_FILE="$BLOCK_DIR/2_GuessLoincName/codesWithLoincNames.tsv"
TARGET_TABLE_FILE="$DATA_DIR/3_Target/4_BuildTargetTable/targetTable.tsv"
SHARED_SCRIPTS_DIR="$STEP_DIR/../scripts"

for f in "$SETTINGS_FILE" "$INPUT_FILE" "$TARGET_TABLE_FILE"; do
  if [[ ! -f "$f" ]]; then
    echo "Missing input file: $f" >&2
    exit 1
  fi
done
if grep -Eq '^[[:space:]]*provider:[[:space:]]*claude_code' "$SETTINGS_FILE" && ! command -v claude >/dev/null 2>&1; then
  echo "settings.yaml uses provider claude_code, but the claude CLI is not on PATH" >&2
  exit 1
fi
if ! command -v Rscript >/dev/null 2>&1; then
  echo "Rscript not found on PATH" >&2
  exit 1
fi

#
# --- Action -------------------------------------------------------------
#
Rscript "$STEP_DIR/scripts/findConceptIds.R" \
  "$SETTINGS_FILE" "$INPUT_FILE" "$TARGET_TABLE_FILE" "$OUTDIR" "$STEP_DIR/scripts" "$SHARED_SCRIPTS_DIR"

#
# --- Output -------------------------------------------------------------
#
echo "Wrote $OUTDIR/codesWithConceptIds.tsv"
echo "Wrote $OUTDIR/hecateCandidates.tsv"
echo "Wrote $OUTDIR/reflections.md"
