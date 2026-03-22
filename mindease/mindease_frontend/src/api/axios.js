import axios from 'axios'

const api = axios.create({
  baseURL: '/api',   // proxied to localhost:8000 via vite.config.js
  headers: { 'Content-Type': 'application/json' },
})

// Attach JWT token to every request
api.interceptors.request.use((config) => {
  // Token is passed in at call time via setAuthToken below
  return config
})

export function setAuthToken(token) {
  if (token) {
    api.defaults.headers.common['Authorization'] = `Bearer ${token}`
  } else {
    delete api.defaults.headers.common['Authorization']
  }
}

export default api
