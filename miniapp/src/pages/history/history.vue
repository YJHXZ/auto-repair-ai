<script setup>
import { ref, onMounted } from 'vue'

const BASE_URL = 'http://localhost:8000'
const userId = 'anonymous'
const historyList = ref([])
const loading = ref(false)

onMounted(() => {
  loading.value = true
  uni.request({
    url: BASE_URL + '/api/chat/history?user_id=' + userId,
    method: 'GET',
    success(res) {
      const data = res.data?.data
      if (data) {
        historyList.value = data.items || []
      }
    },
    fail() {},
    complete() {
      loading.value = false
    }
  })
})
</script>

<template>
  <view class="history-page">
    <view class="page-title">咨询历史</view>
    <view class="history-list" v-if="!loading">
      <view
        v-for="item in historyList"
        :key="item.id"
        class="history-item"
      >
        <view class="item-header">
          <text class="item-title">{{ item.first_message }}</text>
          <text class="item-time">{{ item.created_at }}</text>
        </view>
        <view class="item-footer">
          <text class="item-last">{{ item.last_message }}</text>
          <view v-if="item.workorder_id" class="wo-tag">
            已建工单
          </view>
        </view>
      </view>
      <view v-if="historyList.length === 0 && !loading" class="empty">
        <text>暂无咨询记录</text>
      </view>
    </view>
  </view>
</template>

<style>
.history-page {
  padding: 20px;
  min-height: 100vh;
  background: #F5F5F5;
}
.page-title {
  font-size: 20px;
  font-weight: bold;
  margin-bottom: 16px;
}
.history-item {
  background: #fff;
  border-radius: 8px;
  padding: 14px;
  margin-bottom: 10px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.05);
}
.item-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.item-title {
  font-size: 15px;
  color: #303133;
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  margin-right: 10px;
}
.item-time {
  font-size: 12px;
  color: #909399;
  white-space: nowrap;
}
.item-footer {
  display: flex;
  justify-content: space-between;
  margin-top: 8px;
  align-items: center;
}
.item-last {
  font-size: 13px;
  color: #909399;
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.wo-tag {
  padding: 3px 8px;
  background: #fdf6ec;
  color: #e6a23c;
  font-size: 12px;
  border-radius: 4px;
  margin-left: 8px;
}
.empty {
  text-align: center;
  color: #909399;
  padding: 80px 0;
}
</style>