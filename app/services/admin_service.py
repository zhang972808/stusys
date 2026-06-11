from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.course import Course
from app.models.enrollment import Enrollment
from app.models.grade import Grade
from app.models.student import Student
from app.models.user import User
from app.utils.pagination import paginate


async def get_dashboard_stats(db: AsyncSession) -> dict:
    total_students = (await db.execute(select(func.count(User.id)).where(User.role == "student", User.is_active == True))).scalar() or 0
    total_teachers = (await db.execute(select(func.count(User.id)).where(User.role == "teacher", User.is_active == True))).scalar() or 0
    total_courses = (await db.execute(select(func.count(Course.id)).where(Course.is_active == True))).scalar() or 0
    total_enrollments = (await db.execute(select(func.count(Enrollment.id)).where(Enrollment.status == "enrolled"))).scalar() or 0
    total_grades = (await db.execute(select(func.count(Grade.id)))).scalar() or 0

    return {
        "total_students": total_students,
        "total_teachers": total_teachers,
        "total_courses": total_courses,
        "total_enrollments": total_enrollments,
        "total_grades": total_grades,
    }


async def list_users(db: AsyncSession, page: int, size: int) -> dict:
    stmt = select(User).where(User.is_active == True).order_by(User.id.desc())
    result = await paginate(db, stmt, page, size)
    result["rows"] = [
        {"id": row[0].id, "username": row[0].username, "email": row[0].email,
         "full_name": row[0].full_name, "role": row[0].role, "is_active": row[0].is_active}
        for row in result["rows"]
    ]
    return result
