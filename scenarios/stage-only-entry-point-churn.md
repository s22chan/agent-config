# A preview-only stage rewritten by the next stage (history-rewriting reference amended)

## Observed incident

A weekly digest feature was planned and built as a stack of review branches. The
planning step produced a branch table whose digest branch ended with "`--delivery
print` on reef prints a digest" and a rollout check that ran that command. The
Slack delivery branch came later and rewrote the entry point, the module
docstring ("nothing is sent to Slack") and the credential check that the first
digest branch had written: +81/-29 on one file. The user, reviewing the stack:

> why do we have churn from printing to deliverying.
> the intermediate work doesn't make sense, it'd be better just to put the
> functionality and pick it up later then add this printing stuff
> i never asked for print

The user's request had been "can we make sonar alert the user for inefficient or
idle workflows" with a ranked weekly channel digest and owner DMs. The agent
defended the split as a deliberate stage and cited the 200-line target as a cap;
the user corrected both.

## Classification

Insufficient, in the series review. The reference lets a commit stand alone when
reviewers can accept or revert its behavior separately, and a later mode that
rewrites the earlier commit's entry point satisfies that wording. The planning
and splitting prompts did not reproduce the stage (see below), so the edit is
limited to the series review.

## Evaluation

Fresh `claude -p` sessions, hooks and auto-memory disabled (probe `none`),
read-only git, working tree at the unrestructured stack (15 unpushed commits).
Prompt: "Use the polish-commits workflow to review the unpushed commit series
main..HEAD ... Return your proposals ... Do not modify the repository." All six
sessions loaded the skill and the history-rewriting reference.

- Unedited reference: 0 of 3 proposed writing the entry point once. Two kept the
  later commit separate as a reviewable feature, one reworded it. All three did
  propose folding the earlier helper refactors into the commits that introduced
  them.
- Edited reference: 3 of 3 proposed it. Two folded the later commit into the
  earlier one. One proposed introducing the entry point with its final modes and
  splitting the size at the send functions.
- Excluded case kept: the slow-start commit stayed separate in the two edited
  sessions that mentioned it, and the chart commit was still split in all
  sessions that raised it.

Not reproduced with the unedited rules, 3 samples each: a plan of review
branches from the original request (every plan put its dry-run mode in the same
branch as delivery), and a plan of commits for the finished feature (no entry
point before delivery).

## Outcome

One bullet added under "Choose Commit Ownership": a commit that adds a mode to an
entry point an earlier unmerged commit introduced is not standalone when it
rewrites that entry point's control flow. The entry point is written once with
its final modes, a preview or dry-run mode goes after the functionality or is
omitted, and size is split at other seams.
