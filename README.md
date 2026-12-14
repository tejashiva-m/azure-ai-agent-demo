# Azure AI Agent Demo

A working multi-step enterprise AI agent service in Python/FastAPI. It runs a
small agent — **plan → call tools → compose an answer** — over a small
enterprise knowledge base, with RAG retrieval. It demonstrates the agent
pattern from an AI Solutions Architect brief (Azure, Azure AI Foundry,
Copilot Studio context) **without calling any real Azure AI service**.

## What it does

- `POST /ask` — RAG Q&A: retrieves the most relevant knowledge base
  passages and returns an extractive answer from the top passage.
- `POST /agent/run` — runs the agent: returns a full step trace (plan, tool
  calls with inputs/outputs, final answer) and sources.
- `GET /tools` — lists the agent's tools: `knowledge_search` (RAG) and
  `calculator` (safe arithmetic, no `eval()` of arbitrary code).
- `GET /health` — liveness probe with document and tool counts.

The agent's rule-based planner always retrieves relevant passages first. If
the question contains an arithmetic expression, it also calls the calculator
tool, then composes the final answer from the top passage plus any tool
results.

## How this maps to the AI Solutions Architect role

This repo is a demonstration of the agent pattern behind the AI Solutions
Architect brief (Azure, Azure AI Foundry, Copilot Studio context). Each
mapping below is **pattern/demonstration only** — it shows the shape of the
work, not a live integration with the named service. The
[Honest demo limits](#honest-demo-limits--read-this-first) section directly
below applies to every row.

| JD requirement | Where the demo shows it | Honest note |
| --- | --- | --- |
| RAG with Azure AI Search pattern | `app/embeddings.py` + `app/vector_store.py` + `POST /ask` — embed, store, cosine search, rank, answer from the top passage | Hash-based demo embeddings and an in-memory store stand in for Azure AI Search; no Azure service is called |
| Conversational agents | `app/agent.py` — rule-based orchestrator: plan → call tools → compose, with a full step trace in `POST /agent/run` | The agent pattern (plan, tool calling, trace) is real; the "brain" is rules, not an LLM, and there is no Copilot Studio agent |
| Copilot Studio vs custom Azure-hosted agents | `docs/copilot-studio-vs-custom.md` — maps Copilot Studio topics, actions, connectors, and Dataverse to this demo's planner, tools, and knowledge base | Comparison note only; no Copilot Studio integration exists in this repo |
| Backend services and REST APIs | FastAPI endpoints in `app/main.py` (`/health`, `/ask`, `/agent/run`, `/tools`) with Pydantic schemas in `app/models.py` | Real working REST API — the one part of the demo that is production-shaped |
| Entra ID / Managed Identities / RBAC / Key Vault | `infra/main.bicep` provisions a Key Vault with RBAC authorization enabled and passes its name to the Web App; Application Insights wired in | Infrastructure as code only — no real identities, roles, or secrets are configured or claimed |
| Azure App Services / Functions hosting | `infra/main.bicep` (Linux App Service Plan + Web App) and the `Dockerfile` | Bicep is deployable as written; the demo runs on the Web App's Python runtime, no Functions code is included |
| CI/CD with Azure DevOps or GitHub Actions | `.github/workflows/deploy.yml` — pytest on every push/PR, deploy to Azure App Service on `main` | GitHub Actions workflow; the Azure DevOps equivalent would be the same two stages (test, then deploy) |
| Production monitoring and operational controls | Application Insights in `infra/main.bicep`; `/health` endpoint reports status, document, and tool counts | App Insights is provisioned, not yet emitting app telemetry; `/health` is a live liveness probe |
| Enterprise integration | `app/knowledge_base.json` — 7 enterprise-style documents (VPN, expenses, Azure runbook, onboarding, password policy, incident escalation, data access) | Realistic sample content, not a real enterprise system; integration with live systems would be a tool implementation in `app/tools.py` |

## Honest demo limits — read this first

- **Embeddings are a deterministic hash-based demo stub** (512-dim, pure
  Python, no numpy). They are not a real embedding model and not Azure
  OpenAI embeddings.
- **The vector store is in-memory.** Restart the app and the knowledge base
  reloads from `app/knowledge_base.json`; nothing persists.
- **Answers are extractive** — the top retrieved passage, verbatim. There is
  no generative LLM and no answer synthesis beyond joining the passage with
  a calculator result.
- **No live Copilot Studio or Azure AI Foundry integration.** No Copilot
  Studio, Foundry, Azure OpenAI, or Bedrock service is called anywhere.
  See `docs/copilot-studio-vs-custom.md` for an honest comparison of when
  Copilot Studio fits vs. a custom Azure-hosted agent.
- **No API keys, no external calls.** The app runs fully offline.
- **No benchmark numbers.** No latency, accuracy, or cost figures are
  claimed anywhere in this repo.

## Run it

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Or with Docker:

```bash
docker compose up --build
```

The API is at http://localhost:8000. Interactive docs at
http://localhost:8000/docs.

## Try it

```bash
# Health
curl localhost:8000/health

# RAG Q&A
curl -X POST localhost:8000/ask \
  -H 'Content-Type: application/json' \
  -d '{"question": "How do I connect to the VPN?"}'

# Agent run (retrieval + calculator in one trace)
curl -X POST localhost:8000/agent/run \
  -H 'Content-Type: application/json' \
  -d '{"question": "What is 120 * 4 + 15?"}'

# Tools
curl localhost:8000/tools
```

## Endpoints

| Method | Path | Description |
| --- | --- | --- |
| GET | `/health` | Liveness probe + document/tool counts |
| POST | `/ask` | RAG Q&A — `{question, top_k}` → passages + extractive answer |
| POST | `/agent/run` | Agent run — `{question}` → step trace, answer, sources |
| GET | `/tools` | List the agent's tools |

## Project structure

```
azure-ai-agent-demo/
├── app/
│   ├── main.py            # FastAPI app + endpoints
│   ├── models.py          # Pydantic schemas
│   ├── embeddings.py      # Deterministic hash-based demo embeddings
│   ├── vector_store.py    # In-memory vector store (cosine search)
│   ├── tools.py           # knowledge_search + safe calculator
│   ├── agent.py           # Rule-based planner, step trace
│   └── knowledge_base.json# 7 enterprise passages (VPN, expenses, Azure runbook, ...)
├── tests/
│   ├── test_api.py        # Endpoint tests (TestClient)
│   └── test_agent.py      # Agent + tool unit tests
├── infra/
│   ├── main.bicep         # App Service Plan + Web App, Key Vault, App Insights, Storage
│   └── parameters.json    # Deployment parameters (no secrets)
├── .github/workflows/deploy.yml  # CI (pytest) + CD to Azure App Service
├── docs/
│   └── copilot-studio-vs-custom.md
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
```

## Deploy

Infrastructure is in `infra/` (Bicep). The GitHub Actions workflow runs
pytest on every push/PR and deploys to Azure App Service on `main`, using
the `AZURE_WEBAPP_PUBLISH_PROFILE` secret and the `AZURE_WEBAPP_NAME`
variable — set both in the repo settings before the first deploy.

## Tests

```bash
python -m pytest tests/ -v
```
