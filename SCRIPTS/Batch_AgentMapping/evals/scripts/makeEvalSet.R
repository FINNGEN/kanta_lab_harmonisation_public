#
# --- Description -------------------------------------------------------------
#
# Builds an eval set of evals.json: sets/<set-id>/codesToMap.tsv, the pairs to map with their expected answer.
# The source table is read from the set's base commit (git show), so the set is the same whatever the working tree
# holds. The steps read only TEST_NAME and MEASUREMENT_UNIT; the other columns are for grade.R.
#
# Usage: Rscript makeEvalSet.R <evalsDir> <setId>

#
# --- Configuration -------------------------------------------------------------
#
args <- commandArgs(trailingOnly = TRUE)
if (length(args) != 2) stop("Usage: Rscript makeEvalSet.R <evalsDir> <setId>")
evalsDir <- args[1]
setId <- args[2]

ParallelLogger::clearLoggers()
evals <- jsonlite::fromJSON(file.path(evalsDir, "evals.json"), simplifyVector = FALSE)
set <- Filter(function(s) s$id == setId, evals$sets)
if (length(set) != 1) stop("No set '", setId, "' in evals.json")
set <- set[[1]]
ParallelLogger::logInfo("Set ", set$id, ": ", set$selection, " of ", set$source, " at ", set$base_commit)

#
# --- Input -------------------------------------------------------------
#
text <- system2("git", c("show", paste0(set$base_commit, ":", set$source)), stdout = TRUE)
status <- attr(text, "status")
if (!is.null(status) && status != 0) stop("git show failed for ", set$base_commit, ":", set$source)
table <- readr::read_tsv(I(paste(text, collapse = "\n")), na = "", col_types = readr::cols(.default = readr::col_character()))
ParallelLogger::logInfo("Read ", nrow(table), " rows")

#
# --- Action -------------------------------------------------------------
#
# The step 5 table has one row per decile; one row per pair is kept.
if (set$selection != "mapping_status == MAPPED") stop("Unknown selection: ", set$selection)
codes <- table |>
  dplyr::filter(mapping_status == "MAPPED") |>
  dplyr::distinct(
    TEST_NAME, MEASUREMENT_UNIT, UNIT, n = as.numeric(n), harmonisation_values_status,
    expected_concept_id = concept_id, expected_concept_name = concept_name
  ) |>
  dplyr::arrange(dplyr::desc(n), TEST_NAME, MEASUREMENT_UNIT)
# A sample (`sample` of the set): whole analytes drawn at random (seed) until `pairs` pairs, so a pair keeps the codes
# of its analyte, its natural neighbours in a group. The analyte is the TEST_NAME without a 1-3 letter specimen
# prefix and without `-o`.
if (!is.null(set$sample)) {
  if (set$sample$by != "analyte") stop("Unknown sample by: ", set$sample$by)
  analyteOf <- function(x) sub("-o$", "", sub("^[a-z]{1,3}-", "", x))
  analytes <- codes |> dplyr::count(analyte = analyteOf(TEST_NAME), name = "n_pairs")
  set.seed(set$sample$seed)
  analytes <- analytes[sample(nrow(analytes)), ]
  keep <- analytes$analyte[seq_len(which(cumsum(analytes$n_pairs) >= set$sample$pairs)[1])]
  codes <- codes |> dplyr::filter(analyteOf(TEST_NAME) %in% keep)
  ParallelLogger::logInfo("Sampled ", length(keep), " analytes: ", nrow(codes), " pairs")
}
dup <- codes |> dplyr::count(TEST_NAME, MEASUREMENT_UNIT) |> dplyr::filter(n > 1)
if (nrow(dup) > 0) stop(nrow(dup), " pairs have more than one row after distinct")

#
# --- Output -------------------------------------------------------------
#
outDir <- file.path(evalsDir, "sets", setId)
dir.create(outDir, recursive = TRUE, showWarnings = FALSE)
outFile <- file.path(outDir, "codesToMap.tsv")
readr::write_tsv(codes, outFile, na = "")
ParallelLogger::logInfo(
  "Wrote ", nrow(codes), " pairs (", dplyr::n_distinct(codes$TEST_NAME), " TEST_NAMEs) to ", outFile
)
