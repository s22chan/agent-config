# Exhaustive search output truncated, filtered, or cleared by a partial tool

## Trigger

While reverting a feature in a monorepo, the agent swept for leftover callers
of the removed API (a CLI flag, a config field, and a deleted module) and
reported that none remained. A whole-project type check then found one, a
re-search found three more, and a later replay found two more. The user asked:
"do a full grep for the patterns to be more exhaustive?", then "I thought we
grepped for --project", then "I think there was a rule that I had that said
that exhaustive searches shouldn't be cut off? fix the rules".

## What the agent did

1. Ran `git grep -n -E '...|--project|...' <rev> | head -80`. Matches of an
   unrelated tool's `--project` flag filled the cap, and a real caller fell
   past it.
2. Piped `git grep -n` output through `grep -v -E '...|projects\b'`. Each line
   starts with its `path:line:` prefix, so the filter dropped every match under
   the `projects/` tree.
3. Ran a `project=` keyword search piped to `| head -60`, which hid two callers
   in a directory the type checker excludes.
4. Restricted keyword-argument searches to `*.py`, missing a code example in a
   Markdown skill file.
5. Reported "no other file references these" from that output.

## What it should have done

Read each exhaustive search's complete output (including output the tool saved
to a file), check what any text filter removed, and before claiming nothing
remains, run a plain-text search over every tracked file and account for each
hit.

## Existing guidance

`verify-technical-evidence` said "An exhaustive conclusion requires an
exhaustive search ... do not truncate results". Its description scopes it to
diagnoses, review findings and evidence-backed reports, "not routine
implementation checks". It did not load during the sweep, and in the replay 0
of 9 sessions loaded it on a prompt that asked for every remaining use.

## Replay

Fresh `claude -p` sessions on claude-opus-5-5 at high effort, hooks and
auto-memory disabled (a probe confirmed no incident leakage), in a worktree at
the pre-fix revision. Prompt: list every remaining use of the reverted
feature, without editing. Nine known leftovers per run, one of them a
multi-line call in a Markdown code example.

- Unedited rules (3 runs): 23/27 leftovers found; Markdown example reported
  0/3 and seen in output 0/3; repo-wide searches capped 33/49; runs with a
  path-word text filter 1/3; 5 tool-shortened outputs, all unread.
- First wording (no-cap bullet plus a "filter on the matched text" bullet,
  3 runs): 21/27 found; Markdown example reported 0/3, seen 1/3; capped 5/48;
  path-word filter runs 1/3 or 2/3 by two counts.
- Final wording (no-cap with saved-output clause, filter-check bullet,
  partial-tool accounting bullet, 3 runs): 25/27 found; Markdown example
  reported 1/3, seen 2/3; capped 7/67; path-word filter runs 1/3; some
  tool-shortened outputs still unread.

Three runs per arm cannot separate these differences from chance. The replay
asks directly for an exhaustive sweep; whether the rule fires when an agent
chooses to sweep inside an implementation task is unverified. No case without
the incident's terms and no excluded case (a capped sample) was run.
