from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class ColumnBase(BaseModel):
    name: str
    order_index: int = 0


class ColumnCreate(ColumnBase):
    pass


class ColumnUpdate(BaseModel):
    name: Optional[str] = None
    order_index: Optional[int] = None


class ColumnResponse(ColumnBase):
    id: str
    board_id: str
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True
