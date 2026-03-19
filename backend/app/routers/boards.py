from fastapi import APIRouter, HTTPException
from app.database import get_supabase
from app.schemas.board import BoardCreate, BoardUpdate, BoardResponse
from app.schemas.column import ColumnResponse
from app.schemas.task import TaskResponse

router = APIRouter()


def _to_board_response(row: dict) -> BoardResponse:
    return BoardResponse(
        id=str(row["id"]),
        name=row["name"],
        description=row.get("description"),
        created_at=row.get("created_at"),
        updated_at=row.get("updated_at"),
    )


def _to_column_response(row: dict) -> ColumnResponse:
    return ColumnResponse(
        id=str(row["id"]),
        board_id=str(row["board_id"]),
        name=row["name"],
        order_index=row.get("order_index", 0),
        created_at=row.get("created_at"),
    )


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


@router.get("", response_model=list[BoardResponse])
def get_boards():
    """Получить список всех досок."""
    supabase = get_supabase()
    response = supabase.table("boards").select("*").order("created_at", desc=True).execute()
    return [_to_board_response(row) for row in response.data]


@router.get("/{board_id}", response_model=BoardResponse)
def get_board(board_id: str):
    """Получить доску по ID."""
    supabase = get_supabase()
    response = supabase.table("boards").select("*").eq("id", board_id).execute()
    if not response.data:
        raise HTTPException(status_code=404, detail="Board not found")
    return _to_board_response(response.data[0])


@router.get("/{board_id}/full")
def get_board_full(board_id: str):
    """
    Получить доску со всеми колонками и задачами (для Angular).
    Один запрос для загрузки всей доски.
    """
    supabase = get_supabase()
    board_resp = supabase.table("boards").select("*").eq("id", board_id).execute()
    if not board_resp.data:
        raise HTTPException(status_code=404, detail="Board not found")
    board = _to_board_response(board_resp.data[0])
    
    cols_resp = supabase.table("columns").select("*").eq("board_id", board_id).order("order_index").execute()
    columns = []
    for col in cols_resp.data:
        tasks_resp = supabase.table("tasks").select("*").eq("column_id", col["id"]).order("order_index").execute()
        tasks = [_to_task_response(t) for t in tasks_resp.data]
        col_resp = _to_column_response(col)
        columns.append({"column": col_resp, "tasks": tasks})
    
    return {
        "board": board,
        "columns": columns,
    }


@router.post("", response_model=BoardResponse, status_code=201)
def create_board(board: BoardCreate):
    """Создать доску."""
    supabase = get_supabase()
    response = supabase.table("boards").insert(board.model_dump()).execute()
    if not response.data:
        raise HTTPException(status_code=500, detail="Failed to create board")
    new_board = _to_board_response(response.data[0])
    # Создаём дефолтные колонки: To Do, In Progress, Done
    default_columns = [
        {"board_id": new_board.id, "name": "To Do", "order_index": 0},
        {"board_id": new_board.id, "name": "In Progress", "order_index": 1},
        {"board_id": new_board.id, "name": "Done", "order_index": 2},
    ]
    supabase.table("columns").insert(default_columns).execute()
    return new_board


@router.patch("/{board_id}", response_model=BoardResponse)
def update_board(board_id: str, board: BoardUpdate):
    """Обновить доску."""
    supabase = get_supabase()
    data = board.model_dump(exclude_unset=True)
    if not data:
        return get_board(board_id)
    response = supabase.table("boards").update(data).eq("id", board_id).execute()
    if not response.data:
        raise HTTPException(status_code=404, detail="Board not found")
    return _to_board_response(response.data[0])


@router.delete("/{board_id}", status_code=204)
def delete_board(board_id: str):
    """Удалить доску (каскадно удалятся колонки и задачи)."""
    supabase = get_supabase()
    # Сначала удаляем задачи в колонках этой доски
    cols = supabase.table("columns").select("id").eq("board_id", board_id).execute()
    for col in cols.data:
        supabase.table("tasks").delete().eq("column_id", col["id"]).execute()
    supabase.table("columns").delete().eq("board_id", board_id).execute()
    response = supabase.table("boards").delete().eq("id", board_id).execute()
    if not response.data:
        raise HTTPException(status_code=404, detail="Board not found")
