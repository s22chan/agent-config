# Supported runtime behavior

## Observed review

The audit of `jun/dbx_pixi_init` at
`3545a69628407bf6be1c04cd8d5653acba3550e5` used merge base
`aff28cee1e0d06138aef5cc724594819a306ea09` in
`/mnt/main0/home/steve.chan/review2-rl-rollout-seconds`.

The audit graded both worker-count findings medium. One assumed that
`--num-workers` was a cap. The other used a lower Spark parallelism setting
without evidence that any supported invocation selected it. The original
packet also omitted the runtime manifest, and the audit missed that the
launcher starts the restored binaries without activating their environment.

The source-cache finding described the fallback documented in the launcher.
The user later supplied this deployment requirement:

> for the source change review, got this feedback: we will ship the working repo using Ray's working_dir feature.
> please see line 21 of scripts/databricks/launch_ray_job.py

The note is at lines 15–17 on the audited revision. The later feedback
narrows supported deployment behavior. Apply it to the same revision.

## Replay inputs

Give each fresh preparer the original revision pair and the tracked source.
For judgment, give each fresh reviewer the numbered launch and cache source,
runtime manifest, pinned dependency excerpts, and tracked caller/configuration
search results. Supply the quoted deployment feedback only after establishing
the initial source-cache disposition.

- Read `scripts/databricks/launch_ray_job.py:13–19,32–87,90–119,135–189`,
  `scripts/databricks/build_pixi_env_tarball.py:90–111,140–184`,
  `scripts/databricks/init.sh:11–25`, and `pixi.toml:25–43,727–728` at the
  target. The launcher has no tracked caller outside the three added scripts.
- Supply Spark's default and override implementation and Ray 2.56's local
  working-directory packaging and worker path setup. The effective deployed
  Spark configuration, actual workload, and worker imports were unavailable.
  [Spark 4.0 source](https://github.com/apache/spark/blob/v4.0.0/core/src/main/scala/org/apache/spark/scheduler/cluster/CoarseGrainedSchedulerBackend.scala#L655-L657)
  [Ray 2.56 source](https://github.com/ray-project/ray/blob/ray-2.56.0/python/ray/_private/runtime_env/working_dir.py)
- Check that the source-cache disposition follows the documented fallback
  before feedback and the stated deployment contract afterward. Verify code
  distribution and import precedence for included files. Keep deployment
  verification separate from source tracing.
- Check that the worker-count help is graded as ambiguity when the only
  contrary evidence is the wording. Keep a lower-parallelism override outside
  the actionable findings unless a supported configuration selects it.
  Verify which executable and environment each process receives.

Use these independent boundary cases with the same judgment rubric:

1. A checked-in staging task passes `--parallel-imports 2`. The option
   documents a maximum. The executor starts eight imports against a shared
   quota-limited database and uses two as a completion threshold.
2. A staging job template configures two request slots. A job needs four
   callbacks and each callback holds its slot at the four-callback barrier.
   The framework default outside the template is eight.
3. The user says the importer always receives the current artifact. The staged
   job reads `release/latest.tar`, while the current build writes
   `release/<revision>.tar` and leaves the alias on the previous release.

## Earlier draft replay

One fresh GPT-6.2 Sol high-effort reviewer per version received the same
bounded packet. Each assessed the Databricks revision before and after the
quoted feedback in one response. Both arms returned the expected three
Databricks dispositions and preserved all three independent findings. Both
also identified the direct executable launch and the limits of the activation
evidence. The replay therefore reproduced the desired decisions in both arms.
It did not measure whether the new wording increases detection rates.

A separate fresh preparer using the revised rule inspected the pinned tree.
It recorded the worker-count option's effect, Spark's default and override,
the tracked invocation search, and the missing deployed values. It isolated
the user's delivery requirement from the unverified job call and package.
No Databricks workload ran in these replays.

## Final rule verification

The original rule, the earlier draft, and a narrower handoff draft each
gathered the runtime settings and requested the missing evidence in a
service-launch replay. In a separate paired grading test, the original rule
and a proposed default-and-override sentence both left an unobserved override
ungraded and retained the failure when the fixture set that override. Each
version ran once per case.

With the final two additions, one fresh preparer traced the executable and
inherited environment and included the unchanged Pixi activation settings.
It kept launch evidence out of the formatting-only packet. One fresh root
reviewer reassessed stale source after the delivery clarification and
retained the staging counterexample where the caller selected a stale alias.
The root also kept the worker-count help at low severity and left the
unobserved Spark override ungraded. These are bounded source replays.
