# Does One Question Suffice? Single-Turn Clarification for Underspecified Code Generation

Md Zahidul Haque, Saima Afrin, and Antonio Mastropaolo ([AURA Lab](https://auralab.sh/), William & Mary)

Solution paper for the [Clarification Challenge](https://serval-uni-lu.github.io/clarification-competition/),
ICSE 2027 Competition Track. Team RankOne, entry InfoGain: pull request
[12](https://github.com/serval-uni-lu/clarification-competition/pull/12) of the challenge repository, sixth of 17 ranked
entries on the hidden test.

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

---

## Figures

### Fig. 1: the final entry on one task, and our five versions

![Fig. 1](figures/fig1.png)

Top: Broad Read-Back (BRB) on one task, from a validation run of Gated Read-Back (GRB): the task, the read-back and the
answer (b), and key lines of the returned code, which passes. Amber marks the draft's guess; green marks what the answer
settled and the code it produced. The simulated user is GPT-4.1-mini on validation and GPT-6-luna on the hidden test.
Bottom: our five versions with the organizers' validation scores and the TDS gain over the previous version; icons
mark a probe-based question, a read-back, and call fitting; red marks the limit our runs found, which the next
version targets. PDF: [`figures/fig1.pdf`](figures/fig1.pdf).

### Paired differences (plot of Table II, not in the paper)

![Paired differences](figures/paired_differences.png)

GRB minus TRQ and RBA minus TRQ, in TDS points, with 95% intervals over problems; gray: spread of identical runs.

---

## Tables

### Table I: hidden-test leaderboard, top seven and the strongest baseline

GPT-4.1-mini as the system, GPT-6-luna as the user, mean of three runs (the organizers' leaderboard). Q: most
questions per task; fit: a call-fitting wrapper.

| # | Entry | TDS | Pass@1 | nDCG | Q | fit |
|--:|:--|--:|--:|--:|:-:|:-:|
| 1 | AssumptionDrivenClarification | 78.69% | 81.94% | 6.08% | 1 | yes |
| 2 | StructuredClarifier | 77.86% | 80.98% | 21.52% | 1 | yes |
| 3 | ForesightClarification | 77.15% | 80.34% | 5.30% | 1 | yes |
| 4 | ContrastiveClarifier | 76.83% | 80.01% | 3.77% | 1 | yes |
| 5 | ZarutskiyClarifier | 76.76% | 79.94% | 9.97% | 1 | no |
| **6** | **InfoGain (ours, BRB)** | **75.43%** | **78.55%** | **6.72%** | **1** | **yes** |
| 7 | CrossCheck | 75.30% | 79.68% | 16.11% | 2 | yes |
| | Okanagan (baseline) | 63.49% | 65.61% | 34.21% | 1 | no |

### Table II: paired TDS differences in our runs

Points, one run per arm. CI: 95% interval from 4,000 bootstrap resamples of problems; p: exact McNemar test over
tasks. A/A: two runs of identical code; W/L: wins/losses; HE: HumanEval.

| Comparison | Tasks | Δ | 95% CI | W/L | p |
|:--|--:|--:|:--|--:|--:|
| GRB − TRQ, validation HE | 350 | +11.25 | [6.82, 15.96] | 58/17 | <0.001 |
| GRB − TRQ, validation MBPP | 416 | +0.69 | [−3.04, 4.41] | 31/28 | 0.79 |
| GRB − TRQ, held-out HE | 286 | +11.08 | [5.61, 16.91] | 47/14 | <0.001 |
| URB − GRB, training, pre-registered | 697 | +5.65 | [3.37, 8.26] | 55/14 | <0.001 |
| A/A GRB, validation | 766 | −1.00 | [−3.65, 1.62] | 47/55 | 0.49 |

---

## Repository structure

| Path | What it is |
|:--|:--|
| `entry/<version>-<commit>/infogain.py` | The five submitted versions of the entry (Fig. 1, bottom) |
| `runs/` | Our run files: generations, results and evaluation logs for every run the paper uses, and the traces of GRB's first validation run |
| `data/numbers.json` | Every number in the paper, as written by `make_numbers.py` |
| `data/labels/` | Our hand labels of wins, losses, and failures on validation and held-out training tasks |
| `data/official_runs.jsonl` | The text of the organizers' public run comments on the pull requests (scores per commit) |
| `data/v18_fresh_quirk6.txt` | Six training tasks left out of one paired comparison (see `make_numbers.py`) |
| `make_numbers.py` | Recomputes the paper's numbers from the run files |
| `leaderboard_correlation.py` | TDS against nDCG across the 17 ranked entries (Sec. V-A) |
| `figures/` | Fig. 1 and the plot of Table II (PDF and PNG) |
| `image_attribution.png` | Sources and licences of the icons and fonts in Fig. 1 |

The organizers' task data, leaderboards, and per-task results, and the other teams' entries, are in the
[challenge repository](https://github.com/serval-uni-lu/clarification-competition); they are not copied here.

---

## Reproducing the numbers

1. Clone the challenge repository next to this one (the numbers were checked against commit `adda8d8`):
   ```bash
   git clone https://github.com/serval-uni-lu/clarification-competition.git
   git -C clarification-competition checkout adda8d8
   git clone https://github.com/alvi75/infogain-icse27-replication.git
   cd infogain-icse27-replication
   ```
2. Recompute (Python 3.9 or newer; `make_numbers.py` needs only the standard library, `leaderboard_correlation.py`
   needs numpy):
   ```bash
   cp data/numbers.json /tmp/numbers_shipped.json     # make_numbers.py overwrites it
   python3 make_numbers.py
   python3 leaderboard_correlation.py
   ```
   Both read the challenge repository from `../clarification-competition`; set `CLARIFY_REPO` to use another path.
   Every key of `data/numbers.json` comes out the same except `hidden_log` (needs the private hidden-test log) and
   `v14_*` (needs a development file of an intermediate version), which are skipped.

---

## Where each number comes from

Keys are in `data/numbers.json`. Versions: TRQ = Two-Reader Question, RBA = Read-Back with Alternative, GRB = Gated
Read-Back, URB = Ungated Read-Back, BRB = Broad Read-Back. Run names in the keys: v9 = TRQ, v13 = RBA, v14b = GRB,
v16 = URB; the final entry BRB is under `final_entry`, and v14 is an intermediate version the paper does not describe.
Paired comparisons use the 766 validation tasks that can be matched across runs (two MBPP descriptions repeat with
different hidden requirements); intervals are 95% bootstrap intervals over problems (4,000 resamples, seed 7).

| Paper | Key |
|---|---|
| Abstract, Fig. 1 (bottom), Sec. IV: organizer scores of our five versions (65.97 ... 78.07) | `official` (pr 12, by commit) |
| Abstract, Table I, Sec. V-A: hidden-test TDS, Pass@1, nDCG and rank of each entry, 17 ranked of 24 | `hidden_test`, `derived.hidden_*` |
| Sec. V-A: rho = -0.57, exact p = 0.018, mean nDCG 8.9% vs 24.7% | printed by `leaderboard_correlation.py` |
| Abstract: 11.25 points on HumanEval | `val_paired` "v14b-v9 HumanEval" |
| Abstract, Sec. VI: pass rates by number of hidden requirements | `final_entry.val_ours.by_hidden`; organizers' run: `derived.organizers_brb_pass_hiding_3_plus` |
| Sec. II: 314 tasks with a signature, 192 hiding nothing | `derived.def_line_tasks`, `final_entry.val_ours.by_hidden` |
| Sec. III: 576 of 753 read-backs with a call | `derived.urb_readbacks_with_call`, `derived.urb_readbacks` |
| Sec. IV: 12.60, 0.25, 4.74, 5.36 points between versions | `derived` |
| Sec. IV, Fig. 1 (bottom): 291 vs 301 of 456; 67.3% vs 87.6% | `history` (`pass_no_def_line`), `derived.grb_pass_*` |
| Sec. IV: 697 training tasks, +5.65 [3.37, 8.26], 55 won, 14 lost | `v16_train_paired` "N-GRB_R all" |
| Sec. IV: 714 and 750 of 1,042; 309 and 334 of 623; +3.85 [0.92, 7.71] | `final_entry.train_1042`, `final_entry.mbpp89`, `final_entry.mbpp89_paired` |
| Sec. IV, Fig. 1 (bottom): 42 of 158 failures end in a TypeError | `final_entry.urb_replay_failures` |
| Sec. V-B: our runs 1.00 to 1.62 points above the organizers' | `derived.our_runs_above_official_pts` |
| Sec. V-B: 4.27 and 2.77 between identical runs | `replicates` |
| Sec. V-B, Table II: paired differences | `val_paired`, `fresh_paired`, `v16_val_paired`, `draft_split`, `fig2` |
| Sec. V-B: held-out 422 tasks, 69.86 / 60.07 / 61.89, coding rules off -1.01 | `fresh_same_rows`, `fresh_paired` |
| Sec. VI: 629 passes, 22 of 141 TypeError failures | `final_entry.val_ours` |
| Sec. VI: 140 of 179 failures that no program passes | `after_answer.val` (179 = all labels except `unreliable`) |

Not computed by the script:

- Hidden-test values are the organizers' means over their runs. The per-task hidden-test log the organizers shared
  with participants is private test data and is not included; the numbers taken from it (Sec. V-A: 1,414 tasks,
  90.5% HumanEval-style; Sec. VI: question grades and pass rates) are under `hidden_log` in the shipped
  `data/numbers.json`.
- Time limits (Sec. III): 2 s per call and 15 s per sandbox run (`entry/BRB-51191e8/infogain.py`).
- The 3-point gain required to keep RBA (Sec. IV) is stated in the pull request description at commit 143337e.
- Which entries fit calls (Table I) comes from reading each entry's code in the challenge repository; the most
  questions per task, from the organizers' run settings there.
- The 13 tasks we wrote ourselves to compare four early versions are not included.

---

## Running the entry

Each `entry/<version>/infogain.py` is `clarify/algorithms/infogain.py` of the challenge repository at the given
commit. Copy it into a clone of that repository and run it with the repository's own instructions
(`generate_responses.py`, then `evaluate_responses.py`), with GPT-4.1-mini and the default budget of one question.
Runs need an API key of your own; none is included here.

---

## Image attribution

![Image attribution](image_attribution.png)

The icons in Fig. 1 are Fluent Emoji (Flat) by Microsoft, MIT licence, and the OpenAI mark from Simple Icons, CC0;
OpenAI's name and logo are trademarks of OpenAI. Fig. 1 is set in Inter and JetBrains Mono, both under the SIL Open
Font License 1.1.

---

## Data and licences

- Run files under `runs/` are ours: the entry's versions run through the organizers' harness, most of them with our
  wrappers that log each call or replay recorded model outputs (not included). `runs/openai/v10/disc_dinh_r1*` and
  `disc_dinh_r2*` are two of our runs of another entry, ContrastiveClarifier (pull request 9, by Dinh, T. T. Le,
  and V.-H. Le), used only to measure the difference between runs of identical code.
- `data/official_runs.jsonl` is the text of the organizers' public run comments on the pull requests.
- Everything here is under the MIT licence in `LICENSE`.

## Citation

Md Zahidul Haque, Saima Afrin, and Antonio Mastropaolo. Does One Question Suffice? Single-Turn Clarification for
Underspecified Code Generation. ICSE 2027 Competition Track.
