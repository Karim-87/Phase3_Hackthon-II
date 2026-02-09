# Implementation Plan: Todo AI Chatbot

**Branch**: `001-todo-ai-chatbot` | **Date**: 2026-02-06 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/001-todo-ai-chatbot/spec.md`

## Summary

Build a production-ready AI-powered chatbot that manages todos
through natural language using MCP server architecture. The
system is fully stateless with all state persisted to Neon
PostgreSQL, enabling horizontal scalability. Five MCP tools
(add, list, complete, delete, update) are orchestrated by the
OpenAI Agents SDK, exposed via a single FastAPI chat endpoint,
and consumed by an OpenAI ChatKit frontend.

## Technical Context

**Language/Version**: Python 3.11+ (backend), TypeScript 5+ (frontend)
**Primary Dependencies**: FastAPI, OpenAI Agents SDK, Official MCP SDK, SQLModel, Next.js 14+, OpenAI ChatKit
**Storage**: Neon Serverless PostgreSQL via asyncpg + SQLModel
**Testing**: pytest + pytest-asyncio (backend), Jest + React Testing Library (frontend)
**Target Platform**: Web application (backend API + SPA frontend)
**Project Type**: web (backend + frontend)
**Performance Goals**: <2s p95 chat response, <500ms per MCP tool, <100ms DB queries
**Constraints**: Fully stateless backend, async-only I/O, zero hardcoded credentials
**Scale/Scope**: 1000+ concurrent users, 5 MCP tools, 3 DB tables, 1 API endpoint

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| # | Principle | Status | Evidence |
|---|-----------|--------|----------|
| I | Stateless Design | PASS | Each request fetches history from DB, processes, stores result, forgets. No in-memory state. |
| II | MCP-First Approach | PASS | All 5 task operations exposed as MCP tools. Agent uses only MCP tools for task ops. |
| III | Separation of Concerns | PASS | 5 layers: Frontend (ChatKit+Next.js), Backend (FastAPI), Agent (Agents SDK), MCP (MCP SDK), Database (Neon PG). |
| IV | Async-Only I/O | PASS | asyncpg driver, async FastAPI handlers, async MCP tools, async agent invocation. |
| V | Test-Driven Quality | PASS | >90% coverage target. Unit tests per MCP tool. Integration tests for chat flow. Frontend component tests. |
| VI | Zero Hardcoded Credentials | PASS | All secrets via .env. .env.example documents required vars. |

**Gate result**: ALL PASS. Proceeding to Phase 0.

## Project Structure

### Documentation (this feature)

```text
specs/001-todo-ai-chatbot/
├── plan.md              # This file
├── spec.md              # Feature specification
├── research.md          # Phase 0 research output
├── data-model.md        # Phase 1 data model
├── quickstart.md        # Phase 1 quickstart guide
├── contracts/
│   ├── chat-api.yaml    # OpenAPI 3.1 contract
│   └── mcp-tools.yaml   # MCP tools contract
└── checklists/
    └── requirements.md  # Spec quality checklist
```

### Source Code (repository root)

```text
backend/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application entry
│   ├── config.py            # Environment config (Pydantic Settings)
│   ├── api/
│   │   ├── __init__.py
│   │   ├── dependencies.py  # DI providers (db session, agent service)
│   │   └── routes/
│   │       ├── __init__.py
│   │       └── chat.py      # POST /api/{user_id}/chat
│   ├── models/
│   │   ├── __init__.py
│   │   ├── task.py          # Task SQLModel
│   │   ├── conversation.py  # Conversation SQLModel
│   │   └── message.py       # Message SQLModel
│   ├── db/
│   │   ├── __init__.py
│   │   ├── database.py      # Async engine + pool config
│   │   └── session.py       # AsyncSession factory + get_db
│   ├── mcp/
│   │   ├── __init__.py
│   │   ├── server.py        # MCP server init + tool registration
│   │   ├── schemas.py       # Pydantic schemas for tool I/O
│   │   └── tools/
│   │       ├── __init__.py
│   │       └── tasks.py     # 5 MCP tool implementations
│   ├── services/
│   │   ├── __init__.py
│   │   ├── agent_service.py # OpenAI Agents SDK integration
│   │   └── conversation_service.py  # Conversation CRUD
│   └── middleware/
│       ├── __init__.py
│       └── auth.py          # Better Auth JWT validation
├── tests/
│   ├── __init__.py
│   ├── conftest.py          # Fixtures (test DB, mock agent)
│   ├── test_mcp_tools.py    # Unit tests for all 5 tools
│   ├── test_models.py       # Model validation tests
│   ├── test_agent_service.py
│   ├── test_conversation_service.py
│   ├── test_chat_flow.py    # Integration: end-to-end chat
│   └── test_stateless.py    # Stateless verification
├── alembic/
│   ├── alembic.ini
│   ├── env.py
│   └── versions/
├── requirements.txt
├── .env.example
└── README.md

frontend/
├── pages/
│   ├── _app.tsx
│   ├── _document.tsx
│   ├── index.tsx            # Main chat page
│   └── login.tsx            # Login page
├── components/
│   ├── Chat.tsx             # Main chat container
│   ├── MessageList.tsx      # Scrollable message list
│   ├── MessageInput.tsx     # Text input + send button
│   ├── Message.tsx          # Single message bubble
│   ├── ToolCallDisplay.tsx  # Tool call badge/accordion
│   ├── LoadingIndicator.tsx # Typing dots animation
│   ├── ErrorMessage.tsx     # Error banner with retry
│   ├── Header.tsx           # App header with user info
│   └── LoginScreen.tsx      # Login form
├── lib/
│   ├── api.ts               # API client (fetch wrapper)
│   ├── chatkit.ts           # ChatKit configuration
│   ├── auth.ts              # useAuth hook + token management
│   └── types.ts             # TypeScript interfaces
├── styles/
│   └── globals.css          # Tailwind imports + custom
├── __tests__/
│   ├── Chat.test.tsx
│   ├── MessageInput.test.tsx
│   └── api.test.ts
├── package.json
├── tsconfig.json
├── tailwind.config.js
├── next.config.js
├── .env.example
└── README.md
```

**Structure Decision**: Web application (Option 2) selected.
Backend and frontend are separate projects in `/backend` and
`/frontend` directories. This aligns with the constitution's
separation of concerns and enables independent deployment
(backend to Railway/Render, frontend to Vercel).

## Complexity Tracking

No constitution violations to justify. The design stays within
all six principles.
