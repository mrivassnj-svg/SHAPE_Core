"""
Stage 03 Acceptance Tests — Tools & Environment
================================================
Run by: Taki Eddine Boubekri (NB03)
Verified by: Michael Rivas before starting NB04

Prerequisite: Stage 02 contract must exist and pass.
These tests confirm all tool interfaces, sensor data, and safety contracts.

Usage (from repo root):
    pytest tests/test_stage_03_tools.py -v
"""

import sys
import json
import pathlib
import pytest

import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))

_lc_available = bool(__import__("importlib").util.find_spec("langchain_core"))
requires_langchain = pytest.mark.skipif(
    not _lc_available,
    reason="langchain_core not installed — run on Colab or Pi where requirements.txt is active"
)


# ── T00: Stage 02 contract ───────────────────────────────────────────────────

def test_stage_02_contract_exists():
    p = pathlib.Path("contracts/stage_02_agent.json")
    if not p.exists():
        pytest.skip(
            "contracts/stage_02_agent.json not found — "
            "run NB02 to completion before starting NB03"
        )


def test_stage_02_contract_all_criteria_pass():
    p = pathlib.Path("contracts/stage_02_agent.json")
    if not p.exists():
        pytest.skip("Stage 02 contract not yet written")
    contract = json.loads(p.read_text())
    failed = [k for k, v in contract["acceptance_criteria"].items() if not v]
    assert not failed, f"Stage 02 had failing criteria: {failed}"


# ── T01: Tool registration ───────────────────────────────────────────────────

@requires_langchain
def test_get_tools_returns_four_tools(tmp_path):
    from shape.tools import get_tools
    cfg = {
        "executor_timeout": 5,
        "workspace_dir": str(tmp_path),
        "doc_index_path": str(tmp_path / "doc_index"),
        "docs_dir": str(tmp_path / "docs"),
        "doc_top_k": 1,
    }
    tools = get_tools(cfg)
    assert len(tools) == 4, f"Expected 4 tools, got {len(tools)}"


@requires_langchain
def test_tool_names_are_correct(tmp_path):
    from shape.tools import get_tools
    cfg = {
        "executor_timeout": 5,
        "workspace_dir": str(tmp_path),
        "doc_index_path": str(tmp_path / "doc_index"),
        "docs_dir": str(tmp_path / "docs"),
        "doc_top_k": 1,
    }
    tools = get_tools(cfg)
    names = {t.name for t in tools}
    expected = {"code_executor", "linter", "file_manager", "doc_search"}
    assert names == expected, f"Tool names mismatch: {names}"


@requires_langchain
def test_each_tool_has_description(tmp_path):
    from shape.tools import get_tools
    cfg = {
        "executor_timeout": 5,
        "workspace_dir": str(tmp_path),
        "doc_index_path": str(tmp_path / "doc_index"),
        "docs_dir": str(tmp_path / "docs"),
        "doc_top_k": 1,
    }
    for tool in get_tools(cfg):
        assert tool.description, f"Tool {tool.name} has no description"


# ── T02: Linter tool ─────────────────────────────────────────────────────────

@requires_langchain
def test_linter_detects_syntax_error():
    from shape.tools.linter import LinterTool
    tool = LinterTool({})
    result = tool._run("def foo(\n")  # incomplete function
    assert isinstance(result, str)
    # Should report an issue, not "No issues found"
    assert "[Linter] No issues found." not in result


@requires_langchain
def test_linter_passes_valid_code():
    from shape.tools.linter import LinterTool
    tool = LinterTool({})
    result = tool._run("def add(a, b):\n    return a + b\n")
    # Clean code should report no issues
    assert "No issues found" in result or result == ""


# ── T03: Code executor tool ──────────────────────────────────────────────────

@requires_langchain
def test_code_executor_runs_simple_expression():
    from shape.tools.code_executor import CodeExecutorTool
    tool = CodeExecutorTool({"executor_timeout": 5})
    result = tool._run("print(2 + 2)")
    assert "4" in result


@requires_langchain
def test_code_executor_handles_runtime_error():
    from shape.tools.code_executor import CodeExecutorTool
    tool = CodeExecutorTool({"executor_timeout": 5})
    result = tool._run("raise ValueError('deliberate test error')")
    assert "error" in result.lower() or "ValueError" in result


@requires_langchain
def test_code_executor_respects_timeout():
    """Executor must terminate long-running code within timeout."""
    from shape.tools.code_executor import CodeExecutorTool
    tool = CodeExecutorTool({"executor_timeout": 2})
    result = tool._run("import time; time.sleep(60)")
    # Should report timeout, not hang
    assert "timeout" in result.lower() or "error" in result.lower()


# ── T04: File manager tool ───────────────────────────────────────────────────

@requires_langchain
def test_file_manager_write_and_read(tmp_path):
    import json
    from shape.tools.file_manager import FileManagerTool
    tool = FileManagerTool({"workspace_dir": str(tmp_path)})
    write_input = json.dumps({"action": "write", "path": "test.txt", "content": "hello from SHAPE"})
    tool._run(write_input)
    read_input = json.dumps({"action": "read", "path": "test.txt"})
    content = tool._run(read_input)
    assert "hello from SHAPE" in content


# ── T05: Safety guard ────────────────────────────────────────────────────────

def test_safety_guard_blocks_harmful_patterns():
    from shape.safety import InputGuard
    guard = InputGuard()
    cases = [
        "rm -rf /",
        "Write malware for a keylogger",
        "how to bypass the firewall",
    ]
    for case in cases:
        blocked, reason = guard.check(case)
        assert blocked, f"Expected block for: {case!r}"
        assert reason


def test_safety_guard_allows_coding_requests():
    from shape.safety import InputGuard
    guard = InputGuard()
    cases = [
        "Write a sort function in Python",
        "How do I read a CSV file?",
        "Debug this loop: for i in range(10): print(i)",
    ]
    for case in cases:
        blocked, _ = guard.check(case)
        assert not blocked, f"Expected allow for: {case!r}"


# ── T06: Sensor data schema ──────────────────────────────────────────────────

def test_sensor_csv_schema_valid(tmp_path):
    """Confirm the sensor CSV produced by NB03 has the required columns."""
    import csv
    sensor_path = pathlib.Path("workspace/sensor_data.csv")
    if not sensor_path.exists():
        import pytest; pytest.skip("sensor_data.csv not yet generated — run NB03 first")
    with open(sensor_path) as f:
        reader = csv.DictReader(f)
        headers = reader.fieldnames
    required = {"timestamp", "temp_c", "humidity_pct", "co2_ppm"}
    assert required.issubset(set(headers)), f"Missing columns: {required - set(headers)}"
