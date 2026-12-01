# Create and Polish Commits

Make each commit describe its final diff as if read fresh on the target branch.

## Choose the Workflow

- Before choosing the new-commit workflow, use the request context and diff to
  detect whether the work may correct, complete, supply missing tests for, or
  remove temporary surface from a commit already on the current branch. When
  it may, read [history rewriting](references/history-rewriting.md) before
  deciding the boundary; that reference owns target-base and sharing checks
  plus the fold-versus-additive decision. A request to "commit" authorizes
  creating a commit, not rewriting existing history.
- For a new commit, inspect the exact staged and unstaged changes, discover the
  repository's commit convention, author the message, commit only when the user
  requested it, and verify the resulting commit. Do not perform rewrite-only
  base, sharing, preview, or range-diff steps.
- For commit-series review, history cleanup, rebasing, or any rewrite, read
  [history rewriting](references/history-rewriting.md) before changing history.
- For a message that needs correctness evidence, performance results, ownership
  rationale, compatibility scope, external references, or a visual, read
  [message evidence](references/message-evidence.md) before drafting the body.

## Author Each Commit

- Follow explicit repository instructions, then inspect recent subjects for a
  clear local convention. Treat mixed or sparse examples as no convention.
  Otherwise use Conventional Commits, adding a scope only when the affected
  component has a stable, unambiguous name.
- Write a concise, imperative subject. Unless the repository requires another
  limit, keep every non-URL message line at 72 characters or fewer and wrap the
  body at 72 columns.
- Use plain, concrete language. Prefer short sentences and familiar words;
  keep technical terms only when they name the concept precisely.
- In any commit, define a term the change introduces, such as a category,
  label, state, or mode, in the body before using it, in words a reader who has
  not seen the diff can follow. When the change adds a closed set of values,
  such as an enum or a fixed list of labels, state the condition for each value,
  one item per value.
- Open the body with the reason the commit exists. The reason takes one of
  three forms, chosen by what the commit does. Write that form and nothing
  else in the opening paragraph.
  - A commit that fixes a failure opens with the failure. Write for a
    maintainer who knows the language and tooling but not this component.
    First say what the affected part does and what it is for, then name the
    setting or rule that went wrong. Take that description only from the diff
    or the working notes; when they do not say what the component does, do not
    describe it. Write each component, resource, and setting name exactly as
    the diff or notes spell it. Explain each project-specific name where it
    first appears. Tell the failure as a sequence of events with concrete
    values, and give measurements after it. When no failure was observed,
    state the condition that triggers it and mark each value as expected, not
    measured.
  - A commit that adds to something that already exists, such as a new option,
    mode, output, or caller, opens with two sentences. Then end the paragraph.
    The first sentence names what the addition is built on and says what that
    does today. Name it as the existing function, command, option, or section
    that the new code calls or extends, or as the earlier commit that added
    it. The second sentence begins "This commit" and says what the commit adds
    to it, naming the added thing as the diff spells it. Each sentence states
    what something does, in the indicative. The two facts are the whole reason:
    a reader who knows what was there and what was added needs no sentence
    about what was absent before or what the addition makes possible. For
    example:

        `export_report` writes the monthly report as a CSV file. This
        commit adds `--compress`, which writes the same file gzipped.

        a1b2c3d added retries to the upload client. This commit adds a
        `max_wait` setting, which caps the total time spent retrying.

    How the addition is turned on, its defaults, and its mechanics start in
    the next paragraph.
  - Any other commit, including a refactor or a test-only change, opens with
    one sentence of purpose. Name the concrete benefit or avoided failure for
    a user, operator, reviewer, or maintainer: the observable outcome,
    supported contract, reliable signal, or maintenance consequence that
    matters downstream. A code action such as simplify, remove, consolidate,
    narrow, or replace is a mechanism, while a property such as strict,
    consistent, compatible, focused, or hermetic is only an invariant; neither
    is a goal unless the sentence explains what it enables or prevents.
    Cleanup itself is not a reason.
