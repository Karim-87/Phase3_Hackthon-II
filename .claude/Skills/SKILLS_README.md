# Project Skills for Todo AI Chatbot
## Custom Skills for Claude Code Agent

---

## 📚 Skills Overview

Aapke project ke liye **4 specialized skills** banaye gaye hain jo Claude Code ko guide karengi:

### 1. **MCP_TOOLS_SKILL.md**
- MCP server banane ke liye
- MCP tools implement karne ke liye
- OpenAI Agents SDK ke saath integration
- **Use when**: Building MCP servers, creating tools, tool calling

### 2. **STATELESS_BACKEND_SKILL.md**
- Stateless architecture design
- Horizontal scaling patterns
- Database-backed state management
- **Use when**: Building scalable backends, chat endpoints, APIs

### 3. **AI_CHATBOT_SKILL.md**
- AI chatbot implementation
- Conversation management
- Natural language understanding
- **Use when**: Building chatbots, chat flows, agent services

### 4. **NEXTJS_CHATKIT_SKILL.md**
- Next.js + TypeScript setup
- OpenAI ChatKit integration
- Chat UI components
- **Use when**: Building frontend, chat interface, React components

---

## 🚀 How to Use with Claude Code

### Method 1: Direct Skill Reference

```
Claude Code command:

"Before starting, read the MCP_TOOLS_SKILL.md to understand how to build MCP tools.
Then implement the 5 MCP tools following the patterns in the skill."
```

### Method 2: Multi-Skill Workflow

```
Claude Code workflow:

Step 1:
"Read STATELESS_BACKEND_SKILL.md and MCP_TOOLS_SKILL.md.
Then create the stateless backend with MCP server."

Step 2:
"Read AI_CHATBOT_SKILL.md.
Then implement the agent service and conversation management."

Step 3:
"Read NEXTJS_CHATKIT_SKILL.md.
Then build the frontend chat interface."
```

### Method 3: Integrated with SpecKit Plus

```
Claude Code command:

"Read sp.constitution, sp.specify, and these skills:
- MCP_TOOLS_SKILL.md
- STATELESS_BACKEND_SKILL.md
- AI_CHATBOT_SKILL.md
- NEXTJS_CHATKIT_SKILL.md

Then implement the complete Todo AI Chatbot project following
both the specifications and the skills."
```

---

## 📋 Skill Usage by Phase

### Phase 1-2: Setup & Database
**No specific skill needed** (follow sp.tasks)

### Phase 3: MCP Server
**Skills to read**:
- `MCP_TOOLS_SKILL.md` - MCP tool patterns
- `STATELESS_BACKEND_SKILL.md` - Stateless design

**Prompt**:
```
"Read MCP_TOOLS_SKILL.md and STATELESS_BACKEND_SKILL.md.
Implement all 5 MCP tools (add_task, list_tasks, complete_task, 
delete_task, update_task) following the patterns in these skills.
Ensure all tools are stateless and database-backed."
```

### Phase 4: Agent Integration
**Skills to read**:
- `AI_CHATBOT_SKILL.md` - Agent service patterns
- `STATELESS_BACKEND_SKILL.md` - Service layer patterns

**Prompt**:
```
"Read AI_CHATBOT_SKILL.md and implement the AgentService
that integrates OpenAI Agents SDK with our MCP tools.
Follow the stateless patterns from STATELESS_BACKEND_SKILL.md."
```

### Phase 5: API Layer
**Skills to read**:
- `STATELESS_BACKEND_SKILL.md` - Stateless endpoint patterns
- `AI_CHATBOT_SKILL.md` - Chat endpoint patterns

**Prompt**:
```
"Read STATELESS_BACKEND_SKILL.md section on Chat Endpoints.
Implement the POST /api/{user_id}/chat endpoint following
the stateless pattern. Ensure conversation persistence."
```

### Phase 6: Frontend
**Skills to read**:
- `NEXTJS_CHATKIT_SKILL.md` - Complete frontend guide

**Prompt**:
```
"Read NEXTJS_CHATKIT_SKILL.md and implement the complete
Next.js frontend with ChatKit integration. Include all
components: Chat, MessageList, MessageInput, etc."
```

---

## 🎯 Skill-Specific Prompts

### For MCP Tools

```
"I need to create MCP tools for task management.

Please read MCP_TOOLS_SKILL.md and implement:
1. add_task(user_id, title, description?)
2. list_tasks(user_id, status?)
3. complete_task(user_id, task_id)
4. delete_task(user_id, task_id)
5. update_task(user_id, task_id, title?, description?)

Follow these requirements from the skill:
- Stateless (no memory storage)
- Database-backed
- Proper error handling
- Consistent response format
- Input validation"
```

