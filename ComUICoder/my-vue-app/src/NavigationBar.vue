<template>
  <nav class="navigation-bar" :class="themeClass">
    <div class="nav-links">
      <a href="#" class="nav-link">
        <span>Products</span>
        <i class="fas fa-chevron-down"></i>
      </a>
      <a href="#" class="nav-link">
        <span>Resources</span>
        <i class="fas fa-chevron-down"></i>
      </a>
    </div>
    <div class="nav-actions">
      <button class="btn btn-login">Log In</button>
      <button class="btn btn-signup">Sign Up</button>
    </div>
  </nav>
</template>

<script>
export default {
  name: "NavigationBar",
  props: {
    theme: {
      type: String,
      default: 'dark',
      validator: (value) => ['dark', 'grey'].includes(value)
    }
  },
  computed: {
    themeClass() {
      return `theme-${this.theme}`;
    }
  }
};
</script>

<style scoped>
@import url('https://cdnjs.cloudflare.com/ajax/libs/font-awesome/5.15.3/css/all.min.css');

.navigation-bar {
  display: grid;
  grid-template-columns: auto auto;
  justify-content: flex-end;
  align-items: center;
  gap: 32px;
  padding: 12px 24px;
  font-family: system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, 'Open Sans', 'Helvetica Neue', sans-serif;
  width: 100%;
  box-sizing: border-box;
}

.nav-links {
  display: grid;
  grid-auto-flow: column;
  gap: 32px;
}

.nav-actions {
  display: grid;
  grid-auto-flow: column;
  gap: 16px;
}

.nav-link {
  color: #ffffff;
  text-decoration: none;
  font-size: 16px;
  font-weight: 500;
  display: grid;
  grid-auto-flow: column;
  align-items: center;
  gap: 8px;
}

.nav-link .fa-chevron-down {
  font-size: 12px;
}

.btn {
  border: none;
  padding: 10px 24px;
  border-radius: 8px;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
  white-space: nowrap;
}

.btn-login {
  color: #ffffff;
  border: 1px solid #ffffff;
}

.btn-signup {
  background-color: #0d6efd;
  color: #ffffff;
  border: 1px solid #0d6efd;
}

/* Theme-specific styles */
.theme-dark {
  background-color: #0a0a23;
}

.theme-dark .btn-login {
  background-color: #0a0a23;
}

.theme-grey {
  background-color: #4d4d4d;
}

.theme-grey .btn-login {
  background-color: #3d3d3d;
}
</style>