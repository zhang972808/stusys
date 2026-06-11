from pydantic import BaseModel


class EnrollmentCreate(BaseModel):
    course_id: int


class EnrollmentUpdate(BaseModel):
    status: str  # enrolled, dropped, completed


class EnrollmentOut(BaseModel):
    id: int
    student_id: int
    student_name: str | None = None
    course_id: int
    course_code: str | None = None
    course_name: str | None = None
    semester: str | None = None
    credits: float | None = None
    enrollment_date: str | None = None
    status: str
    has_grade: bool = False

    model_config = {"from_attributes": True}
