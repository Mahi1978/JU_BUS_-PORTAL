from fastapi import FastAPI, Depends, HTTPException, status, Header
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta, timezone
from jose import JWTError, jwt
from passlib.context import CryptContext

from backend import models, schemas, crud, database

# ==========================================
# CONFIGURATION
# ==========================================
SECRET_KEY = "JU_TRANSPORT_SECRET_KEY"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 600  # 10 hours

# Create Database Tables
models.Base.metadata.create_all(bind=database.engine)

# Initialize FastAPI
app = FastAPI(title="JU Transport Management System")

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==========================================
# JWT TOKEN UTILITIES
# ==========================================
def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def get_current_user(authorization: Optional[str] = Header(None), db: Session = Depends(database.get_db)):
    if not authorization:
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    try:
        parts = authorization.split(" ")
        if len(parts) != 2 or parts[0].lower() != "bearer":
            raise ValueError("Invalid header format")
        token = parts[1]
        
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise ValueError("Token missing subject")
    except (JWTError, ValueError):
        raise HTTPException(status_code=401, detail="Could not validate credentials")
    
    user = crud.get_user_by_id(db, user_id=int(user_id))
    if user is None:
        raise HTTPException(status_code=401, detail="User not found")
    return user

# ==========================================
# AUTHENTICATION ENDPOINTS
# ==========================================
@app.post("/api/auth/signup", response_model=schemas.TokenResponse)
def signup(user: schemas.UserSignup, db: Session = Depends(database.get_db)):
    if crud.get_user_by_email(db, user.email):
        raise HTTPException(status_code=400, detail="Email already registered")
    
    if user.role == "admin" and not user.email.endswith("@juniv.edu"):
        raise HTTPException(status_code=400, detail="Admin requires @juniv.edu email")
    
    new_user = crud.create_user(db, user)
    access_token = create_access_token(data={"sub": str(new_user.id)})
    return {"access_token": access_token, "token_type": "bearer", "user": new_user}

@app.post("/api/auth/login", response_model=schemas.TokenResponse)
def login(credentials: schemas.UserLogin, db: Session = Depends(database.get_db)):
    user = crud.get_user_by_email(db, credentials.email)
    if not user or not crud.verify_password(credentials.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    access_token = create_access_token(data={"sub": str(user.id)})
    return {"access_token": access_token, "token_type": "bearer", "user": user}

# ==========================================
# BUS & STAFF ENDPOINTS
# ==========================================
@app.get("/api/schedule/search")
def search_schedules(dest: str = "", current_user: models.User = Depends(get_current_user), db: Session = Depends(database.get_db)):
    if not dest.strip():
        raise HTTPException(status_code=400, detail="Destination required")
    schedules = crud.get_schedule_with_staff(db, dest)
    return [{
        "id": s.id, "type": s.type, "destination": s.destination,
        "departure_time": s.departure_time, "details": s.details,
        "driver_name": st.name if st else "Not assigned",
        "driver_mobile": st.mobile_number if st else "N/A"
    } for s, st in schedules]

@app.get("/api/schedule/type/{b_type}")
def get_schedules_by_type(b_type: str, current_user: models.User = Depends(get_current_user), db: Session = Depends(database.get_db)):
    schedules = crud.get_schedules_by_type(db, b_type)
    return [{
        "id": s.id, "destination": s.destination, "departure_time": s.departure_time,
        "details": s.details, "driver_name": s.staff.name if s.staff else "N/A",
        "driver_mobile": s.staff.mobile_number if s.staff else "N/A"
    } for s in schedules]

@app.get("/api/staff")
def get_staff(current_user: models.User = Depends(get_current_user), db: Session = Depends(database.get_db)):
    return crud.get_all_staff(db)

@app.get("/api/notifications")
def get_notifications(current_user: models.User = Depends(get_current_user), db: Session = Depends(database.get_db)):
    return crud.get_all_notifications(db)

@app.post("/api/complaints")
def submit_complaint(complaint: schemas.ComplaintCreate, current_user: models.User = Depends(get_current_user), db: Session = Depends(database.get_db)):
    return crud.create_complaint(db, current_user.id, complaint)

@app.get("/api/complaints/my")
def get_my_complaints(current_user: models.User = Depends(get_current_user), db: Session = Depends(database.get_db)):
    return crud.get_complaints_by_student(db, current_user.id)

@app.get("/api/health")
def health_check():
    return {"status": "ok", "message": "JU Transport API is running"}