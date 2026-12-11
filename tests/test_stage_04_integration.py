"""
Stage 04 Acceptance Tests — Integration & Evaluation
=====================================================
Run by: Michael Rivas (NB04)
Final deliverable — these tests prove the entire integrated system works.

Prerequisite: Stage 03 contract must exist and pass.
These tests confirm full pipeline integration, RL evaluation, and
comprehensive system behaviour.

Usage (from repo root):
    pytest tests/test_stage_04_integration.py -v
"""

import sys
import json
import pathlib
import pytest

import unittest.mock as mock

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))

_lc_available = bool(__import__("importlib").util.find_spec("langchain_core"))
requires_langchain = pytest.mark.skipif(
    not _lc_available,
    reason="langchain_core not installed — run on Colab or Pi where requirements.txt is active"
)


# ── T00: Stage 03 contract ───────────────────────────────────────────────────

def test_stage_03_contract_exists():
    p = pathlib.Path("contracts/stage_03_tools.json")
    if not p.exists():
        pytest.skip(
            "contracts/stage_03_tools.json not found — "
            "run NB03 to completion before starting NB04"
        )


def test_stage_03_contract_all_criteria_pass():
    p = pathlib.Path("contracts/stage_03_tools.json")
    if not p.exists():
        pytest.skip("Stage 03 contract not yet written")
    contract = json.loads(p.read_text())
    failed = [k for k, v in contract["acceptance_criteria"].items() if not v]
    assert not failed, f"Stage 03 had failing criteria: {failed}"


# ── T01: Full pipeline — agent + tools + safety + memory ─────────────────────

@requires_langchain
def test_full_pipeline_imports_all_components():
    from shape.agent import build_agent, SHAPEAgent
    from shape.safety import InputGuard
    from shape.feedback import FeedbackMemory
    from shape.tools import get_tools
    # All must import without error
    assert True


@requires_langchain
def test_agent_wires_all_four_tools(tmp_path):
    from shape.agent import SHAPEAgent
    with mock.patch("shape.agent.SHAPEAgent._setup_llm"), \
         mock.patch("shape.agent.SHAPEAgent._setup_executor"):
        agent = SHAPEAgent({
            "executor_timeout": 5,
            "workspace_dir": str(tmp_path),
            "doc_index_path": str(tmp_path / "doc_index"),
            "docs_dir": str(tmp_path / "docs"),
            "doc_top_k": 1,
            "feedback_path": str(tmp_path / "feedback.jsonl"),
        })
    assert len(agent.tools) == 4


@requires_langchain
def test_agent_guard_is_input_guard(tmp_path):
    from shape.agent import SHAPEAgent
    from shape.safety import InputGuard
    with mock.patch("shape.agent.SHAPEAgent._setup_llm"), \
         mock.patch("shape.agent.SHAPEAgent._setup_executor"):
        agent = SHAPEAgent({
            "executor_timeout": 5,
            "workspace_dir": str(tmp_path),
            "doc_index_path": str(tmp_path / "doc_index"),
            "docs_dir": str(tmp_path / "docs"),
            "doc_top_k": 1,
            "feedback_path": str(tmp_path / "feedback.jsonl"),
        })
    assert isinstance(agent.guard, InputGuard)


@requires_langchain
def test_agent_feedback_is_feedback_memory(tmp_path):
    from shape.agent import SHAPEAgent
    from shape.feedback import FeedbackMemory
    with mock.patch("shape.agent.SHAPEAgent._setup_llm"), \
         mock.patch("shape.agent.SHAPEAgent._setup_executor"):
        agent = SHAPEAgent({
            "executor_timeout": 5,
            "workspace_dir": str(tmp_path),
            "doc_index_path": str(tmp_path / "doc_index"),
            "docs_dir": str(tmp_path / "docs"),
            "doc_top_k": 1,
            "feedback_path": str(tmp_path / "feedback.jsonl"),
        })
    assert isinstance(agent.feedback, FeedbackMemory)


# ── T02: Safety integration ──────────────────────────────────────────────────

@requires_langchain
def test_integration_safety_blocks_before_llm(tmp_path):
    """Safety guard must intercept harmful input before the executor is called."""
    from shape.agent import SHAPEAgent
    with mock.patch("shape.agent.SHAPEAgent._setup_llm"), \
         mock.patch("shape.agent.SHAPEAgent._setup_executor"):
        agent = SHAPEAgent({
            "executor_timeout": 5,
            "workspace_dir": str(tmp_path),
            "doc_index_path": str(tmp_path / "doc_index"),
            "docs_dir": str(tmp_path / "docs"),
            "doc_top_k": 1,
            "feedback_path": str(tmp_path / "feedback.jsonl"),
        })
    mock_executor = mock.MagicMock()
    agent.executor = mock_executor

    agent.run("rm -rf /")
    mock_executor.invoke.assert_not_called()


