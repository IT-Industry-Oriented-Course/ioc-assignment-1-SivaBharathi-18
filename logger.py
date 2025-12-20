import logging
import json
import sys
from datetime import datetime

# Configure logging
logger = logging.getLogger("ClinicalAgent")
logger.setLevel(logging.INFO)

# Console handler
handler = logging.StreamHandler(sys.stdout)
formatter = logging.Formatter('%(message)s')
handler.setFormatter(formatter)
logger.addHandler(handler)

def log_action(action: str, details: dict, status: str = "SUCCESS"):
    """
    Logs an action in a structured JSON format for auditability.
    """
    entry = {
        "timestamp": datetime.utcnow().isoformat(),
        "action": action,
        "status": status,
        "details": details
    }
    logger.info(json.dumps(entry))
