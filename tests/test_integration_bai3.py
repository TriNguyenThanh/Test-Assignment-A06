"""Chạy Bài 3 trong tiến trình riêng với bộ dữ liệu v2 đầy đủ."""

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest


PROJECT_FOLDER = Path(__file__).resolve().parent.parent
INPUT_FILE = PROJECT_FOLDER / "docs" / "test_sample_v2.json"
EXPECTED_FILE = PROJECT_FOLDER / "docs" / "test_sample_v2_expected.json"


@pytest.fixture
def temporary_project(tmp_path):
    """Sao chép script nguyên vẹn để kết quả chỉ ghi vào thư mục tạm."""
    (tmp_path / "src").mkdir()
    (tmp_path / "docs").mkdir()
    shutil.copy2(PROJECT_FOLDER / "src" / "bai3.py", tmp_path / "src" / "bai3.py")
    shutil.copy2(INPUT_FILE, tmp_path / "docs" / "test_sample_v2.json")
    return tmp_path


@pytest.mark.integration
@pytest.mark.parametrize("input_mode", ["file", "stdin", "dash"])
def test_bai3_cli_with_all_v2_cases(temporary_project, input_mode):
    input_text = INPUT_FILE.read_text(encoding="utf-8")
    orders = json.loads(input_text)
    expected = json.loads(EXPECTED_FILE.read_text(encoding="utf-8"))

    # Mỗi đầu vào phải có một kết quả kỳ vọng, đúng ID và đúng thứ tự.
    assert len(orders) == len(expected) == 91
    assert len({order["id"] for order in orders}) == 91
    assert [order["id"] for order in orders] == [result["id"] for result in expected]

    script_file = temporary_project / "src" / "bai3.py"
    command = [sys.executable, str(script_file)]
    stdin_text = None
    if input_mode == "file":
        command.append("docs/test_sample_v2.json")
    else:
        stdin_text = input_text
        if input_mode == "dash":
            command.append("-")

    process = subprocess.run(
        command,
        input=stdin_text,
        text=True,
        encoding="utf-8",
        capture_output=True,
        cwd=temporary_project,
        timeout=10,
    )

    assert process.returncode == 0, process.stderr
    assert process.stderr == ""
    assert json.loads(process.stdout) == expected

    output_file = temporary_project / "outputs" / "bai3_output.json"
    assert json.loads(output_file.read_text(encoding="utf-8")) == expected
