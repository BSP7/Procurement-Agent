<div align="center">

# 🤖 Agentic AI Procurement Platform

**Multi-agent AI system that automates enterprise procurement — from requirement to purchase order — using LangGraph orchestration, policy-driven approvals, and real-time human-in-the-loop control.**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![LangGraph](https://img.shields.io/badge/LangGraph-orchestration-1C3C3C)](https://www.langchain.com/langgraph)
[![React](https://img.shields.io/badge/React-Vite-61DAFB?logo=react&logoColor=black)](https://react.dev/)
[![Status](https://img.shields.io/badge/status-active%20development-orange)](#-project-status)

[Architecture](#-architecture) • [Agents](#-the-agent-system) • [Workflow](#-end-to-end-workflow) • [Getting Started](#-getting-started) • [Status](#-project-status)

</div>

---

## 📖 Overview

Traditional procurement is manual: requesters write specs by hand, buyers search vendors one at a time, negotiation happens over email, and approvals crawl through static routing chains. This platform replaces that with a team of specialized **AI agents**, each owning one stage of the procurement lifecycle, coordinated by a **LangGraph orchestrator** with policy and risk engines deciding when a human needs to step in.

**Design principles:** Clean Architecture · Domain-Driven Design · SOLID · Repository Pattern · Dependency Injection · Event-Driven Architecture

---

## 🏗️ Architecture

```mermaid
flowchart TB
    subgraph API["API Layer"]
        A[FastAPI Routers · Auth · SSE]
    end
    subgraph SVC["Service Layer"]
        B[app/services/* — business logic & orchestration]
    end
    subgraph DOM["Domain Layer"]
        C[LangGraph Agents · Policy / Risk / Decision Engines]
    end
    subgraph REPO["Repository Layer"]
        D[app/repositories/* — abstracts SQLAlchemy]
    end
    subgraph INFRA["Infrastructure Layer"]
        E[PostgreSQL · Redis · EventBus · LLM Providers · ERP Connectors]
    end

    A --> B --> C --> D --> E
```

| Component | Purpose |
|---|---|
| **`InfrastructureFactory`** | Central registry resolving pluggable providers (LLM, ERP, cache, event bus) by config key at runtime — not static imports |
| **`ProviderRegistry`** | Concrete implementations behind interfaces (e.g. `SAPConnector` / `OracleConnector` behind a common `ERPConnector`) |
| **`EventBus`** | Publishes lifecycle events (`workflow_started`, `agent_completed`, `policy_violation`, …) consumed by SSE, notifications, and analytics |

---

## 🧠 The Agent System

Built on **LangGraph's `StateGraph`** — each agent is a node, edges route conditionally based on state (e.g. policy result), and execution snapshots enable pause/resume for human approval.

| Agent | Input | Output | Role |
|---|---|---|---|
| 🗺️ **Planner** | Raw request | Execution blueprint | Plans the workflow for this specific request |
| 📋 **Requirement** | Raw request text | Structured spec | Extracts category, quantity, priority |
| 🏢 **Vendor** | Requirements | Ranked vendor list | Discovers & ranks candidate suppliers |
| 💬 **Negotiation** | Vendor list + budget | Negotiated price | Optimizes pricing, computes savings |
| 📄 **Purchase Order** | Approved deal | Generated PO | Finalizes and issues the purchase order |
| 🔍 **Reflection** | Failed step | Diagnosis + strategy | Diagnoses failures for self-recovery |
| 🔁 **Retry Manager** | Failed operation | Retried result | Executes bounded retries with backoff |
| 🧭 **Supervisor** | Graph state | Routing decision | Oversees orchestration between agents |

**Supporting engines:** Policy Engine (compliance thresholds) · Risk Engine (vendor/transaction scoring) · Decision Engine (combines policy + risk) · Governance Engine (multi-level approval, SLA/escalation) · Memory Service (historical vendor/pricing context)

---

## 🔄 End-to-End Workflow

```mermaid
sequenceDiagram
    participant U as User
    participant P as Planner
    participant R as Requirement
    participant V as Vendor
    participant PL as Policy Engine
    participant N as Negotiation
    participant H as Human Approver
    participant PO as Purchase Order
    participant ERP as ERP System

    U->>P: Submit procurement request
    P->>R: Execution plan
    R->>V: Structured requirements
    V->>PL: Ranked vendors
    alt Over budget threshold
        PL->>H: Pause — approval required
        H-->>PL: Approved
    else Within policy
        PL->>N: Proceed
    end
    PL->>N: Continue to negotiation
    N->>PO: Negotiated price
    PO->>ERP: Sync purchase order
    PO-->>U: Workflow completed (live via SSE)
```

**Example:** *"25 Dell Latitude 7440 laptops, IT dept, $45,000 budget"* → Planner builds the plan → Requirement Agent extracts specs → Vendor Agent ranks suppliers → Policy Engine checks the budget (pauses for approval only if over threshold) → Negotiation Agent settles on a price → PO Agent issues the purchase order → event log, metrics, and notifications recorded → status `Completed`.

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| **Backend** | Python 3.11+, FastAPI, LangGraph, LangChain, SQLAlchemy, Alembic |
| **Database** | PostgreSQL 15 (production) · SQLite (local dev default) · pgvector (RAG) |
| **Cache / Events** | Redis 7 (in-memory fallback providers behind the same interfaces) |
| **Auth** | JWT (`python-jose`) + RBAC |
| **Realtime** | Server-Sent Events (SSE) |
| **Frontend** | React + Vite + TypeScript, Zustand |
| **LLM Layer** | Provider-agnostic `LLMGateway` (OpenAI by default) |
| **Observability** | OpenTelemetry |
| **Deployment** | Docker Compose, Kubernetes manifests (`backend/k8s`) |

---

## 🚀 Getting Started

### Quickest path — Docker Compose
```bash
docker-compose up -d --build
```
- Frontend → `http://localhost:5173`
- Backend API docs → `http://localhost:8000/docs`

### Manual setup

**Backend**
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```

**Frontend**
```bash
cd frontend
npm install
npm run dev
```

**Health checks** (under `/api/v1`):
```
GET /api/v1/readiness
GET /api/v1/liveness
GET /api/v1/health      # requires authentication
```

---

## 📁 Project Structure

```
├── backend/
│   ├── app/
│   │   ├── agents/            # Planner, Requirement, Vendor, Negotiation, PO, Reflection, Supervisor
│   │   ├── orchestrator/      # LangGraph StateGraph construction + retry
│   │   ├── services/          # intelligence, governance, tenant, security, billing, etc.
│   │   ├── repositories/      # data access layer
│   │   ├── infrastructure/    # DB, cache, events, auth, LLM providers, monitoring
│   │   ├── rag/                # retrieval-augmented generation
│   │   ├── integrations/       # SAP, Oracle, ServiceNow, Slack, etc.
│   │   └── api/                 # FastAPI routers
│   ├── alembic/                  # DB migrations
│   ├── tests/                     # unit, api, performance
│   └── main.py                     # app entrypoint
├── frontend/
│   └── src/
│       ├── components/              # TraceViewer, GovernanceDashboard, Analytics, etc.
│       ├── hooks/                    # SSE, data hooks
│       ├── pages/                     # top-level routes
│       └── api/                        # API client layer
├── docker-compose.yml
└── README.md
```

---

## 📊 Project Status

This project is under **active development and stabilization**. Rather than assert completeness, the table below reflects what has actually been run and verified — updated as work progresses.

| Component | Status |
|---|---|
| Backend boots & serves requests | ✅ Verified |
| Multi-agent orchestration (LangGraph) | ✅ Verified |
| Core unit test suite | 🟡 In progress |
| Authentication endpoint | 🚧 Planned |
| Frontend production build | 🚧 In progress |
| RAG retrieval (pgvector) | 🚧 In progress |
| SSE authentication | 🚧 In progress |

See `baseline_test_report.md` and the commit history (`git log`) for a detailed, dated record of verified fixes.

---

## 🤝 Contributing

Issues and PRs are welcome. If you're picking up an open item, check the commit history for context — each fix in this repo is committed individually with its root cause, fix, and verification evidence documented in the commit message.

## 📄 License

[MIT](LICENSE) © 2026 Pavan Kumar B S
