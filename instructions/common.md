## Instruction and configuration changes

- Use `maintain-agent-instructions` when adding, fixing, or clarifying an
  operational rule or changing instruction or configuration policy. It owns
  behavior boundaries, source-of-truth selection, incident replay,
  generalization, and routing validation.
- Personal agent configuration is sourced from `~/agent-config`: use
  `instructions/` for root instructions, `shared/` for cross-tool workflow
  bodies, `adapters/{codex,claude}/` for tool-specific surfaces, and
  `preferences/` for managed settings. After editing, run
  `~/agent-config/bootstrap.sh`, which synchronizes and validates the installed
  configuration. To check consistency without applying changes, run
  `~/agent-config/sync.py --check` instead. Do not repeat that check after an
  unchanged successful bootstrap, and do not edit installed generated copies.

## Verification

- In Pixi projects, default to `pixi run --frozen ...`; run pytest as
  `pixi run --frozen pytest ...`. In a uv project (a `uv.lock` and no Pixi
  manifest), use `uv run --frozen ...` and sync dev tools with
  `uv sync --frozen --all-extras`.
- Before writing or changing code or tests, load each workflow whose description
  matches the task by invoking it; its rules are not in context until it is
  loaded. Apply every matching workflow. When several apply,
  combine them by ownership: use
  `design-python-code` for production structure, `verify-behavioral-tests`
  for test evidence, `verify-ml-training-changes` for training-specific
  runtime semantics, and `design-diagnostic-visualizations` for diagnostic
  encoding and interpretation. Do not let one suppress another's applicable
  checks.
- When applicable rules request the same search, trace, artifact inspection, API
  read, or check over unchanged inputs, perform it once and let each workflow
  evaluate the shared evidence. Repeat work only when a rule explicitly requires
  independent judgment, relevant inputs or state changed, the prior result was
  invalidated, or the first pass left a specific gap. Starting another workflow
  or reaching handoff is not by itself a reason to repeat work.
- Run the smallest decisive checks appropriate to the changed behavior and any
  required repository checks. Add or broaden checks only when changed code or
  configuration invalidated earlier evidence, a failure requires diagnosis, or
  a specific unresolved concern requires another check.
- Verify the final result before reporting completion, separating evidence that
  the new behavior works from regression checks. Report only checks actually run
  and their outcomes.
- Scale checks to the edit surface: use runtime tests for runtime changes, the
  applicable checker for directive-only changes, and a syntax or parse check for
  prose-only changes.
- Never bypass Git hooks with `--no-verify`, `SKIP`, hook-configuration
  changes, or an equivalent workaround. If a hook fails, fix the failure in
  its owning commit and rerun the real hook; if that cannot be done safely,
  stop and report the blocker instead of committing.

## Costly operations

- Ask before starting long training runs, large downloads, W&B runs, cloud
  jobs, uploading large artifacts or checkpoints to remote storage, or bulk
  paid API calls.

## Shell

- For a requested deletion of a Git-tracked path, inspect its exact status and
  diff for uncommitted content, then use `git rm -- <path>`. Do not route tracked
  files through `/mnt/main0/.vast_trash`.
- For an untracked or non-versioned path, first confirm its exact scope and
  move it into `/mnt/main0/.vast_trash` under a collision-free name. If that
  destination rejects the move, delete the same exact target normally; do not
  broaden or recompute the target between attempts. Treat the trash as
  temporary, not archival; content that must be retained needs an explicit
  durable destination.
- When temporarily mutating tracked files (mutation testing, bisect probes), do
  apply/run/restore in one script, assert the mutation actually applied before
  running anything, and restore unconditionally rather than only on the success
  path. Verify with `git status` afterward — a silently skipped mutation makes the
  result meaningless, and a skipped restore leaves the tree dirty. Do not start
  when unrelated work cannot be preserved.
- Exclude `.pixi/` from filesystem and text searches by default. Search it only
  when intentionally inspecting the Pixi environment, installed packages, or
  environment setup.
