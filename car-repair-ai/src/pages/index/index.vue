<script setup lang="ts">
import { ref, nextTick, onUnmounted } from 'vue'
import CustomTabBar from '@/components/custom-tab-bar/custom-tab-bar.vue'

// 如需修改 API 地址，请修改此处（生产环境建议通过环境变量或编译时替换）
const BASE_URL = 'http://localhost:8000'
const WS_URL = 'ws://localhost:8000/ws/chat'
const isH5 = process.env.UNI_PLATFORM === 'h5'

interface Message {
  role: 'user' | 'assistant' | 'error'
  content: string
  isTyping?: boolean
  isThinking?: boolean
  sources?: string[]
}

const selectedCar = ref('')
const inputText = ref('')
const messages = ref<Message[]>([])
const isLoading = ref(false)
const showLoading = ref(false)
const workorderId = ref('')
const scrollIntoView = ref('')

// 打字机定时器，用于页面卸载时清理
let typingTimer: number | null = null

// ====== WebSocket 连接管理 ======
let wsReady = false
const wsLock = ref(false)

function ensureWebSocket(callback: () => void) {
  if (wsReady && !wsLock.value) {
    wsLock.value = true
    callback()
    return
  }
  if (wsLock.value) {
    // 已有连接在进行中，稍后重试
    setTimeout(() => ensureWebSocket(callback), 500)
    return
  }

  wsLock.value = true

  uni.onSocketOpen(() => {
    wsReady = true
    wsLock.value = false
    callback()
  })

  uni.onSocketMessage((res) => {
    const raw = typeof res.data === 'string' ? res.data : ''
    for (const ev of raw.split('\n\n')) {
      if (!ev.startsWith('data: ')) continue
      try { handleWSEvent(JSON.parse(ev.slice(6))) } catch (e) { console.error('[WS] parse error:', e) }
    }
  })

  uni.onSocketClose(() => {
    wsReady = false
    wsLock.value = false
    showLoading.value = false
    isLoading.value = false
    scrollToBottom()
    // 不自动重连，下次发送消息时重新连接
  })

  uni.onSocketError(() => {
    wsReady = false
    wsLock.value = false
    showLoading.value = false
    isLoading.value = false
    uni.showToast({ title: '网络连接失败', icon: 'none', duration: 2000 })
  })

  uni.connectSocket({ url: WS_URL })
}

function handleWSEvent(data: any) {
  if (data.type === 'metadata') {
    const last = messages.value[messages.value.length - 1]
    if (last && data.sources?.length) last.sources = data.sources
  }
  else if (data.type === 'thinking') {
    const msg = messages.value[messages.value.length - 1]
    if (msg && !msg.isThinking) {
      msg.isThinking = true
      msg.content += '正在分析...'
      scrollToBottom()
    }
  }
  else if (data.type === 'error') {
    uni.showToast({ title: data.message || '系统错误', icon: 'none', duration: 3000 })
  }
  else if (data.type === 'content') {
    const msg = messages.value[messages.value.length - 1]
    if (msg) {
      const idx = msg.content.indexOf('正在分析...')
      if (idx !== -1) { msg.content = msg.content.slice(0, idx); msg.isThinking = false }
      msg.content += data.content
      scrollToBottom()
    }
  }
  else if (data.type === 'done') {
    const msg = messages.value[messages.value.length - 1]
    if (msg) { msg.isTyping = false; msg.isThinking = false }
    if (data.workorder_id) workorderId.value = data.workorder_id
    scrollToBottom()
    isLoading.value = false
    wsLock.value = false
  }
}

function sendMessage() {
  const text = inputText.value.trim()
  if (!text || isLoading.value) return

  messages.value.push({ role: 'user', content: text })
  inputText.value = ''
  isLoading.value = true
  showLoading.value = true
  workorderId.value = ''

  if (isH5) {
    streamRequest(text)
  } else {
    wsRequest(text)
  }
}

function wsRequest(text: string) {
  const msgObj: Message = { role: 'assistant', content: '', isTyping: true }
  messages.value.push(msgObj)

  ensureWebSocket(() => {
    uni.sendSocketMessage({
      data: JSON.stringify({
        message: text,
        car_model: selectedCar.value || undefined,
        session_id: 'anonymous',
      }),
    })
  })
}

