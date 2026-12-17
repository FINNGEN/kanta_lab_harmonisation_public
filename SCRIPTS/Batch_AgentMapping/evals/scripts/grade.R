#
# --- Description -------------------------------------------------------------
#
# Grades one eval run: the concept_id the run gave each pair against the expected one of the eval set.
#
# Match class of a pair (the concepts compared on targetTable.tsv):
# - exact            the same concept_id
# - same_group       another concept sharing a group_concept_id (differs only in method, scale, ...)
# - other_component  another has_component (another analyte)
# - other_property   the same component, another has_property (e.g. mass vs substance concentration)
# - other_specimen   the same component and property, another has_system
# - other_detail     the same component, property and system, another group (method, time aspect, ...)
# - out_of_target    a concept outside the target (reported as a target gap)
# - not_found        no concept
#
# Where a miss comes from: `expected_in_candidates` says whether the expected concept was among the Hecate candidates
# of the pair's group (score >= threshold). FALSE: step 2 or Hecate lost it; TRUE: the step 3 choice missed it.
#
# Usage: Rscript grade.R <runDir> <targetTable.tsv>
# Writes <runDir>/grading.tsv (one row per pair), grading.json (the metrics, every rate a share of the pairs) and
# review.md (the misses to look at).

#
# --- Configuration -------------------------------------------------------------
#
args <- commandArgs(trailingOnly = TRUE)
if (length(args) != 2) stop("Usage: Rscript grade.R <runDir> <targetTable.tsv>")
runDir <- args[1]
targetTableFile <- args[2]

ParallelLogger::clearLoggers()
settings <- yaml::read_yaml(file.path(runDir, "settings.yaml"))
setFile <- file.path(runDir, settings$codes$file)
scoreThreshold <- settings[["3_FindConceptId"]]$hecate_score_threshold
ParallelLogger::logInfo("Grading ", runDir, " against ", setFile)

#
# --- Input -------------------------------------------------------------
#
readChr <- function(f) readr::read_tsv(f, na = "", col_types = readr::cols(.default = readr::col_character()))
expected <- readChr(setFile)
result <- readChr(file.path(runDir, "3_FindConceptId", "codesWithConceptIds.tsv"))
guesses <- readChr(file.path(runDir, "2_GuessLoincName", "codesWithLoincNames.tsv"))
hecate <- readChr(file.path(runDir, "3_FindConceptId", "hecateCandidates.tsv"))
grouped <- readChr(file.path(runDir, "1_GroupCodes", "codesGrouped.tsv"))
targetTable <- readChr(targetTableFile)
# A concept can be in more than one group of the target: its groups are kept apart, one row per concept here.
target <- targetTable |> dplyr::distinct(concept_id, has_component, has_property, has_system) |>
  dplyr::distinct(concept_id, .keep_all = TRUE)
targetGroups <- targetTable |> dplyr::filter(!is.na(group_concept_id)) |> dplyr::distinct(concept_id, group_concept_id)
logText <- function(step) {
  f <- file.path(runDir, step, "log.txt")
  if (file.exists(f)) readLines(f, warn = FALSE) else character(0)
}
timingFile <- file.path(runDir, "timing.json")
timing <- if (file.exists(timingFile)) jsonlite::fromJSON(timingFile, simplifyVector = FALSE) else NULL

#
# --- Action -------------------------------------------------------------
#
# 0. A run on part of the groups (n_groups) is graded on the pairs it sent.
nSet <- nrow(expected)
expected <- expected |> dplyr::semi_join(result, by = c("TEST_NAME", "MEASUREMENT_UNIT"), na_matches = "na")
if (nrow(expected) < nSet) {
  ParallelLogger::logInfo("Grading the ", nrow(expected), " of ", nSet, " pairs of the set the run sent (n_groups)")
}

# 1. The candidates of each group: what Hecate found for any guess of the group.
groupCandidates <- guesses |>
  dplyr::distinct(group_id, value = loinc_name_guess) |>
  dplyr::inner_join(
    hecate |> dplyr::filter(!is.na(concept_id), as.numeric(score) >= scoreThreshold) |> dplyr::distinct(value, concept_id),
    by = "value", relationship = "many-to-many"
  ) |>
  dplyr::distinct(group_id, concept_id)

