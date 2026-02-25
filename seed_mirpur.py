from backend.database import SessionLocal
from backend.models import BusSchedule

db = SessionLocal()

mirpur_routes = [
    {
        "passenger_type": "Student",
        "direction": "Campus to Dhaka",
        "departure_time": "3:30 PM",
        "destination": "Mirpur",
        "route_description": "Campus to Mirpur-10 & 14 (1st Year Special)",
        "bus_type": "Double Decker"
    },
    {
        "passenger_type": "Student",
        "direction": "Dhaka to Campus",
        "departure_time": "7:30 AM",
        "destination": "Mirpur",
        "route_description": "Mirpur-10 to Campus",
        "bus_type": "Double Decker"
    },
    {
        "passenger_type": "Teacher",
        "direction": "Dhaka to Campus",
        "departure_time": "7:45 AM",
        "destination": "Mirpur",
        "route_description": "Mirpur-12, 11, 6, 2, 1, Technical to Campus",
        "bus_type": "Single"
    }
]

for route in mirpur_routes:
    db.add(BusSchedule(**route))

db.commit()
print("Mirpur routes added successfully!")