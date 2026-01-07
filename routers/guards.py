# app/guards.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app import models, schemas, crud
from datetime import datetime, timedelta
from pydantic import BaseModel
from typing import List

router = APIRouter(prefix="/guards", tags=["Guards"])

# (Register and Login functions remain the same)
# ...


# app/guards.py

# ... (other imports)
from pydantic import BaseModel
from typing import List

router = APIRouter(prefix="/guards", tags=["Guards"])

# (Register, Login, and other endpoints remain the same)
# ...

# ----------------------------
# Get all parking spots status (for heatmap)
# ----------------------------
class ParkingSpotStatus(BaseModel):
    spot_number: str
    is_available: bool

    class Config:
        orm_mode = True

@router.get("/spots", response_model=List[ParkingSpotStatus])
def get_all_spots_status(db: Session = Depends(get_db)):
    spots = crud.list_all_spots(db)
    if not spots:
        raise HTTPException(status_code=404, detail="No parking spots found in the system.")
    return spots


# ----------------------------
# List all visitors + deliveries for guard
# ----------------------------
# ----------------------------
# List all visitors + deliveries for guard
# ----------------------------
@router.get("/entries", response_model=List[dict])
def get_entries(db: Session = Depends(get_db)):
    visitors = db.query(models.Visitor).all()
    deliveries = db.query(models.Delivery).all()
    combined = []

    for v in visitors:
        parking_request = db.query(models.ParkingRequest).filter(
            models.ParkingRequest.visitor_id == v.visitor_id
        ).first()

        combined.append({
            "type": "visitor",
            "id": v.visitor_id,
            "name": v.name,
            "status": v.status,
            "check_in_time": str(v.check_in_time) if v.check_in_time else None,
            "check_out_time": str(v.check_out_time) if v.check_out_time else None,
            "parking": parking_request.status if parking_request else "No",
            "parking_spot": parking_request.assigned_spot.spot_number if parking_request and parking_request.assigned_spot else None
        })

    for d in deliveries:
        parking_request = db.query(models.ParkingRequest).filter(
            models.ParkingRequest.delivery_id == d.delivery_id
        ).first()

        combined.append({
            "type": "delivery",
            "id": d.delivery_id,
            "name": d.agent_name,
            "status": d.status,
            "check_in_time": str(d.check_in_time) if d.check_in_time else None,
            "check_out_time": str(d.check_out_time) if d.check_out_time else None,
            "parking": parking_request.status if parking_request else "No",
            "parking_spot": parking_request.assigned_spot.spot_number if parking_request and parking_request.assigned_spot else None
        })

    return combined





# ----------------------------
# Check-in
# ----------------------------
@router.post("/checkin/{entry_type}/{entry_id}")
def checkin_entry(entry_type: str, entry_id: int, db: Session = Depends(get_db)):
    now = datetime.now()
    entry = None
    parking_query_filter = None

    if entry_type == "visitor":
        entry = db.query(models.Visitor).filter(models.Visitor.visitor_id == entry_id).first()
        parking_query_filter = (models.ParkingRequest.visitor_id == entry_id)
    elif entry_type == "delivery":
        entry = db.query(models.Delivery).filter(models.Delivery.delivery_id == entry_id).first()
        parking_query_filter = (models.ParkingRequest.delivery_id == entry_id)
    else:
        raise HTTPException(status_code=400, detail="Invalid entry type")

    if not entry: raise HTTPException(status_code=404, detail=f"{entry_type.capitalize()} not found")
    if entry.status != "approved": raise HTTPException(status_code=400, detail=f"{entry_type.capitalize()} not approved")
    
    # MODIFIED: Get the name safely before using it
    name = entry.name if entry_type == "visitor" else entry.agent_name
    
    if entry.check_in_time: return {"message": f"{name} already checked in."}

    entry.check_in_time = now
    entry.status = "checked_in"

    parking_request = db.query(models.ParkingRequest).filter(
        parking_query_filter,
        models.ParkingRequest.status == "approved"
    ).first()
    
    spot_number = None
    if parking_request:
        spot = crud.auto_assign_spot(db, parking_request.request_id)
        if spot:
            parking_request.status = "occupied"
            spot_number = spot.spot_number

    db.commit()

    # MODIFIED: Use the safe 'name' variable
    if spot_number:
        return {"message": f"{name} checked in -> Spot {spot_number}", "parking_spot": spot_number}
    elif parking_request:
        return {"message": f"{name} checked in, no spots available."}
    else:
        return {"message": f"{name} checked in"}


