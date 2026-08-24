<template>
  <view class="container">
    <view class="header">
      <text class="title">汽修AI顾问</text>
      <text class="subtitle">智能诊断 · 快速维修方案</text>
    </view>

    <view class="car-select">
      <text class="label">🚗 车型：</text>
      <scroll-view scroll-x class="car-tags">
        <view
          v-for="(m, idx) in carModels"
          :key="idx"
          class="car-tag"
          :class="{ active: selectedCar === m }"
          @tap="selectedCar = m"
        >{{ m }}</view>
      </scroll-view>
    </view>

    <scroll-view scroll-y scroll-into-view="scrollTarget" class="chat-area">
      <view v-for="(msg, idx) in messages" :key="idx" class="message-row">
        <view :class="msg.role === 'user' ? 'msg-user' : 'msg-ai'">
          <text>{{ msg.content }}</text>
          <text v-if="msg.isTyping" class="cursor">▌</text>
        </view>
      </view>
      <view id="scrollTarget" />
    </scroll-view>

    <view class="quick-questions" v-if="messages.length < 2">
      <text class="quick-title">常见问题：</text>
      <view class="quick-list">
        <view class="quick-item" @tap="quickSend('车打火有异响怎么回事')">
          <text>车打火有异响</text>
        </view>
        <view class="quick-item" @tap="quickSend('刹车时方向盘抖动')">
          <text>刹车方向盘抖动</text>
        </view>
        <view class="quick-item" @tap="quickSend('发动机故障灯亮了')">
          <text>发动机故障灯亮</text>
        </view>
        <view class="quick-item" @tap="quickSend('空调不制冷')">
          <text>空调不制冷</text>
        </view>
      </view>
    </view>

    <view class="input-area">
      <input
        v-model="inputText"
        class="input"
        placeholder="描述您的故障症状..."
        confirm-type="send"
        :disabled="isLoading"
        @confirm="sendMessage"
      />
      <button class="send-btn" @tap="sendMessage" :disabled="isLoading">
        发送
      </button>
    </view>

    <view v-if="workorderId" class="workorder-tip">
      <text>⚠️ 已为您生成维修工单，请前往门店检修</text>
    </view>
  </view>
</template>

<script>
export default {
  data() {
    return {
      BASE_URL: 'http://localhost:8000',
      carModels: ['丰田', '大众', '本田', '别克', '宝马', '奔驰', '日产', '通用'],
      selectedCar: '',
      inputText: '',
      messages: [],
      isLoading: false,
      workorderId: '',
      typingTimer: null,
    }
  },
  methods: {
    sendMessage() {
      var self = this
      var text = self.inputText.trim()
      if (!text || self.isLoading) return

      self.messages.push({ role: 'user', content: text })
      self.messages.push({ role: 'assistant', content: '', isTyping: true })
      self.inputText = ''
      self.isLoading = true
      self.workorderId = ''

      uni.request({
        url: self.BASE_URL + '/api/chat/submit',
        method: 'POST',
        header: { 'Content-Type': 'application/json' },
        data: {
          message: text,
          car_model: self.selectedCar,
        },
        success: function(res) {
          if (res.statusCode === 200 && res.data && res.data.data) {
            var data = res.data.data
            var fullAnswer = data.answer || '无回答'
            if (data.workorder_id) {
              self.workorderId = data.workorder_id
            }
            self._streamText(fullAnswer)
          } else {
            self.messages[self.messages.length - 1].content = '服务器响应异常'
            self.messages[self.messages.length - 1].isTyping = false
          }
        },
        fail: function(err) {
          console.log('请求失败:', JSON.stringify(err))
          self.messages[self.messages.length - 1].content = '[网络错误]'
          self.messages[self.messages.length - 1].isTyping = false
        },
        complete: function() {
          self.isLoading = false
        }
      })
    },
    quickSend(text) {
      this.inputText = text
      this.sendMessage()
    },
    _streamText(fullText) {
      var self = this
      var idx = 0
      var charSpeed = 15
      var msgIdx = self.messages.length - 1

      function addChar() {
        if (idx <= fullText.length) {
          self.messages[msgIdx].content = fullText.substring(0, idx)
          idx++
          self.typingTimer = setTimeout(addChar, charSpeed)
        } else {
          self.messages[msgIdx].isTyping = false
        }
      }
      addChar()
    }
  }
}
</script>

<style>
page {
  background: #F5F5F5;
  height: 100vh;
}
.container {
  display: flex;
  flex-direction: column;
  height: 100vh;
}
.header {
  padding: 20px;
  background: linear-gradient(135deg, #409EFF, #66b1ff);
  color: #fff;
}
.header .title {
  font-size: 22px;
  font-weight: bold;
}
.header .subtitle {
  font-size: 13px;
  opacity: 0.9;
  margin-top: 4px;
}
.car-select {
  padding: 10px 15px;
  background: #fff;
  border-bottom: 1px solid #eee;
  display: flex;
  align-items: center;
}
.car-select .label {
  font-size: 14px;
  white-space: nowrap;
  margin-right: 10px;
}
.car-tags {
  flex: 1;
  white-space: nowrap;
}
.car-tag {
  display: inline-block;
  padding: 6px 14px;
  margin-right: 8px;
  border-radius: 20px;
  background: #f0f2f5;
  font-size: 13px;
  color: #606266;
}
.car-tag.active {
  background: #409EFF;
  color: #fff;
}
.chat-area {
  flex: 1;
  padding: 15px;
  overflow-y: auto;
}
.message-row {
  margin-bottom: 12px;
}
.msg-user {
  margin-left: 40px;
  padding: 10px 14px;
  background: #409EFF;
  color: #fff;
  border-radius: 12px 12px 2px 12px;
  max-width: 75%;
  font-size: 14px;
  line-height: 1.5;
}
.msg-ai {
  margin-right: 40px;
  padding: 10px 14px;
  background: #fff;
  color: #303133;
  border-radius: 12px 12px 12px 2px;
  max-width: 75%;
  font-size: 14px;
  line-height: 1.6;
}
.cursor {
  font-size: 14px;
  color: #409EFF;
  animation: blink 0.6s infinite;
}
@keyframes blink {
  0%, 100% { opacity: 1; }
  50% { opacity: 0; }
}
.quick-questions {
  padding: 10px 15px;
  background: #fff;
  border-bottom: 1px solid #eee;
}
.quick-title {
  font-size: 13px;
  color: #909399;
  margin-bottom: 8px;
}
.quick-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}
.quick-item {
  padding: 6px 12px;
  background: #ecf5ff;
  color: #409EFF;
  border-radius: 4px;
  font-size: 13px;
}
.input-area {
  padding: 10px 15px;
  background: #fff;
  display: flex;
  align-items: center;
  border-top: 1px solid #eee;
}
.input {
  flex: 1;
  padding: 10px 14px;
  background: #f5f7fa;
  border-radius: 20px;
  font-size: 14px;
}
.send-btn {
  margin-left: 10px;
  padding: 8px 20px;
  background: #409EFF;
  color: #fff;
  border-radius: 20px;
  font-size: 14px;
}
.send-btn[disabled] {
  background: #a0cfff;
}
.workorder-tip {
  padding: 12px 15px;
  background: #fdf6ec;
  color: #e6a23c;
  font-size: 14px;
  text-align: center;
}
</style>