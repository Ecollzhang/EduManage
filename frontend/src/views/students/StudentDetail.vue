<template>
  <div class="detail-container" v-loading="loading">
    <el-page-header @back="$router.back()" content="学生详情" style="margin-bottom: 20px" />

    <el-tabs v-if="student" v-model="activeTab" type="border-card">
      <!-- 基本信息 -->
      <el-tab-pane label="基本信息" name="info">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="学号">{{ student.stu_no }}</el-descriptions-item>
          <el-descriptions-item label="姓名">{{ student.name }}</el-descriptions-item>
          <el-descriptions-item label="性别">{{ student.gender }}</el-descriptions-item>
          <el-descriptions-item label="专业">{{ student.major }}</el-descriptions-item>
          <el-descriptions-item label="入学年份">{{ student.grade }}</el-descriptions-item>
          <el-descriptions-item label="班级">{{ student.class_name || '未分配' }}</el-descriptions-item>
          <el-descriptions-item label="生源地">{{ student.origin || '-' }}</el-descriptions-item>
          <el-descriptions-item label="学籍状态">
            <el-tag>{{ student.status }}</el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="联系电话">{{ student.phone || '-' }}</el-descriptions-item>
          <el-descriptions-item label="紧急联系人">{{ student.emergency_contact || '-' }}</el-descriptions-item>
          <el-descriptions-item label="身份证号">{{ student.id_card || '-' }}</el-descriptions-item>
          <el-descriptions-item label="照片">
            <el-image v-if="student.photo_url" :src="student.photo_url" style="width: 100px; height: 140px" fit="cover" />
            <span v-else>未上传</span>
          </el-descriptions-item>
          <el-descriptions-item label="创建时间">{{ formatTime(student.created_at) }}</el-descriptions-item>
          <el-descriptions-item label="更新时间">{{ formatTime(student.updated_at) }}</el-descriptions-item>
        </el-descriptions>
      </el-tab-pane>

      <!-- 成绩单 -->
      <el-tab-pane label="成绩单" name="scores">
        <!-- 成绩汇总卡片 -->
        <el-row :gutter="16" v-if="summary" style="margin-bottom: 16px">
          <el-col :span="4">
            <el-statistic title="课程数" :value="summary.total_courses" />
          </el-col>
          <el-col :span="5">
            <el-statistic title="总学分" :value="summary.total_credits" />
          </el-col>
          <el-col :span="5">
            <el-statistic title="平均分" :value="summary.avg_score" :precision="1" />
          </el-col>
          <el-col :span="5">
            <el-statistic title="平均绩点" :value="summary.avg_gpa" :precision="2" />
          </el-col>
          <el-col :span="5">
            <el-statistic title="通过 / 未通过">
              <span style="color: #67c23a">{{ summary.passed }}</span>
              /
              <span :style="{ color: summary.failed > 0 ? '#f56c6c' : '#909399' }">{{ summary.failed }}</span>
            </el-statistic>
          </el-col>
        </el-row>

        <div style="margin-bottom: 12px">
          <el-button type="primary" size="small" @click="openScoreDialog()">录入成绩</el-button>
        </div>

        <el-table :data="scoreRecords" stripe v-if="scoreRecords.length">
          <el-table-column prop="semester" label="学期" width="120" />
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
          <el-table-column prop="gpa" label="绩点" width="70" align="center">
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
          <el-table-column prop="remark" label="备注" min-width="120" show-overflow-tooltip />
          <el-table-column label="操作" width="140" fixed="right">
            <template #default="{ row }">
              <el-button link type="primary" size="small" @click="openScoreDialog(row)">编辑</el-button>
              <el-button link type="danger" size="small" @click="handleDeleteScore(row)">删除</el-button>
            </template>
          </el-table-column>
        </el-table>
        <el-empty v-else description="暂无成绩记录" />
      </el-tab-pane>

      <!-- 学籍异动 -->
      <el-tab-pane label="学籍异动" name="enrollments">
        <el-button type="primary" size="small" @click="openEnrollmentDialog" style="margin-bottom: 16px">
          新增异动记录
        </el-button>
        <el-timeline v-if="enrollments.length">
          <el-timeline-item
            v-for="e in enrollments"
            :key="e.id"
            :timestamp="e.created_at"
            placement="top"
          >
            <el-card>
              <p><strong>异动类型：</strong>
                <el-tag size="small">{{ e.type }}</el-tag>
              </p>
              <p><strong>生效日期：</strong>{{ e.effective_date }}</p>
              <p><strong>原因：</strong>{{ e.reason }}</p>
              <p><strong>审批状态：</strong>
                <el-tag :type="e.status === 'approved' ? 'success' : e.status === 'rejected' ? 'danger' : 'warning'" size="small">
                  {{ e.status === 'pending' ? '待审批' : e.status === 'approved' ? '已通过' : '已驳回' }}
                </el-tag>
              </p>
            </el-card>
          </el-timeline-item>
        </el-timeline>
        <el-empty v-else description="暂无学籍异动记录" />
      </el-tab-pane>

      <!-- 预留 Tab -->
      <el-tab-pane label="选课记录" name="courses">
        <el-empty description="选课功能将在后续迭代中实现" />
      </el-tab-pane>
    </el-tabs>

    <el-empty v-else description="学生不存在" />

    <!-- 成绩录入/编辑对话框 -->
    <el-dialog
      v-model="scoreDialogVisible"
      :title="editingScore ? '编辑成绩' : '录入成绩'"
      width="500px"
      :close-on-click-modal="false"
    >
      <el-form ref="scoreFormRef" :model="scoreForm" :rules="scoreRules" label-width="90px">
        <el-form-item label="课程" prop="course_id">
          <el-select v-model="scoreForm.course_id" placeholder="请选择课程" filterable style="width: 100%"
            :disabled="!!editingScore">
            <el-option v-for="c in courseOptions" :key="c.id" :label="`${c.name} (${c.code})`" :value="c.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="分数" prop="score">
          <el-input-number v-model="scoreForm.score" :min="0" :max="100" :step="0.5" :precision="1" style="width: 100%" />
        </el-form-item>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="学期" prop="semester">
              <el-input v-model="scoreForm.semester" placeholder="如 2026-2027-1" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="考试类型" prop="exam_type">
              <el-select v-model="scoreForm.exam_type" style="width: 100%">
                <el-option label="正考" value="正考" />
                <el-option label="补考" value="补考" />
                <el-option label="重修" value="重修" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="备注">
          <el-input v-model="scoreForm.remark" placeholder="备注信息" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="scoreDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleScoreSubmit" :loading="scoreSubmitting">
          {{ editingScore ? '保存' : '录入' }}
        </el-button>
      </template>
    </el-dialog>

    <!-- 异动记录对话框 -->
    <el-dialog v-model="enrollmentDialogVisible" title="新增学籍异动记录" width="500px">
      <el-form ref="enrollmentFormRef" :model="enrollmentForm" :rules="enrollmentRules" label-width="100px">
        <el-form-item label="异动类型" prop="type">
          <el-select v-model="enrollmentForm.type" style="width: 100%">
            <el-option label="休学" value="休学" />
            <el-option label="复学" value="复学" />
            <el-option label="转专业" value="转专业" />
            <el-option label="退学" value="退学" />
            <el-option label="毕业" value="毕业" />
          </el-select>
        </el-form-item>
        <el-form-item label="申请日期" prop="apply_date">
          <el-date-picker v-model="enrollmentForm.apply_date" type="date" style="width: 100%" />
        </el-form-item>
        <el-form-item label="生效日期" prop="effective_date">
          <el-date-picker v-model="enrollmentForm.effective_date" type="date" style="width: 100%" />
        </el-form-item>
        <el-form-item label="原因" prop="reason">
          <el-input v-model="enrollmentForm.reason" type="textarea" :rows="3" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="enrollmentDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleEnrollmentSubmit" :loading="enrollmentSubmitting">提交</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getStudent, getEnrollments, createEnrollment } from '../../api/student.js'
