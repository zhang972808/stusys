from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.utils.security import create_access_token, hash_password, verify_password
from app.schemas.auth import RegisterRequest


async def authenticate_user(db: AsyncSession, username: str, password: str) -> User | None:
    stmt = select(User).where(User.username == username, User.is_active == True)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()
    if user is None or not verify_password(password, user.password_hash):
        return None
    return user


def create_token_for_user(user: User) -> str:
    return create_access_token(data={"sub": str(user.id), "role": user.role})


async def get_user_by_id(db: AsyncSession, user_id: int) -> User | None:
    result = await db.execute(select(User).where(User.id == user_id, User.is_active == True))
    return result.scalar_one_or_none()


async def create_user(db: AsyncSession, data: RegisterRequest) -> User:
    user = User(
        username=data.username,
        password_hash=hash_password(data.password),
        email=data.email,
        full_name=data.full_name,
        role=data.role,
    )
    db.add(user)
    await db.flush()

    if data.role == "student":
        from app.models.student import Student
        student = Student(
            id=user.id,
            student_number=data.student_number or "",
            class_name=data.class_name or "",
            department=data.department or "",
            major=data.major or "",
            enrollment_year=data.enrollment_year or 0,
        )
        db.add(student)

    elif data.role == "teacher":
        from app.models.teacher import Teacher
        teacher = Teacher(
            id=user.id,
            teacher_number=data.teacher_number or "",
            department=data.department or "",
            title=data.title or "",
        )
        db.add(teacher)

    await db.flush()
    return user


async def update_user_profile(db: AsyncSession, user: User, data: dict) -> User:
    if "email" in data and data["email"]:
        user.email = data["email"]
    if "full_name" in data and data["full_name"]:
        user.full_name = data["full_name"]
    if "password" in data and data["password"]:
        user.password_hash = hash_password(data["password"])
    await db.flush()
    return user
