
from pydantic import BaseModel, ConfigDict, Field, field_validator
from typing import Literal 
from datetime import datetime


# Common types
TaskStatus = Literal["complete", "incomplete"]
TaskPriority = Literal["low", "medium", "high", "urgent"]


# Request Model - Create Task
class RequestTask(BaseModel):
    task_name: str = Field(min_length=3, max_length=100)
    description: str = Field(default="", max_length=1000)
    status: TaskStatus = "incomplete"
    priority: TaskPriority = "medium"
    category: str | None = None
    due_date: datetime | None = None

    @field_validator("priority", mode="before")
    @classmethod
    def convert_priority_to_lowercase(cls, value):
        if isinstance(value, str):
            return value.lower()
        return value


# Response Model
class ResponseTask(BaseModel):
    task_id: int
    task_name: str
    description: str
    status: TaskStatus
    priority: TaskPriority
    category: str | None
    due_date: datetime | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# Request Model - Patch Task
class ResponsePatchModel(BaseModel):
    task_name: str | None = Field(default=None, min_length=3, max_length=100)
    description: str | None = None
    status: TaskStatus | None = None
    priority: TaskPriority | None = None
    category: str | None = None
    due_date: datetime | None = None

    @field_validator("priority", mode="before")
    @classmethod
    def convert_priority_to_lowercase(cls, value):
        if isinstance(value, str):
            return value.lower()
        return value

