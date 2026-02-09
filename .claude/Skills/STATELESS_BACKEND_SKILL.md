---
name: stateless-backend
description: "Build stateless backend applications that are horizontally scalable and resilient. Use this skill when building APIs, chat endpoints, or any backend service that needs to be stateless with database-backed state. Triggers: 'stateless', 'horizontal scaling', 'scalable backend', 'no server state', 'database-backed state'."
license: MIT
---

# Stateless Backend Architecture

## Overview

A **stateless backend** doesn't store any user or session data in memory. All state is persisted to a database or external storage. This makes your application:

- **Horizontally Scalable**: Add more servers without worrying about which user is on which server
- **Resilient**: Server crashes don't lose data
- **Load Balancer Friendly**: Any request can go to any server

## Key Principle

```
Request → Process → Store to DB → Respond → Forget Everything
```

The server should have **NO MEMORY** of previous requests.

---

## Quick Comparison

### ❌ Stateful (Bad for Scalability)

```python
# DON'T DO THIS
conversations = {}  # Stored in memory!

@app.post("/chat")
async def chat(user_id: str, message: str):
    if user_id not in conversations:
        conversations[user_id] = []
    
    conversations[user_id].append(message)  # Lost on restart!
    
    response = process_message(conversations[user_id])
    conversations[user_id].append(response)
    
    return {"response": response}
```

**Problems**:
- Server restart = data loss
- User A on Server 1, User A's next request on Server 2 = conversation not found
- Can't scale horizontally

### ✅ Stateless (Good for Scalability)

```python
# DO THIS
@app.post("/chat")
async def chat(
    user_id: str, 
    conversation_id: int,
    message: str,
    db: Session = Depends(get_db)
):
    # 1. Fetch conversation history from DB
    conversation = get_conversation(conversation_id, db)
    history = get_messages(conversation_id, db)
    
    # 2. Store new message in DB
    store_message(conversation_id, "user", message, db)
    
    # 3. Process with history
    response = process_message(message, history)
    
    # 4. Store response in DB
    store_message(conversation_id, "assistant", response, db)
    
    # 5. Return response
    return {"response": response}
    
    # 6. Function ends, all local variables destroyed
    # Server remembers NOTHING
```

