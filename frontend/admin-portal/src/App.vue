<template>
  <div id="app">
    <nav class="navbar">
      <div class="nav-brand">
        <h2>Admin Portal</h2>
        <span class="subtitle">REST BFF Demo - HR Dashboard</span>
      </div>
      <div class="nav-links">
        <router-link to="/dashboard" class="nav-link">Dashboard</router-link>
        <router-link to="/analytics" class="nav-link">Analytics</router-link>
        <router-link to="/employees" class="nav-link">Employees</router-link>
      </div>
    </nav>

    <main class="main-content">
      <router-view/>
    </main>

    <footer class="demo-footer">
      <p>🚀 Admin portal showing how the <strong>same BFF</strong> serves different client needs efficiently</p>
    </footer>
  </div>
</template>

<script>
export default {
  name: 'App'
}
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

#app {
  font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
  color: #2c3e50;
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.navbar {
  background: linear-gradient(135deg, #ff7b7b 0%, #667eea 100%);
  color: white;
  padding: 1rem 2rem;
  display: flex;
  justify-content: space-between;
  align-items: center;
  box-shadow: 0 2px 10px rgba(0,0,0,0.1);
}

.nav-brand h2 {
  margin: 0;
  font-weight: 600;
}

.nav-brand .subtitle {
  font-size: 0.9rem;
  opacity: 0.8;
}

.nav-links {
  display: flex;
  gap: 2rem;
}

.nav-link {
  color: white;
  text-decoration: none;
  padding: 0.5rem 1rem;
  border-radius: 6px;
  transition: background-color 0.3s;
}

.nav-link:hover {
  background-color: rgba(255,255,255,0.2);
}

.nav-link.router-link-active {
  background-color: rgba(255,255,255,0.3);
  font-weight: 500;
}

.main-content {
  flex: 1;
  padding: 2rem;
  background-color: #f8f9fa;
}

.demo-footer {
  background-color: #2c3e50;
  color: white;
  text-align: center;
  padding: 1rem;
  margin-top: auto;
}

.demo-footer p {
  margin: 0;
}

.card {
  background: white;
  border-radius: 8px;
  padding: 1.5rem;
  margin-bottom: 1.5rem;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  border-left: 4px solid #ff7b7b;
}

.card h3 {
  margin-bottom: 1rem;
  color: #2c3e50;
}

.loading {
  text-align: center;
  padding: 3rem;
  color: #666;
}

.error {
  background-color: #fee;
  border: 1px solid #fcc;
  color: #c33;
  padding: 1rem;
  border-radius: 4px;
  margin-bottom: 1rem;
}

.success {
  background-color: #efe;
  border: 1px solid #cfc;
  color: #3c3;
  padding: 1rem;
  border-radius: 4px;
  margin-bottom: 1rem;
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
  background-color: #ff7b7b;
  color: white;
}

.btn-primary:hover:not(:disabled) {
  background-color: #ff5757;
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
</style>