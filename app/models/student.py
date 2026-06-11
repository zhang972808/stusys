from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Student(Base):
    __tablename__ = "students"

    id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    student_number: Mapped[str] = mapped_column(String(20), unique=True, nullable=False, index=True)
    class_name: Mapped[str] = mapped_column(String(50), nullable=False)
    department: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    major: Mapped[str] = mapped_column(String(100), nullable=False)
    enrollment_year: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
