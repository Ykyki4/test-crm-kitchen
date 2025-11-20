Сервис CRM с поддержкой нескольких организаций, построенный на FastAPI, SQLAlchemy и PostgreSQL.

## 🚀 Возможности

- **Архитектура с несколькими организациями** - Поддержка нескольких организаций с изолированными данными
- **Контроль доступа на основе ролей** - Роли владельца, администратора, менеджера и участника с разными правами
- **Полнофункциональный CRM**:
  - Управление организациями
  - Пользователи с ролями
  - Управление контактами
  - Отслеживание сделок
  - Управление задачами
  - Хронология активности
- **Аутентификация и авторизация** - На основе JWT с токенами доступа/обновления
- **Аналитика и отчеты** - Сводка по сделкам и аналитика воронки
- **RESTful API** - Версионное JSON API (`/api/v1/...`)
- **Поддержка Docker** - Готов к контейнеризованному развертыванию

## 🛠 Стек технологий

- **Python 3.13+**
- **FastAPI** - Современный, быстрый веб-фреймворк
- **SQLAlchemy** - Инструментарий SQL и ORM
- **PostgreSQL** - Основная база данных
- **Redis** - Кэширование и хранение сессий
- **JWT** - Аутентификация на основе токенов
- **Docker & Docker Compose** - Контейнеризация
- **Pydantic** - Валидация данных и управление настройками

## 📋 Требования

- Python 3.13+
- Docker & Docker Compose
- PostgreSQL
- Redis

## Развёртывание

### 1. Клонирование репозитория

```bash
git clone <ссылка-на-репозиторий>
cd test-crm-kitchen
```

### 2. Установка зависимостей

```bash
poetry install
```

### 3. Настройка переменных окружения

Создайте файл `.env` из примера:

```bash
cp .env.example .env
```

Отредактируйте `.env` с вашей конфигурацией:

```env
POSTGRES_SERVER=localhost
POSTGRES_USER=crm_user
POSTGRES_PASSWORD=your_secure_password
POSTGRES_DB=crm_db
SECRET_KEY=your_very_long_secret_key_here_use_cryptography_to_generate_one
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
REDIS_URL=redis://localhost:6379
DEBUG=true
```

### 4. Запуск с Docker Compose

```bash
# Сборка и запуск сервисов
docker-compose up -d

# Выполнение миграций базы данных
docker-compose exec app alembic upgrade head
```

### 5. Документация API

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## 🏗 Структура проекта

```
test-crm-kitchen/
├── src/
│   ├── api/
│   │   └── routers/          # Конечные точки API
│   ├── models/               # Модели SQLAlchemy
│   ├── schemas/              # Схемы Pydantic
│   ├── services/             # Бизнес-логика
│   ├── repositories/         # Операции с базой данных
│   ├── auth/                 # Логика аутентификации
│   ├── core/                 # Основная конфигурация
│   └── utils/                # Вспомогательные функции
├── tests/                    # Модульные и интеграционные тесты
├── migrations/               # Миграции Alembic
├── docker-compose.yml        # Конфигурация Docker
├── Dockerfile               # Определение образа Docker
├── pyproject.toml           # Зависимости проекта
└── README.md
```

## 🧪 Запуск тестов

```bash
# Запуск всех тестов
poetry run pytest

# Запуск тестов с покрытием
poetry run pytest --cov=src

# Запуск интеграционных тестов
poetry run pytest tests/integration/
```

## 📡 Конечные точки API

### Аутентификация

- `POST /api/v1/auth/register` - Регистрация нового пользователя
- `POST /api/v1/auth/login` - Вход пользователя
- `POST /api/v1/auth/refresh` - Обновление токена доступа
- `POST /api/v1/auth/logout` - Выход пользователя

### Организации

- `GET /api/v1/organizations/me` - Получение организаций пользователя

### Контакты

- `GET /api/v1/contacts` - Список контактов
- `POST /api/v1/contacts` - Создание контакта
- `GET /api/v1/contacts/{id}` - Получение контакта
- `PUT /api/v1/contacts/{id}` - Обновление контакта
- `DELETE /api/v1/contacts/{id}` - Удаление контакта

### Сделки

- `GET /api/v1/deals` - Список сделок
- `POST /api/v1/deals` - Создание сделки
- `GET /api/v1/deals/{id}` - Получение сделки
- `PATCH /api/v1/deals/{id}` - Обновление сделки
- `DELETE /api/v1/deals/{id}` - Удаление сделки

### Задачи

- `GET /api/v1/tasks` - Список задач
- `POST /api/v1/tasks` - Создание задачи
- `GET /api/v1/tasks/{id}` - Получение задачи
- `PUT /api/v1/tasks/{id}` - Обновление задачи
- `DELETE /api/v1/tasks/{id}` - Удаление задачи

### Активности

- `GET /api/v1/deals/{deal_id}/activities` - Получение активностей сделки
- `POST /api/v1/deals/{deal_id}/activities` - Создание активности

### Аналитика

- `GET /api/v1/analytics/deals/summary` - Аналитика сводки по сделкам
- `GET /api/v1/analytics/deals/funnel` - Аналитика воронки сделок

## 🔐 Настройка нескольких организаций

Все запросы к конечным точкам, специфичным для организации, требуют заголовка `X-Organization-Id` либо при его отсутствии берут org_id из access_token:

```http
Authorization: Bearer <access_token>
X-Organization-Id: 123
```

## 🏗 Разработка

### Миграции базы данных

```bash
# Создание новой миграции
poetry run alembic revision --autogenerate -m "Описание"

# Применение миграций
poetry run alembic upgrade head

# Откат миграций
poetry run alembic downgrade -1
```