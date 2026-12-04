"""Write the paired per-task outcomes behind the paper's tests to data/paired/, for stats/paired_tests.R.

    python3 export_pairs.py

Each CSV has one row per task: problem, task (problem plus a hash of the task description), and pass and TDS
for both arms. a is the first arm named in the file name, b the second.
"""
import csv
import hashlib
import math
import os

import make_numbers as mn

OUT = os.path.join(mn.HERE, "data", "paired")

# file name -> where make_numbers keeps the comparison
WANTED = {
    "grb_vs_trq_val_humaneval": ("val_paired", "v14b-v9 HumanEval"),
    "grb_vs_trq_val_mbpp": ("val_paired", "v14b-v9 Mbpp"),
    "grb_vs_trq_val_all": ("val_paired", "v14b-v9 all"),
    "grb_vs_trq_val_defline_nosplit": ("draft_split", "v14b-v9 def line no split"),
    "grb_vs_trq_heldout_humaneval": ("fresh_paired", "v14b-v9 HumanEval"),
    "grb_vs_grb_norules_heldout_humaneval": ("fresh_paired", "v14b-v14b_norules HumanEval"),
    "urb_vs_grb_train": ("v16_train_paired", "N-GRB_R all"),
    "grb_rerun_vs_grb_val": ("v16_val_paired", "v14b_rec-v14b all"),
}


def task_id(problem, prompt):
    return f"{problem}#{hashlib.sha1(prompt.encode()).hexdigest()[:8]}"


def write(name, rows):
    with open(os.path.join(OUT, name + ".csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["problem", "task", "a_pass", "b_pass", "a_tds", "b_tds"])
        w.writerows(rows)


def main():
    os.makedirs(OUT, exist_ok=True)

    # record what every paired() call was given, then find the ones the paper reports by their result
    seen = {}
    plain = mn.paired

    def paired(a, b, keys):
        out = plain(a, b, keys)
        seen[id(out)] = (a, b, keys)
        return out

    mn.paired = paired
    N = mn.build()

    for name, (part, label) in WANTED.items():
        a, b, keys = seen[id(N[part][label])]
        write(name, [
            (k[0], task_id(*k), int(a[k]["ok"]), int(b[k]["ok"]), repr(a[k]["tds"]), repr(b[k]["tds"]))
            for k in keys
        ])

    # call fitting on 89 MBPP training problems: built in add_final, not through paired()
    quirk = {line.strip() for line in open(f"{mn.HERE}/data/v18_fresh_quirk6.txt") if line.strip()}
    base, final = mn.passes(mn.FINAL["mbpp90_base"])[0], mn.passes(mn.FINAL["mbpp90_final"])[0]

    def tds(r):
        ok = str(r["success"]) == "True"
        return ok * math.log(10) / math.log(10 + len(r["clarification_history"] or []))

    write("callfit_vs_none_mbpp_train", [
        (x["task_id"], task_id(x["task_id"], x["prompt"].rstrip()), int(str(y["success"]) == "True"),
         int(str(x["success"]) == "True"), repr(tds(y)), repr(tds(x)))
        for x, y in zip(base, final) if x["task_id"] not in quirk
    ])
    print(f"wrote {len(WANTED) + 1} files to {OUT}")


if __name__ == "__main__":
    main()
