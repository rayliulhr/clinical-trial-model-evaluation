# Rscript --vanilla okita_organ_count.R path/to/oncotarget-09-18698-s002.xlsx
library(readxl)
library(digest)
library(jsonlite)
input <- commandArgs(trailingOnly = TRUE)
stopifnot(length(input) == 1)
expected <- "cc7431a2ab9691c736c33eaaf640f80ccbe40e7e3b6b0a9f04dbe95537289d0d"
stopifnot(identical(digest(input, algo = "sha256", file = TRUE), expected))
tab <- read_xlsx(input, skip = 1, col_types = rep("text", 26), .name_repair = "minimal")
stopifnot(identical(names(tab)[1:4], c("Sample ID", "Cohort", "Age", "Gender")), names(tab)[8] ==
  "number of metastasis", names(tab)[16] == "first-line chemotherapy", grepl("^PFS", names(tab)[18]),
  names(tab)[19] == "censored case", nrow(tab) == 193, length(unique(tab[[1]])) == 193)
num <- function(x) suppressWarnings(as.numeric(x))
regimen <- trimws(tab[[16]])
allowed <- c("FOLFIRI", "FOLFIRI+Bev", "FOLFIRI+Pmab", "FOLFOX", "FOLFOX+Bev", "IRIS", "IRIS+Bev",
  "others", "SOX", "SOX+Bev", "XELOX", "XELOX+Bev")
stopifnot(all(na.omit(regimen) %in% allowed), all(na.omit(tab[[4]]) %in% c("M", "F")), all(na.omit(tab[[19]]) %in%
  c("yes", "no")), all(na.omit(tab[[8]]) %in% c("1", "2", "3")))
dat <- data.frame(site = tab[[2]], age = num(tab[[3]]), male = as.integer(tab[[4]] == "M"),
  ox = as.integer(grepl("^(FOLFOX|XELOX|SOX)", regimen)), iri = as.integer(grepl("^(IRIS|FOLFIRI)",
    regimen)), biologic = as.integer(grepl("[+]Bev|[+]Pmab", regimen)), ge2 = as.integer(num(tab[[8]]) >=
    2), time = num(tab[[18]]), event = as.integer(tab[[19]] == "no"), folfox = regimen ==
    "FOLFOX")
stopifnot(all(dat$time[!is.na(dat$time)] >= 0), all(dat$site %in% c("TUH", "NCCH")), all(table(dat$site) ==
  c(93, 100)))
invalid <- !complete.cases(dat) | is.na(regimen)
# The first participant was previewed during schema inspection. The full-roster
# sensitivity below includes this participant. The source hash pins row order.
valid <- dat[!invalid, ]
main <- dat[!invalid & seq_len(nrow(tab)) > 1, ]
# Right-censor weights for the supplied cohort, with events before censoring at ties.
make_weights <- function(d, h = 6) {
  if (!nrow(d))
    stop("Empty cohort")
  g <- 1
  w <- numeric(nrow(d))
  y <- as.integer(d$event == 1 & d$time <= h)
  for (t in sort(unique(d$time[d$time <= h]))) {
    idx <- d$time == t
    e <- idx & d$event == 1
    n_c <- sum(idx & d$event == 0)
    w[e] <- 1/g
    if (n_c)
      g <- g * (1 - n_c/(sum(d$time >= t) - sum(e)))
  }
  if (g <= 0)
    stop("No censoring support")
  w[d$time > h] <- 1/g
  list(w = w, y = y, g = g)
}
stopifnot(isTRUE(all.equal(make_weights(data.frame(time = c(1, 2, 2, 9), event = c(1, 1, 0,
  0)))$w, c(1, 1, 0, 2))))
design <- function(d, plus) {
  x <- cbind(1, (d$age - 65)/10, d$male, d$ox, d$iri, d$biologic)
  if (plus)
    x <- cbind(x, d$ge2)
  x
}
fit_predict <- function(train, test, plus, training_weights) {
  w <- training_weights$w
  y <- training_weights$y
  x <- design(train, plus)
  fn <- function(b) {
    eta <- drop(x %*% b)
    sum(w * (pmax(eta, 0) + log1p(exp(-abs(eta))) - y * eta)) + sum(b[-1]^2)/2
  }
  gr <- function(b) drop(crossprod(x, w * (plogis(x %*% b) - y))) + c(0, b[-1])
  fit <- optim(rep(0, ncol(x)), fn, gr, method = "BFGS", control = list(maxit = 200, reltol = 1e-13))
  if (fit$convergence != 0 || any(!is.finite(fit$par)))
    stop("fit convergence")
  drop(plogis(design(test, plus) %*% fit$par))
}
one_direction <- function(train, test, plain_only = FALSE) {
  tw <- make_weights(train)
  if (plain_only)
    test <- test[test$folfox, ]
  ew <- make_weights(test)
  calc <- function(plus) {
    p <- fit_predict(train, test, plus, tw)
    c(brier = mean(ew$w * (ew$y - p)^2), calib_gap = mean(ew$w * ew$y) - mean(p))
  }
  a <- calc(FALSE)
  b <- calc(TRUE)
  c(n = nrow(test), events_through_six = sum(test$event == 1 & test$time <= 6), censored_through_six = sum(test$event ==
    0 & test$time <= 6), followed_beyond_six = sum(test$time > 6), censor_G_six = ew$g,
    base_brier = unname(a[1]), extended_brier = unname(b[1]), delta = unname(b[1] - a[1]),
    base_calibration_gap = unname(a[2]), extended_calibration_gap = unname(b[2]))
}
paired <- function(by_site, plain_only = FALSE) {
  a <- one_direction(by_site[["TUH"]], by_site[["NCCH"]], plain_only)
  b <- one_direction(by_site[["NCCH"]], by_site[["TUH"]], plain_only)
  pooled <- colSums(rbind(a["n"] * a, b["n"] * b))/(a["n"] + b["n"])
  counts <- c("n", "events_through_six", "censored_through_six", "followed_beyond_six")
  pooled[counts] <- a[counts] + b[counts]
  list(NCCH = a, TUH = b, pooled = pooled[names(pooled) != "censor_G_six"])
}
split_main <- split(main, main$site)
observed <- paired(split_main)
set.seed(261129)
captures <- replicate(1000, {
  samples <- lapply(split_main, function(d) d[sample.int(nrow(d), replace = TRUE), ])
  tryCatch(sapply(paired(samples), function(x) unname(x["delta"])), error = function(e) c(NCCH = NA_real_,
    TUH = NA_real_, pooled = NA_real_))
})
intervals <- apply(captures, 1, quantile, c(0.025, 0.975), na.rm = TRUE)
listify <- function(res) lapply(res, as.list)
output <- list(source_sha256 = expected, source_rows = nrow(tab), missing_or_invalid = as.list(table(factor(dat$site[invalid],
  levels = c("TUH", "NCCH")))), prespecified_preview_row_omitted = 1, main = listify(observed),
  bootstrap_complete = sum(colSums(!is.finite(captures)) == 0), bootstrap_total = 1000, bootstrap_95 = lapply(seq_len(ncol(intervals)),
    function(i) list(center = colnames(intervals)[i], lower = intervals[1, i], upper = intervals[2,
      i])), plain_FOLFOX_sensitivity = listify(paired(split_main, TRUE)), full_roster_sensitivity = listify(paired(split(valid,
    valid$site))), software = list(R = as.character(getRversion()), readxl = as.character(packageVersion("readxl"))))
cat(toJSON(output, pretty = TRUE, auto_unbox = TRUE, digits = 9), "\n")
