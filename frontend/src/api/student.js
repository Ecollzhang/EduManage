import http from './index.js'

export function getStudentList(params) {
  return http.get('/students', { params })
}

export function getStudent(id) {
  return http.get(`/students/${id}`)
}

export function createStudent(data) {
  return http.post('/students', data)
}

export function updateStudent(id, data) {
  return http.put(`/students/${id}`, data)
}

export function deleteStudent(id) {
  return http.delete(`/students/${id}`)
}

export function uploadStudentPhoto(id, file) {
  const formData = new FormData()
  formData.append('file', file)
  return http.post(`/students/${id}/photo`, formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}

export function importStudents(file) {
  const formData = new FormData()
  formData.append('file', file)
  return http.post('/students/import', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}

export function getEnrollments(studentId) {
  return http.get(`/students/${studentId}/enrollments`)
}

export function createEnrollment(studentId, data) {
  return http.post(`/students/${studentId}/enrollments`, data)
}

export function getStudentFilters() {
  return http.get('/students/filters')
}
