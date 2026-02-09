from typing import Optional, List
from datetime import datetime
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from app.models.conversation import Conversation
from app.models.message import Message


class ConversationService:
    """Stateless conversation service. Created per request."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_or_create_conversation(
        self,
        user_id: str,
        conversation_id: Optional[int] = None,
    ) -> Conversation:
        """Get an existing conversation or create a new one."""
        if conversation_id:
            conversation = await self.session.get(Conversation, conversation_id)
            if conversation:
                if conversation.user_id != user_id:
                    raise PermissionError("Conversation does not belong to this user")
                return conversation

        conversation = Conversation(user_id=user_id)
        self.session.add(conversation)
        await self.session.commit()
        await self.session.refresh(conversation)
        return conversation

    async def add_message(
        self,
        conversation_id: int,
        user_id: str,
        role: str,
        content: str,
    ) -> Message:
        """Add a message to a conversation."""
        if role not in ("user", "assistant"):
            raise ValueError(f"Invalid role: {role}")
        if not content or not content.strip():
            raise ValueError("Message content cannot be empty")

        message = Message(
            conversation_id=conversation_id,
            user_id=user_id,
            role=role,
            content=content,
        )
        self.session.add(message)

        # Update conversation timestamp
        conversation = await self.session.get(Conversation, conversation_id)
        if conversation:
            conversation.updated_at = datetime.utcnow()
            self.session.add(conversation)

        await self.session.commit()
        await self.session.refresh(message)
        return message

    async def get_conversation_messages(
        self,
        conversation_id: int,
        limit: int = 50,
    ) -> List[Message]:
        """Get messages for a conversation, ordered by creation time."""
        query = (
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.created_at)
            .limit(limit)
        )
        result = await self.session.exec(query)
        return list(result.all())
