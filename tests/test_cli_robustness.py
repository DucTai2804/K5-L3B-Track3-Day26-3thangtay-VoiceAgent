"""Hồi quy cho lỗi CLI học viên có thể gặp khi chạy trên Windows hoặc điền tài liệu."""

from __future__ import annotations

import os
import subprocess
import sys
from argparse import Namespace

from voice_agent.cli import count_todos
from voice_agent.config import AgentConfig

from .conftest import ROOT


def test_count_todos_counts_unfilled_cells_only():
    text = "Fail nếu còn chữ `TODO`.\n| STT | TODO | TODO |\nTODO: viết phần này"
    assert count_todos(text) == 3


def test_count_todos_ignores_explanation_in_backticks():
    assert count_todos("`voice-agent submission-check` fail nếu còn chữ `TODO`.") == 0


def test_templates_only_have_unfilled_cells_not_instruction_todo():
    """Sau khi điền hết ô bảng, câu hướng dẫn không được làm submission-check fail."""
    for rel in ("ARCHITECTURE.md", "docs/EVALUATION.md"):
        text = (ROOT / rel).read_text(encoding="utf-8")
        head = text.split("\n## ", 1)[0]
        assert count_todos(head) == 0, rel


def test_cli_output_survives_non_utf8_console(tmp_path):
    """Redirect/pipe trên Windows (cp1252) không được làm CLI crash vì ký tự ✓ ✗."""
    env = {**os.environ, "PYTHONIOENCODING": "cp1252", "OPENAI_API_KEY": "sk-test-not-a-real-key"}
    env.pop("PYTHONUTF8", None)
    proc = subprocess.run(
        [sys.executable, "-m", "voice_agent.cli", "eval"],
        cwd=ROOT,
        env=env,
        capture_output=True,
    )
    assert b"UnicodeEncodeError" not in proc.stderr, proc.stderr.decode("utf-8", "replace")
    assert proc.returncode == 0


def test_check_reports_invalid_provider_as_config_error(monkeypatch, capsys):
    from voice_agent import cli

    monkeypatch.setattr(cli, "load_config", lambda: AgentConfig(tts_provider="unsupported"))

    assert cli.main(["check"]) == 1
    assert "TTS_PROVIDER" in capsys.readouterr().out


def test_run_forces_utf8_for_pipecat_child_process(monkeypatch):
    from voice_agent import cli

    captured = {}

    def fake_call(command, *, env):
        captured["env"] = env
        return 0

    monkeypatch.setattr(
        cli, "load_config", lambda: AgentConfig(api_keys={"openai": "sk-test-not-a-real-key"})
    )
    monkeypatch.setattr(cli.subprocess, "call", fake_call)

    assert cli.cmd_run(Namespace(host="localhost", port=7860)) == 0
    assert captured["env"]["PYTHONIOENCODING"] == "utf-8"
