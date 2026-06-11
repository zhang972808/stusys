from fastapi import APIRouter, Depends, Form, Request, status
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.services import auth_service

router = APIRouter(tags=["页面-认证"])


def _render(request: Request, template: str, **kwargs):
    ctx = {"current_user": getattr(request.state, "current_user", None)}
    ctx.update(kwargs)
    return request.app.state.templates.TemplateResponse(request, template, ctx)


@router.get("/login")
async def login_page(request: Request):
    user = getattr(request.state, "current_user", None)
    if user:
        return RedirectResponse(url="/")
    return _render(request, "auth/login.html")


@router.post("/login")
async def login_submit(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    db: AsyncSession = Depends(get_db),
):
    user = await auth_service.authenticate_user(db, username, password)
    if user is None:
        return _render(request, "auth/login.html", error="用户名或密码错误")
    token = auth_service.create_token_for_user(user)
    response = RedirectResponse(url="/", status_code=status.HTTP_302_FOUND)
    response.set_cookie(
        key="access_token",
        value=token,
        httponly=True,
        max_age=86400,
        samesite="lax",
    )
    return response


@router.get("/logout")
async def logout():
    response = RedirectResponse(url="/login", status_code=status.HTTP_302_FOUND)
    response.delete_cookie("access_token")
    return response
