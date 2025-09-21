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
    config.headers['X-Employee-ID'] = 'EMP001'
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
      // Handle auth errors
      console.error('Authentication required')
    }
    return Promise.reject(error)
  }
)

export const employeeAPI = {
  // Composition endpoint - gets all data needed for dashboard
  async getDashboard(fields = null) {
    const params = fields ? { fields } : {}
    const response = await api.get('/bff/employees/me/home', { params })
    return response.data
  },

  // Profile with field selection and caching
  async getProfile(fields = null) {
    const params = fields ? { fields } : {}
    const response = await api.get('/bff/employees/me/profile', { params })
    return response.data
  },

  // Benefits with optional field selection
  async getBenefits(fields = null) {
    const params = fields ? { fields } : {}
    const response = await api.get('/bff/employees/me/benefits', { params })
    return response.data
  },

  // Notifications with filtering
  async getNotifications(urgentOnly = false) {
    const params = urgentOnly ? { urgent: 'true' } : {}
    const response = await api.get('/bff/employees/me/notifications', { params })
    return response.data
  }
}

export default api