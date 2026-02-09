---
name: mcp-tools
description: "Build Model Context Protocol (MCP) servers and tools for AI agents. Use this skill when creating MCP servers, implementing MCP tools, or integrating MCP with OpenAI Agents SDK. Triggers: mentions of 'MCP', 'Model Context Protocol', 'MCP server', 'MCP tools', 'tool integration', or when building AI agent capabilities."
license: MIT
---

# MCP Tools - Building Servers and Tools for AI Agents

## Overview

The Model Context Protocol (MCP) allows you to create **tools** that AI agents can use to interact with your application. Instead of the agent directly accessing your database or APIs, it calls MCP tools which perform the actual operations.

**Key Concept**: MCP tools are like functions that the AI agent can call. You define what each tool does, and the agent decides when to use them.

## Quick Start

### Installation

```bash
pip install mcp
# or
npm install @modelcontextprotocol/sdk
```

### Basic MCP Server (Python)

```python
from mcp.server import Server
from mcp.types import Tool, TextContent

# Create server
server = Server("my-app-mcp")

# Define a tool
@server.tool()
async def add_task(title: str, description: str = None) -> dict:
    """Add a new task to the system"""
    # Your implementation here
    return {
        "task_id": 123,
        "status": "created",
        "title": title
    }

# Run server
if __name__ == "__main__":
    server.run()
```

### Basic MCP Server (TypeScript)

```typescript
import { Server } from "@modelcontextprotocol/sdk/server/index.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";

const server = new Server({
  name: "my-app-mcp",
  version: "1.0.0",
});

// Define a tool
server.setRequestHandler("tools/call", async (request) => {
  if (request.params.name === "add_task") {
    const { title, description } = request.params.arguments;
    // Your implementation
    return {
      content: [{
        type: "text",
        text: JSON.stringify({
          task_id: 123,
          status: "created",
          title
        })
      }]
    };
  }
});
```

---

## MCP Tool Design Patterns

### Pattern 1: CRUD Operations

**Use Case**: Database operations (Create, Read, Update, Delete)

```python
from sqlmodel import Session, select
from app.models import Task

@server.tool()
async def add_task(
    user_id: str,
    title: str,
    description: str = None,
    session: Session = None
) -> dict:
    """Create a new task"""
    
    # Validation
    if not title or not title.strip():
        raise ValueError("Title cannot be empty")
    
    # Create model
    task = Task(
        user_id=user_id,
        title=title.strip(),
        description=description
    )
    
    # Database operation
    session.add(task)
    session.commit()
    session.refresh(task)
    
    # Return consistent format
    return {
        "task_id": task.id,
        "status": "created",
        "title": task.title
    }

@server.tool()
async def list_tasks(
    user_id: str,
    status: str = "all",
    session: Session = None
) -> list:
    """List user's tasks"""
    
    query = select(Task).where(Task.user_id == user_id)
    
    if status == "pending":
        query = query.where(Task.completed == False)
    elif status == "completed":
        query = query.where(Task.completed == True)
    
    tasks = session.exec(query).all()
    
    return [
        {
            "id": task.id,
            "title": task.title,
            "completed": task.completed
        }
        for task in tasks
    ]

@server.tool()
async def update_task(
    user_id: str,
    task_id: int,
    title: str = None,
    description: str = None,
    session: Session = None
) -> dict:
    """Update task details"""
    
    # Get task
    task = session.get(Task, task_id)
    if not task:
        raise ValueError(f"Task {task_id} not found")
    
    # Verify ownership
    if task.user_id != user_id:
        raise PermissionError("Not authorized")
    
    # Update fields
    if title is not None:
        task.title = title
    if description is not None:
        task.description = description
    
    task.updated_at = datetime.utcnow()
    session.commit()
    
    return {
        "task_id": task.id,
        "status": "updated",
        "title": task.title
    }

@server.tool()
async def delete_task(
    user_id: str,
    task_id: int,
    session: Session = None
) -> dict:
    """Delete a task"""
    
    task = session.get(Task, task_id)
    if not task:
        raise ValueError(f"Task {task_id} not found")
    
    if task.user_id != user_id:
        raise PermissionError("Not authorized")
    
    title = task.title
    session.delete(task)
    session.commit()
    
    return {
        "task_id": task_id,
        "status": "deleted",
        "title": title
    }
```

