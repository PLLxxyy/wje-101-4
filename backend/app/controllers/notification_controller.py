from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.services import notification_service
from app.types.schemas.notification_schema import NotificationList


async def list_notifications(
    session: AsyncSession,
    user_id: int,
    page: int,
    page_size: int,
) -> NotificationList:
    return await notification_service.list_notifications(session, user_id, page, page_size)


async def get_unread_count(session: AsyncSession, user_id: int) -> int:
    return await notification_service.get_unread_count(session, user_id)


async def mark_as_read(session: AsyncSession, notification_id: int, current_user: User) -> bool:
    success = await notification_service.mark_as_read(session, notification_id, current_user.id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="通知不存在")
    return True


async def mark_all_as_read(session: AsyncSession, current_user: User) -> int:
    return await notification_service.mark_all_as_read(session, current_user.id)
