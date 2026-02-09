from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


# --- add_task ---

class AddTaskInput(BaseModel):
    user_id: str
    title: str = Field(max_length=500)
    description: Optional[str] = None


class AddTaskOutput(BaseModel):
    task_id: int
    status: str = "created"
    title: str


# --- list_tasks ---

class ListTasksInput(BaseModel):
    user_id: str
    status: str = "all"  # all | pending | completed


class TaskItem(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    completed: bool
    created_at: datetime
    updated_at: datetime


class ListTasksOutput(BaseModel):
    tasks: List[TaskItem]


# --- complete_task ---

class CompleteTaskInput(BaseModel):
    user_id: str
    task_id: int


class CompleteTaskOutput(BaseModel):
    task_id: int
    status: str = "completed"
    title: str


# --- delete_task ---

class DeleteTaskInput(BaseModel):
    user_id: str
    task_id: int


class DeleteTaskOutput(BaseModel):
    task_id: int
    status: str = "deleted"
    title: str


# --- update_task ---

class UpdateTaskInput(BaseModel):
    user_id: str
    task_id: int
    title: Optional[str] = Field(default=None, max_length=500)
    description: Optional[str] = None


class UpdateTaskOutput(BaseModel):
    task_id: int
    status: str = "updated"
    title: str
