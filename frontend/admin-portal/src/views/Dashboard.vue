<template>
  <div class="admin-dashboard">
    <div class="page-header">
      <h1>HR Admin Dashboard</h1>
      <p class="demo-note">
        <strong>BFF Demo:</strong> Same BFF service, different endpoints optimized for admin needs
      </p>
    </div>

    <div class="demo-controls">
      <h3>Dashboard Customization</h3>
      <p>Choose which data sections to display:</p>
      <div class="field-toggles">
        <label>
          <input type="checkbox" v-model="selectedSections.stats" @change="loadDashboard">
          Company Statistics
        </label>
        <label>
          <input type="checkbox" v-model="selectedSections.alerts" @change="loadDashboard">
          System Alerts
        </label>
        <label>
          <input type="checkbox" v-model="selectedSections.recent_activity" @change="loadDashboard">
          Recent Activity
        </label>
        <label>
          <input type="checkbox" v-model="selectedSections.quick_actions" @change="loadDashboard">
          Quick Actions
        </label>
      </div>
      <div class="api-call-demo">
        <strong>API Call:</strong>
        <code>GET /bff/employers/dashboard{{ buildFieldsQuery() }}</code>
      </div>
    </div>

    <div v-if="loading" class="loading">
      <p>Loading admin dashboard...</p>
    </div>

    <div v-else class="dashboard-grid">
      <div v-if="data.stats" class="card stats-card">
        <h3>Company Statistics</h3>
        <div class="stats-grid">
          <div class="stat-item">
            <div class="stat-number">{{ data.stats.total_employees || 0 }}</div>
            <div class="stat-label">Total Employees</div>
            <div v-if="data.stats.employee_growth" class="stat-change positive">
              +{{ data.stats.employee_growth }}% this month
            </div>
          </div>
          <div class="stat-item">
            <div class="stat-number">${{ data.stats.total_payroll ? formatCurrency(data.stats.total_payroll) : 'N/A' }}</div>
            <div class="stat-label">Monthly Payroll</div>
          </div>
          <div class="stat-item">
            <div class="stat-number">{{ data.stats.active_benefits_enrollment ? data.stats.active_benefits_enrollment + '%' : 'N/A' }}</div>
            <div class="stat-label">Benefits Enrollment</div>
          </div>
          <div class="stat-item">
            <div class="stat-number">{{ data.stats.departments ? data.stats.departments.length : (data.stats.departments_count || 'N/A') }}</div>
            <div class="stat-label">Active Departments</div>
          </div>
        </div>

        <div class="department-breakdown">
          <h4>Department Breakdown</h4>
          <div v-if="data.stats.department_breakdown && Object.keys(data.stats.department_breakdown).length > 0" class="dept-grid">
            <div v-for="(dept, name) in data.stats.department_breakdown" :key="name" class="dept-item">
              <span class="dept-name">{{ name }}</span>
              <span class="dept-count">{{ dept.count }} employees</span>
              <div class="dept-bar">
                <div class="dept-fill" :style="{ width: (dept.count / data.stats.total_employees * 100) + '%' }"></div>
              </div>
            </div>
          </div>
          <div v-else class="no-data">
            <p>No department breakdown available from API</p>
          </div>
        </div>
      </div>

      <div v-if="data.alerts" class="card alerts-card">
        <h3>System Alerts</h3>
        <div v-if="data.alerts.length === 0" class="no-alerts">
          <p>✅ All systems operational</p>
        </div>
        <div v-else class="alerts-list">
          <div v-for="alert in data.alerts" :key="alert.id" class="alert-item" :class="alert.severity">
            <div class="alert-icon">
              <span v-if="alert.severity === 'high'">🔴</span>
              <span v-else-if="alert.severity === 'medium'">🟡</span>
              <span v-else>🔵</span>
            </div>
            <div class="alert-content">
              <h4>{{ alert.title }}</h4>
              <p>{{ alert.message }}</p>
              <small>{{ formatDate(alert.created_at) }}</small>
            </div>
            <div v-if="alert.action_required" class="alert-action">
              <button class="btn btn-sm">Take Action</button>
            </div>
          </div>
        </div>
      </div>

      <div class="card activity-card">
        <h3>Recent Activity</h3>
        <div v-if="data.recent_activity && data.recent_activity.length > 0" class="activity-timeline">
          <div v-for="activity in data.recent_activity" :key="activity.id" class="activity-item">
            <div class="activity-time">{{ formatTime(activity.timestamp) }}</div>
            <div class="activity-icon">
              <span v-if="activity.type === 'employee_added'">👤</span>
              <span v-else-if="activity.type === 'benefits_enrollment'">💊</span>
              <span v-else-if="activity.type === 'policy_update'">📋</span>
              <span v-else>📄</span>
            </div>
            <div class="activity-content">
              <strong>{{ activity.description }}</strong>
              <p v-if="activity.details">{{ activity.details }}</p>
              <small>{{ activity.user || 'System' }}</small>
            </div>
          </div>
        </div>
        <div v-else class="no-data">
          <p>No recent activity data available from API</p>
        </div>
      </div>

      <div v-if="selectedSections.quick_actions" class="card actions-card">
        <h3>⚡ Quick Actions</h3>
        <div class="actions-grid">
          <button class="action-btn" @click="handleQuickAction('add_employee')">
            <span class="action-icon">👤</span>
            <span class="action-label">Add Employee</span>
          </button>
          <button class="action-btn" @click="handleQuickAction('run_payroll')">
            <span class="action-icon">💰</span>
            <span class="action-label">Run Payroll</span>
          </button>
          <button class="action-btn" @click="handleQuickAction('generate_report')">
            <span class="action-icon">📊</span>
            <span class="action-label">Generate Report</span>
          </button>
          <button class="action-btn" @click="handleQuickAction('benefits_audit')">
            <span class="action-icon">🔍</span>
            <span class="action-label">Benefits Audit</span>
          </button>
        </div>
      </div>
    </div>

    <div v-if="errors && errors.length > 0" class="errors-section">
      <h3>Service Status</h3>
      <p class="demo-note">
        Even when some admin services fail, critical data is still available:
      </p>
      <div v-for="error in errors" :key="error.code" class="error-item">
        <strong>{{ error.code }}:</strong> {{ error.message }}
        <span v-if="error.details?.retry_after"> (Retry in {{ error.details.retry_after }}s)</span>
      </div>
    </div>

    <div class="performance-demo">
      <h3>⚡ Admin Dashboard Performance</h3>
      <div class="perf-stats">
        <div class="perf-item">
          <strong>Data Sources:</strong> {{ meta?.data_sources?.length || 0 }}
        </div>
        <div class="perf-item">
          <strong>Load Time:</strong> {{ responseTime }}ms
        </div>
        <div class="perf-item">
          <strong>Cache Efficiency:</strong> {{ meta?.cache_hit_rate || 'N/A' }}
        </div>
        <div class="perf-item">
          <strong>Last Updated:</strong> {{ meta?.composed_at ? formatTime(meta.composed_at) : 'N/A' }}
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, onMounted, reactive } from 'vue'
import { adminAPI } from '../services/api'

