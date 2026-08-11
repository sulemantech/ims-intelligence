# IMS Intelligence

**Agentic AI for Integrated Management Systems (IMS)**

Knowledge • Retrieval • Reasoning • Tools • Human Approval • Audit

> GitHub repository name: **compliance-intelligence** — chosen to describe
> the capability broadly rather than tie the codebase to one client's brand.
> The product/solution itself is **IMS Intelligence**: the AI reasoning and
> automation layer for an Integrated Management System covering quality,
> health & safety, environmental compliance, projects, assets, suppliers,
> and field operations.

## What this is

IMS Intelligence is a production-oriented agentic AI system, not a
document chatbot. It combines:

- **Hybrid RAG** over policies, procedures, and standards guidance (semantic
  search + BM25 + reciprocal rank fusion + cross-encoder reranking)
- **Structured operational data** (clients, projects, employees, training,
  risks, incidents, corrective actions, assets, suppliers, documents, audits,
  field reports) served through a mock FastAPI "FocusIMS" API — the LLM never
  touches the database directly, only controlled tools
- **Multi-step agent reasoning** (LangGraph) that plans, retrieves, correlates
  evidence across systems, and identifies gaps a human would otherwise have
  to piece together manually
- **Human-in-the-loop approval** before any consequential write action
- **Full audit trails** for every AI decision, tool call, and action taken

The flagship capability is an **AI ISO / Compliance Readiness Agent**: ask
"How ready are we for our ISO 9001 audit?" and the agent retrieves domain
knowledge, queries live operational data, collects evidence, ranks gaps,
proposes corrective actions, and asks for approval before creating anything.

### Why not "just RAG"

```
Simple RAG                          IMS Intelligence
-----------                         -----------------
Question                            Question
  |                                   |
Search documents                    Determine what info is required
  |                                   |
Retrieve chunks                     Search knowledge base + query structured data
  |                                   |
LLM                                  Call tools, correlate findings
  |                                   |
Answer                              Reason -> identify problems -> recommend
                                       |
                                     Request human approval -> execute action
```

## Architecture

```
                     User
                       |
                       v
                API Gateway
                       |
                       v
              Agent Orchestrator
                       |
        +--------------+--------------+
        v              v              v
    Planner        Retriever        Tools
        |              |              |
        |              v              v
        |         Knowledge        Mock IMS API
        |            Base         (PostgreSQL)
        |
        v
    Reasoning
        |
        v
    Validation
        |
        v
   Human Approval
        |
        v
    Action Tool
```

## Tech stack

| Layer            | Choice                                              |
|-------------------|------------------------------------------------------|
| Backend            | Python, FastAPI                                     |
| Database           | PostgreSQL                                          |
| Vector search       | pgvector or Qdrant                                   |
| Retrieval           | Hybrid: embeddings + BM25 + RRF + cross-encoder rerank |
| LLM (local dev)     | Ollama                                              |
| Agent orchestration | LangGraph                                           |
| Frontend            | React + TypeScript                                  |
| Auth                | JWT / OAuth2                                        |
| Containers          | Docker + Docker Compose                             |
| Observability       | OpenTelemetry + Grafana/Prometheus                  |

## Repository layout

```
backend/    Mock FocusIMS API (FastAPI) + agent orchestrator (LangGraph)
frontend/   React + TypeScript UI
data/       Synthetic company data, generation scripts, source documents
eval/       Evaluation datasets and scoring (retrieval, findings, actions)
infra/      Docker Compose, environment configuration
docs/       Architecture notes, design decisions
```

## Project phases

1. Synthetic company data (PostgreSQL, relationships, deliberately injected problems)
2. Mock IMS API (FastAPI, CRUD, auth, permissions)
3. Knowledge base (ingestion, chunking, embeddings, hybrid retrieval, reranking, citations)
4. AI assistant (retrieve -> answer)
5. Agent (planner, tools, multi-step reasoning)
6. Compliance agent ("Assess my ISO readiness")
7. Human approval workflow (recommendation -> approval -> action)
8. Executive intelligence (daily business brief)
9. Field agent (voice/text/photo -> incident/action, with supervisor approval)
10. Real FocusIMS integration (swap out the mock API behind the same tool interface)

**MVP scope** is phases 1–7: an ISO Readiness Agent that reasons over one
synthetic company, produces evidence-backed gap findings, and creates actions
only after human approval.

## Status

Early scaffolding. See [docs/architecture.md](docs/architecture.md) for
further design notes as they're written.

## License

MIT — see [LICENSE](LICENSE).
