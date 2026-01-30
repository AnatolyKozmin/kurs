// Document type translations
const documentTypes = {
  'decree': 'Указ',
  'letter': 'Письмо',
  'photo': 'Фотография',
  'map': 'Карта',
  'report': 'Отчёт',
  'contract': 'Договор',
  'other': 'Другое'
};

const requestStatuses = {
  'pending': 'На рассмотрении',
  'approved': 'Одобрено',
  'rejected': 'Отклонено',
  'completed': 'Завершено'
};

// Format date
function formatDate(dateStr) {
  if (!dateStr) return '—';
  const date = new Date(dateStr);
  return date.toLocaleDateString('ru-RU');
}

// Home page
async function renderHomePage() {
  const content = document.getElementById('mainContent');
  content.innerHTML = '<div class="loading"><div class="spinner"></div></div>';
  
  try {
    const funds = await api.getFunds(0, 6);
    
    content.innerHTML = `
      <section class="hero">
        <div class="hero-content">
          <h1>Национальный архив</h1>
          <p>Откройте для себя историю через архивные документы. Исследуйте фонды, описи и документы национального значения.</p>
          <div class="hero-actions">
            <button class="btn btn-primary" onclick="router.navigate('/catalog')">Открыть каталог</button>
            <button class="btn btn-outline" onclick="router.navigate('/search')">Поиск документов</button>
          </div>
        </div>
      </section>
      
      <section class="section">
        <div class="section-header">
          <h2 class="section-title">Фонды архива</h2>
          <a href="#" onclick="router.navigate('/catalog'); return false;" class="btn btn-ghost">Все фонды →</a>
        </div>
        <div class="cards-grid">
          ${funds.map(fund => `
            <div class="card" onclick="router.navigate('/fund/${fund.id}')">
              <div class="card-header">
                <span class="card-number">Фонд ${fund.number}</span>
              </div>
              <h3 class="card-title">${fund.name}</h3>
              <p class="card-description">${fund.description || 'Нет описания'}</p>
              <div class="card-meta">
                <span class="card-meta-item">📁 ${fund.inventories_count || 0} описей</span>
                ${fund.start_year ? `<span class="card-meta-item">📅 ${fund.start_year}${fund.end_year ? ` - ${fund.end_year}` : ''}</span>` : ''}
              </div>
            </div>
          `).join('')}
        </div>
      </section>
    `;
  } catch (error) {
    content.innerHTML = `
      <section class="hero">
        <div class="hero-content">
          <h1>Национальный архив</h1>
          <p>Информационно-справочная система</p>
          <div class="hero-actions">
            <button class="btn btn-primary" onclick="router.navigate('/catalog')">Открыть каталог</button>
          </div>
        </div>
      </section>
      <div class="empty-state">
        <p>Не удалось загрузить данные. Убедитесь, что сервер запущен.</p>
      </div>
    `;
  }
}

// Catalog page
async function renderCatalogPage() {
  const content = document.getElementById('mainContent');
  content.innerHTML = '<div class="loading"><div class="spinner"></div></div>';
  
  try {
    const funds = await api.getFunds();
    
    content.innerHTML = `
      <div class="breadcrumb">
        <a href="#" onclick="router.navigate('/'); return false;">Главная</a>
        <span class="breadcrumb-separator">›</span>
        <span>Каталог фондов</span>
      </div>
      
      <div class="section-header">
        <h1 class="section-title">Каталог фондов</h1>
        ${hasRole(['admin', 'archivist']) ? `
          <button class="btn btn-primary" onclick="openCreateFundModal()">+ Добавить фонд</button>
        ` : ''}
      </div>
      
      <div class="cards-grid">
        ${funds.length > 0 ? funds.map(fund => `
          <div class="card" onclick="router.navigate('/fund/${fund.id}')">
            <div class="card-header">
              <span class="card-number">Фонд ${fund.number}</span>
            </div>
            <h3 class="card-title">${fund.name}</h3>
            <p class="card-description">${fund.description || 'Нет описания'}</p>
            <div class="card-meta">
              <span class="card-meta-item">📁 ${fund.inventories_count || 0} описей</span>
              ${fund.start_year ? `<span class="card-meta-item">📅 ${fund.start_year}${fund.end_year ? ` - ${fund.end_year}` : ''}</span>` : ''}
            </div>
          </div>
        `).join('') : `
          <div class="empty-state" style="grid-column: 1/-1;">
            <div class="empty-state-icon">📚</div>
            <h3>Фонды не найдены</h3>
            <p>В архиве пока нет фондов</p>
          </div>
        `}
      </div>
    `;
  } catch (error) {
    content.innerHTML = `<div class="empty-state"><p>Ошибка загрузки: ${error.message}</p></div>`;
  }
}

