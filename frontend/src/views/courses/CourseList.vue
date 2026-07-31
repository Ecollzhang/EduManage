<template>
  <div class="page-container">
    <!-- 搜索筛选栏 -->
    <el-card class="search-card" shadow="never">
      <el-form :inline="true" :model="filters" size="default">
        <el-form-item label="搜索">
          <el-input
            v-model="filters.q"
            placeholder="课程名称/编号"
            clearable
            @clear="handleSearch"
            @keyup.enter="handleSearch"
            style="width: 200px"
          />
        </el-form-item>
        <el-form-item label="院系">
          <el-select v-model="filters.dept" placeholder="全部" clearable style="width: 150px">
            <el-option v-for="d in filterOptions.depts" :key="d" :label="d" :value="d" />
          </el-select>
        </el-form-item>
        <el-form-item label="类型">
          <el-select v-model="filters.type" placeholder="全部" clearable style="width: 120px">
            <el-option label="必修" value="必修" />
            <el-option label="选修" value="选修" />
            <el-option label="公选" value="公选" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">查询</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 操作栏 -->
    <el-card class="table-card" shadow="never">
      <div class="toolbar">
        <div>
          <el-button type="primary" @click="openCreateDialog">新增课程</el-button>
          <el-button
            :disabled="selectedRows.length === 0"
            @click="handleBatchDelete"
          >
            批量删除
          </el-button>
          <el-button @click="handleExport">导出Excel</el-button>
        </div>
      </div>

      <!-- 数据表格 -->
      <el-table
        :data="tableData"
        v-loading="loading"
        stripe
        style="width: 100%; margin-top: 10px"
        @selection-change="handleSelectionChange"
      >
        <el-table-column type="selection" width="50" />
        <el-table-column prop="code" label="课程编号" width="140" />
        <el-table-column prop="name" label="课程名称" min-width="160" show-overflow-tooltip />
        <el-table-column prop="dept" label="院系" width="100" />
        <el-table-column prop="type" label="类型" width="80">
          <template #default="{ row }">
            <el-tag :type="row.type === '必修' ? 'danger' : row.type === '选修' ? 'warning' : 'info'" size="small">
              {{ row.type }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="credit" label="学分" width="70" align="center" />
        <el-table-column prop="hours" label="学时" width="70" align="center" />
        <el-table-column prop="exam_type" label="考核方式" width="90" />
        <el-table-column prop="teacher_name" label="授课教师" width="100" />
        <el-table-column prop="semester" label="学期" width="120" />
        <el-table-column label="操作" width="180" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" size="small" @click="goDetail(row.id)">详情</el-button>
            <el-button link type="primary" size="small" @click="openEditDialog(row)">编辑</el-button>
            <el-button link type="danger" size="small" @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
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
      :title="dialogMode === 'create' ? '新增课程' : '编辑课程'"
      width="650px"
      :close-on-click-modal="false"
    >
      <el-form ref="formRef" :model="form" :rules="formRules" label-width="100px">
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="课程名称" prop="name">
              <el-input v-model="form.name" placeholder="请输入课程名称" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="所属院系" prop="dept">
              <el-input v-model="form.dept" placeholder="如 CS" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="学分" prop="credit">
              <el-input-number v-model="form.credit" :min="0.5" :max="10" :step="0.5" :precision="1" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="总学时" prop="hours">
              <el-input-number v-model="form.hours" :min="8" :max="128" :step="1" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="课程类型" prop="type">
              <el-select v-model="form.type" placeholder="请选择" style="width: 100%">
                <el-option label="必修" value="必修" />
                <el-option label="选修" value="选修" />
                <el-option label="公选" value="公选" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="考核方式" prop="exam_type">
              <el-select v-model="form.exam_type" placeholder="请选择" style="width: 100%">
                <el-option label="考试" value="考试" />
                <el-option label="考查" value="考查" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="学期">
              <el-input v-model="form.semester" placeholder="如 2026-2027-1" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="授课教师">
              <el-select v-model="form.teacher_id" placeholder="请选择" clearable filterable remote
                :remote-method="searchTeachersRemote" :loading="teacherSearchLoading" style="width: 100%">
                <el-option v-for="t in teacherOptions" :key="t.id" :label="`${t.name} (${t.job_no})`" :value="t.id" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="先修课程">
          <el-input v-model="form.prerequisite" placeholder="先修课程名称" />
        </el-form-item>
        <el-form-item label="教材">
          <el-input v-model="form.textbook" placeholder="教材名称" />
        </el-form-item>
        <el-form-item label="课程描述">
          <el-input v-model="form.description" type="textarea" :rows="3" placeholder="课程描述" />
        </el-form-item>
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
  getCourseList, getCourse, createCourse, updateCourse,
  deleteCourse, batchDeleteCourses, exportCourses, getCourseFilters,
} from '../../api/course.js'
import { searchTeachers } from '../../api/teacher.js'

