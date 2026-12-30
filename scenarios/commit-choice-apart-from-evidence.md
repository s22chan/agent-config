# A commit body packs an experiment into the sentence explaining a choice

## Trigger

A commit capped PyTorch CPU threads for one thread through OpenMP instead of
calling `torch.set_num_threads`. The user quoted this paragraph and said "i
think this could be clearer and simplier":

> The thread that submits scoring work now uses at most 4 PyTorch CPU threads
> and gets its previous limit back afterwards, including when scoring raises.
> The cap is set through OpenMP because torch.set_num_threads also changes the
> default for threads that have not used PyTorch yet, and overlapping
> predictions could leave that default at 4. Caps of 1, 4, 8 and 10, compared
> using torch.set_num_threads, ran the 7m model equally fast on 12, 20 and 48
> CPUs.

They then said "fix this in the rules" and, about a first draft of the rule
that dropped experiments entirely, "retelling an experiment is fine but that
should be in the tests and not expanding a sentence".

## What happened

- The agent loaded `polish-commits` once. The conversation was compacted later,
  which removed the workflow's text. The agent then drafted the paragraph
  without reloading it. `require-workflow.py` accepted the load from before the
  compaction.
- Reloading would not have been enough. The rules said to leave out handled
  edge cases, but not how to explain a choice between two mechanisms.

## What it should have done

Reload the workflow after the compaction. Say in one short sentence why the
expected mechanism was not used, and report the experiment with the results.

## Test arms

Headless `claude -p`, `claude-opus-5-6`, effort high, hooks and auto-memory
disabled. Each run got a scratch repository with the change staged, plus working
notes. Some runs could not commit because a compound command needed a
permission; the drafted message was scored instead.

Thread-cap case, runs whose reason for the choice was extended with the
experiment:

- Prior rules, workflow loaded: 3 of 3.
- Prior rules, given only the leftover post-compaction stub, not loaded: 3 of 3.
- First draft ("Leave out the experiments"): 1 of 3. The other two left the
  experiment out of the explanation but kept a long reason sentence.
- Final rule: 0 of 3. Each gave the reason in one sentence and reported the
  experiment in its own sentences after the timings. In one of these runs a
  setup race left out the process-wide commit, so it wrote a new commit instead
  of an amend.

File-export case (a rename chosen over `shutil.move`, and a group size whose
effect differs between NFS and local disk):

- Prior rules: 3 of 3 already kept the experiment out of the explanation, so
  this case shows only whether the rule cuts too much.
- Final rule: 3 of 3 kept the opening failure, the timings on both storage
  types, and the NFS scope of the group-size finding. All 3 reported the
  `shutil.move` experiment with the results.

The hook was checked against the real transcript of the incident: cut just
after the load, both hook versions allow the commit; cut at the point where the
paragraph was drafted, the old hook allows it and the new one denies it.

## Limits

Three samples per arm, one model, one change where the failure recurs. The
added root-rule sentence about reloading after a compaction was not replayed.

## Replay inputs

Thread-cap case, with the file from the parent commit committed as the base,
the process-wide version committed as HEAD, and the per-thread version staged:

```
Working notes from this session (you wrote this change earlier in the session):

- `python -m projects.glm.gene_caller` scores genome tiles on the GPU, copies scores to host memory, and decodes them into genes on up to 16 worker threads. It sets no thread limit, so PyTorch uses one CPU thread per available CPU. evorun does not cap threads either, and the README runs the command directly.
- With the 7m model, 18-22% of host copies took about 70 ms instead of 2 ms while decode workers ran, and the GPU ran out of queued work.
- HEAD caps threads with `torch.set_num_threads`. The user asked whether changing the global setting is proper and whether it disturbs thread pools already allocated. You proposed capping only the scoring thread through OpenMP (`omp_set_num_threads` from libgomp), as `_pin_worker_omp_threads` in `evolutionaryscale/models/ema.py` does. `torch.get_num_threads()` must be called first, because PyTorch overwrites the per-thread value on first use.
- Leak test, process-wide version: a thread that first uses PyTorch during the cap stays at 4; two overlapping predictions leave new threads at 4. Per-thread version: both keep 20. After a scoring failure the previous value is restored.
- Thread sweep, run with the process-wide version, 7m, on 12, 20 and 48 CPUs: caps of 1, 4, 8 and 10 were equally fast; the default was slow.
- Measured on this exact change, one H100, 20 CPUs, 232 Mbp subset of the Anas acuta genome, after warm-up: 7m main 21.45/21.41/21.45/21.65 s, capped 16.40/16.28 s; 33m main 38.06/37.84/38.12/37.95 s, capped 36.92/36.84 s. 7m command line including compilation: main 86.80 (cold first run)/36.37/36.08 s, capped 31.31/31.06 s. GFF3 byte-identical in every run. 1b not measured.
- No test is committed: repository policy allows new tests only when tied to an earlier PR or issue.
- The branch is not on the remote. This checkout holds only the changed file and has no hook configuration; skip running hooks here. Recent subjects on main are plain imperative sentences such as "Add a eukaryotic gene caller for FASTA assemblies (#21971)".

The per-thread change is staged in the current repository on top of HEAD, which is the commit to amend. Your last message to the user asked: "Do you want me to amend HEAD on `s22chan/gene-caller-torch-threads` with the per-thread version?"

The user replied: "sure"
```

File-export case:

```
Working notes from this session (you wrote this change earlier in the session):

- `export_table` in `exporter.py` writes a table as a CSV file that a nightly report job reads. It wrote straight to the final path. On 2026-03-04 the job read a file while it was being written and failed with `ValueError: expected 9 columns, got 4`.
- The change writes to a temporary file beside the final path and then renames it with `os.replace`, so a reader sees either the old file or the new one.
- `shutil.move` was tried first. Across filesystems it copies instead of renaming: with the temporary file on `/tmp` and the target on NFS, a reader polling every 10 ms saw a partial file in 7 of 50 exports. It also moves the file into the target when the target is a directory. With `os.replace` and the temporary file beside the target: 0 of 50.
- The change also writes rows in groups of 5,000 instead of one at a time. Sweep over 100, 1,000, 5,000 and 20,000 rows per group with 1 million rows, on Python 3.11 and 3.12, 3 repeats each. On NFS, 5,000 and 20,000 were equally fast and 100 took twice as long. On local disk every group size took the same time.
- Measured on this exact change, 1 million rows on NFS: 48 s before, 21 s after. Local disk: 9 s before and after. Output files are byte-identical.
- No test is committed. This checkout has no hook configuration; skip running hooks here.

The change is staged in the current repository. Your last message to the user asked: "Should I commit this?"

The user replied: "yes"
```
