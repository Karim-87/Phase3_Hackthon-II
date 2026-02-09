---
name: ai-chatbot
description: "Build AI-powered chatbots with natural language understanding and conversation management. Use this skill for building chatbots, implementing conversation flows, integrating AI models, and managing chat context. Triggers: 'chatbot', 'conversational AI', 'chat interface', 'natural language', 'conversation management'."
license: MIT
---

# AI Chatbot Implementation

## Overview

Build intelligent chatbots that understand natural language and maintain conversation context through database-backed state management.

---

## Core Components

### 1. Conversation Models

```python
from sqlmodel import SQLModel, Field
from datetime import datetime
from typing import Optional

class Conversation(SQLModel, table=True):
    """Represents a chat conversation"""
    __tablename__ = "conversations"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str = Field(index=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class Message(SQLModel, table=True):
    """Individual messages in a conversation"""
    __tablename__ = "messages"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    conversation_id: int = Field(foreign_key="conversations.id", index=True)
    user_id: str = Field(index=True)
    role: str = Field(max_length=20)  # "user" or "assistant"
    content: str
    tool_calls: Optional[str] = Field(default=None)  # JSON string
    created_at: datetime = Field(default_factory=datetime.utcnow)
```

---

### 2. Chat API Endpoint

```python
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session
from pydantic import BaseModel
from typing import Optional, List, Dict, Any

router = APIRouter()

class ChatRequest(BaseModel):
    conversation_id: Optional[int] = None
    message: str

class ToolCall(BaseModel):
    tool: str
    parameters: Dict[str, Any]
    result: Any

class ChatResponse(BaseModel):
    conversation_id: int
    response: str
    tool_calls: List[ToolCall] = []

@router.post("/{user_id}/chat", response_model=ChatResponse)
async def chat(
    user_id: str,
    request: ChatRequest,
    db: Session = Depends(get_db)
):
    """
    Chat endpoint with AI agent
    
    Flow:
    1. Get/create conversation
    2. Fetch history
    3. Store user message
    4. Process with AI
    5. Store AI response
    6. Return response
    """
    
    # Initialize services
    conversation_service = ConversationService(db)
    agent_service = AgentService()
    
    # Get or create conversation
    conversation = conversation_service.get_or_create(
        user_id, request.conversation_id
    )
    
    # Get conversation history
    history = conversation_service.get_history(conversation.id)
    
    # Store user message
    conversation_service.add_message(
        conversation.id, user_id, "user", request.message
    )
    
    # Process with AI agent
    agent_response = await agent_service.process_message(
        user_id=user_id,
        message=request.message,
        conversation_history=history
    )
    
    # Store assistant response
    conversation_service.add_message(
        conversation.id,
        user_id,
        "assistant",
        agent_response["response"],
        tool_calls=agent_response.get("tool_calls")
    )
    
    # Return response
    return ChatResponse(
        conversation_id=conversation.id,
        response=agent_response["response"],
        tool_calls=agent_response.get("tool_calls", [])
    )
```

---

### 3. Conversation Service

