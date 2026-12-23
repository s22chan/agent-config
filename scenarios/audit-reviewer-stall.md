# Audit ends with no report while reviewers have stopped

## Trigger

Two `/audit` runs on Claude Code 2.1.356. The user asked "figure out what
happened" about one and "can you see what happened with the audit skill"
about the other.

## What happened

Run 1: the coordinator launched six reviewers without
`run_in_background`, and they started in the background. One used all 12
of its turns and ended without a `SubagentHandback`. Its stop notice went
to the invoking session, not the coordinator, which slept until the user
interrupted about 28 minutes later. A second reviewer used 11 turns.

Run 2: all six reviewers reported. The coordinator used all 80 of its
turns checking their open questions and had written no report. 20 of its
tool calls were denied by the LSP-first hook, and it had no LSP tool. Its
own completion check read a finished transcript as running because the
last line was an attachment.

## What it should have done

Run the reviewers in the foreground, notice a reviewer that stopped
without reporting, and keep a report on disk before checking findings.

## Replay

One headless `audit-change grill` run on the revision of run 1, with the
edited configuration. The coordinator passed `run_in_background: false` on
all four grill launches, and all four reviewers handed back, using 2 or 3
turns each.

## Limits

- No unedited arm was run.
- No reviewer came near 30 turns or stopped silently, so the raised limit
  and the stalled-reviewer handling were not exercised.
- The run began before the coordinator was given the LSP tool.
