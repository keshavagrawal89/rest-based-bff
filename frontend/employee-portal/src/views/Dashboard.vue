<template>
  <div class="dashboard">
    <div class="page-header">
      <h1>Employee Dashboard</h1>
      <p class="demo-note">
        <strong>BFF Demo:</strong> This single endpoint loads data from 4 services in parallel
      </p>
    </div>

    <div class="demo-controls">
      <h3>Field Selection Demo</h3>
      <p>Choose which data to load (like GraphQL selection sets, but with REST):</p>
      <div class="field-toggles">
        <label>
          <input type="checkbox" v-model="selectedFields.profile" @change="loadDashboard">
          Profile Information
        </label>
        <label>
          <input type="checkbox" v-model="selectedFields.benefits" @change="loadDashboard">
          Benefits Summary
        </label>
        <label>
          <input type="checkbox" v-model="selectedFields.notifications" @change="loadDashboard">
          Urgent Notifications
        </label>
        <label>
          <input type="checkbox" v-model="selectedFields.reviews" @change="loadDashboard">
          Review Status
        </label>
      </div>
      <div class="api-call-demo">
        <strong>API Call:</strong>
        <code>GET /bff/employees/me/home{{ buildFieldsQuery() }}</code>
      </div>
    </div>

    <div v-if="loading" class="loading">
      <p>Loading dashboard data...</p>
    </div>

    <div v-else class="dashboard-grid">
      <div v-if="data.profile" class="card profile-card">
        <h3>Profile</h3>
        <div class="profile-info">
          <p><strong>Name:</strong> {{ data.profile.name }}</p>
          <p><strong>Email:</strong> {{ data.profile.email }}</p>
          <p><strong>Department:</strong> {{ data.profile.department }}</p>
          <p><strong>Position:</strong> {{ data.profile.position }}</p>
          <p><strong>Start Date:</strong> {{ formatDate(data.profile.start_date) }}</p>
        </div>
      </div>

      <div v-if="data.benefits" class="card benefits-card">
        <h3>Benefits</h3>
        <div class="benefits-info">
          <p><strong>Monthly Cost:</strong> ${{ data.benefits.total_monthly_cost }}</p>
          <p><strong>Active Plans:</strong> {{ data.benefits.active_plans_count }}</p>
          <div v-if="data.benefits.plans" class="plans-list">
            <h4>Enrolled Plans:</h4>
            <ul>
              <li v-for="plan in data.benefits.plans" :key="plan.plan_id">
                {{ plan.plan_name }} - ${{ plan.monthly_contribution }}
              </li>
            </ul>
          </div>
        </div>
      </div>

      <div v-if="data.notifications" class="card notifications-card">
        <h3>Notifications</h3>
        <div v-if="data.notifications.length === 0" class="no-notifications">
          <p>No urgent notifications</p>
        </div>
        <div v-else class="notifications-list">
          <div v-for="notification in data.notifications" :key="notification.id" class="notification-item">
            <h4>{{ notification.title }}</h4>
            <p>{{ notification.message }}</p>
            <small>{{ formatDate(notification.created_at) }}</small>
          </div>
        </div>
      </div>

      <div v-if="data.reviews" class="card reviews-card">
        <h3>Reviews</h3>
        <div class="review-info">
          <p><strong>Next Review:</strong> {{ formatDate(data.reviews.next_review_date) }}</p>
          <p><strong>Type:</strong> {{ data.reviews.review_type }}</p>
          <p><strong>Status:</strong>
            <span :class="{'status-upcoming': data.reviews.status === 'upcoming'}">
              {{ data.reviews.status }}
            </span>
          </p>
        </div>
      </div>
    </div>

    <div v-if="errors && errors.length > 0" class="errors-section">
      <h3>Partial Data + Structured Errors</h3>
      <p class="demo-note">Even when some services fail, you still get the data that succeeded:</p>
      <div v-for="error in errors" :key="error.code" class="error-item">
        <strong>{{ error.code }}:</strong> {{ error.message }}
        <span v-if="error.details?.retry_after"> (Retry in {{ error.details.retry_after }}s)</span>
      </div>
    </div>

    <div class="performance-demo">
      <h3>Performance Info</h3>
      <div class="perf-stats">
        <div class="perf-item">
          <strong>Services Called:</strong> {{ meta?.services_called?.length || 0 }}
        </div>
        <div class="perf-item">
          <strong>Response Time:</strong> {{ responseTime }}ms
        </div>
        <div class="perf-item">
          <strong>Data Composed:</strong> {{ meta?.composed_at ? formatDate(meta.composed_at) : 'N/A' }}
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, onMounted, reactive } from 'vue'
import { employeeAPI } from '../services/api'

