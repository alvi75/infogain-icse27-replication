# TDS against nDCG across the ranked entries of the hidden-test leaderboard (Section IV-A).
# Ranked entries are those above the strongest baseline. Reads the organizers' leaderboard from a clone of the
# challenge repository (CLARIFY_REPO, default ../clarification-competition), writes
# stats/leaderboard_correlation_RESULTS.txt. Run from the repository root:  Rscript stats/leaderboard_correlation.R

rm(list=ls())

repo <- Sys.getenv("CLARIFY_REPO", "../clarification-competition")
board <- read.csv(file.path(repo, "docs", "data", "private-leaderboard.csv"), header=TRUE)
out_file <- "stats/leaderboard_correlation_RESULTS.txt"

baselines <- board[board$is_baseline == "true", ]
entries <- board[board$is_baseline != "true", ]
ranked <- entries[entries$tds > max(baselines$tds), ]
ranked <- ranked[order(-ranked$tds), ]
n <- nrow(ranked)
stopifnot(!anyDuplicated(ranked$tds), !anyDuplicated(ranked$ndcg))  # the exact test below assumes no ties

# ============== EXACT SPEARMAN TEST ==============
# Number of permutations of n ranks whose sum of squared displacements is at most cap. Positions are filled in
# order; a state is the set of ranks already used (a bit mask) and holds one count per partial sum.
count_at_most <- function(n, cap) {
  all_masks <- 0:(2^n - 1)
  size <- integer(2^n)
  for (r in 0:(n - 1)) size <- size + (bitwAnd(all_masks, bitwShiftL(1L, r)) != 0)
  row_of <- integer(2^n)            # row of each mask in its layer's count matrix
  row_of[1] <- 1L
  prev <- matrix(c(1, rep(0, cap)), nrow=1)
  for (k in 1:n) {
    masks <- all_masks[size == k]
    pos <- k - 1
    cur <- matrix(0, nrow=length(masks), ncol=cap + 1)
    for (i in seq_along(masks)) {
      acc <- numeric(cap + 1)
      for (r in 0:(n - 1)) {
        bit <- bitwShiftL(1L, r)
        if (bitwAnd(masks[i], bit) == 0) next
        cost <- (pos - r)^2
        if (cost > cap) next
        from <- prev[row_of[bitwXor(masks[i], bit) + 1], ]
        acc[(cost + 1):(cap + 1)] <- acc[(cost + 1):(cap + 1)] + from[1:(cap + 1 - cost)]
      }
      cur[i, ] <- acc
    }
    row_of[masks + 1] <- seq_along(masks)
    prev <- cur
  }
  return(sum(prev[1, ]))
}

d2 <- sum((rank(ranked$tds) - rank(ranked$ndcg))^2)
rho <- 1 - 6 * d2 / (n * (n^2 - 1))
top <- n * (n^2 - 1) / 3                    # largest possible sum of squared displacements
low_tail <- min(d2, top - d2)               # rho is symmetric around 0
p_exact <- 2 * count_at_most(n, low_tail) / factorial(n)
r_check <- cor.test(ranked$tds, ranked$ndcg, method="spearman", exact=TRUE)

sink(out_file)
cat(sprintf("Hidden-test leaderboard: %d ranked entries (strongest baseline TDS %.2f%%)\n", n, 100 * max(baselines$tds)))
cat(sprintf("Spearman rho = %.3f, exact two-sided p = %.5f\n", rho, p_exact))
cat(sprintf("cor.test, exact=TRUE (algorithm AS 89): p = %.5f\n", r_check$p.value))
cat(sprintf("mean nDCG, ranks 1-6: %.1f%%; ranks 7-%d: %.1f%%\n", 100 * mean(ranked$ndcg[1:6]), n, 100 * mean(ranked$ndcg[7:n])))
sink()

cat(readLines(out_file), sep="\n")
