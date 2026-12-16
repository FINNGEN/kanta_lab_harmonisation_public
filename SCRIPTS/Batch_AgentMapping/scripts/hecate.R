#
# --- Hecate client ---------------------------------------------------------------
#
# Hecate (https://hecate.pantheon-hds.com) is a semantic search over the OMOP vocabularies: given a free text, it
# returns the closest concepts with a score in [0, 1]. The search is restricted to standard concepts of the
# Measurement domain, of any vocabulary (the concepts targetTable.tsv holds): without the standard filter the
# top hit is often a deprecated concept.
#
# Response: one element per concept NAME, each with the concept rows of that name; the first row is kept, with its
# record_count: how many records use the concept in the OHDSI network.

HECATE_BASE_URL <- "https://hecate.pantheon-hds.com/api/search"

# The concepts closest to `term`: a tibble with concept_id, concept_name, vocabulary_id, concept_code, score,
# record_count
# (0 rows when nothing is found or the lookup failed after the retries).
hecateSearch <- function(term, limit = 10, maxAttempts = 3L, timeoutSeconds = 30) {
  empty <- tibble::tibble(
    concept_id = character(0), concept_name = character(0), vocabulary_id = character(0),
    concept_code = character(0), score = numeric(0), record_count = numeric(0)
  )
  if (is.na(term) || !nzchar(trimws(term))) {
    return(empty)
  }
  url <- paste0(
    HECATE_BASE_URL, "?q=", utils::URLencode(term, reserved = TRUE),
    "&domain_id=Measurement&standard_concept=S&limit=", limit
  )
  for (attempt in seq_len(maxAttempts)) {
    # A request that does not answer in `timeoutSeconds` is retried: with no timeout one hung connection blocks
    # the whole run.
    parsed <- tryCatch(
      {
        response <- httr2::request(url) |>
          httr2::req_timeout(timeoutSeconds) |>
          httr2::req_perform()
        jsonlite::fromJSON(httr2::resp_body_string(response), simplifyVector = FALSE)
      },
      error = function(e) e
    )
    if (!inherits(parsed, "error")) {
      if (length(parsed) == 0) {
        return(empty)
      }
      return(purrr::map_dfr(parsed, function(hit) {
        top <- if (length(hit$concepts) > 0) hit$concepts[[1]] else list()
        tibble::tibble(
          concept_id = as.character(top$concept_id %||% NA),
          concept_name = as.character(hit$concept_name),
          vocabulary_id = as.character(top$vocabulary_id %||% NA),
          concept_code = as.character(top$concept_code %||% NA),
          score = as.numeric(hit$score),
          record_count = as.numeric(top$record_count %||% NA)
        )
      }))
    }
    if (attempt == maxAttempts) {
      ParallelLogger::logWarn("Hecate lookup failed for '", term, "': ", conditionMessage(parsed))
    } else {
      Sys.sleep(stats::runif(1, 0.3, 1.2) * attempt)
    }
  }
  empty
}

`%||%` <- function(x, y) if (is.null(x) || length(x) == 0) y else x
