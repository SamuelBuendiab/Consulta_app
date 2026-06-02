from fastapi import APIRouter, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from utils.users_db import verify_user
from utils.rate_limit import rate_limit
from fastapi.templating import Jinja2Templates
templates = Jinja2Templates(directory="templates")


router = APIRouter()

@router.get("/login", response_class=HTMLResponse)
@rate_limit(3)
def login_form(request: Request):
    return templates.TemplateResponse(
        "login.html",
        {"request": request}
    )

error = 'Usuario o contraseña incorrecta'

@router.post("/login")
@rate_limit(3)
def login(request: Request, username: str = Form(...), password: str = Form(...)):
    user = verify_user(username, password)
    if not user:
        return RedirectResponse(f"/login?error={error}", status_code=302)

    request.session["user"] = user
    return RedirectResponse("/", status_code=302)

@router.get("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse("/login", status_code=302)
