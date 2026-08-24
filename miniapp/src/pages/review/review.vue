<script setup>
import { ref, onMounted } from 'vue'

const BASE_URL = 'http://localhost:8000'
const workorderId = ref('')
const repairItem = ref('')
const reviewText = ref('')
const rating = ref(0)
const loading = ref(false)
const reviewList = ref([])

onMounted(() => {
  loadReviews()
})

function loadReviews() {
  uni.request({
    url: BASE_URL + '/api/review',
    method: 'GET',
    success(res) {
      const data = res.data?.data
      if (data) {
        reviewList.value = data.items || []
      }
    }
  })
}

function submitReview() {
  if (!reviewText.value.trim()) {
    uni.showToast({ title: '请输入评价内容', icon: 'none' })
    return
  }
  loading.value = true
  uni.request({
    url: BASE_URL + '/api/review',
    method: 'POST',
    header: { 'Content-Type': 'application/json' },
    data: {
      user_id: 'anonymous',
      workorder_id: workorderId.value,
      text: reviewText.value,
      stars: rating.value,
    },
    success(res) {
      loading.value = false
      if (res.statusCode === 200) {
        uni.showToast({ title: '评价已提交' })
        reviewText.value = ''
        workorderId.value = ''
        repairItem.value = ''
        rating.value = 0
        loadReviews()
      }
    },
    fail() {
      loading.value = false
      uni.showToast({ title: '提交失败', icon: 'none' })
    }
  })
}
</script>

<template>
  <view class="review-page">
    <view class="page-title">车辆维修评价</view>

    <view class="review-form">
      <view class="form-group">
        <text class="label">工单编号</text>
        <input v-model="workorderId" class="input" placeholder="输入工单编号（选填）" />
      </view>

      <view class="form-group">
        <text class="label">维修项目</text>
        <input v-model="repairItem" class="input" placeholder="描述维修内容" />
      </view>

      <view class="form-group">
        <text class="label">服务评分</text>
        <view class="star-group">
          <view
            v-for="(s, idx) in 5"
            :key="idx"
            class="star"
            :class="{ filled: idx < rating }"
            @tap="rating = idx + 1"
          >
            <text>\u2605</text>
          </view>
        </view>
      </view>

      <view class="form-group">
        <text class="label">评价内容</text>
        <textarea v-model="reviewText" class="textarea" placeholder="请分享您的维修体验..." />
      </view>

      <button class="submit-btn" :disabled="loading" @tap="submitReview">提交评价</button>
    </view>

    <view class="review-list">
      <view class="list-title">历史评价</view>
      <view
        v-for="(r, idx) in reviewList"
        :key="idx"
        class="review-item"
      >
        <view class="review-header">
          <text class="review-item-text">{{ r.text }}</text>
          <text class="review-stars">{{ r.stars }}\u2605</text>
        </view>
        <text class="review-time">{{ r.created_at }}</text>
      </view>
      <view v-if="reviewList.length === 0 && !loading" class="empty">
        <text>暂无评价记录</text>
      </view>
    </view>
  </view>
</template>

<style>
.review-page {
  padding: 20px;
  min-height: 100vh;
  background: #F5F5F5;
}
.page-title {
  font-size: 20px;
  font-weight: bold;
  margin-bottom: 16px;
}
.review-form {
  background: #fff;
  border-radius: 8px;
  padding: 16px;
  margin-bottom: 20px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.05);
}
.form-group {
  margin-bottom: 14px;
}
.form-group .label {
  font-size: 14px;
  color: #303133;
  margin-bottom: 6px;
  display: block;
}
.form-group .input {
  width: 100%;
  padding: 10px 12px;
  background: #f5f7fa;
  border-radius: 6px;
  font-size: 14px;
  box-sizing: border-box;
}
.form-group .textarea {
  width: 100%;
  min-height: 80px;
  padding: 10px 12px;
  background: #f5f7fa;
  border-radius: 6px;
  font-size: 14px;
  box-sizing: border-box;
}
.star-group {
  display: flex;
  gap: 4px;
}
.star {
  font-size: 24px;
  color: #dcdfe6;
  padding: 2px;
}
.star.filled {
  color: #e6a23c;
}
.submit-btn {
  margin-top: 10px;
  background: #409EFF;
  color: #fff;
  font-size: 15px;
  border-radius: 6px;
}
.submit-btn[disabled] {
  background: #a0cfff;
}
.review-list {
  background: #fff;
  border-radius: 8px;
  padding: 16px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.05);
}
.list-title {
  font-size: 16px;
  font-weight: bold;
  margin-bottom: 12px;
}
.review-item {
  padding: 12px 0;
  border-bottom: 1px solid #f5f7fa;
}
.review-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.review-item-text {
  font-size: 14px;
  color: #303133;
  flex: 1;
}
.review-stars {
  font-size: 13px;
  color: #e6a23c;
  margin-left: 8px;
}
.review-time {
  font-size: 12px;
  color: #909399;
  margin-top: 4px;
}
.empty {
  text-align: center;
  color: #909399;
  padding: 40px 0;
}
</style>