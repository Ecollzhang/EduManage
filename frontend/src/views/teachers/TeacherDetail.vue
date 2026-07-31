<template>
  <div class="detail-container" v-loading="loading">
    <el-page-header @back="$router.back()" content="教师详情" style="margin-bottom: 20px" />

    <el-tabs v-if="teacher" v-model="activeTab" type="border-card">
      <!-- 基本信息 -->
      <el-tab-pane label="基本信息" name="info">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="工号">{{ teacher.job_no }}</el-descriptions-item>
          <el-descriptions-item label="姓名">{{ teacher.name }}</el-descriptions-item>
          <el-descriptions-item label="性别">{{ teacher.gender }}</el-descriptions-item>
          <el-descriptions-item label="出生日期">{{ teacher.birth_date || '-' }}</el-descriptions-item>
          <el-descriptions-item label="职称">
            <el-tag>{{ teacher.title }}</el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="院系">{{ teacher.dept }}</el-descriptions-item>
          <el-descriptions-item label="学历">{{ teacher.degree || '-' }}</el-descriptions-item>
          <el-descriptions-item label="毕业院校">{{ teacher.graduate_school || '-' }}</el-descriptions-item>
          <el-descriptions-item label="邮箱">{{ teacher.email || '-' }}</el-descriptions-item>
          <el-descriptions-item label="办公电话">{{ teacher.office_phone || '-' }}</el-descriptions-item>
          <el-descriptions-item label="办公地点">{{ teacher.office_location || '-' }}</el-descriptions-item>
          <el-descriptions-item label="研究方向" :span="2">{{ teacher.research_area || '-' }}</el-descriptions-item>
          <el-descriptions-item label="成果/经历" :span="2">{{ teacher.achievements || '-' }}</el-descriptions-item>
        </el-descriptions>
      </el-tab-pane>

      <!-- 授课记录 -->
      <el-tab-pane label="授课记录" name="courses">
        <el-table v-if="teacher.courses && teacher.courses.length" :data="teacher.courses" stripe>
          <el-table-column prop="code" label="课程编号" width="140" />
          <el-table-column prop="name" label="课程名称" min-width="160" />
          <el-table-column prop="credit" label="学分" width="70" />
          <el-table-column prop="hours" label="学时" width="70" />
          <el-table-column prop="type" label="类型" width="80" />
          <el-table-column prop="semester" label="学期" width="120" />
        </el-table>
        <el-empty v-else description="暂无授课记录" />
      </el-tab-pane>

      <!-- 工作量统计 -->
      <el-tab-pane label="工作量统计" name="workload">
        <el-empty description="工作量统计图表将在后续迭代中实现（ECharts）">
          <template v-if="teacher.workload">
            <p style="margin-top: 10px; color: #606266">
              当前学年总学时：{{ teacher.workload.current_year?.total_hours || 0 }} 小时
            </p>
            <p style="color: #606266">
              授课门数：{{ teacher.course_count || 0 }}
            </p>
          </template>
        </el-empty>
      </el-tab-pane>
    </el-tabs>

    <el-empty v-else description="教师不存在" />
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { getTeacher } from '../../api/teacher.js'

const route = useRoute()
const loading = ref(false)
const teacher = ref(null)
const activeTab = ref('info')

onMounted(async () => {
  loading.value = true
  try {
    const res = await getTeacher(route.params.id)
    teacher.value = res.data
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
.detail-container { max-width: 1000px; }
</style>
