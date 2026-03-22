import random
from datetime import datetime
import uuid

def simulate_role_chaining(num_events: int = 50) -> list[dict]:
    """
    Simulates AWS role chaining attacks via multiple AssumeRole calls.
    
    Args:
        num_events: Number of chained events to generate.
        
    Returns:
        A list of dictionaries representing the simulated IAM events.
    """
    events = []
    base_ip = f"192.168.1.{random.randint(10, 250)}"
    base_account = "111122223333"
    
    for i in range(num_events):
        timestamp = datetime.utcnow().isoformat() + "Z"
        roles = [
            "arn:aws:iam::111122223333:role/Web-Server-Role",
            "arn:aws:iam::444455556666:role/Admin-Cross-Account",
            "arn:aws:iam::777788889999:role/Dev-Admin-Role"
        ]
        
        # Simulating STS AssumeRole API calls
        for depth, role_arn in enumerate(roles, start=1):
            event = {
                "timestamp": timestamp,
                "entity_id": role_arn,
                "api_action": "sts:AssumeRole",
                "source_ip": base_ip,
                "role_arn": role_arn,
                "account_id": base_account,
                "region": "us-east-1",
                "label": "attack",
                "technique": "T1078",
                "role_assumption_depth": depth
            }
            events.append(event)
            timestamp = datetime.utcnow().isoformat() + "Z"
            
    return events

if __name__ == "__main__":
    print(f"Generated {len(simulate_role_chaining(5))} role.chaining events.")