# 2. Each pair: expected vs given, and the match class.
sharedGroup <- dplyr::inner_join(
  targetGroups |> dplyr::rename(expected_concept_id = concept_id),
  targetGroups,
  by = "group_concept_id", relationship = "many-to-many"
) |>
  dplyr::distinct(expected_concept_id, concept_id) |>
  dplyr::mutate(shares_group = TRUE)
graded <- expected |>
  dplyr::left_join(
    result |> dplyr::select(
      TEST_NAME, MEASUREMENT_UNIT, group_id, evidence_level, loinc_name_guess, concept_id, concept_name, in_target,
      confidence, reason, n_candidates, dplyr::any_of("concept_source")
    ),
    by = c("TEST_NAME", "MEASUREMENT_UNIT"), na_matches = "na"
  ) |>
  dplyr::left_join(dplyr::rename_with(target, ~ paste0("e_", .x)), by = c("expected_concept_id" = "e_concept_id")) |>
  dplyr::left_join(dplyr::rename_with(target, ~ paste0("g_", .x)), by = c("concept_id" = "g_concept_id")) |>
  dplyr::left_join(sharedGroup, by = c("expected_concept_id", "concept_id")) |>
  dplyr::left_join(
    groupCandidates |> dplyr::mutate(expected_in_candidates = TRUE),
    by = c("group_id", "expected_concept_id" = "concept_id")
  ) |>
  dplyr::mutate(
    n = as.numeric(n),
    expected_in_candidates = dplyr::coalesce(expected_in_candidates, FALSE),
    match = dplyr::case_when(
      is.na(concept_id) ~ "not_found",
      concept_id == expected_concept_id ~ "exact",
      in_target != "TRUE" ~ "out_of_target",
      dplyr::coalesce(shares_group, FALSE) ~ "same_group",
      dplyr::coalesce(e_has_component != g_has_component, TRUE) ~ "other_component",
      dplyr::coalesce(e_has_property != g_has_property, TRUE) ~ "other_property",
      dplyr::coalesce(e_has_system != g_has_system, TRUE) ~ "other_specimen",
      TRUE ~ "other_detail"
    )
  ) |>
  dplyr::select(
    TEST_NAME, MEASUREMENT_UNIT, UNIT, n, harmonisation_values_status, evidence_level, group_id, match, confidence,
    dplyr::any_of("concept_source"),
    expected_concept_id, expected_concept_name, concept_id, concept_name, expected_in_candidates, n_candidates,
    loinc_name_guess, reason
  )
# Where the pair sits in the table of its group (rows in row_id order): the first, middle or last third; a group of
# fewer than 6 rows is `small group`. It shows whether the answers get worse down a long table.
positions <- grouped |>
  dplyr::mutate(row_id = as.numeric(row_id)) |>
  dplyr::arrange(row_id) |>
  dplyr::mutate(
    group_rows = dplyr::n(), position = dplyr::row_number(),
    position_in_group = dplyr::case_when(
      group_rows < 6 ~ "small group",
      position <= group_rows / 3 ~ "1 first third",
      position <= 2 * group_rows / 3 ~ "2 middle third",
      TRUE ~ "3 last third"
    ),
    .by = group_id
  ) |>
  dplyr::select(TEST_NAME, MEASUREMENT_UNIT, group_rows, position_in_group)
graded <- graded |>
  dplyr::left_join(positions, by = c("TEST_NAME", "MEASUREMENT_UNIT"), na_matches = "na") |>
  dplyr::relocate(group_rows, position_in_group, .after = group_id)
nMissing <- sum(is.na(graded$group_id))
if (nMissing > 0) ParallelLogger::logWarn(nMissing, " pairs of the set are not in the run's result")

