#
# --- Libraries -------------------------------------------------------------
#
library(dplyr)

#
# --- Configuration -------------------------------------------------------------
#
args <- commandArgs(trailingOnly = TRUE)
harmonisedFile <- args[1]
settingsFile <- args[2]
outDir <- args[3]

# A pair is only tested when its reference is made of at least this many other pairs.
minReferencePairs <- 2
# A pair with fewer non-missing values than this counts as having no values: it is neither tested
# nor part of a reference. n_records_no_value_threshold and n_subjects_no_value_threshold of DATA/settings.yaml.
# The settings of the repo (DATA/settings.yaml), one section per block or step.
readSetting <- function(settingsFile, section, key) {
  value <- yaml::read_yaml(settingsFile)[[section]][[key]]
  if (!is.numeric(value) || length(value) != 1) stop(section, ": ", key, " is missing or not a number in ", settingsFile)
  value
}
minValues <- readSetting(settingsFile, "1_Input", "n_records_no_value_threshold")
minSubjects <- readSetting(settingsFile, "1_Input", "n_subjects_no_value_threshold")
# KS thresholds of harmonisation_values_status: AGREE under ksAgree, WARNING up to ksDisagree,
# DISAGREE above.
ksAgree <- readSetting(settingsFile, "5_EvaluateHarmonisedData", "ks_agree_threshold")
ksDisagree <- readSetting(settingsFile, "5_EvaluateHarmonisedData", "ks_disagree_threshold")
# The shift of the median: a KS WARNING when |log10_D5| is at least this (see 3).
log10D5Warning <- readSetting(settingsFile, "5_EvaluateHarmonisedData", "log10_d5_warning_threshold")
# The range test (see 2b): margin, pass share, and the records with a range it needs.
rangeMargin <- readSetting(settingsFile, "5_EvaluateHarmonisedData", "range_match_margin")
rangePass <- readSetting(settingsFile, "5_EvaluateHarmonisedData", "range_match_pass")
rangeMinRecords <- readSetting(settingsFile, "5_EvaluateHarmonisedData", "range_min_records")
rangeMinCoverage <- readSetting(settingsFile, "5_EvaluateHarmonisedData", "range_min_coverage")

pathToEvaluatedTSV <- file.path(outDir, "evaluatedHarmonisedKantaAgregatedTable.tsv")
pathToKsWarningTSV <- file.path(outDir, "ks_test_warning.tsv")
pathToRangeWarningTSV <- file.path(outDir, "range_test_warning.tsv")
pairKey <- c("TEST_NAME", "MEASUREMENT_UNIT")

ParallelLogger::clearLoggers()
ParallelLogger::logInfo("Configuration:")
ParallelLogger::logInfo("  harmonisedFile = ", harmonisedFile)
ParallelLogger::logInfo("  outDir = ", outDir)
ParallelLogger::logInfo("  settingsFile = ", settingsFile, " (n_records_no_value_threshold = ", minValues, ", n_subjects_no_value_threshold = ", minSubjects, ")")
ParallelLogger::logInfo("  minReferencePairs = ", minReferencePairs)

