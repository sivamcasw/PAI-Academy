"""Idempotent seed: role rows for the super admin + the super admin account itself."""
import bcrypt

from app.core.config import settings
from app.core.db import SessionLocal
from app.models.user import User, UserRole

ROLES = ["student", "trainer", "admin", "super_admin"]


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def run() -> None:
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.email == settings.super_admin_email).one_or_none()
        if user is None:
            user = User(
                email=settings.super_admin_email,
                password_hash=hash_password(settings.super_admin_password),
            )
            db.add(user)
            db.flush()

        existing_roles = {r.role for r in db.query(UserRole).filter(UserRole.user_id == user.id).all()}
        for role in ROLES:
            if role not in existing_roles:
                db.add(UserRole(user_id=user.id, role=role))

        db.commit()
        print(f"Seeded super admin '{settings.super_admin_email}' with roles {ROLES}.")
    finally:
        db.close()


if __name__ == "__main__":
    run()
