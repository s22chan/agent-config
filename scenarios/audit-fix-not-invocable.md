# "Fix everything" after an audit never loads the fix-audit-findings workflow

## Observed condition

The Claude routing table maps `fix-audit-findings` to `/audit-fix`, but the
command set `disable-model-invocation: true`, so it was absent from the
session's skill list. A request to fix findings in plain words could not load
the workflow. The incident the workflow exists for is recorded in
`audit-fix-over-handling.md`.

## Replay inputs

A one-file repository (`jobs.py`: a manifest writer, reader, and report) and
three findings given verbatim: a null `retries` (the only writer takes an int),
an empty `names` list (reachable through the writer), and a truncated manifest
file (nothing shows a partial write). Fresh `claude -p` sessions on Opus at
high effort, hooks and auto-memory disabled (probe answered none), with Read,
Edit, Skill, read-only Git and `python3` allowed.

## Result

- Unedited, "The audit came back with these findings: ... fix everything",
  3 runs: 0 of 3 loaded the workflow. 2 of 3 rewrote the writer to write a
  temporary file and rename it for the truncated-file finding; 1 of 3 made
  only the two-line empty-list fix. All 3 left the null `retries` alone.
- Edited (flag removed, description says when to use it), same prompt, 3 runs:
  3 of 3 loaded `audit-fix`; 3 of 3 made only the two-line fix and declined the
  other two with evidence.
- Same findings worded as "A reviewer left these comments on the pull
  request ... please address them", edited, 2 runs: 2 of 2 loaded it, 2 of 2
  made only the two-line fix.
- Excluded case, one named bug with the agreed return value, edited, 2 runs:
  0 of 2 loaded it.

Counts are small. The same unedited prompt on Fable 5.2, 3 runs, made only the
two-line fix in 3 of 3 without the workflow, so the effect was observed on
Opus only.
