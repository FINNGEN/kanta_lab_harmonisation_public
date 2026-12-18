#!/usr/bin/env bash
set -euo pipefail

#
# --- Arguments -------------------------------------------------------------
#
if [[ $# -lt 1 ]]; then
  echo "Usage: $0 <PATH_TO_DATA_FOLDER> --env <ENV_NAME>" >&2
  exit 1
fi

DATA_DIR="$1"
shift

ENV_NAME=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --env)
      ENV_NAME="$2"
      shift 2
      ;;
    *)
      echo "Unknown argument: $1" >&2
      exit 1
      ;;
  esac
done

STEP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OUTDIR="$DATA_DIR/1_Input/1_BuildKantaAgregatedTable"
mkdir -p "$OUTDIR"

exec > >(tee "$OUTDIR/kantaAgregatedTable.log.txt") 2>&1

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
SOURCE_DIR="$DATA_DIR/1_Input/0_KantaAgregatedData"
SUMMARY_TEST_FILE="$SOURCE_DIR/summaryTest.tsv"
SUMMARY_UNIT_SOURCE_FILE="$SOURCE_DIR/summaryUnitSource.tsv"
SUMMARY_VALUES_SOURCE_FILE="$SOURCE_DIR/summaryValuesSource.tsv"
SUMMARY_VALUES_FILE="$SOURCE_DIR/summaryValues.tsv"
SUMMARY_REFERENCE_FILE="$SOURCE_DIR/summaryReference.tsv"
SUMMARY_OUTCOMES_FILE="$SOURCE_DIR/summaryOutcomes.tsv"
SUMMARY_POS_NEG_FILE="$SOURCE_DIR/summaryPosNeg.tsv"
SETTINGS_FILE="$DATA_DIR/settings.yaml"

for f in "$SUMMARY_TEST_FILE" "$SUMMARY_UNIT_SOURCE_FILE" "$SUMMARY_VALUES_SOURCE_FILE" "$SUMMARY_VALUES_FILE" "$SUMMARY_REFERENCE_FILE" "$SUMMARY_OUTCOMES_FILE" "$SUMMARY_POS_NEG_FILE" "$SETTINGS_FILE"; do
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
# The input tables are validated first; the step stops if a test is an ERROR.
Rscript "$STEP_DIR/scripts/validateKantaAgregatedData.R" \
  "$SUMMARY_TEST_FILE" "$SUMMARY_UNIT_SOURCE_FILE" "$SUMMARY_VALUES_SOURCE_FILE" "$SUMMARY_VALUES_FILE" "$SUMMARY_REFERENCE_FILE" \
  "$SUMMARY_OUTCOMES_FILE" "$SUMMARY_POS_NEG_FILE" "$SETTINGS_FILE" "$OUTDIR"

Rscript "$STEP_DIR/scripts/buildKantaAgregatedTable.R" \
  "$SUMMARY_TEST_FILE" "$SUMMARY_UNIT_SOURCE_FILE" "$SUMMARY_VALUES_SOURCE_FILE" "$SUMMARY_VALUES_FILE" "$SUMMARY_REFERENCE_FILE" \
  "$SUMMARY_OUTCOMES_FILE" "$SUMMARY_POS_NEG_FILE" "$OUTDIR"

Rscript "$STEP_DIR/scripts/summariseKantaAgregatedTable.R" "$OUTDIR/kantaAgregatedTable.tsv" "$OUTDIR"

#
# --- Output -------------------------------------------------------------
#
echo "Wrote $OUTDIR/kantaAgregatedTable.validation.md"
echo "Wrote $OUTDIR/kantaAgregatedTable.tsv"
echo "Wrote $OUTDIR/kantaAgregatedTable.summary.md"