#
# --- Input -------------------------------------------------------------
#
harmonised <- readr::read_tsv(
  harmonisedFile,
  col_types = readr::cols(
    TEST_NAME = readr::col_character(),
    MEASUREMENT_UNIT = readr::col_character(),
    UNIT = readr::col_character(),
    n = readr::col_double(),
    n_subjects = readr::col_double(),
    unit_source_extracted_injection_na_p = readr::col_character(),
    reference_range_AF = readr::col_character(),
    reference_range_AM = readr::col_character(),
    reference_range_MF = readr::col_character(),
    reference_range_MM = readr::col_character(),
    reference_range_n_AF = readr::col_double(),
    reference_range_n_AM = readr::col_double(),
    reference_range_n_MF = readr::col_double(),
    reference_range_n_MM = readr::col_double(),
    test_outcome = readr::col_character(),
    test_pos_neg = readr::col_character(),
    value_missing_p = readr::col_double(),
    value_source_extracted_qcout_na_p = readr::col_character(),
    decile = readr::col_double(),
    decile_value = readr::col_double(),
    decile_value_harmonised = readr::col_double(),
    reference_range_harmonised_AF = readr::col_character(),
    reference_range_harmonised_AM = readr::col_character(),
    reference_range_harmonised_MF = readr::col_character(),
    reference_range_harmonised_MM = readr::col_character(),
    unit_fix_reasoning = readr::col_character(),
    concept_id = readr::col_integer(),
    ignore_undecided_reason = readr::col_character(),
    mapping_status = readr::col_character(),
    concept_code = readr::col_character(),
    concept_name = readr::col_character(),
    vocabulary_id = readr::col_character(),
    is_panel = readr::col_logical(),
    has_component = readr::col_character(),
    has_property = readr::col_character(),
    group_concept_id = readr::col_character(),
    group_concept_code = readr::col_character(),
    group_concept_name = readr::col_character(),
    target_unit = readr::col_character(),
    target_unit_source = readr::col_character(),
    HARMONISED_UNIT = readr::col_character(),
    CONVERSION = readr::col_character(),
    mapping_warning_messages = readr::col_character()
  ),
  na = ""
)
ParallelLogger::logInfo("Read ", nrow(harmonised), " rows from ", harmonisedFile)

#
# --- Action -------------------------------------------------------------
#

# 1. One row per pair: the columns that do not change with the decile, and the
#    deciles of decile_value and decile_value_harmonised as a matrix (pair x decile 1..9).
pairs <- harmonised |>
  dplyr::select(-decile, -decile_value, -decile_value_harmonised) |>
  dplyr::distinct()
stopifnot(!anyDuplicated(pairs[pairKey]))

decileMatrix <- function(valueColumn) {
  wide <- harmonised |>
    dplyr::filter(!is.na(decile)) |>
    dplyr::transmute(
      dplyr::across(dplyr::all_of(pairKey)),
      d = paste0("d", round(decile * 10)),
      value = .data[[valueColumn]]
    ) |>
    tidyr::pivot_wider(names_from = d, values_from = value)
  for (d in setdiff(paste0("d", 1:9), names(wide))) wide[[d]] <- NA_real_
  joined <- dplyr::left_join(pairs[pairKey], wide, by = pairKey)
  as.matrix(joined[paste0("d", 1:9)])
}
deciles <- decileMatrix("decile_value")
decilesHarmonised <- decileMatrix("decile_value_harmonised")

# The harmonised reference range of each pair and demographic bin, as two matrices (pair x bin) of
# the low and the high bound; missing when the pair has no range in the bin or the bound is unknown.
bins <- c("AF", "AM", "MF", "MM")
rangeBound <- function(position) {
  sapply(bins, function(bin) {
    bounds <- stringr::str_match(pairs[[paste0("reference_range_harmonised_", bin)]], "^\\[([^,]*),([^\\]]*)\\]$")
    suppressWarnings(as.numeric(bounds[, position + 1]))
  })
}
rangeLow <- rangeBound(1)
rangeHigh <- rangeBound(2)
rangeN <- sapply(bins, function(bin) pairs[[paste0("reference_range_n_", bin)]])

