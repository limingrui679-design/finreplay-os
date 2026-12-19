#!/usr/bin/env python3
"""Validate independent-review records without treating schema validity as external proof."""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import re
import subprocess
import sys
import zipfile
from datetime import datetime
from pathlib import Path
from typing import Any, cast
from urllib.parse import urlsplit

from jsonschema import Draft202012Validator

from capture_bounded_review import TARGETS

REPOSITORY = Path(__file__).resolve().parents[1]
DEFAULT_SCHEMA = REPOSITORY / "verification/review/independent-review.schema.json"
DEFAULT_RECORDS = REPOSITORY / "verification/review/records"


def _catalog_paths(directory: Path) -> list[Path]:
    """Visit every JSON file, including nested records, without following links."""
    if directory.is_symlink():
        raise ValueError(f"unexpected symbolic link in review catalog: {directory}")
    paths = []
    for path in sorted(directory.iterdir()):
        if path.is_symlink():
            raise ValueError(f"unexpected symbolic link in review catalog: {path}")
        if path.is_dir():
            paths.extend(_catalog_paths(path))
        elif path.suffix.lower() == ".json":
            if not path.is_file():
                raise ValueError(f"expected a regular review file: {path}")
            paths.append(path)
    return paths


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("records", nargs="*", type=Path)
    parser.add_argument("--schema", type=Path, default=DEFAULT_SCHEMA)
    parser.add_argument(
        "--capture-pair",
        type=Path,
        nargs=2,
        metavar=("FIRST", "RECHECK"),
        help="Compare one record against both retained private capture directories locally.",
    )
    args = parser.parse_args()
    if args.capture_pair and len(args.records) != 1:
        parser.error("--capture-pair requires one explicit review record")

    schema_path = args.schema.expanduser().resolve()
    schema = _load_object(schema_path)
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema)
    try:
        record_paths = (
            sorted(path.resolve() for path in args.records)
            if args.records
            else _catalog_paths(DEFAULT_RECORDS)
        )
    except (OSError, ValueError) as exc:
        parser.error(f"cannot enumerate review records: {exc}")

    errors: list[str] = []
    review_ids: set[str] = set()
    for record_path in record_paths:
        try:
            record = _load_object(record_path)
        except (OSError, TypeError, ValueError) as exc:
            errors.append(f"{record_path}: {exc}")
            continue
        validation_errors = sorted(
            validator.iter_errors(record), key=lambda item: list(item.absolute_path)
        )
        for error in validation_errors:
            pointer = "/" + "/".join(str(item) for item in error.absolute_path)
            errors.append(f"{record_path}:{pointer}: {error.message}")
        errors.extend(_semantic_errors(record_path, record))
        if args.capture_pair and not errors:
            try:
                _check_captures(record, *args.capture_pair)
            except (
                OSError,
                TypeError,
                ValueError,
                KeyError,
                RuntimeError,
                subprocess.CalledProcessError,
                zipfile.BadZipFile,
            ) as exc:
                errors.append(f"{record_path}: capture check failed: {exc}")
        review_id = record.get("review_id")
        if isinstance(review_id, str):
            if review_id in review_ids:
                errors.append(f"{record_path}:/review_id: duplicate review_id {review_id!r}")
            review_ids.add(review_id)

    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        raise SystemExit(f"independent-review record validation failed: errors={len(errors)}")

    schema_sha256 = hashlib.sha256(schema_path.read_bytes()).hexdigest()
    print(
        f"schema_valid_records={len(record_paths)} schema_validation_only=true "
        f"capture_pairs_checked={int(bool(args.capture_pair))} schema_sha256={schema_sha256} "
        f"review_ids={','.join(sorted(review_ids)) if review_ids else 'none'}"
    )