// Fund detail page
async function renderFundPage({ params }) {
  const content = document.getElementById('mainContent');
  content.innerHTML = '<div class="loading"><div class="spinner"></div></div>';
  
  try {
    const fund = await api.getFund(params.id);
    const inventories = await api.getInventories(params.id);
    
    content.innerHTML = `
      <div class="breadcrumb">
        <a href="#" onclick="router.navigate('/'); return false;">Главная</a>
        <span class="breadcrumb-separator">›</span>
        <a href="#" onclick="router.navigate('/catalog'); return false;">Каталог</a>
        <span class="breadcrumb-separator">›</span>
        <span>Фонд ${fund.number}</span>
      </div>
      
      <div class="detail-header">
        <h1 class="detail-title">${fund.name}</h1>
        <div class="detail-meta">
          <span>Фонд № ${fund.number}</span>
          ${fund.start_year ? `<span>${fund.start_year}${fund.end_year ? ` — ${fund.end_year}` : ''} гг.</span>` : ''}
        </div>
      </div>
      
      <div class="detail-content">
        <div class="detail-main">
          <h3>Описание</h3>
          <p>${fund.description || 'Описание отсутствует'}</p>
          
          <h3 style="margin-top: 2rem;">Описи фонда</h3>
          <div class="cards-grid" style="margin-top: 1rem;">
            ${inventories.length > 0 ? inventories.map(inv => `
              <div class="card" onclick="router.navigate('/inventory/${inv.id}')">
                <div class="card-header">
                  <span class="card-number">Опись ${inv.number}</span>
                </div>
                <h3 class="card-title">${inv.name}</h3>
                <p class="card-description">${inv.description || 'Нет описания'}</p>
                <div class="card-meta">
                  <span class="card-meta-item">📄 ${inv.cases_count || 0} дел</span>
                </div>
              </div>
            `).join('') : `
              <div class="empty-state" style="grid-column: 1/-1;">
                <p>Описи не найдены</p>
              </div>
            `}
          </div>
        </div>
        
        <div class="detail-sidebar">
          <div class="info-block">
            <h4>Номер фонда</h4>
            <p>${fund.number}</p>
          </div>
          ${fund.start_year ? `
            <div class="info-block">
              <h4>Хронологические рамки</h4>
              <p>${fund.start_year}${fund.end_year ? ` — ${fund.end_year}` : ''} гг.</p>
            </div>
          ` : ''}
          <div class="info-block">
            <h4>Количество описей</h4>
            <p>${inventories.length}</p>
          </div>
        </div>
      </div>
    `;
  } catch (error) {
    content.innerHTML = `<div class="empty-state"><p>Ошибка загрузки: ${error.message}</p></div>`;
  }
}

