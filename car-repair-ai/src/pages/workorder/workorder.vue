<script setup lang="ts">
import { ref, onMounted, onShow } from 'vue'
import CustomTabBar from '@/components/custom-tab-bar/custom-tab-bar.vue'

const BASE_URL = 'http://localhost:8000'
const workorders = ref<any[]>([])
const loading = ref(false)
const errorMsg = ref('')

function loadWorkorders() {
  loading.value = true
  errorMsg.value = ''
  uni.request({
    url: `${BASE_URL}/api/workorders?user_id=anonymous`,
    method: 'GET',
    timeout: 15000,
    success: (res) => {
      const data = res.data?.data
      if (data) workorders.value = data.items || []
    },
    fail: (err) => {
      errorMsg.value = '网络请求失败，请检查后端服务'
      console.error('[workorder] load error:', err.errMsg || err.message)
    },
    complete: () => { loading.value = false },
  })
}

onMounted(loadWorkorders)
onShow(loadWorkorders)
</script>

<template>
  <view class="wo-page">
    <custom-tab-bar :active="1" />
    <view class="page-title">我的工单</view>
    <view class="wo-list" v-if="!loading">
      <view v-for="(wo, idx) in workorders" :key="wo.id || idx" class="wo-item">
        <view class="wo-header">
          <text class="wo-id">{{ wo.id }}</text>
          <text v-if="wo.status === '待接单' || wo.status === '维修中'" class="wo-status warning">{{ wo.status }}</text>
          <text v-else-if="wo.status === '已完成'" class="wo-status success">{{ wo.status }}</text>
          <text v-else class="wo-status">{{ wo.status }}</text>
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
        <text v-if="errorMsg">{{ errorMsg }}</text>
        <text v-else>暂无工单</text>
      </view>
    </view>
  </view>
</template>

<style>
.wo-page { padding: 20px 20px 108rpx; min-height: 100vh; background: #F5F5F5; box-sizing: border-box; }
.page-title { font-size: 20px; font-weight: bold; margin-bottom: 16px; }
.wo-item { background: #fff; border-radius: 8px; padding: 14px; margin-bottom: 10px; box-shadow: 0 1px 3px rgba(0,0,0,0.05); }
.wo-header { display: flex; justify-content: space-between; align-items: center; }
.wo-id { font-size: 13px; color: #909399; }
.wo-status { padding: 3px 10px; border-radius: 4px; font-size: 12px; background: #f0f2f5; color: #606266; }
.wo-status.warning { background: #fdf6ec; color: #e6a23c; }
.wo-status.success { background: #f0f9eb; color: #67c23a; }
.wo-body { margin-top: 10px; }
.wo-car { font-size: 15px; font-weight: bold; color: #303133; }
.wo-desc { display: block; margin-top: 6px; font-size: 13px; color: #606266; line-height: 1.5; }
.wo-footer { display: flex; justify-content: space-between; margin-top: 10px; padding-top: 10px; border-top: 1px solid #f5f7fa; }
.wo-time { font-size: 12px; color: #909399; }
.wo-cost { font-size: 14px; color: #f56c6c; font-weight: bold; }
.empty { text-align: center; color: #909399; padding: 80px 0; }
</style>