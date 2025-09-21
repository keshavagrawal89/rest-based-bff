<template>
  <div class="benefits">
    <div class="page-header">
      <h1>Benefits Management</h1>
      <p class="demo-note">
        <strong>Composition Demo:</strong> This page shows how one endpoint composes multiple services
      </p>
    </div>

    <div v-if="loading" class="loading">
      <p>Loading benefits information...</p>
    </div>

    <div v-else class="benefits-content">
      <div class="card cost-summary">
        <h3>Cost Summary</h3>
        <div class="cost-grid">
          <div class="cost-item total">
            <span class="cost-label">Total Monthly Cost</span>
            <span class="cost-value">${{ benefits.total_monthly_cost || 0 }}</span>
          </div>
          <div class="cost-item">
            <span class="cost-label">Company Contribution</span>
            <span class="cost-value">${{ benefits.company_contribution || 0 }}</span>
          </div>
          <div class="cost-item">
            <span class="cost-label">Your Contribution</span>
            <span class="cost-value">${{ benefits.employee_contribution || 0 }}</span>
          </div>
          <div class="cost-item">
            <span class="cost-label">Active Plans</span>
            <span class="cost-value">{{ benefits.active_plans_count || 0 }}</span>
          </div>
        </div>
      </div>

      <div v-if="benefits.plans" class="card">
        <h3>Current Benefit Plans</h3>
        <div class="plans-grid">
          <div v-for="plan in benefits.plans" :key="plan.plan_id" class="plan-card">
            <div class="plan-header">
              <h4>{{ plan.plan_name }}</h4>
              <span :class="['plan-status', plan.enrollment_status]">
                {{ plan.enrollment_status }}
              </span>
            </div>
            <div class="plan-details">
              <div class="detail-item">
                <span class="label">Type:</span>
                <span class="value">{{ plan.plan_type }}</span>
              </div>
              <div class="detail-item">
                <span class="label">Carrier:</span>
                <span class="value">{{ plan.carrier }}</span>
              </div>
              <div class="detail-item">
                <span class="label">Monthly Cost:</span>
                <span class="value">${{ plan.monthly_contribution }}</span>
              </div>
              <div class="detail-item">
                <span class="label">Coverage Level:</span>
                <span class="value">{{ plan.coverage_level }}</span>
              </div>
              <div v-if="plan.enrollment_date" class="detail-item">
                <span class="label">Enrolled:</span>
                <span class="value">{{ formatDate(plan.enrollment_date) }}</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div class="card">
        <h3>Available Plans</h3>
        <p class="section-description">
          Plans you can enroll in during the next open enrollment period
        </p>
        <div class="available-plans">
          <div class="plan-category">
            <h4>Health Insurance</h4>
            <div class="category-plans">
              <div class="available-plan">
                <span class="plan-name">Premium Health Plus</span>
                <span class="plan-cost">$180/month</span>
                <span class="plan-description">Comprehensive coverage with low deductibles</span>
              </div>
              <div class="available-plan">
                <span class="plan-name">Basic Health</span>
                <span class="plan-cost">$120/month</span>
                <span class="plan-description">Essential coverage for routine care</span>
              </div>
            </div>
          </div>
          <div class="plan-category">
            <h4>Dental Insurance</h4>
            <div class="category-plans">
              <div class="available-plan">
                <span class="plan-name">Complete Dental</span>
                <span class="plan-cost">$45/month</span>
                <span class="plan-description">Full dental coverage including orthodontics</span>
              </div>
            </div>
          </div>
          <div class="plan-category">
            <h4>Vision Insurance</h4>
            <div class="category-plans">
              <div class="available-plan">
                <span class="plan-name">Clear Vision</span>
                <span class="plan-cost">$25/month</span>
                <span class="plan-description">Eye exams, glasses, and contacts</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div v-if="benefits.recent_activity" class="card">
        <h3>Recent Activity</h3>
        <div class="activity-list">
          <div v-for="activity in benefits.recent_activity" :key="activity.id" class="activity-item">
            <div class="activity-icon">
              <span v-if="activity.type === 'enrollment'"></span>
              <span v-else-if="activity.type === 'claim'"></span>
              <span v-else></span>
            </div>
            <div class="activity-content">
              <h5>{{ activity.description }}</h5>
              <p>{{ activity.details }}</p>
              <small>{{ formatDate(activity.date) }}</small>
            </div>
            <div v-if="activity.amount" class="activity-amount">
              ${{ activity.amount }}
            </div>
          </div>
        </div>
      </div>
    </div>

    <div v-if="errors && errors.length > 0" class="errors-section">
      <h3>Service Errors</h3>
      <p class="demo-note">
        Notice how the page still works even when some services fail:
      </p>
      <div v-for="error in errors" :key="error.code" class="error-item">
        <strong>{{ error.code }}:</strong> {{ error.message }}
        <span v-if="error.path"> ({{ error.path }})</span>
      </div>
    </div>

    <div class="performance-demo">
      <h3>Service Composition Performance</h3>
      <div class="perf-stats">
        <div class="perf-item">
          <strong>Services Called:</strong> {{ meta?.services_called?.join(', ') || 'N/A' }}
        </div>
        <div class="perf-item">
          <strong>Response Time:</strong> {{ responseTime }}ms
        </div>
        <div class="perf-item">
          <strong>Parallel Requests:</strong> {{ meta?.parallel_requests || 'Yes' }}
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import { employeeAPI } from '../services/api'

