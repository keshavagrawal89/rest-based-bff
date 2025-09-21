<template>
  <div class="employees">
    <div class="header">
      <h1>Employee Management</h1>
      <button class="btn-primary" @click="showAddModal = true">Add Employee</button>
    </div>

    <div class="filters">
      <input
        v-model="searchTerm"
        placeholder="Search employees..."
        class="search-input"
      />
      <select v-model="departmentFilter" class="filter-select">
        <option value="">All Departments</option>
        <option value="Engineering">Engineering</option>
        <option value="Sales">Sales</option>
        <option value="Marketing">Marketing</option>
        <option value="HR">HR</option>
        <option value="Finance">Finance</option>
      </select>
    </div>

    <div class="employee-grid">
      <div
        v-for="employee in filteredEmployees"
        :key="employee.id"
        class="employee-card"
      >
        <div class="employee-info">
          <h3>{{ employee.name }}</h3>
          <p class="title">{{ employee.title }}</p>
          <p class="department">{{ employee.department }}</p>
          <p class="email">{{ employee.email }}</p>
        </div>
        <div class="employee-actions">
          <button class="btn-secondary" @click="viewEmployee(employee)">View</button>
          <button class="btn-primary" @click="editEmployee(employee)">Edit</button>
        </div>
      </div>
    </div>

    <div v-if="showAddModal" class="modal-overlay" @click="showAddModal = false">
      <div class="modal" @click.stop>
        <h2>Add New Employee</h2>
        <form @submit.prevent="addEmployee">
          <input v-model="newEmployee.name" placeholder="Full Name" required />
          <input v-model="newEmployee.email" placeholder="Email" type="email" required />
          <input v-model="newEmployee.title" placeholder="Job Title" required />
          <select v-model="newEmployee.department" required>
            <option value="">Select Department</option>
            <option value="Engineering">Engineering</option>
            <option value="Sales">Sales</option>
            <option value="Marketing">Marketing</option>
            <option value="HR">HR</option>
            <option value="Finance">Finance</option>
          </select>
          <div class="modal-actions">
            <button type="button" @click="showAddModal = false" class="btn-secondary">Cancel</button>
            <button type="submit" class="btn-primary">Add Employee</button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, onMounted } from 'vue'
import axios from 'axios'

export default {
  name: 'Employees',
  setup() {
    const employees = ref([])
    const searchTerm = ref('')
    const departmentFilter = ref('')
    const showAddModal = ref(false)
    const newEmployee = ref({
      name: '',
      email: '',
      title: '',
      department: ''
    })

    const filteredEmployees = computed(() => {
      return employees.value.filter(employee => {
        const matchesSearch = employee.name.toLowerCase().includes(searchTerm.value.toLowerCase()) ||
                            employee.email.toLowerCase().includes(searchTerm.value.toLowerCase())
        const matchesDepartment = !departmentFilter.value || employee.department === departmentFilter.value
        return matchesSearch && matchesDepartment
      })
    })

    const loadEmployees = async () => {
      try {
        const bffUrl = process.env.VUE_APP_BFF_URL || 'http://localhost:8100'
        const response = await axios.get(`${bffUrl}/bff/employers/employees`)
        employees.value = response.data.data.employees || []
      } catch (error) {
        console.error('Failed to load employees:', error)
        // Mock data for demo
        employees.value = [
          { id: 1, name: 'John Doe', email: 'john@company.com', title: 'Software Engineer', department: 'Engineering' },
          { id: 2, name: 'Jane Smith', email: 'jane@company.com', title: 'Product Manager', department: 'Engineering' },
          { id: 3, name: 'Mike Johnson', email: 'mike@company.com', title: 'Sales Director', department: 'Sales' },
          { id: 4, name: 'Sarah Wilson', email: 'sarah@company.com', title: 'Marketing Manager', department: 'Marketing' },
          { id: 5, name: 'David Brown', email: 'david@company.com', title: 'HR Specialist', department: 'HR' }
        ]
      }
    }

    const addEmployee = () => {
      const employee = {
        id: Date.now(),
        ...newEmployee.value
      }
      employees.value.push(employee)
      newEmployee.value = { name: '', email: '', title: '', department: '' }
      showAddModal.value = false
    }

    const viewEmployee = (employee) => {
      alert(`Viewing ${employee.name}\nTitle: ${employee.title}\nDepartment: ${employee.department}`)
    }

    const editEmployee = (employee) => {
      alert(`Edit functionality for ${employee.name} would be implemented here`)
    }

    onMounted(loadEmployees)

    return {
      employees,
      searchTerm,
      departmentFilter,
      showAddModal,
      newEmployee,
      filteredEmployees,
      addEmployee,
      viewEmployee,
      editEmployee
    }
  }
}
</script>

<style scoped>
.employees {
  padding: 2rem;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 2rem;
}

.header h1 {
  color: #1f2937;
  margin: 0;
}

.filters {
  display: flex;
  gap: 1rem;
  margin-bottom: 2rem;
}

.search-input, .filter-select {
  padding: 0.5rem;
  border: 1px solid #d1d5db;
  border-radius: 4px;
  font-size: 1rem;
}

.search-input {
  flex: 1;
  max-width: 300px;
}

.employee-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 1.5rem;
}

.employee-card {
  background: white;
  border-radius: 8px;
  padding: 1.5rem;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
  border: 1px solid #e5e7eb;
}

.employee-info h3 {
  color: #1f2937;
  margin: 0 0 0.5rem 0;
}

.employee-info .title {
  color: #3b82f6;
  font-weight: 500;
  margin: 0 0 0.25rem 0;
}

.employee-info .department {
  color: #6b7280;
  font-size: 0.9rem;
  margin: 0 0 0.5rem 0;
}

.employee-info .email {
  color: #6b7280;
  font-size: 0.9rem;
  margin: 0;
}

.employee-actions {
  display: flex;
  gap: 0.5rem;
  margin-top: 1rem;
}

.btn-primary, .btn-secondary {
  padding: 0.5rem 1rem;
  border: none;
  border-radius: 4px;
  font-size: 0.9rem;
  cursor: pointer;
  transition: background-color 0.2s;
}

.btn-primary {
  background: #3b82f6;
  color: white;
}

.btn-primary:hover {
  background: #2563eb;
}

.btn-secondary {
  background: #f3f4f6;
  color: #374151;
}

.btn-secondary:hover {
  background: #e5e7eb;
}

.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal {
  background: white;
  border-radius: 8px;
  padding: 2rem;
  width: 100%;
  max-width: 400px;
}

.modal h2 {
  margin: 0 0 1.5rem 0;
  color: #1f2937;
}

.modal form {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.modal input, .modal select {
  padding: 0.75rem;
  border: 1px solid #d1d5db;
  border-radius: 4px;
  font-size: 1rem;
}

.modal-actions {
  display: flex;
  gap: 1rem;
  justify-content: flex-end;
  margin-top: 1rem;
}
</style>