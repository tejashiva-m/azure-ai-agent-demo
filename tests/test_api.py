"""API tests — use FastAPI's TestClient, no server needed."""
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    resp = client.get("/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert body["documents"] == 7
    assert body["tools"] == 2
    assert "hash-embedding" in body["retrieval"]


def test_ask_returns_passages_and_extractive_answer():
    resp = client.post("/ask", json={"question": "How do I connect to the VPN?"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["question"] == "How do I connect to the VPN?"
    assert len(body["passages"]) == 3
    assert all("score" in p and "text" in p for p in body["passages"])
    # Extractive answer: the top passage text, verbatim.
    assert body["answer"] == body["passages"][0]["text"]
    assert "VPN" in body["answer"]


def test_ask_top_k_respected():
    resp = client.post("/ask", json={"question": "password", "top_k": 1})
    assert resp.status_code == 200
    assert len(resp.json()["passages"]) == 1


def test_ask_rejects_empty_question():
    resp = client.post("/ask", json={"question": ""})
    assert resp.status_code == 422


def test_tools_lists_both_tools():
    resp = client.get("/tools")
    assert resp.status_code == 200
    names = [t["name"] for t in resp.json()]
    assert names == ["knowledge_search", "calculator"]


def test_agent_run_returns_trace_with_tool_call():
    resp = client.post(
        "/agent/run", json={"question": "How do I submit expenses?"}
    )
    assert resp.status_code == 200
    body = resp.json()
    steps = body["steps"]
    assert steps[0]["step"] == "plan"
    tool_steps = [s for s in steps if s["step"] == "tool_call"]
    assert any(s["tool"] == "knowledge_search" for s in tool_steps)
    assert steps[-1]["step"] == "compose"
    assert "expense" in body["answer"].lower()
    assert body["sources"]
