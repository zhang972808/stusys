from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.student import Student
from app.models.user import User
from app.schemas.student import StudentCreate, StudentUpdate
from app.utils.pagination import paginate
from app.utils.security import hash_password


async def list_students(db: AsyncSession, filters: dict, page: int, size: int) -> dict:
    stmt = (
        select(User, Student)
        .join(Student, User.id == Student.id, isouter=True)
        .where(User.role == "student", User.is_active == True)
    )

    if filters.get("search"):
        s = f"%{filters['search']}%"
        stmt = stmt.where(
            or_(
                User.full_name.like(s),
                User.username.like(s),
                Student.student_number.like(s),
                Student.department.like(s),
                Student.major.like(s),
            )
        )
    if filters.get("department"):
        stmt = stmt.where(Student.department == filters["department"])
    if filters.get("major"):
        stmt = stmt.where(Student.major == filters["major"])
    if filters.get("enrollment_year"):
        stmt = stmt.where(Student.enrollment_year == filters["enrollment_year"])

    stmt = stmt.order_by(User.id.desc())
    result = await paginate(db, stmt, page, size)
    # Merge User+Student rows into dicts
    rows = []
    for u, s in result["rows"]:
        item = {
            "id": u.id,
            "username": u.username,
            "email": u.email,
            "full_name": u.full_name,
            "role": u.role,
            "is_active": u.is_active,
            "student_number": s.student_number if s else None,
            "class_name": s.class_name if s else None,
            "department": s.department if s else None,
            "major": s.major if s else None,
            "enrollment_year": s.enrollment_year if s else None,
        }
        rows.append(item)
    result["rows"] = rows
    return result


async def get_student(db: AsyncSession, student_id: int) -> dict | None:
    stmt = select(User, Student).join(Student, User.id == Student.id).where(User.id == student_id, User.role == "student", User.is_active == True)
    row = (await db.execute(stmt)).first()
    if row is None:
        return None
    u, s = row
    return {
        "id": u.id, "username": u.username, "email": u.email,
        "full_name": u.full_name, "role": u.role, "is_active": u.is_active,
        "student_number": s.student_number, "class_name": s.class_name,
        "department": s.department, "major": s.major, "enrollment_year": s.enrollment_year,
    }


async def create_student(db: AsyncSession, data: StudentCreate) -> dict:
    user = User(
        username=data.username,
        password_hash=hash_password(data.password),
        email=data.email,
        full_name=data.full_name,
        role="student",
    )
    db.add(user)
    await db.flush()

    student = Student(
        id=user.id,
        student_number=data.student_number,
        class_name=data.class_name,
        department=data.department,
        major=data.major,
        enrollment_year=data.enrollment_year,
    )
    db.add(student)
    await db.flush()

    return {
        "id": user.id, "username": user.username, "email": user.email,
        "full_name": user.full_name, "role": user.role, "is_active": user.is_active,
        "student_number": student.student_number, "class_name": student.class_name,
        "department": student.department, "major": student.major,
        "enrollment_year": student.enrollment_year,
    }


async def update_student(db: AsyncSession, student_id: int, data: StudentUpdate) -> dict | None:
    user_result = await db.execute(select(User).where(User.id == student_id, User.role == "student", User.is_active == True))
    user = user_result.scalar_one_or_none()
    if user is None:
        return None

    update_data = data.model_dump(exclude_unset=True, exclude_none=True)

    if "full_name" in update_data:
        user.full_name = update_data.pop("full_name")
    if "email" in update_data:
        user.email = update_data.pop("email")

    student_result = await db.execute(select(Student).where(Student.id == student_id))
    student = student_result.scalar_one_or_none()
    if student:
        for field in ["class_name", "department", "major", "enrollment_year"]:
            if field in update_data:
                setattr(student, field, update_data[field])

    await db.flush()
    return await get_student(db, student_id)


async def delete_student(db: AsyncSession, student_id: int) -> bool:
    result = await db.execute(select(User).where(User.id == student_id, User.role == "student", User.is_active == True))
    user = result.scalar_one_or_none()
    if user is None:
        return False
    user.is_active = False
    await db.flush()
    return True


async def get_student_enrollments(db: AsyncSession, student_id: int) -> list:
    from app.models.enrollment import Enrollment
    from app.models.course import Course

    stmt = (
        select(Enrollment, Course)
        .join(Course, Enrollment.course_id == Course.id)
        .where(Enrollment.student_id == student_id)
        .order_by(Enrollment.enrollment_date.desc())
    )
    rows = (await db.execute(stmt)).all()
    return [
        {
            "enrollment_id": e.id,
            "status": e.status,
            "enrollment_date": str(e.enrollment_date),
            "course_code": c.course_code,
            "course_name": c.course_name,
            "credits": c.credits,
            "semester": c.semester,
        }
        for e, c in rows
    ]


async def batch_import_students(db: AsyncSession, csv_content: str) -> dict:
    """Batch import students from CSV content.

    CSV columns: username,password,email,full_name,student_number,class_name,department,major,enrollment_year
    """
    import csv
    import io

    reader = csv.DictReader(io.StringIO(csv_content))
    if reader.fieldnames is None:
        return {"created": 0, "skipped": 0, "errors": ["无法解析 CSV 表头"]}

    created = 0
    skipped = 0
    errors = []

    for row_num, row in enumerate(reader, start=2):  # start=2 because row 1 is header
        username = (row.get("username") or "").strip()
        password = (row.get("password") or "").strip()
        email = (row.get("email") or "").strip()
        full_name = (row.get("full_name") or "").strip()
        student_number = (row.get("student_number") or "").strip()
        class_name = (row.get("class_name") or "").strip()
        department = (row.get("department") or "").strip()
        major = (row.get("major") or "").strip()
        enrollment_year_str = (row.get("enrollment_year") or "").strip()

        # Validate required fields
        if not all([username, password, email, full_name, student_number]):
            errors.append(f"第{row_num}行: 缺少必填字段 (username/password/email/full_name/student_number)")
            skipped += 1
            continue

        try:
            enrollment_year = int(enrollment_year_str) if enrollment_year_str else 0
        except ValueError:
            errors.append(f"第{row_num}行: 入学年份格式错误 '{enrollment_year_str}'")
            skipped += 1
            continue

        # Check for duplicate username
        existing_user = (await db.execute(
            select(User).where(User.username == username)
        )).scalar_one_or_none()
        if existing_user:
            errors.append(f"第{row_num}行: 用户名 '{username}' 已存在")
            skipped += 1
            continue

        # Check for duplicate student_number
        existing_student = (await db.execute(
            select(Student).where(Student.student_number == student_number)
        )).scalar_one_or_none()
        if existing_student:
            errors.append(f"第{row_num}行: 学号 '{student_number}' 已存在")
            skipped += 1
            continue

        try:
            user = User(
                username=username,
                password_hash=hash_password(password),
                email=email,
                full_name=full_name,
                role="student",
            )
            db.add(user)
            await db.flush()

            student = Student(
                id=user.id,
                student_number=student_number,
                class_name=class_name,
                department=department,
                major=major,
                enrollment_year=enrollment_year,
            )
            db.add(student)
            created += 1
        except Exception as e:
            errors.append(f"第{row_num}行: 创建失败 - {e}")
            skipped += 1

    await db.flush()
    return {"created": created, "skipped": skipped, "errors": errors}
