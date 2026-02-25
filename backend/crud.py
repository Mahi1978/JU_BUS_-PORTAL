from sqlalchemy.orm import Session
from sqlalchemy import func  # এটি কেস-ইনসেন্সিটিভ সার্চের জন্য প্রয়োজন
from passlib.context import CryptContext
from backend import models, schemas

# পাসওয়ার্ড হ্যাশিংয়ের জন্য কনটেক্সট
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# ==========================================
# PASSWORD UTILITIES
# ==========================================
def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

# ==========================================
# USER OPERATIONS
# ==========================================
def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()

def get_user_by_id(db: Session, user_id: int):
    return db.query(models.User).filter(models.User.id == user_id).first()

def create_user(db: Session, user: schemas.UserSignup):
    hashed_password = get_password_hash(user.password)
    db_user = models.User(
        email=user.email,
        password_hash=hashed_password,
        role=user.role
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

# ==========================================
# SCHEDULE & STAFF OPERATIONS
# ==========================================
def get_schedule_with_staff(db: Session, destination: str):
    """
    বাস রুট সার্চ করার জন্য সংশোধিত ফাংশন।
    এখানে func.lower ব্যবহার করা হয়েছে যাতে ছোট বা বড় হাতের অক্ষরের পার্থক্য না থাকে।
    """
    return db.query(models.BusSchedule, models.Staff).join(
        models.Staff, models.BusSchedule.staff_id == models.Staff.id
    ).filter(
        func.lower(models.BusSchedule.destination).contains(func.lower(destination))
    ).all()

def get_schedules_by_type(db: Session, bus_type: str):
    return db.query(models.BusSchedule).filter(models.BusSchedule.type == bus_type).all()

def get_all_staff(db: Session):
    return db.query(models.Staff).all()

# ==========================================
# COMPLAINT & NOTIFICATION OPERATIONS
# ==========================================
def create_complaint(db: Session, student_id: int, complaint: schemas.ComplaintCreate):
    db_complaint = models.Complaint(
        student_id=student_id,
        message=complaint.message
    )
    db.add(db_complaint)
    db.commit()
    db.refresh(db_complaint)
    return db_complaint

def get_complaints_by_student(db: Session, student_id: int):
    return db.query(models.Complaint).filter(models.Complaint.student_id == student_id).all()

def get_all_notifications(db: Session):
    return db.query(models.Notification).order_by(models.Notification.date.desc()).all()