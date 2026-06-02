from fastapi import Request
from fastapi.responses import RedirectResponse

def get_current_user(request: Request):
    user = request.session.get("user")
    if not user:
        return RedirectResponse("/login", status_code=302)
    return user

def admin_required(request: Request):
    user = request.session.get("user")
    if not user or user["role"] != "admin":
        return RedirectResponse("/login", status_code=302)
    return user
