#
# Guesses the LOINC Long Common Name of every pair of codesGrouped.tsv, with one LLM call per group.
#
# The name is a search query, not a verdict: 3_FindConceptId sends it to Hecate and has the LLM choose among the
# real concepts that come back. So the prompt (systemPrompt.md) asks for a name whenever the code gives anything
# to work with, written the way LOINC writes it: <Component> [<Property>] in <System> by <Method>.
#
# Each call is the system prompt plus the rows of the group as a markdown table; the model returns, per row_id,
# only the guessed name (not the table back), and a short reflection on the group. The answers are cached per
# group (see runGroups() in ../../scripts/llm.R).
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
outDir <- args[3]
stepScriptsDir <- args[4]
sharedScriptsDir <- args[5]

source(file.path(sharedScriptsDir, "llm.R"))
settings <- readSettings(settingsFile)
llmConfig <- makeLlmConfig(settings, sharedScriptsDir)
systemPromptFile <- file.path(stepScriptsDir, "systemPrompt.md")
cacheDir <- file.path(outDir, "groupsCache")

ParallelLogger::clearLoggers()
ParallelLogger::logInfo("Configuration:")
ParallelLogger::logInfo("  settingsFile = ", settingsFile)
ParallelLogger::logInfo("  inputFile = ", inputFile)
ParallelLogger::logInfo("  outDir = ", outDir)
ParallelLogger::logInfo("  provider = ", llmConfig$provider, ", model = ", llmConfig$model, ", workers = ", llmConfig$workers)
ParallelLogger::logInfo("  systemPromptFile = ", systemPromptFile)

# One entry per row: the row_id echoed back as the join key, and the guessed name ("" when the code says
# nothing usable); plus a reflection on the group.
namesType <- ellmer::type_object(
  rows = ellmer::type_array(
    ellmer::type_object(
      row_id = ellmer::type_integer("The row_id of the input row, echoed exactly."),
      loinc_name_guess = ellmer::type_string(paste0(
        "The LOINC Long Common Name this code would have, spelled as LOINC spells it: ",
        "'<Component> [<Property>] in <System> by <Method>', e.g. 'Creatinine [Moles/volume] in Serum or Plasma'. ",
        "Empty only if the code carries no usable hint at all."
      ))
    ),
    "One entry per row of the input table, in the same order."
  ),
  reflection = ellmer::type_string("Short markdown reflection: gotchas, ambiguities and data problems specific to this group, and ideas to improve the process.")
)

# The columns shown to the model: everything about the test, and row_id as the key.
promptColumns <- c(
  "row_id", "TEST_NAME", "MEASUREMENT_UNIT", "UNIT", "n", "n_subjects", "unit_share", "evidence_level",
  "value_missing_p", "value_deciles", "reference_ranges", "test_outcome", "pos_neg_p", "LongName", "analyte_meaning", "prefix_meaning", "suffix_meaning"
)

#
# --- Input -------------------------------------------------------------
#
codes <- readr::read_tsv(inputFile, na = "", col_types = readr::cols(
  .default = readr::col_character(), row_id = readr::col_integer(), group_id = readr::col_integer()
))
ParallelLogger::logInfo("Read ", nrow(codes), " rows in ", dplyr::n_distinct(codes$group_id), " groups from ", inputFile)
systemPrompt <- paste(readLines(systemPromptFile, warn = FALSE), collapse = "\n")
ParallelLogger::logInfo("Read ", nchar(systemPrompt), " characters of system prompt")

#
# --- Action -------------------------------------------------------------
#
groupIds <- sort(unique(codes$group_id))
items <- lapply(groupIds, function(gid) {
  rows <- codes |> dplyr::filter(group_id == gid)
  list(
    gid = gid,
    userMessage = paste0(
      "Here is group ", gid, " of the table. Write the LOINC Long Common Name for every row.\n\n",
      renderMarkdownTable(dplyr::select(rows, dplyr::all_of(promptColumns))), "\n"
    )
  )
})
runGroups(items, cacheDir, systemPrompt, namesType, llmConfig)

answers <- purrr::map_dfr(groupIds, function(gid) {
  answer <- readGroupAnswer(cacheDir, gid)
  if (is.null(answer)) {
    ParallelLogger::logWarn("Group ", gid, " has no answer")
    return(NULL)
  }
  purrr::map_dfr(answer$rows, \(r) tibble::tibble(row_id = as.integer(r$row_id), loinc_name_guess = answerString(r$loinc_name_guess)))
})
answers <- guardAnswers(answers, codes$row_id)

result <- codes |>
  dplyr::left_join(answers, by = "row_id")
ParallelLogger::logInfo(sum(!is.na(result$loinc_name_guess)), " of ", nrow(result), " rows got a LOINC name guess")

#
# --- Output -------------------------------------------------------------
#
outFile <- file.path(outDir, "codesWithLoincNames.tsv")
readr::write_tsv(result, outFile, na = "")
ParallelLogger::logInfo("Wrote ", nrow(result), " rows to ", outFile)
reflectionsFile <- file.path(outDir, "reflections.md")
readr::write_lines(collectReflections(cacheDir, groupIds), reflectionsFile)
ParallelLogger::logInfo("Wrote the reflections of the groups to ", reflectionsFile)
