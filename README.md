# Tasker — Система управления проектами

Система управления проектами в стиле Jira/Trello с досками, колонками (To Do / In Progress / Done), Drag & Drop и пользователями.

## Структура проекта

```
tasker/
├── backend/          # FastAPI бекенд
├── frontend/         # Angular фронтенд (создаётся отдельно)
├── supabase_schema.sql
└── README.md
```

## Backend (FastAPI)

### Установка

```bash
cd backend
python -m venv venv
venv\Scripts\activate   # Windows
pip install -r requirements.txt
```

### Настройка Supabase

1. Создайте проект на [supabase.com](https://supabase.com)
2. В SQL Editor выполните скрипт `supabase_schema.sql`
3. Скопируйте `.env.example` в `.env` и укажите:
   - `SUPABASE_URL` — URL проекта
   - `SUPABASE_KEY` — anon key или service_role key

### Запуск

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **API**: http://localhost:8000/api

### API Endpoints

| Метод | Endpoint | Описание |
|-------|----------|----------|
| GET | `/api/boards` | Список досок |
| GET | `/api/boards/{id}` | Доска по ID |
| GET | `/api/boards/{id}/full` | Доска + колонки + задачи (для Angular) |
| POST | `/api/boards` | Создать доску |
| PATCH | `/api/boards/{id}` | Обновить доску |
| DELETE | `/api/boards/{id}` | Удалить доску |
| GET | `/api/boards/{id}/columns` | Колонки доски |
| POST | `/api/boards/{id}/columns` | Создать колонку |
| PATCH | `/api/boards/{id}/columns/{cid}` | Обновить колонку |
| DELETE | `/api/boards/{id}/columns/{cid}` | Удалить колонку |
| GET | `/api/columns/{id}/tasks` | Задачи колонки |
| POST | `/api/columns/{id}/tasks` | Создать задачу |
| PATCH | `/api/tasks/{id}` | Обновить задачу |
| POST | `/api/tasks/{id}/move` | **Drag & Drop** — переместить задачу |
| DELETE | `/api/tasks/{id}` | Удалить задачу |
| GET/POST/PATCH/DELETE | `/api/users` | CRUD пользователей |

### Drag & Drop

Для перемещения задачи между колонками:

```http
POST /api/tasks/{task_id}/move
Content-Type: application/json

{
  "target_column_id": "uuid-колонки",
  "new_order_index": 0
}
```

### CORS

По умолчанию разрешены запросы с `http://localhost:4200` (Angular dev server). Добавьте другие origins в `.env`:

```
CORS_ORIGINS=http://localhost:4200,https://your-app.com
```

## Frontend (Angular)

Папка `frontend/` создаётся отдельно. Рекомендуемая структура:

- `environment.ts`: `apiUrl: 'http://localhost:8000/api'`
- HTTP-сервисы для boards, columns, tasks, users
- Компоненты доски с CDK Drag & Drop или ng-dnd

## Деплой (Cloudflare)

Весь проект деплоится на Cloudflare:
- **Backend** → Cloudflare Workers (Python)
- **Frontend** → Cloudflare Pages

Подробная инструкция: [DEPLOY.md](DEPLOY.md)

## Лицензия

MIT
