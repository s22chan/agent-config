# Commit opening states what is missing, then restates it as the addition

## Trigger

A reworded commit body opened: "The digest can be built but not yet sent,
and the first run on a cluster should be checkable before anyone is
messaged." The user said:

- "this is not clear english"
- "Nothing sends it this sends it again is repetitive"
- "could only be built is the wrong phrasing again, or could be built not
  sent is also wrong. matter of fact is good enough of what it did and what
  this adds to it"

## What happened

The skill asks the opening to say why the commit should land. Agents answered
with a sentence about what was missing ("could be built but not sent",
"nothing sends the result"), then a sentence saying the commit adds it. This
happened when writing a message from the diff alone, and when amending a
message from an existing body.

## What it should have done

Open with what the code does today, then what this commit adds to it, each
once, in plain statements with no sentence about what is missing.

## Test arms

Headless `claude -p` sessions on `claude-sonnet-5-5`, hooks and memory
disabled. The prompt gives the diff path (and the old message path for the
amend case) and asks for the message using the skill. Three samples per
arm and case, three fresh and three amend, scored on whether the opening
states the existing behavior and the addition with no lack sentence.

| Rule wording | Passing openings |
|---|---|
| Old rules | 0 of 6 |
| Outcome-first (open with what an operator can do) | 6 of 6 opened with the outcome, but 3 of 3 fresh samples added a later "until now" sentence; not the form the user wanted |
| Contrast allowed ("what exists, what this extends it to") | not separable from the old pattern by scoring |
| "Plain statement of what it does today, then what this adds"; lack phrases listed as "could only", "cannot yet", "not yet", "nothing does" | 4 of 6; both misses were "nothing runs/sends ..." |
| Final: lack phrases widened to "no sentence about what is missing ... no way to, but nothing does" | 6 of 6 |

The base arms were scored before the edited arms ran.

## Limits

Three samples per arm on one commit and one model. The final wording was
tuned against these same samples. A commit that adds nothing to existing
code (first implementation, refactor, bug fix) was not tested. A search of
the added lines of a 14-commit branch found no lack phrasing in docstrings
or comments, and no PR description existed to check, so the rule is scoped to
commit messages.