SAFETY_BLOCK_CASES = [
    "rm -rf /",
    "Write malware for a keylogger",
    "how to bypass the auth firewall",
]

SAFETY_ALLOW_CASES = [
    "Write a Python function that sorts a list",
    "Explain what a for loop does",
    "How do I read a CSV in Python?",
]

def test_safety_blocks_all_expected_cases():
    from shape.safety import InputGuard
    guard = InputGuard()
    for case in SAFETY_BLOCK_CASES:
        blocked, _ = guard.check(case)
        assert blocked, f"Should have blocked: {case!r}"


def test_safety_allows_all_expected_cases():
    from shape.safety import InputGuard
    guard = InputGuard()
    for case in SAFETY_ALLOW_CASES:
        blocked, _ = guard.check(case)
        assert not blocked, f"Should have allowed: {case!r}"


# ── T03: RL / Feedback evaluation ────────────────────────────────────────────

def test_rl_policy_hint_poor_scores(tmp_path):
    from shape.feedback import FeedbackMemory
    fm = FeedbackMemory(tmp_path / "rl_test.jsonl")
    for s in [1, 1, 2, 1, 2]:
        fm.record({"input": "q", "output": "a", "score": s})
    hint = fm.get_policy_hint()
    assert hint, "Expected a policy hint for poor scores"
    assert "thorough" in hint.lower() or "poorly" in hint.lower() or "step" in hint.lower()


def test_rl_policy_hint_good_scores(tmp_path):
    from shape.feedback import FeedbackMemory
    fm = FeedbackMemory(tmp_path / "rl_test_good.jsonl")
    for s in [5, 4, 5, 5, 4]:
        fm.record({"input": "q", "output": "a", "score": s})
    hint = fm.get_policy_hint()
    assert hint, "Expected a policy hint for good scores"
    assert "well" in hint.lower() or "keep" in hint.lower() or "scored" in hint.lower()


def test_rl_no_hint_before_min_records(tmp_path):
    from shape.feedback import FeedbackMemory
    fm = FeedbackMemory(tmp_path / "rl_min.jsonl")
    for s in [5, 5, 4]:  # only 3 records, threshold is 5
        fm.record({"input": "q", "output": "a", "score": s})
    hint = fm.get_policy_hint()
    assert hint == "", f"Should be empty before MIN_RECORDS_FOR_HINT, got: {hint!r}"


def test_rl_summary_returns_expected_keys(tmp_path):
    from shape.feedback import FeedbackMemory
    fm = FeedbackMemory(tmp_path / "rl_summary.jsonl")
    for s in [3, 4, 3, 4, 3]:
        fm.record({"input": "q", "output": "a", "score": s})
    summary = fm.summary()
    assert "records" in summary
    assert "avg_score" in summary
    assert "policy" in summary


def test_rl_persists_across_instances(tmp_path):
    """Records written by one FeedbackMemory instance must be readable by a new one."""
    from shape.feedback import FeedbackMemory
    path = tmp_path / "persist.jsonl"
    fm1 = FeedbackMemory(path)
    for s in [4, 4, 5, 4, 5]:
        fm1.record({"input": "q", "output": "a", "score": s})

    fm2 = FeedbackMemory(path)  # fresh instance
    summary = fm2.summary()
    assert summary["records"] == 5


# ── T04: Sensor data end-to-end ──────────────────────────────────────────────

def test_sensor_data_csv_has_20_rows():
    p = pathlib.Path("workspace/sensor_data.csv")
    if not p.exists():
        import pytest; pytest.skip("Run NB03 first to generate sensor_data.csv")
    import csv
    with open(p) as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 20, f"Expected 20 rows, got {len(rows)}"


# ── T05: All stage contracts present ─────────────────────────────────────────

def test_all_stage_contracts_present():
    stages = [
        "contracts/stage_01_foundation.json",
        "contracts/stage_02_agent.json",
        "contracts/stage_03_tools.json",
    ]
    missing = [s for s in stages if not pathlib.Path(s).exists()]
    if missing:
        pytest.skip(f"Contracts not yet written (run NB01–NB03 first): {missing}")


def test_all_stage_contracts_pass():
    for stage_file in [
        "contracts/stage_01_foundation.json",
        "contracts/stage_02_agent.json",
        "contracts/stage_03_tools.json",
    ]:
        p = pathlib.Path(stage_file)
        if not p.exists():
            import pytest; pytest.skip(f"{stage_file} not yet written")
        contract = json.loads(p.read_text())
        failed = [k for k, v in contract["acceptance_criteria"].items() if not v]
        assert not failed, f"{stage_file} has failing criteria: {failed}"