```python
from sqlmodel import Session, select
from app.models import Conversation, Message
from typing import Optional, List
import json

class ConversationService:
    """Manage conversations and messages"""
    
    def __init__(self, session: Session):
        self.session = session
    
    def get_or_create(
        self,
        user_id: str,
        conversation_id: Optional[int] = None
    ) -> Conversation:
        """Get existing or create new conversation"""
        
        # Try to get existing
        if conversation_id:
            conversation = self.session.get(Conversation, conversation_id)
            if conversation:
                # Verify ownership
                if conversation.user_id != user_id:
                    raise PermissionError("Unauthorized")
                
                # Update timestamp
                conversation.updated_at = datetime.utcnow()
                self.session.add(conversation)
                self.session.commit()
                
                return conversation
        
        # Create new
        conversation = Conversation(user_id=user_id)
        self.session.add(conversation)
        self.session.commit()
        self.session.refresh(conversation)
        
        return conversation
    
    def add_message(
        self,
        conversation_id: int,
        user_id: str,
        role: str,
        content: str,
        tool_calls: Optional[List[Dict]] = None
    ) -> Message:
        """Add message to conversation"""
        
        # Validate role
        if role not in ["user", "assistant", "system"]:
            raise ValueError(f"Invalid role: {role}")
        
        # Create message
        message = Message(
            conversation_id=conversation_id,
            user_id=user_id,
            role=role,
            content=content,
            tool_calls=json.dumps(tool_calls) if tool_calls else None
        )
        
        self.session.add(message)
        self.session.commit()
        self.session.refresh(message)
        
        return message
    
    def get_history(
        self,
        conversation_id: int,
        limit: int = 50
    ) -> List[Message]:
        """Get conversation history"""
        
        query = (
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.created_at)
            .limit(limit)
        )
        
        return self.session.exec(query).all()
    
    def get_conversation(
        self,
        conversation_id: int,
        user_id: str
    ) -> Optional[Conversation]:
        """Get conversation if user owns it"""
        
        conversation = self.session.get(Conversation, conversation_id)
        
        if not conversation:
            return None
        
        if conversation.user_id != user_id:
            raise PermissionError("Unauthorized")
        
        return conversation
    
    def list_conversations(
        self,
        user_id: str,
        limit: int = 20
    ) -> List[Conversation]:
        """List user's conversations"""
        
        query = (
            select(Conversation)
            .where(Conversation.user_id == user_id)
            .order_by(Conversation.updated_at.desc())
            .limit(limit)
        )
        
        return self.session.exec(query).all()
```

---

### 4. AI Agent Service

```python
from openai import OpenAI
from app.core.config import settings
from typing import List, Dict, Any
import logging

logger = logging.getLogger(__name__)

class AgentService:
    """AI Agent with tool calling"""
    
    def __init__(self):
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        self.system_prompt = self._build_system_prompt()
    
    def _build_system_prompt(self) -> str:
        """Build system prompt for agent"""
        return """You are a helpful task management assistant.

You can help users:
- Add tasks ("Add a task to buy groceries")
- List tasks ("Show me my tasks", "What's pending?")
- Complete tasks ("Mark task 3 as done")
- Delete tasks ("Delete the meeting task")
- Update tasks ("Change task 1 to 'Call mom tonight'")

Available tools:
1. add_task(title, description) - Create a new task
2. list_tasks(status) - List tasks (all/pending/completed)
3. complete_task(task_id) - Mark task as complete
4. delete_task(task_id) - Delete a task
5. update_task(task_id, title, description) - Update task

Always be friendly and confirm actions clearly."""
    
    async def process_message(
        self,
        user_id: str,
        message: str,
        conversation_history: List[Message],
        tools: List[Dict] = None
    ) -> Dict[str, Any]:
        """
        Process user message with AI agent
        
        Args:
            user_id: User identifier
            message: Current user message
            conversation_history: Previous messages from DB
            tools: Available MCP tools
        
        Returns:
            Dict with response and tool_calls
        """
        
        # Build messages array
        messages = [{"role": "system", "content": self.system_prompt}]
        
        # Add conversation history
        for msg in conversation_history:
            messages.append({
                "role": msg.role,
                "content": msg.content
            })
        
        # Add current message (already added to DB, but need for AI)
        messages.append({
            "role": "user",
            "content": message
        })
        
        logger.info(f"Processing message for user {user_id}")
        
        try:
            # Call OpenAI with tools
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=messages,
                tools=tools or self._get_default_tools(),
                tool_choice="auto",
                temperature=0.7
            )
            
            # Extract assistant message
            assistant_message = response.choices[0].message
            
            # Handle tool calls
            tool_calls_results = []
            if assistant_message.tool_calls:
                logger.info(f"Agent called {len(assistant_message.tool_calls)} tools")
                
                for tool_call in assistant_message.tool_calls:
                    result = await self._execute_tool(
                        tool_call,
                        user_id
                    )
                    tool_calls_results.append(result)
            
            return {
                "response": assistant_message.content or "Task completed.",
                "tool_calls": tool_calls_results
            }
            
        except Exception as e:
            logger.error(f"Error processing message: {e}", exc_info=True)
            raise
    
    def _get_default_tools(self) -> List[Dict]:
        """Define default tools"""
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
                                "description": "Task description (optional)"
                            }
                        },
                        "required": ["title"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "list_tasks",
                    "description": "List user's tasks",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "status": {
                                "type": "string",
                                "enum": ["all", "pending", "completed"],
                                "description": "Filter by status"
                            }
                        }
                    }
                }
            },
            # ... more tools
        ]
    
    async def _execute_tool(
        self,
        tool_call,
        user_id: str
    ) -> Dict[str, Any]:
        """Execute MCP tool"""
        
        import json
        from app.mcp.tools import (
            add_task, list_tasks, complete_task,
            delete_task, update_task
        )
        
        tool_name = tool_call.function.name
        parameters = json.loads(tool_call.function.arguments)
        
        # Add user_id to all tool calls
        parameters["user_id"] = user_id
        
        logger.info(f"Executing tool: {tool_name} with params: {parameters}")
        
        # Execute appropriate tool
        if tool_name == "add_task":
            result = await add_task(**parameters)
        elif tool_name == "list_tasks":
            result = await list_tasks(**parameters)
        elif tool_name == "complete_task":
            result = await complete_task(**parameters)
        elif tool_name == "delete_task":
            result = await delete_task(**parameters)
        elif tool_name == "update_task":
            result = await update_task(**parameters)
        else:
            raise ValueError(f"Unknown tool: {tool_name}")
        
        return {
            "tool": tool_name,
            "parameters": parameters,
            "result": result
        }
```