---

### Pattern 2: Stateless Tools with Database

**CRITICAL**: MCP tools should be **stateless** - don't store data in memory.

```python
# ❌ WRONG - Stateful (stores in memory)
tasks = []

@server.tool()
async def add_task_wrong(title: str):
    task_id = len(tasks) + 1
    tasks.append({"id": task_id, "title": title})
    return {"task_id": task_id}

# ✅ CORRECT - Stateless (stores in database)
@server.tool()
async def add_task_correct(title: str, session: Session):
    task = Task(title=title)
    session.add(task)
    session.commit()
    session.refresh(task)
    return {"task_id": task.id}
```

---

### Pattern 3: Tool Response Format

**Always return consistent JSON-serializable responses**

```python
# Standard success response
{
    "status": "success",  # or "created", "updated", "deleted"
    "data": {
        "id": 123,
        "title": "Task title"
    }
}

# List response
[
    {"id": 1, "title": "Task 1"},
    {"id": 2, "title": "Task 2"}
]

# Error response (raise exception)
raise ValueError("Specific error message")
raise PermissionError("Not authorized")
```

---

### Pattern 4: Input Validation

```python
from pydantic import BaseModel, Field, validator

class AddTaskInput(BaseModel):
    user_id: str
    title: str = Field(..., min_length=1, max_length=500)
    description: str | None = None
    
    @validator('title')
    def title_not_empty(cls, v):
        if not v.strip():
            raise ValueError('Title cannot be empty')
        return v.strip()

@server.tool()
async def add_task(input: AddTaskInput, session: Session):
    """Add task with validated input"""
    # Input is already validated by Pydantic
    task = Task(**input.dict())
    session.add(task)
    session.commit()
    return {"task_id": task.id}
```

---

## Integrating MCP with OpenAI Agents SDK

### Setup

```python
from openai import OpenAI
from app.mcp.server import mcp_server

class AgentService:
    def __init__(self):
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        self.tools = self._get_mcp_tools()
    
    def _get_mcp_tools(self):
        """Convert MCP tools to OpenAI format"""
        return [
            {
                "type": "function",
                "function": {
                    "name": "add_task",
                    "description": "Create a new task",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "title": {
                                "type": "string",
                                "description": "Task title"
                            },
                            "description": {
                                "type": "string",
                                "description": "Task description"
                            }
                        },
                        "required": ["title"]
                    }
                }
            },
            # ... more tools
        ]
    
    async def process_message(self, message: str, history: list):
        """Process message with agent"""
        
        messages = history + [{"role": "user", "content": message}]
        
        # Call OpenAI with tools
        response = self.client.chat.completions.create(
            model="gpt-4",
            messages=messages,
            tools=self.tools,
            tool_choice="auto"
        )
        
        # Handle tool calls
        if response.choices[0].message.tool_calls:
            for tool_call in response.choices[0].message.tool_calls:
                result = await self._execute_mcp_tool(tool_call)
        
        return response.choices[0].message.content
    
    async def _execute_mcp_tool(self, tool_call):
        """Execute MCP tool"""
        tool_name = tool_call.function.name
        parameters = json.loads(tool_call.function.arguments)
        
        # Call the actual MCP tool
        if tool_name == "add_task":
            return await add_task(**parameters)
        # ... other tools
```

---

## Tool Discovery

Let the agent know what tools are available:

```python
# System prompt
SYSTEM_PROMPT = """You are a helpful task management assistant.

Available tools:
1. add_task(title, description) - Create a new task
2. list_tasks(status) - List tasks (status: "all", "pending", "completed")
3. complete_task(task_id) - Mark task as complete
4. delete_task(task_id) - Delete a task
5. update_task(task_id, title, description) - Update task details

Use these tools to help users manage their tasks through natural language.
"""
```

---

## Error Handling in MCP Tools

