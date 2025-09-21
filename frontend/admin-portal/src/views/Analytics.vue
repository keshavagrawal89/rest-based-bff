<template>
  <div class="analytics">
    <div class="header">
      <h1>Analytics Dashboard</h1>
      <p>Employee and benefits analytics overview</p>
    </div>

    <div class="charts-grid">
      <div class="chart-card">
        <h3>Employee Growth</h3>
        <canvas ref="employeeChart"></canvas>
      </div>

      <div class="chart-card">
        <h3>Benefits Enrollment</h3>
        <canvas ref="benefitsChart"></canvas>
      </div>

      <div class="chart-card">
        <h3>Department Distribution</h3>
        <canvas ref="departmentChart"></canvas>
      </div>

      <div class="chart-card">
        <h3>Plan Usage</h3>
        <canvas ref="planChart"></canvas>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import { Chart, registerables } from 'chart.js'

Chart.register(...registerables)

export default {
  name: 'Analytics',
  setup() {
    const employeeChart = ref(null)
    const benefitsChart = ref(null)
    const departmentChart = ref(null)
    const planChart = ref(null)

    onMounted(() => {
      createEmployeeChart()
      createBenefitsChart()
      createDepartmentChart()
      createPlanChart()
    })

    const createEmployeeChart = () => {
      new Chart(employeeChart.value, {
        type: 'line',
        data: {
          labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
          datasets: [{
            label: 'Employee Count',
            data: [120, 135, 142, 158, 165, 172],
            borderColor: '#3b82f6',
            backgroundColor: 'rgba(59, 130, 246, 0.1)',
            tension: 0.4
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false
        }
      })
    }

    const createBenefitsChart = () => {
      new Chart(benefitsChart.value, {
        type: 'doughnut',
        data: {
          labels: ['Health Insurance', 'Dental', 'Vision', 'Life Insurance'],
          datasets: [{
            data: [85, 72, 68, 45],
            backgroundColor: ['#10b981', '#f59e0b', '#ef4444', '#8b5cf6']
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false
        }
      })
    }

    const createDepartmentChart = () => {
      new Chart(departmentChart.value, {
        type: 'bar',
        data: {
          labels: ['Engineering', 'Sales', 'Marketing', 'HR', 'Finance'],
          datasets: [{
            label: 'Employees',
            data: [45, 32, 28, 15, 22],
            backgroundColor: '#6366f1'
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false
        }
      })
    }

    const createPlanChart = () => {
      new Chart(planChart.value, {
        type: 'radar',
        data: {
          labels: ['Basic', 'Standard', 'Premium', 'Family', 'Executive'],
          datasets: [{
            label: 'Enrollment',
            data: [25, 45, 35, 28, 12],
            borderColor: '#ec4899',
            backgroundColor: 'rgba(236, 72, 153, 0.2)'
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false
        }
      })
    }

    return {
      employeeChart,
      benefitsChart,
      departmentChart,
      planChart
    }
  }
}
</script>

<style scoped>
.analytics {
  padding: 2rem;
}

.header {
  margin-bottom: 2rem;
}

.header h1 {
  color: #1f2937;
  margin-bottom: 0.5rem;
}

.header p {
  color: #6b7280;
}

.charts-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
  gap: 2rem;
}

.chart-card {
  background: white;
  border-radius: 8px;
  padding: 1.5rem;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
  height: 300px;
}

.chart-card h3 {
  color: #1f2937;
  margin-bottom: 1rem;
  font-size: 1.1rem;
}

canvas {
  max-height: 200px;
}
</style>