export default {
  name: 'Benefits',
  setup() {
    const loading = ref(false)
    const benefits = ref({})
    const errors = ref([])
    const meta = ref({})
    const responseTime = ref(0)

    const loadBenefits = async () => {
      loading.value = true
      const startTime = Date.now()

      try {
        const response = await employeeAPI.getBenefits()

        benefits.value = response.data || {}
        errors.value = response.errors || []
        meta.value = response.meta || {}
        responseTime.value = Date.now() - startTime

        // Add some mock recent activity if not provided
        if (!benefits.value.recent_activity) {
          benefits.value.recent_activity = [
            {
              id: 1,
              type: 'enrollment',
              description: 'Enrolled in Health Plus Plan',
              details: 'Effective January 1, 2024',
              date: '2024-01-01T00:00:00Z',
              amount: null
            },
            {
              id: 2,
              type: 'claim',
              description: 'Dental Cleaning Claim',
              details: 'Processed successfully',
              date: '2024-01-15T00:00:00Z',
              amount: 150
            }
          ]
        }

      } catch (error) {
        console.error('Benefits load failed:', error)
        errors.value = [{
          code: 'BENEFITS_LOAD_FAILED',
          message: 'Failed to load benefits data',
          path: 'benefits'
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
      loadBenefits()
    })

    return {
      loading,
      benefits,
      errors,
      meta,
      responseTime,
      loadBenefits,
      formatDate
    }
  }
}
</script>

<style scoped>
.benefits {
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

.benefits-content {
  display: grid;
  gap: 1.5rem;
}

.cost-summary {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
}

.cost-summary h3 {
  color: white;
  margin-bottom: 1.5rem;
}

.cost-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1rem;
}

.cost-item {
  background: rgba(255, 255, 255, 0.2);
  padding: 1rem;
  border-radius: 8px;
  text-align: center;
  backdrop-filter: blur(10px);
}

.cost-item.total {
  background: rgba(255, 255, 255, 0.3);
  border: 2px solid rgba(255, 255, 255, 0.4);
}

.cost-label {
  display: block;
  font-size: 0.875rem;
  opacity: 0.9;
  margin-bottom: 0.5rem;
}

.cost-value {
  display: block;
  font-size: 1.5rem;
  font-weight: bold;
}

.plans-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(350px, 1fr));
  gap: 1rem;
}

.plan-card {
  background: #f8f9fa;
  border: 1px solid #dee2e6;
  border-radius: 8px;
  padding: 1.5rem;
  transition: box-shadow 0.3s;
}

.plan-card:hover {
  box-shadow: 0 4px 12px rgba(0,0,0,0.1);
}

.plan-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
  padding-bottom: 0.5rem;
  border-bottom: 1px solid #dee2e6;
}

.plan-header h4 {
  margin: 0;
  color: #2c3e50;
}

.plan-status {
  padding: 0.25rem 0.75rem;
  border-radius: 20px;
  font-size: 0.75rem;
  font-weight: 600;
  text-transform: uppercase;
}

.plan-status.active {
  background: #d4edda;
  color: #155724;
}

.plan-status.enrolled {
  background: #cce7ff;
  color: #004085;
}

.plan-details {
  display: grid;
  gap: 0.75rem;
}

.detail-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.detail-item .label {
  font-weight: 500;
  color: #495057;
}

.detail-item .value {
  color: #2c3e50;
  font-weight: 600;
}

.section-description {
  color: #666;
  margin-bottom: 1.5rem;
  font-style: italic;
}

.available-plans {
  display: grid;
  gap: 2rem;
}

.plan-category h4 {
  color: #495057;
  margin-bottom: 1rem;
  padding-bottom: 0.5rem;
  border-bottom: 2px solid #dee2e6;
}

.category-plans {
  display: grid;
  gap: 1rem;
}

.available-plan {
  background: #f8f9fa;
  border: 1px solid #dee2e6;
  border-radius: 8px;
  padding: 1rem;
  display: grid;
  grid-template-columns: 1fr auto;
  gap: 1rem;
  align-items: center;
  transition: border-color 0.3s;
}

.available-plan:hover {
  border-color: #007bff;
}

.plan-name {
  font-weight: 600;
  color: #2c3e50;
}

.plan-cost {
  font-weight: bold;
  color: #007bff;
  font-size: 1.1rem;
}

.plan-description {
  grid-column: 1 / -1;
  color: #666;
  font-size: 0.9rem;
}

.activity-list {
  display: grid;
  gap: 1rem;
}

.activity-item {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1rem;
  background: #f8f9fa;
  border-radius: 8px;
  border-left: 4px solid #007bff;
}

.activity-icon {
  font-size: 1.5rem;
  width: 40px;
  text-align: center;
}

.activity-content {
  flex: 1;
}

.activity-content h5 {
  margin: 0 0 0.25rem 0;
  color: #2c3e50;
}

.activity-content p {
  margin: 0 0 0.25rem 0;
  color: #666;
  font-size: 0.9rem;
}

.activity-content small {
  color: #999;
}

.activity-amount {
  font-weight: bold;
  color: #007bff;
  font-size: 1.1rem;
}

.errors-section {
  background: #f8d7da;
  border: 1px solid #f5c6cb;
  border-radius: 8px;
  padding: 1.5rem;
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