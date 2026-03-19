from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class TaskBase(BaseModel):
    title: str
    description: Optional[str] = None
    order_index: int = 0
    assignee_id: Optional[str] = None


class TaskCreate(TaskBase):
    pass


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    order_index: Optional[int] = None
    assignee_id: Optional[str] = None


class TaskMove(BaseModel):
    """Схема для Drag & Drop - перемещение задачи в другую колонку"""
    target_column_id: str
    new_order_index: Optional[int] = None


class TaskResponse(TaskBase):
    id: str
    column_id: str
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