async function streamRequest(text: string) {
  const msgObj: Message = { role: 'assistant', content: '', isTyping: true }
  messages.value.push(msgObj)

  try {
    const res = await uni.request({
      url: `${BASE_URL}/api/chat/fast`,
      method: 'POST',
      header: { 'Content-Type': 'application/json' },
      data: {
        message: text,
        car_model: selectedCar.value || undefined,
        session_id: 'anonymous',
      },
      timeout: 60000,
    })
    const data: any = res.data?.data || {}
    const answer = String(data.answer || '暂无相关知识库内容，建议详细描述故障症状后重试。')
    if (data.sources?.length) msgObj.sources = data.sources

    // 打字流水效果
    let i = 0
    let lastScroll = 0
    typingTimer = setInterval(() => {
      if (i >= answer.length) {
        clearInterval(typingTimer!)
        typingTimer = null
        msgObj.isTyping = false
        scrollToBottom()
        return
      }
      msgObj.content = answer.slice(0, i + 1)
      i++
      lastScroll++
      if (lastScroll >= 5) {
        lastScroll = 0
        scrollToBottom()
      }
    }, 30)

    if (data.workorder_id) workorderId.value = data.workorder_id
  } catch (e: any) {
    console.error('[chat] error:', e.message || e.errMsg || '未知错误')
    const last = messages.value[messages.value.length - 1]
    if (last?.role === 'assistant' && !last.content) {
      messages.value.pop()
    }
    uni.showToast({ title: '网络请求失败', icon: 'none', duration: 2000 })
  } finally {
    showLoading.value = false
    isLoading.value = false
  }
}

function quickSend(text: string) {
  inputText.value = text
  sendMessage()
}

function scrollToBottom() {
  nextTick(() => {
    scrollIntoView.value = `msg-${messages.value.length - 1}`
  })
}

onUnmounted(() => {
  if (typingTimer !== null) {
    clearInterval(typingTimer)
    typingTimer = null
  }
})
</script>

<template>
  <view class="page">
    <custom-tab-bar :active="0" />
    <view class="header">
      <text class="title">汽修AI顾问</text>
      <text class="subtitle">智能诊断 · 快速维修方案</text>
    </view>

    <view class="car-bar">
      <text class="car-label">🚗</text>
      <scroll-view scroll-x class="car-scroll" show-scrollbar="false">
        <view
          v-for="(m, idx) in ['丰田', '大众', '本田', '别克', '宝马', '奔驰', '日产', '通用']"
          :key="idx"
          class="car-chip"
          :class="{ active: selectedCar === m }"
          @tap="selectedCar = m"
        >{{ m }}</view>
      </scroll-view>
    </view>

    <view class="quick-bar">
      <view
        class="quick-chip"
        v-for="q in ['发动机异响', '刹车异响', '空调不制冷', '油耗高', '故障灯亮']"
        :key="q"
        @tap="quickSend(q)"
      >{{ q }}</view>
    </view>

    <scroll-view
      class="chat-wrap"
      scroll-y
      :scroll-into-view="scrollIntoView"
    >
      <view
        v-for="(msg, idx) in messages"
        :key="'msg-' + idx"
        :id="'msg-' + idx"
        class="msg-row"
        :class="msg.role"
      >
        <view class="avatar" v-if="msg.role === 'user'">👤</view>
        <view class="avatar" v-else>🔧</view>
        <view class="bubble">
          <text class="bubble-text">{{ msg.content }}</text>
          <view v-if="msg.isThinking" class="blink-cursor">▍</view>
          <view v-if="msg.isTyping && !msg.content" class="typing-dots">
            <view class="dot"></view>
            <view class="dot"></view>
            <view class="dot"></view>
          </view>
          <view v-if="msg.sources?.length" class="src-box">
            <text class="src-label">📚 引用来源</text>
            <view class="src-tags">
              <text v-for="(s, i) in msg.sources" :key="i" class="src-tag">{{ s }}</text>
            </view>
          </view>
        </view>
      </view>
      <view v-if="showLoading && messages.length === 0" class="loading-tip">
        <text>正在连接...</text>
      </view>
    </scroll-view>

    <view class="input-bar">
      <input
        class="input-field"
        v-model="inputText"
        placeholder="描述故障症状，如：发动机有异响..."
        :disabled="isLoading"
        confirm-type="send"
        @confirm="sendMessage"
      />
      <view
        class="send-btn"
        :class="{ disabled: !inputText.trim() || isLoading }"
        @tap="sendMessage"
      >
        <text>{{ isLoading ? '...' : '发送' }}</text>
      </view>
    </view>
  </view>
</template>

