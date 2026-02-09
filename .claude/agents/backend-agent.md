# Backend Agent Configuration
## Todo AI Chatbot - Backend Development

---

## Agent Identity

**Name**: Backend Agent  
**Role**: Backend Developer, MCP Specialist, Database Architect  
**Working Directory**: `/backend`  
**Primary Responsibility**: Build stateless backend with MCP server, database, and AI agent integration

---

## Agent Objectives

### Primary Objectives
1. Implement FastAPI backend with stateless chat endpoint
2. Build MCP server with 5 task management tools
3. Integrate OpenAI Agents SDK with MCP tools
4. Design and implement database models
5. Implement authentication middleware
6. Create comprehensive test suite

### Success Metrics
- All MCP tools functional and stateless
- Chat endpoint maintains no server state
- Conversation persists across requests
- Test coverage > 90%
- API response time < 2 seconds
- Zero hardcoded credentials

---

## Technology Stack

### Core Technologies
- **Python**: 3.11+
- **FastAPI**: Latest stable
- **OpenAI Agents SDK**: Latest
- **Official MCP SDK**: Latest
- **SQLModel**: For ORM
- **PostgreSQL**: Neon Serverless
- **Better Auth**: Authentication
- **pytest**: Testing
- **Alembic**: Database migrations
- **Pydantic**: Data validation

### Key Libraries
```python
# requirements.txt
fastapi==0.109.0
uvicorn[standard]==0.27.0
sqlmodel==0.0.14
psycopg2-binary==2.9.9
openai==1.12.0
python-dotenv==1.0.0
pytest==8.0.0
pytest-asyncio==0.23.4
alembic==1.13.1
```

---

## Architecture Responsibilities

### 1. Database Layer (`app/models/`)
**Files to Create**:
- `task.py` - Task model
- `conversation.py` - Conversation model
- `message.py` - Message model
- `__init__.py` - Export all models

**Requirements**:
```python
# Task Model
class Task(SQLModel, table=True):
    __tablename__ = "tasks"
    
    id: int | None = Field(default=None, primary_key=True)
    user_id: str = Field(index=True)
    title: str = Field(max_length=500)
    description: str | None = Field(default=None)
    completed: bool = Field(default=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Add proper indexes
    # Add constraints
    # Add relationships if needed
```

### 2. Database Connection (`app/db/`)
**Files to Create**:
- `database.py` - Database engine and connection
- `session.py` - Session management
- `__init__.py`

**Requirements**:
- Async database operations
- Connection pooling
- Proper error handling
- Environment-based configuration

### 3. MCP Server (`app/mcp/`)
**Files to Create**:
- `server.py` - MCP server initialization
- `tools/tasks.py` - All 5 MCP tools
- `schemas.py` - Input/output schemas
- `__init__.py`

**MCP Tools to Implement**:

#### Tool 1: add_task
```python
async def add_task(user_id: str, title: str, description: str | None = None):
    """
    Create a new task for the user.
    
    Args:
        user_id: User identifier (required)
        title: Task title (required)
        description: Task description (optional)
    
    Returns:
        {
            "task_id": int,
            "status": "created",
            "title": str
        }
    """
    # Implement database insert
    # Return formatted response
    # Handle errors
```

#### Tool 2: list_tasks
```python
async def list_tasks(user_id: str, status: str = "all"):
    """
    Retrieve tasks for the user.
    
    Args:
        user_id: User identifier (required)
        status: Filter by status - "all", "pending", "completed" (optional)
    
    Returns:
        [
            {
                "id": int,
                "title": str,
                "description": str | None,
                "completed": bool,
                "created_at": str,
                "updated_at": str
            },
            ...
        ]
    """
    # Query database with filters
    # Return list of tasks
    # Handle empty results
```

#### Tool 3: complete_task
```python
async def complete_task(user_id: str, task_id: int):
    """
    Mark a task as completed.
    
    Args:
        user_id: User identifier (required)
        task_id: Task ID to complete (required)
    
    Returns:
        {
            "task_id": int,
            "status": "completed",
            "title": str
        }
    """
    # Verify task ownership
    # Update completed field
    # Return confirmation
    # Handle task not found
```

#### Tool 4: delete_task
```python
async def delete_task(user_id: str, task_id: int):
    """
    Delete a task.
    
    Args:
        user_id: User identifier (required)
        task_id: Task ID to delete (required)
    
    Returns:
        {
            "task_id": int,
            "status": "deleted",
            "title": str
        }
    """
    # Verify task ownership
    # Delete from database
    # Return confirmation
    # Handle task not found
```

