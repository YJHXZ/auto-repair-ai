<template>
  <view class="custom-tab-bar">
    <view
      v-for="(item, idx) in tabs"
      :key="idx"
      class="tab-item"
      :class="{ active: active === idx }"
      @tap="go(idx)"
    >
      <text class="tab-icon">{{ item.icon }}</text>
      <text class="tab-text">{{ item.label }}</text>
    </view>
  </view>
</template>

<script setup lang="ts">
const props = defineProps<{
  active: number
}>()

const tabs = [
  { icon: '💬', label: '智能问答', path: '/pages/index/index' },
  { icon: '📋', label: '我的工单', path: '/pages/workorder/workorder' },
  { icon: '📝', label: '咨询历史', path: '/pages/history/history' },
  { icon: '⭐', label: '评价', path: '/pages/review/review' },
]

function go(idx: number) {
  if (idx === props.active) return
  uni.switchTab({
    url: tabs[idx].path,
    fail: () => {
      uni.navigateTo({ url: tabs[idx].path })
    },
  })
}
</script>

<style scoped>
.custom-tab-bar {
  position: fixed;
  left: 0;
  right: 0;
  bottom: 0;
  display: flex;
  background: #fff;
  border-top: 1px solid #eee;
  height: 88rpx;
  z-index: 10001;
  box-sizing: border-box;
}
.tab-item {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: #999;
}
.tab-item.active { color: #1976D2; }
.tab-icon { font-size: 34rpx; line-height: 1.2; }
.tab-text { font-size: 18rpx; line-height: 1.2; margin-top: 2rpx; }

:deep(.uni-tabbar) { display: none !important; }
:deep(.uni-tabbar-capsule-left),
:deep(.uni-tabbar-capsule-right) { display: none !important; }
</style>