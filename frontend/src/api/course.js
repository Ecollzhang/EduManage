import http from './index.js'

export function getCourseList(params) {
  return http.get('/courses', { params })
}

export function getCourse(id) {
  return http.get(`/courses/${id}`)
}

export function createCourse(data) {
  return http.post('/courses', data)
}

export function updateCourse(id, data) {
  return http.put(`/courses/${id}`, data)
}

export function deleteCourse(id) {
  return http.delete(`/courses/${id}`)
}

export function batchDeleteCourses(ids) {
  return http.post('/courses/batch-delete', { ids })
}

export function batchUpdateCourses(ids, data) {
  return http.post('/courses/batch-update', { ids, data })
}

export function exportCourses(params) {
  return http.get('/courses/export', { params, responseType: 'blob' })
}

export function importCourses(file) {
  const formData = new FormData()
  formData.append('file', file)
  return http.post('/courses/import', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}

export function getCourseFilters() {
  return http.get('/courses/filters')
}
