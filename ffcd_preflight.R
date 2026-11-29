# Rscript --vanilla ffcd_preflight.R [local-colorectal.rda]
# Reads public FFCD 2000-05 data. Standard output contains aggregate JSON only.
# With no argument, downloads the pinned CRAN mirror object to a temporary file.
preflight <- function(args) {
  if (length(args) > 1L) stop("Usage: ffcd_preflight.R [local-colorectal.rda]")
  if (!requireNamespace("digest", quietly = TRUE) ||
      !requireNamespace("jsonlite", quietly = TRUE)) stop("Install digest and jsonlite")

  source_url <- "https://raw.githubusercontent.com/cran/frailtypack/9748ae2fc38984e5fa6d028611a624785637b21d/data/colorectal.rda"
  expected <- "65cd6fd5a97cbaab6742ceda6df32ba92c12ed5dba4a793526ca6bc05ef8966c"
  path <- if (length(args)) args[[1L]] else tempfile(fileext = ".rda")
  if (!length(args)) {
    on.exit(unlink(path), add = TRUE)
    utils::download.file(source_url, path, mode = "wb", quiet = TRUE)
  }
  sha <- digest::digest(file = path, algo = "sha256", serialize = FALSE)
  if (!identical(sha, expected)) stop("RDA digest differs; review the release before use.")

  box <- new.env(parent = emptyenv())
  if (!identical(load(path, envir = box), "colorectal")) stop("Unexpected object")
  tab <- box$colorectal
  baseline <- c("id", "treatment", "age", "who.PS", "prev.resection")
  if (!all(baseline %in% names(tab))) stop("Required baseline column missing")
  # Lists endpoint column names, without selecting or summarizing their values.
  b <- unique(tab[baseline])
  if (anyNA(b$id) || anyDuplicated(b$id)) stop("Missing ID or conflicting baseline records")
  counts <- table(b$treatment, useNA = "ifany")
  first_regimen <- c(S = "LV5FU2", C = "FOLFOX6")
  if (anyNA(b$treatment) || !all(as.character(b$treatment) %in% names(first_regimen))) {
    stop("Unmapped assigned arm")
  }
  exact_match <- first_regimen[as.character(b$treatment)] == "FOLFOX4"
  list(
    trial = "FFCD 2000-05 / NCT00126256",
    source_url = source_url, sha256 = sha, bytes = unname(file.info(path)$size),
    interval_rows = nrow(tab), unique_patients = nrow(b), schema = names(tab),
    assigned_arm_patients = as.list(counts),
    missing_baseline_counts = as.list(colSums(is.na(b))),
    released_age_labels = levels(b$age), released_WHO_PS_labels = levels(b$who.PS),
    source_arms = c(S = "Sequential: LV5FU2 first", C = "Combination: FOLFOX6 first"),
    exact_first_line_FOLFOX4_alone_patients = sum(exact_match),
    outcome_value_columns_selected = 0L, patient_predictions_produced = 0L
  )
}
cat(jsonlite::toJSON(preflight(commandArgs(trailingOnly = TRUE)),
                     auto_unbox = TRUE, pretty = TRUE), "\n", sep = "")
