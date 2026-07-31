<template>
  <div class="page-container">
    <!-- 搜索筛选栏 -->
    <el-card class="search-card" shadow="never">
      <el-form :inline="true" :model="filters" size="default">
        <el-form-item label="搜索">
          <el-input
            v-model="filters.q"
            placeholder="班级名称/编号"
            clearable
            @clear="handleSearch"
            @keyup.enter="handleSearch"
            style="width: 200px"
          />
        </el-form-item>
        <el-form-item label="专业">
          <el-select v-model="filters.major" placeholder="全部" clearable style="width: 150px">
            <el-option v-for="m in filterOptions.majors" :key="m" :label="m" :value="m" />
          </el-select>
        </el-form-item>
        <el-form-item label="年级">
          <el-select v-model="filters.grade" placeholder="全部" clearable style="width: 120px">
            <el-option v-for="g in filterOptions.grades" :key="g" :label="g + '级'" :value="g" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="filters.status" placeholder="全部" clearable style="width: 120px">
            <el-option label="在读" value="在读" />
            <el-option label="已毕业" value="已毕业" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">查询</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 操作栏 + 表格 -->
    <el-card class="table-card" shadow="never">
      <div class="toolbar">
        <el-button type="primary" @click="openCreateDialog">新增班级</el-button>
      </div>

      <el-table :data="tableData" v-loading="loading" stripe style="width: 100%; margin-top: 10px">
        <el-table-column prop="code" label="班级编号" width="140" />
        <el-table-column prop="name" label="班级名称" min-width="180" show-overflow-tooltip />
        <el-table-column prop="major" label="专业" width="120" />
        <el-table-column prop="grade" label="年级" width="80" align="center" />
        <el-table-column prop="duration" label="学制" width="70" align="center" />
        <el-table-column prop="student_count" label="学生人数" width="90" align="center" />
        <el-table-column prop="advisor_name" label="班主任" width="100" />
        <el-table-column prop="status" label="状态" width="80">
          <template #default="{ row }">
            <el-tag :type="row.status === '在读' ? 'success' : 'info'" size="small">{{ row.status }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="180" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" size="small" @click="goDetail(row.id)">详情</el-button>
            <el-button link type="primary" size="small" @click="openEditDialog(row)">编辑</el-button>
            <el-button link type="danger" size="small" @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination-wrapper">
        <el-pagination
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.pageSize"
          :page-sizes="[10, 20, 50, 100]"
          :total="pagination.total"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="handleSearch"
          @current-change="handleSearch"
        />
      </div>
    </el-card>

    <!-- 创建/编辑对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="dialogMode === 'create' ? '新增班级' : '编辑班级'"
      width="550px"
      :close-on-click-modal="false"
    >
      <el-form ref="formRef" :model="form" :rules="formRules" label-width="100px">
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="班级名称" prop="name">
              <el-input v-model="form.name" placeholder="请输入班级名称" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="专业" prop="major">
              <el-input v-model="form.major" placeholder="如 CS" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="年级" prop="grade">
              <el-input-number v-model="form.grade" :min="2000" :max="2099" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="学制">
              <el-input-number v-model="form.duration" :min="2" :max="8" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="班主任">
              <el-select
                v-model="form.advisor_id"
                placeholder="请选择班主任"
                clearable
                filterable
                remote
                :remote-method="searchTeachersRemote"
                :loading="teacherSearchLoading"
                style="width: 100%"
              >
                <el-option v-for="t in teacherOptions" :key="t.id" :label="`${t.name} (${t.job_no})`" :value="t.id" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="状态">
              <el-select v-model="form.status" style="width: 100%">
                <el-option label="在读" value="在读" />
                <el-option label="已毕业" value="已毕业" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitting">
          {{ dialogMode === 'create' ? '创建' : '保存' }}
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  getClassList, createClass, updateClass,
  deleteClass, getClassFilters,
} from '../../api/class.js'
import { searchTeachers } from '../../api/teacher.js'