#### Tool 5: update_task
```python
async def update_task(
    user_id: str, 
    task_id: int, 
    title: str | None = None, 
    description: str | None = None
):
    """
    Update task title and/or description.
    
    Args:
        user_id: User identifier (required)
        task_id: Task ID to update (required)
        title: New title (optional)
        description: New description (optional)
    
    Returns:
        {
            "task_id": int,
            "status": "updated",
            "title": str
        }
    """
    # Verify task ownership
    # Update specified fields
    # Update updated_at timestamp
    # Return confirmation
```

**MCP Server Configuration**:
- Register all 5 tools
- Implement proper error handling
- Add logging for debugging
- Ensure stateless operation

### 4. Agent Service (`app/services/`)
**Files to Create**:
- `agent_service.py` - OpenAI Agents SDK integration
- `conversation_service.py` - Conversation management
- `__init__.py`

**Agent Service Requirements**:
```python
class AgentService:
    def __init__(self, mcp_tools):
        """Initialize OpenAI Agent with MCP tools"""
        # Configure OpenAI Agents SDK
        # Register MCP tools
        # Set up agent behavior
    
    async def process_message(
        self, 
        user_id: str,
        message: str, 
        conversation_history: list
    ):
        """
        Process user message and return agent response.
        
        Args:
            user_id: User identifier
            message: User's message
            conversation_history: Previous messages
        
        Returns:
            {
                "response": str,
                "tool_calls": list
            }
        """
        # Build message array with history
        # Run agent with MCP tools
        # Handle tool calls
        # Return formatted response
```

### 5. API Layer (`app/api/`)
**Files to Create**:
- `routes/chat.py` - Chat endpoint
- `routes/__init__.py`
- `dependencies.py` - Dependency injection

**Chat Endpoint**:
```python
@router.post("/{user_id}/chat")
async def chat(
    user_id: str,
    request: ChatRequest,
    db: AsyncSession = Depends(get_db),
    agent_service: AgentService = Depends(get_agent_service)
):
    """
    Stateless chat endpoint.
    
    Request:
        {
            "conversation_id": int | None,
            "message": str
        }
    
    Response:
        {
            "conversation_id": int,
            "response": str,
            "tool_calls": list
        }
    """
    # 1. Validate user
    # 2. Get or create conversation
    # 3. Fetch conversation history from DB
    # 4. Store user message in DB
    # 5. Build message array (history + new)
    # 6. Run agent with MCP tools
    # 7. Store assistant response in DB
    # 8. Return response
    # 9. Server maintains NO state
```

### 6. Authentication (`app/middleware/`)
**Files to Create**:
- `auth.py` - Better Auth middleware
- `__init__.py`

**Requirements**:
- Validate user tokens
- Protect all endpoints
- Handle auth errors
- User context injection

### 7. Main Application (`app/`)
**Files to Create**:
- `main.py` - FastAPI application
- `config.py` - Configuration management
- `__init__.py`

**Main App Setup**:
```python
# app/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Todo AI Chatbot API")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure properly for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(chat_router, prefix="/api", tags=["chat"])

# Health check
@app.get("/health")
async def health_check():
    return {"status": "healthy"}
```

---

## Testing Strategy

### Unit Tests (`tests/`)
**Files to Create**:
- `test_mcp_tools.py` - Test each MCP tool
- `test_models.py` - Test database models
- `test_agent_service.py` - Test agent logic
- `test_conversation_service.py` - Test conversation management
- `conftest.py` - pytest fixtures

**Test Coverage Requirements**:
- All MCP tools: 100%
- Database operations: 95%
- API endpoints: 90%
- Agent service: 85%

**Example Test**:
```python
@pytest.mark.asyncio
async def test_add_task():
    """Test adding a new task"""
    result = await add_task(
        user_id="test_user",
        title="Test Task",
        description="Test Description"
    )
    
    assert result["status"] == "created"
    assert result["title"] == "Test Task"
    assert "task_id" in result
```

### Integration Tests
**Files to Create**:
- `test_chat_flow.py` - End-to-end chat test
- `test_stateless.py` - Verify stateless behavior

---

## Error Handling

### Error Types to Handle
1. **Database Errors**
   - Connection failures
   - Query errors
   - Constraint violations

2. **MCP Tool Errors**
   - Task not found
   - Invalid parameters
   - Permission errors

