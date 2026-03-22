import random
from datetime import datetime

def simulate_lateral_movement(num_events: int = 50) -> list[dict]:
    """
    Simulates lateral movement by enumerating resources across accounts.
    
    Args:
        num_events: Number of lateral movement events to generate.
        
    Returns:
        List of generated events dictionary.
    """
    events = []
    attacker_ip = f"172.16.{random.randint(1, 255)}.{random.randint(1, 255)}"
    
    actions = ["s3:ListAllMyBuckets", "ec2:DescribeInstances", "ssm:SendCommand"]
    target_accounts = ["111122223333", "444455556666"]
    
    for i in range(num_events):
        event = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "entity_id": "arn:aws:iam::111122223333:role/ComputeRole",
            "api_action": random.choice(actions),
            "source_ip": attacker_ip,
            "role_arn": "",
            "account_id": random.choice(target_accounts),
            "region": random.choice(["us-east-1", "us-west-2"]),
            "label": "attack",
            "technique": "T1550",
            "role_assumption_depth": 1
        }
        events.append(event)
        
    return events

if __name__ == "__main__":
    print(f"Generated {len(simulate_lateral_movement(5))} lateral.movement events.")
