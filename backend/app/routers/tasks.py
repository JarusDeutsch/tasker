from fastapi import APIRouter, HTTPException
from app.database import get_supabase
from app.schemas.task import TaskCreate, TaskUpdate, TaskResponse, TaskMove

router = APIRouter()


def _to_task_response(row: dict) -> TaskResponse:
    return TaskResponse(
        id=str(row["id"]),
        column_id=str(row["column_id"]),
        title=row["title"],
        description=row.get("description"),
        order_index=row.get("order_index", 0),
        assignee_id=row.get("assignee_id"),
        created_at=row.get("created_at"),
        updated_at=row.get("updated_at"),
    )


@router.get("/columns/{column_id}/tasks", response_model=list[TaskResponse])
def get_tasks(column_id: str):
    """Получить все задачи колонки."""
    supabase = get_supabase()
    response = supabase.table("tasks").select("*").eq("column_id", column_id).order("order_index").execute()
    return [_to_task_response(row) for row in response.data]


@router.get("/tasks/{task_id}", response_model=TaskResponse)
def get_task(task_id: str):
    """Получить задачу по ID."""
    supabase = get_supabase()
    response = supabase.table("tasks").select("*").eq("id", task_id).execute()
    if not response.data:
        raise HTTPException(status_code=404, detail="Task not found")
    return _to_task_response(response.data[0])


@router.post("/columns/{column_id}/tasks", response_model=TaskResponse, status_code=201)
def create_task(column_id: str, task: TaskCreate):
    """Создать задачу в колонке."""
    supabase = get_supabase()
    col = supabase.table("columns").select("id").eq("id", column_id).execute()
    if not col.data:
        raise HTTPException(status_code=404, detail="Column not found")
    data = task.model_dump()
    data["column_id"] = column_id
    response = supabase.table("tasks").insert(data).execute()
    if not response.data:
        raise HTTPException(status_code=500, detail="Failed to create task")
    return _to_task_response(response.data[0])


@router.patch("/tasks/{task_id}", response_model=TaskResponse)
def update_task(task_id: str, task: TaskUpdate):
    """Обновить задачу."""
    supabase = get_supabase()
    data = task.model_dump(exclude_unset=True)
    if not data:
        return get_task(task_id)
    response = supabase.table("tasks").update(data).eq("id", task_id).execute()
    if not response.data:
        raise HTTPException(status_code=404, detail="Task not found")
    return _to_task_response(response.data[0])


@router.post("/tasks/{task_id}/move", response_model=TaskResponse)
def move_task(task_id: str, move: TaskMove):
    """
    Переместить задачу в другую колонку (для Drag & Drop).
    Angular фронтенд вызывает этот endpoint при перетаскивании карточки.
    """
    supabase = get_supabase()
    task_resp = supabase.table("tasks").select("*").eq("id", task_id).execute()
    if not task_resp.data:
        raise HTTPException(status_code=404, detail="Task not found")
    
    target_col = supabase.table("columns").select("id").eq("id", move.target_column_id).execute()
    if not target_col.data:
        raise HTTPException(status_code=404, detail="Target column not found")
    
    update_data = {"column_id": move.target_column_id}
    if move.new_order_index is not None:
        update_data["order_index"] = move.new_order_index
    
    response = supabase.table("tasks").update(update_data).eq("id", task_id).execute()
    if not response.data:
        raise HTTPException(status_code=500, detail="Failed to move task")
    return _to_task_response(response.data[0])


@router.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: str):
    """Удалить задачу."""
    supabase = get_supabase()
    response = supabase.table("tasks").delete().eq("id", task_id).execute()
    if not response.data:
        raise HTTPException(status_code=404, detail="Task not found")
