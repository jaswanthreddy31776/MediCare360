from datetime import datetime
from typing import Literal
from pydantic import BaseModel, EmailStr, Field, ConfigDict

class RegisterIn(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(min_length=8)
    role: str = "patient"

class UserOut(BaseModel):
    id: int
    full_name: str
    email: EmailStr
    role: str
    model_config = ConfigDict(from_attributes=True)

class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut

class DoctorCreate(BaseModel):
    specialization: str
    experience_years: int = 0
    consultation_fee: float = 500
    bio: str = ""

class DoctorOut(BaseModel):
    id: int
    user_id: int
    specialization: str
    experience_years: int
    consultation_fee: float
    bio: str
    user: UserOut
    model_config = ConfigDict(from_attributes=True)

class AppointmentCreate(BaseModel):
    doctor_id: int
    scheduled_at: datetime
    reason: str = ""
    mode: Literal["online", "in_person"] = "in_person"

class OPReport(BaseModel):
    symptoms: str = Field(max_length=4000)
    diagnosis: str = Field(min_length=1, max_length=4000)
    medicines: str = Field(max_length=4000)
    advice: str = Field(max_length=4000)
    follow_up: str = Field(max_length=500)

class RescheduleIn(BaseModel):
    scheduled_at: datetime

class ApprovalDecision(BaseModel):
    request_id: str
    approve: bool

class ApprovalRequest(BaseModel):
    id: str
    kind: Literal["reschedule", "start"]
    status: Literal["pending", "approved", "rejected", "withdrawn"]
    requested_at: datetime
    proposed_at: datetime | None = None
    decided_at: datetime | None = None

class AppointmentOut(BaseModel):
    id: int
    patient_id: int
    doctor_id: int
    scheduled_at: datetime
    reason: str
    status: str
    mode: str = "in_person"
    patient_name: str = ""
    doctor_name: str = ""
    meeting_room: str | None = None
    report: OPReport | None = None
    approval_request: ApprovalRequest | None = None
    started_at: datetime | None = None
    completed_at: datetime | None = None
    model_config = ConfigDict(from_attributes=True)

class MedicineCreate(BaseModel):
    name: str
    category: str = "General"
    description: str = ""
    price: float = Field(gt=0)
    stock: int = Field(ge=0)
    requires_prescription: bool = False

class MedicineOut(MedicineCreate):
    id: int
    model_config = ConfigDict(from_attributes=True)

class CartLine(BaseModel):
    medicine_id: int
    quantity: int = Field(gt=0)

class OrderCreate(BaseModel):
    appointment_id: int | None = None
    items: list[CartLine] = Field(min_length=1)

class OrderOut(BaseModel):
    payment: dict | None = None
    delivery_status: str = "not_started"
    delivery_history: list[dict] | None = None
    delivery_address: str = ""
    appointment_id: int | None = None
    items: list[dict] = Field(default_factory=list)
    id: int
    user_id: int
    status: str
    total: float
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

class PrescriptionOut(BaseModel):
    id: int
    patient_id: int
    file_name: str
    notes: str
    status: str
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)
