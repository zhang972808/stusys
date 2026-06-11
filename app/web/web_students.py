from fastapi import APIRouter, Depends, Form, Query, Request, status
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user, require_role
from app.models.user import User
from app.schemas.student import StudentCreate, StudentUpdate
from app.services import student_service

router = APIRouter(prefix="/students", tags=["页面-学生管理"])


def _render(request: Request, template: str, **kwargs):
    ctx = {"current_user": getattr(request.state, "current_user", None)}
    ctx.update(kwargs)
    return request.app.state.templates.TemplateResponse(request, template, ctx)


@router.get("")
async def list_page(
    request: Request,
    search: str | None = Query(None),
    department: str | None = Query(None),
    major: str | None = Query(None),
    enrollment_year: int | None = Query(None),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("admin", "teacher")),
):
    filters = {"search": search, "department": department, "major": major, "enrollment_year": enrollment_year}
    result = await student_service.list_students(db, filters, page, size)
    return _render(request, "students/list.html", students=result, search=search,
                    department=department, major=major, enrollment_year=enrollment_year)


@router.get("/create")
async def create_page(
    request: Request,
    current_user: User = Depends(require_role("admin")),
):
    return _render(request, "students/form.html", student=None)


@router.post("/create")
async def create_submit(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    email: str = Form(...),
    full_name: str = Form(...),
    student_number: str = Form(...),
    class_name: str = Form(""),
    department: str = Form(""),
    major: str = Form(""),
    enrollment_year: int = Form(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("admin")),
):
    data = StudentCreate(
        username=username, password=password, email=email, full_name=full_name,
        student_number=student_number, class_name=class_name,
        department=department, major=major, enrollment_year=enrollment_year,
    )
    await student_service.create_student(db, data)
    response = RedirectResponse(url="/students", status_code=status.HTTP_302_FOUND)
    response.set_cookie("message", "学生创建成功", max_age=5)
    return response


@router.get("/{student_id}")
async def detail_page(
    request: Request,
    student_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("admin", "teacher")),
):
    student = await student_service.get_student(db, student_id)
    if student is None:
        return _render(request, "students/list.html", error="学生不存在")
    return _render(request, "students/detail.html", student=student)


@router.get("/{student_id}/edit")
async def edit_page(
    request: Request,
    student_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("admin")),
):
    student = await student_service.get_student(db, student_id)
    if student is None:
        return _render(request, "students/list.html", error="学生不存在")
    return _render(request, "students/form.html", student=student)


@router.post("/{student_id}/edit")
async def edit_submit(
    request: Request,
    student_id: int,
    full_name: str = Form(...),
    email: str = Form(...),
    class_name: str = Form(""),
    department: str = Form(""),
    major: str = Form(""),
    enrollment_year: int = Form(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("admin")),
):
    data = StudentUpdate(
        full_name=full_name, email=email, class_name=class_name,
        department=department, major=major, enrollment_year=enrollment_year,
    )
    await student_service.update_student(db, student_id, data)
    return RedirectResponse(url=f"/students/{student_id}", status_code=status.HTTP_302_FOUND)


@router.post("/{student_id}/delete")
async def delete_submit(
    student_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("admin")),
):
    await student_service.delete_student(db, student_id)
    return RedirectResponse(url="/students", status_code=status.HTTP_302_FOUND)
