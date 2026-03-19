from fastapi import APIRouter, HTTPException
from app.database import get_supabase
from app.schemas.column import ColumnCreate, ColumnUpdate, ColumnResponse

router = APIRouter()


def _to_column_response(row: dict) -> ColumnResponse:
    return ColumnResponse(
        id=str(row["id"]),
        board_id=str(row["board_id"]),
        name=row["name"],
        order_index=row.get("order_index", 0),
        created_at=row.get("created_at"),
    )


@router.get("/{board_id}/columns", response_model=list[ColumnResponse])
def get_columns(board_id: str):
    """Получить все колонки доски."""
    supabase = get_supabase()
    board = supabase.table("boards").select("id").eq("id", board_id).execute()
    if not board.data:
        raise HTTPException(status_code=404, detail="Board not found")
    response = supabase.table("columns").select("*").eq("board_id", board_id).order("order_index").execute()
    return [_to_column_response(row) for row in response.data]


@router.get("/{board_id}/columns/{column_id}", response_model=ColumnResponse)
def get_column(board_id: str, column_id: str):
    """Получить колонку по ID."""
    supabase = get_supabase()
    response = supabase.table("columns").select("*").eq("id", column_id).eq("board_id", board_id).execute()
    if not response.data:
        raise HTTPException(status_code=404, detail="Column not found")
    return _to_column_response(response.data[0])


@router.post("/{board_id}/columns", response_model=ColumnResponse, status_code=201)
def create_column(board_id: str, column: ColumnCreate):
    """Создать колонку в доске."""
    supabase = get_supabase()
    board = supabase.table("boards").select("id").eq("id", board_id).execute()
    if not board.data:
        raise HTTPException(status_code=404, detail="Board not found")
    data = column.model_dump()
    data["board_id"] = board_id
    response = supabase.table("columns").insert(data).execute()
    if not response.data:
        raise HTTPException(status_code=500, detail="Failed to create column")
    return _to_column_response(response.data[0])


@router.patch("/{board_id}/columns/{column_id}", response_model=ColumnResponse)
def update_column(board_id: str, column_id: str, column: ColumnUpdate):
    """Обновить колонку."""
    supabase = get_supabase()
    data = column.model_dump(exclude_unset=True)
    if not data:
        return get_column(board_id, column_id)
    response = supabase.table("columns").update(data).eq("id", column_id).eq("board_id", board_id).execute()
    if not response.data:
        raise HTTPException(status_code=404, detail="Column not found")
    return _to_column_response(response.data[0])


@router.delete("/{board_id}/columns/{column_id}", status_code=204)
def delete_column(board_id: str, column_id: str):
    """Удалить колонку и все её задачи."""
    supabase = get_supabase()
    supabase.table("tasks").delete().eq("column_id", column_id).execute()
    response = supabase.table("columns").delete().eq("id", column_id).eq("board_id", board_id).execute()
    if not response.data:
        raise HTTPException(status_code=404, detail="Column not found")
