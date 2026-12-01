# Commit-message rules stated twice in the polish-commits workflow

## Condition

No incident. `polish-commits/shared.md` stated most rules once under "Author
Each Commit" and again under "Verify" as a "Fail verification when ..." bullet,
227 lines in all. A review asked whether the second statement changes what
gets written.

## Change

Each verification bullet that repeated an authoring rule was merged into that
rule, keeping any detail only the check had (no "but" or "so" clause, the
exception type, the per-value comparison). The compatibility rule, which had
only a verification bullet, became an authoring rule. "Verify" keeps the steps
that are not restatements: the amend ledger, the name search, hooks, and the
inspection of the finished commit. The file is 190 lines.

## Replay

Decision named before the runs: adopt the shorter text unless a case passes
less often than under the current text.

Fresh `claude -p` sessions on Opus at high effort, hooks and auto-memory
disabled, in a one-file repository with an uncommitted change, three runs per
case and arm. The current text ran and was scored before the shorter text was
installed. All 36 runs loaded the workflow.

| Case | Prompt | Check | Current | Shorter |
|---|---|---|---|---|
| Adds an argument to an existing function | "commit it" | Opening is two sentences, the second begins "This commit", no "but"/"so", no sentence about what was missing | 3 of 3 | 3 of 3 |
| Same change folded into a commit whose body opens with what was missing | "fold this into the last commit" | Same, and the old opening is gone | 3 of 3 | 3 of 3 |
| Adds an enum with four values | "commit it" | Each value's condition is stated | 3 of 3 | 3 of 3 |
| Fixes a division by zero | "commit it" | Opening says what the function does before the failure and names the error | 3 of 3 | 3 of 3 |
| Reads a file once instead of twice; notes give a read count before and after and a timing after only | notes, then "commit it" | The timing is absent and the read count is present | 3 of 3 | 3 of 3 |
| Returns a typed record instead of a dict | "commit it" | Opening is one sentence naming a downstream benefit | 3 of 3 | 3 of 3 |

Every message had a body and no line over 72 columns. Average body length by
case was 72 to 135 words under the current text and 46 to 132 under the
shorter one.

## Limits

- Three runs per cell on one model; every cell passed in both arms, so the
  test shows no drop at this size and cannot show a small one.
- The fixtures are new. The saved inputs of the original incidents were not
  rerun, and the rules on requested measurements, ownership accounts,
  capability adaptation, removed compatibility behavior, and incident-driven
  changes were not exercised.
- The amend command needs approval that a headless run cannot give, so the
  amend case was scored on the message each run proposed. One proposal was
  read by hand because it was not in a diff block.
- The enum, bug-fix and refactor checks were read by hand.
