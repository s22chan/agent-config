# Commit message names a closed set of values without defining them

## Trigger

User, about a feature commit body: "the wording in this commit is not very
clear". The body said a function "places the longest every-GPU-idle run as
never busy, startup, in between, tail, or only some GPUs" and described a
sixth value only indirectly ("labelled from the window start"). The diff adds
an enum with those six values and the condition for each.

## What happened

The `polish-commits` skill had no rule that applied. Its "explain each
project-specific name where it first appears" rule and matching check cover
only commits that fix a failure, and its name check only confirms a name
exists in the diff.

## What it should have done

Define a term the change introduces before using it, and state the condition
for each value of an added closed set. Fail verification when a value's
condition is missing.

## Test arms

Fresh headless `claude -p` sessions on `claude-sonnet-5-5`, hooks and memory
disabled, prompt = path to the diff plus "use the polish-commits skill and
write the commit message". Unedited arm ran with the skill as of the parent
commit.

Incident diff, values with a stated condition (all six values were named in
every message):

| Arm | Samples with all six conditions |
|---|---|
| Unedited | 1 of 3 |
| Edited, first wording (verification said "does not mention") | 3 of 3 |
| Edited, final wording (verification says "condition the body does not state") | 3 of 3 |

Nearby cases, two samples per arm, to check the rule does not over-apply:

- A commit that introduces a measured quantity and a row type (no enum):
  both arms defined the terms; edited messages ran 324 to 365 words against
  290 to 291.
- A commit that adds a command-line option with three modes: both arms gave
  each mode its condition; 266 to 276 words against 236 to 284.
- A chart and CronJob commit: no change in structure; 280 to 378 words
  against 289 to 321.

The unedited boundary cases already passed, so they show no improvement and
only show that the edit did not add noise. Final-wording arm on the incident
diff ran after the unedited boundary arms were scored. The first-wording arms
were launched without scoring the unedited arm first.

## Limits

Three samples per arm. The unedited arm passed 1 of 3 on the incident diff, so
the difference is suggestive. Only one model was tested, not necessarily the
one that wrote the original message. The edited incident messages ran about a
third longer (428 to 453 words against 262 to 323). Skill loading was
confirmed only by the Skill tool call and a constant 194-token difference in
cached input between arms.
