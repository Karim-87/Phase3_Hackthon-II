import json
import logging
from typing import List, Dict, Any, Optional
from openai import AsyncOpenAI
from sqlmodel.ext.asyncio.session import AsyncSession
from app.config import settings
from app.mcp.tools.tasks import add_task, list_tasks, complete_task, delete_task, update_task

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are a helpful task management assistant. You help users manage their todo list through natural language conversation.

You have 5 tools available:
- add_task: Create a new task (requires title, optional description)
- list_tasks: List the user's tasks (filter by status: all, pending, completed)
- complete_task: Mark a task as completed (requires task_id)
- delete_task: Delete a task (requires task_id)
- update_task: Update a task's title or description (requires task_id)

Guidelines:
- When a user asks to add a task, extract the title from their message
- When listing tasks, default to showing all tasks unless they specify pending or completed
- When a user references a task by name (not ID), first use list_tasks to find matching tasks, then perform the operation using the task_id
- If multiple tasks match a name reference, ask the user to clarify
- Always confirm actions with the user in a friendly, concise way
- If a user's request is unclear, ask for clarification
- Keep responses concise and helpful"""

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "add_task",
            "description": "Create a new task for the user",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {"type": "string", "description": "Task title (max 500 chars)"},
                    "description": {"type": "string", "description": "Optional task description"},
                },
                "required": ["title"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_tasks",
            "description": "Retrieve user's tasks, optionally filtered by status. Use this to find tasks by name before operating on them.",
            "parameters": {
                "type": "object",
                "properties": {
                    "status": {
                        "type": "string",
                        "enum": ["all", "pending", "completed"],
                        "description": "Filter tasks by status (default: all)",
                    },
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "complete_task",
            "description": "Mark a task as completed",
            "parameters": {
                "type": "object",
                "properties": {
                    "task_id": {"type": "integer", "description": "ID of the task to complete"},
                },
                "required": ["task_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "delete_task",
            "description": "Delete a task permanently",
            "parameters": {
                "type": "object",
                "properties": {
                    "task_id": {"type": "integer", "description": "ID of the task to delete"},
                },
                "required": ["task_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "update_task",
            "description": "Update a task's title and/or description",
            "parameters": {
                "type": "object",
                "properties": {
                    "task_id": {"type": "integer", "description": "ID of the task to update"},
                    "title": {"type": "string", "description": "New title (max 500 chars)"},
                    "description": {"type": "string", "description": "New description"},
                },
                "required": ["task_id"],
            },
        },
    },
]

TOOL_FUNCTIONS = {
    "add_task": add_task,
    "list_tasks": list_tasks,
    "complete_task": complete_task,
    "delete_task": delete_task,
    "update_task": update_task,
}


class AgentService:
    """Stateless agent service. Created per request, retains no state."""

    def __init__(self, session: AsyncSession):
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        self.session = session

    async def process_message(
        self,
        user_id: str,
        message: str,
        conversation_history: List[Dict[str, str]],
    ) -> Dict[str, Any]:
        """Process a user message with the AI agent and MCP tools.

        Returns dict with 'response' (str) and 'tool_calls' (list).
        """
        messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        messages.extend(conversation_history)
        messages.append({"role": "user", "content": message})

        tool_calls_results: List[Dict[str, Any]] = []
        max_iterations = 10

        for _ in range(max_iterations):
            response = await self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages,
                tools=TOOLS,
                tool_choice="auto",
            )

            assistant_message = response.choices[0].message

            if not assistant_message.tool_calls:
                return {
                    "response": assistant_message.content or "Done.",
                    "tool_calls": tool_calls_results,
                }

            messages.append(assistant_message.model_dump())

            for tool_call in assistant_message.tool_calls:
                tool_name = tool_call.function.name
                try:
                    arguments = json.loads(tool_call.function.arguments)
                except json.JSONDecodeError:
                    arguments = {}

                result = await self._execute_tool(tool_name, user_id, arguments)

                tool_calls_results.append({
                    "tool": tool_name,
                    "parameters": arguments,
                    "result": result,
                })

                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": json.dumps(result),
                })

        return {
            "response": "I've completed the operations. Is there anything else you'd like me to do?",
            "tool_calls": tool_calls_results,
        }

    async def _execute_tool(
        self,
        tool_name: str,
        user_id: str,
        arguments: Dict[str, Any],
    ) -> Any:
        """Execute an MCP tool with the given arguments."""
        func = TOOL_FUNCTIONS.get(tool_name)
        if not func:
            return {"error": f"Unknown tool: {tool_name}"}

        try:
            arguments["user_id"] = user_id
            arguments["session"] = self.session
            result = await func(**arguments)
            return result
        except (ValueError, PermissionError) as e:
            return {"error": str(e)}
        except Exception as e:
            logger.error(f"Tool execution error ({tool_name}): {e}", exc_info=True)
            return {"error": "An unexpected error occurred"}
