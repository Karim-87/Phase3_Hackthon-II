import pytest
import pytest_asyncio
from unittest.mock import AsyncMock, patch

from app.services.conversation_service import ConversationService
from app.mcp.tools.tasks import add_task, list_tasks, complete_task, delete_task


@pytest.mark.asyncio
async def test_full_chat_flow(session):
    """Integration test: add → list → complete → delete lifecycle."""
    user_id = "flow_user"

    # Step 1: Create conversation
    conv_service = ConversationService(session)
    conversation = await conv_service.get_or_create_conversation(user_id)
    assert conversation.id is not None

    # Step 2: Add a task
    add_result = await add_task(session, user_id=user_id, title="Buy groceries")
    assert add_result["status"] == "created"
    task_id = add_result["task_id"]

    # Step 3: List tasks
    tasks = await list_tasks(session, user_id=user_id, status="all")
    assert len(tasks) >= 1
    assert any(t["title"] == "Buy groceries" for t in tasks)

    # Step 4: Complete the task
    complete_result = await complete_task(session, user_id=user_id, task_id=task_id)
    assert complete_result["status"] == "completed"

    # Step 5: Delete the task
    delete_result = await delete_task(session, user_id=user_id, task_id=task_id)
    assert delete_result["status"] == "deleted"

    # Step 6: Verify empty
    tasks = await list_tasks(session, user_id=user_id, status="all")
    assert not any(t["title"] == "Buy groceries" for t in tasks)


@pytest.mark.asyncio
async def test_conversation_messages_flow(session):
    """Test adding and retrieving messages in a conversation."""
    user_id = "msg_user"
    conv_service = ConversationService(session)

    conversation = await conv_service.get_or_create_conversation(user_id)

    await conv_service.add_message(conversation.id, user_id, "user", "Add buy milk")
    await conv_service.add_message(
        conversation.id, user_id, "assistant", "I've added 'Buy milk' to your list."
    )

    messages = await conv_service.get_conversation_messages(conversation.id)
    assert len(messages) == 2
    assert messages[0].role == "user"
    assert messages[1].role == "assistant"
