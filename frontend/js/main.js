// Initialize app
document.addEventListener('DOMContentLoaded', () => {
  // Initialize auth
  initAuth();
  
  // Setup routes
  router.addRoute('/', pages.home);
  router.addRoute('/catalog', pages.catalog);
  router.addRoute('/fund/:id', pages.fund);
  router.addRoute('/inventory/:id', pages.inventory);
  router.addRoute('/case/:id', pages.case);
  router.addRoute('/document/:id', pages.document);
  router.addRoute('/search', pages.search);
  router.addRoute('/requests', pages.requests);
  router.addRoute('/favorites', pages.favorites);
  router.addRoute('/admin', pages.admin);
});

// Modal functions
window.openModal = function(modalId) {
  const modal = document.getElementById(modalId);
  if (modal) {
    modal.classList.add('active');
    document.body.style.overflow = 'hidden';
  }
};

window.closeModal = function(modalId) {
  const modal = document.getElementById(modalId);
  if (modal) {
    modal.classList.remove('active');
    document.body.style.overflow = '';
  }
};

// Close modal on Escape key
document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape') {
    document.querySelectorAll('.modal.active').forEach(modal => {
      modal.classList.remove('active');
    });
    document.body.style.overflow = '';
  }
});

// Toast notification
window.showToast = function(message, type = 'success') {
  const toast = document.getElementById('toast');
  toast.textContent = message;
  toast.className = `toast ${type} show`;
  
  setTimeout(() => {
    toast.classList.remove('show');
  }, 3000);
};
