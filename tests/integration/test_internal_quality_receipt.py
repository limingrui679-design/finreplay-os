from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tomllib
from pathlib import Path
from typing import Any, cast

REPOSITORY = Path(__file__).resolve().parents[2]
RECEIPT = REPOSITORY / "verification/evidence/internal-quality-gates.json"
MATRIX = REPOSITORY / "docs/verification/acceptance-matrix.md"


def test_quality_summaries_describe_the_receipt_subject() -> None:
    """Distinguish the repository receipt from the archived demo's older snapshot."""
    receipt = json.loads(RECEIPT.read_text(encoding="utf-8"))
    tests, coverage = receipt["tests"], receipt["coverage"]
    scan = receipt["secret_and_privacy_scan"]
    expected = (
        f"`{receipt['subject']['code_revision'][:12]}`",
        f"{tests['passed']:,}/{tests['collected']:,}",
        f"{coverage['combined_percent']:.6f}%",
    )
    for filename in ("README.md", "HANDBOOK.md"):
        lines = (REPOSITORY / filename).read_text(encoding="utf-8").splitlines()
        (row,) = [line for line in lines if line.startswith("|") and "quality gate" in line]
        for value in expected:
            assert value in row, filename
    section = MATRIX.read_text(encoding="utf-8").split("## E.")[1].split("## F.")[0]
    summary = " ".join(section.split())
    for value in (
        *expected,
        f"{tests['test_files']} files",
        f"{coverage['branch_only_percent_reported_for_context']:.6f}%",
        f"{receipt['dependency_audit']['package_count']} installed third-party packages",
        f"{scan['scanned_text_file_count']:,} tracked text files",
        f"{scan['scanned_text_bytes']:,} UTF-8 bytes",
    ):
        assert value in summary


def test_matrix_reports_registry_scope() -> None:
    registry_path = REPOSITORY / "verification/claims/public-claims.json"
    registry = json.loads(registry_path.read_text(encoding="utf-8"))
    section = MATRIX.read_text(encoding="utf-8").split("## F.")[1].split("## G.")[0]
    summary = " ".join(section.split())
    surface = registry["replaypack_surface"]
    assert f"{surface['report_count']} committed ReplayPack reports" in summary
    assert f"{surface['public_claim_count']} structured claims" in summary
    assert f"{registry['boundary_scan']['scanned_text_file_count']} public text files" in summary


def test_internal_quality_receipt_is_self_hashed_and_subject_bound() -> None:
    payload = cast(dict[str, Any], json.loads(RECEIPT.read_text(encoding="utf-8")))
    claimed_hash = payload.pop("receipt_sha256")

    assert claimed_hash == _hash(payload)
    assert payload["all_required_gates_passed"] is True
    assert payload["tests"]["collected"] >= 100
    assert payload["tests"]["passed"] == payload["tests"]["collected"]
    assert payload["coverage"]["branch_measurement_enabled"] is True
    assert payload["coverage"]["combined_percent"] >= 90.0
    assert payload["dependency_audit"]["known_vulnerability_count"] == 0
    if payload["schema_version"] == "1.1.0":
        skipped = payload["dependency_audit"]["skipped_packages"]
        assert payload["dependency_audit"]["skipped_package_count"] == len(skipped)
        assert len(skipped) <= 1
        if skipped:
            subject_pyproject = subprocess.run(
                ["git", "show", f"{payload['subject']['code_revision']}:pyproject.toml"],
                cwd=REPOSITORY,
                check=True,
                capture_output=True,
                text=True,
            ).stdout
            subject_version = tomllib.loads(subject_pyproject)["project"]["version"]
            assert skipped == [
                {
                    "name": "finreplay-os",
                    "skip_reason": (
                        "Dependency not found on PyPI and could not be audited: "
                        f"finreplay-os ({subject_version})"
                    ),
                }
            ]
    assert payload["secret_and_privacy_scan"]["clean"] is True
    assert all(payload["product_and_reproducibility"].values())

    revision = payload["subject"]["code_revision"]
    tree = subprocess.run(
        ["git", "rev-parse", f"{revision}^{{tree}}"],
        cwd=REPOSITORY,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()
    assert tree == payload["subject"]["tree_sha256"]
    for artifact in payload["subject_artifacts"]:
        content = subprocess.run(
            ["git", "show", f"{revision}:{artifact['path']}"],
            cwd=REPOSITORY,
            check=True,
            capture_output=True,
        ).stdout
        assert len(content) == artifact["bytes"]
        assert hashlib.sha256(content).hexdigest() == artifact["sha256"]


def test_internal_quality_receipt_cli_verifier_passes() -> None:
    payload = cast(dict[str, Any], json.loads(RECEIPT.read_text(encoding="utf-8")))
    completed = subprocess.run(
        [sys.executable, "scripts/verify_internal_quality_receipt.py"],
        cwd=REPOSITORY,
        check=True,
        capture_output=True,
        text=True,
    )

    revision = payload["subject"]["code_revision"]
    tests = payload["tests"]["passed"]
    coverage = payload["coverage"]["combined_percent"]
    assert f"verified=true revision={revision[:12]}" in completed.stdout
    assert f"tests={tests} coverage={coverage:.2f}%" in completed.stdout


def _hash(value: object) -> str:
    canonical = json.dumps(
        value,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    )
    return hashlib.sha256(canonical.encode()).hexdigest()