export default {
  name: 'Dashboard',
  setup() {
    const loading = ref(false)
    const data = ref({})
    const errors = ref([])
    const meta = ref({})
    const responseTime = ref(0)

    const selectedSections = reactive({
      stats: true,
      alerts: true,
      recent_activity: true,
      quick_actions: true
    })

    const buildFieldsQuery = () => {
      const fields = []
      if (selectedSections.stats) fields.push('stats')
      if (selectedSections.alerts) fields.push('alerts')
      if (selectedSections.recent_activity) fields.push('recent_activity')
      if (selectedSections.quick_actions) fields.push('quick_actions')

      return fields.length > 0 ? `?fields=${fields.join(',')}` : ''
    }

    const loadDashboard = async () => {
      loading.value = true
      const startTime = Date.now()

      try {
        const fields = []
        if (selectedSections.stats) fields.push('stats')
        if (selectedSections.alerts) fields.push('alerts')
        if (selectedSections.recent_activity) fields.push('recent_activity')

        const fieldsParam = fields.length > 0 ? fields.join(',') : null
        const response = await adminAPI.getDashboard(fieldsParam)

        data.value = response.data || {}
        errors.value = response.errors || []
        meta.value = response.meta || {}
        responseTime.value = Date.now() - startTime

        // Ensure data structure exists without mock fallbacks
        if (!data.value.stats) {
          data.value.stats = {}
        }
        if (!data.value.alerts) {
          data.value.alerts = []
        }
        if (!data.value.recent_activity) {
          data.value.recent_activity = []
        }

      } catch (error) {
        console.error('Dashboard load failed:', error)
        errors.value = [{
          code: 'ADMIN_DASHBOARD_FAILED',
          message: 'Failed to load admin dashboard',
          details: { error: error.message }
        }]
      } finally {
        loading.value = false
      }
    }

    const handleQuickAction = (action) => {
      alert(`Quick action: ${action} - This would trigger the actual admin workflow`)
    }

    const formatCurrency = (amount) => {
      if (!amount) return '0'
      return new Intl.NumberFormat('en-US').format(amount)
    }

    const formatDate = (dateString) => {
      if (!dateString) return 'N/A'
      return new Date(dateString).toLocaleDateString()
    }

    const formatTime = (dateString) => {
      if (!dateString) return 'N/A'
      return new Date(dateString).toLocaleString()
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
      selectedSections,
      loadDashboard,
      buildFieldsQuery,
      handleQuickAction,
      formatCurrency,
      formatDate,
      formatTime
    }
  }
}
</script>

