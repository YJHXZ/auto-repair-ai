<template>
  <div class="settings-page">
    <h2 style="margin-bottom:16px">系统设置</h2>

    <!-- AI 模型 Key 配置 -->
    <el-card>
      <template #header>
        AI 模型配置
        <el-tag size="small" :type="anyKeyConfigured ? 'success' : 'info'" style="margin-left:12px">
          {{ anyKeyConfigured ? '已配置' : '未配置（AI将使用兜底回复）' }}
        </el-tag>
      </template>

      <el-tabs v-model="activeTab">
        <!-- ERNIE / 百度千帆 -->
        <el-tab-pane label="ERNIE 文心一言（主模型）" name="ernie">
          <el-form :model="config" label-width="140px">
            <el-form-item label="Access Key">
              <el-input v-model="config.ernie_access_key" placeholder="百度千帆 API Access Key" show-password />
            </el-form-item>
            <el-form-item label="Secret Key">
              <el-input v-model="config.ernie_secret_key" placeholder="百度千帆 API Secret Key" show-password />
            </el-form-item>
            <el-form-item label="模型名称">
              <el-input v-model="config.ernie_model" placeholder="如 ernie-3.5-8k" />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="testErnie">测试连接</el-button>
            </el-form-item>
            <div style="background:#f0f9eb;border:1px solid #e1f3d8;border-radius:4px;padding:10px 14px;font-size:13px;color:#67c23a">
              <div>1. 注册百度千帆：<a href="https://cloud.baidu.com/product/qianfan" target="_blank" style="color:#409EFF">cloud.baidu.com/product/qianfan</a></div>
              <div>2. 在「控制台 → 应用管理」创建应用，获取 Access Key 和 Secret Key</div>
              <div>3. 选择「文心一言」模型，模型名填入上方（默认 ernie-3.5-8k）</div>
            </div>
          </el-form>
        </el-tab-pane>

        <!-- SenseNova -->
        <el-tab-pane label="SenseNova（备用模型）" name="sensenova">
          <el-form :model="config" label-width="140px">
            <el-form-item label="API Key">
              <el-input v-model="config.sensenova_api_key" placeholder="SenseNova API Key" show-password />
            </el-form-item>
            <el-form-item label="模型名称">
              <el-input v-model="config.sensenova_model" placeholder="如 sensenova-6.7-flash-lite" />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="testSenseNova">测试连接</el-button>
            </el-form-item>
            <div style="background:#f0f9eb;border:1px solid #e1f3d8;border-radius:4px;padding:10px 14px;font-size:13px;color:#67c23a">
              <div>SenseNova 作为 ERNIE 失败时的备用模型，配置后可自动降级</div>
            </div>
          </el-form>
        </el-tab-pane>
      </el-tabs>
    </el-card>

    <!-- RAG 配置 -->
    <el-card style="margin-top:20px">
      <template #header>RAG 检索配置</template>
      <el-form :model="config" label-width="140px">
        <el-form-item label="相似度阈值">
          <el-slider v-model="config.similarity_threshold" :min="0" :max="1" :step="0.05" show-input />
          <span style="margin-left:12px;color:#909399">低于此值的检索结果将触发工单生成</span>
        </el-form-item>
        <el-form-item label="对话上下文窗口">
          <el-input-number v-model="config.chat_context_window" :min="1" :max="50" />
        </el-form-item>
        <el-form-item label="检索 Top-K">
          <el-input-number v-model="config.rag_search_top_k" :min="1" :max="20" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="saveConfig">保存所有配置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 系统状态 -->
    <el-card style="margin-top:20px">
      <template #header>系统状态</template>
      <el-table :data="statusItems" stripe>
        <el-table-column prop="item" label="项目" />
        <el-table-column prop="value" label="值" />
        <el-table-column prop="status" label="状态" width="120">
          <template #default="{ row }">
            <el-tag :type="row.type" size="small" v-if="row.type">{{ row.statusLabel }}</el-tag>
            <span v-else>-</span>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import api from '../../api'

