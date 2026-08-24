<template>
  <div class="knowledge-page">
    <div class="page-header">
      <h2>知识库管理</h2>
      <div>
        <el-button type="primary" @click="showAddDialog">
          <el-icon><Plus /></el-icon> 新增条目
        </el-button>
        <el-button type="success" @click="showImportDialog">
          <el-icon><Upload /></el-icon> 批量导入
        </el-button>
      </div>
    </div>

    <el-card>
      <template #header>
        <el-row :gutter="20">
          <el-col :span="8">
            <el-input v-model="filters.car_model" placeholder="按车型筛选" clearable />
          </el-col>
          <el-col :span="8">
            <el-input v-model="filters.tag" placeholder="按标签筛选" clearable />
          </el-col>
          <el-col :span="8">
            <el-button type="primary" @click="loadList">搜索</el-button>
            <el-button @click="resetFilters">重置</el-button>
          </el-col>
        </el-row>
      </template>

      <el-table :data="list" stripe v-loading="loading">
        <el-table-column prop="title" label="标题" min-width="140" />
        <el-table-column prop="symptom" label="故障症状" min-width="160" show-overflow-tooltip />
        <el-table-column prop="solution" label="解决方案" min-width="200" show-overflow-tooltip />
        <el-table-column prop="car_models" label="关联车型" width="150">
          <template #default="{ row }">
            <el-tag size="small" v-for="m in row.car_models" :key="m">{{ m }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="tags" label="标签" width="140">
          <template #default="{ row }">
            <el-tag size="small" type="info" v-for="t in row.tags" :key="t">{{ t }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="updated_at" label="更新时间" width="150" />
        <el-table-column label="操作" width="140" fixed="right">
          <template #default="{ row }">
            <el-button size="small" @click="showEditDialog(row)">编辑</el-button>
            <el-button size="small" type="danger" @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.pageSize"
        :total="pagination.total"
        layout="prev, pager, next"
        @current-change="loadList"
      />
    </el-card>

    <!-- 新增/编辑对话框 -->
    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑知识条目' : '新增知识条目'" width="600px">
      <el-form :model="form" label-width="100px">
        <el-form-item label="标题">
          <el-input v-model="form.title" />
        </el-form-item>
        <el-form-item label="故障症状">
          <el-input v-model="form.symptom" type="textarea" :rows="3" />
        </el-form-item>
        <el-form-item label="解决方案">
          <el-input v-model="form.solution" type="textarea" :rows="5" />
        </el-form-item>
        <el-form-item label="关联车型">
          <el-select v-model="form.car_models" multiple style="width:100%" placeholder="选择车型">
            <el-option label="丰田" value="丰田" />
            <el-option label="大众" value="大众" />
            <el-option label="本田" value="本田" />
            <el-option label="别克" value="别克" />
            <el-option label="宝马" value="宝马" />
            <el-option label="奔驰" value="奔驰" />
            <el-option label="通用" value="通用" />
            <el-option label="日产" value="日产" />
          </el-select>
        </el-form-item>
        <el-form-item label="标签">
          <el-select v-model="form.tags" multiple style="width:100%" placeholder="选择标签">
            <el-option label="发动机" value="发动机" />
            <el-option label="变速箱" value="变速箱" />
            <el-option label="刹车系统" value="刹车系统" />
            <el-option label="电气系统" value="电气系统" />
            <el-option label="空调系统" value="空调系统" />
            <el-option label="底盘" value="底盘" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible=false">取消</el-button>
        <el-button type="primary" @click="handleSubmit">确认</el-button>
      </template>
    </el-dialog>

    <!-- 批量导入对话框 -->
    <el-dialog v-model="importVisible" title="批量导入" width="600px">
      <el-form :model="importForm" label-width="80px">
        <el-form-item label="标题">
          <el-input v-model="importForm.title" placeholder="导入批次标题" />
        </el-form-item>
        <el-form-item label="内容">
          <el-input
            v-model="importForm.content"
            type="textarea"
            :rows="10"
            placeholder="每行一条知识，格式: 标题 | 故障症状 | 解决方案（空行分隔）"
          />
        </el-form-item>
        <el-form-item label="关联车型">
          <el-select v-model="importForm.car_models" multiple style="width:100%">
            <el-option label="丰田" value="丰田" />
            <el-option label="大众" value="大众" />
            <el-option label="本田" value="本田" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="importVisible=false">取消</el-button>
        <el-button type="primary" @click="handleImport">导入</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Upload } from '@element-plus/icons-vue'
import api from '../../api'

const list = ref([])
const loading = ref(false)
const filters = ref({ car_model: '', tag: '' })
const pagination = ref({ page: 1, pageSize: 20, total: 0 })

const dialogVisible = ref(false)
const isEdit = ref(false)
const editId = ref('')
const form = ref({ title: '', symptom: '', solution: '', car_models: [], tags: [] })

const importVisible = ref(false)
const importForm = ref({ title: '', content: '', car_models: [] })

async function loadList() {
  loading.value = true
  try {
    const res = await api.get('/knowledge', {
      params: {
        car_model: filters.value.car_model,
        tag: filters.value.tag,
        page: pagination.value.page,
        page_size: pagination.value.pageSize,
      },
    })
    list.value = res.data?.items || []
    pagination.value.total = res.data?.total || 0
  } catch (e) { console.error(e) }
  loading.value = false
}

function resetFilters() {
  filters.value = { car_model: '', tag: '' }
  loadList()
}

function showAddDialog() {
  isEdit.value = false
  form.value = { title: '', symptom: '', solution: '', car_models: [], tags: [] }
  dialogVisible.value = true
}

function showEditDialog(row) {
  isEdit.value = true
  editId.value = row.id
  form.value = {
    title: row.title,
    symptom: row.symptom,
    solution: row.solution,
    car_models: row.car_models || [],
    tags: row.tags || [],
  }
  dialogVisible.value = true
}

async function handleSubmit() {
  if (!form.value.title || !form.value.symptom || !form.value.solution) {
    ElMessage.warning('请填写必填字段')
    return
  }
  try {
    if (isEdit.value) {
      await api.put(`/knowledge/${editId.value}`, form.value)
      ElMessage.success('更新成功')
    } else {
      await api.post('/knowledge', form.value)
      ElMessage.success('创建成功')
    }
    dialogVisible.value = false
    loadList()
  } catch (e) { ElMessage.error('操作失败') }
}

async function handleDelete(row) {
  await ElMessageBox.confirm(`确定删除「${row.title}」吗？`, '确认')
  try {
    await api.delete(`/knowledge/${row.id}`)
    ElMessage.success('删除成功')
    loadList()
  } catch (e) {
    console.error(e)
    ElMessage.error('删除失败，请重试')
  }
}

function showImportDialog() {
  importForm.value = { title: '', content: '', car_models: [] }
  importVisible.value = true
}

async function handleImport() {
  try {
    const res = await api.post('/knowledge/import', importForm.value)
    ElMessage.success(`导入完成，成功 ${res?.created || 0} 条`)
    importVisible.value = false
    loadList()
  } catch (e) { ElMessage.error('导入失败') }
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
</style>