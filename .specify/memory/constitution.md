<!--
  SYNC IMPACT REPORT
  ==================
  Version change: 0.0.0 (template) → 1.0.0 (initial ratification)
  Bump rationale: MAJOR — first ratification of project constitution

  Modified principles: N/A (all new)
  Added sections:
    - Core Principles (6 principles): Stateless Design, MCP-First,
      Separation of Concerns, Async-Only I/O, Test-Driven Quality,
      Zero Hardcoded Credentials
    - Technology Stack & Constraints
    - Development Workflow & Quality Gates
    - Governance

  Removed sections: None

  Templates requiring updates:
    - .specify/templates/plan-template.md — ✅ Compatible (Constitution
      Check section already references constitution file generically)
    - .specify/templates/spec-template.md — ✅ Compatible (no
      constitution-specific references to update)
    - .specify/templates/tasks-template.md — ✅ Compatible (phase
      structure aligns with principles; no changes needed)

  Follow-up TODOs: None
-->
# Todo AI Chatbot Constitution

## Core Principles

### I. Stateless Design (NON-NEGOTIABLE)

- The server MUST maintain NO state between requests.
- All conversation history MUST be stored in the database.
- Each HTTP request MUST be completely independent and
  self-contained; the server MUST reconstruct context from the
  database on every request.
- The system MUST survive server restarts without data loss.
- Rationale: Enables horizontal scalability and resilience; any
  server instance can handle any request.

### II. MCP-First Approach

- All task operations (add, list, complete, delete, update) MUST be
  exposed as MCP (Model Context Protocol) tools.
- The AI agent MUST communicate with the task system only through
  MCP tools — no direct database access from agent logic.
- Every MCP tool MUST be stateless and database-backed.
- Rationale: Standardized tool protocol enables agent
  interoperability, testability, and a clear contract between AI
  logic and data operations.

### III. Separation of Concerns

- The system MUST be organized into five distinct layers:
  - **Frontend**: Pure UI layer (OpenAI ChatKit + Next.js)
  - **Backend**: API layer (FastAPI)
  - **Agent**: Logic layer (OpenAI Agents SDK)
  - **MCP**: Tool layer (Official MCP SDK)
  - **Database**: State layer (Neon PostgreSQL)
- Each layer MUST have a single responsibility and MUST NOT
  bypass adjacent layers.
- Rationale: Clear boundaries reduce coupling, simplify testing,
  and allow independent evolution of each layer.

### IV. Async-Only I/O (NON-NEGOTIABLE)

- All I/O operations MUST use async/await — no synchronous
  blocking operations anywhere in the backend.
- Database queries, HTTP calls, and agent invocations MUST all
  be asynchronous.
- Rationale: Prevents thread starvation under concurrent load and
  aligns with FastAPI's async-native design.

### V. Test-Driven Quality

- Unit test coverage MUST exceed 90% for MCP tools and database
  operations.
- Integration tests MUST cover the end-to-end chat flow and
  verify stateless behavior.
- All MCP tools MUST have dedicated test cases covering success
  paths, error paths, and ownership validation.
- Frontend components MUST have component-level tests.
- Rationale: High coverage ensures confidence during rapid
  hackathon iteration and prevents regressions.

### VI. Zero Hardcoded Credentials

- Secrets and configuration values MUST be loaded from environment
  variables — never committed to source control.
- A `.env.example` file MUST document all required variables
  without real values.
- API keys, database URLs, and auth secrets MUST never appear in
  code, logs, or error messages.
- Rationale: Prevents credential leaks and enables secure
  multi-environment deployment.

## Technology Stack & Constraints

### Mandated Stack

| Layer     | Technology                                |
|-----------|-------------------------------------------|
| Backend   | Python 3.11+, FastAPI, SQLModel, Alembic  |
| AI SDK    | OpenAI Agents SDK                         |
| MCP       | Official MCP SDK                          |
| Database  | Neon Serverless PostgreSQL                |
| Auth      | Better Auth                               |
| Frontend  | Next.js 14+, TypeScript 5+, React 18+    |
| UI Kit    | OpenAI ChatKit                            |
| Styling   | Tailwind CSS                              |
| Testing   | pytest (backend), Jest + RTL (frontend)   |

### Hard Constraints

- All code MUST be generated via Claude Code Agent — no manual
  coding.
- All Python functions MUST have type hints.
- All frontend code MUST be TypeScript (no `any` escape hatches
  without justification).
- Dependency injection MUST be used for services and database
  sessions.
- Database operations MUST use proper transactions.
- Input MUST be validated on all API endpoints.
- Comprehensive structured logging MUST be present for all
  significant operations.

## Development Workflow & Quality Gates

### Agentic Dev Stack Workflow

1. **Specification** (`/sp.specify`): Define feature requirements,
   user stories, acceptance criteria.
2. **Planning** (`/sp.plan`): Produce architecture, data model,
   API contracts, and research artifacts.
3. **Task Breakdown** (`/sp.tasks`): Generate dependency-ordered,
   testable tasks grouped by user story.
4. **Implementation** (`/sp.implement`): Execute tasks via
   sub-agents (Backend Agent + Frontend Agent).

### Sub-Agent Structure

- **Backend Agent** (`/backend`): FastAPI, MCP server, database
  models, agent service, auth middleware, tests.
- **Frontend Agent** (`/frontend`): ChatKit UI, API client, auth
  integration, error/loading states, responsive design.
- Agents coordinate via shared API contracts in `specs/api-spec.md`.

### Quality Gates

- All MCP tools functional and independently tested before agent
  integration.
- Chat endpoint MUST pass stateless verification (no server-side
  state between requests).
- API response time MUST be under 2 seconds (p95).
- All tests MUST pass before merge to `main`.
- Documentation (README, API docs, MCP tools docs) MUST be
  complete before deployment.

### Version Control

- Branch strategy: `main` (production), `develop`, `feature/*`.
- Commit convention: `type(scope): subject` where type is one of
  feat, fix, docs, test, refactor, chore.

## Governance

- This constitution supersedes all other development practices
  for the Todo AI Chatbot project.
- Amendments MUST be documented with rationale, approved by the
  project lead, and propagated to dependent templates.
- All code reviews and PRs MUST verify compliance with these
  principles.
- Complexity beyond what is specified here MUST be justified
  in an Architecture Decision Record (ADR).
- Constitution versioning follows SemVer: MAJOR for principle
  removals/redefinitions, MINOR for new principles or material
  expansions, PATCH for clarifications and wording fixes.
- See `.claude/agents/backend-agent.md` and
  `.claude/agents/frontend-agent.md` for agent-specific runtime
  guidance.

**Version**: 1.0.0 | **Ratified**: 2026-02-06 | **Last Amended**: 2026-02-06
