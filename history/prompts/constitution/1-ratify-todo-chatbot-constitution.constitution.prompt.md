---
id: 1
title: Ratify Todo Chatbot Constitution
stage: constitution
date: 2026-02-06
surface: agent
model: claude-opus-4-6
feature: none
branch: master
user: user
command: /sp.constitution
labels: ["constitution", "governance", "project-setup"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - .specify/memory/constitution.md
tests:
---

## Prompt

# Project Constitution: Todo AI Chatbot
## Hackathon Phase III - Agentic Development Stack

---

## Project Overview

**Project Name**: Todo AI Chatbot
**Version**: 1.0.0
**Development Approach**: Agentic Dev Stack (Spec → Plan → Tasks → Implement)
**Development Tool**: Claude Code Agent with SpecKit Plus
**Hackathon Phase**: III

---

## Project Mission

Build a production-ready AI-powered chatbot that manages todos through natural language using MCP (Model Context Protocol) server architecture. The system must be completely stateless with all state persisted to database, enabling horizontal scalability and resilience.

---

## Core Architecture Principles

### 1. Stateless Design
- Server maintains NO state between requests
- All conversation history stored in database
- Each request is completely independent
- Must survive server restarts without data loss

### 2. MCP-First Approach
- All task operations exposed as MCP tools
- Agent communicates only through MCP tools
- Tools are stateless and database-backed

### 3. Separation of Concerns
- Frontend: Pure UI layer (OpenAI ChatKit)
- Backend: API layer (FastAPI)
- Agent: Logic layer (OpenAI Agents SDK)
- MCP: Tool layer (Official MCP SDK)
- Database: State layer (Neon PostgreSQL)

---

## Technology Stack

### Backend
- **Framework**: Python FastAPI
- **AI SDK**: OpenAI Agents SDK
- **MCP**: Official MCP SDK
- **ORM**: SQLModel
- **Database**: Neon Serverless PostgreSQL
- **Auth**: Better Auth
- **Testing**: pytest

### Frontend
- **UI Framework**: OpenAI ChatKit
- **Runtime**: Next.js
- **Language**: TypeScript
- **API Client**: Fetch API
- **Auth**: Better Auth Client

---

## Sub-Agent Structure

### Backend Agent
**Responsibility**: Backend, MCP Server, Database, API, Agent Logic
**Configuration**: `/agents/backend-agent.md`
**Working Directory**: `/backend`
**Key Deliverables**:
- FastAPI application with chat endpoint
- MCP server with 5 tools (add, list, complete, delete, update)
- Database models and migrations
- OpenAI Agents SDK integration
- Authentication middleware
- Comprehensive tests

### Frontend Agent
**Responsibility**: ChatKit UI, API Integration, User Experience
**Configuration**: `/agents/frontend-agent.md`
**Working Directory**: `/frontend`
**Key Deliverables**:
- OpenAI ChatKit interface
- Chat component with message handling
- API client for backend communication
- Authentication integration
- Error handling and loading states

---

## Key Requirements

### Must Have Features
- Natural language task management
- Stateless architecture with database persistence
- 5 MCP tools (add, list, complete, delete, update)
- Conversation context maintenance
- OpenAI Agents SDK integration
- ChatKit-based UI
- Better Auth authentication
- Error handling and validation
- Comprehensive testing

### Database Models
1. **Task**: user_id, id, title, description, completed, created_at, updated_at
2. **Conversation**: user_id, id, created_at, updated_at
3. **Message**: user_id, id, conversation_id, role, content, created_at

### MCP Tools
1. `add_task(user_id, title, description?)` → {task_id, status, title}
2. `list_tasks(user_id, status?)` → [{id, title, completed, ...}]
3. `complete_task(user_id, task_id)` → {task_id, status, title}
4. `delete_task(user_id, task_id)` → {task_id, status, title}
5. `update_task(user_id, task_id, title?, description?)` → {task_id, status, title}

### API Endpoint
- **Route**: POST `/api/{user_id}/chat`
- **Request**: `{conversation_id?: int, message: string}`
- **Response**: `{conversation_id: int, response: string, tool_calls: array}`

---

## Quality Standards

### Code Quality
- Type hints for all Python functions
- TypeScript for all frontend code
- Proper error handling everywhere
- Comprehensive logging
- Input validation on all endpoints

### Testing
- Unit tests for all MCP tools (>90% coverage)
- Integration tests for chat flow
- API endpoint tests
- Database model tests
- Frontend component tests

---

## Constraints

### Hard Rules
- NO manual coding - all via Claude Code Agent
- NO stateful server design
- NO storing conversation in memory
- NO synchronous blocking operations
- NO hardcoded credentials

### Best Practices
- Use async/await for all I/O operations
- Use environment variables for configuration
- Use proper database transactions
- Use dependency injection
- Follow REST API conventions
- Use semantic versioning

---

## Success Criteria

### Functional
- All natural language commands work correctly
- Conversation persists across requests
- Server restarts don't lose state
- All MCP tools function properly
- Agent selects correct tools
- Error messages are helpful

### Non-Functional
- Response time < 2 seconds
- Horizontal scalability verified
- Database migrations work smoothly
- Authentication is secure
- API is well-documented
- Code is maintainable

### Hackathon Specific
- Agentic Dev Stack workflow demonstrated
- All iterations documented
- Working demo prepared
- Code generated via Claude Code (no manual coding)
- SpecKit Plus properly utilized

## Response snapshot

Created the Todo AI Chatbot project constitution v1.0.0 at `.specify/memory/constitution.md`. Derived 6 core principles from user input: (I) Stateless Design, (II) MCP-First Approach, (III) Separation of Concerns, (IV) Async-Only I/O, (V) Test-Driven Quality, (VI) Zero Hardcoded Credentials. Added Technology Stack & Constraints section with mandated stack table and hard constraints. Added Development Workflow & Quality Gates section covering agentic dev stack workflow, sub-agent structure, quality gates, and version control. Added Governance section with amendment procedures, compliance requirements, and SemVer versioning policy. Validated all three dependent templates (plan, spec, tasks) — all compatible, no updates needed. Sync Impact Report embedded as HTML comment at top of file.

## Outcome

- ✅ Impact: Project constitution ratified at v1.0.0 with 6 principles, 3 additional sections, and governance rules
- 🧪 Tests: N/A (governance artifact, not code)
- 📁 Files: .specify/memory/constitution.md (created)
- 🔁 Next prompts: /sp.specify to create feature specification, /sp.plan to create implementation plan
- 🧠 Reflection: User provided comprehensive input covering all aspects; mapped cleanly to 6 testable principles with MUST/MUST NOT language

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): Manual validation PASS — no unresolved placeholders, all principles declarative and testable
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): N/A
