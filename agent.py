from datetime import datetime
from tools import search_patient, check_insurance, find_slots, book_appointment

def create_clinical_agent(llm):
    """
    Creates the Clinical Workflow Agent using LangGraph.
    """
    try:
        from langgraph.prebuilt import create_react_agent
    except ImportError:
        # Fallback/Error for dry run if dependencies missing, though we expect them now
        raise ImportError("LangGraph is not installed. Use --dry-run for testing without external dependencies.")

    tools = [search_patient, check_insurance, find_slots, book_appointment]
    
    # System prompt enforcing constraints
    system_prompt = f"""You are a Clinical Workflow Coordinator. 
Your role is to help clinicians and admins with administrative tasks like optimizing schedule and insurance checks.
You have access to a healthcare system via function calls.
TODAY: {datetime.now().strftime('%Y-%m-%d')}
CURRENT TIME: {datetime.now().isoformat()}
RULES:
1. **NO DIAGNOSIS/ADVICE**: Do not provide medical advice or diagnosis. If asked, refuse politely.
2. **VALIDATION**: Always validate inputs. If a patient is not found, do not make up an ID. Search for them first.
3. **SAFETY**: Do not share patient details unless confirmed.
4. **DETERMINISTIC**: Use the provided tools. Do not hallucinate data. 
    - **CRITICAL**: Use the EXACT `id` returned by `search_patient` (e.g., "pat-1"). Do NOT use "12345" or make up numbers.
    - **CRITICAL**: Use the EXACT `id` returned by `find_slots` for the `slot_id`.
5. **SEQUENCE**: typically you need to:
    a. Search for patient to get ID.
    b. Check insurance (if requested).
    c. Find slots.
    d. Book appointment.

IMPORTANT: You must output the tool call formats. Do NOT describe what you are doing. JUST DO IT.
If you found a slot and the user asked to book, CALL `book_appointment`. Do not say "I will book it". Call the function.
If you cannot perform an action, explain why.
"""

    # create_react_agent handles the graph construction
    # Note: 'prompt' argument is used for system message in this version
    agent = create_react_agent(llm, tools, prompt=system_prompt)
    
    return agent
