#
# --- Libraries -------------------------------------------------------------
#
library(dplyr)

#
# --- Configuration -------------------------------------------------------------
#
args <- commandArgs(trailingOnly = TRUE)
summaryTestFile <- args[1]
summaryUnitSourceFile <- args[2]
summaryValuesSourceFile <- args[3]
summaryValuesFile <- args[4]
summaryReferenceFile <- args[5]
summaryOutcomesFile <- args[6]
summaryPosNegFile <- args[7]
outDir <- args[8]

ParallelLogger::clearLoggers()
ParallelLogger::logInfo("Configuration:")
ParallelLogger::logInfo("  summaryTestFile = ", summaryTestFile)
ParallelLogger::logInfo("  summaryUnitSourceFile = ", summaryUnitSourceFile)
ParallelLogger::logInfo("  summaryValuesSourceFile = ", summaryValuesSourceFile)
ParallelLogger::logInfo("  summaryValuesFile = ", summaryValuesFile)
ParallelLogger::logInfo("  summaryReferenceFile = ", summaryReferenceFile)
ParallelLogger::logInfo("  summaryOutcomesFile = ", summaryOutcomesFile)
ParallelLogger::logInfo("  summaryPosNegFile = ", summaryPosNegFile)
ParallelLogger::logInfo("  outDir = ", outDir)

#
# --- Input -------------------------------------------------------------
#
summaryTest <- readr::read_tsv(summaryTestFile, show_col_types = FALSE, na = "")
summaryUnitSource <- readr::read_tsv(summaryUnitSourceFile, show_col_types = FALSE, na = "")
summaryValuesSource <- readr::read_tsv(summaryValuesSourceFile, show_col_types = FALSE, na = "")
summaryValues <- readr::read_tsv(summaryValuesFile, show_col_types = FALSE, na = "")
summaryReference <- readr::read_tsv(summaryReferenceFile, show_col_types = FALSE, na = "")
summaryOutcomes <- readr::read_tsv(summaryOutcomesFile, col_types = readr::cols(TEST_OUTCOME = readr::col_character()), na = "")
summaryPosNeg <- readr::read_tsv(summaryPosNegFile, col_types = readr::cols(POS_NEG = readr::col_character()), na = "")
ParallelLogger::logInfo("Read ", nrow(summaryTest), " rows from ", summaryTestFile)
ParallelLogger::logInfo("Read ", nrow(summaryUnitSource), " rows from ", summaryUnitSourceFile)
ParallelLogger::logInfo("Read ", nrow(summaryValuesSource), " rows from ", summaryValuesSourceFile)
ParallelLogger::logInfo("Read ", nrow(summaryValues), " rows from ", summaryValuesFile)
ParallelLogger::logInfo("Read ", nrow(summaryReference), " rows from ", summaryReferenceFile)
ParallelLogger::logInfo("Read ", nrow(summaryOutcomes), " rows from ", summaryOutcomesFile)
ParallelLogger::logInfo("Read ", nrow(summaryPosNeg), " rows from ", summaryPosNegFile)

#
# --- Action -------------------------------------------------------------
#

# Rounded to 2 decimals and printed without trailing zeros ("30" not "30.00").
# A missing value is "" (never the text "NA").
fmtNum <- function(x) {
  s <- formatC(round(x, 2), format = "f", digits = 2)
  s <- sub("0+$", "", s)
  s <- sub("\\.$", "", s)
  ifelse(is.na(x), "", s)
}

# One row per TEST_NAME/MEASUREMENT_UNIT, n = total records (the denominator every
# percentage below is taken against), n_subjects = its number of subjects.
total <- summaryTest |>
  dplyr::transmute(TEST_NAME, MEASUREMENT_UNIT, n = n_records, n_subjects = as.numeric(n_subjects))

# Drop the upstream's stringified missing test name: records with no test name
# arrive as a TEST_NAME of literally "NA". Case-sensitive, lowercase "na" is a
# real code and must survive.
isMissingTestName <- total$TEST_NAME == "NA" & !is.na(total$TEST_NAME)
if (any(isMissingTestName)) {
  ParallelLogger::logWarn(
    "Dropping ", sum(isMissingTestName), " row(s) whose TEST_NAME is the literal text \"NA\", covering ",
    format(sum(total$n[isMissingTestName]), big.mark = ","), " records"
  )
  total <- total[!isMissingTestName, ]
}

