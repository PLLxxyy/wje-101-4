from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.notification import Notification
from app.types.enums import NotificationType
from app.types.schemas.notification_schema import NotificationCreate, NotificationList, NotificationOut
from app.types.schemas.user_schema import UserPublic


async def create_notification(
    session: AsyncSession,
    user_id: int,
    type: NotificationType,
    actor_id: int,
    note_id: int | None = None,
    content: str | None = None,
) -> Notification | None:
    if user_id == actor_id:
        return None
    payload = NotificationCreate(user_id=user_id, type=type, actor_id=actor_id, note_id=note_id, content=content)
    notification = Notification(**payload.model_dump(mode="json"))
    session.add(notification)
    await session.commit()
    await session.refresh(notification)
    return notification


async def list_notifications(
    session: AsyncSession,
    user_id: int,
    page: int = 1,
    page_size: int = 20,
) -> NotificationList:
    total = await session.scalar(select(func.count()).select_from(Notification).where(Notification.user_id == user_id))
    unread_count = await session.scalar(
        select(func.count()).select_from(Notification).where(Notification.user_id == user_id, Notification.read == False)
    )
    statement = (
        select(Notification)
        .options(selectinload(Notification.actor))
        .where(Notification.user_id == user_id)
        .order_by(Notification.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    result = await session.execute(statement)
    items = []
    for notification in result.scalars().all():
        out = NotificationOut.model_validate(notification)
        out.actor = UserPublic.model_validate(notification.actor)
        items.append(out)
    return NotificationList(items=items, total=int(total or 0), unread_count=int(unread_count or 0))


async def get_unread_count(session: AsyncSession, user_id: int) -> int:
    count = await session.scalar(
        select(func.count()).select_from(Notification).where(Notification.user_id == user_id, Notification.read == False)
    )
    return int(count or 0)


async def mark_as_read(session: AsyncSession, notification_id: int, user_id: int) -> bool:
    notification = await session.get(Notification, notification_id)
    if notification is None or notification.user_id != user_id:
        return False
    notification.read = True
    await session.commit()
    return True


async def mark_all_as_read(session: AsyncSession, user_id: int) -> int:
    from sqlalchemy import update

    statement = (
        update(Notification)
        .where(Notification.user_id == user_id, Notification.read == False)
        .values(read=True)
        .execution_options(synchronize_session="fetch")
    )
    result = await session.execute(statement)
    await session.commit()
    return int(result.rowcount or 0)
