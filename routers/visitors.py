from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app import crud
from app.schemas import VisitorCreate, VisitorOutWithQR
from typing import List

router = APIRouter(prefix="/visitors", tags=["Visitors"])

# -------------------------------
# Add New Visitor
# -------------------------------
@router.post("/", response_model=VisitorOutWithQR)
def add_visitor(visitor: VisitorCreate, db: Session = Depends(get_db)):
    db_visitor = crud.create_visitor(db, visitor)
    if not db_visitor:
        raise HTTPException(status_code=400, detail="Failed to create visitor")
    return db_visitor

# -------------------------------
# Approve Visitor (Generate QR)
# -------------------------------
@router.post("/approve/{visitor_id}", response_model=VisitorOutWithQR)
def approve(visitor_id: int, db: Session = Depends(get_db)):
    visitor = crud.approve_visitor(db, visitor_id)
    if not visitor:
        raise HTTPException(status_code=404, detail="Visitor not found or already processed")
    return visitor

# -------------------------------
# Reject Visitor
# -------------------------------
@router.post("/reject/{visitor_id}", response_model=VisitorOutWithQR)
def reject(visitor_id: int, db: Session = Depends(get_db)):
    visitor = crud.reject_visitor(db, visitor_id)
    if not visitor:
        raise HTTPException(status_code=404, detail="Visitor not found or cannot be rejected")
    return visitor

# -------------------------------
# Complete Visit (Check-Out)
# -------------------------------
@router.post("/complete/{visitor_id}", response_model=VisitorOutWithQR)
def complete(visitor_id: int, db: Session = Depends(get_db)):
    visitor = crud.complete_visit(db, visitor_id)
    if not visitor:
        raise HTTPException(status_code=404, detail="Visitor not found or cannot complete")
    return visitor

# -------------------------------
# List Visitors for a Resident
# -------------------------------
@router.get("/resident/{resident_id}", response_model=List[VisitorOutWithQR])
def list_visitors(resident_id: int, db: Session = Depends(get_db)):
    visitors = crud.get_visitors_by_resident(db, resident_id)
    return visitors

# -------------------------------
# List All Visitors (Admin/Guard)
# -------------------------------
@router.get("/", response_model=List[VisitorOutWithQR])
def list_all(db: Session = Depends(get_db)):
    return crud.list_all_visitors(db)

# MODIFIED: Added new endpoint to get a visitor's QR code from history
@router.get("/{visitor_id}/qr")
def get_qr_for_visitor(visitor_id: int, db: Session = Depends(get_db)):
    qr_data = crud.get_visitor_qr(db, visitor_id=visitor_id)
    if not qr_data:
        raise HTTPException(status_code=404, detail="QR code not found for this visitor.")
    return qr_data
