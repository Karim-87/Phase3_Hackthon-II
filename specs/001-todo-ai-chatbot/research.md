# Research: Todo AI Chatbot

**Branch**: `001-todo-ai-chatbot` | **Date**: 2026-02-06

## Research Tasks

### RT-1: MCP SDK Integration with FastAPI

**Decision**: Use the Official MCP Python SDK (`mcp`) to create
an in-process MCP server. Tools are registered as Python async
functions and invoked by the OpenAI Agents SDK via the MCP
client protocol.

**Rationale**: The Official MCP SDK provides a standardized
tool registration interface. Running the MCP server in-process
(stdio transport) avoids network overhead and simplifies
deployment. The SDK natively supports async operations, aligning
with Constitution Principle IV (Async-Only I/O).

**Alternatives considered**:
- Direct function calls without MCP: Simpler but violates
  Constitution Principle II (MCP-First Approach).
- Separate MCP server process: Adds deployment complexity
  without benefit for a single-backend architecture.

### RT-2: OpenAI Agents SDK + MCP Tool Registration

**Decision**: Use OpenAI Agents SDK with MCP tools connected
via `MCPServerStdio` or `MCPServerSse` transport. The agent
receives conversation history as a message array and returns
structured responses with tool call metadata.

**Rationale**: The Agents SDK provides built-in tool calling,
conversation management, and response formatting. It handles
multi-step tool orchestration natively (e.g., list then delete).

**Alternatives considered**:
- Raw OpenAI Chat Completions API with manual tool dispatch:
  More control but requires reimplementing agent loop logic.
- LangChain/LangGraph: Additional abstraction layer not
  justified for this scope.

### RT-3: SQLModel with Async PostgreSQL

**Decision**: Use SQLModel with `asyncpg` driver for async
database operations. Connection pooling via SQLAlchemy's
built-in async pool (pool_size=5, max_overflow=15).

**Rationale**: SQLModel combines Pydantic validation with
SQLAlchemy ORM, reducing boilerplate. Async support aligns
with Constitution Principle IV. Neon PostgreSQL supports
standard asyncpg connections.

**Alternatives considered**:
- Raw asyncpg: Maximum performance but loses ORM benefits.
- Tortoise ORM: Less mature ecosystem than SQLAlchemy-based.
- SQLAlchemy without SQLModel: More verbose, no Pydantic
  integration.

### RT-4: Better Auth Integration Strategy

**Decision**: Use Better Auth as the authentication provider.
Backend validates JWT tokens in middleware. Frontend uses
Better Auth client SDK for login/logout flows. User ID from
JWT claims is injected into request context.

**Rationale**: Better Auth provides a complete auth solution
(registration, login, sessions, JWT) with both server and
client SDKs. Simplifies auth implementation vs building custom.

**Alternatives considered**:
- Custom JWT auth: More work, reinventing solved problems.
- NextAuth/Auth.js: Frontend-focused, harder to validate on
  Python backend.
- Firebase Auth: External dependency, potential vendor lock-in.

### RT-5: OpenAI ChatKit Configuration

**Decision**: Use OpenAI ChatKit React components for the chat
UI. Configure with domain allowlist for production. Use ChatKit
for message rendering, streaming, and typing indicators.

**Rationale**: ChatKit provides pre-built, production-quality
chat UI components that reduce frontend development time.
Aligns with the constitution's separation of concerns — frontend
is pure UI layer.

**Alternatives considered**:
- Custom chat UI from scratch: Full control but significantly
  more frontend work.
- Vercel AI SDK chat: Good but doesn't integrate with OpenAI
  ecosystem as tightly.

### RT-6: Stateless Architecture Pattern

**Decision**: Each request follows this flow:
1. Extract user_id from JWT
2. Fetch conversation history from database
3. Build message array (history + new message)
4. Store user message in database
5. Pass message array to agent
6. Agent processes and calls MCP tools
7. Store assistant response in database
8. Return response to client
9. Server retains NO in-memory state

**Rationale**: This pattern ensures any server instance can
handle any request (horizontal scalability) and the system
survives restarts (Constitution Principle I).

**Alternatives considered**:
- In-memory conversation cache with DB write-behind: Better
  performance but violates stateless principle.
- WebSocket with server-side session: Requires sticky sessions,
  breaks horizontal scaling.

## Unresolved Items

None. All technical decisions are resolved.