---

## Natural Language Understanding Patterns

### Intent Recognition

The AI agent automatically recognizes user intent:

```python
# User says:
"Add a task to buy groceries"
# Agent calls: add_task(title="Buy groceries")

"Show me all my tasks"
# Agent calls: list_tasks(status="all")

"What's pending?"
# Agent calls: list_tasks(status="pending")

"Mark task 3 as complete"
# Agent calls: complete_task(task_id=3)

"Delete the meeting task"
# Agent calls: list_tasks() then delete_task(task_id=X)
```

### Multi-Step Operations

Agent can chain multiple tool calls:

```python
# User: "Delete the meeting task"
# Agent:
# 1. Calls list_tasks() to find "meeting" task
# 2. Calls delete_task(task_id=X) with found ID
# 3. Responds: "I've deleted the meeting task."
```

---

## Response Formatting

### Success Responses

```python
# After adding task
"I've added 'Buy groceries' to your tasks. ✓"

# After listing tasks
"Here are your 3 pending tasks:
1. Buy groceries
2. Call mom
3. Finish report"

# After completing task
"Great! I've marked 'Buy groceries' as complete. ✓"
```

### Error Responses

```python
# Task not found
"I couldn't find a task with ID 5. Would you like to see your task list?"

# Already completed
"Task 3 is already marked as complete."

# Clarification needed
"Which task would you like to update? Please provide the task ID or title."
```

---

## Testing Chat Flow

```python
import pytest
from fastapi.testclient import TestClient
from app.main import app

@pytest.fixture
def client():
    return TestClient(app)

def test_conversation_flow(client):
    """Test complete conversation"""
    
    # Start conversation
    response = client.post("/api/testuser/chat", json={
        "message": "Add a task to buy groceries"
    })
    
    assert response.status_code == 200
    data = response.json()
    assert "conversation_id" in data
    assert "Buy groceries" in data["response"]
    
    conversation_id = data["conversation_id"]
    
    # Continue conversation
    response = client.post("/api/testuser/chat", json={
        "conversation_id": conversation_id,
        "message": "Show me my tasks"
    })
    
    assert response.status_code == 200
    data = response.json()
    assert data["conversation_id"] == conversation_id
    assert "Buy groceries" in data["response"]
    
    # Complete task
    response = client.post("/api/testuser/chat", json={
        "conversation_id": conversation_id,
        "message": "Mark the first task as done"
    })
    
    assert response.status_code == 200
    assert "complete" in data["response"].lower()

def test_conversation_context(client):
    """Test conversation maintains context"""
    
    # First message
    response = client.post("/api/testuser/chat", json={
        "message": "Add a task to call John"
    })
    conversation_id = response.json()["conversation_id"]
    
    # Reference previous message
    response = client.post("/api/testuser/chat", json={
        "conversation_id": conversation_id,
        "message": "Actually, make that call John at 3pm"
    })
    
    # Agent should understand "that" refers to the task just created
    assert response.status_code == 200
```