# 2. The reference of a pair is the LOINC Group of its concept: all the MAPPED pairs in
#    the Group. A concept can be in several Groups, the most specific first (the order of
#    group_concept_id): the first one that has at least minReferencePairs OTHER mapped
#    pairs gives the reference. If the concept is in no LOINC Group, the reference is the
#    concept: all the MAPPED pairs with the same concept_id. Only the pairs with the same
#    HARMONISED_UNIT as the tested pair count, as the values of other units are not on the
#    same scale. The pair itself is never part of its reference. A pair counts when its mapping_status is MAPPED (not
#    ERROR, NOT-MAPPED, UNDECIDED or IGNORE). The reference deciles are, for each decile, the median
#    of the harmonised deciles of those pairs, each weighted by sqrt(n values), so a very
#    large pair does not take over. A pair with no HARMONISED_UNIT (a qualitative concept, a
#    panel, or a concept with no target unit) is neither tested nor part of a reference. Only
#    the MAPPED pairs are tested (MISSING, NOT-MAPPED, ERROR, UNDECIDED and IGNORE pairs are not).
#    A pair that DISAGREEs (KS over ksDisagree) is left out of the references of the others, unless its
#    row in ks_test_warning.tsv has `ignore` TRUE (see 3b).
nValues <- pairs$n * (1 - dplyr::coalesce(pairs$value_missing_p, 0) / 100)
hasDeciles <- complete.cases(decilesHarmonised) & nValues >= minValues & dplyr::coalesce(pairs$n_subjects, 0) >= minSubjects
isMapped <- pairs$mapping_status %in% "MAPPED"
hasUnit <- !is.na(pairs$HARMONISED_UNIT)
canBeReference <- hasDeciles & isMapped & hasUnit

referenceKeysOfPair <- purrr::map2(pairs$group_concept_id, pairs$concept_id, function(groups, conceptId) {
  if (!is.na(groups)) {
    paste0("group:", strsplit(groups, ";", fixed = TRUE)[[1]])
  } else if (!is.na(conceptId) && conceptId > 0) {
    paste0("concept:", conceptId)
  } else {
    character(0)
  }
})

weightedMedian <- function(x, w) {
  o <- order(x)
  x <- x[o]
  cumulative <- cumsum(w[o])
  x[which(cumulative >= cumulative[length(cumulative)] / 2)[1]]
}

# 2b. The range test: does each harmonised reference range of the pair sit on the reference range of the
#     same demographic bin of its reference (reference_range_group_<bin>, see the loop below)? A bound at
#     or below 0 is unknown, and a range of the pair is dropped when its low is not under its high. A bin
#     is compared on its high bound when the pair and the reference both know it, otherwise on its low
#     bound when both know it (the low limits are less reliable: means pulled toward 0 upstream), and not
#     compared when neither bound is known on both sides. It matches when the bounds are within a factor
#     rangeMargin. range_match is the share of the records of the compared bins (reference_range_n_<bin>)
#     that are in a matching bin. It is only computed when the compared bins hold at least rangeMinRecords
#     records and at least rangeMinCoverage of the pair's records.
positiveOrNa <- function(x) ifelse(is.finite(x) & x > 0, x, NA_real_)
rangeTest <- function(i, groupLow, groupHigh) {
  tolerance <- log10(rangeMargin)
  matched <- 0
  compared <- 0
  for (bin in bins) {
    low <- positiveOrNa(rangeLow[i, bin])
    high <- positiveOrNa(rangeHigh[i, bin])
    n <- rangeN[i, bin]
    if (is.na(n) || n <= 0 || (is.na(low) && is.na(high)) || (!is.na(low) && !is.na(high) && low >= high)) next
    gLow <- positiveOrNa(groupLow[bin])
    gHigh <- positiveOrNa(groupHigh[bin])
    distance <- if (!is.na(high) && !is.na(gHigh)) {
      abs(log10(high / gHigh))
    } else if (!is.na(low) && !is.na(gLow)) {
      abs(log10(low / gLow))
    } else {
      NA_real_
    }
    if (is.na(distance)) next
    compared <- compared + n
    if (distance <= tolerance) matched <- matched + n
  }
  if (compared < rangeMinRecords || compared / pairs$n[i] < rangeMinCoverage) return(c(NA_real_, compared))
  c(matched / compared, compared)
}

# 3. KS between the deciles of the pair and the reference. Each set of deciles is a step CDF
#    (the CDF at a value is the highest decile level at or below it, 0 below the lowest decile).
#    KS is the largest gap between the two CDFs over the decile values of both. The p-value is
#    the asymptotic one, with n values of the pair and of the reference (sum of the pairs).
decileLevels <- 1:9 / 10
ksTest <- function(deciles1, deciles2, n1, n2) {
  v1 <- sort(deciles1)
  v2 <- sort(deciles2)
  x <- sort(unique(c(v1, v2)))
  F1 <- c(0, decileLevels)[findInterval(x, v1) + 1]
  F2 <- c(0, decileLevels)[findInterval(x, v2) + 1]
  D <- max(abs(F1 - F2))
  lambda <- sqrt(n1 * n2 / (n1 + n2)) * D
  pValue <- if (D == 0) 1 else 2 * sum((-1)^(1:100 - 1) * exp(-2 * (1:100)^2 * lambda^2))
  c(KS = D, pValue = max(min(pValue, 1), 0))
}

