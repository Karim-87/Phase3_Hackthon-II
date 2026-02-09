import logging
from typing import Optional, List, Any
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlmodel.ext.asyncio.session import AsyncSession
from app.api.dependencies import get_session, verify_user_match
from app.services.conversation_service import ConversationService
from app.services.agent_service import AgentService

logger = logging.getLogger(__name__)

router = APIRouter()


class ChatRequest(BaseModel):
    conversation_id: Optional[int] = None
    message: str = Field(min_length=1)


class ToolCallResponse(BaseModel):
    tool: str
    parameters: dict
    result: Any


class ChatResponse(BaseModel):
    conversation_id: int
    response: str
    tool_calls: List[ToolCallResponse]


class ErrorDetail(BaseModel):
    code: str
    message: str
    details: Optional[dict] = None


class ErrorResponseModel(BaseModel):
    error: ErrorDetail


@router.post("/{user_id}/chat", response_model=ChatResponse)
async def chat(
    user_id: str,
    request: ChatRequest,
    current_user: str = Depends(verify_user_match),
    session: AsyncSession = Depends(get_session),
):
    """
    Stateless chat endpoint.

    1. Get or create conversation
    2. Fetch conversation history from DB
    3. Store user message in DB
    4. Process with agent + MCP tools
    5. Store assistant response in DB
    6. Return response
    7. Server retains NO state
    """
    logger.info(f"Chat request from user {user_id}")

    try:
        conversation_service = ConversationService(session)
        agent_service = AgentService(session)

        # 1. Get or create conversation
        conversation = await conversation_service.get_or_create_conversation(
            user_id=user_id,
            conversation_id=request.conversation_id,
        )

        # 2. Fetch conversation history
        messages = await conversation_service.get_conversation_messages(
            conversation.id
        )
        history = [
            {"role": msg.role, "content": msg.content}
            for msg in messages
        ]

        # 3. Store user message
        await conversation_service.add_message(
            conversation_id=conversation.id,
            user_id=user_id,
            role="user",
            content=request.message,
        )

        # 4. Process with agent
        agent_response = await agent_service.process_message(
            user_id=user_id,
            message=request.message,
            conversation_history=history,
        )

        # 5. Store assistant response
        await conversation_service.add_message(
            conversation_id=conversation.id,
            user_id=user_id,
            role="assistant",
            content=agent_response["response"],
        )

        # 6. Return response (7. no state retained)
        return ChatResponse(
            conversation_id=conversation.id,
            response=agent_response["response"],
            tool_calls=[
                ToolCallResponse(**tc) for tc in agent_response["tool_calls"]
            ],
        )

    except PermissionError as e:
        logger.error(f"Permission error: {e}")
        raise HTTPException(
            status_code=403,
            detail={"code": "PERMISSION_DENIED", "message": str(e)},
        )
    except ValueError as e:
        logger.error(f"Validation error: {e}")
        raise HTTPException(
            status_code=400,
            detail={"code": "INVALID_REQUEST", "message": str(e)},
        )
    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail={"code": "SERVER_ERROR", "message": "Internal server error"},
        )
