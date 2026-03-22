import yaml
import os

def load_technique_map():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    config_path = os.path.join(base_dir, "config.yaml")
    
    try:
        with open(config_path, "r") as f:
            config = yaml.safe_load(f)
            return config.get("mitre_technique_map", {})
    except:
        return {
            "role_chain": "T1078",
            "priv_esc": "T1548",
            "lateral": "T1550"
        }

TECHNIQUE_NAMES = {
    "T1078": "Valid Accounts",
    "T1548": "Abuse Elevation Control Mechanism",
    "T1550": "Use Alternate Authentication Material"
}

def map_technique(technique_key: str) -> dict:
    """Takes a technique key or ID and returns the full Mitre Attack detail."""
    technique_map = load_technique_map()
    
    # If the key is already an ID (T1078)
    if technique_key in TECHNIQUE_NAMES:
        t_id = technique_key
    else:
        t_id = technique_map.get(technique_key, "T0000")
        
    return {
        "mitre_technique_id": t_id,
        "mitre_technique_name": TECHNIQUE_NAMES.get(t_id, "Unknown Technique")
    }
