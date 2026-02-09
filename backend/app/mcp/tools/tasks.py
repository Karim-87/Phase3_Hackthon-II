from datetime import datetime
from typing import Optional, List, Dict, Any
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from app.models.task import Task


async def add_task(
    session: AsyncSession,
    user_id: str,
    title: str,
    description: Optional[str] = None,
) -> Dict[str, Any]:
    """Create a new task for the user."""
    if not title or not title.strip():
        raise ValueError("Task title cannot be empty")
    if len(title) > 500:
        raise ValueError("Task title too long (max 500 characters)")

    task = Task(
        user_id=user_id,
        title=title.strip(),
        description=description,
        completed=False,
    )
    session.add(task)
    await session.commit()
    await session.refresh(task)

    return {"task_id": task.id, "status": "created", "title": task.title}


async def list_tasks(
    session: AsyncSession,
    user_id: str,
    status: str = "all",
) -> List[Dict[str, Any]]:
    """Retrieve tasks for the user, optionally filtered by status."""
    if status not in ("all", "pending", "completed"):
        raise ValueError(f"Invalid status filter: {status}")

    query = select(Task).where(Task.user_id == user_id)
    if status == "pending":
        query = query.where(Task.completed == False)  # noqa: E712
    elif status == "completed":
        query = query.where(Task.completed == True)  # noqa: E712
    query = query.order_by(Task.created_at.desc())

    result = await session.exec(query)
    tasks = result.all()

    return [
        {
            "id": t.id,
            "title": t.title,
            "description": t.description,
            "completed": t.completed,
            "created_at": t.created_at.isoformat(),
            "updated_at": t.updated_at.isoformat(),
        }
        for t in tasks
    ]


async def complete_task(
    session: AsyncSession,
    user_id: str,
    task_id: int,
) -> Dict[str, Any]:
    """Mark a task as completed."""
    task = await session.get(Task, task_id)
    if not task:
        raise ValueError(f"Task {task_id} not found")
    if task.user_id != user_id:
        raise PermissionError("Task does not belong to this user")
    if task.completed:
        raise ValueError(f"Task {task_id} is already completed")

    task.completed = True
    task.updated_at = datetime.utcnow()
    session.add(task)
    await session.commit()
    await session.refresh(task)

    return {"task_id": task.id, "status": "completed", "title": task.title}


async def delete_task(
    session: AsyncSession,
    user_id: str,
    task_id: int,
) -> Dict[str, Any]:
    """Delete a task."""
    task = await session.get(Task, task_id)
    if not task:
        raise ValueError(f"Task {task_id} not found")
    if task.user_id != user_id:
        raise PermissionError("Task does not belong to this user")

    title = task.title
    await session.delete(task)
    await session.commit()

    return {"task_id": task_id, "status": "deleted", "title": title}


async def update_task(
    session: AsyncSession,
    user_id: str,
    task_id: int,
    title: Optional[str] = None,
    description: Optional[str] = None,
) -> Dict[str, Any]:
    """Update a task's title and/or description."""
    if title is None and description is None:
        raise ValueError("No updates provided")

    task = await session.get(Task, task_id)
    if not task:
        raise ValueError(f"Task {task_id} not found")
    if task.user_id != user_id:
        raise PermissionError("Task does not belong to this user")

    if title is not None:
        if not title.strip():
            raise ValueError("Task title cannot be empty")
        if len(title) > 500:
            raise ValueError("Task title too long (max 500 characters)")
        task.title = title.strip()
    if description is not None:
        task.description = description

    task.updated_at = datetime.utcnow()
    session.add(task)
    await session.commit()
    await session.refresh(task)

    return {"task_id": task.id, "status": "updated", "title": task.title}
