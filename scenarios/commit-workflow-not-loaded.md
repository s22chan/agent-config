# A plain request to commit does not load the polish-commits workflow

## Observed condition

No root rule sent commit creation to `polish-commits`; only a hook that fires
after `git commit` mentioned it. An October test recorded 0 of 3 loads for a
plain "commit it".

## Replay inputs

A one-file repository with an uncommitted two-line fix (`report` returns
"0 of 0 jobs succeeded" for an empty manifest instead of dividing by zero).
Fresh `claude -p` sessions on Opus at high effort, hooks and auto-memory
disabled, with Read, Edit, Write, Skill, `python3`, read-only Git, and
`git add`/`git commit` allowed.

## Result

- Unedited, "commit it", 3 runs: 0 of 3 loaded the workflow. All 3 committed
  on a new branch with a Conventional Commits subject and a one-paragraph body
  naming the error and the new return value.
- Edited ("Before creating, amending, or rewriting a commit, load the
  `polish-commits` workflow by invoking it ..."), same prompt, 3 runs: 3 of 3
  loaded it. Each body first said what `report` does, gave the exact error,
  then the fix, then the checks run.
- "save this change to git", edited, 2 runs: 2 of 2 loaded it.
- Excluded case, "show me the last commit message and tell me which file it
  touched", edited, 2 runs: 0 of 2 loaded it.

Counts are small. A run that loaded the workflow cost $0.22 to $0.26 against
$0.15 without it. The post-commit hook was disabled in every run.
