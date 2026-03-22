import pandas as pd
import numpy as np

def calculate_source_ip_entropy(ips: pd.Series) -> float:
    """Calculates Shannon entropy of source IPs."""
    counts = ips.value_counts()
    probs = counts / counts.sum()
    return -np.sum(probs * np.log2(probs + 1e-9))

def extract_features(df: pd.DataFrame, window_min: int = 15) -> pd.DataFrame:
    """
    Extracts rolling window features per IAM entity.
    
    Features generated:
    - api_call_count
    - unique_actions
    - rare_action_flag
    - cross_account_flag
    - off_hours_flag
    - source_ip_entropy
    - role_assumption_depth
    - privilege_action_score
    """
    if df.empty:
        return pd.DataFrame()
        
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    df = df.sort_values('timestamp')
    
    # Identify rare actions globally
    action_freq = df['api_action'].value_counts(normalize=True)
    rare_actions = action_freq[action_freq < 0.05].index.tolist()
    
    # High risk APIs (weights)
    high_risk = {
        'iam:CreatePolicyVersion': 3,
        'iam:AttachUserPolicy': 3,
        'sts:AssumeRole': 2,
        's3:ListAllMyBuckets': 1,
        'ec2:DescribeInstances': 1,
        'ssm:SendCommand': 2
    }
    
    features_list = []
    
    for entity_id, group in df.groupby('entity_id'):
        group = group.set_index('timestamp')
        
        # Resample to the specified window
        resampled = group.resample(f'{window_min}min')
        
        for name, window in resampled:
            if len(window) == 0:
                continue
                
            api_call_count = len(window)
            unique_actions = window['api_action'].nunique()
            rare_action_flag = 1 if window['api_action'].isin(rare_actions).any() else 0
            
            # Cross-account flag: if any account_id differs from entity's "home" account
            home_account = entity_id.split(":")[4] if ":" in entity_id and len(entity_id.split(":")) > 4 else ""
            cross_account_flag = 1 if (window['account_id'] != home_account).any() else 0
            
            # Off hours flag (assuming 08:00 - 20:00 is normal UTC for this demo)
            off_hours_flag = 1 if (name.hour < 8 or name.hour >= 20) else 0
            
            # Source IP entropy
            ip_entropy = calculate_source_ip_entropy(window['source_ip'])
            
            # Role assumption depth
            role_depth = window['role_assumption_depth'].max()
            
            # Privilege action score
            priv_score = sum(window['api_action'].map(high_risk).fillna(0))
            
            features_list.append({
                'entity_id': entity_id,
                'window_start': name,
                'api_call_count': api_call_count,
                'unique_actions': unique_actions,
                'rare_action_flag': rare_action_flag,
                'cross_account_flag': cross_account_flag,
                'off_hours_flag': off_hours_flag,
                'source_ip_entropy': ip_entropy,
                'role_assumption_depth': role_depth,
                'privilege_action_score': priv_score,
                # Keep labels if present for training
                'label': window['label'].iloc[-1] if 'label' in window.columns else 'normal',
                'technique': window['technique'].iloc[-1] if 'technique' in window.columns else 'None'
            })
            
    feature_df = pd.DataFrame(features_list)
    return feature_df

if __name__ == "__main__":
    import os
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    input_path = os.path.join(base_dir, "data", "labelled", "iam_events_labelled.csv")
    
    if os.path.exists(input_path):
        df = pd.read_csv(input_path)
        features = extract_features(df)
        print(f"Extracted features shape: {features.shape}")
        out_path = os.path.join(base_dir, "data", "processed", "features.csv")
        features.to_csv(out_path, index=False)
        print(f"Saved extracted features to {out_path}")
