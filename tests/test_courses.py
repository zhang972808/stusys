import pytest


@pytest.mark.asyncio
async def test_create_course(client, teacher_user):
    response = await client.post("/api/courses", headers=teacher_user["headers"], json={
        "course_code": "CS101",
        "course_name": "程序设计基础",
        "credits": 4.0,
        "semester": "2026-Spring",
        "teacher_id": teacher_user["user"].id,
        "max_capacity": 30,
    })
    assert response.status_code == 201
    data = response.json()
    assert data["course_code"] == "CS101"
    return data["id"]


@pytest.mark.asyncio
async def test_list_courses(client, teacher_user):
    # First create a course
    await client.post("/api/courses", headers=teacher_user["headers"], json={
        "course_code": "CS102",
        "course_name": "数据结构",
        "credits": 3.0,
        "semester": "2026-Spring",
        "teacher_id": teacher_user["user"].id,
    })
    response = await client.get("/api/courses", headers=teacher_user["headers"])
    assert response.status_code == 200
    data = response.json()
    assert data["total"] >= 1


@pytest.mark.asyncio
async def test_get_course(client, teacher_user):
    resp = await client.post("/api/courses", headers=teacher_user["headers"], json={
        "course_code": "CS103",
        "course_name": "操作系统",
        "credits": 4.0,
        "semester": "2026-Fall",
    })
    cid = resp.json()["id"]
    response = await client.get(f"/api/courses/{cid}", headers=teacher_user["headers"])
    assert response.status_code == 200
    assert response.json()["course_code"] == "CS103"


@pytest.mark.asyncio
async def test_update_course_teacher_owns(client, teacher_user):
    resp = await client.post("/api/courses", headers=teacher_user["headers"], json={
        "course_code": "CS104",
        "course_name": "数据库原理",
        "credits": 3.0,
        "semester": "2026-Spring",
        "teacher_id": teacher_user["user"].id,
    })
    cid = resp.json()["id"]
    response = await client.put(f"/api/courses/{cid}", headers=teacher_user["headers"], json={
        "course_name": "数据库系统原理",
    })
    assert response.status_code == 200
    assert response.json()["course_name"] == "数据库系统原理"


@pytest.mark.asyncio
async def test_course_not_found(client, teacher_user):
    response = await client.get("/api/courses/99999", headers=teacher_user["headers"])
    assert response.status_code == 404
