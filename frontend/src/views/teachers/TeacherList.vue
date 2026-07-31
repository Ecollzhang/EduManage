<template>
  <div class="page-container">
    <!-- 搜索筛选栏 -->
    <el-card class="search-card" shadow="never">
      <el-form :inline="true" :model="filters" size="default">
        <el-form-item label="搜索">
          <el-input
            v-model="filters.q"
            placeholder="姓名/工号"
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
        <el-form-item label="职称">
          <el-select v-model="filters.title" placeholder="全部" clearable style="width: 120px">
            <el-option v-for="t in filterOptions.titles" :key="t" :label="t" :value="t" />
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
        <el-button type="primary" @click="openCreateDialog">新增教师</el-button>
      </div>

      <el-table :data="tableData" v-loading="loading" stripe style="width: 100%; margin-top: 10px">
        <el-table-column prop="job_no" label="工号" width="130" />
        <el-table-column prop="name" label="姓名" width="100" />
        <el-table-column prop="gender" label="性别" width="60" />
        <el-table-column prop="title" label="职称" width="90">
          <template #default="{ row }">
            <el-tag size="small">{{ row.title }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="dept" label="院系" width="100" />
        <el-table-column prop="degree" label="学历" width="80" />
        <el-table-column prop="graduate_school" label="毕业院校" min-width="150" show-overflow-tooltip />
        <el-table-column prop="email" label="邮箱" width="180" show-overflow-tooltip />
        <el-table-column prop="office_phone" label="办公电话" width="130" />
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
      :title="dialogMode === 'create' ? '新增教师' : '编辑教师'"
      width="650px"
      :close-on-click-modal="false"
    >
      <el-form ref="formRef" :model="form" :rules="formRules" label-width="100px">
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="姓名" prop="name">
              <el-input v-model="form.name" placeholder="请输入姓名" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="性别" prop="gender">
              <el-select v-model="form.gender" style="width: 100%">
                <el-option label="男" value="男" />
                <el-option label="女" value="女" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="职称" prop="title">
              <el-select v-model="form.title" style="width: 100%">
                <el-option label="助教" value="助教" />
                <el-option label="讲师" value="讲师" />
                <el-option label="副教授" value="副教授" />
                <el-option label="教授" value="教授" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="院系" prop="dept">
              <el-input v-model="form.dept" placeholder="如 CS" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="学历">
              <el-input v-model="form.degree" placeholder="如 博士" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="毕业院校">
              <el-input v-model="form.graduate_school" placeholder="毕业院校" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="出生日期">
              <el-date-picker v-model="form.birth_date" type="date" style="width: 100%" value-format="YYYY-MM-DD" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="邮箱">
              <el-input v-model="form.email" placeholder="邮箱地址" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="办公电话">
              <el-input v-model="form.office_phone" placeholder="办公电话" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="办公地点">
              <el-input v-model="form.office_location" placeholder="办公室位置" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="研究方向">
          <el-input v-model="form.research_area" type="textarea" :rows="2" placeholder="研究方向" />
        </el-form-item>
        <el-form-item label="成果/经历">
          <el-input v-model="form.achievements" type="textarea" :rows="2" placeholder="论文成果/项目经历" />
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
  getTeacherList, createTeacher, updateTeacher,
  deleteTeacher, getTeacherFilters,
} from '../../api/teacher.js'

const router = useRouter()

const loading = ref(false)
const tableData = ref([])
const pagination = reactive({ page: 1, pageSize: 20, total: 0 })
const filters = reactive({ q: '', dept: '', title: '' })
const filterOptions = reactive({ depts: [], titles: [] })

const dialogVisible = ref(false)
const dialogMode = ref('create')
const editingId = ref(null)
const submitting = ref(false)
const formRef = ref(null)
const form = reactive({
  name: '', gender: '男', title: '讲师', dept: '',
  degree: '', graduate_school: '', birth_date: '',
  email: '', office_phone: '', office_location: '',
  research_area: '', achievements: '',
})

const formRules = {
  name: [{ required: true, message: '请输入姓名', trigger: 'blur' }],
  gender: [{ required: true, message: '请选择性别', trigger: 'change' }],
  title: [{ required: true, message: '请选择职称', trigger: 'change' }],
  dept: [{ required: true, message: '请输入院系', trigger: 'blur' }],
}

async function loadData() {
  loading.value = true
  try {
    const res = await getTeacherList({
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
    const res = await getTeacherFilters()
    filterOptions.depts = res.data.depts || []
    filterOptions.titles = res.data.titles || []
  } catch {}
}

function handleSearch() {
  pagination.page = 1
  loadData()
}

function handleReset() {
  filters.q = ''
  filters.dept = ''
  filters.title = ''
  handleSearch()
}

function goDetail(id) {
  router.push(`/teachers/${id}`)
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
    name: row.name, gender: row.gender, title: row.title,
    dept: row.dept, degree: row.degree || '',
    graduate_school: row.graduate_school || '',
    birth_date: row.birth_date || '',
    email: row.email || '', office_phone: row.office_phone || '',
    office_location: row.office_location || '',
    research_area: row.research_area || '',
    achievements: row.achievements || '',
  })
  dialogVisible.value = true
}

function resetForm() {
  Object.assign(form, {
    name: '', gender: '男', title: '讲师', dept: '',
    degree: '', graduate_school: '', birth_date: '',
    email: '', office_phone: '', office_location: '',
    research_area: '', achievements: '',
  })
}

async function handleSubmit() {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return

  submitting.value = true
  try {
    if (dialogMode.value === 'create') {
      await createTeacher({ ...form })
      ElMessage.success('创建成功')
    } else {
      await updateTeacher(editingId.value, { ...form })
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
    await ElMessageBox.confirm(`确定要删除教师「${row.name}」吗？`, '确认删除', { type: 'warning' })
  } catch { return }
  await deleteTeacher(row.id)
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
