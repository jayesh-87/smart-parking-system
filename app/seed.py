from sqlalchemy.orm import Session
from app import models

def seed_parking_spots(db: Session, total_spots: int = 20):
    """Seed default parking spots if not already present."""
    existing_count = db.query(models.ParkingSpot).count()
    if existing_count == 0:  # seed only if empty
        for i in range(1, total_spots + 1):
            spot = models.ParkingSpot(spot_number=i, is_available=True)
            db.add(spot)
        db.commit()
        print(f"✅ Seeded {total_spots} parking spots.")
    else:
        print(f"ℹ️ Parking spots already exist: {existing_count}")
