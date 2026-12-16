from sqlalchemy.orm import Session

from app.models.course import Course


def list_courses(db: Session) -> list[Course]:
    return list(db.query(Course).order_by(Course.title).all())
