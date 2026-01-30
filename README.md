# Информационно-справочная система национального архива

Курсовой проект: веб-приложение для работы с архивными документами.

## 🚀 Технологии

- **Backend**: Python 3.11, FastAPI, SQLAlchemy 2.0, Alembic
- **Database**: PostgreSQL 15
- **Frontend**: HTML5, CSS3, JavaScript (Vanilla)
- **DevOps**: Docker, Docker Compose

## 📋 Функциональность

### Для всех пользователей
- Просмотр каталога фондов, описей, дел и документов
- Поиск документов с фильтрами (по типу, фонду, году)
- Навигация по иерархической структуре архива

### Для авторизованных пользователей
- Регистрация и авторизация (JWT)
- Подача заявок на просмотр документов
- Добавление документов в избранное
- Просмотр истории своих заявок

### Для архивистов и администраторов
- Управление фондами, описями, делами, документами
- Рассмотрение заявок на просмотр документов
- Просмотр статистики архива (для админов)
- Управление пользователями (для админов)

## 🏗 Структура проекта

```
kurs/
├── backend/
│   ├── app/
│   │   ├── routers/        # API endpoints
│   │   ├── main.py         # FastAPI приложение
│   │   ├── models.py       # SQLAlchemy модели
│   │   ├── schemas.py      # Pydantic схемы
│   │   ├── crud.py         # CRUD операции
│   │   ├── auth.py         # Аутентификация
│   │   ├── database.py     # Настройки БД
│   │   └── seed.py         # Тестовые данные
│   ├── alembic/            # Миграции
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── css/
│   ├── js/
│   ├── index.html
│   └── Dockerfile
├── docker-compose.yml
└── README.md
```

## 🚀 Запуск проекта

### Требования
- Docker
- Docker Compose

### Шаги запуска

1. **Клонировать/открыть проект**

2. **Запустить все сервисы:**
```bash
docker-compose up --build
```

3. **Дождаться запуска всех контейнеров** (первый запуск может занять несколько минут)

4. **Заполнить базу тестовыми данными:**
```bash
docker-compose exec backend python -m app.seed
```

5. **Открыть в браузере:**
   - Фронтенд: http://localhost:3000
   - API документация: http://localhost:8000/docs
   - Альтернативная документация: http://localhost:8000/redoc

### Тестовые пользователи

| Роль | Email | Пароль |
|------|-------|--------|
| Администратор | admin@archive.gov | admin123 |
| Архивист | archivist@archive.gov | archivist123 |
| Исследователь | researcher@mail.ru | researcher123 |

## 📡 API Endpoints

### Аутентификация
- `POST /api/auth/register` - Регистрация
- `POST /api/auth/login` - Авторизация
- `GET /api/auth/me` - Текущий пользователь

### Фонды
- `GET /api/funds` - Список фондов
- `GET /api/funds/{id}` - Получить фонд
- `POST /api/funds` - Создать фонд (архивист+)
- `PUT /api/funds/{id}` - Обновить фонд (архивист+)
- `DELETE /api/funds/{id}` - Удалить фонд (архивист+)

### Описи
- `GET /api/inventories` - Список описей
- `GET /api/inventories/{id}` - Получить опись

### Дела
- `GET /api/cases` - Список дел
- `GET /api/cases/{id}` - Получить дело

### Документы
- `GET /api/documents` - Список документов
- `GET /api/documents/search` - Поиск документов
- `GET /api/documents/{id}` - Получить документ

### Заявки
- `GET /api/requests` - Список заявок
- `POST /api/requests` - Создать заявку
- `PUT /api/requests/{id}` - Обновить статус заявки (архивист+)

### Избранное
- `GET /api/favorites` - Список избранного
- `POST /api/favorites` - Добавить в избранное
- `DELETE /api/favorites/{document_id}` - Удалить из избранного

### Администрирование
- `GET /api/admin/users` - Список пользователей (админ)
- `PUT /api/admin/users/{id}` - Обновить пользователя (админ)
- `GET /api/admin/statistics` - Статистика архива (админ)

## 🗃 Модель данных

### Иерархия архива
```
Фонд (Fund)
└── Опись (Inventory)
    └── Дело (Case)
        └── Документ (Document)
```

### Типы документов
- Указ (decree)
- Письмо (letter)
- Фотография (photo)
- Карта (map)
- Отчёт (report)
- Договор (contract)
- Другое (other)

### Роли пользователей
- **Администратор** (admin) - полный доступ
- **Архивист** (archivist) - управление документами и заявками
- **Исследователь** (researcher) - просмотр и заявки

## 🔧 Разработка

### Локальный запуск без Docker

**Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # или venv\Scripts\activate на Windows
pip install -r requirements.txt
# Настроить DATABASE_URL в .env
alembic upgrade head
uvicorn app.main:app --reload
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

### Создание новой миграции
```bash
docker-compose exec backend alembic revision --autogenerate -m "описание"
docker-compose exec backend alembic upgrade head
```

## 📝 Лицензия

Проект создан в учебных целях.
