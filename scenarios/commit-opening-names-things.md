# Commit opening counts things without naming them

## Trigger

A commit removing two dependencies and a version override opened:

> The default environment and three others install two custom wheels that
> nothing on main imports, and all GPU environments override torch's NCCL
> version only for one of them. Dropping them leaves fewer wheels to
> rebuild on each torch or CUDA upgrade.

The user said: "this is awkwardly worded", quoting the first sentence.

## What happened

`polish-commits` was loaded. The agent's first draft said every GPU
environment installs the wheels. After committing, it found that only four do,
patched that one fact into the opening, and amended. The result had two faults:

- It referred to things by count ("two custom wheels", "three others", "one of
  them") and never named them. No rule covered this.
- It joined two facts in one sentence. Existing rules already asked for one
  sentence of purpose, and for an amended opening to be written again.

## What it should have done

Name each thing the opening is about, and write the opening again when
amending.

## Replay

Fresh `claude -p --model opus --effort high` sessions (`claude-opus-5-6`) with
hooks, memory and tools disabled, run from an empty directory. The prompt held
the skill text, the notes and the diff. A fresh-write case said "commit". An
amend case said "amend the commit" and added the existing message and the
later finding. The unedited arm of each set was scored before its edited arm.

An opening passes when it names every removed item. The subject line does not
count.

| Case | Unedited | Edited |
| --- | --- | --- |
| Incident, amend | 1 of 4 | 4 of 4 |
| Three volumes and a quota, amend | 0 of 2 | 2 of 2 |
| Incident, fresh write | 1 of 4 | 2 of 2 |
| Two sidecars and a setting, fresh write | 0 of 4 | 2 of 2 |

An excluded case deletes 23 unused files for one reason. Its opening stayed at
one sentence and listed no file names in 2 of 2 runs under both texts.

## Dropped proposal

A second change told the agent to give a second, separate reason its own
sentence. It was removed because no unedited run showed the fault: 0 of 6 amend
openings and 0 of 8 fresh ones joined the two facts, and 2 of 2 openings for a
commit with two reasons gave only one. With that change, 3 of 4 fresh incident
openings gained a sentence of evidence, against 1 of 4 without it.

## Limits

- The joined sentence was never reproduced, even in the amend step. The
  incident happened in a long session with the rules loaded much earlier, which
  one prompt does not recreate. This change does not claim to prevent it.
- The user did not say which part was awkward. Naming is one reading of it.
- For the commit with two reasons, the edited arm opened by describing the
  failure in 2 of 2 runs, against 0 of 2 unedited. Two runs cannot tell this
  from chance.
- The samples are small and use one model. The verification steps were not
  run, because the sessions had no tools.

## Inputs

The incident diff is `pixi.toml`, `scripts/setup_cuda_build_env.sh` and
`ty.toml.laptop` from the evolutionaryscale commit that removed deep-ep, as
first drafted (`47fcfe7da9d`).

Incident, notes for the fresh write:

````
- The user asked whether we still use deep-ep, deep-gemm and mamba-ssm, then said "do the removal", then "we don't have to pin NCCL though unless te needs a specific version of it?"
- #21767 removed the last deep_ep import on main. No file on main imports deep_gemm.
- gpu-training installs both wheels. Four environments use it: default and three others. All seven GPU environments get the NCCL override.
- The NCCL override exists because deep-ep v2 needs NCCL Gin. torch pins 2.28.9; the override gave 2.30.7. stream-ep uses NVSHMEM, not NCCL Gin.
- vLLM uses deep-ep only when a deepep all2all backend is selected; nothing here selects one. vLLM falls back to a bundled DeepGEMM 2.5.0, which references cuobjdump.
- Both wheels have to be rebuilt on each torch or CUDA upgrade.
- pixi lock --check passes. With both wheels hidden on an H100, vLLM's bundled DeepGEMM matched a PyTorch bf16 matmul to relative error 0.0017. No full vLLM MoE model and no job on NCCL 2.28.9 was run.
````

Incident, notes for the amend (the later finding removed):

````
- The user asked whether we still use deep-ep, deep-gemm and mamba-ssm, then said "do the removal", then "we don't have to pin NCCL though unless te needs a specific version of it?"
- #21767 removed the last deep_ep import on main. No file on main imports deep_gemm.
- gpu-training installs both wheels.
- The NCCL override exists because deep-ep v2 needs NCCL Gin. torch pins 2.28.9; the override gave 2.30.7. stream-ep uses NVSHMEM, not NCCL Gin.
- vLLM uses deep-ep only when a deepep all2all backend is selected; nothing here selects one. vLLM falls back to a bundled DeepGEMM 2.5.0, which references cuobjdump.
- Both wheels have to be rebuilt on each torch or CUDA upgrade.
- pixi lock --check passes. With both wheels hidden on an H100, vLLM's bundled DeepGEMM matched a PyTorch bf16 matmul to relative error 0.0017. No full vLLM MoE model and no job on NCCL 2.28.9 was run.
````

Incident, existing message:

````
chore(deps): remove deep-ep, deep-gemm, and the NCCL pins

Every GPU environment installs two custom wheels that nothing on main
imports, and overrides torch's NCCL version only for one of them. Dropping
them leaves fewer wheels to rebuild on each torch or CUDA upgrade.

- Remove deep-ep. #21767 removed its last import. vLLM uses it only when
  a deepep all2all backend is selected, and nothing here selects one.
- Remove deep-gemm. vLLM falls back to the 2.5.0 copy in its own wheel.
- Remove the NCCL version pins, which existed for deep-ep v2. GPU
  environments move from NCCL 2.30.7 to 2.28.9, the version torch pins.
  stream-ep communicates through NVSHMEM.
- Keep cuobjdump, which vLLM's bundled DeepGEMM references.

With both wheels hidden on an H100, vLLM loaded its bundled DeepGEMM and
a bf16 matrix multiply matched PyTorch to a relative error of 0.0017.
`pixi lock --check` passes. The new environment was not installed, and
neither a full vLLM MoE model nor any job on NCCL 2.28.9 was run.
````

Incident, finding:

````
$ git show HEAD^:pixi.toml | sed -n '/^\[environments\]/,/^\[pypi-options\]/p' | grep '"gpu"'
default = ["all", "services", "dev", "research", "gpu", "gpu-training", "libc235"]
autoprofiler = { features = ["all", "services", "dev", "research", "gpu", "gpu-training", "autoprofiler", "libc235"], solve-group = "default" }
product = ["all", "services", "gpu", "katamari-serving", "libc235"]
variantformer = ["all", "services", "gpu", "variantformer_tools", "libc235"]
katamari = ["all", "services", "dev", "research", "gpu", "katamari"]
shrimp-curation = { features = ["all", "services", "dev", "research", "gpu", "gpu-training", "libc235", "shrimp-curation"], solve-group = "shrimp-curation" }
wheel-builder = ["gpu", "gpu-training", "wheel-builder", "research", "libc235"]
$ git show HEAD^:pixi.toml | grep -n -B31 'nvidia-nccl-cu13' | grep '^\S*\[feature'
203-[feature.gpu.pypi-options.dependency-overrides]

Only the environments with gpu-training install the wheels. The message says every GPU environment does.
````

Volumes, existing message:

````
chore(deploy): drop legacy-certs, geoip-db, report-templates volumes

Every service mounts volumes that no container reads, and raises its
storage quota only for the largest. Dropping them leaves fewer volumes
to recreate on each storage-class change.

- Remove legacy-certs. #1204 moved certificate loading to the secrets
  agent.
- Remove geoip-db. The lookup moved to the edge proxy in #1310.
- Remove report-templates. Templates ship inside the report image since
  #1287.
- Remove the storage quota override, which existed for geoip-db's 50Gi
  database. Services return to the platform default of 10Gi.

`helm template` renders every service and `make validate` passes. Not
deployed.
````

Volumes, diff:

````
diff --git a/deploy/templates/batch-base.yaml b/deploy/templates/batch-base.yaml
--- a/deploy/templates/batch-base.yaml
+++ b/deploy/templates/batch-base.yaml
@@ -18,15 +18,6 @@ volumes:
   - name: scratch
     emptyDir: {}
-  - name: legacy-certs
-    persistentVolumeClaim:
-      claimName: legacy-certs
-  - name: geoip-db
-    persistentVolumeClaim:
-      claimName: geoip-db
-  - name: report-templates
-    persistentVolumeClaim:
-      claimName: report-templates
diff --git a/deploy/values/defaults.yaml b/deploy/values/defaults.yaml
--- a/deploy/values/defaults.yaml
+++ b/deploy/values/defaults.yaml
@@ -11,7 +11,6 @@ storage:
   class: standard-rwo
   reclaim: Retain
-  quota: 60Gi  # geoip-db holds a 50Gi database
 restart: always
````

Volumes, notes:

````
- User: "do the batch services still need legacy-certs, geoip-db and report-templates?" then "remove them"
- #1204 moved certificate loading to the secrets agent. #1310 moved the geo lookup to the edge proxy. Since #1287 templates ship inside the report image. No container reads any of the three mounts.
- batch-base.yaml mounts all three.
- storage.quota was raised from the platform default of 10Gi to 60Gi because geoip-db holds a 50Gi database.
- Each storage-class change means recreating every persistent volume by hand.
- `helm template` renders every service and `make validate` passes. Not deployed.
````

Volumes, finding:

````
$ grep -l 'batch-base' deploy/services/*.yaml
deploy/services/billing-batch.yaml
deploy/services/digest.yaml
deploy/services/export.yaml
deploy/services/ingest.yaml
deploy/services/reindex.yaml
$ ls deploy/services/*.yaml | wc -l
12
$ grep -n 'defaults.yaml' deploy/render.sh
7:helm template "$svc" -f deploy/values/defaults.yaml -f "deploy/services/$svc.yaml"

Only the services that include batch-base mount the volumes. The message says every service does.
````

Sidecars, diff:

````
diff --git a/infra/services.yaml b/infra/services.yaml
--- a/infra/services.yaml
+++ b/infra/services.yaml
@@ -12,10 +12,6 @@ web:
   sidecars:
     - log-forwarder
-    - thumbnailer
-    - geo-lookup
@@ -31,8 +27,6 @@ admin:
   sidecars:
     - log-forwarder
-    - thumbnailer
-    - geo-lookup
@@ -50,7 +44,6 @@ defaults:
   network:
     mtu: 1500
-    max_connections: 4096  # geo-lookup opens one connection per request
   restart: always
````

Sidecars, notes:

````
- User: "do we still need thumbnailer and geo-lookup?" then "take them out"
- No service calls thumbnailer since #812. No service ever called geo-lookup after the billing rewrite.
- web, admin run both sidecars. The other five services run neither.
- defaults.network.max_connections applies to all seven services. It was raised from the platform default of 1024 to 4096 because geo-lookup opened one connection per request.
- Every base image update means rebuilding and republishing both sidecar images.
- `make validate` passes. Not deployed.
````

Two reasons, diff:

````
diff --git a/app/settings.py b/app/settings.py
--- a/app/settings.py
+++ b/app/settings.py
@@ -1,9 +1,4 @@
 import os
 
-from buildkit import toolchain
-
 LOG_LEVEL = os.environ.get("APP_LOG_LEVEL", "info")
 REQUEST_TIMEOUT_S = int(os.environ.get("APP_REQUEST_TIMEOUT_S", "30"))
-
-COMPILER = toolchain.find_compiler()
-BUILD_JOBS = int(os.environ.get("APP_BUILD_JOBS", "4"))
diff --git a/app/build_settings.py b/app/build_settings.py
new file mode 100644
--- /dev/null
+++ b/app/build_settings.py
@@ -0,0 +1,6 @@
+import os
+
+from buildkit import toolchain
+
+COMPILER = toolchain.find_compiler()
+BUILD_JOBS = int(os.environ.get("APP_BUILD_JOBS", "4"))
diff --git a/app/build/compile.py b/app/build/compile.py
--- a/app/build/compile.py
+++ b/app/build/compile.py
@@ -1,4 +1,4 @@
-from app.settings import BUILD_JOBS, COMPILER
+from app.build_settings import BUILD_JOBS, COMPILER
diff --git a/CODEOWNERS b/CODEOWNERS
--- a/CODEOWNERS
+++ b/CODEOWNERS
@@ -3,3 +3,4 @@
 /app/build/             @acme/build
+/app/build_settings.py  @acme/build
 /app/                   @acme/platform
````

Two reasons, notes:

````
- User: "split the build settings out of settings.py"
- Values are unchanged. app/build/compile.py is the only reader of COMPILER and BUILD_JOBS.
- Importing app.settings ran toolchain.find_compiler(), so `app serve` and `app migrate` needed a compiler installed. Contributors without one set APP_FAKE_COMPILER=1 to run them.
- Changes to the build settings were routed to @acme/platform for review, because CODEOWNERS matches settings.py under /app/. The build team owns those values.
- `pytest` passes, 212 tests. `app serve` starts in a container with no compiler and APP_FAKE_COMPILER unset.
````

One reason, diff:

````
 Makefile                                    |  1 -
 tests/snapshots/v1/account_summary.json     | 41 -----
 tests/snapshots/v1/aging_buckets.json       | 37 -----
 tests/snapshots/v1/balance_sheet.json       | 58 -----
 tests/snapshots/v1/cash_flow.json           | 49 -----
 tests/snapshots/v1/churn_by_plan.json       | 33 -----
 tests/snapshots/v1/cohort_retention.json    | 62 -----
 tests/snapshots/v1/credit_notes.json        | 29 -----
 tests/snapshots/v1/deferred_revenue.json    | 44 -----
 tests/snapshots/v1/discounts.json           | 27 -----
 tests/snapshots/v1/dunning.json             | 31 -----
 tests/snapshots/v1/fx_gains.json            | 36 -----
 tests/snapshots/v1/invoice_detail.json      | 73 -----
 tests/snapshots/v1/ledger_export.json       | 88 -----
 tests/snapshots/v1/mrr_movement.json        | 52 -----
 tests/snapshots/v1/payouts.json             | 30 -----
 tests/snapshots/v1/plan_mix.json            | 28 -----
 tests/snapshots/v1/refunds.json             | 34 -----
 tests/snapshots/v1/revenue_by_region.json   | 47 -----
 tests/snapshots/v1/seat_usage.json          | 39 -----
 tests/snapshots/v1/tax_summary.json         | 45 -----
 tests/snapshots/v1/trial_conversion.json    | 35 -----
 tests/snapshots/v1/usage_overage.json       | 42 -----
 tests/snapshots/v1/write_offs.json          | 26 -----
 24 files changed, 987 deletions(-)

diff --git a/Makefile b/Makefile
--- a/Makefile
+++ b/Makefile
@@ -21,5 +21,4 @@ snapshots:
 	python -m tools.snapshot --schema v2 --out tests/snapshots/v2
-	python -m tools.snapshot --schema v1 --out tests/snapshots/v1
````

One reason, notes:

````
- User: "are the v1 snapshots still used?" then "delete them"
- #455 moved the snapshot tests to tests/snapshots/v2. `git grep snapshots/v1` finds only the Makefile line.
- `make snapshots` regenerated both directories, so every report schema change produced a diff in all 23 v1 files that a reviewer had to read.
- `pytest tests` passes, 310 tests. `make snapshots` leaves the tree clean.
````
