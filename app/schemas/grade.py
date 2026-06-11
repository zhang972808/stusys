from pydantic import BaseModel


class GradeCreate(BaseModel):
    enrollment_id: int
    score: float


class GradeUpdate(BaseModel):
    score: float


class GradeOut(BaseModel):
    id: int
    enrollment_id: int
    student_id: int | None = None
    student_name: str | None = None
    course_code: str | None = None
    course_name: str | None = None
    credits: float | None = None
    semester: str | None = None
    score: float | None = None
    grade_point: float | None = None
    grade_letter: str | None = None
    remarks: str | None = None
    recorded_at: str | None = None

    model_config = {"from_attributes": True}


class GpaResponse(BaseModel):
    student_id: int
    student_name: str
    cumulative_gpa: float | None
    total_credits: float
    earned_points: float
    course_count: int
    details: list[GradeOut]


class GradeSummaryOut(BaseModel):
    student_id: int
    student_name: str
    cumulative_gpa: float | None
    total_credits: float
    course_count: int
    grades: list[GradeOut]
