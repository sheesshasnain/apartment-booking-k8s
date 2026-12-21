from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User, Role
from app.schemas import (
    UserCreate,
    UserOut,
    LoginIn,
    TokenOut,
    TokenVerifyOut,
    RoleUpdate,
    RoleOut,
)
from app.security import (
    hash_password,
    verify_password,
    create_access_token,
)
from app.dependencies import (
    get_current_user,
    get_permissions,
    require_permission,
)


app = FastAPI(
    title="Apartment Booking RBAC Service",
    version="1.0.0"
)


def serialize_user(user: User) -> UserOut:
    return UserOut(
        id=user.id,
        name=user.name,
        email=user.email,
        role=user.role.name
    )


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/ready")
def ready(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        db.execute(select(Role.id).limit(1))
        return {"status": "ready"}
    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="Database not ready"
        )


@app.post("/auth/register", response_model=UserOut, status_code=201)
def register(payload: UserCreate, db: Session = Depends(get_db)):
    email = payload.email.lower()

    existing = db.scalar(
        select(User).where(User.email == email)
    )

    if existing:
        raise HTTPException(409, "Email already registered")

    role = db.scalar(
        select(Role).where(Role.name == "user")
    )

    if role is None:
        raise HTTPException(503, "Roles not initialized")

    user = User(
        name=payload.name,
        email=email,
        password_hash=hash_password(payload.password),
        role=role
    )

    db.add(user)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Email already registered")

    db.refresh(user)

    return serialize_user(user)


@app.post("/auth/login", response_model=TokenOut)
def login(payload: LoginIn, db: Session = Depends(get_db)):
    user = db.scalar(
        select(User).where(
            User.email == payload.email.lower()
        )
    )

    if not user or not verify_password(
        payload.password, user.password_hash
    ):
        raise HTTPException(401, "Invalid email or password")

    return TokenOut(
        access_token=create_access_token(
            str(user.id),
            user.role.name
        )
    )


@app.get("/auth/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return serialize_user(user)


@app.post("/auth/verify", response_model=TokenVerifyOut)
def verify(user: User = Depends(get_current_user)):
    return TokenVerifyOut(
        user_id=user.id,
        role=user.role.name,
        permissions=get_permissions(user)
    )


@app.get("/auth/roles", response_model=list[RoleOut])
def list_roles(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_permission("roles:assign")
    )
):
    roles = db.scalars(select(Role)).all()

    return [
        RoleOut(
            id=role.id,
            name=role.name,
            permissions=sorted(
                p.name for p in role.permissions
            )
        )
        for role in roles
    ]


@app.get("/auth/users", response_model=list[UserOut])
def list_users(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_permission("users:manage")
    )
):
    users = db.scalars(select(User)).all()

    return [serialize_user(user) for user in users]


@app.put("/auth/users/{user_id}/role", response_model=UserOut)
def update_role(
    user_id: int,
    payload: RoleUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_permission("roles:assign")
    )
):
    user = db.get(User, user_id)

    if user is None:
        raise HTTPException(404, "User not found")

    if user.id == current_user.id:
        raise HTTPException(
            400, "Cannot change your own role"
        )

    role = db.scalar(
        select(Role).where(Role.name == payload.role)
    )

    if role is None:
        raise HTTPException(404, "Role not found")

    user.role = role

    db.commit()
    db.refresh(user)

    return serialize_user(user)
