// API Configuration
const API_BASE = '/api';

// Get auth token from localStorage
function getToken() {
  return localStorage.getItem('token');
}

// Make API request
async function apiRequest(endpoint, options = {}) {
  const token = getToken();
  
  const headers = {
    'Content-Type': 'application/json',
    ...options.headers
  };
  
  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }
  
  const response = await fetch(`${API_BASE}${endpoint}`, {
    ...options,
    headers
  });
  
  if (response.status === 401) {
    // Token expired or invalid
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    window.location.reload();
  }
  
  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Произошла ошибка' }));
    throw new Error(error.detail || 'Произошла ошибка');
  }
  
  if (response.status === 204) {
    return null;
  }
  
  return response.json();
}

// API Methods
window.api = {
  // Auth
  login: (email, password) => apiRequest('/auth/login', {
    method: 'POST',
    body: JSON.stringify({ email, password })
  }),
  
  register: (email, password, fullName) => apiRequest('/auth/register', {
    method: 'POST',
    body: JSON.stringify({ email, password, full_name: fullName })
  }),
  
  getMe: () => apiRequest('/auth/me'),
  
  // Funds
  getFunds: (skip = 0, limit = 100) => apiRequest(`/funds?skip=${skip}&limit=${limit}`),
  getFund: (id) => apiRequest(`/funds/${id}`),
  createFund: (data) => apiRequest('/funds', { method: 'POST', body: JSON.stringify(data) }),
  updateFund: (id, data) => apiRequest(`/funds/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  deleteFund: (id) => apiRequest(`/funds/${id}`, { method: 'DELETE' }),
  
  // Inventories
  getInventories: (fundId = null, skip = 0, limit = 100) => {
    let url = `/inventories?skip=${skip}&limit=${limit}`;
    if (fundId) url += `&fund_id=${fundId}`;
    return apiRequest(url);
  },
  getInventory: (id) => apiRequest(`/inventories/${id}`),
  createInventory: (data) => apiRequest('/inventories', { method: 'POST', body: JSON.stringify(data) }),
  
  // Cases
  getCases: (inventoryId = null, skip = 0, limit = 100) => {
    let url = `/cases?skip=${skip}&limit=${limit}`;
    if (inventoryId) url += `&inventory_id=${inventoryId}`;
    return apiRequest(url);
  },
  getCase: (id) => apiRequest(`/cases/${id}`),
  createCase: (data) => apiRequest('/cases', { method: 'POST', body: JSON.stringify(data) }),
  
  // Documents
  getDocuments: (caseId = null, type = null, skip = 0, limit = 100) => {
    let url = `/documents?skip=${skip}&limit=${limit}`;
    if (caseId) url += `&case_id=${caseId}`;
    if (type) url += `&document_type=${type}`;
    return apiRequest(url);
  },
  getDocument: (id) => apiRequest(`/documents/${id}`),
  searchDocuments: (params) => {
    const searchParams = new URLSearchParams();
    if (params.q) searchParams.append('q', params.q);
    if (params.document_type) searchParams.append('document_type', params.document_type);
    if (params.fund_id) searchParams.append('fund_id', params.fund_id);
    if (params.year_from) searchParams.append('year_from', params.year_from);
    if (params.year_to) searchParams.append('year_to', params.year_to);
    return apiRequest(`/documents/search?${searchParams.toString()}`);
  },
  createDocument: (data) => apiRequest('/documents', { method: 'POST', body: JSON.stringify(data) }),
  
  // Requests
  getRequests: (status = null) => {
    let url = '/requests';
    if (status) url += `?status=${status}`;
    return apiRequest(url);
  },
  getRequest: (id) => apiRequest(`/requests/${id}`),
  createRequest: (data) => apiRequest('/requests', { method: 'POST', body: JSON.stringify(data) }),
  updateRequest: (id, data) => apiRequest(`/requests/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  
  // Favorites
  getFavorites: () => apiRequest('/favorites'),
  addFavorite: (documentId) => apiRequest('/favorites', { 
    method: 'POST', 
    body: JSON.stringify({ document_id: documentId }) 
  }),
  removeFavorite: (documentId) => apiRequest(`/favorites/${documentId}`, { method: 'DELETE' }),
  
  // Admin
  getUsers: () => apiRequest('/admin/users'),
  updateUser: (id, data) => apiRequest(`/admin/users/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  getStatistics: () => apiRequest('/admin/statistics')
};

export default window.api;
