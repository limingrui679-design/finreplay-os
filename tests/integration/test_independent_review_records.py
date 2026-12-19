from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import zipfile
from pathlib import Path
from typing import Any

import pytest

REPOSITORY = Path(__file__).resolve().parents[2]
SHA256 = "0" * 64


def test_empty_review_catalog_is_valid_but_does_not_claim_external_evidence() -> None:
    completed = subprocess.run(
        [sys.executable, "scripts/validate_independent_review_records.py"],
        cwd=REPOSITORY,
        check=True,
        capture_output=True,
        text=True,
    )

    assert "schema_valid_records=0" in completed.stdout
    assert "schema_validation_only=true" in completed.stdout
    assert "independent_review_completed=true" not in completed.stdout


def test_completed_review_record_validates_against_schema_and_git_history(
    tmp_path: Path,
) -> None:
    record = _record()
    path = tmp_path / "independent-review.json"
    path.write_text(json.dumps(record), encoding="utf-8")

    completed = subprocess.run(
        [sys.executable, "scripts/validate_independent_review_records.py", str(path)],
        cwd=REPOSITORY,
        check=True,
        capture_output=True,
        text=True,
    )

    assert "schema_valid_records=1" in completed.stdout
    assert f"review_ids={record['review_id']}" in completed.stdout


def test_record_rejects_maintainer_identity_and_non_descendant_resolution(
    tmp_path: Path,
) -> None:
    record = _record()
    record["reviewer"]["is_finreplay_maintainer"] = True
    record["resolution"]["revision"] = _git("rev-list", "--max-parents=0", "HEAD").splitlines()[0]
    path = tmp_path / "invalid-review.json"
    path.write_text(json.dumps(record), encoding="utf-8")

    completed = subprocess.run(
        [sys.executable, "scripts/validate_independent_review_records.py", str(path)],
        cwd=REPOSITORY,
        capture_output=True,
        text=True,
    )

    assert completed.returncode != 0
    assert "/reviewer/is_finreplay_maintainer" in completed.stderr
    assert "must descend from or equal" in completed.stderr


def _lock_hash(revision: str) -> str:
    lock = subprocess.check_output(
        ["git", "show", f"{revision}:requirements-dev.lock"],
        cwd=REPOSITORY,
    )
    return hashlib.sha256(lock).hexdigest()