export default {
  name: 'Dashboard',
  setup() {
    const loading = ref(false)
    const data = ref({})
    const errors = ref([])
    const meta = ref({})
    const responseTime = ref(0)

    const selectedFields = reactive({
      profile: true,
      benefits: true,
      notifications: true,
      reviews: true
    })

    const buildFieldsQuery = () => {
      const fields = []
      if (selectedFields.profile) fields.push('profile')
      if (selectedFields.benefits) fields.push('benefits')
      if (selectedFields.notifications) fields.push('notifications')
      if (selectedFields.reviews) fields.push('reviews')

      return fields.length > 0 ? `?fields=${fields.join(',')}` : ''
    }

    const loadDashboard = async () => {
      loading.value = true
      const startTime = Date.now()

      try {
        const fields = []
        if (selectedFields.profile) fields.push('profile')
        if (selectedFields.benefits) fields.push('benefits')
        if (selectedFields.notifications) fields.push('notifications')
        if (selectedFields.reviews) fields.push('reviews')

        const fieldsParam = fields.length > 0 ? fields.join(',') : null
        const response = await employeeAPI.getDashboard(fieldsParam)

        data.value = response.data || {}
        errors.value = response.errors || []
        meta.value = response.meta || {}
        responseTime.value = Date.now() - startTime
      } catch (error) {
        console.error('Dashboard load failed:', error)
        errors.value = [{
          code: 'DASHBOARD_LOAD_FAILED',
          message: 'Failed to load dashboard data',
          details: { error: error.message }
        }]
      } finally {
        loading.value = false
      }
    }

    const formatDate = (dateString) => {
      if (!dateString) return 'N/A'
      return new Date(dateString).toLocaleDateString()
    }

    onMounted(() => {
      loadDashboard()
    })

    return {
      loading,
      data,
      errors,
      meta,
      responseTime,
      selectedFields,
      loadDashboard,
      buildFieldsQuery,
      formatDate
    }
  }
}
</script>

<style scoped>
.dashboard {
  max-width: 1200px;
  margin: 0 auto;
}

.page-header {
  margin-bottom: 2rem;
}

.page-header h1 {
  color: #2c3e50;
  margin-bottom: 0.5rem;
}

.demo-note {
  color: #666;
  font-style: italic;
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

.dashboard-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 1.5rem;
  margin-bottom: 2rem;
}

.profile-card {
  border-left-color: #28a745;
}

.benefits-card {
  border-left-color: #007bff;
}

.notifications-card {
  border-left-color: #ffc107;
}

.reviews-card {
  border-left-color: #6f42c1;
}

.profile-info p,
.benefits-info p,
.review-info p {
  margin-bottom: 0.5rem;
}

.plans-list {
  margin-top: 1rem;
}

.plans-list ul {
  list-style: none;
  padding-left: 0;
}

.plans-list li {
  background: #f8f9fa;
  padding: 0.5rem;
  margin: 0.25rem 0;
  border-radius: 4px;
  border-left: 3px solid #007bff;
}

.notifications-list {
  max-height: 300px;
  overflow-y: auto;
}

.notification-item {
  background: #fff3cd;
  border: 1px solid #ffeaa7;
  border-radius: 4px;
  padding: 1rem;
  margin-bottom: 0.5rem;
}

.notification-item h4 {
  margin-bottom: 0.5rem;
  color: #856404;
}

.no-notifications {
  text-align: center;
  color: #666;
  font-style: italic;
}

.status-upcoming {
  color: #28a745;
  font-weight: bold;
}

.errors-section {
  background: #f8d7da;
  border: 1px solid #f5c6cb;
  border-radius: 8px;
  padding: 1.5rem;
  margin-bottom: 2rem;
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