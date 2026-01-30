// Simple hash-based router
class Router {
  constructor() {
    this.routes = {};
    this.currentRoute = null;
    
    window.addEventListener('hashchange', () => this.handleRoute());
    window.addEventListener('load', () => this.handleRoute());
  }
  
  addRoute(path, handler) {
    this.routes[path] = handler;
  }
  
  navigate(path) {
    window.location.hash = path;
  }
  
  handleRoute() {
    const hash = window.location.hash.slice(1) || '/';
    const [path, queryString] = hash.split('?');
    const params = new URLSearchParams(queryString || '');
    
    // Find matching route
    let handler = this.routes[path];
    let routeParams = {};
    
    if (!handler) {
      // Try to match parameterized routes
      for (const route of Object.keys(this.routes)) {
        const match = this.matchRoute(route, path);
        if (match) {
          handler = this.routes[route];
          routeParams = match;
          break;
        }
      }
    }
    
    if (handler) {
      this.currentRoute = path;
      this.updateNavLinks(path);
      handler({ params: routeParams, query: Object.fromEntries(params) });
    } else {
      // 404
      document.getElementById('mainContent').innerHTML = `
        <div class="empty-state">
          <div class="empty-state-icon">🔍</div>
          <h3>Страница не найдена</h3>
          <p>Запрашиваемая страница не существует</p>
          <button class="btn btn-primary" onclick="router.navigate('/')">На главную</button>
        </div>
      `;
    }
  }
  
  matchRoute(route, path) {
    const routeParts = route.split('/');
    const pathParts = path.split('/');
    
    if (routeParts.length !== pathParts.length) return null;
    
    const params = {};
    for (let i = 0; i < routeParts.length; i++) {
      if (routeParts[i].startsWith(':')) {
        params[routeParts[i].slice(1)] = pathParts[i];
      } else if (routeParts[i] !== pathParts[i]) {
        return null;
      }
    }
    
    return params;
  }
  
  updateNavLinks(currentPath) {
    document.querySelectorAll('.nav-link').forEach(link => {
      const href = link.getAttribute('onclick');
      if (href) {
        const match = href.match(/navigate\('([^']+)'\)/);
        if (match) {
          if (match[1] === currentPath || (match[1] === '/' && currentPath === '/')) {
            link.classList.add('active');
          } else {
            link.classList.remove('active');
          }
        }
      }
    });
  }
}

window.router = new Router();
