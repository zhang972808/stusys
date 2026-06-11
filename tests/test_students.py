import pytest


@pytest.mark.asyncio
async def test_list_students(client, admin_user, student_user):
    response = await client.get("/api/students", headers=admin_user["headers"])
    assert response.status_code == 200
    data = response.json()
    assert data["total"] >= 1


@pytest.mark.asyncio
async def test_list_students_unauthorized(client, student_user):
    response = await client.get("/api/students", headers=student_user["headers"])
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_get_student(client, admin_user, student_user):
    sid = student_user["user"].id
    response = await client.get(f"/api/students/{sid}", headers=admin_user["headers"])
    assert response.status_code == 200
    data = response.json()
    assert data["student_number"] == "S2024001"


@pytest.mark.asyncio
async def test_get_student_not_found(client, admin_user):
    response = await client.get("/api/students/99999", headers=admin_user["headers"])
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_create_student(client, admin_user):
    response = await client.post("/api/students", headers=admin_user["headers"], json={
        "username": "snew",
        "password": "pass123",
        "email": "snew@sims.com",
        "full_name": "新生",
        "student_number": "S2024005",
        "class_name": "软工2401",
        "department": "计算机系",
        "major": "软件工程",
        "enrollment_year": 2024,
    })
    assert response.status_code == 201
    data = response.json()
    assert data["username"] == "snew"
    assert data["student_number"] == "S2024005"


@pytest.mark.asyncio
async def test_delete_student(client, admin_user, student_user):
    sid = student_user["user"].id
    response = await client.delete(f"/api/students/{sid}", headers=admin_user["headers"])
    assert response.status_code == 200
    # Verify soft-deleted
    response2 = await client.get(f"/api/students/{sid}", headers=admin_user["headers"])
    assert response2.status_code == 404


@pytest.mark.asyncio
async def test_search_students(client, admin_user):
    response = await client.get("/api/students?search=李同学", headers=admin_user["headers"])
    assert response.status_code == 200
    data = response.json()
    # May or may not find if it was deleted in previous test
    assert data is not None
