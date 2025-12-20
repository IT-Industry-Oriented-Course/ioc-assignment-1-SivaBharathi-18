from datetime import date, datetime
from typing import List, Optional, Literal
from pydantic import BaseModel, Field

# FHIR-inspired schemas

class Identifier(BaseModel):
    use: Optional[str] = None
    system: Optional[str] = None
    value: str

class HumanName(BaseModel):
    use: Optional[str] = None
    text: str
    family: Optional[str] = None
    given: Optional[List[str]] = None

class Patient(BaseModel):
    resourceType: Literal["Patient"] = "Patient"
    id: str
    identifier: List[Identifier] = []
    active: bool = True
    name: List[HumanName] = []
    gender: Optional[str] = None
    birthDate: Optional[date] = None

class Period(BaseModel):
    start: datetime
    end: datetime

class Slot(BaseModel):
    resourceType: Literal["Slot"] = "Slot"
    id: str
    status: str  # busy | free | busy-unavailable | busy-tentative
    start: datetime
    end: datetime
    comment: Optional[str] = None

class Coding(BaseModel):
    system: Optional[str] = None
    code: Optional[str] = None
    display: Optional[str] = None

class CodeableConcept(BaseModel):
    coding: List[Coding] = []
    text: Optional[str] = None

class Appointment(BaseModel):
    resourceType: Literal["Appointment"] = "Appointment"
    id: str
    status: str # proposed | pending | booked | arrived | fulfilled | cancelled | noshow | entered-in-error | checked-in | waitlist
    description: Optional[str] = None
    start: datetime
    end: datetime
    participant: List[dict] = [] # Simplified for POC
    
class Coverage(BaseModel):
    resourceType: Literal["Coverage"] = "Coverage"
    id: str
    status: str # active | cancelled | draft | entered-in-error
    subscriberId: Optional[str] = None
    beneficiary: dict # Reference to Patient
    payor: List[dict] = [] # Reference to Organization