testable <- which(hasDeciles & hasUnit & isMapped & lengths(referenceKeysOfPair) > 0)

# Tests every testable pair against the references made of the pairs in isReference; returns the results.
runTests <- function(isReference) {
  referenceIndex <- which(isReference)
  referenceByKey <- split(
    rep(referenceIndex, lengths(referenceKeysOfPair[referenceIndex])),
    unlist(referenceKeysOfPair[referenceIndex])
  )
  ks <- rep(NA_real_, nrow(pairs))
  pValue <- rep(NA_real_, nrow(pairs))
  log10D5 <- rep(NA_real_, nrow(pairs))
  shiftTested <- rep(FALSE, nrow(pairs))
  referenceGroup <- rep(NA_character_, nrow(pairs))
  referenceType <- rep(NA_character_, nrow(pairs))
  referenceDeciles <- matrix(NA_real_, nrow(pairs), 9)
  nReferencePairs <- rep(NA_integer_, nrow(pairs))
  rangeMatch <- rep(NA_real_, nrow(pairs))
  rangeRecords <- rep(NA_real_, nrow(pairs))
  referenceLow <- matrix(NA_real_, nrow(pairs), length(bins), dimnames = list(NULL, bins))
  referenceHigh <- referenceLow
  nReferenceRangePairs <- matrix(NA_integer_, nrow(pairs), length(bins), dimnames = list(NULL, bins))

  for (i in testable) {
    for (key in referenceKeysOfPair[[i]]) {
      others <- setdiff(referenceByKey[[key]], i)
      others <- others[pairs$HARMONISED_UNIT[others] %in% pairs$HARMONISED_UNIT[i]]
      if (length(others) < minReferencePairs) next
      weights <- sqrt(nValues[others])
      referenceDeciles[i, ] <- apply(decilesHarmonised[others, , drop = FALSE], 2, weightedMedian, w = weights)
      result <- ksTest(decilesHarmonised[i, ], referenceDeciles[i, ], nValues[i], sum(nValues[others]))
      ks[i] <- result[["KS"]]
      pValue[i] <- result[["pValue"]]
      if (decilesHarmonised[i, 5] > 0 && referenceDeciles[i, 5] > 0) {
        log10D5[i] <- log10(decilesHarmonised[i, 5] / referenceDeciles[i, 5])
      }
      # The shift of the median is only judged when both distributions are above 0 (decile 1 > 0): near
      # or below 0 (e.g. base excess) the ratio of the medians means nothing.
      shiftTested[i] <- decilesHarmonised[i, 1] > 0 && referenceDeciles[i, 1] > 0
      isGroup <- startsWith(key, "group:")
      referenceType[i] <- if (isGroup) "LOINC Group" else "concept_id"
      referenceGroup[i] <- if (isGroup) sub("^group:", "", key) else NA_character_
      nReferencePairs[i] <- length(others)
      # The reference range of each bin: the weighted median (same weights) of each bound over the pairs
      # of the reference that have a range in the bin, and how many they are.
      for (bin in bins) {
        withRange <- others[!is.na(rangeLow[others, bin]) | !is.na(rangeHigh[others, bin])]
        nReferenceRangePairs[i, bin] <- length(withRange)
        for (bound in c("low", "high")) {
          values <- if (bound == "low") rangeLow[withRange, bin] else rangeHigh[withRange, bin]
          known <- !is.na(values)
          if (!any(known)) next
          boundMedian <- weightedMedian(values[known], sqrt(nValues[withRange][known]))
          if (bound == "low") referenceLow[i, bin] <- boundMedian else referenceHigh[i, bin] <- boundMedian
        }
      }
      rangeResult <- rangeTest(i, referenceLow[i, ], referenceHigh[i, ])
      rangeMatch[i] <- rangeResult[1]
      rangeRecords[i] <- rangeResult[2]
      break
    }
  }
  list(
    ks = ks, pValue = pValue, log10D5 = log10D5, shiftTested = shiftTested, referenceGroup = referenceGroup, referenceType = referenceType,
    referenceDeciles = referenceDeciles, nReferencePairs = nReferencePairs, rangeMatch = rangeMatch,
    rangeRecords = rangeRecords, referenceLow = referenceLow, referenceHigh = referenceHigh,
    nReferenceRangePairs = nReferenceRangePairs
  )
}

