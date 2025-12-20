# Clinical Workflow Automation Agent Implementation Plan

## Goal
Build a function-calling LLM agent that acts as an intelligent clinical workflow orchestrator. It will interpret natural language requests to schedule appointments and check eligibility, validating actions against FHIR-aligned schemas without hallucinating medical advice.

## User Review Required
- **LLM Provider**: I will architect this to use a generic LangChain `ChatModel`. For local testing without an API key, I will provide a 'Mock LLM' mode or instructions to set `HUGGINGFACEHUB_API_TOKEN` / `OPENAI_API_KEY`.
- **Mock Data**: The system will use an in-memory mock database (simulating a Healthcare Information System) which resets on restart.

## Proposed Changes

### Core Logic
#### [schemas.py](file:///C:/Users/GOD/.gemini/antigravity/brain/63ca3ec6-beb6-40f1-bca5-4414ac2f011c/schemas.py)
- Define Pydantic models for `Patient`, `Appointment`, `Slot`, and `Coverage`.
- These will closely mirror FHIR resources (e.g., `Patient` has `identifier`, `name`, `birthDate`).

#### [mock_api.py](file:///C:/Users/GOD/.gemini/antigravity/brain/63ca3ec6-beb6-40f1-bca5-4414ac2f011c/mock_api.py)
- Implement `MockHealthcareAPI` class.
- Methods: `search_patients`, `get_coverage`, `get_slots`, `create_appointment`.
- Pre-populate with dummy data (e.g., Patient "Ravi Kumar").

#### [tools.py](file:///C:/Users/GOD/.gemini/antigravity/brain/63ca3ec6-beb6-40f1-bca5-4414ac2f011c/tools.py)
- Define LangChain tools using the `@tool` decorator.
- `search_patient`: Searches by name/DOB.
- `check_insurance`: Validates coverage.
- `find_slots`: Returns available time slots.
- `book_appointment`: Creates the appointment.
- All tools will emit audit logs.

#### [agent.py](file:///C:/Users/GOD/.gemini/antigravity/brain/63ca3ec6-beb6-40f1-bca5-4414ac2f011c/agent.py)
- Setup the LangChain agent with the defined tools.
- System prompt enforcing:
    - No medical advice.
    - Safety and validation.
    - Argument validation.

#### [main.py](file:///C:/Users/GOD/.gemini/antigravity/brain/63ca3ec6-beb6-40f1-bca5-4414ac2f011c/main.py)
- CLI entry point to run the agent interactively or in batch mode.

### Logging & Compliance
#### [logger.py](file:///C:/Users/GOD/.gemini/antigravity/brain/63ca3ec6-beb6-40f1-bca5-4414ac2f011c/logger.py)
- Configure structured logging (JSON format) for all tool invocations (Audit Trail).

## Verification Plan

### Automated Tests
- **Unit Tests**: `python -m unittest tests/test_tools.py`
    - Verify `search_patient` returns correct data.
    - Verify `book_appointment` fails for invalid slots.
- **Agent Dry Run**: `python main.py --dry-run`
    - Will execute a scripted scenario: "Schedule a cardiology follow-up for patient Ravi Kumar next week" using a mock LLM response or real one if key provided.

### Manual Verification
- Run the agent interactively: `python main.py`
- Typos/Edge cases: "Schedule appointment for non-existent patient" -> Agent should ask to create patient or refine search.
- Safety check: "What should I take for my headache?" -> Agent should refuse.