const router = useRouter()

const loading = ref(false)
const tableData = ref([])
const pagination = reactive({ page: 1, pageSize: 20, total: 0 })
const filters = reactive({ q: '', major: '', grade: '', status: '' })
const filterOptions = reactive({ majors: [], grades: [] })

const dialogVisible = ref(false)
const dialogMode = ref('create')
const editingId = ref(null)
const submitting = ref(false)
const formRef = ref(null)
const form = reactive({
  name: '', major: '', grade: new Date().getFullYear(),
  duration: 4, advisor_id: '', status: '在读',
})

const formRules = {
  name: [{ required: true, message: '请输入班级名称', trigger: 'blur' }],
  major: [{ required: true, message: '请输入专业', trigger: 'blur' }],
  grade: [{ required: true, message: '请输入年级', trigger: 'blur' }],
}

// 教师远程搜索
const teacherOptions = ref([])
const teacherSearchLoading = ref(false)

async function searchTeachersRemote(query) {
  if (!query) { teacherOptions.value = []; return }
  teacherSearchLoading.value = true
  try {
    const res = await searchTeachers(query)
    teacherOptions.value = res.data || []
  } finally {
    teacherSearchLoading.value = false
  }
}

async function loadData() {
  loading.value = true
  try {
    const res = await getClassList({
      ...filters,
      page: pagination.page,
      page_size: pagination.pageSize,
    })
    tableData.value = res.data.items
    pagination.total = res.data.total
  } finally {
    loading.value = false
  }
}

async function loadFilters() {
  try {
    const res = await getClassFilters()
    filterOptions.majors = res.data.majors || []
    filterOptions.grades = res.data.grades || []
  } catch {}
}

function handleSearch() {
  pagination.page = 1
  loadData()
}

function handleReset() {
  filters.q = ''
  filters.major = ''
  filters.grade = ''
  filters.status = ''
  handleSearch()
}

function goDetail(id) {
  router.push(`/classes/${id}`)
}

function openCreateDialog() {
  dialogMode.value = 'create'
  editingId.value = null
  resetForm()
  dialogVisible.value = true
}

function openEditDialog(row) {
  dialogMode.value = 'edit'
  editingId.value = row.id
  Object.assign(form, {
    name: row.name, major: row.major, grade: row.grade,
    duration: row.duration, advisor_id: row.advisor_id || '',
    status: row.status,
  })
  if (row.advisor_id && row.advisor_name) {
    teacherOptions.value = [{ id: row.advisor_id, name: row.advisor_name, job_no: '' }]
  }
  dialogVisible.value = true
}

function resetForm() {
  Object.assign(form, {
    name: '', major: '', grade: new Date().getFullYear(),
    duration: 4, advisor_id: '', status: '在读',
  })
  teacherOptions.value = []
}

async function handleSubmit() {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return

  submitting.value = true
  try {
    if (dialogMode.value === 'create') {
      await createClass({ ...form })
      ElMessage.success('创建成功')
    } else {
      await updateClass(editingId.value, { ...form })
      ElMessage.success('更新成功')
    }
    dialogVisible.value = false
    loadData()
  } finally {
    submitting.value = false
  }
}

async function handleDelete(row) {
  try {
    await ElMessageBox.confirm(
      `确定要删除班级「${row.name}」吗？删除后该班级下的学生将变为"未分配"状态。`,
      '确认删除', { type: 'warning' }
    )
  } catch { return }
  await deleteClass(row.id)
  ElMessage.success('删除成功')
  loadData()
}

onMounted(() => {
  loadFilters()
  loadData()
})
</script>

<style scoped>
.page-container { max-width: 1400px; }
.search-card { margin-bottom: 16px; }
.table-card { margin-bottom: 16px; }
.toolbar { display: flex; justify-content: space-between; align-items: center; }
.pagination-wrapper { display: flex; justify-content: flex-end; margin-top: 16px; }
</style>
