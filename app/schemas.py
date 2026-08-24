"""Pydantic schemas used for request validation and response serialization."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, ConfigDict

from app.models import TaskStatus


class TaskBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=120, examples=["Write project README"])
    description: Optional[str] = Field(None, max_length=500)
    status: TaskStatus = TaskStatus.PENDING


class TaskCreate(TaskBase):
    """Fields accepted when creating a task."""
    pass


class TaskUpdate(BaseModel):
    """Fields accepted when updating a task. All fields optional (partial update)."""
    title: Optional[str] = Field(None, min_length=1, max_length=120)
    description: Optional[str] = Field(None, max_length=500)
    status: Optional[TaskStatus] = None


class TaskOut(TaskBase):
    """Shape returned to the client."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime
