# app/models.py
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from app.database import Base
import enum
from datetime import datetime

# ====================================
# Enum for Visitor Status (Python-side only)
# ====================================
class VisitorStatus(str, enum.Enum):
    pending = "pending"
    approved = "approved"
    rejected = "rejected"
    completed = "completed"

# ====================================
# Enum for Delivery Status (Python-side only)
# ====================================
class DeliveryStatus(str, enum.Enum):
    pending = "pending"
    approved = "approved"
    delivered = "delivered"
    rejected = "rejected"

# ====================================
# Enum for Parking Status (Python-side only)
# ====================================
class ParkingStatus(str, enum.Enum):
    pending = "pending"
    approved = "approved"
    rejected = "rejected"
    occupied = "occupied"
    completed = "completed"
    

# ====================================
# Resident Model
# ====================================
# ====================================
# Resident Model
# ====================================
class Resident(Base):
    __tablename__ = "Residents"

    resident_id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    flat_no = Column(String(10), nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    phone = Column(String(15), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    
    vehicle_number = Column(String(20), nullable=True)
    qr_code = Column(String(255), nullable=True)


    visitors = relationship("Visitor", back_populates="resident")
    deliveries = relationship("Delivery", back_populates="resident")
    # MODIFIED: Explicitly define the foreign key for this relationship
    parking_requests = relationship("ParkingRequest", foreign_keys="[ParkingRequest.resident_id]", back_populates="resident")
    alerts = relationship("EmergencyAlert", back_populates="resident")

# ====================================
# Guard Model
# ====================================
class Guard(Base):
    __tablename__ = "Guards"

    guard_id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    phone = Column(String(15), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)

# ====================================
# Visitor Model
# ====================================
class Visitor(Base):
    __tablename__ = "Visitors"

    visitor_id = Column(Integer, primary_key=True, index=True)
    resident_id = Column(Integer, ForeignKey("Residents.resident_id"))
    name = Column(String(100), nullable=False)
    phone = Column(String(15))
    purpose = Column(String(255))
    visit_date = Column(DateTime, default=datetime.now)
    check_in_time = Column(DateTime)
    check_out_time = Column(DateTime)
    qr_code = Column(String(255))
    status = Column(String(20), default=VisitorStatus.pending.value)

    resident = relationship("Resident", back_populates="visitors")

# ====================================
# Delivery Model
# ====================================
class Delivery(Base):
    __tablename__ = "Deliveries"

    delivery_id = Column(Integer, primary_key=True, index=True)
    resident_id = Column(Integer, ForeignKey("Residents.resident_id"))
    agent_name = Column(String(100), nullable=False)
    agent_phone = Column(String(15), nullable=False)
    package_details = Column(String(255))
    status = Column(String(20), default=DeliveryStatus.pending.value)
    check_in_time = Column(DateTime)
    check_out_time = Column(DateTime)
    created_at = Column(DateTime, default=datetime.now)
    qr_code = Column(String(255))

    resident = relationship("Resident", back_populates="deliveries")

# ====================================
# Parking Request Model
# ====================================
class ParkingRequest(Base):
    __tablename__ = "ParkingRequests"

    request_id = Column(Integer, primary_key=True, index=True)
    resident_id = Column(Integer, ForeignKey("Residents.resident_id"))
    vehicle_number = Column(String(20), nullable=False)
    guest_name = Column(String(100), nullable=True)
    status = Column(String(20), default="approved")
    created_at = Column(DateTime, default=datetime.now)
    
    visitor_id = Column(Integer, ForeignKey("Visitors.visitor_id"), nullable=True)
    delivery_id = Column(Integer, ForeignKey("Deliveries.delivery_id"), nullable=True)
    
    parking_resident_id = Column(Integer, ForeignKey("Residents.resident_id"), nullable=True)

    # MODIFIED: Explicitly define the foreign key for this relationship
    resident = relationship("Resident", foreign_keys=[resident_id], back_populates="parking_requests")
    assigned_spot = relationship("ParkingSpot", back_populates="current_request", uselist=False)

# ====================================
# Parking Spot Model
# ====================================
class ParkingSpot(Base):
    __tablename__ = "ParkingSpots"

    spot_id = Column(Integer, primary_key=True, index=True)
    spot_number = Column(String, unique=True, nullable=False) # MODIFIED: Changed to String to support "A-101" etc.
    is_available = Column(Boolean, default=True)

    current_request_id = Column(Integer, ForeignKey("ParkingRequests.request_id"), nullable=True)
    current_request = relationship("ParkingRequest", back_populates="assigned_spot")


# ====================================
# Emergency Alerts Model
# ====================================
class EmergencyAlert(Base):
    __tablename__ = "EmergencyAlerts"

    alert_id = Column(Integer, primary_key=True, index=True)
    resident_id = Column(Integer, ForeignKey("Residents.resident_id"))
    message = Column(String(255), default="Emergency! Assistance required")
    created_at = Column(DateTime, default=datetime.now)
    resolved = Column(Boolean, default=False)

    resident = relationship("Resident", back_populates="alerts")