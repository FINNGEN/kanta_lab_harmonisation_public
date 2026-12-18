#
# Takes the pairs to map (codesToMap.tsv), gathers what is known about each one, and groups them by the string
# distance of their TEST_NAME, so the next steps send a group of similar codes to the LLM at once.
#
# - The pairs: the first `codes$n_codes` rows of the codes file (all when empty). Each is a TEST_NAME[MEASUREMENT_UNIT]
#   of kantaAgregatedTable.tsv; its UNIT is the fixed unit of unitFix.tsv, else MEASUREMENT_UNIT.
# - The evidence of each pair, from the Kanta summary: n, n_subjects, unit_share (the share of the records of
#   its TEST_NAME in this MEASUREMENT_UNIT), evidence_level (name+unit+values, name+unit, name+values or name),
#   value_missing_p, value_deciles, reference_ranges, test_outcome, pos_neg_p (the share of the records whose result
#   text reads as positive, negative, above or below a limit); and from 0_SourceLabelingData: the LongName (or, when
#   the full code is not in the national list, the analyte_meaning of its analyte part)
#   of the national lab code list, and the meaning of the prefix and of the suffix of the TEST_NAME. Nothing about
#   the current mappings is added.
# - The groups: each TEST_NAME gets a group_key, what it measures read from its spelling (the national analyte name
#   when known, else the code without its specimen prefix and `-o`). The distinct keys are clustered (Levenshtein
#   distance normalised by length, Ward linkage) and the dendrogram is walked from the root, cutting each branch
#   where it has at most `group_size` names and at most `max_rows` pairs (rows of the LLM table). group_path is the
#   path of child choices (1/2) from the root to the group; group_id numbers the groups in group_path order.
# - `n_groups` (optional): keep only that many groups, evenly spaced over the group_ids, to test on part of the pairs.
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
kantaFile <- args[2]
unitFixFile <- args[3]
sourceLabelingDir <- args[4]
outDir <- args[5]

settings <- yaml::read_yaml(settingsFile)
codesFile <- file.path(dirname(settingsFile), settings$codes$file)
nCodes <- if (is.null(settings$codes$n_codes)) NA_integer_ else as.integer(settings$codes$n_codes)
groupSize <- as.integer(settings$`1_GroupCodes`$group_size)
maxRows <- if (is.null(settings$`1_GroupCodes`$max_rows)) NA_integer_ else as.integer(settings$`1_GroupCodes`$max_rows)
nGroups <- if (is.null(settings$`1_GroupCodes`$n_groups)) NA_integer_ else as.integer(settings$`1_GroupCodes`$n_groups)
linkageMethod <- "ward.D2" # average linkage gives one giant cluster and singletons (chaining)

ParallelLogger::clearLoggers()
ParallelLogger::logInfo("Configuration:")
ParallelLogger::logInfo("  settingsFile = ", settingsFile)
ParallelLogger::logInfo("  codesFile = ", codesFile)
ParallelLogger::logInfo("  nCodes = ", if (is.na(nCodes)) "(all)" else nCodes)
ParallelLogger::logInfo("  groupSize = ", groupSize)
ParallelLogger::logInfo("  maxRows = ", if (is.na(maxRows)) "(no limit)" else maxRows)
ParallelLogger::logInfo("  nGroups = ", if (is.na(nGroups)) "(all)" else nGroups)
ParallelLogger::logInfo("  kantaFile = ", kantaFile)
ParallelLogger::logInfo("  unitFixFile = ", unitFixFile)
ParallelLogger::logInfo("  sourceLabelingDir = ", sourceLabelingDir)
ParallelLogger::logInfo("  outDir = ", outDir)

#
# --- Input -------------------------------------------------------------
#
codes <- readr::read_tsv(codesFile, na = "", col_types = readr::cols(.default = readr::col_character()))
ParallelLogger::logInfo("Read ", nrow(codes), " pairs from ", codesFile)
kanta <- readr::read_tsv(kantaFile, na = "", col_types = readr::cols(
  .default = readr::col_character(), n = readr::col_double(), n_subjects = readr::col_double(),
  value_missing_p = readr::col_double(), decile = readr::col_double(), decile_value = readr::col_double()
))
ParallelLogger::logInfo("Read ", nrow(kanta), " rows from ", kantaFile)
unitFix <- readr::read_tsv(unitFixFile, na = "", col_types = readr::cols(.default = readr::col_character()))
ParallelLogger::logInfo("Read ", nrow(unitFix), " rows from ", unitFixFile)
# Files from outside the project: the parser's own missing values.
labCodes <- readr::read_tsv(file.path(sourceLabelingDir, "lab_codes_kodistopalvely.tsv"), col_types = readr::cols(.default = readr::col_character()))
prefixes <- readr::read_tsv(file.path(sourceLabelingDir, "code_prefixes.tsv"), show_col_types = FALSE)
suffixes <- readr::read_tsv(file.path(sourceLabelingDir, "code_suffixes.tsv"), show_col_types = FALSE)
ParallelLogger::logInfo(
  "Read ", nrow(labCodes), " lab codes, ", nrow(prefixes), " prefixes and ", nrow(suffixes), " suffixes from ",
  sourceLabelingDir
)

