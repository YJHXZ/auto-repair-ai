<template>
  <div class="workorder-page">
    <div class="page-header">
      <h2>工单管理</h2>
    </div>

    <el-card>
      <template #header>
        <el-row :gutter="20">
          <el-col :span="6">
            <el-select v-model="filters.status" placeholder="全部状态" clearable>
              <el-option label="待接单" value="待接单" />
              <el-option label="维修中" value="维修中" />
              <el-option label="已完成" value="已完成" />
              <el-option label="已关闭" value="已关闭" />
            </el-select>
          </el-col>
          <el-col :span="6">
            <el-input v-model="filters.car_model" placeholder="按车型筛选" clearable />
          </el-col>
          <el-col :span="6">
            <el-input v-model="filters.user_id" placeholder="按车主ID筛选" clearable />
          </el-col>
          <el-col :span="6">
            <el-button type="primary" @click="loadList">搜索</el-button>
            <el-button @click="resetFilters">重置</el-button>
          </el-col>
        </el-row>
      </template>

      <el-table :data="list" stripe v-loading="loading">
        <el-table-column prop="id" label="工单ID" width="120" />
        <el-table-column prop="car_model" label="车型" width="120" />
        <el-table-column prop="fault_desc" label="故障描述" min-width="180" show-overflow-tooltip />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="statusType(row.status)">{{ row.status }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="ai_analysis" label="AI分析" min-width="160" show-overflow-tooltip />
        <el-table-column prop="cost" label="费用" width="80" />
        <el-table-column prop="created_at" label="创建时间" width="150" />
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="{ row }">
            <el-button size="small" @click="showDetail(row)">详情</el-button>
            <el-button size="small" type="success" @click="showComplete(row)" v-if="row.status !== '已完成' && row.status !== '已关闭'">完成</el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-model:current-page="pagination.page"
        :page-size="pagination.pageSize"
        :total="pagination.total"
        layout="prev, pager, next"
        @current-change="loadList"
      />
    </el-card>

    <!-- 工单详情对话框 -->
    <el-dialog v-model="detailVisible" title="工单详情" width="600px">
      <el-descriptions :column="1" border>
        <el-descriptions-item label="工单ID">{{ detail.id }}</el-descriptions-item>
        <el-descriptions-item label="车型">{{ detail.car_model }}</el-descriptions-item>
        <el-descriptions-item label="故障描述">{{ detail.fault_desc }}</el-descriptions-item>
        <el-descriptions-item label="AI初步分析">{{ detail.ai_analysis }}</el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="statusType(detail.status)">{{ detail.status }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="维修记录">{{ detail.repair_record || '-' }}</el-descriptions-item>
        <el-descriptions-item label="费用">{{ detail.cost || '-' }}</el-descriptions-item>
        <el-descriptions-item label="配件">{{ detail.parts_used || '-' }}</el-descriptions-item>
        <el-descriptions-item label="创建时间">{{ detail.created_at }}</el-descriptions-item>
      </el-descriptions>
    </el-dialog>

    <!-- 完成工单对话框 -->
    <el-dialog v-model="completeVisible" title="完成工单" width="500px">
      <el-form :model="completeForm" label-width="80px">
        <el-form-item label="维修记录">
          <el-input v-model="completeForm.repair_record" type="textarea" :rows="4" />
        </el-form-item>
        <el-form-item label="费用">
          <el-input-number v-model="completeForm.cost" :min="0" />
        </el-form-item>
        <el-form-item label="配件">
          <el-input v-model="completeForm.parts_used" type="textarea" :rows="2" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="completeVisible=false">取消</el-button>
        <el-button type="primary" @click="handleComplete">确认完成</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import api from '../../api'

const list = ref([])
const loading = ref(false)
const filters = ref({ status: '', car_model: '', user_id: '' })
const pagination = ref({ page: 1, pageSize: 20, total: 0 })

const detailVisible = ref(false)
const detail = ref({})

const completeVisible = ref(false)
const completeId = ref('')
const completeForm = ref({ repair_record: '', cost: 0, parts_used: '', status: '已完成' })

const statusType = (s) => {
  const map = { '待接单': '', '维修中': 'warning', '已完成': 'success', '已关闭': 'info' }
  return map[s] || ''
}

async function loadList() {
  loading.value = true
  try {
    const params = { page: pagination.value.page, page_size: pagination.value.pageSize }
    if (filters.value.status) params.status = filters.value.status
    if (filters.value.car_model) params.car_model = filters.value.car_model
    if (filters.value.user_id) params.user_id = filters.value.user_id

    const res = await api.get('/workorders', { params })
    list.value = res?.items || []
    pagination.value.total = res?.total || 0
  } catch (e) {
    console.error(e)
    ElMessage.error('加载工单列表失败')
  }
  loading.value = false
}

function resetFilters() {
  filters.value = { status: '', car_model: '', user_id: '' }
  loadList()
}

function showDetail(row) {
  detail.value = row
  detailVisible.value = true
}

function showComplete(row) {
  completeId.value = row.id
  completeForm.value = { repair_record: '', cost: 0, parts_used: '', status: '已完成' }
  completeVisible.value = true
}

async function handleComplete() {
  try {
    await api.patch(`/workorders/${completeId.value}/complete`, completeForm.value)
    ElMessage.success('工单已完成')
    completeVisible.value = false
    loadList()
  } catch (e) { ElMessage.error('操作失败') }
}

onMounted(loadList)
</script>

<style scoped>
.page-header { margin-bottom: 16px; }
</style>