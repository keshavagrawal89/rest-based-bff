import axios from 'axios'

const API_BASE = process.env.VUE_APP_BFF_URL || process.env.VUE_APP_API_BASE || 'http://localhost:8100'

const api = axios.create({
  baseURL: API_BASE,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json'
  }
})

// Request interceptor for adding auth headers (demo purposes)
api.interceptors.request.use(
  (config) => {
    // In a real app, you'd get this from auth state
    config.headers['X-Admin-Role'] = 'HR_ADMIN'
    config.headers['X-User-ID'] = 'ADMIN001'
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Response interceptor for handling errors consistently
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      console.error('Authentication required')
    } else if (error.response?.status === 403) {
      console.error('Insufficient permissions')
    }
    return Promise.reject(error)
  }
)

export const adminAPI = {
  // HR Dashboard - aggregated company data
  async getDashboard(fields = null) {
    const params = fields ? { fields } : {}
    const response = await api.get('/bff/employers/dashboard', { params })
    return response.data
  },

  // Analytics with configurable periods and metrics
  async getAnalytics(period = '30d', fields = null) {
    const params = { period }
    if (fields) params.fields = fields
    const response = await api.get('/bff/employers/analytics', { params })
    return response.data
  },

  // Employee list with pagination and filtering
  async getEmployees(page = 1, size = 20, department = null, search = null, fields = null) {
    const params = { page, size }
    if (department) params.department = department
    if (search) params.search = search
    if (fields) params.fields = fields
    const response = await api.get('/bff/employees', { params })
    return response.data
  },

  // Batch employee operations
  async getEmployeesBatch(ids, fields = null) {
    const params = { ids: ids.join(',') }
    if (fields) params.fields = fields
    const response = await api.get('/bff/employees/batch', { params })
    return response.data
  }
}

export default api