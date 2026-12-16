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
OUTDIR="$BLOCK_DIR/1_GroupCodes"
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
KANTA_FILE="$DATA_DIR/1_Input/1_BuildKantaAgregatedTable/kantaAgregatedTable.tsv"
UNIT_FIX_FILE="$DATA_DIR/2_Harmonisation/unitFix.tsv"
SOURCE_LABELING_DIR="$DATA_DIR/Batch_AgentMapping/0_SourceLabelingData"

for f in "$SETTINGS_FILE" "$KANTA_FILE" "$UNIT_FIX_FILE" "$SOURCE_LABELING_DIR/lab_codes_kodistopalvely.tsv" \
  "$SOURCE_LABELING_DIR/code_prefixes.tsv" "$SOURCE_LABELING_DIR/code_suffixes.tsv"; do
  if [[ ! -f "$f" ]]; then
    echo "Missing input file: $f" >&2
    exit 1
  fi
done
if ! command -v Rscript >/dev/null 2>&1; then
  echo "Rscript not found on PATH" >&2
  exit 1
fi

#
# --- Action -------------------------------------------------------------
#
Rscript "$STEP_DIR/scripts/groupCodes.R" \
  "$SETTINGS_FILE" "$KANTA_FILE" "$UNIT_FIX_FILE" "$SOURCE_LABELING_DIR" "$OUTDIR"

#
# --- Output -------------------------------------------------------------
#
echo "Wrote $OUTDIR/codesGrouped.tsv"