<style scoped>
.admin-dashboard {
  max-width: 1400px;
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
  grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
  gap: 1.5rem;
  margin-bottom: 2rem;
}

.stats-card {
  border-left-color: #28a745;
  grid-column: span 2;
}

.alerts-card {
  border-left-color: #ffc107;
}

.activity-card {
  border-left-color: #007bff;
}

.actions-card {
  border-left-color: #6f42c1;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1rem;
  margin-bottom: 2rem;
}

.stat-item {
  background: #f8f9fa;
  padding: 1.5rem;
  border-radius: 8px;
  text-align: center;
  border-left: 4px solid #28a745;
}

.stat-number {
  font-size: 2rem;
  font-weight: bold;
  color: #2c3e50;
  margin-bottom: 0.5rem;
}

.stat-label {
  color: #666;
  font-size: 0.9rem;
  margin-bottom: 0.5rem;
}

.stat-change {
  font-size: 0.8rem;
  font-weight: 500;
}

.stat-change.positive {
  color: #28a745;
}

.department-breakdown h4 {
  margin-bottom: 1rem;
  color: #495057;
}

.dept-grid {
  display: grid;
  gap: 1rem;
}

.dept-item {
  display: grid;
  grid-template-columns: 1fr auto;
  gap: 1rem;
  align-items: center;
  padding: 0.75rem;
  background: #f8f9fa;
  border-radius: 4px;
}

.dept-name {
  font-weight: 500;
}

.dept-count {
  color: #666;
  font-size: 0.9rem;
}

.dept-bar {
  grid-column: 1 / -1;
  height: 4px;
  background: #e9ecef;
  border-radius: 2px;
  overflow: hidden;
}

.dept-fill {
  height: 100%;
  background: #28a745;
  transition: width 0.3s;
}

.no-alerts {
  text-align: center;
  padding: 2rem;
  color: #28a745;
  font-weight: 500;
}

.alerts-list {
  display: grid;
  gap: 1rem;
}

.alert-item {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1rem;
  border-radius: 8px;
  border-left: 4px solid #ffc107;
}

.alert-item.high {
  background: #fff5f5;
  border-left-color: #dc3545;
}

.alert-item.medium {
  background: #fffbf0;
  border-left-color: #ffc107;
}

.alert-item.low {
  background: #f0f9ff;
  border-left-color: #007bff;
}

.alert-icon {
  font-size: 1.2rem;
}

.alert-content {
  flex: 1;
}

.alert-content h4 {
  margin: 0 0 0.25rem 0;
  color: #2c3e50;
}

.alert-content p {
  margin: 0 0 0.25rem 0;
  color: #666;
}

.alert-action {
  margin-left: auto;
}

.btn-sm {
  padding: 0.25rem 0.75rem;
  font-size: 0.875rem;
}

.activity-timeline {
  display: grid;
  gap: 1rem;
}

.activity-item {
  display: grid;
  grid-template-columns: auto auto 1fr;
  gap: 1rem;
  align-items: center;
  padding: 1rem;
  background: #f8f9fa;
  border-radius: 8px;
  border-left: 4px solid #007bff;
}

.activity-time {
  font-size: 0.8rem;
  color: #666;
  white-space: nowrap;
}

.activity-icon {
  font-size: 1.2rem;
}

.activity-content strong {
  display: block;
  color: #2c3e50;
  margin-bottom: 0.25rem;
}

.activity-content p {
  margin: 0 0 0.25rem 0;
  color: #666;
  font-size: 0.9rem;
}

.activity-content small {
  color: #999;
}

.actions-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 1rem;
}

.action-btn {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.5rem;
  padding: 1.5rem;
  background: #f8f9fa;
  border: 2px solid #dee2e6;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s;
}

.action-btn:hover {
  background: #e9ecef;
  border-color: #6f42c1;
  transform: translateY(-2px);
}

.action-icon {
  font-size: 2rem;
}

.action-label {
  font-weight: 500;
  color: #2c3e50;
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
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1rem;
}

.perf-item {
  background: white;
  padding: 1rem;
  border-radius: 4px;
  border-left: 4px solid #17a2b8;
}

.no-data {
  text-align: center;
  padding: 2rem;
  color: #666;
  font-style: italic;
  background: #f8f9fa;
  border-radius: 4px;
  border: 1px dashed #dee2e6;
}
</style>