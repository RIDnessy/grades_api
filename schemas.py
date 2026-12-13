from pydantic import BaseModel, EmailStr, Field, ConfigDict
from datetime import date
from typing import Optional

class StudentCreate(BaseModel):
    full_name: str
    email: EmailStr
    birth_date: Optional[date] = None

class StudentUpdate(BaseModel):
    full_name: Optional[str] = None
    email: Optional[EmailStr] = None
    birth_date: Optional[date] = None

class StudentOut(BaseModel):
    student_id: int
    full_name: str
    email: str
    birth_date: Optional[date] = None
    enrollment_date: date
    model_config = ConfigDict(from_attributes=True)

class CourseCreate(BaseModel):
    course_name: str
    instructor_name: str
    credits: int = Field(gt=0)

class CourseUpdate(BaseModel):
    course_name: Optional[str] = None
    instructor_name: Optional[str] = None
    credits: Optional[int] = Field(default=None, gt=0)

class CourseOut(BaseModel):
    course_id: int
    course_name: str
    instructor_name: str
    credits: int
    model_config = ConfigDict(from_attributes=True)

class GradeCreate(BaseModel):
    student_id: int
    course_id: int
    grade: float = Field(ge=0, le=100)

class GradeUpdate(BaseModel):
    grade: float = Field(ge=0, le=100)

class GradeOut(BaseModel):
    grade_id: int
    student_id: int
    course_id: int
    grade: float
    model_config = ConfigDict(from_attributes=True)

class StudentAverage(BaseModel):
    student_id: int
    full_name: str
    average_grade: float
    courses_taken: int
    model_config = ConfigDict(from_attributes=True)

class CourseAverage(BaseModel):
    course_id: int
    course_name: str
    average_grade: float
    students_graded: int
    model_config = ConfigDict(from_attributes=True)