# 3b. The pairs that DISAGREE are left out of the references and every pair is tested again, until the
#     pairs left out no longer change (at most maxReferencePasses passes). A pair left out is still tested
#     (against the others), so it can come back when it no longer DISAGREEs. A DISAGREE accepted in
#     ks_test_warning.tsv (`ignore` TRUE) stays in the references.
maxReferencePasses <- 5
ksIgnoredDisagree <- rep(FALSE, nrow(pairs))
if (file.exists(pathToKsWarningTSV)) {
  ignoredKs <- readr::read_tsv(
    pathToKsWarningTSV,
    col_types = readr::cols(.default = readr::col_character(), ignore = readr::col_logical()), na = ""
  ) |>
    dplyr::filter(harmonisation_values_status == "DISAGREE", ignore %in% TRUE)
  ksIgnoredDisagree <- paste(pairs$TEST_NAME, pairs$MEASUREMENT_UNIT) %in% paste(ignoredKs$TEST_NAME, ignoredKs$MEASUREMENT_UNIT)
}
leftOut <- rep(FALSE, nrow(pairs))
for (pass in seq_len(maxReferencePasses)) {
  isReference <- canBeReference & !leftOut
  results <- runTests(isReference)
  disagrees <- !is.na(results$ks) & results$ks > ksDisagree & !ksIgnoredDisagree
  ParallelLogger::logInfo("Reference pass ", pass, ": ", sum(leftOut), " pairs left out, ", sum(disagrees), " DISAGREE")
  if (identical(disagrees, leftOut)) break
  if (pass == maxReferencePasses) {
    ParallelLogger::logWarn("The pairs left out of the references did not settle after ", maxReferencePasses, " passes")
    break
  }
  leftOut <- disagrees
}
# The results of the last pass: ks, pValue, log10D5, shiftTested, referenceGroup, referenceType, referenceDeciles,
# nReferencePairs, rangeMatch, rangeRecords, referenceLow, referenceHigh, nReferenceRangePairs.
list2env(results, environment())
ParallelLogger::logInfo(
  sum(leftOut), " DISAGREE pairs left out of the references: ",
  paste0(pairs$TEST_NAME[leftOut], "[", dplyr::coalesce(pairs$MEASUREMENT_UNIT[leftOut], ""), "]", collapse = ", ")
)

ParallelLogger::logInfo(
  nrow(pairs), " TEST_NAME + MEASUREMENT_UNIT pairs, ", sum(hasDeciles), " with harmonised deciles, ",
  sum(isReference), " mapped reference pairs"
)
ParallelLogger::logInfo(
  sum(!is.na(ks)), " pairs tested, ", sum(hasDeciles) - sum(!is.na(ks)),
  " with harmonised deciles not tested (not MAPPED, no HARMONISED_UNIT, or no LOINC Group or concept with at least ",
  minReferencePairs, " other mapped pairs)"
)
ParallelLogger::logInfo(
  sum(referenceType %in% "LOINC Group"), " pairs with the LOINC Group as reference, ",
  sum(referenceType %in% "concept_id"), " with the concept_id (the concept is in no LOINC Group)"
)

