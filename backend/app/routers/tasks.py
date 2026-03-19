from fastapi import APIRouter, Depends, HTTPException
from app.deps import get_supabase
from app.supabase_async import SupabaseAsync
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
async def get_tasks(column_id: str, supabase: SupabaseAsync = Depends(get_supabase)):
    response = await supabase.table("tasks").select("*").eq("column_id", column_id).order("order_index").execute()
    return [_to_task_response(row) for row in response.data]


@router.get("/tasks/{task_id}", response_model=TaskResponse)
async def get_task(task_id: str, supabase: SupabaseAsync = Depends(get_supabase)):
    response = await supabase.table("tasks").select("*").eq("id", task_id).execute()
    if not response.data:
        raise HTTPException(status_code=404, detail="Task not found")
    return _to_task_response(response.data[0])


@router.post("/columns/{column_id}/tasks", response_model=TaskResponse, status_code=201)
async def create_task(column_id: str, task: TaskCreate, supabase: SupabaseAsync = Depends(get_supabase)):
    col = await supabase.table("columns").select("id").eq("id", column_id).execute()
    if not col.data:
        raise HTTPException(status_code=404, detail="Column not found")
    data = task.model_dump()
    data["column_id"] = column_id
    response = await supabase.table("tasks").insert(data).execute()
    if not response.data:
        raise HTTPException(status_code=500, detail="Failed to create task")
    return _to_task_response(response.data[0])


@router.patch("/tasks/{task_id}", response_model=TaskResponse)
async def update_task(task_id: str, task: TaskUpdate, supabase: SupabaseAsync = Depends(get_supabase)):
    data = task.model_dump(exclude_unset=True)
    if not data:
        return await get_task(task_id, supabase)
    response = await supabase.table("tasks").update(data).eq("id", task_id).execute()
    if not response.data:
        raise HTTPException(status_code=404, detail="Task not found")
    return _to_task_response(response.data[0])


@router.post("/tasks/{task_id}/move", response_model=TaskResponse)
async def move_task(task_id: str, move: TaskMove, supabase: SupabaseAsync = Depends(get_supabase)):
    task_resp = await supabase.table("tasks").select("*").eq("id", task_id).execute()
    if not task_resp.data:
        raise HTTPException(status_code=404, detail="Task not found")

    target_col = await supabase.table("columns").select("id").eq("id", move.target_column_id).execute()
    if not target_col.data:
        raise HTTPException(status_code=404, detail="Target column not found")

    update_data = {"column_id": move.target_column_id}
    if move.new_order_index is not None:
        update_data["order_index"] = move.new_order_index

    response = await supabase.table("tasks").update(update_data).eq("id", task_id).execute()
    if not response.data:
        raise HTTPException(status_code=500, detail="Failed to move task")
    return _to_task_response(response.data[0])


@router.delete("/tasks/{task_id}", status_code=204)
async def delete_task(task_id: str, supabase: SupabaseAsync = Depends(get_supabase)):
    response = await supabase.table("tasks").delete().eq("id", task_id).execute()
    if not response.data:
        raise HTTPException(status_code=404, detail="Task not found")
