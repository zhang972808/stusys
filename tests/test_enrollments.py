import pytest
import pytest_asyncio


@pytest_asyncio.fixture
async def setup_course(client, teacher_user):
    resp = await client.post("/api/courses", headers=teacher_user["headers"], json={
        "course_code": "ENR101",
        "course_name": "测试课程",
        "credits": 3.0,
        "semester": "2026-Spring",
        "teacher_id": teacher_user["user"].id,
        "max_capacity": 2,
    })
    return resp.json()["id"]


@pytest.mark.asyncio
async def test_enroll_success(client, student_user, setup_course):
    resp = await client.post("/api/enrollments", headers=student_user["headers"], json={
        "course_id": setup_course
    })
    assert resp.status_code == 201
    data = resp.json()
    assert data["course_id"] == setup_course
    assert data["status"] == "enrolled"


@pytest.mark.asyncio
async def test_enroll_duplicate(client, student_user, setup_course):
    # First enrollment
    await client.post("/api/enrollments", headers=student_user["headers"], json={
        "course_id": setup_course
    })
    # Duplicate
    resp2 = await client.post("/api/enrollments", headers=student_user["headers"], json={
        "course_id": setup_course
    })
    assert resp2.status_code == 409


@pytest.mark.asyncio
async def test_enroll_requires_student_role(client, admin_user, setup_course):
    resp = await client.post("/api/enrollments", headers=admin_user["headers"], json={
        "course_id": setup_course
    })
    assert resp.status_code == 403


@pytest.mark.asyncio
async def test_drop_enrollment(client, student_user, setup_course):
    resp = await client.post("/api/enrollments", headers=student_user["headers"], json={
        "course_id": setup_course
    })
    eid = resp.json()["id"]

    drop_resp = await client.delete(f"/api/enrollments/{eid}", headers=student_user["headers"])
    assert drop_resp.status_code == 200
