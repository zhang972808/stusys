from pydantic import BaseModel


class CourseCreate(BaseModel):
    course_code: str
    course_name: str
    credits: float
    description: str | None = None
    teacher_id: int | None = None
    semester: str
    max_capacity: int = 30
    schedule_info: str | None = None


class CourseUpdate(BaseModel):
    course_name: str | None = None
    credits: float | None = None
    description: str | None = None
    teacher_id: int | None = None
    semester: str | None = None
    max_capacity: int | None = None
    schedule_info: str | None = None


class CourseOut(BaseModel):
    id: int
    course_code: str
    course_name: str
    credits: float
    description: str | None = None
    teacher_id: int | None = None
    teacher_name: str | None = None
    semester: str
    max_capacity: int
    schedule_info: str | None = None
    enrolled_count: int = 0
    is_active: bool

    model_config = {"from_attributes": True}


class CourseFilter(BaseModel):
    search: str | None = None
    semester: str | None = None
    teacher_id: int | None = None
    page: int = 1
    size: int = 20
