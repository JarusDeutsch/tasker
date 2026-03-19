# Деплой Tasker

## 1. GitHub

### Первый пуш

```powershell
cd c:\Users\Acer\Desktop\tasker

git init
git add .
git commit -m "Initial commit: FastAPI backend, Supabase schema"

# Создайте репозиторий на https://github.com/new
# Затем:
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/tasker.git
git push -u origin main
```

---

## 2. Backend (FastAPI) — Railway

Cloudflare не поддерживает хостинг Python-бекендов. Рекомендуется **Railway** (бесплатный tier).

### Шаги

1. Зарегистрируйтесь на [railway.app](https://railway.app)
2. **New Project** → **Deploy from GitHub repo** → выберите `tasker`
3. **Root Directory**: укажите `backend` (важно!)
4. **Variables**: добавьте переменные окружения:
   - `SUPABASE_URL` — URL вашего Supabase проекта
   - `SUPABASE_KEY` — anon или service_role key
   - `CORS_ORIGINS` — `https://your-app.pages.dev,https://tasker.pages.dev` (домен фронтенда)
5. Railway автоматически задеплоит. URL API: `https://your-app.up.railway.app`

### Альтернатива: Render

1. [render.com](https://render.com) → New → Web Service
2. Подключите GitHub репозиторий
3. **Root Directory**: `backend`
4. **Build Command**: `pip install -r requirements.txt`
5. **Start Command**: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
6. Добавьте переменные `SUPABASE_URL`, `SUPABASE_KEY`, `CORS_ORIGINS`

---

## 3. Frontend (Angular) — Cloudflare Pages

После создания Angular-приложения в папке `frontend/`:

### Через Git (рекомендуется)

1. [Cloudflare Dashboard](https://dash.cloudflare.com) → **Workers & Pages** → **Create** → **Pages** → **Connect to Git**
2. Выберите репозиторий `tasker`
3. Настройки сборки:

| Параметр | Значение |
|----------|----------|
| **Production branch** | `main` |
| **Root directory** | `frontend` |
| **Build command** | `npm ci && npm run build` |
| **Build output directory** | `dist/frontend/browser` или `dist/cloudflare/browser`* |

\* Зависит от `angular.json`. Проверьте `projects.frontend.architect.build.options.outputPath`.

4. **Environment variables** (если нужны):
   - `API_URL` = `https://your-backend.up.railway.app/api`

5. Сохраните и задеплойте. Сайт: `https://tasker.pages.dev` (или ваш project name)

### Обновление API URL во фронтенде

В `frontend/src/environments/environment.prod.ts`:

```typescript
export const environment = {
  production: true,
  apiUrl: 'https://YOUR-RAILWAY-APP.up.railway.app/api'
};
```

---

## 4. Supabase

- База данных уже в Supabase
- Убедитесь, что в **Authentication** → **URL Configuration** добавлены:
  - Site URL: `https://your-app.pages.dev`
  - Redirect URLs: при необходимости

---

## Схема деплоя

```
[GitHub] ──┬──► [Railway]     → Backend API (FastAPI)
           │
           └──► [Cloudflare Pages] → Frontend (Angular)
                         │
                         └──► [Supabase] → База данных
```
