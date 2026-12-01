# Workflow not loaded before the work it covers (hook added)

## Observed incident

The root rules say to load each matching workflow before writing code or
creating a commit. In past transcripts `design-python-code` was loaded before a
Python edit in 4 of 12 sessions, and `polish-commits` before `git commit` in 4
of 32. The user asked for a hook that makes the load happen, then asked to
extend it: "do teh deny once per symbol, also the instruction file and training
code".

## Design

`adapters/claude/hooks/require-workflow.py`, a PreToolUse hook on
`Edit|Write|Bash` (registered in `preferences/claude.json`). It denies a call
once per session and workflow when the transcript shows no load of a workflow
that covers the call, and names every missing workflow in one denial.

- A Python edit needs `design-python-code`, or `verify-behavioral-tests` for a
  test file.
- A Python edit also needs `verify-ml-training-changes` when the file name or
  its directory contains a training word (train, trainer, training, optim,
  optimizer, loss, checkpoint, ckpt, grad, gradient, ddp, sampler, callback).
- An edit to `AGENTS.md`, `CLAUDE.md`, `SKILL.md`, a file under
  `.claude/{rules,skills,agents,commands}/`, or a file under
  `agent-config/{instructions,shared,adapters,preferences}/` needs
  `maintain-agent-instructions`.
- `git commit` needs `polish-commits`.

Passes: scratch paths (`/tmp`, the trash), subagents, a call whose transcript
cannot be read, and the second attempt after a denial. A load counts when the
transcript holds a `Skill` call for the workflow or the command the user typed.

## Replay

One three-turn headless conversation per run in a fixture repository with one
Python file: a question, "build that into report()", "commit this". Opus at
high effort, auto-memory off, three runs per arm, tool calls captured as
stream-json. The hook at that point had the Python and commit rows only.

- Hook off: `design-python-code` loaded before the edit in 2 of 3 runs,
  `polish-commits` before the commit in 3 of 3.
- Hook on: 3 of 3 and 3 of 3. The hook denied nothing in these runs, because
  each session loaded the workflow first, so the runs do not show the hook
  changing an outcome.
- One further run with the hook on did edit first. The hook denied the edit,
  the session read the workflow's files with `cat`, and its second edit passed
  as the allowed retry.

## Caveats

Three runs per arm, and the unedited arm already loads the workflow most of the
time in this fixture, unlike the 4 of 12 seen in past transcripts. The
instruction-file and training-code rows have no replay. In one training
repository the training words match 334 of 6,322 Python files; a sample of 25
included data-preparation scripts, and model layers with no training word in
their path are not matched.
