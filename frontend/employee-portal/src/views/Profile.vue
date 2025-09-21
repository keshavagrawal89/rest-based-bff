<template>
  <div class="profile">
    <div class="page-header">
      <h1>Employee Profile</h1>
      <p class="demo-note">
        <strong>Caching Demo:</strong> This page demonstrates HTTP caching with ETags
      </p>
    </div>

    <div class="demo-controls">
      <h3>HTTP Caching Demo</h3>
      <p>Watch the network tab to see 304 Not Modified responses on subsequent requests:</p>
      <div class="cache-controls">
        <button @click="loadProfile" :disabled="loading" class="btn btn-primary">
          {{ loading ? 'Loading...' : 'Reload Profile' }}
        </button>
        <button @click="clearCache" class="btn btn-secondary">
          Clear Cache & Reload
        </button>
      </div>
      <div v-if="cacheInfo.etag" class="cache-info">
        <strong>ETag:</strong> <code>{{ cacheInfo.etag }}</code><br>
        <strong>Cache Status:</strong> {{ cacheInfo.status }}<br>
        <strong>Last Modified:</strong> {{ cacheInfo.lastModified }}
      </div>
    </div>

    <div class="demo-controls">
      <h3>Field Selection Demo</h3>
      <p>Select specific profile fields to load:</p>
      <div class="field-toggles">
        <label>
          <input type="checkbox" v-model="selectedFields.basic" @change="loadProfile">
          Basic Info (name, email)
        </label>
        <label>
          <input type="checkbox" v-model="selectedFields.employment" @change="loadProfile">
          Employment Details
        </label>
        <label>
          <input type="checkbox" v-model="selectedFields.contact" @change="loadProfile">
          Contact Information
        </label>
        <label>
          <input type="checkbox" v-model="selectedFields.emergency" @change="loadProfile">
          Emergency Contacts
        </label>
      </div>
      <div class="api-call-demo">
        <strong>API Call:</strong>
        <code>GET /bff/employees/me/profile{{ buildFieldsQuery() }}</code>
      </div>
    </div>

    <div v-if="loading" class="loading">
      <p>Loading profile...</p>
    </div>

    <div v-else class="profile-content">
      <div v-if="profile.name" class="card">
        <h3>Basic Information</h3>
        <div class="profile-section">
          <div class="info-item">
            <label>Full Name:</label>
            <span>{{ profile.name }}</span>
          </div>
          <div v-if="profile.email" class="info-item">
            <label>Email:</label>
            <span>{{ profile.email }}</span>
          </div>
          <div v-if="profile.employee_id" class="info-item">
            <label>Employee ID:</label>
            <span>{{ profile.employee_id }}</span>
          </div>
        </div>
      </div>

      <div v-if="profile.department || profile.position" class="card">
        <h3>Employment Details</h3>
        <div class="profile-section">
          <div v-if="profile.department" class="info-item">
            <label>Department:</label>
            <span>{{ profile.department }}</span>
          </div>
          <div v-if="profile.position" class="info-item">
            <label>Position:</label>
            <span>{{ profile.position }}</span>
          </div>
          <div v-if="profile.start_date" class="info-item">
            <label>Start Date:</label>
            <span>{{ formatDate(profile.start_date) }}</span>
          </div>
          <div v-if="profile.employment_status" class="info-item">
            <label>Status:</label>
            <span class="status-badge">{{ profile.employment_status }}</span>
          </div>
        </div>
      </div>

      <div v-if="profile.phone || profile.address" class="card">
        <h3>Contact Information</h3>
        <div class="profile-section">
          <div v-if="profile.phone" class="info-item">
            <label>Phone:</label>
            <span>{{ profile.phone }}</span>
          </div>
          <div v-if="profile.address" class="info-item">
            <label>Address:</label>
            <span>{{ profile.address }}</span>
          </div>
        </div>
      </div>

      <div v-if="profile.emergency_contacts" class="card">
        <h3>Emergency Contacts</h3>
        <div class="emergency-contacts">
          <div v-for="contact in profile.emergency_contacts" :key="contact.name" class="contact-item">
            <div class="contact-header">
              <strong>{{ contact.name }}</strong>
              <span class="relationship">({{ contact.relationship }})</span>
            </div>
            <div class="contact-details">
              <span>{{ contact.phone }}</span>
              <span v-if="contact.email">{{ contact.email }}</span>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div v-if="errors && errors.length > 0" class="errors-section">
      <h3>Error Information</h3>
      <div v-for="error in errors" :key="error.code" class="error-item">
        <strong>{{ error.code }}:</strong> {{ error.message }}
      </div>
    </div>

    <div class="performance-demo">
      <h3>Response Performance</h3>
      <div class="perf-stats">
        <div class="perf-item">
          <strong>Response Time:</strong> {{ responseTime }}ms
        </div>
        <div class="perf-item">
          <strong>Cache Hit:</strong> {{ cacheInfo.hit ? 'Yes' : 'No' }}
        </div>
        <div class="perf-item">
          <strong>Bytes Transferred:</strong> {{ bytesTransferred }}
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, onMounted, reactive } from 'vue'
import { employeeAPI } from '../services/api'

