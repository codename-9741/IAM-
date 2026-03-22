import json
import os
import pandas as pd
from typing import Dict

def build_entity_profiles(df: pd.DataFrame, output_path: str = "data/processed/entity_profiles.json"):
    """
    Builds a baseline profile (mean and std) per entity across all numerical features.
    
    Args:
        df: Feature dataframe (pre-normalization).
        output_path: Where to save the JSON profiles.
    """
    features = [
        'api_call_count', 
        'unique_actions', 
        'source_ip_entropy', 
        'role_assumption_depth', 
        'privilege_action_score'
    ]
    
    profiles = {}
    
    if not df.empty and all(col in df.columns for col in features):
        for entity_id, group in df.groupby('entity_id'):
            mean_vals = group[features].mean().fillna(0).to_dict()
            std_vals = group[features].std().fillna(0).to_dict()
            
            profiles[entity_id] = {
                "mean": mean_vals,
                "std": std_vals,
                "event_count": len(group)
            }
            
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, 'w') as f:
            json.dump(profiles, f, indent=2)
            
        print(f"Built profiles for {len(profiles)} entities at {output_path}")
        
    return profiles

def load_entity_profiles(profile_path: str = "data/processed/entity_profiles.json") -> Dict:
    """Loads pre-calculated entity profiles."""
    if os.path.exists(profile_path):
        with open(profile_path, 'r') as f:
            return json.load(f)
    return {}

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    features_path = os.path.join(base_dir, "data", "processed", "features.csv")
    profile_out = os.path.join(base_dir, "data", "processed", "entity_profiles.json")
    
    if os.path.exists(features_path):
        df = pd.read_csv(features_path)
        build_entity_profiles(df, profile_out)