```python
@server.tool()
async def complete_task(user_id: str, task_id: int, session: Session):
    """Mark task as complete"""
    
    try:
        # Get task
        task = session.get(Task, task_id)
        
        # Validate existence
        if not task:
            raise ValueError(f"Task {task_id} not found")
        
        # Validate ownership
        if task.user_id != user_id:
            raise PermissionError(
                f"Task {task_id} does not belong to user {user_id}"
            )
        
        # Validate not already complete
        if task.completed:
            return {
                "task_id": task_id,
                "status": "already_completed",
                "title": task.title,
                "message": "Task was already completed"
            }
        
        # Update
        task.completed = True
        task.updated_at = datetime.utcnow()
        session.commit()
        
        return {
            "task_id": task_id,
            "status": "completed",
            "title": task.title
        }
        
    except ValueError as e:
        # Resource not found
        raise ValueError(str(e))
    
    except PermissionError as e:
        # Authorization error
        raise PermissionError(str(e))
    
    except Exception as e:
        # Unexpected error
        logger.error(f"Error in complete_task: {e}", exc_info=True)
        raise RuntimeError("Failed to complete task")
```

---

## Testing MCP Tools

```python
import pytest
from sqlmodel import Session, create_engine, SQLModel
from app.mcp.tools import add_task, list_tasks, complete_task

@pytest.fixture
def session():
    engine = create_engine("sqlite:///:memory:")
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        yield session

@pytest.mark.asyncio
async def test_add_task(session):
    """Test adding a task"""
    result = await add_task(
        user_id="test_user",
        title="Test Task",
        description="Test Description",
        session=session
    )
    
    assert result["status"] == "created"
    assert result["title"] == "Test Task"
    assert "task_id" in result

@pytest.mark.asyncio
async def test_list_tasks_empty(session):
    """Test listing when no tasks"""
    result = await list_tasks(
        user_id="test_user",
        status="all",
        session=session
    )
    
    assert result == []

@pytest.mark.asyncio
async def test_complete_nonexistent_task(session):
    """Test completing task that doesn't exist"""
    with pytest.raises(ValueError, match="not found"):
        await complete_task(
            user_id="test_user",
            task_id=999,
            session=session
        )

@pytest.mark.asyncio
async def test_complete_task_wrong_user(session):
    """Test completing someone else's task"""
    # Create task for user1
    task_result = await add_task(
        user_id="user1",
        title="Task",
        session=session
    )
    
    # Try to complete as user2
    with pytest.raises(PermissionError):
        await complete_task(
            user_id="user2",
            task_id=task_result["task_id"],
            session=session
        )
```

---

## Best Practices

### 1. Keep Tools Focused
Each tool should do ONE thing well.

```python
# ❌ BAD - Tool does too much
@server.tool()
async def manage_task(action: str, task_id: int, **kwargs):
    if action == "complete":
        # complete logic
    elif action == "delete":
        # delete logic
    # ...

# ✅ GOOD - Separate tools
@server.tool()
async def complete_task(task_id: int):
    """Only completes tasks"""
    pass

@server.tool()
async def delete_task(task_id: int):
    """Only deletes tasks"""
    pass
```

### 2. Always Include user_id
For security and data isolation.

```python
@server.tool()
async def get_task(user_id: str, task_id: int):
    """Always verify ownership"""
    task = session.get(Task, task_id)
    if task.user_id != user_id:
        raise PermissionError("Not authorized")
    return task
```

### 3. Return Meaningful Data
Don't just return success/failure - return useful information.

```python
# ❌ BAD
return {"success": True}

# ✅ GOOD
return {
    "task_id": 123,
    "status": "completed",
    "title": "Task title",
    "completed_at": "2024-01-01T12:00:00Z"
}
```

### 4. Use Type Hints
Help with validation and documentation.

```python
from typing import Optional, Literal

@server.tool()
async def list_tasks(
    user_id: str,
    status: Literal["all", "pending", "completed"] = "all",
    limit: int = 50,
    offset: int = 0
) -> list[dict]:
    """Type hints make intent clear"""
    pass
```

### 5. Log Tool Execution