import { createScore, updateScore, deleteScore } from '../../api/score.js'
import { getCourseList } from '../../api/course.js'

const route = useRoute()
const loading = ref(false)
const student = ref(null)
const activeTab = ref('info')
const enrollments = ref([])

// 成绩
const scoreRecords = ref([])
const summary = ref(null)
const courseOptions = ref([])

// 成绩汇总计算
const scoreSummary = computed(() => {
  if (!summary.value) return null
  return summary.value
})

// 成绩对话框
const scoreDialogVisible = ref(false)
const editingScore = ref(null)
const scoreSubmitting = ref(false)
const scoreFormRef = ref(null)
const scoreForm = reactive({
  course_id: '', score: 0, semester: '', exam_type: '正考', remark: '',
})
const scoreRules = {
  course_id: [{ required: true, message: '请选择课程', trigger: 'change' }],
  score: [{ required: true, message: '请输入成绩', trigger: 'blur' }],
  semester: [{ required: true, message: '请输入学期', trigger: 'blur' }],
  exam_type: [{ required: true, message: '请选择考试类型', trigger: 'change' }],
}

// 异动对话框
const enrollmentDialogVisible = ref(false)
const enrollmentSubmitting = ref(false)
const enrollmentFormRef = ref(null)
const enrollmentForm = reactive({
  type: '', apply_date: '', effective_date: '', reason: '',
})
const enrollmentRules = {
  type: [{ required: true, message: '请选择异动类型', trigger: 'change' }],
  apply_date: [{ required: true, message: '请选择申请日期', trigger: 'change' }],
  effective_date: [{ required: true, message: '请选择生效日期', trigger: 'change' }],
  reason: [{ required: true, message: '请输入原因', trigger: 'blur' }],
}

