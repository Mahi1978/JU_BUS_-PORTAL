from sqlalchemy import text
from backend.database import SessionLocal, engine, Base
from backend.models import User, Staff, BusSchedule, Notification
from backend.crud import pwd_context
from datetime import datetime, timezone

def seed_database():
    # ডাটাবেস রিসেট করার জন্য ফরেন কি চেক বন্ধ করা
    with engine.connect() as connection:
        connection.execute(text("SET FOREIGN_KEY_CHECKS = 0;"))
        
        result = connection.execute(text("SHOW TABLES"))
        tables = [row[0] for row in result]
        
        for table in tables:
            print(f"⏳ Dropping table: {table}")
            connection.execute(text(f"DROP TABLE IF EXISTS {table}"))
        
        connection.execute(text("SET FOREIGN_KEY_CHECKS = 1;"))
        connection.commit()

    print("⏳ Creating fresh tables with the latest models...")
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    print("✅ Database reset complete!\n")

    try:
        # ১. স্যাম্পল ইউজার তৈরি
        users = [
            {"email": "student1@juniv.edu", "password": "password123", "role": "student"},
            {"email": "admin@juniv.edu", "password": "admin123", "role": "admin"}
        ]

        for user_data in users:
            user = User(
                email=user_data["email"],
                password_hash=pwd_context.hash(user_data["password"]), #
                role=user_data["role"]
            )
            db.add(user)
        db.commit()
        print("✅ Sample users created.")

        # ২. স্যাম্পল স্টাফ তৈরি
        staff_objects = []
        staff_data = [
            {"name": "Ahmed Khan", "mobile_number": "01712345671", "route_destination": "Uttara"},
            {"name": "Fatima Rahman", "mobile_number": "01712345672", "route_destination": "Mirpur"}
        ]
        for s in staff_data:
            new_staff = Staff(name=s["name"], mobile_number=s["mobile_number"], route_destination=s["route_destination"], role="driver")
            db.add(new_staff)
            staff_objects.append(new_staff)
        db.commit()
        print("✅ Sample staff created.")

        # ৩. স্যাম্পল বাস শিডিউল তৈরি (এটি আপনার কোডে বাদ ছিল)
        schedules = [
            {
                "type": "student",
                "destination": "Uttara",
                "departure_time": "5:00 PM",
                "details": "Auditorium to Uttara Sheora Bridge via Nabinagar",
                "staff_id": staff_objects[0].id
            },
            {
                "type": "student",
                "destination": "Mirpur",
                "departure_time": "4:30 PM",
                "details": "Transport Chottor to Mirpur via Gabtoli",
                "staff_id": staff_objects[1].id
            }
        ]
        for sch in schedules:
            db.add(BusSchedule(**sch))
        db.commit()
        print("✅ Sample bus schedules created.")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        db.rollback()
    finally:
        db.close()

    print("\n✅ DATABASE SEEDING COMPLETED!")

if __name__ == "__main__":
    seed_database()