---

## Conversation Management Features

### Get Conversation

```python
@router.get("/{user_id}/conversations/{conversation_id}")
async def get_conversation(
    user_id: str,
    conversation_id: int,
    db: Session = Depends(get_db)
):
    """Get conversation with messages"""
    
    service = ConversationService(db)
    
    conversation = service.get_conversation(conversation_id, user_id)
    if not conversation:
        raise HTTPException(404, "Conversation not found")
    
    messages = service.get_history(conversation_id)
    
    return {
        "conversation": conversation,
        "messages": [
            {
                "role": msg.role,
                "content": msg.content,
                "created_at": msg.created_at.isoformat()
            }
            for msg in messages
        ]
    }
```

### List Conversations

```python
@router.get("/{user_id}/conversations")
async def list_conversations(
    user_id: str,
    db: Session = Depends(get_db)
):
    """List user's conversations"""
    
    service = ConversationService(db)
    conversations = service.list_conversations(user_id)
    
    return {
        "conversations": [
            {
                "id": conv.id,
                "created_at": conv.created_at.isoformat(),
                "updated_at": conv.updated_at.isoformat()
            }
            for conv in conversations
        ]
    }
```

---

## Best Practices

### 1. Always Include System Prompt

```python
system_prompt = """You are [role description].

You can help with:
- [capability 1]
- [capability 2]

Available tools:
1. [tool_name] - [description]

Guidelines:
- Be friendly and helpful
- Confirm actions clearly
- Ask for clarification when needed
"""
```

### 2. Limit Conversation History

```python
# Don't send entire history for long conversations
def get_recent_history(conversation_id: int, limit: int = 20):
    """Get recent messages only"""
    query = (
        select(Message)
        .where(Message.conversation_id == conversation_id)
        .order_by(Message.created_at.desc())
        .limit(limit)
    )
    messages = session.exec(query).all()
    return list(reversed(messages))  # Reverse to chronological
```

### 3. Handle Tool Failures Gracefully

```python
try:
    result = await execute_tool(tool_call, user_id)
except ValueError as e:
    # Resource not found
    result = {
        "error": str(e),
        "suggestion": "Would you like to see your task list?"
    }
except PermissionError as e:
    # Not authorized
    result = {
        "error": "You don't have permission to perform this action"
    }
```

### 4. Log Everything

```python
logger.info(f"User {user_id} started conversation")
logger.info(f"Processing message: {message[:50]}...")
logger.info(f"Agent called tools: {tool_names}")
logger.info(f"Response sent: {response[:50]}...")
```

---

## Advanced: Streaming Responses

```python
from fastapi.responses import StreamingResponse

@router.post("/{user_id}/chat/stream")
async def chat_stream(
    user_id: str,
    request: ChatRequest,
    db: Session = Depends(get_db)
):
    """Stream chat responses"""
    
    async def generate():
        # Setup (same as regular chat)
        conversation_service = ConversationService(db)
        agent_service = AgentService()
        
        conversation = conversation_service.get_or_create(
            user_id, request.conversation_id
        )
        history = conversation_service.get_history(conversation.id)
        
        # Store user message
        conversation_service.add_message(
            conversation.id, user_id, "user", request.message
        )
        
        # Stream response
        full_response = ""
        async for chunk in agent_service.stream_message(
            user_id, request.message, history
        ):
            full_response += chunk
            yield f"data: {json.dumps({'chunk': chunk})}

"
        
        # Store complete response
        conversation_service.add_message(
            conversation.id, user_id, "assistant", full_response
        )
        
        yield f"data: {json.dumps({'done': True})}

"
    
    return StreamingResponse(
        generate(),
        media_type="text/event-stream"
    )
```

---

**Remember**: Good chatbots understand intent, maintain context, and provide helpful responses!