// Inventory detail page
async function renderInventoryPage({ params }) {
  const content = document.getElementById('mainContent');
  content.innerHTML = '<div class="loading"><div class="spinner"></div></div>';
  
  try {
    const inventory = await api.getInventory(params.id);
    const cases = await api.getCases(params.id);
    
    content.innerHTML = `
      <div class="breadcrumb">
        <a href="#" onclick="router.navigate('/'); return false;">Главная</a>
        <span class="breadcrumb-separator">›</span>
        <a href="#" onclick="router.navigate('/catalog'); return false;">Каталог</a>
        <span class="breadcrumb-separator">›</span>
        <a href="#" onclick="router.navigate('/fund/${inventory.fund_id}'); return false;">Фонд</a>
        <span class="breadcrumb-separator">›</span>
        <span>Опись ${inventory.number}</span>
      </div>
      
      <div class="detail-header">
        <h1 class="detail-title">${inventory.name}</h1>
        <div class="detail-meta">
          <span>Опись № ${inventory.number}</span>
        </div>
      </div>
      
      <div class="detail-content">
        <div class="detail-main">
          <h3>Описание</h3>
          <p>${inventory.description || 'Описание отсутствует'}</p>
          
          <h3 style="margin-top: 2rem;">Дела</h3>
          <div class="cards-grid" style="margin-top: 1rem;">
            ${cases.length > 0 ? cases.map(c => `
              <div class="card" onclick="router.navigate('/case/${c.id}')">
                <div class="card-header">
                  <span class="card-number">Дело ${c.number}</span>
                </div>
                <h3 class="card-title">${c.title}</h3>
                <p class="card-description">${c.description || 'Нет описания'}</p>
                <div class="card-meta">
                  <span class="card-meta-item">📄 ${c.documents_count || 0} документов</span>
                  ${c.pages_count ? `<span class="card-meta-item">📑 ${c.pages_count} л.</span>` : ''}
                </div>
              </div>
            `).join('') : `
              <div class="empty-state" style="grid-column: 1/-1;">
                <p>Дела не найдены</p>
              </div>
            `}
          </div>
        </div>
        
        <div class="detail-sidebar">
          <div class="info-block">
            <h4>Номер описи</h4>
            <p>${inventory.number}</p>
          </div>
          <div class="info-block">
            <h4>Количество дел</h4>
            <p>${cases.length}</p>
          </div>
        </div>
      </div>
    `;
  } catch (error) {
    content.innerHTML = `<div class="empty-state"><p>Ошибка загрузки: ${error.message}</p></div>`;
  }
}

// Case detail page
async function renderCasePage({ params }) {
  const content = document.getElementById('mainContent');
  content.innerHTML = '<div class="loading"><div class="spinner"></div></div>';
  
  try {
    const caseData = await api.getCase(params.id);
    const documents = await api.getDocuments(params.id);
    
    content.innerHTML = `
      <div class="breadcrumb">
        <a href="#" onclick="router.navigate('/'); return false;">Главная</a>
        <span class="breadcrumb-separator">›</span>
        <a href="#" onclick="router.navigate('/catalog'); return false;">Каталог</a>
        <span class="breadcrumb-separator">›</span>
        <a href="#" onclick="router.navigate('/inventory/${caseData.inventory_id}'); return false;">Опись</a>
        <span class="breadcrumb-separator">›</span>
        <span>Дело ${caseData.number}</span>
      </div>
      
      <div class="detail-header">
        <h1 class="detail-title">${caseData.title}</h1>
        <div class="detail-meta">
          <span>Дело № ${caseData.number}</span>
          ${caseData.start_date ? `<span>${formatDate(caseData.start_date)}${caseData.end_date ? ` — ${formatDate(caseData.end_date)}` : ''}</span>` : ''}
        </div>
      </div>
      
      <div class="detail-content">
        <div class="detail-main">
          <h3>Описание</h3>
          <p>${caseData.description || 'Описание отсутствует'}</p>
          
          <h3 style="margin-top: 2rem;">Документы</h3>
          <div class="cards-grid" style="margin-top: 1rem;">
            ${documents.length > 0 ? documents.map(doc => `
              <div class="document-card">
                <span class="document-type">${documentTypes[doc.document_type] || doc.document_type}</span>
                <h3 class="document-title">${doc.title}</h3>
                <p class="document-description">${doc.description || 'Нет описания'}</p>
                <div class="card-meta">
                  ${doc.document_date ? `<span class="card-meta-item">📅 ${formatDate(doc.document_date)}</span>` : ''}
                  ${doc.is_digitized ? `<span class="badge badge-success">Оцифрован</span>` : ''}
                </div>
                <div class="document-actions" style="margin-top: 1rem;">
                  <button class="btn btn-sm btn-outline" onclick="router.navigate('/document/${doc.id}')">Подробнее</button>
                  ${isAuthenticated() ? `
                    <button class="btn btn-sm btn-primary" onclick="openRequestModal(${doc.id}); event.stopPropagation();">Заказать</button>
                  ` : ''}
                </div>
              </div>
            `).join('') : `
              <div class="empty-state" style="grid-column: 1/-1;">
                <p>Документы не найдены</p>
              </div>
            `}
          </div>
        </div>
        
        <div class="detail-sidebar">
          <div class="info-block">
            <h4>Номер дела</h4>
            <p>${caseData.number}</p>
          </div>
          ${caseData.pages_count ? `
            <div class="info-block">
              <h4>Количество листов</h4>
              <p>${caseData.pages_count}</p>
            </div>
          ` : ''}
          <div class="info-block">
            <h4>Количество документов</h4>
            <p>${documents.length}</p>
          </div>
        </div>
      </div>
    `;
  } catch (error) {
    content.innerHTML = `<div class="empty-state"><p>Ошибка загрузки: ${error.message}</p></div>`;
  }
}

