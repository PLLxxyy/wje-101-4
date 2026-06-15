<template>
  <div class="notifications-page">
    <div class="page-header">
      <h1>消息中心</h1>
      <el-button
        v-if="unreadCount > 0"
        type="primary"
        plain
        size="small"
        :loading="markingAll"
        @click="handleMarkAllRead"
      >
        全部已读
      </el-button>
    </div>

    <div v-if="loading" class="loading-container">
      <el-loading fullscreen-text="加载中..." />
    </div>

    <EmptyState
      v-else-if="notifications.length === 0"
      icon="note"
      title="暂无消息"
      description="还没有收到任何互动消息"
    />

    <div v-else class="notification-list">
      <div
        v-for="notification in notifications"
        :key="notification.id"
        class="notification-item"
        :class="{ unread: !notification.read }"
        @click="handleNotificationClick(notification)"
      >
        <div class="notification-avatar">
          <el-avatar :size="40" :src="notification.actor.avatar || undefined">
            {{ notification.actor.username.slice(0, 1).toUpperCase() }}
          </el-avatar>
          <span class="notification-icon">
            <component :is="getNotificationIcon(notification.type)" :size="14" />
          </span>
        </div>
        <div class="notification-content">
          <div class="notification-text">
            <span class="actor-name">{{ notification.actor.username }}</span>
            <span class="action-text">{{ getNotificationText(notification.type) }}</span>
          </div>
          <div v-if="notification.content && notification.type === NotificationType.Comment" class="comment-preview">
            {{ notification.content }}
          </div>
          <div class="notification-time">{{ formatTime(notification.created_at) }}</div>
        </div>
        <div v-if="!notification.read" class="unread-dot" />
      </div>
    </div>

    <div v-if="hasMore && !loading" class="load-more">
      <el-button type="primary" plain :loading="loadingMore" @click="loadMore">
        加载更多
      </el-button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { Heart, MessageCircle, UserPlus } from "lucide-vue-next";
import { onMounted, ref } from "vue";
import { useRouter } from "vue-router";
import { storeToRefs } from "pinia";

import EmptyState from "@/components/common/EmptyState.vue";
import { getNotifications, markAllAsRead, markAsRead } from "@/api/notification";
import { useNotificationStore } from "@/stores/useNotificationStore";
import { NotificationType, notificationTypeLabel } from "@/types/enums";
import type { Notification } from "@/types/notification";

const router = useRouter();
const notificationStore = useNotificationStore();
const { unreadCount } = storeToRefs(notificationStore);

const loading = ref(true);
const loadingMore = ref(false);
const markingAll = ref(false);
const notifications = ref<Notification[]>([]);
const page = ref(1);
const hasMore = ref(false);
const total = ref(0);
const pageSize = 20;

onMounted(() => {
  loadNotifications();
});

async function loadNotifications(): Promise<void> {
  loading.value = true;
  try {
    const result = await getNotifications({ page: 1, page_size: pageSize });
    notifications.value = result.items;
    total.value = result.total;
    hasMore.value = result.items.length < result.total;
    page.value = 1;
    notificationStore.setUnreadCount(result.unread_count);
  } finally {
    loading.value = false;
  }
}

async function loadMore(): Promise<void> {
  loadingMore.value = true;
  try {
    const nextPage = page.value + 1;
    const result = await getNotifications({ page: nextPage, page_size: pageSize });
    notifications.value = [...notifications.value, ...result.items];
    page.value = nextPage;
    hasMore.value = notifications.value.length < total.value;
  } finally {
    loadingMore.value = false;
  }
}

async function handleMarkAllRead(): Promise<void> {
  markingAll.value = true;
  try {
    await markAllAsRead();
    notifications.value.forEach((n) => {
      n.read = true;
    });
    notificationStore.clearUnreadCount();
  } finally {
    markingAll.value = false;
  }
}

async function handleNotificationClick(notification: Notification): Promise<void> {
  if (!notification.read) {
    try {
      await markAsRead(notification.id);
      notification.read = true;
      notificationStore.decrementUnreadCount();
    } catch {
      // ignore
    }
  }

  if (notification.type === NotificationType.Follow) {
    router.push(`/profile/${notification.actor.id}`);
  } else if (notification.note_id) {
    router.push(`/note/${notification.note_id}`);
  }
}

function getNotificationIcon(type: NotificationType) {
  switch (type) {
    case NotificationType.Like:
      return Heart;
    case NotificationType.Comment:
      return MessageCircle;
    case NotificationType.Follow:
      return UserPlus;
    default:
      return Heart;
  }
}

function getNotificationText(type: NotificationType): string {
  return notificationTypeLabel[type] || "";
}

function formatTime(dateString: string): string {
  const date = new Date(dateString);
  const now = new Date();
  const diff = now.getTime() - date.getTime();
  const minutes = Math.floor(diff / 60000);
  const hours = Math.floor(diff / 3600000);
  const days = Math.floor(diff / 86400000);

  if (minutes < 1) return "刚刚";
  if (minutes < 60) return `${minutes}分钟前`;
  if (hours < 24) return `${hours}小时前`;
  if (days < 7) return `${days}天前`;
  return date.toLocaleDateString("zh-CN");
}
</script>

<style scoped>
.notifications-page {
  max-width: 700px;
  margin: 0 auto;
  padding: 24px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.page-header h1 {
  margin: 0;
  font-size: 24px;
  font-weight: 600;
  color: #1a1a1a;
}

.loading-container {
  padding: 60px 0;
}

.notification-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.notification-item {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  padding: 16px;
  background: #fff;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.2s ease;
  border: 1px solid #f0f0f0;
  position: relative;
}

.notification-item:hover {
  background: #fafafa;
  transform: translateX(2px);
}

.notification-item.unread {
  background: #f0f7ff;
  border-color: #e0efff;
}

.notification-avatar {
  position: relative;
  flex-shrink: 0;
}

.notification-icon {
  position: absolute;
  bottom: -4px;
  right: -4px;
  background: #fff;
  border-radius: 50%;
  padding: 3px;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.notification-icon :deep(svg) {
  color: #409eff;
}

.notification-content {
  flex: 1;
  min-width: 0;
}

.notification-text {
  font-size: 14px;
  color: #333;
  line-height: 1.5;
}

.actor-name {
  font-weight: 600;
  color: #1a1a1a;
  margin-right: 4px;
}

.action-text {
  color: #666;
}

.comment-preview {
  margin-top: 6px;
  padding: 8px 12px;
  background: #f5f5f5;
  border-radius: 6px;
  font-size: 13px;
  color: #666;
  line-height: 1.5;
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
}

.notification-time {
  margin-top: 6px;
  font-size: 12px;
  color: #999;
}

.unread-dot {
  width: 8px;
  height: 8px;
  background: #409eff;
  border-radius: 50%;
  flex-shrink: 0;
  margin-left: 8px;
}

.load-more {
  display: flex;
  justify-content: center;
  padding: 24px 0;
}
</style>
