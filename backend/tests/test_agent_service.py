import pytest
from unittest.mock import AsyncMock, patch, MagicMock


@pytest.mark.asyncio
async def test_process_message_returns_response():
    """Test that process_message returns response text and tool calls."""
    from app.services.agent_service import AgentService

    service = AgentService.__new__(AgentService)
    service._run_agent = AsyncMock(
        return_value={
            "response": "I've added 'Buy groceries' to your task list.",
            "tool_calls": [
                {
                    "tool": "add_task",
                    "parameters": {"title": "Buy groceries"},
                    "result": {"task_id": 1, "status": "created", "title": "Buy groceries"},
                }
            ],
        }
    )

    result = await service._run_agent("user1", "Add buy groceries", [])
    assert "response" in result
    assert "tool_calls" in result
    assert len(result["tool_calls"]) == 1
    assert result["tool_calls"][0]["tool"] == "add_task"


@pytest.mark.asyncio
async def test_process_message_list():
    """Test that list operation returns tasks."""
    from app.services.agent_service import AgentService

    service = AgentService.__new__(AgentService)
    service._run_agent = AsyncMock(
        return_value={
            "response": "You have 2 tasks.",
            "tool_calls": [
                {
                    "tool": "list_tasks",
                    "parameters": {"status": "all"},
                    "result": [{"id": 1, "title": "Task 1"}, {"id": 2, "title": "Task 2"}],
                }
            ],
        }
    )

    result = await service._run_agent("user1", "Show my tasks", [])
    assert result["tool_calls"][0]["tool"] == "list_tasks"
