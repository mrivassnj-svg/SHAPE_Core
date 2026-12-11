"""
Stage 01 Acceptance Tests — Architecture & Foundation
======================================================
Run by: Cherluk Sumdin (NB01)
Verified by: Olubukola Kukoyi before starting NB02

These tests confirm that the SHAPE foundation is correctly structured
and that all shared interfaces are importable and well-formed.

Usage (from repo root):
    pytest tests/test_stage_01_foundation.py -v
"""

import sys
import pathlib
import pytest

# Make the shape package importable when running from repo root
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))


# ── T01: Package imports ────────────────────────────────────────────────────

def test_shape_package_importable():
    import shape  # noqa: F401


def test_shape_agent_importable():
    pytest.importorskip("langchain_core", reason="langchain_core not installed — skip on bare Python")
    from shape.agent import build_agent, SHAPEAgent  # noqa: F401


def test_shape_safety_importable():
    from shape.safety import InputGuard  # noqa: F401


def test_shape_feedback_importable():
    from shape.feedback import FeedbackMemory  # noqa: F401


def test_shape_tools_importable():
    pytest.importorskip("langchain_core", reason="langchain_core not installed — skip on bare Python")
    from shape.tools import get_tools  # noqa: F401


# ── T02: Config schema ──────────────────────────────────────────────────────

def test_config_yaml_exists():
    assert pathlib.Path("config.yaml").exists(), "config.yaml not found in repo root"


def test_config_yaml_has_required_keys():
    import yaml
    cfg = yaml.safe_load(pathlib.Path("config.yaml").read_text())
    required = {"model", "ollama_url", "temperature", "context_window",
                "memory_window", "max_iterations", "executor_timeout",
                "workspace_dir", "feedback_path"}
    missing = required - set(cfg.keys())
    assert not missing, f"config.yaml missing keys: {missing}"


# ── T03: Input/Output contracts ─────────────────────────────────────────────

def test_build_agent_returns_shape_agent():
    pytest.importorskip("langchain_core", reason="langchain_core not installed")
    from shape.agent import build_agent, SHAPEAgent
    import unittest.mock as mock
    with mock.patch("shape.agent.SHAPEAgent._setup_llm"), \
         mock.patch("shape.agent.SHAPEAgent._setup_tools", return_value=None), \
         mock.patch("shape.agent.SHAPEAgent._setup_executor"):
        agent = build_agent({"model": "codellama", "feedback_path": "/tmp/test_fb.jsonl"})
    assert isinstance(agent, SHAPEAgent)


def test_shape_agent_has_required_methods():
    pytest.importorskip("langchain_core", reason="langchain_core not installed")
    from shape.agent import SHAPEAgent
    for method in ("run", "collect_feedback", "reset_session"):
        assert hasattr(SHAPEAgent, method), f"SHAPEAgent missing method: {method}"


def test_input_guard_check_returns_tuple():
    from shape.safety import InputGuard
    guard = InputGuard()
    result = guard.check("Write a sort function")
    assert isinstance(result, tuple) and len(result) == 2


def test_feedback_memory_has_required_methods():
    from shape.feedback import FeedbackMemory
    for method in ("record", "get_policy_hint", "summary"):
        assert hasattr(FeedbackMemory, method), f"FeedbackMemory missing: {method}"


# ── T04: Workspace directory ─────────────────────────────────────────────────

def test_workspace_dir_creatable(tmp_path):
    ws = tmp_path / "workspace"
    ws.mkdir()
    assert ws.is_dir()
