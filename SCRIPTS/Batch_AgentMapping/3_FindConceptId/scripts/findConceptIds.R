#
# Turns the guessed LOINC names of 2_GuessLoincName into concept ids:
#
# 1. Hecate: every distinct guess is searched (standard Measurement concepts of any vocabulary); the hits are
#    cached in hecateCandidates.tsv, so a rerun does no network traffic. The score threshold is applied when
#    the candidates are used, so it can change without searching again.
# 2. The candidates of a group: every concept any guess of the group retrieved, pooled and deduplicated by
#    concept_id (best score), with whether it is in targetTable.tsv (in_target), its target unit, and its
#    record_count in the OHDSI network (Hecate; a tie-breaker). A concept outside the target stays a candidate: when it is the
#    right one, it is reported as a gap of the target.
# 3. One LLM call per group, with the rows and the candidates (systemPrompt.md); the model returns per row_id the
#    concept id, a reasoning trail and a certainty, and a reflection on the group. Cached per group.
# 4. Validation: an id that was not among the candidates of its group is discarded; the concept name (of
#    targetTable.tsv for a concept of the target), vocabulary, in_target and target unit come from the
#    candidates, not from the model.
# 5. A row with no unit takes the concept of the same TEST_NAME with a unit (concept_source), unless the row reads
#    as qualitative and the LLM chose for it a concept that needs no unit (qualitative, panel).
#

#
# --- Libraries -------------------------------------------------------------
#
library(dplyr)

#
# --- Configuration -------------------------------------------------------------
#
args <- commandArgs(trailingOnly = TRUE)
settingsFile <- args[1]
inputFile <- args[2]
targetTableFile <- args[3]
outDir <- args[4]
stepScriptsDir <- args[5]
sharedScriptsDir <- args[6]

source(file.path(sharedScriptsDir, "llm.R"))
source(file.path(sharedScriptsDir, "hecate.R"))
settings <- readSettings(settingsFile)
llmConfig <- makeLlmConfig(settings, sharedScriptsDir)
stepSettings <- settings$`3_FindConceptId`
candidateLimit <- as.integer(stepSettings$hecate_candidate_limit %||% 10L)
scoreThreshold <- as.numeric(stepSettings$hecate_score_threshold %||% 0.5)
hecateWorkers <- as.integer(stepSettings$hecate_workers %||% 4L)
posNegShare <- as.numeric(stepSettings$pos_neg_share %||% 0.8)
aboveBelowShare <- as.numeric(stepSettings$above_below_share %||% 0.5)
systemPromptFile <- file.path(stepScriptsDir, "systemPrompt.md")
cacheDir <- file.path(outDir, "groupsCache")
hecateCacheFile <- file.path(outDir, "hecateCandidates.tsv")

ParallelLogger::clearLoggers()
ParallelLogger::logInfo("Configuration:")
ParallelLogger::logInfo("  settingsFile = ", settingsFile)
ParallelLogger::logInfo("  inputFile = ", inputFile)
ParallelLogger::logInfo("  targetTableFile = ", targetTableFile)
ParallelLogger::logInfo("  outDir = ", outDir)
ParallelLogger::logInfo("  provider = ", llmConfig$provider, ", model = ", llmConfig$model, ", workers = ", llmConfig$workers)
ParallelLogger::logInfo("  hecate: limit = ", candidateLimit, ", score threshold = ", scoreThreshold, ", workers = ", hecateWorkers)
ParallelLogger::logInfo("  posNegShare = ", posNegShare, ", aboveBelowShare = ", aboveBelowShare)

