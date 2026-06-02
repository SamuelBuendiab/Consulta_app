import os
from dotenv import load_dotenv

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"), override=True)

from fastapi import FastAPI
from starlette.middleware.sessions import SessionMiddleware

from utils.users_db import init_db

from routes.auth_routes import router as auth_router
from routes.home_routes import router as home_router
from routes.search_routes import router as search_router
from routes.export_routes import router as export_router
from routes.upload_routes import router as upload_router
from routes.admin_routes import router as admin_router
from fastapi.templating import Jinja2Templates
from fastapi import Request
from fastapi.responses import RedirectResponse
from fastapi.exceptions import HTTPException as FastAPIHTTPException
from fastapi.exception_handlers import http_exception_handler
from fastapi.staticfiles import StaticFiles

templates = Jinja2Templates(directory="templates")


app = FastAPI()

# Login error de rate limit no tan feo
@app.exception_handler(FastAPIHTTPException)
async def custom_http_exception_handler(request: Request, exc: FastAPIHTTPException):

    # Solo interceptar rate limit en login
    if exc.status_code == 429 and request.url.path == "/login":
        return RedirectResponse(
            url=f"/login?error={exc.detail}",
            status_code=302
        )

    # Para todo lo demás usar comportamiento normal
    return await http_exception_handler(request, exc)


app.add_middleware(
    SessionMiddleware,
    secret_key="x9F#1kQ!aR8$ZsP@2026_FASTAPI_SECRET",
    same_site="lax",   # 👈 cambia esto
    https_only=False   # 👈 cambia esto
)


app.mount("/static", StaticFiles(directory="static"), name="static")

init_db()

# ===== ROUTERS =====
app.include_router(auth_router)
app.include_router(home_router)
app.include_router(search_router, prefix="/api")
app.include_router(export_router, prefix="/api")
app.include_router(upload_router, prefix="/api")
app.include_router(admin_router)