export default {
  name: 'Profile',
  setup() {
    const loading = ref(false)
    const profile = ref({})
    const errors = ref([])
    const responseTime = ref(0)
    const bytesTransferred = ref('N/A')

    const selectedFields = reactive({
      basic: true,
      employment: true,
      contact: true,
      emergency: true
    })

    const cacheInfo = reactive({
      etag: null,
      status: 'No cache',
      lastModified: null,
      hit: false
    })

    const buildFieldsQuery = () => {
      const fields = []
      if (selectedFields.basic) fields.push('name', 'email', 'employee_id')
      if (selectedFields.employment) fields.push('department', 'position', 'start_date', 'employment_status')
      if (selectedFields.contact) fields.push('phone', 'address')
      if (selectedFields.emergency) fields.push('emergency_contacts')

      return fields.length > 0 ? `?fields=${fields.join(',')}` : ''
    }

    const loadProfile = async (skipCache = false) => {
      loading.value = true
      const startTime = Date.now()

      try {
        const fields = []
        if (selectedFields.basic) fields.push('name', 'email', 'employee_id')
        if (selectedFields.employment) fields.push('department', 'position', 'start_date', 'employment_status')
        if (selectedFields.contact) fields.push('phone', 'address')
        if (selectedFields.emergency) fields.push('emergency_contacts')

        const fieldsParam = fields.length > 0 ? fields.join(',') : null

        // Add cache-busting header if clearing cache
        const config = skipCache ? {
          headers: { 'Cache-Control': 'no-cache' }
        } : {}

        const response = await employeeAPI.getProfile(fieldsParam)

        profile.value = response.data || {}
        errors.value = response.errors || []
        responseTime.value = Date.now() - startTime

        // Mock cache info (in real app, you'd get this from response headers)
        cacheInfo.etag = response.meta?.etag || `"${Date.now()}"`
        cacheInfo.status = response.meta?.cache_status || 'MISS'
        cacheInfo.hit = response.meta?.cache_status === 'HIT'
        cacheInfo.lastModified = new Date().toISOString()
        bytesTransferred.value = JSON.stringify(response).length + ' bytes'

      } catch (error) {
        console.error('Profile load failed:', error)
        errors.value = [{
          code: 'PROFILE_LOAD_FAILED',
          message: 'Failed to load profile data',
          details: { error: error.message }
        }]
      } finally {
        loading.value = false
      }
    }

    const clearCache = () => {
      cacheInfo.etag = null
      cacheInfo.status = 'Cache cleared'
      cacheInfo.hit = false
      loadProfile(true)
    }

    const formatDate = (dateString) => {
      if (!dateString) return 'N/A'
      return new Date(dateString).toLocaleDateString()
    }

    onMounted(() => {
      loadProfile()
    })

    return {
      loading,
      profile,
      errors,
      responseTime,
      bytesTransferred,
      selectedFields,
      cacheInfo,
      loadProfile,
      clearCache,
      buildFieldsQuery,
      formatDate
    }
  }
}
</script>