- Anchor goal selection in the originating request and its causal hierarchy.
  When the requested outcome requires supporting ownership, path, rollout, or
  deployment changes, lead with the outcome and describe those prerequisites
  as mechanism or context. Do not promote a secondary migration to the goal
  because it touches more files or makes a convenient narrative.
- Use one causal order in the body: first the opening; then explain the
  shipped solution and why it addresses the failure or serves the purpose the
  opening gave; then report verified results and their scope; finally list the
  owning checks. Do not state a benchmark delta before the reader knows what
  change produced it. Include relevant preconditions, triggers, failures, and
  resulting invariants where they support that sequence. Remove draft,
  debugging, review, and same-branch history.
- When a change adapts supported behavior to a different or reduced capability
  set, state the overall adaptation strategy before low-level mechanics. Name
  material capability differences with their exact metric, API, event, or
  configuration identifiers when those identifiers define the contract. For
  each unavailable capability that affects observable behavior, distinguish an
  equivalent replacement, partial coverage through another signal, and
  explicit disablement when no reliable replacement exists. State what partial
  coverage retains without presenting it as equivalent. Omit query, join, and
  control-flow detail unless it is needed to explain correctness or the
  supported contract.
- When an incident, review, audit, failing check, or mutation result drove the
  change, preserve that verified trigger in the opening rationale. Name the
  concrete behavior that failed, passed unexpectedly, or survived testing and
  connect it to the operational consequence. Do not reduce the motivation to
  generic coverage, correctness, cleanup, or hardening, and omit reviewer or
  tool identity when it adds no causal evidence.
- Scope every claim to verified behavior. Cite the owning behavioral test,
  benchmark, or other direct check that establishes it; otherwise identify the
  evidence as not run or the claim as unverified.
- At the result step for a performance, capacity, or resource change, lead with
  the primary verified delta and cover every measurement dimension explicitly
  requested for the change. Include measured regressions and unchanged results;
  identify unavailable evidence rather than substituting a stronger result from
  another dimension. State the baseline and treatment under
  matched conditions. Keep the subject focused on the concrete problem or
  user/operator outcome. Do not substitute the mechanism or an asymptotic
  claim for impact. When matched timing is unavailable, use an exact directly
  proven quantity and say that runtime impact is unmeasured. A timing,
  throughput, bandwidth, or duration measured in only one configuration is not
  such a quantity: omit it, because it shows the path ran and not what the
  change did. Counts the change fixes by construction, such as requests or
  reserved capacity, still qualify. Never attribute an aggregate benchmark to an
  independent commit that ships only part of it.
- For a user-visible format, grammar, rendered label, or interaction change,
  include a minimal concrete before/after example in the commit body when it
  makes the outcome clearer. When the commit changes multiple independently
  meaningful fields or placements, show each of those differences; one changed
  label is not a sufficient proxy. Derive the example from a verified test or
  artifact; do not invent an example merely to satisfy this rule.
- Every new commit needs a non-empty body. Prepare its subject, blank line, and
  body in a temporary message file; inspect that exact file, then create the
  commit with `git commit -F`. Do not use `git commit -m` as a shortcut, even
  when the subject seems self-explanatory.
- Treat the body as a reviewer index, not a design document. Unless the user or
  repository requires another format, keep it to the goal, the shipped behavior,
  and the evidence a reviewer needs, citing the few owning tests that establish
  it.
## Verify

- Before drafting an amended commit message, inspect the complete candidate
  against its parent with `git diff --cached HEAD^`, including changed paths,
  rather than only the delta staged since the previous amendment. Make a
  behavior-to-message ledger for each independently observable final outcome:
  map it to a body sentence or record why it is immaterial. Preserve the
  still-true facts of the existing body, not its wording or order: write the
  opening again in the form for the commit's kind, then place each kept fact
  where the causal order puts it. Drop a fact only when the final candidate
  invalidates it or makes it immaterial. Fail verification on an unexplained
  omission.