const activeTab = ref('ernie')

const config = ref({
  similarity_threshold: 0.6,
  chat_context_window: 10,
  rag_search_top_k: 5,
  ernie_access_key: '',
  ernie_secret_key: '',
  ernie_model: 'ernie-3.5-8k',
  sensenova_api_key: '',
  sensenova_model: 'sensenova-6.7-flash-lite',
})

const ernieConfigured = computed(() => {
  return config.value.ernie_access_key && config.value.ernie_secret_key
})
const sensenovaConfigured = computed(() => {
  return config.value.sensenova_api_key
})
const anyKeyConfigured = computed(() => {
  return ernieConfigured.value || sensenovaConfigured.value
})

const statusItems = ref([])

async function loadConfig() {
  try {
    const res = await api.get('/system/config')
    if (res) config.value = { ...config.value, ...res }
  } catch (e) {
    console.error('[Settings] 加载配置失败:', e)
    ElMessage.error('加载配置失败')
  }
}

async function saveConfig() {
  try {
    await api.put('/system/config', config.value)
    ElMessage.success('配置已保存，AI问答将立即使用新配置')
    await loadConfig()
    await loadStatus()
  } catch (e) {
    console.error('[Settings] 保存配置失败:', e)
    ElMessage.error('保存配置失败，请重试')
  }
}

async function testErnie() {
  if (!config.value.ernie_access_key || !config.value.ernie_secret_key) {
    ElMessage.warning('请先填写 Access Key 和 Secret Key')
    return
  }
  ElMessage.info('正在测试 ERNIE 连接...')
  try {
    const res = await api.post('/system/test-ernie', {
      access_key: config.value.ernie_access_key,
      secret_key: config.value.ernie_secret_key,
    })
    if (res?.ok) {
      ElMessage.success(`ERNIE 连接成功！回复: ${res.result || '正常'}`)
    } else {
      ElMessage.error(`ERNIE 连接失败: ${res?.error || '未知错误'}`)
    }
  } catch (e) {
    console.error(e)
    ElMessage.error('ERNIE 测试连接失败，请检查 Key 是否正确')
  }
}

async function testSenseNova() {
  if (!config.value.sensenova_api_key) {
    ElMessage.warning('请先填写 SenseNova API Key')
    return
  }
  ElMessage.info('正在测试 SenseNova 连接...')
  try {
    const res = await api.post('/system/test-sensenova', {
      api_key: config.value.sensenova_api_key,
      model: config.value.sensenova_model,
    })
    if (res?.ok) {
      ElMessage.success(`SenseNova 连接成功！回复: ${res.result || '正常'}`)
    } else {
      ElMessage.error(`SenseNova 连接失败: ${res?.error || '未知错误'}`)
    }
  } catch (e) {
    console.error(e)
    ElMessage.error('SenseNova 测试连接失败，请检查 Key 是否正确')
  }
}

async function loadStatus() {
  try {
    const h = await api.get('/health')
    const wo = await api.get('/workorders/stats')
    const kn = await api.get('/knowledge/count')
    statusItems.value = [
      { item: '后端状态', value: h?.status || 'unknown', statusLabel: '运行中', type: 'success' },
      { item: '向量库条目数', value: h?.vector_count || 0 },
      { item: '工单总数', value: wo?.total || 0 },
      { item: '知识库条目', value: kn?.total || 0 },
      { item: 'ERNIE（主模型）', value: config.value.ernie_model || '-',
        statusLabel: ernieConfigured.value ? '已配置' : '未配置',
        type: ernieConfigured.value ? 'success' : 'info' },
      { item: 'SenseNova（备用）', value: config.value.sensenova_model || '-',
        statusLabel: sensenovaConfigured.value ? '已配置' : '未配置',
        type: sensenovaConfigured.value ? 'success' : 'info' },
    ]
  } catch (e) { console.error(e) }
}

onMounted(async () => {
  await loadConfig()
  await loadStatus()
})
</script>