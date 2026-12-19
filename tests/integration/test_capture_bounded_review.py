from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[2] / "scripts/capture_bounded_review.py"


def run_capture(repo: Path, output: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "scripts/capture_bounded_review.py", "scenario-catalog-30", str(output)],
        cwd=repo,
        capture_output=True,
        text=True,
        check=False,
    )


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    repo = tmp_path / "src"
    repo.mkdir()
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    (repo / "requirements-dev.lock").write_text("# fixture\n", encoding="utf-8")
    (repo / "scripts").mkdir()
    shutil.copyfile(SCRIPT, repo / "scripts/capture_bounded_review.py")
    (repo / "scripts/verify_scenario_catalog.py").write_text(
        "import sys\nprint('result')\nprint('diagnostic', file=sys.stderr)\nsys.exit(7)\n",
        encoding="utf-8",
    )
    subprocess.run(["git", "add", "."], cwd=repo, check=True)
    subprocess.run(
        [
            "git",
            "-c",
            "user.name=Capture Test",
            "-c",
            "user.email=local@example.invalid",
            "-c",
            "commit.gpgsign=false",
            "commit",
            "-qm",
            "test inputs",
        ],
        cwd=repo,
        check=True,
    )
    return repo


def test_retains_failed_run_and_immutable_inputs(checkout: Path, tmp_path: Path) -> None:
    output = tmp_path / "capture"
    assert run_capture(checkout, output).returncode == 7
    data = json.loads((output / "capture.json").read_text())
    revision = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=checkout, text=True
    ).strip()
    assert data["subject"]["revision"] == revision
    archive = output / data["subject"]["source_archive_name"]
    assert (
        data["subject"]["source_archive_sha256"] == hashlib.sha256(archive.read_bytes()).hexdigest()
    )
    with zipfile.ZipFile(archive) as archive_file:
        assert archive_file.read("requirements-dev.lock") == b"# fixture\n"
    for stream, expected in (("stdout", b"result\n"), ("stderr", b"diagnostic\n")):
        assert (output / f"{stream}.log").read_bytes() == expected
        assert data["command"][f"{stream}_sha256"] == hashlib.sha256(expected).hexdigest()
    interpreter, command = data["command"]["argv"]
    assert Path(interpreter).samefile(sys.executable)
    assert command == "scripts/verify_scenario_catalog.py"
    assert data["command"]["exit_code"] == 7
    assert data["checkout_clean_at_end"] is True
    assert run_capture(checkout, output).returncode == 1
    assert (output / "stdout.log").read_bytes() == b"result\n"


def test_rejects_ambiguous_source_or_destination(checkout: Path, tmp_path: Path) -> None:
    inside = run_capture(checkout, checkout / "output")
    assert inside.returncode == 1
    assert "outside" in inside.stderr
    (checkout / "requirements-dev.lock").write_text("# changed\n")
    dirty = run_capture(checkout, tmp_path / "output")
    assert dirty.returncode == 1
    assert "clean" in dirty.stderr
    assert not (tmp_path / "output").exists()


def test_checkout_interpreter_keeps_local_paths_out_of_command(
    checkout: Path, tmp_path: Path
) -> None:
    python = checkout / ".venv/bin/python"
    python.parent.mkdir(parents=True)
    python.symlink_to(sys.executable)
    (checkout / ".git/info/exclude").write_text(".venv/\n")
    output = tmp_path / "private-run"
    result = subprocess.run(
        [str(python), "scripts/capture_bounded_review.py", "scenario-catalog-30", str(output)],
        cwd=checkout,
        check=False,
        text=True,
        capture_output=True,
    )
    assert result.returncode == 7, result.stderr
    data = json.loads((output / "capture.json").read_text())
    assert data["command"]["argv"] == [".venv/bin/python", "scripts/verify_scenario_catalog.py"]
    assert (output / "stdout.log").read_bytes() == b"result\n"
