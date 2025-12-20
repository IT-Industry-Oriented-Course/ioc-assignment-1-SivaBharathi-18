from typing import List, Optional
from datetime import datetime, timedelta
from pydantic import BaseModel, Field
from mock_api import db, Patient, Coverage, Slot, Appointment
from logger import log_action

# Handle missing langchain for local/dry-run without dict
try:
    from langchain_core.tools import tool
except ImportError:
    # Create a mock decorator and wrapper for dry-run
    def tool(name_or_func, args_schema=None):
        if callable(name_or_func):
            return ToolWrapper(name_or_func)
        def decorator(func):
            return ToolWrapper(func)
        return decorator

    class ToolWrapper:
        def __init__(self, func):
            self.func = func
        
        def invoke(self, input_dict):
            # Simple mock invoke that unpacks dict to kwargs
            return self.func(**input_dict)
            
        def __call__(self, *args, **kwargs):
            return self.func(*args, **kwargs)

class SearchPatientInput(BaseModel):
    name: str = Field(description="Name of the patient to search for")

@tool("search_patient", args_schema=SearchPatientInput)
def search_patient(name: str) -> List[dict]:
    """
    Search for a patient by name. Returns a list of patient details.
    """
    try:
        patients = db.search_patients(name)
        result = [p.model_dump() for p in patients]
        log_action("search_patient", {"name": name, "found": len(result)})
        return result
    except Exception as e:
        log_action("search_patient", {"name": name, "error": str(e)}, status="ERROR")
        return []

class CheckInsuranceInput(BaseModel):
    patient_id: str = Field(description="The ID of the patient to check insurance for")

@tool("check_insurance", args_schema=CheckInsuranceInput)
def check_insurance(patient_id: str) -> dict:
    """
    Check insurance eligibility for a patient.
    """
    try:
        coverage = db.get_coverage(patient_id)
        if coverage:
            res = coverage.model_dump()
            log_action("check_insurance", {"patient_id": patient_id, "status": res["status"]})
            return res
        else:
            log_action("check_insurance", {"patient_id": patient_id, "found": False})
            return {"status": "not-found", "message": "No coverage found"}
    except Exception as e:
        log_action("check_insurance", {"patient_id": patient_id, "error": str(e)}, status="ERROR")
        return {"status": "error", "message": str(e)}

class FindSlotsInput(BaseModel):
    start_date: str = Field(description="Start date in YYYY-MM-DD format")
    days: int = Field(description="Number of days to look ahead", default=7)

@tool("find_slots", args_schema=FindSlotsInput)
def find_slots(start_date: str, days: int = 7) -> List[dict]:
    """
    Find available appointment slots starting from a given date.
    """
    try:
        start = datetime.strptime(start_date, "%Y-%m-%d")
        end = start + timedelta(days=days)
        slots = db.get_slots(start, end)
        result = [s.model_dump(mode='json') for s in slots]
        log_action("find_slots", {"start": start_date, "count": len(result)})
        return result
    except Exception as e:
        log_action("find_slots", {"start": start_date, "error": str(e)}, status="ERROR")
        return []

class BookAppointmentInput(BaseModel):
    patient_id: str = Field(description="ID of the patient")
    slot_id: str = Field(description="ID of the slot to book")
    description: str = Field(description="Reason for visit")

@tool("book_appointment", args_schema=BookAppointmentInput)
def book_appointment(patient_id: str, slot_id: str, description: str) -> dict:
    """
    Book an appointment for a patient in a specific slot.
    """
    try:
        appt = db.create_appointment(patient_id, slot_id, description)
        res = appt.model_dump(mode='json')
        log_action("book_appointment", {"patient_id": patient_id, "slot_id": slot_id})
        return res
    except ValueError as e:
        log_action("book_appointment", {"patient_id": patient_id, "slot_id": slot_id, "error": str(e)}, status="Validation Error")
        return {"status": "error", "message": str(e)}
    except Exception as e:
        log_action("book_appointment", {"patient_id": patient_id, "slot_id": slot_id, "error": str(e)}, status="ERROR")
        return {"status": "error", "message": str(e)}
