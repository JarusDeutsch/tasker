# Деплой Tasker на Cloudflare

Весь проект деплоится через **Cloudflare**:
- **Backend (FastAPI)** → Cloudflare Workers (Python)
- **Frontend (Angular)** → Cloudflare Pages
- **База данных** → Supabase

---

## 1. GitHub

```powershell
cd c:\Users\Acer\Desktop\tasker
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/tasker.git
git push -u origin main
```

---

## 2. Backend (FastAPI) — Cloudflare Workers

### Требования

- [uv](https://docs.astral.sh/uv/) (менеджер пакетов Python)
- [Node.js](https://nodejs.org/en) (для wrangler)

### Установка uv (Windows)

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### Локальная разработка

```powershell
cd backend
copy .env.example .env
# Заполните .env: SUPABASE_URL, SUPABASE_KEY

# Установка зависимостей
uv sync

# Запуск (uvicorn для локальной разработки)
uv run uvicorn app.main:app --reload --port 8000
```

Swagger: http://localhost:8000/docs

### Деплой на Cloudflare Workers

```powershell
cd backend
npm install
uv run pywrangler dev    # локальный тест
uv run pywrangler deploy # деплой
```

### Добавление секретов

```powershell
cd backend
npx wrangler secret put SUPABASE_URL   # вставьте URL проекта Supabase
npx wrangler secret put SUPABASE_KEY   # вставьте anon key

# CORS для фронтенда (добавьте в Cloudflare Dashboard → Workers → Settings → Variables)
# CORS_ORIGINS = https://tasker.pages.dev,https://your-app.pages.dev
```

После деплоя API будет доступен по адресу:  
`https://tasker-api.YOUR_SUBDOMAIN.workers.dev`

---

## 3. Frontend (Angular) — Cloudflare Pages

После создания Angular-приложения в папке `frontend/`:

### Через Git

1. [Cloudflare Dashboard](https://dash.cloudflare.com) → **Workers & Pages** → **Create** → **Pages** → **Connect to Git**
2. Выберите репозиторий `tasker`
3. Настройки сборки:

| Параметр | Значение |
|----------|----------|
| **Production branch** | `main` |
| **Root directory** | `frontend` |
| **Build command** | `npm ci && npm run build` |
| **Build output directory** | `dist/frontend/browser`* |

\* Проверьте в `angular.json` → `projects.frontend.architect.build.options.outputPath`

4. **Environment variables**:
   - `API_URL` = `https://tasker-api.YOUR_SUBDOMAIN.workers.dev/api`

5. В `frontend/src/environments/environment.prod.ts`:
   ```typescript
   export const environment = {
     production: true,
     apiUrl: 'https://tasker-api.YOUR_SUBDOMAIN.workers.dev/api'
   };
   ```

---

## 4. Supabase

1. Создайте проект на [supabase.com](https://supabase.com)
2. В **SQL Editor** выполните скрипт `supabase_schema.sql`
3. Скопируйте **Project URL** и **anon key** в секреты Workers

---

## 5. CORS

По умолчанию при пустом `CORS_ORIGINS` разрешены все origins (`*`). Для ограничения добавьте в `wrangler.jsonc`:

```json
"vars": {
  "CORS_ORIGINS": "https://tasker.pages.dev,https://your-app.pages.dev"
}
```

И обновите `backend/.env` для локальной разработки.

---

## Схема

```
[GitHub]
    │
    ├──► [Cloudflare Workers]  → Backend API (FastAPI, Python)
    │         │
    │         └──► [Supabase] → База данных
    │
    └──► [Cloudflare Pages]   → Frontend (Angular)
```

---

## Устранение неполадок

- **Python Workers в beta** — при ошибках проверьте [Cloudflare Python Workers docs](https://developers.cloudflare.com/workers/languages/python/)
- **CORS** — убедитесь, что `CORS_ORIGINS` содержит точный URL фронтенда
- **Supabase** — используйте **anon** key (не service_role) для публичного API
