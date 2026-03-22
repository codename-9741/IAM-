import os
import sys

# Ensure the root project directory is discoverable by linters / testers
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd
import numpy as np
from features.feature_engineering import extract_features, calculate_source_ip_entropy


def test_source_ip_entropy():
    ips1 = pd.Series(["192.168.1.1"] * 10)
    entropy1 = calculate_source_ip_entropy(ips1)
    
    ips2 = pd.Series(["192.168.1.1", "192.168.1.2", "192.168.1.3", "192.168.1.4"])
    entropy2 = calculate_source_ip_entropy(ips2)
    
    assert abs(entropy1) < 1e-7, "Entropy of same IPs should be close to 0"
    assert entropy2 > 0.0, "Entropy of distinct IPs should be > 0"

def test_extract_features():
    data = [
        {
            "timestamp": "2023-11-20T10:00:00Z",
            "entity_id": "arn:aws:iam::1111:user/test",
            "api_action": "sts:AssumeRole",
            "source_ip": "10.0.0.1",
            "account_id": "1111",
            "role_assumption_depth": 2,
            "label": "attack"
        },
        {
            "timestamp": "2023-11-20T10:05:00Z",
            "entity_id": "arn:aws:iam::1111:user/test",
            "api_action": "iam:CreatePolicyVersion",
            "source_ip": "10.0.0.2",
            "account_id": "2222",
            "role_assumption_depth": 0,
            "label": "attack"
        }
    ]
    df = pd.DataFrame(data)
    
    features = extract_features(df, window_min=15)
    
    assert len(features) == 1, "Should grouping into 1 15-min window"
    assert features.iloc[0]['api_call_count'] == 2, "Window should have 2 calls"
    assert features.iloc[0]['cross_account_flag'] == 1, "Cross account should be flagged since account_id != entity home"
    assert features.iloc[0]['role_assumption_depth'] == 2
    assert features.iloc[0]['privilege_action_score'] == 5 # AssumeRole (2) + CreatePolicyVersion (3)
    assert features.iloc[0]['label'] == "attack"
