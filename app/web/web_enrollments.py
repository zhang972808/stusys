from fastapi import APIRouter, Depends, Form, Query, Request, status
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user, require_role
from app.models.user import User
from app.services import enrollment_service, course_service

router = APIRouter(prefix="/enrollments", tags=["页面-选课管理"])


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
    result = await enrollment_service.list_enrollments(db, current_user, filters, page, size)

    available_courses = []
    if current_user.role == "student":
        courses_result = await course_service.list_courses(db, {}, 1, 500)
        available_courses = courses_result.get("items", [])

    return _render(request, "enrollments/list.html",
                    enrollments=result, course_id=course_id, semester=semester,
                    available_courses=available_courses)


@router.post("/enroll")
async def enroll_submit(
    request: Request,
    course_id: int = Form(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("student")),
):
    result, error = await enrollment_service.enroll_student(db, current_user.id, course_id)
    if error:
        filters = {}
        enrollments = await enrollment_service.list_enrollments(db, current_user, filters, 1, 50)
        courses_result = await course_service.list_courses(db, {}, 1, 500)
        return _render(request, "enrollments/list.html", error=error,
                        enrollments=enrollments, available_courses=courses_result.get("items", []))
    return RedirectResponse(url="/enrollments", status_code=status.HTTP_302_FOUND)


@router.post("/{enrollment_id}/drop")
async def drop_submit(
    enrollment_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    student_id = current_user.id if current_user.role == "student" else None
    await enrollment_service.drop_enrollment(db, enrollment_id, student_id)
    return RedirectResponse(url="/enrollments", status_code=status.HTTP_302_FOUND)