- Before finalizing a commit or rewritten series, discover the repository's
  formatter and pre-commit entry point. Run every hook that applies to the
  changed files through that exact entry point (for example,
  `pixi run --frozen pre-commit run --files ...` in a Pixi repository). A
  direct linter invocation is not evidence that its formatter hook passed.
- If a hook rewrites files, inspect the patch, fold it into the commit that
  owns the affected code, and rerun the applicable hooks. For a rewritten
  series, do this after the final rebase or autosquash; do not leave a
  formatter-only tip commit merely to satisfy the hook.
- Inspect `git show --stat --oneline HEAD`, the full diff and message, authorship
  and trailers, and the final worktree and index state.
- Treat a missing commit body as failed verification. Inspect `git log -1
  --format=%B` and amend the commit before reporting it if no non-empty body
  follows the subject.
- For a bug fix with a verified error, fail verification if the message replaces
  the trigger or emitted failure with a generic reliability or correctness
  claim. Require the exact triggering scenario and observable error, including
  the exception type or message when known, before explaining the cause and fix.
- For a commit that fixes a failure, fail verification when the opening uses a
  project-specific name before explaining it, gives a measurement before the
  events it measures, or states a fact about a component that neither the diff
  nor the notes support.
- Fail verification when the body uses a term the change introduces without
  defining it, or when a closed set of values the diff adds has a value whose
  condition the body does not state. Compare the body against each added value, not
  against the diff's overall purpose.
- Before committing, list every capitalized or code-formatted name in the
  message and search the staged diff and working notes for each exact string.
  Replace or remove any name that is not found.
- For a commit that adds to something that already exists, count the sentences
  in the opening paragraph and read each one's main clause. Fail verification
  unless there are exactly two, the first says what an existing named thing
  does, and the second begins "This commit" and names what was added. Fail
  when either sentence says what something does not do, or carries a clause
  joined by "but" or "so".
- For a commit that neither fixes a failure nor adds to something existing,
  fail verification when the opening sentence does not answer why the commit
  should land, or when it only restates the subject, edited symbols,
  implementation actions, desired properties, or compatibility boundaries.
  Require it to name a concrete downstream benefit or avoided failure and to
  remain meaningful before the reader knows how the diff implements it. Phrases
  such as "keep X strict" or "preserve X without breaking Y" fail unless they
  also explain why strictness or compatibility matters to a current consumer.
- Fail verification for a performance, capacity, or resource commit when a
  verified before/after result for the exact committed patch is omitted or
  disconnected from the solution that produced it, or when the claimed result
  comes from a candidate containing changes outside that commit. Fail when a
  quantitative result appears before the solution and causal link that explain
  it. Require the primary delta, each requested measurement dimension and their
  measurement scopes before the check list. If only a direct non-timing
  quantity is proven, require that quantity
  instead of an inferred speedup.
- Compare the opening goal with the originating request. Fail verification when
  it foregrounds a prerequisite or secondary effect while omitting the primary
  requested outcome.
- For an adaptation to a different capability set, fail verification when the
  body only says that capabilities differ or that unsupported inputs are
  omitted. Require the observable disposition of each material difference:
  replacement, partial coverage with its limit, or explicit disablement.
- Fail verification for incident-, review-, audit-, check-, or mutation-driven
  work when the message omits the verified trigger that caused the change or
  the concrete failure mode it exposed. Test mechanics and implementation
  invariants do not substitute for that provenance.
- For a narrowed or removed compatibility behavior, fail verification unless
  the body identifies the current supported consumer, explains why that path
  is unaffected, and names the direct evidence and its scope. Do not accept
  labels such as unused, legacy, strict, or unsupported as proof by themselves.
- Inspect `git log -1 --format=%B` and fail verification if a non-URL line
  exceeds the selected limit, except for a required trailer that cannot comply.
- Inspect every edit made automatically by pre-commit hooks before accepting
  it. Formatting-only edits require rerunning the hook and inspecting the final
  patch; edits to executable behavior or configuration also require rerunning
  the owning checks against that final patch and fixing them in the owning
  commit.
