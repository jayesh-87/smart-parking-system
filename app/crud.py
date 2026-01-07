# app/crud.py
from sqlalchemy.orm import Session
from datetime import datetime
import qrcode
import io
import base64

from app import models
from app.schemas import (
    ResidentCreate,
    VisitorCreate,
    DeliveryCreate,
    ParkingRequestCreate,
    EmergencyAlertCreate,
)

# -------------------------------
# Resident CRUD
# -------------------------------

def create_resident(db: Session, resident: ResidentCreate):
    db_resident = models.Resident(
        name=resident.name,
        flat_no=resident.flat_no,
        email=resident.email,
        phone=resident.phone,
        password_hash=resident.password,
    )
    db.add(db_resident)
    db.commit()
    db.refresh(db_resident)
    return db_resident

def get_resident_by_id(db: Session, resident_id: int):
    return db.query(models.Resident).filter(models.Resident.resident_id == resident_id).first()

def get_resident_by_email(db: Session, email: str):
    return db.query(models.Resident).filter(models.Resident.email == email).first()

def update_resident_vehicle(db: Session, resident_id: int, vehicle_number: str):
    """Updates a resident's vehicle number and generates their permanent QR code."""
    resident = get_resident_by_id(db, resident_id)
    if not resident:
        return None
    resident.vehicle_number = vehicle_number
    # Generate a unique, permanent QR code for the resident's vehicle
    resident.qr_code = f"resident:{resident.resident_id}-v:{vehicle_number}"
    db.commit()
    db.refresh(resident)
    return resident

def get_resident_qr(db: Session, resident_id: int):
    """Generates a QR code image for a resident if their QR data exists."""
    resident = get_resident_by_id(db, resident_id)
    if not resident or not resident.qr_code:
        return None
    
    img = qrcode.make(resident.qr_code)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    qr_base64 = base64.b64encode(buf.getvalue()).decode()
    return {"qr_code": qr_base64}


# -------------------------------
# Visitor CRUD
# -------------------------------

def create_visitor(db: Session, visitor: VisitorCreate):
    db_visitor = models.Visitor(
        resident_id=visitor.resident_id,
        name=visitor.name,
        phone=visitor.phone,
        purpose=visitor.purpose,
        visit_date=visitor.visit_date or datetime.now()
    )
    db.add(db_visitor)
    db.commit()
    db.refresh(db_visitor)

    if getattr(visitor, "parking", False):
        parking_request = models.ParkingRequest(
            resident_id=visitor.resident_id,
            vehicle_number=getattr(visitor, "vehicle_number", f"VIS-{db_visitor.visitor_id}"),
            guest_name=visitor.name,
            status="approved",
            visitor_id=db_visitor.visitor_id
        )
        db.add(parking_request)
        db.commit()
        db.refresh(parking_request)

    return db_visitor

def get_visitor_by_id(db: Session, visitor_id: int):
    return db.query(models.Visitor).filter(models.Visitor.visitor_id == visitor_id).first()

def get_visitors_by_resident(db: Session, resident_id: int):
    return db.query(models.Visitor).filter(models.Visitor.resident_id == resident_id).all()

def approve_visitor(db: Session, visitor_id: int):
    visitor = get_visitor_by_id(db, visitor_id)
    if not visitor or visitor.status != "pending":
        return None

    visitor.status = "approved"
    qr_text = f"visitor:{visitor.visitor_id}-resident:{visitor.resident_id}"
    visitor.qr_code = qr_text

    img = qrcode.make(qr_text)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    qr_base64 = base64.b64encode(buf.getvalue()).decode()

    db.commit()
    db.refresh(visitor)

    return {
        "visitor_id": visitor.visitor_id,
        "name": visitor.name,
        "status": visitor.status,
        "qr_code": qr_base64
     }

def get_visitor_qr(db: Session, visitor_id: int):
    """Retrieves a visitor and generates their QR code image if it exists."""
    visitor = get_visitor_by_id(db, visitor_id)
    if not visitor or not visitor.qr_code:
        return None

    img = qrcode.make(visitor.qr_code)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    qr_base64 = base64.b64encode(buf.getvalue()).decode()
    return {"qr_code": qr_base64}


# -------------------------------
# Delivery CRUD
# -------------------------------
def create_delivery(db: Session, delivery: DeliveryCreate):
    db_delivery = models.Delivery(
        resident_id=delivery.resident_id,
        agent_name=delivery.agent_name,
        agent_phone=delivery.agent_phone,
        package_details=delivery.package_details
    )
    db.add(db_delivery)
    db.commit()
    db.refresh(db_delivery)

    if getattr(delivery, "parking", False):
        parking_request = models.ParkingRequest(
            resident_id=delivery.resident_id,
            vehicle_number=getattr(delivery, "vehicle_number", f"DEL-{db_delivery.delivery_id}"),
            guest_name=delivery.agent_name,
            status="approved",
            delivery_id=db_delivery.delivery_id
        )
        db.add(parking_request)
        db.commit()
        db.refresh(parking_request)

    return db_delivery

def get_delivery_by_id(db: Session, delivery_id: int):
    return db.query(models.Delivery).filter(models.Delivery.delivery_id == delivery_id).first()

def get_deliveries_by_resident(db: Session, resident_id: int):
    return db.query(models.Delivery).filter(models.Delivery.resident_id == resident_id).all()