<style scoped>
.profile {
  max-width: 1000px;
  margin: 0 auto;
}

.page-header {
  margin-bottom: 2rem;
}

.page-header h1 {
  color: #2c3e50;
  margin-bottom: 0.5rem;
}

.demo-controls {
  background: #f8f9fa;
  border: 2px dashed #dee2e6;
  border-radius: 8px;
  padding: 1.5rem;
  margin-bottom: 2rem;
}

.demo-controls h3 {
  margin-bottom: 1rem;
  color: #495057;
}

.cache-controls {
  display: flex;
  gap: 1rem;
  margin: 1rem 0;
}

.btn {
  padding: 0.5rem 1rem;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-weight: 500;
  transition: background-color 0.3s;
}

.btn-primary {
  background-color: #007bff;
  color: white;
}

.btn-primary:hover:not(:disabled) {
  background-color: #0056b3;
}

.btn-secondary {
  background-color: #6c757d;
  color: white;
}

.btn-secondary:hover {
  background-color: #545b62;
}

.btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.cache-info {
  margin-top: 1rem;
  padding: 1rem;
  background: white;
  border-radius: 4px;
  border-left: 4px solid #17a2b8;
  font-family: monospace;
  font-size: 0.9rem;
}

.field-toggles {
  display: flex;
  gap: 1rem;
  margin: 1rem 0;
  flex-wrap: wrap;
}

.field-toggles label {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  cursor: pointer;
  padding: 0.5rem;
  background: white;
  border-radius: 4px;
  border: 1px solid #dee2e6;
}

.field-toggles label:hover {
  background: #e9ecef;
}

.api-call-demo {
  margin-top: 1rem;
  padding: 1rem;
  background: #2c3e50;
  color: white;
  border-radius: 4px;
  font-family: monospace;
}

.profile-content {
  display: grid;
  gap: 1.5rem;
}

.profile-section {
  display: grid;
  gap: 1rem;
}

.info-item {
  display: flex;
  align-items: center;
  padding: 0.75rem;
  background: #f8f9fa;
  border-radius: 4px;
  border-left: 3px solid #007bff;
}

.info-item label {
  font-weight: 600;
  min-width: 140px;
  color: #495057;
}

.info-item span {
  color: #2c3e50;
}

.status-badge {
  background: #28a745;
  color: white;
  padding: 0.25rem 0.5rem;
  border-radius: 4px;
  font-size: 0.875rem;
  font-weight: 500;
}

.emergency-contacts {
  display: grid;
  gap: 1rem;
}

.contact-item {
  background: #fff3cd;
  border: 1px solid #ffeaa7;
  border-radius: 4px;
  padding: 1rem;
}

.contact-header {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  margin-bottom: 0.5rem;
}

.relationship {
  color: #856404;
  font-style: italic;
}

.contact-details {
  display: flex;
  gap: 1rem;
  font-size: 0.9rem;
  color: #495057;
}

.errors-section {
  background: #f8d7da;
  border: 1px solid #f5c6cb;
  border-radius: 8px;
  padding: 1.5rem;
  margin: 2rem 0;
}

.error-item {
  background: white;
  padding: 0.75rem;
  margin: 0.5rem 0;
  border-radius: 4px;
  border-left: 4px solid #dc3545;
}

.performance-demo {
  background: #d1ecf1;
  border: 1px solid #bee5eb;
  border-radius: 8px;
  padding: 1.5rem;
  margin-top: 2rem;
}

.perf-stats {
  display: flex;
  gap: 2rem;
  flex-wrap: wrap;
}

.perf-item {
  background: white;
  padding: 1rem;
  border-radius: 4px;
  border-left: 4px solid #17a2b8;
  min-width: 200px;
}
</style>