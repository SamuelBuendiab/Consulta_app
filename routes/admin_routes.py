from fastapi import APIRouter, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from utils.auth import admin_required
from utils.users_db import (
    list_users,
    create_user,
    delete_user,
    update_user_password
)

router = APIRouter()
templates = Jinja2Templates(directory="templates")


@router.get("/admin", response_class=HTMLResponse)
def admin_panel(request: Request):
    admin_required(request)

    users = list_users()

    return templates.TemplateResponse(
        "admin.html",
        {
            "request": request,
            "users": users
        }
    )


@router.post("/admin")
def admin_create(
    request: Request,
    username: str = Form(...),
    password: str = Form(...)
):
    admin_required(request)
    create_user(username, password)
    return RedirectResponse("/admin", status_code=302)


@router.post("/admin/delete/{username}")
def admin_delete(request: Request, username: str):
    admin_required(request)

    if username != "admin":
        delete_user(username)

    return RedirectResponse("/admin", status_code=302)


@router.get("/admin/change_password/{username}", response_class=HTMLResponse)
def admin_change_password_form(request: Request, username: str):
    admin_required(request)

    if username == "admin":
        return RedirectResponse("/admin", status_code=302)

    return templates.TemplateResponse(
        "change_password.html",
        {
            "request": request,
            "username": username
        }
    )


@router.post("/admin/change_password/{username}")
def admin_change_password(
    request: Request,
    username: str,
    new_password: str = Form(...)
):
    admin_required(request)

    if username != "admin":
        update_user_password(username, new_password)

    return RedirectResponse("/admin", status_code=302)
