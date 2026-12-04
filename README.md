# Replication package: Does One Question Suffice? Single-Turn Clarification for Underspecified Code Generation

Md Zahidul Haque, Saima Afrin, and Antonio Mastropaolo, William & Mary.
Solution paper for the Clarification Challenge, ICSE 2027 Competition Track. Team RankOne, entry InfoGain
(pull request 12 of https://github.com/serval-uni-lu/clarification-competition).

## Abstract

Code models often receive task descriptions that are ambiguous, incomplete, or contradictory. The Clarification
Challenge at ICSE 2027 lets a system clarify them by asking a simulated user, by default one question per task, and
ranks entries by turn-discounted success (TDS), i.e., the share of tasks solved, discounted per question. We
describe InfoGain, our entry, from a first version that asked where two developers would write different code to a
final one that reads its leading draft back to the user for correction, an idea we adopted from two other entries.
In the organizers' runs, the first version reaches 65.97% TDS on validation. The final entry, which also fits test
calls to the program's signature with a wrapper the organizers discourage, reaches 78.07% on validation and 75.43%
on the hidden test, sixth of 17 ranked entries. In our own runs with GPT-4.1-mini, Gated Read-Back, which reads back
only on tasks with a signature, is 11.25 TDS points above the first version on HumanEval-style tasks. With one
question, our results suggest that stating what the program does is a stronger question than asking where programs
differ on HumanEval-style tasks, though not on MBPP-style ones. However, our entry passes fewer than half of the
validation tasks that hide three or more requirements.

## Contents

| Path | What it is |
|---|---|
| `make_numbers.py` | Recomputes every analysis number in the paper and writes `data/numbers.json` |
| `data/numbers.json` | The output the paper was written from |
| `data/official_runs.jsonl` | The organizers' validation-run comments on the entries' pull requests (scores per commit) |
| `data/final_results_2026-11-22/` | The organizers' hidden-test leaderboard (`private-leaderboard_3611715.csv`), validation leaderboard, and their per-task validation results for our final entry, copied unedited |
| `data/labels/` | Our hand labels of wins, losses, and failures on validation and held-out training tasks |
| `competition/` | The run files our numbers come from (`runs/`), and the organizers' task data they need (`data/`, `docs/`), with the organizers' licence |
| `entry/<version>-<commit>/infogain.py` | The five submitted versions of the entry, as in the lower row of the paper's Fig. 1 |
| `leaderboard_correlation.py` | TDS against nDCG across the 17 ranked hidden-test entries (Sec. V-A); needs numpy |
| `figures/` | The upper part of the paper's Fig. 1 (`fig1_method_example.pdf`), and a plot of the paired differences in Table II (`fig2_gain.pdf`, not in the paper) |

## Reproducing the numbers

Python 3.9 or newer, standard library only:

```
python3 make_numbers.py
```

This rewrites `data/numbers.json`; copy the shipped file aside first to compare the two. Every key comes out
the same except two that need files not included here and are skipped: `v14_*` (the organizers' package) and
`hidden_log` (the private hidden-test log).
The script reads `competition/` next to it; set `CLARIFY_REPO` to use another location.

## Where each number comes from

Keys are in `data/numbers.json`. Versions: TRQ = Two-Reader Question, RBA = Read-Back with Alternative, GRB = Gated
Read-Back, URB = Ungated Read-Back, BRB = Broad Read-Back. Run names in the keys: v9 = TRQ, v13 = RBA, v14b = GRB, v16 = URB; the final
entry BRB is under `final_entry`, and v14 is an intermediate version the paper does not describe. Paired comparisons use the 766 validation tasks that can be matched across runs
(two MBPP descriptions repeat with different hidden requirements); intervals are 95% bootstrap intervals over
problems (4,000 resamples, seed 7).

| Paper | Key |
|---|---|
| Abstract, Fig. 1 (bottom), Sec. IV: organizer scores of our five versions (65.97 ... 78.07) | `official` (pr 12, by commit) |
| Abstract, Table I, Sec. V-A: hidden-test TDS, rank, 17 ranked of 24, Pass@1, nDCG | `hidden_test`, `derived.hidden_*` |
| Sec. V-A: rho = -0.57, exact p = 0.018, mean nDCG 8.9% vs 24.7% | printed by `leaderboard_correlation.py` |
| Abstract: 11.25 points on HumanEval | `val_paired` "v14b-v9 HumanEval" |
| Abstract, Sec. VI: pass rates by number of hidden requirements | `final_entry.val_ours.by_hidden`; organizers' run: `derived.organizers_brb_pass_hiding_3_plus` |
| Sec. II: 314 tasks with a signature, 192 hiding nothing | `derived.def_line_tasks`, `final_entry.val_ours.by_hidden` |
| Sec. III: 576 of 753 read-backs with a call | `derived.urb_readbacks_with_call`, `derived.urb_readbacks` |
| Sec. IV: 12.60, 0.25, 4.74, 5.36 points between versions | `derived` |
| Sec. IV: 291 vs 301 of 456; 67.3% vs 87.6% | `history` (`pass_no_def_line`), `derived.grb_pass_*` |
| Sec. IV: 697 training tasks, +5.65 [3.37, 8.26], 55 won, 14 lost | `v16_train_paired` "N-GRB_R all" |
| Sec. IV: 714 and 750 of 1,042; 309 and 334 of 623; +3.85 [0.92, 7.71] | `final_entry.train_1042`, `final_entry.mbpp89`, `final_entry.mbpp89_paired` |
| Sec. IV: 42 of 158 failures end in a TypeError | `final_entry.urb_replay_failures` |
| Sec. V-B: our runs 1.00 to 1.62 points above the organizers' | `derived.our_runs_above_official_pts` |
| Sec. V-B: 4.27 and 2.77 between identical runs | `replicates` |
| Sec. V-B, Table II, `figures/fig2_gain.pdf`: paired differences | `val_paired`, `fresh_paired`, `v16_val_paired`, `draft_split`, `fig2` |
| Sec. V-B: 74 tasks read, 41 wins, 8 losses | `win_loss_classes`, `labelled_tasks` |
| Sec. V-B: held-out 422 tasks, 69.86 / 60.07 / 61.89, coding rules off -1.01 | `fresh_same_rows`, `fresh_paired` |
| Sec. VI: 629 passes, 22 of 141 TypeError failures | `final_entry.val_ours` |
| Sec. VI: 140 of 179 failures that no program passes | `after_answer.val` (179 = all labels except `unreliable`) |

Not computed by the script:

- Hidden-test values are the organizers' means over their runs. The per-task hidden-test log the organizers shared
  with participants is private test data and is not included; the numbers taken from it (Sec. V-A: 1,414 tasks,
  90.5% HumanEval-style; Sec. VI: question grades and pass rates) are under `hidden_log` in the shipped
  `data/numbers.json`, and `make_numbers.py` skips that step when the log is absent.
- Time limits (Sec. III): 2 s per call and 15 s per sandbox run (`entry/BRB-51191e8/infogain.py`, lines 327, 339,
  444), 200 s per task (line 1379).
- The 3-point gain required to keep RBA (Sec. IV) is stated in the pull request description at commit 143337e.
- The number of other entries with a call wrapper (Sec. III) comes from reading each entry's submitted code at the
  commit of its latest organizer run (`data/official_runs.jsonl`).
- The 13 tasks we wrote ourselves to compare four early versions are not included.

## Running the entry

Each `entry/<version>/infogain.py` is `clarify/algorithms/infogain.py` of the challenge repository at the given
commit. It runs inside that repository with its own instructions (`generate_responses.py`, then
`evaluate_responses.py`), with GPT-4.1-mini and the default budget of one question. Runs need an API key of your
own; none is included here.

## Data and licences

- Run files under `competition/runs/` were produced by running the entry's versions through the organizers'
  harness, most of them with our wrappers that log each call or replay recorded model outputs (not included).
  `competition/runs/openai/v10/disc_dinh_r1*` and `disc_dinh_r2*` are two of our runs of another
  entry, ContrastiveClarifier (pull request 9, by Dinh, T. T. Le, and V.-H. Le), used only to measure the difference between
  runs of identical code.
- `competition/data/`, `competition/docs/`, and the files in `data/final_results_2026-11-22/` come from the
  organizers' repository, under its MIT licence (`competition/LICENSE`); `data/official_runs.jsonl` is the text
  of their public run comments on the pull requests.
- Everything else is ours, under the MIT licence in `LICENSE`.

## Citation

Md Zahidul Haque, Saima Afrin, and Antonio Mastropaolo. Does One Question Suffice? Single-Turn Clarification for
Underspecified Code Generation. ICSE 2027 Competition Track.
