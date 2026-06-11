from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.course import Course
from app.models.enrollment import Enrollment
from app.models.user import User
from app.schemas.course import CourseCreate, CourseUpdate
from app.utils.pagination import paginate


async def list_courses(db: AsyncSession, filters: dict, page: int, size: int) -> dict:
    sub = select(Enrollment.course_id, func.count(Enrollment.id).label("cnt")) \
        .where(Enrollment.status == "enrolled").group_by(Enrollment.course_id).subquery()

    stmt = (
        select(Course, func.coalesce(sub.c.cnt, 0).label("enrolled_count"), User.full_name.label("teacher_name"))
        .outerjoin(sub, Course.id == sub.c.course_id)
        .outerjoin(User, Course.teacher_id == User.id)
        .where(Course.is_active == True)
    )

    if filters.get("search"):
        s = f"%{filters['search']}%"
        stmt = stmt.where(or_(Course.course_code.like(s), Course.course_name.like(s)))
    if filters.get("semester"):
        stmt = stmt.where(Course.semester == filters["semester"])
    if filters.get("teacher_id") is not None:
        stmt = stmt.where(Course.teacher_id == filters["teacher_id"])

    stmt = stmt.order_by(Course.id.desc())
    result = await paginate(db, stmt, page, size)

    items = []
    for c, cnt, tname in result["rows"]:
        items.append({
            "id": c.id, "course_code": c.course_code, "course_name": c.course_name,
            "credits": c.credits, "description": c.description, "teacher_id": c.teacher_id,
            "teacher_name": tname, "semester": c.semester, "max_capacity": c.max_capacity,
            "schedule_info": c.schedule_info, "enrolled_count": cnt, "is_active": c.is_active,
        })
    result["rows"] = items
    return result


async def get_course(db: AsyncSession, course_id: int) -> dict | None:
    sub = select(Enrollment.course_id, func.count(Enrollment.id).label("cnt")) \
        .where(Enrollment.status == "enrolled").group_by(Enrollment.course_id).subquery()

    stmt = (
        select(Course, func.coalesce(sub.c.cnt, 0).label("enrolled_count"), User.full_name.label("teacher_name"))
        .outerjoin(sub, Course.id == sub.c.course_id)
        .outerjoin(User, Course.teacher_id == User.id)
        .where(Course.id == course_id)
    )
    row = (await db.execute(stmt)).first()
    if row is None:
        return None
    c, cnt, tname = row
    return {
        "id": c.id, "course_code": c.course_code, "course_name": c.course_name,
        "credits": c.credits, "description": c.description, "teacher_id": c.teacher_id,
        "teacher_name": tname, "semester": c.semester, "max_capacity": c.max_capacity,
        "schedule_info": c.schedule_info, "enrolled_count": cnt, "is_active": c.is_active,
    }


async def create_course(db: AsyncSession, data: CourseCreate) -> dict:
    course = Course(**data.model_dump())
    db.add(course)
    await db.flush()
    return await get_course(db, course.id)


async def update_course(db: AsyncSession, course_id: int, data: CourseUpdate) -> dict | None:
    result = await db.execute(select(Course).where(Course.id == course_id))
    course = result.scalar_one_or_none()
    if course is None:
        return None

    update_data = data.model_dump(exclude_unset=True, exclude_none=True)
    for field, value in update_data.items():
        setattr(course, field, value)

    await db.flush()
    return await get_course(db, course_id)


async def delete_course(db: AsyncSession, course_id: int) -> bool:
    result = await db.execute(select(Course).where(Course.id == course_id))
    course = result.scalar_one_or_none()
    if course is None:
        return False
    course.is_active = False
    await db.flush()
    return True


async def get_course_students(db: AsyncSession, course_id: int, page: int, size: int) -> dict:
    from app.models.student import Student

    stmt = (
        select(Enrollment, User.full_name, Student.student_number, Student.department, Student.major)
        .join(User, Enrollment.student_id == User.id)
        .outerjoin(Student, User.id == Student.id)
        .where(Enrollment.course_id == course_id, Enrollment.status == "enrolled")
        .order_by(Enrollment.enrollment_date)
    )
    result = await paginate(db, stmt, page, size)
    items = []
    for e, name, sno, dept, maj in result["rows"]:
        items.append({
            "enrollment_id": e.id,
            "student_id": e.student_id,
            "student_name": name,
            "student_number": sno,
            "department": dept,
            "major": maj,
            "enrollment_date": str(e.enrollment_date),
        })
    result["rows"] = items
    return result
