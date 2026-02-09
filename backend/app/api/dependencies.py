from fastapi import Depends, Request
from sqlmodel.ext.asyncio.session import AsyncSession
from app.db.session import get_db
from app.middleware.auth import get_user_id_from_token, verify_user_access


async def get_session(session: AsyncSession = Depends(get_db)) -> AsyncSession:
    """Provide async database session."""
    return session


async def get_current_user(request: Request) -> str:
    """Extract authenticated user_id from JWT token."""
    return get_user_id_from_token(request)


async def verify_user_match(
    user_id: str,
    current_user: str = Depends(get_current_user),
) -> str:
    """Verify path user_id matches authenticated user."""
    verify_user_access(current_user, user_id)
    return current_user
