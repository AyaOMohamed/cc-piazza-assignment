from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app import models
from app.schemas.user import UserCreate, UserResponse, UserLogin, TokenResponse
from app.database import get_db
from app.security import create_access_token, hash_password, verify_password

router = APIRouter()


@router.post("/register", response_model=UserResponse, status_code=201)
def register(user: UserCreate, db: Session = Depends(get_db)):
    existing_email = (
        db.query(models.User).filter(models.User.email == user.email).first()
    )
    if existing_email is not None:
        raise HTTPException(
            status_code=409, detail="Email address is already registered"
        )

    existing_username = (
        db.query(models.User).filter(models.User.username == user.username).first()
    )
    if existing_username is not None:
        raise HTTPException(status_code=409, detail="Username is already registered")

    # Create a database user.
    # The password is hashed before it is stored.
    db_user = models.User(
        username=user.username,
        email=user.email,
        hashed_password=hash_password(user.password),
    )

    # Add the new user to db
    db.add(db_user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409, detail="Email or username already registered"
        )
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(status_code=500, detail="Could not register user")
    # Ensure the returned user reflects the persisted database state.
    db.refresh(db_user)
    return db_user


@router.post("/login", response_model=TokenResponse, status_code=200)
def login(user_login: UserLogin, db: Session = Depends(get_db)):
    # Find the user by email.
    user = db.query(models.User).filter(models.User.email == user_login.email).first()

    if user is None:
        raise HTTPException(status_code=401, detail="Invalid email or password")

    # Compare the submitted password with the stored hash.
    if not verify_password(user_login.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    # Put the user's email in the token subject.
    token = create_access_token({"sub": user.email})
    return {"access_token": token, "token_type": "bearer"}
