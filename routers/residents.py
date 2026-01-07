from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app import models, schemas
from app.crud import create_resident

router = APIRouter(prefix="/residents", tags=["Residents"])


# ----------------------------
# Register new resident
# ----------------------------
@router.post("/", response_model=schemas.ResidentOut)
def register_resident(resident: schemas.ResidentCreate, db: Session = Depends(get_db)):
    # Check duplicate email
    db_resident = db.query(models.Resident).filter(models.Resident.email == resident.email).first()
    if db_resident:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    new_resident = create_resident(db, resident)
    return new_resident


# ----------------------------
# Login resident
# ----------------------------
@router.post("/login")
def resident_login(credentials: dict, db: Session = Depends(get_db)):
    email = credentials.get("email")
    password = credentials.get("password")

    if not email or not password:
        raise HTTPException(status_code=400, detail="Email and password required")

    resident = db.query(models.Resident).filter(models.Resident.email == email).first()
    if not resident or resident.password_hash != password:
        raise HTTPException(status_code=401, detail="Invalid email or password")

    return {
        "resident_id": resident.resident_id,
        "name": resident.name,
        "email": resident.email,
        "flat_no": resident.flat_no,
        "phone": resident.phone
    }


# ----------------------------
# Get all residents
# ----------------------------
@router.get("/", response_model=list[schemas.ResidentOut])
def get_residents(db: Session = Depends(get_db)):
    return db.query(models.Resident).all()


# ----------------------------
# Get single resident by ID
# ----------------------------
@router.get("/{resident_id}", response_model=schemas.ResidentOut)
def get_resident(resident_id: int, db: Session = Depends(get_db)):
    resident = db.query(models.Resident).filter(models.Resident.resident_id == resident_id).first()
    if not resident:
        raise HTTPException(status_code=404, detail="Resident not found")
    return resident


# ----------------------------
# Delete resident
# ----------------------------
@router.delete("/{resident_id}")
def delete_resident(resident_id: int, db: Session = Depends(get_db)):
    resident = db.query(models.Resident).filter(models.Resident.resident_id == resident_id).first()
    if not resident:
        raise HTTPException(status_code=404, detail="Resident not found")
    
    db.delete(resident)
    db.commit()
    return {"message": f"Resident {resident_id} deleted successfully"}



# from fastapi import APIRouter, Depends
# from sqlalchemy.orm import Session
# from app.database import get_db
# from app.schemas import ResidentCreate, ResidentOut
# from app.crud import create_resident

# router = APIRouter(prefix="/residents", tags=["Residents"])

# @router.post("/", response_model=ResidentOut)
# def register_resident(resident: ResidentCreate, db: Session = Depends(get_db)):
#     db_resident = create_resident(db, resident)
#     return db_resident
