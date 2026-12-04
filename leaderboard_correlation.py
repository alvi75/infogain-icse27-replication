"""TDS against nDCG across the ranked entries of the hidden-test leaderboard (Sec. V-A).

    python3 leaderboard_correlation.py        # needs numpy; reads the challenge repository (see README)

Ranked entries are those above the strongest baseline. The p-value is exact: the null distribution of
sum(d^2) over all 17! orderings is counted by dynamic programming over which ranks are already used.
"""
import csv
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.environ.get('CLARIFY_REPO') or os.path.join(HERE, '..', 'clarification-competition')
BOARD = os.path.join(CH, 'docs', 'data', 'private-leaderboard.csv')


def ranks(values):
    order = sorted(range(len(values)), key=lambda i: values[i])
    out = [0] * len(values)
    for r, i in enumerate(order, 1):
        out[i] = r
    return out


def count_at_most(n, cap):
    """Number of permutations of n ranks whose sum of squared displacements is <= cap."""
    layer = {0: np.zeros(cap + 1, dtype=np.int64)}
    layer[0][0] = 1
    for pos in range(n):
        nxt = {}
        for used, counts in layer.items():
            for r in range(n):
                if used >> r & 1:
                    continue
                cost = (pos - r) ** 2
                if cost > cap:
                    continue
                key = used | 1 << r
                if key not in nxt:
                    nxt[key] = np.zeros(cap + 1, dtype=np.int64)
                nxt[key][cost:] += counts[:cap + 1 - cost]
        layer = nxt
    return int(layer[(1 << n) - 1].sum())


def main():
    rows = list(csv.DictReader(open(BOARD)))
    best_baseline = max(float(r['tds']) for r in rows if r['is_baseline'].lower() == 'true')
    ranked = sorted((r for r in rows if r['is_baseline'].lower() != 'true' and float(r['tds']) > best_baseline),
                    key=lambda r: -float(r['tds']))
    n = len(ranked)
    tds = [float(r['tds']) for r in ranked]
    ndcg = [float(r['ndcg']) for r in ranked]
    if len(set(tds)) < n or len(set(ndcg)) < n:
        raise SystemExit('tied values: the exact test below assumes none')

    d2 = sum((a - b) ** 2 for a, b in zip(ranks(tds), ranks(ndcg)))
    rho = 1 - 6 * d2 / (n * (n * n - 1))
    # rho is symmetric around 0, so the lower tail of sum(d^2) mirrors the upper one
    top = n * (n * n - 1) // 3
    low_tail = min(d2, top - d2)
    p = 2 * count_at_most(n, low_tail) / math.factorial(n)

    print(f'{n} ranked entries (strongest baseline TDS {100 * best_baseline:.2f}%)')
    print(f'Spearman rho = {rho:.3f}, exact two-sided p = {p:.4f}')
    print(f'mean nDCG, ranks 1-6: {100 * sum(ndcg[:6]) / 6:.1f}%; ranks 7-{n}: {100 * sum(ndcg[6:]) / (n - 6):.1f}%')


if __name__ == '__main__':
    main()