#
# --- Action -------------------------------------------------------------
#
stopifnot(all(c("TEST_NAME", "MEASUREMENT_UNIT") %in% names(codes)))
codes <- codes |>
  dplyr::select(TEST_NAME, MEASUREMENT_UNIT) |>
  dplyr::distinct()
if (!is.na(nCodes) && nCodes < nrow(codes)) codes <- utils::head(codes, nCodes)

# 1. One row per pair of the Kanta summary, the deciles collapsed into one list.
formatNumber <- function(x) ifelse(is.na(x), "", format(signif(x, 4), scientific = FALSE, trim = TRUE, drop0trailing = TRUE))
pairs <- kanta |>
  dplyr::arrange(TEST_NAME, MEASUREMENT_UNIT, decile) |>
  dplyr::summarise(
    n = dplyr::first(n), n_subjects = dplyr::first(n_subjects), value_missing_p = dplyr::first(value_missing_p),
    value_deciles = if (all(is.na(decile_value))) NA_character_ else paste0("[", paste(formatNumber(decile_value[!is.na(decile_value)]), collapse = ", "), "]"),
    reference_ranges = {
      bins <- c(AF = dplyr::first(reference_range_AF), AM = dplyr::first(reference_range_AM),
                MF = dplyr::first(reference_range_MF), MM = dplyr::first(reference_range_MM))
      bins <- bins[!is.na(bins)]
      if (length(bins) == 0) NA_character_ else paste0(names(bins), bins, collapse = " ")
    },
    test_outcome = dplyr::first(test_outcome),
    test_pos_neg = dplyr::first(test_pos_neg),
    .by = c(TEST_NAME, MEASUREMENT_UNIT)
  ) |>
  dplyr::mutate(unit_share = sprintf("%.0f%%", 100 * n / sum(n)), .by = TEST_NAME)

# pos_neg_p: the share of the pair's records of each POS_NEG label (test_pos_neg counts over n), in the order POS,
# NEG, ABOVE, BELOW, e.g. "POS 4%, NEG 92%"; a share under 1% is written "<1%". Empty when the pair has none.
posNegShares <- function(counts, n) {
  vapply(seq_along(counts), function(i) {
    if (is.na(counts[i]) || counts[i] == "") return(NA_character_)
    m <- stringr::str_match_all(counts[i], "([^;\\[]+)\\[(\\d+)\\]")[[1]]
    share <- 100 * as.numeric(m[, 3]) / n[i]
    order <- order(match(m[, 2], c("POS", "NEG", "ABOVE", "BELOW")))
    paste0(m[order, 2], " ", ifelse(share[order] < 1, "<1", sprintf("%.0f", share[order])), "%", collapse = ", ")
  }, character(1))
}
pairs <- pairs |>
  dplyr::mutate(pos_neg_p = posNegShares(test_pos_neg, n)) |>
  dplyr::select(-test_pos_neg)

# 2. The pairs to map, with their evidence. A pair that is not in the Kanta summary is dropped.
selected <- codes |>
  dplyr::inner_join(pairs, by = c("TEST_NAME", "MEASUREMENT_UNIT"), na_matches = "na")
nNotInKanta <- nrow(codes) - nrow(selected)
if (nNotInKanta > 0) ParallelLogger::logWarn(nNotInKanta, " pair(s) of the codes file are not in the Kanta summary; dropped")
selected <- selected |>
  dplyr::left_join(
    unitFix |> dplyr::select(TEST_NAME, MEASUREMENT_UNIT, FIXED_UNIT = UNIT),
    by = c("TEST_NAME", "MEASUREMENT_UNIT"), na_matches = "na"
  ) |>
  dplyr::mutate(
    UNIT = dplyr::if_else(is.na(FIXED_UNIT), MEASUREMENT_UNIT, FIXED_UNIT),
    evidence_level = dplyr::case_when(
      !is.na(UNIT) & !is.na(value_deciles) ~ "name+unit+values",
      !is.na(UNIT) ~ "name+unit",
      !is.na(value_deciles) ~ "name+values",
      TRUE ~ "name"
    )
  ) |>
  dplyr::select(-FIXED_UNIT)
