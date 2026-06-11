import asyncio

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.database import Base, get_db
from app.main import app
from app.utils.security import create_access_token, hash_password

TEST_DB_URL = "sqlite+aiosqlite://"


@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture(autouse=True)
async def setup_db():
    engine = create_async_engine(TEST_DB_URL, echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    test_sessionmaker = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async def override_get_db():
        async with test_sessionmaker() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise

    app.dependency_overrides[get_db] = override_get_db
    app.state.engine = engine

    yield

    app.dependency_overrides.clear()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()


@pytest_asyncio.fixture
async def client(setup_db):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest_asyncio.fixture
async def admin_user(client):
    from app.models.user import User
    engine = app.state.engine
    sessionmaker = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with sessionmaker() as db:
        user = User(
            username="admin",
            password_hash=hash_password("admin123"),
            email="admin@sims.com",
            full_name="系统管理员",
            role="admin",
        )
        db.add(user)
        await db.commit()
        token = create_access_token({"sub": str(user.id), "role": user.role})
    return {"user": user, "token": token, "headers": {"Authorization": f"Bearer {token}"}}


@pytest_asyncio.fixture
async def teacher_user(client):
    from app.models.user import User
    from app.models.teacher import Teacher
    engine = app.state.engine
    sessionmaker = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with sessionmaker() as db:
        user = User(
            username="teacher1",
            password_hash=hash_password("teacher123"),
            email="teacher1@sims.com",
            full_name="张老师",
            role="teacher",
        )
        db.add(user)
        await db.flush()
        teacher = Teacher(id=user.id, teacher_number="T001", department="计算机系", title="教授")
        db.add(teacher)
        await db.commit()
        token = create_access_token({"sub": str(user.id), "role": user.role})
    return {"user": user, "token": token, "headers": {"Authorization": f"Bearer {token}"}}


@pytest_asyncio.fixture
async def student_user(client):
    from app.models.user import User
    from app.models.student import Student
    engine = app.state.engine
    sessionmaker = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with sessionmaker() as db:
        user = User(
            username="student1",
            password_hash=hash_password("student123"),
            email="student1@sims.com",
            full_name="李同学",
            role="student",
        )
        db.add(user)
        await db.flush()
        student = Student(
            id=user.id, student_number="S2024001", class_name="计科2401",
            department="计算机系", major="计算机科学与技术", enrollment_year=2024
        )
        db.add(student)
        await db.commit()
        token = create_access_token({"sub": str(user.id), "role": user.role})
    return {"user": user, "token": token, "headers": {"Authorization": f"Bearer {token}"}}
