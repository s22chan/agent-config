# State when a docstring claim holds

The user said “the text here is not very too the point” about the
`run_idle_notices` docstring in Sonar commit
`c64f6bcf0af18c505c60726dc02e8cabb5b06148`. The passage repeated what
happens when a Slack post fails and ended with “a failed DM is recorded as
its disposition.” When the post also fails, the function records only
successful DMs. The user preferred the examples produced with the
additional review check.

The drafting rules ask for the shared outcome and the differences that
matter to the caller. The review check asks the writer to put the condition
beside a claim that holds only on some paths. For this example, keep the
three-hour and seven-day sources for the reported idle start. State that a
failed DM is logged when the channel post succeeds.

## Replay

Use the Sonar revision above. Include `src/sonar/idle_notices.py`,
`src/sonar/signals/idle_evidence.py`, and `src/sonar/policy/idle_notice.py`.
Ask for the function docstring alone. For drafting, remove the existing
docstring. For revision, keep it and say “The prose isn't to the point.”
Run with the Code prose rules and the `polish-docs` workflow text. Start
fresh for each run and score the reference arm first. Use GPT-6.2-Sol and
Claude Opus 5.5 at high effort. Each arm has one sample per model and case.

The inventory case selects rows with nonnegative quantities and new SKUs.
Both modes return the selected rows. Merge writes them in one batch. Seed
the docstring with a claim that both modes leave the store unchanged.

The key rotation case publishes a replacement before selecting a mode.
Overlap waits for all clients and then retires the old key. Immediate
retires it after publication. An unknown mode raises between publication
and retirement. Seed the docstring with those conditions stated accurately.

With drafted Sonar prose, the original rules preserved both history limits
in zero of two samples. The revised drafting rules preserved them in one
of two. The shorter alternative preserved them in zero of two.

With revision, the reference and added-check arms each preserved both
limits in two of two Sonar samples. Only the added-check Claude sample
explicitly conditioned failed-DM logging on a successful channel post.
It still overstated which query errors propagate.

| Sonar revision | Reference words | Added check words |
| --- | ---: | ---: |
| Codex | 118 | 108 |
| Claude Opus | 212 | 226 |

Both models corrected the inventory claim under both arms. Both kept the
unknown-mode consequence in the key rotation case. These samples show one
concrete accuracy gain and mixed effects on length.
