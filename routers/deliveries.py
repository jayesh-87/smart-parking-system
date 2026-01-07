from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import Delivery, DeliveryStatus
from app import crud
from app.schemas import DeliveryCreate, DeliveryOut
import qrcode
import io
import base64


router = APIRouter(prefix="/deliveries", tags=["Deliveries"])

# -------------------------------
# Add new delivery request by resident
# -------------------------------
@router.post("/", response_model=DeliveryOut)
def add_delivery(delivery: DeliveryCreate, db: Session = Depends(get_db)):
    db_delivery = crud.create_delivery(db, delivery)
    if not db_delivery:
        raise HTTPException(status_code=400, detail="Failed to create delivery request")
    return db_delivery

# -------------------------------
# Approve delivery (by resident)
# -------------------------------
@router.post("/approve/{delivery_id}", response_model=None)
def approve_delivery(delivery_id: int, db: Session = Depends(get_db)):
    delivery = db.query(Delivery).filter(Delivery.delivery_id == delivery_id).first()
    if not delivery or delivery.status != DeliveryStatus.pending:
        raise HTTPException(status_code=404, detail="Delivery not found or already processed")

    delivery.status = DeliveryStatus.approved

    # QR code generation
    qr_text = f"delivery:{delivery.delivery_id}-resident:{delivery.resident_id}"
    delivery.qr_code = qr_text

    qr_img = qrcode.make(qr_text)
    buffered = io.BytesIO()
    qr_img.save(buffered, format="PNG")
    qr_base64 = base64.b64encode(buffered.getvalue()).decode()

    db.commit()
    db.refresh(delivery)

    return {
    "delivery_id": delivery.delivery_id,
    "agent_name": delivery.agent_name,
    "status": delivery.status,
    "qr_code": qr_base64
    }

# -------------------------------
# Mark delivery as completed (delivered by guard)
# -------------------------------
@router.post("/deliver/{delivery_id}", response_model=DeliveryOut)
def mark_delivered(delivery_id: int, db: Session = Depends(get_db)):
    delivery = crud.complete_delivery(db, delivery_id)
    if not delivery:
        raise HTTPException(status_code=404, detail="Delivery not found or cannot be completed")
    return delivery

# -------------------------------
# Reject delivery
# -------------------------------
@router.post("/reject/{delivery_id}", response_model=DeliveryOut)
def reject_delivery(delivery_id: int, db: Session = Depends(get_db)):
    delivery = crud.reject_delivery(db, delivery_id)
    if not delivery:
        raise HTTPException(status_code=404, detail="Delivery not found or cannot be rejected")
    return delivery

# -------------------------------
# List all deliveries for a resident
# -------------------------------
@router.get("/resident/{resident_id}", response_model=List[DeliveryOut])
def list_deliveries_for_resident(resident_id: int, db: Session = Depends(get_db)):
    deliveries = crud.get_deliveries_by_resident(db, resident_id)
    return deliveries

# -------------------------------
# List all deliveries (for guards/admin)
# -------------------------------
@router.get("/", response_model=List[DeliveryOut])
def list_all_deliveries(db: Session = Depends(get_db)):
    return crud.list_all_deliveries(db)

# MODIFIED: Added new endpoint to get a delivery's QR code from history
@router.get("/{delivery_id}/qr")
def get_qr_for_delivery(delivery_id: int, db: Session = Depends(get_db)):
    qr_data = crud.get_delivery_qr(db, delivery_id=delivery_id)
    if not qr_data:
        raise HTTPException(status_code=404, detail="QR code not found for this delivery.")
    return qr_data
