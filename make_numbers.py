"""Recompute the paper's numbers from the run files and write data/numbers.json.
Paired comparisons drop Mbpp/850 and Mbpp/876 (same prompt twice, different hidden lists)."""

import csv
import glob
import json
import math
import os
import random
import re
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
R = HERE  # our run files live in runs/ next to this script
# the organizers' task data and leaderboards come from a clone of the challenge repository
CH = os.environ.get("CLARIFY_REPO") or os.path.join(HERE, "..", "clarification-competition")
W = math.log(10) / math.log(11)  # TDS of a pass after one question

VAL = {
    "v9": "runs/validation/1_TRQ",
    "v13": "runs/validation/2_RBA",
    "v14": "runs/validation/other_versions/v14",
    "v14b": "runs/validation/3_GRB",
}
FRESH = {
    "v9": "runs/training_grb_vs_trq/1_TRQ",
    "v13": "runs/training_grb_vs_trq/2_RBA",
    "v14b": "runs/training_grb_vs_trq/3_GRB",
    "v14b_norules": "runs/training_grb_vs_trq/3_GRB_no_coding_rules",
}
# same code run twice on 382 validation tasks: a draft of ours and ContrastiveClarifier
REPEATS = {
    "disc_v10_r1": "runs/repeat_runs/infogain_draft_run1",
    "disc_v10_r2": "runs/repeat_runs/infogain_draft_run2",
    "disc_dinh_r1": "runs/repeat_runs/contrastive_clarifier_run1",
    "disc_dinh_r2": "runs/repeat_runs/contrastive_clarifier_run2",
}
DEF = re.compile(r"\bdef\s+\w+\s*\(")


def key(task_id, prompt):
    # the loader adds a trailing newline to MBPP prompts; inner whitespace separates real tasks
    return task_id, prompt.rstrip()


def load(base):
    gens = {key(g["task_id"], g["prompt"]): g for g in map(json.loads, open(f"{R}/{base}.jsonl"))}
    rows = {}
    results = [json.loads(line) for line in open(f"{R}/{base}_results.jsonl")]
    seen = Counter(key(r["task_id"], r["prompt"]) for r in results)
    for r in results:
        k = key(r["task_id"], r["prompt"])
        if seen[k] > 1:
            continue  # duplicate prompt: cannot be paired
        hist = r["clarification_history"] or []
        ok = str(r["success"]) == "True"
        g = gens.get(k, {})
        rows[k] = {
            "ok": ok,
            "tds": ok * math.log(10) / math.log(10 + len(hist)),
            "grade": str(hist[0][2]) if hist else "none",
            "question": hist[0][0] if hist else "",
            "answer": hist[0][3] if hist else "",
            "has_def": bool(DEF.search(r["prompt"])),
            "cost": g.get("prompt_cost", 0) + g.get("clarification_cost", 0),
        }
    return rows


def interval(diff, draws=4000, seed=7):
    by = defaultdict(list)
    for k, d in diff.items():
        by[k[0]].append(d)
    probs = sorted(by)
    rng = random.Random(seed)
    means = []
    for _ in range(draws):
        vals = [d for p in (rng.choice(probs) for _ in probs) for d in by[p]]
        means.append(sum(vals) / len(vals))
    means.sort()
    return means[int(0.025 * draws)], means[int(0.975 * draws) - 1]


def mcnemar(wins, losses):
    """Exact two-sided McNemar test: binomial on the tasks only one arm passes (Table II)."""
    from math import comb

    n, k = wins + losses, min(wins, losses)
    return min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2**n) if n else 1.0


def paired(a, b, keys):
    diff = {k: a[k]["tds"] - b[k]["tds"] for k in keys}
    lo, hi = interval(diff)
    return {
        "rows": len(keys),
        "problems": len({k[0] for k in keys}),
        "diff_pts": round(100 * sum(diff.values()) / len(diff), 2),
        "ci_pts": [round(100 * lo, 2), round(100 * hi, 2)],
        "wins": sum(a[k]["ok"] and not b[k]["ok"] for k in keys),
        "losses": sum(b[k]["ok"] and not a[k]["ok"] for k in keys),
    } | {"mcnemar_p": mcnemar(sum(a[k]["ok"] and not b[k]["ok"] for k in keys), sum(b[k]["ok"] and not a[k]["ok"] for k in keys))}


def summary(rows, keys=None):
    keys = keys or list(rows)
    n = len(keys)
    return {
        "rows": n,
        "tds_pct": round(100 * sum(rows[k]["tds"] for k in keys) / n, 2),
        "pass": sum(rows[k]["ok"] for k in keys),
        "pass_pct": round(100 * sum(rows[k]["ok"] for k in keys) / n, 2),
        "good_question_pct": round(100 * sum(rows[k]["grade"] == "3" for k in keys) / n, 2),
    }


def eval_table(base):
    """The official scoring script's table at the end of the evaluation log (all 770 rows)."""
    out = {}
    for line in open(f"{R}/{base}_eval.log").read().splitlines()[-12:]:
        m = re.match(r"[│┃]\s*(.+?)\s*[│┃]\s*([0-9.]+)%?\s*[│┃]", line)
        if m:
            out[m.group(1)] = float(m.group(2))
    return out


def raw_metrics(base):
    """TDS, pass and rating over all rows of a results file, as the scoring script computes them."""
    rows = [json.loads(line) for line in open(f"{R}/{base}_results.jsonl")]
    tds = good = ok = 0
    for r in rows:
        hist = r.get("clarification_history") or []
        passed = str(r.get("success")) == "True"
        ok += passed
        tds += passed * math.log(10) / math.log(10 + len(hist))
        good += bool(hist) and str(hist[0][2]) == "3"
    n = len(rows)
    by_def = Counter((bool(DEF.search(r["prompt"])), str(r.get("success")) == "True") for r in rows)
    return {
        "rows": n,
        "tds_pct": round(100 * tds / n, 2),
        "pass": ok,
        "rating_pct": round(100 * good / n, 2),
        "pass_def_line": by_def[(True, True)],
        "pass_no_def_line": by_def[(False, True)],
    }