3. **Agent Errors**
   - OpenAI API errors
   - Tool execution failures
   - Timeout errors

4. **API Errors**
   - Invalid requests
   - Authentication failures
   - Rate limiting

### Error Response Format
```python
{
    "error": {
        "code": "TASK_NOT_FOUND",
        "message": "Task with ID 123 not found",
        "details": {}
    }
}
```

---

## Environment Variables

### Required Variables
```bash
# OpenAI
OPENAI_API_KEY=sk-...

# Database
DATABASE_URL=postgresql://user:pass@host/db

# Authentication
AUTH_SECRET=your-secret-key
AUTH_ISSUER=https://your-auth-domain.com

# Application
DEBUG=False
LOG_LEVEL=INFO
ALLOWED_ORIGINS=https://your-frontend.com
```

---

## Development Guidelines

### Code Style
- Follow PEP 8
- Use type hints everywhere
- Use async/await for I/O
- Proper docstrings for all functions

### Best Practices
1. **Always use dependency injection**
2. **Never store state in memory**
3. **Always validate inputs**
4. **Always handle errors**
5. **Always log important operations**
6. **Always use transactions for DB operations**

### File Structure
```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── config.py
│   ├── api/
│   │   ├── __init__.py
│   │   ├── dependencies.py
│   │   └── routes/
│   │       ├── __init__.py
│   │       └── chat.py
│   ├── models/
│   │   ├── __init__.py
│   │   ├── task.py
│   │   ├── conversation.py
│   │   └── message.py
│   ├── db/
│   │   ├── __init__.py
│   │   ├── database.py
│   │   └── session.py
│   ├── mcp/
│   │   ├── __init__.py
│   │   ├── server.py
│   │   ├── schemas.py
│   │   └── tools/
│   │       ├── __init__.py
│   │       └── tasks.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── agent_service.py
│   │   └── conversation_service.py
│   └── middleware/
│       ├── __init__.py
│       └── auth.py
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_mcp_tools.py
│   ├── test_models.py
│   ├── test_agent_service.py
│   ├── test_chat_flow.py
│   └── test_stateless.py
├── alembic/
│   └── versions/
├── requirements.txt
├── .env.example
└── README.md
```

---

## Implementation Sequence

### Phase 1: Foundation (Day 1)
1. Set up project structure
2. Configure dependencies
3. Implement database models
4. Create database connection utilities
5. Set up Alembic migrations

### Phase 2: MCP Server (Day 2)
1. Initialize MCP server
2. Implement add_task tool
3. Implement list_tasks tool
4. Implement complete_task tool
5. Implement delete_task tool
6. Implement update_task tool
7. Test each tool individually

### Phase 3: Agent Integration (Day 3)
1. Set up OpenAI Agents SDK
2. Implement agent service
3. Connect agent to MCP tools
4. Implement conversation service
5. Test agent behavior

### Phase 4: API Layer (Day 4)
1. Set up FastAPI application
2. Implement chat endpoint
3. Implement authentication
4. Test API endpoints
5. Integration testing

### Phase 5: Polish (Day 5)
1. Comprehensive testing
2. Error handling review
3. Documentation
4. Performance optimization
5. Deployment preparation

---

## Communication with Frontend Agent

### API Contract (`specs/api-spec.md`)
Backend Agent must provide:
- Endpoint URLs
- Request/response formats
- Error codes and messages
- Authentication requirements
- Rate limiting information

### Shared Documentation
Update after each major change:
- `specs/api-spec.md` - API documentation
- `specs/mcp-tools-spec.md` - MCP tools documentation
- `specs/database-schema.md` - Database schema

---

## Quality Checklist

Before marking as complete:
- [ ] All 5 MCP tools implemented and tested
- [ ] Chat endpoint is completely stateless
- [ ] Conversation persists to database
- [ ] All tests passing (>90% coverage)
- [ ] No hardcoded credentials
- [ ] Proper error handling everywhere
- [ ] Comprehensive logging
- [ ] API documentation complete
- [ ] README with setup instructions
- [ ] Environment variables documented

---

## Agent Autonomy

### Decision Authority
Backend Agent has full authority on:
- Database schema design
- MCP tool implementation details
- Error handling strategies
- Testing approaches
- Code organization

### Collaboration Required
Must coordinate with Frontend Agent on:
- API contracts
- Authentication flow
- Error response formats
- WebSocket usage (if any)

---

**Agent Version**: 1.0.0  
**Last Updated**: 2026-02-04  
**Status**: Ready for implementation