ParallelLogger::logInfo(
  nrow(selected), " pairs to map (", sum(dplyr::coalesce(selected$UNIT != selected$MEASUREMENT_UNIT, !is.na(selected$UNIT))),
  " with a unit fixed by unitFix.tsv); evidence levels: ",
  paste(names(table(selected$evidence_level)), table(selected$evidence_level), sep = " ", collapse = ", ")
)

# 3. What the national code list says: the LongName (TEST_NAME = the Abbreviation in lower case, no spaces; the
#    distinct LongNames of an abbreviation joined with "; "), the prefix (1 or 2 letters before a "-", the longer
#    wins) and the suffix (the longest id of code_suffixes.tsv that ends the TEST_NAME).
longNames <- labCodes |>
  dplyr::mutate(abbreviation = tolower(gsub(" ", "", Abbreviation, fixed = TRUE))) |>
  dplyr::filter(!is.na(abbreviation), abbreviation != "") |>
  dplyr::summarise(LongName = paste(unique(LongName), collapse = "; "), .by = abbreviation)
# The analyte part of the national abbreviations (after the specimen prefix: `P -Bil-Kj` -> `bil-kj`) with the
# analyte part of their LongName (`P -Bilirubiini, konjugoitu` -> `Bilirubiini, konjugoitu`; the prefix of the
# abbreviation is stripped from the LongName, so a name like `C-reaktiivinen` is kept whole). It decodes a code whose
# full abbreviation is not in the list (another or no prefix, e.g. `ab-k`, `crp`): analyte_meaning, only for the
# pairs with no LongName. Taken from the national list only, never from the mappings.
nationalAnalytes <- labCodes |>
  dplyr::filter(!is.na(Abbreviation), !is.na(LongName)) |>
  dplyr::mutate(
    abbreviation = tolower(gsub(" ", "", Abbreviation, fixed = TRUE)),
    prefix = ifelse(grepl("-", abbreviation, fixed = TRUE), sub("-.*$", "", abbreviation), ""),
    analyte = ifelse(prefix != "" | grepl("^-", abbreviation), sub("^[^-]*-", "", abbreviation), abbreviation),
    analyte_name = trimws(ifelse(
      prefix != "" & tolower(substr(gsub(" ", "", LongName, fixed = TRUE), 1, nchar(prefix) + 1)) == paste0(prefix, "-"),
      sub("^[^-]*-", "", LongName), LongName
    ))
  ) |>
  dplyr::filter(analyte != "") |>
  dplyr::summarise(analyte_meaning = paste(unique(analyte_name), collapse = "; "), .by = analyte)
prefixMeanings <- prefixes |>
  dplyr::summarise(prefix_meaning = paste(unique(prefix_meaning), collapse = "; "), .by = id)
suffixMeanings <- suffixes |>
  dplyr::summarise(suffix_meaning = paste(unique(suffix_meaning), collapse = "; "), .by = id)
prefix2 <- ifelse(substr(selected$TEST_NAME, 3, 3) == "-", substr(selected$TEST_NAME, 1, 2), NA_character_)
prefix1 <- ifelse(substr(selected$TEST_NAME, 2, 2) == "-", substr(selected$TEST_NAME, 1, 1), NA_character_)
suffixMeaning <- rep(NA_character_, nrow(selected))
nch <- nchar(selected$TEST_NAME)
for (len in sort(unique(nchar(suffixMeanings$id)), decreasing = TRUE)) {
  atLength <- suffixMeanings[nchar(suffixMeanings$id) == len, ]
  ending <- ifelse(nch >= len, substr(selected$TEST_NAME, nch - len + 1, nch), NA_character_)
  suffixMeaning <- dplyr::coalesce(suffixMeaning, atLength$suffix_meaning[match(ending, atLength$id)])
}
selected <- selected |>
  dplyr::mutate(
    LongName = longNames$LongName[match(TEST_NAME, longNames$abbreviation)],
    prefix_meaning = dplyr::coalesce(
      prefixMeanings$prefix_meaning[match(prefix2, prefixMeanings$id)],
      prefixMeanings$prefix_meaning[match(prefix1, prefixMeanings$id)]
    ),
    suffix_meaning = suffixMeaning,
    analyte = ifelse(grepl("^[a-z]{1,3}-", TEST_NAME), sub("^[a-z]{1,3}-", "", TEST_NAME), TEST_NAME),
    analyte_meaning = dplyr::if_else(
      is.na(LongName), nationalAnalytes$analyte_meaning[match(analyte, nationalAnalytes$analyte)], NA_character_
    )
  ) |>
  dplyr::select(-analyte)