def _semantic_errors(path: Path, record: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    reviewer = record.get("reviewer")
    attestation = record.get("attestation")
    if isinstance(reviewer, dict) and isinstance(attestation, dict):
        if attestation.get("signed_by") != reviewer.get("public_name"):
            errors.append(f"{path}:/attestation/signed_by: must equal reviewer.public_name")
        profile = reviewer.get("public_profile_url")
        if isinstance(profile, str):
            try:
                parsed = urlsplit(profile)
                valid = parsed.scheme in {"http", "https"} and bool(parsed.hostname)
            except ValueError:
                valid = False
            if not valid:
                errors.append(f"{path}:/reviewer/public_profile_url: must be an HTTP(S) URL")

    environment = record.get("environment")
    if isinstance(environment, dict) and isinstance(attestation, dict):
        started = _datetime(environment.get("started_at"), path, "/environment/started_at", errors)
        completed = _datetime(
            environment.get("completed_at"), path, "/environment/completed_at", errors
        )
        signed = _datetime(attestation.get("signed_at"), path, "/attestation/signed_at", errors)
        if started is not None and completed is not None and started > completed:
            errors.append(f"{path}:/environment: started_at must not follow completed_at")
        if completed is not None and signed is not None and completed > signed:
            errors.append(f"{path}:/attestation/signed_at: must not precede completed_at")

    subject = record.get("subject")
    resolution = record.get("resolution")
    if isinstance(subject, dict):
        archive_name = subject.get("source_archive_name")
        if isinstance(archive_name, str) and (
            Path(archive_name).name != archive_name
            or "\\" in archive_name
            or any(ord(c) < 32 for c in archive_name)
        ):
            errors.append(f"{path}:/subject/source_archive_name: must be a basename")
        target_id = subject.get("target_id")
        other = subject.get("other_target_description")
        if target_id == "other-bounded-target" and not isinstance(other, str):
            errors.append(
                f"{path}:/subject/other_target_description: required for other-bounded-target"
            )
        if target_id != "other-bounded-target" and other not in (None,):
            errors.append(
                f"{path}:/subject/other_target_description: only allowed for other-bounded-target"
            )

    subject_revision = subject.get("revision") if isinstance(subject, dict) else None
    resolution_revision = resolution.get("revision") if isinstance(resolution, dict) else None

    def in_history(revision: object, pointer: str) -> bool:
        if not isinstance(revision, str) or not re.fullmatch("[0-9a-f]{40}", revision):
            errors.append(f"{path}:{pointer}: expected a full Git commit")
            return False
        if not _is_ancestor(revision, "HEAD"):
            errors.append(f"{path}:{pointer}: commit is absent from checkout history")
            return False
        # merge-base alone also accepts annotated tag objects pointing to a commit.
        kind = subprocess.check_output(["git", "cat-file", "-t", revision], cwd=REPOSITORY)
        if kind.strip() != b"commit":
            errors.append(f"{path}:{pointer}: expected a commit object")
            return False
        return True

    have_subject = in_history(subject_revision, "/subject/revision")
    have_resolution = in_history(resolution_revision, "/resolution/revision")
    if (
        have_subject
        and have_resolution
        and isinstance(subject_revision, str)
        and isinstance(resolution_revision, str)
    ):
        if not _is_ancestor(subject_revision, resolution_revision):
            errors.append(
                f"{path}:/resolution/revision: must descend from or equal the reviewed revision"
            )
        issue = record.get("issue")
        if (
            subject_revision == resolution_revision
            and isinstance(issue, dict)
            and issue.get("disposition") == "confirmed"
        ):
            errors.append(f"{path}:/resolution/revision: a confirmed fix needs a later commit")

    if have_subject and isinstance(subject_revision, str) and isinstance(environment, dict):
        expected = _lock_hash(subject_revision)
        if not expected or expected != environment.get("dependency_lock_sha256"):
            errors.append(
                f"{path}:/environment/dependency_lock_sha256: expected the subject commit's lock"
            )

    if have_subject and isinstance(subject, dict):
        name = subject.get("source_archive_name")
        manifest = _load_object(REPOSITORY / "web/public/review/finreplay-review-manifest.json")
        if name == manifest["source_archive"]["file"]:
            archive = REPOSITORY / "web/public/review" / name
            if subject_revision != manifest["repository_subject_commit"]:
                errors.append(f"{path}:/subject/revision: historical archive revision mismatch")
            if (
                subject.get("source_archive_sha256") != manifest["source_archive"]["sha256"]
                or _digest(archive) != manifest["source_archive"]["sha256"]
            ):
                errors.append(f"{path}:/subject/source_archive_sha256: historical archive mismatch")
        elif isinstance(name, str) and re.fullmatch(r"finreplay-[0-9a-f]{40}\.zip", name):
            if name != f"finreplay-{subject_revision}.zip":
                errors.append(f"{path}:/subject/source_archive_name: capture revision mismatch")
    recheck = record.get("recheck")
    if isinstance(recheck, dict) and isinstance(recheck.get("commands"), list):
        for cmd in recheck["commands"]:
            if (
                isinstance(cmd, dict)
                and isinstance(cmd.get("argv"), list)
                and _is_bounded_command(cmd["argv"])
                and cmd.get("exit_code") != 0
            ):
                errors.append(f"{path}:/recheck/commands: bounded recheck command failed")
    return errors


def _is_bounded_command(argv: list[Any]) -> bool:
    """Recognize both the capture command and the protocol's direct pytest form."""
    if argv[1:] in TARGETS.values():
        return True
    return bool(
        argv
        and isinstance(argv[0], str)
        and Path(argv[0]).name in {"pytest", "pytest.exe"}
        and ["-m", "pytest", *argv[1:]] in TARGETS.values()
    )


def _datetime(value: object, path: Path, pointer: str, errors: list[str]) -> datetime | None:
    if not isinstance(value, str):
        return None
    if not re.fullmatch(
        r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})", value
    ):
        errors.append(f"{path}:{pointer}: expected RFC 3339 timestamp with offset")
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        errors.append(f"{path}:{pointer}: invalid RFC 3339 timestamp")
        return None
    if parsed.tzinfo is None:
        errors.append(f"{path}:{pointer}: timezone offset is required")
        return None
    return parsed