function formatTime(t) {
  if (!t) return '-'
  return new Date(t).toLocaleString('zh-CN')
}

async function loadDetail() {
  loading.value = true
  try {
    const res = await getStudent(route.params.id)
    student.value = res.data
    enrollments.value = res.data.enrollments || []
    scoreRecords.value = res.data.score_records || []
    summary.value = res.data.score_summary || null
  } finally {
    loading.value = false
  }
}

async function loadCourseOptions() {
  try {
    const res = await getCourseList({ page_size: 1000 })
    courseOptions.value = res.data.items || []
  } catch {}
}

// ========== 成绩操作 ==========

function openScoreDialog(row) {
  if (row) {
    editingScore.value = row
    Object.assign(scoreForm, {
      course_id: row.course_id,
      score: row.score,
      semester: row.semester,
      exam_type: row.exam_type,
      remark: row.remark || '',
    })
  } else {
    editingScore.value = null
    Object.assign(scoreForm, {
      course_id: '', score: 0, semester: '', exam_type: '正考', remark: '',
    })
  }
  scoreDialogVisible.value = true
}

async function handleScoreSubmit() {
  const valid = await scoreFormRef.value.validate().catch(() => false)
  if (!valid) return

  scoreSubmitting.value = true
  try {
    const data = {
      student_id: route.params.id,
      ...scoreForm,
    }
    if (editingScore.value) {
      await updateScore(editingScore.value.id, data)
      ElMessage.success('成绩更新成功')
    } else {
      await createScore(data)
      ElMessage.success('成绩录入成功')
    }
    scoreDialogVisible.value = false
    loadDetail()
  } finally {
    scoreSubmitting.value = false
  }
}

async function handleDeleteScore(row) {
  try {
    await ElMessageBox.confirm(
      `确定要删除「${row.course_name}」的成绩记录吗？`, '确认删除', { type: 'warning' }
    )
  } catch { return }
  await deleteScore(row.id)
  ElMessage.success('删除成功')
  loadDetail()
}

// ========== 异动操作 ==========

function openEnrollmentDialog() {
  enrollmentForm.type = ''
  enrollmentForm.apply_date = ''
  enrollmentForm.effective_date = ''
  enrollmentForm.reason = ''
  enrollmentDialogVisible.value = true
}

async function handleEnrollmentSubmit() {
  const valid = await enrollmentFormRef.value.validate().catch(() => false)
  if (!valid) return

  enrollmentSubmitting.value = true
  try {
    await createEnrollment(route.params.id, { ...enrollmentForm })
    ElMessage.success('异动记录创建成功')
    enrollmentDialogVisible.value = false
    loadDetail()
  } finally {
    enrollmentSubmitting.value = false
  }
}

onMounted(() => {
  loadCourseOptions()
  loadDetail()
})
</script>

<style scoped>
.detail-container { max-width: 1100px; }
</style>
