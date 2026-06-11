from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.course import Course
from app.models.enrollment import Enrollment
from app.models.grade import Grade
from app.models.user import User
from app.utils.grade_calculator import GpaResult, calculate_gpa, score_to_grade
from app.utils.pagination import paginate


async def list_grades(db: AsyncSession, user: User, filters: dict, page: int, size: int) -> dict:
    stmt = (
        select(Grade, Enrollment, Course, User.full_name.label("student_name"))
        .join(Enrollment, Grade.enrollment_id == Enrollment.id)
        .join(Course, Enrollment.course_id == Course.id)
        .join(User, Enrollment.student_id == User.id)
    )

    if user.role == "student":
        stmt = stmt.where(Enrollment.student_id == user.id)
    elif user.role == "teacher":
        stmt = stmt.where(Course.teacher_id == user.id)

    if filters.get("student_id"):
        stmt = stmt.where(Enrollment.student_id == filters["student_id"])
    if filters.get("course_id"):
        stmt = stmt.where(Enrollment.course_id == filters["course_id"])
    if filters.get("semester"):
        stmt = stmt.where(Course.semester == filters["semester"])

    stmt = stmt.order_by(Grade.created_at.desc())
    result = await paginate(db, stmt, page, size)

    items = []
    for g, e, c, sname in result["rows"]:
        items.append({
            "id": g.id, "enrollment_id": g.enrollment_id,
            "student_id": e.student_id, "student_name": sname,
            "course_code": c.course_code, "course_name": c.course_name,
            "credits": c.credits, "semester": c.semester,
            "score": g.score, "grade_point": g.grade_point,
            "grade_letter": g.grade_letter, "remarks": g.remarks,
            "recorded_at": str(g.created_at),
        })
    result["rows"] = items
    return result


async def get_enrollment_for_grading(db: AsyncSession, enrollment_id: int, teacher_id: int) -> tuple | None:
    stmt = (
        select(Enrollment, Course, User.full_name.label("student_name"))
        .join(Course, Enrollment.course_id == Course.id)
        .join(User, Enrollment.student_id == User.id)
        .where(Enrollment.id == enrollment_id, Enrollment.status == "enrolled")
    )
    row = (await db.execute(stmt)).first()
    if row is None:
        return None
    e, c, sname = row
    if c.teacher_id != teacher_id:
        return None
    return e, c, sname


async def enter_grade(db: AsyncSession, enrollment_id: int, score: float, teacher_id: int) -> tuple[dict | None, str | None]:
    row = await get_enrollment_for_grading(db, enrollment_id, teacher_id)
    if row is None:
        return None, "选课记录不存在或您不是该课程的授课教师"

    e, c, sname = row

    existing = (await db.execute(select(Grade).where(Grade.enrollment_id == enrollment_id))).scalar_one_or_none()
    if existing:
        return None, "该学生已有成绩，请使用修改功能"

    letter, point = score_to_grade(score)
    grade = Grade(
        enrollment_id=enrollment_id,
        score=score,
        grade_point=point,
        grade_letter=letter,
        recorded_by=teacher_id,
    )
    db.add(grade)
    # Auto-complete enrollment
    e.status = "completed"
    await db.flush()

    return {
        "id": grade.id, "enrollment_id": grade.enrollment_id,
        "student_id": e.student_id, "student_name": sname,
        "course_code": c.course_code, "course_name": c.course_name,
        "credits": c.credits, "semester": c.semester,
        "score": grade.score, "grade_point": grade.grade_point,
        "grade_letter": grade.grade_letter, "remarks": grade.remarks,
        "recorded_at": str(grade.created_at),
    }, None


async def update_grade(db: AsyncSession, grade_id: int, score: float, teacher_id: int) -> tuple[dict | None, str | None]:
    grade = (await db.execute(select(Grade).where(Grade.id == grade_id))).scalar_one_or_none()
    if grade is None:
        return None, "成绩记录不存在"

    # Verify ownership
    enrollment = (await db.execute(select(Enrollment).where(Enrollment.id == grade.enrollment_id))).scalar_one()
    course = (await db.execute(select(Course).where(Course.id == enrollment.course_id))).scalar_one()
    if course.teacher_id != teacher_id:
        return None, "您不是该课程的授课教师"

    letter, point = score_to_grade(score)
    grade.score = score
    grade.grade_point = point
    grade.grade_letter = letter
    await db.flush()

    return {
        "id": grade.id, "enrollment_id": grade.enrollment_id,
        "score": grade.score, "grade_point": grade.grade_point,
        "grade_letter": grade.grade_letter,
    }, None


async def get_student_gpa(db: AsyncSession, student_id: int, semester: str | None = None) -> dict:
    user = (await db.execute(select(User).where(User.id == student_id))).scalar_one_or_none()
    if user is None:
        return None

    stmt = (
        select(Grade, Course, Enrollment)
        .join(Enrollment, Grade.enrollment_id == Enrollment.id)
        .join(Course, Enrollment.course_id == Course.id)
        .where(Enrollment.student_id == student_id, Enrollment.status == "completed")
    )
    if semester:
        stmt = stmt.where(Course.semester == semester)

    rows = (await db.execute(stmt)).all()

    details = []
    gpa_data = []
    for g, c, e in rows:
        details.append({
            "id": g.id, "enrollment_id": g.enrollment_id,
            "course_code": c.course_code, "course_name": c.course_name,
            "credits": c.credits, "semester": c.semester,
            "score": g.score, "grade_point": g.grade_point,
            "grade_letter": g.grade_letter,
        })
        gpa_data.append((g.grade_point, c.credits))

    gpa = calculate_gpa(gpa_data)

    return {
        "student_id": student_id,
        "student_name": user.full_name,
        "cumulative_gpa": gpa.cumulative_gpa,
        "total_credits": gpa.total_credits,
        "earned_points": gpa.earned_points,
        "course_count": gpa.course_count,
        "details": details,
    }
