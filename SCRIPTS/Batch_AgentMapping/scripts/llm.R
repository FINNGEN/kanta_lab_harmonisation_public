#
# --- LLM helpers shared by the steps of Batch_AgentMapping --------------------
#
# - readSettings(): the settings of DATA/Batch_AgentMapping/settings.yaml.
# - makeLlmConfig(): the backend and model of the `llm` section of the settings.
# - makeClientFactory(): a zero-argument factory of a fresh chat client, for ellmer providers or for the
#   `claude` CLI (claudeClient.R). Both answer to set_system_prompt() / chat_structured() / get_cost().
# - renderMarkdownTable(): a data frame as a markdown table, for the prompts.
# - runGroups(): one LLM call per group, in parallel, cached per group (see below).
#
# Sourced by the step scripts and, by path, inside each parallel worker (workers are separate processes and
# inherit no sourced functions).

#
# --- Settings -------------------------------------------------------------------
#
readSettings <- function(settingsFile) {
  if (!file.exists(settingsFile)) stop("Settings file not found: ", settingsFile)
  yaml::read_yaml(settingsFile)
}

# The backend and model. provider: claude_code (the `claude` CLI, no key needed), google_vertex (Gemini on
# Vertex AI, credentials from the --env file), google_gemini, anthropic or openai (ellmer, API key from the
# environment).
makeLlmConfig <- function(settings, scriptsDir) {
  llm <- settings$llm
  provider <- llm$provider %||% "claude_code"
  defaultModel <- if (identical(provider, "claude_code")) "sonnet" else "gemini-2.5-pro"
  list(
    provider = provider,
    model = llm$model %||% defaultModel,
    workers = as.integer(llm$workers %||% 4L),
    timeoutSeconds = as.numeric(llm$timeout_seconds %||% 900),
    project = Sys.getenv("GOOGLE_CLOUD_PROJECT"),
    location = Sys.getenv("GOOGLE_CLOUD_LOCATION"),
    credentials = Sys.getenv("GOOGLE_APPLICATION_CREDENTIALS"),
    scriptsDir = scriptsDir
  )
}

`%||%` <- function(x, y) if (is.null(x) || length(x) == 0 || (length(x) == 1 && is.na(x))) y else x

#
# --- Client factory -------------------------------------------------------------
#
makeClientFactory <- function(config) {
  force(config)
  function() {
    if (identical(config$provider, "claude_code")) {
      if (!exists("makeClaudeClient", mode = "function")) source(file.path(config$scriptsDir, "claudeClient.R"))
      return(makeClaudeClient(config))
    }
    source(file.path(config$scriptsDir, "ellmerFix.R"), local = TRUE)
    if (nzchar(config$credentials)) Sys.setenv(GOOGLE_APPLICATION_CREDENTIALS = config$credentials)
    switch(config$provider,
      google_vertex = ellmer::chat_google_vertex(location = config$location, project_id = config$project, model = config$model),
      google_gemini = ellmer::chat_google_gemini(model = config$model),
      anthropic = ellmer::chat_anthropic(model = config$model),
      openai = ellmer::chat_openai(model = config$model),
      stop("Unsupported llm provider: ", config$provider)
    )
  }
}

#
# --- Prompts --------------------------------------------------------------------
#
# A value safe in a markdown table cell: a "|" would end the cell and shift every later column, and a newline
# would end the row.
escapeMarkdownCell <- function(x) {
  x |>
    gsub("|", "\\|", x = _, fixed = TRUE) |>
    gsub("\r?\n", " ", x = _)
}

renderMarkdownTable <- function(tbl) {
  tbl <- tbl |>
    dplyr::mutate(dplyr::across(dplyr::everything(), ~ escapeMarkdownCell(ifelse(is.na(.x), "", as.character(.x)))))
  paste(c(
    paste0("| ", paste(names(tbl), collapse = " | "), " |"),
    paste0("|", paste(rep("---", ncol(tbl)), collapse = "|"), "|"),
    apply(tbl, 1, function(r) paste0("| ", paste(r, collapse = " | "), " |"))
  ), collapse = "\n")
}

#
# --- Running the groups ---------------------------------------------------------
#
# One LLM call per item (list(gid, userMessage)). The answer of a group is cached in
# <cacheDir>/<gid>.json, with the exact prompt in <gid>_prompt.md and a hash of the system prompt, the user
# message, the schema, the provider and the model in <gid>.hash. A group is sent again only when it has no
# cached answer or its hash changed, so a rerun is free and an edited prompt, schema or model is never answered
# from a stale cache. Returns, per call made, ok / cost / error.
runOneGroup <- function(item, cacheDir, systemPrompt, type, llmConfig) {
  source(file.path(llmConfig$scriptsDir, "llm.R"), local = TRUE)
  gid <- item$gid
  writeLines(
    paste0("[System Prompt]\n", systemPrompt, "\n\n[Prompt]\n", item$userMessage),
    file.path(cacheDir, paste0(gid, "_prompt.md"))
  )
  maxAttempts <- 4L
  res <- NULL
  client <- NULL
  lastError <- NA_character_
  for (attempt in seq_len(maxAttempts)) {
    res <- tryCatch(
      {
        client <- makeClientFactory(llmConfig)()
        client$set_system_prompt(systemPrompt)
        client$chat_structured(item$userMessage, echo = "none", type = type)
      },
      error = function(e) {
        lastError <<- conditionMessage(e)
        NULL
      }
    )
    if (!is.null(res)) break
    if (attempt < maxAttempts) Sys.sleep(stats::runif(1, 0.5, 2.5) * attempt)
  }
  if (is.null(res)) {
    return(list(gid = gid, ok = FALSE, cost = 0, error = lastError))
  }
  jsonlite::write_json(res, file.path(cacheDir, paste0(gid, ".json")), auto_unbox = TRUE, pretty = TRUE)
  writeLines(item$hash, file.path(cacheDir, paste0(gid, ".hash")))
  cost <- tryCatch(as.numeric(client$get_cost()), error = function(e) NA_real_)
  list(gid = gid, ok = TRUE, cost = if (length(cost) == 0 || is.na(cost)) 0 else cost, error = NA_character_)
}