const router = useRouter()

// 状态
const loading = ref(false)
const tableData = ref([])
const selectedRows = ref([])
const pagination = reactive({ page: 1, pageSize: 20, total: 0 })
const filters = reactive({ q: '', dept: '', type: '' })
const filterOptions = reactive({ depts: [], semesters: [] })

// 对话框
const dialogVisible = ref(false)
const dialogMode = ref('create')
const editingId = ref(null)
const submitting = ref(false)
const formRef = ref(null)
const form = reactive({
  name: '', credit: 3, hours: 48, dept: '', type: '必修',
  exam_type: '考试', semester: '', teacher_id: '',
  prerequisite: '', textbook: '', description: '',
})

const formRules = {
  name: [{ required: true, message: '请输入课程名称', trigger: 'blur' }],
  credit: [{ required: true, message: '请输入学分', trigger: 'blur' }],
  hours: [{ required: true, message: '请输入学时', trigger: 'blur' }],
  dept: [{ required: true, message: '请输入院系', trigger: 'blur' }],
  type: [{ required: true, message: '请选择课程类型', trigger: 'change' }],
  exam_type: [{ required: true, message: '请选择考核方式', trigger: 'change' }],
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

// 加载数据
async function loadData() {
  loading.value = true
  try {
    const res = await getCourseList({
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
    const res = await getCourseFilters()
    filterOptions.depts = res.data.depts || []
    filterOptions.semesters = res.data.semesters || []
  } catch {}
}

function handleSearch() {
  pagination.page = 1
  loadData()
}

function handleReset() {
  filters.q = ''
  filters.dept = ''
  filters.type = ''
  handleSearch()
}

function handleSelectionChange(rows) {
  selectedRows.value = rows
}

// 详情
function goDetail(id) {
  router.push(`/courses/${id}`)
}

// 创建/编辑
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
    name: row.name, credit: row.credit, hours: row.hours,
    dept: row.dept, type: row.type, exam_type: row.exam_type,
    semester: row.semester || '', teacher_id: row.teacher_id || '',
    prerequisite: row.prerequisite || '', textbook: row.textbook || '',
    description: row.description || '',
  })
  if (row.teacher_id && row.teacher_name) {
    teacherOptions.value = [{ id: row.teacher_id, name: row.teacher_name, job_no: '' }]
  }
  dialogVisible.value = true
}

function resetForm() {
  Object.assign(form, {
    name: '', credit: 3, hours: 48, dept: '', type: '必修',
    exam_type: '考试', semester: '', teacher_id: '',
    prerequisite: '', textbook: '', description: '',
  })
  teacherOptions.value = []
}

async function handleSubmit() {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return

  // 学分/学时联动校验
  if (form.hours / form.credit < 16) {
    try {
      await ElMessageBox.confirm(
        `当前每学分对应 ${(form.hours / form.credit).toFixed(1)} 学时，不足 16 学时，是否继续？`,
        '提示', { confirmButtonText: '继续提交', cancelButtonText: '返回修改', type: 'warning' }
      )
    } catch { return }
  }

  submitting.value = true
  try {
    if (dialogMode.value === 'create') {
      await createCourse(form)
      ElMessage.success('创建成功')
    } else {
      await updateCourse(editingId.value, form)
      ElMessage.success('更新成功')
    }
    dialogVisible.value = false
    loadData()
  } finally {
    submitting.value = false
  }
}

// 删除
async function handleDelete(row) {
  try {
    await ElMessageBox.confirm(`确定要删除课程「${row.name}」吗？`, '确认删除', { type: 'warning' })
  } catch { return }
  await deleteCourse(row.id)
  ElMessage.success('删除成功')
  loadData()
}

async function handleBatchDelete() {
  const names = selectedRows.value.map(r => r.name).join('、')
  try {
    await ElMessageBox.confirm(`确定要删除以下课程吗？${names}`, '批量删除', { type: 'warning' })
  } catch { return }
  const ids = selectedRows.value.map(r => r.id)
  await batchDeleteCourses(ids)
  ElMessage.success('批量删除成功')
  loadData()
}

// 导出
async function handleExport() {
  const res = await exportCourses(filters)
  const blob = new Blob([res.data], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = '课程列表.xlsx'
  a.click()
  URL.revokeObjectURL(url)
  ElMessage.success('导出成功')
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
