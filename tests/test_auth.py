import pytest


@pytest.mark.asyncio
async def test_login_success(client, admin_user):
    response = await client.post("/api/auth/login", json={
        "username": "admin", "password": "admin123"
    })
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_login_wrong_password(client, admin_user):
    response = await client.post("/api/auth/login", json={
        "username": "admin", "password": "wrong"
    })
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_me(client, admin_user):
    response = await client.get("/api/auth/me", headers=admin_user["headers"])
    assert response.status_code == 200
    data = response.json()
    assert data["username"] == "admin"
    assert data["role"] == "admin"


@pytest.mark.asyncio
async def test_get_me_unauthorized(client):
    response = await client.get("/api/auth/me")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_register_student(client, admin_user):
    response = await client.post("/api/auth/register", headers=admin_user["headers"], json={
        "username": "newstudent",
        "password": "pass123",
        "email": "new@sims.com",
        "full_name": "新同学",
        "role": "student",
        "student_number": "S2024002",
        "class_name": "计科2402",
        "department": "计算机系",
        "major": "软件工程",
        "enrollment_year": 2024,
    })
    assert response.status_code == 200
    data = response.json()
    assert data["username"] == "newstudent"


@pytest.mark.asyncio
async def test_register_unauthorized(client, teacher_user):
    response = await client.post("/api/auth/register", headers=teacher_user["headers"], json={
        "username": "bad", "password": "pass", "email": "bad@sims.com",
        "full_name": "Bad", "role": "student",
    })
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_update_me(client, admin_user):
    response = await client.put("/api/auth/me", headers=admin_user["headers"], json={
        "full_name": "管理员New"
    })
    assert response.status_code == 200
    assert response.json()["full_name"] == "管理员New"
