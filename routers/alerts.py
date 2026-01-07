from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app import crud
from app.schemas import EmergencyAlertCreate, EmergencyAlertOut

router = APIRouter(prefix="/alerts", tags=["Emergency Alerts"])

# -------------------------------
# Create a new emergency alert
# -------------------------------
@router.post("/", response_model=EmergencyAlertOut)
def create_alert(alert: EmergencyAlertCreate, db: Session = Depends(get_db)):
    db_alert = crud.create_emergency_alert(db, alert)
    if not db_alert:
        raise HTTPException(status_code=400, detail="Failed to create alert")
    return db_alert

# -------------------------------
# Resolve an existing alert
# -------------------------------
@router.post("/resolve/{alert_id}", response_model=EmergencyAlertOut)
def resolve_alert(alert_id: int, db: Session = Depends(get_db)):
    alert = crud.resolve_emergency_alert(db, alert_id)
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found or already resolved")
    return alert

# -------------------------------
# Get all alerts for a resident
# -------------------------------
@router.get("/resident/{resident_id}", response_model=List[EmergencyAlertOut])
def list_alerts_for_resident(resident_id: int, db: Session = Depends(get_db)):
    alerts = crud.get_alerts_by_resident(db, resident_id)
    return alerts

# -------------------------------
# Get all alerts (admin/guard)
# -------------------------------
@router.get("/", response_model=List[EmergencyAlertOut])
def list_all_alerts(db: Session = Depends(get_db)):
    return crud.list_all_alerts(db)
