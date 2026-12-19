#!/usr/bin/env python3
"""Retain local reproduction evidence for one published independent-review target."""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
TARGETS = {
    "timevault-revision-boundary": [
        "-m",
        "pytest",
        "-q",
        "tests/integration/test_engine_method_evidence.py",
    ],
    "scenario-catalog-30": ["scripts/verify_scenario_catalog.py"],
    "site-release-readiness": ["scripts/verify_public_site_readiness.py"],
    "billion-row-small-chain": [
        "-m",
        "pytest",
        "-q",
        "tests/integration/test_sec_edgar_final_scale_evidence.py",
    ],
}


def _git(repo: Path, *args: str) -> str:
    return subprocess.check_output(["git", *args], cwd=repo, text=True).strip()


def _digest(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def capture(repo: Path, target: str, output: Path) -> int:
    repo = repo.resolve()
    output = output.expanduser().resolve()
    if output.is_relative_to(repo):
        raise ValueError("Choose a new output directory outside the checkout")
    revision = _git(repo, "rev-parse", "HEAD")
    if _git(repo, "status", "--porcelain", "--untracked-files=normal"):
        raise ValueError("Start from a clean checkout so the archive matches the test inputs")
    output.mkdir(mode=0o700, parents=True, exist_ok=False)
    archive = output / f"finreplay-{revision}.zip"
    subprocess.run(
        ["git", "archive", "--format=zip", "-o", str(archive), revision],
        cwd=repo,
        check=True,
    )
    lock_hash = _digest(repo / "requirements-dev.lock")
    # Run the checkout's virtualenv by relative path. This keeps the exact argv
    # publishable without disclosing the reviewer's home directory.
    interpreter = Path(sys.executable)
    if interpreter.is_relative_to(repo / ".venv"):
        interpreter = interpreter.relative_to(repo)
    argv = [str(interpreter), *TARGETS[target]]
    stdout_path, stderr_path = output / "stdout.log", output / "stderr.log"
    started = datetime.now(UTC).isoformat()
    with stdout_path.open("xb") as out, stderr_path.open("xb") as err:
        result = subprocess.run(argv, cwd=repo, stdout=out, stderr=err, check=False)
    ended = datetime.now(UTC).isoformat()
    clean = revision == _git(repo, "rev-parse", "HEAD") and not _git(repo, "status", "--porcelain")
    receipt = {
        "kind": "bounded-command-capture",
        "subject": {
            "target_id": target,
            "revision": revision,
            "source_archive_name": archive.name,
            "source_archive_sha256": _digest(archive),
        },
        "environment": {
            "started_at": started,
            "completed_at": ended,
            "operating_system": platform.platform(),
            "architecture": platform.machine(),
            "python_version": platform.python_version(),
            "dependency_lock_sha256": lock_hash,
        },
        "command": {
            "argv": argv,
            "exit_code": result.returncode,
            "stdout_sha256": _digest(stdout_path),
            "stderr_sha256": _digest(stderr_path),
        },
        "checkout_clean_at_end": clean,
    }
    temporary = output / "capture.json.partial"
    temporary.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    temporary.rename(output / "capture.json")
    print(f"Capture saved in {output}; target exit code {result.returncode}.")
    if not clean:
        print("Checkout changed during the run; verify the revision before reuse.", file=sys.stderr)
        return 1
    return result.returncode if result.returncode >= 0 else 128 - result.returncode


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", choices=sorted(TARGETS))
    parser.add_argument("output", type=Path, help="New private directory outside the checkout")
    args = parser.parse_args()
    try:
        code = capture(REPO, args.target, args.output)
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"{exc}\n")
    raise SystemExit(code)


if __name__ == "__main__":
    main()
