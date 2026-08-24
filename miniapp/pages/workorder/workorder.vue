<template>
  <view class="wo-page">
    <view class="page-title">我的工单</view>
    <view class="wo-list" v-if="!loading">
      <view
        v-for="(wo, idx) in workorders"
        :key="idx"
        class="wo-item"
      >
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
        <button v-if="wo.status === '待接单'" class="btn-accept" @tap="updateStatus(wo.id, '维修中')">接单</button>
        <button v-else-if="wo.status === '维修中'" class="btn-complete" @tap="completeWorkorder(wo.id)">完成维修</button>
      </view>
      <view v-if="workorders.length === 0 && !loading" class="empty">
        <text>暂无工单</text>
      </view>
    </view>
    <view v-else class="empty">
      <text>加载中...</text>
    </view>
  </view>
</template>

<script>
export default {
  data() {
    return {
      BASE_URL: 'http://localhost:8000',
      userId: 'anonymous',
      workorders: [],
      loading: false,
    }
  },
  onShow: function() {
    this.loadWorkorders()
  },
  methods: {
    loadWorkorders: function() {
      var self = this
      self.loading = true
      uni.request({
        url: self.BASE_URL + '/api/workorders?user_id=' + self.userId,
        method: 'GET',
        success: function(res) {
          if (res.statusCode === 200 && res.data && res.data.data) {
            self.workorders = res.data.data.items || []
          }
        },
        fail: function() {
          self.workorders = []
        },
        complete: function() {
          self.loading = false
        }
      })
    },
    updateStatus: function(id, status) {
      var self = this
      uni.request({
        url: self.BASE_URL + '/api/workorders/' + id + '/status',
        method: 'PATCH',
        header: { 'Content-Type': 'application/json' },
        data: { status: status },
        success: function() {
          self.loadWorkorders()
        }
      })
    },
    completeWorkorder: function(id) {
      var self = this
      uni.showModal({
        title: '完成维修',
        content: '请输入维修费用（元）',
        editable: true,
        success: function(res) {
          if (res.confirm && res.content) {
            uni.request({
              url: self.BASE_URL + '/api/workorders/' + id + '/complete',
              method: 'PATCH',
              header: { 'Content-Type': 'application/json' },
              data: {
                status: '已完成',
                cost: parseFloat(res.content),
                repair_record: '维修完成',
              },
              success: function() {
                self.loadWorkorders()
              }
            })
          }
        }
      })
    }
  }
}
</script>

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
.wo-status.warning {
  background: #fdf6ec;
  color: #e6a23c;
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
.btn-accept {
  margin-top: 10px;
  background: #409EFF;
  color: #fff;
  font-size: 13px;
  border-radius: 4px;
}
.btn-complete {
  margin-top: 10px;
  background: #67c23a;
  color: #fff;
  font-size: 13px;
  border-radius: 4px;
}
.empty {
  text-align: center;
  color: #909399;
  padding: 80px 0;
}
</style>