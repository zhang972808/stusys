from fastapi import APIRouter, Depends, Form, Query, Request, status
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user, require_role
from app.models.user import User
from app.schemas.course import CourseCreate, CourseUpdate
from app.services import course_service

router = APIRouter(prefix="/courses", tags=["页面-课程管理"])


def _render(request: Request, template: str, **kwargs):
    ctx = {"current_user": getattr(request.state, "current_user", None)}
    ctx.update(kwargs)
    return request.app.state.templates.TemplateResponse(request, template, ctx)


@router.get("")
async def list_page(
    request: Request,
    search: str | None = Query(None),
    semester: str | None = Query(None),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    filters = {"search": search, "semester": semester}
    result = await course_service.list_courses(db, filters, page, size)
    return _render(request, "courses/list.html", courses=result, search=search, semester=semester)


@router.get("/create")
async def create_page(
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("admin", "teacher")),
):
    from app.models.user import User as UM
    result = await db.execute(
        __import__("sqlalchemy").select(UM).where(UM.role == "teacher", UM.is_active == True)
    )
    teachers = result.scalars().all()
    return _render(request, "courses/form.html", course=None, teachers=teachers)


@router.post("/create")
async def create_submit(
    request: Request,
    course_code: str = Form(...),
    course_name: str = Form(...),
    credits: float = Form(...),
    description: str = Form(""),
    teacher_id: int = Form(0),
    semester: str = Form(...),
    max_capacity: int = Form(30),
    schedule_info: str = Form(""),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("admin", "teacher")),
):
    data = CourseCreate(
        course_code=course_code, course_name=course_name, credits=credits,
        description=description or None,
        teacher_id=teacher_id if teacher_id else None,
        semester=semester, max_capacity=max_capacity,
        schedule_info=schedule_info or None,
    )
    await course_service.create_course(db, data)
    return RedirectResponse(url="/courses", status_code=status.HTTP_302_FOUND)


@router.get("/{course_id}")
async def detail_page(
    request: Request,
    course_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    course = await course_service.get_course(db, course_id)
    if course is None:
        return _render(request, "courses/list.html", error="课程不存在")
    students = await course_service.get_course_students(db, course_id, 1, 50)
    return _render(request, "courses/detail.html", course=course, students=students)


@router.get("/{course_id}/edit")
async def edit_page(
    request: Request,
    course_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("admin", "teacher")),
):
    course = await course_service.get_course(db, course_id)
    if course is None:
        return _render(request, "courses/list.html", error="课程不存在")
    if current_user.role == "teacher" and course["teacher_id"] != current_user.id:
        return _render(request, "courses/list.html", error="只能编辑自己的课程")

    from app.models.user import User as UM
    import sqlalchemy as sa
    result = await db.execute(sa.select(UM).where(UM.role == "teacher", UM.is_active == True))
    teachers = result.scalars().all()
    return _render(request, "courses/form.html", course=course, teachers=teachers)


@router.post("/{course_id}/edit")
async def edit_submit(
    request: Request,
    course_id: int,
    course_name: str = Form(...),
    credits: float = Form(...),
    description: str = Form(""),
    teacher_id: int = Form(0),
    semester: str = Form(...),
    max_capacity: int = Form(30),
    schedule_info: str = Form(""),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("admin", "teacher")),
):
    course = await course_service.get_course(db, course_id)
    if current_user.role == "teacher" and (course is None or course["teacher_id"] != current_user.id):
        return _render(request, "courses/list.html", error="无权限编辑此课程")

    data = CourseUpdate(
        course_name=course_name, credits=credits, description=description or None,
        teacher_id=teacher_id if teacher_id else None,
        semester=semester, max_capacity=max_capacity,
        schedule_info=schedule_info or None,
    )
    await course_service.update_course(db, course_id, data)
    return RedirectResponse(url=f"/courses/{course_id}", status_code=status.HTTP_302_FOUND)


@router.post("/{course_id}/delete")
async def delete_submit(
    course_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("admin")),
):
    await course_service.delete_course(db, course_id)
    return RedirectResponse(url="/courses", status_code=status.HTTP_302_FOUND)
