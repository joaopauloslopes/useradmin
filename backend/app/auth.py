from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.config import supabase_admin

bearer = HTTPBearer()


def get_current_admin(credentials: HTTPAuthorizationCredentials = Depends(bearer)):
    token = credentials.credentials

    user_response = supabase_admin.auth.get_user(token)
    if not user_response.user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token inválido")

    user_id = user_response.user.id

    result = (
        supabase_admin.table("profiles")
        .select("company_id, roles(role_name)")
        .eq("id", user_id)
        .single()
        .execute()
    )

    profile = result.data
    if not profile:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Perfil não encontrado")

    role_name = profile.get("roles", {}).get("role_name", "")
    if role_name != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Acesso restrito a admins")

    return {"user_id": user_id, "company_id": profile["company_id"]}
