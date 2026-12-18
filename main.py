from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List
import models, schemas
from database import engine, get_db

models.Base.metadata.create_all(bind=engine)
app = FastAPI()

@app.post("/students", response_model=schemas.StudentOut, status_code=201)
def create_student(student: schemas.StudentCreate, db: Session = Depends(get_db)):
    if db.query(models.Student).filter(models.Student.email == student.email).first():
        raise HTTPException(status_code=409, detail="Email already exists")
    db_student = models.Student(**student.model_dump())
    db.add(db_student)
    db.commit()
    db.refresh(db_student)
    return db_student

@app.get("/students", response_model=List[schemas.StudentOut])
def get_students(skip: int = Query(default=0, ge=0), limit: int = Query(default=10, le=100, gt=0), name: str = None, db: Session = Depends(get_db)):
    query = db.query(models.Student)
    if name:
        query = query.filter(models.Student.full_name.ilike(f"%{name}%"))
    return query.order_by(models.Student.student_id).offset(skip).limit(limit).all()

@app.get("/students/{student_id}", response_model=schemas.StudentOut)
def get_student(student_id: int, db: Session = Depends(get_db)):
    student = db.query(models.Student).filter(models.Student.student_id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return student


@app.patch("/students/{student_id}", response_model=schemas.StudentOut)
def update_student(student_id: int, student: schemas.StudentUpdate, db: Session = Depends(get_db)):
    db_student = db.query(models.Student).filter(models.Student.student_id == student_id).first()
    if not db_student:
        raise HTTPException(status_code=404, detail="Student not found")
    if student.email and student.email != db_student.email:
        if db.query(models.Student).filter(models.Student.email == student.email).first():
            raise HTTPException(status_code=409, detail="Email already exists")
    update_data = student.model_dump(exclude_unset=True)
    update_data = {k: v for k, v in update_data.items() if v is not None}
    for key, value in update_data.items():
        setattr(db_student, key, value)

    db.commit()
    db.refresh(db_student)
    return db_student

@app.delete("/students/{student_id}", status_code=204)
def delete_student(student_id: int, db: Session = Depends(get_db)):
    db_student = db.query(models.Student).filter(models.Student.student_id == student_id).first()
    if not db_student:
        raise HTTPException(status_code=404, detail="Student not found")
    db.query(models.Grade).filter(models.Grade.student_id == student_id).delete()
    db.delete(db_student)
    db.commit()
    return None

@app.post("/courses", response_model=schemas.CourseOut, status_code=201)
def create_course(course: schemas.CourseCreate, db: Session = Depends(get_db)):
    db_course = models.Course(**course.model_dump())
    db.add(db_course)
    db.commit()
    db.refresh(db_course)
    return db_course

@app.get("/courses", response_model=List[schemas.CourseOut])
def get_courses(skip: int = Query(default=0, ge=0), limit: int = Query(default=10, le=100, gt=0), name: str = None, db: Session = Depends(get_db)):
    query = db.query(models.Course)
    if name:
        query = query.filter(models.Course.course_name.ilike(f"%{name}%"))
    return query.order_by(models.Course.course_id).offset(skip).limit(limit).all()

@app.get("/courses/{course_id}", response_model=schemas.CourseOut)
def get_course(course_id: int, db: Session = Depends(get_db)):
    course = db.query(models.Course).filter(models.Course.course_id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    return course

@app.patch("/courses/{course_id}", response_model=schemas.CourseOut)
def update_course(course_id: int, course: schemas.CourseUpdate, db: Session = Depends(get_db)):
    db_course = db.query(models.Course).filter(models.Course.course_id == course_id).first()
    if not db_course:
        raise HTTPException(status_code=404, detail="Course not found")
    update_data = course.model_dump(exclude_unset=True)
    update_data = {k: v for k, v in update_data.items() if v is not None}
    for key, value in update_data.items():
        setattr(db_course, key, value)
    db.commit()
    db.refresh(db_course)
    return db_course

@app.delete("/courses/{course_id}", status_code=204)
def delete_course(course_id: int, db: Session = Depends(get_db)):
    db_course = db.query(models.Course).filter(models.Course.course_id == course_id).first()
    if not db_course:
        raise HTTPException(status_code=404, detail="Course not found")
    if db.query(models.Grade).filter(models.Grade.course_id == course_id).first():
        raise HTTPException(status_code=409, detail="Course has grades; delete them first")
    db.delete(db_course)
    db.commit()
    return None

@app.post("/grades", response_model=schemas.GradeOut, status_code=201)
def create_grade(grade: schemas.GradeCreate, db: Session = Depends(get_db)):
    if not db.query(models.Student).filter(models.Student.student_id == grade.student_id).first():
        raise HTTPException(status_code=400, detail="Unknown student_id")
    if not db.query(models.Course).filter(models.Course.course_id == grade.course_id).first():
        raise HTTPException(status_code=400, detail="Unknown course_id")
    if db.query(models.Grade).filter(models.Grade.student_id == grade.student_id, models.Grade.course_id == grade.course_id).first():
        raise HTTPException(status_code=409, detail="Student already has a grade for this course")
    db_grade = models.Grade(**grade.model_dump())
    db.add(db_grade)
    db.commit()
    db.refresh(db_grade)
    return db_grade

@app.get("/students/{student_id}/grades", response_model=List[schemas.GradeOut])
def get_student_grades(student_id: int, db: Session = Depends(get_db)):
    if not db.query(models.Student).filter(models.Student.student_id == student_id).first():
        raise HTTPException(status_code=404, detail="Student not found")
    return db.query(models.Grade).filter(models.Grade.student_id == student_id).all()

@app.patch("/grades/{grade_id}", response_model=schemas.GradeOut)
def update_grade(grade_id: int, grade: schemas.GradeUpdate, db: Session = Depends(get_db)):
    db_grade = db.query(models.Grade).filter(models.Grade.grade_id == grade_id).first()
    if not db_grade:
        raise HTTPException(status_code=404, detail="Grade not found")
    db_grade.grade = grade.grade
    db.commit()
    db.refresh(db_grade)
    return db_grade

@app.delete("/grades/{grade_id}", status_code=204)
def delete_grade(grade_id: int, db: Session = Depends(get_db)):
    db_grade = db.query(models.Grade).filter(models.Grade.grade_id == grade_id).first()
    if not db_grade:
        raise HTTPException(status_code=404, detail="Grade not found")
    db.delete(db_grade)
    db.commit()
    return None

@app.get("/reports/student-averages", response_model=List[schemas.StudentAverage])
def get_student_averages(db: Session = Depends(get_db)):
    rows = (
        db.query(
            models.Student.student_id,
            models.Student.full_name,
            func.round(func.avg(models.Grade.grade), 2).label("average_grade"),
            func.count(models.Grade.grade_id).label("courses_taken"),
        )
        .join(models.Grade, models.Grade.student_id == models.Student.student_id)
        .group_by(models.Student.student_id, models.Student.full_name)
        .order_by(models.Student.student_id)
        .all()
    )
    return [{"student_id": r[0], "full_name": r[1], "average_grade": r[2], "courses_taken": r[3]} for r in rows]

@app.get("/reports/course-averages", response_model=List[schemas.CourseAverage])
def get_course_averages(db: Session = Depends(get_db)):
    rows = (
        db.query(
            models.Course.course_id,
            models.Course.course_name,
            func.round(func.avg(models.Grade.grade), 2).label("average_grade"),
            func.count(models.Grade.grade_id).label("students_graded"),
        )
        .join(models.Grade, models.Grade.course_id == models.Course.course_id)
        .group_by(models.Course.course_id, models.Course.course_name)
        .order_by(models.Course.course_id)
        .all()
    )
    return [{"course_id": r[0], "course_name": r[1], "average_grade": r[2], "students_graded": r[3]} for r in rows]