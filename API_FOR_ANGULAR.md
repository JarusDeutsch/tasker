# API для Angular фронтенда

Базовый URL: `http://localhost:8000/api`

## Модели данных

### User
```typescript
interface User {
  id: string;
  email: string;
  full_name?: string;
  created_at?: string;
}
```

### Board
```typescript
interface Board {
  id: string;
  name: string;
  description?: string;
  created_at?: string;
  updated_at?: string;
}
```

### Column
```typescript
interface Column {
  id: string;
  board_id: string;
  name: string;
  order_index: number;
  created_at?: string;
}
```

### Task
```typescript
interface Task {
  id: string;
  column_id: string;
  title: string;
  description?: string;
  order_index: number;
  assignee_id?: string;
  created_at?: string;
  updated_at?: string;
}
```

## Рекомендуемый порядок загрузки

1. `GET /api/boards` — список досок
2. `GET /api/boards/{id}/full` — доска со всеми колонками и задачами (один запрос)

## Drag & Drop

При перетаскивании карточки между колонками:

```http
POST /api/tasks/{taskId}/move
Content-Type: application/json

{
  "target_column_id": "uuid-новой-колонки",
  "new_order_index": 0  // опционально
}
```

## CORS

Разрешены запросы с `http://localhost:4200`. Для production добавьте домен в `CORS_ORIGINS` в `.env`.

## OpenAPI / Swagger

- Swagger UI: http://localhost:8000/docs
- OpenAPI JSON: http://localhost:8000/openapi.json (можно использовать для генерации клиента)