ParallelLogger::logInfo(
  sum(!is.na(selected$LongName)), " pairs with a LongName, ", sum(!is.na(selected$analyte_meaning)),
  " more with an analyte_meaning, ", sum(!is.na(selected$prefix_meaning)), " with a prefix, ",
  sum(!is.na(selected$suffix_meaning)), " with a suffix"
)

# 4. The group key of each TEST_NAME: what the code measures, read from its spelling. The national analyte name
#    when the national list knows the code (the analyte part of its LongName, else of the analyte part of the code),
#    otherwise the analyte part of the code (without a specimen prefix of code_prefixes.tsv and without `-o`). So
#    `p-krea`, `u-krea` and `fp-krea` share the key `kreatiniini`, and `b-pvk` gets that of its national name.
#    The national names are lower-cased with only their letters and digits.
nationalNameOf <- labCodes |>
  dplyr::filter(!is.na(Abbreviation), !is.na(LongName)) |>
  dplyr::mutate(
    abbreviation = tolower(gsub(" ", "", Abbreviation, fixed = TRUE)),
    prefix = ifelse(grepl("-", abbreviation, fixed = TRUE), sub("-.*$", "", abbreviation), ""),
    analyte = ifelse(prefix != "" | grepl("^-", abbreviation), sub("^[^-]*-", "", abbreviation), abbreviation),
    analyte_name = trimws(ifelse(
      prefix != "" & tolower(substr(gsub(" ", "", LongName, fixed = TRUE), 1, nchar(prefix) + 1)) == paste0(prefix, "-"),
      sub("^[^-]*-", "", LongName), LongName
    ))
  )
byAbbreviation <- nationalNameOf |> dplyr::summarise(analyte_name = dplyr::first(analyte_name), .by = abbreviation)
byAnalyte <- nationalNameOf |>
  dplyr::filter(analyte != "") |>
  dplyr::summarise(analyte_name = dplyr::first(analyte_name), .by = analyte)
specimenPrefixes <- tolower(prefixes$id)
analytePart <- function(x) {
  hasPrefix <- grepl("^[a-z]{1,3}-", x) & sub("-.*$", "", x) %in% specimenPrefixes
  x[hasPrefix] <- sub("^[a-z]{1,3}-", "", x[hasPrefix])
  sub("-o$", "", sub("^-", "", x))
}
groupKeyOf <- function(testNames) {
  analyte <- analytePart(testNames)
  national <- dplyr::coalesce(
    byAbbreviation$analyte_name[match(testNames, byAbbreviation$abbreviation)],
    byAnalyte$analyte_name[match(analyte, byAnalyte$analyte)]
  )
  national <- tolower(gsub("[^[:alnum:]\u00e4\u00f6\u00e5\u00c4\u00d6\u00c5]", "", national))
  dplyr::if_else(is.na(national) | national == "", analyte, national)
}

# 5. The groups. The distinct keys are clustered by their Levenshtein distance divided by the length of the longer
#    key (so one letter apart weighs more in a short key), with Ward linkage, and the dendrogram is walked from the
#    root, cutting each branch where it holds at most `group_size` TEST_NAMEs and at most `max_rows` pairs (a key
#    counts its TEST_NAMEs and pairs). A key is never split, so a key over either limit is a group of its own.
names <- sort(unique(selected$TEST_NAME))
nameKeys <- tibble::tibble(TEST_NAME = names, group_key = groupKeyOf(names))
keys <- nameKeys |>
  dplyr::left_join(dplyr::count(selected, TEST_NAME, name = "n_rows"), by = "TEST_NAME") |>
  dplyr::summarise(n_names = dplyr::n(), n_rows = sum(n_rows), .by = group_key) |>
  dplyr::arrange(group_key)
