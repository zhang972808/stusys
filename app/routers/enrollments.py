from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user, require_role
from app.models.user import User
from app.schemas.common import MessageResponse, PaginatedResponse
from app.schemas.enrollment import EnrollmentCreate, EnrollmentOut, EnrollmentUpdate
from app.services import enrollment_service

router = APIRouter(prefix="/api/enrollments", tags=["选课管理"])


@router.get("", response_model=PaginatedResponse)
async def list_enrollments(
    student_id: int | None = Query(None),
    course_id: int | None = Query(None),
    status_: str | None = Query(None, alias="status"),
    semester: str | None = Query(None),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    filters = {"student_id": student_id, "course_id": course_id, "status": status_, "semester": semester}
    result = await enrollment_service.list_enrollments(db, current_user, filters, page, size)
    return PaginatedResponse(**result)


@router.post("", response_model=EnrollmentOut, status_code=status.HTTP_201_CREATED)
async def enroll(
    data: EnrollmentCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("student")),
):
    result, error = await enrollment_service.enroll_student(db, current_user.id, data.course_id)
    if error:
        detail = error
        if "已选" in error:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=detail)
        if "满员" in error:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=detail)
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=detail)
    return EnrollmentOut(**result)


@router.delete("/{enrollment_id}", response_model=MessageResponse)
async def drop_enrollment(
    enrollment_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    student_id = current_user.id if current_user.role == "student" else None
    ok = await enrollment_service.drop_enrollment(db, enrollment_id, student_id)
    if not ok:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="选课记录不存在或已退课")
    return MessageResponse(message="已退课")


@router.put("/{enrollment_id}", response_model=MessageResponse)
async def update_status(
    enrollment_id: int,
    data: EnrollmentUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("admin")),
):
    ok = await enrollment_service.update_enrollment_status(db, enrollment_id, data.status)
    if not ok:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="选课记录不存在")
    return MessageResponse(message=f"状态已更新为 {data.status}")
