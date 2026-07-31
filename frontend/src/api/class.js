import http from './index.js'

export function getClassList(params) {
  return http.get('/classes', { params })
}

export function getClass(id) {
  return http.get(`/classes/${id}`)
}

export function createClass(data) {
  return http.post('/classes', data)
}

export function updateClass(id, data) {
  return http.put(`/classes/${id}`, data)
}

export function deleteClass(id) {
  return http.delete(`/classes/${id}`)
}

export function addStudentToClass(classId, studentId) {
  return http.post(`/classes/${classId}/students`, { student_id: studentId })
}

export function removeStudentFromClass(classId, studentId) {
  return http.delete(`/classes/${classId}/students/${studentId}`)
}

export function getClassFilters() {
  return http.get('/classes/filters')
}