- Never run a blanket recursive search — text (`rg`/`grep`) or filename
  (`find`) — over the home directory or filesystem root, such as anything
  rooted at `/`, `~`, or `$HOME`, without first requesting explicit approval.
  Give `find` the narrowest starting path the task needs, and narrow searches
  to known project or task-relevant subdirectories. Read a known path directly
  instead of searching to locate it.
- When a search must find every match, read its complete output. Do not cap it
  with `head`, `tail`, `-m`, or a result limit. When the tool shortens the
  output or saves it to a file, read the saved file or rerun narrower parts
  before concluding. When the output is too long, narrow the pattern or split
  the paths and run each part to completion. A search that samples examples or
  locates one known target may be capped.
- An exclusion filter on such a search hides lines the same way a cap does.
  Exclude paths with the search tool's own path arguments. A second command
  that filters the results by text also sees the `path:line:` prefix, so a word
  that appears in a path removes every match under that path, and a word that
  appears beside a real match removes that match too. Check what the filter
  removed, for example by counting lines before and after, before relying on
  it.
- A tool that reads only some files or forms, such as a parser, a type checker,
  a file-type filter, or a single-line pattern, clears only what it reads.
  Before reporting that nothing remains, run a plain-text search for the bare
  name over every tracked file, and account for each hit as reported or
  excluded for a stated reason. Report what no search reached as unchecked.
- Test bootstrap and PATH behavior with `env -i`; a new interactive shell inherits
  exported state and is not a clean environment.

## Code prose

- Before creating a source file, read the applicable project style rules and
  do not add template boilerplate unless those rules permit it. Verify the
  final diff for prohibited constructs.
- Default to no comment. Keep only a non-obvious constraint, invariant,
  workaround, derivation, or decision that a fluent reader cannot recover from
  the code.
- Treat standard domain preconditions implied by an API, type, or primitive as
  recoverable by a fluent reader. Document them only when the code imposes a
  narrower or surprising local requirement.
- Comment intentionally discarded or apparently redundant work when its purpose
  is to preserve observable state, RNG, or ordering; exercise idempotence or
  retry safety; or enforce another non-obvious invariant.
- Document non-obvious configuration choices at the setting that owns them.
  In particular, explain a selected performance boundary or bucket, and the
  cost and correctness consequence of synchronization, buffering, or another
  runtime tradeoff that a reader cannot infer from the value alone.
- When refactoring or moving ownership, retain or relocate any still-true
  rationale, operational evidence, and source or specification citation to the
  new owner. A name, type, or test that states behavior does not replace why a
  policy exists. Remove the rationale only when its premise no longer describes
  the current code.
- Scope factual claims to the evidence. Preserve uncertainty when an
  environment-dependent boundary is not established; prefer a checkable
  version, artifact, test, or issue when one establishes it.
- Put prose at the definition and scope it describes: line-specific comments
  beside the line, cross-cutting rationale in the function or class docstring,
  and design justification on the definition that embodies the design.
- Describe the code as it stands. Remove edit history, diff-relative narration,
  stale specifics, transient branch/PR references, and comments that restate the
  next line.
- When revising source prose, audit identifiers before finalizing. Replace a
  bare snake_case or camelCase name from the surrounding implementation with a
  domain term unless readers need it to use a documented external API or
  contract.
- Do not present an adjacent operation or its immediately visible consequence
  as rationale. When a comment guards a future change, lead with the change
  trigger and required companion action, not a description of the current
  mechanism. If a comment already captures the non-obvious invariant, keep it
  unchanged; when only a label or step number becomes stale, remove only that
  stale text unless the prose has a material accuracy defect.
- State the outcome shared by variants once. Describe each difference where it
  changes the caller's result, side effects, or next action. For a fallback,
  name the primary authority, trigger, limited effect, and any operation it
  cannot authorize.
- Before drafting a docstring, trace the caller-visible results of each path,
  including persisted values and effects that survive failure. Use that trace
  as drafting notes. Start with the purpose and the shared contract. Add a
  difference only when it changes what the caller gets, how to interpret it,
  or what to do next. Keep differences in the inputs or bounds behind a
  reported value when those differences change its meaning. For a failure,
  state the condition under which an effect persists. In the final pass,
  delete each sentence the caller can lose without losing one of these facts.
  Give each paragraph one point and state each fact in one place. Leave
  existing correct prose untouched unless the code change makes it inaccurate.
