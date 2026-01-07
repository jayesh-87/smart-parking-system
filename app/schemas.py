from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional
import enum # MODIFIED: Import enum directly

# ====================================
# Enums for Schemas
# ====================================

# MODIFIED: Redefined enums here to include all statuses
class VisitorStatus(str, enum.Enum):
    pending = "pending"
    approved = "approved"
    rejected = "rejected"
    checked_in = "checked_in"
    completed = "completed"

class DeliveryStatus(str, enum.Enum):
    pending = "pending"
    approved = "approved"
    rejected = "rejected"
    checked_in = "checked_in"
    delivered = "delivered"

class ParkingStatus(str, enum.Enum):
    pending = "pending"
    approved = "approved"
    rejected = "rejected"
    occupied = "occupied"
    completed = "completed"


# ====================================
# Resident Schemas
# ====================================

class ResidentCreate(BaseModel):
    name: str
    flat_no: str
    email: EmailStr
    phone: str
    password: str


class ResidentOut(BaseModel):
    resident_id: int
    name: str
    flat_no: str
    email: EmailStr
    phone: str

    class Config:
        orm_mode = True


# ====================================
# Guard Schemas
# ====================================

class GuardCreate(BaseModel):
    name: str
    email: EmailStr
    phone: str
    password: str


class GuardOut(BaseModel):
    guard_id: int
    name: str
    email: EmailStr
    phone: str

    class Config:
        orm_mode = True


# -------------------------------
# Visitor Schema
# -------------------------------
class VisitorCreate(BaseModel):
    resident_id: int
    name: str
    phone: Optional[str] = None
    purpose: Optional[str] = None
    visit_date: Optional[datetime] = None
    parking: Optional[bool] = False
    vehicle_number: Optional[str] = None


class VisitorOut(BaseModel):
    visitor_id: int
    resident_id: int
    name: str
    phone: Optional[str] = None
    purpose: Optional[str] = None
    status: VisitorStatus # Now uses the updated enum
    visit_date: Optional[datetime] = None

    class Config:
        orm_mode = True


class VisitorApprove(BaseModel):
    visitor_id: int


class VisitorOutWithQR(BaseModel):
    visitor_id: int
    name: str
    status: VisitorStatus
    qr_code: Optional[str] = None

    class Config:
        orm_mode = True


# -------------------------------
# Delivery Schema
# -------------------------------
class DeliveryCreate(BaseModel):
    resident_id: int
    agent_name: str
    agent_phone: str
    package_details: Optional[str] = None
    parking: Optional[bool] = False
    vehicle_number: Optional[str] = None


class DeliveryOut(BaseModel):
    delivery_id: int
    resident_id: int
    agent_name: str
    agent_phone: str
    package_details: Optional[str] = None
    status: DeliveryStatus # Now uses the updated enum
    check_in_time: Optional[datetime] = None
    check_out_time: Optional[datetime] = None
    created_at: datetime

    class Config:
        orm_mode = True


# ====================================
# Parking Schemas
# ====================================

class ParkingRequestCreate(BaseModel):
    resident_id: int
    vehicle_number: str
    guest_name: str


class ParkingSpotOut(BaseModel):
    spot_id: int # MODIFIED: Changed from id to spot_id
    spot_number: str
    is_available: bool

    class Config:
        orm_mode = True


class ParkingRequestOut(BaseModel):
    request_id: int
    resident_id: int
    vehicle_number: str
    guest_name: str
    status: ParkingStatus
    created_at: datetime
    # ADDED: Include assigned spot info in the response
    assigned_spot: Optional[ParkingSpotOut] = None

    class Config:
        orm_mode = True


# ====================================
# Emergency Alert Schemas
# ====================================

class EmergencyAlertCreate(BaseModel):
    resident_id: int
    message: Optional[str] = "Emergency! Assistance required"


class EmergencyAlertOut(BaseModel):
    alert_id: int
    resident_id: int
    message: str
    created_at: datetime
    resolved: bool

    class Config:
        orm_mode = True
