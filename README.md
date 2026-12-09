# Does One Question Suffice? Single-Turn Clarification for Underspecified Code Generation

Md Zahidul Haque, Saima Afrin, and Antonio Mastropaolo ([AURA Lab](https://auralab.sh/), William & Mary)

Solution paper for the [Clarification Challenge](https://serval-uni-lu.github.io/clarification-competition/),
ICSE 2027 Competition Track. Team RankOne, entry InfoGain: pull request
[12](https://github.com/serval-uni-lu/clarification-competition/pull/12) of the challenge repository, sixth of 17 ranked
entries on the hidden test.

## Abstract

A natural-language prompt can leave the behavior of a program open to interpretation. If a code model can ask the
user one question to clarify that behavior, what should it ask? In the Clarification Challenge at the 2027
International Conference on Software Engineering (ICSE), our initial system, InfoGain, asked a simulated user to
choose between plausible behaviors. Failed tests and clarification exchanges showed that answering the question could
leave a mistaken assumption in the code. Drawing on two other entries, we tried *read-back*, describing the draft's
behavior and inviting a correction. On HumanEval-style validation tasks, one version combined revised coding
instructions with read-back when the prompt supplied a function signature (name and parameters). In two paired
comparisons with GPT-4.1-mini, it outscored the initial system by 11.25 and 8.51 points in turn-discounted success
(TDS), which discounts passing solutions for each question asked. The final system also used read-back without
signatures and adapted calls to generated functions. It scored 78.07% TDS on validation and 75.43% on the organizers'
hidden test, sixth among 17 ranked entries. It solved 44 of 121 validation tasks whose prompts omitted at least three
requirements.

---

## The five versions

We submitted five versions to the challenge, in this order. Scores are the organizers' validation TDS; only the
final entry ran on the hidden test (75.43%). Each version's code is the file the organizers ran, and its runs are
named after it in [`runs/`](runs) (see [`runs/README.md`](runs/README.md)).

| # | Version | Commit | What it changed | Validation TDS | Code |
|--:|:--|:--|:--|--:|:--|
| 1 | Two-Reader Question (TRQ) | [2e6cba6](https://github.com/serval-uni-lu/clarification-competition/pull/12/commits/2e6cba637b8c1530eefc7d7b8d04fcfda5655e64) | Asks the user to choose between competing interpretations, using disagreements between drafts | 65.97% | [`infogain_trq.py`](entry/1-TRQ-2e6cba6/infogain_trq.py) |
| 2 | Read-Back with Alternative (RBA) | [143337e](https://github.com/serval-uni-lu/clarification-competition/pull/12/commits/143337e738a056f9e246aecaeb859f11f86d25c5) | Describes the leading draft and offers one alternative; adds coding rules and repair attempts | 66.22% | [`infogain_rba.py`](entry/2-RBA-143337e/infogain_rba.py) |
| 3 | Gated Read-Back (GRB) | [8616a47](https://github.com/serval-uni-lu/clarification-competition/pull/12/commits/8616a4713d29d0053c6e82c4afce7ec528e32d3b) | Describes the draft when the task gives a signature, otherwise asks how to call the function | 70.96% | [`infogain_grb.py`](entry/3-GRB-8616a47/infogain_grb.py) |
| 4 | Ungated Read-Back (URB) | [a67cd14](https://github.com/serval-uni-lu/clarification-competition/pull/12/commits/a67cd14d56e108692780fd0fb463b5572ef85ef0) | Describes the draft with or without a signature | 76.32% | [`infogain_urb.py`](entry/4-URB-a67cd14/infogain_urb.py) |
| 5 | Broad Read-Back (BRB), final entry | [51191e8](https://github.com/serval-uni-lu/clarification-competition/pull/12/commits/51191e85a273b82490a2fa9cdd0ff25689a4ca3d) | Adds call fitting and nine settings informed by validation failures | 78.07% | [`infogain_brb.py`](entry/5-BRB-51191e8/infogain_brb.py) |

---

## Figures

### Fig. 1: the final entry on one task, and our five versions

![Fig. 1](figures/fig1.png)

The top row illustrates the final entry, Broad Read-Back (BRB), using a recorded exchange from Gated Read-Back (GRB)
on HumanEval/40. Amber marks the initial assumption and green marks the correction. The simulated user is
GPT-4.1-mini on validation and GPT-6-luna on the hidden test. Bottom: our five versions with the organizers'
validation scores and the TDS gain over the previous version; a probe-based question (test tube), a read-back
(speaking head), call fitting (puzzle piece), and the limit the next version targets (red cross). PDF: [`figures/fig1.pdf`](figures/fig1.pdf).


---

## Tables

### Table I: hidden-test leaderboard, top seven and the strongest baseline

Three-run means from the organizers' leaderboard, GPT-4.1-mini as the system and GPT-6-luna as the user. Q gives
the maximum questions per task. Fit marks entries that adapt calls to the generated function.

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

TDS difference (Δ, first minus second, in points) and 95% CI from 4,000 bootstrap resamples of problems. W/L counts
wins and losses for the first listed run. p is the exact McNemar p-value, bold if p < 0.05. HE denotes HumanEval.
The last row compares a rerun with the first run of unchanged code. Computed by `stats/paired_tests.R`.

| Comparison | Tasks | Δ | 95% CI | W/L | p |
|:--|--:|--:|:--|--:|--:|
| GRB − TRQ, validation HE | 350 | +11.25 | [6.62, 15.73] | 58/17 | **<0.001** |
| GRB − TRQ, validation MBPP | 416 | +0.69 | [−2.99, 4.39] | 31/28 | 0.79 |
| GRB − TRQ, training HE | 286 | +11.08 | [5.39, 17.12] | 47/14 | **<0.001** |
| URB − GRB, training replay | 697 | +5.65 | [3.32, 8.34] | 55/14 | **<0.001** |
| GRB repeat, validation | 766 | −1.00 | [−3.61, 1.55] | 47/55 | 0.49 |

---

## Repository structure

| Path | What it is |
|:--|:--|
| `entry/<n>-<version>-<commit>/infogain_<version>.py` | The five submitted versions of the entry, in order (Fig. 1, bottom) |
| `runs/` | Our run files, named by version: generations, results and evaluation logs for every run the paper uses, and the traces of GRB's first validation run. [`runs/README.md`](runs/README.md) says what each one is |
| `data/numbers.json` | Every number in the paper, as written by `make_numbers.py` |
| `data/labels/` | Our hand labels of GRB's wins and losses against TRQ on validation HumanEval tasks (57 of the 58 wins, one on HumanEval/6 is unlabelled, and all 17 losses) and of failures on validation and training tasks |
| `data/official_runs.jsonl` | The text of the organizers' public run comments on the pull requests (scores per commit) |
| `data/v18_fresh_quirk6.txt` | The six MBPP problems the lower-case alias was written on. Only Mbpp/770 (seven tasks) is in the 630-task call-fitting sample, so that comparison uses 623 tasks (see `make_numbers.py`) |
| `data/paired/` | One CSV per paired comparison in the paper: problem, task, and pass and TDS for both arms |
| `make_numbers.py` | Recomputes the paper's counts, rates and differences from the run files |
| `export_pairs.py` | Writes `data/paired/` from the same run files, for the R tests |
| `stats/paired_tests.R` | Bootstrap intervals and exact McNemar tests (Table II, Sec. III-B, Sec. IV-B); output in `stats/paired_tests_RESULTS.txt` |
| `stats/leaderboard_correlation.R` | Exact Spearman test of TDS against nDCG across the 17 ranked entries (Sec. IV-A); output in `stats/leaderboard_correlation_RESULTS.txt` |
| `figures/` | Fig. 1 (PDF and PNG) |
| `image_attribution.png` | Sources and licences of the icons and fonts in Fig. 1 |
| `LICENSES/` | Licence texts of the challenge's data and of the icons in Fig. 1 |

The organizers' data files, leaderboards, and the other teams' entries are in the
[challenge repository](https://github.com/serval-uni-lu/clarification-competition) and are not copied here, but each
run file repeats the description of every task it ran (see Data and licences).

---

## Reproducing the numbers

1. Clone the challenge repository next to this one (the numbers were checked against commit `adda8d8`):
   ```bash
   git clone https://github.com/serval-uni-lu/clarification-competition.git
   git -C clarification-competition checkout adda8d8
   git clone https://github.com/alvi75/infogain-icse27-replication.git
   cd infogain-icse27-replication
   ```
2. Recompute the counts and rates (Python 3.9 or newer, standard library only):
   ```bash
   cp data/numbers.json /tmp/numbers_shipped.json     # make_numbers.py overwrites it
   python3 make_numbers.py
   python3 export_pairs.py                            # rewrites data/paired/
   ```
   Every key of `data/numbers.json` comes out the same except `hidden_log` (needs the private hidden-test log) and
   `v14_*` (needs a development file of an intermediate version), which are skipped.
3. Run the statistical tests (R 4.x, base packages only):
   ```bash
   Rscript stats/paired_tests.R
   Rscript stats/leaderboard_correlation.R
   ```
   The scripts read the challenge repository from `../clarification-competition`; set `CLARIFY_REPO` to use another
   path. The paper's intervals and p-values are the ones in `stats/*_RESULTS.txt`. `data/numbers.json` also keeps
   an earlier bootstrap of the same intervals made in Python with other random draws; its bounds differ from the R
   ones by up to 0.25 points, and its differences, win/loss counts and p-values are the same.

---

## Where each number comes from

Keys are in `data/numbers.json`. Versions: TRQ = Two-Reader Question, RBA = Read-Back with Alternative, GRB = Gated
Read-Back, URB = Ungated Read-Back, BRB = Broad Read-Back. Run names in the keys are our development numbers (the run files are named by version instead): v9 = TRQ, v13 = RBA, v14b = GRB,
v16 = URB, v14b_rec = GRB's second validation run; the final entry BRB is under `final_entry`, and v14 is an intermediate version the paper does not describe.
Paired comparisons use the 766 validation tasks that can be matched across runs (two MBPP descriptions repeat with
different hidden requirements). Every interval and p-value in the paper comes from the R scripts in `stats/`: 95%
bootstrap intervals over problems (4,000 resamples, seed 7) and exact McNemar tests.

| Paper | Key |
|---|---|
| Abstract, Fig. 1 (bottom), Sec. III-B: organizer scores of our five versions (65.97 ... 78.07) and the gains between them | `official` (pr 12, by commit); gains: differences of consecutive scores (`derived.*_minus_*_pts`) |
| Abstract, Table I, Sec. IV-A: hidden-test TDS, Pass@1, nDCG and rank of each entry, 17 ranked of 24; 0.13 points above CrossCheck | `hidden_test`, `derived.hidden_*` |
| Sec. IV-A: rho = -0.57, exact p = 0.018 | `stats/leaderboard_correlation_RESULTS.txt` |
| Abstract, Sec. IV-B: 11.25 and 8.51 points on HumanEval; 58 and 17 tasks passed by one version only | `stats/paired_tests_RESULTS.txt` (`grb_vs_trq_val_humaneval`); second run: `v16_val_paired` "v14b_rec-v9 HumanEval" |
| Abstract, Sec. IV-B: 44 of 121 tasks hiding three or more requirements in the organizers' run, 47 of 121 in ours; pass rates by number of hidden requirements | `derived.organizers_brb_pass_hiding_3_plus`, `final_entry.val_ours.by_hidden` |
| Sec. III-A: 576 of 753 read-backs with a call | `derived.urb_readbacks_with_call`, `derived.urb_readbacks` |
| Sec. III-B: 291 vs 301 of 456; 87.6% vs 67.3% | `history` (`pass_no_def_line`), `derived.grb_pass_*` |
| Sec. III-B: 697 training tasks, +5.65 [3.32, 8.34], 55 wins, 14 losses; +10.33 on the 381 without a signature | `stats/paired_tests_RESULTS.txt` (`urb_vs_grb_train`); `v16_train_paired` "N-GRB_R no def line" |
| Sec. III-B: 42 of 158 failures raise a TypeError | `final_entry.urb_replay_failures` |
| Sec. III-B: 714 and 750 of 1,042; 630 MBPP tasks, seven left out; 309 and 334 of 623; +3.85 [0.92, 7.55] | `final_entry.train_1042`, `final_entry.mbpp90`, `final_entry.mbpp89`; interval: `stats/paired_tests_RESULTS.txt` (`callfit_vs_none_mbpp_train`) |
| Sec. III-C: 314 tasks with a signature, 192 hiding nothing, 766 paired tasks | `derived.def_line_tasks`, `final_entry.val_ours.by_hidden`, `stats/paired_tests_RESULTS.txt` |
| Sec. IV-B, Fig. 1 (top): the HumanEval/40 exchange | `runs/traces/3_GRB_validation/triples_sum_to_zero_e16b95666b.json` |
| Sec. IV-B: 261 tasks, +11.41 [6.23, 16.75]; 416 MBPP tasks, +0.69; 766 tasks, +5.52 [2.50, 8.60] | `stats/paired_tests_RESULTS.txt` |
| Sec. IV-B: 286 variants of 25 training problems, +11.08; +10.44 on the 138 rerun in both arms; coding rules off lowers GRB by 1.01 [-3.28, 5.20] | `stats/paired_tests_RESULTS.txt` (`grb_vs_trq_train_humaneval`, `grb_vs_grb_norules_train_humaneval`); `fresh_paired` "v14b-v9 HumanEval both rerun" |
| Sec. IV-B: 140 of 179 failures that no program passes | `after_answer.val` (179 = all labels except `unreliable`) |
| Sec. V: 4.27 and 2.77 points between identical runs on 382 tasks | `replicates` |
| Table II | `stats/paired_tests_RESULTS.txt` (data in `data/paired/`) |

Not computed by the script:

- Hidden-test values are the organizers' means over their runs. The per-task hidden-test log the organizers shared
  with participants is private test data and is not included; the numbers taken from it (Sec. IV-A: 1,414 tasks,
  90.5% HumanEval-style) are under `hidden_log` in the shipped `data/numbers.json`.
- Time limits (Sec. III-A): 2 s per call and 15 s per sandbox run (`entry/5-BRB-51191e8/infogain_brb.py`).
- The 3-point target RBA missed (Sec. III-B) is stated in the pull request description at commit 143337e.
- Which entries fit calls (Table I) comes from reading each entry's code in the challenge repository; the most
  questions per task, from the organizers' run settings there.
- The 13 tasks we wrote ourselves to compare four early versions (Sec. V) are not included.

---

## Running the entry

Each `entry/<n>-<version>-<commit>/infogain_<version>.py` is `clarify/algorithms/infogain.py` at the given commit
of our [pull request](https://github.com/serval-uni-lu/clarification-competition/pull/12), byte for byte; only the
file name is ours. In a clone of that repository, give its path to `generate_responses.py` and then run
`evaluate_responses.py`, as the repository's instructions say, with GPT-4.1-mini and the default budget of one
question.
Runs need an API key of your own; none is included here.

---

## Image attribution

![Image attribution](image_attribution.png)

The icons in Fig. 1 are Fluent Emoji (Flat) by Microsoft, MIT licence, and the OpenAI mark from Simple Icons, CC0;
OpenAI's name and logo are trademarks of OpenAI. Fig. 1 is set in Inter and JetBrains Mono, both under the SIL Open
Font License 1.1. Microsoft's licence text for the icons is in `LICENSES/fluentui-emoji.txt`.

---

## Data and licences

- Run files under `runs/` are ours: the entry's versions run through the organizers' harness, most of them with our
  wrappers that log each call or replay recorded model outputs (not included). `runs/repeat_runs/contrastive_clarifier_run1*` and
  `contrastive_clarifier_run2*` are two of our runs of another entry, ContrastiveClarifier (pull request 9, by Dinh, T. T. Le,
  and V.-H. Le), used only to measure the difference between runs of identical code.
- `runs/training_urb_vs_grb/` holds 699 training tasks from 80 training problems, used for the URB-against-GRB
  replay in Sec. III-B. They are not the hidden test.
- `data/official_runs.jsonl` is the text of the organizers' public run comments on the pull requests.
- Our code, scripts, figures, labels, and run outputs are under the MIT licence in `LICENSE`.
- The task descriptions inside the run files come from the challenge's data, under its MIT licence
  (`LICENSES/clarification-competition.txt`, Serval Research Group); the HumanEval and MBPP problems behind them keep
  their own licences. `data/official_runs.jsonl` quotes the organizers' public comments.
