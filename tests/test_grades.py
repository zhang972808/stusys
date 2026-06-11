import pytest
import pytest_asyncio


@pytest_asyncio.fixture
async def enrolled_course(client, teacher_user, student_user):
    # Create course
    resp = await client.post("/api/courses", headers=teacher_user["headers"], json={
        "course_code": "GRD101",
        "course_name": "成绩测试课",
        "credits": 3.0,
        "semester": "2026-Spring",
        "teacher_id": teacher_user["user"].id,
    })
    cid = resp.json()["id"]
    # Enroll student
    resp2 = await client.post("/api/enrollments", headers=student_user["headers"], json={
        "course_id": cid
    })
    return resp2.json()["id"]


@pytest.mark.asyncio
async def test_enter_grade(client, teacher_user, student_user, enrolled_course):
    resp = await client.post("/api/grades", headers=teacher_user["headers"], json={
        "enrollment_id": enrolled_course,
        "score": 90.0,
    })
    assert resp.status_code == 201
    data = resp.json()
    assert data["score"] == 90.0
    assert data["grade_letter"] == "A"
    assert data["grade_point"] == 4.0


@pytest.mark.asyncio
async def test_enter_grade_score_85(client, teacher_user, student_user):
    # Need new enrollment
    resp_c = await client.post("/api/courses", headers=teacher_user["headers"], json={
        "course_code": "GRD102",
        "course_name": "成绩测试课2",
        "credits": 2.0,
        "semester": "2026-Spring",
        "teacher_id": teacher_user["user"].id,
    })
    cid = resp_c.json()["id"]
    resp_e = await client.post("/api/enrollments", headers=student_user["headers"], json={"course_id": cid})
    eid = resp_e.json()["id"]

    resp = await client.post("/api/grades", headers=teacher_user["headers"], json={
        "enrollment_id": eid, "score": 85.0,
    })
    assert resp.status_code == 201
    data = resp.json()
    assert data["grade_letter"] == "A-"
    assert data["grade_point"] == 3.7


@pytest.mark.asyncio
async def test_enter_grade_not_course_teacher(client, teacher_user, student_user):
    # Create course by a different teacher approach - use admin to create
    resp_c = await client.post("/api/courses", headers=teacher_user["headers"], json={
        "course_code": "GRD103",
        "course_name": "成绩测试课3",
        "credits": 3.0,
        "semester": "2026-Spring",
    })
    cid = resp_c.json()["id"]
    resp_e = await client.post("/api/enrollments", headers=student_user["headers"], json={"course_id": cid})
    eid = resp_e.json()["id"]

    # teacher_user is not the course's teacher (course has no teacher)
    resp = await client.post("/api/grades", headers=teacher_user["headers"], json={
        "enrollment_id": eid, "score": 80.0,
    })
    assert resp.status_code == 400  # teacher doesn't own this course


@pytest.mark.asyncio
async def test_get_gpa(client, student_user, teacher_user, enrolled_course):
    await client.post("/api/grades", headers=teacher_user["headers"], json={
        "enrollment_id": enrolled_course, "score": 90.0,
    })

    sid = student_user["user"].id
    resp = await client.get(f"/api/grades/gpa/{sid}", headers=student_user["headers"])
    assert resp.status_code == 200
    data = resp.json()
    assert data["student_name"] == "李同学"
    assert data["cumulative_gpa"] == 4.0
    assert data["total_credits"] == 3.0
    assert data["course_count"] == 1


@pytest.mark.asyncio
async def test_student_cannot_see_others_gpa(client, student_user, admin_user):
    sid = admin_user["user"].id  # admin is not a student
    resp = await client.get(f"/api/grades/gpa/{sid}", headers=student_user["headers"])
    assert resp.status_code == 403
