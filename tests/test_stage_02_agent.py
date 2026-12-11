"""
Stage 02 Acceptance Tests — Agent Intelligence
===============================================
Run by: Olubukola Kukoyi (NB02)
Verified by: Taki Eddine Boubekri before starting NB03

Prerequisite: Stage 01 contract must exist and pass.
These tests confirm the reasoning engine, memory, and parser contracts.

Usage (from repo root):
    pytest tests/test_stage_02_agent.py -v
"""

import sys
import json
import pathlib
import pytest
import unittest.mock as mock

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))

# Tests in T01–T04 require langchain_core (available on Colab/Pi, not bare Python)
_lc_available = bool(__import__("importlib").util.find_spec("langchain_core"))
requires_langchain = pytest.mark.skipif(
    not _lc_available,
    reason="langchain_core not installed — run on Colab or Pi where requirements.txt is active"
)


# ── T00: Stage 01 contract is present ───────────────────────────────────────

def test_stage_01_contract_exists():
    p = pathlib.Path("contracts/stage_01_foundation.json")
    if not p.exists():
        pytest.skip(
            "contracts/stage_01_foundation.json not found — "
            "run NB01 to completion before starting NB02"
        )


def test_stage_01_contract_all_criteria_pass():
    p = pathlib.Path("contracts/stage_01_foundation.json")
    if not p.exists():
        pytest.skip("Stage 01 contract not yet written")
    contract = json.loads(p.read_text())
    failed = [k for k, v in contract["acceptance_criteria"].items() if not v]
    assert not failed, f"Stage 01 had failing criteria: {failed}"


# ── T01: LLM integration contract ───────────────────────────────────────────

@requires_langchain
def test_shape_agent_accepts_llm_config():
    """SHAPEAgent init must accept all standard LLM config keys without error."""
    from shape.agent import SHAPEAgent
    with mock.patch("shape.agent.SHAPEAgent._setup_llm"), \
         mock.patch("shape.agent.SHAPEAgent._setup_tools", return_value=None), \
         mock.patch("shape.agent.SHAPEAgent._setup_executor"):
        agent = SHAPEAgent({
            "model": "codellama",
            "ollama_url": "http://localhost:11434",
            "temperature": 0.2,
            "context_window": 4096,
            "feedback_path": "/tmp/test_fb_02.jsonl",
        })
    assert agent is not None


@requires_langchain
def test_system_prompt_is_non_empty():
    from shape.agent import SYSTEM_PROMPT
    assert isinstance(SYSTEM_PROMPT, str) and len(SYSTEM_PROMPT) > 20


# ── T02: ReAct reasoning contract ───────────────────────────────────────────

@requires_langchain
def test_run_method_blocks_harmful_input():
    """run() must return a blocked message for harmful input without calling LLM."""
    from shape.agent import SHAPEAgent
    with mock.patch("shape.agent.SHAPEAgent._setup_llm"), \
         mock.patch("shape.agent.SHAPEAgent._setup_tools", return_value=None), \
         mock.patch("shape.agent.SHAPEAgent._setup_executor"):
        agent = SHAPEAgent({"feedback_path": "/tmp/test_fb_02.jsonl"})
    result = agent.run("rm -rf /")
    assert "[SHAPE]" in result
    assert "cannot" in result.lower() or "blocked" in result.lower() or "prohibited" in result.lower()


@requires_langchain
def test_run_method_calls_executor_for_safe_input():
    """run() must invoke the executor when input passes safety screen."""
    from shape.agent import SHAPEAgent
    with mock.patch("shape.agent.SHAPEAgent._setup_llm"), \
         mock.patch("shape.agent.SHAPEAgent._setup_tools", return_value=None), \
         mock.patch("shape.agent.SHAPEAgent._setup_executor"):
        agent = SHAPEAgent({"feedback_path": "/tmp/test_fb_02.jsonl"})

    fake_msg = mock.MagicMock()
    fake_msg.content = "def fib(n): return n if n <= 1 else fib(n-1)+fib(n-2)"
    agent.executor = mock.MagicMock()
    agent.executor.invoke.return_value = {"messages": [fake_msg]}

    result = agent.run("Write a Fibonacci function")
    assert agent.executor.invoke.called
    assert "fib" in result


# ── T03: Memory interface contract ──────────────────────────────────────────

@requires_langchain
def test_memory_window_applied():
    """run() must respect the memory_window config — history must be bounded."""
    from shape.agent import SHAPEAgent
    with mock.patch("shape.agent.SHAPEAgent._setup_llm"), \
         mock.patch("shape.agent.SHAPEAgent._setup_tools", return_value=None), \
         mock.patch("shape.agent.SHAPEAgent._setup_executor"):
        agent = SHAPEAgent({"memory_window": 2, "feedback_path": "/tmp/test_fb_02.jsonl"})

    fake_msg = mock.MagicMock()
    fake_msg.content = "ok"
    agent.executor = mock.MagicMock()
    agent.executor.invoke.return_value = {"messages": [fake_msg]}

    # Inject 10 turns of history
    for i in range(10):
        agent._chat_history.add_user_message(f"question {i}")
        agent._chat_history.add_ai_message(f"answer {i}")

    agent.run("new question")
    call_args = agent.executor.invoke.call_args[0][0]
    messages = call_args["messages"]
    # SystemMessage + ≤4 history messages (2 window × 2) + 1 HumanMessage
    assert len(messages) <= 7, f"Memory window not respected: {len(messages)} messages sent"


@requires_langchain
def test_reset_session_clears_history():
    from shape.agent import SHAPEAgent
    with mock.patch("shape.agent.SHAPEAgent._setup_llm"), \
         mock.patch("shape.agent.SHAPEAgent._setup_tools", return_value=None), \
         mock.patch("shape.agent.SHAPEAgent._setup_executor"):
        agent = SHAPEAgent({"feedback_path": "/tmp/test_fb_02.jsonl"})
    agent._chat_history.add_user_message("hello")
    agent.reset_session()
    assert len(agent._chat_history.messages) == 0


# ── T04: Tool execution contract ────────────────────────────────────────────

@requires_langchain
def test_collect_feedback_validates_score_range():
    from shape.agent import SHAPEAgent
    with mock.patch("shape.agent.SHAPEAgent._setup_llm"), \
         mock.patch("shape.agent.SHAPEAgent._setup_tools", return_value=None), \
         mock.patch("shape.agent.SHAPEAgent._setup_executor"):
        agent = SHAPEAgent({"feedback_path": "/tmp/test_fb_02.jsonl"})
    with pytest.raises(ValueError):
        agent.collect_feedback("q", "a", score=6)
    with pytest.raises(ValueError):
        agent.collect_feedback("q", "a", score=0)
