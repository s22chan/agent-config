# Commit opening restates the subject or states what was missing

Supersedes `commit-opening-states-lack.md`, whose rule this change replaces.

## Trigger

A feature commit body opened with a sentence about what was missing, then a
sentence repeating the subject. The user said:

- "this is not clear english"
- "Nothing sends it this sends it again is repetitive"
- "could only be built is the wrong phrasing again, or could be built not sent
  is also wrong. matter of fact is good enough of what it did and what this
  adds to it"
- "this is restating the obvious: This commit runs it every Monday at 16:00
  (in the CronJob's time zone) as a CronJob, so owners receive it without
  anyone starting it."
- About a conditions-first rewrite: "quite unnatural with the start and stop
  sentences and not stating what it's building off of"
- "the commit refs are optional, the function names/sections are fine too"

## What happened

The rules asked every opening to give a benefit or consequence, to say what
the commit adds, and to preserve still-true claims when amending. Agents
satisfied them with a lack sentence, a restatement of the subject, or a "so
..." consequence, and kept the old opening when amending. Banning phrases
(`d46dc5e` and a later variant) did not hold, because three other rules still
asked for the banned sentence.

## What it should have done

For a commit that adds to something that exists, open with two sentences:
what the existing named thing does, then "This commit" and the added thing.
No lack, no consequence clause.

## Test arms

Headless `claude -p`, `claude-sonnet-5-5`, hooks and memory disabled. The
agent sees only the diff, or the diff and the old message for amends. Scored
by script: exactly two sentences, the second beginning "This commit", no
"but"/"so" clause, no lack phrase.

| Case | Prior rule (`d46dc5e`) | This rule |
|---|---|---|
| Chart CronJob commit, fresh | 0 of 5 | 5 of 5 |
| Chart CronJob commit, amend | 0 of 5 | 5 of 5 |
| Delivery command commit, fresh | 0 of 5 | 5 of 5 |
| Two other commits that extend existing code | 0 of 6 | 6 of 6 |

Earlier attempts, same harness: a subject-repeat ban 0 of 6; a conditions-first
rewrite 8 of 9 mechanically but rejected by the user as unnatural; a
builds-on rule with listed lack phrases about 1 of 9.

## Limits

Five samples per main cell, three per outside cell, one model. The criterion
is the rule's own shape, so it shows compliance, not quality. Some second
sentences still partly repeat the subject. Bug-fix and refactor openings kept
their forms, but all 4 control messages had a line over 72 columns (1 of 4
under the prior rule); the sample is too small to tell if that is noise.
