<template>
  <div class="page-container">
    <!-- 搜索筛选栏 -->
    <el-card class="search-card" shadow="never">
      <el-form :inline="true" :model="filters" size="default">
        <el-form-item label="搜索">
          <el-input
            v-model="filters.q"
            placeholder="姓名/学号"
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
            <el-option label="休学" value="休学" />
            <el-option label="退学" value="退学" />
            <el-option label="毕业" value="毕业" />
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
        <div>
          <el-button type="primary" @click="openCreateDialog">新增学生</el-button>
          <el-button @click="handleImport">批量导入</el-button>
        </div>
      </div>

      <el-table :data="tableData" v-loading="loading" stripe style="width: 100%; margin-top: 10px">
        <el-table-column prop="stu_no" label="学号" width="140" />
        <el-table-column prop="name" label="姓名" width="100" />
        <el-table-column prop="gender" label="性别" width="60" />
        <el-table-column prop="class_name" label="班级" width="140" show-overflow-tooltip />
        <el-table-column prop="major" label="专业" width="100" />
        <el-table-column prop="grade" label="入学年份" width="90" align="center" />
        <el-table-column prop="origin" label="生源地" width="100" />
        <el-table-column prop="phone" label="联系电话" width="130" />
        <el-table-column prop="status" label="状态" width="80">
          <template #default="{ row }">
            <el-tag :type="row.status === '在读' ? 'success' : row.status === '休学' ? 'warning' : 'info'" size="small">
              {{ row.status }}
            </el-tag>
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
      :title="dialogMode === 'create' ? '新增学生' : '编辑学生'"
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
            <el-form-item label="专业" prop="major">
              <el-input v-model="form.major" placeholder="如 计算机科学" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="入学年份" prop="grade">
              <el-input-number v-model="form.grade" :min="2000" :max="2099" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="生源地">
              <el-input v-model="form.origin" placeholder="省/市" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="班级">
              <el-select v-model="form.class_id" placeholder="请选择班级" clearable filterable style="width: 100%">
                <el-option v-for="c in classOptions" :key="c.id" :label="c.name" :value="c.id" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="联系电话">
              <el-input v-model="form.phone" placeholder="手机号码" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="紧急联系人">
              <el-input v-model="form.emergency_contact" placeholder="紧急联系人" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="身份证号">
          <el-input v-model="form.id_card" placeholder="身份证号" />
        </el-form-item>
        <el-form-item label="学籍状态">
          <el-select v-model="form.status" style="width: 200px">
            <el-option label="在读" value="在读" />
            <el-option label="休学" value="休学" />
            <el-option label="退学" value="退学" />
            <el-option label="毕业" value="毕业" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitting">
          {{ dialogMode === 'create' ? '创建' : '保存' }}
        </el-button>
      </template>
    </el-dialog>

    <!-- 批量导入对话框 -->
    <el-dialog v-model="importVisible" title="批量导入学生" width="500px">
      <el-upload
        drag
        :auto-upload="false"
        :on-change="handleFileChange"
        accept=".xlsx,.xls"
        :limit="1"
      >
        <el-icon class="el-icon--upload"><UploadFilled /></el-icon>
        <div class="el-upload__text">将 Excel 文件拖到此处，或<em>点击上传</em></div>
      </el-upload>
      <el-button link type="primary" @click="downloadTemplate" style="margin-top: 10px">
        下载导入模板
      </el-button>
      <template #footer>
        <el-button @click="importVisible = false">取消</el-button>
        <el-button type="primary" @click="handleImportSubmit" :loading="importing" :disabled="!importFile">
          开始导入
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { UploadFilled } from '@element-plus/icons-vue'
import {
  getStudentList, createStudent, updateStudent,
  deleteStudent, importStudents, getStudentFilters,
} from '../../api/student.js'
import { getClassList } from '../../api/class.js'

const router = useRouter()

// 状态
const loading = ref(false)
const tableData = ref([])
const pagination = reactive({ page: 1, pageSize: 20, total: 0 })
const filters = reactive({ q: '', major: '', grade: '', status: '' })
const filterOptions = reactive({ majors: [], grades: [] })
const classOptions = ref([])

// 对话框
const dialogVisible = ref(false)
const dialogMode = ref('create')
const editingId = ref(null)
const submitting = ref(false)
const formRef = ref(null)
const form = reactive({
  name: '', gender: '男', major: '', grade: new Date().getFullYear(),
  origin: '', class_id: '', phone: '', emergency_contact: '',
  id_card: '', status: '在读',
})

const formRules = {
  name: [{ required: true, message: '请输入姓名', trigger: 'blur' }],
  gender: [{ required: true, message: '请选择性别', trigger: 'change' }],
  major: [{ required: true, message: '请输入专业', trigger: 'blur' }],
  grade: [{ required: true, message: '请输入入学年份', trigger: 'blur' }],
}

// 导入
const importVisible = ref(false)
const importFile = ref(null)
const importing = ref(false)

function handleFileChange(file) {
  importFile.value = file.raw
}

async function downloadTemplate() {
  const baseUrl = '/api/edu/students/template'
  window.open(baseUrl, '_blank')
}

function handleImport() {
  importVisible.value = true
  importFile.value = null
}

async function handleImportSubmit() {
  if (!importFile.value) return
  importing.value = true
  try {
    const res = await importStudents(importFile.value)
    ElMessage.success(res.message)
    importVisible.value = false
    loadData()
  } finally {
    importing.value = false
  }
}

// 加载
async function loadData() {
  loading.value = true
  try {
    const res = await getStudentList({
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
    const [filterRes, classRes] = await Promise.all([
      getStudentFilters(),
      getClassList({ page_size: 1000 }),
    ])
    filterOptions.majors = filterRes.data.majors || []
    filterOptions.grades = filterRes.data.grades || []
    classOptions.value = classRes.data.items || []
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
  router.push(`/students/${id}`)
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
    name: row.name, gender: row.gender, major: row.major,
    grade: row.grade, origin: row.origin || '',
    class_id: row.class_id || '', phone: row.phone || '',
    emergency_contact: row.emergency_contact || '',
    id_card: row.id_card || '', status: row.status,
  })
  dialogVisible.value = true
}

function resetForm() {
  Object.assign(form, {
    name: '', gender: '男', major: '', grade: new Date().getFullYear(),
    origin: '', class_id: '', phone: '', emergency_contact: '',
    id_card: '', status: '在读',
  })
}

async function handleSubmit() {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return

  submitting.value = true
  try {
    if (dialogMode.value === 'create') {
      await createStudent({ ...form })
      ElMessage.success('创建成功')
    } else {
      await updateStudent(editingId.value, { ...form })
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
    await ElMessageBox.confirm(`确定要删除学生「${row.name}」吗？`, '确认删除', { type: 'warning' })
  } catch { return }
  await deleteStudent(row.id)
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
