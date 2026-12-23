# Maintain Agent Instructions

Treat a requested rule change as a request for intended behavior, not
necessarily an edit to the file where the problem appeared.

## Select the owner

Before drafting wording, state the semantic behavior and its inclusion and
exclusion boundaries without relying on incident-specific terms. Inspect the
existing owners and update the narrowest source of truth:

- Put reusable workflow guidance in its skill.
- Put project-wide policy in the applicable project instruction file.
- Put tool-specific policy in that tool's configuration.
- Put implementation invariants with the code that enforces them.

For code-review guidance, put a repeated, consequential, non-obvious invariant
in the narrowest repository `AGENTS.md` that covers the affected code. State
the invariant and a safe implementation path, and exercise both a violation
and a valid counterexample. Keep formatting and other deterministic checks in
CI. Remove or narrow a review rule when it repeatedly produces noise or no
longer changes review outcomes.

Apply the same ownership check to configuration, documentation, tests, and
automation. Follow an explicitly required target when the user names one as a
constraint. Do not duplicate a rule in an adjacent artifact that only exposed
the problem.

Treat environment-managed or generated capability artifacts as read-only even
when filesystem permissions allow edits. Put durable overrides in tracked
user-owned configuration or skills, or change the upstream source when it is
explicitly in scope. Personal tracked skills and source repositories remain
editable.

Never edit repository-owned instruction files (`AGENTS.md`, `CLAUDE.md`,
`.claude/rules/`, or repository skills) unless the user explicitly names the
repository instruction target or requests project-wide policy. An unqualified
request to add a rule defaults to the applicable personal instruction file or
personal skill. Before editing an instruction file, state its owner and scope.

Before editing configuration, state the invariant, who selects its policy, who
derives its concrete values, and which values are independent or derived. When
multiple producers enumerate the same fields to preserve one invariant, put the
closed invariant at its owner and derive the fields instead of maintaining
parallel lists.

Before adding a repository, generator, synchronization layer, or shared source
to consolidate configuration, inventory the complete current overlap and every
consumer-specific adapter. Compare the resulting authorities, update steps,
generated artifacts, and verification surface with the direct layout. Add the
layer only when it materially reduces ongoing ownership or provides a separately
required capability; reassess that benefit after implementation and remove the
layer when the realized shared surface does not justify its machinery.

## Classify the incident

Inspect the exact incident and replay the closest existing instruction. Report
whether the guidance was:

- **Clear but unexecuted:** reproducing the incident requires skipping,
  narrowing, or failing to combine its plain requirements.
- **Insufficient or contradictory:** a plausible execution can satisfy its
  plain requirements and still reproduce the incident.
- **Absent:** no applicable instruction owner exists.

An explicit restatement or incident-derived example is not evidence that clear
guidance was insufficient. Amend an insufficient owner; create a new owner only
for absent guidance. When the incident cannot be inspected, report the proposal
as unverified instead of adding the rule.

## Validate the boundary

Do not predicate applicability on an incident-specific identifier, literal, or
wording unless it is a documented interface or contract. Exercise:

1. The observed incident.
2. A semantically equivalent included case without the incident's terms.
3. A nearby excluded case the rule must not block.

Hold the rule's own text to the same standard. Keep incident nouns, names,
paths, and domain terms out of the wording, including examples and
parentheticals, not only out of the applicability condition. Describe the
behavior in terms any task in scope would use. Before testing, scan the draft
for the incident's terms and rewrite each hit. A rule whose text restates the
incident's task can pass its replay because it describes the task, which
measures the wording and not the rule.

When correcting observed skill routing or decision behavior, run these cases in
a fresh session or agent that has loaded the edited instructions. For an edit to
an instruction or configuration artifact already loaded by the current session,
use a newly created session. A child or subagent qualifies only if it
independently loads the edited artifact; verify its effective content before
relying on the test. Give the evaluator the raw incident, the intended general
boundary, and the strongest observation for and against each classification.
Do not state the expected verdict or stipulate a disputed premise as fact;
require the evaluator to derive the classification from the edited rule. If
independent evaluation is unavailable or unauthorized, report the behavioral
fix as unverified. Ask instead of encoding a category that cannot distinguish
the known included and excluded cases.

Reproduce the condition under which the incident arose, not a proxy for it. When
the incident happened while writing, have a fresh agent write the artifact from
the same inputs the author had, such as working notes, the diff, and the loaded
rules. Asking an agent to check a given passage shows only that the rule is
understood, and it can pass while authoring still fails. Give the evaluator only
what the original author had: not the plain wording of the intended fix, not the
expected verdict, and not the user preference the rule exists to supply. Do not
offer the edit's outcome categories as answer options or output labels: ask for
the artifact the real process produces, in its native format, and classify it
yourself. Copy the user's quoted words and paths verbatim.

Context the evaluator loads by itself, such as startup hooks, memory, handoff
notes, and project files, is input too: it can hold the incident, the fix, or
earlier results from the session that wrote the rule. Remove it, supply what the
author had in the prompt, and discard an arm whose output states a fact it was
not given.

Run the unedited arm first and score it before launching any edited arm; do not
start them together. Confirm the incident recurs: a setup the unedited rules
already pass cannot show an improvement. Then run the edited arms with matched
inputs and equal sample counts, and report the counts, not a verdict. When the unedited rate is
well above zero, a few samples per arm cannot separate a modest effect from
chance. Say so, and ask before running a test large enough to.

## Carry the replay to a decision

Before the first run, name the decision the replay should settle and what
observation would settle it. When one step supplies input to another, inspect
what each step received and produced. If both rule versions miss the outcome,
hold the later step fixed and supply the missing input to check whether it
changes the result. Score that check separately from whether the proposed rule
produces the input.

Run the next authorized check in the same request while it can change the
decision. If the evidence points to a materially different revision, test it
within the authorized scope. Report which changes the evidence supports,
which to drop, and any missing evidence or authorization that prevents a
decision.

## Record the scenario

A commit that adds, changes, or removes a rule records the scenario behind it,
so a later edit can replay it and judge whether the rule still earns its place.
The body gives the raw trigger (the user's quoted words or the exact input),
what the agent did, what it should have done, and the test arms with their
counts. When the scenario is longer than a few lines, commit it as a replayable
file under `scenarios/<topic>.md` in the same commit and name the file in the
body. Say "no observed scenario" when there is none, and record the source of a
rule imported from elsewhere. A wording or typo fix to an existing rule needs no
new scenario.
