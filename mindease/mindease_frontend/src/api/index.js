import api from './axios'

// ── Auth ──────────────────────────────────────────────────────────────────────
export const authAPI = {
  register: (data) => api.post('/auth/register/', data),
  login:    (data) => api.post('/auth/login/', data),
  profile:  ()     => api.get('/auth/profile/'),
}

// ── Mood ──────────────────────────────────────────────────────────────────────
export const moodAPI = {
  list:   ()       => api.get('/mood/entries/'),
  create: (data)   => api.post('/mood/entries/', data, { headers: { 'Content-Type': 'multipart/form-data' } }),
  graph:  (days=30)=> api.get(`/mood/graph/?days=${days}`),
}

// ── Journal ───────────────────────────────────────────────────────────────────
export const journalAPI = {
  list:   ()       => api.get('/journal/'),
  create: (data)   => api.post('/journal/', data),
  update: (id, d)  => api.patch(`/journal/${id}/`, d),
  delete: (id)     => api.delete(`/journal/${id}/`),
}

// ── Chat ──────────────────────────────────────────────────────────────────────
export const chatAPI = {
  send:     (data) => api.post('/chat/send/', data),
  sessions: ()     => api.get('/chat/sessions/'),
  session:  (id)   => api.get(`/chat/sessions/${id}/`),
}

// ── Analysis ──────────────────────────────────────────────────────────────────
export const analysisAPI = {
  text:      (data)         => api.post('/analysis/text/', data),
  audio:     (formData)     => api.post('/analysis/audio/', formData, { headers: { 'Content-Type': 'multipart/form-data' } }),
  video:     (data)         => api.post('/analysis/video/', data),
  graph:     (days=30)      => api.get(`/analysis/graph/?days=${days}`),
  calendar:  (year, month)  => api.get(`/analysis/calendar/?year=${year}&month=${month}`),
  history:   ()             => api.get('/analysis/history/'),
}

// ── Media ─────────────────────────────────────────────────────────────────────
export const mediaAPI = {
  list:   ()         => api.get('/media/photos/'),
  upload: (formData) => api.post('/media/photos/', formData, { headers: { 'Content-Type': 'multipart/form-data' } }),
  delete: (id)       => api.delete(`/media/photos/${id}/`),
}
