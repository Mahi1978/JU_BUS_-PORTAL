from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime

# ==========================================
# USER SCHEMAS
# ==========================================
class UserSignup(BaseModel):
    email: EmailStr
    password: str
    role: str = "student"  # Default to student

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: int
    email: str
    role: str
    created_at: datetime
    class Config:
        from_attributes = True

# ==========================================
# STAFF SCHEMAS
# ==========================================
class StaffCreate(BaseModel):
    name: str
    mobile_number: str
    route_destination: str
    role: str = "driver"

class StaffResponse(BaseModel):
    id: int
    name: str
    mobile_number: str
    route_destination: str
    role: str
    class Config:
        from_attributes = True

# ==========================================
# BUS SCHEDULE SCHEMAS
# ==========================================
class BusScheduleCreate(BaseModel):
    type: str  # 'student' or 'teacher'
    destination: str
    departure_time: str
    details: str
    staff_id: Optional[int] = None

class BusScheduleResponse(BaseModel):
    id: int
    type: str
    destination: str
    departure_time: str
    details: str
    staff: Optional[StaffResponse] = None
    class Config:
        from_attributes = True

# ==========================================
# COMPLAINT SCHEMAS
# ==========================================
class ComplaintCreate(BaseModel):
    message: str

class ComplaintResponse(BaseModel):
    id: int
    student_id: int
    message: str
    status: str
    created_at: datetime
    class Config:
        from_attributes = True

# ==========================================
# NOTIFICATION SCHEMAS
# ==========================================
class NotificationCreate(BaseModel):
    title: str
    message: str

class NotificationResponse(BaseModel):
    id: int
    title: str
    message: str
    date: datetime
    class Config:
        from_attributes = True

# ==========================================
# AUTHENTICATION RESPONSE
# ========================================== 
class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse