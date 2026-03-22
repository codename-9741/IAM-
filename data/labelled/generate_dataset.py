import pandas as pd
import random
from datetime import datetime, timedelta
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from simulation.role_chaining import simulate_role_chaining
from simulation.privilege_escalation import simulate_privilege_escalation
from simulation.lateral_movement import simulate_lateral_movement

def generate_normal_events(num_events: int = 500) -> list[dict]:
    """
    Generates baseline normal IAM events.
    """
    events = []
    actions = [
        "s3:GetObject", "s3:PutObject", "ec2:DescribeInstances", 
        "cloudwatch:PutMetricData", "dynamodb:Query", "sts:AssumeRole"
    ]
    
    current_time = datetime.utcnow() - timedelta(days=7)
    
    for _ in range(num_events):
        current_time += timedelta(minutes=random.randint(1, 15))
        is_sts = random.random() < 0.1
        
        event = {
            "timestamp": current_time.isoformat() + "Z",
            "entity_id": f"arn:aws:iam::111122223333:user/dev_user_{random.randint(1,10)}",
            "api_action": "sts:AssumeRole" if is_sts else random.choice(actions),
            "source_ip": f"10.0.1.{random.randint(10, 20)}",
            "role_arn": "arn:aws:iam::111122223333:role/StandardRole" if is_sts else "",
            "account_id": "111122223333",
            "region": random.choice(["us-east-1", "eu-west-1"]),
            "label": "normal",
            "technique": "None",
            "role_assumption_depth": 1 if is_sts else 0
        }
        events.append(event)
    return events

def generate_dataset(output_path: str):
    """
    Generates and saves the combined labelled dataset.
    """
    normal_events = generate_normal_events(500)
    
    attack_events = []
    attack_events.extend(simulate_role_chaining(17)) # 17 * 3 = 51 events
    attack_events.extend(simulate_privilege_escalation(50))
    attack_events.extend(simulate_lateral_movement(49)) # total exactly 150
    
    all_events = normal_events + attack_events
    random.shuffle(all_events)
    
    df = pd.DataFrame(all_events)
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False)
    print(f"Generated dataset with {len(df)} rows at {output_path}")
    print(df['label'].value_counts())
    print(df['technique'].value_counts(dropna=False))

if __name__ == "__main__":
    output_path = os.path.join(os.path.dirname(__file__), "iam_events_labelled.csv")
    generate_dataset(output_path)
