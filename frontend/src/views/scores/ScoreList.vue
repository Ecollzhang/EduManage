<template>
  <div class="page-container">
    <!-- 搜索筛选 -->
    <el-card class="search-card" shadow="never">
      <el-form :inline="true" :model="filters" size="default">
        <el-form-item label="学期">
          <el-select v-model="filters.semester" placeholder="全部" clearable style="width: 160px">
            <el-option v-for="s in filterOptions.semesters" :key="s" :label="s" :value="s" />
          </el-select>
        </el-form-item>
        <el-form-item label="课程">
          <el-select v-model="filters.course_id" placeholder="选择课程查看班级成绩" clearable filterable style="width: 280px" @change="onCourseChange">
            <el-option v-for="c in courseOptions" :key="c.id" :label="`${c.name} (${c.code})`" :value="c.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="学生">
          <el-select v-model="filters.student_id" placeholder="搜索学生" clearable filterable remote
            :remote-method="searchStudents" :loading="studentSearchLoading" style="width: 220px">
            <el-option v-for="s in studentOptions" :key="s.id" :label="`${s.name} (${s.stu_no})`" :value="s.id" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">查询</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 课程成绩统计（选中课程时显示） -->
    <el-card v-if="selectedCourse && courseStats" class="stats-card" shadow="never">
      <el-row :gutter="16">
        <el-col :span="6">
          <el-statistic title="选课人数" :value="courseStats.total" />
        </el-col>
        <el-col :span="6">
          <el-statistic title="平均分" :value="courseStats.avg_score" :precision="1" />
        </el-col>
        <el-col :span="6">
          <el-statistic title="最高分" :value="maxScore" :precision="0" />
        </el-col>
        <el-col :span="6">
          <el-statistic title="最低分" :value="minScore" :precision="0" />
        </el-col>
      </el-row>
    </el-card>

    <!-- 操作栏 + 表格 -->
    <el-card class="table-card" shadow="never">
      <div class="toolbar">
        <div>
          <el-button type="primary" @click="openScoreDialog()">录入成绩</el-button>
          <el-button @click="openBatchDialog" v-if="selectedCourse">批量录入</el-button>
        </div>
      </div>

      <el-table :data="tableData" v-loading="loading" stripe style="width: 100%; margin-top: 10px"
        @selection-change="handleSelectionChange">
        <el-table-column type="selection" width="50" />
        <el-table-column prop="student_no" label="学号" width="140" />
        <el-table-column prop="student_name" label="姓名" width="100" />
        <el-table-column prop="course_code" label="课程编号" width="140" />
        <el-table-column prop="course_name" label="课程名称" min-width="160" show-overflow-tooltip />
        <el-table-column prop="credit" label="学分" width="70" align="center" />
        <el-table-column prop="score" label="成绩" width="80" align="center">
          <template #default="{ row }">
            <span :style="{ color: row.score < 60 ? '#f56c6c' : row.score >= 90 ? '#67c23a' : '#303133', fontWeight: 'bold' }">
              {{ row.score }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="gpa" label="绩点" width="80" align="center">
          <template #default="{ row }">
            {{ row.gpa != null ? row.gpa.toFixed(2) : '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="exam_type" label="考试类型" width="90">
          <template #default="{ row }">
            <el-tag :type="row.exam_type === '补考' ? 'warning' : row.exam_type === '重修' ? 'danger' : ''" size="small">
              {{ row.exam_type }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="semester" label="学期" width="120" />
        <el-table-column label="操作" width="140" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" size="small" @click="openScoreDialog(row)">编辑</el-button>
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

    <!-- 成绩录入/编辑对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="editingScore ? '编辑成绩' : '录入成绩'"
      width="500px"
      :close-on-click-modal="false"
    >
      <el-form ref="formRef" :model="form" :rules="formRules" label-width="90px">
        <el-form-item label="学生" prop="student_id">
          <el-select v-model="form.student_id" placeholder="搜索学生" filterable remote
            :remote-method="searchStudents" :loading="studentSearchLoading" style="width: 100%"
            :disabled="!!editingScore">
            <el-option v-for="s in studentOptions" :key="s.id" :label="`${s.name} (${s.stu_no})`" :value="s.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="课程" prop="course_id">
          <el-select v-model="form.course_id" placeholder="请选择课程" filterable style="width: 100%"
            :disabled="!!editingScore">
            <el-option v-for="c in courseOptions" :key="c.id" :label="`${c.name} (${c.code})`" :value="c.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="分数" prop="score">
          <el-input-number v-model="form.score" :min="0" :max="100" :step="0.5" :precision="1" style="width: 100%" />
        </el-form-item>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="学期" prop="semester">
              <el-input v-model="form.semester" placeholder="如 2026-2027-1" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="考试类型" prop="exam_type">
              <el-select v-model="form.exam_type" style="width: 100%">
                <el-option label="正考" value="正考" />
                <el-option label="补考" value="补考" />
                <el-option label="重修" value="重修" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="备注">
          <el-input v-model="form.remark" placeholder="备注信息" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitting">
          {{ editingScore ? '保存' : '录入' }}
        </el-button>
      </template>
    </el-dialog>

    <!-- 批量录入对话框 -->
    <el-dialog v-model="batchDialogVisible" title="批量录入成绩" width="700px" :close-on-click-modal="false">
      <p style="margin-bottom: 12px; color: #606266">
        为课程「{{ selectedCourse?.name }}」批量录入成绩，仅显示尚未录入该课程成绩的学生
      </p>
      <el-table :data="batchStudents" max-height="400" stripe @selection-change="handleBatchSelectionChange">
        <el-table-column type="selection" width="50" />
        <el-table-column prop="stu_no" label="学号" width="140" />
        <el-table-column prop="name" label="姓名" width="100" />
        <el-table-column label="成绩" width="160">
          <template #default="{ row }">
            <el-input-number v-model="row._score" :min="0" :max="100" :step="0.5" size="small" style="width: 130px" />
          </template>
        </el-table-column>
        <el-table-column label="考试类型" width="100">
          <template #default="{ row }">
            <el-select v-model="row._exam_type" size="small" style="width: 90px">
              <el-option label="正考" value="正考" />
              <el-option label="补考" value="补考" />
              <el-option label="重修" value="重修" />
            </el-select>
          </template>
        </el-table-column>
      </el-table>
      <el-form style="margin-top: 16px">
        <el-form-item label="学期">
          <el-input v-model="batchSemester" placeholder="如 2026-2027-1" style="width: 200px" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="batchDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleBatchSubmit" :loading="batchSubmitting">
          批量提交
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  getScoreList, createScore, updateScore, deleteScore,
  getCourseScores, batchCreateScores, getScoreFilters,
} from '../../api/score.js'
import { getCourseList } from '../../api/course.js'
import { getStudentList } from '../../api/student.js'

// 状态
const loading = ref(false)
const tableData = ref([])
const pagination = reactive({ page: 1, pageSize: 20, total: 0 })
const filters = reactive({ semester: '', course_id: '', student_id: '' })
const filterOptions = reactive({ semesters: [] })
const courseOptions = ref([])

// 学生远程搜索
const studentOptions = ref([])
const studentSearchLoading = ref(false)

// 课程统计
const selectedCourse = ref(null)
const courseStats = ref(null)
const maxScore = computed(() => {
  if (!tableData.value.length) return 0
  return Math.max(...tableData.value.map(r => r.score))
})
const minScore = computed(() => {
  if (!tableData.value.length) return 0
  return Math.min(...tableData.value.map(r => r.score))
})

// 对话框
const dialogVisible = ref(false)
const editingScore = ref(null)
const submitting = ref(false)
const formRef = ref(null)
const form = reactive({
  student_id: '', course_id: '', score: 0, semester: '', exam_type: '正考', remark: '',
})
const formRules = {
  student_id: [{ required: true, message: '请选择学生', trigger: 'change' }],
  course_id: [{ required: true, message: '请选择课程', trigger: 'change' }],
  score: [{ required: true, message: '请输入成绩', trigger: 'blur' }],
  semester: [{ required: true, message: '请输入学期', trigger: 'blur' }],
  exam_type: [{ required: true, message: '请选择考试类型', trigger: 'change' }],
}

// 批量录入
const batchDialogVisible = ref(false)
const batchStudents = ref([])
const batchSemester = ref('')
const batchSubmitting = ref(false)
const batchSelectedStudents = ref([])

const formSelection = ref([])

async function searchStudents(query) {
  if (!query) { studentOptions.value = []; return }
  studentSearchLoading.value = true
  try {
    const res = await getStudentList({ q: query, page_size: 50 })
    studentOptions.value = (res.data.items || []).map(s => ({
      id: s.id, name: s.name, stu_no: s.stu_no,
    }))
  } finally {
    studentSearchLoading.value = false
  }
}

// 加载
async function loadData() {
  loading.value = true
  try {
    const params = {
      page: pagination.page,
      page_size: pagination.pageSize,
      semester: filters.semester || undefined,
      course_id: filters.course_id || undefined,
      student_id: filters.student_id || undefined,
    }
    // 如果选了课程，用课程成绩接口获取统计
    if (filters.course_id) {
      const res = await getCourseScores(filters.course_id)
      tableData.value = res.data.items || []
      pagination.total = res.data.total
      courseStats.value = {
        total: res.data.total,
        avg_score: res.data.avg_score,
      }
    } else {
      const res = await getScoreList(params)
      tableData.value = res.data.items
      pagination.total = res.data.total
      courseStats.value = null
    }
  } finally {
    loading.value = false
  }
}

async function loadFilters() {
  try {
    const [scoreRes, courseRes] = await Promise.all([
      getScoreFilters(),
      getCourseList({ page_size: 1000 }),
    ])
    filterOptions.semesters = scoreRes.data.semesters || []
    courseOptions.value = courseRes.data.items || []
  } catch {}
}

function onCourseChange(courseId) {
  if (courseId) {
    selectedCourse.value = courseOptions.value.find(c => c.id === courseId) || null
  } else {
    selectedCourse.value = null
  }
}

function handleSearch() {
  pagination.page = 1
  loadData()
}

function handleReset() {
  filters.semester = ''
  filters.course_id = ''
  filters.student_id = ''
  selectedCourse.value = null
  courseStats.value = null
  handleSearch()
}

function handleSelectionChange(rows) {
  formSelection.value = rows
}

// CRUD
function openScoreDialog(row) {
  if (row) {
    editingScore.value = row
    Object.assign(form, {
      student_id: row.student_id,
      course_id: row.course_id,
      score: row.score,
      semester: row.semester,
      exam_type: row.exam_type,
      remark: row.remark || '',
    })
  } else {
    editingScore.value = null
    Object.assign(form, {
      student_id: filters.student_id || '',
      course_id: filters.course_id || '',
      score: 0, semester: filters.semester || '', exam_type: '正考', remark: '',
    })
  }
  dialogVisible.value = true
}

async function handleSubmit() {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return

  submitting.value = true
  try {
    if (editingScore.value) {
      await updateScore(editingScore.value.id, { ...form })
      ElMessage.success('成绩更新成功')
    } else {
      await createScore({ ...form })
      ElMessage.success('成绩录入成功')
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
      `确定要删除「${row.student_name}」的「${row.course_name}」成绩吗？`, '确认删除', { type: 'warning' }
    )
  } catch { return }
  await deleteScore(row.id)
  ElMessage.success('删除成功')
  loadData()
}

// 批量录入
async function openBatchDialog() {
  if (!filters.course_id) {
    ElMessage.warning('请先选择课程')
    return
  }
  // 获取所有学生
  batchStudents.value = []
  try {
    const res = await getStudentList({ page_size: 1000 })
    const allStudents = res.data.items || []

    // 获取已有成绩的学生ID
    const existingScores = await getCourseScores(filters.course_id)
    const existingStudentIds = new Set((existingScores.data.items || []).map(s => s.student_id))

    // 排除已有成绩的学生
    batchStudents.value = allStudents
      .filter(s => !existingStudentIds.has(s.id))
      .map(s => ({ ...s, _score: undefined, _exam_type: '正考' }))
  } catch {}

  batchSemester.value = filters.semester || ''
  batchDialogVisible.value = true
}

function handleBatchSelectionChange(rows) {
  batchSelectedStudents.value = rows
}

async function handleBatchSubmit() {
  const selected = batchStudents.value.filter(s => s._score != null && s._score !== undefined)
  if (!selected.length) {
    ElMessage.warning('请至少为一个学生录入成绩')
    return
  }
  if (!batchSemester.value) {
    ElMessage.warning('请输入学期')
    return
  }

  batchSubmitting.value = true
  try {
    const items = selected.map(s => ({
      student_id: s.id,
      course_id: filters.course_id,
      score: s._score,
      semester: batchSemester.value,
      exam_type: s._exam_type || '正考',
    }))
    const res = await batchCreateScores(items)
    ElMessage.success(res.message)
    batchDialogVisible.value = false
    loadData()
  } finally {
    batchSubmitting.value = false
  }
}

onMounted(() => {
  loadFilters()
  loadData()
})
</script>

<style scoped>
.page-container { max-width: 1400px; }
.search-card { margin-bottom: 16px; }
.stats-card { margin-bottom: 16px; }
.table-card { margin-bottom: 16px; }
.toolbar { display: flex; justify-content: space-between; align-items: center; }
.pagination-wrapper { display: flex; justify-content: flex-end; margin-top: 16px; }
</style>