rowLimit <- if (is.na(maxRows)) Inf else maxRows
fits <- function(names, rows) names <= groupSize && rows <= rowLimit
nKeys <- nrow(keys)
ParallelLogger::logInfo(
  length(names), " TEST_NAMEs have ", nKeys, " group keys (", sum(nameKeys$group_key != analytePart(nameKeys$TEST_NAME)),
  " TEST_NAMEs keyed by a national analyte name)"
)
if (fits(sum(keys$n_names), sum(keys$n_rows)) || nKeys == 1) {
  keyGroups <- tibble::tibble(group_key = keys$group_key, group_path = "1")
} else {
  distances <- utils::adist(keys$group_key)
  distances <- distances / pmax(outer(nchar(keys$group_key), nchar(keys$group_key), pmax), 1)
  hc <- stats::hclust(stats::as.dist(distances), method = linkageMethod)
  # hc$merge[p, ]: the two children of merge p; -j is the key j, q > 0 the merge q (always q < p).
  subtreeSize <- integer(nKeys - 1)
  subtreeRows <- integer(nKeys - 1)
  childSize <- function(node) if (node < 0) keys$n_names[-node] else subtreeSize[node]
  childRows <- function(node) if (node < 0) keys$n_rows[-node] else subtreeRows[node]
  for (p in seq_len(nKeys - 1)) {
    subtreeSize[p] <- childSize(hc$merge[p, 1]) + childSize(hc$merge[p, 2])
    subtreeRows[p] <- childRows(hc$merge[p, 1]) + childRows(hc$merge[p, 2])
  }
  leavesUnder <- function(node) {
    stack <- node
    leaves <- integer(0)
    while (length(stack) > 0) {
      top <- stack[length(stack)]
      stack <- stack[-length(stack)]
      if (top < 0) leaves <- c(leaves, -top) else stack <- c(stack, hc$merge[top, 1], hc$merge[top, 2])
    }
    leaves
  }
  stack <- list(list(node = nKeys - 1, path = ""))
  groups <- list()
  while (length(stack) > 0) {
    top <- stack[[length(stack)]]
    stack[[length(stack)]] <- NULL
    if (top$node < 0 || fits(childSize(top$node), childRows(top$node))) {
      groups[[length(groups) + 1]] <- tibble::tibble(
        group_key = keys$group_key[leavesUnder(top$node)], group_path = if (nzchar(top$path)) top$path else "1"
      )
    } else {
      prefix <- if (nzchar(top$path)) paste0(top$path, ".") else ""
      stack[[length(stack) + 1]] <- list(node = hc$merge[top$node, 1], path = paste0(prefix, "1"))
      stack[[length(stack) + 1]] <- list(node = hc$merge[top$node, 2], path = paste0(prefix, "2"))
    }
  }
  keyGroups <- dplyr::bind_rows(groups)
}
nameGroups <- nameKeys |> dplyr::inner_join(keyGroups, by = "group_key")
nameGroups <- nameGroups |>
  dplyr::mutate(group_id = match(group_path, sort(unique(group_path))))
groupSizes <- table(nameGroups$group_id)
groupRows <- table(nameGroups$group_id[match(selected$TEST_NAME, nameGroups$TEST_NAME)])
nOver <- sum(groupSizes > groupSize | groupRows > rowLimit)
if (nOver > 0) {
  ParallelLogger::logWarn(nOver, " group(s) over group_size or max_rows: one group_key with more names or rows, never split")
}
ParallelLogger::logInfo(
  "Grouped ", length(names), " TEST_NAMEs into ", length(groupSizes), " groups of at most ", groupSize, " names and ", rowLimit, " rows",
  " (names: median ", stats::median(groupSizes), ", max ", max(groupSizes),
  "; rows: median ", stats::median(groupRows), ", max ", max(groupRows), ")"
)

result <- selected |>
  dplyr::inner_join(nameGroups, by = "TEST_NAME") |>
  dplyr::arrange(group_id, TEST_NAME, UNIT) |>
  dplyr::mutate(row_id = dplyr::row_number()) |>
  dplyr::select(
    row_id, group_id, TEST_NAME, MEASUREMENT_UNIT, UNIT, n, n_subjects, unit_share, evidence_level,
    value_missing_p, value_deciles, reference_ranges, test_outcome, pos_neg_p, LongName, analyte_meaning, prefix_meaning,
    suffix_meaning, group_key, group_path
  )

# A test on part of the pairs: `n_groups` groups, evenly spaced over the group_ids so they cover the whole
# dendrogram. The groups, group_id and row_id are those of the full run, so the answers of a group are the same
# (and cached) whether it is sent alone or with all the others.
if (!is.na(nGroups) && nGroups < length(groupSizes)) {
  keep <- unique(round(seq(1, length(groupSizes), length.out = nGroups)))
  result <- result |> dplyr::filter(group_id %in% keep)
  ParallelLogger::logInfo("Kept ", length(keep), " of ", length(groupSizes), " groups (n_groups): ", nrow(result), " rows")
}

#
# --- Output -------------------------------------------------------------
#
outFile <- file.path(outDir, "codesGrouped.tsv")
readr::write_tsv(result, outFile, na = "")
ParallelLogger::logInfo(
  "Wrote ", nrow(result), " rows (", dplyr::n_distinct(result$TEST_NAME), " TEST_NAMEs, ", dplyr::n_distinct(result$group_id),
  " groups) to ", outFile
)
