import os

from sqlalchemy import select

from app.database import Base, engine, SessionLocal
from app.models import User, Role, Permission
from app.permissions import ROLE_PERMISSIONS
from app.security import hash_password


def seed_database():
    Base.metadata.create_all(bind=engine)

    with SessionLocal() as db:

        for role_name, permission_names in ROLE_PERMISSIONS.items():

            role = db.scalar(
                select(Role).where(Role.name == role_name)
            )

            if role is None:
                role = Role(name=role_name)
                db.add(role)
                db.flush()

            permissions = []

            for permission_name in sorted(permission_names):

                permission = db.scalar(
                    select(Permission).where(
                        Permission.name == permission_name
                    )
                )

                if permission is None:
                    permission = Permission(
                        name=permission_name
                    )
                    db.add(permission)
                    db.flush()

                permissions.append(permission)

            role.permissions = permissions

        db.commit()

        admin_email = os.getenv("ADMIN_EMAIL")
        admin_password = os.getenv("ADMIN_PASSWORD")

        if bool(admin_email) != bool(admin_password):
            raise ValueError(
                "Provide both ADMIN_EMAIL and ADMIN_PASSWORD"
            )

        if admin_email and admin_password:

            if len(admin_password) < 12:
                raise ValueError(
                    "Admin password must have at least 12 characters"
                )

            admin_email = admin_email.lower()

            existing = db.scalar(
                select(User).where(User.email == admin_email)
            )

            if existing is None:

                admin_role = db.scalar(
                    select(Role).where(Role.name == "admin")
                )

                admin = User(
                    name="Administrator",
                    email=admin_email,
                    password_hash=hash_password(admin_password),
                    role=admin_role
                )

                db.add(admin)
                db.commit()

                print("Initial administrator created")

            elif existing.role.name != "admin":
                raise ValueError(
                    "Bootstrap email belongs to a non-admin user"
                )

        print("Database initialization completed")


if __name__ == "__main__":
    seed_database()