# ----------------------------
# Check-out
# ----------------------------
@router.post("/checkout/{entry_type}/{entry_id}")
def checkout_entry(entry_type: str, entry_id: int, db: Session = Depends(get_db)):
    now = datetime.now()
    entry = None
    parking_query_filter = None

    if entry_type == "visitor":
        entry = db.query(models.Visitor).filter(models.Visitor.visitor_id == entry_id).first()
        parking_query_filter = (models.ParkingRequest.visitor_id == entry_id)
    elif entry_type == "delivery":
        entry = db.query(models.Delivery).filter(models.Delivery.delivery_id == entry_id).first()
        parking_query_filter = (models.ParkingRequest.delivery_id == entry_id)
    else:
        raise HTTPException(status_code=400, detail="Invalid entry type")

    if not entry: raise HTTPException(status_code=404, detail=f"{entry_type.capitalize()} not found")
    if entry.check_in_time is None: raise HTTPException(status_code=400, detail=f"{entry_type.capitalize()} has not checked in")
    
    # MODIFIED: Get the name safely before using it
    name = entry.name if entry_type == "visitor" else entry.agent_name
    
    if entry.check_out_time: return {"message": f"{name} already checked out."}

    entry.check_out_time = now
    entry.status = "completed" if entry_type == "visitor" else "delivered"

    parking_request = db.query(models.ParkingRequest).filter(
        parking_query_filter,
        models.ParkingRequest.status == "occupied"
    ).first()

    freed_spot_number = None
    if parking_request:
        spot = crud.free_spot(db, parking_request.request_id)
        if spot:
            parking_request.status = "completed"
            freed_spot_number = spot.spot_number

    db.commit()

    # MODIFIED: Use the safe 'name' variable
    if freed_spot_number:
        return {"message": f"{name} checked out -> Spot {freed_spot_number} freed", "parking_spot": freed_spot_number}
    else:
        return {"message": f"{name} checked out"}


# ----------------------------
# QR Code Check-in / Check-out
# ----------------------------
class QRCodeInput(BaseModel):
    qr_code: str

@router.post("/qr_check/")
def qr_check(input: QRCodeInput, db: Session = Depends(get_db)):
    qr_text = input.qr_code
    entry = None
    parking_query_filter = None

    visitor = db.query(models.Visitor).filter(models.Visitor.qr_code == qr_text).first()
    if visitor:
        entry = visitor
        entry_type = "visitor"
        # MODIFIED: Set up filter for visitor-specific parking request
        parking_query_filter = (models.ParkingRequest.visitor_id == entry.visitor_id)
    else:
        delivery = db.query(models.Delivery).filter(models.Delivery.qr_code == qr_text).first()
        if delivery:
            entry = delivery
            entry_type = "delivery"
            # MODIFIED: Set up filter for delivery-specific parking request
            parking_query_filter = (models.ParkingRequest.delivery_id == entry.delivery_id)
        else:
            raise HTTPException(status_code=404, detail="QR code not recognized")

    now = datetime.now()
    name = entry.name if entry_type == "visitor" else entry.agent_name

    # Handle Check-in
    if entry.status == "approved" and entry.check_in_time is None:
        entry.check_in_time = now
        entry.status = "checked_in"
        # MODIFIED: Find the specific parking request
        parking_request = db.query(models.ParkingRequest).filter(parking_query_filter, models.ParkingRequest.status == "approved").first()
        spot_number = None
        if parking_request:
            spot = crud.auto_assign_spot(db, parking_request.request_id)
            if spot:
                parking_request.status = "occupied"
                spot_number = spot.spot_number
        db.commit()
        if spot_number: return {"action": "checkin", "message": f"{name} checked in -> Spot {spot_number}", "parking_spot": spot_number}
        return {"action": "checkin", "message": f"{name} checked in"}

    # Handle Check-out
    elif entry.check_in_time and entry.check_out_time is None:
        entry.check_out_time = now
        entry.status = "completed" if entry_type == "visitor" else "delivered"
        # MODIFIED: Find the specific parking request
        parking_request = db.query(models.ParkingRequest).filter(parking_query_filter, models.ParkingRequest.status == "occupied").first()
        freed_spot_number = None
        if parking_request:
            spot = crud.free_spot(db, parking_request.request_id)
            if spot:
                parking_request.status = "completed"
                freed_spot_number = spot.spot_number
        db.commit()
        if freed_spot_number: return {"action": "checkout", "message": f"{name} checked out -> Spot {freed_spot_number} freed", "parking_spot": freed_spot_number}
        return {"action": "checkout", "message": f"{name} checked out"}

    # Already completed
    else:
        return {"action": "none", "message": f"{name} visit already completed."}