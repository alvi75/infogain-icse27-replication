# Paired tests behind Table II and the intervals quoted in Sections III and IV.
# Reads data/paired/*.csv (written by export_pairs.py), writes stats/paired_tests_RESULTS.txt.
# Run from the repository root:  Rscript stats/paired_tests.R

rm(list=ls())
options(width=200)

pair_dir <- "data/paired"
out_file <- "stats/paired_tests_RESULTS.txt"

# ============== HELPER FUNCTIONS ==============

# exact two-sided McNemar test: binomial test on the tasks that only one arm passes
mcnemar_exact <- function(wins, losses) {
  if (wins + losses == 0) {
    return(1)
  }
  return(binom.test(min(wins, losses), wins + losses, p=0.5)$p.value)
}

# 95% percentile interval of the mean TDS difference; problems are resampled, each with all its tasks
boot_ci <- function(diff, problem, draws=4000, seed=7) {
  by_problem <- split(diff, problem)
  problems <- names(by_problem)
  set.seed(seed)
  means <- replicate(draws, mean(unlist(by_problem[sample(problems, length(problems), replace=TRUE)], use.names=FALSE)))
  means <- sort(means)
  return(c(means[floor(0.025 * draws) + 1], means[floor(0.975 * draws)]))
}

run_pair <- function(name) {
  d <- read.csv(file.path(pair_dir, paste0(name, ".csv")), header=TRUE)
  diff <- d$a_tds - d$b_tds
  wins <- sum(d$a_pass == 1 & d$b_pass == 0)
  losses <- sum(d$a_pass == 0 & d$b_pass == 1)
  ci <- boot_ci(diff, d$problem)
  return(data.frame(
    comparison=name,
    tasks=nrow(d),
    problems=length(unique(d$problem)),
    diff_pts=round(100 * mean(diff), 2),
    ci_low=round(100 * ci[1], 2),
    ci_high=round(100 * ci[2], 2),
    wins=wins,
    losses=losses,
    p_mcnemar=signif(mcnemar_exact(wins, losses), 3)
  ))
}

# ============== RUN ==============
names <- sub("\\.csv$", "", sort(list.files(pair_dir, pattern="\\.csv$")))
results <- do.call(rbind, lapply(names, run_pair))

sink(out_file)
cat("Paired TDS differences (points), a minus b; 95% bootstrap interval over problems (4,000 draws, seed 7);\n")
cat("exact McNemar p on the tasks only one arm passes. R ", R.version$major, ".", R.version$minor, "\n\n", sep="")
print(results, row.names=FALSE)
sink()

print(results, row.names=FALSE)
