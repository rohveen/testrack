import subprocess
import sys
from pathlib import Path

import pytest

pytest.importorskip("matplotlib")

SCRIPT = Path(__file__).resolve().parent.parent / "examples" / "run_sine_experiment.py"


def run_script(output_dir):
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--output-dir", str(output_dir)],
        capture_output=True,
        text=True,
        timeout=120,
    )


def test_example_runs_saves_and_reproduces(tmp_path):
    completed = run_script(tmp_path)
    assert completed.returncode == 0, completed.stderr
    assert "Reproduction: MATCH" in completed.stdout
    assert (tmp_path / "sine_experiment.json").is_file()
    png = tmp_path / "sine_experiment.png"
    assert png.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"


def test_example_can_run_twice_into_the_same_folder(tmp_path):
    assert run_script(tmp_path).returncode == 0
    assert run_script(tmp_path).returncode == 0
