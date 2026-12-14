"""Enterprise AI agent demo — FastAPI service.

Demo only: hash-based embeddings, in-memory vector store, extractive
answers, no LLM calls, no Azure AI service calls, no API keys.

Endpoints:
- GET  /health     liveness probe + document/tool counts
- POST /ask        RAG Q&A over the knowledge base
- POST /agent/run  multi-step agent run with a visible step trace
- GET  /tools      list the agent's tools
"""
import json
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI

from .agent import run_agent
from .models import (
    AgentRunRequest,
    AgentRunResponse,
    AskRequest,
    AskResponse,
    HealthResponse,
    ToolInfo,
)
from .tools import TOOLS
from .vector_store import store

KB_PATH = Path(__file__).parent / "knowledge_base.json"

@asynccontextmanager
async def lifespan(_app: FastAPI):
    load_knowledge_base()
    yield


app = FastAPI(
    title="Azure AI Agent Demo",
    description=(
        "Multi-step enterprise AI agent demo: RAG retrieval plus a "
        "calculator tool, with a visible step trace. Hash-based demo "
        "embeddings, in-memory store, extractive answers — no LLM calls, "
        "no Azure AI services, no API keys."
    ),
    version="0.1.0",
    lifespan=lifespan,
)


def load_knowledge_base() -> int:
    """Load knowledge base passages into the vector store (once)."""
    if store.count() > 0:
        return store.count()
    with KB_PATH.open() as f:
        data = json.load(f)
    for item in data["passages"]:
        store.add(item["text"])
    return store.count()


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    load_knowledge_base()
    return HealthResponse(
        status="ok",
        documents=store.count(),
        tools=len(TOOLS),
        retrieval="hash-embedding demo (no external model)",
    )


@app.post("/ask", response_model=AskResponse)
def ask(request: AskRequest) -> AskResponse:
    load_knowledge_base()
    passages = store.search(request.question, top_k=request.top_k)
    if passages:
        answer = passages[0]["text"]
    else:
        answer = "No relevant passage was found in the knowledge base."
    return AskResponse(
        question=request.question,
        answer=answer,
        passages=passages,
    )


@app.post("/agent/run", response_model=AgentRunResponse)
def agent_run(request: AgentRunRequest) -> AgentRunResponse:
    load_knowledge_base()
    result = run_agent(request.question)
    return AgentRunResponse(**result)


@app.get("/tools", response_model=list[ToolInfo])
def list_tools() -> list[ToolInfo]:
    return [ToolInfo(**tool) for tool in TOOLS]