// Document detail page
async function renderDocumentPage({ params }) {
  const content = document.getElementById('mainContent');
  content.innerHTML = '<div class="loading"><div class="spinner"></div></div>';
  
  try {
    const doc = await api.getDocument(params.id);
    
    content.innerHTML = `
      <div class="breadcrumb">
        <a href="#" onclick="router.navigate('/'); return false;">Главная</a>
        <span class="breadcrumb-separator">›</span>
        <a href="#" onclick="router.navigate('/catalog'); return false;">Каталог</a>
        <span class="breadcrumb-separator">›</span>
        <a href="#" onclick="router.navigate('/case/${doc.case_id}'); return false;">Дело</a>
        <span class="breadcrumb-separator">›</span>
        <span>Документ</span>
      </div>
      
      <div class="detail-header">
        <span class="document-type" style="margin-bottom: 1rem;">${documentTypes[doc.document_type] || doc.document_type}</span>
        <h1 class="detail-title">${doc.title}</h1>
        <div class="detail-meta">
          ${doc.fund_number ? `<span>Ф. ${doc.fund_number}</span>` : ''}
          ${doc.inventory_number ? `<span>Оп. ${doc.inventory_number}</span>` : ''}
          ${doc.case_number ? `<span>Д. ${doc.case_number}</span>` : ''}
          ${doc.document_date ? `<span>${formatDate(doc.document_date)}</span>` : ''}
        </div>
      </div>
      
      <div class="detail-content">
        <div class="detail-main">
          <h3>Описание</h3>
          <p>${doc.description || 'Описание отсутствует'}</p>
          
          ${isAuthenticated() ? `
            <div style="margin-top: 2rem; display: flex; gap: 1rem;">
              <button class="btn btn-primary" onclick="openRequestModal(${doc.id})">Заказать для просмотра</button>
              <button class="btn btn-outline" onclick="toggleFavorite(${doc.id})">В избранное</button>
            </div>
          ` : `
            <p style="margin-top: 2rem; color: var(--color-text-muted);">
              <a href="#" onclick="openModal('loginModal'); return false;">Войдите</a>, чтобы заказать документ для просмотра
            </p>
          `}
        </div>
        
        <div class="detail-sidebar">
          <div class="info-block">
            <h4>Тип документа</h4>
            <p>${documentTypes[doc.document_type] || doc.document_type}</p>
          </div>
          ${doc.document_date ? `
            <div class="info-block">
              <h4>Дата документа</h4>
              <p>${formatDate(doc.document_date)}</p>
            </div>
          ` : ''}
          ${doc.page_numbers ? `
            <div class="info-block">
              <h4>Листы</h4>
              <p>${doc.page_numbers}</p>
            </div>
          ` : ''}
          ${doc.location ? `
            <div class="info-block">
              <h4>Местоположение</h4>
              <p>${doc.location}</p>
            </div>
          ` : ''}
          <div class="info-block">
            <h4>Оцифрован</h4>
            <p>${doc.is_digitized ? 'Да' : 'Нет'}</p>
          </div>
        </div>
      </div>
    `;
  } catch (error) {
    content.innerHTML = `<div class="empty-state"><p>Ошибка загрузки: ${error.message}</p></div>`;
  }
}

