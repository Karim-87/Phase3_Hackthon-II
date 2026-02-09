import pytest
from app.services.conversation_service import ConversationService


@pytest.mark.asyncio
async def test_create_conversation(session):
    """Test creating a new conversation."""
    service = ConversationService(session)
    conv = await service.get_or_create_conversation("user1")
    assert conv.id is not None
    assert conv.user_id == "user1"


@pytest.mark.asyncio
async def test_get_existing_conversation(session):
    """Test retrieving an existing conversation by ID."""
    service = ConversationService(session)
    conv = await service.get_or_create_conversation("user2")
    retrieved = await service.get_or_create_conversation("user2", conv.id)
    assert retrieved.id == conv.id


@pytest.mark.asyncio
async def test_get_conversation_messages_ordered(session):
    """Test that messages are returned in chronological order."""
    service = ConversationService(session)
    conv = await service.get_or_create_conversation("user3")
    await service.add_message(conv.id, "user3", "user", "First")
    await service.add_message(conv.id, "user3", "assistant", "Second")
    await service.add_message(conv.id, "user3", "user", "Third")

    messages = await service.get_conversation_messages(conv.id)
    assert len(messages) == 3
    assert messages[0].content == "First"
    assert messages[1].content == "Second"
    assert messages[2].content == "Third"


@pytest.mark.asyncio
async def test_add_message_user_role(session):
    """Test adding a user message."""
    service = ConversationService(session)
    conv = await service.get_or_create_conversation("user4")
    msg = await service.add_message(conv.id, "user4", "user", "Hello")
    assert msg.role == "user"
    assert msg.content == "Hello"


@pytest.mark.asyncio
async def test_add_message_assistant_role(session):
    """Test adding an assistant message."""
    service = ConversationService(session)
    conv = await service.get_or_create_conversation("user5")
    msg = await service.add_message(conv.id, "user5", "assistant", "Hi there!")
    assert msg.role == "assistant"


@pytest.mark.asyncio
async def test_add_message_invalid_role(session):
    """Test that invalid role raises ValueError."""
    service = ConversationService(session)
    conv = await service.get_or_create_conversation("user6")
    with pytest.raises(ValueError, match="Invalid role"):
        await service.add_message(conv.id, "user6", "system", "Not allowed")


@pytest.mark.asyncio
async def test_get_or_create_new_when_no_id(session):
    """Test that a new conversation is created when no ID provided."""
    service = ConversationService(session)
    conv1 = await service.get_or_create_conversation("user7")
    conv2 = await service.get_or_create_conversation("user7")
    assert conv1.id != conv2.id  # Two distinct conversations


@pytest.mark.asyncio
async def test_user_isolation(session):
    """Test that a user cannot access another user's conversation."""
    service = ConversationService(session)
    conv = await service.get_or_create_conversation("owner_user")
    with pytest.raises(PermissionError, match="does not belong"):
        await service.get_or_create_conversation("other_user", conv.id)