mappingType <- ellmer::type_object(
  rows = ellmer::type_array(
    ellmer::type_object(
      row_id = ellmer::type_integer("The row_id of the input row, echoed exactly."),
      omop_concept_id = ellmer::type_string("The chosen concept's omop_concept_id, copied digit for digit from the candidate table. Empty if no candidate is right."),
      omop_concept_name = ellmer::type_string("That candidate's omop_concept_name, copied verbatim. Empty if the id is empty."),
      reasoning = ellmer::type_string("Why each part of the chosen name is right: one clause per part, separated by ' ; ', each naming the part and the evidence in the row that carries it. When no concept is chosen, what blocked it."),
      certainty = ellmer::type_string("high | medium | low: how sure you are that this concept is right for this row. Empty if no concept was chosen."),
      alternatives = ellmer::type_array(
        ellmer::type_object(
          omop_concept_id = ellmer::type_string("An alternative candidate's omop_concept_id, copied from the candidate table; empty for a doubt that names no concept."),
          reason = ellmer::type_string("Why this concept could be the right one instead, or what the doubt about the choice is.")
        ),
        "At most 3 alternatives or doubts, when you are not sure of the choice; empty when you are."
      )
    ),
    "One entry per row of the input table."
  ),
  reflection = ellmer::type_string("Short markdown reflection on this group: what could and could not be mapped, gaps in the candidate list, and process problems.")
)

promptColumns <- c(
  "row_id", "TEST_NAME", "MEASUREMENT_UNIT", "UNIT", "n", "n_subjects", "unit_share", "evidence_level",
  "value_missing_p", "value_deciles", "reference_ranges", "test_outcome", "pos_neg_p", "LongName", "analyte_meaning", "prefix_meaning", "suffix_meaning",
  "loinc_name_guess"
)

#
# --- Input -------------------------------------------------------------
#
codes <- readr::read_tsv(inputFile, na = "", col_types = readr::cols(
  .default = readr::col_character(), row_id = readr::col_integer(), group_id = readr::col_integer()
))
ParallelLogger::logInfo("Read ", nrow(codes), " rows in ", dplyr::n_distinct(codes$group_id), " groups from ", inputFile)
targetConcepts <- readr::read_tsv(targetTableFile, na = "", col_types = readr::cols(.default = readr::col_character())) |>
  dplyr::distinct(concept_id, target_concept_name = concept_name, target_unit = harmonised_unit) |>
  dplyr::distinct(concept_id, .keep_all = TRUE)
ParallelLogger::logInfo("Read ", nrow(targetConcepts), " target concepts from ", targetTableFile)
systemPrompt <- paste(readLines(systemPromptFile, warn = FALSE), collapse = "\n")

#
# --- Action -------------------------------------------------------------
#
# 1. Hecate, for the guesses not searched yet. A guess with no hit is kept as one row with no concept, so it is
#    not searched again.
hecateSpec <- readr::cols(.default = readr::col_character(), score = readr::col_double(), record_count = readr::col_double())
cached <- if (file.exists(hecateCacheFile)) {
  readr::read_tsv(hecateCacheFile, na = "", col_types = hecateSpec)
} else {
  tibble::tibble(value = character(0), concept_id = character(0), concept_name = character(0),
                 vocabulary_id = character(0), concept_code = character(0), score = numeric(0),
                 record_count = numeric(0))
}
# A cache written before record_count was kept is searched again.
if (!"record_count" %in% names(cached)) {
  ParallelLogger::logInfo("Hecate: the cache has no record_count; searching again")
  cached <- cached[0, ] |> dplyr::mutate(record_count = numeric(0))
}
guesses <- sort(unique(codes$loinc_name_guess[!is.na(codes$loinc_name_guess)]))
toSearch <- setdiff(guesses, cached$value)
ParallelLogger::logInfo("Hecate: ", length(guesses), " distinct guesses, ", length(toSearch), " to search")
if (length(toSearch) > 0) {
  searchOne <- function(value, sharedScriptsDir, candidateLimit) {
    source(file.path(sharedScriptsDir, "hecate.R"), local = TRUE)
    hits <- hecateSearch(value, limit = candidateLimit)
    if (nrow(hits) == 0) hits <- tibble::tibble(concept_id = NA_character_, concept_name = NA_character_,
                                                vocabulary_id = NA_character_, concept_code = NA_character_, score = NA_real_,
                                                record_count = NA_real_)
    dplyr::mutate(hits, value = value, .before = 1)
  }
  fetched <- if (hecateWorkers > 1 && length(toSearch) > 1) {
    cl <- ParallelLogger::makeCluster(min(hecateWorkers, length(toSearch)))
    found <- ParallelLogger::clusterApply(cl, toSearch, searchOne, sharedScriptsDir = sharedScriptsDir,
                                          candidateLimit = candidateLimit, progressBar = FALSE)
    ParallelLogger::stopCluster(cl)
    found
  } else {
    lapply(toSearch, searchOne, sharedScriptsDir = sharedScriptsDir, candidateLimit = candidateLimit)
  }
  cached <- dplyr::bind_rows(cached, fetched)
  readr::write_tsv(cached, hecateCacheFile, na = "")
  ParallelLogger::logInfo("Hecate: cached ", nrow(dplyr::bind_rows(fetched)), " new rows in ", hecateCacheFile)
}