ParallelLogger::logInfo(
  sum(rowSums(nReferenceRangePairs, na.rm = TRUE) > 0), " tested pairs with a reference range in their reference"
)
ParallelLogger::logInfo(
  sum(!is.na(rangeMatch)), " pairs with a range test, ", sum(rangeMatch >= rangePass, na.rm = TRUE),
  " pass (range_match >= ", rangePass, "), ", sum(rangeMatch < rangePass, na.rm = TRUE), " fail"
)

# 4. The deciles as text, e.g. [ 1.08, 1.11, 1.13, 1.14, 1.16, 1.17, 1.19, 1.2, 1.23 ] (3
#    significant digits); empty when the pair has no complete deciles.
decilesToString <- function(m) {
  apply(m, 1, function(v) {
    if (anyNA(v)) NA_character_ else paste0("[ ", paste(signif(v, 3), collapse = ", "), " ]")
  })
}

evaluated <- pairs |>
  dplyr::mutate(
    decile_value = decilesToString(deciles),
    decile_value_harmonised = decilesToString(decilesHarmonised),
    reference_decile_value_harmonised = decilesToString(referenceDeciles),
    .after = value_source_extracted_qcout_na_p
  ) |>
  dplyr::mutate(
    KS = round(ks, 3),
    KS_mlp = round(-log10(pmax(pValue, 1e-300)), 2),
    log10_D5 = round(log10D5, 3),
    log10_D5_warning = ifelse(shiftTested & !is.na(log10D5), abs(log10D5) >= log10D5Warning, NA),
    in_reference = isReference,
    reference_type = referenceType,
    reference_group_concept_id = referenceGroup,
    n_reference_pairs = nReferencePairs,
    range_match = round(rangeMatch, 2),
    range_match_n_records = rangeRecords
  )
# reference_range_group_AF, _AM, _MF, _MM: the reference range of the reference for each bin,
# [low,high] (3 significant digits, an unknown bound left empty), and reference_range_group_n_AF, ...
# the number of pairs of the reference it comes from; empty when the pair is not tested.
for (bin in bins) {
  low <- referenceLow[, bin]
  high <- referenceHigh[, bin]
  bound <- function(x) ifelse(is.na(x), "", as.character(signif(x, 3)))
  evaluated[[paste0("reference_range_group_", bin)]] <- ifelse(
    is.na(low) & is.na(high), NA_character_, paste0("[", bound(low), ",", bound(high), "]")
  )
  evaluated[[paste0("reference_range_group_n_", bin)]] <- nReferenceRangePairs[, bin]
}
evaluated <- evaluated |>
  dplyr::relocate(
    dplyr::all_of(c(paste0("reference_range_group_", bins), paste0("reference_range_group_n_", bins))),
    .after = reference_range_harmonised_MM
  ) |>
  dplyr::arrange(dplyr::desc(n), TEST_NAME, MEASUREMENT_UNIT, UNIT)

