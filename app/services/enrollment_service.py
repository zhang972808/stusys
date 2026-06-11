from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.course import Course
from app.models.enrollment import Enrollment
from app.models.grade import Grade
from app.models.user import User
from app.utils.pagination import paginate


async def list_enrollments(
    db: AsyncSession,
    user: User,
    filters: dict,
    page: int,
    size: int,
) -> dict:
    stmt = (
        select(Enrollment, Course, User.full_name.label("student_name"),
               Grade.id.label("grade_id"))
        .join(Course, Enrollment.course_id == Course.id)
        .join(User, Enrollment.student_id == User.id)
        .outerjoin(Grade, Enrollment.id == Grade.enrollment_id)
    )

    # Scope by role
    if user.role == "student":
        stmt = stmt.where(Enrollment.student_id == user.id)
    elif user.role == "teacher":
        stmt = stmt.where(Course.teacher_id == user.id)

    if filters.get("student_id") and user.role == "admin":
        stmt = stmt.where(Enrollment.student_id == filters["student_id"])
    if filters.get("course_id"):
        stmt = stmt.where(Enrollment.course_id == filters["course_id"])
    if filters.get("status"):
        stmt = stmt.where(Enrollment.status == filters["status"])
    if filters.get("semester"):
        stmt = stmt.where(Course.semester == filters["semester"])

    stmt = stmt.order_by(Enrollment.enrollment_date.desc())
    result = await paginate(db, stmt, page, size)

    items = []
    for e, c, sname, gid in result["rows"]:
        items.append({
            "id": e.id, "student_id": e.student_id, "student_name": sname,
            "course_id": c.id, "course_code": c.course_code, "course_name": c.course_name,
            "semester": c.semester, "credits": c.credits,
            "enrollment_date": str(e.enrollment_date), "status": e.status,
            "has_grade": gid is not None,
        })
    result["rows"] = items
    return result


async def enroll_student(db: AsyncSession, student_id: int, course_id: int) -> tuple[dict | None, str | None]:
    # Check course exists and is active
    course = (await db.execute(select(Course).where(Course.id == course_id, Course.is_active == True))).scalar_one_or_none()
    if course is None:
        return None, "课程不存在"

    # Check duplicate enrollment
    existing = (await db.execute(
        select(Enrollment).where(
            Enrollment.student_id == student_id,
            Enrollment.course_id == course_id,
            Enrollment.status.in_(["enrolled", "completed"]),
        )
    )).scalar_one_or_none()
    if existing:
        return None, "已选过该课程"

    # Check capacity
    enrolled_count = (await db.execute(
        select(func.count(Enrollment.id)).where(
            Enrollment.course_id == course_id, Enrollment.status == "enrolled"
        )
    )).scalar() or 0
    if enrolled_count >= course.max_capacity:
        return None, "课程已满员"

    enrollment = Enrollment(student_id=student_id, course_id=course_id)
    db.add(enrollment)
    await db.flush()

    # Check if previously dropped, reactivate
    dropped = (await db.execute(
        select(Enrollment).where(
            Enrollment.student_id == student_id,
            Enrollment.course_id == course_id,
            Enrollment.status == "dropped",
        )
    )).scalar_one_or_none()
    if dropped:
        dropped.status = "enrolled"
        enrollment = dropped
        await db.flush()

    return {
        "id": enrollment.id, "student_id": enrollment.student_id,
        "course_id": course.id, "course_code": course.course_code,
        "course_name": course.course_name, "semester": course.semester,
        "credits": course.credits,
        "enrollment_date": str(enrollment.enrollment_date),
        "status": enrollment.status, "has_grade": False,
    }, None


async def drop_enrollment(db: AsyncSession, enrollment_id: int, student_id: int | None = None) -> bool:
    stmt = select(Enrollment).where(Enrollment.id == enrollment_id, Enrollment.status == "enrolled")
    if student_id is not None:
        stmt = stmt.where(Enrollment.student_id == student_id)
    enrollment = (await db.execute(stmt)).scalar_one_or_none()
    if enrollment is None:
        return False
    enrollment.status = "dropped"
    await db.flush()
    return True


async def update_enrollment_status(db: AsyncSession, enrollment_id: int, status: str) -> bool:
    enrollment = (await db.execute(select(Enrollment).where(Enrollment.id == enrollment_id))).scalar_one_or_none()
    if enrollment is None:
        return False
    enrollment.status = status
    await db.flush()
    return True