def _record() -> dict[str, Any]:
    subject = _git("rev-parse", "HEAD^")
    resolution = _git("rev-parse", "HEAD")
    command = {
        "argv": [
            ".venv/bin/python",
            "-m",
            "pytest",
            "-q",
            "tests/integration/test_engine_method_evidence.py",
        ],
        "exit_code": 0,
        "stdout_sha256": SHA256,
        "stderr_sha256": SHA256,
        "observation": "The bounded test completed with the recorded output hashes.",
    }
    evidence = {
        "locator": "reviewer-retained-output.txt",
        "sha256": SHA256,
        "description": "Reviewer-retained output supporting the reported issue.",
    }
    return {
        "schema_version": "1.0.0",
        "record_status": "complete",
        "review_id": "review-2026-0001",
        "reviewer": {
            "public_name": "Independent Reviewer",
            "qualification_basis": ["Relevant reproducibility and temporal-data experience."],
            "public_profile_url": "https://example.com/reviewer",
            "affiliation": None,
            "relationship_disclosure": "No financial, employment, or authorship relationship.",
            "is_finreplay_maintainer": False,
            "authored_subject_code": False,
        },
        "independence_attestation": {
            "personally_created_fresh_environment": True,
            "personally_executed_recorded_commands": True,
            "results_not_supplied_by_maintainer": True,
            "conflicts_disclosed": True,
        },
        "subject": {
            "revision": subject,
            "source_archive_name": "external-review-source.zip",
            "source_archive_sha256": SHA256,
            "target_id": "timevault-revision-boundary",
            "other_target_description": None,
        },
        "environment": {
            "started_at": "2026-08-15T00:00:00Z",
            "completed_at": "2026-08-15T00:20:00Z",
            "operating_system": "Linux",
            "architecture": "x86_64",
            "python_version": "3.12.5",
            "node_version": None,
            "dependency_lock_sha256": _lock_hash(subject),
        },
        "reproduction": {
            "result": "not_reproduced",
            "commands": [command],
            "summary": "The reviewer found a bounded documentation-to-command mismatch.",
        },
        "issue": {
            "title": "Documented command used the wrong fixture",
            "severity": "P2",
            "description": (
                "The documented bounded command selected a fixture that did not exercise the "
                "stated point-in-time revision behavior."
            ),
            "evidence": [evidence],
            "disposition": "confirmed",
            "maintainer_response": "The mismatch was confirmed and corrected in the resolution.",
        },
        "resolution": {
            "revision": resolution,
            "description": "The documentation and fixture locator were corrected and tested.",
            "evidence": [evidence],
        },
        "recheck": {
            "performed_by_same_reviewer": True,
            "result": "passed",
            "issue_closed": True,
            "commands": [command],
            "summary": "The same reviewer reran the corrected bounded command successfully.",
        },
        "attestation": {
            "statement": (
                "I attest that I personally performed the recorded review and recheck, and that "
                "this record accurately preserves my findings and disclosed conflicts."
            ),
            "signed_by": "Independent Reviewer",
            "signed_at": "2026-08-15T00:30:00Z",
        },
        "claim_boundary": (
            "This record documents one bounded independent review. It is not general "
            "certification, source authentication, investment validation, adoption, deployment, "
            "or real-world impact evidence."
        ),
    }


def _git(*arguments: str) -> str:
    return subprocess.run(
        ["git", *arguments],
        cwd=REPOSITORY,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()


def _validate(path: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "scripts/validate_independent_review_records.py", str(path), *args],
        cwd=REPOSITORY,
        capture_output=True,
        text=True,
        check=False,
    )


def test_checkout_instructions_distinguish_the_historical_download() -> None:
    protocol = (REPOSITORY / "docs/verification/independent-review-protocol.md").read_text()
    public = REPOSITORY / "web/public/review"
    manifest = json.loads((public / "finreplay-review-manifest.json").read_text())
    archive = public / manifest["source_archive"]["file"]
    assert archive.name in protocol
    assert hashlib.sha256(archive.read_bytes()).hexdigest() == manifest["source_archive"]["sha256"]
    assert "git clone https://github.com/limingrui679-design/finreplay-os.git" in protocol
    assert "extracted review archive or clone" not in protocol
    required = ["requirements-dev.lock", "scripts/capture_bounded_review.py"]
    with zipfile.ZipFile(archive) as z:
        assert z.comment.decode() == manifest["repository_subject_commit"]
        for name in required:
            assert (REPOSITORY / name).is_file()
            assert name in protocol
            assert not any(member.endswith("/" + name) for member in z.namelist())


@pytest.mark.parametrize(
    ("field", "value", "reason"),
    [
        ("dependency_lock_sha256", SHA256, "expected the subject commit's lock"),
        ("source_archive_name", "finreplay-os-18087f8.zip", "historical archive revision mismatch"),
        ("source_archive_name", "../private.txt", "must be a basename"),
        ("source_archive_name", "finreplay-" + "0" * 40 + ".zip", "capture revision mismatch"),
        ("started_at", "2026-08-15 00:00:00", "expected RFC 3339"),
    ],
)
def test_source_bindings(tmp_path: Path, field: str, value: str, reason: str) -> None:
    record = _record()
    section = "subject" if field.startswith("source_") else "environment"
    record[section][field] = value
    path = tmp_path / "review.json"
    path.write_text(json.dumps(record))
    result = _validate(path)
    assert result.returncode != 0
    assert reason in result.stderr