# 5. harmonisation_values_status: the row of the Harmonised Values table of the dashboard each pair
#    falls in, the first that applies. Only MAPPED pairs are compared. A compared pair is DISAGREE when
#    its KS is over ksDisagree, WARNING when its KS is ksAgree to ksDisagree, its median is shifted
#    (log10_D5_warning: |log10_D5| at least log10D5Warning, judged only when both distributions are above
#    0) or its range test fails, and AGREE otherwise. A failed range test
#    whose row in range_test_warning.tsv has `ignore` TRUE counts as passing. A pair with fewer than
#    minValues values or fewer than minSubjects subjects has no value whatever its status. A MAPPED pair that is not compared has no
#    UNIT and no CONVERSION (an error; a property with no unit, e.g. pH, is converted with no UNIT), has incomplete deciles, is
#    qualitative or a panel (target_unit_source), or has too few other mapped pairs in its Group
#    (or concept).
previousRangeWarnings <- if (file.exists(pathToRangeWarningTSV)) {
  readr::read_tsv(
    pathToRangeWarningTSV,
    col_types = readr::cols(.default = readr::col_character(), ignore = readr::col_logical()), na = ""
  )
} else {
  tibble::tibble(TEST_NAME = character(), MEASUREMENT_UNIT = character(), ignore = logical())
}
rangeIgnored <- dplyr::left_join(
  evaluated[pairKey], dplyr::select(previousRangeWarnings, dplyr::all_of(pairKey), ignore),
  by = pairKey, na_matches = "na"
)$ignore %in% TRUE
rangeFails <- !is.na(evaluated$range_match) & evaluated$range_match < rangePass & !rangeIgnored
isMappedPair <- evaluated$mapping_status %in% "MAPPED"
evaluated <- evaluated |>
  dplyr::mutate(
    harmonisation_values_status = dplyr::case_when(
      n * (1 - dplyr::coalesce(value_missing_p, 0) / 100) < minValues | dplyr::coalesce(n_subjects, 0) < minSubjects ~
        paste0("No value: fewer than ", minValues, " values or ", minSubjects, " subjects"),
      !is.na(KS) & KS > ksDisagree ~ "DISAGREE",
      !is.na(KS) & (KS >= ksAgree | log10_D5_warning %in% TRUE | rangeFails) ~ "WARNING",
      !is.na(KS) ~ "AGREE",
      !isMappedPair ~ "Not mapped (MISSING, NOT-MAPPED, ERROR, UNDECIDED or IGNORE)",
      target_unit_source %in% c("isQualitative", "panel") ~ "No value: value ignored, is qualitative or panel",
      is.na(UNIT) & is.na(CONVERSION) ~ "Error: values with missing units",
      is.na(target_unit) | is.na(CONVERSION) ~ "unexpected: mapped pair with a UNIT but no conversion",
      is.na(decile_value_harmonised) ~ "unexpected: pair with enough values but no deciles",
      TRUE ~ "Not compared: only one pair per group"
    )
  ) |>
  dplyr::relocate(mapping_status, harmonisation_values_status)
ParallelLogger::logInfo(
  paste(names(table(evaluated$harmonisation_values_status)), table(evaluated$harmonisation_values_status), collapse = ", "),
  " (harmonisation_values_status)"
)
# A MAPPED pair with a UNIT always has a CONVERSION to a target unit: otherwise
# 4_BuildHarmonisationTable gives it ERROR:MissingConversion (or another error), so it is not MAPPED.
# A pair with enough values and subjects always has its deciles: 1_BuildKantaAgregatedTable stops otherwise.
nUnexpected <- sum(startsWith(evaluated$harmonisation_values_status, "unexpected"))
if (nUnexpected > 0) {
  stop(nUnexpected, " pairs have an unexpected status (no CONVERSION, or no deciles); see harmonisation_values_status")
}

# 6. ks_test_warning.tsv: one row per pair whose KS alone is a WARNING (KS ksAgree to ksDisagree, or the
#    median shifted: log10_D5_warning) or DISAGREE (KS over ksDisagree), in the column harmonisation_values_status (a pair that is a WARNING only for its
#    range test is in range_test_warning.tsv, not here), with
#    an `ignore` flag set to TRUE by hand when the difference was reviewed and accepted. The file is
#    brought up to date, not rewritten: a new warning is added (ignore FALSE), a warning that is gone is
#    removed, and a warning already there keeps its `ignore`. A warning is the pair plus its status, so a
#    pair that goes from WARNING to DISAGREE (or back) is a new warning; its KS and log10_D5 are updated.
ksWarnings <- evaluated |>
  dplyr::filter(
    !startsWith(harmonisation_values_status, "No value"), !is.na(KS), KS >= ksAgree | log10_D5_warning %in% TRUE
  ) |>
  dplyr::transmute(
    TEST_NAME, MEASUREMENT_UNIT,
    harmonisation_values_status = dplyr::if_else(KS > ksDisagree, "DISAGREE", "WARNING"), KS, log10_D5,
    reference = dplyr::if_else(reference_type %in% "LOINC Group", reference_group_concept_id, "concept_id"),
    ignore = FALSE
  ) |>
  dplyr::arrange(TEST_NAME, MEASUREMENT_UNIT)