// Search page
async function renderSearchPage({ query }) {
  const content = document.getElementById('mainContent');
  
  let funds = [];
  try {
    funds = await api.getFunds();
  } catch (e) {
    // Ignore
  }
  
  const searchHTML = `
    <div class="breadcrumb">
      <a href="#" onclick="router.navigate('/'); return false;">Главная</a>
      <span class="breadcrumb-separator">›</span>
      <span>Поиск документов</span>
    </div>
    
    <h1 class="section-title" style="margin-bottom: 1.5rem;">Поиск документов</h1>
    
    <div class="search-section">
      <form class="search-form" onsubmit="performSearch(event)">
        <div class="search-input-wrapper">
          <input type="text" class="search-input" id="searchQuery" placeholder="Введите название или ключевые слова..." value="${query.q || ''}">
        </div>
        <button type="submit" class="btn btn-primary">Найти</button>
      </form>
      
      <div class="search-filters">
        <div class="filter-group">
          <label class="filter-label">Тип документа</label>
          <select class="filter-select" id="filterType">
            <option value="">Все типы</option>
            ${Object.entries(documentTypes).map(([key, value]) => `
              <option value="${key}" ${query.document_type === key ? 'selected' : ''}>${value}</option>
            `).join('')}
          </select>
        </div>
        
        <div class="filter-group">
          <label class="filter-label">Фонд</label>
          <select class="filter-select" id="filterFund">
            <option value="">Все фонды</option>
            ${funds.map(f => `
              <option value="${f.id}" ${query.fund_id === String(f.id) ? 'selected' : ''}>Ф. ${f.number} - ${f.name}</option>
            `).join('')}
          </select>
        </div>
        
        <div class="filter-group">
          <label class="filter-label">Год от</label>
          <input type="number" class="filter-select" id="filterYearFrom" placeholder="1900" value="${query.year_from || ''}" style="width: 100px;">
        </div>
        
        <div class="filter-group">
          <label class="filter-label">Год до</label>
          <input type="number" class="filter-select" id="filterYearTo" placeholder="2000" value="${query.year_to || ''}" style="width: 100px;">
        </div>
      </div>
    </div>
    
    <div id="searchResults"></div>
  `;
  
  content.innerHTML = searchHTML;
  
  // If there's a search query, perform search
  if (query.q || query.document_type || query.fund_id) {
    await doSearch(query);
  }
}

async function performSearch(event) {
  event.preventDefault();
  
  const q = document.getElementById('searchQuery').value;
  const document_type = document.getElementById('filterType').value;
  const fund_id = document.getElementById('filterFund').value;
  const year_from = document.getElementById('filterYearFrom').value;
  const year_to = document.getElementById('filterYearTo').value;
  
  const params = new URLSearchParams();
  if (q) params.append('q', q);
  if (document_type) params.append('document_type', document_type);
  if (fund_id) params.append('fund_id', fund_id);
  if (year_from) params.append('year_from', year_from);
  if (year_to) params.append('year_to', year_to);
  
  router.navigate(`/search?${params.toString()}`);
}

