from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app import crud, models
from app.schemas import ParkingRequestCreate, ParkingRequestOut

router = APIRouter(prefix="/parking", tags=["Parking"])

# --- Guest Parking Endpoints ---

@router.post("/guest", response_model=ParkingRequestOut)
def add_guest_parking_request(request: ParkingRequestCreate, db: Session = Depends(get_db)):
    # Note: Ensure you have a corresponding create_guest_parking_request in crud.py
    db_request = crud.create_guest_parking_request(db, request)
    if not db_request:
        raise HTTPException(status_code=400, detail="Failed to create parking request")
    return db_request

@router.get("/", response_model=List[ParkingRequestOut])
def list_all_parking_requests(db: Session = Depends(get_db)):
    return crud.list_all_parking_requests(db)


# --- Resident Self-Parking Endpoints ---

# ADDED: Endpoint for residents to update their vehicle number
@router.post("/resident/{resident_id}/vehicle")
def update_vehicle_number(resident_id: int, vehicle_number: str = Body(..., embed=True), db: Session = Depends(get_db)):
    resident = crud.update_resident_vehicle(db, resident_id, vehicle_number)
    if not resident:
        raise HTTPException(status_code=404, detail="Resident not found")
    return {"message": "Vehicle number updated successfully", "vehicle_number": resident.vehicle_number}

# ADDED: Endpoint to get/generate resident QR code
@router.get("/resident/{resident_id}/qr")
def get_resident_qr(resident_id: int, db: Session = Depends(get_db)):
    resident = crud.get_resident_by_id(db, resident_id)
    if not resident:
        raise HTTPException(status_code=404, detail="Resident not found")
    if not resident.qr_code:
        return crud.generate_resident_qr(db, resident_id)
    
    # Re-generate base64 image from stored text
    import qrcode, io, base64
    img = qrcode.make(resident.qr_code)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    qr_base64 = base64.b64encode(buf.getvalue()).decode()
    return {"qr_code": qr_base64}


# ADDED: The main endpoint for resident QR check-in/checkout
@router.post("/resident/qr_check")
def resident_qr_check(qr_code: str = Body(..., embed=True), db: Session = Depends(get_db)):
    if not qr_code.startswith("resident:"):
        raise HTTPException(status_code=400, detail="Invalid resident QR code")
    
    try:
        resident_id_str = qr_code.split(":")[1]
        resident_id = int(resident_id_str)
    except (IndexError, ValueError):
        raise HTTPException(status_code=400, detail="Malformed resident QR code")

    resident = crud.get_resident_by_id(db, resident_id)
    if not resident:
        raise HTTPException(status_code=404, detail="Resident not found")
    
    # Check if resident is already parked
    active_request = db.query(models.ParkingRequest).filter(
        models.ParkingRequest.parking_resident_id == resident_id,
        models.ParkingRequest.status == "occupied"
    ).first()

    # If parked, check them out
    if active_request:
        spot = crud.free_spot(db, active_request.request_id)
        active_request.status = "completed"
        db.commit()
        if not spot:
             return {"action": "checkout_warning", "message": f"{resident.name} checked out, but their spot could not be automatically freed. Please contact the guard."}
        return {"action": "checkout", "message": f"{resident.name} checked out. Spot {spot.spot_number} is now free."}

    # If not parked, check them in
    else:
        if not resident.vehicle_number:
            raise HTTPException(status_code=400, detail="Please set your vehicle number on the dashboard before parking.")
        
        request = crud.create_resident_parking_request(db, resident_id)
        if not request:
            raise HTTPException(status_code=500, detail="Could not create parking request.")

        spot = crud.auto_assign_spot(db, request.request_id)
        if not spot:
            # Clean up the created request if no spot is available
            db.delete(request)
            db.commit()
            return {"action": "checkin_failed", "message": "Check-in failed. No available parking spots."}

        request.status = "occupied"
        db.commit()
        return {"action": "checkin", "message": f"{resident.name} checked in. Assigned to spot {spot.spot_number}."}

