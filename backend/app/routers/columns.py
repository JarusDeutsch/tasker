from fastapi import APIRouter, Depends, HTTPException
from app.deps import get_supabase
from app.supabase_async import SupabaseAsync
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
async def get_columns(board_id: str, supabase: SupabaseAsync = Depends(get_supabase)):
    board = await supabase.table("boards").select("id").eq("id", board_id).execute()
    if not board.data:
        raise HTTPException(status_code=404, detail="Board not found")
    response = await supabase.table("columns").select("*").eq("board_id", board_id).order("order_index").execute()
    return [_to_column_response(row) for row in response.data]


@router.get("/{board_id}/columns/{column_id}", response_model=ColumnResponse)
async def get_column(board_id: str, column_id: str, supabase: SupabaseAsync = Depends(get_supabase)):
    response = await supabase.table("columns").select("*").eq("id", column_id).eq("board_id", board_id).execute()
    if not response.data:
        raise HTTPException(status_code=404, detail="Column not found")
    return _to_column_response(response.data[0])


@router.post("/{board_id}/columns", response_model=ColumnResponse, status_code=201)
async def create_column(board_id: str, column: ColumnCreate, supabase: SupabaseAsync = Depends(get_supabase)):
    board = await supabase.table("boards").select("id").eq("id", board_id).execute()
    if not board.data:
        raise HTTPException(status_code=404, detail="Board not found")
    data = column.model_dump()
    data["board_id"] = board_id
    response = await supabase.table("columns").insert(data).execute()
    if not response.data:
        raise HTTPException(status_code=500, detail="Failed to create column")
    return _to_column_response(response.data[0])


@router.patch("/{board_id}/columns/{column_id}", response_model=ColumnResponse)
async def update_column(board_id: str, column_id: str, column: ColumnUpdate, supabase: SupabaseAsync = Depends(get_supabase)):
    data = column.model_dump(exclude_unset=True)
    if not data:
        return await get_column(board_id, column_id, supabase)
    response = await supabase.table("columns").update(data).eq("id", column_id).eq("board_id", board_id).execute()
    if not response.data:
        raise HTTPException(status_code=404, detail="Column not found")
    return _to_column_response(response.data[0])


@router.delete("/{board_id}/columns/{column_id}", status_code=204)
async def delete_column(board_id: str, column_id: str, supabase: SupabaseAsync = Depends(get_supabase)):
    await supabase.table("tasks").delete().eq("column_id", column_id).execute()
    response = await supabase.table("columns").delete().eq("id", column_id).eq("board_id", board_id).execute()
    if not response.data:
        raise HTTPException(status_code=404, detail="Column not found")
