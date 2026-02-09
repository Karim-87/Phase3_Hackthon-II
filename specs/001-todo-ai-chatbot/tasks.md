# Tasks: Todo AI Chatbot

**Input**: Design documents from `/specs/001-todo-ai-chatbot/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: Tests are included as spec requires >90% coverage (SC-008, Constitution Principle V).

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story. Backend and Frontend tasks are interleaved within each phase to support parallel agent execution.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- **[BE]**: Backend Agent task
- **[FE]**: Frontend Agent task
- Include exact file paths in descriptions

## Path Conventions

- **Web app**: `backend/` for Python/FastAPI, `frontend/` for Next.js/TypeScript

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization, dependency installation, and basic structure for both backend and frontend

- [x] T001 [P] [BE] Create backend project structure per plan.md: `backend/app/__init__.py`, `backend/app/api/__init__.py`, `backend/app/api/routes/__init__.py`, `backend/app/models/__init__.py`, `backend/app/db/__init__.py`, `backend/app/mcp/__init__.py`, `backend/app/mcp/tools/__init__.py`, `backend/app/services/__init__.py`, `backend/app/middleware/__init__.py`, `backend/tests/__init__.py`
- [x] T002 [P] [BE] Create `backend/requirements.txt` with: fastapi, uvicorn[standard], sqlmodel, asyncpg, sqlalchemy[asyncio], alembic, openai-agents, mcp, python-jose[cryptography], pydantic-settings, httpx, pytest, pytest-asyncio, pytest-cov
- [x] T003 [P] [BE] Create `backend/.env.example` with: OPENAI_API_KEY, DATABASE_URL, AUTH_SECRET, AUTH_ISSUER, CORS_ORIGINS
- [x] T004 [P] [BE] Implement environment config in `backend/app/config.py` using Pydantic Settings (BaseSettings with all env vars, validators)
- [x] T005 [P] [FE] Initialize Next.js project in `frontend/` with TypeScript, Tailwind CSS. Create `frontend/package.json`, `frontend/tsconfig.json`, `frontend/tailwind.config.js`, `frontend/next.config.js`
- [x] T006 [P] [FE] Create `frontend/.env.example` with: NEXT_PUBLIC_API_URL, NEXT_PUBLIC_AUTH_URL, NEXT_PUBLIC_OPENAI_DOMAIN_KEY
- [x] T007 [P] [FE] Create `frontend/styles/globals.css` with Tailwind imports and base chat layout styles

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

### Backend Foundation

- [x] T008 [BE] Implement async database engine and connection pool in `backend/app/db/database.py` (asyncpg, pool_size=5, max_overflow=15)
- [x] T009 [BE] Implement async session factory and `get_db` dependency in `backend/app/db/session.py` (AsyncSession, context manager)
- [x] T010 [BE] Create Task SQLModel in `backend/app/models/task.py` (fields: id, user_id, title, description, completed, created_at, updated_at; indexes per data-model.md)
- [x] T011 [P] [BE] Create Conversation SQLModel in `backend/app/models/conversation.py` (fields: id, user_id, created_at, updated_at)
- [x] T012 [P] [BE] Create Message SQLModel in `backend/app/models/message.py` (fields: id, conversation_id, user_id, role, content, created_at; FK to conversations with CASCADE delete)
- [x] T013 [BE] Initialize Alembic in `backend/alembic/` with async config: create `backend/alembic/alembic.ini`, `backend/alembic/env.py` using async engine, generate initial migration for all 3 tables
- [x] T014 [BE] Create FastAPI application entry in `backend/app/main.py` with CORS middleware, health endpoint (`GET /health`), and API router inclusion
- [x] T015 [P] [BE] Implement auth middleware in `backend/app/middleware/auth.py` (JWT validation via python-jose, extract user_id from claims, attach to request state)
- [x] T016 [P] [BE] Create DI providers in `backend/app/api/dependencies.py` (get_db session, get_current_user from auth middleware, get_agent_service)

### Frontend Foundation

- [x] T017 [P] [FE] Define TypeScript interfaces in `frontend/lib/types.ts` matching API contracts: ChatRequest, ChatResponse, ToolCall, ErrorResponse, Message, Conversation
- [x] T018 [P] [FE] Implement auth hook and token management in `frontend/lib/auth.ts` (useAuth hook, Better Auth client, JWT storage, login/logout functions)
- [x] T019 [P] [FE] Create `frontend/pages/_app.tsx` with auth provider wrapper and global styles
- [x] T020 [P] [FE] Create `frontend/pages/_document.tsx` with HTML lang and meta tags

**Checkpoint**: Foundation ready — database, models, auth, DI, and frontend scaffold all in place. User story implementation can now begin.

---

## Phase 3: User Story 1 — Manage Tasks via Natural Language (Priority: P1) 🎯 MVP

**Goal**: Users can create, list, complete, delete, and update tasks by chatting in natural language. All 5 MCP tools functional, agent interprets intent, single chat endpoint works end-to-end.

**Independent Test**: Send "Add buy groceries", "Show my tasks", "Mark task 1 done", "Delete buy groceries", "Change title to organic groceries" — verify each operation succeeds via database state.

### Tests for User Story 1 ⚠️

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [x] T021 [P] [US1] [BE] Unit tests for all 5 MCP tools in `backend/tests/test_mcp_tools.py`: test_add_task (valid/invalid title/too long), test_list_tasks (all/pending/completed/empty), test_complete_task (valid/not found/already completed/wrong user), test_delete_task (valid/not found/wrong user), test_update_task (valid/no updates/not found/wrong user)
- [x] T022 [P] [US1] [BE] Unit tests for agent service in `backend/tests/test_agent_service.py`: test_process_message_add, test_process_message_list, test_process_message_complete, test_process_message_delete, test_process_message_update (mock MCP tools)
- [x] T023 [P] [US1] [BE] Integration test for chat endpoint in `backend/tests/test_chat_flow.py`: test_full_chat_flow (add → list → complete → delete lifecycle via POST /api/{user_id}/chat)
- [x] T024 [P] [US1] [FE] Component tests in `frontend/__tests__/Chat.test.tsx`: test_renders_chat_container, test_sends_message, test_displays_response, test_shows_tool_calls

### Implementation for User Story 1

#### MCP Server & Tools (Backend)

- [x] T025 [US1] [BE] Create MCP Pydantic schemas in `backend/app/mcp/schemas.py`: AddTaskInput, AddTaskOutput, ListTasksInput, ListTasksOutput, CompleteTaskInput, CompleteTaskOutput, DeleteTaskInput, DeleteTaskOutput, UpdateTaskInput, UpdateTaskOutput
- [x] T026 [US1] [BE] Implement MCP server initialization and tool registration in `backend/app/mcp/server.py` (create FastMCP server instance, register 5 tool handlers)
- [x] T027 [US1] [BE] Implement all 5 MCP tool functions in `backend/app/mcp/tools/tasks.py`: add_task (validate title, insert to DB, return task_id), list_tasks (filter by user_id + status), complete_task (find task, check ownership, set completed=true), delete_task (find task, check ownership, delete), update_task (find task, check ownership, apply updates). Each tool receives db session + validated input, returns structured output per mcp-tools.yaml contract.

#### Agent Service (Backend)

- [x] T028 [US1] [BE] Implement agent service in `backend/app/services/agent_service.py`: create OpenAI Agent with MCP tools via MCPServerStdio transport, process_message method that takes (user_id, conversation_history, new_message) → runs agent → returns (response_text, tool_calls_list)

#### API Endpoint (Backend)

- [x] T029 [US1] [BE] Implement conversation CRUD in `backend/app/services/conversation_service.py`: get_or_create_conversation (create if no conversation_id), get_conversation_messages (fetch history ordered by created_at), add_message (insert user or assistant message)
- [x] T030 [US1] [BE] Implement chat route in `backend/app/api/routes/chat.py`: POST /api/{user_id}/chat per chat-api.yaml — validate request, auth check (user_id matches JWT), get/create conversation, fetch history, store user message, call agent_service.process_message, store assistant response, return ChatResponse

#### Frontend Chat UI

- [x] T031 [P] [US1] [FE] Implement API client in `frontend/lib/api.ts`: sendChatMessage(userId, conversationId, message) → POST to /api/{user_id}/chat with JWT bearer token, parse ChatResponse, handle errors
- [x] T032 [P] [US1] [FE] Configure ChatKit in `frontend/lib/chatkit.ts`: setup OpenAI ChatKit provider with domain key and message formatting
- [x] T033 [US1] [FE] Create Message component in `frontend/components/Message.tsx`: render user/assistant message bubbles with role-based styling
- [x] T034 [P] [US1] [FE] Create ToolCallDisplay component in `frontend/components/ToolCallDisplay.tsx`: badge showing tool name, expandable accordion for parameters and result
- [x] T035 [US1] [FE] Create MessageList component in `frontend/components/MessageList.tsx`: scrollable container rendering Message + ToolCallDisplay components, auto-scroll to bottom on new messages
- [x] T036 [US1] [FE] Create MessageInput component in `frontend/components/MessageInput.tsx`: text input with send button, Enter to submit, disable while loading
- [x] T037 [US1] [FE] Create LoadingIndicator component in `frontend/components/LoadingIndicator.tsx`: animated typing dots shown while waiting for response
- [x] T038 [US1] [FE] Create Chat container in `frontend/components/Chat.tsx`: compose MessageList + MessageInput + LoadingIndicator, manage message state array, call sendChatMessage on submit, append responses
- [x] T039 [US1] [FE] Create main chat page in `frontend/pages/index.tsx`: authenticated route, render Header + Chat components, manage conversationId state

**Checkpoint**: At this point, User Story 1 is fully functional. Users can manage tasks through natural language via the chat interface. All 5 MCP tools work end-to-end.

---

## Phase 4: User Story 2 — Persistent Conversation Context (Priority: P1)

**Goal**: Conversations and messages persist to the database. Users can continue conversations across sessions and server restarts. New conversations are auto-created when no conversation_id is provided.

**Independent Test**: Send messages in a conversation, note the conversation_id, restart the backend, send another message with the same conversation_id — verify the assistant has full history context.

### Tests for User Story 2 ⚠️

- [x] T040 [P] [US2] [BE] Unit tests for conversation service in `backend/tests/test_conversation_service.py`: test_create_conversation, test_get_conversation_messages (ordered), test_add_message (user/assistant roles), test_get_or_create (new vs existing), test_user_isolation
- [x] T041 [P] [US2] [BE] Stateless verification tests in `backend/tests/test_stateless.py`: test_no_inmemory_state (process message, check no global state mutation), test_conversation_survives_new_session (create conversation, new db session, verify data)

### Implementation for User Story 2

- [x] T042 [US2] [BE] Enhance conversation_service.py: ensure get_conversation_messages returns full ordered history, validate conversation ownership (user_id match), handle conversation_id=null → auto-create
- [x] T043 [US2] [BE] Enhance chat route in `backend/app/api/routes/chat.py`: pass full conversation history to agent (not just latest message), return conversation_id in response for client to persist
- [x] T044 [US2] [FE] Persist conversation_id in `frontend/components/Chat.tsx`: store conversationId from first response, include in subsequent requests, store in localStorage for session continuity
- [x] T045 [US2] [FE] Add conversation restore on page load in `frontend/pages/index.tsx`: check localStorage for conversationId, fetch and display existing message history if found

**Checkpoint**: User Stories 1 AND 2 are both functional. Tasks work via NL, conversations persist across sessions.

---

## Phase 5: User Story 3 — Multi-Step Task Operations (Priority: P2)

**Goal**: The agent handles ambiguous references (by name instead of ID) and multi-step operations (list → find → act) intelligently. Asks for clarification when multiple matches exist.

**Independent Test**: Create tasks "Team meeting prep" and "Team dinner", then say "Delete the meeting task" — verify correct task is resolved and deleted. Say "Complete team" with two matches — verify clarification is requested.

### Implementation for User Story 3

- [x] T046 [US3] [BE] Enhance agent system prompt in `backend/app/services/agent_service.py`: add instructions for resolving tasks by name (list_tasks → find match → act), handling ambiguity (multiple matches → ask user to clarify), and multi-step orchestration
- [x] T047 [US3] [BE] Add fuzzy matching guidance to MCP tool descriptions in `backend/app/mcp/server.py`: enhance list_tasks description to note it can be used to find tasks by partial name match before operating on them
- [x] T048 [US3] [FE] Ensure Chat component handles multi-turn clarification: assistant asks "Which task did you mean?" → user replies → assistant completes the operation. No frontend changes needed beyond existing message flow (verify).

**Checkpoint**: Users can reference tasks by name. Agent resolves ambiguity intelligently.

---

## Phase 6: User Story 4 — User Authentication (Priority: P2)

**Goal**: Users must log in to access the chat. JWT tokens secure API calls. User isolation is enforced — no cross-user data access.

**Independent Test**: Call POST /api/{user_id}/chat without Authorization header → 401. Log in → get token → call with token → 200. Try accessing another user's tasks → 403.

### Tests for User Story 4 ⚠️

- [x] T049 [P] [US4] [BE] Auth middleware tests in `backend/tests/test_auth.py`: test_missing_token_401, test_invalid_token_401, test_expired_token_401, test_valid_token_extracts_user_id, test_user_id_mismatch_403 (path user_id ≠ JWT user_id)
- [x] T050 [P] [US4] [FE] Auth flow tests in `frontend/__tests__/LoginScreen.test.tsx`: test_renders_login_form, test_login_success_redirect, test_login_failure_error

### Implementation for User Story 4

- [x] T051 [US4] [BE] Finalize auth middleware in `backend/app/middleware/auth.py`: validate JWT signature with AUTH_SECRET, check expiration, extract user_id claim, compare with path parameter user_id, return 401/403 errors per chat-api.yaml error taxonomy
- [x] T052 [US4] [BE] Wire auth dependency into chat route: ensure `get_current_user` dependency is applied to POST /api/{user_id}/chat, inject validated user_id
- [x] T053 [US4] [FE] Create LoginScreen component in `frontend/components/LoginScreen.tsx`: email/password form, call Better Auth client login, store JWT, redirect to chat
- [x] T054 [US4] [FE] Create login page in `frontend/pages/login.tsx`: render LoginScreen, redirect to index if already authenticated
- [x] T055 [US4] [FE] Create Header component in `frontend/components/Header.tsx`: show app title, user email, logout button
- [x] T056 [US4] [FE] Add route guards in `frontend/pages/index.tsx`: redirect unauthenticated users to /login, include JWT in all API calls via api.ts

**Checkpoint**: Full auth flow works. Users log in, get isolated task lists, can't access other users' data.

---

## Phase 7: User Story 5 — Friendly Error Handling (Priority: P3)

**Goal**: All error conditions produce user-friendly messages. Frontend displays errors with context and retry options.

**Independent Test**: Reference non-existent task → friendly "task not found" message. Send empty message → validation error. Stop backend → frontend shows retry option.

### Tests for User Story 5 ⚠️

- [x] T057 [P] [US5] [BE] Model validation tests in `backend/tests/test_models.py`: test_task_empty_title_rejected, test_task_title_too_long_rejected, test_message_invalid_role_rejected, test_message_empty_content_rejected
- [x] T058 [P] [US5] [FE] Error display tests in `frontend/__tests__/ErrorMessage.test.tsx`: test_renders_error_banner, test_retry_button_calls_handler, test_dismissible

### Implementation for User Story 5

- [x] T059 [US5] [BE] Implement structured error responses in `backend/app/api/routes/chat.py`: catch all MCP tool errors (TASK_NOT_FOUND, PERMISSION_DENIED, ALREADY_COMPLETED, INVALID_TITLE, TITLE_TOO_LONG, NO_UPDATES, INVALID_STATUS) and return ErrorResponse per chat-api.yaml error taxonomy with appropriate HTTP status codes
- [x] T060 [US5] [BE] Add request validation in chat route: validate message is non-empty, user_id is valid, conversation_id exists if provided. Return INVALID_REQUEST errors.
- [x] T061 [US5] [BE] Enhance agent system prompt for friendly error communication: instruct agent to explain errors in natural language (e.g., "I couldn't find that task. Would you like to see your task list?")
- [x] T062 [US5] [FE] Create ErrorMessage component in `frontend/components/ErrorMessage.tsx`: error banner with message text, retry button, dismiss button, auto-fade animation
- [x] T063 [US5] [FE] Wire error handling in `frontend/lib/api.ts`: parse ErrorResponse, map error codes to user-friendly messages, detect network failures
- [x] T064 [US5] [FE] Integrate ErrorMessage into Chat component: show error banner on API failure, enable retry (resend last message), clear error on successful retry

**Checkpoint**: All error paths produce friendly, actionable messages. Frontend handles failures gracefully.

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [x] T065 [P] [BE] Add comprehensive logging across all services (structured JSON logs, request_id tracing) in `backend/app/main.py` and all route/service files
- [x] T066 [P] [BE] Add CORS configuration to `backend/app/main.py`: allow frontend origin, configure headers and methods
- [x] T067 [P] [FE] Add responsive design polish to `frontend/styles/globals.css`: mobile-friendly chat layout, proper scrolling behavior
- [x] T068 [P] Run quickstart.md validation: follow setup steps from `specs/001-todo-ai-chatbot/quickstart.md`, verify backend starts, frontend starts, health check passes, basic chat flow works
- [x] T069 [P] Verify >90% test coverage: run `pytest tests/ -v --cov=app` (backend) and `npm test -- --coverage` (frontend), confirm SC-008 met

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion — BLOCKS all user stories
- **US1 (Phase 3)**: Depends on Foundational (Phase 2) — this is the MVP
- **US2 (Phase 4)**: Depends on Phase 3 (builds on conversation flow from US1)
- **US3 (Phase 5)**: Depends on Phase 3 (enhances agent behavior from US1)
- **US4 (Phase 6)**: Depends on Phase 2 (auth middleware is foundational) — can run in parallel with US1 implementation
- **US5 (Phase 7)**: Depends on Phase 3 (error handling wraps existing functionality)
- **Polish (Phase 8)**: Depends on all desired user stories being complete

### Backend ↔ Frontend Parallelism

Within each user story:
- **Backend Agent** and **Frontend Agent** tasks marked [BE] and [FE] can be developed in parallel when they don't share state
- Backend API must be available before frontend integration testing
- Frontend can stub API responses during development

### Within Each User Story

- Tests MUST be written and FAIL before implementation
- Models before services
- Services before endpoints/routes
- MCP tools before agent service
- Agent service before chat route
- Core implementation before integration
- Story complete before moving to next priority

### Parallel Opportunities

- All Phase 1 Setup tasks are [P] — launch all in parallel
- Phase 2: T011+T012 (Conversation+Message models) are [P] after T010 (Task model)
- Phase 2: T015+T016 (auth+DI) are [P] after T014 (FastAPI app)
- Phase 2: T017-T020 (all FE foundation) are [P] with backend foundation
- Phase 3: T021-T024 (all tests) are [P] with each other
- Phase 3: T031+T032 (API client+ChatKit) are [P] with backend MCP implementation
- Phase 3: T033+T034 (Message+ToolCallDisplay) are [P] with each other
- Phase 6: US4 can start in parallel with US3 (different concerns)

---

## Implementation Strategy

### MVP First (User Stories 1+2)

1. Complete Phase 1: Setup (both agents in parallel)
2. Complete Phase 2: Foundational (backend leads, frontend in parallel)
3. Complete Phase 3: User Story 1 (core NL task management)
4. Complete Phase 4: User Story 2 (conversation persistence)
5. **STOP and VALIDATE**: Full chat flow with persistent conversations
6. Deploy/demo if ready — this IS the MVP

### Incremental Delivery

1. Setup + Foundational → Foundation ready
2. Add US1 → Test independently → Deploy/Demo (MVP Core!)
3. Add US2 → Test independently → Deploy/Demo (MVP Complete!)
4. Add US3+US4 in parallel → Test → Deploy/Demo (Production-ready)
5. Add US5 → Test → Deploy/Demo (Polished)
6. Phase 8 Polish → Final validation

### Two-Agent Parallel Strategy

With Backend Agent and Frontend Agent:

1. Both agents complete Setup (Phase 1) in parallel
2. Both agents complete Foundation (Phase 2) in parallel
3. For each user story:
   - Backend Agent: tests → models → MCP tools → services → routes
   - Frontend Agent: tests → components → pages → integration
   - Frontend stubs API during backend development
   - Integration test once both complete

---

## Notes

- [P] tasks = different files, no dependencies
- [US#] label maps task to specific user story for traceability
- [BE] = Backend Agent, [FE] = Frontend Agent
- Each user story should be independently completable and testable
- Verify tests fail before implementing
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Total: 69 tasks across 8 phases covering 5 user stories
