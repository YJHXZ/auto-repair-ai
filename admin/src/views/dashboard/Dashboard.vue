<template>
  <div class="dashboard">
    <el-row :gutter="20">
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-card">
            <div class="stat-icon" style="background:#409EFF">
              <el-icon :size="28"><ChatDotRound /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-num">{{ stats.workorders?.total || 0 }}</div>
              <div class="stat-label">工单总数</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-card">
            <div class="stat-icon" style="background:#E6A23C">
              <el-icon :size="28"><Bell /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-num">{{ stats.workorders?.pending || 0 }}</div>
              <div class="stat-label">待接单</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-card">
            <div class="stat-icon" style="background:#67C23A">
              <el-icon :size="28"><Document /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-num">{{ stats.knowledgeTotal || 0 }}</div>
              <div class="stat-label">知识库条目</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-card">
            <div class="stat-icon" style="background:#F56C6C">
              <el-icon :size="28"><Search /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-num">{{ stats.pendingReview || 0 }}</div>
              <div class="stat-label">待审核</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top:20px">
      <el-col :span="12">
        <el-card>
          <template #header>工单状态分布</template>
          <el-table :data="workorderDist" stripe>
            <el-table-column prop="label" label="状态" />
            <el-table-column prop="value" label="数量" />
          </el-table>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header>系统状态</template>
          <div class="sys-info">
            <el-descriptions :column="1" border>
              <el-descriptions-item label="后端服务">{{ health.status || '检查中...' }}</el-descriptions-item>
              <el-descriptions-item label="向量库条目">{{ health.vector_count ?? '-' }}</el-descriptions-item>
              <el-descriptions-item label="最后更新">{{ lastUpdate }}</el-descriptions-item>
            </el-descriptions>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ChatDotRound, Bell, Document, Search } from '@element-plus/icons-vue'
import api from '../../api'

const stats = ref({})
const workorderDist = ref([])
const health = ref({})
const lastUpdate = ref(new Date().toLocaleString())

onMounted(async () => {
  try {
    const wo = await api.get('/workorders/stats')
    stats.value.workorders = wo
    workorderDist.value = [
      { label: '待接单', value: wo?.pending || 0 },
      { label: '维修中', value: wo?.in_progress || 0 },
      { label: '已完成', value: wo?.completed || 0 },
      { label: '已关闭', value: wo?.closed || 0 },
    ]
  } catch (e) { console.error(e) }

  try {
    const kn = await api.get('/knowledge/count')
    stats.value.knowledgeTotal = kn?.total || 0
  } catch (e) { console.error(e) }

  try {
    const rv = await api.get('/review', { params: { status: '待审核' } })
    stats.value.pendingReview = rv?.total || 0
  } catch (e) { console.error(e) }

  try {
    const h = await api.get('/health')
    health.value = h || {}
    lastUpdate.value = new Date().toLocaleString()
  } catch (e) { console.error(e) }
})
</script>

<style scoped>
.stat-card {
  display: flex;
  align-items: center;
}
.stat-icon {
  width: 56px;
  height: 56px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  margin-right: 16px;
}
.stat-num {
  font-size: 24px;
  font-weight: bold;
  color: #303133
}
.stat-label {
  font-size: 13px;
  color: #909399;
  margin-top: 4px;
}
</style>