runGroups <- function(items, cacheDir, systemPrompt, type, llmConfig) {
  dir.create(cacheDir, showWarnings = FALSE, recursive = TRUE)
  typeText <- paste(utils::capture.output(print(type)), collapse = "\n")
  items <- lapply(items, function(item) {
    item$hash <- rlang::hash(list(systemPrompt, item$userMessage, typeText, llmConfig$provider, llmConfig$model))
    item
  })
  isCached <- vapply(items, function(item) {
    hashFile <- file.path(cacheDir, paste0(item$gid, ".hash"))
    file.exists(file.path(cacheDir, paste0(item$gid, ".json"))) && file.exists(hashFile) &&
      identical(readLines(hashFile, warn = FALSE), item$hash)
  }, logical(1))
  todo <- items[!isCached]
  ParallelLogger::logInfo(
    "Groups to send to the LLM: ", length(todo), " (", sum(isCached), " answered from the cache); ",
    llmConfig$provider, " ", llmConfig$model, ", ", llmConfig$workers, " workers"
  )
  if (length(todo) == 0) {
    return(invisible(list()))
  }
  results <- if (llmConfig$workers > 1 && length(todo) > 1) {
    cl <- ParallelLogger::makeCluster(min(llmConfig$workers, length(todo)))
    on.exit(ParallelLogger::stopCluster(cl), add = TRUE)
    ParallelLogger::clusterApply(
      cl, todo, runOneGroup,
      cacheDir = cacheDir, systemPrompt = systemPrompt, type = type, llmConfig = llmConfig, progressBar = TRUE
    )
  } else {
    lapply(todo, runOneGroup, cacheDir = cacheDir, systemPrompt = systemPrompt, type = type, llmConfig = llmConfig)
  }
  nOk <- sum(vapply(results, function(x) isTRUE(x$ok), logical(1)))
  cost <- sum(vapply(results, function(x) as.numeric(x$cost), numeric(1)), na.rm = TRUE)
  ParallelLogger::logInfo("Answered ", nOk, " of ", length(todo), " groups (cost USD ", sprintf("%.4f", cost), ")")
  failed <- Filter(function(x) !isTRUE(x$ok), results)
  if (length(failed) > 0) {
    tally <- sort(table(substr(vapply(failed, function(x) as.character(x$error), character(1)), 1, 300)), decreasing = TRUE)
    ParallelLogger::logError(length(failed), " group(s) failed; distinct reasons:")
    for (i in seq_along(tally)) ParallelLogger::logError("  [", tally[i], "x] ", names(tally)[i])
  }
  invisible(results)
}

# The cached answer of a group, or NULL.
readGroupAnswer <- function(cacheDir, gid) {
  f <- file.path(cacheDir, paste0(gid, ".json"))
  if (!file.exists(f)) {
    return(NULL)
  }
  tryCatch(jsonlite::read_json(f, simplifyVector = FALSE), error = function(e) NULL)
}

# A string field of an answer, "" and missing as NA.
answerString <- function(v) {
  if (is.null(v) || length(v) == 0) {
    return(NA_character_)
  }
  v <- trimws(as.character(v)[1])
  if (is.na(v) || !nzchar(v)) NA_character_ else v
}

# Keeps the answers whose row_id was sent, once each; logs the unknown, duplicated and missing ones.
guardAnswers <- function(answers, expectedRowIds) {
  unknown <- setdiff(answers$row_id, expectedRowIds)
  if (length(unknown) > 0) {
    ParallelLogger::logWarn(length(unknown), " returned row_id(s) were never sent; dropped")
    answers <- dplyr::filter(answers, row_id %in% expectedRowIds)
  }
  if (anyDuplicated(answers$row_id) > 0) {
    ParallelLogger::logWarn(sum(duplicated(answers$row_id)), " row_id(s) returned more than once; the first kept")
    answers <- dplyr::distinct(answers, row_id, .keep_all = TRUE)
  }
  missing <- setdiff(expectedRowIds, answers$row_id)
  if (length(missing) > 0) ParallelLogger::logWarn(length(missing), " row(s) got no answer")
  answers
}

# The reflections of the groups, one "# Group <id>" section each.
collectReflections <- function(cacheDir, gids) {
  sections <- lapply(gids, function(gid) {
    txt <- answerString(readGroupAnswer(cacheDir, gid)$reflection)
    if (is.na(txt)) NULL else paste0("# Group ", gid, "\n\n", txt, "\n")
  })
  paste(unlist(sections), collapse = "\n")
}