def test_confirmed_fix_needs_a_new_revision_but_rebuttal_may_keep_it(tmp_path: Path) -> None:
    record = _record()
    record["resolution"]["revision"] = record["subject"]["revision"]
    path = tmp_path / "review.json"
    path.write_text(json.dumps(record))
    assert "confirmed fix needs a later commit" in _validate(path).stderr
    record["issue"]["disposition"] = "evidence-backed-not-a-defect"
    path.write_text(json.dumps(record))
    assert _validate(path).returncode == 0
    record["recheck"]["commands"][0]["exit_code"] = 7
    path.write_text(json.dumps(record))
    assert "bounded recheck command failed" in _validate(path).stderr
    path.write_text('{"record_status":"complete","record_status":"pending"}')
    assert "duplicate field" in _validate(path).stderr


def _capture_fixture(folder: Path, record: dict[str, Any], phase: str) -> None:
    """Generate temporary test inputs only. No fixture is a submitted review."""
    folder.mkdir()
    initial = phase == "reproduction"
    revision = record["subject" if initial else "resolution"]["revision"]
    archive = folder / f"finreplay-{revision}.zip"
    subprocess.run(
        ["git", "archive", "--format=zip", "-0", "-o", str(archive), revision],
        cwd=REPOSITORY,
        check=True,
    )
    subject = dict(
        record["subject"],
        revision=revision,
        source_archive_name=archive.name,
        source_archive_sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),
    )
    environment = dict(record["environment"], dependency_lock_sha256=_lock_hash(revision))
    if initial:
        record["subject"] = subject
    else:
        environment.update(started_at="2026-08-15T00:21:00Z", completed_at="2026-08-15T00:25:00Z")
    command = dict(record[phase]["commands"][0])
    for stream in ("stdout", "stderr"):
        output = folder / f"{stream}.log"
        output.write_text(phase + stream)
        command[stream + "_sha256"] = hashlib.sha256(output.read_bytes()).hexdigest()
    record[phase]["commands"] = [command]
    (folder / "capture.json").write_text(
        json.dumps(
            {
                "kind": "bounded-command-capture",
                "subject": subject,
                "environment": environment,
                "command": {k: v for k, v in command.items() if k != "observation"},
                "checkout_clean_at_end": True,
            }
        )
    )


def test_private_pair_rejects_crossed_logs_and_incomplete_archives(tmp_path: Path) -> None:
    record = _record()
    path = tmp_path / "record.json"
    first, second = tmp_path / "first", tmp_path / "recheck"
    _capture_fixture(first, record, "reproduction")
    _capture_fixture(second, record, "recheck")
    path.write_text(json.dumps(record))
    assert "capture_pairs_checked=0" in _validate(path).stdout
    args = ("--capture-pair", str(first), str(second))
    result = _validate(path, *args)
    assert result.returncode == 0, result.stderr
    assert "capture_pairs_checked=1" in result.stdout
    assert "schema_validation_only=true" in result.stdout
    assert "two separate" in _validate(path, "--capture-pair", str(first), str(first)).stderr
    log = second / "stdout.log"
    original = log.read_bytes()
    log.write_bytes((first / "stdout.log").read_bytes())
    assert "stdout hash mismatch" in _validate(path, *args).stderr
    log.write_bytes(original)
    receipt = second / "capture.json"
    data = json.loads(receipt.read_text())
    data["environment"]["started_at"] = "2026-08-15T00:01:00Z"
    receipt.write_text(json.dumps(data))
    assert "out-of-order" in _validate(path, *args).stderr
    data["environment"]["started_at"] = "2026-08-15T00:21:00Z"
    archive = second / data["subject"]["source_archive_name"]
    with zipfile.ZipFile(archive, "a") as handle:
        handle.writestr("untracked.txt", "extra")
    data["subject"]["source_archive_sha256"] = hashlib.sha256(archive.read_bytes()).hexdigest()
    receipt.write_text(json.dumps(data))
    assert "file list differs from Git" in _validate(path, *args).stderr
