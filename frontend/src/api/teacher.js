import http from './index.js'

export function getTeacherList(params) {
  return http.get('/teachers', { params })
}

export function getTeacher(id) {
  return http.get(`/teachers/${id}`)
}

export function createTeacher(data) {
  return http.post('/teachers', data)
}

export function updateTeacher(id, data) {
  return http.put(`/teachers/${id}`, data)
}

export function deleteTeacher(id) {
  return http.delete(`/teachers/${id}`)
}

export function searchTeachers(query) {
  return http.get('/teachers/search', { params: { q: query } })
}

export function getTeacherFilters() {
  return http.get('/teachers/filters')
}