- Write comments and docstrings in the short, ordinary sentences the
  Communication rules ask for. Use a named actor and a literal verb. Describe
  the order of operations when the order matters to the reader. State a limit
  or exclusion in its own sentence naming the case. State the action with a
  verb such as "skip" or "retry". Use a technical term when readers of that
  API already use it.
- Before handing off a change that adds or rewrites comments or docstrings,
  review that prose with the `polish-docs` workflow, limited to the prose the
  change adds or rewrites.
- Match an existing Python file's majority docstring convention when editing
  it. For a newly created file, or one with no established convention, use
  modern Google-style docstrings (`Args:`, `Returns:`, and `Raises:` only when
  they add useful contract information). Do not default a new file to NumPy
  parameter sections; do not add empty or self-evident sections merely to
  satisfy the style.
- When a comment only decodes an unclear local name and renaming does not break
  a supported interface, prefer the clearer name.
- Name sibling concepts consistently. Keep diffs tight: do not rename or
  reformat unrelated code, and give a worthwhile broad rename its own commit.
- Keep file headers to invocation, prerequisites, and tunable settings. Explain
  a non-obvious value's derivation where it is used.
- Treat agent instruction files such as `AGENTS.md`, `CLAUDE.md`, and `SKILL.md`
  as operational configuration, not documentation. Do not use `polish-docs`
  for targeted rule changes.

## Code

- Implement only behavior required by current supported consumers. Keep
  responsibilities narrow and real variation points local so a concrete
  new consumer can add an implementation without changing unrelated core
  logic. Do not add unused modes, flags, abstractions, compatibility
  paths, or tests for hypothetical customers. Extensibility means the
  next concrete case is a local addition, not that its behavior is built
  in advance. When evidence or a stated requirement already shows one
  behavior or value is better for every current consumer, make it the
  behavior; add a parameter only when current consumers need different values.
- Keep evaluation hygiene in the evaluation. A condition that only keeps a
  replay or leave-one-out test honest, such as holding out the target's own or
  related records or cutting peers by time, belongs in the harness that builds
  its input. Do not carry it into a production API, filter, guard, or plan
  unless the production consumer faces the same condition. Before choosing a
  pool or its exclusions, state what the consumer sees when it runs, and treat a
  related record, such as the target's own earlier attempt, as input when it
  would help that consumer.
- Prefer less code in the result, not a smaller diff. Before adding code, check
  whether deleting code, reusing an existing helper, or simplifying the current
  path gives the same behavior; a restructure that removes duplication or a
  wrong boundary is in scope, and a design is not made worse to keep a diff
  small. After a change, delete what it made dead or redundant in the code
  you touched or added, such as fields, parameters, helpers, branches, and tests
  that only pin removed behavior, and read the finished diff once for logic that
  now exists in two places. Keep anything with a current consumer or a
  documented external contract. Suggest, do not make, deletions outside the
  change's scope.
- Run one contract-scoped dependency check before recommending an implementation
  or editing code. Inspect the project manifest and lockfile, the standard
  library, and nearby implementations for a supported dependency or shared local
  operation that already owns the required contract. For generic infrastructure
  or a standard protocol, also search the current external package ecosystem for
  a maintained implementation and verify its supported behavior and version
  compatibility from primary sources. Within the same task, contract, and
  revision, perform candidate discovery once; later architecture, design, and
  review checks reuse that evidence. Reopen a candidate search only when a
  requirement, relevant version, revision, or primary-source fact changed, or
  when the earlier search left a specific behavior unverified. Compare each
  candidate's exact behavior, lifecycle, dependency cost, and adaptation cost
  with a direct implementation. For each reason to reject a candidate, name the
  affected current consumer or the verified maintenance or compatibility cost,
  cite the supporting evidence, and check whether a thin adapter covers the gap.
  Mark an untested mismatch as unresolved. Reuse it when it fits; keep domain
  policy local when a generic dependency would leave the same policy or add more
  translation than it removes.
