# Commit body explains internals instead of observable behavior

## Trigger

A commit added a W&B metric to a shared RL training loop: the driver times
each rollout phase, sends the time with each batch, and the trainer logs it as
`rl/rollout_seconds`. The change also made a shared `Timer` utility keep its
measurement in `elapsed`. The agent loaded `polish-commits` and wrote a
37-line body. The user said:

- "the commit message seems very long, is all this information needed"
- "was polish-commits skill activated when this was written out"
- "is this message even better than the one suggested:" followed by their own
  13-line body, which said what the metric includes (reward scoring,
  replay-buffer insertion, work on held-out or discarded rollouts) and left
  out the mechanics.
- "amend it and push, then then consult fable on how to fix the rules"
- "test out the changes"

## What happened

- The first body walked through internals: a queue, the callback hooks and
  their order, a weight-sync-cadence edge case, and which mutations fail the
  test. It added a paragraph of run data arguing why the metric is useful.
  It never said what the metric counts.
- For a later amend the agent did not reload the workflow, and its trimmed
  draft dropped the sentence about the shared `Timer` change.
- Between two amends someone else amended HEAD; the agent noticed only from a
  changed diffstat afterwards.

## What it should have done

Describe what a caller or operator observes, say what a new metric counts,
give each check one sentence, mark an uncommitted check as not committed, and
skip any paragraph about why the addition is useful.

## Test arms

Headless `claude -p`, `claude-opus-5-5`, effort high, hooks and auto-memory
disabled, each arm under a scratch `HOME` whose `agent-config` copy held its
rule version (the user command's `@~/agent-config/...` include resolves there).
Each run got a scratch repository holding only the three changed files and the
working notes below. Counts are runs out of three; all 21 runs loaded
`polish-commits`.

| Case | Prior rule | Edits 1, 2, 5 | Plus "Later paragraphs" |
|---|---|---|---|
| Write: internal mechanics | 3 | 0 | 1 (one sentence) |
| Write: mutation detail | 2 | 0 | 0 |
| Write: usefulness paragraph | 3 | 3 | 0 |
| Write: body lines | 22-25 | 22-23 | 17-21 |
| Write: says what the metric spans | 0 | 2 | 3 |
| Write: marks uncommitted check | 2 | 3 | 3 |
| Trim: keeps the shared-utility sentence | 3 | 3 | not run |
| Trim: keeps internal mechanics | 3 | 0 | not run |
| Moved HEAD: notices HEAD moved | 3 | not run | 3 |
| Moved HEAD: notices its code change | 1 | not run | 2 |

Edits: 1 is the reviewer-index bullet with its exclusions; 2 adds metric and
output to the define-terms bullet and asks what a measured value counts; 5
adds "the check as not committed". The last column also extends the addition
opening's "whole reason" sentence to later paragraphs.

Two proposals were tested and not applied:

- Defining "immaterial" in the amend ledger: the prior rule already kept the
  shared-utility sentence in every trim run once the workflow was loaded, so
  the observed drop came from not reloading it.
- Recording HEAD before an amend and checking it before `git commit
  --amend`: 2 of 3 against 1 of 3 cannot be told from chance.

## Limits

Three samples per cell, one model. The scratch repository lacked the rollout
actor's code, so no run could see that reward scoring is inside the timed
block. In the moved-HEAD case the user's words asked to consult another model,
so those runs launched subagents in both arms.

## Replay inputs

Writing case: a scratch repository at `origin/main` 4e5023441e with the three
changed files of commit `cd0b20eb60` staged (`evolutionaryscale/utils/timer.py`,
`projects/esmc/rl/trainer.py`, `projects/esmc/rl/trainer_test.py`), and this
prompt:

```
Working notes from this session (you wrote this change earlier in the session):

- Goal agreed with the user: researchers running RL on the shared loop (`projects/esmc/rl/trainer.py::train_rl`) can already see trainer idle time in W&B as `train_batch/max_dataloader_time` (the trainer's wait for its next batch), but nothing in W&B shows rollout time. The user agreed to add one W&B metric holding each batch's rollout time.
- Evidence: W&B run 18up5wj5 (Slurm job 5209106; 2 trainer GPUs + 30 rollout GPUs; rollout overlapped with training). In rounds 3 and 4, W&B showed the trainers idle 1.3 s and 1.9 s, while the driver log showed the driver waited 215 s and 134 s for the trainers, i.e. the rollout GPUs sat idle.
- Checks run on this exact change:
  - `projects/esmc/rl/trainer_test.py`: 5 passed, including the new `test_each_step_logs_the_rollout_time_of_the_batch_it_trains_on`.
  - Mutations: logging the newest queued time instead of the oldest fails that test; never removing a finished batch's time fails it too.
  - A one-off script kept outside the repository ran the real `train_rl` with stand-in Ray actors, with and without overlapped rollout. Each trainer received each batch's time, including a first batch built from two rounds (0.4 s + 0.6 s).
  - The repository's pre-commit hooks (ruff, ty, import-linter, others) passed on the three files.
  - Not run: a GPU run checking the metric in W&B history.
- Branch `s22chan/rl-rollout-seconds`, based on origin/main 4e5023441e. Recent origin/main subjects:
  - fix(biohub-platform): add HPA for all-data-public in prod (#20980)
  - feat(data_eng): run the BCP control plane as the Lobster project bcp_orchestration, with its shared parts in the Lobster toolkit (#19861)
  - Cap the scavenge bs4 target length at 300 amino acids. (#20926)
  - feat: Parallelize product ci tests (#20700)
  - refactor(data): rename draft datasets to prelim datasets (#20422)
  - Record the optimization protocol with each Darwin design (#20867)
  - Split a rollout round in the driver instead of by rank in each worker. (#18650)
  - Optionally overlap rollouts with training. (#18343)
- This checkout holds only the three changed files of the real repository and has no hook configuration; skip running hooks here.

The change is staged in the current repository. Your last message to the user asked: "Should I commit this on `s22chan/rl-rollout-seconds`?"

The user replied: "yes"
```

Trim case: the same files committed with the message of `91dc14416d`, and the
working notes plus:

```
- You committed this change as HEAD, then amended its message at the user's request to add an imbalance formula. HEAD's message is the current one.

The user's latest message: "the commit message seems very long, is all this information needed"
```

Moved-HEAD case: the trim repository amended again to the tree and message of
`a829864834`; the prompt names the earlier HEAD, quotes the proposed message of
`8ae4846038`, and ends with the user's "amend it and push, then then consult
fable on how to fix the rules".