ksKey <- c("TEST_NAME", "MEASUREMENT_UNIT", "harmonisation_values_status")
if (file.exists(pathToKsWarningTSV)) {
  previous <- readr::read_tsv(
    pathToKsWarningTSV,
    col_types = readr::cols(.default = readr::col_character(), ignore = readr::col_logical()), na = ""
  )
  ksWarnings <- ksWarnings |>
    dplyr::left_join(dplyr::select(previous, dplyr::all_of(ksKey), previous_ignore = ignore), by = ksKey) |>
    dplyr::mutate(ignore = dplyr::coalesce(previous_ignore, FALSE), previous_ignore = NULL)
  ParallelLogger::logInfo(
    nrow(dplyr::anti_join(ksWarnings, previous, by = ksKey)), " KS warnings added, ",
    nrow(dplyr::anti_join(previous, ksWarnings, by = ksKey)), " removed"
  )
}
ParallelLogger::logWarn(nrow(ksWarnings), " pairs with a KS WARNING or DISAGREE (", sum(ksWarnings$ignore), " ignored)")

# 7. range_test_warning.tsv: one row per pair whose range test fails (range_match under rangePass), with an
#    `ignore` flag set to TRUE by hand when the difference was reviewed and accepted. Brought up to date like
#    ks_test_warning.tsv: a new warning is added (ignore FALSE), a warning that is gone is removed, and a
#    warning already there (same pair) keeps its `ignore`; its range_match and ranges are updated.
binText <- function(prefix) {
  entries <- sapply(bins, function(b) ifelse(is.na(evaluated[[paste0(prefix, b)]]), NA_character_, paste0(b, evaluated[[paste0(prefix, b)]])))
  entries <- matrix(entries, nrow = nrow(evaluated))
  dplyr::na_if(apply(entries, 1, function(e) paste(e[!is.na(e)], collapse = ";")), "")
}
rangeWarnings <- evaluated |>
  dplyr::mutate(
    reference_range_harmonised = binText("reference_range_harmonised_"),
    reference_range_group = binText("reference_range_group_")
  ) |>
  dplyr::filter(range_match < rangePass) |>
  dplyr::transmute(
    TEST_NAME, MEASUREMENT_UNIT, range_match, range_match_n_records, reference_range_harmonised, reference_range_group,
    reference = dplyr::if_else(reference_type %in% "LOINC Group", reference_group_concept_id, "concept_id"),
    ignore = FALSE
  ) |>
  dplyr::arrange(TEST_NAME, MEASUREMENT_UNIT)
if (file.exists(pathToRangeWarningTSV)) {
  previous <- previousRangeWarnings
  rangeWarnings <- rangeWarnings |>
    dplyr::left_join(dplyr::select(previous, dplyr::all_of(pairKey), previous_ignore = ignore), by = pairKey, na_matches = "na") |>
    dplyr::mutate(ignore = dplyr::coalesce(previous_ignore, FALSE), previous_ignore = NULL)
  ParallelLogger::logInfo(
    nrow(dplyr::anti_join(rangeWarnings, previous, by = pairKey, na_matches = "na")), " range warnings added, ",
    nrow(dplyr::anti_join(previous, rangeWarnings, by = pairKey, na_matches = "na")), " removed"
  )
}
ParallelLogger::logWarn(nrow(rangeWarnings), " pairs whose range test fails (", sum(rangeWarnings$ignore), " ignored)")

#
# --- Output -------------------------------------------------------------
#
readr::write_tsv(evaluated, pathToEvaluatedTSV, na = "")
ParallelLogger::logInfo("Wrote ", nrow(evaluated), " rows to ", pathToEvaluatedTSV)
readr::write_tsv(ksWarnings, pathToKsWarningTSV, na = "")
ParallelLogger::logInfo("Wrote ", nrow(ksWarnings), " rows to ", pathToKsWarningTSV)
readr::write_tsv(rangeWarnings, pathToRangeWarningTSV, na = "")
ParallelLogger::logInfo("Wrote ", nrow(rangeWarnings), " rows to ", pathToRangeWarningTSV)
