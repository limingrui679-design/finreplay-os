# FinReplay OS independent review protocol

This protocol defines the only external evidence that can complete acceptance gate G. It is
designed to make a real criticism more valuable than a courtesy endorsement.

## What counts

A completed review must be performed by a person who did not author the reviewed FinReplay code
or prepare the maintainer's recorded outputs. The public record must establish the reviewer's
relevant qualification, the exact source revision, the commands they personally ran, and one
substantive issue they identified. The issue must then be confirmed or rebutted with evidence,
resolved when confirmed, and independently rechecked on the resolving revision.

All of the following are required:

1. A full source commit from a fresh Git clone and a SHA-256 digest of its source archive.
2. A fresh environment created by the reviewer, with OS, architecture, runtime, and the
   `requirements-dev.lock` hash.
3. Exact commands, exit codes, and hashes of retained stdout and stderr—not pasted maintainer logs.
4. At least one real reproducibility, method, boundary, documentation, or usability issue.
5. A resolving commit or an evidence-backed explanation that the reported issue is not a defect.
6. A second reviewer-run check against that resolution, including its command-output hashes.
7. A completed record conforming to
   `verification/review/independent-review.schema.json`, with any public identity details included
   only with the reviewer's consent.

Stars, traffic, automated CI, maintainer-written reviews, unchanged reruns on the maintainer's
machine, and general statements such as “looks good” do not satisfy this protocol.

## Bounded review targets

The reviewer should choose one target and may expand the scope. Passing a smaller target never
proves a larger one.

| Target ID | Suggested command | What it can establish | What it cannot establish |
|---|---|---|---|
| `timevault-revision-boundary` | `.venv/bin/pytest -q tests/integration/test_engine_method_evidence.py` | Committed ALFRED revision-boundary behavior and internal method fixtures | General economic correctness, source authenticity, or all seven engines |
| `scenario-catalog-30` | `.venv/bin/python scripts/verify_scenario_catalog.py` | Integrity of 30 committed scenario locks, ReplayPacks, and failure/evaluation labels | Forecast skill, clients, live trading, or complete raw-source re-download |
| `site-release-readiness` | `.venv/bin/python scripts/verify_public_site_readiness.py` | Binding of the committed site readiness receipt to its source commit | Public availability, accessibility certification, or external review by itself |
| `billion-row-small-chain` | `.venv/bin/pytest -q tests/integration/test_sec_edgar_final_scale_evidence.py` | Internal consistency of committed manifests, receipts, queries, and hashes | Independent reprocessing of every SEC byte |
| `billion-row-full-reproduction` | Follow `docs/scale/sec-edgar-log-lake.md` from official SEC archives | Independent download, processing, deep verification, and query evidence at the stated scale | Deployment, user impact, investment performance, or semantic uniqueness of access-log rows |

The full billion-row route currently requires approximately 15.5 GB of official ZIP downloads
and 12.3 GB of generated Parquet data. The smaller evidence-chain test is intentionally not
represented as a substitute for that rerun.

## Public submission workflow

