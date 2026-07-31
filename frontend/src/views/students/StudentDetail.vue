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
      <el-tab-pane label="成绩单" name="scores">
        <el-empty description="成绩功能将在后续迭代中实现" />
      </el-tab-pane>
    </el-tabs>

    <el-empty v-else description="学生不存在" />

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
import { ref, reactive, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getStudent, getEnrollments, createEnrollment } from '../../api/student.js'

const route = useRoute()
const loading = ref(false)
const student = ref(null)
const activeTab = ref('info')
const enrollments = ref([])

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
  } finally {
    loading.value = false
  }
}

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

onMounted(loadDetail)
</script>

<style scoped>
.detail-container { max-width: 1000px; }
</style>
