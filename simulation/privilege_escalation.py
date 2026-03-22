import random
from datetime import datetime

def simulate_privilege_escalation(num_events: int = 50) -> list[dict]:
    """
    Simulates privilege escalation attacks via iam:CreatePolicyVersion and iam:AttachUserPolicy.
    
    Args:
        num_events: Number of events to generate.
        
    Returns:
        List of generated events dictionary.
    """
    events = []
    attacker_ip = f"10.0.{random.randint(1, 255)}.{random.randint(1, 255)}"
    
    actions = ["iam:CreatePolicyVersion", "iam:AttachUserPolicy"]
    
    for i in range(num_events):
        action = random.choice(actions)
        event = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "entity_id": "arn:aws:iam::111122223333:user/compromised_dev",
            "api_action": action,
            "source_ip": attacker_ip,
            "role_arn": "arn:aws:iam::aws:policy/AdministratorAccess" if action == "iam:AttachUserPolicy" else "",
            "account_id": "111122223333",
            "region": "us-east-1",
            "label": "attack",
            "technique": "T1548",
            "role_assumption_depth": 0
        }
        events.append(event)
        
    return events

if __name__ == "__main__":
    print(f"Generated {len(simulate_privilege_escalation(5))} privilege.escalation events.")