1. Open the repository's
   [Independent review report](https://github.com/limingrui679-design/finreplay-os/issues/new?template=independent-review.yml)
   issue form before or immediately after the first bounded run.
2. Preserve the reviewed revision, archive digest, fresh-environment details, exact commands,
   exit codes, and stdout/stderr hashes in that issue. The initial Issue is chronology, not a
   completed review.
3. Follow the issue through maintainer disposition or a resolving commit. The same reviewer must
   then rerun the relevant check and post the recheck evidence.
4. Add the completed JSON record under `verification/review/records/`, validate it with
   `.venv/bin/python scripts/validate_independent_review_records.py <record.json>`, and submit it
   by pull request.

The default catalog command exits successfully when there are no JSON records but prints
`schema_valid_records=0 schema_validation_only=true`; it never converts an empty catalog, a valid
schema, or a maintainer-authored Issue into independent evidence.

## Fresh-environment baseline

Use a **full Git clone** with Python 3.12 (3.11 is also supported). Start in a new parent
directory. Keep the complete history for commit ancestry and historical receipt checks.
Record the exact revision before running any tests.

The [historical source ZIP](../../web/public/review/finreplay-os-18087f8.zip) preserves
revision `18087f8`. It predates both `requirements-dev.lock` and the capture helper.
Keep it with the historical [manifest](../../web/public/review/finreplay-review-manifest.json)
for inspection. An extracted ZIP also lacks the Git history used by the commands below.

```bash
git clone https://github.com/limingrui679-design/finreplay-os.git
cd finreplay-os
git rev-parse HEAD
git rev-parse --is-shallow-repository  # expect false
```

Ensure `python3` selects the supported version. Install in this clone.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade 'pip==26.2.1'
.venv/bin/pip install -r requirements-dev.lock
.venv/bin/pip install -e . --no-deps
.venv/bin/python scripts/verify_python_dependency_lock.py
.venv/bin/python scripts/verify_internal_quality_receipt.py
```

The reviewer must retain the archive SHA-256, `git rev-parse HEAD`,
runtime versions, the SHA-256 printed by `verify_python_dependency_lock.py`, and the complete
command outputs outside the source tree. Output hashes in the public record allow later comparison
without forcing publication of machine paths, usernames, or unrelated environment data. The lock
narrows dependency drift; it does not authenticate packages or replace a method review.

## Capture a bounded run

Once the fresh-environment baseline passes, run the target on your own machine. This command retains your exact command, exit code, revision, operating system, Python version, lock hash, both output streams and their hashes. It archives the tested commit and hashes that archive. Use a new directory outside the checkout for each attempt.

```bash
.venv/bin/python scripts/capture_bounded_review.py timevault-revision-boundary ../finreplay-first-run
```

With the checkout's `.venv`, the helper invokes Python by its repository-relative path so
the recorded command omits your home directory. If you use an external interpreter, check
the full path before publishing. Keep the original command intact for local comparison.

Open `capture.json` alongside `stdout.log` and `stderr.log`. The command returns the target's exit status and preserves evidence from failed targets. Read the logs before sharing them; they can contain local paths. The four bounded targets in the table above are available in the command’s help. For the full SEC reprocessing route or a custom target, retain the same evidence while following its own instructions.

After disposition, fetch the resolving commit, check it out and repeat the environment
checks above. For a confirmed issue, use a later resolving commit. An evidence-backed
rebuttal may use the same revision. Run the same target again in a new output directory
such as `../finreplay-recheck`. Use the first capture for `subject` and `environment`,
then include the commands from both runs under `reproduction` and `recheck`, respectively.
Add your own observations, issue analysis, qualifications and attestation.

Before submission, compare the record against both private captures locally. Run this
from a checkout that contains both commits. For example, with a local `../review.json`:

```bash
.venv/bin/python scripts/validate_independent_review_records.py ../review.json \
  --capture-pair ../finreplay-first-run ../finreplay-recheck
```

The optional check compares timestamps, revisions, dependency locks, target, commands,
log hashes and locally retained Git archives. The ordinary catalog check has no access
to private captures and reports zero capture pairs checked. Keep captures outside the
public catalog. Each is a record of execution without reviewer identity or sign-off.

## Issue and resolution rules

A qualifying issue must be specific enough to reproduce or inspect. Examples include a future
revision leaking across a decision boundary, a claimed count that does not reconcile, an official
source rule that is misclassified, a verifier accepting a mutated artifact, a documented command
that fails in a supported environment, or a public label that overstates the evidence.

The maintainer may disagree, but must record the evidence for that disposition. When code or
documentation changes, the resolving commit must be immutable and the reviewer must repeat the
relevant check against it. The final record must preserve the original issue rather than replacing
it with only the successful result.

## Record and publication boundary

Completed records belong under `verification/review/records/` only after the reviewer has approved
the public identity and conflict disclosure. Raw logs may remain outside Git if they contain local
paths or personal data; their SHA-256 values and narrowly redacted excerpts can be recorded instead.

Run `.venv/bin/python scripts/validate_independent_review_records.py` without arguments
to check the full catalog. It includes nested JSON files regardless of extension case.
Symbolic links, duplicate review IDs and invalid records fail the check. An empty directory
passes with zero records. A nonzero count reports validated files only. The command never
awards credit for gate G.

Schema validation proves only that the required fields are present and well formed. It does not
authenticate the reviewer, prove their qualifications, prove that they personally ran the commands,
or turn one bounded review into general external certification. Those facts require separately
checkable public attribution and evidence.
