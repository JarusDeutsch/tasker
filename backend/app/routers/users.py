from fastapi import APIRouter, Depends, HTTPException
from app.deps import get_supabase
from app.supabase_async import SupabaseAsync
from app.schemas.user import UserCreate, UserUpdate, UserResponse

router = APIRouter()


def _to_user_response(row: dict) -> UserResponse:
    return UserResponse(
        id=str(row["id"]),
        email=row["email"],
        full_name=row.get("full_name"),
        created_at=row.get("created_at"),
    )


@router.get("", response_model=list[UserResponse])
async def get_users(supabase: SupabaseAsync = Depends(get_supabase)):
    response = await supabase.table("users").select("*").order("created_at", desc=True).execute()
    return [_to_user_response(row) for row in response.data]


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(user_id: str, supabase: SupabaseAsync = Depends(get_supabase)):
    response = await supabase.table("users").select("*").eq("id", user_id).execute()
    if not response.data:
        raise HTTPException(status_code=404, detail="User not found")
    return _to_user_response(response.data[0])


@router.post("", response_model=UserResponse, status_code=201)
async def create_user(user: UserCreate, supabase: SupabaseAsync = Depends(get_supabase)):
    response = await supabase.table("users").insert(user.model_dump()).execute()
    if not response.data:
        raise HTTPException(status_code=500, detail="Failed to create user")
    return _to_user_response(response.data[0])


@router.patch("/{user_id}", response_model=UserResponse)
async def update_user(user_id: str, user: UserUpdate, supabase: SupabaseAsync = Depends(get_supabase)):
    data = user.model_dump(exclude_unset=True)
    if not data:
        return await get_user(user_id, supabase)
    response = await supabase.table("users").update(data).eq("id", user_id).execute()
    if not response.data:
        raise HTTPException(status_code=404, detail="User not found")
    return _to_user_response(response.data[0])


@router.delete("/{user_id}", status_code=204)
async def delete_user(user_id: str, supabase: SupabaseAsync = Depends(get_supabase)):
    response = await supabase.table("users").delete().eq("id", user_id).execute()
    if not response.data:
        raise HTTPException(status_code=404, detail="User not found")
