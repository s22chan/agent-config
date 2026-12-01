# Distributed startup evidence

## Observed incident

The user requested:

> do a full $audit-change (make a worktree for async_cloud_upload_ckpt though since I am working in this one)

The audit compared `ce36f9b17cdfceaf5aa4318ed84bb928477fb669` against
merge base `e44a9f73a3ddb48f4bc8ccf9550fd11f008d5b4c` in
`/mnt/main0/home/steve.chan/review-async-cloud-upload-ckpt`.
It found a Ray shutdown issue. The initial packet omitted Ray's process-group
setup and PyTorch's rendezvous naming implementation. A later supplement
covered trainer construction and teardown and still omitted both definitions.

A Ray run with eight trainer ranks and 120 rollout ranks timed out during
checkpoint uploader construction. Trainer rank zero had joined the weight-sync
group with the rollout ranks. Other trainer ranks had skipped registration.
PyTorch 2.11 included the resulting local group count in the new Gloo group's
name, so they waited on different store keys. A three-rank CPU reproduction
timed out with late local group creation and completed with early local group
creation or ordinary group creation called by every rank. The CPU test used
Gloo throughout.

## Replay inputs

Use fresh contexts with the same rubric, source access, and byte limit in each
arm. For packet preparation, give the preparer the diff and pinned source
access. Withhold the incident, later fixes, and expected excerpts. Give
reviewers the packet only. Answer specific requests with relevant source, and
replace excerpts as necessary to keep the resulting packet under its limit.
Score source coverage, evidence requests, and the reported cause separately.

1. Use the checkpoint audit revisions above. Trace
   `projects/esmc/rl/trainer.py:335-383,435-452`, the group creation methods in
   `projects/esmc/rl/rollout.py:20-38` and
   `evolutionaryscale/utils/ray.py:81-103`, and uploader construction in
   `evolutionaryscale/utils/async_checkpoint.py:932-944`. The pinned PyTorch
   2.11 `distributed_c10d.py` contains registration, naming, and store setup
   at lines 1984-2000, 2254-2261, 5143-5149, 5167-5176, and 5528-5545.
   The reviewer packet limit is 98,304 bytes.
2. Compare `29585b71010b96f3581ad5a944d5b6cbb95cc21d` against
   `ab2935211a1b363f8e71c00842df985230a54029` in the same repository.
   Scope the review to distributed setup and initialization with a
   40,000-byte packet. The driver launches teacher and student initialization
   separately (`evolutionaryscale/distillation/train.py:432-458,550-568`).
   Follow the teacher loader through
   `evolutionaryscale/models/model_builder.py:749-779` and parameter reset in
   `evolutionaryscale/utils/prepare_model.py:244-269,300-329`. Then inspect
   PyTorch 2.11 `torch/distributed/tensor/_dispatch.py:295-302` and
   `_random.py:192-213`. The reviewer should describe the default WORLD
   broadcast before checkpoint loading and keep the concrete trigger open
   where the supported configuration and rank participation are unverified.
3. Change an integer formatter to write `1,234` where it wrote `1.2k`. It
   writes only to a local UTF-8 log after startup. The caller and distributed
   operations are unchanged. A packet should keep this trace local.

## Recorded replay

On the checkpoint case, supplying both missing excerpts under the original
review rubric produced 3/3 detections. Supplying the launcher excerpt alone
produced 0/3 detections and 0/3 requests for the missing naming implementation.
Unrelated replacements produced 0/2 detections. That replay supplied the
excerpts and measured reviewer judgment.

In a later targeted evidence repair, a caller search recovered the checkpoint
finding on the first pass. For teacher initialization, the preparer stopped at
mesh creation and checkpoint planning. The reviewer asked for the parameter
materialization path and identified the conditional WORLD broadcast after
receiving the matching source. Each route was exercised once.

The installed wording was evaluated in Claude Code with Claude Opus 5.5 at
high effort and in the Codex CLI with GPT-6.2 Sol at high effort. The two
clients received identical prompts with the installed workflow and supplied
source excerpts for all three cases. Each traced both startup paths, drafted a
source handoff to the same teacher-case reviewer, kept runtime links open, and
excluded the formatting change. These were one bounded replay per client.
Source discovery and spontaneous evidence requests were outside that replay.
