import pytest
import pytest_asyncio
from app.mcp.tools.tasks import add_task, list_tasks, complete_task, delete_task, update_task


@pytest.mark.asyncio
async def test_add_task_valid(session):
    """Test creating a task with valid title."""
    result = await add_task(session, user_id="user1", title="Buy groceries")
    assert result["status"] == "created"
    assert result["title"] == "Buy groceries"
    assert result["task_id"] is not None


@pytest.mark.asyncio
async def test_add_task_with_description(session):
    """Test creating a task with title and description."""
    result = await add_task(
        session, user_id="user1", title="Read book", description="Finish chapter 5"
    )
    assert result["status"] == "created"
    assert result["title"] == "Read book"


@pytest.mark.asyncio
async def test_add_task_empty_title(session):
    """Test that empty title raises error."""
    with pytest.raises(ValueError, match="cannot be empty"):
        await add_task(session, user_id="user1", title="")


@pytest.mark.asyncio
async def test_add_task_whitespace_title(session):
    """Test that whitespace-only title raises error."""
    with pytest.raises(ValueError, match="cannot be empty"):
        await add_task(session, user_id="user1", title="   ")


@pytest.mark.asyncio
async def test_add_task_title_too_long(session):
    """Test that title exceeding 500 chars raises error."""
    long_title = "x" * 501
    with pytest.raises(ValueError, match="too long"):
        await add_task(session, user_id="user1", title=long_title)


@pytest.mark.asyncio
async def test_list_tasks_all(session):
    """Test listing all tasks for a user."""
    await add_task(session, user_id="user2", title="Task A")
    await add_task(session, user_id="user2", title="Task B")
    result = await list_tasks(session, user_id="user2", status="all")
    assert len(result) >= 2


@pytest.mark.asyncio
async def test_list_tasks_pending(session):
    """Test listing only pending tasks."""
    await add_task(session, user_id="user3", title="Pending task")
    result = await list_tasks(session, user_id="user3", status="pending")
    assert all(not t["completed"] for t in result)


@pytest.mark.asyncio
async def test_list_tasks_completed(session):
    """Test listing only completed tasks."""
    r = await add_task(session, user_id="user4", title="Done task")
    await complete_task(session, user_id="user4", task_id=r["task_id"])
    result = await list_tasks(session, user_id="user4", status="completed")
    assert all(t["completed"] for t in result)


@pytest.mark.asyncio
async def test_list_tasks_empty(session):
    """Test listing tasks for user with none."""
    result = await list_tasks(session, user_id="nobody", status="all")
    assert result == []


@pytest.mark.asyncio
async def test_complete_task_valid(session):
    """Test completing an existing task."""
    r = await add_task(session, user_id="user5", title="Complete me")
    result = await complete_task(session, user_id="user5", task_id=r["task_id"])
    assert result["status"] == "completed"


@pytest.mark.asyncio
async def test_complete_task_not_found(session):
    """Test completing a non-existent task."""
    with pytest.raises(ValueError, match="not found"):
        await complete_task(session, user_id="user5", task_id=99999)


@pytest.mark.asyncio
async def test_complete_task_already_completed(session):
    """Test completing an already-completed task."""
    r = await add_task(session, user_id="user6", title="Already done")
    await complete_task(session, user_id="user6", task_id=r["task_id"])
    with pytest.raises(ValueError, match="already completed"):
        await complete_task(session, user_id="user6", task_id=r["task_id"])


@pytest.mark.asyncio
async def test_complete_task_wrong_user(session):
    """Test completing another user's task."""
    r = await add_task(session, user_id="user7", title="Not yours")
    with pytest.raises(PermissionError, match="not belong"):
        await complete_task(session, user_id="otheruser", task_id=r["task_id"])


@pytest.mark.asyncio
async def test_delete_task_valid(session):
    """Test deleting an existing task."""
    r = await add_task(session, user_id="user8", title="Delete me")
    result = await delete_task(session, user_id="user8", task_id=r["task_id"])
    assert result["status"] == "deleted"


@pytest.mark.asyncio
async def test_delete_task_not_found(session):
    """Test deleting a non-existent task."""
    with pytest.raises(ValueError, match="not found"):
        await delete_task(session, user_id="user8", task_id=99999)


@pytest.mark.asyncio
async def test_delete_task_wrong_user(session):
    """Test deleting another user's task."""
    r = await add_task(session, user_id="user9", title="Protected")
    with pytest.raises(PermissionError, match="not belong"):
        await delete_task(session, user_id="otheruser", task_id=r["task_id"])


@pytest.mark.asyncio
async def test_update_task_valid(session):
    """Test updating a task's title."""
    r = await add_task(session, user_id="user10", title="Old title")
    result = await update_task(
        session, user_id="user10", task_id=r["task_id"], title="New title"
    )
    assert result["status"] == "updated"
    assert result["title"] == "New title"


@pytest.mark.asyncio
async def test_update_task_no_updates(session):
    """Test updating with no fields provided."""
    r = await add_task(session, user_id="user11", title="No change")
    with pytest.raises(ValueError, match="No updates"):
        await update_task(session, user_id="user11", task_id=r["task_id"])


@pytest.mark.asyncio
async def test_update_task_not_found(session):
    """Test updating a non-existent task."""
    with pytest.raises(ValueError, match="not found"):
        await update_task(session, user_id="user11", task_id=99999, title="New")


@pytest.mark.asyncio
async def test_update_task_wrong_user(session):
    """Test updating another user's task."""
    r = await add_task(session, user_id="user12", title="Owned")
    with pytest.raises(PermissionError, match="not belong"):
        await update_task(
            session, user_id="otheruser", task_id=r["task_id"], title="Stolen"
        )