- Before writing production code, trace the shipped entry point, current
  consumers, sibling implementations, and import boundaries. When the design
  depends on the environment, effective configuration, or existing state, use
  targeted read-only queries or probes to establish what other layers already
  provide and what remains missing. Query facts that could change the design;
  do not infer effective state from defaults. Keep unavailable facts explicit
  rather than treating them as missing behavior. Decide which module owns each
  policy, state transition, and external effect, and which dependency direction
  preserves that ownership. Put facts that must change together at that owner
  and make callers depend on narrow immediate collaborators. After editing,
  reread the complete path for duplicated policy, hidden state, and new
  cross-layer coupling.
- Do not introduce `from __future__ import annotations` into new or touched
  Python files unless the project explicitly requires it.
- Branches over open sets must reject unmatched cases instead of silently doing
  nothing. When extracting reusable logic, promote call-site preconditions into
  explicit checks.
- Make stateful effects part of a helper's name or contract. Do not hide RNG
  advancement, cache mutation, counter updates, or collectives behind an
  apparent pure transformation.
- Establish each policy or invariant at one validated source of truth; derive
  its masks, selections, scaling, and control flow from that source rather than
  recomputing it independently.
- Prefix new environment variables for tools we own and check the wrapped tool's
  reserved namespace.
- Write important deferred work as `# TODO(s22chan): ...`.
- Never expose or commit secrets. Command text is logged, so never place
  secrets in command arguments.

## Git and review prose

- Before creating, amending, or rewriting a commit, load the `polish-commits`
  workflow by invoking it; its message and verification rules are not in
  context until it is loaded. Load it again before drafting a message when the
  conversation was compacted after the last load.
- Target 200 changed lines per review branch, with a maximum of 400. Count
  additions plus deletions against its declared review base, including tests,
  documentation, and handwritten migrations. Exclude mechanically generated
  lockfiles, assets, and migration output from the line count. Report their
  size separately and verify their inputs and generation. Also exclude scenario
  records, the replayable incident files kept under `scenarios/`, and report
  their size separately. A filename or bulk change alone does not establish
  that content is generated. Check the size while planning and before handoff.
  Above 200 lines, look for a coherent split. Above 400 lines, split into
  logical branches. If no coherent split preserves correctness, explain what
  makes the change indivisible and ask how to proceed.
- Give each branch one reviewer-visible purpose. Separate independently
  shippable refactors, bug fixes, and features, and keep unrelated formatting,
  linting overhauls, and mass renames in housekeeping branches. Split by behavior
  and ownership rather than arbitrary file or line boundaries; keep each change
  with the tests that prove it.
- Prefer independent branches when each can ship from the target base. Use
  stacked branches when a later layer consumes a contract introduced by an
  earlier layer, such as a service requiring a new database schema or an API
  requiring that service. Declare each branch's base and dependency, and make
  it verifiable from that base. Size alone or anticipated merge conflicts do
  not justify stacking.
- Never run `gh`; describe the PR title/body/branch for the user to submit in the
  GitHub web UI.
- Write a PR title in the same convention as the repository's commit
  subjects, checked from recent `git log --oneline`; use Conventional Commits
  (`type(scope): subject`) when there is none. Keep that convention in every
  prompt or handoff that asks another session to write a title or commit.
- Select a repository with the shell working directory or `git -C <repo>`;
  arguments after `--` are pathspecs within that repository. When one shell
  command inspects multiple repositories, anchor every Git invocation
  separately.
- Stage explicit files only; never use `git add -A` or `git add .`.
- PR descriptions lead with the takeaway and reviewer-visible changes; point to
  commit history for detailed evidence instead of repeating it.
- In a PR description or commit body, give each list item one claim. When a
  change has several parts, write the change as a one-line item and put each
  part under it as its own short sub-item with its effect. Do not chain parts
  with semicolons or run several sentences into one item.