def _lock_hash(revision: str) -> str | None:
    result = subprocess.run(
        ["git", "show", f"{revision}:requirements-dev.lock"],
        cwd=REPOSITORY,
        capture_output=True,
    )
    return hashlib.sha256(result.stdout).hexdigest() if result.returncode == 0 else None


def _digest(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def _verify_archive(archive: Path, revision: str) -> None:
    # Compare original bytes and names, allowing different Git ZIP compression settings.
    expected = subprocess.check_output(
        ["git", "archive", "--format=zip", "-0", revision], cwd=REPOSITORY
    )
    with zipfile.ZipFile(archive) as actual, zipfile.ZipFile(io.BytesIO(expected)) as ref:
        if actual.comment != revision.encode() or actual.namelist() != ref.namelist():
            raise ValueError("archive revision or file list differs from Git")
        for entry in ref.infolist():
            item = actual.getinfo(entry.filename)
            if (
                entry.file_size != item.file_size
                or entry.CRC != item.CRC
                or actual.read(item) != ref.read(entry)
            ):
                raise ValueError(f"archive member differs from Git: {entry.filename}")


def _check_captures(record: dict[str, Any], first: Path, second: Path) -> None:
    """Verify local files without executing commands or following record-supplied paths."""
    if first.resolve() == second.resolve():
        raise ValueError("two separate capture directories required")
    target = record["subject"]["target_id"]
    if target not in TARGETS:
        raise ValueError("only the four bounded commands produce captures")
    previous = None
    for phase, folder, revision in (
        ("reproduction", first, record["subject"]["revision"]),
        ("recheck", second, record["resolution"]["revision"]),
    ):
        data = _load_object(folder / "capture.json")
        if (
            data.get("kind") != "bounded-command-capture"
            or data.get("checkout_clean_at_end") is not True
        ):
            raise ValueError(f"{phase}: expected a clean command capture")
        subject = data["subject"]
        environment = data["environment"]
        command = data["command"]
        if not all(isinstance(item, dict) for item in (subject, environment, command)):
            raise ValueError(f"{phase}: malformed capture")
        if phase == "reproduction" and (
            subject != record["subject"] or environment != record["environment"]
        ):
            raise ValueError("initial subject or environment differs from record")
        if subject.get("revision") != revision or subject.get("target_id") != target:
            raise ValueError(f"{phase}: target or revision mismatch")
        archive = folder / f"finreplay-{revision}.zip"
        if subject.get("source_archive_name") != archive.name or (
            _digest(archive) != subject.get("source_archive_sha256")
        ):
            raise ValueError(f"{phase}: archive name or digest mismatch")
        lock = _lock_hash(revision)
        if not lock or environment.get("dependency_lock_sha256") != lock:
            raise ValueError(f"{phase}: dependency lock differs from revision")
        _verify_archive(archive, revision)

        errors: list[str] = []
        for key in ("started_at", "completed_at"):
            stamp = _datetime(environment.get(key), folder, key, errors)
            if stamp is None or (previous is not None and stamp < previous):
                raise ValueError(f"{phase}: invalid or out-of-order {key}")
            previous = stamp
        if phase == "recheck":
            signed = _datetime(record["attestation"]["signed_at"], folder, "signed_at", errors)
            if signed is None or previous is None or signed < previous:
                raise ValueError("signature precedes recheck completion")
            if command.get("exit_code") != 0:
                raise ValueError("bounded recheck command failed")
        argv = command.get("argv")
        if not isinstance(argv, list) or argv[1:] != TARGETS[target]:
            raise ValueError(f"{phase}: unexpected target command")
        for stream in ("stdout", "stderr"):
            if _digest(folder / f"{stream}.log") != command.get(f"{stream}_sha256"):
                raise ValueError(f"{phase}: {stream} hash mismatch")
        fields = ("argv", "exit_code", "stdout_sha256", "stderr_sha256")
        if not any(
            all(cmd[field] == command.get(field) for field in fields)
            for cmd in record[phase]["commands"]
        ):
            raise ValueError(f"{phase}: captured command missing from record")


def _is_ancestor(ancestor: str, descendant: str) -> bool:
    return (
        subprocess.run(
            ["git", "merge-base", "--is-ancestor", ancestor, descendant],
            cwd=REPOSITORY,
            capture_output=True,
        ).returncode
        == 0
    )


def _load_object(path: Path) -> dict[str, Any]:
    def unique_fields(fields: list[tuple[str, Any]]) -> dict[str, Any]:
        obj: dict[str, Any] = {}
        for key, val in fields:
            if key in obj:
                raise ValueError(f"duplicate field {key!r}")
            obj[key] = val
        return obj

    value = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_fields)
    if not isinstance(value, dict):
        raise TypeError(f"expected JSON object: {path}")
    return cast(dict[str, Any], value)


if __name__ == "__main__":
    main()
