import os
import pandas as pd
import joblib
from sklearn.preprocessing import StandardScaler

# Features we want to scale
NUMERIC_FEATURES = [
    'api_call_count', 
    'unique_actions', 
    'source_ip_entropy', 
    'role_assumption_depth', 
    'privilege_action_score'
]

def fit_and_save_scaler(df: pd.DataFrame, models_dir: str = "models"):
    """
    Fits StandardScaler on the numeric features and saves the scaler.
    
    Args:
        df: Feature dataframe.
        models_dir: Directory to save scaler.pkl.
    """
    os.makedirs(models_dir, exist_ok=True)
    scaler = StandardScaler()
    
    if not df.empty and all(col in df.columns for col in NUMERIC_FEATURES):
        scaler.fit(df[NUMERIC_FEATURES])
        scaler_path = os.path.join(models_dir, "scaler.pkl")
        joblib.dump(scaler, scaler_path)
        print(f"Scaler fitted and saved to {scaler_path}")
    else:
        print("Missing required features for scaling.")

def load_scaler(scaler_path: str = "models/scaler.pkl") -> StandardScaler:
    """Loads a saved StandardScaler."""
    if os.path.exists(scaler_path):
        return joblib.load(scaler_path)
    print(f"Scaler not found at {scaler_path}. Returning new instance.")
    return StandardScaler()

def transform_features(df: pd.DataFrame, scaler: StandardScaler = None) -> pd.DataFrame:
    """
    Normalizes numeric features in the dataframe.
    """
    if df.empty:
        return df
        
    df_transformed = df.copy()
    
    if all(col in df.columns for col in NUMERIC_FEATURES):
        if scaler is None:
            scaler = load_scaler()
        
        try:
            df_transformed[NUMERIC_FEATURES] = scaler.transform(df[NUMERIC_FEATURES])
        except Exception as e:
            print(f"Scaler transform failed, maybe not fitted? {e}")
            
    return df_transformed

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    features_path = os.path.join(base_dir, "data", "processed", "features.csv")
    models_dir = os.path.join(base_dir, "models")
    
    if os.path.exists(features_path):
        df = pd.read_csv(features_path)
        fit_and_save_scaler(df, models_dir)
        transformed = transform_features(df)
        out_path = os.path.join(base_dir, "data", "processed", "features_normalized.csv")
        transformed.to_csv(out_path, index=False)
        print(f"Normalized features saved to {out_path}")
