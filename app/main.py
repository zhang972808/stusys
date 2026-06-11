from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.config import settings
from app.database import Base, async_session, engine


async def seed_default_admin():
    """Create default admin account if no admin exists."""
    from sqlalchemy import select, func
    from app.models.user import User
    from app.utils.security import hash_password

    async with async_session() as db:
        result = await db.execute(
            select(func.count(User.id)).where(User.role == "admin", User.is_active == True)
        )
        admin_count = result.scalar() or 0

        if admin_count == 0:
            admin = User(
                username="admin",
                password_hash=hash_password("admin123"),
                email="admin@sims.local",
                full_name="系统管理员",
                role="admin",
            )
            db.add(admin)
            await db.commit()
            print("[Seed] 已创建默认管理员账号: admin / admin123")
        else:
            print(f"[Seed] 已有 {admin_count} 个管理员账号，跳过")


@asynccontextmanager
async def lifespan(app: FastAPI):
    import os
    os.makedirs("data", exist_ok=True)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    await seed_default_admin()
    yield
    await engine.dispose()


app = FastAPI(title=settings.APP_NAME, lifespan=lifespan, version="1.2.0")
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")
app.state.templates = templates


from starlette.exceptions import HTTPException as StarletteHTTPException


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    """Redirect web page requests to login instead of showing JSON error."""
    if exc.status_code in (401, 403):
        if not request.url.path.startswith("/api/"):
            return RedirectResponse(url="/login", status_code=302)
    from fastapi.responses import JSONResponse
    return JSONResponse(status_code=exc.status_code, content={"detail": str(exc.detail)})


@app.middleware("http")
async def inject_user(request: Request, call_next):
    token = request.cookies.get("access_token")
    if token:
        from app.models.user import User
        from app.utils.security import decode_access_token
        from sqlalchemy import select
        from app.database import async_session

        payload = decode_access_token(token)
        if payload:
            user_id = payload.get("sub")
            if user_id:
                async with async_session() as db:
                    result = await db.execute(select(User).where(User.id == int(user_id), User.is_active == True))
                    request.state.current_user = result.scalar_one_or_none()
                    return await call_next(request)

    request.state.current_user = None
    return await call_next(request)


# Register API routers
from app.routers.auth import router as auth_router
from app.routers.students import router as students_router
from app.routers.courses import router as courses_router
from app.routers.enrollments import router as enrollments_router
from app.routers.grades import router as grades_router
from app.routers.admin import router as admin_router

app.include_router(auth_router)
app.include_router(students_router)
app.include_router(courses_router)
app.include_router(enrollments_router)
app.include_router(grades_router)
app.include_router(admin_router)

# Register web routers
from app.web.web_auth import router as web_auth_router
from app.web.web_students import router as web_students_router
from app.web.web_courses import router as web_courses_router
from app.web.web_enrollments import router as web_enrollments_router
from app.web.web_grades import router as web_grades_router
from app.web.web_admin import router as web_admin_router

app.include_router(web_auth_router)
app.include_router(web_students_router)
app.include_router(web_courses_router)
app.include_router(web_enrollments_router)
app.include_router(web_grades_router)
app.include_router(web_admin_router)


@app.get("/")
async def root(request: Request):
    user = getattr(request.state, "current_user", None)
    if user is None:
        return RedirectResponse(url="/login")
    return templates.TemplateResponse(request, "index.html", {"current_user": user})


@app.get("/health")
async def health_check():
    return {"status": "ok", "app": settings.APP_NAME}
