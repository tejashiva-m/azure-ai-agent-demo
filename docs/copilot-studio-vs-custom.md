# Copilot Studio vs. custom Azure-hosted agents

An honest architecture note. This demo implements the *custom agent* side of
the comparison. It has **no Copilot Studio integration** — no Copilot Studio
topics, actions, connectors, or Dataverse calls exist anywhere in this repo.

## The same agent pattern, two homes

| Copilot Studio concept | What it does | Equivalent in this demo |
| --- | --- | --- |
| Topic | A conversational path the agent can follow | The planner step in `app/agent.py` (`plan` → tools → compose) |
| Action | A discrete capability the agent can invoke | A tool in `app/tools.py` (`knowledge_search`, `calculator`) |
| Connector | A way to reach an enterprise system or API | The tool's implementation — here, the in-memory vector store; in production, a REST API or database call |
| Knowledge source | Grounding content the agent answers from | `app/knowledge_base.json` + the vector store |
| Dataverse | Structured enterprise data the agent can read/write | The knowledge base plays this role in miniature — in production it would be a real Dataverse table or database |
| Authentication | Who the agent acts as | Demo has none; in production, Entra ID + Managed Identity, with Key Vault for secrets |

## When Copilot Studio fits

- The agent lives inside Microsoft 365 / Teams / SharePoint and must be governed
  there.
- Business users, not engineers, need to build and maintain the conversation.
- Speed matters more than control: a governed agent in days, not a custom build.
- The data it needs is already in Dataverse, SharePoint, or a supported connector.

## When a custom Azure-hosted agent fits

- Complex multi-step orchestration, custom retrieval (RAG), or custom models.
- Full control over the pipeline: prompts, tools, evaluation, observability.
- Integration with systems that have no Copilot Studio connector.
- The agent is part of a larger application with its own CI/CD and hosting —
  the pattern this demo shows (`app/agent.py` + `app/tools.py` + FastAPI).

## The honest takeaway

The architecture is the same in both: plan → call tools → compose from
evidence. What changes is who builds it, where it is governed, and how much
control you need. This demo proves the custom side end to end with zero
external services; a Copilot Studio agent for the same knowledge base would
reuse the same passages, the same tool list, and the same step trace shape.
