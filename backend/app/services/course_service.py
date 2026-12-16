from sqlalchemy.orm import Session

from app.models.course import Course
from app.repositories import course_repo


def get_courses(db: Session) -> list[Course]:
    return course_repo.list_courses(db)