async function doSearch(params) {
  const resultsDiv = document.getElementById('searchResults');
  resultsDiv.innerHTML = '<div class="loading"><div class="spinner"></div></div>';
  
  try {
    const results = await api.searchDocuments(params);
    
    if (results.length === 0) {
      resultsDiv.innerHTML = `
        <div class="empty-state">
          <div class="empty-state-icon">🔍</div>
          <h3>Ничего не найдено</h3>
          <p>Попробуйте изменить параметры поиска</p>
        </div>
      `;
      return;
    }
    
    resultsDiv.innerHTML = `
      <h3 style="margin-bottom: 1rem;">Найдено: ${results.length} документов</h3>
      <div class="cards-grid">
        ${results.map(doc => `
          <div class="document-card">
            <span class="document-type">${documentTypes[doc.document_type] || doc.document_type}</span>
            <h3 class="document-title">${doc.title}</h3>
            <p class="document-path">Ф. ${doc.fund_number} / Оп. ${doc.inventory_number} / Д. ${doc.case_number}</p>
            <p class="document-description">${doc.description || 'Нет описания'}</p>
            <div class="card-meta">
              ${doc.document_date ? `<span class="card-meta-item">📅 ${formatDate(doc.document_date)}</span>` : ''}
              ${doc.is_digitized ? `<span class="badge badge-success">Оцифрован</span>` : ''}
            </div>
            <div class="document-actions" style="margin-top: 1rem;">
              <button class="btn btn-sm btn-outline" onclick="router.navigate('/document/${doc.id}')">Подробнее</button>
              ${isAuthenticated() ? `
                <button class="btn btn-sm btn-primary" onclick="openRequestModal(${doc.id})">Заказать</button>
              ` : ''}
            </div>
          </div>
        `).join('')}
      </div>
    `;
  } catch (error) {
    resultsDiv.innerHTML = `<div class="empty-state"><p>Ошибка поиска: ${error.message}</p></div>`;
  }
}

// Requests page
async function renderRequestsPage() {
  if (!isAuthenticated()) {
    router.navigate('/');
    return;
  }
  
  const content = document.getElementById('mainContent');
  content.innerHTML = '<div class="loading"><div class="spinner"></div></div>';
  
  try {
    const requests = await api.getRequests();
    
    content.innerHTML = `
      <div class="breadcrumb">
        <a href="#" onclick="router.navigate('/'); return false;">Главная</a>
        <span class="breadcrumb-separator">›</span>
        <span>Мои заявки</span>
      </div>
      
      <h1 class="section-title" style="margin-bottom: 1.5rem;">Мои заявки</h1>
      
      ${requests.length > 0 ? `
        <div class="table-wrapper">
          <table class="table">
            <thead>
              <tr>
                <th>№</th>
                <th>Документ</th>
                <th>Дата заявки</th>
                <th>Дата посещения</th>
                <th>Статус</th>
                <th>Комментарий</th>
              </tr>
            </thead>
            <tbody>
              ${requests.map(r => `
                <tr>
                  <td>${r.id}</td>
                  <td><a href="#" onclick="router.navigate('/document/${r.document_id}'); return false;">${r.document_title || 'Документ'}</a></td>
                  <td>${formatDate(r.created_at)}</td>
                  <td>${formatDate(r.visit_date)}</td>
                  <td><span class="status-badge status-${r.status}">${requestStatuses[r.status]}</span></td>
                  <td>${r.admin_comment || '—'}</td>
                </tr>
              `).join('')}
            </tbody>
          </table>
        </div>
      ` : `
        <div class="empty-state">
          <div class="empty-state-icon">📋</div>
          <h3>Заявок нет</h3>
          <p>Вы ещё не подавали заявки на просмотр документов</p>
          <button class="btn btn-primary" onclick="router.navigate('/search')">Найти документы</button>
        </div>
      `}
    `;
  } catch (error) {
    content.innerHTML = `<div class="empty-state"><p>Ошибка загрузки: ${error.message}</p></div>`;
  }
}

