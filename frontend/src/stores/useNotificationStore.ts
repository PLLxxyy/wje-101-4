import { defineStore } from "pinia";
import { ref } from "vue";

import { getUnreadCount } from "@/api/notification";

export const useNotificationStore = defineStore("notification", () => {
  const unreadCount = ref(0);

  async function refreshUnreadCount(): Promise<void> {
    try {
      const result = await getUnreadCount();
      unreadCount.value = result.unread_count;
    } catch {
      unreadCount.value = 0;
    }
  }

  function setUnreadCount(count: number): void {
    unreadCount.value = count;
  }

  function decrementUnreadCount(): void {
    if (unreadCount.value > 0) {
      unreadCount.value--;
    }
  }

  function clearUnreadCount(): void {
    unreadCount.value = 0;
  }

  return {
    unreadCount,
    refreshUnreadCount,
    setUnreadCount,
    decrementUnreadCount,
    clearUnreadCount
  };
});