HISTORY = {
    "v1": "runs/validation/other_versions/v1",
    "v2": "runs/validation/other_versions/v2",
    "v5": "runs/validation/other_versions/v5",
    "v6a": "runs/validation/other_versions/v6a",
    "v7": "runs/validation/other_versions/v7",
    "v8": "runs/validation/other_versions/v8",
    "v9": "runs/validation/1_TRQ",
    "v13": "runs/validation/2_RBA",
    "v14": "runs/validation/other_versions/v14",
    "v14b": "runs/validation/3_GRB",
}


def official():
    rows = [json.loads(line) for line in open(f"{HERE}/data/official_runs.jsonl")]
    out = []
    for r in rows:
        b = r["body"]

        def metric(name):
            m = re.search(name + r"\s*[│┃|]\s*([0-9.]+)", b)
            return float(m.group(1)) if m else None

        sha = re.search(r"SHA: `([0-9a-f]+)`", b)
        turns = re.search(r"max_clarification_turns\s*=\s*(\d+)", b)
        out.append(
            {
                "pr": int(r["pr"]),
                "date": r["at"][:10],
                "at": r["at"],
                "turns": int(turns.group(1)) if turns else None,
                "sha": sha.group(1)[:7] if sha else None,
                "tds": metric("Turn Discounted Success"),
                "ndcg": metric("nDCG"),
                "pass": metric("Pass@1"),
                "good_question_pct": metric("High quality clarification"),
            }
        )
    return out


def leaderboard_baselines():
    out = {}
    for r in csv.DictReader(open(f"{CH}/docs/data/leaderboard.csv")):
        if r["is_baseline"] == "true":
            out[r["algorithm"]] = {
                "tds_pct": round(100 * float(r["tds"]), 2),
                "pass_pct": round(100 * float(r["pass_at_1"]), 2),
                "ndcg_pct": round(100 * float(r["ndcg"]), 2),
            }
    return out


def traces(path):
    out = []
    for f in glob.glob(f"{R}/{path}/*.json"):
        t = json.load(open(f))
        out.append(t)
    return out


# URB (v16) on validation is a replay of GRB's second run (grb_val): only the question onward differs
V16 = {
    "v16_val": "runs/validation/4_URB",
    "grb_val_rec": "runs/validation/3_GRB_second_run",
    "N_train": "runs/training_urb_vs_grb/4_URB",
    "GRB_R_train": "runs/training_urb_vs_grb/3_GRB_replay",
    "GRB_train": "runs/training_urb_vs_grb/3_GRB",
}


def interval_sums(a_base, b_base, draws=4000, seed=7):
    """All rows (770, duplicates kept): difference of mean TDS, resampling problems by their row sums."""
    def sums(base):
        s = defaultdict(lambda: [0.0, 0])
        for r in map(json.loads, open(f"{R}/{base}_results.jsonl")):
            hist = r["clarification_history"] or []
            s[r["task_id"]][0] += (str(r["success"]) == "True") * math.log(10) / math.log(10 + len(hist))
            s[r["task_id"]][1] += 1
        return s

    A, B = sums(a_base), sums(b_base)
    assert {p: v[1] for p, v in A.items()} == {p: v[1] for p, v in B.items()}
    probs = sorted(A)
    rng = random.Random(seed)
    means = []
    for _ in range(draws):
        pick = [rng.choice(probs) for _ in probs]
        means.append(sum(A[p][0] - B[p][0] for p in pick) / sum(A[p][1] for p in pick))
    means.sort()
    n = sum(v[1] for v in A.values())
    return {
        "rows": n,
        "diff_pts": round(100 * (sum(v[0] for v in A.values()) - sum(v[0] for v in B.values())) / n, 2),
        "ci_pts": [round(100 * means[int(0.025 * draws)], 2), round(100 * means[int(0.975 * draws) - 1], 2)],
    }