### For Stateless Backend

```
"I need to build a stateless chat endpoint.

Please read STATELESS_BACKEND_SKILL.md and implement:
- POST /api/{user_id}/chat endpoint
- Conversation service (database-backed)
- Message storage and retrieval
- No server state

Follow the stateless pattern:
1. Fetch from DB
2. Process
3. Save to DB
4. Return response
5. Forget everything"
```

### For AI Chatbot

```
"I need to integrate OpenAI Agents SDK with MCP tools.

Please read AI_CHATBOT_SKILL.md and implement:
- AgentService class
- Natural language understanding
- Tool calling integration
- Conversation context management

The agent should understand commands like:
- 'Add a task to buy groceries'
- 'Show me my tasks'
- 'Mark task 3 as complete'"
```

### For ChatKit Frontend

```
"I need to build a modern chat interface.

Please read NEXTJS_CHATKIT_SKILL.md and implement:
- Next.js app with TypeScript
- ChatKit integration
- Chat component
- Message components
- API client
- Authentication

Make it responsive and user-friendly."
```

---

## 🔄 Complete Project Workflow

### Step-by-Step with Skills

**Step 1: Backend Foundation**
```
"Read STATELESS_BACKEND_SKILL.md.
Set up the stateless FastAPI backend with database models."
```

**Step 2: MCP Server**
```
"Read MCP_TOOLS_SKILL.md.
Create MCP server with all 5 task management tools."
```

**Step 3: Agent Integration**
```
"Read AI_CHATBOT_SKILL.md.
Integrate OpenAI Agents SDK with MCP tools."
```

**Step 4: API Endpoint**
```
"Using patterns from STATELESS_BACKEND_SKILL.md and AI_CHATBOT_SKILL.md,
implement the chat endpoint."
```

**Step 5: Frontend**
```
"Read NEXTJS_CHATKIT_SKILL.md.
Build the complete frontend chat interface."
```

**Step 6: Integration Testing**
```
"Test the complete flow using examples from all skills."
```

---

## 📖 Skill Content Overview

### MCP_TOOLS_SKILL.md

**Covers**:
- MCP server setup (Python & TypeScript)
- CRUD operation patterns
- Stateless tool implementation
- Tool response formats
- Input validation with Pydantic
- OpenAI integration
- Testing MCP tools
- Best practices

**Key Patterns**:
```python
@server.tool()
async def add_task(input: AddTaskInput, session: Session):
    # Validate
    # Create model
    # Database operation
    # Return consistent format
```

---

### STATELESS_BACKEND_SKILL.md

**Covers**:
- Stateless vs stateful comparison
- Chat endpoint pattern
- Database session management
- Service layer pattern
- Agent service pattern
- Testing stateless behavior
- Anti-patterns to avoid
- Horizontal scaling

**Key Pattern**:
```python
@app.post("/chat")
async def chat(db: Session = Depends(get_db)):
    # Fetch from DB
    # Process
    # Save to DB
    # Return
    # Forget everything
```

---

### AI_CHATBOT_SKILL.md

**Covers**:
- Conversation models
- Chat API endpoint
- Conversation service
- AI agent service
- Natural language understanding
- Response formatting
- Multi-step operations
- Streaming responses

**Key Pattern**:
```python
class AgentService:
    async def process_message(message, history):
        # Build messages array
        # Call OpenAI with tools
        # Handle tool calls
        # Return response
```

---

### NEXTJS_CHATKIT_SKILL.md

**Covers**:
- Next.js + TypeScript setup
- ChatKit configuration
- Type definitions
- API client
- Chat components
- Message display
- Input handling
- Loading states
- Error handling
- Responsive design
- Testing

**Key Pattern**:
```typescript
export default function Chat({ userId }) {
  const [messages, setMessages] = useState([]);
  
  const handleSend = async (text) => {
    // Optimistic update
    // Send to API
    // Handle response
    // Handle errors
  };
}
```

---

## ✅ Verification Checklist

After using skills, verify:

### MCP Tools
- [ ] All 5 tools implemented
- [ ] Tools are stateless
- [ ] Database-backed operations
- [ ] Consistent response format
- [ ] Error handling in place
- [ ] Tests passing

### Stateless Backend
- [ ] No module-level state variables
- [ ] All data from/to database
- [ ] Service instances per request
- [ ] Can restart without data loss
- [ ] Horizontal scaling possible