```python
import logging

logger = logging.getLogger(__name__)

@server.tool()
async def add_task(user_id: str, title: str, session: Session):
    logger.info(f"add_task called by {user_id}: {title}")
    
    try:
        # Implementation
        result = ...
        logger.info(f"Task {result['task_id']} created successfully")
        return result
    except Exception as e:
        logger.error(f"Failed to create task: {e}", exc_info=True)
        raise
```

---

## Common Patterns

### Pattern: Ownership Verification

```python
def verify_ownership(task: Task, user_id: str):
    """Reusable ownership check"""
    if task.user_id != user_id:
        raise PermissionError(
            f"User {user_id} does not have access to task {task.id}"
        )

@server.tool()
async def complete_task(user_id: str, task_id: int, session: Session):
    task = session.get(Task, task_id)
    if not task:
        raise ValueError(f"Task {task_id} not found")
    
    verify_ownership(task, user_id)  # Reusable
    
    task.completed = True
    session.commit()
    return {"status": "completed"}
```

### Pattern: Pagination

```python
@server.tool()
async def list_tasks(
    user_id: str,
    limit: int = 50,
    offset: int = 0,
    session: Session = None
) -> dict:
    """List tasks with pagination"""
    
    # Query with pagination
    query = (
        select(Task)
        .where(Task.user_id == user_id)
        .order_by(Task.created_at.desc())
        .limit(limit)
        .offset(offset)
    )
    
    tasks = session.exec(query).all()
    
    # Count total
    count_query = select(func.count(Task.id)).where(Task.user_id == user_id)
    total = session.exec(count_query).one()
    
    return {
        "tasks": [task.dict() for task in tasks],
        "total": total,
        "limit": limit,
        "offset": offset,
        "has_more": (offset + limit) < total
    }
```

---

## Troubleshooting

### Issue: Tool not being called by agent

**Check**:
1. Tool description is clear
2. Parameter names are descriptive
3. System prompt mentions the tool

```python
# ❌ BAD description
@server.tool()
async def do_thing(x: str):
    """Does something"""
    pass

# ✅ GOOD description
@server.tool()
async def add_task(title: str, description: str = None):
    """
    Create a new task with a title and optional description.
    Use this when the user wants to add, create, or remember something.
    """
    pass
```

### Issue: Database session errors

**Solution**: Use dependency injection

```python
from contextlib import contextmanager

@contextmanager
def get_db_session():
    with Session(engine) as session:
        yield session

@server.tool()
async def add_task(title: str):
    with get_db_session() as session:
        task = Task(title=title)
        session.add(task)
        session.commit()
        return {"task_id": task.id}
```

---

## Example: Complete MCP Server

```python
# app/mcp/server.py

from mcp.server import Server
from sqlmodel import Session
from app.db import get_db_session
from app.models import Task
import logging

logger = logging.getLogger(__name__)
server = Server("todo-chatbot-mcp")

@server.tool()
async def add_task(user_id: str, title: str, description: str = None):
    """Create a new task"""
    with get_db_session() as session:
        task = Task(
            user_id=user_id,
            title=title.strip(),
            description=description
        )
        session.add(task)
        session.commit()
        session.refresh(task)
        
        logger.info(f"Created task {task.id} for user {user_id}")
        
        return {
            "task_id": task.id,
            "status": "created",
            "title": task.title
        }

@server.tool()
async def list_tasks(user_id: str, status: str = "all"):
    """List user's tasks"""
    with get_db_session() as session:
        query = select(Task).where(Task.user_id == user_id)
        
        if status == "pending":
            query = query.where(Task.completed == False)
        elif status == "completed":
            query = query.where(Task.completed == True)
        
        tasks = session.exec(query).all()
        
        return [
            {
                "id": task.id,
                "title": task.title,
                "description": task.description,
                "completed": task.completed,
                "created_at": task.created_at.isoformat()
            }
            for task in tasks
        ]

# ... more tools

if __name__ == "__main__":
    server.run()
```

---

**Remember**: MCP tools are the bridge between your AI agent and your application. Keep them simple, stateless, and well-documented!
