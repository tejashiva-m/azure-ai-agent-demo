"""Agent and tool unit tests."""
import pytest

from app.agent import run_agent
from app.embeddings import cosine_similarity, embed
from app.main import load_knowledge_base
from app.tools import calculator


@pytest.fixture(autouse=True, scope="module")
def _load_kb():
    load_knowledge_base()


def test_embeddings_deterministic():
    assert embed("hello world") == embed("hello world")
    assert cosine_similarity(embed("vpn"), embed("vpn")) == 1.0


def test_agent_trace_always_retrieves_first():
    result = run_agent("What is the password policy?")
    steps = result["steps"]
    assert steps[0]["step"] == "plan"
    assert steps[1]["step"] == "tool_call"
    assert steps[1]["tool"] == "knowledge_search"
    assert steps[-1]["step"] == "compose"
    assert "password" in result["answer"].lower()


def test_agent_calls_calculator_for_arithmetic():
    result = run_agent("What is 120 * 4 + 15?")
    calc_steps = [
        s for s in result["steps"]
        if s["step"] == "tool_call" and s["tool"] == "calculator"
    ]
    assert len(calc_steps) == 1
    assert calc_steps[0]["output"]["result"] == 495.0
    assert "495.0" in result["answer"]


def test_agent_skips_calculator_without_arithmetic():
    result = run_agent("How do I reset my password?")
    calc_steps = [
        s for s in result["steps"]
        if s["step"] == "tool_call" and s["tool"] == "calculator"
    ]
    assert calc_steps == []


def test_calculator_safe_against_code_injection():
    out = calculator("__import__('os').system('echo hacked')")
    assert "error" in out
    out = calculator("[x for x in range(3)]")
    assert "error" in out
    out = calculator("1/0")
    assert "error" in out


def test_calculator_basic_arithmetic():
    assert calculator("2 + 3 * 4")["result"] == 14.0
    assert calculator("(10 - 4) / 2")["result"] == 3.0
