import http from './index.js'

export function getScoreList(params) {
  return http.get('/scores', { params })
}

export function getScore(id) {
  return http.get(`/scores/${id}`)
}

export function createScore(data) {
  return http.post('/scores', data)
}

export function updateScore(id, data) {
  return http.put(`/scores/${id}`, data)
}

export function deleteScore(id) {
  return http.delete(`/scores/${id}`)
}

export function getStudentScores(studentId, params) {
  return http.get(`/students/${studentId}/scores`, { params })
}

export function getCourseScores(courseId) {
  return http.get(`/courses/${courseId}/scores`)
}

export function batchCreateScores(items) {
  return http.post('/scores/batch', { items })
}

export function getScoreFilters() {
  return http.get('/scores/filters')
}
