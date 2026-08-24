<template>
  <div class="review-page">
    <div class="page-header">
      <h2>语义审核中心</h2>
      <el-tag type="warning">待审核: {{ pagination.total }}</el-tag>
    </div>

    <el-card>
      <el-table :data="list" stripe v-loading="loading">
        <el-table-column prop="id" label="ID" width="100" />
        <el-table-column prop="text" label="用户原话" min-width="220" show-overflow-tooltip />
        <el-table-column prop="context" label="上下文" min-width="180" show-overflow-tooltip />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.status === '待审核' ? 'warning' : row.status === '已通过' ? 'success' : 'info'">
              {{ row.status }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="时间" width="150" />
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <template v-if="row.status === '待审核'">
              <el-button size="small" type="success" @click="showApprove(row)">通过</el-button>
              <el-button size="small" type="danger" @click="handleReject(row)">驳回</el-button>
            </template>
            <el-tag v-else>已处理</el-tag>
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

    <!-- 审核通过对话框 -->
    <el-dialog v-model="approveVisible" title="审核通过 — 补充解决方案" width="600px">
      <div class="review-text">
        <el-tag type="info">用户原话</el-tag>
        <p>{{ approveForm.text }}</p>
      </div>
      <el-form :model="approveForm" label-width="100px" style="margin-top:16px">
        <el-form-item label="解决方案">
          <el-input v-model="approveForm.solution" type="textarea" :rows="5" placeholder="请补充完整的维修解决方案" />
        </el-form-item>
        <el-form-item label="关联车型">
          <el-select v-model="approveForm.car_models" multiple style="width:100%">
            <el-option label="丰田" value="丰田" />
            <el-option label="大众" value="大众" />
            <el-option label="本田" value="本田" />
            <el-option label="别克" value="别克" />
            <el-option label="宝马" value="宝马" />
          </el-select>
        </el-form-item>
        <el-form-item label="标签">
          <el-select v-model="approveForm.tags" multiple style="width:100%">
            <el-option label="发动机" value="发动机" />
            <el-option label="变速箱" value="变速箱" />
            <el-option label="刹车系统" value="刹车系统" />
            <el-option label="电气系统" value="电气系统" />
            <el-option label="空调系统" value="空调系统" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="approveVisible=false">取消</el-button>
        <el-button type="primary" @click="handleApprove">确认入库</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import api from '../../api'

const list = ref([])
const loading = ref(false)
const pagination = ref({ page: 1, pageSize: 20, total: 0 })

const approveVisible = ref(false)
const approveId = ref('')
const approveForm = ref({ text: '', solution: '', car_models: [], tags: [] })

async function loadList() {
  loading.value = true
  try {
    const res = await api.get('/review', {
      params: {
        status: '待审核',
        page: pagination.value.page,
        page_size: pagination.value.pageSize,
      },
    })
    list.value = res.data?.items || []
    pagination.value.total = res.data?.total || 0
  } catch (e) { console.error(e) }
  loading.value = false
}

function showApprove(row) {
  approveId.value = row.id
  approveForm.value = { text: row.text, solution: '', car_models: [], tags: [] }
  approveVisible.value = true
}

async function handleApprove() {
  if (!approveForm.value.solution) {
    ElMessage.warning('请填写解决方案')
    return
  }
  try {
    await api.post(`/review/${approveId.value}/approve`, approveForm.value)
    ElMessage.success('审核通过，已入库')
    approveVisible.value = false
    loadList()
  } catch (e) { ElMessage.error('操作失败') }
}

async function handleReject(row) {
  await ElMessageBox.confirm(`确定驳回「${row.text}」吗？`, '确认')
  try {
    await api.post(`/review/${row.id}/reject`)
    ElMessage.success('已驳回')
    loadList()
  } catch (e) {
    console.error(e)
    ElMessage.error('驳回失败，请重试')
  }
}

onMounted(loadList)
</script>

<style scoped>
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}
.review-text {
  background: #f5f7fa;
  padding: 12px;
  border-radius: 4px;
}
.review-text p {
  margin-top: 8px;
  color: #303133;
}
</style>