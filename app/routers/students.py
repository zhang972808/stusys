from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user, require_role
from app.models.user import User
from app.schemas.common import MessageResponse, PaginatedResponse
from app.schemas.student import StudentCreate, StudentOut, StudentUpdate
from app.services import student_service

router = APIRouter(prefix="/api/students", tags=["学生管理"])


@router.get("", response_model=PaginatedResponse)
async def list_students(
    search: str | None = Query(None, description="搜索关键词"),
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
    return PaginatedResponse(**result)


@router.get("/{student_id}", response_model=StudentOut)
async def get_student(
    student_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("admin", "teacher")),
):
    student = await student_service.get_student(db, student_id)
    if student is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="学生不存在")
    return StudentOut(**student)


@router.post("", response_model=StudentOut, status_code=status.HTTP_201_CREATED)
async def create_student(
    data: StudentCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("admin")),
):
    student = await student_service.create_student(db, data)
    return StudentOut(**student)


@router.put("/{student_id}", response_model=StudentOut)
async def update_student(
    student_id: int,
    data: StudentUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("admin")),
):
    student = await student_service.update_student(db, student_id, data)
    if student is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="学生不存在")
    return StudentOut(**student)


@router.delete("/{student_id}", response_model=MessageResponse)
async def delete_student(
    student_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("admin")),
):
    ok = await student_service.delete_student(db, student_id)
    if not ok:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="学生不存在")
    return MessageResponse(message="已删除")


@router.get("/{student_id}/enrollments")
async def get_student_enrollments(
    student_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("admin", "teacher")),
):
    return await student_service.get_student_enrollments(db, student_id)


@router.post("/batch-import")
async def batch_import_students(
    file: UploadFile,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("admin")),
):
    """Batch import students from a CSV file."""
    if not file.filename or not file.filename.endswith(".csv"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="请上传 CSV 格式的文件",
        )

    try:
        content = (await file.read()).decode("utf-8-sig")
    except UnicodeDecodeError:
        try:
            content = (await file.read()).decode("gbk")
        except Exception:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="无法解析文件编码，请使用 UTF-8 或 GBK 编码",
            )

    if not content.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="文件内容为空",
        )

    result = await student_service.batch_import_students(db, content)
    return result