// Favorites page
async function renderFavoritesPage() {
  if (!isAuthenticated()) {
    router.navigate('/');
    return;
  }
  
  const content = document.getElementById('mainContent');
  content.innerHTML = '<div class="loading"><div class="spinner"></div></div>';
  
  try {
    const favorites = await api.getFavorites();
    
    content.innerHTML = `
      <div class="breadcrumb">
        <a href="#" onclick="router.navigate('/'); return false;">Главная</a>
        <span class="breadcrumb-separator">›</span>
        <span>Избранное</span>
      </div>
      
      <h1 class="section-title" style="margin-bottom: 1.5rem;">Избранные документы</h1>
      
      ${favorites.length > 0 ? `
        <div class="cards-grid">
          ${favorites.map(f => f.document ? `
            <div class="document-card">
              <span class="document-type">${documentTypes[f.document.document_type] || f.document.document_type}</span>
              <h3 class="document-title">${f.document.title}</h3>
              <p class="document-description">${f.document.description || 'Нет описания'}</p>
              <div class="document-actions" style="margin-top: 1rem;">
                <button class="btn btn-sm btn-outline" onclick="router.navigate('/document/${f.document.id}')">Подробнее</button>
                <button class="btn btn-sm btn-ghost" onclick="removeFavorite(${f.document.id})">Удалить</button>
              </div>
            </div>
          ` : '').join('')}
        </div>
      ` : `
        <div class="empty-state">
          <div class="empty-state-icon">⭐</div>
          <h3>Избранное пусто</h3>
          <p>Добавляйте документы в избранное для быстрого доступа</p>
          <button class="btn btn-primary" onclick="router.navigate('/search')">Найти документы</button>
        </div>
      `}
    `;
  } catch (error) {
    content.innerHTML = `<div class="empty-state"><p>Ошибка загрузки: ${error.message}</p></div>`;
  }
}

// Admin page
async function renderAdminPage() {
  if (!hasRole(['admin', 'archivist'])) {
    router.navigate('/');
    return;
  }
  
  const content = document.getElementById('mainContent');
  content.innerHTML = '<div class="loading"><div class="spinner"></div></div>';
  
  try {
    const requests = await api.getRequests();
    let stats = null;
    let users = null;
    
    if (hasRole(['admin'])) {
      stats = await api.getStatistics();
      users = await api.getUsers();
    }
    
    content.innerHTML = `
      <div class="breadcrumb">
        <a href="#" onclick="router.navigate('/'); return false;">Главная</a>
        <span class="breadcrumb-separator">›</span>
        <span>Управление</span>
      </div>
      
      <h1 class="section-title" style="margin-bottom: 1.5rem;">Панель управления</h1>
      
      ${stats ? `
        <div class="stats-grid">
          <div class="stat-card">
            <div class="stat-value">${stats.total_funds}</div>
            <div class="stat-label">Фондов</div>
          </div>
          <div class="stat-card">
            <div class="stat-value">${stats.total_inventories}</div>
            <div class="stat-label">Описей</div>
          </div>
          <div class="stat-card">
            <div class="stat-value">${stats.total_cases}</div>
            <div class="stat-label">Дел</div>
          </div>
          <div class="stat-card">
            <div class="stat-value">${stats.total_documents}</div>
            <div class="stat-label">Документов</div>
          </div>
          <div class="stat-card">
            <div class="stat-value">${stats.digitized_documents}</div>
            <div class="stat-label">Оцифровано</div>
          </div>
          <div class="stat-card">
            <div class="stat-value">${stats.pending_requests}</div>
            <div class="stat-label">Заявок на рассмотрении</div>
          </div>
        </div>
      ` : ''}
      
      <section class="section">
        <h2 class="section-title">Заявки на рассмотрении</h2>
        ${requests.filter(r => r.status === 'pending').length > 0 ? `
          <div class="table-wrapper">
            <table class="table">
              <thead>
                <tr>
                  <th>№</th>
                  <th>Пользователь</th>
                  <th>Документ</th>
                  <th>Цель</th>
                  <th>Дата посещения</th>
                  <th>Действия</th>
                </tr>
              </thead>
              <tbody>
                ${requests.filter(r => r.status === 'pending').map(r => `
                  <tr>
                    <td>${r.id}</td>
                    <td>${r.user_name || '—'}</td>
                    <td>${r.document_title || '—'}</td>
                    <td>${r.purpose || '—'}</td>
                    <td>${formatDate(r.visit_date)}</td>
                    <td>
                      <button class="btn btn-sm btn-primary" onclick="approveRequest(${r.id})">Одобрить</button>
                      <button class="btn btn-sm btn-ghost" onclick="rejectRequest(${r.id})">Отклонить</button>
                    </td>
                  </tr>
                `).join('')}
              </tbody>
            </table>
          </div>
        ` : `
          <div class="empty-state">
            <p>Нет заявок на рассмотрении</p>
          </div>
        `}
      </section>
      
      ${users ? `
        <section class="section">
          <h2 class="section-title">Пользователи</h2>
          <div class="table-wrapper">
            <table class="table">
              <thead>
                <tr>
                  <th>ID</th>
                  <th>ФИО</th>
                  <th>Email</th>
                  <th>Роль</th>
                  <th>Статус</th>
                  <th>Дата регистрации</th>
                </tr>
              </thead>
              <tbody>
                ${users.map(u => `
                  <tr>
                    <td>${u.id}</td>
                    <td>${u.full_name}</td>
                    <td>${u.email}</td>
                    <td>
                      <select onchange="updateUserRole(${u.id}, this.value)" class="filter-select" style="min-width: auto; padding: 0.5rem;">
                        <option value="researcher" ${u.role === 'researcher' ? 'selected' : ''}>Исследователь</option>
                        <option value="archivist" ${u.role === 'archivist' ? 'selected' : ''}>Архивист</option>
                        <option value="admin" ${u.role === 'admin' ? 'selected' : ''}>Администратор</option>
                      </select>
                    </td>
                    <td>${u.is_active ? '✅ Активен' : '❌ Неактивен'}</td>
                    <td>${formatDate(u.created_at)}</td>
                  </tr>
                `).join('')}
              </tbody>
            </table>
          </div>
        </section>
      ` : ''}
    `;
  } catch (error) {
    content.innerHTML = `<div class="empty-state"><p>Ошибка загрузки: ${error.message}</p></div>`;
  }
}