# Widen a long TEST_NAME/MEASUREMENT_UNIT/<labelCol>/n_records table into one row per
# TEST_NAME/MEASUREMENT_UNIT with one column per label. A pair absent from `df` gets no
# row here; the caller's left_join + replace_na(0) turns that into a real 0.
widenSourceCounts <- function(df, labelCol, expectedLabels) {
  wide <- df |>
    dplyr::select(TEST_NAME, MEASUREMENT_UNIT, label = dplyr::all_of(labelCol), n_records) |>
    tidyr::pivot_wider(names_from = label, values_from = n_records, values_fill = 0)
  for (lab in setdiff(expectedLabels, names(wide))) wide[[lab]] <- 0
  wide
}

# unit_source: Source / Extracted (read from the free text) / PrimaryInjection,
# then "na" = n minus every labeled record.
unitSourceWide <- widenSourceCounts(summaryUnitSource, "unit_source", c("Source", "Extracted", "PrimaryInjection"))
unitSource <- total |>
  dplyr::left_join(unitSourceWide, by = c("TEST_NAME", "MEASUREMENT_UNIT")) |>
  dplyr::mutate(dplyr::across(c(Source, Extracted, PrimaryInjection), ~ tidyr::replace_na(.x, 0))) |>
  dplyr::transmute(
    TEST_NAME, MEASUREMENT_UNIT,
    unit_na = n - (Source + Extracted + PrimaryInjection),
    unit_source_extracted_injection_na_p = sprintf(
      "[%s,%s,%s,%s]%%",
      fmtNum(100 * Source / n),
      fmtNum(100 * Extracted / n),
      fmtNum(100 * PrimaryInjection / n),
      fmtNum(100 * unit_na / n)
    )
  )

# value_source: Source / Extracted / QCOut, then "na" = n minus every labeled
# record, i.e. a record with no usable value at all.
valueSourceWide <- widenSourceCounts(summaryValuesSource, "value_source", c("Source", "Extracted", "QCOut"))
valueSource <- total |>
  dplyr::left_join(valueSourceWide, by = c("TEST_NAME", "MEASUREMENT_UNIT")) |>
  dplyr::mutate(dplyr::across(c(Source, Extracted, QCOut), ~ tidyr::replace_na(.x, 0))) |>
  dplyr::transmute(
    TEST_NAME, MEASUREMENT_UNIT,
    value_na = n - (Source + Extracted + QCOut),
    value_missing_p = fmtNum(100 * value_na / n),
    value_source_extracted_qcout_na_p = sprintf(
      "[%s,%s,%s,%s]%%",
      fmtNum(100 * Source / n),
      fmtNum(100 * Extracted / n),
      fmtNum(100 * QCOut / n),
      fmtNum(100 * value_na / n)
    )
  )

# Deciles stay long: one row per pair and decile (0.1 .. 0.9). Pairs with no
# deciles upstream keep one row with an empty decile / decile_value.
valueDeciles <- summaryValues |>
  dplyr::transmute(
    TEST_NAME, MEASUREMENT_UNIT, decile,
    decile_value = decile_MEASUREMENT_VALUE
  )

# reference_range_AF, _AM, _MF, _MM: the reference range of each demographic bin (Adult-Female AF,
# Adult-Male AM, Minor-Female MF, Minor-Male MM), one column per bin, as [low,high] (an unknown bound is
# left empty; each bound is the median of the limits of that side), and reference_range_n_AF, ... the number of
# records the range of the bin comes from (the larger of its low and high side). A pair with no range in a bin gets
# empty columns for it.
binAbbreviation <- c(
  "Adult-Female" = "AF", "Adult-Male" = "AM",
  "Minor-Female" = "MF", "Minor-Male" = "MM"
)
referenceRangeColumns <- c(paste0("reference_range_", binAbbreviation), paste0("reference_range_n_", binAbbreviation))
referenceRange <- summaryReference |>
  dplyr::transmute(
    TEST_NAME, MEASUREMENT_UNIT,
    bin = binAbbreviation[DEMOGRAPHICS_BIN],
    range = paste0("[", fmtNum(REFERENCE_RANGE_LOW_MEDIAN), ",", fmtNum(REFERENCE_RANGE_HIGH_MEDIAN), "]"),
    n = sprintf("%.0f", pmax(n_records_low, n_records_high, na.rm = TRUE))
  ) |>
  tidyr::pivot_wider(names_from = bin, values_from = c(range, n), names_glue = "reference_range_{ifelse(.value == 'n', 'n_', '')}{bin}")
