#
# --- Description -------------------------------------------------------------
#
# Puts together the graded runs of one iteration: runs/<iteration>/benchmark.json (the headline metrics of each run,
# side by side) and runs/<iteration>/suggestions.md (the reflections the model wrote in steps 2 and 3 of each run,
# what it found hard or missing).
#
# Usage: Rscript aggregate.R <iterationDir>

#
# --- Configuration -------------------------------------------------------------
#
args <- commandArgs(trailingOnly = TRUE)
if (length(args) != 1) stop("Usage: Rscript aggregate.R <iterationDir>")
iterationDir <- args[1]
ParallelLogger::clearLoggers()

#
# --- Input -------------------------------------------------------------
#
runDirs <- list.dirs(iterationDir, recursive = FALSE)
runDirs <- runDirs[file.exists(file.path(runDirs, "grading.json"))]
if (length(runDirs) == 0) stop("No graded run in ", iterationDir)
gradings <- lapply(runDirs, function(d) jsonlite::fromJSON(file.path(d, "grading.json"), simplifyVector = FALSE))
names(gradings) <- basename(runDirs)
ParallelLogger::logInfo("Read the grading of ", length(gradings), " runs: ", paste(names(gradings), collapse = ", "))

#
# --- Action -------------------------------------------------------------
#
summary <- lapply(gradings, function(g) {
  list(
    set = g$set, provider = g$provider, model = g$model, n_pairs = g$n_pairs,
    exact_rate = g$exact_rate, exact_rate_by_n = g$exact_rate_by_n,
    exact_or_same_group_rate = round(g$match$exact$rate + g$match$same_group$rate, 4),
    not_found_rate = g$match$not_found$rate,
    expected_in_candidates_rate = g$expected_in_candidates_rate,
    misses = g$misses,
    exact_by_confidence = lapply(g$by_confidence, function(x) list(n = x$n, exact = x$exact)),
    cost_usd = round(sum(unlist(g$cost_usd)), 4),
    seconds = if (is.null(g$timing)) NULL else sum(unlist(g$timing))
  )
})
benchmark <- list(iteration = basename(iterationDir), runs = summary)

reflections <- unlist(lapply(runDirs, function(d) {
  c(
    paste0("## ", basename(d)),
    unlist(lapply(c("2_GuessLoincName", "3_FindConceptId"), function(step) {
      f <- file.path(d, step, "reflections.md")
      if (!file.exists(f)) return(character(0))
      c("", paste0("### ", step), "", sub("^#", "####", readLines(f, warn = FALSE)))
    })),
    ""
  )
}))
suggestions <- c(
  paste0("# Suggestions of the models, ", basename(iterationDir)),
  "",
  "The reflections each run wrote per group in steps 2 and 3. A point that comes back in many groups weighs more.",
  "",
  reflections
)

#
# --- Output -------------------------------------------------------------
#
jsonlite::write_json(benchmark, file.path(iterationDir, "benchmark.json"), auto_unbox = TRUE, pretty = TRUE, null = "null")
writeLines(suggestions, file.path(iterationDir, "suggestions.md"))
ParallelLogger::logInfo("Wrote benchmark.json and suggestions.md to ", iterationDir)
