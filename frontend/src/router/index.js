import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    redirect: '/courses',
  },
  {
    path: '/courses',
    name: 'CourseList',
    component: () => import('../views/courses/CourseList.vue'),
    meta: { title: '课程管理' },
  },
  {
    path: '/courses/:id',
    name: 'CourseDetail',
    component: () => import('../views/courses/CourseDetail.vue'),
    meta: { title: '课程详情' },
  },
  {
    path: '/students',
    name: 'StudentList',
    component: () => import('../views/students/StudentList.vue'),
    meta: { title: '学生管理' },
  },
  {
    path: '/students/:id',
    name: 'StudentDetail',
    component: () => import('../views/students/StudentDetail.vue'),
    meta: { title: '学生详情' },
  },
  {
    path: '/teachers',
    name: 'TeacherList',
    component: () => import('../views/teachers/TeacherList.vue'),
    meta: { title: '教师管理' },
  },
  {
    path: '/teachers/:id',
    name: 'TeacherDetail',
    component: () => import('../views/teachers/TeacherDetail.vue'),
    meta: { title: '教师详情' },
  },
  {
    path: '/classes',
    name: 'ClassList',
    component: () => import('../views/classes/ClassList.vue'),
    meta: { title: '班级管理' },
  },
  {
    path: '/classes/:id',
    name: 'ClassDetail',
    component: () => import('../views/classes/ClassDetail.vue'),
    meta: { title: '班级详情' },
  },
  {
    path: '/scores',
    name: 'ScoreList',
    component: () => import('../views/scores/ScoreList.vue'),
    meta: { title: '成绩管理' },
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

export default router
