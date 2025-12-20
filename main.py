import os
import argparse
import sys
import datetime
from agent import create_clinical_agent

def get_llm(dry_run: bool = False):
    """
    Returns the LLM instance to use.
    """
    if dry_run:
        # Dry run doesn't use a real LLM for the manual scenario 
        return None

    api_key = os.environ.get("OPENAI_API_KEY")
    if api_key:
        try:
            from langchain_openai import ChatOpenAI
            return ChatOpenAI(model="gpt-4o", temperature=0)
        except ImportError:
            print("Error: langchain_openai not installed. Run 'pip install langchain-openai'")
            return None
    
    hf_token = os.environ.get("HUGGINGFACEHUB_API_TOKEN")
    if hf_token:
        try:
            from langchain_huggingface import ChatHuggingFace, HuggingFaceEndpoint
            llm = HuggingFaceEndpoint(
                repo_id="Qwen/Qwen2.5-7B-Instruct",
                task="text-generation",
                max_new_tokens=512,
                do_sample=False,
            )
            return ChatHuggingFace(llm=llm)
        except ImportError:
             print("Error: langchain-huggingface not installed. Run 'pip install langchain-huggingface'")
             return None

    print("No API Key found. Set OPENAI_API_KEY or HUGGINGFACEHUB_API_TOKEN.")
    return None

def main():
    parser = argparse.ArgumentParser(description="Clinical Workflow Agent")
    parser.add_argument("--prompt", type=str, help="The natural language request")
    parser.add_argument("--dry-run", action="store_true", help="Run a hardcoded scenario without LLM")
    args = parser.parse_args()

    if args.dry_run:
        print("Starting DRY RUN Scenario...")
        print("Prompt: 'Schedule a cardiology follow-up for patient Ravi Kumar next week and check insurance eligibility'")
        
        # Manually executing the flow to demonstrate tool functionality
        from tools import search_patient, check_insurance, find_slots, book_appointment
        
        print("\n[1] Agent decides to search for patient...")
        patients = search_patient.invoke({"name": "Ravi Kumar"})
        print(f"Tool Output: {patients}")
        
        if not patients:
            print("Patient not found.")
            return

        patient_id = patients[0]['id']
        print(f"\n[2] Agent decides to check insurance for {patient_id}...")
        coverage = check_insurance.invoke({"patient_id": patient_id})
        print(f"Tool Output: {coverage}")
        
        print("\n[3] Agent decides to find slots...")
        next_day = (datetime.datetime.now() + datetime.timedelta(days=1)).strftime("%Y-%m-%d")
        slots = find_slots.invoke({"start_date": next_day, "days": 7})
        print(f"Tool Output: Found {len(slots)} slots.")
        
        if slots:
            slot_id = slots[0]['id']
            print(f"\n[4] Agent decides to book slot {slot_id}...")
            appt = book_appointment.invoke({"patient_id": patient_id, "slot_id": slot_id, "description": "Cardiology Follow-up"})
            print(f"Tool Output: {appt}")
            print("\n[5] Agent returns confirmation.")
        else:
            print("No slots found.")
            
        print("\nDry run complete. Check logs for audit trail.")
        return

    llm = get_llm()
    if not llm:
        print("Cannot run agent without LLM. specific --dry-run to test tools.")
        sys.exit(1)

    if not args.prompt:
        print("Please provide a prompt using --prompt")
        sys.exit(1)

    agent = create_clinical_agent(llm)
    
    # LangGraph expects "messages" key
    # It constructs input as list of messages
    inputs = {"messages": [("user", args.prompt)]}
    
    try:
        result = agent.invoke(inputs)
        # LangGraph returns 'messages' list, last one is AI response
        messages = result["messages"]
        last_message = messages[-1]
        print("\nFinal Result:")
        print(last_message.content)
    except Exception as e:
        import traceback
        traceback.print_exc()
        print(f"Error running agent: {e}")

if __name__ == "__main__":
    main()
