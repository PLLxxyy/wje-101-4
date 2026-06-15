from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.types.enums import NotificationType
from app.types.schemas.user_schema import UserPublic


class NotificationCreate(BaseModel):
    user_id: int
    type: NotificationType
    actor_id: int
    note_id: int | None = Field(default=None)
    content: str | None = Field(default=None, max_length=500)


class NotificationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    type: str
    actor: UserPublic
    note_id: int | None
    content: str | None
    read: bool
    created_at: datetime


class NotificationList(BaseModel):
    items: list[NotificationOut]
    total: int
    unread_count: int
