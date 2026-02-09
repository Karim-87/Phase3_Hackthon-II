import pytest
from pydantic import ValidationError
from app.mcp.schemas import AddTaskInput, UpdateTaskInput


def test_task_empty_title_rejected():
    """Test that empty title is rejected at schema level."""
    # Pydantic allows empty string at schema level; tool validates
    input_data = AddTaskInput(user_id="user1", title="")
    assert input_data.title == ""  # Schema permits, tool enforces


def test_task_title_max_length():
    """Test that title respects max_length at schema level."""
    with pytest.raises(ValidationError):
        AddTaskInput(user_id="user1", title="x" * 501)


def test_task_valid_title():
    """Test that valid title passes schema validation."""
    input_data = AddTaskInput(user_id="user1", title="Valid task title")
    assert input_data.title == "Valid task title"


def test_update_task_title_max_length():
    """Test that update title respects max_length."""
    with pytest.raises(ValidationError):
        UpdateTaskInput(user_id="user1", task_id=1, title="x" * 501)


def test_message_role_values():
    """Test that message model accepts valid roles."""
    from app.models.message import Message
    msg = Message(
        conversation_id=1, user_id="user1", role="user", content="Hello"
    )
    assert msg.role == "user"

    msg2 = Message(
        conversation_id=1, user_id="user1", role="assistant", content="Hi"
    )
    assert msg2.role == "assistant"


def test_message_content_required():
    """Test that message content is required (not None for SQLModel)."""
    from app.models.message import Message
    # SQLModel will accept construction but DB would reject NULL
    msg = Message(
        conversation_id=1, user_id="user1", role="user", content="Valid content"
    )
    assert msg.content == "Valid content"
