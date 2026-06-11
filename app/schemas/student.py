from pydantic import BaseModel, EmailStr


class StudentBase(BaseModel):
    student_number: str
    class_name: str
    department: str
    major: str
    enrollment_year: int


class StudentCreate(StudentBase):
    username: str
    password: str
    email: EmailStr
    full_name: str


class StudentUpdate(BaseModel):
    full_name: str | None = None
    email: EmailStr | None = None
    class_name: str | None = None
    department: str | None = None
    major: str | None = None
    enrollment_year: int | None = None


class StudentOut(BaseModel):
    id: int
    username: str
    email: str
    full_name: str
    role: str
    is_active: bool
    student_number: str | None = None
    class_name: str | None = None
    department: str | None = None
    major: str | None = None
    enrollment_year: int | None = None

    model_config = {"from_attributes": True}


class StudentFilter(BaseModel):
    search: str | None = None
    department: str | None = None
    major: str | None = None
    enrollment_year: int | None = None
    page: int = 1
    size: int = 20
