from backend.database import SessionLocal
from backend.models import BusSchedule

db = SessionLocal()

all_routes = [
    # MIRPUR ROUTES 
    {"passenger_type": "Student", "direction": "Campus to Dhaka", "departure_time": "3:30 PM", "destination": "Mirpur", "route_description": "Campus to Mirpur-10 & 14 (1st Year Special)", "bus_type": "Double Decker"},
    {"passenger_type": "Student", "direction": "Dhaka to Campus", "departure_time": "7:30 AM", "destination": "Mirpur", "route_description": "Mirpur-10 to Campus", "bus_type": "Double Decker"},
    
    # UTTARA ROUTES 
    {"passenger_type": "Student", "direction": "Campus to Dhaka", "departure_time": "5:00 PM", "destination": "Uttara", "route_description": "Auditorium to Uttara Sheora Bridge", "bus_type": "Double Decker"},
    {"passenger_type": "Student", "direction": "Dhaka to Campus", "departure_time": "7:30 AM", "destination": "Uttara", "route_description": "Uttara Sheora Bridge to Campus", "bus_type": "Double Decker"},

    # BANGOBAZAR ROUTES 
    {"passenger_type": "Student", "direction": "Campus to Dhaka", "departure_time": "3:05 PM", "destination": "Bangobazar", "route_description": "Transport Chottor-Gabtoli-Asadgate-ScienceLab-Shahbagh-Bangobazar", "bus_type": "Single"},
    {"passenger_type": "Student", "direction": "Dhaka to Campus", "departure_time": "6:05 PM", "destination": "Bangobazar", "route_description": "Bangobazar-Shahbagh-Asadgate-Gabtoli-Campus", "bus_type": "Single"},

    # CHANDRA ROUTES 
    {"passenger_type": "Student", "direction": "Campus to Dhaka", "departure_time": "3:05 PM", "destination": "Chandra", "route_description": "Auditorium to Chandura (Chandra)", "bus_type": "Single"},
    {"passenger_type": "Student", "direction": "Dhaka to Campus", "departure_time": "7:00 AM", "destination": "Chandra", "route_description": "Chandura to Campus", "bus_type": "Single"}
]

try:
    # Clear existing to avoid duplicates
    db.query(BusSchedule).delete() 
    for route in all_routes:
        db.add(BusSchedule(**route))
    db.commit()
    print("✅ All JU Routes (Mirpur, Uttara, Bangobazar, Chandra) added to MySQL!")
except Exception as e:
    db.rollback()
    print(f"❌ Error: {e}")
finally:
    db.close()