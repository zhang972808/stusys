import pytest


@pytest.mark.asyncio
async def test_dashboard_requires_admin(client, teacher_user):
    response = await client.get("/api/admin/dashboard", headers=teacher_user["headers"])
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_dashboard_stats(client, admin_user, student_user, teacher_user):
    response = await client.get("/api/admin/dashboard", headers=admin_user["headers"])
    assert response.status_code == 200
    data = response.json()
    assert data["total_students"] >= 1
    assert data["total_teachers"] >= 1
    assert isinstance(data["total_courses"], int)


@pytest.mark.asyncio
async def test_list_users(client, admin_user):
    response = await client.get("/api/admin/users", headers=admin_user["headers"])
    assert response.status_code == 200
    data = response.json()
    assert data["total"] >= 1  # at least admin_user
