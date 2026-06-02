from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from utils.auth import get_current_user
from fastapi.templating import Jinja2Templates

router = APIRouter()
templates = Jinja2Templates(directory="templates")

@router.get("/", response_class=HTMLResponse)
def home(request: Request):
    user = get_current_user(request)
    if isinstance(user, RedirectResponse):
        return user

    return templates.TemplateResponse(
        "home.html",
        {"request": request, "user": user}
    )