# 2. The candidates, over the threshold, with the target.
candidates <- cached |>
  dplyr::filter(value %in% guesses, !is.na(concept_id), score >= scoreThreshold) |>
  dplyr::left_join(targetConcepts |> dplyr::mutate(in_target = TRUE), by = "concept_id") |>
  # The name of a concept of the target is the one of targetTable.tsv (Hecate may give another name of it).
  dplyr::mutate(in_target = dplyr::coalesce(in_target, FALSE), concept_name = dplyr::coalesce(target_concept_name, concept_name)) |>
  dplyr::select(-target_concept_name)
ParallelLogger::logInfo(
  dplyr::n_distinct(candidates$concept_id), " distinct candidate concepts at score >= ", scoreThreshold, ", ",
  dplyr::n_distinct(candidates$concept_id[!candidates$in_target]), " of them not in the target"
)
candidatesOf <- function(rows) {
  candidates |>
    dplyr::filter(value %in% rows$loinc_name_guess) |>
    dplyr::slice_max(score, n = 1, with_ties = FALSE, by = concept_id) |>
    dplyr::arrange(dplyr::desc(score))
}
renderCandidates <- function(groupCandidates) {
  if (nrow(groupCandidates) == 0) {
    return("(no candidates: the search returned nothing for the guesses of this group)")
  }
  renderMarkdownTable(groupCandidates |>
    dplyr::transmute(
      omop_concept_id = concept_id, omop_concept_name = concept_name, vocabulary_id,
      in_target = ifelse(in_target, "TRUE", "FALSE"), target_unit, score = sprintf("%.3f", score),
      record_count = ifelse(is.na(record_count), "", format(record_count, big.mark = ",", scientific = FALSE, trim = TRUE))
    ))
}

# 3. One LLM call per group.
groupIds <- sort(unique(codes$group_id))
groupCandidates <- lapply(groupIds, function(gid) candidatesOf(dplyr::filter(codes, group_id == gid)))
names(groupCandidates) <- groupIds
items <- lapply(groupIds, function(gid) {
  rows <- dplyr::filter(codes, group_id == gid)
  list(
    gid = gid,
    userMessage = paste0(
      "Here is group ", gid, ".\n\n## Candidate OMOP concepts for this group\n\n",
      renderCandidates(groupCandidates[[as.character(gid)]]), "\n\n## The rows\n\n",
      renderMarkdownTable(dplyr::select(rows, dplyr::all_of(promptColumns))), "\n"
    )
  )
})
runGroups(items, cacheDir, systemPrompt, mappingType, llmConfig)

# 4. The answers, validated against the candidates of their group.
answers <- purrr::map_dfr(groupIds, function(gid) {
  answer <- readGroupAnswer(cacheDir, gid)
  if (is.null(answer)) {
    ParallelLogger::logWarn("Group ", gid, " has no answer")
    return(NULL)
  }
  purrr::map_dfr(answer$rows, \(r) tibble::tibble(
    row_id = as.integer(r$row_id), group_id = gid,
    concept_id = answerString(r$omop_concept_id), model_concept_name = answerString(r$omop_concept_name),
    reason = answerString(r$reasoning), confidence = tolower(answerString(r$certainty)),
    alternatives = list(r$alternatives %||% list())
  ))
})
answers <- guardAnswers(answers, codes$row_id)
offered <- purrr::imap_dfr(groupCandidates, \(cand, gid) dplyr::mutate(cand, group_id = as.integer(gid)))
isOffered <- paste(answers$group_id, answers$concept_id) %in% paste(offered$group_id, offered$concept_id)
nInvented <- sum(!is.na(answers$concept_id) & !isOffered)
if (nInvented > 0) {
  ParallelLogger::logWarn(nInvented, " concept id(s) were not among the candidates of their group; discarded")
}
answers <- answers |>
  dplyr::mutate(
    concept_id = dplyr::if_else(isOffered, concept_id, NA_character_),
    confidence = dplyr::if_else(!is.na(concept_id) & confidence %in% c("high", "medium", "low"), confidence, NA_character_)
  ) |>
  dplyr::left_join(
    offered |> dplyr::distinct(group_id, concept_id, concept_name, vocabulary_id, in_target, target_unit),
    by = c("group_id", "concept_id")
  )