### AI Chatbot
- [ ] Conversation persists to DB
- [ ] Natural language works
- [ ] Tool calls successful
- [ ] Multi-step operations work
- [ ] Friendly responses

### Frontend
- [ ] ChatKit integrated
- [ ] All components working
- [ ] API client functional
- [ ] Error handling in place
- [ ] Responsive on mobile

---

## 🆘 Troubleshooting with Skills

### Issue: MCP tools not working

**Solution**:
```
"Re-read the MCP_TOOLS_SKILL.md section on Tool Response Format
and Error Handling. Ensure all tools return consistent format
and handle errors properly."
```

### Issue: Server maintaining state

**Solution**:
```
"Re-read STATELESS_BACKEND_SKILL.md section on Anti-Patterns.
Check for module-level variables or class attributes storing
request data. Move all state to database."
```

### Issue: Agent not understanding commands

**Solution**:
```
"Re-read AI_CHATBOT_SKILL.md section on Natural Language Understanding
and System Prompts. Update system prompt to better describe tools."
```

### Issue: ChatKit not rendering

**Solution**:
```
"Re-read NEXTJS_CHATKIT_SKILL.md section on Domain Allowlist.
Ensure your domain is added to OpenAI's allowlist and
NEXT_PUBLIC_OPENAI_DOMAIN_KEY is set correctly."
```

---

## 💡 Best Practices from Skills

### From MCP_TOOLS_SKILL:
1. Keep tools focused (one thing well)
2. Always include user_id for security
3. Return meaningful data
4. Use type hints everywhere
5. Log tool execution

### From STATELESS_BACKEND_SKILL:
1. Store nothing in memory
2. Fetch everything from database
3. Save everything to database
4. Use dependency injection
5. Test stateless behavior

### From AI_CHATBOT_SKILL:
1. Always include system prompt
2. Limit conversation history
3. Handle tool failures gracefully
4. Log everything
5. Provide helpful responses

### From NEXTJS_CHATKIT_SKILL:
1. Optimistic updates for UX
2. Comprehensive error handling
3. Show loading states
4. Auto-scroll to bottom
5. Mobile-responsive design

---

## 📊 Skill Usage Matrix

| Phase | MCP Tools | Stateless | AI Chatbot | ChatKit |
|-------|-----------|-----------|------------|---------|
| Setup | ❌ | ❌ | ❌ | ❌ |
| Database | ❌ | ✅ | ❌ | ❌ |
| MCP Server | ✅ | ✅ | ❌ | ❌ |
| Agent | ✅ | ✅ | ✅ | ❌ |
| API | ❌ | ✅ | ✅ | ❌ |
| Frontend | ❌ | ❌ | ❌ | ✅ |
| Testing | ✅ | ✅ | ✅ | ✅ |

---

## 🎓 Learning Path

1. **Start with STATELESS_BACKEND_SKILL.md**
   - Understand stateless architecture
   - Learn database-backed patterns

2. **Then MCP_TOOLS_SKILL.md**
   - Learn MCP server basics
   - Implement CRUD tools

3. **Then AI_CHATBOT_SKILL.md**
   - Integrate agent with tools
   - Manage conversations

4. **Finally NEXTJS_CHATKIT_SKILL.md**
   - Build user interface
   - Connect to backend

---

## 🔗 Integration Example

Complete prompt using all skills:

```
"I'm building a Todo AI Chatbot. I have these skills available:
- MCP_TOOLS_SKILL.md
- STATELESS_BACKEND_SKILL.md
- AI_CHATBOT_SKILL.md
- NEXTJS_CHATKIT_SKILL.md

Please:

1. Read all four skills to understand the architecture

2. Backend (using MCP_TOOLS and STATELESS_BACKEND skills):
   - Create stateless FastAPI backend
   - Implement MCP server with 5 tools
   - Ensure all operations are database-backed

3. Agent (using AI_CHATBOT skill):
   - Integrate OpenAI Agents SDK
   - Connect to MCP tools
   - Implement conversation management

4. Frontend (using NEXTJS_CHATKIT skill):
   - Build Next.js app with TypeScript
   - Integrate ChatKit
   - Create responsive chat UI

Follow all patterns and best practices from the skills."
```

---

**Remember**: These skills are your guide! Read them before implementing, reference them during development, and verify against them after completion.

---

**Skills Version**: 1.0.0  
**Last Updated**: 2026-02-04  
**Compatible with**: SpecKit Plus v1.0.0
