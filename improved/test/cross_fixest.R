# Compares 02_did.py and 03_event.py with R's fixest on the MADE-UP panel. Prints only "ok" or "differs" per item.
# Usage: Rscript cross_fixest.R DIR   (DIR holds panel.csv, out/, out_full/ of run_tests.py)
suppressWarnings(suppressMessages(library(fixest)))
a <- commandArgs(TRUE)[1]
p <- read.csv(file.path(a, "panel.csv"))
t1 <- read.csv(file.path(a, "out/table12.csv")); t2 <- read.csv(file.path(a, "out_full/table12.csv"))
vars <- c("merges", "lines_k", "revert_rate", "bugfix_rate"); r <- NULL
for (w in c("a", "b")) {
  d <- if (w == "a") p else p[p$period != "beta_to_full", ]
  d$treat <- d$eligible * (if (w == "a") d$period != "pre_beta" else d$period == "post_full")
  for (i in 1:4) {
    f <- feols(as.formula(paste(vars[i], "~ treat | firm_id + week_index")), d, cluster = ~firm_id)
    s <- se(summary(f, cluster = ~firm_id, ssc = ssc(fixef.K = "full")))
    x <- t1[t1$panel == w, ][i, ]; y <- t2[t2$panel == w, ][i, ]
    r <- rbind(r, c(abs(coef(f) / x$coef - 1), abs(se(f) / x$se - 1), abs(s / y$se - 1),
                    abs(r2(f, "r2") - x$r2), abs(r2(f, "wr2") - x$within_r2)))
  }
}
e <- feols(merges ~ i(rel_week, eligible, ref = -1) | firm_id + week_index, p, cluster = ~firm_id)
ev <- read.csv(file.path(a, "out/event_merges.csv"))
g <- c(apply(r, 2, max), max(abs(coef(e) - ev$coef), abs(se(e) / ev$se - 1)))
n <- c("coefficients", "default standard errors", "standard errors with --ss full", "R2", "within R2", "event study")
cat(paste0(n, "|", ifelse(g < 1e-8, "ok", "differs")), sep = "\n")