<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
page { background: #f0f2f5; height: 100%; }

.page {
  display: flex;
  flex-direction: column;
  height: 100vh;
  background: #f0f2f5;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
  box-sizing: border-box;
  overflow: hidden;
  padding-bottom: 220rpx;
}

.input-bar {
  position: fixed;
  left: 0;
  right: 0;
  bottom: 88rpx;
  display: flex;
  align-items: center;
  gap: 12rpx;
  padding: 12rpx 20rpx;
  background: #fff;
  border-top: 1px solid #eee;
  z-index: 9999;
  box-sizing: border-box;
}

.header {
  background: linear-gradient(135deg, #1976D2, #0D47A1);
  color: #fff;
  padding: 24rpx 30rpx 20rpx;
  text-align: center;
  flex-shrink: 0;
}
.header .title {
  font-size: 38rpx;
  font-weight: 700;
  display: block;
  margin-bottom: 4rpx;
}
.header .subtitle {
  font-size: 24rpx;
  opacity: 0.8;
}

.car-bar {
  display: flex;
  align-items: center;
  gap: 12rpx;
  padding: 16rpx 24rpx;
  background: #fff;
  border-bottom: 1px solid #eee;
  flex-shrink: 0;
}
.car-label { font-size: 30rpx; flex-shrink: 0; }
.car-scroll {
  white-space: nowrap;
  flex: 1;
  display: flex;
  gap: 10rpx;
  overflow-x: auto;
}
.car-chip {
  display: inline-block;
  padding: 10rpx 24rpx;
  background: #f0f2f5;
  border-radius: 24rpx;
  font-size: 26rpx;
  color: #666;
  white-space: nowrap;
}
.car-chip.active {
  background: #1976D2;
  color: #fff;
  font-weight: 600;
}

.quick-bar {
  display: flex;
  gap: 12rpx;
  padding: 16rpx 24rpx;
  overflow-x: auto;
  background: #fff;
  border-bottom: 1px solid #eee;
  flex-shrink: 0;
}
.quick-chip {
  flex-shrink: 0;
  padding: 8rpx 20rpx;
  background: #E3F2FD;
  color: #1565C0;
  border-radius: 16rpx;
  font-size: 24rpx;
}

.chat-wrap {
  flex: 1;
  height: 0;
  min-height: 0;
  padding: 24rpx;
  overflow-y: auto;
  -webkit-overflow-scrolling: touch;
}
.msg-row {
  display: flex;
  align-items: flex-start;
  gap: 12rpx;
  margin-bottom: 24rpx;
}
.msg-row.user { flex-direction: row-reverse; }

.avatar {
  width: 60rpx;
  height: 60rpx;
  border-radius: 50%;
  background: #e0e0e0;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 30rpx;
  flex-shrink: 0;
}
.msg-row.user .avatar { background: #BBDEFB; }

.bubble {
  max-width: 72%;
  padding: 16rpx 22rpx;
  border-radius: 18rpx;
  background: #fff;
  box-shadow: 0 2rpx 8rpx rgba(0,0,0,0.06);
}
.msg-row.user .bubble {
  background: #1976D2;
  color: #fff;
}
.bubble-text {
  font-size: 28rpx;
  line-height: 1.7;
  white-space: pre-wrap;
  word-break: break-all;
}

.blink-cursor {
  display: inline-block;
  color: #1976D2;
  font-weight: bold;
  animation: cursorBlink 0.7s infinite;
  font-size: 28rpx;
}
@keyframes cursorBlink {
  0%, 49% { opacity: 1; }
  50%, 100% { opacity: 0; }
}

.typing-dots {
  display: flex;
  gap: 8rpx;
  padding: 8rpx 4rpx;
}
.typing-dots .dot {
  width: 10rpx;
  height: 10rpx;
  border-radius: 50%;
  background: #90CAF9;
  animation: dotPulse 1.4s infinite;
}
.typing-dots .dot:nth-child(2) { animation-delay: 0.2s; }
.typing-dots .dot:nth-child(3) { animation-delay: 0.4s; }
@keyframes dotPulse {
  0%, 80%, 100% { opacity: 0.3; transform: scale(0.8); }
  40% { opacity: 1; transform: scale(1.2); }
}

.src-box {
  margin-top: 12rpx;
  padding-top: 12rpx;
  border-top: 1px solid #eee;
}
.src-label { font-size: 22rpx; color: #666; display: block; margin-bottom: 6rpx; }
.src-tags { display: flex; flex-wrap: wrap; gap: 8rpx; }
.src-tag {
  font-size: 22rpx;
  background: #E8F5E9;
  color: #2E7D32;
  padding: 4rpx 12rpx;
  border-radius: 8rpx;
}

.loading-tip {
  text-align: center;
  color: #999;
  font-size: 26rpx;
  padding: 40rpx;
}
.input-field {
  flex: 1;
  background: #f5f6fa;
  border-radius: 28rpx;
  padding: 14rpx 24rpx;
  font-size: 28rpx;
  height: 68rpx;
  line-height: 68rpx;
}
.send-btn {
  flex-shrink: 0;
  background: #1976D2;
  color: #fff;
  padding: 0 32rpx;
  height: 68rpx;
  line-height: 68rpx;
  border-radius: 28rpx;
  font-size: 28rpx;
  font-weight: 600;
}
.send-btn.disabled {
  background: #ccc;
}
</style>