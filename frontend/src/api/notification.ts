import request from "@/utils/request";
import type { ApiResponse } from "@/types/api";
import type { NotificationListResponse } from "@/types/notification";

export interface NotificationListParams {
  page?: number;
  page_size?: number;
}

export async function getNotifications(params: NotificationListParams = {}): Promise<NotificationListResponse> {
  const response = await request.get<unknown, ApiResponse<NotificationListResponse>>("/notifications", { params });
  return response.data;
}

export async function getUnreadCount(): Promise<{ unread_count: number }> {
  const response = await request.get<unknown, ApiResponse<{ unread_count: number }>>("/notifications/unread-count");
  return response.data;
}

export async function markAsRead(notificationId: number): Promise<boolean> {
  const response = await request.post<unknown, ApiResponse<boolean>>(`/notifications/${notificationId}/read`);
  return response.data;
}

export async function markAllAsRead(): Promise<{ marked: number }> {
  const response = await request.post<unknown, ApiResponse<{ marked: number }>>("/notifications/read-all");
  return response.data;
}
