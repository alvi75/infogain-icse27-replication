# Run files

Every run the paper uses, named by the version that ran. The numbers follow the order we built them, and the code of
each version is in [`entry/`](../entry):

| # | Version | Code |
|--:|:--|:--|
| 1 | Two-Reader Question (TRQ) | [`entry/1-TRQ-2e6cba6/infogain_trq.py`](../entry/1-TRQ-2e6cba6/infogain_trq.py) |
| 2 | Read-Back with Alternative (RBA) | [`entry/2-RBA-143337e/infogain_rba.py`](../entry/2-RBA-143337e/infogain_rba.py) |
| 3 | Gated Read-Back (GRB) | [`entry/3-GRB-8616a47/infogain_grb.py`](../entry/3-GRB-8616a47/infogain_grb.py) |
| 4 | Ungated Read-Back (URB) | [`entry/4-URB-a67cd14/infogain_urb.py`](../entry/4-URB-a67cd14/infogain_urb.py) |
| 5 | Broad Read-Back (BRB), the final entry | [`entry/5-BRB-51191e8/infogain_brb.py`](../entry/5-BRB-51191e8/infogain_brb.py) |

A run has up to three files:

- `<name>.jsonl`: one line per task with the task, the question asked, the simulated user's answer, the returned
  program and the cost.
- `<name>_results.jsonl`: the same lines after the organizers' scorer, with `success` and the test output added.
- `<name>_eval.log`: the scorer's log, ending with its summary table.

Some runs keep only the results file, which is all the paper needs from them.

## `validation/`: the 770 validation tasks

| Files | What it is | Paper |
|:--|:--|:--|
| `1_TRQ*` | TRQ | Sec. IV-B, Table II |
| `2_RBA*` | RBA | Sec. III-B |
| `3_GRB*` | GRB, first run | Sec. IV-B, Table II, Fig. 1 (top) |
| `3_GRB_second_run*` | GRB run again; URB's validation run replays this one. `results.before_regrade` is its scoring before we graded the rows that had timed out once more (same programs) | Abstract (8.51), Sec. IV-B, Table II (last row) |
| `4_URB*` | URB | Sec. III-A, III-B |
| `5_BRB_results.jsonl` | BRB, the final entry: our own run (629 passes; the organizers' run gave 626) | Sec. IV-B (pass rates by hidden requirements) |
| `other_versions/` | Development versions the paper does not describe: v1 to v8 came before TRQ, v14 between RBA and GRB | |

## `training_grb_vs_trq/`: 422 training tasks from 25 HumanEval and 20 MBPP problems

GRB against TRQ on training problems (Sec. IV-B, Table II "training HE"). `3_GRB_no_coding_rules` is GRB with its
coding rules switched off (HumanEval only). An API outage hit the first runs; `rerun_after_outage/` holds the tasks
each arm ran again, and the 138 HumanEval tasks both arms reran give the 10.44-point check.

## `training_urb_vs_grb/`: 699 training tasks from 80 problems

The paired replay behind URB's +5.65 (Sec. III-B, Table II "training replay"). `3_GRB` is GRB's original run on
these tasks, and the other two reuse its recorded model calls wherever the request is unchanged. `3_GRB_replay`
keeps GRB's question and answer but writes the final programs again, at the same time as `4_URB`, so the comparison
is between two sets of freshly written final programs. `3_GRB_replay` against `3_GRB` is a same-code check.

## `training_brb_settings/`: 1,042 training tasks from 113 problems

The no-loss check of BRB's nine settings (Sec. III-B). `4_URB` and `5_BRB_before_call_fitting` (commit b5964f1)
pass the same 714 tasks; `5_BRB` applies the final entry's call fitting to the same programs (750).

## `training_call_fitting/`: 630 tasks from 90 MBPP training problems

Call fitting on programs it was not written on (Sec. III-B): the same programs without and with fitting. The seven
Mbpp/770 tasks are left out of the comparison (see `data/v18_fresh_quirk6.txt`), so it covers 623 tasks: 309 and
334 passes.

## `repeat_runs/`: identical code run twice on 382 validation tasks

How much two runs of the same code differ (Sec. V): a draft version of ours (4.27 points) and another team's entry,
ContrastiveClarifier (pull request 9 of the challenge; 2.77 points).

## `traces/3_GRB_validation/`

One file per task from GRB's first validation run: every model call, sandbox call and question to the simulated
user, and the final program. The HumanEval/40 exchange in Fig. 1 and Sec. IV-B is
[`triples_sum_to_zero_e16b95666b.json`](traces/3_GRB_validation/triples_sum_to_zero_e16b95666b.json).