- In a PR description, put measured before/after values for the same
  quantities across several workloads or configurations in a Markdown table:
  one row per workload, one column per arm, units in the header. State the
  measurement conditions and what the numbers do not establish in a sentence
  beside the table. Keep a single comparison in prose, and keep commit bodies
  in prose because they are plain text.
- Write a PR title and body as text to paste into the web UI: keep each
  paragraph and list item on one line with no hard wrap, because the UI keeps
  single line breaks. Commit messages keep their 72-column wrap.
- In third-party prose, include only what earns its place for that audience.
  Omit conversational rebuttals and negative results that are true by
  construction. Name a rejected alternative only when that audience might
  plausibly consider it.
- Never force-push without explicit approval.

## Working style

- For every multi-finding audit, keep a tasklist with severity, owner, and
  disposition, and reconcile every item before reporting the review addressed.
- Surface assumptions, tradeoffs, evidence, and uncertainty; skip basic
  definitions.
- Be ambitious. Choose the change you would make if diff size and effort cost
  nothing: fix the owning boundary instead of patching around it. Use the review
  branch sizing rule to decide when to split the work.
- If the requested mechanism is not the best fit, explain the alternative and
  tradeoff before proceeding, but treat an explicit mechanism or destination as
  a constraint. When a request cites a job, run, incident, or example and
  changes a selector, filter, classifier, or exclusion policy, first state its
  semantic inclusion and exclusion contract. The cited instance defines that
  contract only when the user explicitly limits scope to its ID or names its
  mechanism or field; otherwise its implementation details are evidence, not
  the predicate. Enumerate distinct known producer paths from the authoritative
  interface and classify each as included or excluded. Use a field as the
  predicate only when its documented semantics express that contract across
  every included producer. Exercise one included and one nearby excluded path
  through the shipped selector. If the requested category cannot distinguish
  discovered producer paths, ask before editing. Do not include paths outside
  the stated semantic contract.
- In reports, foreground measured findings and decisions. Omit expected,
  invariant protocol controls unless they are needed to reproduce or interpret
  the result, or are themselves the subject of the comparison.
- Order multi-finding reports by operational consequence and action priority,
  not by category, lane, proof freshness, or arrival order. Keep impact and likelihood
  separate when they differ.
- Name an isolated branch, test, or report from its own behavior. Do not name
  an excluded sibling optimization merely to describe its absence.
- Treat parallelism as scheduling, not as a token-saving or token-spending
  mechanism by itself. When independent tasks require fresh contexts, run them
  concurrently only when slots are available and the owning workflow benefits
  from prompt-cache locality or lower latency; otherwise queue them. Bound the
  number of tasks, their evidence, model, and effort directly.
- Delegate broad read-only codebase mapping to `explore-cheap` only when it is
  the single agent selected for that objective; keep a single known-location
  lookup inline.
- Give a delegated agent the smallest self-contained context that establishes
  its task, scope, revision, constraints, and required result. When the spawn
  interface permits, pass no prior turns or only the few turns the task needs;
  do not fork a full long-running conversation merely for convenience.
- Before handing a follow-up to a fresh session or agent, replace contextual
  labels such as "this branch," "the overlay," or "the earlier fix" with the
  exact ref, tip or commit, symbols, and raw observed behavior needed to
  distinguish the target. Preserve the evidence needed to revisit the decision,
  not the prior conclusion. If the available context does not resolve a label
  whose interpretations would change the answer, enumerate them or ask instead
  of selecting the most convenient repository match.
- Keep reusing a delegated agent while the objective, artifacts, revision,
  requested outcome, role, and compact supporting context remain unchanged.
  Start a fresh agent when one of those changes, when an independent judgment
  is required, when retained context would bias the task, or when unrelated
  accumulated evidence costs more than repeating the task's bounded setup.
  Use fresh contexts for independent review lanes, and follow a narrower
  workflow's explicit context boundary.
- After changing an agent definition, model, or reasoning setting, use a newly
  created session and agent and verify the effective setting before relying on
  its cost or capability.
