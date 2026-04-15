from fastapi import FastAPI, Depends, HTTPException, Form, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
import models
from jose import jwt, JWTError

import os
import uuid

from database import Base, engine, SessionLocal
import models, schemas
from schemas import SignupRequest, LoginRequest, EmployeeOut
from auth import hash_password, verify_password, create_access_token

# -----------------------------
# CONFIG
# -----------------------------
SECRET_KEY = "your_secret_key"
ALGORITHM = "HS256"

Base.metadata.create_all(bind=engine)

app = FastAPI()

security = HTTPBearer()

# -----------------------------
# CORS
# -----------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------------
# DB SESSION
# -----------------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# -----------------------------
# JWT USER
# -----------------------------
def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        token = credentials.credentials
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])

        username = payload.get("sub")
        role = payload.get("role")

        if not username:
            raise HTTPException(status_code=401, detail="Invalid token")

        return {"username": username, "role": role}

    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

# -----------------------------
# HOME
# -----------------------------
@app.get("/")
def home():
    return {"message": "Backend is working"}

# -----------------------------
# SIGNUP
# -----------------------------
@app.post("/signup")
def signup(user: SignupRequest, db: Session = Depends(get_db)):

    existing_user = db.query(models.Employee).filter(
        (models.Employee.username == user.username) |
        (models.Employee.email == user.email)
    ).first()

    if existing_user:
        raise HTTPException(status_code=400, detail="User already exists")

    hashed_pw = hash_password(user.password)

    new_user = models.Employee(
        username=user.username,
        email=user.email,
        hashed_password=hashed_pw,
        role="user"
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {"message": "User created successfully"}

# -----------------------------
# LOGIN
# -----------------------------
@app.post("/login")
def login(user: LoginRequest, db: Session = Depends(get_db)):

    db_user = db.query(models.Employee).filter(
        models.Employee.username == user.username
    ).first()

    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")

    if not verify_password(user.password, db_user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_access_token({
        "sub": db_user.username,
        "role": db_user.role
    })

    return {
        "access_token": token,
        "token_type": "bearer",
        "role": db_user.role
    }

# -----------------------------
# PROFILE
# -----------------------------
@app.get("/me", response_model=EmployeeOut)
def get_my_profile(
    db: Session = Depends(get_db),
    user=Depends(get_current_user)
):
    db_user = db.query(models.Employee).filter(
        models.Employee.username == user["username"]
    ).first()

    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")

    return EmployeeOut(
        username=db_user.username,
        email=db_user.email,
        role=db_user.role
    )

# -----------------------------
# FEEDBACK (FIXED - FORM + FILE UPLOAD)
# -----------------------------
@app.post("/feedback")
def create_feedback(
    name: str = Form(...),
    email: str = Form(...),
    rating: str = Form(...),
    category: str = Form(...),
    message: str = Form(...),
    db: Session = Depends(get_db)
):
    new_feedback = models.Feedback(
        name=name,
        email=email,
        rating=rating,
        category=category,
        message=message
    )

    db.add(new_feedback)
    db.commit()   # 🔴 MUST BE HERE
    db.refresh(new_feedback)

    return new_feedback

# -----------------------------
# GET ALL FEEDBACK
# -----------------------------
@app.get("/feedback")
def get_feedback(db: Session = Depends(get_db)):
    return db.query(models.Feedback).all()