def add_v16(N, val, keys):
    # all 770 rows; grb_val's log predates its regrade, so only v16 uses the scoring table
    N["val_full"]["v16"] = eval_table(V16["v16_val"])
    N["history"]["v16"] = raw_metrics(V16["v16_val"])
    N["history"]["v14b_rec"] = raw_metrics(V16["grb_val_rec"])
    N["v16_val_all_rows"] = {
        "v16-v14b_rec": interval_sums(V16["v16_val"], V16["grb_val_rec"]),
        "v16-v14b": interval_sums(V16["v16_val"], VAL["v14b"]),
        "v14b_rec-v14b": interval_sums(V16["grb_val_rec"], VAL["v14b"]),
    }
    pre = [json.loads(line) for line in open(f"{R}/{V16['grb_val_rec']}_results.before_regrade.jsonl")]
    post = [json.loads(line) for line in open(f"{R}/{V16['grb_val_rec']}_results.jsonl")]
    N["v14b_rec_regrade"] = [
        a["task_id"] for a, b in zip(pre, post) if str(a["success"]) != str(b["success"])
    ]

    # validation, 766 paired rows
    v16, rec = load(V16["v16_val"]), load(V16["grb_val_rec"])
    ks = [k for k in keys if k in v16 and k in rec]
    groups = {
        "all": ks,
        "HumanEval": [k for k in ks if k[0].startswith("HumanEval")],
        "Mbpp": [k for k in ks if k[0].startswith("Mbpp")],
        "def line": [k for k in ks if v16[k]["has_def"]],
        "no def line": [k for k in ks if not v16[k]["has_def"]],
    }
    N["v16_val_paired"] = {}
    for name, g in groups.items():
        N["v16_val_paired"][f"v16-v14b_rec {name}"] = paired(v16, rec, g)
        # GRB run twice: run-to-run reference
        N["v16_val_paired"][f"v14b_rec-v14b {name}"] = paired(rec, val["v14b"], g)
    for name in ("all", "HumanEval", "Mbpp"):
        # across runs
        N["v16_val_paired"][f"v16-v9 {name}"] = paired(v16, val["v9"], groups[name])
        # second GRB run against TRQ: the other HumanEval comparison
        N["v16_val_paired"][f"v14b_rec-v9 {name}"] = paired(rec, val["v9"], groups[name])
    N["v16_val_same_rows"] = {"v16": summary(v16, ks), "v14b_rec": summary(rec, ks)}

    # question kinds and cost
    q = defaultdict(Counter)
    cost = []
    for r in map(json.loads, open(f"{R}/{V16['v16_val']}_results.jsonl")):
        hist = r["clarification_history"] or []
        hist = json.loads(hist) if isinstance(hist, str) else hist
        first = hist[0][0] if hist else ""
        side = "def line" if DEF.search(r["prompt"]) else "no def line"
        if re.match(r"About \w+: my current version", first):
            q[side]["read-back"] += 1
            q[side]["read-back with a call"] += " For example, " in first
        else:
            q[side]["other question"] += 1
        cost.append((float(r["prompt_cost"]), float(r["clarification_cost"])))
    N["v16_val_questions"] = {side: dict(c) for side, c in q.items()}
    N["v16_cost_per_task"] = {
        "model_calls_usd": round(sum(a for a, _ in cost) / len(cost), 5),
        "with_user_usd": round(sum(a + b for a, b in cost) / len(cost), 5),
    }

    # decision rule fixed before these runs
    tr = {name: load(V16[name]) for name in ("N_train", "GRB_R_train", "GRB_train")}
    tk = sorted(set.intersection(*(set(r) for r in tr.values())))
    tgroups = {
        "all": tk,
        "HumanEval": [k for k in tk if k[0].startswith("HumanEval")],
        "Mbpp": [k for k in tk if k[0].startswith("Mbpp")],
        "def line": [k for k in tk if tr["N_train"][k]["has_def"]],
        "no def line": [k for k in tk if not tr["N_train"][k]["has_def"]],
    }
    N["v16_train_same_rows"] = {name: summary(r, tk) for name, r in tr.items()}
    N["v16_train_paired"] = {
        f"N-GRB_R {name}": paired(tr["N_train"], tr["GRB_R_train"], g) for name, g in tgroups.items()
    }
    N["v16_train_paired"]["GRB_R-GRB all (A/A)"] = paired(tr["GRB_R_train"], tr["GRB_train"], tk)

    # GRB's labelled validation failures: how many URB passes
    base = [json.loads(line) for line in open(f"{R}/{VAL['v14b']}_results.jsonl")]
    lab = [r for r in csv.DictReader(open(f"{HERE}/data/labels/after_answer_failures_v14b.csv")) if r["set"] == "val"]
    allv = {
        name: [json.loads(line) for line in open(f"{R}/{V16[name]}_results.jsonl")]
        for name in ("v16_val", "grb_val_rec")
    }

    def passes(name, k):
        hits = [str(r["success"]) == "True" for r in allv[name] if (r["task_id"], r["prompt"].rstrip()) == k]
        return sum(hits) / len(hits)

    rec_by_class = defaultdict(lambda: Counter())
    for r in lab:
        b = base[int(r["idx"])]
        assert b["task_id"] == r["task_id"] and str(b["success"]) != "True"
        k = key(b["task_id"], b["prompt"])
        c = rec_by_class[r["class"]]
        c["rows"] += 1
        c["v16_pass"] += passes("v16_val", k)
        c["v14b_rec_pass"] += passes("grb_val_rec", k)
    fails = [key(b["task_id"], b["prompt"]) for b in base if str(b["success"]) != "True"]
    N["v14b_failures_later"] = {
        "failures": len(fails),
        "v16_pass": round(sum(passes("v16_val", k) for k in fails), 1),
        "v14b_rec_pass": round(sum(passes("grb_val_rec", k) for k in fails), 1),
        "by_class": {c: {f: round(v, 1) for f, v in d.items()} for c, d in rec_by_class.items()},
    }


# final entry 51191e8 = BRB + call fitting, here applied to stored programs
FINAL = {
    "urb_train": "runs/training_brb_settings/4_URB",  # URB on 1,042 training tasks
    "brb_train": "runs/training_brb_settings/5_BRB_before_call_fitting",  # BRB (b5964f1) replayed on the same tasks
    "final_train": "runs/training_brb_settings/5_BRB",  # BRB's programs with 51191e8's fitting
    "mbpp90_base": "runs/training_call_fitting/5_BRB_without_call_fitting",  # 630 tasks, 90 MBPP problems, no fitting
    "mbpp90_final": "runs/training_call_fitting/5_BRB",  # same programs with 51191e8's fitting
    "val_ours": "runs/validation/5_BRB",  # our validation run of 51191e8 (report only)
}


def passes(base):
    rows = [json.loads(line) for line in open(f"{R}/{base}_results.jsonl")]
    return rows, sum(str(r["success"]) == "True" for r in rows)