**Benefits**:
- Server restart = no data loss (it's all in DB)
- Any server can handle any request
- Can add more servers easily

---

## Stateless Chat Endpoint Pattern

### Complete Example

```python
from fastapi import FastAPI, Depends, HTTPException
from sqlmodel import Session, select
from pydantic import BaseModel
from typing import Optional, List

app = FastAPI()

# Request/Response models
class ChatRequest(BaseModel):
    conversation_id: Optional[int] = None
    message: str

class ChatResponse(BaseModel):
    conversation_id: int
    response: str

# Database models (see database section)
class Conversation(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

class Message(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    conversation_id: int
    role: str  # "user" or "assistant"
    content: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

# Stateless endpoint
@app.post("/api/{user_id}/chat", response_model=ChatResponse)
async def chat(
    user_id: str,
    request: ChatRequest,
    db: Session = Depends(get_db)
):
    """
    STATELESS CHAT ENDPOINT
    
    Flow:
    1. Get or create conversation
    2. Fetch history from DB
    3. Store user message in DB
    4. Process message
    5. Store response in DB
    6. Return response
    7. Forget everything
    """
    
    # Step 1: Get or create conversation
    conversation = get_or_create_conversation(
        user_id=user_id,
        conversation_id=request.conversation_id,
        db=db
    )
    
    # Step 2: Fetch history from database
    history = fetch_conversation_history(conversation.id, db)
    
    # Step 3: Store user message
    store_message(
        conversation_id=conversation.id,
        role="user",
        content=request.message,
        db=db
    )
    
    # Step 4: Process message (stateless function)
    response_text = await process_message(
        message=request.message,
        history=history
    )
    
    # Step 5: Store assistant response
    store_message(
        conversation_id=conversation.id,
        role="assistant",
        content=response_text,
        db=db
    )
    
    # Step 6: Return response
    return ChatResponse(
        conversation_id=conversation.id,
        response=response_text
    )
    
    # Step 7: Function ends
    # All local variables destroyed
    # Server maintains NO state

# Helper functions (all stateless)
def get_or_create_conversation(
    user_id: str,
    conversation_id: Optional[int],
    db: Session
) -> Conversation:
    """Get existing or create new conversation"""
    
    if conversation_id:
        conversation = db.get(Conversation, conversation_id)
        if conversation and conversation.user_id == user_id:
            return conversation
    
    # Create new
    conversation = Conversation(user_id=user_id)
    db.add(conversation)
    db.commit()
    db.refresh(conversation)
    
    return conversation

def fetch_conversation_history(
    conversation_id: int,
    db: Session,
    limit: int = 50
) -> List[Message]:
    """Fetch messages from database"""
    
    query = (
        select(Message)
        .where(Message.conversation_id == conversation_id)
        .order_by(Message.created_at)
        .limit(limit)
    )
    
    return db.exec(query).all()

def store_message(
    conversation_id: int,
    role: str,
    content: str,
    db: Session
) -> Message:
    """Store message in database"""
    
    message = Message(
        conversation_id=conversation_id,
        role=role,
        content=content
    )
    
    db.add(message)
    db.commit()
    db.refresh(message)
    
    return message

async def process_message(
    message: str,
    history: List[Message]
) -> str:
    """
    Process message with AI
    
    IMPORTANT: This is stateless!
    - Takes history as parameter (from DB)
    - Doesn't store anything
    - Just processes and returns
    """
    
    # Build message array
    messages = [
        {"role": msg.role, "content": msg.content}
        for msg in history
    ]
    messages.append({"role": "user", "content": message})
    
    # Call AI (OpenAI, etc.)
    response = await ai_client.chat.completions.create(
        model="gpt-4",
        messages=messages
    )
    
    return response.choices[0].message.content
```

---

## Database Session Management

### Pattern: Dependency Injection

```python
from sqlmodel import Session, create_engine
from contextlib import contextmanager

# Create engine (one per application)
engine = create_engine(
    DATABASE_URL,
    pool_size=5,
    max_overflow=10,
    pool_pre_ping=True  # Verify connections
)

# FastAPI dependency
def get_db() -> Generator[Session, None, None]:
    """Provide database session for each request"""
    with Session(engine) as session:
        yield session
    # Session automatically closed after request

# Use in endpoints
@app.post("/endpoint")
async def endpoint(db: Session = Depends(get_db)):
    # db is a new session for this request
    # Will be closed when function ends
    pass
```

### Pattern: Context Manager for Testing

```python
@contextmanager
def get_test_db():
    """Create in-memory database for tests"""
    engine = create_engine("sqlite:///:memory:")
    SQLModel.metadata.create_all(engine)
    
    with Session(engine) as session:
        yield session
```

---

## Service Layer Pattern

Keep business logic in services, not endpoints.

```python
# app/services/conversation_service.py

from sqlmodel import Session
from app.models import Conversation, Message
from typing import Optional, List

class ConversationService:
    """Stateless service for conversation management"""
    
    def __init__(self, session: Session):
        # Only store database session
        self.session = session
        # NO other state!
    
    def get_or_create(
        self,
        user_id: str,
        conversation_id: Optional[int] = None
    ) -> Conversation:
        """Get existing or create new conversation"""
        
        if conversation_id:
            conversation = self.session.get(Conversation, conversation_id)
            if conversation:
                if conversation.user_id != user_id:
                    raise PermissionError("Not authorized")
                return conversation
        
        conversation = Conversation(user_id=user_id)
        self.session.add(conversation)
        self.session.commit()
        self.session.refresh(conversation)
        
        return conversation
    
    def add_message(
        self,
        conversation_id: int,
        role: str,
        content: str
    ) -> Message:
        """Add message to conversation"""
        
        message = Message(
            conversation_id=conversation_id,
            role=role,
            content=content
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

# Use in endpoint
@app.post("/chat")
async def chat(
    user_id: str,
    request: ChatRequest,
    db: Session = Depends(get_db)
):
    # Create service instance per request
    conversation_service = ConversationService(db)
    
    # Use service
    conversation = conversation_service.get_or_create(
        user_id, request.conversation_id
    )
    
    history = conversation_service.get_history(conversation.id)
    
    # Service instance destroyed when function ends
    return {"response": "..."}
```

---

## Agent Service Pattern

Keep AI agent logic stateless.

```python
# app/services/agent_service.py

from openai import OpenAI
from typing import List, Dict, Any

class AgentService:
    """Stateless agent service"""
    
    def __init__(self, api_key: str):
        self.client = OpenAI(api_key=api_key)
        # NO conversation history stored here!
    
    async def process_message(
        self,
        message: str,
        conversation_history: List[Dict[str, str]],
        tools: List[Dict] = None
    ) -> Dict[str, Any]:
        """
        Process message with agent
        
        Args:
            message: Current user message
            conversation_history: Full history from DB
            tools: Available MCP tools
        
        Returns:
            Response with tool calls
        """
        
        # Build messages array (from history parameter)
        messages = conversation_history.copy()
        messages.append({"role": "user", "content": message})
        
        # Call OpenAI
        response = self.client.chat.completions.create(
            model="gpt-4",
            messages=messages,
            tools=tools,
            tool_choice="auto"
        )
        
        # Extract response
        assistant_message = response.choices[0].message
        
        # Handle tool calls
        tool_results = []
        if assistant_message.tool_calls:
            for tool_call in assistant_message.tool_calls:
                # Execute tool (tool is also stateless!)
                result = await execute_tool(tool_call)
                tool_results.append(result)
        
        return {
            "response": assistant_message.content,
            "tool_calls": tool_results
        }
        
        # Function ends, messages array is destroyed
        # Agent remembers NOTHING

# Use in endpoint
@app.post("/chat")
async def chat(
    message: str,
    conversation_id: int,
    db: Session = Depends(get_db)
):
    # Get history from DB
    history = get_conversation_history(conversation_id, db)
    
    # Convert to agent format
    history_for_agent = [
        {"role": msg.role, "content": msg.content}
        for msg in history
    ]
    
    # Create agent service (new instance per request)
    agent_service = AgentService(api_key=settings.OPENAI_API_KEY)
    
    # Process (agent gets history as parameter)
    result = await agent_service.process_message(
        message=message,
        conversation_history=history_for_agent
    )
    
    return result
```

---

## Testing Stateless Behavior

### Test: Verify No State Leakage

```python
@pytest.mark.asyncio
async def test_stateless_behavior(client, db):
    """Verify server maintains no state"""
    
    # First request
    response1 = client.post("/api/user1/chat", json={
        "message": "Hello"
    })
    conversation_id = response1.json()["conversation_id"]
    
    # Simulate server restart
    # (In tests, create new service instances)
    
    # Second request with same conversation_id
    response2 = client.post("/api/user1/chat", json={
        "conversation_id": conversation_id,
        "message": "Continue conversation"
    })
    
    # Should still work!
    assert response2.status_code == 200
    assert response2.json()["conversation_id"] == conversation_id

@pytest.mark.asyncio
async def test_parallel_requests(client, db):
    """Verify no conflicts from parallel requests"""
    
    import asyncio
    
    async def make_request(user_id: str):
        return client.post(f"/api/{user_id}/chat", json={
            "message": "Test"
        })
    
    # Multiple simultaneous requests
    results = await asyncio.gather(
        make_request("user1"),
        make_request("user2"),
        make_request("user1"),  # Same user, different request
    )
    
    # All should succeed
    assert all(r.status_code == 200 for r in results)
```

---

## Common Anti-Patterns to Avoid

### ❌ Anti-Pattern 1: Storing State in Module-Level Variables

```python
# DON'T DO THIS
user_sessions = {}

@app.post("/chat")
async def chat(user_id: str, message: str):
    if user_id not in user_sessions:
        user_sessions[user_id] = []  # BAD!
    # ...
```

### ❌ Anti-Pattern 2: Storing State in Class Attributes

```python
# DON'T DO THIS
class ChatService:
    conversations = {}  # BAD! Shared across all requests
    
    def process(self, user_id: str, message: str):
        if user_id not in self.conversations:
            self.conversations[user_id] = []  # BAD!
```

### ❌ Anti-Pattern 3: Using Global Variables

```python
# DON'T DO THIS
current_conversation = None  # BAD!

@app.post("/chat")
async def chat(message: str):
    global current_conversation
    current_conversation = process(message)  # BAD!
```

### ✅ Correct Pattern: Always Use Database

```python
# DO THIS
@app.post("/chat")
async def chat(
    user_id: str,
    message: str,
    db: Session = Depends(get_db)
):
    # All state from database
    conversation = get_from_db(user_id, db)
    history = get_from_db(conversation.id, db)
    
    # Process
    response = process(message, history)
    
    # Save to database
    save_to_db(conversation.id, response, db)
    
    return {"response": response}
```

---

## Horizontal Scaling

With stateless design, you can scale horizontally:

```
Load Balancer
     │
     ├─── Server 1 (Stateless)
     │         │
     ├─── Server 2 (Stateless)
     │         │
     └─── Server 3 (Stateless)
               │
          Database
       (Single source of truth)
```

User's request can go to ANY server because:
- No state in servers
- All state in database
- Every server can access database

---

## Configuration Pattern

Store configuration, not state.

```python
# ✅ GOOD - Configuration (doesn't change per request)
class Settings(BaseSettings):
    DATABASE_URL: str
    OPENAI_API_KEY: str
    MAX_HISTORY_LENGTH: int = 50
    
    class Config:
        env_file = ".env"

settings = Settings()

# Use in endpoint
@app.post("/chat")
async def chat(db: Session = Depends(get_db)):
    # Using configuration is fine
    max_length = settings.MAX_HISTORY_LENGTH
    
    # But don't store request-specific data in settings!
```

---

## Caching (If Needed)

If you need caching for performance, use external cache (Redis), not in-memory.

```python
from redis import Redis

# External cache
redis_client = Redis(host='localhost', port=6379)

@app.get("/user/{user_id}/profile")
async def get_profile(user_id: str, db: Session = Depends(get_db)):
    # Try cache first
    cached = redis_client.get(f"profile:{user_id}")
    if cached:
        return json.loads(cached)
    
    # Fetch from database
    profile = fetch_profile(user_id, db)
    
    # Store in cache
    redis_client.setex(
        f"profile:{user_id}",
        3600,  # 1 hour
        json.dumps(profile)
    )
    
    return profile
```

Note: Cache is external (Redis), not in server memory!

---

## Checklist for Stateless Design

- [ ] No module-level variables storing request data
- [ ] No class attributes storing user/session data
- [ ] All conversation history from database
- [ ] All user data from database
- [ ] Service instances created per request
- [ ] Database session injected via dependency
- [ ] Can restart server without data loss
- [ ] Can add more servers easily
- [ ] Tests verify stateless behavior

---

## Example: Complete Stateless Application

```python
# main.py
from fastapi import FastAPI, Depends
from sqlmodel import Session
from app.db import get_db
from app.services import ConversationService, AgentService
from app.models import ChatRequest, ChatResponse
from app.config import settings

app = FastAPI()

@app.post("/api/{user_id}/chat", response_model=ChatResponse)
async def chat(
    user_id: str,
    request: ChatRequest,
    db: Session = Depends(get_db)
):
    """
    COMPLETELY STATELESS
    
    Every request:
    1. Creates new service instances
    2. Fetches data from database
    3. Processes
    4. Saves to database
    5. Returns response
    6. Destroys all local state
    """
    
    # Create service instances (new per request)
    conversation_service = ConversationService(db)
    agent_service = AgentService(settings.OPENAI_API_KEY)
    
    # Get or create conversation
    conversation = conversation_service.get_or_create(
        user_id=user_id,
        conversation_id=request.conversation_id
    )
    
    # Get history from database
    history = conversation_service.get_history(conversation.id)
    
    # Store user message
    conversation_service.add_message(
        conversation_id=conversation.id,
        role="user",
        content=request.message
    )
    
    # Process with agent (stateless)
    history_for_agent = [
        {"role": msg.role, "content": msg.content}
        for msg in history
    ]
    
    agent_response = await agent_service.process_message(
        message=request.message,
        conversation_history=history_for_agent
    )
    
    # Store assistant response
    conversation_service.add_message(
        conversation_id=conversation.id,
        role="assistant",
        content=agent_response["response"]
    )
    
    # Return response
    return ChatResponse(
        conversation_id=conversation.id,
        response=agent_response["response"],
        tool_calls=agent_response.get("tool_calls", [])
    )
    
    # Function ends
    # conversation_service destroyed
    # agent_service destroyed
    # history destroyed
    # All local variables destroyed
    # Server remembers NOTHING

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

---

**Remember**: Stateless = Scalable. Store nothing in memory, fetch everything from database, save everything to database.