nNameMismatch <- sum(!is.na(answers$concept_id) & !is.na(answers$model_concept_name) &
  tolower(answers$model_concept_name) != tolower(answers$concept_name))
if (nNameMismatch > 0) ParallelLogger::logWarn(nNameMismatch, " answer(s) name a concept other than the id they give")

# The alternatives: at most 3, each "<id> <name>: <reason>" (an id among the candidates of the group, the name from the
# candidates) or "doubt: <reason>" (no id, or an id that was not a candidate), joined with "; " (a ";" inside a reason
# becomes ",").
offeredNames <- offered |> dplyr::distinct(group_id, concept_id, concept_name)
formatAlternatives <- function(alternatives, gid, chosen) {
  entries <- vapply(alternatives, function(a) {
    id <- answerString(a$omop_concept_id)
    reason <- gsub(";", ",", trimws(answerString(a$reason) %||% ""), fixed = TRUE)
    name <- offeredNames$concept_name[offeredNames$group_id == gid & offeredNames$concept_id %in% id]
    if (!is.na(id) && length(name) == 1 && !identical(id, chosen)) paste0(id, " ", name, ": ", reason)
    else if (nzchar(reason)) paste0("doubt: ", reason)
    else NA_character_
  }, character(1))
  entries <- utils::head(entries[!is.na(entries)], 3)
  if (length(entries) == 0) NA_character_ else paste(entries, collapse = "; ")
}
answers$alternative_mapping <- vapply(seq_len(nrow(answers)), function(i) {
  formatAlternatives(answers$alternatives[[i]], answers$group_id[i], answers$concept_id[i])
}, character(1))
answers$alternatives <- NULL
ParallelLogger::logInfo(sum(!is.na(answers$alternative_mapping)), " rows have an alternative_mapping (alternatives or doubts)")

nCandidates <- offered |> dplyr::count(group_id, name = "n_candidates")
result <- codes |>
  dplyr::left_join(nCandidates, by = "group_id") |>
  dplyr::left_join(dplyr::select(answers, -group_id, -model_concept_name), by = "row_id") |>
  dplyr::mutate(
    n_candidates = dplyr::coalesce(n_candidates, 0L),
    target_gap = !is.na(concept_id) & !in_target
  ) |>
  dplyr::relocate(concept_id, concept_name, vocabulary_id, in_target, target_gap, target_unit, confidence, reason, alternative_mapping, .after = loinc_name_guess)
# 5. A row with no UNIT takes the concept of the same TEST_NAME with a unit: the code is the same test, and a missing
#    unit is a gap of the extract, not another measurement, even when most of its values are missing (in the evals,
#    288 of 291 such rows with more than 80% missing values are quantitative in the reference). Unless the row reads as
#    qualitative and the LLM chose for it a concept that needs no unit (no target unit: a qualitative concept, a
#    panel): then it keeps that answer. A row reads as qualitative when the code does (the -O suffix, an immunoblot
#    "bl" ending, "kval" in the LongName) or when at least `pos_neg_share` of its records have a result text read as
#    positive or negative (pos_neg_p POS + NEG); and never when at least `above_below_share` of them are above or
#    below a limit (ABOVE + BELOW: censored numbers, a quantitative test).
#    When the TEST_NAME has several units with a concept, the one with the most records wins. concept_source says
#    where each concept comes from (llm or test_name_with_unit).
fromUnit <- result |>
  dplyr::filter(!is.na(UNIT), !is.na(concept_id)) |>
  dplyr::slice_max(as.numeric(n), n = 1, with_ties = FALSE, by = TEST_NAME) |>
  dplyr::transmute(
    TEST_NAME, u_concept_id = concept_id, u_concept_name = concept_name, u_vocabulary_id = vocabulary_id,
    u_in_target = in_target, u_target_unit = target_unit, u_confidence = confidence,
    u_reason = paste0("same concept as ", TEST_NAME, "[", UNIT, "], the TEST_NAME with a unit")
  )