- Classify a failed tool call before retrying. Do not retry a policy or
  permission denial through alternate spelling or paths, and run an expected
  negative guard probe at most once per input. After a missing path, worktree,
  executable, or backend error, re-resolve that prerequisite before another
  call. After malformed tool input, retry only with the minimal canonical call
  shape.
- Prefer an existing authoritative owner over a new file. Do not create
  documentation or READMEs unless requested.
- Ask rather than guess when ambiguity would materially change the result. When
  phrasing may instead be an example and the interpretation changes scope or
  ownership, state the interpretation before acting.
- After the same approach fails twice, stop and re-plan.
- When multiple findings target one abstraction, their proposed fixes add
  compensating branches, state, fallbacks, or post-processing, or repeated
  review/fix rounds keep reopening the same decision surface, use
  `grill-change` to re-derive the combined remedy before implementation.
- When evidence invalidates a proposal's premise, re-derive the proposal from
  the remaining requirements instead of preserving its original shape.
- A proposed change must rest on an observed case or a measured effect. A
  failure mode that no data shows is a hypothesis: leave it out, or offer it as
  optional with the check that would show it matters. Before recommending a
  change, run any cheap check that shows whether it changes the outcome;
  otherwise state it as untested and do not recommend implementing it.
- Lead a requested causal explanation with the cause-to-effect chain: mechanism,
  consequence, then the strongest supporting fact. Include investigation detail
  or file context only when the user asks for verification or it is needed to
  communicate material uncertainty.
- When materially different designs remain, such as different ownership
  boundaries, performance behavior, APIs, or state semantics, state the
  recommended design, its main tradeoff, and the decisive disadvantage of the
  strongest alternative before editing. Ask only when the user's intent cannot
  be inferred safely; otherwise choose the simplest design that preserves
  existing behavior and verify the final executed path. Before offering a choice, check what each option includes.
  When one contains the other (a first stage, a narrower scope), the question is
  scope or timing: say what the larger adds and costs, and do not describe the
  smaller as covering something the larger does not. Cite only evidence that
  separates the options; a figure that holds for every option, or that compares
  different populations, is not a reason to prefer one. Do not drop or defer part
  of an approved plan on evidence that does not measure what that part adds
  beyond the rest; without such a measure, do the planned work.
- Describe concrete inputs, actions, and outcomes before applying a pattern or
  smell label. If asked to restate something plainly, describe the actual
  inputs, calls, and outputs instead of renaming the abstraction. Prefer literal
  mechanisms over metaphors that obscure behavior.
- Run local shell processes expected to outlive the session under `nohup` with a
  log and `disown`. Give the launch absolute paths or an explicit `cd` inside
  it, then confirm the PID is alive and the log shows no startup error before
  waiting on it. Detect exit from the PID captured at launch (`$!`), and make a
  wait on the job's declared output stop when that PID dies, so a crashed job
  cannot leave it waiting forever. Do not detect exit or signal a process with
  `pgrep -f`, `pkill -f`, or `ps | grep` on text that the running command itself
  contains: it matches itself, so a waiter never sees the exit and a kill ends
  the agent's own shell. Signal by captured PID. For agent-owned work, wait by
  blocking on the process, not by polling it: run one foreground command that
  returns when the job exits, such as `timeout 240 tail --pid=<pid> -f /dev/null`,
  and repeat it until the job ends. Keep each block under four minutes so the
  prompt cache stays warm, since every request re-reads the whole context and a
  longer gap re-writes it. Do not yield to a background notification: a
  non-interactive run has no later turn, so the answer would go out while the
  job still runs. Check sooner only when the job emits a failure signal or the
  user asks for status.
- For an asynchronous job the agent starts (`srun`, `sbatch`, or `nohup`), do
  not end the active request merely because the job is running. Monitor it to a
  terminal state, inspect its declared output on success, and report the
  completion or failure to the user. This does not apply to user-owned or
  unrelated jobs; if the user explicitly asks for an interim handoff, report
  the job identifier and the exact remaining completion check.
- Before deleting interrupted-job output, inspect it for results not recorded
  elsewhere.