// Helper functions
window.openRequestModal = function(documentId) {
  if (!isAuthenticated()) {
    openModal('loginModal');
    return;
  }
  document.getElementById('requestDocumentId').value = documentId;
  document.getElementById('requestDate').valueAsDate = new Date(Date.now() + 7 * 24 * 60 * 60 * 1000);
  openModal('requestModal');
};

window.handleRequest = async function(event) {
  event.preventDefault();
  
  const documentId = document.getElementById('requestDocumentId').value;
  const purpose = document.getElementById('requestPurpose').value;
  const visitDate = document.getElementById('requestDate').value;
  
  try {
    await api.createRequest({
      document_id: parseInt(documentId),
      purpose,
      visit_date: new Date(visitDate).toISOString()
    });
    
    closeModal('requestModal');
    showToast('Заявка успешно отправлена!', 'success');
    document.getElementById('requestForm').reset();
  } catch (error) {
    showToast(error.message, 'error');
  }
};

window.toggleFavorite = async function(documentId) {
  try {
    await api.addFavorite(documentId);
    showToast('Добавлено в избранное', 'success');
  } catch (error) {
    showToast(error.message, 'error');
  }
};

window.removeFavorite = async function(documentId) {
  try {
    await api.removeFavorite(documentId);
    showToast('Удалено из избранного', 'success');
    renderFavoritesPage();
  } catch (error) {
    showToast(error.message, 'error');
  }
};

window.approveRequest = async function(requestId) {
  try {
    await api.updateRequest(requestId, { status: 'approved' });
    showToast('Заявка одобрена', 'success');
    renderAdminPage();
  } catch (error) {
    showToast(error.message, 'error');
  }
};

window.rejectRequest = async function(requestId) {
  const comment = prompt('Причина отклонения:');
  try {
    await api.updateRequest(requestId, { status: 'rejected', admin_comment: comment || '' });
    showToast('Заявка отклонена', 'success');
    renderAdminPage();
  } catch (error) {
    showToast(error.message, 'error');
  }
};

window.updateUserRole = async function(userId, role) {
  try {
    await api.updateUser(userId, { role });
    showToast('Роль обновлена', 'success');
  } catch (error) {
    showToast(error.message, 'error');
  }
};

window.performSearch = performSearch;

// Export page renderers
window.pages = {
  home: renderHomePage,
  catalog: renderCatalogPage,
  fund: renderFundPage,
  inventory: renderInventoryPage,
  case: renderCasePage,
  document: renderDocumentPage,
  search: renderSearchPage,
  requests: renderRequestsPage,
  favorites: renderFavoritesPage,
  admin: renderAdminPage
};
