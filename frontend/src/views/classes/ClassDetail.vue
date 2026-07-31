<template>
  <div class="detail-container" v-loading="loading">
    <el-page-header @back="$router.back()" content="班级详情" style="margin-bottom: 20px" />

    <el-tabs v-if="classInfo" v-model="activeTab" type="border-card">
      <!-- 基本信息 -->
      <el-tab-pane label="基本信息" name="info">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="班级编号">{{ classInfo.code }}</el-descriptions-item>
          <el-descriptions-item label="班级名称">{{ classInfo.name }}</el-descriptions-item>
          <el-descriptions-item label="专业">{{ classInfo.major }}</el-descriptions-item>
          <el-descriptions-item label="年级">{{ classInfo.grade }} 级</el-descriptions-item>
          <el-descriptions-item label="学制">{{ classInfo.duration }} 年</el-descriptions-item>
          <el-descriptions-item label="班主任">{{ classInfo.advisor_name || '未指定' }}</el-descriptions-item>
          <el-descriptions-item label="状态">
            <el-tag :type="classInfo.status === '在读' ? 'success' : 'info'">{{ classInfo.status }}</el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="学生人数">{{ classInfo.student_count }}</el-descriptions-item>
          <el-descriptions-item label="创建时间">{{ formatTime(classInfo.created_at) }}</el-descriptions-item>
          <el-descriptions-item label="更新时间">{{ formatTime(classInfo.updated_at) }}</el-descriptions-item>
        </el-descriptions>
      </el-tab-pane>

      <!-- 学生名单 -->
      <el-tab-pane label="学生名单" name="students">
        <el-table v-if="classInfo.students && classInfo.students.length" :data="classInfo.students" stripe>
          <el-table-column prop="stu_no" label="学号" width="140" />
          <el-table-column prop="name" label="姓名" width="100" />
          <el-table-column prop="gender" label="性别" width="60" />
          <el-table-column prop="major" label="专业" width="120" />
          <el-table-column prop="origin" label="生源地" width="100" />
          <el-table-column prop="phone" label="联系电话" width="130" />
          <el-table-column prop="status" label="状态" width="80">
            <template #default="{ row }">
              <el-tag size="small">{{ row.status }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="80">
            <template #default="{ row }">
              <el-button link type="danger" size="small" @click="handleRemoveStudent(row)">移出</el-button>
            </template>
          </el-table-column>
        </el-table>
        <el-empty v-else description="暂无学生" />
      </el-tab-pane>

      <!-- 班级课表 - 后续迭代 -->
      <el-tab-pane label="班级课表" name="schedule">
        <el-empty description="班级课表将在后续迭代中实现" />
      </el-tab-pane>
    </el-tabs>

    <el-empty v-else description="班级不存在" />
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getClass, removeStudentFromClass } from '../../api/class.js'

const route = useRoute()
const loading = ref(false)
const classInfo = ref(null)
const activeTab = ref('info')

function formatTime(t) {
  if (!t) return '-'
  return new Date(t).toLocaleString('zh-CN')
}

async function loadDetail() {
  loading.value = true
  try {
    const res = await getClass(route.params.id)
    classInfo.value = res.data
  } finally {
    loading.value = false
  }
}

async function handleRemoveStudent(student) {
  try {
    await ElMessageBox.confirm(
      `确定要将学生「${student.name}」从该班级移出吗？`,
      '确认移出', { type: 'warning' }
    )
  } catch { return }

  try {
    await removeStudentFromClass(route.params.id, student.id)
    ElMessage.success('移出成功')
    loadDetail()
  } catch {}
}

onMounted(loadDetail)
</script>

<style scoped>
.detail-container { max-width: 1000px; }
</style>