def approve_delivery(db: Session, delivery_id: int):
    delivery = get_delivery_by_id(db, delivery_id)
    if not delivery or delivery.status != "pending":
        return None

    delivery.status = "approved"
    qr_text = f"delivery:{delivery.delivery_id}-resident:{delivery.resident_id}"
    delivery.qr_code = qr_text

    img = qrcode.make(qr_text)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    qr_base64 = base64.b64encode(buf.getvalue()).decode()

    db.commit()
    db.refresh(delivery)

    return {
        "delivery_id": delivery.delivery_id,
        "agent_name": delivery.agent_name,
        "status": delivery.status,
        "qr_code": qr_base64
    }

def get_delivery_qr(db: Session, delivery_id: int):
    """Retrieves a delivery and generates its QR code image if it exists."""
    delivery = get_delivery_by_id(db, delivery_id)
    if not delivery or not delivery.qr_code:
        return None

    img = qrcode.make(delivery.qr_code)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    qr_base64 = base64.b64encode(buf.getvalue()).decode()
    return {"qr_code": qr_base64}


# -------------------------------
# Parking Requests CRUD
# -------------------------------

def create_parking_request(db: Session, request: ParkingRequestCreate):
    db_request = models.ParkingRequest(
        resident_id=request.resident_id,
        vehicle_number=request.vehicle_number,
        guest_name=request.guest_name
    )
    db.add(db_request)
    db.commit()
    db.refresh(db_request)
    return db_request

def get_parking_requests_by_resident(db: Session, resident_id: int):
    return db.query(models.ParkingRequest).filter(models.ParkingRequest.resident_id == resident_id).all()

def list_all_parking_requests(db: Session):
    return db.query(models.ParkingRequest).all()

def approve_parking_request(db: Session, request_id: int):
    request = db.query(models.ParkingRequest).filter(models.ParkingRequest.request_id == request_id).first()
    if request and request.status == "pending":
        request.status = "approved"
        db.commit()
        db.refresh(request)
    return request

def reject_parking_request(db: Session, request_id: int):
    request = db.query(models.ParkingRequest).filter(models.ParkingRequest.request_id == request_id).first()
    if request and request.status == "pending":
        request.status = "rejected"
        db.commit()
        db.refresh(request)
    return request

def checkin_resident_parking(db: Session, resident_id: int):
    """Handles resident check-in: creates a request and assigns a spot."""
    resident = get_resident_by_id(db, resident_id)
    if not resident or not resident.vehicle_number:
        return None, "Vehicle not registered for resident."

    # Check if this resident is already parked
    existing_request = db.query(models.ParkingRequest).filter(
        models.ParkingRequest.parking_resident_id == resident_id,
        models.ParkingRequest.status == "occupied"
    ).first()
    if existing_request:
        return None, f"Resident is already checked in at spot {existing_request.assigned_spot.spot_number}."

    # Create a new parking request for this resident
    parking_request = models.ParkingRequest(
        resident_id=resident.resident_id,
        parking_resident_id=resident.resident_id,
        vehicle_number=resident.vehicle_number,
        guest_name=resident.name,
        status="approved" 
    )
    db.add(parking_request)
    db.commit()
    db.refresh(parking_request)
    
    # Assign a spot
    spot = auto_assign_spot(db, parking_request.request_id)
    if not spot:
        parking_request.status = "rejected" # No spots available
        db.commit()
        return None, "No available parking spots."

    parking_request.status = "occupied"
    db.commit()
    return spot, f"Checked in to spot {spot.spot_number}."

def checkout_resident_parking(db: Session, resident_id: int):
    """Handles resident check-out: finds their request and frees the spot."""
    request = db.query(models.ParkingRequest).filter(
        models.ParkingRequest.parking_resident_id == resident_id,
        models.ParkingRequest.status == "occupied"
    ).first()

    if not request:
        return None, "Resident is not currently checked in."

    spot = free_spot(db, request.request_id)
    request.status = "completed"
    db.commit()
    return spot, f"Checked out from spot {spot.spot_number}."


# -------------------------------
# Parking Spots helpers
# -------------------------------

def list_all_spots(db: Session):
    return db.query(models.ParkingSpot).order_by(models.ParkingSpot.spot_number).all()

def auto_assign_spot(db: Session, request_id: int):
    """Assign the first available spot automatically to a parking request."""
    spot = db.query(models.ParkingSpot).filter(models.ParkingSpot.is_available == True).first()
    if not spot:
        return None
    spot.is_available = False
    spot.current_request_id = request_id
    db.commit()
    db.refresh(spot)
    return spot

def free_spot(db: Session, request_id: int):
    """Free up the parking spot linked to a parking request."""
    spot = db.query(models.ParkingSpot).filter(models.ParkingSpot.current_request_id == request_id).first()
    if not spot:
        return None
    spot.is_available = True
    spot.current_request_id = None
    db.commit()
    db.refresh(spot)
    return spot


# -------------------------------
# Emergency Alert CRUD
# -------------------------------

def create_emergency_alert(db: Session, alert: EmergencyAlertCreate):
    db_alert = models.EmergencyAlert(
        resident_id=alert.resident_id,
        message=alert.message
    )
    db.add(db_alert)
    db.commit()
    db.refresh(db_alert)
    return db_alert

def resolve_emergency_alert(db: Session, alert_id: int):
    alert = db.query(models.EmergencyAlert).filter(models.EmergencyAlert.alert_id == alert_id).first()
    if alert and not alert.resolved:
        alert.resolved = True
        db.commit()
        db.refresh(alert)
    return alert