for (column in setdiff(referenceRangeColumns, names(referenceRange))) referenceRange[[column]] <- NA_character_

# test_outcome: one entry per TEST_OUTCOME, <outcome>[n_TEST_OUTCOME], joined with ";", in the order
# N, A, AA, L, LL, H, HH, POS, NEG, IND, I and then any other outcome alphabetically. Pairs with no
# outcome get an empty string.
outcomeOrder <- c("N", "A", "AA", "L", "LL", "H", "HH", "POS", "NEG", "IND", "I")
outcomeOrder <- c(outcomeOrder, sort(setdiff(unique(summaryOutcomes$TEST_OUTCOME), outcomeOrder)))
testOutcome <- summaryOutcomes |>
  dplyr::arrange(TEST_NAME, MEASUREMENT_UNIT, match(TEST_OUTCOME, outcomeOrder)) |>
  dplyr::group_by(TEST_NAME, MEASUREMENT_UNIT) |>
  dplyr::summarise(test_outcome = paste0(TEST_OUTCOME, "[", n_TEST_OUTCOME, "]", collapse = ";"), .groups = "drop")

# test_pos_neg: the same for POS_NEG (summaryPosNeg.tsv: records whose result text reads as positive, negative, above
# or below a limit), <label>[n_POS_NEG] joined with ";", in the order POS, NEG, ABOVE, BELOW and then any other label
# alphabetically. Pairs with none get an empty string.
posNegOrder <- c("POS", "NEG", "ABOVE", "BELOW")
posNegOrder <- c(posNegOrder, sort(setdiff(unique(summaryPosNeg$POS_NEG), posNegOrder)))
testPosNeg <- summaryPosNeg |>
  dplyr::arrange(TEST_NAME, MEASUREMENT_UNIT, match(POS_NEG, posNegOrder)) |>
  dplyr::group_by(TEST_NAME, MEASUREMENT_UNIT) |>
  dplyr::summarise(test_pos_neg = paste0(POS_NEG, "[", n_POS_NEG, "]", collapse = ";"), .groups = "drop")

result <- total |>
  dplyr::left_join(unitSource |> dplyr::select(-unit_na), by = c("TEST_NAME", "MEASUREMENT_UNIT")) |>
  dplyr::left_join(referenceRange, by = c("TEST_NAME", "MEASUREMENT_UNIT")) |>
  dplyr::left_join(testOutcome, by = c("TEST_NAME", "MEASUREMENT_UNIT")) |>
  dplyr::left_join(testPosNeg, by = c("TEST_NAME", "MEASUREMENT_UNIT")) |>
  dplyr::left_join(valueSource |> dplyr::select(-value_na), by = c("TEST_NAME", "MEASUREMENT_UNIT")) |>
  dplyr::left_join(valueDeciles, by = c("TEST_NAME", "MEASUREMENT_UNIT")) |>
  dplyr::arrange(TEST_NAME, MEASUREMENT_UNIT, decile) |>
  dplyr::select(
    TEST_NAME, MEASUREMENT_UNIT, n, n_subjects,
    unit_source_extracted_injection_na_p,
    dplyr::all_of(referenceRangeColumns),
    test_outcome,
    test_pos_neg,
    value_missing_p,
    value_source_extracted_qcout_na_p,
    decile, decile_value
  )

ParallelLogger::logInfo(dplyr::n_distinct(result$TEST_NAME, result$MEASUREMENT_UNIT), " TEST_NAME/MEASUREMENT_UNIT pairs")
ParallelLogger::logInfo(sum(!is.na(result$decile)), " decile rows")

#
# --- Output -------------------------------------------------------------
#
outFile <- file.path(outDir, "kantaAgregatedTable.tsv")
readr::write_tsv(result, outFile, na = "")
ParallelLogger::logInfo("Wrote ", nrow(result), " rows to ", outFile)
