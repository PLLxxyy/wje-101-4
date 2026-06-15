import type { NotificationType } from "./enums";
import type { User } from "./user";

export interface Notification {
  id: number;
  type: NotificationType;
  actor: User;
  note_id: number | null;
  content: string | null;
  read: boolean;
  created_at: string;
}

export interface NotificationListResponse {
  items: Notification[];
  total: number;
  unread_count: number;
}
