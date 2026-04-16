import random
import string
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr
from app.auth import get_current_admin
from app.config import supabase_admin

router = APIRouter()


class CreateUserRequest(BaseModel):
    email: EmailStr
    full_name: str
    username: str
    role_id: int


def generate_password(length: int = 12) -> str:
    chars = string.ascii_uppercase + string.ascii_lowercase + string.digits
    while True:
        pwd = [
            random.choice(string.ascii_uppercase),
            random.choice(string.ascii_lowercase),
            random.choice(string.digits),
        ] + [random.choice(chars) for _ in range(length - 3)]
        random.shuffle(pwd)
        return "".join(pwd)


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_user(body: CreateUserRequest, admin=Depends(get_current_admin)):
    password = generate_password()

    try:
        auth_response = supabase_admin.auth.admin.create_user(
            {"email": body.email, "password": password, "email_confirm": True}
        )
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    if not auth_response.user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Erro ao criar usuário no auth")

    new_user_id = auth_response.user.id

    profile_response = (
        supabase_admin.table("profiles")
        .insert({
            "id": new_user_id,
            "full_name": body.full_name,
            "username": body.username,
            "role_id": body.role_id,
            "company_id": admin["company_id"],
        })
        .execute()
    )

    if not profile_response.data:
        supabase_admin.auth.admin.delete_user(new_user_id)
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Erro ao criar perfil")

    return {
        "user_id": new_user_id,
        "email": body.email,
        "temporary_password": password,
    }
