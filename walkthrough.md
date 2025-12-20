# Clinical Workflow Automation Agent - Walkthrough

## Overview
I have successfully built a function-calling, auditable Clinical LLM Agent. It orchestrates healthcare workflows while strictly adhering to safety rules (no medical advice) and validating all inputs against FHIR-aligned schemas.

## Features Implemented
- **FHIR Schemas**: Pydantic models for `Patient`, `Appointment`, `Slot`, `Coverage`.
- **Mock Healthcare API**: In-memory database simulating a real HIS.
- **Tools**:
    - `search_patient`: Finds patient by name.
    - `check_insurance`: Validates coverage.
    - `find_slots`: Finds available appointment slots.
    - `book_appointment`: Books a slot for a patient.
- **Agent**: LangChain-based agent (or mock compatible) with strict system prompt.
- **Audit Logging**: Structured JSON logging for every tool execution.
- **Dry Run Mode**: Deterministic scenario execution without needing an API key.

## Verification
I verified the system using the `--dry-run` mode which simulates a real user request: *"Schedule a cardiology follow-up for patient Ravi Kumar next week and check insurance eligibility"*.

### Verification Results
1. **Search Patient**: Successfully found "Ravi Kumar" (ID: `pat-1`).
2. **Check Insurance**: Confirmed active coverage for `pat-1`.
3. **Find Slots**: Found 20 available slots for the upcoming week.
4. **Book Appointment**: Successfully booked first available slot.

### Audit Log Sample
```json
{"timestamp": "2025-12-19T19:58:10.605322", "action": "search_patient", "status": "SUCCESS", "details": {"name": "Ravi Kumar", "found": 1}}
{"timestamp": "2025-12-19T19:58:10.606283", "action": "book_appointment", "status": "SUCCESS", "details": {"patient_id": "pat-1", "slot_id": "d377db20..."}}
```

## How to Run
### Dry Run (No API Key Required)
```bash
python main.py --dry-run
```

### Live Agent (Requires API Key)
Set your `OPENAI_API_KEY` or `HUGGINGFACEHUB_API_TOKEN` env var.
```bash
python main.py --prompt "Schedule a cardiology follow-up for patient Ravi Kumar"
```

## Compliance Matrix
| Requirement | Status | Implementation Details |
| :--- | :--- | :--- |
| **Function Calling** | ✅ Completed | Used `LangGraph` (`create_react_agent`) in `agent.py` to enable tool execution. |
| **JSON Schemas** | ✅ Completed | Defined Pydantic models in `schemas.py` and tool inputs in `tools.py`. |
| **External APIs** | ✅ Completed | Integrated Hugging Face Inference API for LLM; Mocked Healthcare API simulates external service. |
| **Dry Run Mode** | ✅ Completed | Implemented `--dry-run` flag in `main.py` for deterministic testing without LLM. |
| **Reproducible** | ✅ Completed | All dependencies in `requirements.txt`; zero-setup mock data included. |
