from datetime import datetime, timedelta
from typing import List, Optional
import uuid
from schemas import Patient, Appointment, Slot, Coverage, HumanName, Identifier

class MockHealthcareAPI:
    def __init__(self):
        self.patients = [
            Patient(
                id="pat-1",
                identifier=[Identifier(value="12345")],
                name=[HumanName(text="Ravi Kumar", family="Kumar", given=["Ravi"])],
                birthDate=datetime.strptime("1980-01-01", "%Y-%m-%d").date()
            ),
             Patient(
                id="pat-2",
                identifier=[Identifier(value="67890")],
                name=[HumanName(text="Jane Doe", family="Doe", given=["Jane"])],
                birthDate=datetime.strptime("1990-05-15", "%Y-%m-%d").date()
            )
        ]
        
        self.coverages = [
            Coverage(
                id="cov-1",
                status="active",
                subscriberId="SUB-123",
                beneficiary={"reference": "Patient/pat-1"},
                payor=[{"display": "Good Health Insurance"}]
            )
        ]
        
        self.appointments = []
        self.slots = self._generate_slots()

    def _generate_slots(self) -> List[Slot]:
        slots = []
        base_time = datetime.now() + timedelta(days=1)
        base_time = base_time.replace(hour=9, minute=0, second=0, microsecond=0)
        
        for i in range(14): # 14 days
            for j in range(4): # 4 slots per day
                start = base_time + timedelta(days=i, hours=j)
                end = start + timedelta(minutes=30)
                slots.append(Slot(
                    id=str(uuid.uuid4()),
                    status="free",
                    start=start,
                    end=end
                ))
        return slots

    def search_patients(self, name: str) -> List[Patient]:
        results = []
        for p in self.patients:
            full_name = p.name[0].text.lower()
            if name.lower() in full_name:
                results.append(p)
        return results

    def get_coverage(self, patient_id: str) -> Optional[Coverage]:
        for c in self.coverages:
            if c.beneficiary["reference"] == f"Patient/{patient_id}":
                return c
        return None

    def get_slots(self, start: datetime, end: datetime) -> List[Slot]:
        return [
            s for s in self.slots 
            if s.status == "free" and s.start >= start and s.end <= end
        ]

    def create_appointment(self, patient_id: str, slot_id: str, description: str) -> Optional[Appointment]:
        # Validate patient
        if not any(p.id == patient_id for p in self.patients):
            raise ValueError(f"Patient {patient_id} not found")

        # Find and book slot
        slot = next((s for s in self.slots if s.id == slot_id), None)
        if not slot:
            raise ValueError(f"Slot {slot_id} not found")
        
        if slot.status != "free":
            raise ValueError(f"Slot {slot_id} is not free")

        slot.status = "busy"
        
        appt = Appointment(
            id=str(uuid.uuid4()),
            status="booked",
            description=description,
            start=slot.start,
            end=slot.end,
            participant=[{"actor": {"reference": f"Patient/{patient_id}"}}]
        )
        self.appointments.append(appt)
        return appt

# Singleton instance
db = MockHealthcareAPI()
