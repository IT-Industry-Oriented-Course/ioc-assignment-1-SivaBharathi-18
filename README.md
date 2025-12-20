# Clinical Workflow Agent

A function-calling AI agent designed to automate clinical workflows using LLMs. This agent can simulate patient scheduling, insurance checks, and appointment booking.

## Features
- **Patient Search**: Find patient records by name.
- **Insurance Verification**: Check eligibility and coverage.
- **Appointment Scheduling**: Find available slots and book appointments.
- **Audit Logging**: Tracks all agent actions and tool executions.

## Setup

### Prerequisites
- Python 3.10+
- OpenAI API Key or Hugging Face Token

### Installation
1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd <repository-directory>
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Set up environment variables:
   - Create a `.env` file or set them directly:
     ```bash
     export OPENAI_API_KEY="your-key-here"
     # OR
     export HUGGINGFACEHUB_API_TOKEN="your-token-here"
     ```

## Usage

### Dry Run (No LLM required)
Test the tools without an API key:
```bash
python main.py --dry-run
```

### Live Agent
Run the agent with a natural language prompt:
```bash
python main.py --prompt "Schedule a follow-up for Ravi Kumar next week"
```

## Project Structure
- `agent.py`: LangGraph agent definition.
- `tools.py`: Tool implementations (patient search, booking, etc.).
- `schemas.py`: Pydantic models for data validation.
- `main.py`: Entry point and CLI.

## License
MIT
