from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user, require_role
from app.models.user import User
from app.schemas.common import MessageResponse, PaginatedResponse
from app.schemas.grade import GradeCreate, GradeOut, GradeUpdate, GpaResponse
from app.services import grade_service

router = APIRouter(prefix="/api/grades", tags=["成绩管理"])


@router.get("", response_model=PaginatedResponse)
async def list_grades(
    student_id: int | None = Query(None),
    course_id: int | None = Query(None),
    semester: str | None = Query(None),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    filters = {"student_id": student_id, "course_id": course_id, "semester": semester}
    result = await grade_service.list_grades(db, current_user, filters, page, size)
    return PaginatedResponse(**result)


@router.post("", response_model=GradeOut, status_code=status.HTTP_201_CREATED)
async def enter_grade(
    data: GradeCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("teacher")),
):
    result, error = await grade_service.enter_grade(db, data.enrollment_id, data.score, current_user.id)
    if error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=error)
    return GradeOut(**result)


@router.put("/{grade_id}", response_model=MessageResponse)
async def update_grade(
    grade_id: int,
    data: GradeUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("teacher")),
):
    result, error = await grade_service.update_grade(db, grade_id, data.score, current_user.id)
    if error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=error)
    return MessageResponse(message="成绩已更新")


@router.get("/gpa/{student_id}", response_model=GpaResponse)
async def get_gpa(
    student_id: int,
    semester: str | None = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role == "student" and current_user.id != student_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="只能查看自己的 GPA")
    result = await grade_service.get_student_gpa(db, student_id, semester)
    if result is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="学生不存在")
    return GpaResponse(**result)