# The share of a row's records with any of `labels` in pos_neg_p ("POS 4%, NEG 92%"; "<1%" counts as 0.5%).
shareOf <- function(posNeg, labels) {
  vapply(dplyr::coalesce(posNeg, ""), function(s) {
    m <- stringr::str_match_all(s, "([A-Z]+) (<?)([0-9]+)%")[[1]]
    sum(ifelse(m[, 3] == "<", 0.5, as.numeric(m[, 4]))[m[, 2] %in% labels]) / 100
  }, numeric(1), USE.NAMES = FALSE)
}
result <- result |>
  dplyr::left_join(fromUnit, by = "TEST_NAME") |>
  dplyr::mutate(
    readsQualitative = (grepl("-o$", TEST_NAME) | grepl("bl$", TEST_NAME) | grepl("^Qualitative", dplyr::coalesce(suffix_meaning, "")) |
      grepl("kval", dplyr::coalesce(LongName, ""), ignore.case = TRUE) | shareOf(pos_neg_p, c("POS", "NEG")) >= posNegShare) &
      shareOf(pos_neg_p, c("ABOVE", "BELOW")) < aboveBelowShare,
    keepLlm = readsQualitative & !is.na(concept_id) & is.na(target_unit),
    takeUnit = is.na(UNIT) & !is.na(u_concept_id) & !keepLlm,
    llm_concept_id = concept_id, llm_concept_name = concept_name,
    concept_source = dplyr::case_when(takeUnit ~ "test_name_with_unit", !is.na(concept_id) ~ "llm", TRUE ~ NA_character_),
    concept_id = dplyr::if_else(takeUnit, u_concept_id, concept_id),
    concept_name = dplyr::if_else(takeUnit, u_concept_name, concept_name),
    vocabulary_id = dplyr::if_else(takeUnit, u_vocabulary_id, vocabulary_id),
    in_target = dplyr::if_else(takeUnit, u_in_target, in_target),
    target_unit = dplyr::if_else(takeUnit, u_target_unit, target_unit),
    confidence = dplyr::if_else(takeUnit, u_confidence, confidence),
    reason = dplyr::if_else(takeUnit, u_reason, reason),
    # The LLM's own answer for the row, replaced by the concept of the TEST_NAME with a unit, becomes the first
    # alternative.
    alternative_mapping = dplyr::if_else(
      takeUnit & !is.na(llm_concept_id) & llm_concept_id != u_concept_id,
      vapply(strsplit(paste0(llm_concept_id, " ", llm_concept_name, ": the answer for this row itself",
        dplyr::if_else(is.na(alternative_mapping), "", paste0("; ", alternative_mapping))), "; ", fixed = TRUE),
        function(x) paste(utils::head(x, 3), collapse = "; "), character(1)),
      alternative_mapping
    ),
    target_gap = !is.na(concept_id) & !in_target
  ) |>
  dplyr::select(-takeUnit, -keepLlm, -readsQualitative, -llm_concept_id, -llm_concept_name, -dplyr::starts_with("u_")) |>
  dplyr::relocate(concept_source, .after = concept_id)
ParallelLogger::logInfo(
  sum(result$concept_source %in% "test_name_with_unit"), " rows with no unit took the concept of their TEST_NAME with a unit"
)
ParallelLogger::logInfo(
  sum(!is.na(result$concept_id)), " of ", nrow(result), " rows got a concept (",
  paste(names(table(result$confidence)), table(result$confidence), collapse = ", "), "); ",
  sum(result$target_gap), " of them not in the target (target_gap)"
)

#
# --- Output -------------------------------------------------------------
#
outFile <- file.path(outDir, "codesWithConceptIds.tsv")
readr::write_tsv(result, outFile, na = "")
ParallelLogger::logInfo("Wrote ", nrow(result), " rows to ", outFile)
reflectionsFile <- file.path(outDir, "reflections.md")
readr::write_lines(collectReflections(cacheDir, groupIds), reflectionsFile)
ParallelLogger::logInfo("Wrote the reflections of the groups to ", reflectionsFile)
