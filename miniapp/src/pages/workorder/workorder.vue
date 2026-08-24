<script setup>
import { ref, onMounted } from 'vue'

const BASE_URL = 'http://localhost:8000'
const userId = 'anonymous'
const workorders = ref([])
const loading = ref(false)

onMounted(() => {
  loading.value = true
  uni.request({
    url: BASE_URL + '/api/workorders?user_id=' + userId,
    method: 'GET',
    success(res) {
      const data = res.data?.data
      if (data) {
        workorders.value = data.items || []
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
  <view class="wo-page">
    <view class="page-title">我的工单</view>
    <view class="wo-list" v-if="!loading">
      <view
        v-for="wo in workorders"
        :key="wo.id"
        class="wo-item"
      >
        <view class="wo-header">
          <text class="wo-id">{{ wo.id }}</text>
          <text class="wo-status" v-if="wo.status === '待接单' || wo.status === '维修中'">{{ wo.status }}</text>
          <text class="wo-status success" v-else-if="wo.status === '已完成'">{{ wo.status }}</text>
          <text class="wo-status" v-else>{{ wo.status }}</text>
        </view>
        <view class="wo-body">
          <text class="wo-car">{{ wo.car_model }}</text>
          <text class="wo-desc">{{ wo.fault_desc }}</text>
        </view>
        <view class="wo-footer">
          <text class="wo-time">{{ wo.created_at }}</text>
          <text v-if="wo.cost" class="wo-cost">¥{{ wo.cost }}</text>
        </view>
      </view>
      <view v-if="workorders.length === 0 && !loading" class="empty">
        <text>暂无工单</text>
      </view>
    </view>
  </view>
</template>

<style>
.wo-page {
  padding: 20px;
  min-height: 100vh;
  background: #F5F5F5;
}
.page-title {
  font-size: 20px;
  font-weight: bold;
  margin-bottom: 16px;
}
.wo-item {
  background: #fff;
  border-radius: 8px;
  padding: 14px;
  margin-bottom: 10px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.05);
}
.wo-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.wo-id {
  font-size: 13px;
  color: #909399;
}
.wo-status {
  padding: 3px 10px;
  border-radius: 4px;
  font-size: 12px;
  background: #f0f2f5;
  color: #606266;
}
.wo-status.success {
  background: #f0f9eb;
  color: #67c23a;
}
.wo-body {
  margin-top: 10px;
}
.wo-car {
  font-size: 15px;
  font-weight: bold;
  color: #303133;
}
.wo-desc {
  display: block;
  margin-top: 6px;
  font-size: 13px;
  color: #606266;
  line-height: 1.5;
}
.wo-footer {
  display: flex;
  justify-content: space-between;
  margin-top: 10px;
  padding-top: 10px;
  border-top: 1px solid #f5f7fa;
}
.wo-time {
  font-size: 12px;
  color: #909399;
}
.wo-cost {
  font-size: 14px;
  color: #f56c6c;
  font-weight: bold;
}
.empty {
  text-align: center;
  color: #909399;
  padding: 80px 0;
}
</style>