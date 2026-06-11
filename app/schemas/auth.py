from pydantic import BaseModel, EmailStr


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class RegisterRequest(BaseModel):
    username: str
    password: str
    email: EmailStr
    full_name: str
    role: str  # student, teacher, admin
    # student-specific fields (required when role=student)
    student_number: str | None = None
    class_name: str | None = None
    department: str | None = None
    major: str | None = None
    enrollment_year: int | None = None
    # teacher-specific fields (required when role=teacher)
    teacher_number: str | None = None
    title: str | None = None


class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    full_name: str
    role: str
    is_active: bool

    model_config = {"from_attributes": True}


class UserUpdateRequest(BaseModel):
    email: EmailStr | None = None
    full_name: str | None = None
    password: str | None = None
