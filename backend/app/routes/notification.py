from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.controllers import notification_controller
from app.database import get_session
from app.middlewares.auth import require_auth
from app.models.user import User
from app.utils.response import success_response

router = APIRouter(prefix="/api/notifications", tags=["notifications"])


@router.get("")
async def get_notifications(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(require_auth),
):
    data = await notification_controller.list_notifications(session, current_user.id, page, page_size)
    return success_response(data)


@router.get("/unread-count")
async def get_unread_count(
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(require_auth),
):
    count = await notification_controller.get_unread_count(session, current_user.id)
    return success_response({"unread_count": count})


@router.post("/{notification_id}/read")
async def mark_as_read(
    notification_id: int,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(require_auth),
):
    await notification_controller.mark_as_read(session, notification_id, current_user)
    return success_response(True, "已标记为已读")


@router.post("/read-all")
async def mark_all_as_read(
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(require_auth),
):
    count = await notification_controller.mark_all_as_read(session, current_user)
    return success_response({"marked": count}, f"已标记 {count} 条消息为已读")