def add_final(N):
    out = {}
    latest = {}
    for o in N["official"]:
        if o["pr"] not in latest or o["at"] > latest[o["pr"]]["at"]:
            latest[o["pr"]] = o
    ranked = sorted(latest.values(), key=lambda o: -o["tds"])
    out["latest_runs"] = ranked
    out["entries_run"] = len(ranked)
    out["our_rank"] = 1 + [o["pr"] for o in ranked].index(12)  # 12 = our pull request
    for a, b, name in (("brb_train", "final_train", "train_1042"), ("mbpp90_base", "mbpp90_final", "mbpp90")):
        ra, pa = passes(FINAL[a])
        rb, pb = passes(FINAL[b])
        assert [(x["task_id"], x["prompt"]) for x in ra] == [(x["task_id"], x["prompt"]) for x in rb]
        won = [x["task_id"] for x, y in zip(ra, rb) if str(y["success"]) == "True" and str(x["success"]) != "True"]
        lost = [x["task_id"] for x, y in zip(ra, rb) if str(x["success"]) == "True" and str(y["success"]) != "True"]
        out[name] = {
            "tasks": len(ra), "problems": len({x["task_id"] for x in ra}),
            "without": pa, "with": pb, "won": len(won), "lost": len(lost), "won_problems": len(set(won)),
        }
    out["train_1042"]["urb"] = passes(FINAL["urb_train"])[1]
    # drop Mbpp/770, it was in the name-case set the alias was written on
    quirk = {line.strip() for line in open(f"{HERE}/data/v18_fresh_quirk6.txt") if line.strip()}
    ra, rb = passes(FINAL["mbpp90_base"])[0], passes(FINAL["mbpp90_final"])[0]
    keep = [(x, y) for x, y in zip(ra, rb) if x["task_id"] not in quirk]
    # same resampling as interval_sums
    diff = defaultdict(lambda: [0.0, 0])
    for x, y in keep:
        tds = lambda r: (str(r["success"]) == "True") * math.log(10) / math.log(10 + len(r["clarification_history"] or []))
        diff[x["task_id"]][0] += tds(y) - tds(x); diff[x["task_id"]][1] += 1
    probs = sorted(diff); rng = random.Random(7); means = []
    for _ in range(4000):
        pick = [rng.choice(probs) for _ in probs]
        means.append(100 * sum(diff[q][0] for q in pick) / sum(diff[q][1] for q in pick))
    means.sort()
    out["mbpp89_paired"] = {
        "diff_pts": round(100 * sum(v[0] for v in diff.values()) / sum(v[1] for v in diff.values()), 2),
        "ci_pts": [round(means[100], 2), round(means[3899], 2)],  # 2.5% and 97.5% of 4,000 draws
        "problems_gained": sum(1 for q in probs if diff[q][0] > 0),
    }
    out["mbpp89"] = {
        "tasks": len(keep), "problems": len({x["task_id"] for x, _ in keep}),
        "without": sum(str(x["success"]) == "True" for x, _ in keep),
        "with": sum(str(y["success"]) == "True" for _, y in keep),
        "lost": sum(str(x["success"]) == "True" and str(y["success"]) != "True" for x, y in keep),
        "won_problems": len({x["task_id"] for x, y in keep if str(y["success"]) == "True" and str(x["success"]) != "True"}),
    }
    # passes by number of hidden requirements
    hidden = defaultdict(list)
    for x in map(json.loads, open(f"{CH}/data/clarifications.jsonl")):
        hidden[(x["task_id"], x["prompt"].rstrip())].append(len(x["clarifications"]) // 2)
    rows, p = passes(FINAL["val_ours"])
    res = defaultdict(list)
    for r in rows:
        res[(r["task_id"], r["prompt"].rstrip())].append(str(r["success"]) == "True")
    tot, ok = Counter(), Counter()
    for k, ns in hidden.items():
        # one prompt appears twice with different hidden lists; both rows pass, so the pairing does not matter
        for n, o in zip(sorted(ns), sorted(res[k])):
            tot[min(n, 4)] += 1
            ok[min(n, 4)] += o
    fails = [r for r in rows if str(r["success"]) != "True"]
    out["val_ours"] = {
        "rows": len(rows), "passed": p,
        "by_hidden": {str(b): [ok[b], tot[b], round(100 * ok[b] / tot[b], 1)] for b in sorted(tot)},
        "failures": len(fails),
        "type_error_failures": sum("TypeError" in str(r["test_result"]) for r in fails),
    }
    # URB replay: failures ending in a TypeError
    urb = [json.loads(line) for line in open(f"{R}/{V16['v16_val']}_results.jsonl")]
    urb_fail = [r for r in urb if str(r["success"]) != "True"]
    out["urb_replay_failures"] = {
        "failures": len(urb_fail),
        "type_error": sum("TypeError" in str(r["test_result"]) for r in urb_fail),
    }
    N["final_entry"] = out


HIDDEN = f"{CH}/docs/data"  # organizers' leaderboards and their per-task results for our entry


def board(path):
    rows = []
    for r in csv.DictReader(open(path)):
        num = lambda k: float(r[k]) if r.get(k) not in (None, "") else None
        rows.append({
            "algorithm": r["algorithm"],
            "team": r["team"],
            "baseline": r["is_baseline"].lower() == "true",
            "tds": num("tds"),
            "tds_std": max(num("tds_std") or 0.0, 0.0),
            "pass": num("pass_at_1"),
            "ndcg": num("ndcg"),
            "ndcg_std": max(num("ndcg_std") or 0.0, 0.0),
            "cost": num("avg_cost_usd"),
        })
    return rows


def rank_hidden(rows):
    """Ranks as the leaderboard page draws them (docs/assets/js/main.js)."""
    score = lambda r: (-r["tds"], -r["ndcg"])
    rows = sorted(rows, key=lambda r: (*score(r), r["algorithm"]))
    bar = min((r for r in rows if r["baseline"]), key=score)
    near = lambda a, b, m: abs(a[m] - b[m]) <= min(a[m + "_std"], b[m + "_std"])
    groups = []
    for r in rows:
        if r["baseline"] or score(r) > score(bar):  # an exact tie with the bar stays eligible
            continue
        g = next((g for g in groups if near(r, g[0], "tds") and near(r, g[0], "ndcg")), None)
        if g is None:
            groups.append(g := [])
        g.append(r)
    for i, g in enumerate(groups, 1):
        for r in g:
            r["rank"] = i
    return rows, bar


def add_hidden(N):
    # 5e95a80 re-ran ClariBridge and DecisionClarifier, 3611715 SoftSecAdaptive; other rows equal 755a7cd
    rows, bar = rank_hidden(board(f"{HIDDEN}/private-leaderboard.csv"))
    val = {r["algorithm"]: r for r in board(f"{HIDDEN}/leaderboard.csv")}
    pct = lambda x: round(100 * x, 2)
    out = []
    for r in rows:
        v = val.get(r["algorithm"])
        out.append({
            "algorithm": r["algorithm"],
            "team": r["team"],
            "baseline": r["baseline"],
            "rank": r.get("rank"),
            "tds_pct": pct(r["tds"]),
            "tds_std_pts": pct(r["tds_std"]),
            "pass_pct": pct(r["pass"]),
            "ndcg_pct": pct(r["ndcg"]),
            "ndcg_std_pts": pct(r["ndcg_std"]),
            "tds_over_pass": round(r["tds"] / r["pass"], 4) if r["pass"] else None,
            "cost_usd": round(r["cost"], 4),
            "val_tds_pct": pct(v["tds"]) if v else None,
            "val_ndcg_pct": pct(v["ndcg"]) if v else None,
            "val_to_hidden_pts": pct(r["tds"] - v["tds"]) if v else None,
        })
    ours = next(r for r in out if r["algorithm"] == "InfoGainClarifier")
    ranked = [r for r in out if r["rank"]]
    entries = [r for r in out if not r["baseline"]]
    top_val = [r for r in entries if r["val_tds_pct"] and r["val_tds_pct"] > 74]
    deltas = sorted(r["val_to_hidden_pts"] for r in top_val)

    def spearman(xs, ys):
        # Pearson on average ranks, so ties count once
        def ranks(v):
            s = sorted(v)
            return [s.index(x) + (s.count(x) - 1) / 2 for x in v]

        rx, ry = ranks(xs), ranks(ys)
        mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
        cov = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
        return round(cov / math.sqrt(sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry)), 3)

    both = [r for r in entries if r["val_tds_pct"] is not None]
    val_asking = [v for v in val.values() if v["ndcg"]]
    stable = [r for r in both if r["algorithm"] != "ClariBridge"]  # its hidden run was redone
    N["hidden_test"] = {
        "source": "docs/data/private-leaderboard.csv at 3611715 (2026-11-24); validation: docs/data/leaderboard.csv",
        "evaluated_entries": len(entries),
        "ranked_entries": len(ranked),
        "bar": {"algorithm": bar["algorithm"], "tds_pct": pct(bar["tds"])},
        "ours": ours,
        "shared_ranks": len(ranked) - len({r["rank"] for r in ranked}),
        "top_val_entries": len(top_val),
        "top_val_deltas_pts": deltas,
        "top_val_median_delta_pts": round((deltas[len(deltas) // 2] + deltas[(len(deltas) - 1) // 2]) / 2, 2),
        "spearman_val_hidden_tds": spearman([r["val_tds_pct"] for r in both], [r["tds_pct"] for r in both]),
        "spearman_val_hidden_rows": len(both),
        "spearman_val_hidden_tds_without_claribridge": spearman([r["val_tds_pct"] for r in stable], [r["tds_pct"] for r in stable]),
        "spearman_hidden_tds_ndcg_ranked": spearman([r["tds_pct"] for r in ranked], [r["ndcg_pct"] for r in ranked]),
        "spearman_val_tds_ndcg_asking": spearman([v["tds"] for v in val_asking], [v["ndcg"] for v in val_asking]),
        "val_asking_rows": len(val_asking),
        "rows": out,
    }


VERSIONS = {"TRQ": "2e6cba6", "RBA": "143337e", "GRB": "8616a47", "URB": "a67cd14", "BRB": "51191e8"}
HIDDEN_LOG = f"{HERE}/data/hidden_logs_2026-11-28/infogain_results.jsonl"  # organizers' log, private: not shipped


def add_hidden_log(N):
    rows = [json.loads(line) for line in open(HIDDEN_LOG)]
    turn = lambda r: r["clarification_history"][0]  # (question, requirement id, grade, answer)
    grade = lambda r: turn(r)[2]
    open_rb = lambda r: "should it behave differently" in turn(r)[0]
    pct = lambda a, b: round(100 * a / b, 1)
    nc = [r for r in rows if r["need_clarification"]]
    tasks = defaultdict(list)
    for r in nc:
        tasks[(r["task_id"], r["prompt"])].append(r)
    mixed = [v for v in tasks.values() if {grade(r) for r in v} >= {"1", "2"}]
    g1 = [r for v in mixed for r in v if grade(r) == "1"]
    g2 = [r for v in mixed for r in v if grade(r) == "2"]
    rate = lambda rs: pct(sum(r["success"] is True for r in rs), len(rs))
    N["hidden_log"] = {
        "rows": len(rows),
        "tasks": len({(r["task_id"], r["prompt"]) for r in rows}),
        "runs": len({r["sample_id"] for r in rows}),
        "humaneval_pct": pct(sum(r["task_id"].startswith("HumanEval") for r in rows), len(rows)),
        "grade_pct": {g: pct(sum(grade(r) == g for r in rows), len(rows)) for g in ("1", "2", "3")},
        "nc_open_readback_grade1_pct": pct(sum(grade(r) == "1" for r in nc if open_rb(r)), sum(map(open_rb, nc))),
        "nc_other_grade1_pct": pct(sum(grade(r) == "1" for r in nc if not open_rb(r)), sum(not open_rb(r) for r in nc)),
        "mixed_tasks": len(mixed),
        "mixed_grade1_pass_pct": rate(g1),
        "mixed_grade2_pass_pct": rate(g2),
        "type_error_failures": [sum("TypeError" in r["test_result"] for r in rows if r["success"] is not True),
                                sum(r["success"] is not True for r in rows)],
    }


def add_derived(N):
    """Numbers the text prints as differences, shares or counts of the numbers above."""
    off = {r["sha"]: r for r in N["official"] if r["pr"] == 12}
    tds = {k: 100 * off[sha]["tds"] for k, sha in VERSIONS.items()}
    cross = next(r for r in N["official"] if r["pr"] == 4 and r["at"].startswith("2026-10-23T09:05"))  # CrossCheck when TRQ was scored
    ours_runs = {"TRQ": "v9", "RBA": "v13", "GRB": "v14b"}
    above = [round(100 * N["val_full"][v]["Turn Discounted Success"] - tds[k], 2) for k, v in ours_runs.items()]
    grb = [json.loads(line) for line in open(f"{R}/{VAL['v14b']}_results.jsonl")]
    n_def = sum(bool(DEF.search(r["prompt"])) for r in grb)
    q = N["v16_val_questions"]
    h = N["hidden_test"]
    rows = {r["algorithm"]: r for r in h["rows"]}
    ranked = sorted((r for r in h["rows"] if r["rank"]), key=lambda r: r["rank"])

    # organizers' per-task results for the final entry
    hidden = {}
    for x in map(json.loads, open(f"{CH}/data/clarifications.jsonl")):
        hidden.setdefault(key(x["task_id"], x["prompt"]), set()).add(len(x["clarifications"] or []) // 2)
    org = [json.loads(line) for line in open(f"{HIDDEN}/raw/infogain_results.jsonl")]
    many = [r for r in org if min(hidden[key(r["task_id"], r["prompt"])]) >= 3 and len(hidden[key(r["task_id"], r["prompt"])]) == 1]

    N["derived"] = {
        "crosscheck_tds_2026_10_23": round(100 * cross["tds"], 2),
        "trq_below_crosscheck_pts": round(100 * cross["tds"] - tds["TRQ"], 2),
        "rba_minus_trq_pts": round(tds["RBA"] - tds["TRQ"], 2),
        "grb_minus_rba_pts": round(tds["GRB"] - tds["RBA"], 2),
        "urb_minus_grb_pts": round(tds["URB"] - tds["GRB"], 2),
        "brb_official_passes": round(off[VERSIONS["BRB"]]["pass"] * 770 / 100),
        "our_runs_above_official_pts": dict(zip(ours_runs, above)),
        "grb_pass_def_line_pct": round(100 * N["history"]["v14b"]["pass_def_line"] / n_def, 1),
        "grb_pass_no_def_line_pct": round(100 * N["history"]["v14b"]["pass_no_def_line"] / (len(grb) - n_def), 1),
        "def_line_tasks": n_def,
        "urb_readbacks": q["no def line"]["read-back"] + q["def line"]["read-back"],
        "urb_readbacks_with_call": q["no def line"]["read-back with a call"] + q["def line"]["read-back with a call"],
        "hidden_gap_to_first_tds_pts": round(ranked[0]["tds_pct"] - h["ours"]["tds_pct"], 2),
        "hidden_gap_to_first_pass_pts": round(ranked[0]["pass_pct"] - h["ours"]["pass_pct"], 2),
        "hidden_crosscheck_below_ours_pts": round(h["ours"]["tds_pct"] - rows["CrossCheckClarification"]["tds_pct"], 2),
        "hidden_top6_tds_over_pass": [min(r["tds_over_pass"] for r in ranked[:6]), max(r["tds_over_pass"] for r in ranked[:6])],
        "hidden_second_question_ranks": [r["rank"] for r in ranked if r["tds_over_pass"] < W - 1e-4],
        "hidden_ndcg_lower_for_all_asking": all(r["ndcg_pct"] < r["val_ndcg_pct"] for r in h["rows"] if r["val_ndcg_pct"]),
        "organizers_brb_pass_hiding_3_plus": [sum(str(r["success"]) == "True" for r in many), len(many)],
    }

    # Table II: differences to TRQ and the identical-run band
    sd = max(r["row_sd"] for r in N["replicates"].values())
    fig2 = {}
    for row, (group, ds) in {"val_he": ("val_paired", "HumanEval"), "val_mbpp": ("val_paired", "Mbpp"),
                             "held_he": ("fresh_paired", "HumanEval"), "held_mbpp": ("fresh_paired", "Mbpp")}.items():
        grb, rba = N[group][f"v14b-v9 {ds}"], N[group][f"v13-v9 {ds}"]
        fig2[row] = {"grb": [grb["diff_pts"], *grb["ci_pts"]], "rba": [rba["diff_pts"], *rba["ci_pts"]],
                     "aa_band": round(100 * 1.96 * sd / math.sqrt(grb["rows"]), 2)}
    N["fig2"] = fig2


def add_v14(N, val, keys):
    import sys

    sys.path.insert(0, R)
    from generate_responses import _load_clarification_algorithm

    V14 = sys.modules[_load_clarification_algorithm(f"{R}/dev/infogain_v14.py").__module__]
    deleted = set()
    for t in traces("runs/traces/v14_validation"):
        for c in t.get("calls", []):
            p, r = str(c.get("prompt", "")), str(c.get("response", ""))
            if "Delete whole" in p and not r.strip().upper().startswith("UNCHANGED"):
                if V14.accept_deletion(t["prompt"], V14.extract_text(r), t["entry_point"]):
                    deleted.add(t["prompt"].rstrip())
    dk = [k for k in keys if k[1] in deleted]
    N["v14_deletion_rows"] = {v: sum(val[v][k]["ok"] for k in dk) for v in ("v9", "v13", "v14", "v14b")}
    confirmed = set()
    for t in traces("runs/traces/v14_validation"):
        for c in t.get("calls", []):
            if "accept that exact result" in str(c.get("prompt", "")):
                if str(c.get("response", "")).strip().upper().startswith("YES"):
                    confirmed.add(t["prompt"].rstrip())
    ck = [k for k in keys if k[1] in confirmed]
    N["v14_check_rows"] = {v: sum(val[v][k]["ok"] for k in ck) for v in ("v9", "v13", "v14", "v14b")}
    N["v14_check_rows"]["rows"] = len(ck)
    N["v14_deletion_rows"]["rows"] = len(dk)


def build():
    N = {"official": official(), "baselines": leaderboard_baselines()}
    add_final(N)
    add_hidden(N)

    N["val_full"] = {v: eval_table(p) for v, p in VAL.items()}
    N["history"] = {v: raw_metrics(p) for v, p in HISTORY.items()}
    val = {v: load(p) for v, p in VAL.items()}
    keys = sorted(set.intersection(*(set(r) for r in val.values())))
    he = [k for k in keys if k[0].startswith("HumanEval")]
    mb = [k for k in keys if k[0].startswith("Mbpp")]
    N["val_same_rows"] = {v: summary(val[v], keys) for v in val}
    N["val_paired"] = {}
    for a, b in (("v14b", "v9"), ("v14b", "v13"), ("v13", "v9"), ("v14", "v9"), ("v14b", "v14")):
        for name, ks in (("all", keys), ("HumanEval", he), ("Mbpp", mb)):
            N["val_paired"][f"{a}-{b} {name}"] = paired(val[a], val[b], ks)
    defk = [k for k in he if val["v14b"][k]["has_def"]]
    N["val_paired"]["v14b-v9 HumanEval def line"] = paired(val["v14b"], val["v9"], defk)

    # question ratings by whether the task hides anything
    cl = {
        key(x["task_id"], x["prompt"]): x["clarifications"]
        for x in map(json.loads, open(f"{CH}/data/clarifications.jsonl"))
    }
    rating = {}
    for label, cond in (("nothing hidden", lambda k: not cl.get(k)), ("something hidden", lambda k: bool(cl.get(k)))):
        for ds in ("HumanEval", "Mbpp"):
            ks = [k for k in keys if k in cl and cond(k) and k[0].startswith(ds)]
            rating[f"{label} {ds}"] = {
                "rows": len(ks),
                **{
                    f"{v}_good": sum(val[v][k]["grade"] == "3" for k in ks)
                    for v in ("v9", "v13", "v14b")
                },
                **{f"{v}_pass": sum(val[v][k]["ok"] for k in ks) for v in ("v9", "v13", "v14b")},
            }
    N["rating_by_hidden"] = rating
    readbacks = [k for k in keys if val["v14b"][k]["question"].startswith("About ")]
    N["v14b_readbacks"] = {
        "rows": len(readbacks),
        "with_example": sum("For example" in val["v14b"][k]["question"] for k in readbacks),
        "good": sum(val["v14b"][k]["grade"] == "3" for k in readbacks),
        "def_line_rows": len([k for k in keys if val["v14b"][k]["has_def"]]),
    }
    v13_rows = [json.loads(line) for line in open(f"{R}/{VAL['v13']}_results.jsonl")]
    v13_q = [(r["clarification_history"] or [[""]])[0][0] for r in v13_rows]
    N["v13_readbacks"] = {
        "tasks": len(v13_q),
        "readbacks": sum(q.startswith("About ") for q in v13_q),
        "with_example": sum(q.startswith("About ") and "For example" in q for q in v13_q),
    }
    yes = re.compile(r"^\W*(yes|yep|correct|exactly|right)\b", re.I)
    N["grade1_def_line"] = {
        v: sum(val[v][k]["has_def"] and val[v][k]["grade"] == "1" for k in keys) for v in ("v9", "v14b")
    }
    N["yes_answers"] = {v: sum(bool(yes.match(val[v][k]["answer"] or "")) for k in keys) for v in val}

    tr = traces("runs/traces/3_GRB_validation")
    secs = sorted(t.get("seconds") or 0 for t in tr)
    llm = [sum(c.get("call") == "llm" for c in t["calls"]) for t in tr]
    ex = Counter(sum(c.get("call") == "exec" for c in t["calls"]) for t in tr)
    # drafts whose outputs split on at least one probe: the question prompt then carries the notes
    split = {
        t["prompt"].rstrip()
        for t in tr
        if any("Notes (the user has not seen these)" in str(c.get("prompt", "")) for c in t["calls"])
    }
    dk_all = [k for k in keys if val["v14b"][k]["has_def"]]
    # probe reply did not parse: no sandbox run before the question
    def ran_before_question(t):
        before = next((i for i, c in enumerate(t["calls"]) if c.get("call") == "ask"), len(t["calls"]))
        return any(c.get("call") == "exec" for c in t["calls"][:before])

    N["draft_split"] = {
        "tasks": len(tr),
        "split_tasks": sum(t["prompt"].rstrip() in split for t in tr),
        "no_probe_run": sum(not ran_before_question(t) for t in tr),
        **{
            f"v14b-v9 def line {name}": paired(val["v14b"], val["v9"], ks)
            for name, ks in (
                ("split", [k for k in dk_all if k[1] in split]),
                ("no split", [k for k in dk_all if k[1] not in split]),
            )
        },
    }
    N["v14b_run"] = {
        "tasks": len(tr),
        "seconds_mean": round(sum(secs) / len(secs), 1),
        "seconds_median": round(secs[len(secs) // 2], 1),
        "seconds_max": round(secs[-1], 1),
        "llm_calls_mean": round(sum(llm) / len(llm), 2),
        "llm_calls_8_or_9_pct": round(100 * sum(n in (8, 9) for n in llm) / len(llm), 1),
        "exec_runs": dict(sorted(ex.items())),
        "cost_per_task_usd": round(sum(r["cost"] for r in val["v14b"].values()) / len(val["v14b"]), 5),
    }

    # held-out training sample; runs merged after an API outage
    fr = {v: load(p) for v, p in FRESH.items()}
    fk = sorted(set(fr["v9"]) & set(fr["v13"]) & set(fr["v14b"]))
    fhe = [k for k in fk if k[0].startswith("HumanEval")]
    fmb = [k for k in fk if k[0].startswith("Mbpp")]
    N["fresh_same_rows"] = {v: summary(fr[v], fk) for v in ("v9", "v13", "v14b")}
    N["fresh_paired"] = {}
    for a, b in (("v14b", "v9"), ("v14b", "v13"), ("v13", "v9")):
        for name, ks in (("all", fk), ("HumanEval", fhe), ("Mbpp", fmb)):
            N["fresh_paired"][f"{a}-{b} {name}"] = paired(fr[a], fr[b], ks)
    nk = [k for k in fhe if k in fr["v14b_norules"]]
    N["fresh_paired"]["v14b-v14b_norules HumanEval"] = paired(fr["v14b"], fr["v14b_norules"], nk)
    N["fresh_paired"]["v14b-v9 HumanEval def line"] = paired(
        fr["v14b"], fr["v9"], [k for k in fhe if fr["v14b"][k]["has_def"]]
    )

    # hand labels
    lab = list(csv.DictReader(open(f"{HERE}/data/labels/val_he_wins_losses_v14b_vs_v9.tsv"), delimiter="\t"))
    N["win_loss_classes"] = {
        kind: dict(Counter(r["class"] for r in lab if r["kind"] == kind)) for kind in ("win", "loss")
    }
    N["win_loss_by_path"] = {
        kind: dict(Counter((r["v14b_path"], r["class"]) for r in lab if r["kind"] == kind).items())
        for kind in ("win", "loss")
    }
    N["win_loss_by_path"] = {
        kind: {f"{p}/{c}": n for (p, c), n in d.items()} for kind, d in N["win_loss_by_path"].items()
    }
    N["labelled_tasks"] = len(lab)
    after = list(csv.DictReader(open(f"{HERE}/data/labels/after_answer_failures_v14b.csv")))
    N["after_answer"] = {
        s: dict(Counter(r["class"] for r in after if r["set"] == s)) for s in ("val", "fresh")
    }

    N["adapter_problems"] = {
        s: sorted({r["task_id"] for r in after if r["set"] == s and (r["adapt_flip"] == "1" or r["alias_flip"] == "1")})
        for s in ("val", "fresh")
    }
    N["after_answer_flips"] = {
        s: {
            "adapter_or_alias": sum(
                r["adapt_flip"] == "1" or r["alias_flip"] == "1" for r in after if r["set"] == s
            ),
            "alias": sum(r["alias_flip"] == "1" for r in after if r["set"] == s),
        }
        for s in ("val", "fresh")
    }

    # same code run twice on the same 382 validation tasks
    N["replicates"] = {}
    for a, b in (("disc_v10_r1", "disc_v10_r2"), ("disc_dinh_r1", "disc_dinh_r2")):
        A, B = load(REPEATS[a]), load(REPEATS[b])
        ks = sorted(set(A) & set(B))
        d = [B[k]["tds"] - A[k]["tds"] for k in ks]
        mean = sum(d) / len(d)
        sd = math.sqrt(sum((x - mean) ** 2 for x in d) / len(d))
        N["replicates"][f"{b}-{a}"] = {
            **paired(B, A, ks),
            "band_766_pts": round(100 * 1.96 * sd / math.sqrt(766), 2),
            "row_sd": round(sd, 4),
        }

    # held-out HumanEval rows both versions ran after the outage
    late = {
        v: {json.loads(line)["prompt"].rstrip() for line in open(f"{R}/{path}.jsonl")}
        for v, path in (("v9", "runs/training_grb_vs_trq/rerun_after_outage/1_TRQ"),
                        ("v14b", "runs/training_grb_vs_trq/rerun_after_outage/3_GRB"))
    }
    both_late = [k for k in fhe if k[1] in late["v9"] and k[1] in late["v14b"]]
    N["fresh_paired"]["v14b-v9 HumanEval both rerun"] = paired(fr["v14b"], fr["v9"], both_late)

    # v14 deletion and yes-check need the organizers' package and dev/; not in the paper
    if os.path.exists(f"{R}/dev/infogain_v14.py"):
        add_v14(N, val, keys)

    add_v16(N, val, keys)
    add_derived(N)
    if os.path.exists(HIDDEN_LOG):
        add_hidden_log(N)
    return N


def main():
    N = build()
    json.dump(N, open(f"{HERE}/data/numbers.json", "w"), indent=1)
    print(json.dumps({k: N[k] for k in N if k not in ("official",)}, indent=1)[:6000])


if __name__ == "__main__":
    main()