# 3. The metrics.
matchLevels <- c(
  "exact", "same_group", "other_detail", "other_specimen", "other_property", "other_component", "out_of_target", "not_found"
)
shareTable <- function(d) {
  lapply(stats::setNames(matchLevels, matchLevels), function(m) {
    list(
      n = sum(d$match == m), rate = round(mean(d$match == m), 4)
    )
  })
}
byColumn <- function(column) {
  groups <- sort(unique(graded[[column]]), na.last = TRUE)
  stats::setNames(lapply(groups, function(g) {
    d <- graded[if (is.na(g)) is.na(graded[[column]]) else graded[[column]] %in% g, ]
    list(n = nrow(d), exact = round(mean(d$match == "exact"), 4), same_group = round(mean(d$match == "same_group"), 4))
  }), ifelse(is.na(groups), "(none)", groups))
}
logCost <- function(step) {
  hits <- regmatches(logText(step), regexpr("cost USD [0-9.]+", logText(step)))
  sum(as.numeric(sub("cost USD ", "", hits)))
}
logTokens <- function(step) {
  hits <- regmatches(logText(step), regexpr("tokens: [0-9,]+ input, [0-9,]+ output", logText(step)))
  numbers <- lapply(regmatches(hits, gregexpr("[0-9][0-9,]*", hits)), function(x) as.numeric(gsub(",", "", x)))
  list(input = sum(vapply(numbers, `[`, 0, 1)), output = sum(vapply(numbers, `[`, 0, 2)))
}
misses <- graded |> dplyr::filter(match != "exact")
metrics <- list(
  run = basename(runDir),
  set = basename(dirname(setFile)),
  provider = settings$llm$provider,
  model = settings$llm$model,
  n_pairs = nrow(graded),
  n_pairs_in_set = nSet,
  n_groups = dplyr::n_distinct(graded$group_id),
  group_size = settings[["1_GroupCodes"]]$group_size,
  exact_rate = round(mean(graded$match == "exact"), 4),
  same_group_rate = round(mean(graded$match == "same_group"), 4),
  match = shareTable(graded),
  expected_in_candidates_rate = round(mean(graded$expected_in_candidates), 4),
  misses = list(
    n = nrow(misses),
    retrieval = sum(!misses$expected_in_candidates),
    choice = sum(misses$expected_in_candidates)
  ),
  by_confidence = byColumn("confidence"),
  by_concept_source = if ("concept_source" %in% names(graded)) byColumn("concept_source") else NULL,
  by_evidence_level = byColumn("evidence_level"),
  by_harmonisation_values_status = byColumn("harmonisation_values_status"),
  by_position_in_group = byColumn("position_in_group"),
  cost_usd = list(
    `2_GuessLoincName` = logCost("2_GuessLoincName"),
    `3_FindConceptId` = logCost("3_FindConceptId")
  ),
  tokens = list(
    `2_GuessLoincName` = logTokens("2_GuessLoincName"),
    `3_FindConceptId` = logTokens("3_FindConceptId")
  ),
  timing = timing
)

# 4. The misses to review: the high-confidence ones by volume first; MAPPED is not always right, so some of these may
#    be errors of mapping.tsv.
reviewRows <- misses |>
  dplyr::filter(match != "not_found") |>
  dplyr::mutate(conf_order = match(confidence, c("high", "medium", "low"))) |>
  dplyr::arrange(conf_order, dplyr::desc(n)) |>
  utils::head(50)
cell <- function(x) gsub("|", "\\|", ifelse(is.na(x), "", x), fixed = TRUE)
review <- c(
  paste0("# Review of ", basename(dirname(runDir)), "/", basename(runDir)),
  "",
  paste0(
    "The 50 misses (match not exact, a concept given) with the highest confidence, then the largest n. The expected ",
    "concept is the current mapping, which is MAPPED but not necessarily right."
  ),
  "",
  "| Pair | n | Confidence | Match | Expected | Given | Expected in candidates | Reason |",
  "|---|---|---|---|---|---|---|---|",
  sprintf(
    "| `%s[%s]` | %s | %s | %s | %s %s | %s %s | %s | %s |",
    cell(reviewRows$TEST_NAME), cell(reviewRows$MEASUREMENT_UNIT), format(reviewRows$n, big.mark = ","),
    cell(reviewRows$confidence), reviewRows$match, reviewRows$expected_concept_id, cell(reviewRows$expected_concept_name),
    reviewRows$concept_id, cell(reviewRows$concept_name), reviewRows$expected_in_candidates, cell(reviewRows$reason)
  )
)

#
# --- Output -------------------------------------------------------------
#
readr::write_tsv(graded, file.path(runDir, "grading.tsv"), na = "")
jsonlite::write_json(metrics, file.path(runDir, "grading.json"), auto_unbox = TRUE, pretty = TRUE, null = "null")
writeLines(review, file.path(runDir, "review.md"))
ParallelLogger::logInfo(
  "Exact ", sprintf("%.1f%%", 100 * metrics$exact_rate), ", same_group ", sprintf("%.1f%%", 100 * metrics$same_group_rate),
  " of the pairs; misses ", metrics$misses$n, ": retrieval ", metrics$misses$retrieval, ", choice ", metrics$misses$choice
)
ParallelLogger::logInfo("Wrote grading.tsv, grading.json and review.md to ", runDir)
