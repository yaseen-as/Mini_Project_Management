from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models import TaskStatus


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=5000)
    project_id: int
    assigned_to: int | None = None
    due_date: date | None = None
    status: TaskStatus = TaskStatus.todo


class TaskAssign(BaseModel):
    assigned_to: int | None


class TaskStatusUpdate(BaseModel):
    status: TaskStatus


class TaskOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str | None
    status: TaskStatus
    project_id: int
    assigned_to: int | None
    due_date: date | None
    created_at: datetime
