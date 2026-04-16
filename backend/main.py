from fastapi import FastAPI
from app.routers import users
from app.config import supabase_admin

app = FastAPI(title="UserAdmin API")
app.include_router(users.router, prefix="/users", tags=["users"])


@app.post("/dev/token")
def get_token(email: str, password: str):
    res = supabase_admin.auth.sign_in_with_password({"email": email, "password": password})
    return {"access_token": res.session.access_token}
