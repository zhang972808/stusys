from fastapi import APIRouter, Depends, Form, Query, Request, status
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user, require_role
from app.models.user import User
from app.services import enrollment_service, grade_service

router = APIRouter(prefix="/grades", tags=["页面-成绩管理"])


def _render(request: Request, template: str, **kwargs):
    ctx = {"current_user": getattr(request.state, "current_user", None)}
    ctx.update(kwargs)
    return request.app.state.templates.TemplateResponse(request, template, ctx)


@router.get("")
async def list_page(
    request: Request,
    course_id: int | None = Query(None),
    semester: str | None = Query(None),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    filters = {"course_id": course_id, "semester": semester}
    result = await grade_service.list_grades(db, current_user, filters, page, size)
    return _render(request, "grades/list.html", grades=result, course_id=course_id, semester=semester)


@router.get("/enter/{enrollment_id}")
async def enter_page(
    request: Request,
    enrollment_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("teacher")),
):
    row = await grade_service.get_enrollment_for_grading(db, enrollment_id, current_user.id)
    if row is None:
        return _render(request, "grades/list.html", error="选课记录不存在或不是您的课程")
    e, c, sname = row
    return _render(request, "grades/form.html", enrollment_id=enrollment_id,
                    course=c, student_name=sname)


@router.post("/enter/{enrollment_id}")
async def enter_submit(
    request: Request,
    enrollment_id: int,
    score: float = Form(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("teacher")),
):
    result, error = await grade_service.enter_grade(db, enrollment_id, score, current_user.id)
    if error:
        return _render(request, "grades/form.html", error=error, enrollment_id=enrollment_id)
    return RedirectResponse(url="/grades", status_code=status.HTTP_302_FOUND)


@router.get("/student/{student_id}")
async def gpa_page(
    request: Request,
    student_id: int,
    semester: str | None = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role == "student" and current_user.id != student_id:
        return _render(request, "grades/list.html", error="只能查看自己的 GPA")
    result = await grade_service.get_student_gpa(db, student_id, semester)
    if result is None:
        return _render(request, "grades/list.html", error="学生不存在")
    return _render(request, "grades/gpa.html", gpa=result, semester=semester)
