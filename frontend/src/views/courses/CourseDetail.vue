<template>
  <div class="detail-container" v-loading="loading">
    <el-page-header @back="$router.back()" content="课程详情" style="margin-bottom: 20px" />

    <el-descriptions v-if="course" :column="2" border title="基本信息">
      <el-descriptions-item label="课程编号">{{ course.code }}</el-descriptions-item>
      <el-descriptions-item label="课程名称">{{ course.name }}</el-descriptions-item>
      <el-descriptions-item label="学分">{{ course.credit }}</el-descriptions-item>
      <el-descriptions-item label="总学时">{{ course.hours }}</el-descriptions-item>
      <el-descriptions-item label="院系">{{ course.dept }}</el-descriptions-item>
      <el-descriptions-item label="类型">
        <el-tag :type="course.type === '必修' ? 'danger' : course.type === '选修' ? 'warning' : 'info'">
          {{ course.type }}
        </el-tag>
      </el-descriptions-item>
      <el-descriptions-item label="考核方式">{{ course.exam_type }}</el-descriptions-item>
      <el-descriptions-item label="学期">{{ course.semester || '-' }}</el-descriptions-item>
      <el-descriptions-item label="授课教师">{{ course.teacher_name || '未分配' }}</el-descriptions-item>
      <el-descriptions-item label="先修课程" :span="2">{{ course.prerequisite || '-' }}</el-descriptions-item>
      <el-descriptions-item label="教材" :span="2">{{ course.textbook || '-' }}</el-descriptions-item>
      <el-descriptions-item label="课程描述" :span="2">{{ course.description || '-' }}</el-descriptions-item>
      <el-descriptions-item label="创建时间">{{ formatTime(course.created_at) }}</el-descriptions-item>
      <el-descriptions-item label="更新时间">{{ formatTime(course.updated_at) }}</el-descriptions-item>
    </el-descriptions>

    <el-empty v-else description="课程不存在" />
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { getCourse } from '../../api/course.js'

const route = useRoute()
const loading = ref(false)
const course = ref(null)

function formatTime(t) {
  if (!t) return '-'
  return new Date(t).toLocaleString('zh-CN')
}

onMounted(async () => {
  loading.value = true
  try {
    const res = await getCourse(route.params.id)
    course.value = res.data
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
.detail-container { max-width: 1000px; }
</style>
