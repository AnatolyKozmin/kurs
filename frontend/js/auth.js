// Auth state management
let currentUser = null;

// Initialize auth state from localStorage
function initAuth() {
  const userData = localStorage.getItem('user');
  if (userData) {
    try {
      currentUser = JSON.parse(userData);
      updateUI();
    } catch (e) {
      localStorage.removeItem('user');
      localStorage.removeItem('token');
    }
  }
}

// Update UI based on auth state
function updateUI() {
  const headerActions = document.getElementById('headerActions');
  const mainNav = document.getElementById('mainNav');
  
  if (currentUser) {
    headerActions.innerHTML = `
      <div class="user-menu">
        <div class="user-info">
          <div class="user-name">${currentUser.full_name}</div>
          <div class="user-role">${getRoleName(currentUser.role)}</div>
        </div>
        <button class="btn btn-ghost" onclick="handleLogout()">Выйти</button>
      </div>
    `;
    
    // Add extra nav items for authenticated users
    let extraNav = `
      <a href="#" onclick="router.navigate('/requests'); return false;" class="nav-link">Мои заявки</a>
      <a href="#" onclick="router.navigate('/favorites'); return false;" class="nav-link">Избранное</a>
    `;
    
    if (currentUser.role === 'admin' || currentUser.role === 'archivist') {
      extraNav += `<a href="#" onclick="router.navigate('/admin'); return false;" class="nav-link">Управление</a>`;
    }
    
    // Check if extra nav already added
    if (!mainNav.querySelector('.nav-extra')) {
      const extraContainer = document.createElement('span');
      extraContainer.className = 'nav-extra';
      extraContainer.innerHTML = extraNav;
      mainNav.appendChild(extraContainer);
    }
  } else {
    headerActions.innerHTML = `
      <button class="btn btn-outline" onclick="openModal('loginModal')">Войти</button>
      <button class="btn btn-primary" onclick="openModal('registerModal')">Регистрация</button>
    `;
    
    // Remove extra nav items
    const extraNav = mainNav.querySelector('.nav-extra');
    if (extraNav) {
      extraNav.remove();
    }
  }
}

function getRoleName(role) {
  const roles = {
    'admin': 'Администратор',
    'archivist': 'Архивист',
    'researcher': 'Исследователь'
  };
  return roles[role] || role;
}

// Handle login
async function handleLogin(event) {
  event.preventDefault();
  
  const email = document.getElementById('loginEmail').value;
  const password = document.getElementById('loginPassword').value;
  
  try {
    const response = await api.login(email, password);
    localStorage.setItem('token', response.access_token);
    
    // Get user info
    const user = await api.getMe();
    localStorage.setItem('user', JSON.stringify(user));
    currentUser = user;
    
    closeModal('loginModal');
    updateUI();
    showToast('Вы успешно вошли в систему', 'success');
    
    // Refresh current page
    router.navigate(window.location.hash.slice(1) || '/');
  } catch (error) {
    showToast(error.message, 'error');
  }
}

// Handle register
async function handleRegister(event) {
  event.preventDefault();
  
  const fullName = document.getElementById('registerName').value;
  const email = document.getElementById('registerEmail').value;
  const password = document.getElementById('registerPassword').value;
  
  try {
    await api.register(email, password, fullName);
    
    // Auto login after registration
    const response = await api.login(email, password);
    localStorage.setItem('token', response.access_token);
    
    const user = await api.getMe();
    localStorage.setItem('user', JSON.stringify(user));
    currentUser = user;
    
    closeModal('registerModal');
    updateUI();
    showToast('Регистрация успешна!', 'success');
    
    router.navigate('/');
  } catch (error) {
    showToast(error.message, 'error');
  }
}

// Handle logout
function handleLogout() {
  localStorage.removeItem('token');
  localStorage.removeItem('user');
  currentUser = null;
  updateUI();
  showToast('Вы вышли из системы', 'success');
  router.navigate('/');
}

// Check if user is authenticated
function isAuthenticated() {
  return !!currentUser;
}

// Check if user has role
function hasRole(roles) {
  if (!currentUser) return false;
  if (typeof roles === 'string') roles = [roles];
  return roles.includes(currentUser.role);
}

// Get current user
function getCurrentUser() {
  return currentUser;
}

// Export to window
window.initAuth = initAuth;
window.handleLogin = handleLogin;
window.handleRegister = handleRegister;
window.handleLogout = handleLogout;
window.isAuthenticated = isAuthenticated;
window.hasRole = hasRole;
window.getCurrentUser = getCurrentUser;
window.updateUI = updateUI;
