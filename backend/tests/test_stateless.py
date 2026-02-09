import pytest
from app.services.conversation_service import ConversationService
from app.mcp.tools.tasks import add_task


@pytest.mark.asyncio
async def test_no_inmemory_state(session):
    """Verify no global/module-level state mutation after processing."""
    import app.services.agent_service as agent_module
    import app.mcp.tools.tasks as tools_module

    # Check that modules have no mutable state attributes that change
    pre_attrs_agent = set(dir(agent_module))
    pre_attrs_tools = set(dir(tools_module))

    # Perform an operation
    await add_task(session, user_id="stateless_user", title="Stateless test")

    post_attrs_agent = set(dir(agent_module))
    post_attrs_tools = set(dir(tools_module))

    # No new attributes should be added to modules
    assert pre_attrs_agent == post_attrs_agent
    assert pre_attrs_tools == post_attrs_tools


@pytest.mark.asyncio
async def test_conversation_survives_new_session(session, async_engine):
    """Verify conversation data persists across sessions."""
    from sqlalchemy.orm import sessionmaker
    from sqlmodel.ext.asyncio.session import AsyncSession as SQLModelAsyncSession

    # Create conversation in first session
    service = ConversationService(session)
    conv = await service.get_or_create_conversation("persist_user")
    await service.add_message(conv.id, "persist_user", "user", "Remember me")
    conv_id = conv.id

    # Commit and close
    await session.commit()

    # Create a new session (simulates server restart)
    async_session = sessionmaker(
        async_engine, class_=SQLModelAsyncSession, expire_on_commit=False
    )
    async with async_session() as new_session:
        new_service = ConversationService(new_session)
        messages = await new_service.get_conversation_messages(conv_id)
        assert len(messages) >= 1
        assert messages[0].content == "Remember me"
