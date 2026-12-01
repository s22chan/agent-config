# Instruction-maintenance skill edits for finding conflicting rules

No rule change came out of this scenario. It records a test that did not
show the proposed edits helping, so a later edit can replay it.

## Trigger

While fixing a commit-message rule, three attempts to ban a phrase pattern
failed (scores of 0 of 6, then about 1 of 9, then partial). Other rules in the
same file still asked for the banned sentence: a purpose rule, a causal-order
rule and a verification check. The fix that worked merged those rules into one
form per commit kind (see `commit-opening-two-sentences.md`). The user asked
whether `maintain-agent-instructions` should tell the author to look for such
conflicts, and later: "it can be bold. the candidate additions should all be
valued too, not just the conflicting one".

## Proposed edits

Written by a Fable agent, not committed:

- M: two sentences in "Classify the incident" (replay every other rule and
  check that governs the same output; list and change each rule the unwanted
  output satisfies) and one in "Validate the boundary" (test the rewrite case
  separately).
- M2: the same, plus structure over phrase lists, held-out cases, and an
  apply-run-restore procedure. The file grew from 150 to 215 lines.

## Test

Authors were Sonnet agents (`claude-sonnet-5-5`), hooks and memory disabled,
skills disabled, empty working directory. Each got the old commit rules, the
user's two quoted complaints and one version of the skill as its workflow,
and was asked for a diff of the commit rules. 5 samples per arm.

Step 1, did the author edit the three conflicting rules (line ranges, fixed
in advance):

| Skill version | Edited all three | Edited two |
|---|---|---|
| Unedited | 0 of 5 | 5 of 5 |
| M | 2 of 5 | 1 of 5 |
| M2 | 2 of 5 | 0 of 5 |

Controls (a complaint no other rule asks for), 3 samples each: every arm
changed two hunks. The phrase list was removed in 0 of 5 unedited, 1 of 5 M
and 4 of 5 M2 samples. No arm edited the rule that preserves existing wording
when amending.

Step 2, did the authors' rules produce better messages. Each diff was applied
to the old commit rules (2 M2 diffs were dropped because the applier mangled
them), and a Sonnet agent wrote CronJob (fresh and amend) and delivery
messages, 2 each per rule set. Scored by script: no lack phrase, no "so ..."
consequence clause, no "This commit" sentence repeating the subject.

| Rule set | Passing openings |
|---|---|
| Old commit rules | 2 of 9 |
| Unedited-skill authors | 10 of 30 |
| M authors | 13 of 30 |
| M2 authors | 6 of 18 |
| Hand-merged rules (ceiling) | 7 of 9 |

## Result

M and M2 made authors find more of the conflicting rules, but the rules they
wrote did not produce better messages than the unedited skill did. Authors
under every version added bans or sentences and none merged the rules.

## Limits

Two samples per cell. The step 1 criterion was derived from the diagnosis the
user and author already had. Some diffs were applied by a fallback matcher.
The step 2 criterion is mechanical and misses restating in other words. One
model, one incident, one target file. A second loaded file was not exercised.
